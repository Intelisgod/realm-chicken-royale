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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round21_assets.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.42, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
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


def build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = []
    for ring in rings:
        bm_rings.append([bm.verts.new(Vector(p)) for p in ring])
    n_r = len(bm_rings)
    n_s = len(bm_rings[0])
    for i in range(n_r - 1):
        r0 = bm_rings[i]
        r1 = bm_rings[i + 1]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    if cyclic_u and n_r > 2:
        r0 = bm_rings[-1]
        r1 = bm_rings[0]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    elif closed_caps and n_r >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_gem(name, mat, center, rx=0.04, ry=0.04, rz=0.07, sides=6, rot_euler=(0.0, 0.0, 0.0)):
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
            rx_s = rad * (1.28 if s in (0, n_seg // 2) else 0.72)
            ry_s = rad * 0.65
            ring.append(p + side * (math.cos(a) * rx_s) + up2 * (math.sin(a) * ry_s))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False)


# ---------------------------------------------------------------------------
# 1. STARLIGHT WITCH HAT (Hero Headgear #4 — acc_head_witch_hat.glb)
#    Origin at head crown (0,0,0), front brow = -Y in Blender (+Z in Godot)
# ---------------------------------------------------------------------------
def build_hero_witch_hat():
    velvet = make_mat("Witch_StarVelvet", (0.14, 0.10, 0.34), roughness=0.58, metallic=0.05)
    ribbon = make_mat("Witch_AmethystRibbon", (0.48, 0.16, 0.72), roughness=0.40, metallic=0.12)
    gold = make_mat("Witch_StarGold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.92, coat=0.25)
    star_glow = make_mat("Witch_StarGem", (0.36, 0.94, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.32, 0.92, 1.0), emission_strength=4.2)
    moon_glow = make_mat("Witch_MoonGold", (1.0, 0.86, 0.34), roughness=0.14, metallic=0.75, emission_srgb=(1.0, 0.82, 0.24), emission_strength=2.6)

    parts = []
    # Sweeping wavy wide brim perched slightly high so cute face/bangs stay completely clear
    n_u = 36
    brim_rings = []
    radii_profile = [
        (0.118, 0.048, 0.012),
        (0.165, 0.044, 0.014),
        (0.245, 0.036, 0.012),
        (0.325, 0.052, 0.008),
        (0.352, 0.066, 0.004),
    ]
    # Build smooth thick brim by sweeping top and bottom surfaces in bmesh
    mesh = bpy.data.meshes.new("WitchBrim_Mesh")
    brim_obj = bpy.data.objects.new("WitchBrim", mesh)
    link_obj(brim_obj)
    bm = bmesh.new()
    top_grid = []
    bot_grid = []
    for r_rad, z_base, half_t in radii_profile:
        t_row = []
        b_row = []
        for i in range(n_u):
            a = 2.0 * math.pi * i / n_u
            # Gentle front lift (-Y) so face is bright & framed, slight playful wave on sides
            front_lift = 0.022 * max(0.0, -math.sin(a)) * ((r_rad - 0.118) / 0.234)
            wave = 0.016 * math.cos(2.0 * a + 0.3) * ((r_rad - 0.118) / 0.234)
            rx = r_rad * 1.04
            ry = r_rad * 1.08
            x = math.cos(a) * rx
            y = math.sin(a) * ry + 0.018
            z = z_base + front_lift + wave
            t_row.append(bm.verts.new((x, y, z + half_t)))
            b_row.append(bm.verts.new((x, y, z - half_t)))
        top_grid.append(t_row)
        bot_grid.append(b_row)
    for ri in range(len(radii_profile) - 1):
        for i in range(n_u):
            ni = (i + 1) % n_u
            bm.faces.new((top_grid[ri][i], top_grid[ri + 1][i], top_grid[ri + 1][ni], top_grid[ri][ni]))
            bm.faces.new((bot_grid[ri][ni], bot_grid[ri + 1][ni], bot_grid[ri + 1][i], bot_grid[ri][i]))
    # Stitch outer & inner edges
    for i in range(n_u):
        ni = (i + 1) % n_u
        bm.faces.new((top_grid[-1][i], bot_grid[-1][i], bot_grid[-1][ni], top_grid[-1][ni]))
        bm.faces.new((bot_grid[0][i], top_grid[0][i], top_grid[0][ni], bot_grid[0][ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    brim_obj.data.materials.append(velvet)
    set_smooth(brim_obj)
    parts.append(brim_obj)

    # Gold outer brim trim wire
    trim_rings = []
    for i in range(n_u):
        a = 2.0 * math.pi * i / n_u
        r_rad = 0.354
        front_lift = 0.022 * max(0.0, -math.sin(a))
        wave = 0.016 * math.cos(2.0 * a + 0.3)
        cx = math.cos(a) * r_rad * 1.04
        cy = math.sin(a) * r_rad * 1.08 + 0.018
        cz = 0.066 + front_lift + wave
        rad_v = Vector((math.cos(a), math.sin(a), 0.0)).normalized()
        up_v = Vector((0.0, 0.0, 1.0))
        trim_rings.append([
            Vector((cx, cy, cz)) + rad_v * (math.cos(k * math.pi / 4.0) * 0.0085) + up_v * (math.sin(k * math.pi / 4.0) * 0.0085)
            for k in range(8)
        ])
    parts.append(build_loft_tube("WitchBrimGoldTrim", gold, trim_rings, closed_caps=False, cyclic_u=True))

    # Tall curved witch cone with cute crinkled fairytale bend toward back-right (+Y, +X)
    cone_spine = [
        (0.000, 0.015, 0.050, 0.132),
        (0.000, 0.020, 0.110, 0.120),
        (0.005, 0.032, 0.185, 0.098),
        (0.018, 0.052, 0.260, 0.072),
        (0.042, 0.088, 0.335, 0.048),
        (0.076, 0.138, 0.388, 0.026),
        (0.112, 0.190, 0.372, 0.011),
        (0.128, 0.212, 0.345, 0.003),
    ]
    cone_rings = []
    n_seg = 24
    for idx, (cx, cy, cz, rad) in enumerate(cone_spine):
        p = Vector((cx, cy, cz))
        if idx == 0:
            tang = (Vector(cone_spine[1][:3]) - p).normalized()
        elif idx == len(cone_spine) - 1:
            tang = (p - Vector(cone_spine[idx - 1][:3])).normalized()
        else:
            tang = (Vector(cone_spine[idx + 1][:3]) - Vector(cone_spine[idx - 1][:3])).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(tang.x) < 0.85 else Vector((0.0, 1.0, 0.0))
        side = tang.cross(ref).normalized()
        up2 = side.cross(tang).normalized()
        # Subtle organic crinkle ripple along mid-cone
        crinkle = 1.0 + (0.045 if idx == 2 else (-0.035 if idx == 3 else 0.0))
        ring = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            ring.append(p + side * (math.cos(ang) * rad * crinkle) + up2 * (math.sin(ang) * rad * 1.04))
        cone_rings.append(ring)
    parts.append(build_loft_tube("WitchConeCrown", velvet, cone_rings, closed_caps=True))

    # Amethyst satin ribbon sash hugging cone base + ornate gold buckle facing front (-Y)
    parts.append(add_prim("cyl", "WitchRibbonBand", ribbon, loc=(0.0, 0.017, 0.082), vertices=28, radius=0.134, depth=0.056))
    parts.append(add_prim("torus", "WitchRibbonRimBot", gold, loc=(0.0, 0.017, 0.056), major_radius=0.135, minor_radius=0.006))
    parts.append(add_prim("torus", "WitchRibbonRimTop", gold, loc=(0.0, 0.017, 0.108), major_radius=0.128, minor_radius=0.006))
    # Front buckle frame (-Y)
    parts.append(add_prim("cube", "WitchBuckleFrame", gold, loc=(0.0, -0.118, 0.082), scale=(0.072, 0.018, 0.064)))
    parts.append(build_faceted_gem("WitchBuckleGem", star_glow, (0.0, -0.129, 0.082), rx=0.022, ry=0.012, rz=0.026, sides=6))

    # Glowing golden star charms around the cone + hanging crescent moon gem from cone tip
    for s_loc in [(-0.086, -0.058, 0.155), (0.078, -0.042, 0.215), (-0.042, 0.082, 0.270)]:
        parts.append(build_faceted_gem(f"WitchStarCharm_{len(parts)}", star_glow, s_loc, rx=0.014, ry=0.014, rz=0.020, sides=5))
    # Tiny golden pendant charm dangling beneath hooked tip
    parts.append(add_prim("cyl", "WitchTipChain", gold, loc=(0.128, 0.212, 0.315), vertices=8, radius=0.003, depth=0.058))
    parts.append(build_faceted_gem("WitchTipStar", moon_glow, (0.128, 0.212, 0.278), rx=0.024, ry=0.024, rz=0.032, sides=5))

    return parts


# ---------------------------------------------------------------------------
# 2. CELESTIAL VALKYRIE CIRCLET-HELM (Hero Headgear #5 — acc_head_celestial_helm.glb)
#    Open-faced stylized winged paladin crown-helm; keeps face & ponytail 100% clear!
# ---------------------------------------------------------------------------
def build_hero_celestial_helm():
    pearl_armor = make_mat("Celestial_PearlSteel", (0.94, 0.96, 1.0), roughness=0.22, metallic=0.68, coat=0.35)
    cobalt = make_mat("Celestial_RoyalAzure", (0.16, 0.44, 0.92), roughness=0.28, metallic=0.52, coat=0.28)
    gold = make_mat("Celestial_SunGold", (1.0, 0.82, 0.26), roughness=0.18, metallic=0.94, coat=0.30)
    gem = make_mat("Celestial_HaloGem", (0.30, 0.96, 1.0), roughness=0.06, metallic=0.12, emission_srgb=(0.28, 0.94, 1.0), emission_strength=4.0)
    halo_glow = make_mat("Celestial_HaloRing", (1.0, 0.88, 0.42), roughness=0.12, metallic=0.65, emission_srgb=(1.0, 0.86, 0.34), emission_strength=3.4)

    parts = []
    # Sculpted open-back upper pearl-steel crown cap (wraps brow & crown, open behind for ponytail)
    rx = 0.132
    ry = 0.128
    brow_rings = []
    n_arc = 32
    for i in range(n_arc + 1):
        u = i / n_arc
        ang = math.radians(-124.0 + 248.0 * u)
        front_fac = max(0.0, math.cos(ang))
        cx = math.sin(ang) * rx
        cy = -math.cos(ang) * ry
        cz = 0.016 + 0.020 * math.sin(abs(ang) * 1.1) - 0.018 * (front_fac ** 2)
        h_half = 0.022 + 0.018 * (front_fac ** 2)
        thick = 0.008
        nx = math.sin(ang)
        ny = -math.cos(ang)
        r_in = Vector((cx - nx * thick, cy - ny * thick, cz))
        r_out = Vector((cx + nx * thick, cy + ny * thick, cz))
        brow_rings.append([
            r_out + Vector((0, 0, h_half)),
            r_in + Vector((0, 0, h_half * 0.9)),
            r_in + Vector((0, 0, -h_half * 0.9)),
            r_out + Vector((0, 0, -h_half)),
        ])
    parts.append(build_loft_tube("CelestialBrowGuard", pearl_armor, brow_rings, closed_caps=True))

    # Gold upper & lower filigree trim along brow guard
    for z_off, rad_t, nm in [(0.028, 0.006, "CelestialGoldTrimTop"), (-0.018, 0.0055, "CelestialGoldTrimBot")]:
        t_rings = []
        for i in range(29):
            ang = math.radians(-118.0 + 236.0 * (i / 28.0))
            ff = max(0.0, math.cos(ang))
            cx = math.sin(ang) * (rx + 0.006)
            cy = -math.cos(ang) * (ry + 0.006)
            cz = 0.016 + z_off + 0.018 * math.sin(abs(ang) * 1.1) - (0.016 if z_off < 0 else -0.024) * (ff ** 2)
            rad_v = Vector((math.sin(ang), -math.cos(ang), 0.0)).normalized()
            up_v = Vector((0.0, 0.0, 1.0))
            t_rings.append([
                Vector((cx, cy, cz)) + rad_v * (math.cos(k * math.pi / 4.0) * rad_t) + up_v * (math.sin(k * math.pi / 4.0) * rad_t)
                for k in range(8)
            ])
        parts.append(build_loft_tube(nm, gold, t_rings, closed_caps=True))

    # Central sculpted azure-and-gold fore-crest ridge sweeping cleanly over top center of head
    crest_pts = [
        (0.0, -0.132, 0.044),
        (0.0, -0.118, 0.112),
        (0.0, -0.058, 0.160),
        (0.0, 0.015, 0.168),
        (0.0, 0.075, 0.148),
    ]
    parts.append(build_tapered_spike("CelestialCenterCrest", cobalt, crest_pts, [0.016, 0.024, 0.026, 0.020, 0.008], n_seg=8))
    parts.append(build_tapered_spike(
        "CelestialCenterGoldRidge",
        gold,
        [(0.0, -0.136, 0.056), (0.0, -0.122, 0.124), (0.0, -0.058, 0.174), (0.0, 0.018, 0.180)],
        [0.008, 0.011, 0.010, 0.004],
        n_seg=6,
    ))

    # Dramatic triple-layered winged Valkyrie plumes sweeping up from Left & Right temples
    for sgn in (-1.0, 1.0):
        # Upper tall white-gold wing
        parts.append(build_tapered_spike(
            f"CelestialWingTop_{'R' if sgn > 0 else 'L'}",
            pearl_armor,
            [
                (sgn * 0.116, -0.052, 0.036),
                (sgn * 0.158, -0.018, 0.088),
                (sgn * 0.194, 0.036, 0.148),
                (sgn * 0.212, 0.098, 0.198),
                (sgn * 0.205, 0.145, 0.216),
            ],
            [0.016, 0.022, 0.019, 0.011, 0.0025],
            n_seg=8,
        ))
        # Mid golden wing feather
        parts.append(build_tapered_spike(
            f"CelestialWingMid_{'R' if sgn > 0 else 'L'}",
            gold,
            [
                (sgn * 0.122, -0.042, 0.022),
                (sgn * 0.166, 0.004, 0.062),
                (sgn * 0.196, 0.064, 0.106),
                (sgn * 0.194, 0.118, 0.126),
            ],
            [0.013, 0.016, 0.011, 0.002],
            n_seg=8,
        ))
        # Lower royal-azure cheek winglet
        parts.append(build_tapered_spike(
            f"CelestialCheekWing_{'R' if sgn > 0 else 'L'}",
            cobalt,
            [
                (sgn * 0.124, -0.046, 0.008),
                (sgn * 0.132, -0.058, -0.032),
                (sgn * 0.112, -0.072, -0.068),
            ],
            [0.014, 0.012, 0.003],
            n_seg=8,
        ))

    # Front sapphire celestial gem + floating glowing sun halo ring hovering gracefully above helm
    parts.append(build_faceted_gem("CelestialFrontBezel", gold, (0.0, -(ry + 0.010), 0.042), rx=0.026, ry=0.012, rz=0.042, sides=6))
    parts.append(build_faceted_gem("CelestialFrontGem", gem, (0.0, -(ry + 0.017), 0.042), rx=0.019, ry=0.012, rz=0.034, sides=6))
    parts.append(add_prim("torus", "CelestialSunHalo", halo_glow, loc=(0.0, 0.025, 0.215), rot=(math.radians(-14.0), 0.0, 0.0), major_radius=0.145, minor_radius=0.0075))
    return parts


# ---------------------------------------------------------------------------
# 3. VOLATILE ARCANE MANA BARREL (Interactive Exploding Prop — mana_crystal_barrel.glb)
#    Grounded at Z=0, total height ~1.38m, radius ~0.46m
# ---------------------------------------------------------------------------
def build_mana_crystal_barrel():
    oak = make_mat("Barrel_DarkOak", (0.34, 0.20, 0.11), roughness=0.68, metallic=0.04)
    iron = make_mat("Barrel_ForgedIron", (0.20, 0.22, 0.28), roughness=0.38, metallic=0.86)
    gold = make_mat("Barrel_WarnGold", (0.96, 0.72, 0.20), roughness=0.24, metallic=0.88)
    mana_cyan = make_mat("Barrel_ManaCyan", (0.22, 0.92, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.18, 0.90, 1.0), emission_strength=4.5, coat=0.6)
    mana_violet = make_mat("Barrel_ManaViolet", (0.76, 0.30, 1.0), roughness=0.10, metallic=0.12, emission_srgb=(0.74, 0.28, 1.0), emission_strength=3.8, coat=0.5)

    parts = []
    # Bulging stave barrel hull (smooth lofted 6-ring profile from Z=0.0 to Z=0.98)
    profile = [
        (0.00, 0.36),
        (0.18, 0.42),
        (0.46, 0.46),
        (0.76, 0.42),
        (0.96, 0.36),
    ]
    n_stave = 16
    hull_rings = []
    for z, rad in profile:
        ring = []
        for i in range(n_stave):
            a = 2.0 * math.pi * i / n_stave
            ring.append((math.cos(a) * rad, math.sin(a) * rad, z))
        hull_rings.append(ring)
    parts.append(build_loft_tube("ManaBarrel_OakBody", oak, hull_rings, closed_caps=True))

    # Recessed glowing arcane mana pool on top lip
    parts.append(add_prim("cyl", "ManaBarrel_TopPool", mana_cyan, loc=(0, 0, 0.955), vertices=18, radius=0.31, depth=0.04))
    parts.append(add_prim("torus", "ManaBarrel_TopRim", oak, loc=(0, 0, 0.965), major_radius=0.34, minor_radius=0.036))

    # 3 heavy forged iron hoops + warning rivets
    for hz, hrad in [(0.15, 0.425), (0.48, 0.468), (0.81, 0.425)]:
        parts.append(add_prim("cyl", f"ManaBarrel_Hoop_{int(hz*100)}", iron, loc=(0, 0, hz), vertices=24, radius=hrad, depth=0.075))

    # 4 glowing arcane hazard crystal plaques bolted to the center hoop (instant visual readability!)
    for i in range(4):
        a = i * math.pi * 0.5
        px = math.cos(a) * 0.478
        py = math.sin(a) * 0.478
        parts.append(add_prim("cube", f"ManaBarrel_Plaque_{i}", gold, loc=(px, py, 0.48), rot=(0, 0, a), scale=(0.04, 0.16, 0.16)))
        parts.append(build_faceted_gem(f"ManaBarrel_RuneGem_{i}", mana_cyan, (math.cos(a) * 0.502, math.sin(a) * 0.502, 0.48), rx=0.025, ry=0.055, rz=0.068, sides=6, rot_euler=(0, 0, a)))

    # Dramatic cluster of 6 faceted unstable mana crystals bursting from the barrel top!
    crystals = [
        ((0.00, 0.00, 1.18), (0.04, -0.05, 0.2), (0.11, 0.11, 0.30), mana_cyan),
        ((-0.14, 0.08, 1.11), (0.28, -0.34, 0.5), (0.085, 0.085, 0.24), mana_violet),
        ((0.15, 0.09, 1.12), (-0.24, 0.36, -0.3), (0.085, 0.085, 0.23), mana_cyan),
        ((0.02, -0.15, 1.09), (0.38, 0.10, 0.8), (0.078, 0.078, 0.20), mana_violet),
        ((-0.12, -0.11, 1.06), (0.34, -0.32, 1.1), (0.068, 0.068, 0.17), mana_cyan),
        ((0.13, -0.10, 1.07), (-0.30, 0.30, -0.9), (0.065, 0.065, 0.18), mana_violet),
    ]
    for idx, (loc, rot, (rx, ry, rz), mat) in enumerate(crystals):
        parts.append(build_faceted_gem(f"ManaCrystal_{idx}", mat, loc, rx=rx, ry=ry, rz=rz, sides=6, rot_euler=rot))

    return parts


# ---------------------------------------------------------------------------
# 4. EMERALD GALE WIND-BOOST GATE (Interactive Speed Arch — wind_boost_arch.glb)
#    Grounded at Z=0, clear central passage width ~3.8m (X in [-1.9, +1.9]), height ~4.45m
# ---------------------------------------------------------------------------
def build_wind_boost_arch():
    stone = make_mat("WindGate_IvoryStone", (0.64, 0.68, 0.66), roughness=0.74, metallic=0.05)
    moss = make_mat("WindGate_ForestMoss", (0.24, 0.48, 0.26), roughness=0.78, metallic=0.02)
    gold = make_mat("WindGate_ElvenGold", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.90, coat=0.22)
    emerald = make_mat("WindGate_EmeraldGlow", (0.20, 0.98, 0.62), roughness=0.08, metallic=0.10, emission_srgb=(0.18, 0.96, 0.58), emission_strength=4.2, coat=0.6)

    parts = []
    # Left & Right sculpted elven pillars (X = -2.25, +2.25) so mounted warhorses gallop through freely!
    for sgn in (-1.0, 1.0):
        px = sgn * 2.25
        tag = "R" if sgn > 0 else "L"
        parts.append(add_prim("cube", f"WindGate_Plinth_{tag}", stone, loc=(px, 0.0, 0.28), scale=(1.05, 1.05, 0.56)))
        parts.append(add_prim("cube", f"WindGate_MossBase_{tag}", moss, loc=(px, 0.0, 0.08), scale=(1.18, 1.18, 0.18)))
        parts.append(add_prim("cyl", f"WindGate_Column_{tag}", stone, loc=(px, 0.0, 1.65), vertices=8, radius=0.36, depth=2.35))
        parts.append(add_prim("cube", f"WindGate_Capital_{tag}", stone, loc=(px, 0.0, 2.86), scale=(0.94, 0.94, 0.28)))
        parts.append(add_prim("cube", f"WindGate_GoldCapTrim_{tag}", gold, loc=(px, 0.0, 2.74), scale=(0.98, 0.98, 0.08)))
        # Spiral golden vine band + emerald crystal inlay on pillar face
        parts.append(add_prim("torus", f"WindGate_GoldRing1_{tag}", gold, loc=(px, 0.0, 1.15), major_radius=0.39, minor_radius=0.04))
        parts.append(add_prim("torus", f"WindGate_GoldRing2_{tag}", gold, loc=(px, 0.0, 2.15), major_radius=0.39, minor_radius=0.04))
        parts.append(build_faceted_gem(f"WindGate_PillarGemF_{tag}", emerald, (px, -0.38, 1.65), rx=0.08, ry=0.05, rz=0.22, sides=6))
        parts.append(build_faceted_gem(f"WindGate_PillarGemB_{tag}", emerald, (px, 0.38, 1.65), rx=0.08, ry=0.05, rz=0.22, sides=6))
        # Swept gold wind-blade fin jutting gracefully outward from each pillar capital
        parts.append(build_tapered_spike(
            f"WindGate_Fin_{tag}",
            gold,
            [(px + sgn * 0.35, 0.0, 2.85), (px + sgn * 0.85, 0.0, 3.22), (px + sgn * 1.18, 0.0, 3.72)],
            [0.12, 0.09, 0.02],
            n_seg=6,
        ))

    # Sweeping pointed elven arch span connecting X=-2.25 to X=+2.25 over top (Z=2.88 .. 4.30)
    arch_rings = []
    n_arch = 22
    for i in range(n_arch + 1):
        u = i / n_arch
        ang = math.pi * (1.0 - u) # pi -> 0
        cx = math.cos(ang) * 2.25
        # Gothic/elven slight point at apex
        apex_lift = 0.24 * (math.sin(ang) ** 3)
        cz = 2.86 + math.sin(ang) * 1.24 + apex_lift
        rad_n = Vector((math.cos(ang), 0.0, math.sin(ang))).normalized()
        w_half = 0.32
        t_half = 0.22 + 0.06 * math.sin(ang)
        arch_rings.append([
            Vector((cx, w_half, cz)) + rad_n * t_half,
            Vector((cx, -w_half, cz)) + rad_n * t_half,
            Vector((cx, -w_half, cz)) - rad_n * t_half,
            Vector((cx, w_half, cz)) - rad_n * t_half,
        ])
    parts.append(build_loft_tube("WindGate_StoneArch", stone, arch_rings, closed_caps=True))

    # Glowing emerald arch underside trim + keystone crest crystal
    parts.append(build_faceted_gem("WindGate_KeystoneGem", emerald, (0.0, 0.0, 4.38), rx=0.22, ry=0.18, rz=0.38, sides=6))
    parts.append(add_prim("torus", "WindGate_KeystoneHalo", gold, loc=(0.0, 0.0, 4.38), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.34, minor_radius=0.045))

    # Central glowing emerald gale ring hovering at top-center of passage (visually marks speed gate!)
    parts.append(add_prim("torus", "WindGate_GaleRingOuter", emerald, loc=(0.0, 0.0, 2.55), rot=(math.radians(90.0), 0.0, 0.0), major_radius=1.35, minor_radius=0.045))
    parts.append(add_prim("torus", "WindGate_GaleRingGold", gold, loc=(0.0, 0.0, 2.55), rot=(math.radians(90.0), 0.0, 0.0), major_radius=1.46, minor_radius=0.025))

    return parts


def bake_ao_and_export(objs, glb_path, ao_name, res=512):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = ao_name

    # Smart UV project + OptiX AO bake
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")

    gpu_utils.bake_ao_and_wire_gltf([joined], img_name=ao_name, size=res, samples=16, multiply_into_albedo=False)

    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return joined


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

    # 1. Starlight Witch Hat
    witch_objs = build_hero_witch_hat()
    witch_joined = bake_ao_and_export(witch_objs, os.path.join(OUT_DIR, "acc_head_witch_hat.glb"), "StarlightWitchHat", res=512)
    witch_joined.location = (-4.0, 0.0, 1.5)

    # 2. Celestial Valkyrie Helm
    helm_objs = build_hero_celestial_helm()
    helm_joined = bake_ao_and_export(helm_objs, os.path.join(OUT_DIR, "acc_head_celestial_helm.glb"), "CelestialValkyrieHelm", res=512)
    helm_joined.location = (-2.2, 0.0, 1.5)

    # 3. Volatile Arcane Mana Barrel
    barrel_objs = build_mana_crystal_barrel()
    barrel_joined = bake_ao_and_export(barrel_objs, os.path.join(OUT_DIR, "mana_crystal_barrel.glb"), "VolatileManaBarrel", res=512)
    barrel_joined.location = (0.0, 0.0, 0.0)

    # 4. Emerald Gale Wind-Boost Gate
    gate_objs = build_wind_boost_arch()
    gate_joined = bake_ao_and_export(gate_objs, os.path.join(OUT_DIR, "wind_boost_arch.glb"), "EmeraldWindGate", res=512)
    gate_joined.location = (4.2, 0.0, 0.0)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED BLEND: {BLEND_OUT} ({os.path.getsize(BLEND_OUT)} bytes)")

    # Quick studio preview render of all 4 Round 21 OptiX assets
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.cycles.samples = 32
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.07, 0.09, 0.16, 1.0)
        bg.inputs[1].default_value = 0.9

    # Studio lights
    for l_name, l_loc, l_rot, l_eng, l_col in [
        ("KeyLight", (-3.5, -7.0, 6.5), (math.radians(52), 0, math.radians(-26)), 320.0, (1.0, 0.95, 0.88)),
        ("FillLight", (6.0, -5.5, 4.0), (math.radians(65), 0, math.radians(45)), 160.0, (0.65, 0.82, 1.0)),
        ("RimLight", (0.5, 7.0, 5.5), (math.radians(-55), 0, math.radians(180)), 220.0, (0.45, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 4.0
        ldata.color = l_col
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    # Scale hats up 3.0x just for preview visibility next to barrel and wind gate
    witch_joined.scale = (2.8, 2.8, 2.8)
    witch_joined.location = (-4.0, -0.3, 1.15)
    helm_joined.scale = (3.0, 3.0, 3.0)
    helm_joined.location = (-1.6, -0.3, 1.25)
    barrel_joined.location = (0.35, -0.2, 0.0)
    gate_joined.location = (3.6, 0.6, 0.0)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 36.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (0.0, -13.2, 3.6)
    direction = Vector((0.1, 0.2, 1.85)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    prev_path = os.path.join(PREVIEW_DIR, "round21_assets_preview.png")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED PREVIEW: {prev_path}")


if __name__ == "__main__":
    main()
