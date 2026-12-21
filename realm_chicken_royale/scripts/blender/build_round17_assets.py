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
CHICKEN_GLB = os.path.join(PROJECT_DIR, "assets", "models", "custom", "chicken_royal.glb")
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round17_assets.blend")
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


def build_beveled_box(name, mat, center, size_xyz, rot_euler=(0.0, 0.0, 0.0), bevel_w=0.03):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect="EDGES")
    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ rot_m, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_cylinder(name, mat, center, r_bot, r_top, height, segs=24, bevel_w=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r_bot,
        radius2=r_top,
        depth=height,
    )
    if bevel_w > 0.0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 0.001]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_w, segments=2, affect="EDGES")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_gem(name, mat, center, rx=0.14, ry=0.14, rz=0.22, sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    c = Vector(center)
    v_top = bm.verts.new(c + Vector((0.0, 0.0, rz)))
    v_bot = bm.verts.new(c + Vector((0.0, 0.0, -rz)))
    ring = []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        ring.append(bm.verts.new(c + Vector((math.cos(a) * rx, math.sin(a) * ry, 0.0))))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], v_top))
        bm.faces.new((ring[ni], ring[i], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_tapered_curve(name, mat, pts, radii, n_seg=10):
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
            ring.append(p + side * (math.cos(a) * rad) + up2 * (math.sin(a) * rad * 0.8))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False)


def build_mythic_dragon_chest():
    """
    Ornate Mythic Dragon Supply Chest (~1.45m wide x 1.05m tall).
    Obsidian royal coffer with molten-gold bands, dragon wing clasps, crimson inlays & glowing amber lock core!
    """
    m_obsidian = make_mat("Chest_Obsidian", (0.13, 0.14, 0.20), roughness=0.36, metallic=0.52, coat=0.20)
    m_crimson = make_mat("Chest_CrimsonVelvet", (0.64, 0.11, 0.16), roughness=0.54, metallic=0.14)
    m_gold = make_mat("Chest_RoyalGold", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.94, coat=0.18)
    m_amber = make_mat(
        "Chest_AmberCore",
        (1.0, 0.80, 0.22),
        roughness=0.08,
        metallic=0.10,
        emission_srgb=(1.0, 0.72, 0.16),
        emission_strength=4.6,
        coat=0.6,
    )

    parts = []
    # Base feet & stepped plinth
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            parts.append(build_beveled_box(f"ChestFoot_{sx}_{sy}", m_gold, (sx * 0.56, sy * 0.36, 0.07), (0.24, 0.22, 0.14), bevel_w=0.03))
    parts.append(build_beveled_box("ChestBase", m_obsidian, (0.0, 0.0, 0.36), (1.30, 0.84, 0.52), bevel_w=0.04))
    parts.append(build_beveled_box("ChestInlayF", m_crimson, (0.0, -0.41, 0.36), (1.06, 0.06, 0.34), bevel_w=0.015))
    parts.append(build_beveled_box("ChestInlayB", m_crimson, (0.0, 0.41, 0.36), (1.06, 0.06, 0.34), bevel_w=0.015))

    # Arched vaulted barrel lid built from smooth lofted half-arch
    lid_rings = []
    n_u = 12
    for xi in range(n_u + 1):
        x = -0.66 + 1.32 * (xi / n_u)
        ring = []
        for si in range(14):
            a = math.pi * (si / 13.0)
            y = -math.cos(a) * 0.43
            z = 0.62 + math.sin(a) * 0.34
            ring.append(Vector((x, y, z)))
        ring.append(Vector((x, 0.43, 0.60)))
        ring.append(Vector((x, -0.43, 0.60)))
        lid_rings.append(ring)
    parts.append(build_loft_tube("ChestVaultLid", m_obsidian, lid_rings, closed_caps=True))

    # 3 Heavy forged gold armor straps wrapping both base and arched lid
    for idx, sx in enumerate((-0.56, 0.0, 0.56)):
        w = 0.13 if idx == 1 else 0.11
        parts.append(build_beveled_box(f"ChestBaseStrap_{idx}", m_gold, (sx, 0.0, 0.36), (w, 0.89, 0.56), bevel_w=0.02))
        s_rings = []
        for xoff in (-w * 0.5, w * 0.5):
            ring = []
            for si in range(14):
                a = math.pi * (si / 13.0)
                y = -math.cos(a) * 0.46
                z = 0.61 + math.sin(a) * 0.37
                ring.append(Vector((sx + xoff, y, z)))
            ring.append(Vector((sx + xoff, 0.46, 0.59)))
            ring.append(Vector((sx + xoff, -0.46, 0.59)))
            s_rings.append(ring)
        parts.append(build_loft_tube(f"ChestLidStrap_{idx}", m_gold, s_rings, closed_caps=True))

    # Sculpted golden Dragon Wing shoulder clasps on Left & Right ends
    for sgn in (-1.0, 1.0):
        tag = "R" if sgn > 0 else "L"
        pts = [
            (sgn * 0.66, 0.0, 0.58),
            (sgn * 0.78, 0.06, 0.76),
            (sgn * 0.86, 0.14, 0.96),
            (sgn * 0.82, 0.22, 1.12),
        ]
        parts.append(build_tapered_curve(f"ChestDragonWing_{tag}", m_gold, pts, [0.065, 0.055, 0.036, 0.010], n_seg=8))
        pts2 = [
            (sgn * 0.66, -0.14, 0.54),
            (sgn * 0.76, -0.06, 0.68),
            (sgn * 0.80, 0.04, 0.82),
        ]
        parts.append(build_tapered_curve(f"ChestDragonWingSub_{tag}", m_gold, pts2, [0.045, 0.035, 0.010], n_seg=8))

    # Front Royal Lock Escutcheon + Glowing Dragon Heart Crystal
    parts.append(build_beveled_box("ChestLockPlate", m_gold, (0.0, -0.45, 0.56), (0.30, 0.10, 0.30), bevel_w=0.03))
    parts.append(build_faceted_gem("ChestLockGem", m_amber, (0.0, -0.51, 0.56), rx=0.10, ry=0.06, rz=0.14, sides=6))
    parts.append(build_faceted_gem("ChestTopCrownGem", m_amber, (0.0, 0.0, 1.02), rx=0.11, ry=0.11, rz=0.18, sides=6))

    return parts


def build_crystal_fountain():
    """
    Grand Highland Crystal Fountain (4.6m outer diameter, 3.8m tall).
    """
    m_marble = make_mat("Fountain_Marble", (0.80, 0.83, 0.88), roughness=0.38, metallic=0.06, coat=0.22)
    m_slate = make_mat("Fountain_SlateBase", (0.28, 0.33, 0.42), roughness=0.58, metallic=0.10)
    m_gold = make_mat("Fountain_GoldTrim", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.92)
    m_water = make_mat(
        "Fountain_ManaWater",
        (0.14, 0.86, 0.96),
        roughness=0.08,
        metallic=0.10,
        emission_srgb=(0.12, 0.78, 0.94),
        emission_strength=1.9,
        coat=0.80,
    )
    m_crystal = make_mat(
        "Fountain_HeartCrystal",
        (0.36, 0.96, 1.0),
        roughness=0.06,
        metallic=0.12,
        emission_srgb=(0.28, 0.92, 1.0),
        emission_strength=4.2,
        coat=0.70,
    )

    parts = []
    parts.append(build_cylinder("FountainStepBot", m_slate, (0.0, 0.0, 0.14), 2.55, 2.45, 0.28, segs=16, bevel_w=0.04))
    parts.append(build_cylinder("FountainStepMid", m_marble, (0.0, 0.0, 0.38), 2.30, 2.25, 0.22, segs=24, bevel_w=0.03))

    rim_rings = []
    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        nx, ny = math.cos(a), math.sin(a)
        rim_rings.append([
            Vector((nx * 2.26, ny * 2.26, 0.46)),
            Vector((nx * 2.34, ny * 2.34, 0.96)),
            Vector((nx * 2.06, ny * 2.06, 0.98)),
            Vector((nx * 1.98, ny * 1.98, 0.46)),
        ])
    parts.append(build_loft_tube("FountainBasinWall", m_marble, rim_rings, closed_caps=False, cyclic_u=True))

    rail_rings = []
    for i in range(24):
        a = 2.0 * math.pi * i / 24.0
        nx, ny = math.cos(a), math.sin(a)
        rail_rings.append([
            Vector((nx * 2.20, ny * 2.20, 0.96)) + Vector((nx * math.cos(b) * 0.07, ny * math.cos(b) * 0.07, math.sin(b) * 0.06))
            for b in [k * 2.0 * math.pi / 6 for k in range(6)]
        ])
    parts.append(build_loft_tube("FountainGoldRail", m_gold, rail_rings, closed_caps=False, cyclic_u=True))

    parts.append(build_cylinder("FountainWaterPool", m_water, (0.0, 0.0, 0.78), 2.04, 2.04, 0.14, segs=24))
    parts.append(build_cylinder("FountainCenterColumn", m_marble, (0.0, 0.0, 1.38), 0.62, 0.42, 1.45, segs=16, bevel_w=0.04))
    parts.append(build_cylinder("FountainUpperBowl", m_marble, (0.0, 0.0, 2.05), 0.48, 1.08, 0.36, segs=20, bevel_w=0.04))
    parts.append(build_cylinder("FountainUpperWater", m_water, (0.0, 0.0, 2.18), 0.96, 0.96, 0.10, segs=20))
    parts.append(build_cylinder("FountainGoldRingMid", m_gold, (0.0, 0.0, 1.50), 0.56, 0.56, 0.12, segs=20))

    for i in range(4):
        ang = i * (math.pi * 0.5) + math.pi * 0.25
        nx, ny = math.cos(ang), math.sin(ang)
        arch_pts = [
            (nx * 2.08, ny * 2.08, 0.96),
            (nx * 1.92, ny * 1.92, 1.88),
            (nx * 1.35, ny * 1.35, 2.68),
            (nx * 0.78, ny * 0.78, 2.95),
        ]
        parts.append(build_tapered_curve(f"FountainArch_{i}", m_gold, arch_pts, [0.11, 0.09, 0.07, 0.05], n_seg=8))
        jet_pts = [
            (nx * 0.92, ny * 0.92, 2.16),
            (nx * 1.28, ny * 1.28, 1.82),
            (nx * 1.54, ny * 1.54, 1.28),
            (nx * 1.65, ny * 1.65, 0.78),
        ]
        parts.append(build_tapered_curve(f"FountainWaterJet_{i}", m_water, jet_pts, [0.065, 0.055, 0.050, 0.070], n_seg=8))

    parts.append(build_faceted_gem("FountainCrystalCore", m_crystal, (0.0, 0.0, 3.05), rx=0.34, ry=0.34, rz=0.64, sides=6))
    orbit_rings = []
    tilt = Euler((math.radians(24.0), math.radians(-16.0), 0.0), "XYZ").to_matrix()
    for i in range(28):
        a = 2.0 * math.pi * i / 28.0
        base_p = Vector((math.cos(a) * 0.66, math.sin(a) * 0.66, 0.0))
        rad_n = base_p.normalized()
        up_n = Vector((0.0, 0.0, 1.0))
        orbit_rings.append([
            tilt @ (base_p + rad_n * (math.cos(b) * 0.045) + up_n * (math.sin(b) * 0.045)) + Vector((0.0, 0.0, 3.05))
            for b in [k * 2.0 * math.pi / 6 for k in range(6)]
        ])
    parts.append(build_loft_tube("FountainOrbitHalo", m_gold, orbit_rings, closed_caps=False, cyclic_u=True))

    return parts


def build_chicken_pirate_hat():
    """
    Cute Captain Tricorne Pirate Hat (5th Chicken Hat) calibrated directly to chicken_royal.glb Head coords!
    Chicken face in chicken_royal.glb is +Y (Godot +Z).
    """
    m_navy = make_mat("Pirate_NavyVelvet", (0.10, 0.14, 0.28), roughness=0.62, metallic=0.06)
    m_gold = make_mat("Pirate_GoldTrim", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.92)
    m_plume = make_mat("Pirate_CrimsonPlume", (0.90, 0.18, 0.24), roughness=0.48, metallic=0.05)
    m_gem = make_mat(
        "Pirate_CyanCrest",
        (0.28, 0.94, 1.0),
        roughness=0.10,
        metallic=0.12,
        emission_srgb=(0.24, 0.92, 1.0),
        emission_strength=3.2,
    )

    parts = []
    # Chicken head crown center sits around z=0.805; raise pirate tricorne brim onto forehead z=0.935 so dome & crimson plume shine clearly above eyes!
    cz = 0.935
    parts.append(build_cylinder("PirateCrownDome", m_navy, (0.0, 0.0, cz + 0.095), 0.24, 0.19, 0.20, segs=24, bevel_w=0.04))

    brim_rings = []
    n_seg = 36
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        front_fac = max(0.0, math.sin(a))
        side_fac = abs(math.cos(a))
        rad_in = 0.21
        rad_out = 0.36 + 0.07 * (front_fac ** 2) + 0.06 * (side_fac ** 3)
        curl_z = cz + 0.045 + 0.17 * (front_fac ** 1.5) + 0.10 * (side_fac ** 2.2)
        nx, ny = math.cos(a), math.sin(a)
        brim_rings.append([
            Vector((nx * rad_in, ny * rad_in, cz + 0.02)),
            Vector((nx * rad_out, ny * rad_out, curl_z + 0.028)),
            Vector((nx * rad_out, ny * rad_out, curl_z - 0.018)),
            Vector((nx * rad_in, ny * rad_in, cz - 0.018)),
        ])
    parts.append(build_loft_tube("PirateTricorneBrim", m_navy, brim_rings, closed_caps=False, cyclic_u=True))

    trim_rings = []
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        front_fac = max(0.0, math.sin(a))
        side_fac = abs(math.cos(a))
        rad_out = 0.365 + 0.07 * (front_fac ** 2) + 0.06 * (side_fac ** 3)
        curl_z = cz + 0.050 + 0.17 * (front_fac ** 1.5) + 0.10 * (side_fac ** 2.2)
        nx, ny = math.cos(a), math.sin(a)
        p = Vector((nx * rad_out, ny * rad_out, curl_z))
        rn = Vector((nx, ny, 0.0))
        un = Vector((0.0, 0.0, 1.0))
        trim_rings.append([p + rn * (math.cos(b) * 0.018) + un * (math.sin(b) * 0.018) for b in [k * 2.0 * math.pi / 6 for k in range(6)]])
    parts.append(build_loft_tube("PirateGoldTrimPipe", m_gold, trim_rings, closed_caps=False, cyclic_u=True))

    parts.append(build_faceted_gem("PirateMedallionGold", m_gold, (0.0, 0.415, cz + 0.14), rx=0.074, ry=0.024, rz=0.074, sides=8))
    parts.append(build_faceted_gem("PirateMedallionGem", m_gem, (0.0, 0.435, cz + 0.14), rx=0.040, ry=0.020, rz=0.048, sides=6))

    plume_pts = [
        (0.23, 0.10, cz + 0.13),
        (0.35, 0.02, cz + 0.27),
        (0.42, -0.14, cz + 0.34),
        (0.40, -0.30, cz + 0.29),
        (0.32, -0.40, cz + 0.21),
    ]
    parts.append(build_tapered_curve("PirateFeatherPlume", m_plume, plume_pts, [0.028, 0.052, 0.060, 0.042, 0.014], n_seg=8))

    return parts


def build_victory_podium():
    """
    Grand 3D Royal Victory Podium (3.2m diameter).
    Top surface sits right at Z = 0.0 so heroes & chickens stand cleanly at local y=0!
    """
    m_marble = make_mat("Podium_Marble", (0.76, 0.79, 0.85), roughness=0.34, metallic=0.10, coat=0.25)
    m_obsidian = make_mat("Podium_Obsidian", (0.12, 0.14, 0.20), roughness=0.32, metallic=0.65)
    m_gold = make_mat("Podium_Gold", (0.98, 0.78, 0.24), roughness=0.20, metallic=0.95, coat=0.20)
    m_royal = make_mat("Podium_SapphireCarpet", (0.12, 0.34, 0.78), roughness=0.58, metallic=0.08)
    m_flame = make_mat(
        "Podium_VictoryFlame",
        (1.0, 0.80, 0.24),
        roughness=0.08,
        metallic=0.05,
        emission_srgb=(1.0, 0.72, 0.18),
        emission_strength=4.5,
    )

    parts = []
    parts.append(build_cylinder("PodiumStepBot", m_obsidian, (0.0, 0.0, -0.38), 1.82, 1.72, 0.20, segs=32, bevel_w=0.03))
    parts.append(build_cylinder("PodiumStepMid", m_marble, (0.0, 0.0, -0.18), 1.56, 1.48, 0.22, segs=32, bevel_w=0.03))
    parts.append(build_cylinder("PodiumGoldRim", m_gold, (0.0, 0.0, -0.05), 1.50, 1.52, 0.08, segs=32, bevel_w=0.015))
    parts.append(build_cylinder("PodiumCarpet", m_royal, (0.0, 0.0, -0.012), 1.34, 1.34, 0.025, segs=32))

    star_rings = []
    for i in range(32):
        a = 2.0 * math.pi * i / 32.0
        r = 1.16 if (i % 2 == 0) else 1.02
        nx, ny = math.cos(a), math.sin(a)
        star_rings.append([
            Vector((nx * r, ny * r, 0.008)),
            Vector((nx * (r - 0.06), ny * (r - 0.06), 0.008)),
            Vector((nx * (r - 0.06), ny * (r - 0.06), -0.004)),
            Vector((nx * r, ny * r, -0.004)),
        ])
    parts.append(build_loft_tube("PodiumGoldInlayStar", m_gold, star_rings, closed_caps=False, cyclic_u=True))

    for i, deg in enumerate((-135.0, -45.0, 45.0, 135.0)):
        ang = math.radians(deg)
        bx, by = math.cos(ang) * 1.54, math.sin(ang) * 1.54
        parts.append(build_cylinder(f"PodiumBrazierPost_{i}", m_obsidian, (bx, by, 0.10), 0.12, 0.09, 0.56, segs=10, bevel_w=0.015))
        parts.append(build_cylinder(f"PodiumBrazierBowl_{i}", m_gold, (bx, by, 0.42), 0.09, 0.20, 0.16, segs=12, bevel_w=0.02))
        parts.append(build_faceted_gem(f"PodiumBrazierFlame_{i}", m_flame, (bx, by, 0.62), rx=0.11, ry=0.11, rz=0.20, sides=6))

    return parts


def export_glb(objs, out_path, ao_name, ao_size=512):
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
    print(f"EXPORTED: {out_path} ({os.path.getsize(out_path):,} bytes)")


def render_preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("R17World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.06, 0.10, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=11.0, depth=0.25, location=(0.0, 0.0, -0.125))
    bpy.context.active_object.data.materials.append(make_mat("R17StudioFloor", (0.13, 0.17, 0.24), roughness=0.56, metallic=0.14))

    # 1. Far Left: Cute Chicken wearing Pirate Hat!
    # Wait: chicken_royal.glb in Blender has face pointing toward +Y (or when rotated 180 deg, +Y faces -Y camera!).
    # Rotating both chicken and pirate hat identically guarantees exact preview alignment!
    if os.path.exists(CHICKEN_GLB):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=CHICKEN_GLB)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location = Vector((-3.10, 0.55, 0.0))
                o.rotation_euler = Euler((0.0, 0.0, math.radians(165.0)), "XYZ")
    pirate = build_chicken_pirate_hat()
    for o in pirate:
        o.location = Vector((-3.10, 0.55, 0.0))
        o.rotation_euler = Euler((0.0, 0.0, math.radians(165.0)), "XYZ")

    # 2. Mid-Left: Mythic Dragon Supply Chest
    chest = build_mythic_dragon_chest()
    for o in chest:
        o.location = Vector((-1.15, 0.40, 0.0))
        o.rotation_euler = Euler((0.0, 0.0, math.radians(22.0)), "XYZ")

    # 3. Mid-Right: Royal Victory Podium
    pod = build_victory_podium()
    for o in pod:
        o.scale = Vector((0.55, 0.55, 0.55))
        o.location = Vector((1.05, 0.45, 0.26))

    # 4. Far Right: Highland Crystal Fountain
    fnt = build_crystal_fountain()
    for o in fnt:
        o.scale = Vector((0.52, 0.52, 0.52))
        o.location = Vector((3.25, 0.15, 0.0))

    for lname, loc, rot, energy, col in [
        ("KeyLight", (4.5, -6.2, 5.8), (math.radians(52), 0.0, math.radians(32)), 950.0, (1.0, 0.95, 0.88)),
        ("FillLight", (-5.0, -4.0, 3.6), (math.radians(60), 0.0, math.radians(-42)), 340.0, (0.68, 0.84, 1.0)),
        ("RimLight", (0.0, 5.5, 4.8), (math.radians(-48), 0.0, math.radians(180)), 520.0, (0.60, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=lname, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 3.2
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = Vector((0.10, -7.80, 2.35))
    direction = Vector((0.10, 0.20, 0.90)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    preview_path = os.path.join(PREVIEW_DIR, "round17_assets_preview.png")
    scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW SAVED: {preview_path}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_glb(build_mythic_dragon_chest(), os.path.join(OUT_DIR, "mythic_dragon_chest.glb"), "MythicChest_AO", 512)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_glb(build_crystal_fountain(), os.path.join(OUT_DIR, "crystal_fountain.glb"), "CrystalFountain_AO", 512)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_glb(build_chicken_pirate_hat(), os.path.join(OUT_DIR, "chicken_hat_pirate.glb"), "PirateHat_AO", 512)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    export_glb(build_victory_podium(), os.path.join(OUT_DIR, "victory_podium_3d.glb"), "VictoryPodium_AO", 512)

    render_preview()


if __name__ == "__main__":
    main()
