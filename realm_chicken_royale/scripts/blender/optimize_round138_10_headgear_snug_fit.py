"""
Round 138 Phase 1 — Blender 5.3.1 Studio Headgear Snug-Fit & Crown-Envelope Polish (10 GLBs).
Fixes scalp/hair clipping through narrow hat crowns, brims, bands & tiny caps across:
  1. acc_head_starlight_witch_hat.glb  (User-reported exact Starlight Crooked Witch Hat!)
  2. acc_head_clockwork_tophat.glb
  3. acc_head_baron_tophat.glb
  4. acc_head_witch_hat.glb
  5. acc_head_meadow_straw_hat.glb
  6. acc_head_marnie_ribbon_hat.glb
  7. acc_head_cloud_halo_beret.glb
  8. acc_head_totoro_leaf_hood.glb
  9. acc_head_sky_captain_cap.glb
 10. acc_head_harbor_sailor_cap.glb
Zero-Cosmetic-Churn: preserves exact filenames, object names, material slots, and 0 embedded PNGs.
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

ASSETS_DIR = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale\assets\models\custom"

# Each spec: (filename, xy_scale, z_scale, z_shift, crown_push_r_min, crown_push_z_max, brim_limit_r)
# - Uniform/proportional base scaling in XY & Z widens the hat body cleanly without warping details.
# - Optional radial crown_push gently widens narrow inner cones/crowns below crown_push_z_max so the
#   chibi hair dome (r ~ 0.21-0.25 at y=0.38-0.44) sits 100% inside the hat with zero scalp poke-through!
SPECS = [
    # 1. Starlight Crooked Witch Hat: widen cone/ribbon band smoothly so scalp never bursts through brim/ribbon
    {"file": "acc_head_starlight_witch_hat.glb", "xy": 1.12, "z": 1.08, "z_shift": 0.000, "crown_push": 0.042, "crown_r_max": 0.25, "crown_z_lo": 0.00, "crown_z_hi": 0.19},
    # 2. Baron Clockwork Tophat: expand cylinder + brim cleanly around chibi scalp dome
    {"file": "acc_head_clockwork_tophat.glb",    "xy": 1.22, "z": 1.08, "z_shift": 0.000, "crown_push": 0.024, "crown_r_max": 0.24, "crown_z_lo": 0.00, "crown_z_hi": 0.20},
    # 3. Baron Gentleman Tophat: drop local z slightly & widen cylinder/brim to hug crown snugly
    {"file": "acc_head_baron_tophat.glb",        "xy": 1.22, "z": 1.08, "z_shift": -0.028, "crown_push": 0.022, "crown_r_max": 0.24, "crown_z_lo": 0.00, "crown_z_hi": 0.18},
    # 4. Classic Witch Hat (5 sub-meshes): widen cone, ribbon & buckle cleanly above brim
    {"file": "acc_head_witch_hat.glb",           "xy": 1.14, "z": 1.06, "z_shift": 0.000, "crown_push": 0.022, "crown_r_max": 0.27, "crown_z_lo": 0.01, "crown_z_hi": 0.16},
    # 5. Meadow Straw Hat: lift shallow crown dome (+24% Z) & expand slightly so hair never bulges out
    {"file": "acc_head_meadow_straw_hat.glb",    "xy": 1.08, "z": 1.26, "z_shift": 0.010, "crown_push": 0.028, "crown_r_max": 0.26, "crown_z_lo": -0.02, "crown_z_hi": 0.18},
    # 6. Marnie Summer Ribbon Hat: widen narrow straw crown & blue ribbon band so hair never clips ribbon
    {"file": "acc_head_marnie_ribbon_hat.glb",   "xy": 1.16, "z": 1.16, "z_shift": 0.000, "crown_push": 0.030, "crown_r_max": 0.25, "crown_z_lo": -0.02, "crown_z_hi": 0.18},
    # 7. Miyazaki Cloud Halo Beret: expand petite beret into plush head-hugging Ghibli beret
    {"file": "acc_head_cloud_halo_beret.glb",    "xy": 1.24, "z": 1.16, "z_shift": 0.000, "crown_push": 0.020, "crown_r_max": 0.26, "crown_z_lo": -0.04, "crown_z_hi": 0.15},
    # 8. Totoro Spirit Leaf Hood: expand tiny 0.208m cap into cozy snug plush hood hugging the scalp
    {"file": "acc_head_totoro_leaf_hood.glb",    "xy": 1.32, "z": 1.18, "z_shift": -0.010, "crown_push": 0.024, "crown_r_max": 0.26, "crown_z_lo": -0.03, "crown_z_hi": 0.14},
    # 9. Laputa Sky Captain Cap: expand crown & gold visor cleanly around full chibi dome
    {"file": "acc_head_sky_captain_cap.glb",     "xy": 1.22, "z": 1.14, "z_shift": 0.000, "crown_push": 0.018, "crown_r_max": 0.26, "crown_z_lo": -0.03, "crown_z_hi": 0.15},
    # 10. Harbor Sailor Cap: expand narrow dome so sailor brim & crown hug scalp with zero poke-through
    {"file": "acc_head_harbor_sailor_cap.glb",   "xy": 1.18, "z": 1.16, "z_shift": 0.006, "crown_push": 0.024, "crown_r_max": 0.27, "crown_z_lo": -0.04, "crown_z_hi": 0.16},
]


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def polish_headgear(spec: dict) -> None:
    fn = spec["file"]
    path = os.path.join(ASSETS_DIR, fn)
    if not os.path.exists(path):
        print(f"SKIP missing: {path}")
        return
    kb_before = os.path.getsize(path) / 1024.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    xy_s = float(spec["xy"])
    z_s = float(spec["z"])
    z_shift = float(spec["z_shift"])
    c_push = float(spec["crown_push"])
    c_rmax = float(spec["crown_r_max"])
    c_zlo = float(spec["crown_z_lo"])
    c_zhi = float(spec["crown_z_hi"])

    total_v_before = 0
    total_v_after = 0
    max_r_after = 0.0
    min_z_after, max_z_after = 999.0, -999.0

    # Bake object transforms into mesh coordinates first so all multi-object hats deform coherently in world/hat space
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    if meshes:
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    for obj in meshes:
        me = obj.data
        total_v_before += len(me.vertices)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        for v in bm.verts:
            x0, y0, z0 = v.co.x, v.co.y, v.co.z
            r0 = math.hypot(x0, y0)
            # Smooth radial crown envelope expansion ONLY on vertices inside the lower crown band
            extra_r = 0.0
            if c_push > 0.0 and r0 > 0.025 and z0 >= c_zlo and z0 <= c_zhi:
                # Fade out smoothly toward brim edge (c_rmax) and top of crown (c_zhi)
                r_mask = 1.0 - smoothstep(c_rmax * 0.72, c_rmax * 1.18, r0)
                z_mid = c_zlo + (c_zhi - c_zlo) * 0.35
                if z0 <= z_mid:
                    z_mask = smoothstep(c_zlo - 0.015, z_mid, z0)
                else:
                    z_mask = 1.0 - smoothstep(z_mid, c_zhi, z0)
                extra_r = c_push * r_mask * z_mask

            nx = x0 * xy_s
            ny = y0 * xy_s
            nz = z0 * z_s + z_shift
            if extra_r > 0.0:
                nr = math.hypot(nx, ny)
                if nr > 1e-5:
                    scale_r = (nr + extra_r) / nr
                    nx *= scale_r
                    ny *= scale_r

            v.co.x = nx
            v.co.y = ny
            v.co.z = nz

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()

        # Preserve smooth Ghibli shading across curved hats
        for p in me.polygons:
            p.use_smooth = True

        total_v_after += len(me.vertices)
        for v in me.vertices:
            r_now = math.hypot(v.co.x, v.co.y)
            if r_now > max_r_after:
                max_r_after = r_now
            if v.co.z < min_z_after:
                min_z_after = v.co.z
            if v.co.z > max_z_after:
                max_z_after = v.co.z

    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_materials="EXPORT",
        export_texcoords=True,
        export_normals=True,
        export_yup=True,
        export_apply=True,
    )
    kb_after = os.path.getsize(path) / 1024.0
    print(f"OK {fn:36s} v={total_v_before}->{total_v_after} kb={kb_before:.1f}->{kb_after:.1f} z=[{min_z_after:+.3f},{max_z_after:+.3f}] max_r={max_r_after:.3f}")


if __name__ == "__main__":
    print("=== Round 138 Phase 1: 10 Headgear Snug-Fit & Crown-Envelope Polish ===")
    for s in SPECS:
        polish_headgear(s)
    print("=== DONE 10 HEADGEAR GLBs ===")
