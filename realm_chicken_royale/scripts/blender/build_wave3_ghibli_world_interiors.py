"""
Wave 3 Studio Ghibli Architectural & World 3D Models Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 6 NEW .glb files into assets/models/custom/ (never overwriting existing GLBs):
  1. ghibli_enterable_inn.glb               — Enterable Two-Story Ghibli Village Inn & Balcony
  2. ghibli_enterable_chalet.glb            — Enterable Frostpeak Alpine Chalet w/ Snow-View Loft Deck
  3. ghibli_enterable_adobe_bazaar.glb      — Enterable Golden Dunes Oasis Bazaar Hall w/ Rooftop Lookout & Cupola
  4. ghibli_vertical_watchtower_ruin.glb    — Enterable Vertical Laputa Watchtower Ruin (+7.6m Deck + Wind Updraft Crystal)
  5. ghibli_ancient_spirit_canopy_tree.glb  — Biome #5 Deep Ancient Spirit Forest Colossal Canopy Tree (~11.5m)
  6. ghibli_viaduct_arch_segment.glb        — Elevated Stone Railway Viaduct Arch Segment (14.0m X, 4.2m W, z=6.2m)

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python build_wave3_ghibli_world_interiors.py

Prints verified Godot-space (X_gd = X_bl, Y_gd = Z_bl, Z_gd = -Y_bl) collider dimensions for @w3-world-biome
and asserts ZERO doorway-blocking geometry triangles across every open archway before export.
"""

import json
import math
import os
import random
import sys
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
os.makedirs(OUT_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# COORDINATE CONVERSION (Blender Z-up -> Godot glTF Y-up)
#   X_gd = +X_bl,  Y_gd = +Z_bl,  Z_gd = -Y_bl
# ---------------------------------------------------------------------------
def bl_pt_to_gd(x, y, z):
    return [round(x, 3), round(z, 3), round(-y, 3)]


def bl_box_to_gd(x0, x1, y0, y1, z0, z1):
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = abs(x1 - x0)
    sy = abs(y1 - y0)
    sz = abs(z1 - z0)
    return {
        "center": [round(cx, 3), round(cz, 3), round(-cy, 3)],
        "size": [round(sx, 3), round(sz, 3), round(sy, 3)],
        "min": [round(min(x0, x1), 3), round(min(z0, z1), 3), round(-max(y0, y1), 3)],
        "max": [round(max(x0, x1), 3), round(max(z0, z1), 3), round(-min(y0, y1), 3)],
    }


# ---------------------------------------------------------------------------
# CORE BLENDER 5.3 SCENE, MATERIAL & MESH HELPERS
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj, smooth=True):
    if obj and obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = smooth


def apply_modifiers(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass


def gmat(name, base_srgb, roughness=0.68, metallic=0.02, spec=0.24, coat=0.0, emission_srgb=None, emission_strength=0.0, double_sided=False):
    return gpu_utils.make_ghibli_mat(
        name,
        base_srgb,
        roughness=roughness,
        metallic=metallic,
        spec=spec,
        coat=coat,
        emission_srgb=emission_srgb,
        emission_strength=emission_strength,
        double_sided=double_sided,
        reuse=False,
    )


def add_box(name, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.018):
    """Create an axis-aligned beveled & edge-split box spanning exact Blender [x0..x1, y0..y1, z0..z1]."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = max(0.01, abs(x1 - x0))
    sy = max(0.01, abs(y1 - y0))
    sz = max(0.01, abs(z1 - z0))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bw = min(bevel_w, sx * 0.16, sy * 0.16, sz * 0.16)
    if bw > 0.002:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bw
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(35.0)
        apply_modifiers(obj)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(40.0)
    apply_modifiers(obj)
    obj.data.materials.append(mat)
    set_smooth(obj, True)
    return obj


def add_prim(kind, name, mat, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=(1, 1, 1), bevel_w=0.0, **kw):
    rot = tuple(math.radians(a) for a in rot_deg)
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("vertices", 16),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 16),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 18),
            ring_count=kw.get("ring_count", 10),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 24),
            minor_segments=kw.get("minor_segments", 10),
            major_radius=kw.get("major_radius", 0.5),
            minor_radius=kw.get("minor_radius", 0.08),
            location=loc,
            rotation=rot,
        )
    elif kind == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=kw.get("subdivisions", 2),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0.0 and kind == "cube":
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(35.0)
        apply_modifiers(obj)
    if kind in ("cube", "cyl", "cone"):
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(40.0)
        apply_modifiers(obj)
    obj.data.materials.append(mat)
    set_smooth(obj, True)
    return obj


def add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.11, subdivisions=2):
    obj = add_prim("ico", name, mat, loc=loc, scale=scale, subdivisions=subdivisions)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0.0:
            v.co.z *= 0.78
    set_smooth(obj, True)
    return obj


def add_loft_tube(name, mat, pts, radii, n_seg=12, aspect_y=1.0, closed_caps=True, flute_amp=0.0, flute_freq=5):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.90 else Vector((0, -1, 0))
        side = tang.cross(up).normalized()
        nrm = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            fl = 1.0 + (flute_amp * math.cos(a * flute_freq + i * 0.45) if flute_amp > 0.0 else 0.0)
            ring.append(bm.verts.new(p + side * (math.cos(a) * rad * fl) + nrm * (math.sin(a) * rad * aspect_y * fl)))
        bm_rings.append(ring)
    for i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and len(bm_rings) >= 2:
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
    set_smooth(obj, True)
    return obj


def add_grid(name, mat, u_steps, v_steps, eval_fn, thickness=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    grid = [
        [bm.verts.new(eval_fn(iu / float(u_steps), iv / float(v_steps))) for iv in range(v_steps + 1)]
        for iu in range(u_steps + 1)
    ]
    for iu in range(u_steps):
        for iv in range(v_steps):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    if thickness > 0.0:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
        apply_modifiers(obj)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(42.0)
    apply_modifiers(obj)
    set_smooth(obj, True)
    return obj


def add_flared_gable_roof(name, mat, trim_mat, gable_mat, cx, cy, z_eave, width_x, depth_y, peak_h, overhang_x=0.55, overhang_y=0.55, eave_flare=0.22, thickness=0.18, ridge_along="Y", snow_mat=None):
    """Miyazaki concave-flared gable roof + watertight curved-top gable attic walls + timber trusses + optional snow blanket."""
    parts = []
    hx = width_x * 0.5 + overhang_x
    hy = depth_y * 0.5 + overhang_y

    def z_profile(t):
        return z_eave + peak_h * ((1.0 - t) ** 1.32) + eave_flare * (t ** 3.0) * 0.32

    if ridge_along == "Y":
        def roof_fn(u, v):
            y = cy - hy + u * (2.0 * hy)
            s = (v - 0.5) * 2.0
            x = cx + s * hx
            return (x, y, z_profile(abs(s)))

        parts.append(add_grid(name + "_Shell", mat, 10, 14, roof_fn, thickness=thickness))
        parts.append(add_prim("cyl", name + "_Ridge", trim_mat, loc=(cx, cy, z_eave + peak_h + 0.08), rot_deg=(90, 0, 0), radius=0.11, depth=hy * 2.06, vertices=12))
        if snow_mat is not None:
            def snow_fn(u, v):
                y = cy - (hy - 0.06) + u * (2.0 * (hy - 0.06))
                s = (v - 0.5) * 2.0
                x = cx + s * (hx - 0.05)
                return (x, y, z_profile(abs(s)) + thickness * 0.5 + 0.14)
            parts.append(add_grid(name + "_SnowBlanket", snow_mat, 10, 14, snow_fn, thickness=0.24))
            parts.append(add_prim("cyl", name + "_SnowRidge", snow_mat, loc=(cx, cy, z_eave + peak_h + 0.28), rot_deg=(90, 0, 0), radius=0.26, depth=hy * 2.02, vertices=12))
            for sy in (-1.0, 1.0):
                for sx_i in range(-3, 4):
                    fx = cx + sx_i * (hx * 0.30)
                    t = min(0.98, abs(fx - cx) / max(0.01, hx))
                    parts.append(add_soft_puff(f"{name}_SnowDrift_{int(sy)}_{sx_i}", snow_mat, (fx, cy + sy * (hy - 0.08), z_profile(t) + 0.08), scale=(0.45, 0.26, 0.22), seed=41 + sx_i * 7 + int(sy * 3)))
        # Watertight gable infill prism along Y
        wx_half = width_x * 0.5 - 0.02
        dy_half = depth_y * 0.5 - 0.02
        mesh = bpy.data.meshes.new(name + "_GableMesh")
        obj = bpy.data.objects.new(name + "_Gable", mesh)
        link_obj(obj)
        bm = bmesh.new()
        n_seg = 12
        fb, ft, bb, bt = [], [], [], []
        for i in range(n_seg + 1):
            u = (i / float(n_seg)) * 2.0 - 1.0
            xv = cx + u * wx_half
            t = min(0.995, abs(xv - cx) / max(0.01, hx))
            zt = max(z_eave - 0.02, z_profile(t) - 0.05)
            fb.append(bm.verts.new((xv, cy - dy_half, z_eave - 0.08)))
            ft.append(bm.verts.new((xv, cy - dy_half, zt)))
            bb.append(bm.verts.new((xv, cy + dy_half, z_eave - 0.08)))
            bt.append(bm.verts.new((xv, cy + dy_half, zt)))
        for i in range(n_seg):
            bm.faces.new((fb[i], fb[i + 1], ft[i + 1], ft[i]))
            bm.faces.new((bb[i + 1], bb[i], bt[i], bt[i + 1]))
            bm.faces.new((ft[i], ft[i + 1], bt[i + 1], bt[i]))
            bm.faces.new((bb[i], bb[i + 1], fb[i + 1], fb[i]))
        bm.faces.new((bb[0], fb[0], ft[0], bt[0]))
        bm.faces.new((fb[-1], bb[-1], bt[-1], ft[-1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(gable_mat)
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(38.0)
        apply_modifiers(obj)
        set_smooth(obj, True)
        parts.append(obj)
        # Half-timber trusses on both gable faces
        for sy in (-1.0, 1.0):
            ty = cy + sy * (dy_half + 0.05)
            parts.append(add_box(f"{name}_EaveTimber_{int(sy)}", trim_mat, cx - wx_half - 0.06, cx + wx_half + 0.06, ty - 0.08, ty + 0.08, z_eave - 0.06, z_eave + 0.14))
            parts.append(add_box(f"{name}_CollarTimber_{int(sy)}", trim_mat, cx - wx_half * 0.56, cx + wx_half * 0.56, ty - 0.07, ty + 0.07, z_eave + peak_h * 0.44, z_eave + peak_h * 0.52))
            parts.append(add_box(f"{name}_KingPost_{int(sy)}", trim_mat, cx - 0.10, cx + 0.10, ty - 0.08, ty + 0.08, z_eave, z_eave + peak_h * 0.88))
            for sx in (-1.0, 1.0):
                parts.append(add_prim("cube", f"{name}_Strut_{int(sy)}_{int(sx)}", trim_mat, loc=(cx + sx * wx_half * 0.42, ty, z_eave + peak_h * 0.24), rot_deg=(0, -sx * 36.0, 0), scale=(0.14, 0.14, peak_h * 0.46), bevel_w=0.015))
    else:
        # Ridge running along X
        def roof_fn_x(u, v):
            x = cx - hx + u * (2.0 * hx)
            s = (v - 0.5) * 2.0
            y = cy + s * hy
            return (x, y, z_profile(abs(s)))

        parts.append(add_grid(name + "_Shell", mat, 10, 14, roof_fn_x, thickness=thickness))
        parts.append(add_prim("cyl", name + "_Ridge", trim_mat, loc=(cx, cy, z_eave + peak_h + 0.08), rot_deg=(0, 90, 0), radius=0.11, depth=hx * 2.06, vertices=12))
        if snow_mat is not None:
            def snow_fn_x(u, v):
                x = cx - (hx - 0.06) + u * (2.0 * (hx - 0.06))
                s = (v - 0.5) * 2.0
                y = cy + s * (hy - 0.05)
                return (x, y, z_profile(abs(s)) + thickness * 0.5 + 0.14)
            parts.append(add_grid(name + "_SnowBlanket", snow_mat, 10, 14, snow_fn_x, thickness=0.24))
            parts.append(add_prim("cyl", name + "_SnowRidge", snow_mat, loc=(cx, cy, z_eave + peak_h + 0.28), rot_deg=(0, 90, 0), radius=0.26, depth=hx * 2.02, vertices=12))
        wx_half = width_x * 0.5 - 0.02
        dy_half = depth_y * 0.5 - 0.02
        mesh = bpy.data.meshes.new(name + "_GableMesh")
        obj = bpy.data.objects.new(name + "_Gable", mesh)
        link_obj(obj)
        bm = bmesh.new()
        n_seg = 12
        lb, lt, rb, rt = [], [], [], []
        for i in range(n_seg + 1):
            u = (i / float(n_seg)) * 2.0 - 1.0
            yv = cy + u * dy_half
            t = min(0.995, abs(yv - cy) / max(0.01, hy))
            zt = max(z_eave - 0.02, z_profile(t) - 0.05)
            lb.append(bm.verts.new((cx - wx_half, yv, z_eave - 0.08)))
            lt.append(bm.verts.new((cx - wx_half, yv, zt)))
            rb.append(bm.verts.new((cx + wx_half, yv, z_eave - 0.08)))
            rt.append(bm.verts.new((cx + wx_half, yv, zt)))
        for i in range(n_seg):
            bm.faces.new((lb[i + 1], lb[i], lt[i], lt[i + 1]))
            bm.faces.new((rb[i], rb[i + 1], rt[i + 1], rt[i]))
            bm.faces.new((lt[i + 1], lt[i], rt[i], rt[i + 1]))
            bm.faces.new((rb[i + 1], rb[i], lb[i], lb[i + 1]))
        bm.faces.new((lb[0], rb[0], rt[0], lt[0]))
        bm.faces.new((rb[-1], lb[-1], lt[-1], rt[-1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(gable_mat)
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(38.0)
        apply_modifiers(obj)
        set_smooth(obj, True)
        parts.append(obj)
    return parts


def add_stair_flight(name, tread_mat, rail_mat, p_start, p_end, width, n_steps, rail_side=None, under_base_z=None, rail_h=0.90, slab_thick=0.28):
    """
    Build a crisp architectural staircase from p_start=(x0,y0,z0) to p_end=(x1,y1,z1)
    aligned along either X or Y axis, with solid stepped treads, sloped under-stringer/base,
    and optional carved outer railing.
    """
    parts = []
    sx0, sy0, sz0 = p_start
    sx1, sy1, sz1 = p_end
    dx = sx1 - sx0
    dy = sy1 - sy0
    dz = sz1 - sz0
    along_y = abs(dy) >= abs(dx)
    hw = width * 0.5

    for i in range(n_steps):
        t0 = i / float(n_steps)
        t1 = (i + 1) / float(n_steps)
        zt = sz0 + dz * t1
        zb = under_base_z if under_base_z is not None else max(sz0 - slab_thick, zt - (dz / n_steps) - slab_thick)
        if along_y:
            ya = sy0 + dy * t0
            yb = sy0 + dy * t1
            parts.append(add_box(f"{name}_Step_{i}", tread_mat, sx0 - hw, sx0 + hw, min(ya, yb), max(ya, yb), zb, zt, bevel_w=0.015))
        else:
            xa = sx0 + dx * t0
            xb = sx0 + dx * t1
            parts.append(add_box(f"{name}_Step_{i}", tread_mat, min(xa, xb), max(xa, xb), sy0 - hw, sy0 + hw, zb, zt, bevel_w=0.015))

    # Inclined timber/stone handrail along rail_side (-1 or +1 perpendicular to climb axis)
    if rail_side is not None and rail_mat is not None:
        horiz = math.hypot(dx, dy)
        length = math.hypot(horiz, dz)
        pitch = math.atan2(dz, horiz)
        n_posts = max(3, n_steps // 3 + 1)
        for pi in range(n_posts):
            t = pi / float(n_posts - 1)
            pz = sz0 + dz * t
            if along_y:
                px = sx0 + rail_side * (hw - 0.07)
                py = sy0 + dy * t
            else:
                px = sx0 + dx * t
                py = sy0 + rail_side * (hw - 0.07)
            parts.append(add_box(f"{name}_Post_{pi}", rail_mat, px - 0.06, px + 0.06, py - 0.06, py + 0.06, pz - 0.08, pz + rail_h, bevel_w=0.01))
        # Top handrail bar
        mid_z = (sz0 + sz1) * 0.5 + rail_h - 0.04
        if along_y:
            rx_deg = math.degrees(pitch) if dy > 0 else -math.degrees(pitch)
            px = sx0 + rail_side * (hw - 0.07)
            py = (sy0 + sy1) * 0.5
            parts.append(add_prim("cube", f"{name}_TopRail", rail_mat, loc=(px, py, mid_z), rot_deg=(rx_deg, 0, 0), scale=(0.11, length + 0.16, 0.10), bevel_w=0.015))
            parts.append(add_prim("cube", f"{name}_MidRail", rail_mat, loc=(px, py, mid_z - 0.36), rot_deg=(rx_deg, 0, 0), scale=(0.07, length + 0.10, 0.07), bevel_w=0.01))
        else:
            ry_deg = -math.degrees(pitch) if dx > 0 else math.degrees(pitch)
            px = (sx0 + sx1) * 0.5
            py = sy0 + rail_side * (hw - 0.07)
            parts.append(add_prim("cube", f"{name}_TopRail", rail_mat, loc=(px, py, mid_z), rot_deg=(0, ry_deg, 0), scale=(length + 0.16, 0.11, 0.10), bevel_w=0.015))
            parts.append(add_prim("cube", f"{name}_MidRail", rail_mat, loc=(px, py, mid_z - 0.36), rot_deg=(0, ry_deg, 0), scale=(length + 0.10, 0.07, 0.07), bevel_w=0.01))
    return parts


def add_railing_span(name, mat, p0, p1, z_base, height=0.92, post_step=1.15, snow_mat=None):
    """Build a crisp timber or stone railing along a horizontal segment p0=(x0,y0) -> p1=(x1,y1)."""
    parts = []
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 0.05:
        return parts
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    parts.append(add_prim("cube", f"{name}_TopBar", mat, loc=(cx, cy, z_base + height - 0.05), rot_deg=(0, 0, ang), scale=(dist + 0.12, 0.11, 0.10), bevel_w=0.015))
    parts.append(add_prim("cube", f"{name}_MidBar", mat, loc=(cx, cy, z_base + height * 0.52), rot_deg=(0, 0, ang), scale=(dist + 0.04, 0.07, 0.07), bevel_w=0.01))
    parts.append(add_prim("cube", f"{name}_BotBar", mat, loc=(cx, cy, z_base + 0.10), rot_deg=(0, 0, ang), scale=(dist + 0.04, 0.08, 0.08), bevel_w=0.01))
    n_p = max(2, int(round(dist / post_step)) + 1)
    for i in range(n_p):
        t = i / float(n_p - 1)
        px = x0 + dx * t
        py = y0 + dy * t
        parts.append(add_box(f"{name}_Post_{i}", mat, px - 0.06, px + 0.06, py - 0.06, py + 0.06, z_base - 0.04, z_base + height + 0.04, bevel_w=0.01))
    if snow_mat is not None:
        parts.append(add_prim("cube", f"{name}_RailSnow", snow_mat, loc=(cx, cy, z_base + height + 0.05), rot_deg=(0, 0, ang), scale=(dist + 0.08, 0.14, 0.11), bevel_w=0.03))
    return parts


def add_window_frame(name, frame_mat, glow_mat, cx, cy, cz, width, height, axis="Y", depth=0.14, sill_mat=None):
    """Recessed glowing Ghibli mullioned window with wooden frame & crossbars."""
    parts = []
    if axis == "Y":
        parts.append(add_box(f"{name}_Glow", glow_mat, cx - width * 0.44, cx + width * 0.44, cy - depth * 0.35, cy + depth * 0.35, cz - height * 0.44, cz + height * 0.44, bevel_w=0.0))
        parts.append(add_box(f"{name}_Top", frame_mat, cx - width * 0.54, cx + width * 0.54, cy - depth * 0.60, cy + depth * 0.60, cz + height * 0.42, cz + height * 0.54, bevel_w=0.01))
        parts.append(add_box(f"{name}_Bot", sill_mat or frame_mat, cx - width * 0.58, cx + width * 0.58, cy - depth * 0.85, cy + depth * 0.85, cz - height * 0.56, cz - height * 0.42, bevel_w=0.015))
        parts.append(add_box(f"{name}_L", frame_mat, cx - width * 0.54, cx - width * 0.42, cy - depth * 0.58, cy + depth * 0.58, cz - height * 0.46, cz + height * 0.46, bevel_w=0.01))
        parts.append(add_box(f"{name}_R", frame_mat, cx + width * 0.42, cx + width * 0.54, cy - depth * 0.58, cy + depth * 0.58, cz - height * 0.46, cz + height * 0.46, bevel_w=0.01))
        parts.append(add_box(f"{name}_MullV", frame_mat, cx - 0.035, cx + 0.035, cy - depth * 0.48, cy + depth * 0.48, cz - height * 0.44, cz + height * 0.44, bevel_w=0.005))
        parts.append(add_box(f"{name}_MullH", frame_mat, cx - width * 0.44, cx + width * 0.44, cy - depth * 0.48, cy + depth * 0.48, cz - 0.035, cz + 0.035, bevel_w=0.005))
    else:
        parts.append(add_box(f"{name}_Glow", glow_mat, cx - depth * 0.35, cx + depth * 0.35, cy - width * 0.44, cy + width * 0.44, cz - height * 0.44, cz + height * 0.44, bevel_w=0.0))
        parts.append(add_box(f"{name}_Top", frame_mat, cx - depth * 0.60, cx + depth * 0.60, cy - width * 0.54, cy + width * 0.54, cz + height * 0.42, cz + height * 0.54, bevel_w=0.01))
        parts.append(add_box(f"{name}_Bot", sill_mat or frame_mat, cx - depth * 0.85, cx + depth * 0.85, cy - width * 0.58, cy + width * 0.58, cz - height * 0.56, cz - height * 0.42, bevel_w=0.015))
        parts.append(add_box(f"{name}_L", frame_mat, cx - depth * 0.58, cx + depth * 0.58, cy - width * 0.54, cy - width * 0.42, cz - height * 0.46, cz + height * 0.46, bevel_w=0.01))
        parts.append(add_box(f"{name}_R", frame_mat, cx - depth * 0.58, cx + depth * 0.58, cy + width * 0.42, cy + width * 0.54, cz - height * 0.46, cz + height * 0.46, bevel_w=0.01))
        parts.append(add_box(f"{name}_MullV", frame_mat, cx - depth * 0.48, cx + depth * 0.48, cy - 0.035, cy + 0.035, cz - height * 0.44, cz + height * 0.44, bevel_w=0.005))
        parts.append(add_box(f"{name}_MullH", frame_mat, cx - depth * 0.48, cx + depth * 0.48, cy - width * 0.44, cy + width * 0.44, cz - 0.035, cz + 0.035, bevel_w=0.005))
    return parts


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.45, radius=0.20):
    parts = [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.03, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.15, radius2=0.04, depth=0.14, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.22), scale=(radius, radius, radius * 1.15), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", metal_mat, loc=(cx, cy, z_top - chain_len - 0.34), major_radius=radius * 0.82, minor_radius=0.028, major_segments=14, minor_segments=6),
    ]
    return parts


def join_parts(parts, name, pivot=(0.0, 0.0, 0.0)):
    valid = [o for o in parts if o is not None and o.type == "MESH" and len(o.data.polygons) > 0]
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    piv = Vector(pivot)
    if piv.length_squared > 1e-8:
        for v in obj.data.vertices:
            v.co -= piv
        obj.data.update()
        obj.location = piv
    bpy.context.view_layer.update()
    return obj


def verify_clear_volumes(objs, asset_name, openings):
    """
    Strictly inspect every polygon of every mesh object in Blender world space and assert
    that ZERO polygons penetrate any open doorway/archway volume (shrunk by 0.05m tolerance).
    """
    eps = 0.05
    for op in openings:
        oname, x0, x1, y0, y1, z0, z1 = op
        bx0, bx1 = min(x0, x1) + eps, max(x0, x1) - eps
        by0, by1 = min(y0, y1) + eps, max(y0, y1) - eps
        bz0, bz1 = min(z0, z1) + eps, max(z0, z1) - eps
        hits = 0
        for obj in objs:
            if obj is None or obj.type != "MESH":
                continue
            mw = obj.matrix_world
            verts = [mw @ v.co for v in obj.data.vertices]
            for poly in obj.data.polygons:
                pvs = [verts[vi] for vi in poly.vertices]
                px0 = min(v.x for v in pvs)
                px1 = max(v.x for v in pvs)
                py0 = min(v.y for v in pvs)
                py1 = max(v.y for v in pvs)
                pz0 = min(v.z for v in pvs)
                pz1 = max(v.z for v in pvs)
                if px1 > bx0 and px0 < bx1 and py1 > by0 and py0 < by1 and pz1 > bz0 and pz0 < bz1:
                    # Also verify polygon centroid or any vertex is strictly inside or crosses
                    c = sum(pvs, Vector((0, 0, 0))) / float(len(pvs))
                    if (bx0 <= c.x <= bx1 and by0 <= c.y <= by1 and bz0 <= c.z <= bz1) or any(
                        (bx0 < v.x < bx1 and by0 < v.y < by1 and bz0 < v.z < bz1) for v in pvs
                    ):
                        hits += 1
        if hits > 0:
            raise RuntimeError(
                f"[DOORWAY_BLOCKED] {asset_name} opening '{oname}' ({x0:.2f}..{x1:.2f}, {y0:.2f}..{y1:.2f}, {z0:.2f}..{z1:.2f}) has {hits} obstructing polygons!"
            )
        print(f"  [CLEAR_CHECK OK] {asset_name} -> {oname}: 0 blocking polys in ({x0:.2f}..{x1:.2f}, {y0:.2f}..{y1:.2f}, {z0:.2f}..{z1:.2f})")


def compute_bounds_gd(objs):
    bpy.context.view_layer.update()
    mins = [1e9, 1e9, 1e9]
    maxs = [-1e9, -1e9, -1e9]
    for obj in objs:
        if obj is None or obj.type != "MESH":
            continue
        mw = obj.matrix_world
        for v in obj.data.vertices:
            p = mw @ v.co
            gx, gy, gz = p.x, p.z, -p.y
            mins[0] = min(mins[0], gx)
            mins[1] = min(mins[1], gy)
            mins[2] = min(mins[2], gz)
            maxs[0] = max(maxs[0], gx)
            maxs[1] = max(maxs[1], gy)
            maxs[2] = max(maxs[2], gz)
    return {"min": [round(m, 3) for m in mins], "max": [round(m, 3) for m in maxs], "size": [round(maxs[i] - mins[i], 3) for i in range(3)]}


def export_wave3_glb(objs, glb_name, ao_name, ao_size=1024, dist=0.65, openings=None):
    if openings:
        verify_clear_volumes(objs, glb_name, openings)
    bounds_gd = compute_bounds_gd(objs)
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=dist,
        multiply_into_albedo=False,
        skip_mat_keywords=("glow", "flame", "ember", "crystal", "lantern", "window", "moss_glow", "rune", "fire", "water"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    out_path = os.path.join(OUT_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    size_bytes = os.path.getsize(out_path)
    print(f"[WAVE3_ARCH] Exported {glb_name} ({size_bytes:,} bytes) | Godot AABB size={bounds_gd['size']} y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]")
    return out_path, bounds_gd


# ===========================================================================
# 1. ghibli_enterable_inn.glb
#    Enterable Two-Story Ghibli Village Inn & Balcony
# ===========================================================================
def build_enterable_inn():
    clear_scene()
    stone = gmat("Inn_CobbleStone", (0.58, 0.56, 0.52), roughness=0.82)
    plaster = gmat("Inn_WarmCreamPlaster", (0.96, 0.91, 0.80), roughness=0.68)
    timber = gmat("Inn_WalnutTimber", (0.38, 0.23, 0.13), roughness=0.66)
    oak_floor = gmat("Inn_OakPlanks", (0.58, 0.38, 0.22), roughness=0.62)
    terra = gmat("Inn_TerracottaRoof", (0.78, 0.34, 0.22), roughness=0.58)
    brick = gmat("Inn_HearthBrick", (0.64, 0.30, 0.22), roughness=0.78)
    rug_red = gmat("Inn_WovenRug", (0.76, 0.24, 0.22), roughness=0.76)
    rug_gold = gmat("Inn_RugTrim", (0.92, 0.72, 0.30), roughness=0.68)
    brass = gmat("Inn_WarmBrass", (0.92, 0.74, 0.28), roughness=0.28, metallic=0.72)
    vine = gmat("Inn_IvyLeaf", (0.20, 0.54, 0.24), roughness=0.64)
    flower = gmat("Inn_GeraniumRed", (0.88, 0.26, 0.28), roughness=0.56)
    win_glow = gmat("Inn_WindowGlow", (1.0, 0.88, 0.48), roughness=0.16, emission_srgb=(1.0, 0.82, 0.34), emission_strength=2.2)
    fire_glow = gmat("Inn_HearthFireGlow", (1.0, 0.54, 0.14), roughness=0.14, emission_srgb=(1.0, 0.48, 0.10), emission_strength=3.2)

    parts = []

    # 1. Deeply grounded cobblestone plinth (-0.55..0.35) + oak interior floor top at z=0.35
    parts.append(add_box("Inn_BasePlinth", stone, -4.40, 4.40, -4.00, 4.00, -0.55, 0.31, bevel_w=0.03))
    parts.append(add_box("Inn_OakFloor", oak_floor, -4.16, 4.16, -3.76, 3.76, 0.30, 0.35, bevel_w=0.008))
    # Gentle entry stone steps at front (-Y) and side (+X) doorways
    parts.append(add_box("Inn_FrontStep", stone, -1.65, 1.65, -4.65, -4.00, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Inn_SideStep", stone, 4.40, 5.05, -1.45, 1.45, -0.55, 0.18, bevel_w=0.02))
    # Ground landing pad for exterior -X staircase
    parts.append(add_box("Inn_StairBotPad", stone, -5.65, -4.20, 3.60, 4.45, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("Inn_StairBotStep", stone, -5.65, -4.20, 4.45, 5.10, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Walls (8.40m W x 7.60m D, thickness=0.36m, z=0.35..3.55)
    # Front -Y wall: open central doorway x in [-1.30, +1.30] (2.60m W), z in [0.35, 3.25] (2.90m H)
    parts.append(add_box("Inn_WallFrontL", plaster, -4.20, -1.30, -3.80, -3.44, 0.35, 3.55))
    parts.append(add_box("Inn_WallFrontR", plaster, 1.30, 4.20, -3.80, -3.44, 0.35, 3.55))
    parts.append(add_box("Inn_WallFrontLintel", plaster, -1.30, 1.30, -3.80, -3.44, 3.25, 3.55))
    # Front doorway timber arch frame (strictly outside x=[-1.30..+1.30], z=[0.35..3.25])
    parts.append(add_box("Inn_FrontDoorJambL", timber, -1.48, -1.30, -3.86, -3.38, 0.35, 3.38))
    parts.append(add_box("Inn_FrontDoorJambR", timber, 1.30, 1.48, -3.86, -3.38, 0.35, 3.38))
    parts.append(add_box("Inn_FrontDoorHeader", timber, -1.56, 1.56, -3.88, -3.36, 3.25, 3.45))

    # Right +X wall: open side doorway y in [-1.10, +1.10] (2.20m W), z in [0.35, 3.05] (2.70m H)
    parts.append(add_box("Inn_WallRightF", plaster, 3.84, 4.20, -3.80, -1.10, 0.35, 3.55))
    parts.append(add_box("Inn_WallRightB", plaster, 3.84, 4.20, 1.10, 3.80, 0.35, 3.55))
    parts.append(add_box("Inn_WallRightLintel", plaster, 3.84, 4.20, -1.10, 1.10, 3.05, 3.55))
    parts.append(add_box("Inn_SideDoorJambF", timber, 3.78, 4.26, -1.26, -1.10, 0.35, 3.18))
    parts.append(add_box("Inn_SideDoorJambB", timber, 3.78, 4.26, 1.10, 1.26, 0.35, 3.18))
    parts.append(add_box("Inn_SideDoorHeader", timber, 3.76, 4.28, -1.34, 1.34, 3.05, 3.24))

    # Solid Back +Y wall & Solid Left -X wall
    parts.append(add_box("Inn_WallBack", plaster, -4.20, 4.20, 3.44, 3.80, 0.35, 3.55))
    parts.append(add_box("Inn_WallLeft", plaster, -4.20, -3.84, -3.80, 3.80, 0.35, 3.55))

    # Half-timber corner posts, waist band & decorative stone quoins
    for cx, cy in [(-4.14, -3.74), (4.14, -3.74), (-4.14, 3.74), (4.14, 3.74)]:
        parts.append(add_box(f"Inn_CornerPost_{cx}_{cy}", timber, cx - 0.14, cx + 0.14, cy - 0.14, cy + 0.14, 0.35, 3.58))
        parts.append(add_box(f"Inn_CornerStone_{cx}_{cy}", stone, cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, 0.35, 1.15))
    # Horizontal wainscoting timber rails (broken cleanly around doorways)
    parts.append(add_box("Inn_BandFrontL", timber, -4.24, -1.34, -3.84, -3.76, 1.12, 1.26))
    parts.append(add_box("Inn_BandFrontR", timber, 1.34, 4.24, -3.84, -3.76, 1.12, 1.26))
    parts.append(add_box("Inn_BandBack", timber, -4.24, 4.24, 3.76, 3.84, 1.12, 1.26))
    parts.append(add_box("Inn_BandLeft", timber, -4.24, -4.16, -3.84, 3.84, 1.12, 1.26))
    # Glowing tavern ground-floor windows + flowerboxes
    for wx in (-2.75, 2.75):
        parts.extend(add_window_frame(f"Inn_FrontWin_{wx}", timber, win_glow, wx, -3.82, 2.15, 1.25, 1.15, axis="Y"))
        parts.append(add_box(f"Inn_FBox_{wx}", timber, wx - 0.68, wx + 0.68, -4.12, -3.82, 1.38, 1.62))
        for fi in range(-2, 3):
            parts.append(add_soft_puff(f"Inn_Flower_{wx}_{fi}", flower if fi % 2 == 0 else vine, (wx + fi * 0.24, -3.98, 1.72), scale=(0.18, 0.16, 0.15), seed=10 + fi))
    parts.extend(add_window_frame("Inn_BackWinL", timber, win_glow, -2.55, 3.82, 2.15, 1.30, 1.15, axis="Y"))
    parts.extend(add_window_frame("Inn_BackWinR", timber, win_glow, 2.55, 3.82, 2.15, 1.30, 1.15, axis="Y"))
    parts.extend(add_window_frame("Inn_RightWinF", timber, win_glow, 4.22, -2.45, 2.15, 1.15, 1.10, axis="X"))
    parts.extend(add_window_frame("Inn_RightWinB", timber, win_glow, 4.22, 2.45, 2.15, 1.15, 1.10, axis="X"))

    # 3. Cozy Interior Furniture (hearth against +Y back wall, bench/table along -X wall, rug, rafters, lantern)
    parts.append(add_box("Inn_RugOuter", rug_gold, -2.00, 2.00, -1.65, 1.55, 0.35, 0.368, bevel_w=0.005))
    parts.append(add_box("Inn_RugInner", rug_red, -1.80, 1.80, -1.45, 1.35, 0.355, 0.376, bevel_w=0.005))
    # Stone Hearth Fireplace at back wall (+Y, x in [-1.25..+1.25], y in [2.62..3.44])
    parts.append(add_box("Inn_HearthBase", stone, -1.35, 1.35, 2.45, 3.44, 0.35, 0.56))
    parts.append(add_box("Inn_HearthPillarL", brick, -1.25, -0.68, 2.62, 3.44, 0.56, 1.90))
    parts.append(add_box("Inn_HearthPillarR", brick, 0.68, 1.25, 2.62, 3.44, 0.56, 1.90))
    parts.append(add_box("Inn_HearthBack", brick, -0.70, 0.70, 3.18, 3.44, 0.56, 1.90))
    parts.append(add_box("Inn_HearthMantel", timber, -1.42, 1.42, 2.46, 3.44, 1.88, 2.08))
    parts.append(add_box("Inn_HearthHood", brick, -1.05, 1.05, 2.74, 3.44, 2.08, 3.55))
    parts.append(add_prim("cyl", "Inn_FireLogA", timber, loc=(-0.15, 2.94, 0.68), rot_deg=(0, 82, 18), radius=0.09, depth=0.72, vertices=10))
    parts.append(add_prim("cyl", "Inn_FireLogB", timber, loc=(0.14, 2.96, 0.72), rot_deg=(0, 96, -24), radius=0.09, depth=0.72, vertices=10))
    parts.append(add_soft_puff("Inn_HearthFlameCore", fire_glow, (0.0, 2.92, 0.98), scale=(0.34, 0.22, 0.42), seed=77))
    parts.append(add_soft_puff("Inn_HearthFlameSide", fire_glow, (-0.22, 2.94, 0.86), scale=(0.20, 0.16, 0.28), seed=78))
    # Wooden Tavern Counter / Bench tucked cleanly along -X wall (leaving room center wide open)
    parts.append(add_box("Inn_BenchSeat", oak_floor, -3.78, -3.14, -1.65, 1.45, 0.78, 0.88))
    parts.append(add_box("Inn_BenchBack", timber, -3.82, -3.68, -1.65, 1.45, 0.88, 1.48))
    for by in (-1.45, 0.0, 1.25):
        parts.append(add_box(f"Inn_BenchLeg_{by}", timber, -3.74, -3.18, by - 0.08, by + 0.08, 0.35, 0.78))
    parts.append(add_box("Inn_SideTableTop", oak_floor, -3.02, -2.30, -0.95, 0.85, 1.12, 1.22))
    parts.append(add_box("Inn_SideTableLegF", timber, -2.92, -2.40, -0.78, -0.64, 0.35, 1.12))
    parts.append(add_box("Inn_SideTableLegB", timber, -2.92, -2.40, 0.54, 0.68, 0.35, 1.12))
    parts.append(add_prim("cyl", "Inn_TableMug", brass, loc=(-2.62, -0.25, 1.32), radius=0.08, depth=0.18, vertices=10))
    # Interior ceiling rafters & hanging warm brass tavern lantern
    for rx in (-2.50, 0.0, 2.50):
        parts.append(add_box(f"Inn_Rafter_{rx}", timber, rx - 0.11, rx + 0.11, -3.44, 3.44, 3.36, 3.56))
    parts.extend(add_hanging_lantern("Inn_CenterLantern", brass, win_glow, 0.0, 0.0, 3.38, chain_len=0.22, radius=0.20))

    # 4. 2nd-Floor Slab & Walkable L-Shaped Balcony Deck (z_top = 3.85)
    parts.append(add_box("Inn_DeckMain", oak_floor, -4.32, 4.35, -3.90, 3.90, 3.55, 3.85, bevel_w=0.02))
    parts.append(add_box("Inn_DeckFrontBalcony", oak_floor, -5.65, 4.35, -5.15, -3.90, 3.55, 3.85, bevel_w=0.02))
    parts.append(add_box("Inn_DeckSideLanding", oak_floor, -5.65, -4.20, -3.90, -1.60, 3.55, 3.85, bevel_w=0.02))
    # Porch timber support pillars (clear of [-1.30..+1.30] front doorway!)
    for px in (-5.45, -4.05, -1.85, 1.85, 4.15):
        parts.append(add_box(f"Inn_VerandaPost_{px}", timber, px - 0.14, px + 0.14, -5.06, -4.78, -0.55, 3.58))
        parts.append(add_box(f"Inn_VerandaPlinth_{px}", stone, px - 0.22, px + 0.22, -5.14, -4.70, -0.55, 0.42))
    # Extra support post under -X balcony corner landing
    parts.append(add_box("Inn_SideLandingPost", timber, -5.58, -5.32, -1.78, -1.52, -0.55, 3.58))
    # Balcony railings (z=3.85..4.78), leaving stair arrival opening at x in [-5.65..-4.20], y=-1.60 open!
    parts.extend(add_railing_span("Inn_RailFront", timber, (-5.54, -5.04), (4.24, -5.04), 3.85, height=0.92))
    parts.extend(add_railing_span("Inn_RailRight", timber, (4.24, -5.04), (4.24, -2.15), 3.85, height=0.92))
    parts.extend(add_railing_span("Inn_RailLeftCorner", timber, (-5.54, -5.04), (-5.54, -1.60), 3.85, height=0.92))
    # Hanging porch inn-sign lantern at front-right column
    parts.append(add_box("Inn_SignArm", timber, 1.85, 2.70, -4.96, -4.86, 3.08, 3.18))
    parts.extend(add_hanging_lantern("Inn_PorchLantern", brass, win_glow, 2.52, -4.91, 3.08, chain_len=0.18, radius=0.18))

    # 5. Exterior Wooden Staircase (-X side, x in [-5.60..-4.20], climbs y=+3.60 -> y=-1.60, z=0.35 -> 3.85)
    parts.extend(add_stair_flight(
        "Inn_ExtStair",
        oak_floor,
        timber,
        p_start=(-4.90, 3.60, 0.35),
        p_end=(-4.90, -1.60, 3.85),
        width=1.40,
        n_steps=14,
        rail_side=-1.0,
        under_base_z=None,
        rail_h=0.92,
        slab_thick=0.30,
    ))
    # Supporting timber stilts under stair stringer grounded to -0.55
    for sy_p, sz_top in [(1.80, 1.45), (0.0, 2.65)]:
        parts.append(add_box(f"Inn_StairSupport_{sy_p}", timber, -5.56, -5.34, sy_p - 0.10, sy_p + 0.10, -0.55, sz_top))

    # 6. 2nd-Story Upper Cottage Body (x in [-4.00..+4.00], y in [-2.15..+3.70], z in [3.85..6.20])
    parts.append(add_box("Inn_UpperBody", plaster, -4.00, 4.00, -2.15, 3.70, 3.85, 6.20))
    for cx, cy in [(-3.95, -2.10), (3.95, -2.10), (-3.95, 3.65), (3.95, 3.65)]:
        parts.append(add_box(f"Inn_UpPost_{cx}_{cy}", timber, cx - 0.13, cx + 0.13, cy - 0.13, cy + 0.13, 3.85, 6.24))
    # Upper balcony door (decorative timber arch) + warm glowing upper inn windows
    parts.append(add_box("Inn_UpBalcDoorFrame", timber, -0.82, 0.82, -2.24, -2.12, 3.85, 5.82))
    parts.append(add_box("Inn_UpBalcDoorPanel", oak_floor, -0.66, 0.66, -2.20, -2.10, 3.85, 5.68))
    parts.append(add_box("Inn_UpBalcDoorGlass", win_glow, -0.44, 0.44, -2.23, -2.15, 4.78, 5.52))
    parts.extend(add_window_frame("Inn_UpWinL", timber, win_glow, -2.45, -2.18, 5.05, 1.25, 1.10, axis="Y"))
    parts.extend(add_window_frame("Inn_UpWinR", timber, win_glow, 2.45, -2.18, 5.05, 1.25, 1.10, axis="Y"))
    parts.extend(add_window_frame("Inn_UpWinSideL", timber, win_glow, -4.02, 0.80, 5.05, 1.35, 1.10, axis="X"))
    parts.extend(add_window_frame("Inn_UpWinSideR", timber, win_glow, 4.02, 0.80, 5.05, 1.35, 1.10, axis="X"))
    parts.extend(add_window_frame("Inn_UpWinBackL", timber, win_glow, -2.25, 3.72, 5.05, 1.20, 1.10, axis="Y"))
    parts.extend(add_window_frame("Inn_UpWinBackR", timber, win_glow, 2.25, 3.72, 5.05, 1.20, 1.10, axis="Y"))

    # 7. Warm Terracotta Flared Ghibli Pitched Roof & Brick Chimney!
    parts.extend(add_flared_gable_roof(
        "Inn_Roof",
        mat=terra,
        trim_mat=timber,
        gable_mat=plaster,
        cx=0.0,
        cy=0.775,
        z_eave=6.08,
        width_x=8.00,
        depth_y=5.85,
        peak_h=2.55,
        overhang_x=0.72,
        overhang_y=0.68,
        eave_flare=0.26,
        thickness=0.20,
        ridge_along="Y",
    ))
    # Brick fireplace chimney climbing cleanly through back slope of roof + twin clay pots
    parts.append(add_box("Inn_ChimneyShaft", brick, -0.68, 0.68, 2.66, 3.64, 5.60, 8.95, bevel_w=0.03))
    parts.append(add_box("Inn_ChimneyCap", stone, -0.80, 0.80, 2.54, 3.76, 8.88, 9.12, bevel_w=0.02))
    parts.append(add_prim("cyl", "Inn_ChimneyPotL", terra, loc=(-0.28, 3.15, 9.36), radius=0.16, depth=0.48, vertices=12))
    parts.append(add_prim("cyl", "Inn_ChimneyPotR", terra, loc=(0.28, 3.15, 9.36), radius=0.16, depth=0.48, vertices=12))
    # Creeping Miyazaki ivy accents along corner eaves
    for ix, iy, iz, sc in [(-4.22, -3.72, 3.45, (0.35, 0.35, 0.45)), (4.22, -3.72, 3.45, (0.32, 0.32, 0.40)), (-4.22, 3.70, 3.10, (0.36, 0.34, 0.50))]:
        parts.append(add_soft_puff(f"Inn_Ivy_{ix}_{iy}", vine, (ix, iy, iz), scale=sc, seed=int(abs(ix * 11 + iy * 7))))

    joined = join_parts(parts, "GhibliEnterableInn")
    openings = [
        ("FrontDoor_-Y", -1.30, 1.30, -3.90, -3.35, 0.35, 3.25),
        ("SideDoor_+X", 3.75, 4.30, -1.10, 1.10, 0.35, 3.05),
    ]
    _, bounds_gd = export_wave3_glb([joined], "ghibli_enterable_inn.glb", "GhibliEnterableInn_AO", ao_size=1024, dist=0.68, openings=openings)

    return {
        "file": "ghibli_enterable_inn.glb",
        "bounds_gd": bounds_gd,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.40, 4.40, -4.00, 4.00, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.30, 1.30, -3.80, -3.44, 0.35, 3.25),
            "side_pos_x": bl_box_to_gd(3.84, 4.20, -1.10, 1.10, 0.35, 3.05),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.20, -1.30, -3.80, -3.44, 0.35, 3.55)},
            {"name": "front_right", **bl_box_to_gd(1.30, 4.20, -3.80, -3.44, 0.35, 3.55)},
            {"name": "side_pos_x_front", **bl_box_to_gd(3.84, 4.20, -3.80, -1.10, 0.35, 3.55)},
            {"name": "side_pos_x_back", **bl_box_to_gd(3.84, 4.20, 1.10, 3.80, 0.35, 3.55)},
            {"name": "back_neg_z", **bl_box_to_gd(-4.20, 4.20, 3.44, 3.80, 0.35, 3.55)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.20, -3.84, -3.80, 3.80, 0.35, 3.55)},
            {"name": "upper_story_solid", **bl_box_to_gd(-4.00, 4.00, -2.15, 3.70, 3.85, 6.20)},
        ],
        "stair_ramps": [
            {
                "name": "ext_left_stair",
                "start": bl_pt_to_gd(-4.90, 3.60, 0.35),
                "end": bl_pt_to_gd(-4.90, -1.60, 3.85),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(3.50, 5.20)), 1),
            }
        ],
        "deck_y": 3.85,
        "deck_boxes": [
            {"name": "ceiling_and_front_balcony", **bl_box_to_gd(-5.65, 4.35, -5.15, -2.15, 3.55, 3.85)},
            {"name": "stair_top_landing", **bl_box_to_gd(-5.65, -4.20, -2.15, -1.60, 3.55, 3.85)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.32, 4.35, -2.15, 3.90, 3.55, 3.85)},
        ],
        "interior_chest_spot_gd": bl_pt_to_gd(0.45, 0.25, 0.35),
    }


# ===========================================================================
# 2. ghibli_enterable_chalet.glb
#    Enterable Frostpeak Alpine Chalet w/ Snow-View Loft Deck
# ===========================================================================
def build_enterable_chalet():
    clear_scene()
    stone = gmat("Chalet_AlpineStone", (0.56, 0.60, 0.68), roughness=0.80)
    plaster = gmat("Chalet_WarmCream", (0.96, 0.93, 0.87), roughness=0.66)
    timber = gmat("Chalet_PineTimber", (0.44, 0.27, 0.15), roughness=0.65)
    pine_floor = gmat("Chalet_WarmPlanks", (0.62, 0.42, 0.24), roughness=0.60)
    slate = gmat("Chalet_SlateRoof", (0.20, 0.31, 0.47), roughness=0.52)
    snow = gmat("Chalet_FreshSnow", (0.95, 0.98, 1.0), roughness=0.42)
    rug = gmat("Chalet_AlpineRug", (0.22, 0.46, 0.68), roughness=0.74)
    rug_red = gmat("Chalet_RugStripe", (0.82, 0.26, 0.26), roughness=0.72)
    brass = gmat("Chalet_Brass", (0.94, 0.78, 0.32), roughness=0.26, metallic=0.72)
    win_glow = gmat("Chalet_WindowGlow", (1.0, 0.86, 0.44), roughness=0.16, emission_srgb=(1.0, 0.80, 0.30), emission_strength=2.3)
    fire_glow = gmat("Chalet_HearthFireGlow", (1.0, 0.56, 0.16), roughness=0.14, emission_srgb=(1.0, 0.50, 0.12), emission_strength=3.4)

    parts = []

    # 1. Deep alpine stone plinth (-0.55..0.35) + warm pine interior floor at z=0.35
    parts.append(add_box("Chalet_BasePlinth", stone, -4.25, 4.25, -3.85, 3.85, -0.55, 0.31, bevel_w=0.03))
    parts.append(add_box("Chalet_PineFloor", pine_floor, -3.96, 3.96, -3.56, 3.56, 0.30, 0.35, bevel_w=0.008))
    # Front (-Y) and Rear (+Y) stone entry steps
    parts.append(add_box("Chalet_FrontStep", stone, -1.60, 1.60, -4.50, -3.85, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Chalet_RearStep", stone, -1.60, 1.60, 3.85, 4.50, -0.55, 0.18, bevel_w=0.02))
    # Ground landing for +X exterior stone/timber staircase
    parts.append(add_box("Chalet_StairBotPad", stone, 4.00, 5.45, 2.40, 3.45, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("Chalet_StairBotStep", stone, 4.00, 5.45, 3.45, 4.10, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Walls (8.00m W x 7.20m D, thickness=0.36m, z=0.35..3.42)
    # Front -Y wall: open timber archway x in [-1.25, +1.25] (2.50m W), z in [0.35, 3.15] (2.80m H)
    parts.append(add_box("Chalet_WallFrontL", plaster, -4.00, -1.25, -3.60, -3.24, 0.35, 3.42))
    parts.append(add_box("Chalet_WallFrontR", plaster, 1.25, 4.00, -3.60, -3.24, 0.35, 3.42))
    parts.append(add_box("Chalet_WallFrontLintel", plaster, -1.25, 1.25, -3.60, -3.24, 3.15, 3.42))
    parts.append(add_box("Chalet_FrontArchJambL", timber, -1.43, -1.25, -3.66, -3.18, 0.35, 3.28))
    parts.append(add_box("Chalet_FrontArchJambR", timber, 1.25, 1.43, -3.66, -3.18, 0.35, 3.28))
    parts.append(add_box("Chalet_FrontArchHeader", timber, -1.52, 1.52, -3.68, -3.16, 3.15, 3.36))

    # Rear +Y wall: matching open timber archway x in [-1.25, +1.25] (2.50m W), z in [0.35, 3.15] (2.80m H)
    parts.append(add_box("Chalet_WallRearL", plaster, -4.00, -1.25, 3.24, 3.60, 0.35, 3.42))
    parts.append(add_box("Chalet_WallRearR", plaster, 1.25, 4.00, 3.24, 3.60, 0.35, 3.42))
    parts.append(add_box("Chalet_WallRearLintel", plaster, -1.25, 1.25, 3.24, 3.60, 3.15, 3.42))
    parts.append(add_box("Chalet_RearArchJambL", timber, -1.43, -1.25, 3.18, 3.66, 0.35, 3.28))
    parts.append(add_box("Chalet_RearArchJambR", timber, 1.25, 1.43, 3.18, 3.66, 0.35, 3.28))
    parts.append(add_box("Chalet_RearArchHeader", timber, -1.52, 1.52, 3.16, 3.68, 3.15, 3.36))

    # Solid Left -X & Right +X walls
    parts.append(add_box("Chalet_WallLeft", plaster, -4.00, -3.64, -3.60, 3.60, 0.35, 3.42))
    parts.append(add_box("Chalet_WallRight", plaster, 3.64, 4.00, -3.60, 3.60, 0.35, 3.42))

    # Heavy chalet log corner quoins & warm frosted windows
    for cx, cy in [(-3.94, -3.54), (3.94, -3.54), (-3.94, 3.54), (3.94, 3.54)]:
        parts.append(add_box(f"Chalet_CornerLog_{cx}_{cy}", timber, cx - 0.15, cx + 0.15, cy - 0.15, cy + 0.15, 0.35, 3.46))
    for wx in (-2.62, 2.62):
        parts.extend(add_window_frame(f"Chalet_WinF_{wx}", timber, win_glow, wx, -3.62, 2.02, 1.15, 1.05, axis="Y", sill_mat=snow))
        parts.extend(add_window_frame(f"Chalet_WinB_{wx}", timber, win_glow, wx, 3.62, 2.02, 1.15, 1.05, axis="Y", sill_mat=snow))
    parts.extend(add_window_frame("Chalet_WinSideL1", timber, win_glow, -4.02, -2.10, 2.02, 1.05, 1.05, axis="X", sill_mat=snow))
    parts.extend(add_window_frame("Chalet_WinSideL2", timber, win_glow, -4.02, 2.10, 2.02, 1.05, 1.05, axis="X", sill_mat=snow))
    # Stacked alpine firewood tucked cleanly along -X exterior wall
    for ly in (-2.45, -1.95):
        for lz in (0.48, 0.72):
            parts.append(add_prim("cyl", f"Chalet_ExtLog_{ly}_{lz}", timber, loc=(-4.16, ly, lz), rot_deg=(90, 0, 0), radius=0.12, depth=0.82, vertices=10))

    # 3. Cozy Interior Alpine Stone Hearth + Glowing Firelight (along -X wall, keeping center -Y..+Y corridor wide open!)
    parts.append(add_box("Chalet_RugOuter", rug, -1.55, 1.55, -1.85, 1.85, 0.35, 0.368, bevel_w=0.005))
    parts.append(add_box("Chalet_RugInner", rug_red, -1.25, 1.25, -1.55, 1.55, 0.355, 0.376, bevel_w=0.005))
    parts.append(add_box("Chalet_HearthBase", stone, -3.64, -2.56, -1.25, 1.25, 0.35, 0.56))
    parts.append(add_box("Chalet_HearthPierF", stone, -3.64, -2.74, -1.15, -0.60, 0.56, 1.92))
    parts.append(add_box("Chalet_HearthPierB", stone, -3.64, -2.74, 0.60, 1.15, 0.56, 1.92))
    parts.append(add_box("Chalet_HearthBack", stone, -3.64, -3.36, -0.62, 0.62, 0.56, 1.92))
    parts.append(add_box("Chalet_HearthMantel", timber, -3.64, -2.56, -1.30, 1.30, 1.90, 2.10))
    parts.append(add_box("Chalet_HearthHood", stone, -3.64, -2.86, -0.95, 0.95, 2.10, 3.44))
    parts.append(add_prim("cyl", "Chalet_FireLog1", timber, loc=(-3.04, -0.10, 0.68), rot_deg=(82, 0, 16), radius=0.09, depth=0.72, vertices=10))
    parts.append(add_prim("cyl", "Chalet_FireLog2", timber, loc=(-3.06, 0.14, 0.72), rot_deg=(96, 0, -22), radius=0.09, depth=0.72, vertices=10))
    parts.append(add_soft_puff("Chalet_FireCore", fire_glow, (-3.02, 0.0, 1.00), scale=(0.24, 0.36, 0.44), seed=91))
    parts.append(add_soft_puff("Chalet_FireSpark", fire_glow, (-3.00, 0.20, 0.88), scale=(0.16, 0.22, 0.30), seed=92))
    # Cozy timber bench along +X inner wall
    parts.append(add_box("Chalet_InnerBench", pine_floor, 3.00, 3.60, -1.35, 1.35, 0.76, 0.86))
    for by in (-1.15, 0.0, 1.15):
        parts.append(add_box(f"Chalet_BenchLeg_{by}", timber, 3.06, 3.54, by - 0.08, by + 0.08, 0.35, 0.76))
    for rx in (-2.20, 0.0, 2.20):
        parts.append(add_box(f"Chalet_Rafter_{rx}", timber, rx - 0.11, rx + 0.11, -3.24, 3.24, 3.24, 3.44))
    parts.extend(add_hanging_lantern("Chalet_CenterLantern", brass, win_glow, 0.0, 0.0, 3.26, chain_len=0.22, radius=0.20))

    # 4. Exterior Stone & Timber Staircase (+X side, x in [4.00..5.40], climbs y=+2.40 -> y=-2.60, z=0.35 -> 3.70)
    parts.extend(add_stair_flight(
        "Chalet_ExtStair",
        stone,
        timber,
        p_start=(4.70, 2.40, 0.35),
        p_end=(4.70, -2.60, 3.70),
        width=1.40,
        n_steps=14,
        rail_side=1.0,
        under_base_z=-0.55,
        rail_h=0.92,
    ))

    # 5. Snow-View Loft Balcony Deck (z_top = 3.70) & Railings
    parts.append(add_box("Chalet_DeckMain", pine_floor, -4.16, 4.16, -3.75, 3.75, 3.42, 3.70, bevel_w=0.02))
    parts.append(add_box("Chalet_DeckFrontLoft", pine_floor, -4.25, 5.45, -5.00, -3.75, 3.42, 3.70, bevel_w=0.02))
    parts.append(add_box("Chalet_DeckSideLanding", pine_floor, 4.00, 5.45, -3.75, -2.60, 3.42, 3.70, bevel_w=0.02))
    # Porch timber support columns (completely clear of [-1.25..+1.25] front archway!)
    for px in (-4.02, -1.80, 1.80, 4.02, 5.25):
        parts.append(add_box(f"Chalet_PorchPost_{px}", timber, px - 0.14, px + 0.14, -4.90, -4.64, -0.55, 3.46))
        parts.append(add_box(f"Chalet_PorchPlinth_{px}", stone, px - 0.22, px + 0.22, -4.98, -4.56, -0.55, 0.40))
    parts.append(add_box("Chalet_SideLandingPost", timber, 5.18, 5.42, -2.74, -2.48, -0.55, 3.46))
    # Snow-topped alpine timber balcony railings (leaving stair arrival x=[4.00..5.45], y=-2.60 open!)
    parts.extend(add_railing_span("Chalet_RailFront", timber, (-4.14, -4.88), (5.34, -4.88), 3.70, height=0.92, snow_mat=snow))
    parts.extend(add_railing_span("Chalet_RailLeft", timber, (-4.14, -4.88), (-4.14, -2.05), 3.70, height=0.92, snow_mat=snow))
    parts.extend(add_railing_span("Chalet_RailRightCorner", timber, (5.34, -4.88), (5.34, -2.60), 3.70, height=0.92, snow_mat=snow))

    # 6. Upper Timber Chalet Loft Story & Steep Snow-Blanketed Ghibli Roof
    parts.append(add_box("Chalet_UpperBody", timber, -3.80, 3.80, -2.05, 3.45, 3.70, 5.55))
    parts.append(add_box("Chalet_UpperStuccoF", plaster, -3.55, 3.55, -2.08, -2.00, 3.85, 5.40))
    parts.append(add_box("Chalet_UpperStuccoB", plaster, -3.55, 3.55, 3.40, 3.48, 3.85, 5.40))
    parts.extend(add_window_frame("Chalet_LoftWinF", timber, win_glow, 0.0, -2.10, 4.68, 1.55, 1.15, axis="Y", sill_mat=snow))
    parts.extend(add_window_frame("Chalet_LoftWinFL", timber, win_glow, -2.35, -2.10, 4.68, 1.00, 0.98, axis="Y", sill_mat=snow))
    parts.extend(add_window_frame("Chalet_LoftWinFR", timber, win_glow, 2.35, -2.10, 4.68, 1.00, 0.98, axis="Y", sill_mat=snow))
    parts.extend(add_window_frame("Chalet_LoftWinB", timber, win_glow, 0.0, 3.50, 4.68, 1.55, 1.15, axis="Y", sill_mat=snow))

    parts.extend(add_flared_gable_roof(
        "Chalet_Roof",
        mat=slate,
        trim_mat=timber,
        gable_mat=plaster,
        cx=0.0,
        cy=0.70,
        z_eave=5.45,
        width_x=7.60,
        depth_y=5.50,
        peak_h=3.05,
        overhang_x=0.90,
        overhang_y=0.78,
        eave_flare=0.28,
        thickness=0.22,
        ridge_along="Y",
        snow_mat=snow,
    ))
    # Rear snow-capped porch hood protecting rear archway (+Y)
    parts.append(add_prim("cube", "Chalet_RearHood", snow, loc=(0.0, 4.02, 3.52), rot_deg=(18, 0, 0), scale=(3.20, 1.05, 0.24), bevel_w=0.04))
    # Alpine stone chimney rising cleanly from -X hearth + fluffy snow cap!
    parts.append(add_box("Chalet_Chimney", stone, -3.55, -2.65, -0.50, 0.50, 5.40, 8.85, bevel_w=0.03))
    parts.append(add_soft_puff("Chalet_ChimneySnow", snow, (-3.10, 0.0, 8.95), scale=(0.62, 0.62, 0.28), seed=55))
    # Fluffy snowdrifts resting on plinth corners
    for sx, sy in [(-4.10, -3.70), (4.10, -3.70), (-4.10, 3.70)]:
        parts.append(add_soft_puff(f"Chalet_CornerSnow_{sx}_{sy}", snow, (sx, sy, 0.42), scale=(0.55, 0.48, 0.24), seed=int(abs(sx * 9 + sy * 5))))

    joined = join_parts(parts, "GhibliEnterableChalet")
    openings = [
        ("FrontArch_-Y", -1.25, 1.25, -3.70, -3.15, 0.35, 3.15),
        ("RearArch_+Y", -1.25, 1.25, 3.15, 3.70, 0.35, 3.15),
    ]
    _, bounds_gd = export_wave3_glb([joined], "ghibli_enterable_chalet.glb", "GhibliEnterableChalet_AO", ao_size=1024, dist=0.68, openings=openings)

    return {
        "file": "ghibli_enterable_chalet.glb",
        "bounds_gd": bounds_gd,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.25, 4.25, -3.85, 3.85, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.25, 1.25, -3.60, -3.24, 0.35, 3.15),
            "rear_neg_z": bl_box_to_gd(-1.25, 1.25, 3.24, 3.60, 0.35, 3.15),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.00, -1.25, -3.60, -3.24, 0.35, 3.42)},
            {"name": "front_right", **bl_box_to_gd(1.25, 4.00, -3.60, -3.24, 0.35, 3.42)},
            {"name": "rear_left", **bl_box_to_gd(-4.00, -1.25, 3.24, 3.60, 0.35, 3.42)},
            {"name": "rear_right", **bl_box_to_gd(1.25, 4.00, 3.24, 3.60, 0.35, 3.42)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.00, -3.64, -3.60, 3.60, 0.35, 3.42)},
            {"name": "right_pos_x", **bl_box_to_gd(3.64, 4.00, -3.60, 3.60, 0.35, 3.42)},
            {"name": "upper_loft_solid", **bl_box_to_gd(-3.80, 3.80, -2.05, 3.45, 3.70, 5.55)},
        ],
        "stair_ramps": [
            {
                "name": "ext_right_stair",
                "start": bl_pt_to_gd(4.70, 2.40, 0.35),
                "end": bl_pt_to_gd(4.70, -2.60, 3.70),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(3.35, 5.00)), 1),
            }
        ],
        "deck_y": 3.70,
        "deck_boxes": [
            {"name": "front_snow_loft_deck", **bl_box_to_gd(-4.25, 5.45, -5.00, -2.05, 3.42, 3.70)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.00, 5.45, -2.60, -2.05, 3.42, 3.70)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.16, 4.16, -2.05, 3.75, 3.42, 3.70)},
        ],
        "interior_chest_spot_gd": bl_pt_to_gd(0.40, 0.0, 0.35),
    }


# ===========================================================================
# 3. ghibli_enterable_adobe_bazaar.glb
#    Enterable Golden Dunes Oasis Bazaar Hall w/ Rooftop Lookout & Cupola
# ===========================================================================
def build_enterable_adobe_bazaar():
    clear_scene()
    sandstone = gmat("Bazaar_Sandstone", (0.86, 0.70, 0.46), roughness=0.76)
    stucco = gmat("Bazaar_WarmStucco", (0.96, 0.86, 0.67), roughness=0.68)
    terra = gmat("Bazaar_Terracotta", (0.80, 0.38, 0.22), roughness=0.62)
    teal = gmat("Bazaar_OasisTeal", (0.12, 0.65, 0.69), roughness=0.44)
    cream_cloth = gmat("Bazaar_AwningCream", (0.98, 0.94, 0.84), roughness=0.64)
    cedar = gmat("Bazaar_CedarBeam", (0.42, 0.25, 0.14), roughness=0.66)
    carpet_red = gmat("Bazaar_CarpetCrimson", (0.78, 0.20, 0.22), roughness=0.74)
    gold = gmat("Bazaar_BrassGold", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.74)
    glow = gmat("Bazaar_LanternGlow", (1.0, 0.84, 0.40), roughness=0.14, emission_srgb=(1.0, 0.78, 0.30), emission_strength=2.4)

    parts = []

    # 1. Deeply grounded sandstone plinth (-0.55..0.35) + entry steps on all 3 open archway sides (-Y, -X, +X)
    parts.append(add_box("Bazaar_BasePlinth", sandstone, -4.70, 4.70, -4.30, 4.30, -0.55, 0.35, bevel_w=0.03))
    parts.append(add_box("Bazaar_StepFront", sandstone, -1.85, 1.85, -4.95, -4.30, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Bazaar_StepLeft", sandstone, -5.35, -4.70, -1.65, 1.65, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Bazaar_StepRight", sandstone, 4.70, 5.35, -1.65, 1.65, -0.55, 0.18, bevel_w=0.02))
    # Rear stair bottom landing pad (+Y side)
    parts.append(add_box("Bazaar_StairBotPad", sandstone, -3.90, -2.70, 4.00, 5.45, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("Bazaar_StairBotStep", sandstone, -4.55, -3.90, 4.00, 5.45, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow 3-Archway Desert Adobe Bazaar Walls (8.80m W x 8.00m D, thickness=0.40m, z=0.35..3.65)
    # Front -Y wall: wide open desert archway x in [-1.50, +1.50] (3.00m W), z in [0.35, 3.30] (2.95m H)
    parts.append(add_box("Bazaar_WallFrontL", stucco, -4.40, -1.50, -4.00, -3.60, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallFrontR", stucco, 1.50, 4.40, -4.00, -3.60, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallFrontLintel", stucco, -1.50, 1.50, -4.00, -3.60, 3.30, 3.65, bevel_w=0.02))
    parts.append(add_box("Bazaar_FrontTrimL", terra, -1.70, -1.50, -4.06, -3.54, 0.35, 3.45))
    parts.append(add_box("Bazaar_FrontTrimR", terra, 1.50, 1.70, -4.06, -3.54, 0.35, 3.45))
    parts.append(add_box("Bazaar_FrontTrimTop", teal, -1.78, 1.78, -4.08, -3.52, 3.30, 3.52))

    # Left -X wall: wide open desert archway y in [-1.30, +1.30] (2.60m W), z in [0.35, 3.20] (2.85m H)
    parts.append(add_box("Bazaar_WallLeftF", stucco, -4.40, -4.00, -4.00, -1.30, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallLeftB", stucco, -4.40, -4.00, 1.30, 4.00, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallLeftLintel", stucco, -4.40, -4.00, -1.30, 1.30, 3.20, 3.65, bevel_w=0.02))
    parts.append(add_box("Bazaar_LeftTrimF", terra, -4.46, -3.94, -1.48, -1.30, 0.35, 3.35))
    parts.append(add_box("Bazaar_LeftTrimB", terra, -4.46, -3.94, 1.30, 1.48, 0.35, 3.35))
    parts.append(add_box("Bazaar_LeftTrimTop", teal, -4.48, -3.92, -1.56, 1.56, 3.20, 3.42))

    # Right +X wall: matching open desert archway y in [-1.30, +1.30] (2.60m W), z in [0.35, 3.20] (2.85m H)
    parts.append(add_box("Bazaar_WallRightF", stucco, 4.00, 4.40, -4.00, -1.30, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallRightB", stucco, 4.00, 4.40, 1.30, 4.00, 0.35, 3.65, bevel_w=0.03))
    parts.append(add_box("Bazaar_WallRightLintel", stucco, 4.00, 4.40, -1.30, 1.30, 3.20, 3.65, bevel_w=0.02))
    parts.append(add_box("Bazaar_RightTrimF", terra, 3.94, 4.46, -1.48, -1.30, 0.35, 3.35))
    parts.append(add_box("Bazaar_RightTrimB", terra, 3.94, 4.46, 1.30, 1.48, 0.35, 3.35))
    parts.append(add_box("Bazaar_RightTrimTop", teal, 3.92, 4.48, -1.56, 1.56, 3.20, 3.42))

    # Solid Back +Y wall w/ turquoise mosaic band & desert corner pilasters (flush with z=3.95 deck so stair entry is 100% clear)
    parts.append(add_box("Bazaar_WallBack", stucco, -4.40, 4.40, 3.60, 4.00, 0.35, 3.65, bevel_w=0.03))
    for cx, cy in [(-4.35, -3.95), (4.35, -3.95), (-4.35, 3.95), (4.35, 3.95)]:
        parts.append(add_box(f"Bazaar_CornerPil_{cx}_{cy}", sandstone, cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, 0.35, 3.94, bevel_w=0.03))

    # 3. Colorful Turquoise-and-Cream Striped Bazaar Awning (front -Y, clear overhead >= 3.25m!)
    parts.append(add_prim("cyl", "Bazaar_AwningPostL", cedar, loc=(-3.25, -5.42, 1.82), radius=0.11, depth=3.10, vertices=12))
    parts.append(add_prim("cyl", "Bazaar_AwningPostR", cedar, loc=(3.25, -5.42, 1.82), radius=0.11, depth=3.10, vertices=12))
    parts.append(add_box("Bazaar_AwningBeam", cedar, -3.45, 3.45, -5.52, -5.32, 3.24, 3.38))
    n_stripes = 9
    aw_w = 6.90 / n_stripes
    for si in range(n_stripes):
        sx = -3.45 + (si + 0.5) * aw_w
        smat = teal if (si % 2 == 0) else cream_cloth
        parts.append(add_prim("cube", f"Bazaar_AwningStripe_{si}", smat, loc=(sx, -4.72, 3.55), rot_deg=(-17, 0, 0), scale=(aw_w - 0.02, 1.68, 0.09), bevel_w=0.015))
    # Painted spice urns flanking front steps (outside doorway!)
    for ux, umat in [(-2.45, terra), (2.45, teal), (-3.15, sandstone), (3.15, terra)]:
        parts.append(add_prim("sphere", f"Bazaar_ExtUrn_{ux}", umat, loc=(ux, -4.42, 0.78), scale=(0.32, 0.32, 0.42), segments=14, ring_count=8))
        parts.append(add_prim("torus", f"Bazaar_ExtUrnRim_{ux}", gold, loc=(ux, -4.42, 1.18), major_radius=0.19, minor_radius=0.04, major_segments=14, minor_segments=6))

    # 4. Interior Carpet Rug, Back-Wall Spice Stall & Hanging Oasis Lanterns
    parts.append(add_box("Bazaar_RugBorder", gold, -2.45, 2.45, -2.05, 2.05, 0.35, 0.366, bevel_w=0.005))
    parts.append(add_box("Bazaar_RugBody", carpet_red, -2.25, 2.25, -1.85, 1.85, 0.355, 0.375, bevel_w=0.005))
    parts.append(add_box("Bazaar_RugCenter", teal, -1.15, 1.15, -0.95, 0.95, 0.36, 0.382, bevel_w=0.005))
    # Back-wall spice counter & mosaic mural niche (y in [2.95..3.60], keeping center wide open!)
    parts.append(add_box("Bazaar_BackCounter", sandstone, -2.60, 2.60, 2.95, 3.60, 0.35, 1.18))
    parts.append(add_box("Bazaar_BackMosaic", teal, -2.20, 2.20, 3.54, 3.62, 1.45, 2.95))
    for bx, umat in [(-1.85, terra), (-0.95, teal), (0.95, gold), (1.85, terra)]:
        parts.append(add_prim("sphere", f"Bazaar_SpiceJar_{bx}", umat, loc=(bx, 3.24, 1.44), scale=(0.24, 0.24, 0.28), segments=12, ring_count=8))
    parts.extend(add_hanging_lantern("Bazaar_LanternL", gold, glow, -1.85, 0.0, 3.65, chain_len=0.28, radius=0.22))
    parts.extend(add_hanging_lantern("Bazaar_LanternR", gold, glow, 1.85, 0.0, 3.65, chain_len=0.28, radius=0.22))
    parts.extend(add_hanging_lantern("Bazaar_LanternC", gold, glow, 0.0, 0.0, 3.65, chain_len=0.22, radius=0.26))

    # 5. Outer Sandstone Staircase along solid +Y rear wall (y in [4.00..5.45], climbs x=-2.70 -> +2.70, z=0.35 -> 3.95)
    parts.extend(add_stair_flight(
        "Bazaar_ExtStair",
        sandstone,
        terra,
        p_start=(-2.70, 4.725, 0.35),
        p_end=(2.70, 4.725, 3.95),
        width=1.45,
        n_steps=15,
        rail_side=1.0,
        under_base_z=-0.55,
        rail_h=0.88,
    ))
    # Top stair landing at x in [+2.70..+4.50], y in [4.00..5.45], z=3.95 (grounded solid sandstone pier!)
    parts.append(add_box("Bazaar_StairTopLanding", sandstone, 2.70, 4.50, 4.00, 5.45, -0.55, 3.95, bevel_w=0.03))
    parts.append(add_box("Bazaar_StairTopWallB", stucco, 2.70, 4.50, 5.20, 5.45, 3.95, 4.78, bevel_w=0.02))
    parts.append(add_box("Bazaar_StairTopWallR", stucco, 4.22, 4.50, 4.00, 5.45, 3.95, 4.78, bevel_w=0.02))

    # 6. Flat Parapet Rooftop Lookout Deck (z=3.95) + Exposed Cedar Vigas + Turquoise Wind-Catcher Cupola!
    parts.append(add_box("Bazaar_RoofDeck", sandstone, -4.52, 4.52, -4.12, 4.12, 3.65, 3.95, bevel_w=0.02))
    # Exposed desert adobe cedar roof vigas projecting under roof cornice
    for vx in (-3.20, -2.10, -1.00, 0.0, 1.00, 2.10, 3.20):
        parts.append(add_prim("cyl", f"Bazaar_VigaF_{vx}", cedar, loc=(vx, -4.22, 3.74), rot_deg=(90, 0, 0), radius=0.09, depth=0.65, vertices=8))
    for vy in (-2.60, -1.30, 0.0, 1.30, 2.60):
        parts.append(add_prim("cyl", f"Bazaar_VigaL_{vy}", cedar, loc=(-4.62, vy, 3.74), rot_deg=(0, 90, 0), radius=0.09, depth=0.65, vertices=8))
        parts.append(add_prim("cyl", f"Bazaar_VigaR_{vy}", cedar, loc=(4.62, vy, 3.74), rot_deg=(0, 90, 0), radius=0.09, depth=0.65, vertices=8))

    # Parapet battlements around rooftop (leaving stair opening at +Y, x in [+2.75..+4.22] 100% open!)
    parts.append(add_box("Bazaar_ParapetF", stucco, -4.50, 4.50, -4.10, -3.82, 3.95, 4.76, bevel_w=0.02))
    parts.append(add_box("Bazaar_ParapetL", stucco, -4.50, -4.22, -4.10, 4.10, 3.95, 4.76, bevel_w=0.02))
    parts.append(add_box("Bazaar_ParapetR", stucco, 4.22, 4.50, -4.10, 4.10, 3.95, 4.76, bevel_w=0.02))
    parts.append(add_box("Bazaar_ParapetB", stucco, -4.50, 2.75, 3.82, 4.10, 3.95, 4.76, bevel_w=0.02))
    # Terracotta crenel caps along rooftop parapet
    for cx in (-4.10, -2.75, -1.40, 0.0, 1.40, 2.75, 4.10):
        parts.append(add_box(f"Bazaar_MerlonF_{cx}", terra, cx - 0.36, cx + 0.36, -4.12, -3.80, 4.76, 5.04, bevel_w=0.02))
    for cy in (-2.60, -1.20, 0.20, 1.60, 3.00):
        parts.append(add_box(f"Bazaar_MerlonL_{cy}", terra, -4.52, -4.20, cy - 0.34, cy + 0.34, 4.76, 5.04, bevel_w=0.02))
        parts.append(add_box(f"Bazaar_MerlonR_{cy}", terra, 4.20, 4.52, cy - 0.34, cy + 0.34, 4.76, 5.04, bevel_w=0.02))

    # Open Walk-Through Turquoise Wind-Catcher Cupola crowning the rooftop!
    for px, py in [(-1.38, -1.38), (1.38, -1.38), (-1.38, 1.38), (1.38, 1.38)]:
        parts.append(add_prim("cyl", f"Bazaar_CupolaCol_{px}_{py}", sandstone, loc=(px, py, 5.20), radius=0.22, depth=2.50, vertices=12))
        parts.append(add_prim("cyl", f"Bazaar_CupolaCap_{px}_{py}", gold, loc=(px, py, 6.42), radius=0.29, depth=0.16, vertices=12))
    parts.append(add_prim("cyl", "Bazaar_CupolaDrum", stucco, loc=(0.0, 0.0, 6.72), radius=1.92, depth=0.58, vertices=16))
    parts.append(add_prim("torus", "Bazaar_CupolaTrim", gold, loc=(0.0, 0.0, 7.00), major_radius=1.94, minor_radius=0.11, major_segments=24, minor_segments=8))
    parts.append(add_prim("sphere", "Bazaar_CupolaDome", teal, loc=(0.0, 0.0, 7.12), scale=(1.86, 1.86, 1.35), segments=22, ring_count=12))
    parts.append(add_prim("cone", "Bazaar_CupolaSpire", gold, loc=(0.0, 0.0, 8.75), radius1=0.18, radius2=0.02, depth=0.78, vertices=12))
    parts.append(add_prim("torus", "Bazaar_CupolaCrescent", gold, loc=(0.0, 0.0, 9.26), rot_deg=(90, 0, 0), major_radius=0.26, minor_radius=0.048, major_segments=18, minor_segments=8))

    joined = join_parts(parts, "GhibliEnterableAdobeBazaar")
    openings = [
        ("FrontArch_-Y", -1.50, 1.50, -4.10, -3.50, 0.35, 3.30),
        ("LeftArch_-X", -4.50, -3.90, -1.30, 1.30, 0.35, 3.20),
        ("RightArch_+X", 3.90, 4.50, -1.30, 1.30, 0.35, 3.20),
        ("RoofStairGap_+Y", 2.78, 4.18, 3.78, 4.15, 3.95, 5.80),
    ]
    _, bounds_gd = export_wave3_glb([joined], "ghibli_enterable_adobe_bazaar.glb", "GhibliEnterableAdobeBazaar_AO", ao_size=1024, dist=0.68, openings=openings)

    return {
        "file": "ghibli_enterable_adobe_bazaar.glb",
        "bounds_gd": bounds_gd,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.70, 4.70, -4.30, 4.30, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.50, 1.50, -4.00, -3.60, 0.35, 3.30),
            "left_neg_x": bl_box_to_gd(-4.40, -4.00, -1.30, 1.30, 0.35, 3.20),
            "right_pos_x": bl_box_to_gd(4.00, 4.40, -1.30, 1.30, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.40, -1.50, -4.00, -3.60, 0.35, 3.65)},
            {"name": "front_right", **bl_box_to_gd(1.50, 4.40, -4.00, -3.60, 0.35, 3.65)},
            {"name": "left_front", **bl_box_to_gd(-4.40, -4.00, -4.00, -1.30, 0.35, 3.65)},
            {"name": "left_back", **bl_box_to_gd(-4.40, -4.00, 1.30, 4.00, 0.35, 3.65)},
            {"name": "right_front", **bl_box_to_gd(4.00, 4.40, -4.00, -1.30, 0.35, 3.65)},
            {"name": "right_back", **bl_box_to_gd(4.00, 4.40, 1.30, 4.00, 0.35, 3.65)},
            {"name": "back_solid_neg_z", **bl_box_to_gd(-4.40, 4.40, 3.60, 4.00, 0.35, 3.65)},
        ],
        "stair_ramps": [
            {
                "name": "rear_sandstone_stair",
                "start": bl_pt_to_gd(-2.70, 4.725, 0.35),
                "end": bl_pt_to_gd(2.70, 4.725, 3.95),
                "width": 1.45,
                "slope_deg": round(math.degrees(math.atan2(3.60, 5.40)), 1),
            }
        ],
        "deck_y": 3.95,
        "deck_boxes": [
            {"name": "rooftop_lookout_deck", **bl_box_to_gd(-4.52, 4.52, -4.12, 4.12, 3.65, 3.95)},
            {"name": "stair_top_landing", **bl_box_to_gd(2.70, 4.50, 4.00, 5.45, 3.65, 3.95)},
        ],
        "interior_chest_spot_gd": bl_pt_to_gd(0.0, 0.0, 0.35),
    }


# ===========================================================================
# 4. ghibli_vertical_watchtower_ruin.glb
#    Enterable Vertical Laputa / Ancient Spirit Watchtower Ruin (+7.60m Deck)
# ===========================================================================
def add_oct_prism(name, mat, apothem, z0, z1):
    """Exact regular octagon with flat cardinal faces at x=+-apothem, y=+-apothem."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    # Vertices at 22.5 + k*45 degrees -> flat edges lie exactly at x=+-a, y=+-a!
    r = apothem / math.cos(math.pi / 8.0)
    bot, top = [], []
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        x = math.cos(ang) * r
        y = math.sin(ang) * r
        bot.append(bm.verts.new((x, y, z0)))
        top.append(bm.verts.new((x, y, z1)))
    for k in range(8):
        kn = (k + 1) % 8
        bm.faces.new((bot[k], bot[kn], top[kn], top[k]))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    apply_modifiers(obj)
    obj.data.materials.append(mat)
    set_smooth(obj, True)
    return obj


def build_vertical_watchtower_ruin():
    clear_scene()
    stone = gmat("Tower_LaputaStone", (0.56, 0.59, 0.56), roughness=0.82)
    stone_lt = gmat("Tower_CarvedStone", (0.68, 0.70, 0.65), roughness=0.76)
    stone_dk = gmat("Tower_WeatheredStone", (0.44, 0.47, 0.45), roughness=0.86)
    moss = gmat("Tower_EmeraldMoss", (0.20, 0.56, 0.28), roughness=0.78)
    moss_lt = gmat("Tower_SunMoss", (0.34, 0.68, 0.34), roughness=0.74)
    gold = gmat("Tower_LaputaGold", (0.96, 0.78, 0.28), roughness=0.22, metallic=0.75)
    crystal = gmat("Tower_UpdraftCrystalGlow", (0.28, 0.94, 0.96), roughness=0.08, metallic=0.24, emission_srgb=(0.24, 0.92, 0.96), emission_strength=3.4)
    rune_glow = gmat("Tower_LaputaRuneGlow", (0.34, 0.90, 0.94), roughness=0.14, emission_srgb=(0.28, 0.88, 0.94), emission_strength=2.2)

    body_parts = []

    # 1. Deeply grounded octagonal mossy-stone base (-0.65..0.35), ~6.4m diameter (apothem 3.15 -> flat 6.30m)
    body_parts.append(add_oct_prism("Tower_BasePlinth", stone_dk, apothem=3.35, z0=-0.65, z1=0.35))
    # Entry stone steps for open lower archways (-Y front and -X left) + Flight 1 start pad
    body_parts.append(add_box("Tower_FrontStep", stone, -1.50, 1.50, -3.90, -3.10, -0.65, 0.18, bevel_w=0.02))
    body_parts.append(add_box("Tower_LeftStep", stone, -3.90, -3.10, -1.50, 1.50, -0.65, 0.18, bevel_w=0.02))
    body_parts.append(add_box("Tower_StairStartPad", stone, 3.00, 4.40, -3.80, -3.00, -0.65, 0.35, bevel_w=0.02))
    body_parts.append(add_box("Tower_StairStartStep", stone, 3.00, 4.40, -4.40, -3.80, -0.65, 0.18, bevel_w=0.02))

    # 2. Hollow Lower Ground Chamber (z=0.35..3.50, outer apothem 3.00m, wall thickness 0.55m -> inner 2.45m)
    # Front -Y wall: open lower archway x in [-1.15, +1.15] (2.30m W), z in [0.35, 3.15] (2.80m H)
    body_parts.append(add_box("Tower_LowFrontL", stone, -2.45, -1.15, -3.00, -2.45, 0.35, 3.50))
    body_parts.append(add_box("Tower_LowFrontR", stone, 1.15, 2.45, -3.00, -2.45, 0.35, 3.50))
    body_parts.append(add_box("Tower_LowFrontLintel", stone_lt, -1.25, 1.25, -3.04, -2.42, 3.15, 3.55))
    body_parts.append(add_box("Tower_LowFrontJambL", stone_lt, -1.36, -1.15, -3.06, -2.42, 0.35, 3.25))
    body_parts.append(add_box("Tower_LowFrontJambR", stone_lt, 1.15, 1.36, -3.06, -2.42, 0.35, 3.25))

    # Left -X wall: open side archway y in [-1.15, +1.15] (2.30m W), z in [0.35, 3.15] (2.80m H)
    body_parts.append(add_box("Tower_LowLeftF", stone, -3.00, -2.45, -2.45, -1.15, 0.35, 3.50))
    body_parts.append(add_box("Tower_LowLeftB", stone, -3.00, -2.45, 1.15, 2.45, 0.35, 3.50))
    body_parts.append(add_box("Tower_LowLeftLintel", stone_lt, -3.04, -2.42, -1.25, 1.25, 3.15, 3.55))
    body_parts.append(add_box("Tower_LowLeftJambF", stone_lt, -3.06, -2.42, -1.36, -1.15, 0.35, 3.25))
    body_parts.append(add_box("Tower_LowLeftJambB", stone_lt, -3.06, -2.42, 1.15, 1.36, 0.35, 3.25))

    # Solid +X and +Y ground chamber walls + 4 octagonal corner piers fusing smoothly to outer apothem 3.00m
    body_parts.append(add_box("Tower_LowRight", stone, 2.45, 3.00, -2.45, 2.45, 0.35, 3.50))
    body_parts.append(add_box("Tower_LowBack", stone, -2.45, 2.45, 2.45, 3.00, 0.35, 3.50))
    # 4 octagonal chamfered corner wedges (thick diagonal piers connecting cardinal faces cleanly)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        cx, cy = sx * 2.12, sy * 2.12
        body_parts.append(add_prim("cube", f"Tower_OctCorner_{sx}_{sy}", stone, loc=(cx, cy, 1.925), rot_deg=(0, 0, 45), scale=(1.55, 0.78, 3.15), bevel_w=0.03))
    # Glowing carved Laputa geometric rune tablet on back interior wall
    body_parts.append(add_box("Tower_InnerRune", rune_glow, -0.75, 0.75, 2.40, 2.48, 1.25, 2.55))
    body_parts.append(add_box("Tower_InnerRuneFrame", stone_lt, -0.92, 0.92, 2.36, 2.46, 1.12, 1.26))
    body_parts.append(add_box("Tower_InnerRuneTop", stone_lt, -0.92, 0.92, 2.36, 2.46, 2.54, 2.68))

    # 3. Upper Solid Octagonal Tower Core (z=3.50..7.60, apothem=3.00m) + Carved Stone Cornice Rings
    body_parts.append(add_oct_prism("Tower_UpperShaft", stone, apothem=3.00, z0=3.50, z1=7.25))
    body_parts.append(add_oct_prism("Tower_MidBand", stone_lt, apothem=3.10, z0=3.45, z1=3.78))
    body_parts.append(add_oct_prism("Tower_TopDeckSlab", stone_lt, apothem=3.26, z0=7.22, z1=7.60))
    # Glowing ancient Laputa runes carved into upper tower cardinal faces
    for rx, ry, rz, ax in [(0.0, -3.02, 4.75, "Y"), (0.0, 3.02, 5.50, "Y"), (3.02, 0.0, 5.20, "X"), (-3.02, 0.0, 6.20, "X")]:
        if ax == "Y":
            body_parts.append(add_box(f"Tower_Glyph_{rx}_{ry}", rune_glow, rx - 0.55, rx + 0.55, ry - 0.04, ry + 0.04, rz - 0.55, rz + 0.55, bevel_w=0.0))
        else:
            body_parts.append(add_box(f"Tower_Glyph_{rx}_{ry}", rune_glow, rx - 0.04, rx + 0.04, ry - 0.55, ry + 0.55, rz - 0.55, rz + 0.55, bevel_w=0.0))

    # 4. Wrap-Around Climbable Stone Staircase (4 straight 16.8-deg flights + 3 corner landings + SE top deck bridge!)
    # Flight 1 (+X): y=-3.00..+3.00, z=0.35..2.1625
    body_parts.extend(add_stair_flight(
        "Tower_Flight1", stone_lt, stone_dk,
        p_start=(3.70, -3.00, 0.35), p_end=(3.70, 3.00, 2.1625),
        width=1.40, n_steps=10, rail_side=1.0, under_base_z=-0.65, rail_h=0.72,
    ))
    # Landing 1 (NE) + grounded stone corner buttress pier
    body_parts.append(add_box("Tower_Landing1", stone_lt, 3.00, 4.40, 3.00, 4.40, -0.65, 2.1625, bevel_w=0.02))
    body_parts.append(add_box("Tower_L1RailE", stone_dk, 4.24, 4.40, 3.00, 4.40, 2.1625, 2.84))
    body_parts.append(add_box("Tower_L1RailN", stone_dk, 3.00, 4.40, 4.24, 4.40, 2.1625, 2.84))

    # Flight 2 (+Y): x=+3.00..-3.00, z=2.1625..3.975
    body_parts.extend(add_stair_flight(
        "Tower_Flight2", stone_lt, stone_dk,
        p_start=(3.00, 3.70, 2.1625), p_end=(-3.00, 3.70, 3.975),
        width=1.40, n_steps=10, rail_side=1.0, under_base_z=None, rail_h=0.72, slab_thick=0.40,
    ))
    # Landing 2 (NW) + grounded stone corner buttress pier
    body_parts.append(add_box("Tower_Landing2", stone_lt, -4.40, -3.00, 3.00, 4.40, -0.65, 3.975, bevel_w=0.02))
    body_parts.append(add_box("Tower_L2RailN", stone_dk, -4.40, -3.00, 4.24, 4.40, 3.975, 4.65))
    body_parts.append(add_box("Tower_L2RailW", stone_dk, -4.40, -4.24, 3.00, 4.40, 3.975, 4.65))

    # Flight 3 (-X): y=+3.00..-3.00, z=3.975..5.7875 (high above -X ground archway!)
    body_parts.extend(add_stair_flight(
        "Tower_Flight3", stone_lt, stone_dk,
        p_start=(-3.70, 3.00, 3.975), p_end=(-3.70, -3.00, 5.7875),
        width=1.40, n_steps=10, rail_side=-1.0, under_base_z=None, rail_h=0.72, slab_thick=0.40,
    ))
    # Landing 3 (SW) + grounded stone corner buttress pier
    body_parts.append(add_box("Tower_Landing3", stone_lt, -4.40, -3.00, -4.40, -3.00, -0.65, 5.7875, bevel_w=0.02))
    body_parts.append(add_box("Tower_L3RailW", stone_dk, -4.40, -4.24, -4.40, -3.00, 5.7875, 6.46))
    body_parts.append(add_box("Tower_L3RailS", stone_dk, -4.40, -3.00, -4.40, -4.24, 5.7875, 6.46))

    # Flight 4 (-Y): x=-3.00..+3.00, z=5.7875..7.60 (high above -Y front ground archway!)
    body_parts.extend(add_stair_flight(
        "Tower_Flight4", stone_lt, stone_dk,
        p_start=(-3.00, -3.70, 5.7875), p_end=(3.00, -3.70, 7.60),
        width=1.40, n_steps=10, rail_side=-1.0, under_base_z=None, rail_h=0.72, slab_thick=0.40,
    ))
    # Landing 4 (SE Top Arrival Bridge) cantilevered cleanly above Flight 1 start (zero ground obstruction!)
    body_parts.append(add_box("Tower_Landing4Top", stone_lt, 1.65, 4.40, -4.40, -1.65, 7.12, 7.60, bevel_w=0.02))
    body_parts.append(add_box("Tower_Landing4Corbel", stone_dk, 2.20, 4.10, -4.10, -2.20, 6.50, 7.12, bevel_w=0.03))
    body_parts.append(add_box("Tower_L4RailS", stone_dk, 3.00, 4.40, -4.40, -4.24, 7.60, 8.30))
    body_parts.append(add_box("Tower_L4RailE", stone_dk, 4.24, 4.40, -4.40, -2.65, 7.60, 8.30))

    # 5. Carved Battlements around +7.60m Octagonal Overlook Deck (leaving SE diagonal open for Landing 4 entry!)
    # Octagon edge center angles: 0 (+X), 45 (NE), 90 (+Y), 135 (NW), 180 (-X), 225 (SW), 270 (-Y), 315 (SE = OPEN!)
    ap_b = 3.06
    for k in range(7):  # skip k=7 (315 deg = SE arrival!)
        ang_deg = k * 45.0
        ang = math.radians(ang_deg)
        mx = math.cos(ang) * ap_b
        my = math.sin(ang) * ap_b
        # Low parapet wall + twin merlon crenellations
        body_parts.append(add_prim("cube", f"Tower_DeckWall_{k}", stone, loc=(mx, my, 7.92), rot_deg=(0, 0, ang_deg), scale=(0.34, 2.38, 0.64), bevel_w=0.02))
        for off in (-0.68, 0.68):
            tx = mx - math.sin(ang) * off
            ty = my + math.cos(ang) * off
            body_parts.append(add_prim("cube", f"Tower_Merlon_{k}_{off}", stone_lt, loc=(tx, ty, 8.42), rot_deg=(0, 0, ang_deg), scale=(0.38, 0.72, 0.42), bevel_w=0.02))

    # 6. Center Wind Updraft Crystal Pedestal on +7.60m Deck
    body_parts.append(add_prim("cyl", "Tower_PedestalBase", stone_lt, loc=(0.0, 0.0, 7.82), radius=1.12, depth=0.44, vertices=12))
    body_parts.append(add_prim("torus", "Tower_PedestalGoldRing", gold, loc=(0.0, 0.0, 8.04), major_radius=0.96, minor_radius=0.075, major_segments=24, minor_segments=8))
    body_parts.append(add_prim("cyl", "Tower_PedestalManaGlow", rune_glow, loc=(0.0, 0.0, 8.05), radius=0.82, depth=0.08, vertices=20))

    # 7. Lush Miyazaki Moss Tufts & Ruin Vines hugging tower ledges & battlements
    moss_spots = [
        (-2.85, -2.55, 7.66, (0.68, 0.54, 0.24)),
        (2.75, 2.55, 7.66, (0.72, 0.52, 0.26)),
        (-2.60, 2.75, 8.62, (0.52, 0.42, 0.22)),
        (3.85, 3.85, 2.22, (0.58, 0.50, 0.20)),
        (-3.85, 3.85, 4.02, (0.58, 0.50, 0.20)),
        (-3.85, -3.85, 5.84, (0.58, 0.50, 0.20)),
        (-2.25, -3.06, 3.55, (0.55, 0.24, 0.65)),
        (2.10, -3.06, 3.45, (0.48, 0.22, 0.58)),
        (3.08, 1.10, 6.20, (0.24, 0.62, 0.85)),
        (-3.08, -2.15, 3.65, (0.22, 0.46, 0.52)),
    ]
    for mi, (mx, my, mz, msc) in enumerate(moss_spots):
        body_parts.append(add_soft_puff(f"Tower_Moss_{mi}", moss if mi % 2 == 0 else moss_lt, (mx, my, mz), scale=msc, seed=200 + mi, wob=0.14))

    # Separate pivoted floating Wind Updraft Crystal + twin golden Laputa astrolabe rings!
    c_z = 9.25
    crystal_parts = [
        add_prim("cone", "UpdraftCrystalTop", crystal, loc=(0.0, 0.0, c_z + 0.46), rot_deg=(0, 0, 30), radius1=0.46, radius2=0.02, depth=0.92, vertices=6),
        add_prim("cone", "UpdraftCrystalBot", crystal, loc=(0.0, 0.0, c_z - 0.46), rot_deg=(180, 0, 30), radius1=0.46, radius2=0.02, depth=0.92, vertices=6),
        add_prim("torus", "UpdraftHaloGold", gold, loc=(0.0, 0.0, c_z), rot_deg=(64, 24, 0), major_radius=0.84, minor_radius=0.055, major_segments=26, minor_segments=8),
        add_prim("torus", "UpdraftHaloCyan", crystal, loc=(0.0, 0.0, c_z), rot_deg=(-58, -32, 0), major_radius=1.02, minor_radius=0.042, major_segments=26, minor_segments=8),
    ]

    body_obj = join_parts(body_parts, "WatchtowerRuinBody", pivot=(0.0, 0.0, 0.0))
    crystal_obj = join_parts(crystal_parts, "WatchtowerUpdraftCrystal", pivot=(0.0, 0.0, c_z))

    openings = [
        ("LowerFrontArch_-Y", -1.15, 1.15, -3.10, -2.38, 0.35, 3.15),
        ("LowerLeftArch_-X", -3.10, -2.38, -1.15, 1.15, 0.35, 3.15),
        ("Flight1StartEntry", 3.05, 4.35, -3.75, -3.05, 0.35, 2.80),
    ]
    _, bounds_gd = export_wave3_glb([body_obj, crystal_obj], "ghibli_vertical_watchtower_ruin.glb", "GhibliVerticalWatchtowerRuin_AO", ao_size=1024, dist=0.72, openings=openings)

    return {
        "file": "ghibli_vertical_watchtower_ruin.glb",
        "bounds_gd": bounds_gd,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-3.35, 3.35, -3.35, 3.35, -0.65, 0.35),
        "door_openings": {
            "lower_front_pos_z": bl_box_to_gd(-1.15, 1.15, -3.00, -2.45, 0.35, 3.15),
            "lower_left_neg_x": bl_box_to_gd(-3.00, -2.45, -1.15, 1.15, 0.35, 3.15),
        },
        "wall_boxes": [
            {"name": "lower_front_left", **bl_box_to_gd(-2.45, -1.15, -3.00, -2.45, 0.35, 3.50)},
            {"name": "lower_front_right", **bl_box_to_gd(1.15, 2.45, -3.00, -2.45, 0.35, 3.50)},
            {"name": "lower_left_front", **bl_box_to_gd(-3.00, -2.45, -2.45, -1.15, 0.35, 3.50)},
            {"name": "lower_left_back", **bl_box_to_gd(-3.00, -2.45, 1.15, 2.45, 0.35, 3.50)},
            {"name": "lower_right_pos_x", **bl_box_to_gd(2.45, 3.00, -2.45, 2.45, 0.35, 3.50)},
            {"name": "lower_back_neg_z", **bl_box_to_gd(-2.45, 2.45, 2.45, 3.00, 0.35, 3.50)},
            {"name": "upper_tower_core", **bl_box_to_gd(-3.00, 3.00, -3.00, 3.00, 3.50, 7.60)},
        ],
        "stair_ramps": [
            {"name": "flight_1_east", "start": bl_pt_to_gd(3.70, -3.00, 0.35), "end": bl_pt_to_gd(3.70, 3.00, 2.1625), "width": 1.40, "slope_deg": 16.8},
            {"name": "flight_2_north", "start": bl_pt_to_gd(3.00, 3.70, 2.1625), "end": bl_pt_to_gd(-3.00, 3.70, 3.975), "width": 1.40, "slope_deg": 16.8},
            {"name": "flight_3_west", "start": bl_pt_to_gd(-3.70, 3.00, 3.975), "end": bl_pt_to_gd(-3.70, -3.00, 5.7875), "width": 1.40, "slope_deg": 16.8},
            {"name": "flight_4_south", "start": bl_pt_to_gd(-3.00, -3.70, 5.7875), "end": bl_pt_to_gd(3.00, -3.70, 7.60), "width": 1.40, "slope_deg": 16.8},
        ],
        "stair_landings": [
            {"name": "landing_1_ne", **bl_box_to_gd(3.00, 4.40, 3.00, 4.40, 1.76, 2.1625)},
            {"name": "landing_2_nw", **bl_box_to_gd(-4.40, -3.00, 3.00, 4.40, 3.58, 3.975)},
            {"name": "landing_3_sw", **bl_box_to_gd(-4.40, -3.00, -4.40, -3.00, 5.39, 5.7875)},
            {"name": "landing_4_se_top", **bl_box_to_gd(1.65, 4.40, -4.40, -1.65, 7.12, 7.60)},
        ],
        "deck_y": 7.60,
        "deck_boxes": [
            {"name": "top_overlook_oct_deck", **bl_box_to_gd(-3.26, 3.26, -3.26, 3.26, 7.22, 7.60)},
        ],
        "updraft_pos": bl_pt_to_gd(0.0, 0.0, 8.05),
        "crystal_node_name": "WatchtowerUpdraftCrystal",
        "crystal_pivot_gd": bl_pt_to_gd(0.0, 0.0, c_z),
    }


# ===========================================================================
# 5. ghibli_ancient_spirit_canopy_tree.glb
#    Biome #5 Deep Ancient Spirit Forest Colossal Canopy Tree (~11.5m tall)
# ===========================================================================
def build_ancient_spirit_canopy_tree():
    clear_scene()
    bark_dk = gmat("SpiritTree_AncientBark", (0.30, 0.21, 0.14), roughness=0.86)
    bark_lt = gmat("SpiritTree_GnarledBark", (0.40, 0.29, 0.19), roughness=0.82)
    moss = gmat("SpiritTree_ForestMoss", (0.16, 0.48, 0.28), roughness=0.76)
    jade_dk = gmat("SpiritTree_DeepJade", (0.09, 0.36, 0.24), roughness=0.72)
    jade_mid = gmat("SpiritTree_EmeraldCanopy", (0.15, 0.52, 0.32), roughness=0.68)
    jade_lt = gmat("SpiritTree_SpiritMint", (0.28, 0.66, 0.42), roughness=0.64)
    bio_glow = gmat("SpiritTree_MossGlow", (0.16, 0.94, 0.80), roughness=0.18, emission_srgb=(0.12, 0.92, 0.76), emission_strength=2.6)
    vine_mat = gmat("SpiritTree_Vine", (0.14, 0.44, 0.26), roughness=0.72)

    parts = []

    # 1. Four Monumental Walk-Through Arched Buttress Roots at 45, 135, 225, 315 deg
    #    (Leaves cardinal -Y/+Y/-X/+X walk-through arch clear up to z=2.30m, width ~2.2m!)
    for ri in range(4):
        ang = math.radians(45.0 + ri * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        root_pts = [
            Vector((ca * 3.55, sa * 3.55, -0.75)),
            Vector((ca * 3.10, sa * 3.10, 0.45)),
            Vector((ca * 2.55 + tx * 0.14, sa * 2.55 + ty * 0.14, 1.75)),
            Vector((ca * 1.85 + tx * 0.10, sa * 1.85 + ty * 0.10, 2.85)),
            Vector((ca * 0.90, sa * 0.90, 3.70)),
        ]
        parts.append(add_loft_tube(f"SpiritRootArch_{ri}", bark_dk, root_pts, [0.58, 0.52, 0.48, 0.50, 0.62], n_seg=12, flute_amp=0.10, flute_freq=4))
        # Outer ground root knee hugging hillside deeply
        knee_pts = [
            Vector((ca * 2.95, sa * 2.95, 0.60)),
            Vector((ca * 3.80 + tx * 0.35, sa * 3.80 + ty * 0.35, 0.18)),
            Vector((ca * 4.55 + tx * 0.50, sa * 4.55 + ty * 0.50, -0.68)),
        ]
        parts.append(add_loft_tube(f"SpiritRootKnee_{ri}", bark_lt, knee_pts, [0.36, 0.28, 0.18], n_seg=10))
        # Bioluminescent spirit moss cushion nestled on each arched root knee!
        parts.append(add_soft_puff(f"SpiritRootMoss_{ri}", moss, (ca * 2.75, sa * 2.75, 1.48), scale=(0.48, 0.42, 0.26), seed=310 + ri))
        parts.append(add_soft_puff(f"SpiritRootGlow_{ri}", bio_glow, (ca * 2.68, sa * 2.68, 1.66), scale=(0.24, 0.22, 0.14), seed=320 + ri))

    # 2. Colossal Gnarled Camphor Trunk Core starting at z=2.85m (forming vaulted walk-through arch underneath!) up to z=8.65m
    trunk_pts = [
        Vector((0.0, 0.0, 2.85)),
        Vector((0.10, -0.06, 3.95)),
        Vector((0.18, 0.08, 5.20)),
        Vector((0.08, 0.14, 6.50)),
        Vector((-0.05, 0.04, 7.75)),
        Vector((0.0, 0.0, 8.65)),
    ]
    trunk_r = [1.38, 1.24, 1.14, 1.06, 0.94, 0.72]
    parts.append(add_loft_tube("SpiritMainTrunk", bark_dk, trunk_pts, trunk_r, n_seg=16, flute_amp=0.12, flute_freq=6))
    # Moss collar & glowing teal spirit rune-moss around mid-trunk
    parts.append(add_soft_puff("SpiritTrunkMossA", moss, (0.85, -0.58, 4.35), scale=(0.56, 0.48, 0.36), seed=331))
    parts.append(add_soft_puff("SpiritTrunkMossB", moss, (-0.82, 0.54, 5.20), scale=(0.54, 0.46, 0.34), seed=332))
    parts.append(add_soft_puff("SpiritTrunkGlowA", bio_glow, (0.98, -0.66, 4.50), scale=(0.22, 0.20, 0.18), seed=333))
    parts.append(add_soft_puff("SpiritTrunkGlowB", bio_glow, (-0.95, 0.62, 5.35), scale=(0.22, 0.20, 0.18), seed=334))

    # 3. Six Sweeping Ancient Cedar Boughs + Hanging Glowing Spirit-Lantern Pods!
    bough_specs = [
        (0.0, 6.20, 4.55, 7.65),
        (1.05, 6.55, 4.25, 8.15),
        (2.15, 6.10, 4.70, 7.50),
        (3.20, 6.70, 4.35, 8.35),
        (4.25, 6.25, 4.50, 7.70),
        (5.30, 6.60, 4.15, 8.10),
    ]
    for bi, (ang, z0, reach, z1) in enumerate(bough_specs):
        ca, sa = math.cos(ang), math.sin(ang)
        b_pts = [
            Vector((ca * 0.65, sa * 0.65, z0)),
            Vector((ca * (reach * 0.48), sa * (reach * 0.48), z0 + (z1 - z0) * 0.55 + 0.28)),
            Vector((ca * reach, sa * reach, z1)),
        ]
        parts.append(add_loft_tube(f"SpiritBough_{bi}", bark_lt, b_pts, [0.46, 0.32, 0.18], n_seg=10))
        # Hanging bioluminescent spirit-lantern pod suspended beneath each sweeping bough!
        lx, ly = ca * (reach * 0.72), sa * (reach * 0.72)
        lz_top = z0 + (z1 - z0) * 0.72
        drop = 1.45 + (bi % 2) * 0.45
        parts.append(add_prim("cyl", f"SpiritVine_{bi}", vine_mat, loc=(lx, ly, lz_top - drop * 0.5), radius=0.04, depth=drop, vertices=6))
        parts.append(add_prim("cone", f"SpiritPodCap_{bi}", moss, loc=(lx, ly, lz_top - drop + 0.14), radius1=0.22, radius2=0.05, depth=0.22, vertices=10))
        parts.append(add_prim("sphere", f"SpiritLanternPod_{bi}", bio_glow, loc=(lx, ly, lz_top - drop - 0.08), scale=(0.24, 0.24, 0.34), segments=12, ring_count=8))

    # 4. Wide Layered Miyazaki Emerald-Jade Cloud Canopy (spanning ~11.4m wide, peaking at z=11.50m!)
    # Lower wide umbrella tier (z=7.4..8.8)
    for ci in range(8):
        ang = (ci / 8.0) * math.tau + 0.18
        r = 3.85 if ci % 2 == 0 else 3.35
        cx, cy = math.cos(ang) * r, math.sin(ang) * r
        cz = 7.85 + (ci % 3) * 0.35
        cmat = jade_dk if ci % 2 == 0 else jade_mid
        parts.append(add_soft_puff(f"CanopyLow_{ci}", cmat, (cx, cy, cz), scale=(2.05, 1.95, 1.25), seed=400 + ci, wob=0.12))
    # Mid lush emerald tier (z=8.9..10.2)
    for ci in range(6):
        ang = (ci / 6.0) * math.tau + 0.42
        r = 2.45
        cx, cy = math.cos(ang) * r, math.sin(ang) * r
        cz = 9.35 + (ci % 2) * 0.32
        cmat = jade_mid if ci % 2 == 0 else jade_lt
        parts.append(add_soft_puff(f"CanopyMid_{ci}", cmat, (cx, cy, cz), scale=(1.95, 1.85, 1.28), seed=420 + ci, wob=0.11))
    # Crown peak sunlit canopy puffs (peaking cleanly at ~11.5m!)
    parts.append(add_soft_puff("CanopyCrownCore", jade_mid, (0.0, 0.0, 9.75), scale=(2.55, 2.45, 1.48), seed=450, wob=0.10))
    parts.append(add_soft_puff("CanopyCrownPeak", jade_lt, (0.15, -0.10, 10.65), scale=(1.85, 1.75, 0.96), seed=451, wob=0.09))
    parts.append(add_soft_puff("CanopyCrownHighlight", jade_lt, (-0.75, 0.65, 10.35), scale=(1.35, 1.25, 0.82), seed=452, wob=0.10))

    joined = join_parts(parts, "GhibliAncientSpiritCanopyTree")
    openings = [
        ("RootArch_Y", -0.85, 0.85, -2.50, 2.50, 0.05, 2.15),
        ("RootArch_X", -2.50, 2.50, -0.85, 0.85, 0.05, 2.15),
    ]
    _, bounds_gd = export_wave3_glb([joined], "ghibli_ancient_spirit_canopy_tree.glb", "GhibliAncientSpiritCanopyTree_AO", ao_size=512, dist=0.80, openings=openings)

    return {
        "file": "ghibli_ancient_spirit_canopy_tree.glb",
        "bounds_gd": bounds_gd,
        "walk_through_root_arch_height": 2.25,
        "root_collider_pillars": [
            {"name": f"root_pillar_{i}", "pos": bl_pt_to_gd(math.cos(math.radians(45 + i * 90)) * 2.85, math.sin(math.radians(45 + i * 90)) * 2.85, 1.30), "radius": 0.62, "height": 2.75}
            for i in range(4)
        ],
        "upper_trunk_collider": {"pos": bl_pt_to_gd(0.0, 0.0, 5.50), "radius": 1.25, "height": 5.80},
    }


# ===========================================================================
# 6. ghibli_viaduct_arch_segment.glb
#    Elevated Stone Railway Viaduct Arch Segment (14.0m X, 4.2m W, z=6.2m)
# ===========================================================================
def add_viaduct_spandrel_arch(name, mat, half_span, y_half, z_spring, z_deck_bot, n_seg=24):
    """Build a crisp semicircular masonry arch & spandrel wall spanning [-half_span..+half_span] along X."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()

    front_arc, front_top = [], []
    back_arc, back_top = [], []
    for i in range(n_seg + 1):
        # Angle pi -> 0 so x moves monotonically from -half_span -> +half_span
        ang = math.pi * (1.0 - i / float(n_seg))
        xv = math.cos(ang) * half_span
        zv = z_spring + math.sin(ang) * half_span
        front_arc.append(bm.verts.new((xv, -y_half, zv)))
        front_top.append(bm.verts.new((xv, -y_half, z_deck_bot)))
        back_arc.append(bm.verts.new((xv, y_half, zv)))
        back_top.append(bm.verts.new((xv, y_half, z_deck_bot)))

    for i in range(n_seg):
        # Front spandrel face (-Y), Back spandrel face (+Y), Top face, Curved underside intrados
        bm.faces.new((front_arc[i], front_arc[i + 1], front_top[i + 1], front_top[i]))
        bm.faces.new((back_arc[i + 1], back_arc[i], back_top[i], back_top[i + 1]))
        bm.faces.new((front_top[i], front_top[i + 1], back_top[i + 1], back_top[i]))
        bm.faces.new((back_arc[i], back_arc[i + 1], front_arc[i + 1], front_arc[i]))
    # Left & right vertical caps
    bm.faces.new((back_arc[0], front_arc[0], front_top[0], back_top[0]))
    bm.faces.new((front_arc[-1], back_arc[-1], back_top[-1], front_top[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    apply_modifiers(obj)
    obj.data.materials.append(mat)
    set_smooth(obj, True)
    return obj


def build_viaduct_arch_segment():
    clear_scene()
    stone = gmat("Viaduct_WarmStone", (0.72, 0.68, 0.60), roughness=0.80)
    stone_lt = gmat("Viaduct_CarvedTrim", (0.82, 0.78, 0.70), roughness=0.72)
    stone_dk = gmat("Viaduct_PierBase", (0.56, 0.54, 0.49), roughness=0.84)
    ballast = gmat("Viaduct_GravelDeck", (0.52, 0.49, 0.44), roughness=0.88)
    wood = gmat("Viaduct_SleeperOak", (0.36, 0.22, 0.13), roughness=0.72)
    iron = gmat("Viaduct_RailIron", (0.32, 0.34, 0.38), roughness=0.34, metallic=0.68)
    brass = gmat("Viaduct_BrassRail", (0.92, 0.74, 0.28), roughness=0.24, metallic=0.74)
    lamp_glow = gmat("Viaduct_LampGlow", (1.0, 0.88, 0.46), roughness=0.14, emission_srgb=(1.0, 0.84, 0.36), emission_strength=2.6)

    parts = []
    # Nominal repeat length = 14.0m (x in [-7.0..+7.0]), physical slight overlap +-7.14m for seamless R=215m curves!
    half_len = 7.14
    half_w = 2.10
    arch_r = 4.80
    z_spring = 0.65  # Arch crown underside = 0.65 + 4.80 = 5.45m; deck top = 6.20m!

    # 1. Tall Deeply Grounded Stone Piers (z = -3.50..5.65m) on both ends
    for sgn in (-1.0, 1.0):
        x0 = -half_len if sgn < 0 else arch_r
        x1 = -arch_r if sgn < 0 else half_len
        parts.append(add_box(f"Viaduct_PierMain_{int(sgn)}", stone, x0, x1, -half_w, half_w, -3.50, 5.80, bevel_w=0.03))
        # Stepped deeper masonry foundation buttress (-3.50..-0.20)
        parts.append(add_box(f"Viaduct_PierFoot_{int(sgn)}", stone_dk, x0, x1, -half_w - 0.24, half_w + 0.24, -3.50, -0.20, bevel_w=0.04))
        # Pier springing capital cornice molding
        parts.append(add_box(f"Viaduct_PierCap_{int(sgn)}", stone_lt, x0 - 0.04, x1 + 0.04, -half_w - 0.18, half_w + 0.18, z_spring - 0.22, z_spring + 0.14, bevel_w=0.02))
        # Side decorative pilaster ribs running up pier faces
        px_mid = (x0 + x1) * 0.5
        parts.append(add_box(f"Viaduct_Pilaster_{int(sgn)}", stone_lt, px_mid - 0.46, px_mid + 0.46, -half_w - 0.14, half_w + 0.14, -0.20, 5.98, bevel_w=0.02))

    # 2. Graceful Semicircular Masonry Arch & Spandrel + Carved Voussoir Keystone Ring!
    parts.append(add_viaduct_spandrel_arch("Viaduct_ArchSpandrel", stone, half_span=arch_r, y_half=half_w - 0.04, z_spring=z_spring, z_deck_bot=5.85, n_seg=24))
    # Carved stone voussoir arch blocks along front & back faces + projecting keystone!
    n_vous = 15
    for vi in range(n_vous):
        ang = math.pi * (vi + 0.5) / float(n_vous)
        vx = math.cos(ang) * (arch_r + 0.18)
        vz = z_spring + math.sin(ang) * (arch_r + 0.18)
        is_key = (vi == n_vous // 2)
        rot_y = -math.degrees(ang - math.pi * 0.5)
        parts.append(add_prim(
            "cube", f"Viaduct_Voussoir_{vi}", stone_lt,
            loc=(vx, 0.0, vz), rot_deg=(0, rot_y, 0),
            scale=(0.68 if is_key else 0.52, (half_w + (0.16 if is_key else 0.08)) * 2.0, 0.62 if is_key else 0.42),
            bevel_w=0.02,
        ))

    # 3. Solid Walkable Deck Slab (top EXACTLY at z = 6.20m) & Overhanging Carved Cornice
    parts.append(add_box("Viaduct_DeckCore", stone, -half_len, half_len, -half_w, half_w, 5.65, 6.20, bevel_w=0.02))
    parts.append(add_box("Viaduct_Cornice", stone_lt, -half_len, half_len, -half_w - 0.18, half_w + 0.18, 5.92, 6.18, bevel_w=0.02))
    parts.append(add_box("Viaduct_BallastBed", ballast, -half_len, half_len, -1.68, 1.68, 6.18, 6.23, bevel_w=0.008))

    # 4. Wooden Railway Sleeper Ties & Twin Iron-and-Brass Tracks (matching Spirit Express wheel gauge +-1.16m!)
    n_sleepers = 18
    for si in range(n_sleepers):
        sx = -6.65 + si * (13.30 / float(n_sleepers - 1))
        parts.append(add_box(f"Viaduct_Sleeper_{si}", wood, sx - 0.13, sx + 0.13, -1.56, 1.56, 6.21, 6.29, bevel_w=0.01))
    for ry in (-1.16, 1.16):
        parts.append(add_box(f"Viaduct_RailBase_{ry}", iron, -half_len, half_len, ry - 0.08, ry + 0.08, 6.29, 6.35, bevel_w=0.008))
        parts.append(add_box(f"Viaduct_RailCrown_{ry}", brass, -half_len, half_len, ry - 0.055, ry + 0.055, 6.35, 6.40, bevel_w=0.008))

    # 5. Low Brass-and-Stone Railway Parapet Rails (y = +-1.98m, leaving 3.72m clear deck width!)
    for sgn in (-1.0, 1.0):
        py = sgn * 1.98
        parts.append(add_box(f"Viaduct_Kerb_{int(sgn)}", stone_lt, -half_len, half_len, py - 0.12, py + 0.12, 6.20, 6.56, bevel_w=0.02))
        parts.append(add_box(f"Viaduct_BrassRailLow_{int(sgn)}", brass, -half_len, half_len, py - 0.045, py + 0.045, 6.76, 6.84, bevel_w=0.008))
        parts.append(add_box(f"Viaduct_BrassRailTop_{int(sgn)}", brass, -half_len, half_len, py - 0.055, py + 0.055, 7.02, 7.11, bevel_w=0.01))
        for bx in (-7.00, -3.50, 0.0, 3.50, 7.00):
            parts.append(add_box(f"Viaduct_Bollard_{int(sgn)}_{bx}", stone_lt, bx - 0.16, bx + 0.16, py - 0.16, py + 0.16, 6.20, 7.16, bevel_w=0.02))
            parts.append(add_box(f"Viaduct_BollardCap_{int(sgn)}_{bx}", brass, bx - 0.18, bx + 0.18, py - 0.18, py + 0.18, 7.16, 7.24, bevel_w=0.01))
        # Twin glowing Ghibli railway viaduct lanterns at segment center (x=0, y=+-1.98)
        parts.append(add_prim("cyl", f"Viaduct_LampPost_{int(sgn)}", brass, loc=(0.0, py, 7.42), radius=0.05, depth=0.38, vertices=10))
        parts.append(add_prim("sphere", f"Viaduct_LampOrb_{int(sgn)}", lamp_glow, loc=(0.0, py, 7.72), scale=(0.18, 0.18, 0.22), segments=12, ring_count=8))
        parts.append(add_prim("cone", f"Viaduct_LampCap_{int(sgn)}", brass, loc=(0.0, py, 7.98), radius1=0.24, radius2=0.03, depth=0.18, vertices=10))

    joined = join_parts(parts, "GhibliViaductArchSegment")
    openings = [
        ("ArchUnderpass_Wide", -3.35, 3.35, -2.20, 2.20, -2.50, 3.95),
        ("ArchUnderpass_Crown", -1.75, 1.75, -2.20, 2.20, -2.50, 5.05),
        ("TrainClearCorridor", -7.00, 7.00, -1.78, 1.78, 6.45, 10.50),
    ]
    _, bounds_gd = export_wave3_glb([joined], "ghibli_viaduct_arch_segment.glb", "GhibliViaductArchSegment_AO", ao_size=512, dist=0.75, openings=openings)

    return {
        "file": "ghibli_viaduct_arch_segment.glb",
        "bounds_gd": bounds_gd,
        "nominal_length_x": 14.0,
        "physical_length_x": 14.28,
        "deck_width_z": 4.20,
        "clear_corridor_width_z": 3.72,
        "deck_y": 6.20,
        "rail_top_y": 6.40,
        "rail_gauge_z": [-1.16, 1.16],
        "deck_collider": bl_box_to_gd(-7.14, 7.14, -2.10, 2.10, 5.65, 6.20),
        "pier_colliders": [
            {"name": "pier_neg_x", **bl_box_to_gd(-7.14, -4.80, -2.10, 2.10, -3.50, 5.80)},
            {"name": "pier_pos_x", **bl_box_to_gd(4.80, 7.14, -2.10, 2.10, -3.50, 5.80)},
        ],
        "arch_clear_span_x": 9.60,
        "arch_crown_y": 5.45,
        "pier_bottom_y": -3.50,
    }


def main():
    only = set(a.lstrip("-") for a in sys.argv if a.startswith("--only="))
    specs = {}
    builders = [
        ("inn", build_enterable_inn),
        ("chalet", build_enterable_chalet),
        ("bazaar", build_enterable_adobe_bazaar),
        ("watchtower", build_vertical_watchtower_ruin),
        ("tree", build_ancient_spirit_canopy_tree),
        ("viaduct", build_viaduct_arch_segment),
    ]
    for key, fn in builders:
        if only and f"only={key}" not in only:
            continue
        print(f"\n[WAVE3_ARCH] === Building {key} ===")
        specs[key] = fn()

    print("\n================ GODOT_COLLIDER_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_GODOT_COLLIDER_SPECS ================\n")
    print("[WAVE3_ARCH] ALL 6 WAVE 3 STUDIO GHIBLI ARCHITECTURE GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
