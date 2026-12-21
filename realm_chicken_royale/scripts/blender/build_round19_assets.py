import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(PROJECT_DIR, ".."))
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round19_assets.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.40, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    set_bsdf(bsdf, "Base Color", (*lin, 1.0))
    set_bsdf(bsdf, "Roughness", roughness)
    set_bsdf(bsdf, "Metallic", metallic)
    if coat > 0.0:
        set_bsdf(bsdf, "Coat Weight", coat)
        set_bsdf(bsdf, "Coat Roughness", 0.08)
    if emission_srgb is not None and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        set_bsdf(bsdf, "Emission Color", (*elin, 1.0))
        set_bsdf(bsdf, "Emission Strength", emission_strength)
    return mat


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kwargs):
    bpy.ops.object.select_all(action="DESELECT")
    if kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot, **kwargs)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_diamond_gem(name, mat, center, rx=0.06, ry=0.06, rz=0.10, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    ring = [
        bm.verts.new((0.0, ry, 0.0)),
        bm.verts.new((rx, 0.0, 0.0)),
        bm.verts.new((0.0, -ry, 0.0)),
        bm.verts.new((-rx, 0.0, 0.0)),
    ]
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v_top, ring[i], ring[ni]))
        bm.faces.new((v_bot, ring[ni], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = center
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    return obj


def build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    n_r = len(bm_rings)
    r_count = n_r if cyclic_u else (n_r - 1)
    for ri in range(r_count):
        r0 = bm_rings[ri]
        r1 = bm_rings[(ri + 1) % n_r]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and not cyclic_u and n_r >= 2:
        try:
            bm.faces.new(list(reversed(bm_rings[0])))
        except ValueError:
            pass
        try:
            bm.faces.new(bm_rings[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. MYTHIC TIER-4 WARRIOR AXE — Dragonlord Molten Greataxe (Z: -0.32..+1.22)
# ---------------------------------------------------------------------------
def build_mythic_axe():
    obsidian = make_mat("MythAxe_Obsidian", (0.14, 0.12, 0.18), roughness=0.28, metallic=0.82, coat=0.22)
    gold = make_mat("MythAxe_RoyalGold", (0.98, 0.78, 0.22), roughness=0.20, metallic=0.94, coat=0.25)
    leather = make_mat("MythAxe_Grip", (0.30, 0.10, 0.10), roughness=0.58, metallic=0.05)
    molten = make_mat("MythAxe_MoltenGlow", (1.0, 0.42, 0.08), roughness=0.12, metallic=0.10, emission_srgb=(1.0, 0.38, 0.06), emission_strength=5.2)

    objs = []
    # Main shaft along Z
    objs.append(add_prim("cyl", "MAxe_Shaft", obsidian, loc=(0, 0, 0.42), vertices=14, radius=0.028, depth=1.42))
    objs.append(add_prim("cyl", "MAxe_Grip", leather, loc=(0, 0, 0.02), vertices=14, radius=0.034, depth=0.38))
    for gz in (-0.18, -0.06, 0.08, 0.22, 0.56):
        objs.append(add_prim("torus", f"MAxe_Ring_{gz:.2f}", gold, loc=(0, 0, gz), major_radius=0.038, minor_radius=0.011, major_segments=18, minor_segments=8))
    # Pommel crystal & gold claw
    objs.append(add_prim("cone", "MAxe_PommelCap", gold, loc=(0, 0, -0.30), rot=(math.pi, 0, 0), vertices=8, radius1=0.052, radius2=0.015, depth=0.10))
    objs.append(add_diamond_gem("MAxe_PommelGem", molten, (0, 0, -0.36), rx=0.034, ry=0.034, rz=0.055))

    # Central Dragon Core Housing + Floating Molten Crystal
    objs.append(add_prim("torus", "MAxe_CoreRing", gold, loc=(0, 0, 0.84), rot=(math.radians(90), 0, 0), major_radius=0.115, minor_radius=0.024, major_segments=24, minor_segments=10))
    objs.append(add_diamond_gem("MAxe_MoltenCore", molten, (0, 0, 0.84), rx=0.065, ry=0.055, rz=0.095))
    # Crown Spear Pike atop axe
    objs.append(add_prim("cone", "MAxe_TopPike", gold, loc=(0, 0, 1.15), vertices=6, radius1=0.058, radius2=0.006, depth=0.28))

    # Twin Sweeping Double Dragon-Wing Axe Blades (left & right along ±X)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        blade_rings = []
        edge_rings = []
        n_steps = 12
        for k in range(n_steps):
            t = k / float(n_steps - 1)
            x_base = side * (0.09 + 0.36 * t)
            half_h = 0.08 + 0.26 * (t ** 0.85)
            z_ctr = 0.84 + 0.04 * math.sin(t * math.pi)
            thick_y = 0.038 * (1.0 - 0.72 * t) + 0.006
            blade_rings.append([
                Vector((x_base, 0.0, z_ctr + half_h)),
                Vector((x_base, thick_y, z_ctr + half_h * 0.45)),
                Vector((x_base, thick_y, z_ctr - half_h * 0.45)),
                Vector((x_base, 0.0, z_ctr - half_h)),
                Vector((x_base, -thick_y, z_ctr - half_h * 0.45)),
                Vector((x_base, -thick_y, z_ctr + half_h * 0.45)),
            ])
        objs.append(build_loft_tube(f"MAxe_Blade_{tag}", obsidian, blade_rings))

        # Blazing Molten Outer Edge Arc along blade tip
        for k in range(11):
            u = k / 10.0
            ang = (u - 0.5) * math.pi * 0.92
            ex = side * (0.42 + 0.085 * math.cos(ang))
            ez = 0.84 + 0.36 * math.sin(ang)
            r = 0.015 * math.cos(ang * 0.65) + 0.005
            edge_rings.append([
                Vector((ex + side * math.cos(s * math.tau / 6.0) * r, math.sin(s * math.tau / 6.0) * r * 0.65, ez))
                for s in range(6)
            ])
        objs.append(build_loft_tube(f"MAxe_MoltenEdge_{tag}", molten, edge_rings))

        # Golden Dragon Horn Collar framing blade base
        objs.append(add_prim("cone", f"MAxe_HornTop_{tag}", gold, loc=(side * 0.16, 0, 1.02), rot=(0, side * math.radians(48), 0), vertices=8, radius1=0.032, radius2=0.006, depth=0.22))
        objs.append(add_prim("cone", f"MAxe_HornBot_{tag}", gold, loc=(side * 0.16, 0, 0.66), rot=(0, side * math.radians(132), 0), vertices=8, radius1=0.030, radius2=0.006, depth=0.20))

    return objs


# ---------------------------------------------------------------------------
# 2. MYTHIC TIER-4 MAGE STAFF — Astral Sovereign Moonstaff (Z: -0.38..+1.44)
# ---------------------------------------------------------------------------
def build_mythic_staff():
    pearl = make_mat("MythStaff_Pearl", (0.86, 0.90, 0.98), roughness=0.26, metallic=0.32, coat=0.25)
    gold = make_mat("MythStaff_AstralGold", (0.98, 0.80, 0.26), roughness=0.20, metallic=0.94, coat=0.25)
    sapphire = make_mat("MythStaff_DeepBlue", (0.14, 0.34, 0.86), roughness=0.28, metallic=0.55)
    astral = make_mat("MythStaff_StarGlow", (0.30, 0.92, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.28, 0.92, 1.0), emission_strength=5.4)
    violet = make_mat("MythStaff_VoidGlow", (0.74, 0.38, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.74, 0.38, 1.0), emission_strength=4.6)

    objs = []
    # Main tapered shaft along Z
    objs.append(add_prim("cyl", "MStaff_Shaft", pearl, loc=(0, 0, 0.34), vertices=16, radius=0.024, depth=1.34))
    objs.append(add_prim("cyl", "MStaff_GripWrap", sapphire, loc=(0, 0, 0.00), vertices=16, radius=0.029, depth=0.34))
    for gz in (-0.18, 0.18, 0.62, 0.96):
        objs.append(add_prim("torus", f"MStaff_Ring_{gz:.2f}", gold, loc=(0, 0, gz), major_radius=0.036, minor_radius=0.011, major_segments=18, minor_segments=8))
    objs.append(add_diamond_gem("MStaff_PommelGem", violet, (0, 0, -0.36), rx=0.030, ry=0.030, rz=0.065))

    # Grand Golden Crescent Moon Cradle at head (z = 1.02..1.44)
    crescent_rings = []
    for k in range(17):
        t = k / 16.0
        ang = math.radians(-128.0) + t * math.radians(256.0)
        cx = math.sin(ang) * 0.205
        cz = 1.22 - math.cos(ang) * 0.205
        r_tube = 0.028 * math.sin(max(0.08, t) * math.pi) + 0.006
        crescent_rings.append([
            Vector((cx + math.cos(s * math.tau / 8.0) * r_tube * 0.85, math.sin(s * math.tau / 8.0) * r_tube, cz + math.cos(s * math.tau / 8.0) * r_tube * 0.4))
            for s in range(8)
        ])
    objs.append(build_loft_tube("MStaff_Crescent", gold, crescent_rings))

    # Orbiting Twin Astrolabe Rings + Radiant Star Crystal Core
    objs.append(add_diamond_gem("MStaff_StarCore", astral, (0, 0, 1.22), rx=0.068, ry=0.068, rz=0.115))
    objs.append(add_prim("torus", "MStaff_Astro1", gold, loc=(0, 0, 1.22), rot=(math.radians(65), math.radians(25), 0), major_radius=0.145, minor_radius=0.011, major_segments=28, minor_segments=8))
    objs.append(add_prim("torus", "MStaff_Astro2", astral, loc=(0, 0, 1.22), rot=(math.radians(-60), math.radians(-28), 0), major_radius=0.118, minor_radius=0.009, major_segments=28, minor_segments=8))

    # 4 Hovering Orbiting Star Shards
    for i in range(4):
        a = i * (math.pi * 0.5) + math.pi * 0.25
        objs.append(add_diamond_gem(f"MStaff_Shard_{i}", violet if i % 2 == 0 else astral, (math.cos(a) * 0.16, math.sin(a) * 0.05, 1.22 + math.sin(a) * 0.15), rx=0.018, ry=0.018, rz=0.038))

    return objs


# ---------------------------------------------------------------------------
# 3. MYTHIC TIER-4 ASSASSIN SNIPER — Voidstalker Runic Rail-Rifle (Y: -1.04..+0.44)
# ---------------------------------------------------------------------------
def build_mythic_sniper():
    obsidian = make_mat("MythSnp_Obsidian", (0.12, 0.11, 0.18), roughness=0.28, metallic=0.80, coat=0.20)
    gold = make_mat("MythSnp_Gold", (0.96, 0.76, 0.24), roughness=0.22, metallic=0.92, coat=0.20)
    void_glow = make_mat("MythSnp_VoidGlow", (0.76, 0.34, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.76, 0.34, 1.0), emission_strength=5.2)
    cyan_glow = make_mat("MythSnp_OpticGlow", (0.24, 0.94, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.24, 0.94, 1.0), emission_strength=4.5)

    objs = []
    # Main receiver & sleek ergonomic stock (+Y = back, -Y = forward barrel)
    objs.append(add_prim("cube", "MSnp_Receiver", obsidian, loc=(0.0, -0.10, 0.04), scale=(0.036, 0.24, 0.055)))
    objs.append(add_prim("cube", "MSnp_Stock", obsidian, loc=(0.0, 0.24, 0.01), scale=(0.028, 0.18, 0.048)))
    objs.append(add_prim("cube", "MSnp_StockGold", gold, loc=(0.0, 0.41, 0.00), scale=(0.032, 0.025, 0.068)))
    objs.append(add_prim("cube", "MSnp_Grip", obsidian, loc=(0.0, 0.04, -0.06), rot=(math.radians(22), 0, 0), scale=(0.024, 0.028, 0.065)))
    objs.append(add_prim("cube", "MSnp_Mag", gold, loc=(0.0, -0.14, -0.05), rot=(math.radians(-12), 0, 0), scale=(0.022, 0.032, 0.062)))

    # Split Twin-Rail Energy Barrel extending to Y = -1.02
    for rz in (0.072, 0.016):
        objs.append(add_prim("cube", f"MSnp_Rail_{rz:.3f}", obsidian, loc=(0.0, -0.62, rz), scale=(0.020, 0.38, 0.014)))
        objs.append(add_prim("cube", f"MSnp_RailTrim_{rz:.3f}", gold, loc=(0.0, -0.62, rz + (0.013 if rz > 0.04 else -0.013)), scale=(0.016, 0.36, 0.005)))
    # Glowing Amethyst Plasma Core Channel down center of twin rails
    objs.append(add_prim("cyl", "MSnp_PlasmaCore", void_glow, loc=(0.0, -0.58, 0.044), rot=(math.radians(90), 0, 0), vertices=12, radius=0.016, depth=0.72))
    # Muzzle Fangs & Stabilizer Fins
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        objs.append(add_prim("cone", f"MSnp_Fang_{tag}", gold, loc=(side * 0.032, -0.98, 0.044), rot=(math.radians(-90), 0, 0), vertices=6, radius1=0.018, radius2=0.003, depth=0.16))
        objs.append(add_prim("cube", f"MSnp_Fin_{tag}", gold, loc=(side * 0.044, -0.38, 0.044), rot=(0, 0, side * math.radians(14)), scale=(0.018, 0.14, 0.008)))

    # Holographic Crystal Sniper Scope on +Z
    objs.append(add_prim("cyl", "MSnp_ScopeBody", obsidian, loc=(0.0, -0.10, 0.138), rot=(math.radians(90), 0, 0), vertices=14, radius=0.026, depth=0.28))
    objs.append(add_prim("torus", "MSnp_ScopeFrontRing", gold, loc=(0.0, -0.24, 0.138), rot=(math.radians(90), 0, 0), major_radius=0.030, minor_radius=0.007, major_segments=18, minor_segments=8))
    objs.append(add_prim("cyl", "MSnp_ScopeLens", cyan_glow, loc=(0.0, -0.24, 0.138), rot=(math.radians(90), 0, 0), vertices=14, radius=0.022, depth=0.012))
    objs.append(add_prim("cube", "MSnp_ScopeMount1", gold, loc=(0.0, -0.04, 0.105), scale=(0.016, 0.016, 0.028)))
    objs.append(add_prim("cube", "MSnp_ScopeMount2", gold, loc=(0.0, -0.17, 0.105), scale=(0.016, 0.016, 0.028)))

    return objs


# ---------------------------------------------------------------------------
# 4. MYTHIC TIER-4 HUNTER BOW — Celestial Phoenix Longbow (Z: -0.78..+0.78)
# ---------------------------------------------------------------------------
def build_mythic_bow():
    gold = make_mat("MythBow_Gold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.92, coat=0.22)
    emerald = make_mat("MythBow_Emerald", (0.14, 0.72, 0.44), roughness=0.28, metallic=0.58)
    wood = make_mat("MythBow_Ivory", (0.92, 0.88, 0.78), roughness=0.34, metallic=0.18)
    star = make_mat("MythBow_StarGlow", (0.34, 1.0, 0.74), roughness=0.08, metallic=0.10, emission_srgb=(0.28, 1.0, 0.72), emission_strength=5.2)

    objs = []
    # Graceful Sculpted Recurve Bow Arc (Z from -0.76 to +0.76, belly at -Y, tips curve back +Y)
    bow_rings = []
    for k in range(25):
        t = k / 24.0
        u = (t - 0.5) * 2.0  # -1..+1
        z = u * 0.76
        # Belly bulges toward -Y (-0.28), recurve tips bend forward slightly at ends
        y = -0.24 * (1.0 - u * u) + 0.30 * (abs(u) ** 2.2) - 0.06
        rx = 0.024 * (1.0 - 0.55 * abs(u)) + 0.008
        ry = 0.036 * (1.0 - 0.55 * abs(u)) + 0.010
        bow_rings.append([
            Vector((math.cos(s * math.tau / 8.0) * rx, y + math.sin(s * math.tau / 8.0) * ry, z))
            for s in range(8)
        ])
    objs.append(build_loft_tube("MBow_Limbs", gold, bow_rings))

    # Central Emerald Winged Riser Guard around grip (0, -0.30, 0)
    objs.append(add_prim("cyl", "MBow_Grip", wood, loc=(0, -0.30, 0), vertices=12, radius=0.026, depth=0.22))
    for sz in (-1.0, 1.0):
        tag = "Top" if sz > 0 else "Bot"
        objs.append(add_prim("cone", f"MBow_WingGuard_{tag}", emerald, loc=(0, -0.33, sz * 0.16), rot=(sz * math.radians(-35), 0, 0), vertices=8, radius1=0.042, radius2=0.008, depth=0.26))
        objs.append(add_diamond_gem(f"MBow_TipGem_{tag}", star, (0, 0.24, sz * 0.77), rx=0.026, ry=0.032, rz=0.055))

    # Radiant Energy Bowstring spanning top tip to bottom tip at Y = +0.22
    objs.append(add_prim("cyl", "MBow_EnergyString", star, loc=(0, 0.22, 0.0), vertices=8, radius=0.006, depth=1.50))

    # Nocked Celestial Star-Arrow resting along -Y (tip at Y = -0.54, fletch at Y = +0.20)
    objs.append(add_prim("cyl", "MBow_ArrowShaft", gold, loc=(0.022, -0.14, 0.0), rot=(math.radians(90), 0, 0), vertices=8, radius=0.008, depth=0.72))
    objs.append(add_diamond_gem("MBow_ArrowHead", star, (0.022, -0.52, 0.0), rx=0.022, ry=0.072, rz=0.032))

    return objs


# ---------------------------------------------------------------------------
# 5. KING OF THE REALM FLOATING BOUNTY CROWN (king_bounty_crown.glb)
# ---------------------------------------------------------------------------
def build_king_bounty_crown():
    gold = make_mat("KingCrown_Gold", (1.0, 0.80, 0.20), roughness=0.18, metallic=0.96, coat=0.28)
    ruby = make_mat("KingCrown_RubyGlow", (1.0, 0.18, 0.16), roughness=0.10, metallic=0.12, emission_srgb=(1.0, 0.22, 0.14), emission_strength=4.8)
    halo = make_mat("KingCrown_HaloGlow", (1.0, 0.88, 0.34), roughness=0.10, metallic=0.10, emission_srgb=(1.0, 0.86, 0.28), emission_strength=4.2)

    objs = []
    # Main Imperial Circlet Band
    objs.append(add_prim("torus", "KCrown_BandBot", gold, loc=(0, 0, 0.04), major_radius=0.22, minor_radius=0.032, major_segments=28, minor_segments=10))
    objs.append(add_prim("torus", "KCrown_BandTop", gold, loc=(0, 0, 0.14), major_radius=0.24, minor_radius=0.024, major_segments=28, minor_segments=10))
    # 7 Imperial Spires + Glowing Ruby Crowns
    for i in range(7):
        ang = (i / 7.0) * math.tau
        rad = 0.24
        is_front = (i == 0)
        h = 0.22 if is_front else 0.16
        px, py = math.cos(ang) * rad, math.sin(ang) * rad
        objs.append(add_prim("cone", f"KCrown_Spire_{i}", gold, loc=(px, py, 0.16 + h * 0.5), vertices=6, radius1=0.045, radius2=0.008, depth=h))
        objs.append(add_prim("sphere", f"KCrown_Orb_{i}", halo, loc=(px, py, 0.17 + h), scale=(0.028, 0.028, 0.028), segments=10, ring_count=8))
        objs.append(add_diamond_gem(f"KCrown_Ruby_{i}", ruby, (math.cos(ang) * 0.255, math.sin(ang) * 0.255, 0.09), rx=0.028, ry=0.028, rz=0.040))
    # Floating Outer Solar Halo Ring
    objs.append(add_prim("torus", "KCrown_SolarHalo", halo, loc=(0, 0, 0.20), major_radius=0.34, minor_radius=0.015, major_segments=32, minor_segments=8))

    return objs


# ---------------------------------------------------------------------------
# 6. GLOWING FANTASY POI WAYFINDER SIGNPOST (poi_signpost_lantern.glb)
# ---------------------------------------------------------------------------
def build_poi_signpost_lantern():
    stone = make_mat("Sign_Stone", (0.46, 0.48, 0.46), roughness=0.72, metallic=0.04)
    wood = make_mat("Sign_OakWood", (0.42, 0.26, 0.14), roughness=0.68, metallic=0.04)
    plank = make_mat("Sign_PlankLight", (0.58, 0.40, 0.22), roughness=0.62, metallic=0.04)
    iron = make_mat("Sign_WroughtIron", (0.16, 0.18, 0.22), roughness=0.38, metallic=0.86)
    lantern = make_mat("Sign_LanternGlow", (1.0, 0.80, 0.34), roughness=0.10, metallic=0.08, emission_srgb=(1.0, 0.78, 0.28), emission_strength=5.0)

    objs = []
    # Stone Cobble Pedestal Base
    objs.append(add_prim("cyl", "Sign_Base1", stone, loc=(0, 0, 0.14), vertices=8, radius=0.46, depth=0.28))
    objs.append(add_prim("cyl", "Sign_Base2", stone, loc=(0, 0, 0.36), vertices=8, radius=0.30, depth=0.22))
    # Main Timber Post (height ~ 3.05m)
    objs.append(add_prim("cyl", "Sign_Post", wood, loc=(0, 0, 1.65), vertices=8, radius=0.11, depth=2.70))
    objs.append(add_prim("cone", "Sign_PostCap", iron, loc=(0, 0, 3.08), vertices=8, radius1=0.15, radius2=0.02, depth=0.20))
    for iz in (0.65, 1.75, 2.55):
        objs.append(add_prim("torus", f"Sign_IronBand_{iz:.2f}", iron, loc=(0, 0, iz), major_radius=0.118, minor_radius=0.018, major_segments=14, minor_segments=6))

    # 3 Directional Arrow Signboards radiating cleanly at different heights/angles
    for idx, (z_h, yaw_deg) in enumerate([(2.15, 18.0), (1.88, -145.0), (1.60, 110.0)]):
        ang = math.radians(yaw_deg)
        dx, dy = math.cos(ang), math.sin(ang)
        objs.append(add_prim("cube", f"Sign_Board_{idx}", plank, loc=(dx * 0.42, dy * 0.42, z_h), rot=(0, 0, ang), scale=(0.42, 0.032, 0.105)))
        objs.append(add_prim("cone", f"Sign_ArrowTip_{idx}", wood, loc=(dx * 0.90, dy * 0.90, z_h), rot=(0, math.radians(90), ang), vertices=4, radius1=0.135, radius2=0.01, depth=0.20))

    # Wrought-Iron Hanging Arm + Glowing Hexagonal Lantern
    objs.append(add_prim("cube", "Sign_BracketArm", iron, loc=(0.36, 0.0, 2.74), scale=(0.36, 0.025, 0.028)))
    objs.append(add_prim("cube", "Sign_BracketBrace", iron, loc=(0.22, 0.0, 2.56), rot=(0, math.radians(-42), 0), scale=(0.26, 0.020, 0.020)))
    objs.append(add_prim("cyl", "Sign_Chain", iron, loc=(0.66, 0.0, 2.60), vertices=8, radius=0.014, depth=0.24))
    objs.append(add_prim("cone", "Sign_LanternRoof", iron, loc=(0.66, 0.0, 2.44), vertices=6, radius1=0.18, radius2=0.02, depth=0.14))
    objs.append(add_prim("cyl", "Sign_LanternGlass", lantern, loc=(0.66, 0.0, 2.24), vertices=6, radius=0.135, depth=0.28))
    objs.append(add_prim("cyl", "Sign_LanternBase", iron, loc=(0.66, 0.0, 2.08), vertices=6, radius=0.15, depth=0.06))

    return objs


def export_part_glb(objs, out_path, ao_name, ao_size=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.45,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[ROUND19] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(out_png):
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("Round19PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.09, 0.16, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object
    fl.data.materials.append(make_mat("StudioFloor", (0.12, 0.16, 0.22), roughness=0.46, metallic=0.14))

    for name, loc, rot, energy, col in [
        ("KeyLight", (4.5, -8.5, 6.5), (math.radians(52), 0, math.radians(24)), 1400.0, (1.0, 0.96, 0.88)),
        ("FillLight", (-6.0, -5.5, 4.5), (math.radians(62), 0, math.radians(-42)), 620.0, (0.72, 0.88, 1.0)),
        ("RimLight", (0.0, 6.5, 5.5), (math.radians(55), 0, math.radians(180)), 900.0, (0.60, 0.86, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 3.5
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -7.8, 2.2))
    direction = Vector((0.0, 0.0, 1.25)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[ROUND19] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    axe_objs = build_mythic_axe()
    export_part_glb(axe_objs, os.path.join(OUT_DIR, "weapon_mythic_axe.glb"), "MythicAxe_AO", ao_size=512)

    staff_objs = build_mythic_staff()
    export_part_glb(staff_objs, os.path.join(OUT_DIR, "weapon_mythic_staff.glb"), "MythicStaff_AO", ao_size=512)

    sniper_objs = build_mythic_sniper()
    export_part_glb(sniper_objs, os.path.join(OUT_DIR, "weapon_mythic_sniper.glb"), "MythicSniper_AO", ao_size=512)

    bow_objs = build_mythic_bow()
    export_part_glb(bow_objs, os.path.join(OUT_DIR, "weapon_mythic_bow.glb"), "MythicBow_AO", ao_size=512)

    crown_objs = build_king_bounty_crown()
    export_part_glb(crown_objs, os.path.join(OUT_DIR, "king_bounty_crown.glb"), "KingCrown_AO", ao_size=512)

    sign_objs = build_poi_signpost_lantern()
    export_part_glb(sign_objs, os.path.join(OUT_DIR, "poi_signpost_lantern.glb"), "SignpostLantern_AO", ao_size=512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[ROUND19] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        # Arrange all 6 assets cleanly side-by-side using Empty rigs
        placements = [
            ("RigAxe", axe_objs, (-2.6, 0.0, 0.55), (0.0, 0.0, 0.0), 1.0),
            ("RigStaff", staff_objs, (-1.55, 0.0, 0.55), (0.0, 0.0, 0.0), 1.0),
            ("RigSniper", sniper_objs, (-0.35, 0.0, 1.05), (math.radians(32), 0.0, math.radians(-85)), 1.05),
            ("RigBow", bow_objs, (0.75, 0.0, 1.05), (0.0, 0.0, math.radians(82)), 1.0),
            ("RigCrown", crown_objs, (1.65, 0.0, 0.72), (math.radians(12), 0.0, 0.0), 1.45),
            ("RigSign", sign_objs, (2.75, 0.0, 0.0), (0.0, 0.0, math.radians(-22)), 0.78),
        ]
        for rname, grp, loc, rot, sc in placements:
            rig = bpy.data.objects.new(rname, None)
            link_obj(rig)
            for o in grp:
                o.parent = rig
            rig.location = loc
            rig.rotation_euler = rot
            rig.scale = (sc, sc, sc)
        render_optix_preview(os.path.join(PREVIEW_DIR, "round19_assets_preview.png"))


if __name__ == "__main__":
    main()
