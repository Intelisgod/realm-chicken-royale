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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round24_assets.blend")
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
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_gem(name, mat, center, rx=0.05, ry=0.05, rz=0.08, sides=6, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    ring = []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        ring.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], v_top))
        bm.faces.new((ring[ni], ring[i], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = center
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    return obj


def build_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_r = len(bm_rings)
    n_s = len(bm_rings[0])
    for i in range(n_r - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    if closed_caps and n_r >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_tapered_spike(name, mat, pts, radii, n_seg=8):
    rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up_ref = Vector((0.0, 1.0, 0.0)) if abs(tang.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        side = tang.cross(up_ref).normalized()
        up2 = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = 2.0 * math.pi * s / n_seg
            ring.append(p + side * (math.cos(a) * rad) + up2 * (math.sin(a) * rad * 0.85))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


# ---------------------------------------------------------------------------
# 1. CUTE PASTEL BUNNY EARS HEADBAND (10th Chicken Hat — chicken_hat_bunny_ears.glb)
#    Anchored at chicken head crown cz = 0.945 (+Y forward toward beak)
# ---------------------------------------------------------------------------
def build_chicken_bunny_ears():
    plush_white = make_mat("Bunny_PlushIvory", (0.99, 0.97, 0.98), roughness=0.58, metallic=0.02)
    inner_pink = make_mat("Bunny_SakuraPink", (1.0, 0.62, 0.78), roughness=0.45, metallic=0.02)
    ribbon = make_mat("Bunny_RoseRibbon", (0.94, 0.28, 0.56), roughness=0.36, metallic=0.10)
    gold = make_mat("Bunny_StarGold", (1.0, 0.82, 0.26), roughness=0.20, metallic=0.92, coat=0.25)

    parts = []
    cz = 0.948
    # Cozy sakura-ribbon headband hugging chicken crown
    parts.append(add_prim("torus", "Bunny_RibbonBand", ribbon, loc=(0.0, 0.0, cz + 0.025), major_radius=0.238, minor_radius=0.032))
    # Cute bow knot facing front (+Y) with golden heart/star button!
    parts.append(add_prim("sphere", "Bunny_BowLeft", ribbon, loc=(-0.068, 0.242, cz + 0.042), rot=(0.0, 0.0, math.radians(-18.0)), scale=(0.075, 0.032, 0.046), segments=12, ring_count=8))
    parts.append(add_prim("sphere", "Bunny_BowRight", ribbon, loc=(0.068, 0.242, cz + 0.042), rot=(0.0, 0.0, math.radians(18.0)), scale=(0.075, 0.032, 0.046), segments=12, ring_count=8))
    parts.append(build_faceted_gem("Bunny_BowGem", gold, (0.0, 0.264, cz + 0.042), rx=0.032, ry=0.022, rz=0.036, sides=6))

    # Left upright plush bunny ear + Right cute playfully bent bunny ear!
    # Left Ear (standing perkily up)
    parts.append(add_prim("sphere", "Bunny_EarOuter_L", plush_white, loc=(-0.125, -0.01, cz + 0.255), rot=(math.radians(-6.0), math.radians(-12.0), 0.0), scale=(0.088, 0.052, 0.245), segments=16, ring_count=10))
    parts.append(add_prim("sphere", "Bunny_EarInner_L", inner_pink, loc=(-0.122, 0.026, cz + 0.250), rot=(math.radians(-6.0), math.radians(-12.0), 0.0), scale=(0.054, 0.026, 0.185), segments=14, ring_count=8))

    # Right Ear (adorable cute floppy fold at top!)
    parts.append(add_prim("sphere", "Bunny_EarBase_R", plush_white, loc=(0.120, -0.01, cz + 0.180), rot=(math.radians(-4.0), math.radians(14.0), 0.0), scale=(0.086, 0.052, 0.155), segments=16, ring_count=10))
    parts.append(add_prim("sphere", "Bunny_EarFold_R", plush_white, loc=(0.185, 0.055, cz + 0.285), rot=(math.radians(48.0), math.radians(34.0), 0.0), scale=(0.082, 0.046, 0.135), segments=14, ring_count=8))
    parts.append(add_prim("sphere", "Bunny_EarInner_R", inner_pink, loc=(0.124, 0.024, cz + 0.178), rot=(math.radians(-4.0), math.radians(14.0), 0.0), scale=(0.050, 0.024, 0.115), segments=12, ring_count=8))

    return parts


# ---------------------------------------------------------------------------
# 2. GLACIAL CRYSTAL FROST DIADEM (7th Hero Headgear — acc_head_frost_diadem.glb)
#    Origin at head crown (0,0,0), front brow = -Y in Blender (+Z in Godot)
# ---------------------------------------------------------------------------
def build_hero_frost_diadem():
    silver = make_mat("Frost_GlacierSilver", (0.88, 0.94, 1.0), roughness=0.16, metallic=0.94, coat=0.35)
    ice_blue = make_mat("Frost_CrystalIce", (0.38, 0.88, 1.0), roughness=0.06, metallic=0.14, emission_srgb=(0.28, 0.86, 1.0), emission_strength=3.6, coat=0.75)
    ice_core = make_mat("Frost_DeepSapphire", (0.16, 0.56, 1.0), roughness=0.08, metallic=0.22, emission_srgb=(0.18, 0.62, 1.0), emission_strength=2.8, coat=0.65)

    parts = []
    # Delicate silver filigree brow circlet wrapping forehead & temples
    rx = 0.130
    ry = 0.126
    arc_pts = []
    for i in range(25):
        ang = math.radians(-122.0 + 244.0 * (i / 24.0))
        ff = max(0.0, math.cos(ang))
        arc_pts.append((math.sin(ang) * rx, -math.cos(ang) * ry, 0.008 + 0.016 * (ff ** 2)))
    parts.append(build_tapered_spike("FrostDiadem_MainBand", silver, arc_pts, [0.009 + 0.004 * max(0.0, math.cos(math.radians(-122.0 + 244.0 * (i / 24.0)))) for i in range(25)], n_seg=8))

    # Secondary upper wavy frost tiara wire
    up_pts = []
    for i in range(21):
        ang = math.radians(-96.0 + 192.0 * (i / 20.0))
        ff = max(0.0, math.cos(ang))
        up_pts.append((math.sin(ang) * (rx + 0.004), -math.cos(ang) * (ry + 0.004), 0.024 + 0.046 * (ff ** 2.2)))
    parts.append(build_tapered_spike("FrostDiadem_UpperArch", silver, up_pts, [0.0055] * len(up_pts), n_seg=6))

    # 7 dramatic sculpted icicle-crystal spires fanning like an Ice Monarch crown!
    spire_specs = [
        (0.0, 0.132, 0.024, ice_blue),
        (-22.0, 0.098, 0.018, ice_core),
        (22.0, 0.098, 0.018, ice_core),
        (-46.0, 0.076, 0.015, ice_blue),
        (46.0, 0.076, 0.015, ice_blue),
        (-74.0, 0.058, 0.013, ice_core),
        (74.0, 0.058, 0.013, ice_core),
    ]
    for idx, (deg, height, rad, mat) in enumerate(spire_specs):
        a = math.radians(deg)
        sx = math.sin(a) * (rx + 0.005)
        sy = -math.cos(a) * (ry + 0.005)
        tilt_x = math.sin(a) * 0.22
        tilt_y = -math.cos(a) * 0.18
        parts.append(build_faceted_gem(
            f"FrostSpire_{idx}",
            mat,
            (sx + tilt_x * 0.04, sy + tilt_y * 0.04, 0.026 + height * 0.55),
            rx=rad,
            ry=rad * 0.72,
            rz=height * 0.62,
            sides=6,
            rot_euler=(math.radians(-10.0 * math.cos(a)), math.radians(12.0 * math.sin(a)), 0.0),
        ))
    # Central brow diamond bezel & sparkling frost jewel
    parts.append(build_faceted_gem("FrostCenterBezel", silver, (0.0, -(ry + 0.012), 0.036), rx=0.026, ry=0.012, rz=0.040, sides=6))
    parts.append(build_faceted_gem("FrostCenterGem", ice_blue, (0.0, -(ry + 0.018), 0.036), rx=0.018, ry=0.012, rz=0.030, sides=6))
    return parts


# ---------------------------------------------------------------------------
# 3. ROYAL ADVENTURER PAVILION TENT (World Camp Prop — fantasy_adventurer_tent.glb)
#    Grounded at Z=0, radius ~2.05m, height ~3.45m
# ---------------------------------------------------------------------------
def build_adventurer_tent():
    crimson = make_mat("Tent_RoyalCrimson", (0.76, 0.16, 0.22), roughness=0.64, metallic=0.04)
    cream = make_mat("Tent_WarmCanvas", (0.94, 0.88, 0.74), roughness=0.72, metallic=0.02)
    wood = make_mat("Tent_OakPoles", (0.36, 0.22, 0.12), roughness=0.70, metallic=0.04)
    gold = make_mat("Tent_SpireGold", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.90)
    lantern = make_mat("Tent_LanternGlow", (1.0, 0.78, 0.28), roughness=0.12, metallic=0.10, emission_srgb=(1.0, 0.74, 0.22), emission_strength=4.2)

    parts = []
    # Main octagonal canvas tent walls + alternating crimson/cream royal pavilion roof wedges
    parts.append(add_prim("cyl", "Tent_LowerCanvas", cream, loc=(0, 0, 0.85), vertices=8, radius=1.92, depth=1.70))
    parts.append(add_prim("cyl", "Tent_LowerCrimsonTrim", crimson, loc=(0, 0, 0.14), vertices=8, radius=1.96, depth=0.28))
    parts.append(add_prim("cyl", "Tent_EaveTrim", gold, loc=(0, 0, 1.72), vertices=8, radius=2.04, depth=0.14))
    # Tall steep fantasy pavilion cone roof
    parts.append(add_prim("cone", "Tent_RoofMain", crimson, loc=(0, 0, 2.52), vertices=8, radius1=2.12, radius2=0.10, depth=1.64))
    # 8 alternating cream & gold roof ridge ribs running cleanly flush from eaves to apex!
    for i in range(8):
        a = i * math.pi * 0.25 + math.pi * 0.125
        rib_mat = cream if (i % 2 == 0) else gold
        r_pts = [
            (math.cos(a) * 2.10, math.sin(a) * 2.10, 1.72),
            (math.cos(a) * 1.12, math.sin(a) * 1.12, 2.54),
            (math.cos(a) * 0.12, math.sin(a) * 0.12, 3.34),
        ]
        parts.append(build_tapered_spike(f"Tent_RoofRib_{i}", rib_mat, r_pts, [0.065, 0.052, 0.024], n_seg=6))
    # Center timber ridge mast, golden finial ball & waving crimson pennant flag
    parts.append(add_prim("cyl", "Tent_CenterMast", wood, loc=(0, 0, 1.95), vertices=10, radius=0.075, depth=3.90))
    parts.append(add_prim("sphere", "Tent_FinialGold", gold, loc=(0, 0, 3.88), scale=(0.14, 0.14, 0.14), segments=12, ring_count=8))
    parts.append(add_prim("cube", "Tent_PennantFlag", crimson, loc=(0.45, 0.0, 3.62), scale=(0.86, 0.03, 0.28)))

    # Cozy timber entrance awning frame + glowing hanging entrance lantern facing -Y
    for sx in (-0.76, 0.76):
        parts.append(add_prim("cyl", f"Tent_DoorPost_{sx}", wood, loc=(sx, -1.96, 0.92), vertices=8, radius=0.065, depth=1.84))
    parts.append(add_prim("cube", "Tent_DoorBeam", wood, loc=(0.0, -1.96, 1.82), scale=(1.72, 0.12, 0.12)))
    parts.append(add_prim("cube", "Tent_DoorCurtainL", crimson, loc=(-0.58, -1.86, 0.92), rot=(0, 0, math.radians(12.0)), scale=(0.48, 0.08, 1.66)))
    parts.append(add_prim("cube", "Tent_DoorCurtainR", crimson, loc=(0.58, -1.86, 0.92), rot=(0, 0, math.radians(-12.0)), scale=(0.48, 0.08, 1.66)))
    parts.append(add_prim("cyl", "Tent_LanternBulb", lantern, loc=(0.0, -2.08, 1.56), vertices=8, radius=0.11, depth=0.22))
    parts.append(add_prim("cone", "Tent_LanternCap", gold, loc=(0.0, -2.08, 1.72), vertices=8, radius1=0.15, radius2=0.03, depth=0.10))

    return parts


# ---------------------------------------------------------------------------
# 4. FANTASY WINDMILL TOWER + SEPARATE ROTATING SAIL HUB (fantasy_windmill_tower.glb)
#    Grounded at Z=0, tower height ~8.2m; sails parented under named node 'WindmillSails' so Godot spins them!
# ---------------------------------------------------------------------------
def build_windmill_tower():
    stone = make_mat("Mill_WarmStone", (0.62, 0.60, 0.56), roughness=0.78, metallic=0.04)
    plaster = make_mat("Mill_CreamPlaster", (0.90, 0.86, 0.76), roughness=0.72, metallic=0.02)
    timber = make_mat("Mill_DarkTimber", (0.34, 0.21, 0.12), roughness=0.68, metallic=0.04)
    slate = make_mat("Mill_RoyalBlueRoof", (0.18, 0.34, 0.56), roughness=0.52, metallic=0.12)
    sail_cloth = make_mat("Mill_SailLinen", (0.96, 0.92, 0.80), roughness=0.66, metallic=0.02)
    win_glow = make_mat("Mill_WindowGlow", (1.0, 0.82, 0.34), roughness=0.12, metallic=0.08, emission_srgb=(1.0, 0.78, 0.28), emission_strength=3.6)

    tower_parts = []
    # Sturdy tapered medieval stone base + cream plaster upper story + timber framing
    tower_parts.append(add_prim("cyl", "Mill_StoneBase", stone, loc=(0, 0, 1.55), vertices=10, radius=2.35, depth=3.10))
    tower_parts.append(add_prim("cyl", "Mill_PlasterUpper", plaster, loc=(0, 0, 4.45), vertices=10, radius=1.92, depth=2.85))
    tower_parts.append(add_prim("torus", "Mill_MidTimberRing", timber, loc=(0, 0, 3.05), major_radius=2.15, minor_radius=0.16))
    tower_parts.append(add_prim("torus", "Mill_TopTimberRing", timber, loc=(0, 0, 5.82), major_radius=1.98, minor_radius=0.14))
    # Steep conical blue-slate windmill roof cap + weathervane spire
    tower_parts.append(add_prim("cone", "Mill_SlateRoof", slate, loc=(0, 0, 7.18), vertices=10, radius1=2.32, radius2=0.14, depth=2.68))
    tower_parts.append(add_prim("cyl", "Mill_SpireFinial", timber, loc=(0, 0, 8.75), vertices=8, radius=0.08, depth=0.75))

    # Warm glowing arched oak door & 3 cozy lit windows
    tower_parts.append(add_prim("cube", "Mill_DoorFrame", timber, loc=(0.0, -2.30, 1.05), scale=(1.15, 0.24, 2.05)))
    tower_parts.append(add_prim("cube", "Mill_DoorWarmGlow", win_glow, loc=(0.0, -2.38, 1.38), scale=(0.42, 0.08, 0.42)))
    for ang_deg in (-55.0, 55.0, 180.0):
        a = math.radians(ang_deg)
        wx = math.sin(a) * 1.92
        wy = -math.cos(a) * 1.92
        tower_parts.append(add_prim("cube", f"Mill_WinFrame_{int(ang_deg)}", timber, loc=(wx, wy, 4.45), rot=(0, 0, a), scale=(0.68, 0.16, 0.88)))
        tower_parts.append(add_prim("cube", f"Mill_WinGlow_{int(ang_deg)}", win_glow, loc=(math.sin(a) * 1.98, -math.cos(a) * 1.98, 4.45), rot=(0, 0, a), scale=(0.48, 0.08, 0.66)))

    # Projecting axle housing protruding at front (-Y) at height Z = 5.45
    tower_parts.append(add_prim("cyl", "Mill_AxleMount", timber, loc=(0.0, -2.08, 5.45), rot=(math.radians(90.0), 0.0, 0.0), vertices=10, radius=0.34, depth=0.85))

    # Join tower parts into WindmillTowerMesh
    bpy.ops.object.select_all(action="DESELECT")
    for o in tower_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = tower_parts[0]
    bpy.ops.object.join()
    tower_joined = bpy.context.active_object
    tower_joined.name = "WindmillTowerMesh"

    # Build 4-blade Windmill Sails centered at local (0,0,0), then place at (0, -2.42, 5.45) so Godot can spin `WindmillSails` around local Y/Z!
    sail_parts = []
    sail_parts.append(add_prim("sphere", "Mill_HubCap", timber, loc=(0, 0, 0), scale=(0.34, 0.34, 0.34), segments=12, ring_count=8))
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        # Spar extending 3.45m radially in X-Z plane!
        sx = math.cos(ang) * 1.75
        sz = math.sin(ang) * 1.75
        sail_parts.append(add_prim("cube", f"Mill_Spar_{k}", timber, loc=(sx, 0.0, sz), rot=(0.0, -ang, 0.0), scale=(3.45, 0.12, 0.12)))
        # Linen sail lattice panel slightly pitched beside each spar
        px = math.cos(ang) * 2.08 - math.sin(ang) * 0.36
        pz = math.sin(ang) * 2.08 + math.cos(ang) * 0.36
        sail_parts.append(add_prim("cube", f"Mill_SailCloth_{k}", sail_cloth, loc=(px, -0.06, pz), rot=(math.radians(10.0), -ang, 0.0), scale=(2.55, 0.05, 0.68)))

    bpy.ops.object.select_all(action="DESELECT")
    for o in sail_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = sail_parts[0]
    bpy.ops.object.join()
    sails_joined = bpy.context.active_object
    sails_joined.name = "WindmillSails"
    sails_joined.location = (0.0, -2.44, 5.45)

    return [tower_joined, sails_joined]


def bake_and_export_objs(objs, glb_path, ao_name, res=512, join_all=True):
    if join_all and len(objs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        export_list = [bpy.context.active_object]
        export_list[0].name = ao_name
    else:
        export_list = list(objs)

    for obj in export_list:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")

    gpu_utils.bake_ao_and_wire_gltf(export_list, img_name=ao_name, size=res, samples=16, multiply_into_albedo=False)

    bpy.ops.object.select_all(action="DESELECT")
    for o in export_list:
        o.select_set(True)
    bpy.context.view_layer.objects.active = export_list[0]
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return export_list


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

    # 1. Cute Pastel Bunny Ears (Chicken Hat #10)
    bn = bake_and_export_objs(build_chicken_bunny_ears(), os.path.join(OUT_DIR, "chicken_hat_bunny_ears.glb"), "ChickenBunnyEars", res=512, join_all=True)[0]
    bn.location = (-5.5, 0.0, 0.0)

    # 2. Glacial Crystal Frost Diadem (Hero Headgear #7)
    fr = bake_and_export_objs(build_hero_frost_diadem(), os.path.join(OUT_DIR, "acc_head_frost_diadem.glb"), "FrostMonarchDiadem", res=512, join_all=True)[0]
    fr.location = (-3.2, 0.0, 1.5)

    # 3. Royal Adventurer Pavilion Tent
    tn = bake_and_export_objs(build_adventurer_tent(), os.path.join(OUT_DIR, "fantasy_adventurer_tent.glb"), "RoyalAdventurerTent", res=512, join_all=True)[0]
    tn.location = (-0.2, 0.0, 0.0)

    # 4. Fantasy Windmill Tower + Separate Spinning Sails Node!
    wm_list = bake_and_export_objs(build_windmill_tower(), os.path.join(OUT_DIR, "fantasy_windmill_tower.glb"), "FantasyWindmillTower", res=512, join_all=False)
    for wo in wm_list:
        wo.location.x += 5.2

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED BLEND: {BLEND_OUT} ({os.path.getsize(BLEND_OUT)} bytes)")

    # Quick studio preview render of all 4 Round 24 OptiX assets
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.cycles.samples = 32
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.06, 0.09, 0.16, 1.0)
        bg.inputs[1].default_value = 0.9

    for l_name, l_loc, l_rot, l_eng, l_col in [
        ("KeyLight", (-5.0, -10.0, 9.0), (math.radians(52), 0, math.radians(-24)), 520.0, (1.0, 0.95, 0.88)),
        ("FillLight", (8.0, -8.0, 6.0), (math.radians(65), 0, math.radians(45)), 240.0, (0.65, 0.84, 1.0)),
        ("RimLight", (0.5, 9.0, 7.5), (math.radians(-55), 0, math.radians(180)), 320.0, (0.48, 0.88, 1.0)),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 5.0
        ldata.color = l_col
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    bn.scale = (2.8, 2.8, 2.8)
    bn.location = (-5.8, -0.5, -1.6)
    bn.rotation_euler = (0.0, 0.0, math.pi)
    fr.scale = (4.5, 4.5, 4.5)
    fr.location = (-3.4, -0.5, 1.6)
    tn.location = (-0.2, 0.0, 0.0)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (0.0, -17.5, 5.2)
    direction = Vector((0.2, 0.0, 3.2)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    prev_path = os.path.join(PREVIEW_DIR, "round24_assets_preview.png")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED PREVIEW: {prev_path}")


if __name__ == "__main__":
    main()
