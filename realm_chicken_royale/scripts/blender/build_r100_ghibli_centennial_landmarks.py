r"""
Round 100 (Phase 5 / v1.1 Sprint 8 — CENTENNIAL STUDIO SPRINT!) — 8 Iconic World Hero Landmarks & Gateways
Zero Cosmetic Churn! Upgrades 8 oldest Dec-16 06:33 AM skyline landmark & gateway GLBs in-place with:
- Clean unwrapped world-space UVs (ZERO per-vertex % 1.0 stretching, ZERO checkerboard, ZERO v%1 moss bands!)
- ACES-calibrated Studio Ghibli painterly PBR materials (NULL_MAT=0 across every surface)
- Deep grounded stone plinth skirts (-0.65..-1.35m) for zero slope sinking/floating
- Preserved exact named animated child nodes & Godot rotation axes:
  1. assets/models/custom/wind_boost_arch.glb           (Carved Laputa Sky-Wind Gate Archway, pillars at x=+-2.25)
  2. assets/models/custom/fantasy_stone_arch.glb        (Grand Ghibli Ivy & Lantern Stone Triumphal Arch, x=+-3.25)
  3. assets/models/custom/royal_bounty_board.glb        (Timber-Roofed Royal Guild Notice Board + spinning `BountyCrest`)
  4. assets/models/custom/victory_podium_3d.glb         (Centennial Royal Celebration Podium, flat deck y=0.72m)
  5. assets/models/custom/crystal_lighthouse_tower.glb  (Koriko Coastal Lighthouse + Y-rotating `LighthouseBeacon` @y=9.55)
  6. assets/models/custom/fantasy_clock_belltower.glb   (Half-Timbered Clock & Belltower + Z-rotating `ClockHand` @(0,6.45,1.61))
  7. assets/models/custom/fantasy_windmill_tower.glb    (Kiki/Nausicaa Valley Windmill + Z-rotating `WindmillSails` @(0,5.45,2.44))
  8. assets/models/custom/fountain_wishing_shrine.glb   (Spirited Wishing Lotus Fountain + Y-rotating `WishingLotus` @y=2.48)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r100_ghibli_centennial_landmarks.py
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
def make_stone_mat(name="M_GhibliStone", base=(0.52, 0.51, 0.48), warm=(0.68, 0.64, 0.56)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 6.0) % 1.0
        mortar = (fu < 0.062 or fu > 0.938 or fv < 0.072 or fv > 0.928)
        h = math.sin(row * 19.1 + col * 31.3) * 0.5 + 0.5
        if mortar:
            return (0.33, 0.32, 0.30)
        t = h * 0.72
        g = math.sin(u * math.tau * 7.0 + v * math.tau * 5.0) * 0.020
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + g)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + g)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + g)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.84, metallic=0.0, spec=0.14)


def make_travertine_mat(name="M_Travertine", tint=(0.80, 0.78, 0.72)):
    def pixel_fn(u, v):
        warp = math.sin(v * math.tau * 1.5 + math.cos(u * math.tau * 2.0) * 0.60)
        vein = 0.5 + 0.5 * math.sin((u * 2.2 + warp * 0.34) * math.tau)
        speck = math.sin(u * math.tau * 10.0 + v * math.tau * 7.0) * 0.015
        dv = (vein - 0.5) * 0.085 + speck
        return (
            max(0.0, min(1.0, tint[0] + dv)),
            max(0.0, min(1.0, tint[1] + dv * 0.95)),
            max(0.0, min(1.0, tint[2] + dv * 0.85)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.70, metallic=0.0, spec=0.20)


def make_plaster_mat(name="M_WarmPlaster", col=(0.88, 0.84, 0.74)):
    def pixel_fn(u, v):
        n = math.sin((u * 3.0 + math.sin(v * math.tau * 2.0) * 0.35) * math.tau) * 0.028
        n += math.cos((v * 5.0 - u * 2.0) * math.tau) * 0.018
        return (
            max(0.0, min(1.0, col[0] + n)),
            max(0.0, min(1.0, col[1] + n * 0.95)),
            max(0.0, min(1.0, col[2] + n * 0.85)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.14)


def make_wood_mat(name="M_OakTimber", base=(0.38, 0.24, 0.14), grain=(0.48, 0.32, 0.19)):
    def pixel_fn(u, v):
        plank = math.floor(v * 6.0)
        fv = (v * 6.0) % 1.0
        seam = (fv < 0.055 or fv > 0.945)
        w = 0.5 + 0.5 * math.sin((u * 2.0 + math.sin(v * math.tau * 6.0) * 0.15 + plank * 0.37) * math.tau)
        if seam:
            return (base[0] * 0.55, base[1] * 0.55, base[2] * 0.55)
        return (
            base[0] * (1.0 - w * 0.7) + grain[0] * (w * 0.7),
            base[1] * (1.0 - w * 0.7) + grain[1] * (w * 0.7),
            base[2] * (1.0 - w * 0.7) + grain[2] * (w * 0.7),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.18)


def make_shingle_mat(name="M_TerracottaRoof", c1=(0.74, 0.30, 0.20), c2=(0.86, 0.42, 0.24)):
    def pixel_fn(u, v):
        row = math.floor(v * 8.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 8.0 + off)
        fu, fv = (u * 8.0 + off) % 1.0, (v * 8.0) % 1.0
        edge = (fv < 0.08 or fu < 0.05)
        h = math.sin(row * 13.7 + col * 23.1) * 0.5 + 0.5
        if edge:
            return (c1[0] * 0.58, c1[1] * 0.58, c1[2] * 0.58)
        t = h * 0.78
        return (
            c1[0] * (1.0 - t) + c2[0] * t,
            c1[1] * (1.0 - t) + c2[1] * t,
            c1[2] * (1.0 - t) + c2[2] * t,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.20)


def make_foliage_mat(name="M_GhibliIvy", c1=(0.20, 0.48, 0.24), c2=(0.34, 0.64, 0.30)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.45) * math.tau)
        return (
            c1[0] * (1.0 - n) + c2[0] * n,
            c1[1] * (1.0 - n) + c2[1] * n,
            c1[2] * (1.0 - n) + c2[2] * n,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.14)


def make_gold_mat(name="M_GhibliGold"):
    return gpu_utils.make_ghibli_mat(name, (0.90, 0.70, 0.20), roughness=0.28, metallic=0.82, spec=0.56)


def make_copper_mat(name="M_CopperPatina"):
    return gpu_utils.make_ghibli_mat(name, (0.24, 0.56, 0.50), roughness=0.42, metallic=0.58, spec=0.42)


def make_velvet_mat(name="M_Velvet", col=(0.72, 0.16, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.78, metallic=0.0, spec=0.14)


def make_canvas_mat(name="M_SailCanvas", col=(0.92, 0.88, 0.76)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.82, metallic=0.0, spec=0.12)


def make_glow_mat(name="M_Glow", base=(0.06, 0.44, 0.88), emit=(0.10, 0.62, 1.0), strength=0.42):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.06, spec=0.60)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


# ==============================================================================
# CLEAN PRIMITIVES & UNSTRETCHED RAW UV EXPORT
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.015, smooth=True):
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


def bmesh_to_obj(bm, name, mats, uv_scale=0.50, location=(0.0, 0.0, 0.0)):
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
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = vco.x * uv_scale + 0.5, vco.y * uv_scale + 0.5
            elif ax >= ay:
                u, v = vco.y * uv_scale + 0.5, vco.z * uv_scale
            else:
                u, v = vco.x * uv_scale + 0.5, vco.z * uv_scale
            uv_layer.data[li].uv = (u, v)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj


def export_scene_glb(out_filename):
    out_path = os.path.join(CUSTOM_DIR, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    total_v = sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == "MESH")
    total_m = len(bpy.data.materials)
    print(f"[R100_CENTENNIAL] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. wind_boost_arch.glb — Carved Laputa Sky-Wind Gate Archway
#    Pillars at x=+-2.25, clear passage x in [-1.6..1.6], z=0..4.95m
# ==============================================================================
def build_wind_boost_arch():
    clear_scene()
    stone_m = make_stone_mat("M_WindGateStone", (0.50, 0.53, 0.52), (0.64, 0.66, 0.62))
    marble_m = make_travertine_mat("M_WindGateTravertine", (0.81, 0.80, 0.74))
    gold_m = make_gold_mat("M_WindGateBrass")
    emerald_m = make_glow_mat("M_WindGateEmerald", (0.08, 0.66, 0.46), (0.14, 0.82, 0.58), strength=0.44)
    sapphire_m = make_glow_mat("M_WindGateSapphire", (0.06, 0.46, 0.88), (0.10, 0.64, 1.0), strength=0.42)

    bm = bmesh.new()
    # Twin carved Laputa piers at x = -2.25 and +2.25 with deep grounded stone plinths
    for sx in (-1.0, 1.0):
        px = sx * 2.25
        add_cyl(bm, (px, 0.0, -0.22), 0.72, 0.64, 1.18, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
        add_box(bm, (px, 0.0, 0.50), (1.06, 1.06, 0.28), mat_idx=1, bevel_w=0.03)
        add_torus(bm, (px, 0.0, 0.66), 0.52, 0.042, maj_segs=20, min_segs=8, mat_idx=2)
        add_cyl(bm, (px, 0.0, 1.72), 0.44, 0.39, 2.12, segs=10, mat_idx=1, smooth=False)
        add_torus(bm, (px, 0.0, 1.75), 0.44, 0.036, maj_segs=20, min_segs=8, mat_idx=2)
        add_box(bm, (px, 0.0, 2.84), (1.04, 1.04, 0.26), mat_idx=0, bevel_w=0.03)
        # Swept Laputa outer brass aero-winglet + glowing emerald rune crystal on each pillar
        add_cyl(bm, (px + sx * 0.52, 0.0, 2.25), 0.05, 0.14, 1.15, segs=6, rot=(0.0, sx * 0.42, 0.0), mat_idx=2, smooth=False)
        add_cyl(bm, (px + sx * 0.44, 0.0, 3.32), 0.20, 0.015, 0.58, segs=6, rot=(0.0, sx * 0.16, 0.0), mat_idx=3, smooth=False)
        for sy in (-0.43, 0.43):
            add_cyl(bm, (px, sy, 1.75), 0.09, 0.02, 0.46, segs=4, mat_idx=3, smooth=False)
            add_cyl(bm, (px, sy, 1.35), 0.02, 0.09, 0.36, segs=4, mat_idx=3, smooth=False)

    # Segmented sculpted semicircular Laputa travertine & gold arch ring (center z=2.75, r=2.25 -> apex 5.0m)
    segs = 13
    for i in range(segs):
        t = (i + 0.5) / float(segs)
        ang = math.pi * (1.0 - t)
        ax = math.cos(ang) * 2.25
        az = 2.72 + math.sin(ang) * 2.02
        tilt = math.pi * 0.5 - ang
        is_key = (i == segs // 2)
        bw = 0.64 if is_key else 0.56
        bh = 0.72 if is_key else 0.54
        add_box(bm, (ax, 0.0, az), (bw, 0.74 if is_key else 0.62, bh), rot=(0.0, tilt, 0.0), mat_idx=0 if is_key else 1, bevel_w=0.03)
        if i % 2 == 1:
            add_box(bm, (ax, 0.0, az), (0.12, 0.70, 0.60), rot=(0.0, tilt, 0.0), mat_idx=2, bevel_w=0.012)

    # Crown astrolabe ring & radiant floating sapphire-emerald sky-wind crystal at the apex (z=5.10..5.75m)!
    add_torus(bm, (0.0, 0.0, 5.26), 0.46, 0.038, maj_segs=24, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 5.44), 0.22, 0.015, 0.48, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm, (0.0, 0.0, 5.04), 0.015, 0.22, 0.34, segs=6, mat_idx=4, smooth=False)

    bmesh_to_obj(bm, "WindBoostArch", [stone_m, marble_m, gold_m, emerald_m, sapphire_m], uv_scale=0.45)
    export_scene_glb("wind_boost_arch.glb")


# ==============================================================================
# 2. fantasy_stone_arch.glb — Grand Ghibli Ivy & Lantern Triumphal Road Arch
#    Pillars at x=+-3.25, clear road passage, height 0..7.25m
# ==============================================================================
def build_fantasy_stone_arch():
    clear_scene()
    stone_m = make_stone_mat("M_ArchStone", (0.50, 0.49, 0.46), (0.66, 0.63, 0.55))
    trim_m = make_travertine_mat("M_ArchTrim", (0.76, 0.73, 0.66))
    wood_m = make_wood_mat("M_ArchOak")
    ivy_m = make_foliage_mat("M_ArchIvy")
    gold_m = make_gold_mat("M_ArchBrass")
    lantern_m = make_glow_mat("M_ArchLantern", (0.98, 0.72, 0.20), (1.0, 0.78, 0.26), strength=0.46)

    bm = bmesh.new()
    for sx in (-1.0, 1.0):
        px = sx * 3.25
        # Deep grounded buttressed stone pier (-0.85..+3.95m)
        add_box(bm, (px, 0.0, -0.15), (1.88, 1.88, 1.40), mat_idx=0, bevel_w=0.05)
        add_box(bm, (px, 0.0, 2.15), (1.42, 1.42, 3.25), mat_idx=0, bevel_w=0.04)
        add_box(bm, (px, 0.0, 3.86), (1.76, 1.76, 0.34), mat_idx=1, bevel_w=0.03)
        # Side buttress rib & warm oak lantern bracket + glowing brass lantern hanging toward passage!
        add_box(bm, (px + sx * 0.78, 0.0, 1.35), (0.48, 0.96, 1.95), rot=(0.0, sx * 0.16, 0.0), mat_idx=0, bevel_w=0.04)
        add_box(bm, (px - sx * 0.88, 0.0, 3.35), (0.62, 0.14, 0.14), mat_idx=2, bevel_w=0.015)
        add_cyl(bm, (px - sx * 1.12, 0.0, 3.08), 0.03, 0.03, 0.42, segs=8, mat_idx=4)
        add_cyl(bm, (px - sx * 1.12, 0.0, 2.76), 0.18, 0.15, 0.32, segs=6, mat_idx=5, smooth=False)
        add_cyl(bm, (px - sx * 1.12, 0.0, 2.98), 0.26, 0.04, 0.18, segs=6, mat_idx=4, smooth=False)

    # Grand vaulted voussoir stone arch ring (r=3.25, z=3.80..6.95m)
    segs = 15
    for i in range(segs):
        t = (i + 0.5) / float(segs)
        ang = math.pi * (1.0 - t)
        ax = math.cos(ang) * 3.25
        az = 3.78 + math.sin(ang) * 2.86
        tilt = math.pi * 0.5 - ang
        is_key = (i == segs // 2)
        add_box(bm, (ax, 0.0, az), (0.82 if is_key else 0.74, 1.24 if is_key else 1.08, 0.98 if is_key else 0.78), rot=(0.0, tilt, 0.0), mat_idx=1 if (i % 2 == 0 or is_key) else 0, bevel_w=0.04)
    # Golden royal emblem crest on keystone front & back
    for sy in (-0.64, 0.64):
        add_torus(bm, (0.0, sy, 6.64), 0.34, 0.052, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
        add_sphere(bm, (0.0, sy, 6.64), 0.14, u_segs=10, v_segs=8, mat_idx=5)
    # Lush sculpted Studio Ghibli ivy clusters & trailing vines draping upper arch shoulders
    ivy_spots = [
        (-2.55, 0.58, 5.15, 0.48), (-2.10, 0.54, 5.65, 0.42), (-2.90, -0.58, 4.45, 0.46),
        (2.45, -0.56, 5.25, 0.48), (1.95, -0.54, 5.82, 0.40), (2.92, 0.58, 4.35, 0.44),
        (-0.85, 0.54, 6.96, 0.36), (0.95, -0.52, 6.92, 0.34),
    ]
    for ix, iy, iz, ir in ivy_spots:
        add_sphere(bm, (ix, iy, iz), ir, u_segs=12, v_segs=8, scale=(1.25, 0.82, 0.85), mat_idx=3)

    bmesh_to_obj(bm, "FantasyStoneArch", [stone_m, trim_m, wood_m, ivy_m, gold_m, lantern_m], uv_scale=0.35)
    export_scene_glb("fantasy_stone_arch.glb")


# ==============================================================================
# 3. royal_bounty_board.glb — Timber-Roofed Royal Guild Notice Board + `BountyCrest`
#    Matches bounds x in [-1.25..1.25], z=-0.65..3.25m, `BountyCrest` at (0, 0, 2.92)
# ==============================================================================
def build_royal_bounty_board():
    clear_scene()
    stone_m = make_stone_mat("M_BoardStone", (0.50, 0.50, 0.48), (0.64, 0.62, 0.56))
    wood_m = make_wood_mat("M_BoardOak", (0.36, 0.22, 0.12), (0.48, 0.30, 0.16))
    roof_m = make_shingle_mat("M_BoardRoof", (0.72, 0.28, 0.18), (0.86, 0.40, 0.22))
    parch_m = make_plaster_mat("M_BountyParchment", (0.92, 0.86, 0.70))
    crimson_m = make_velvet_mat("M_WaxSeal", (0.74, 0.14, 0.18))
    gold_m = make_gold_mat("M_BoardGold")
    gem_m = make_glow_mat("M_BoardSapphire", (0.06, 0.46, 0.90), (0.10, 0.66, 1.0), strength=0.44)

    bm = bmesh.new()
    # Grounded twin stone footing plinths (-0.65..+0.32m) & sturdy carved timber posts
    for sx in (-1.02, 1.02):
        add_box(bm, (sx, 0.0, -0.16), (0.52, 0.58, 0.98), mat_idx=0, bevel_w=0.03)
        add_box(bm, (sx, 0.0, 1.38), (0.20, 0.20, 2.18), mat_idx=1, bevel_w=0.02)
        add_box(bm, (sx * 0.72, 0.0, 2.12), (0.46, 0.12, 0.12), rot=(0.0, sx * 0.65, 0.0), mat_idx=1, bevel_w=0.01)
    # Recessed oak plank notice board & horizontal frame rails
    add_box(bm, (0.0, 0.0, 1.46), (1.94, 0.12, 1.24), mat_idx=1, bevel_w=0.015)
    add_box(bm, (0.0, 0.0, 2.12), (2.22, 0.22, 0.16), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 0.80), (2.18, 0.20, 0.14), mat_idx=1, bevel_w=0.02)
    # 5 Hand-Pinned Parchment Bounty Scrolls + Crimson Wax Seals on BOTH sides (front -Y & back +Y!)
    scrolls = [
        (-0.62, 1.66, 0.06, 0.36, 0.44),
        (-0.12, 1.72, -0.05, 0.38, 0.48),
        (0.46, 1.64, 0.08, 0.40, 0.46),
        (-0.42, 1.14, -0.06, 0.44, 0.38),
        (0.28, 1.12, 0.04, 0.42, 0.36),
    ]
    for side in (-1.0, 1.0):
        for sx, sz, srot, sw, sh in scrolls:
            add_box(bm, (sx, side * 0.08, sz), (sw, 0.022, sh), rot=(0.0, srot, 0.0), mat_idx=3, bevel_w=0.004)
            add_sphere(bm, (sx, side * 0.10, sz + sh * 0.36), 0.036, u_segs=8, v_segs=6, mat_idx=4)
    # Pitched Studio Ghibli terracotta-shingle awning roof (z=2.16..2.68m) + golden ridge cap
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, side * 0.28, 2.42), (2.52, 0.68, 0.10), rot=(side * -0.52, 0.0, 0.0), mat_idx=2, bevel_w=0.015)
    add_box(bm, (0.0, 0.0, 2.62), (2.56, 0.16, 0.12), mat_idx=5, bevel_w=0.015)
    # Warm hanging lantern bracket on right post
    add_box(bm, (1.28, 0.0, 2.18), (0.36, 0.09, 0.09), mat_idx=1, bevel_w=0.01)
    add_cyl(bm, (1.42, 0.0, 1.94), 0.12, 0.10, 0.24, segs=6, mat_idx=6, smooth=False)
    add_cyl(bm, (1.42, 0.0, 2.10), 0.17, 0.03, 0.12, segs=6, mat_idx=5, smooth=False)

    mats = [stone_m, wood_m, roof_m, parch_m, crimson_m, gold_m, gem_m]
    bmesh_to_obj(bm, "RoyalBountyBoardBase", mats, uv_scale=0.65)

    # Named spinning/bobbing child node `BountyCrest` at (0, 0, 2.92) in Blender -> (0, 2.92, 0) in Godot!
    bm_c = bmesh.new()
    add_torus(bm_c, (0.0, 0.0, 0.0), 0.22, 0.038, maj_segs=22, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
    add_cyl(bm_c, (0.0, 0.0, 0.0), 0.14, 0.14, 0.07, segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6, smooth=False)
    for pi in range(4):
        th = pi * (math.pi * 0.5)
        add_cyl(bm_c, (math.cos(th) * 0.28, 0.0, math.sin(th) * 0.28), 0.045, 0.01, 0.14, segs=6, rot=(0.0, -th + math.pi * 0.5, 0.0), mat_idx=5, smooth=False)
    bmesh_to_obj(bm_c, "BountyCrest", mats, uv_scale=1.0, location=(0.0, 0.0, 2.92))

    export_scene_glb("royal_bounty_board.glb")


# ==============================================================================
# 4. victory_podium_3d.glb — Centennial Royal Celebration Podium
#    Matches bounds radius 1.80m, flat landing deck at exact z = 0.72m!
# ==============================================================================
def build_victory_podium_3d():
    clear_scene()
    stone_m = make_stone_mat("M_PodiumStone", (0.56, 0.55, 0.50), (0.72, 0.69, 0.62))
    marble_m = make_travertine_mat("M_PodiumMarble", (0.84, 0.81, 0.74))
    gold_m = make_gold_mat("M_PodiumGold")
    velvet_m = make_velvet_mat("M_PodiumCrimson", (0.74, 0.14, 0.20))
    sapphire_m = make_glow_mat("M_PodiumSapphire", (0.06, 0.46, 0.90), (0.10, 0.66, 1.0), strength=0.40)

    bm = bmesh.new()
    # Grounded 2-tier 12-sided royal marble & stone dais (-0.50..+0.72m)
    add_cyl(bm, (0.0, 0.0, -0.10), 1.84, 1.76, 0.80, segs=12, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.30), 1.74, 0.045, maj_segs=32, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.51), 1.54, 1.48, 0.42, segs=12, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.71), 1.48, 0.042, maj_segs=32, min_segs=8, mat_idx=2)
    # Plush royal crimson velvet celebration rug & golden inlay rings flush at z=0.72m
    add_cyl(bm, (0.0, 0.0, 0.718), 1.24, 1.24, 0.012, segs=24, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 0.722), 1.24, 0.022, maj_segs=32, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 0.722), 0.76, 0.018, maj_segs=24, min_segs=8, mat_idx=4)
    # 6 low ornate golden star-finial rim posts around the outer dais edge (clear of player center!)
    for pi in range(6):
        th = (pi / 6.0) * math.tau + math.pi / 6.0
        px, py = math.cos(th) * 1.58, math.sin(th) * 1.58
        add_cyl(bm, (px, py, 0.56), 0.10, 0.08, 0.52, segs=8, mat_idx=2)
        add_sphere(bm, (px, py, 0.86), 0.085, u_segs=10, v_segs=8, mat_idx=4)

    bmesh_to_obj(bm, "VictoryPodium3D", [stone_m, marble_m, gold_m, velvet_m, sapphire_m], uv_scale=0.55)
    export_scene_glb("victory_podium_3d.glb")


# ==============================================================================
# 5. crystal_lighthouse_tower.glb — Koriko Coastal Studio Ghibli Lighthouse
#    Matches bounds r=2.55, z=-1.0..11.35m + rotating `LighthouseBeacon` @(0,0,9.55)
# ==============================================================================
def build_crystal_lighthouse_tower():
    clear_scene()
    stone_m = make_stone_mat("M_LHBastion", (0.50, 0.52, 0.52), (0.64, 0.64, 0.60))
    plaster_m = make_plaster_mat("M_LHPlaster", (0.88, 0.85, 0.78))
    coral_m = make_shingle_mat("M_LHCoralBand", (0.76, 0.28, 0.22), (0.86, 0.36, 0.26))
    wood_m = make_wood_mat("M_LHTimber")
    copper_m = make_copper_mat("M_LHCopperRoof")
    gold_m = make_gold_mat("M_LHBrass")
    beacon_m = make_glow_mat("M_LHSapphireBeacon", (0.08, 0.56, 0.96), (0.18, 0.76, 1.0), strength=0.50)

    bm = bmesh.new()
    # Deep seaside stone bastion foundation (-1.05..+1.85m, r=2.56m)
    add_cyl(bm, (0.0, 0.0, 0.40), 2.58, 2.26, 2.90, segs=12, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.86), 2.24, 0.09, maj_segs=28, min_segs=8, mat_idx=5)
    # Tapered classic Koriko coastal lighthouse shaft with alternating cream & coral-red bands (1.85..8.30m)
    bands = [
        (2.48, 2.02, 1.88, 1.28, 1),
        (3.66, 1.88, 1.75, 1.12, 2),
        (4.84, 1.75, 1.62, 1.26, 1),
        (6.02, 1.62, 1.49, 1.12, 2),
        (7.20, 1.49, 1.36, 1.26, 1),
        (8.08, 1.36, 1.32, 0.52, 0),
    ]
    for bz, br1, br2, bh, bmat in bands:
        add_cyl(bm, (0.0, 0.0, bz), br1, br2, bh, segs=16, mat_idx=bmat)
    # Arched wooden coastal door + stone surround at front (-Y) + 3 climbing porthole windows!
    add_box(bm, (0.0, -2.18, 0.96), (1.16, 0.36, 1.72), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -2.28, 0.92), (0.84, 0.24, 1.48), mat_idx=3, bevel_w=0.02)
    for wy, wz, wr in [(-1.82, 3.65, 0.30), (1.64, 5.45, 0.28), (-1.46, 7.15, 0.26)]:
        add_torus(bm, (0.0, wy, wz), wr, 0.045, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
        add_cyl(bm, (0.0, wy * 0.98, wz), wr * 0.85, wr * 0.85, 0.10, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    # Cantilevered gallery deck (z=8.45m) with 12 timber corbels & brass railing posts!
    add_cyl(bm, (0.0, 0.0, 8.42), 1.50, 1.98, 0.32, segs=16, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 8.62), 1.98, 1.98, 0.10, segs=16, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 9.26), 1.90, 0.042, maj_segs=28, min_segs=8, mat_idx=5)
    for ri in range(12):
        th = (ri / 12.0) * math.tau
        add_cyl(bm, (math.cos(th) * 1.90, math.sin(th) * 1.90, 8.95), 0.036, 0.036, 0.62, segs=8, mat_idx=5)
    # Open 6-pillar lantern room frame (8.65..10.35m) so the rotating LighthouseBeacon glows brightly!
    for li in range(6):
        th = (li / 6.0) * math.tau
        add_cyl(bm, (math.cos(th) * 1.18, math.sin(th) * 1.18, 9.52), 0.075, 0.075, 1.72, segs=8, mat_idx=5)
    # Oxidized copper-teal Studio Ghibli cupola dome roof (10.35..11.42m) + golden lightning finial!
    add_cyl(bm, (0.0, 0.0, 10.42), 1.46, 1.32, 0.22, segs=12, mat_idx=5, smooth=False)
    add_cyl(bm, (0.0, 0.0, 10.92), 1.32, 0.12, 0.82, segs=12, mat_idx=4)
    add_sphere(bm, (0.0, 0.0, 11.34), 0.16, u_segs=12, v_segs=8, mat_idx=5)
    add_cyl(bm, (0.0, 0.0, 11.62), 0.04, 0.01, 0.52, segs=8, mat_idx=5)

    mats = [stone_m, plaster_m, coral_m, wood_m, copper_m, gold_m, beacon_m]
    bmesh_to_obj(bm, "LighthouseTowerMesh", mats, uv_scale=0.35)

    # Named Y-rotating child node `LighthouseBeacon` at Blender (0, 0, 9.55) -> Godot (0, 9.55, 0)!
    bm_b = bmesh.new()
    add_cyl(bm_b, (0.0, 0.0, 0.30), 0.44, 0.02, 0.62, segs=6, mat_idx=6, smooth=False)
    add_cyl(bm_b, (0.0, 0.0, -0.28), 0.02, 0.44, 0.54, segs=6, mat_idx=6, smooth=False)
    add_torus(bm_b, (0.0, 0.0, 0.0), 0.66, 0.048, maj_segs=24, min_segs=8, rot=(0.35, 0.0, 0.0), mat_idx=5)
    add_torus(bm_b, (0.0, 0.0, 0.0), 0.58, 0.036, maj_segs=22, min_segs=8, rot=(-0.45, 0.60, 0.0), mat_idx=5)
    bmesh_to_obj(bm_b, "LighthouseBeacon", mats, uv_scale=0.80, location=(0.0, 0.0, 9.55))

    export_scene_glb("crystal_lighthouse_tower.glb")


# ==============================================================================
# 6. fantasy_clock_belltower.glb — Grand Half-Timbered Clock & Belltower
#    Matches bounds [-2.42..2.42, z=-1.35..11.65m] + Z-rotating `ClockHand` @(0,-1.61,6.45)
# ==============================================================================
def build_fantasy_clock_belltower():
    clear_scene()
    stone_m = make_stone_mat("M_ClockStone", (0.50, 0.49, 0.46), (0.64, 0.62, 0.56))
    plaster_m = make_plaster_mat("M_ClockPlaster", (0.88, 0.84, 0.74))
    wood_m = make_wood_mat("M_ClockTimber", (0.30, 0.19, 0.11), (0.42, 0.27, 0.16))
    slate_m = make_shingle_mat("M_ClockSlateRoof", (0.18, 0.34, 0.54), (0.26, 0.46, 0.68))
    gold_m = make_gold_mat("M_ClockGold")
    dial_m = make_plaster_mat("M_ClockDialFace", (0.94, 0.90, 0.80))

    bm = bmesh.new()
    # Deep grounded cobblestone base bastion (-1.35..+2.85m)
    add_box(bm, (0.0, 0.0, 0.72), (3.85, 3.85, 4.14), mat_idx=0, bevel_w=0.06)
    add_box(bm, (0.0, 0.0, 2.86), (4.16, 4.16, 0.28), mat_idx=2, bevel_w=0.03)
    # Arched oak tower portal at front (-Y)
    add_box(bm, (0.0, -1.96, 1.05), (1.36, 0.24, 1.98), mat_idx=2, bevel_w=0.03)
    add_box(bm, (0.0, -1.98, 0.96), (1.02, 0.18, 1.72), mat_idx=2, bevel_w=0.02)
    # Half-timbered cream plaster tower shaft (2.96..8.00m, 3.04x3.04m) with bold oak corner beams!
    add_box(bm, (0.0, 0.0, 5.48), (3.04, 3.04, 5.04), mat_idx=1, bevel_w=0.04)
    for cx in (-1.52, 1.52):
        for cy in (-1.52, 1.52):
            add_box(bm, (cx, cy, 5.48), (0.26, 0.26, 5.10), mat_idx=2, bevel_w=0.02)
    for tz in (4.35, 5.45, 7.65):
        add_box(bm, (0.0, 0.0, tz), (3.24, 3.24, 0.22), mat_idx=2, bevel_w=0.02)
    # 4-Sided Ornate Ghibli Clock Faces (z=6.45m, front dial at Blender y=-1.55m -> Godot z=+1.55m!)
    for fi in range(4):
        th = fi * (math.pi * 0.5)
        fx, fy = math.sin(th) * 1.55, -math.cos(th) * 1.55
        rot_d = (math.pi * 0.5, 0.0, th)
        add_cyl(bm, (fx, fy, 6.45), 0.92, 0.92, 0.10, segs=24, rot=rot_d, mat_idx=5)
        add_torus(bm, (fx * 1.02, fy * 1.02, 6.45), 0.92, 0.068, maj_segs=28, min_segs=8, rot=rot_d, mat_idx=4)
        for hi in range(12):
            ha = (hi / 12.0) * math.tau
            hx = fx * 1.03 + math.cos(th) * math.cos(ha) * 0.72
            hy = fy * 1.03 + math.sin(th) * math.cos(ha) * 0.72
            hz = 6.45 + math.sin(ha) * 0.72
            add_sphere(bm, (hx, hy, hz), 0.052 if hi % 3 == 0 else 0.032, u_segs=8, v_segs=6, mat_idx=4)
    # Open 4-Corner Belfry Arch Chamber (8.00..9.62m) housing gleaming hanging Golden-Bronze Bell!
    add_box(bm, (0.0, 0.0, 8.05), (3.62, 3.62, 0.28), mat_idx=2, bevel_w=0.03)
    for cx in (-1.38, 1.38):
        for cy in (-1.38, 1.38):
            add_box(bm, (cx, cy, 8.85), (0.34, 0.34, 1.48), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 0.0, 9.64), (3.56, 3.56, 0.24), mat_idx=2, bevel_w=0.03)
    # Hanging Bronze Cathedral Bell in center of belfry!
    add_cyl(bm, (0.0, 0.0, 8.92), 0.58, 0.28, 0.84, segs=16, mat_idx=4)
    add_torus(bm, (0.0, 0.0, 8.54), 0.56, 0.06, maj_segs=20, min_segs=8, mat_idx=4)
    add_sphere(bm, (0.0, 0.0, 8.46), 0.14, u_segs=10, v_segs=8, mat_idx=2)
    # Steep Cobalt-Slate Pyramidal Ghibli Spire Roof (9.74..11.65m) + Golden Finial!
    add_cyl(bm, (0.0, 0.0, 10.68), 2.55, 0.12, 1.92, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=3, smooth=False)
    add_sphere(bm, (0.0, 0.0, 11.68), 0.18, u_segs=12, v_segs=8, mat_idx=4)
    add_cyl(bm, (0.0, 0.0, 12.02), 0.04, 0.01, 0.62, segs=8, mat_idx=4)

    mats = [stone_m, plaster_m, wood_m, slate_m, gold_m, dial_m]
    bmesh_to_obj(bm, "ClockTowerBody", mats, uv_scale=0.35)

    # Named Z-rotating child node `ClockHand` at Blender (0, -1.61, 6.45) -> Godot (0, 6.45, +1.61)!
    bm_h = bmesh.new()
    add_box(bm_h, (0.0, 0.0, 0.24), (0.08, 0.05, 0.68), mat_idx=4, bevel_w=0.01)
    add_box(bm_h, (0.20, 0.0, 0.0), (0.48, 0.05, 0.08), mat_idx=4, bevel_w=0.01)
    add_sphere(bm_h, (0.0, 0.0, 0.0), 0.09, u_segs=10, v_segs=8, mat_idx=4)
    bmesh_to_obj(bm_h, "ClockHand", mats, uv_scale=1.0, location=(0.0, -1.61, 6.45))

    export_scene_glb("fantasy_clock_belltower.glb")


# ==============================================================================
# 7. fantasy_windmill_tower.glb — Kiki / Nausicaa Sunlit Valley Windmill Tower
#    Matches bounds r=2.65, z=-1.15..7.05m + Z-rotating `WindmillSails` @(0,-2.44,5.45)
# ==============================================================================
def build_fantasy_windmill_tower():
    clear_scene()
    stone_m = make_stone_mat("M_MillStone", (0.52, 0.50, 0.45), (0.68, 0.64, 0.55))
    plaster_m = make_plaster_mat("M_MillPlaster", (0.84, 0.78, 0.66))
    wood_m = make_wood_mat("M_MillOak", (0.34, 0.21, 0.12), (0.46, 0.30, 0.17))
    roof_m = make_shingle_mat("M_MillTerracotta", (0.74, 0.28, 0.18), (0.86, 0.42, 0.22))
    canvas_m = make_canvas_mat("M_MillCanvas", (0.88, 0.80, 0.62))
    gold_m = make_gold_mat("M_MillBrass")
    glow_m = make_glow_mat("M_MillWindowGlow", (0.96, 0.72, 0.22), (1.0, 0.80, 0.30), strength=0.40)

    bm = bmesh.new()
    # Deep grounded stone base + tapered sunlit ochre-plaster valley windmill tower (-1.15..+5.35m)
    add_cyl(bm, (0.0, 0.0, 0.32), 2.66, 2.38, 2.94, segs=14, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.55), 2.34, 1.84, 3.60, segs=16, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.82), 2.38, 0.08, maj_segs=28, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 3.65), 2.12, 0.06, maj_segs=28, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 5.32), 1.88, 0.09, maj_segs=28, min_segs=8, mat_idx=2)
    # Cozy arched oak cottage door & warm-lit shuttered windows (including front balcony window!)
    add_box(bm, (0.0, -2.38, 0.88), (1.16, 0.36, 1.66), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -2.48, 0.84), (0.86, 0.24, 1.44), mat_idx=2, bevel_w=0.02)
    for wx, wy, wz, wrot in [(0.0, -2.12, 3.05, 0.0), (1.98, 0.0, 3.25, math.pi * 0.5), (-1.98, 0.0, 3.25, -math.pi * 0.5), (0.0, 2.02, 3.65, math.pi)]:
        add_box(bm, (wx, wy, wz), (0.82, 0.22, 0.96), rot=(0.0, 0.0, wrot), mat_idx=2, bevel_w=0.02)
        add_box(bm, (wx * 1.03, wy * 1.03, wz), (0.58, 0.16, 0.72), rot=(0.0, 0.0, wrot), mat_idx=6, bevel_w=0.01)
    # Terracotta shingled domed windmill cap (5.35..7.05m) + protruding wind-shaft housing at front (-Y)!
    add_cyl(bm, (0.0, 0.0, 6.18), 2.16, 0.18, 1.68, segs=14, mat_idx=3)
    add_sphere(bm, (0.0, 0.0, 7.06), 0.16, u_segs=12, v_segs=8, mat_idx=5)
    add_cyl(bm, (0.0, -1.96, 5.45), 0.36, 0.28, 1.08, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)

    mats = [stone_m, plaster_m, wood_m, roof_m, canvas_m, gold_m, glow_m]
    bmesh_to_obj(bm, "WindmillTowerMesh", mats, uv_scale=0.38)

    # Named Z-rotating child node `WindmillSails` at Blender (0, -2.44, 5.45) -> Godot (0, 5.45, +2.44)!
    # Blades lie cleanly in the Blender XZ plane (= Godot XY plane) so `sail.rotate_z(delta * 0.72)` spins true!
    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.0), 0.28, 0.24, 0.48, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
    for bi in range(4):
        ang = bi * (math.pi * 0.5) + math.pi * 0.25
        ca, sa = math.cos(ang), math.sin(ang)
        # Main tapered timber spar extending 2.75m along blade axis in XZ plane
        add_box(bm_s, (ca * 1.40, 0.0, sa * 1.40), (2.76, 0.12, 0.13), rot=(0.0, -ang, 0.0), mat_idx=2, bevel_w=0.012)
        # Graceful Studio Ghibli warm linen canvas sail panel + prominent dark-oak front lattice ribs!
        px, pz = -sa * 0.34, ca * 0.34
        add_box(bm_s, (ca * 1.66 + px, 0.02, sa * 1.66 + pz), (2.06, 0.045, 0.64), rot=(0.0, -ang, 0.0), mat_idx=4, bevel_w=0.008)
        add_box(bm_s, (ca * 1.66 + px * 1.92, -0.02, sa * 1.66 + pz * 1.92), (2.08, 0.07, 0.07), rot=(0.0, -ang, 0.0), mat_idx=2, bevel_w=0.006)
        for ri in range(5):
            rd = 0.68 + ri * 0.48
            add_box(bm_s, (ca * rd + px * 0.96, -0.035, sa * rd + pz * 0.96), (0.075, 0.11, 0.72), rot=(0.0, -ang, 0.0), mat_idx=2, bevel_w=0.006)
    bmesh_to_obj(bm_s, "WindmillSails", mats, uv_scale=0.65, location=(0.0, -2.44, 5.45))

    export_scene_glb("fantasy_windmill_tower.glb")


# ==============================================================================
# 8. fountain_wishing_shrine.glb — Studio Ghibli Spirited Wishing Lotus Fountain
#    Matches bounds r=2.32, z=-0.65..2.85m + Y-rotating `WishingLotus` @(0,0,2.48)
# ==============================================================================
def build_fountain_wishing_shrine():
    clear_scene()
    stone_m = make_stone_mat("M_WishStone", (0.54, 0.55, 0.54), (0.68, 0.68, 0.64))
    marble_m = make_travertine_mat("M_WishMarble", (0.83, 0.81, 0.76))
    gold_m = make_gold_mat("M_WishGold")
    water_m = make_glow_mat("M_WishWater", (0.04, 0.48, 0.76), (0.08, 0.66, 0.92), strength=0.38)
    lotus_m = make_glow_mat("M_WishSakura", (0.94, 0.44, 0.62), (1.0, 0.58, 0.74), strength=0.40)
    sapphire_m = make_glow_mat("M_WishSapphire", (0.06, 0.46, 0.92), (0.12, 0.66, 1.0), strength=0.46)

    bm = bmesh.new()
    # Grounded octagonal carved stone basin (-0.65..+0.60m, r=2.32m) + travertine coping rim (z=0.68m)
    add_cyl(bm, (0.0, 0.0, -0.04), 2.36, 2.26, 1.24, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.68), 2.12, 0.16, maj_segs=24, min_segs=10, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.78), 2.12, 0.045, maj_segs=24, min_segs=8, mat_idx=2)
    # Sparkling turquoise wishing pool surface clearly ABOVE stone top (z=0.66m) inside the travertine rim!
    add_cyl(bm, (0.0, 0.0, 0.65), 2.04, 2.04, 0.08, segs=20, mat_idx=3)
    # Carved fluted travertine central column & wide golden-rimmed upper lotus chalice (0.58..1.98m)
    add_cyl(bm, (0.0, 0.0, 1.18), 0.68, 0.46, 1.18, segs=12, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.72), 0.74, 0.055, maj_segs=22, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 1.84), 0.48, 1.04, 0.30, segs=16, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.98), 1.04, 0.052, maj_segs=26, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 1.94), 0.94, 0.94, 0.06, segs=18, mat_idx=3)
    # 4 graceful curved sparkling water spouts arcing from upper chalice into pool
    for wi in range(4):
        th = wi * (math.pi * 0.5)
        for si in range(6):
            t = si / 5.0
            rad = 0.98 + t * 0.68
            wz = 1.94 + math.sin(t * math.pi) * 0.16 - (t * t) * 1.32
            add_sphere(bm, (math.cos(th) * rad, math.sin(th) * rad, wz), 0.058 - t * 0.012, u_segs=8, v_segs=6, mat_idx=3)

    mats = [stone_m, marble_m, gold_m, water_m, lotus_m, sapphire_m]
    bmesh_to_obj(bm, "WishingFountainBase", mats, uv_scale=0.50)

    # Named Y-rotating/bobbing child node `WishingLotus` at Blender (0, 0, 2.48) -> Godot (0, 2.48, 0)!
    bm_l = bmesh.new()
    add_sphere(bm_l, (0.0, 0.0, 0.06), 0.18, u_segs=14, v_segs=10, mat_idx=5)
    add_torus(bm_l, (0.0, 0.0, -0.02), 0.28, 0.028, maj_segs=22, min_segs=8, mat_idx=2)
    # 8 outer sakura-pink lotus petals + 6 inner raised petals!
    for pi in range(8):
        th = (pi / 8.0) * math.tau
        add_sphere(bm_l, (math.cos(th) * 0.30, math.sin(th) * 0.30, -0.02), 0.16, u_segs=10, v_segs=8, scale=(1.35, 0.72, 0.42), rot=(0.0, -0.38, th), mat_idx=4)
    for pi in range(6):
        th = (pi / 6.0) * math.tau + 0.26
        add_sphere(bm_l, (math.cos(th) * 0.20, math.sin(th) * 0.20, 0.08), 0.13, u_segs=10, v_segs=8, scale=(1.20, 0.65, 0.45), rot=(0.0, -0.78, th), mat_idx=4)
    bmesh_to_obj(bm_l, "WishingLotus", mats, uv_scale=0.90, location=(0.0, 0.0, 2.48))

    export_scene_glb("fountain_wishing_shrine.glb")


def main():
    build_wind_boost_arch()
    build_fantasy_stone_arch()
    build_royal_bounty_board()
    build_victory_podium_3d()
    build_crystal_lighthouse_tower()
    build_fantasy_clock_belltower()
    build_fantasy_windmill_tower()
    build_fountain_wishing_shrine()
    print("[R100_CENTENNIAL] ALL 8 CENTENNIAL STUDIO GHIBLI HERO LANDMARKS & GATEWAYS BUILT CLEANLY!")


if __name__ == "__main__":
    main()
