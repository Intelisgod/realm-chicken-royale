"""
Round 95 (Phase 1) — Studio Ghibli Forest Trees & Storybook Bell Tower Overhaul (Blender 5.3.1)
Zero Cosmetic Churn! Upgrades all 7 legacy Dec-16 island trees + village/Bell_Tower.glb in-place:
  1. nature/CommonTree_1.glb        (Totoro wide-crown emerald oak, smooth multi-cloud canopy)
  2. nature/CommonTree_2.glb        (Tall twin-tiered storybook meadow canopy tree)
  3. nature/CommonTree_3.glb        (Graceful valley elm/cypress with layered sunlit domes)
  4. nature/BirchTree_1.glb         (Papery silver birch w/ charcoal lenticels & mint-gold cloud canopy)
  5. nature/BirchTree_2.glb         (Tall slender twin-stem silver birch w/ sunlit chartreuse crown)
  6. nature/CommonTree_Autumn_1.glb (Sunstone crimson-persimmon-gold autumn maple)
  7. nature/CommonTree_Autumn_2.glb (Tall golden-amber autumn ginkgo/maple)
  8. village/Bell_Tower.glb         (Storybook stone & half-timbered campanile w/ bronze bell, 4 clocks & cerulean spire)

All 8 GLBs keep lean MultiMesh-friendly vertex budgets (~1,400-2,400 verts), deep root grounding
(-0.24m / -0.45m so ZERO float on hillsides), and packed 256x256 painterly textures (NULL_MAT=0).
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
NATURE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "nature")
VILLAGE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "village")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_bark_mat(name, low_c, hi_c, moss_base=True):
    """Painterly Studio Ghibli tree bark with vertical ridges and soft mossy root fade at v=0."""
    def pixel_fn(u, v):
        ridge = math.sin(u * math.tau * 10.0 + math.sin(v * math.tau * 3.0) * 1.1) * 0.5 + 0.5
        grain = math.cos(u * math.tau * 22.0 + v * math.tau * 5.0) * 0.12
        t = max(0.0, min(1.0, ridge * 0.65 + v * 0.25 + grain))
        c = [low_c[i] * (1.0 - t) + hi_c[i] * t for i in range(3)]
        if moss_base and v < 0.24:
            m = (0.24 - v) / 0.24
            m *= (0.65 + 0.35 * math.sin(u * math.tau * 5.0))
            c = [c[0] * (1.0 - m * 0.45) + 0.14 * m * 0.45, c[1] * (1.0 - m * 0.45) + 0.34 * m * 0.45, c[2] * (1.0 - m * 0.45) + 0.13 * m * 0.45]
        return tuple(max(0.0, min(1.0, x)) for x in c)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.88, metallic=0.0, spec=0.12)


def make_birch_bark_mat(name="Ghibli_BirchBark"):
    """Cream-white papery silver birch bark with warm ochre crevices & crisp horizontal charcoal lenticels."""
    def pixel_fn(u, v):
        base_shade = 0.86 + 0.08 * v + 0.03 * math.sin(u * math.tau * 6.0)
        c = [base_shade * 0.99, base_shade * 0.96, base_shade * 0.90]
        # Horizontal charcoal bark dashes (lenticels)
        band_id = math.floor(v * 18.0)
        fv = (v * 18.0) % 1.0
        dash_u = (u + (band_id * 0.37)) % 1.0
        if 0.38 < fv < 0.56 and (0.08 < dash_u < 0.34 or 0.56 < dash_u < 0.76):
            dark = 0.26 + 0.12 * math.sin(u * 40.0 + band_id)
            c = [dark * 0.92, dark * 0.90, dark * 0.86]
        # Dark root collar near bottom
        if v < 0.14:
            k = (0.14 - v) / 0.14
            c = [c[0] * (1.0 - k * 0.65) + 0.22 * k * 0.65, c[1] * (1.0 - k * 0.65) + 0.20 * k * 0.65, c[2] * (1.0 - k * 0.65) + 0.18 * k * 0.65]
        return tuple(max(0.0, min(1.0, x)) for x in c)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.14)


def make_canopy_gradient_mat(name, low_srgb, mid_srgb, top_srgb, dapple_amp=0.075, warm_lift=0.045):
    """Lush Studio Ghibli vertical canopy gradient with hand-painted leaf-cluster dapple & sunlit crown."""
    def pixel_fn(u, v):
        n1 = math.sin(u * math.tau * 6.0 + math.cos(v * math.tau * 4.0) * 1.4)
        n2 = math.cos(v * math.tau * 8.0 - math.sin(u * math.tau * 5.0) * 1.2)
        n3 = math.sin((u * 2.0 + v * 3.0) * math.tau * 5.0) * 0.45
        dapple = (n1 * 0.45 + n2 * 0.35 + n3 * 0.20) * dapple_amp
        t = max(0.0, min(1.0, v + dapple))
        if t < 0.5:
            k = t * 2.0
            c = [low_srgb[i] * (1.0 - k) + mid_srgb[i] * k for i in range(3)]
        else:
            k = (t - 0.5) * 2.0
            c = [mid_srgb[i] * (1.0 - k) + top_srgb[i] * k for i in range(3)]
        # Subtle warm sunlit leaf tips near crown
        sun = max(0.0, n1 * 0.5 + 0.5) * warm_lift * (t ** 1.3)
        return (
            max(0.0, min(1.0, c[0] + sun)),
            max(0.0, min(1.0, c[1] + sun * 0.92)),
            max(0.0, min(1.0, c[2] - sun * 0.22)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.12)


def add_curved_limb(bm, points_and_radii, segs=10, mat_idx=0, cap_top=False):
    """Build a smooth curved tapered trunk or branch tube along a sequence of (Vector, radius)."""
    rings = []
    n_pts = len(points_and_radii)
    for idx, (pt, rad) in enumerate(points_and_radii):
        if idx == 0:
            tan = (points_and_radii[1][0] - pt).normalized()
        elif idx == n_pts - 1:
            tan = (pt - points_and_radii[idx - 1][0]).normalized()
        else:
            tan = (points_and_radii[idx + 1][0] - points_and_radii[idx - 1][0]).normalized()
        up_ref = Vector((1.0, 0.0, 0.0)) if abs(tan.z) > 0.92 else Vector((0.0, 0.0, 1.0))
        side_a = tan.cross(up_ref).normalized()
        side_b = tan.cross(side_a).normalized()
        row = []
        for s in range(segs):
            ang = (s / segs) * math.tau
            # Gentle root flare at bottom ring
            r_mod = rad * (1.0 + (0.14 * math.cos(ang * 3.0) if idx == 0 else 0.0))
            v_pos = pt + (side_a * math.cos(ang) + side_b * math.sin(ang)) * r_mod
            row.append(bm.verts.new(v_pos))
        rings.append(row)
    for r_i in range(n_pts - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx
            f.smooth = True
    if cap_top and rings:
        c_top = bm.verts.new(points_and_radii[-1][0])
        top_r = rings[-1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((top_r[s], top_r[sn], c_top))
            f.material_index = mat_idx
            f.smooth = True


def add_ghibli_cloud_canopy(bm, lobes, seed=101, mat_idx=1, wave_amp=0.065, u_segs=14, v_segs=10):
    """Build smooth multi-pillow Studio Ghibli tree foliage clouds (lean vertex count for 540 MultiMesh perf!)."""
    rng = random.Random(seed)
    for (cx, cy, cz, rx, ry, rz) in lobes:
        ph1, ph2, ph3 = rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        tilt = Euler((rng.uniform(-0.30, 0.30), rng.uniform(-0.30, 0.30), rng.uniform(0, math.tau)), "XYZ").to_matrix()
        ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
        verts = ret["verts"]
        vset = set(verts)
        for v in verts:
            rco = tilt @ v.co
            nx, ny, nz = rco.x, rco.y, rco.z
            ang = math.atan2(ny, nx)
            scallop = (
                math.sin(ang * 4.0 + ph1) * math.cos(nz * 2.5 + ph2) * wave_amp
                + math.sin(ang * 6.0 + ph3) * (1.0 - abs(nz)) * (wave_amp * 0.45)
            )
            # Soft flatter shadowed underside + plump sunlit rounded top (classic Ghibli tree cloud!)
            z_sq = 0.78 if nz < 0.0 else 1.04
            rad_mod = 1.06 if nz < 0.0 else 0.96
            wx = cx + nx * rx * rad_mod * (1.0 + scallop)
            wy = cy + ny * ry * rad_mod * (1.0 + scallop)
            wz = cz + nz * rz * z_sq * (1.0 + scallop * 0.65)
            v.co = Vector((wx, wy, wz))
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mat_idx
                f.smooth = True


def export_tree_glb(bm, obj_name, bark_mat, leaf_mat, out_path):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(obj_name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(bark_mat)
    mesh.materials.append(leaf_mat)

    # Clean cylindrical UVs: bark uses full trunk height, foliage uses canopy vertical gradient (v=0 underside shade -> v=1 sunlit crown!)
    leaf_zs = [mesh.vertices[mesh.loops[li].vertex_index].co.z for p in mesh.polygons if p.material_index == 1 for li in p.loop_indices]
    lz_min = min(leaf_zs) if leaf_zs else 0.8
    lz_max = max(leaf_zs) if leaf_zs else 3.2
    lz_span = max(0.4, lz_max - lz_min)

    bark_zs = [mesh.vertices[mesh.loops[li].vertex_index].co.z for p in mesh.polygons if p.material_index == 0 for li in p.loop_indices]
    bz_min = min(bark_zs) if bark_zs else -0.24
    bz_max = max(bark_zs) if bark_zs else 2.2
    bz_span = max(0.4, bz_max - bz_min)

    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        is_leaf = (poly.material_index == 1)
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            u = (math.atan2(vco.y, vco.x) / math.tau) % 1.0
            if is_leaf:
                v = max(0.0, min(1.0, (vco.z - lz_min) / lz_span))
            else:
                v = max(0.0, min(1.0, (vco.z - bz_min) / bz_span))
            uv_layer.data[li].uv = (u, v)

    mesh.update()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.collection.objects.link(obj)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=True, export_materials="EXPORT", export_normals=True, export_texcoords=True,
    )
    print(f"[R95_TREES] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)})")


def build_common_tree_1():
    """Totoro-style broad sunlit Emerald Meadow Oak (~2.0 x 2.0 x 2.85m)."""
    clear_scene()
    bark = make_bark_mat("Ghibli_OakBark1", (0.20, 0.13, 0.08), (0.37, 0.25, 0.15), moss_base=True)
    leaf = make_canopy_gradient_mat("Ghibli_OakCanopy1", (0.10, 0.27, 0.13), (0.21, 0.49, 0.20), (0.44, 0.72, 0.28), dapple_amp=0.075)
    bm = bmesh.new()
    # Flared trunk + 3 sturdy main branches
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.24)), 0.28),
        (Vector((0.01, -0.01, 0.15)), 0.20),
        (Vector((0.04, 0.02, 0.72)), 0.16),
        (Vector((0.02, 0.04, 1.32)), 0.13),
        (Vector((-0.02, 0.02, 1.78)), 0.08),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.03, 0.02, 1.05)), 0.10), (Vector((0.34, 0.18, 1.48)), 0.065), (Vector((0.52, 0.28, 1.76)), 0.04)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.02, 0.03, 1.12)), 0.095), (Vector((-0.36, -0.15, 1.54)), 0.06), (Vector((-0.52, -0.22, 1.80)), 0.04)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.02, 0.02, 1.18)), 0.085), (Vector((0.05, -0.34, 1.56)), 0.055)], segs=7, mat_idx=0)
    lobes = [
        (0.00, 0.02, 2.08, 0.74, 0.70, 0.56),
        (0.56, 0.24, 1.82, 0.54, 0.52, 0.44),
        (-0.56, -0.18, 1.84, 0.55, 0.52, 0.44),
        (0.10, -0.52, 1.78, 0.50, 0.48, 0.40),
        (-0.22, 0.50, 1.86, 0.50, 0.48, 0.41),
        (0.14, 0.06, 2.48, 0.54, 0.50, 0.42),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9501, mat_idx=1, wave_amp=0.068)
    export_tree_glb(bm, "CommonTree_1", bark, leaf, os.path.join(NATURE_DIR, "CommonTree_1.glb"))


def build_common_tree_2():
    """Tall twin-tiered Ghibli Meadow Canopy Tree (~1.85 x 1.75 x 3.45m)."""
    clear_scene()
    bark = make_bark_mat("Ghibli_OakBark2", (0.22, 0.14, 0.09), (0.39, 0.27, 0.16), moss_base=True)
    leaf = make_canopy_gradient_mat("Ghibli_OakCanopy2", (0.11, 0.30, 0.15), (0.24, 0.54, 0.23), (0.48, 0.76, 0.31), dapple_amp=0.072)
    bm = bmesh.new()
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.24)), 0.26),
        (Vector((-0.03, 0.02, 0.28)), 0.18),
        (Vector((-0.07, 0.05, 1.05)), 0.14),
        (Vector((0.02, 0.02, 1.85)), 0.11),
        (Vector((0.06, -0.02, 2.48)), 0.07),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((-0.04, 0.04, 1.38)), 0.09), (Vector((-0.42, 0.16, 1.82)), 0.05)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.02, 0.02, 1.78)), 0.085), (Vector((0.40, -0.18, 2.22)), 0.048)], segs=7, mat_idx=0)
    lobes = [
        (0.02, 0.00, 2.46, 0.68, 0.65, 0.54),
        (-0.52, 0.18, 2.02, 0.50, 0.48, 0.40),
        (0.48, -0.20, 2.34, 0.50, 0.48, 0.42),
        (-0.18, -0.44, 2.24, 0.46, 0.44, 0.38),
        (0.24, 0.40, 2.38, 0.45, 0.44, 0.38),
        (0.04, -0.04, 2.98, 0.54, 0.50, 0.46),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9502, mat_idx=1, wave_amp=0.065)
    export_tree_glb(bm, "CommonTree_2", bark, leaf, os.path.join(NATURE_DIR, "CommonTree_2.glb"))


def build_common_tree_3():
    """Graceful tall Ghibli Valley Elm / Cypress (~1.55 x 1.48 x 3.65m)."""
    clear_scene()
    bark = make_bark_mat("Ghibli_OakBark3", (0.19, 0.13, 0.09), (0.35, 0.24, 0.16), moss_base=True)
    leaf = make_canopy_gradient_mat("Ghibli_OakCanopy3", (0.09, 0.28, 0.17), (0.18, 0.48, 0.26), (0.38, 0.69, 0.34), dapple_amp=0.070)
    bm = bmesh.new()
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.24)), 0.24),
        (Vector((0.02, 0.0, 0.35)), 0.16),
        (Vector((0.04, -0.03, 1.25)), 0.13),
        (Vector((0.01, -0.01, 2.15)), 0.10),
        (Vector((-0.02, 0.02, 2.82)), 0.06),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.03, -0.02, 1.62)), 0.08), (Vector((0.32, 0.22, 2.08)), 0.045)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.02, -0.01, 1.88)), 0.075), (Vector((-0.30, -0.20, 2.34)), 0.042)], segs=7, mat_idx=0)
    lobes = [
        (0.00, 0.00, 2.18, 0.62, 0.58, 0.48),
        (0.38, 0.24, 2.26, 0.44, 0.42, 0.38),
        (-0.36, -0.22, 2.48, 0.44, 0.42, 0.38),
        (0.02, 0.02, 2.86, 0.54, 0.50, 0.48),
        (-0.04, 0.04, 3.32, 0.40, 0.38, 0.38),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9503, mat_idx=1, wave_amp=0.062)
    export_tree_glb(bm, "CommonTree_3", bark, leaf, os.path.join(NATURE_DIR, "CommonTree_3.glb"))


def build_birch_tree_1():
    """Papery Silver Birch with crisp charcoal lenticels & sunlit mint-gold cloud canopy (~1.50 x 1.40 x 3.80m)."""
    clear_scene()
    bark = make_birch_bark_mat("Ghibli_BirchBark1")
    leaf = make_canopy_gradient_mat("Ghibli_BirchCanopy1", (0.24, 0.44, 0.16), (0.46, 0.68, 0.22), (0.76, 0.86, 0.32), dapple_amp=0.080, warm_lift=0.055)
    bm = bmesh.new()
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.22)), 0.18),
        (Vector((0.03, -0.02, 0.45)), 0.12),
        (Vector((0.07, 0.04, 1.35)), 0.10),
        (Vector((0.02, 0.08, 2.25)), 0.08),
        (Vector((-0.04, 0.05, 3.00)), 0.045),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.05, 0.05, 1.72)), 0.062), (Vector((0.36, -0.14, 2.38)), 0.036)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.03, 0.07, 2.02)), 0.058), (Vector((-0.32, 0.22, 2.66)), 0.034)], segs=7, mat_idx=0)
    lobes = [
        (0.02, 0.04, 2.62, 0.56, 0.52, 0.48),
        (0.42, -0.16, 2.54, 0.42, 0.40, 0.38),
        (-0.38, 0.24, 2.82, 0.42, 0.40, 0.38),
        (-0.04, -0.32, 2.94, 0.38, 0.36, 0.36),
        (-0.04, 0.06, 3.36, 0.46, 0.44, 0.46),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9504, mat_idx=1, wave_amp=0.070)
    export_tree_glb(bm, "BirchTree_1", bark, leaf, os.path.join(NATURE_DIR, "BirchTree_1.glb"))


def build_birch_tree_2():
    """Tall slender twin-stem Silver Birch (~1.42 x 1.38 x 4.22m)."""
    clear_scene()
    bark = make_birch_bark_mat("Ghibli_BirchBark2")
    leaf = make_canopy_gradient_mat("Ghibli_BirchCanopy2", (0.22, 0.42, 0.16), (0.44, 0.66, 0.21), (0.74, 0.85, 0.31), dapple_amp=0.078, warm_lift=0.055)
    bm = bmesh.new()
    # Main slender silver stem
    add_curved_limb(bm, [
        (Vector((-0.05, 0.0, -0.22)), 0.16),
        (Vector((-0.07, 0.02, 0.55)), 0.11),
        (Vector((-0.04, -0.02, 1.65)), 0.09),
        (Vector((0.02, 0.03, 2.75)), 0.07),
        (Vector((0.06, 0.05, 3.55)), 0.04),
    ], segs=10, mat_idx=0)
    # Companion graceful sister stem
    add_curved_limb(bm, [
        (Vector((0.08, -0.04, -0.22)), 0.13),
        (Vector((0.15, -0.07, 0.60)), 0.09),
        (Vector((0.24, -0.10, 1.65)), 0.07),
        (Vector((0.28, -0.06, 2.55)), 0.045),
    ], segs=8, mat_idx=0)
    lobes = [
        (0.28, -0.08, 2.66, 0.46, 0.44, 0.42),
        (-0.24, 0.18, 2.94, 0.46, 0.44, 0.44),
        (0.06, 0.04, 3.24, 0.52, 0.48, 0.48),
        (0.24, 0.26, 3.44, 0.38, 0.36, 0.36),
        (0.04, 0.02, 3.82, 0.44, 0.40, 0.44),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9505, mat_idx=1, wave_amp=0.068)
    export_tree_glb(bm, "BirchTree_2", bark, leaf, os.path.join(NATURE_DIR, "BirchTree_2.glb"))


def build_autumn_tree_1():
    """Sunstone Crimson-Persimmon-Gold Autumn Maple (~2.0 x 1.9 x 2.75m)."""
    clear_scene()
    bark = make_bark_mat("Ghibli_AutumnBark1", (0.22, 0.13, 0.09), (0.39, 0.24, 0.16), moss_base=False)
    leaf = make_canopy_gradient_mat("Ghibli_AutumnCanopy1", (0.52, 0.14, 0.08), (0.84, 0.36, 0.11), (0.98, 0.72, 0.20), dapple_amp=0.085, warm_lift=0.055)
    bm = bmesh.new()
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.24)), 0.28),
        (Vector((-0.02, 0.02, 0.18)), 0.20),
        (Vector((-0.05, 0.04, 0.74)), 0.16),
        (Vector((0.00, 0.02, 1.30)), 0.12),
        (Vector((0.04, -0.01, 1.76)), 0.075),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((-0.03, 0.03, 1.02)), 0.10), (Vector((-0.38, 0.20, 1.46)), 0.06), (Vector((-0.54, 0.28, 1.72)), 0.038)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((-0.01, 0.02, 1.12)), 0.09), (Vector((0.38, -0.18, 1.54)), 0.055)], segs=7, mat_idx=0)
    lobes = [
        (0.00, 0.00, 2.04, 0.74, 0.68, 0.54),
        (-0.58, 0.24, 1.78, 0.54, 0.50, 0.42),
        (0.54, -0.20, 1.82, 0.54, 0.50, 0.42),
        (0.18, 0.48, 1.80, 0.48, 0.46, 0.38),
        (-0.20, -0.48, 1.76, 0.48, 0.46, 0.38),
        (-0.04, 0.04, 2.42, 0.54, 0.50, 0.40),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9506, mat_idx=1, wave_amp=0.072)
    export_tree_glb(bm, "CommonTree_Autumn_1", bark, leaf, os.path.join(NATURE_DIR, "CommonTree_Autumn_1.glb"))


def build_autumn_tree_2():
    """Tall Golden-Amber Autumn Ginkgo / Maple (~1.85 x 1.75 x 3.40m)."""
    clear_scene()
    bark = make_bark_mat("Ghibli_AutumnBark2", (0.24, 0.15, 0.10), (0.42, 0.27, 0.17), moss_base=False)
    leaf = make_canopy_gradient_mat("Ghibli_AutumnCanopy2", (0.58, 0.24, 0.07), (0.88, 0.52, 0.12), (0.99, 0.82, 0.26), dapple_amp=0.080, warm_lift=0.055)
    bm = bmesh.new()
    add_curved_limb(bm, [
        (Vector((0.0, 0.0, -0.24)), 0.25),
        (Vector((0.02, -0.02, 0.30)), 0.17),
        (Vector((0.06, -0.04, 1.10)), 0.14),
        (Vector((0.00, 0.00, 1.90)), 0.11),
        (Vector((-0.04, 0.03, 2.50)), 0.065),
    ], segs=10, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.04, -0.03, 1.44)), 0.09), (Vector((0.42, 0.16, 1.92)), 0.05)], segs=7, mat_idx=0)
    add_curved_limb(bm, [(Vector((0.01, -0.01, 1.78)), 0.085), (Vector((-0.38, -0.18, 2.26)), 0.048)], segs=7, mat_idx=0)
    lobes = [
        (0.00, 0.00, 2.42, 0.68, 0.64, 0.52),
        (0.50, 0.18, 2.06, 0.50, 0.48, 0.40),
        (-0.46, -0.20, 2.34, 0.48, 0.46, 0.40),
        (-0.18, 0.42, 2.24, 0.44, 0.42, 0.36),
        (0.20, -0.40, 2.30, 0.44, 0.42, 0.36),
        (-0.04, 0.02, 2.94, 0.52, 0.48, 0.46),
    ]
    add_ghibli_cloud_canopy(bm, lobes, seed=9507, mat_idx=1, wave_amp=0.068)
    export_tree_glb(bm, "CommonTree_Autumn_2", bark, leaf, os.path.join(NATURE_DIR, "CommonTree_Autumn_2.glb"))


# 8. village/Bell_Tower.glb (~2.48 x 2.48 x 4.92m, foundation skirt down to -0.45m -> ~6.4 x 12.8m at scale=2.6!)
def make_stone_plinth_mat(name="V_Stone"):
    def pixel_fn(u, v):
        row = math.floor(v * 8.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 7.0 + off)
        fu, fv = (u * 7.0 + off) % 1.0, (v * 8.0) % 1.0
        if fu < 0.07 or fu > 0.93 or fv < 0.09 or fv > 0.91:
            return (0.20, 0.23, 0.19)
        h = math.sin(row * 17.3 + col * 29.7) * 0.5 + 0.5
        return (0.40 + h * 0.15, 0.41 + h * 0.14, 0.39 + h * 0.12)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.88, metallic=0.0, spec=0.14)


def make_plaster_mat(name="V_Plaster"):
    def pixel_fn(u, v):
        n = math.sin(u * math.tau * 5.0 + math.cos(v * math.tau * 4.0)) * 0.025
        return (max(0.0, min(1.0, 0.94 + n)), max(0.0, min(1.0, 0.89 + n)), max(0.0, min(1.0, 0.77 + n)))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.84, metallic=0.0, spec=0.10)


def make_cerulean_slate_mat(name="V_Roof"):
    def pixel_fn(u, v):
        row = math.floor(v * 11.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 12.0 + off)
        fu, fv = (u * 12.0 + off) % 1.0, (v * 11.0) % 1.0
        h = math.sin(row * 23.1 + col * 19.7) * 0.5 + 0.5
        edge = 0.76 if (fv < 0.10 or fu < 0.06 or fu > 0.94) else 1.0
        return (
            max(0.0, min(1.0, (0.20 + h * 0.09 + v * 0.08) * edge)),
            max(0.0, min(1.0, (0.42 + h * 0.12 + v * 0.08) * edge)),
            max(0.0, min(1.0, (0.66 + h * 0.14 + v * 0.06) * edge)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.06, spec=0.22)


def make_clock_face_mat(name="V_ClockFace"):
    """Crisp cream Ghibli town clock dial with golden rim, 12 hour markers & ornate dark hands."""
    def pixel_fn(u, v):
        dx = (u - 0.5) * 2.0
        dy = (v - 0.5) * 2.0
        r = math.hypot(dx, dy)
        if r > 0.88:
            return (0.86, 0.66, 0.22)
        if r > 0.80:
            return (0.24, 0.17, 0.10)
        # 12 hour tick marks around perimeter
        ang = math.atan2(dy, dx)
        tick_ang = abs(((ang / (math.tau / 12.0)) + 0.5) % 1.0 - 0.5)
        if 0.62 < r < 0.78 and tick_ang < 0.09:
            return (0.18, 0.14, 0.11)
        # Hour hand (~10 o'clock) & minute hand (~2 o'clock)
        # Line distance to (-0.36, 0.22) and (0.48, 0.34)
        for hx, hy, w in [(-0.38, 0.22, 0.055), (0.46, 0.38, 0.042)]:
            hl = math.hypot(hx, hy)
            proj = max(0.0, min(hl, (dx * hx + dy * hy) / hl))
            px, py = (hx / hl) * proj, (hy / hl) * proj
            if math.hypot(dx - px, dy - py) < w:
                return (0.14, 0.11, 0.09)
        if r < 0.08:
            return (0.86, 0.66, 0.22)
        return (0.98, 0.95, 0.86)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.55, metallic=0.08, spec=0.22)


def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.014):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.002:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = True


def add_cyl(bm, center, r1, r2, depth, segs=16, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def build_ghibli_bell_tower():
    """Storybook Ghibli Half-Timbered Campanile Bell Tower (~2.48 x 2.48 x 4.95m, deep stone skirt -0.45m)."""
    clear_scene()
    stone_m = make_stone_plinth_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster")
    timber_m = make_bark_mat("V_Timber", (0.24, 0.15, 0.08), (0.40, 0.25, 0.14), moss_base=False)
    bell_m = gpu_utils.make_ghibli_mat("V_Bell", (0.88, 0.68, 0.24), roughness=0.30, metallic=0.82, spec=0.45)
    glow_m = gpu_utils.make_ghibli_mat("V_WindowGlow", (0.24, 0.36, 0.48), roughness=0.18, metallic=0.10, spec=0.55)
    bsdf_g = glow_m.node_tree.nodes.get("Principled BSDF")
    if bsdf_g is not None:
        if "Emission Color" in bsdf_g.inputs:
            bsdf_g.inputs["Emission Color"].default_value = (0.98, 0.72, 0.32, 1.0)
        if "Emission Strength" in bsdf_g.inputs:
            bsdf_g.inputs["Emission Strength"].default_value = 0.42
    roof_m = make_cerulean_slate_mat("V_Roof")
    clock_m = make_clock_face_mat("V_ClockFace")

    bm = bmesh.new()
    # 1. Deep grounded cobblestone foundation plinth (-0.45..0.85m) + stone buttresses
    add_box(bm, (0.0, 0.0, 0.20), (1.76, 1.76, 1.30), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, 0.0, 0.88), (1.88, 1.88, 0.12), mat_idx=0, bevel_w=0.025)
    # Recessed oak arched doorway on front (-Y)
    add_box(bm, (0.0, -0.88, 0.36), (0.56, 0.09, 0.72), mat_idx=2, bevel_w=0.015)
    add_cyl(bm, (0.0, -0.88, 0.72), 0.28, 0.28, 0.09, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)

    # 2. Warm cream stucco mid-tower shaft (0.94..2.84m) framed by dark-oak half-timber corner posts & cross-beams!
    add_box(bm, (0.0, 0.0, 1.88), (1.50, 1.50, 1.90), mat_idx=1, bevel_w=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * 0.74, sy * 0.74, 1.88), (0.14, 0.14, 1.94), mat_idx=2, bevel_w=0.012)
    for hz in (1.42, 2.06, 2.82):
        add_box(bm, (0.0, 0.0, hz), (1.62, 1.62, 0.11), mat_idx=2, bevel_w=0.012)
    # Pass 2: Framed medieval stained-glass windows with dark-oak surround, protruding sill & cross mullions (all 4 faces)
    for ang_i in range(4):
        ang = ang_i * (math.pi * 0.5)
        nx, ny = math.sin(ang), -math.cos(ang)
        rx, ry = math.cos(ang), math.sin(ang)
        wx, wy = nx * 0.76, ny * 0.76
        # Recessed tinted glass pane
        add_box(bm, (wx, wy, 1.74), (0.36, 0.08, 0.44), rot=(0.0, 0.0, ang), mat_idx=4, bevel_w=0.006)
        # Outer dark-oak frame (top lintel, protruding bottom sill, left & right jambs)
        add_box(bm, (nx * 0.785, ny * 0.785, 1.98), (0.48, 0.11, 0.065), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.006)
        add_box(bm, (nx * 0.795, ny * 0.795, 1.50), (0.50, 0.14, 0.075), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.006)
        for s_side in (-1.0, 1.0):
            add_box(bm, (nx * 0.775 + rx * (s_side * 0.20), ny * 0.775 + ry * (s_side * 0.20), 1.74), (0.06, 0.10, 0.46), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.005)
        # Inner cross mullions
        add_box(bm, (nx * 0.775, ny * 0.775, 1.74), (0.36, 0.09, 0.042), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.004)
        add_box(bm, (nx * 0.775, ny * 0.775, 1.74), (0.042, 0.09, 0.44), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.004)

    # 3. 4-Sided Town Clock Faces at Z=2.45m (gold bezel + dedicated exact planar clock UV!)
    clock_face_verts_uv = {}
    for ang_i in range(4):
        ang = ang_i * (math.pi * 0.5)
        fx, fy = math.sin(ang) * 0.78, -math.cos(ang) * 0.78
        add_cyl(bm, (fx, fy, 2.45), 0.34, 0.34, 0.07, segs=20, rot=(math.pi * 0.5, 0.0, ang), mat_idx=3)
        # Circular clock face disc right in front of bezel with exact 0..1 disc UVs
        nx_v = Vector((math.sin(ang), -math.cos(ang), 0.0))
        rx_v = Vector((math.cos(ang), math.sin(ang), 0.0))
        c_pos = nx_v * 0.822 + Vector((0.0, 0.0, 2.45))
        c_v = bm.verts.new(c_pos)
        clock_face_verts_uv[c_v] = (0.5, 0.5)
        ring_v = []
        for s in range(20):
            th = (s / 20.0) * math.tau
            p = c_pos + rx_v * (math.cos(th) * 0.305) + Vector((0.0, 0.0, math.sin(th) * 0.305))
            rv = bm.verts.new(p)
            clock_face_verts_uv[rv] = (0.5 + math.cos(th) * 0.48, 0.5 + math.sin(th) * 0.48)
            ring_v.append(rv)
        for s in range(20):
            sn = (s + 1) % 20
            f = bm.faces.new((c_v, ring_v[s], ring_v[sn]))
            f.material_index = 6
            f.smooth = False

    # 4. Open Timber Belfry Gallery (2.88..3.66m) with corbel ledge, 4 corner timber pillars & gleaming cast-bronze Bell!
    add_box(bm, (0.0, 0.0, 2.90), (1.84, 1.84, 0.14), mat_idx=2, bevel_w=0.018)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * 0.72, sy * 0.72, 3.30), (0.14, 0.14, 0.74), mat_idx=2, bevel_w=0.012)
    # Wooden railing balustrades around belfry
    for sy in (-1, 1):
        add_box(bm, (0.0, sy * 0.72, 3.08), (1.42, 0.08, 0.07), mat_idx=2, bevel_w=0.008)
    for sx in (-1, 1):
        add_box(bm, (sx * 0.72, 0.0, 3.08), (0.08, 1.42, 0.07), mat_idx=2, bevel_w=0.008)
    # Cross yoke beam + gleaming golden-bronze bell hanging cleanly inside open belfry!
    add_box(bm, (0.0, 0.0, 3.54), (1.46, 0.12, 0.12), mat_idx=2, bevel_w=0.010)
    add_cyl(bm, (0.0, 0.0, 3.40), 0.18, 0.10, 0.22, segs=18, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 3.24), 0.30, 0.18, 0.14, segs=18, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 3.16), 0.06, 0.06, 0.10, segs=10, mat_idx=3)

    # 5. Graceful Flared Cerulean-Slate Storybook Spire Roof (3.62..4.88m) + Golden Finial Orb & Weathervane Spire!
    add_cyl(bm, (0.0, 0.0, 3.82), 1.32, 0.84, 0.42, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=5, smooth=False)
    add_cyl(bm, (0.0, 0.0, 4.38), 0.84, 0.06, 0.74, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=5, smooth=False)
    add_cyl(bm, (0.0, 0.0, 4.78), 0.055, 0.015, 0.22, segs=10, mat_idx=3)
    ret_orb = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.09, matrix=Matrix.Translation((0.0, 0.0, 4.74)))
    v_orb = set(ret_orb["verts"])
    for f in bm.faces:
        if all(v in v_orb for v in f.verts):
            f.material_index = 3
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    v_uv = {v.index: uv for v, uv in clock_face_verts_uv.items()}

    mesh = bpy.data.meshes.new("Bell_Tower_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in [stone_m, plaster_m, timber_m, bell_m, glow_m, roof_m, clock_m]:
        mesh.materials.append(m)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        if poly.material_index == 6:
            for li in poly.loop_indices:
                uv_layer.data[li].uv = v_uv.get(mesh.loops[li].vertex_index, (0.5, 0.5))
        else:
            n = poly.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for li in poly.loop_indices:
                vco = mesh.vertices[mesh.loops[li].vertex_index].co
                if az >= ax and az >= ay:
                    u, v = vco.x * 0.9 + 0.5, vco.y * 0.9 + 0.5
                elif ax >= ay:
                    u, v = vco.y * 0.9 + 0.5, vco.z * 0.8
                else:
                    u, v = vco.x * 0.9 + 0.5, vco.z * 0.8
                uv_layer.data[li].uv = (u % 1.0, v % 1.0)
    mesh.update()
    obj = bpy.data.objects.new("Bell_Tower", mesh)
    bpy.context.collection.objects.link(obj)
    out_path = os.path.join(VILLAGE_DIR, "Bell_Tower.glb")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=True, export_materials="EXPORT", export_normals=True, export_texcoords=True,
    )
    print(f"[R95_TREES] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)})")


def main():
    build_common_tree_1()
    build_common_tree_2()
    build_common_tree_3()
    build_birch_tree_1()
    build_birch_tree_2()
    build_autumn_tree_1()
    build_autumn_tree_2()
    build_ghibli_bell_tower()
    print("[R95_TREES] ALL 7 STUDIO GHIBLI FOREST TREES + BELL TOWER BUILT CLEANLY!")


if __name__ == "__main__":
    main()
