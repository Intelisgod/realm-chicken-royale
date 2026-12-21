r"""
Round 102 (Phase 5 / v1.1 Sprint 10) — 7 Studio Ghibli Boss, Golden Chicken Trophy & Sanctuary/Transit GLBs
Zero Cosmetic Churn! Upgrades 7 oldest Dec-16 world boss, elimination trophy & sanctuary GLBs in-place:
- Clean unwrapped world-space UVs (ZERO per-vertex % 1.0 stretching, ZERO checkerboard, ZERO v%1 moss bands!)
- ACES-calibrated Studio Ghibli painterly PBR materials (NULL_MAT=0 across every surface)
- Preserves EVERY exact animated child node & pivot coordinate:
  1. assets/models/custom/boss_arcane_golem.glb           (Laputa Mossy Granite & Gold Guardian Titan + BossBody/BossCore/BossArmL/BossArmR/BossCrownRing)
  2. assets/models/custom/chicken_trophy.glb              (Royal Golden Crowned Chicken Figurine Trophy on Marble-Velvet Plinth)
  3. assets/models/custom/fantasy_observatory_gazebo.glb  (Grand Laputa Sky-Observatory Gazebo + rotating `AstrolabeRing`)
  4. assets/models/custom/ghibli_floating_sky_lantern.glb (Painted Washi Paper Saffron-Coral Sky Lantern w/ Bamboo Frame & Tassel)
  5. assets/models/custom/ghibli_scroll_shrine_desk.glb   (Crimson-Lacquer & Oak Spirit Scroll Altar Desk w/ Scrolls & Charm)
  6. assets/models/custom/ghibli_laputa_guardian_shrine.glb (Ancient Laputa Aetherium Sanctuary w/ 4 Arched Monoliths & Ivy)
  7. assets/models/custom/ghibli_catbus_meadow_stop.glb   (Totoro/Catbus Cedar Shingled Meadow Bus-Stop Shelter & Route Signpost)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r102_ghibli_boss_trophy_and_shrines.py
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
def make_stone_mat(name="M_GhibliStone", base=(0.48, 0.49, 0.47), warm=(0.64, 0.63, 0.57)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 6.0) % 1.0
        mortar = (fu < 0.062 or fu > 0.938 or fv < 0.072 or fv > 0.928)
        h = math.sin(row * 19.3 + col * 29.7) * 0.5 + 0.5
        if mortar:
            return (0.31, 0.31, 0.30)
        t = h * 0.72
        g = math.sin(u * math.tau * 7.0 + v * math.tau * 5.0) * 0.018
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + g)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + g)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + g)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.16)


def make_golem_granite_mat(name="M_LaputaGolemGranite"):
    def pixel_fn(u, v):
        # Pass 2: Calm, noble weathered Laputa temple granite-limestone (clean stone grain, zero blotchy stripes!)
        n1 = math.sin((u * 3.0 + math.sin(v * math.tau * 2.0) * 0.25) * math.tau)
        n2 = math.cos((v * 3.5 - u * 2.2) * math.tau)
        grain = (0.5 + 0.22 * n1 + 0.14 * n2 - 0.5) * 0.09
        r = max(0.0, min(1.0, 0.44 + grain))
        g = max(0.0, min(1.0, 0.48 + grain * 0.96))
        b = max(0.0, min(1.0, 0.50 + grain * 0.90))
        return (r, g, b)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.66, metallic=0.14, spec=0.30)


def make_travertine_mat(name="M_Travertine", tint=(0.81, 0.79, 0.73)):
    def pixel_fn(u, v):
        warp = math.sin(v * math.tau * 1.5 + math.cos(u * math.tau * 2.0) * 0.58)
        vein = 0.5 + 0.5 * math.sin((u * 2.2 + warp * 0.34) * math.tau)
        dv = (vein - 0.5) * 0.08
        return (max(0.0, min(1.0, tint[0] + dv)), max(0.0, min(1.0, tint[1] + dv * 0.95)), max(0.0, min(1.0, tint[2] + dv * 0.85)))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.70, metallic=0.0, spec=0.20)


def make_wood_mat(name="M_CedarOak", base=(0.38, 0.24, 0.13), grain=(0.50, 0.33, 0.19)):
    def pixel_fn(u, v):
        plank = math.floor(v * 6.0)
        fv = (v * 6.0) % 1.0
        if fv < 0.055 or fv > 0.945:
            return (base[0] * 0.55, base[1] * 0.55, base[2] * 0.55)
        w = 0.5 + 0.5 * math.sin((u * 2.0 + math.sin(v * math.tau * 5.0) * 0.16 + plank * 0.37) * math.tau)
        return (base[0] * (1.0 - w * 0.7) + grain[0] * (w * 0.7), base[1] * (1.0 - w * 0.7) + grain[1] * (w * 0.7), base[2] * (1.0 - w * 0.7) + grain[2] * (w * 0.7))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.18)


def make_shingle_mat(name="M_ShingleRoof", c1=(0.52, 0.28, 0.18), c2=(0.66, 0.38, 0.24)):
    def pixel_fn(u, v):
        row = math.floor(v * 8.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 8.0 + off)
        fu, fv = (u * 8.0 + off) % 1.0, (v * 8.0) % 1.0
        if fv < 0.08 or fu < 0.05:
            return (c1[0] * 0.56, c1[1] * 0.56, c1[2] * 0.56)
        h = math.sin(row * 14.3 + col * 23.7) * 0.5 + 0.5
        t = h * 0.76
        return (c1[0] * (1.0 - t) + c2[0] * t, c1[1] * (1.0 - t) + c2[1] * t, c1[2] * (1.0 - t) + c2[2] * t)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.18)


def make_foliage_mat(name="M_GhibliIvy", c1=(0.20, 0.48, 0.24), c2=(0.34, 0.64, 0.30)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.45) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.14)


def make_washi_lantern_mat(name="M_WashiPaper"):
    def pixel_fn(u, v):
        # Warm saffron-to-coral Studio Ghibli painted paper lantern gradient with soft golden wave trim
        vm = max(0.0, min(1.0, v % 1.0))
        wave = 0.5 + 0.5 * math.sin(u * math.tau * 4.0)
        r = 0.96 - 0.08 * vm
        g = 0.68 - 0.26 * vm + 0.05 * wave
        b = 0.22 - 0.04 * vm
        return (max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, b)))

    mat = gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.64, metallic=0.0, spec=0.16)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.66, 0.22, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 0.36
    return mat


def make_gold_mat(name="M_GhibliGold", col=(0.92, 0.72, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.25, metallic=0.86, spec=0.58)


def make_copper_mat(name="M_CopperPatina"):
    return gpu_utils.make_ghibli_mat(name, (0.24, 0.56, 0.50), roughness=0.40, metallic=0.56, spec=0.44)


def make_lacquer_mat(name="M_CrimsonLacquer", col=(0.70, 0.14, 0.16)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.32, metallic=0.04, spec=0.46)


def make_parchment_mat(name="M_ScrollParchment", col=(0.92, 0.86, 0.72)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.78, metallic=0.0, spec=0.14)


def make_glow_mat(name="M_Glow", base=(0.06, 0.48, 0.94), emit=(0.14, 0.72, 1.0), strength=0.48):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.16, metallic=0.08, spec=0.62)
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


def add_swept_rib(bm, pts, width=0.14, depth=0.14, mat_idx=2, smooth=True):
    """Sweep a seamless 4-sided arched rib along a list of (x, y, z) centerline points (Pass 2 Observatory Dome)."""
    rings = []
    n_pts = len(pts)
    for i, p in enumerate(pts):
        px, py, pz = p
        if i == 0:
            tx, ty, tz = pts[1][0] - px, pts[1][1] - py, pts[1][2] - pz
        elif i == n_pts - 1:
            tx, ty, tz = px - pts[i - 1][0], py - pts[i - 1][1], pz - pts[i - 1][2]
        else:
            tx, ty, tz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1], pts[i + 1][2] - pts[i - 1][2]
        tl = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-8
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        # Lateral tangent perpendicular to radial-meridian plane (tangent to circle)
        rl = math.sqrt(px * px + py * py) + 1e-8
        sx, sy, sz = -py / rl, px / rl, 0.0
        # Outward normal = side x tangent
        nx = sy * tz - sz * ty
        ny = sz * tx - sx * tz
        nz = sx * ty - sy * tx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        hw, hd = width * 0.5, depth * 0.5
        corners = [
            (px - sx * hw - nx * hd, py - sy * hw - ny * hd, pz - sz * hw - nz * hd),
            (px + sx * hw - nx * hd, py + sy * hw - ny * hd, pz + sz * hw - nz * hd),
            (px + sx * hw + nx * hd, py + sy * hw + ny * hd, pz + sz * hw + nz * hd),
            (px - sx * hw + nx * hd, py - sy * hw + ny * hd, pz - sz * hw + nz * hd),
        ]
        rings.append([bm.verts.new(c) for c in corners])
    for i in range(n_pts - 1):
        for j in range(4):
            jn = (j + 1) % 4
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]))
            f.material_index = mat_idx
            f.smooth = smooth
    for end_ring in (rings[0], list(reversed(rings[-1]))):
        f = bm.faces.new(end_ring)
        f.material_index = mat_idx
        f.smooth = False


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
    print(f"[R102_BOSS_WORLD] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. boss_arcane_golem.glb — Castle-in-the-Sky Laputa Mossy Granite & Gold Titan
#    Preserves exact animated child nodes: BossBody, BossCore, BossArmL, BossArmR, BossCrownRing!
# ==============================================================================
def build_boss_arcane_golem():
    clear_scene()
    granite_m = make_golem_granite_mat("M_BossLaputaGranite")
    dark_stone_m = make_stone_mat("M_BossDarkBasalt", (0.28, 0.30, 0.36), (0.38, 0.40, 0.46))
    gold_m = make_gold_mat("M_BossImperialGold")
    sapphire_m = make_glow_mat("M_BossSapphireCore", (0.06, 0.52, 0.98), (0.16, 0.78, 1.0), strength=0.56)
    amethyst_m = make_glow_mat("M_BossAmethystRune", (0.58, 0.18, 0.94), (0.76, 0.32, 1.0), strength=0.52)
    ivy_m = make_foliage_mat("M_BossMossIvy")
    mats = [granite_m, dark_stone_m, gold_m, sapphire_m, amethyst_m, ivy_m]

    # 1) BossBody (feet z=0.0 -> head crown z=4.38m)
    bm = bmesh.new()
    for sx in (-0.56, 0.56):
        # Heavy carved Laputa temple boots, armored shins, gilded knee-guards & thighs
        add_box(bm, (sx, -0.06, 0.24), (0.58, 0.78, 0.48), mat_idx=1, bevel_w=0.05)
        add_cyl(bm, (sx, 0.0, 0.84), 0.32, 0.28, 0.78, segs=10, mat_idx=0, smooth=False)
        add_torus(bm, (sx, 0.0, 0.56), 0.34, 0.05, maj_segs=18, min_segs=8, mat_idx=2)
        add_sphere(bm, (sx, -0.22, 1.24), 0.24, u_segs=12, v_segs=8, mat_idx=2)
        add_cyl(bm, (sx * 0.94, 0.0, 1.56), 0.28, 0.34, 0.54, segs=10, mat_idx=0, smooth=False)
    # Sculpted Laputa stone waist skirt & armored golden belt
    add_cyl(bm, (0.0, 0.0, 1.94), 0.78, 0.64, 0.46, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 2.02), 0.72, 0.075, maj_segs=24, min_segs=8, mat_idx=2)
    # Monumental V-tapered Laputa Guardian Torso (z=2.14..3.58m) + connected shoulder struts & beveled chest armor!
    add_cyl(bm, (0.0, 0.0, 2.84), 0.66, 1.04, 1.40, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_box(bm, (0.0, -0.02, 2.94), (1.76, 0.94, 0.94), mat_idx=0, bevel_w=0.10)
    # Sturdy bronze-trimmed shoulder bridge axles linking torso seamlessly into BossArmL/R at (+-1.56, 0, 3.05)!
    add_cyl(bm, (0.0, 0.0, 3.06), 0.24, 0.24, 3.04, segs=12, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=1)
    for sx in (-1.04, 1.04):
        add_torus(bm, (sx, 0.0, 3.06), 0.30, 0.055, maj_segs=16, min_segs=8, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    add_torus(bm, (0.0, 0.0, 3.48), 0.92, 0.085, maj_segs=24, min_segs=8, mat_idx=2)
    # Back Laputa crystal power spires & lush mossy shoulder tufts!
    for sx in (-0.54, 0.54):
        add_cyl(bm, (sx, 0.64, 3.56), 0.22, 0.02, 0.92, segs=6, rot=(0.35, sx * 0.24, 0.0), mat_idx=4, smooth=False)
        add_sphere(bm, (sx * 1.38, 0.14, 3.54), 0.30, u_segs=12, v_segs=8, scale=(1.2, 0.9, 0.72), mat_idx=5)
    # Noble Laputa Sentinel Helm (z=3.62..4.36m) with recessed visor band, twin azure eyes & gilded brow horns
    add_cyl(bm, (0.0, 0.0, 3.68), 0.36, 0.32, 0.28, segs=10, mat_idx=1)
    add_cyl(bm, (0.0, -0.02, 4.02), 0.45, 0.38, 0.58, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_box(bm, (0.0, -0.34, 4.04), (0.56, 0.14, 0.18), mat_idx=1, bevel_w=0.02)
    add_torus(bm, (0.0, -0.02, 4.24), 0.43, 0.058, maj_segs=20, min_segs=8, mat_idx=2)
    for sx in (-0.28, 0.28):
        add_cyl(bm, (sx, -0.14, 4.30), 0.085, 0.015, 0.30, segs=6, rot=(-0.22, sx * 0.95, 0.0), mat_idx=2, smooth=False)
    for sx in (-0.16, 0.16):
        add_sphere(bm, (sx, -0.41, 4.04), 0.088, u_segs=10, v_segs=8, mat_idx=3)
    bmesh_to_obj(bm, "BossBody", mats, uv_scale=0.45)

    # 2) BossCore (weakpoint crystal at Blender (0, -0.62, 2.65) -> Godot (0, 2.65, +0.62)!)
    bm_c = bmesh.new()
    add_torus(bm_c, (0.0, 0.0, 0.0), 0.44, 0.068, maj_segs=24, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_cyl(bm_c, (0.0, -0.06, 0.22), 0.34, 0.02, 0.44, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm_c, (0.0, -0.06, -0.22), 0.02, 0.34, 0.44, segs=6, mat_idx=3, smooth=False)
    bmesh_to_obj(bm_c, "BossCore", mats, uv_scale=0.80, location=(0.0, -0.62, 2.65))

    # 3) BossArmL & BossArmR (pivots at Blender (+-1.56, 0, 3.05) -> Godot (+-1.56, 3.05, 0)!)
    for side_name, sx in [("BossArmL", -1.0), ("BossArmR", 1.0)]:
        bm_a = bmesh.new()
        add_sphere(bm_a, (0.0, 0.0, 0.12), 0.46, u_segs=14, v_segs=10, scale=(1.05, 0.95, 0.92), mat_idx=0)
        add_torus(bm_a, (0.0, 0.0, 0.02), 0.45, 0.058, maj_segs=20, min_segs=8, mat_idx=2)
        add_cyl(bm_a, (sx * 0.04, 0.0, -0.52), 0.26, 0.30, 0.72, segs=10, mat_idx=1, smooth=False)
        add_torus(bm_a, (sx * 0.05, 0.0, -0.92), 0.32, 0.052, maj_segs=18, min_segs=8, mat_idx=3)
        add_cyl(bm_a, (sx * 0.06, -0.06, -1.42), 0.42, 0.34, 0.86, segs=8, mat_idx=0, smooth=False)
        add_box(bm_a, (sx * 0.06, -0.10, -1.82), (0.64, 0.62, 0.36), mat_idx=1, bevel_w=0.04)
        for ki in range(3):
            add_sphere(bm_a, (sx * 0.06 + (ki - 1) * 0.19, -0.40, -1.82), 0.072, u_segs=8, v_segs=6, mat_idx=3)
        bmesh_to_obj(bm_a, side_name, mats, uv_scale=0.55, location=(sx * 1.56, 0.0, 3.05))

    # 4) BossCrownRing (at Blender (0, 0, 4.48) -> Godot (0, 4.48, 0)!)
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.76, 0.052, maj_segs=30, min_segs=8, mat_idx=2)
    add_torus(bm_r, (0.0, 0.0, 0.06), 0.56, 0.032, maj_segs=24, min_segs=8, mat_idx=4)
    for ci in range(6):
        th = (ci / 6.0) * math.tau
        add_cyl(bm_r, (math.cos(th) * 0.76, math.sin(th) * 0.76, 0.14), 0.09, 0.01, 0.28, segs=6, mat_idx=3 if ci % 2 == 0 else 4, smooth=False)
    bmesh_to_obj(bm_r, "BossCrownRing", mats, uv_scale=0.80, location=(0.0, 0.0, 4.48))

    export_scene_glb("boss_arcane_golem.glb")


# ==============================================================================
# 2. chicken_trophy.glb — Royal Golden Crowned Chicken Figurine Trophy
#    Matches bounds r=0.23m, z=0.0..0.68m
# ==============================================================================
def build_chicken_trophy():
    clear_scene()
    marble_m = make_travertine_mat("M_ChickTrophyMarble", (0.84, 0.81, 0.74))
    velvet_m = make_lacquer_mat("M_ChickTrophyCrimson", (0.74, 0.14, 0.18))
    gold_m = make_gold_mat("M_ChickTrophyGold", (0.96, 0.76, 0.20))
    ruby_m = make_glow_mat("M_ChickTrophyRuby", (0.88, 0.14, 0.22), (1.0, 0.26, 0.30), strength=0.42)
    sapphire_m = make_glow_mat("M_ChickTrophySapphire", (0.06, 0.48, 0.94), (0.14, 0.70, 1.0), strength=0.46)

    bm = bmesh.new()
    # Stepped royal pedestal base (z=0.0..0.16m)
    add_cyl(bm, (0.0, 0.0, 0.06), 0.23, 0.20, 0.12, segs=12, mat_idx=0)
    add_torus(bm, (0.0, 0.0, 0.12), 0.20, 0.022, maj_segs=24, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.145), 0.17, 0.17, 0.032, segs=18, mat_idx=1)
    # Adorable Plump Sculpted Golden Egg-Chicken Figurine (z=0.16..0.56m)!
    add_sphere(bm, (0.0, 0.02, 0.30), 0.145, u_segs=18, v_segs=12, scale=(0.94, 1.15, 0.92), mat_idx=2)
    add_sphere(bm, (0.0, -0.07, 0.45), 0.095, u_segs=16, v_segs=10, mat_idx=2)
    # Cute sculpted folded golden wings + sapphire wing crest gems
    for sx in (-1.0, 1.0):
        add_sphere(bm, (sx * 0.13, 0.03, 0.31), 0.075, u_segs=12, v_segs=8, scale=(0.45, 1.18, 0.82), rot=(0.0, sx * 0.22, 0.0), mat_idx=2)
        add_sphere(bm, (sx * 0.155, 0.02, 0.31), 0.026, u_segs=8, v_segs=6, mat_idx=4)
    # Fanned golden tail feathers (+Y) & cute beak (-Y) & ruby cockscomb!
    for ti in (-1, 0, 1):
        add_sphere(bm, (ti * 0.045, 0.17, 0.38 + (0.03 if ti == 0 else 0.0)), 0.055, u_segs=10, v_segs=8, scale=(0.45, 1.25, 0.95), rot=(0.42, 0.0, ti * 0.26), mat_idx=2)
    add_cyl(bm, (0.0, -0.175, 0.44), 0.026, 0.004, 0.068, segs=8, rot=(-math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_sphere(bm, (0.0, -0.08, 0.54), 0.032, u_segs=8, v_segs=6, scale=(0.55, 1.2, 0.95), mat_idx=3)
    # Tiny Royal Crown perched heroically on top of the golden chicken (z=0.55..0.66m)!
    add_cyl(bm, (0.0, -0.06, 0.58), 0.058, 0.070, 0.065, segs=12, mat_idx=2)
    add_sphere(bm, (0.0, -0.06, 0.625), 0.036, u_segs=10, v_segs=8, mat_idx=4)

    bmesh_to_obj(bm, "chicken_trophy", [marble_m, velvet_m, gold_m, ruby_m, sapphire_m], uv_scale=1.6)
    export_scene_glb("chicken_trophy.glb")


# ==============================================================================
# 3. fantasy_observatory_gazebo.glb — Grand Laputa Sky-Observatory Gazebo + `AstrolabeRing`
#    Matches bounds r=3.65m, z=-0.85..7.78m + rotating `AstrolabeRing` @(0, 0, 2.38)
# ==============================================================================
def build_fantasy_observatory_gazebo():
    clear_scene()
    stone_m = make_stone_mat("M_ObsStone", (0.50, 0.51, 0.50), (0.66, 0.65, 0.60))
    marble_m = make_travertine_mat("M_ObsMarble", (0.83, 0.81, 0.75))
    copper_m = make_copper_mat("M_ObsCopper")
    gold_m = make_gold_mat("M_ObsGold")
    gem_m = make_glow_mat("M_ObsStarCore", (0.08, 0.54, 0.96), (0.16, 0.76, 1.0), strength=0.48)
    mats = [stone_m, marble_m, copper_m, gold_m, gem_m]

    bm = bmesh.new()
    # Deep grounded 8-sided stone terrace dais (-0.85..+0.54m, r=3.68m)
    add_cyl(bm, (0.0, 0.0, -0.18), 3.72, 3.52, 1.34, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.52), 3.38, 3.30, 0.14, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.60), 2.15, 0.048, maj_segs=32, min_segs=8, mat_idx=3)
    # Central marble astrolabe pedestal (z=0.58..1.65m)
    add_cyl(bm, (0.0, 0.0, 1.12), 0.62, 0.44, 1.08, segs=12, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.66), 0.50, 0.048, maj_segs=22, min_segs=8, mat_idx=3)
    # 8 Fluted Travertine Observatory Columns (r=3.02m, z=0.58..4.42m) + golden capitals!
    for ci in range(8):
        th = (ci / 8.0) * math.tau + math.pi / 8.0
        px, py = math.cos(th) * 3.02, math.sin(th) * 3.02
        add_box(bm, (px, py, 0.74), (0.64, 0.64, 0.34), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.03)
        add_cyl(bm, (px, py, 2.52), 0.22, 0.19, 3.36, segs=12, mat_idx=1)
        add_torus(bm, (px, py, 4.18), 0.24, 0.042, maj_segs=16, min_segs=8, mat_idx=3)
        add_box(bm, (px, py, 4.34), (0.62, 0.62, 0.24), rot=(0.0, 0.0, th), mat_idx=1, bevel_w=0.03)
    # Pass 2: Seamless Swept Copper-and-Gold Arched Celestial Filigree Dome (4.55..7.55m, ZERO floating dashes!)
    add_torus(bm, (0.0, 0.0, 4.56), 3.05, 0.22, maj_segs=32, min_segs=10, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 4.78), 3.08, 0.068, maj_segs=32, min_segs=8, mat_idx=3)
    for ri in range(8):
        th = (ri / 8.0) * math.tau + math.pi / 8.0
        rib_pts = []
        for si in range(11):
            t = si / 10.0
            ang = t * (math.pi * 0.44)
            rad = 0.56 + (3.04 - 0.56) * math.cos(ang)
            dz = 4.66 + math.sin(ang) * 2.48
            rib_pts.append((math.cos(th) * rad, math.sin(th) * rad, dz))
        add_swept_rib(bm, rib_pts, width=0.18, depth=0.16, mat_idx=2 if ri % 2 == 0 else 3, smooth=True)
    # 2 continuous golden celestial latitude rings binding all 8 arches cleanly together!
    for lat_t in (0.36, 0.72):
        ang_l = lat_t * (math.pi * 0.44)
        rad_l = 0.56 + (3.04 - 0.56) * math.cos(ang_l)
        dz_l = 4.66 + math.sin(ang_l) * 2.48
        add_torus(bm, (0.0, 0.0, dz_l), rad_l, 0.062, maj_segs=32, min_segs=8, mat_idx=3 if lat_t > 0.5 else 2)
    add_torus(bm, (0.0, 0.0, 7.12), 0.56, 0.088, maj_segs=24, min_segs=8, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 7.48), 0.28, 0.015, 0.72, segs=6, mat_idx=4, smooth=False)
    bmesh_to_obj(bm, "ObservatoryBody", mats, uv_scale=0.36)

    # Named rotating child node `AstrolabeRing` at Blender (0, 0, 2.38) -> Godot (0, 2.38, 0)!
    bm_a = bmesh.new()
    add_torus(bm_a, (0.0, 0.0, 0.0), 0.84, 0.044, maj_segs=30, min_segs=8, rot=(0.42, 0.0, 0.0), mat_idx=3)
    add_torus(bm_a, (0.0, 0.0, 0.0), 0.66, 0.036, maj_segs=26, min_segs=8, rot=(-0.65, 0.72, 0.0), mat_idx=3)
    add_torus(bm_a, (0.0, 0.0, 0.0), 0.48, 0.028, maj_segs=24, min_segs=8, rot=(1.15, -0.45, 0.0), mat_idx=2)
    add_sphere(bm_a, (0.0, 0.0, 0.0), 0.22, u_segs=14, v_segs=10, mat_idx=4)
    bmesh_to_obj(bm_a, "AstrolabeRing", mats, uv_scale=0.80, location=(0.0, 0.0, 2.38))

    export_scene_glb("fantasy_observatory_gazebo.glb")


# ==============================================================================
# 4. ghibli_floating_sky_lantern.glb — Painted Washi Paper Sky Lantern
#    Matches bounds r=0.40m, z=-0.20..1.00m
# ==============================================================================
def build_ghibli_floating_sky_lantern():
    clear_scene()
    washi_m = make_washi_lantern_mat("M_SkyLanternWashi")
    wood_m = make_wood_mat("M_SkyLanternBamboo", (0.34, 0.20, 0.10), (0.48, 0.30, 0.16))
    gold_m = make_gold_mat("M_SkyLanternGold")
    flame_m = make_glow_mat("M_SkyLanternFlame", (1.0, 0.76, 0.20), (1.0, 0.86, 0.36), strength=0.62)
    tassel_m = make_lacquer_mat("M_SkyLanternTassel", (0.78, 0.16, 0.20))

    bm = bmesh.new()
    # Sculpted curved washi paper lantern canopy (z=0.06..0.94m)
    add_cyl(bm, (0.0, 0.0, 0.26), 0.24, 0.39, 0.40, segs=12, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.66), 0.39, 0.34, 0.42, segs=12, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.92), 0.34, 0.16, 0.12, segs=12, mat_idx=2)
    # Bamboo upper & lower rings + 6 vertical ribs + cross-frame & warm glowing ember core!
    add_torus(bm, (0.0, 0.0, 0.07), 0.25, 0.022, maj_segs=22, min_segs=8, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.47), 0.40, 0.018, maj_segs=24, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 0.88), 0.34, 0.020, maj_segs=22, min_segs=8, mat_idx=2)
    add_box(bm, (0.0, 0.0, 0.07), (0.48, 0.028, 0.024), mat_idx=1, bevel_w=0.003)
    add_box(bm, (0.0, 0.0, 0.07), (0.028, 0.48, 0.024), mat_idx=1, bevel_w=0.003)
    add_sphere(bm, (0.0, 0.0, 0.16), 0.085, u_segs=12, v_segs=8, scale=(1.0, 1.0, 1.35), mat_idx=3)
    # Crimson silk hanging tassel below (-0.19..0.06m)
    add_cyl(bm, (0.0, 0.0, -0.08), 0.048, 0.022, 0.22, segs=10, mat_idx=4)
    add_sphere(bm, (0.0, 0.0, 0.03), 0.036, u_segs=10, v_segs=8, mat_idx=2)

    bmesh_to_obj(bm, "GhibliSkyLantern_AO", [washi_m, wood_m, gold_m, flame_m, tassel_m], uv_scale=1.2)
    export_scene_glb("ghibli_floating_sky_lantern.glb")


# ==============================================================================
# 5. ghibli_scroll_shrine_desk.glb — Crimson-Lacquer & Oak Spirit Scroll Altar Desk
#    Matches bounds X[-0.85..0.85], Z[-0.50..1.92m]
# ==============================================================================
def build_ghibli_scroll_shrine_desk():
    clear_scene()
    stone_m = make_stone_mat("M_DeskStone", (0.50, 0.50, 0.48), (0.64, 0.62, 0.56))
    lacquer_m = make_lacquer_mat("M_DeskLacquer", (0.68, 0.14, 0.16))
    wood_m = make_wood_mat("M_DeskOak", (0.32, 0.20, 0.11), (0.46, 0.29, 0.16))
    copper_m = make_copper_mat("M_DeskRoof")
    parch_m = make_parchment_mat("M_DeskScroll")
    gold_m = make_gold_mat("M_DeskGold")
    charm_m = make_glow_mat("M_DeskCharm", (0.08, 0.68, 0.52), (0.16, 0.86, 0.66), strength=0.48)

    bm = bmesh.new()
    # Grounded stone base (-0.50..+0.14m) + crimson-lacquer shrine table legs & carved desktop (z=0.14..0.94m)
    add_box(bm, (0.0, 0.0, -0.18), (1.76, 1.06, 0.64), mat_idx=0, bevel_w=0.04)
    for sx in (-0.68, 0.68):
        for sy in (-0.34, 0.34):
            add_box(bm, (sx, sy, 0.52), (0.12, 0.12, 0.76), mat_idx=1, bevel_w=0.015)
        # Tall rear canopy posts rising to torii-inspired shrine eaves (z=0.92..1.66m)
        add_box(bm, (sx, 0.34, 1.30), (0.11, 0.11, 0.78), mat_idx=1, bevel_w=0.015)
    add_box(bm, (0.0, 0.0, 0.90), (1.62, 0.92, 0.10), mat_idx=2, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 0.82), (1.46, 0.78, 0.10), mat_idx=1, bevel_w=0.015)
    # Curved oxidized-copper eaves canopy roof over the desk (z=1.64..1.92m)
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, 0.18 + side * 0.24, 1.76), (1.82, 0.56, 0.08), rot=(side * -0.36, 0.0, 0.0), mat_idx=3, bevel_w=0.012)
    add_box(bm, (0.0, 0.18, 1.88), (1.88, 0.14, 0.10), mat_idx=5, bevel_w=0.012)
    # 3 Rolled Parchment Spirit Scrolls w/ Golden End-Caps + Standing Glowing Spirit Talisman on Desk!
    for scx, scy, scrot in [(-0.42, -0.10, 0.18), (-0.12, 0.06, -0.12), (0.44, -0.06, -0.24)]:
        add_cyl(bm, (scx, scy, 0.99), 0.048, 0.048, 0.44, segs=12, rot=(0.0, math.pi * 0.5, scrot), mat_idx=4)
        for end in (-0.23, 0.23):
            add_cyl(bm, (scx + math.cos(scrot) * end, scy + math.sin(scrot) * end, 0.99), 0.056, 0.056, 0.04, segs=10, rot=(0.0, math.pi * 0.5, scrot), mat_idx=5)
    add_box(bm, (0.14, 0.12, 1.16), (0.28, 0.06, 0.40), mat_idx=5, bevel_w=0.01)
    add_box(bm, (0.14, 0.10, 1.16), (0.20, 0.08, 0.30), mat_idx=6, bevel_w=0.008)

    bmesh_to_obj(bm, "GhibliScrollShrineDesk_AO", [stone_m, lacquer_m, wood_m, copper_m, parch_m, gold_m, charm_m], uv_scale=0.80)
    export_scene_glb("ghibli_scroll_shrine_desk.glb")


# ==============================================================================
# 6. ghibli_laputa_guardian_shrine.glb — Ancient Laputa Aetherium Sanctuary
#    Matches bounds r=3.35m, z=-0.75..3.92m
# ==============================================================================
def build_ghibli_laputa_guardian_shrine():
    clear_scene()
    stone_m = make_stone_mat("M_LaputaShrineStone", (0.48, 0.50, 0.49), (0.64, 0.64, 0.58))
    marble_m = make_travertine_mat("M_LaputaShrineMarble", (0.80, 0.79, 0.74))
    gold_m = make_gold_mat("M_LaputaShrineBrass")
    ivy_m = make_foliage_mat("M_LaputaShrineIvy")
    aether_m = make_glow_mat("M_LaputaAetherCrystal", (0.06, 0.54, 0.96), (0.14, 0.76, 1.0), strength=0.52)

    bm = bmesh.new()
    # Grounded 2-tier 12-sided mossy Laputa temple sanctuary dais (-0.75..+0.52m, r=3.34m)
    add_cyl(bm, (0.0, 0.0, -0.22), 3.36, 3.16, 1.06, segs=12, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.42), 2.52, 2.38, 0.24, segs=12, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.32), 2.95, 0.065, maj_segs=32, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 0.55), 1.65, 0.052, maj_segs=28, min_segs=8, mat_idx=4)
    # 4 Carved Arched Laputa Monolith Pillars with golden collars & lush draped ivy clusters
    for pi in range(4):
        th = pi * (math.pi * 0.5) + math.pi * 0.25
        px, py = math.cos(th) * 2.28, math.sin(th) * 2.28
        add_box(bm, (px, py, 0.76), (0.82, 0.82, 0.52), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.04)
        add_cyl(bm, (px, py, 2.02), 0.34, 0.26, 2.12, segs=8, rot=(0.0, 0.0, th), mat_idx=1, smooth=False)
        add_torus(bm, (px, py, 1.85), 0.34, 0.044, maj_segs=18, min_segs=8, mat_idx=2)
        add_box(bm, (px, py, 3.18), (0.76, 0.76, 0.24), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.03)
        add_cyl(bm, (px, py, 3.56), 0.20, 0.015, 0.54, segs=6, mat_idx=4, smooth=False)
        add_sphere(bm, (px * 1.12, py * 1.12, 2.86), 0.38, u_segs=12, v_segs=8, scale=(1.1, 1.1, 0.82), mat_idx=3)
    # Central Carved Aetherium Altar & Levitating Laputa Levitation Crystal w/ Brass Cradle (z=0.56..3.35m)
    add_cyl(bm, (0.0, 0.0, 1.08), 0.86, 0.62, 1.08, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.62), 0.68, 0.052, maj_segs=22, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 2.74), 0.42, 0.02, 0.86, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm, (0.0, 0.0, 2.04), 0.02, 0.42, 0.56, segs=6, mat_idx=4, smooth=False)
    add_torus(bm, (0.0, 0.0, 2.38), 0.74, 0.042, maj_segs=28, min_segs=8, rot=(0.45, 0.28, 0.0), mat_idx=2)

    bmesh_to_obj(bm, "GhibliLaputaShrine_AO", [stone_m, marble_m, gold_m, ivy_m, aether_m], uv_scale=0.38)
    export_scene_glb("ghibli_laputa_guardian_shrine.glb")


# ==============================================================================
# 7. ghibli_catbus_meadow_stop.glb — Totoro / Catbus Wooden Meadow Bus-Stop Shelter
#    Matches bounds X[-2.30..2.98], Y[-1.35..1.35], Z[-0.65..4.10m]
# ==============================================================================
def build_ghibli_catbus_meadow_stop():
    clear_scene()
    stone_m = make_stone_mat("M_CatbusStone", (0.50, 0.50, 0.47), (0.66, 0.64, 0.56))
    wood_m = make_wood_mat("M_CatbusCedar", (0.38, 0.23, 0.12), (0.52, 0.34, 0.18))
    roof_m = make_shingle_mat("M_CatbusShingle", (0.58, 0.28, 0.18), (0.74, 0.38, 0.22))
    sign_m = make_parchment_mat("M_CatbusSignFace", (0.94, 0.90, 0.78))
    gold_m = make_gold_mat("M_CatbusBrass")
    lantern_m = make_glow_mat("M_CatbusLantern", (0.98, 0.74, 0.22), (1.0, 0.82, 0.32), strength=0.48)
    ivy_m = make_foliage_mat("M_CatbusMoss")

    bm = bmesh.new()
    # Grounded stone shelter terrace (-0.65..+0.26m) for shelter at X[-2.20..+1.50]
    add_box(bm, (-0.35, 0.0, -0.20), (3.76, 2.48, 0.92), mat_idx=0, bevel_w=0.05)
    # 4 Sturdy Cedar Shelter Posts + Back Timber Windbreak Wall + Cozy Waiting Bench!
    for sx in (-1.92, 1.22):
        for sy in (-0.92, 0.92):
            add_box(bm, (sx, sy, 1.54), (0.22, 0.22, 2.58), mat_idx=1, bevel_w=0.02)
    add_box(bm, (-0.35, 0.92, 1.44), (3.18, 0.12, 2.30), mat_idx=1, bevel_w=0.015)
    add_box(bm, (-0.35, 0.44, 0.68), (2.72, 0.62, 0.12), mat_idx=1, bevel_w=0.015)
    for bx in (-1.35, 0.65):
        add_box(bm, (bx, 0.44, 0.46), (0.16, 0.52, 0.40), mat_idx=1, bevel_w=0.012)
    # Warm Cedar-Shingled Pitched Ghibli Shelter Roof (z=2.72..3.98m) + Golden Ridge + Moss Tuft
    for side in (-1.0, 1.0):
        add_box(bm, (-0.35, side * 0.74, 3.24), (4.16, 1.72, 0.14), rot=(side * -0.46, 0.0, 0.0), mat_idx=2, bevel_w=0.02)
    add_box(bm, (-0.35, 0.0, 3.66), (4.24, 0.22, 0.16), mat_idx=4, bevel_w=0.02)
    add_sphere(bm, (-1.85, -0.78, 3.04), 0.34, u_segs=10, v_segs=8, scale=(1.35, 0.95, 0.55), mat_idx=6)
    # Warm Hanging Brass Station Lantern beneath front eave (-Y)
    add_cyl(bm, (-0.35, -0.92, 2.54), 0.03, 0.03, 0.38, segs=8, mat_idx=4)
    add_cyl(bm, (-0.35, -0.92, 2.24), 0.16, 0.14, 0.28, segs=6, mat_idx=5, smooth=False)
    add_cyl(bm, (-0.35, -0.92, 2.42), 0.24, 0.04, 0.16, segs=6, mat_idx=4, smooth=False)
    # Iconic Totoro / Catbus Circular Route Signpost standing proudly on the right at X=+2.42m!
    add_cyl(bm, (2.42, -0.25, -0.14), 0.42, 0.36, 0.86, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (2.42, -0.25, 1.56), 0.085, 0.075, 2.58, segs=12, mat_idx=1)
    add_cyl(bm, (2.42, -0.25, 3.12), 0.52, 0.52, 0.10, segs=22, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_torus(bm, (2.42, -0.25, 3.12), 0.52, 0.055, maj_segs=24, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    # Pass 2: Painted forest-green Catbus route emblem + golden route bar on front/back of sign!
    for sy_face in (-0.058, 0.058):
        add_box(bm, (2.42, -0.25 + sy_face, 3.12), (0.76, 0.016, 0.14), mat_idx=6, bevel_w=0.004)
        add_sphere(bm, (2.42, -0.25 + sy_face, 3.30), 0.12, u_segs=12, v_segs=8, scale=(1.15, 0.18, 0.88), mat_idx=6)
        for ex in (-0.09, 0.09):
            add_cyl(bm, (2.42 + ex, -0.25 + sy_face, 3.40), 0.042, 0.006, 0.11, segs=6, rot=(0.0, ex * 2.2, 0.0), mat_idx=6, smooth=False)
        add_box(bm, (2.42, -0.25 + sy_face, 2.90), (0.56, 0.016, 0.06), mat_idx=2, bevel_w=0.003)
    add_sphere(bm, (2.42, -0.25, 3.74), 0.10, u_segs=10, v_segs=8, mat_idx=4)

    bmesh_to_obj(bm, "GhibliCatbusStop_AO", [stone_m, wood_m, roof_m, sign_m, gold_m, lantern_m, ivy_m], uv_scale=0.42)
    export_scene_glb("ghibli_catbus_meadow_stop.glb")


def main():
    build_boss_arcane_golem()
    build_chicken_trophy()
    build_fantasy_observatory_gazebo()
    build_ghibli_floating_sky_lantern()
    build_ghibli_scroll_shrine_desk()
    build_ghibli_laputa_guardian_shrine()
    build_ghibli_catbus_meadow_stop()
    print("[R102_BOSS_WORLD] ALL 7 STUDIO GHIBLI BOSS, TROPHY & SANCTUARY GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
