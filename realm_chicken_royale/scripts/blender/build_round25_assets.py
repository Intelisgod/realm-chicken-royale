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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round25_assets.blend")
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
# 1. MINI ROYAL BLUE CHICKEN PLUSH BACKPACK (7th Back Acc — acc_chicken_plush_pack.glb)
#    Centered at (0,0,0), +Y is behind hero's back (chicken peeks out facing +Y!), +Z is up
# ---------------------------------------------------------------------------
def build_chicken_plush_backpack():
    leather = make_mat("Pack_BrownLeather", (0.42, 0.24, 0.12), roughness=0.62, metallic=0.05)
    trim = make_mat("Pack_DarkLeather", (0.24, 0.13, 0.07), roughness=0.68, metallic=0.05)
    gold = make_mat("Pack_RoyalGold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.92, coat=0.25)
    chick_blue = make_mat("Pack_ChickSkyBlue", (0.24, 0.74, 0.98), roughness=0.42, metallic=0.02, coat=0.15)
    chick_light = make_mat("Pack_ChickBelly", (0.64, 0.90, 1.0), roughness=0.45, metallic=0.02)
    comb_pink = make_mat("Pack_ChickComb", (0.98, 0.34, 0.56), roughness=0.38, metallic=0.02)
    beak_gold = make_mat("Pack_ChickBeak", (1.0, 0.72, 0.14), roughness=0.34, metallic=0.04)
    eye_dark = make_mat("Pack_ChickEye", (0.06, 0.08, 0.14), roughness=0.10, metallic=0.05, coat=0.6)
    eye_hi = make_mat("Pack_ChickSparkle", (1.0, 1.0, 1.0), roughness=0.05, emission_srgb=(1.0, 1.0, 1.0), emission_strength=2.4)

    parts = []
    # Cozy rounded adventurer leather backpack basket sitting flush against hero back (+Y)
    parts.append(add_prim("cyl", "Pack_BasketBody", leather, loc=(0.0, 0.14, -0.10), vertices=16, radius=0.175, depth=0.30))
    parts.append(add_prim("torus", "Pack_BasketRim", trim, loc=(0.0, 0.14, 0.05), major_radius=0.178, minor_radius=0.026))
    parts.append(add_prim("cube", "Pack_FrontPocket", trim, loc=(0.0, 0.29, -0.14), scale=(0.20, 0.07, 0.15)))
    parts.append(add_prim("cube", "Pack_BuckleGold", gold, loc=(0.0, 0.33, -0.10), scale=(0.055, 0.025, 0.055)))
    # Shoulder leather straps hugging hero back
    for sx in (-0.11, 0.11):
        parts.append(add_prim("cube", f"Pack_Strap_{sx}", trim, loc=(sx, 0.02, -0.02), scale=(0.048, 0.030, 0.34)))

    # Adorable Plump Mini Royal Blue Chicken peeking happily out the top facing +Y!
    cy = 0.145
    cz = 0.165
    parts.append(add_prim("sphere", "Plush_Body", chick_blue, loc=(0.0, cy, cz), scale=(0.165, 0.155, 0.175), segments=20, ring_count=12))
    parts.append(add_prim("sphere", "Plush_Belly", chick_light, loc=(0.0, cy + 0.075, cz - 0.045), scale=(0.115, 0.095, 0.105), segments=14, ring_count=8))
    # Stubby cute wings flapping over the rim of the backpack
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"Plush_Wing_{sgn}", chick_blue, loc=(sgn * 0.175, cy + 0.02, cz - 0.03), rot=(0.0, math.radians(-sgn * 26.0), 0.0), scale=(0.068, 0.052, 0.088), segments=12, ring_count=8))
    # Cute smiling orange beak facing +Y
    parts.append(add_prim("cone", "Plush_BeakTop", beak_gold, loc=(0.0, cy + 0.165, cz + 0.015), rot=(math.radians(82.0), 0.0, 0.0), vertices=12, radius1=0.050, radius2=0.010, depth=0.075))
    parts.append(add_prim("sphere", "Plush_BeakBot", comb_pink, loc=(0.0, cy + 0.145, cz - 0.012), scale=(0.034, 0.032, 0.020), segments=10, ring_count=6))
    # Big kawaii sparkling eyes & rosy cheeks facing +Y!
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"Plush_Eye_{sgn}", eye_dark, loc=(sgn * 0.062, cy + 0.132, cz + 0.052), scale=(0.032, 0.024, 0.036), segments=12, ring_count=8))
        parts.append(add_prim("sphere", f"Plush_EyeHi_{sgn}", eye_hi, loc=(sgn * 0.054, cy + 0.150, cz + 0.064), scale=(0.012, 0.010, 0.012), segments=8, ring_count=6))
        parts.append(add_prim("sphere", f"Plush_Blush_{sgn}", comb_pink, loc=(sgn * 0.095, cy + 0.120, cz + 0.012), scale=(0.026, 0.014, 0.016), segments=10, ring_count=6))
    # Tiny pink comb + mini golden royal crown perched on plush chicken head!
    parts.append(add_prim("sphere", "Plush_Comb", comb_pink, loc=(0.0, cy + 0.01, cz + 0.180), scale=(0.032, 0.055, 0.044), segments=10, ring_count=8))
    parts.append(add_prim("cyl", "Plush_MiniCrown", gold, loc=(0.0, cy - 0.02, cz + 0.195), rot=(math.radians(-14.0), 0.0, 0.0), vertices=10, radius=0.052, depth=0.048))
    for k in range(5):
        a = k * math.tau / 5.0
        parts.append(add_prim("cone", f"Plush_CrownPt_{k}", gold, loc=(math.cos(a) * 0.046, cy - 0.02 + math.sin(a) * 0.046, cz + 0.228), vertices=6, radius1=0.016, radius2=0.003, depth=0.036))

    return parts


# ---------------------------------------------------------------------------
# 2. PHOENIX SOVEREIGN FLAME CROWN (8th Hero Headgear — acc_head_phoenix_crown.glb)
#    Origin at head crown (0,0,0), front brow = -Y in Blender (+Z in Godot)
# ---------------------------------------------------------------------------
def build_hero_phoenix_crown():
    gold = make_mat("Phoenix_SunGold", (1.0, 0.78, 0.20), roughness=0.18, metallic=0.94, coat=0.30)
    crimson = make_mat("Phoenix_RubyPlume", (0.94, 0.22, 0.14), roughness=0.22, metallic=0.30, emission_srgb=(1.0, 0.34, 0.10), emission_strength=2.8)
    ember = make_mat("Phoenix_EmberCore", (1.0, 0.74, 0.16), roughness=0.08, metallic=0.15, emission_srgb=(1.0, 0.66, 0.12), emission_strength=4.2, coat=0.65)

    parts = []
    rx = 0.132
    ry = 0.128
    # Sculpted golden phoenix brow tiara band
    arc_pts = []
    for i in range(25):
        a = math.radians(-122.0 + 244.0 * (i / 24.0))
        ff = max(0.0, math.cos(a))
        arc_pts.append((math.sin(a) * rx, -math.cos(a) * ry, 0.006 + 0.020 * (ff ** 2)))
    parts.append(build_tapered_spike("PhoenixCrown_Band", gold, arc_pts, [0.010 + 0.006 * max(0.0, math.cos(math.radians(-122.0 + 244.0 * (i / 24.0)))) for i in range(25)], n_seg=8))

    # Central rising golden phoenix crest flame + blazing ruby-ember gem
    parts.append(build_tapered_spike(
        "Phoenix_CenterPlume",
        crimson,
        [(0.0, -ry - 0.006, 0.032), (0.0, -ry - 0.012, 0.098), (0.0, -ry + 0.012, 0.165)],
        [0.018, 0.022, 0.004],
        n_seg=8,
    ))
    parts.append(build_faceted_gem("Phoenix_CenterBezel", gold, (0.0, -(ry + 0.010), 0.038), rx=0.026, ry=0.012, rz=0.040, sides=6))
    parts.append(build_faceted_gem("Phoenix_CenterGem", ember, (0.0, -(ry + 0.018), 0.038), rx=0.018, ry=0.012, rz=0.030, sides=6))

    # Sweeping twin flame-feathered phoenix wing arcs flaring up from Left & Right temples!
    for sgn in (-1.0, 1.0):
        tag = "R" if sgn > 0 else "L"
        parts.append(build_tapered_spike(
            f"PhoenixFlameTop_{tag}",
            gold,
            [
                (sgn * 0.055, -0.118, 0.030),
                (sgn * 0.118, -0.088, 0.076),
                (sgn * 0.168, -0.022, 0.142),
                (sgn * 0.194, 0.056, 0.196),
                (sgn * 0.186, 0.115, 0.214),
            ],
            [0.014, 0.020, 0.018, 0.010, 0.002],
            n_seg=8,
        ))
        parts.append(build_tapered_spike(
            f"PhoenixFlameMid_{tag}",
            crimson,
            [
                (sgn * 0.088, -0.104, 0.024),
                (sgn * 0.146, -0.052, 0.068),
                (sgn * 0.186, 0.024, 0.120),
                (sgn * 0.188, 0.088, 0.142),
            ],
            [0.012, 0.016, 0.012, 0.002],
            n_seg=8,
        ))
        parts.append(build_tapered_spike(
            f"PhoenixFlameLow_{tag}",
            ember,
            [
                (sgn * 0.115, -0.072, 0.016),
                (sgn * 0.162, -0.005, 0.044),
                (sgn * 0.184, 0.062, 0.074),
            ],
            [0.010, 0.012, 0.002],
            n_seg=6,
        ))
    return parts


# ---------------------------------------------------------------------------
# 3. COASTAL SAPPHIRE CRYSTAL LIGHTHOUSE (crystal_lighthouse_tower.glb)
#    Grounded at Z=0, total height ~11.6m; separate spinning 'LighthouseBeacon' crystal node!
# ---------------------------------------------------------------------------
def build_crystal_lighthouse():
    ivory = make_mat("LH_IvoryStone", (0.90, 0.90, 0.86), roughness=0.68, metallic=0.04)
    royal_blue = make_mat("LH_RoyalBlue", (0.14, 0.38, 0.78), roughness=0.52, metallic=0.14)
    slate = make_mat("LH_DarkSlate", (0.24, 0.28, 0.36), roughness=0.62, metallic=0.22)
    gold = make_mat("LH_TrimGold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.92)
    beacon_cyan = make_mat("LH_BeaconCyan", (0.28, 0.96, 1.0), roughness=0.05, metallic=0.10, emission_srgb=(0.24, 0.94, 1.0), emission_strength=5.2, coat=0.7)
    win_glow = make_mat("LH_WinGlow", (1.0, 0.84, 0.36), roughness=0.10, emission_srgb=(1.0, 0.80, 0.28), emission_strength=3.2)

    tower_parts = []
    # Stepped octagonal coastal stone plinth
    tower_parts.append(add_prim("cyl", "LH_Plinth", slate, loc=(0, 0, 0.65), vertices=10, radius=2.75, depth=1.30))
    # Striped ivory & royal-blue tapering cylindrical lighthouse body (4 tiers)
    tiers = [
        (2.35, 2.25, 2.10, ivory),
        (4.35, 2.02, 1.90, royal_blue),
        (6.25, 1.82, 1.90, ivory),
        (7.85, 1.66, 1.35, royal_blue),
    ]
    for idx, (tz, tr, th, mat) in enumerate(tiers):
        tower_parts.append(add_prim("cyl", f"LH_Tier_{idx}", mat, loc=(0, 0, tz), vertices=12, radius=tr, depth=th))

    # Gallery observation deck with golden railing ring
    tower_parts.append(add_prim("cyl", "LH_GalleryFloor", slate, loc=(0, 0, 8.65), vertices=12, radius=2.12, depth=0.32))
    tower_parts.append(add_prim("torus", "LH_GalleryGoldRail", gold, loc=(0, 0, 9.22), major_radius=2.04, minor_radius=0.06))
    for i in range(6):
        a = i * math.tau / 6.0
        tower_parts.append(add_prim("cyl", f"LH_LanternPost_{i}", gold, loc=(math.cos(a) * 1.28, math.sin(a) * 1.28, 9.55), vertices=8, radius=0.075, depth=1.55))

    # Steep royal-blue conical lantern dome cap + golden finial spire
    tower_parts.append(add_prim("cone", "LH_DomeRoof", royal_blue, loc=(0, 0, 10.95), vertices=12, radius1=1.62, radius2=0.08, depth=1.45))
    tower_parts.append(add_prim("sphere", "LH_SpireOrb", gold, loc=(0, 0, 11.72), scale=(0.20, 0.20, 0.20), segments=12, ring_count=8))

    # Arched oak entrance door & warm lit porthole windows up the shaft
    tower_parts.append(add_prim("cube", "LH_Door", slate, loc=(0.0, -2.26, 1.95), scale=(1.05, 0.24, 1.95)))
    tower_parts.append(add_prim("cube", "LH_DoorLight", win_glow, loc=(0.0, -2.38, 2.35), scale=(0.40, 0.08, 0.45)))
    for wz, wa in [(4.35, -30.0), (6.25, 30.0), (7.85, 0.0)]:
        ar = math.radians(wa)
        tower_parts.append(add_prim("cube", f"LH_Win_{int(wz*10)}", win_glow, loc=(math.sin(ar) * 1.92, -math.cos(ar) * 1.92, wz), rot=(0, 0, ar), scale=(0.45, 0.14, 0.65)))

    bpy.ops.object.select_all(action="DESELECT")
    for o in tower_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = tower_parts[0]
    bpy.ops.object.join()
    tower_joined = bpy.context.active_object
    tower_joined.name = "LighthouseTowerMesh"

    # Separate rotating Sapphire Crystal Beacon + twin golden focus rings centered at (0, 0, 9.55)
    beacon_parts = []
    beacon_parts.append(build_faceted_gem("LH_CoreCrystal", beacon_cyan, (0, 0, 0), rx=0.58, ry=0.58, rz=0.72, sides=8))
    beacon_parts.append(add_prim("torus", "LH_FocusRing1", gold, loc=(0, 0, 0), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.88, minor_radius=0.055))
    beacon_parts.append(add_prim("torus", "LH_FocusRing2", beacon_cyan, loc=(0, 0, 0), rot=(math.radians(90.0), 0.0, math.radians(90.0)), major_radius=0.78, minor_radius=0.042))
    bpy.ops.object.select_all(action="DESELECT")
    for o in beacon_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = beacon_parts[0]
    bpy.ops.object.join()
    beacon_joined = bpy.context.active_object
    beacon_joined.name = "LighthouseBeacon"
    beacon_joined.location = (0.0, 0.0, 9.55)

    return [tower_joined, beacon_joined]


# ---------------------------------------------------------------------------
# 4. ANCIENT STONE DRAGON GUARDIAN STATUE (stone_dragon_guardian.glb)
#    Grounded at Z=0, total height ~3.1m, facing -Y (+Z in Godot)
# ---------------------------------------------------------------------------
def build_stone_dragon_guardian():
    stone = make_mat("DragStat_CarvedStone", (0.44, 0.48, 0.52), roughness=0.76, metallic=0.08)
    moss = make_mat("DragStat_AncientMoss", (0.22, 0.46, 0.26), roughness=0.80, metallic=0.02)
    gold = make_mat("DragStat_RoyalGold", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.92)
    em_eye = make_mat("DragStat_EmeraldEye", (0.20, 0.98, 0.62), roughness=0.06, metallic=0.10, emission_srgb=(0.18, 0.96, 0.58), emission_strength=4.5)

    parts = []
    # Tiered carved pedestal plinth with mossy base & gold trim collar
    parts.append(add_prim("cube", "DS_PlinthBot", moss, loc=(0, 0, 0.14), scale=(1.72, 2.05, 0.28)))
    parts.append(add_prim("cube", "DS_PlinthMid", stone, loc=(0, 0, 0.52), scale=(1.50, 1.82, 0.54)))
    parts.append(add_prim("cube", "DS_PlinthGold", gold, loc=(0, 0, 0.82), scale=(1.56, 1.88, 0.09)))

    # Seated heroic dragon torso, arched neck & sculpted snout facing -Y
    parts.append(add_prim("sphere", "DS_Torso", stone, loc=(0.0, 0.08, 1.48), rot=(math.radians(24.0), 0.0, 0.0), scale=(0.56, 0.68, 0.66), segments=16, ring_count=10))
    parts.append(add_prim("torus", "DS_GoldCollar", gold, loc=(0.0, -0.18, 1.98), rot=(math.radians(22.0), 0.0, 0.0), major_radius=0.34, minor_radius=0.065))
    neck_pts = [(0.0, 0.02, 1.72), (0.0, -0.18, 2.18), (0.0, -0.34, 2.55)]
    parts.append(build_tapered_spike("DS_Neck", stone, neck_pts, [0.34, 0.26, 0.22], n_seg=10))
    # Fierce dragon head, snout, twin swept horns & glowing emerald sentinel eyes!
    parts.append(add_prim("sphere", "DS_Head", stone, loc=(0.0, -0.44, 2.66), scale=(0.28, 0.38, 0.26), segments=14, ring_count=8))
    parts.append(add_prim("cube", "DS_Snout", stone, loc=(0.0, -0.78, 2.60), scale=(0.28, 0.42, 0.22)))
    for sgn in (-1.0, 1.0):
        parts.append(build_faceted_gem(f"DS_Eye_{sgn}", em_eye, (sgn * 0.20, -0.60, 2.72), rx=0.048, ry=0.062, rz=0.042, sides=6))
        parts.append(build_tapered_spike(
            f"DS_Horn_{sgn}",
            gold,
            [(sgn * 0.16, -0.32, 2.82), (sgn * 0.30, -0.04, 3.08), (sgn * 0.38, 0.22, 3.24)],
            [0.065, 0.042, 0.008],
            n_seg=6,
        ))
        # Proud front stone forelegs & claws planted on plinth!
        parts.append(add_prim("cyl", f"DS_Foreleg_{sgn}", stone, loc=(sgn * 0.38, -0.42, 1.25), rot=(math.radians(-12.0), 0.0, 0.0), vertices=10, radius=0.14, depth=0.86))
        parts.append(add_prim("sphere", f"DS_Paw_{sgn}", stone, loc=(sgn * 0.38, -0.56, 0.92), scale=(0.18, 0.24, 0.11), segments=10, ring_count=6))
        # Dramatic folded carved stone wings sweeping high behind back!
        parts.append(build_tapered_spike(
            f"DS_WingBone_{sgn}",
            stone,
            [(sgn * 0.42, 0.15, 1.72), (sgn * 0.92, 0.48, 2.52), (sgn * 1.18, 0.72, 2.95)],
            [0.14, 0.12, 0.03],
            n_seg=6,
        ))
        parts.append(add_prim("cube", f"DS_WingWeb_{sgn}", stone, loc=(sgn * 0.76, 0.48, 2.15), rot=(math.radians(22.0), math.radians(-sgn * 26.0), math.radians(-sgn * 24.0)), scale=(0.68, 0.10, 1.05)))
    # Curled stone tail wrapping around plinth back
    tail_pts = [(0.0, 0.56, 1.12), (0.36, 0.84, 1.02), (0.68, 0.62, 0.96), (0.72, 0.22, 1.00)]
    parts.append(build_tapered_spike("DS_Tail", stone, tail_pts, [0.18, 0.14, 0.10, 0.03], n_seg=8))

    return parts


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

    # 1. Mini Royal Blue Chicken Plush Backpack
    pk = bake_and_export_objs(build_chicken_plush_backpack(), os.path.join(OUT_DIR, "acc_chicken_plush_pack.glb"), "MiniChickenPlushPack", res=512, join_all=True)[0]
    pk.location = (-5.2, 0.0, 1.5)

    # 2. Phoenix Sovereign Flame Crown
    ph = bake_and_export_objs(build_hero_phoenix_crown(), os.path.join(OUT_DIR, "acc_head_phoenix_crown.glb"), "PhoenixFlameCrown", res=512, join_all=True)[0]
    ph.location = (-2.8, 0.0, 1.5)

    # 3. Ancient Stone Dragon Guardian
    dr = bake_and_export_objs(build_stone_dragon_guardian(), os.path.join(OUT_DIR, "stone_dragon_guardian.glb"), "StoneDragonGuardian", res=512, join_all=True)[0]
    dr.location = (0.0, 0.0, 0.0)

    # 4. Coastal Sapphire Crystal Lighthouse (+ rotating LighthouseBeacon!)
    lh_list = bake_and_export_objs(build_crystal_lighthouse(), os.path.join(OUT_DIR, "crystal_lighthouse_tower.glb"), "CrystalLighthouse", res=512, join_all=False)
    for lo in lh_list:
        lo.location.x += 5.4

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED BLEND: {BLEND_OUT} ({os.path.getsize(BLEND_OUT)} bytes)")

    # Quick studio preview render of all 4 Round 25 OptiX assets
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.cycles.samples = 32
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1.0)
        bg.inputs[1].default_value = 0.9

    for l_name, l_loc, l_rot, l_eng, l_col in [
        ("KeyLight", (-6.0, -12.0, 10.0), (math.radians(52), 0, math.radians(-24)), 680.0, (1.0, 0.95, 0.88)),
        ("FillLight", (9.0, -9.0, 7.0), (math.radians(65), 0, math.radians(45)), 300.0, (0.65, 0.84, 1.0)),
        ("RimLight", (0.5, 10.0, 9.0), (math.radians(-55), 0, math.radians(180)), 380.0, (0.48, 0.88, 1.0)),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 5.5
        ldata.color = l_col
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    pk.scale = (3.4, 3.4, 3.4)
    pk.location = (-5.6, -1.0, 2.0)
    pk.rotation_euler = (0.0, 0.0, math.pi)
    ph.scale = (4.6, 4.6, 4.6)
    ph.location = (-2.8, -1.0, 2.0)
    dr.location = (0.2, 0.0, 0.0)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (0.0, -21.0, 6.2)
    direction = Vector((0.4, 0.0, 4.2)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    prev_path = os.path.join(PREVIEW_DIR, "round25_assets_preview.png")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED PREVIEW: {prev_path}")


if __name__ == "__main__":
    main()
