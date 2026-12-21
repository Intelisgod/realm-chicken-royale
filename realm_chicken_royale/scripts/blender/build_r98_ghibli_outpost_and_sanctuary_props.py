r"""
Round 98 (Phase 5 / v1.1 Sprint 6) — 8 Iconic World Outpost, Healing Sanctuary & Harbor Setpiece GLBs
Zero Cosmetic Churn! Upgrades 8 oldest legacy Dec-16 world setpieces in-place with ACES-calibrated
Studio Ghibli jewel saturation, deep grounded skirts & NULL_MAT=0:
  1. assets/models/custom/arcane_waystone_portal.glb     (Laputa Mossy Stone Portal Arch + Swirling Sapphire Ring)
  2. assets/models/custom/crystal_fountain.glb           (2-Tier Marble Healing Fountain + Turquoise Pool + Crystal)
  3. assets/models/custom/fantasy_adventurer_tent.glb    (Striped Miyazaki Explorer Pavilion Tent + Crates + Lantern)
  4. assets/models/custom/fantasy_campfire_outpost.glb   (Stone Fire Ring + Tripod Stew Cauldron + Log Bench)
  5. assets/models/custom/fantasy_harbor_sailboat.glb    (Mediterranean Oak Harbor Sailboat + Striped Mainsail & Jib)
  6. assets/models/custom/fantasy_market_stall.glb       (Artisan Bazaar Stall + Scalloped Awning + Spice Pots)
  7. assets/models/custom/mana_crystal_barrel.glb        (16-Stave Dark Oak Keg + Bursting Sapphire Mana Crystals)
  8. assets/models/custom/portable_healing_campfire.glb  (Player [B] Cobble Campfire + Calcifer Logs + Copper Kettle)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r98_ghibli_outpost_and_sanctuary_props.py
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)


# ==============================================================================
# ACES-CALIBRATED STUDIO GHIBLI PAINTERLY MATERIALS (NULL_MAT=0)
# ==============================================================================
def make_stone_mat(name="S_Stone", base=(0.56, 0.55, 0.51), warm=(0.70, 0.66, 0.58)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 6.0) % 1.0
        mortar = (fu < 0.07 or fu > 0.93 or fv < 0.08 or fv > 0.92)
        h = math.sin(row * 17.3 + col * 29.7) * 0.5 + 0.5
        if mortar:
            return (0.37, 0.36, 0.34)
        t = h * 0.72
        g = math.sin(u * math.tau * 8.0 + v * math.tau * 6.0) * 0.025
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + g)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + g)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + g)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.86, metallic=0.0, spec=0.14)


def make_marble_moss_mat(name="S_MarbleMoss"):
    def pixel_fn(u, v):
        vein = 0.5 + 0.5 * math.sin((u * 4.0 + math.sin(v * math.tau * 2.0) * 0.25) * math.tau)
        moss = max(0.0, min(1.0, (0.26 - v) * 4.2 + math.sin(u * math.tau * 5.0) * 0.14))
        return (
            (0.84 + vein * 0.08) * (1.0 - moss) + 0.26 * moss,
            (0.83 + vein * 0.08) * (1.0 - moss) + 0.52 * moss,
            (0.78 + vein * 0.07) * (1.0 - moss) + 0.24 * moss,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.0, spec=0.22)


def make_timber_mat(name="S_Timber", c_dark=(0.24, 0.14, 0.07), c_light=(0.44, 0.27, 0.14)):
    def pixel_fn(u, v):
        grain = 0.5 + 0.5 * math.sin(u * math.tau * 14.0 + math.sin(v * math.tau * 3.0) * 1.4)
        plank = 0.88 if ((u * 5.0) % 1.0 < 0.04) else 1.0
        t = grain * 0.76
        return (
            (c_dark[0] * (1.0 - t) + c_light[0] * t) * plank,
            (c_dark[1] * (1.0 - t) + c_light[1] * t) * plank,
            (c_dark[2] * (1.0 - t) + c_light[2] * t) * plank,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.14)


def make_striped_canvas_mat(name="S_Canvas", col_a=(0.94, 0.89, 0.76), col_b=(0.24, 0.52, 0.44), stripes=8.0):
    def pixel_fn(u, v):
        stripe = int(math.floor(u * stripes)) % 2 == 0
        c = col_a if stripe else col_b
        weave = math.sin(u * math.tau * 22.0) * math.cos(v * math.tau * 22.0) * 0.018
        return (
            max(0.0, min(1.0, c[0] + weave)),
            max(0.0, min(1.0, c[1] + weave)),
            max(0.0, min(1.0, c[2] + weave)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.10)


def make_gold_mat(name="S_Gold"):
    return gpu_utils.make_ghibli_mat(name, (0.92, 0.72, 0.20), roughness=0.28, metallic=0.82, spec=0.52)


def make_iron_mat(name="S_Iron"):
    return gpu_utils.make_ghibli_mat(name, (0.20, 0.22, 0.26), roughness=0.40, metallic=0.80, spec=0.44)


def make_copper_mat(name="S_Copper"):
    return gpu_utils.make_ghibli_mat(name, (0.78, 0.40, 0.20), roughness=0.34, metallic=0.78, spec=0.48)


def make_glow_mat(name="S_Glow", base=(0.10, 0.64, 0.92), emit=(0.14, 0.76, 1.0), strength=0.52):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.08, spec=0.58)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def make_water_pool_mat(name="S_WaterPool"):
    def pixel_fn(u, v):
        r = math.hypot(u - 0.5, v - 0.5)
        rip = 0.5 + 0.5 * math.sin(r * 42.0 + math.sin(u * math.tau * 5.0) * 0.7)
        return (0.05 + rip * 0.10, 0.44 + rip * 0.18, 0.72 + rip * 0.18)

    mat = gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.14, metallic=0.04, spec=0.68)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.08, 0.52, 0.78, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.18
    return mat


def make_portal_vortex_mat(name="S_PortalVortex"):
    def pixel_fn(u, v):
        dx, dy = (u - 0.5) * 2.0, (v - 0.5) * 2.0
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        swirl = 0.5 + 0.5 * math.sin(r * 22.0 - ang * 3.0)
        ring = 0.5 + 0.5 * math.cos(r * 14.0)
        mix = min(1.0, swirl * 0.62 + ring * 0.38)
        core_b = max(0.0, 1.0 - r * 1.15)
        return (
            min(1.0, 0.05 + mix * 0.14 + core_b * 0.22),
            min(1.0, 0.26 + mix * 0.34 + core_b * 0.32),
            min(1.0, 0.66 + mix * 0.24 + core_b * 0.10),
        )

    mat = gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.14, metallic=0.10, spec=0.66)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.10, 0.52, 0.94, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.34
    return mat


def make_horiz_timber_mat(name="S_HorizOak", c_dark=(0.24, 0.14, 0.07), c_light=(0.44, 0.27, 0.14)):
    def pixel_fn(u, v):
        grain = 0.5 + 0.5 * math.sin(v * math.tau * 12.0 + math.sin(u * math.tau * 3.0) * 1.2)
        plank = 0.84 if ((v * 6.0) % 1.0 < 0.05) else 1.0
        t = grain * 0.75
        return (
            (c_dark[0] * (1.0 - t) + c_light[0] * t) * plank,
            (c_dark[1] * (1.0 - t) + c_light[1] * t) * plank,
            (c_dark[2] * (1.0 - t) + c_light[2] * t) * plank,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.15)


def make_horiz_striped_canvas_mat(name="S_HorizSail", col_a=(0.95, 0.91, 0.82), col_b=(0.78, 0.26, 0.16), stripes=6.0):
    def pixel_fn(u, v):
        stripe = int(math.floor(v * stripes)) % 2 == 0
        c = col_a if stripe else col_b
        weave = math.sin(u * math.tau * 20.0) * math.cos(v * math.tau * 20.0) * 0.016
        return (
            max(0.0, min(1.0, c[0] + weave)),
            max(0.0, min(1.0, c[1] + weave)),
            max(0.0, min(1.0, c[2] + weave)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.10)


# ==============================================================================
# CLEAN PRIMITIVES
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.014, smooth=True):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.002:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_cyl(bm, center, r1, r2, depth, segs=18, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_sphere(bm, center, radius, u_segs=16, v_segs=10, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_torus(bm, center, major_r, minor_r, maj_segs=28, min_segs=10, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    rings = []
    for i in range(maj_segs):
        a = (i / float(maj_segs)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(min_segs):
            b = (j / float(min_segs)) * math.tau
            cb, sb = math.cos(b), math.sin(b)
            r = major_r + minor_r * cb
            p = xf @ Matrix.Translation((r * ca, r * sa, minor_r * sb)).to_translation()
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(maj_segs):
        inext = (i + 1) % maj_segs
        for j in range(min_segs):
            jnext = (j + 1) % min_segs
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
            f.material_index = mat_idx
            f.smooth = smooth


def finalize_and_export(bm, name, mats, out_filename, side_uv_mats=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        force_yz = (side_uv_mats is not None and poly.material_index in side_uv_mats)
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            if force_yz:
                u, v = vco.y * 0.26 + 0.5, vco.z * 0.26
            elif az >= ax and az >= ay:
                u, v = vco.x * 0.65 + 0.5, vco.y * 0.65 + 0.5
            elif ax >= ay:
                u, v = vco.y * 0.65 + 0.5, vco.z * 0.65
            else:
                u, v = vco.x * 0.65 + 0.5, vco.z * 0.65
            uv_layer.data[li].uv = (u % 1.0, v % 1.0)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    out_path = os.path.join(CUSTOM_DIR, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    print(f"[R98_WORLD] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)}, mats={len(mats)})")


# ==============================================================================
# 1. arcane_waystone_portal.glb — Laputa Stone Portal Arch w/ Sapphire Vortex Ring
#    Matches original bounds [-2.14..2.14, z=-0.24..3.98]
# ==============================================================================
def build_waystone_portal():
    clear_scene()
    stone_m = make_stone_mat("S_PortalStone")
    marble_m = make_marble_moss_mat("S_PortalMarble")
    gold_m = make_gold_mat("S_PortalGold")
    vortex_m = make_glow_mat("S_PortalSapphire", (0.04, 0.34, 0.84), (0.08, 0.52, 0.98), strength=0.38)
    core_m = make_portal_vortex_mat("S_PortalCore")

    bm = bmesh.new()
    # Grounded 2-tier circular stone dais (-0.28..0.34m, r=2.08m)
    add_cyl(bm, (0.0, 0.0, -0.04), 2.10, 1.98, 0.48, segs=12, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.24), 1.68, 1.60, 0.16, segs=12, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.33), 1.54, 0.045, maj_segs=32, min_segs=8, mat_idx=2)
    # Twin carved monolithic arch pillars (-1.45, +1.45) with golden collars
    for sx in (-1.42, 1.42):
        add_box(bm, (sx, 0.0, 1.56), (0.58, 0.64, 2.52), mat_idx=1, bevel_w=0.04)
        add_box(bm, (sx, 0.0, 0.42), (0.74, 0.78, 0.24), mat_idx=0, bevel_w=0.03)
        add_box(bm, (sx, 0.0, 2.86), (0.72, 0.76, 0.22), mat_idx=0, bevel_w=0.03)
        for rz in (1.15, 2.10):
            add_box(bm, (sx, 0.0, rz), (0.64, 0.70, 0.10), mat_idx=2, bevel_w=0.015)
    # Curved Laputa keystone arch spanning top (z=2.92..3.94m)
    for ai in range(7):
        th = math.pi * (0.12 + 0.76 * (ai / 6.0))
        ax = math.cos(th) * 1.46
        az = 2.38 + math.sin(th) * 1.38
        add_box(bm, (ax, 0.0, az), (0.54, 0.66, 0.46), rot=(0.0, th - math.pi * 0.5, 0.0), mat_idx=0 if ai % 2 else 1, bevel_w=0.03)
    # Radiant floating keystone crystal at apex + concentric golden & sapphire portal rings!
    add_cyl(bm, (0.0, 0.0, 3.84), 0.22, 0.02, 0.30, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.54), 0.02, 0.22, 0.30, segs=6, mat_idx=3, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.88), 1.18, 0.065, maj_segs=32, min_segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_torus(bm, (0.0, 0.0, 1.88), 1.02, 0.085, maj_segs=32, min_segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 1.88), 0.96, 0.96, 0.05, segs=28, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)

    finalize_and_export(bm, "Arcane_Waystone_Portal", [stone_m, marble_m, gold_m, vortex_m, core_m], "arcane_waystone_portal.glb")


# ==============================================================================
# 2. crystal_fountain.glb — 2-Tier Healing Sanctuary Marble Fountain (-0.42..3.45m)
# ==============================================================================
def build_crystal_fountain():
    clear_scene()
    marble_m = make_marble_moss_mat("S_FountainMarble")
    stone_m = make_stone_mat("S_FountainStone")
    water_m = make_water_pool_mat("S_FountainWater")
    gold_m = make_gold_mat("S_FountainGold")
    crystal_m = make_glow_mat("S_HealingCrystal", (0.04, 0.42, 0.84), (0.08, 0.60, 0.96), strength=0.36)

    bm = bmesh.new()
    # Grounded octagonal basin base (-0.42..0.72m, r=2.48m)
    add_cyl(bm, (0.0, 0.0, -0.10), 2.50, 2.42, 0.64, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    # 8 carved marble coping wall segments forming deep recessed turquoise water basin!
    for wi in range(8):
        th = (wi + 0.5) * (math.tau / 8.0)
        add_box(bm, (math.cos(th) * 2.16, math.sin(th) * 2.16, 0.48), (0.34, 1.76, 0.56), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.03)
    add_torus(bm, (0.0, 0.0, 0.78), 2.22, 0.08, maj_segs=24, min_segs=8, mat_idx=3)
    # Lower turquoise shimmering pool surface
    add_cyl(bm, (0.0, 0.0, 0.58), 2.04, 2.04, 0.08, segs=24, mat_idx=2)
    # Central fluted marble column + upper tier bowl (0.60..2.28m)
    add_cyl(bm, (0.0, 0.0, 1.32), 0.58, 0.44, 1.42, segs=16, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 1.88), 0.62, 1.24, 0.34, segs=16, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 2.04), 1.12, 1.12, 0.06, segs=20, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 2.06), 1.22, 0.06, maj_segs=24, min_segs=8, mat_idx=3)
    # Upper spire & floating radiant Laputa healing crystal (2.06..3.42m) + 4 shimmering water cascade arcs!
    add_cyl(bm, (0.0, 0.0, 2.42), 0.32, 0.18, 0.68, segs=12, mat_idx=0)
    add_torus(bm, (0.0, 0.0, 2.74), 0.24, 0.04, maj_segs=18, min_segs=8, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 3.16), 0.26, 0.015, 0.52, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm, (0.0, 0.0, 2.74), 0.015, 0.26, 0.32, segs=6, mat_idx=4, smooth=False)
    for si in range(4):
        th = si * (math.pi * 0.5)
        add_cyl(bm, (math.cos(th) * 1.24, math.sin(th) * 1.24, 1.34), 0.095, 0.052, 1.34, segs=10, rot=(-math.sin(th) * 0.16, math.cos(th) * 0.16, 0.0), mat_idx=2)

    finalize_and_export(bm, "Crystal_Fountain", [marble_m, stone_m, water_m, gold_m, crystal_m], "crystal_fountain.glb")


# ==============================================================================
# 3. fantasy_adventurer_tent.glb — Miyazaki Striped Explorer Pavilion Tent (-0.68..3.42m)
# ==============================================================================
def build_adventurer_tent():
    clear_scene()
    canvas_m = make_striped_canvas_mat("S_TentCanvas", (0.95, 0.90, 0.78), (0.18, 0.50, 0.42), stripes=10.0)
    trim_m = make_striped_canvas_mat("S_TentTrim", (0.80, 0.30, 0.16), (0.94, 0.76, 0.28), stripes=6.0)
    timber_m = make_horiz_timber_mat("S_TentWood")
    gold_m = make_gold_mat("S_TentBrass")
    lantern_m = make_glow_mat("S_TentLantern", (0.96, 0.62, 0.14), (1.0, 0.68, 0.16), strength=0.46)

    bm = bmesh.new()
    # Clean low timber rim (-0.52..0.06m) so zero float on hills while staying crisp on meadow grass!
    add_cyl(bm, (0.0, 0.0, -0.23), 2.30, 2.24, 0.58, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    # 8-sided tapered pavilion walls (0.04..1.66m) + steep conical scalloped canopy (1.66..3.26m)
    add_cyl(bm, (0.0, 0.0, 0.85), 2.18, 2.02, 1.62, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 2.46), 2.44, 0.12, 1.62, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    # Decorative terracotta-gold valance skirt around eaves + brass finial pennant at peak!
    add_cyl(bm, (0.0, 0.0, 1.64), 2.46, 2.40, 0.22, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.44), 0.045, 0.03, 0.56, segs=10, mat_idx=2)
    add_sphere(bm, (0.0, 0.0, 3.30), 0.13, u_segs=12, v_segs=8, mat_idx=3)
    add_box(bm, (0.36, 0.0, 3.58), (0.68, 0.04, 0.24), rot=(0.0, 0.0, 0.12), mat_idx=1, bevel_w=0.008)
    # Welcoming parted canvas entrance archway + cozy golden interior glow + timber porch awning (-Y front!)
    for sx in (-0.74, 0.74):
        add_cyl(bm, (sx, -2.14, 0.94), 0.075, 0.065, 1.76, segs=10, mat_idx=2)
        add_box(bm, (sx * 0.72, -1.96, 0.86), (0.42, 0.16, 1.54), rot=(0.0, -0.14 if sx < 0 else 0.14, 0.0), mat_idx=1, bevel_w=0.020)
    add_box(bm, (0.0, -1.94, 0.78), (0.86, 0.10, 1.44), mat_idx=4, bevel_w=0.015)
    add_box(bm, (0.0, -2.18, 1.80), (1.78, 0.62, 0.10), rot=(0.28, 0.0, 0.0), mat_idx=1, bevel_w=0.015)
    add_cyl(bm, (0.76, -2.36, 1.48), 0.11, 0.13, 0.24, segs=8, mat_idx=4, smooth=False)
    # Wooden expedition crate outside right side
    add_box(bm, (1.58, -1.52, 0.36), (0.60, 0.60, 0.58), rot=(0.0, 0.0, 0.28), mat_idx=2, bevel_w=0.020)

    finalize_and_export(bm, "Fantasy_Adventurer_Tent", [canvas_m, trim_m, timber_m, gold_m, lantern_m], "fantasy_adventurer_tent.glb")


# ==============================================================================
# 4. fantasy_campfire_outpost.glb — Stone Campfire + Tripod Stew Cauldron + Log Bench
#    Matches original bounds [-2.66..1.22, y=-1.33..0.89, z=-0.16..1.08]
# ==============================================================================
def build_campfire_outpost():
    clear_scene()
    stone_m = make_stone_mat("S_CampStone")
    timber_m = make_timber_mat("S_CampLogs", (0.28, 0.17, 0.08), (0.48, 0.30, 0.16))
    iron_m = make_iron_mat("S_CauldronIron")
    ember_m = make_glow_mat("S_CampEmber", (0.96, 0.34, 0.05), (1.0, 0.44, 0.06), strength=0.68)
    stew_m = make_glow_mat("S_CampStew", (0.86, 0.52, 0.14), (0.94, 0.58, 0.16), strength=0.28)
    cloth_m = make_striped_canvas_mat("S_BedrollCloth", (0.76, 0.28, 0.18), (0.92, 0.78, 0.42), stripes=6.0)

    bm = bmesh.new()
    # Grounded cobblestone camp pad around fire center (-0.45, -0.15)
    add_cyl(bm, (-0.45, -0.15, -0.06), 1.12, 1.05, 0.20, segs=12, mat_idx=0, smooth=False)
    # 10 rounded riverstones ringing the fire pit
    for ri in range(10):
        th = (ri / 10.0) * math.tau
        add_sphere(bm, (-0.45 + math.cos(th) * 0.68, -0.15 + math.sin(th) * 0.68, 0.12), 0.20, u_segs=10, v_segs=8, scale=(1.1, 0.9, 0.72), rot=(0.0, 0.0, th), mat_idx=0)
    # Crossed charred firewood logs & glowing Calcifer ember heart
    for li in range(5):
        th = (li / 5.0) * math.tau
        add_cyl(bm, (-0.45 + math.cos(th) * 0.20, -0.15 + math.sin(th) * 0.20, 0.18), 0.075, 0.06, 0.68, segs=10, rot=(0.45, 0.0, th), mat_idx=1)
    add_sphere(bm, (-0.45, -0.15, 0.18), 0.30, u_segs=12, v_segs=8, scale=(1.0, 1.0, 0.75), mat_idx=3)
    # Wrought-iron tripod & hanging simmering stew cauldron!
    for ti in range(3):
        th = (ti / 3.0) * math.tau + 0.35
        add_cyl(bm, (-0.45 + math.cos(th) * 0.44, -0.15 + math.sin(th) * 0.44, 0.56), 0.032, 0.025, 1.18, segs=8, rot=(0.36 * math.sin(th), -0.36 * math.cos(th), 0.0), mat_idx=2)
    add_sphere(bm, (-0.45, -0.15, 0.54), 0.28, u_segs=14, v_segs=10, scale=(1.0, 1.0, 0.85), mat_idx=2)
    add_cyl(bm, (-0.45, -0.15, 0.69), 0.24, 0.24, 0.05, segs=14, mat_idx=4)
    # Cozy split-log sitting bench & rolled explorer blanket to the west (-2.05, -0.25)
    add_cyl(bm, (-2.02, -0.25, 0.22), 0.24, 0.22, 1.38, segs=12, rot=(math.pi * 0.5, 0.0, 0.26), mat_idx=1)
    add_cyl(bm, (-1.92, -0.82, 0.18), 0.17, 0.17, 0.62, segs=12, rot=(0.0, math.pi * 0.5, 0.42), mat_idx=5)
    # Stacked spare firewood pile to the east (+0.78, 0.18)
    for ox, oz in [(0.74, 0.12), (0.94, 0.12), (0.84, 0.27)]:
        add_cyl(bm, (ox, 0.18, oz), 0.09, 0.085, 0.72, segs=10, rot=(math.pi * 0.5, 0.0, -0.25), mat_idx=1)

    finalize_and_export(bm, "Fantasy_Campfire_Outpost", [stone_m, timber_m, iron_m, ember_m, stew_m, cloth_m], "fantasy_campfire_outpost.glb")


# ==============================================================================
# 5. fantasy_harbor_sailboat.glb — Mediterranean Ghibli Harbor Sailboat (-0.55..7.86m)
#    Matches original bounds [-1.94..1.94, y=-3.30..4.50, z=-0.55..7.86]
# ==============================================================================
def build_harbor_sailboat():
    clear_scene()
    hull_m = make_horiz_timber_mat("S_HullOak", (0.28, 0.16, 0.08), (0.48, 0.30, 0.15))
    trim_m = make_horiz_striped_canvas_mat("S_HullCream", (0.94, 0.89, 0.78), (0.18, 0.42, 0.66), stripes=3.0)
    sail_m = make_horiz_striped_canvas_mat("S_BoatSail", (0.96, 0.92, 0.82), (0.80, 0.28, 0.18), stripes=6.0)
    deck_m = make_timber_mat("S_BoatDeck", (0.50, 0.34, 0.18), (0.68, 0.48, 0.26))
    gold_m = make_gold_mat("S_BoatBrass")
    lantern_m = make_glow_mat("S_BoatLantern", (0.98, 0.64, 0.14), (1.0, 0.70, 0.16), strength=0.48)

    bm = bmesh.new()
    # Curved lapstrake wooden boat hull built from 7 cross-section ribs (y = -3.6 bow to +3.1 stern)
    hull_stations = [
        (-3.65, 0.12, 0.02, 0.62, 1.38),
        (-2.55, 0.82, -0.35, 0.18, 1.24),
        (-1.10, 1.48, -0.52, 0.02, 1.18),
        (0.35,  1.62, -0.54, 0.00, 1.18),
        (1.75,  1.44, -0.45, 0.08, 1.28),
        (2.85,  1.06, -0.25, 0.35, 1.44),
        (3.15,  0.86, -0.10, 0.55, 1.50),
    ]
    rings = []
    for sy, hw, z_keel, z_chine, z_gunwale in hull_stations:
        pts = [
            (0.0, sy, z_keel),
            (hw * 0.72, sy, z_chine),
            (hw, sy, z_gunwale),
            (-hw, sy, z_gunwale),
            (-hw * 0.72, sy, z_chine),
        ]
        rings.append([bm.verts.new(p) for p in pts])
    for k in range(len(rings) - 1):
        for i in range(5):
            inext = (i + 1) % 5
            f = bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
            f.material_index = 0 if i != 2 else 3  # deck on top edge (2->3)!
            f.smooth = (i != 2)
    # Transom cap at stern
    f_st = bm.faces.new(rings[-1])
    f_st.material_index = 0
    f_st.smooth = False
    # Gunwale trim rail & cozy stern wheelhouse/bench cabin
    add_box(bm, (0.0, 1.85, 1.42), (2.22, 1.78, 0.58), mat_idx=1, bevel_w=0.04)
    add_box(bm, (0.0, 1.85, 1.76), (2.34, 1.90, 0.14), mat_idx=0, bevel_w=0.02)
    # Bowsprit spar jutting forward (-Y) + wooden cargo barrel on deck
    add_cyl(bm, (0.0, -3.95, 1.54), 0.09, 0.05, 1.95, segs=10, rot=(math.pi * 0.5 - 0.18, 0.0, 0.0), mat_idx=0)
    add_cyl(bm, (0.65, -0.85, 1.44), 0.28, 0.30, 0.62, segs=12, mat_idx=0)
    # Tall cedar main mast (z=1.10..7.78m) + horizontal boom + upper gaff yardarm!
    add_cyl(bm, (0.0, -0.35, 4.44), 0.14, 0.075, 6.68, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.95, 2.55), 0.075, 0.055, 3.15, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=0)
    add_cyl(bm, (0.0, 0.72, 6.32), 0.065, 0.045, 2.52, segs=10, rot=(math.pi * 0.5 - 0.20, 0.0, 0.0), mat_idx=0)

    # Pass 2: True billowing curved gaff mainsail (smooth double-sided wind-bellied cloth mesh!)
    def add_cloth_grid(pt_fn, nu, nv, thick=0.055, mat_idx=2):
        g_front, g_back = [], []
        for iu in range(nu + 1):
            row_f, row_b = [], []
            for iv in range(nv + 1):
                x, y, z = pt_fn(iu / float(nu), iv / float(nv))
                row_f.append(bm.verts.new((x + thick * 0.5, y, z)))
                row_b.append(bm.verts.new((x - thick * 0.5, y, z)))
            g_front.append(row_f)
            g_back.append(row_b)
        for iu in range(nu):
            for iv in range(nv):
                f1 = bm.faces.new((g_front[iu][iv], g_front[iu + 1][iv], g_front[iu + 1][iv + 1], g_front[iu][iv + 1]))
                f2 = bm.faces.new((g_back[iu][iv], g_back[iu][iv + 1], g_back[iu + 1][iv + 1], g_back[iu + 1][iv]))
                f1.material_index = mat_idx
                f2.material_index = mat_idx
                f1.smooth = True
                f2.smooth = True
        for iu in range(nu):
            for edge_iv in (0, nv):
                fe = bm.faces.new((g_front[iu][edge_iv], g_front[iu + 1][edge_iv], g_back[iu + 1][edge_iv], g_back[iu][edge_iv]))
                fe.material_index = mat_idx
        for iv in range(nv):
            for edge_iu in (0, nu):
                fe = bm.faces.new((g_front[edge_iu][iv], g_front[edge_iu][iv + 1], g_back[edge_iu][iv + 1], g_back[edge_iu][iv]))
                fe.material_index = mat_idx

    def mainsail_pt(u, v):
        # u=0 at mast (-0.30), u=1 at leech (+2.38 bottom -> +1.85 top); v=0 boom (2.62), v=1 gaff (6.02->6.52)
        y_end = 2.40 * (1.0 - v) + 1.85 * v
        y = -0.30 + (y_end + 0.30) * u
        z_bot = 2.60
        z_top = 6.08 + 0.46 * u
        z = z_bot + (z_top - z_bot) * v
        belly = 0.54 * math.sin(u * math.pi) * (0.35 + 0.65 * math.sin(v * math.pi))
        return (belly, y, z)

    add_cloth_grid(mainsail_pt, 6, 5, thick=0.055, mat_idx=2)

    # Pass 2: True billowing triangular jib sail tapering sharply to the bowsprit tip!
    def jib_pt(u, v):
        # v=0 foot from mast (-0.54, z=2.48) to bowsprit tip (-4.55, z=1.82); v=1 masthead (-0.42, z=6.88)
        y_foot = -0.54 + (-4.55 - (-0.54)) * u
        z_foot = 2.48 + (1.82 - 2.48) * u
        taper = max(0.03, 1.0 - v)
        y = -0.44 + (y_foot + 0.44) * taper
        z = z_foot * (1.0 - v) + 6.88 * v
        belly = 0.40 * math.sin(u * math.pi) * math.sin(v * math.pi) * taper
        return (belly, y, z)

    add_cloth_grid(jib_pt, 5, 5, thick=0.050, mat_idx=2)

    # Golden masthead finial, fluttering pennant & glowing stern lantern!
    add_sphere(bm, (0.0, -0.35, 7.80), 0.14, u_segs=12, v_segs=8, mat_idx=4)
    add_box(bm, (0.08, 0.25, 7.62), (0.04, 1.05, 0.22), rot=(0.0, 0.0, -0.10), mat_idx=2, bevel_w=0.008)
    add_cyl(bm, (0.0, 2.86, 2.08), 0.14, 0.16, 0.34, segs=8, mat_idx=5, smooth=False)

    finalize_and_export(bm, "Fantasy_Harbor_Sailboat", [hull_m, trim_m, sail_m, deck_m, gold_m, lantern_m], "fantasy_harbor_sailboat.glb", side_uv_mats={2})


# ==============================================================================
# 6. fantasy_market_stall.glb — Artisan Bazaar Stall w/ Scalloped Awning & Pots
#    Matches original bounds [-1.76..1.76, y=-0.93..1.32, z=-0.52..2.52]
# ==============================================================================
def build_market_stall():
    clear_scene()
    timber_m = make_timber_mat("S_StallOak", (0.26, 0.15, 0.07), (0.45, 0.28, 0.14))
    awning_m = make_striped_canvas_mat("S_StallAwning", (0.82, 0.26, 0.16), (0.96, 0.84, 0.42), stripes=8.0)
    pot_m = gpu_utils.make_ghibli_mat("S_TurquoisePot", (0.16, 0.62, 0.72), roughness=0.28, metallic=0.08, spec=0.55)
    spice_m = gpu_utils.make_ghibli_mat("S_SpiceSaffron", (0.92, 0.56, 0.14), roughness=0.84, spec=0.10)
    gold_m = make_gold_mat("S_StallBrass")
    lantern_m = make_glow_mat("S_StallLantern", (0.98, 0.66, 0.16), (1.0, 0.70, 0.18), strength=0.58)

    bm = bmesh.new()
    # Grounded wooden base platform (-0.52..0.10m) & heavy artisan counter table (0.10..0.92m)
    add_box(bm, (0.0, 0.15, -0.21), (3.40, 2.04, 0.62), mat_idx=0, bevel_w=0.025)
    add_box(bm, (0.0, -0.32, 0.50), (3.24, 0.94, 0.82), mat_idx=0, bevel_w=0.022)
    add_box(bm, (0.0, -0.32, 0.94), (3.44, 1.12, 0.10), mat_idx=0, bevel_w=0.015)
    # 4 sturdy timber canopy posts + top beams
    for sx in (-1.56, 1.56):
        add_box(bm, (sx, -0.78, 1.18), (0.14, 0.14, 2.16), mat_idx=0, bevel_w=0.012)
        add_box(bm, (sx, 0.96, 1.32), (0.14, 0.14, 2.44), mat_idx=0, bevel_w=0.012)
    add_box(bm, (0.0, -0.78, 2.24), (3.34, 0.14, 0.12), mat_idx=0, bevel_w=0.010)
    add_box(bm, (0.0, 0.96, 2.48), (3.34, 0.14, 0.12), mat_idx=0, bevel_w=0.010)
    # Sloped striped terracotta-and-gold awning + clean curved valance front
    add_box(bm, (0.0, 0.08, 2.40), (3.54, 2.28, 0.10), rot=(0.14, 0.0, 0.0), mat_idx=1, bevel_w=0.015, smooth=False)
    add_box(bm, (0.0, -1.04, 2.16), (3.52, 0.08, 0.24), mat_idx=1, bevel_w=0.010, smooth=False)
    # Goods on counter: Glazed turquoise amphorae, saffron spice bowls, golden bread/apples & hanging brass lanterns!
    for px, r_p in [(-1.08, 0.22), (-0.64, 0.17)]:
        add_sphere(bm, (px, -0.32, 1.18), r_p, u_segs=14, v_segs=10, scale=(1.0, 1.0, 1.25), mat_idx=2)
        add_cyl(bm, (px, -0.32, 1.44), r_p * 0.45, r_p * 0.58, 0.16, segs=12, mat_idx=2)
    for bx in (0.05, 0.68, 1.22):
        add_cyl(bm, (bx, -0.34, 1.08), 0.24, 0.28, 0.18, segs=14, mat_idx=0)
        add_sphere(bm, (bx, -0.34, 1.18), 0.23, u_segs=12, v_segs=8, scale=(1.0, 1.0, 0.55), mat_idx=3 if bx < 1.0 else 4)
    for lx in (-1.22, 1.22):
        add_cyl(bm, (lx, -0.92, 1.94), 0.11, 0.13, 0.24, segs=8, mat_idx=5, smooth=False)
        add_cyl(bm, (lx, -0.92, 2.10), 0.15, 0.04, 0.10, segs=8, mat_idx=4, smooth=False)

    finalize_and_export(bm, "Fantasy_Market_Stall", [timber_m, awning_m, pot_m, spice_m, gold_m, lantern_m], "fantasy_market_stall.glb")


# ==============================================================================
# 7. mana_crystal_barrel.glb — 16-Stave Dark Oak Keg w/ Bursting Sapphire Mana Crystals
#    Matches original bounds [-0.54..0.54, z=0..1.58]
# ==============================================================================
def build_mana_crystal_barrel():
    clear_scene()
    oak_m = make_timber_mat("S_ManaOak", (0.20, 0.13, 0.08), (0.36, 0.23, 0.14))
    brass_m = make_gold_mat("S_ManaBrass")
    crystal_m = make_glow_mat("S_ManaCrystal", (0.04, 0.38, 0.88), (0.08, 0.58, 1.0), strength=0.38)
    core_m = make_glow_mat("S_ManaCore", (0.06, 0.44, 0.84), (0.10, 0.62, 0.98), strength=0.30)

    bm = bmesh.new()
    # Bulging 16-stave oak keg body (0.0..1.04m)
    stave_rings = [(0.42, 0.0), (0.49, 0.24), (0.52, 0.52), (0.49, 0.80), (0.43, 1.04)]
    rings = []
    for r, z in stave_rings:
        ring = []
        for i in range(16):
            th = (i / 16.0) * math.tau
            ring.append(bm.verts.new((math.cos(th) * r, math.sin(th) * r, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(16):
            inext = (i + 1) % 16
            f = bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
            f.material_index = 0
            f.smooth = True
    f_b = bm.faces.new(list(reversed(rings[0])))
    f_b.material_index = 0
    f_t = bm.faces.new(rings[-1])
    f_t.material_index = 3
    # 3 heavy brass reinforced hoops with glowing rune bands
    for hz, hr in [(0.16, 0.475), (0.52, 0.528), (0.88, 0.475)]:
        add_torus(bm, (0.0, 0.0, hz), hr, 0.028, maj_segs=24, min_segs=8, mat_idx=1)
    # Dramatic cluster of 6 faceted sapphire mana crystals bursting out the top (0.98..1.58m)!
    c_specs = [
        ((0.0, 0.0, 1.28), 0.16, 0.62, (0.0, 0.0, 0.0)),
        ((0.20, 0.12, 1.22), 0.11, 0.46, (0.22, 0.28, 0.5)),
        ((-0.18, 0.16, 1.20), 0.10, 0.42, (0.26, -0.24, 1.1)),
        ((-0.20, -0.14, 1.18), 0.11, 0.44, (-0.28, -0.22, 2.0)),
        ((0.18, -0.18, 1.20), 0.10, 0.40, (-0.24, 0.26, 2.8)),
        ((0.02, 0.22, 1.16), 0.085, 0.34, (0.34, 0.06, 0.2)),
    ]
    for pos, rad, h, rot in c_specs:
        add_cyl(bm, pos, rad, 0.015, h, segs=6, rot=rot, mat_idx=2, smooth=False)

    finalize_and_export(bm, "Mana_Crystal_Barrel", [oak_m, brass_m, crystal_m, core_m], "mana_crystal_barrel.glb")


# ==============================================================================
# 8. portable_healing_campfire.glb — Player [B] Cobble Campfire + Calcifer Logs + Copper Kettle
#    Matches original bounds [-1.52..0.20, y=-0.82..0.82, z=-0.12..0.88] -> centered cleanly!
# ==============================================================================
def build_portable_campfire():
    clear_scene()
    stone_m = make_stone_mat("S_PortStone")
    timber_m = make_timber_mat("S_PortBirch", (0.36, 0.22, 0.11), (0.58, 0.40, 0.22))
    ember_m = make_glow_mat("S_PortEmber", (0.96, 0.34, 0.04), (1.0, 0.44, 0.06), strength=0.68)
    iron_m = make_iron_mat("S_PortTripod")
    copper_m = make_copper_mat("S_PortKettle")

    bm = bmesh.new()
    # Grounded ring of 9 riverstones around origin (0, 0)
    add_cyl(bm, (0.0, 0.0, -0.05), 0.78, 0.74, 0.14, segs=12, mat_idx=0, smooth=False)
    for si in range(9):
        th = (si / 9.0) * math.tau
        add_sphere(bm, (math.cos(th) * 0.56, math.sin(th) * 0.56, 0.09), 0.16, u_segs=10, v_segs=8, scale=(1.1, 0.9, 0.72), rot=(0.0, 0.0, th), mat_idx=0)
    # Tepee birch firewood logs + glowing Calcifer ember heart
    for li in range(5):
        th = (li / 5.0) * math.tau
        add_cyl(bm, (math.cos(th) * 0.18, math.sin(th) * 0.18, 0.18), 0.065, 0.05, 0.56, segs=10, rot=(0.52, 0.0, th), mat_idx=1)
    add_sphere(bm, (0.0, 0.0, 0.18), 0.24, u_segs=12, v_segs=8, scale=(1.0, 1.0, 0.82), mat_idx=2)
    # Compact iron tripod + gleaming copper healing tea/stew kettle hanging above embers!
    for ti in range(3):
        th = (ti / 3.0) * math.tau + 0.25
        add_cyl(bm, (math.cos(th) * 0.36, math.sin(th) * 0.36, 0.46), 0.025, 0.020, 0.94, segs=8, rot=(0.38 * math.sin(th), -0.38 * math.cos(th), 0.0), mat_idx=3)
    add_sphere(bm, (0.0, 0.0, 0.44), 0.21, u_segs=14, v_segs=10, scale=(1.0, 1.0, 0.80), mat_idx=4)
    add_torus(bm, (0.0, 0.0, 0.54), 0.16, 0.022, maj_segs=18, min_segs=8, mat_idx=3)

    finalize_and_export(bm, "Portable_Healing_Campfire", [stone_m, timber_m, ember_m, iron_m, copper_m], "portable_healing_campfire.glb")


def main():
    build_waystone_portal()
    build_crystal_fountain()
    build_adventurer_tent()
    build_campfire_outpost()
    build_harbor_sailboat()
    build_market_stall()
    build_mana_crystal_barrel()
    build_portable_campfire()
    print("[R98_WORLD] ALL 8 STUDIO GHIBLI OUTPOST, SANCTUARY & HARBOR SETPIECE GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
