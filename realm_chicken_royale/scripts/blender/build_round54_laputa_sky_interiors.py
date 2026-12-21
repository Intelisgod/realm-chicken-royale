"""
Round 54 Studio Ghibli Laputa Sky Citadel, Enterable Interiors & Tactical Props Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 7 NEW .glb files into assets/models/custom/ (NEVER touching existing GLBs):
  1. ghibli_laputa_floating_citadel.glb  — Laputa Floating Sky Citadel Island (r=12m, deck y=0.0, underside y=-9.5m,
                                           Open Colonnade Sanctuary 9.6x8.8m w/ 4 cardinal archways >= 3.2x3.6m,
                                           pivoted LaputaLevitationCrystal at Godot (0.0, -5.8, 0.0))
  2. ghibli_sky_lift_mooring_tower.glb   — Golden Wind Sky-Lift Updraft Tower (~4.8m tall, rooted y=-0.65m,
                                           open glowing cyan-gold ring deck y=0.45m r=1.65m w/ zero overhead polys,
                                           pivoted spinning SkyLiftWindVane)
  3. ghibli_enterable_windmill_house.glb — Enterable Sunflower Windmill Cottage (~8.0x7.0m, plinth -0.55..0.35,
                                           Front +Z 2.50x2.80m & Side +X 2.20x2.60m doors, stairs to y=3.70m balcony,
                                           red-ochre roof + side windmill drum w/ pivoted WindmillRotorBlades)
  4. ghibli_enterable_boathouse.glb      — Enterable Seaside Ghibli Boathouse & Pier Loft (~8.2x7.2m, wooden stilt
                                           plinth -1.20..0.35, Front +Z & Rear -Z archways 2.60x2.85m, exterior
                                           timber stairs to y=3.65m lookout loft)
  5. ghibli_frost_crystal_barrel.glb     — Explosive Frost Crystal Keg (~1.25m tall, base y=0.0, oak + silver-blue
                                           iron hoops + glowing sapphire-cyan frost crystal crown)
  6. ghibli_ember_magma_barrel.glb       — Explosive Ember Magma Keg (~1.25m tall, base y=0.0, charred-iron &
                                           terracotta volcanic barrel + iron grate + glowing Calcifer amber embers)
  7. ghibli_training_dummy_knight.glb    — Charming Ghibli Turnip-Head Training Dummy (~1.85m tall, base y=0.0,
                                           chest target rings, Turnip-Head + brass cap cleanly at y=1.44..1.85m)

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python scripts/blender/build_round54_laputa_sky_interiors.py
  Optional flags:
    --only=citadel  (or sky_lift, windmill_house, boathouse, frost_barrel, ember_barrel, training_dummy)
    --render-previews  (renders silent Cycles OptiX preview PNGs into %TEMP%/rcr_r54_previews/)

CRITICAL BLENDER 5.3 PBR RULE:
  ALWAYS calls gpu_utils.bake_ao_and_wire_gltf(..., multiply_into_albedo=False) so vibrant painted
  Ghibli baseColorFactor colors are preserved AND OptiX occlusionTexture is wired cleanly (verified baseColorTex=0!).
"""

import json
import math
import os
import random
import struct
import sys
import tempfile
import bmesh
import bpy
from mathutils import Vector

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
        "pos": [round(cx, 3), round(cz, 3), round(-cy, 3)],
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


def gmat(
    name,
    base_srgb,
    roughness=0.66,
    metallic=0.02,
    spec=0.24,
    coat=0.0,
    emission_srgb=None,
    emission_strength=0.0,
    double_sided=False,
):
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
    """Axis-aligned beveled & edge-split box spanning exact Blender [x0..x1, y0..y1, z0..z1]."""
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
    if bevel_w > 0.0 and kind in ("cube", "cyl", "cone"):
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


def add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.11, subdivisions=2, flatten_bot=0.78):
    obj = add_prim("ico", name, mat, loc=loc, scale=scale, subdivisions=subdivisions)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0.0:
            v.co.z *= flatten_bot
    set_smooth(obj, True)
    return obj


def add_octa_crystal(name, mat, loc, rx, ry, rz, rot_deg=(0, 0, 0), sides=6):
    """Faceted Miyazaki double-pyramid crystal centered at loc."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    ring = []
    for k in range(sides):
        a = k * math.tau / sides
        ring.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((ring[k], ring[kn], v_top))
        bm.faces.new((ring[kn], ring[k], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    set_smooth(obj, False)
    return obj


def add_prism_crystal(name, mat, loc, rx, ry, h_body, h_tip, rot_deg=(0, 0, 0), sides=6):
    """Faceted hexagonal quartz/frost crystal spire rising from z=0 to z=h_body+h_tip."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    r_bot = []
    r_mid = []
    for k in range(sides):
        a = k * math.tau / sides
        r_bot.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
        r_mid.append(bm.verts.new((math.cos(a) * rx * 0.86, math.sin(a) * ry * 0.86, h_body)))
    v_tip = bm.verts.new((0.0, 0.0, h_body + h_tip))
    bm.faces.new(list(reversed(r_bot)))
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((r_bot[k], r_bot[kn], r_mid[kn], r_mid[k]))
        bm.faces.new((r_mid[k], r_mid[kn], v_tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    set_smooth(obj, False)
    return obj


def add_loft_tube(name, mat, pts, radii, n_seg=12, aspect_y=1.0, closed_caps=True, flute_amp=0.0, flute_freq=6, flat_shade=False):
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
            fl = 1.0 + (flute_amp * math.cos(a * flute_freq) if flute_amp > 0.0 else 0.0)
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
    if flat_shade:
        set_smooth(obj, False)
    else:
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(46.0)
        apply_modifiers(obj)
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


def add_flared_gable_roof(
    name,
    mat,
    trim_mat,
    gable_mat,
    cx,
    cy,
    z_eave,
    width_x,
    depth_y,
    peak_h,
    overhang_x=0.60,
    overhang_y=0.60,
    eave_flare=0.24,
    thickness=0.19,
    ridge_along="Y",
):
    """Miyazaki concave-flared gable roof + watertight curved-top gable attic walls + timber trusses."""
    parts = []
    hx = width_x * 0.5 + overhang_x
    hy = depth_y * 0.5 + overhang_y

    def z_profile(t):
        return z_eave + peak_h * ((1.0 - t) ** 1.32) + eave_flare * (t ** 3.0) * 0.34

    if ridge_along == "Y":
        def roof_fn(u, v):
            y = cy - hy + u * (2.0 * hy)
            s = (v - 0.5) * 2.0
            x = cx + s * hx
            return (x, y, z_profile(abs(s)))

        parts.append(add_grid(name + "_Shell", mat, 10, 14, roof_fn, thickness=thickness))
        parts.append(add_prim("cyl", name + "_Ridge", trim_mat, loc=(cx, cy, z_eave + peak_h + 0.09), rot_deg=(90, 0, 0), radius=0.12, depth=hy * 2.06, vertices=12))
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
        for sy in (-1.0, 1.0):
            ty = cy + sy * (dy_half + 0.05)
            parts.append(add_box(f"{name}_EaveTimber_{int(sy)}", trim_mat, cx - wx_half - 0.06, cx + wx_half + 0.06, ty - 0.08, ty + 0.08, z_eave - 0.06, z_eave + 0.14))
            parts.append(add_box(f"{name}_CollarTimber_{int(sy)}", trim_mat, cx - wx_half * 0.44, cx + wx_half * 0.44, ty - 0.06, ty + 0.06, z_eave + peak_h * 0.44, z_eave + peak_h * 0.52))
            parts.append(add_box(f"{name}_KingPost_{int(sy)}", trim_mat, cx - 0.10, cx + 0.10, ty - 0.08, ty + 0.08, z_eave, z_eave + peak_h * 0.88))
            for sx in (-1.0, 1.0):
                parts.append(add_prim("cube", f"{name}_Strut_{int(sy)}_{int(sx)}", trim_mat, loc=(cx + sx * wx_half * 0.34, ty - sy * 0.04, z_eave + peak_h * 0.22), rot_deg=(0, -sx * 32.0, 0), scale=(0.12, 0.12, peak_h * 0.34), bevel_w=0.012))
    else:
        def roof_fn_x(u, v):
            x = cx - hx + u * (2.0 * hx)
            s = (v - 0.5) * 2.0
            y = cy + s * hy
            return (x, y, z_profile(abs(s)))

        parts.append(add_grid(name + "_Shell", mat, 10, 14, roof_fn_x, thickness=thickness))
        parts.append(add_prim("cyl", name + "_Ridge", trim_mat, loc=(cx, cy, z_eave + peak_h + 0.09), rot_deg=(0, 90, 0), radius=0.12, depth=hx * 2.06, vertices=12))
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
        mid_z = (sz0 + sz1) * 0.5 + rail_h - 0.04
        if along_y:
            rx_deg = math.degrees(pitch) if dy > 0 else -math.degrees(pitch)
            px = sx0 + rail_side * (hw - 0.07)
            py = (sy0 + sy1) * 0.5
            parts.append(add_prim("cube", f"{name}_TopRail", rail_mat, loc=(px, py, mid_z), rot_deg=(rx_deg, 0, 0), scale=(0.11, length + 0.16, 0.10), bevel_w=0.015))
            parts.append(add_prim("cube", f"{name}_MidRail", rail_mat, loc=(px, py, mid_z - 0.36), rot_deg=(rx_deg, 0, 0), scale=(0.07, length + 0.10, 0.07), bevel_w=0.015))
        else:
            ry_deg = -math.degrees(pitch) if dx > 0 else math.degrees(pitch)
            px = (sx0 + sx1) * 0.5
            py = sy0 + rail_side * (hw - 0.07)
            parts.append(add_prim("cube", f"{name}_TopRail", rail_mat, loc=(px, py, mid_z), rot_deg=(0, ry_deg, 0), scale=(length + 0.16, 0.11, 0.10), bevel_w=0.015))
            parts.append(add_prim("cube", f"{name}_MidRail", rail_mat, loc=(px, py, mid_z - 0.36), rot_deg=(0, ry_deg, 0), scale=(length + 0.10, 0.07, 0.07), bevel_w=0.015))
    return parts


def add_railing_span(name, mat, p0, p1, z_base, height=0.92, post_step=1.15, finial_mat=None):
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
        parts.append(add_box(f"{name}_Post_{i}", mat, px - 0.06, px + 0.06, py - 0.06, py + 0.06, z_base - 0.04, z_base + height + 0.05, bevel_w=0.01))
        if finial_mat is not None and (i == 0 or i == n_p - 1):
            parts.append(add_prim("sphere", f"{name}_Finial_{i}", finial_mat, loc=(px, py, z_base + height + 0.11), scale=(0.085, 0.085, 0.11), segments=10, ring_count=6))
    return parts


def add_window_frame(name, frame_mat, glow_mat, cx, cy, cz, width, height, axis="Y", depth=0.14, sill_mat=None):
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


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.28, radius=0.19, accent_mat=None):
    return [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.025, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.15, radius2=0.04, depth=0.14, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.21), scale=(radius, radius, radius * 1.18), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.34), major_radius=radius * 0.80, minor_radius=0.026, major_segments=14, minor_segments=6),
    ]


def add_sky_brazier(name, stone_mat, brass_mat, glow_mat, cx, cy, z_base, scale=1.0):
    """Ornate Laputa golden sky-brazier rim lantern on a carved stone pedestal."""
    s = scale
    return [
        add_prim("cyl", f"{name}_Plinth", stone_mat, loc=(cx, cy, z_base + 0.42 * s), radius=0.38 * s, depth=0.84 * s, vertices=8, bevel_w=0.025),
        add_prim("cyl", f"{name}_Neck", brass_mat, loc=(cx, cy, z_base + 0.96 * s), radius=0.20 * s, depth=0.28 * s, vertices=12),
        add_prim("cone", f"{name}_Bowl", brass_mat, loc=(cx, cy, z_base + 1.16 * s), radius1=0.22 * s, radius2=0.46 * s, depth=0.28 * s, vertices=12, bevel_w=0.015),
        add_prim("torus", f"{name}_Rim", brass_mat, loc=(cx, cy, z_base + 1.30 * s), major_radius=0.44 * s, minor_radius=0.065 * s, major_segments=16, minor_segments=8),
        add_octa_crystal(f"{name}_SkyFlame", glow_mat, (cx, cy, z_base + 1.56 * s), 0.22 * s, 0.22 * s, 0.36 * s, sides=6),
        add_prim("torus", f"{name}_Halo", brass_mat, loc=(cx, cy, z_base + 1.56 * s), rot_deg=(72, 18, 0), major_radius=0.36 * s, minor_radius=0.024 * s, major_segments=16, minor_segments=6),
    ]


def add_sunflower(name, stem_mat, petal_mat, center_mat, loc, scale=1.0, rot_deg=(0, 0, 0)):
    """Charming Ghibli stylized sunflower blossom for the Windmill Cottage flower boxes."""
    cx, cy, cz = loc
    s = scale
    parts = [
        add_prim("cyl", f"{name}_Stem", stem_mat, loc=(cx, cy, cz - 0.14 * s), radius=0.028 * s, depth=0.28 * s, vertices=6),
        add_prim("sphere", f"{name}_Center", center_mat, loc=(cx, cy, cz), rot_deg=rot_deg, scale=(0.11 * s, 0.06 * s, 0.11 * s), segments=10, ring_count=6),
        add_prim("torus", f"{name}_Petals", petal_mat, loc=(cx, cy, cz), rot_deg=(90 + rot_deg[0], rot_deg[1], rot_deg[2]), major_radius=0.145 * s, minor_radius=0.055 * s, major_segments=12, minor_segments=6),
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
    """Strictly assert ZERO polygons penetrate any open doorway/archway/updraft volume (0.05m tolerance)."""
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
    return {
        "min": [round(m, 3) for m in mins],
        "max": [round(m, 3) for m in maxs],
        "size": [round(maxs[i] - mins[i], 3) for i in range(3)],
    }


def inspect_glb_json(out_path, expected_nodes=None):
    """Parse exported binary GLB JSON chunk & assert baseColorTex==0, occlusionTexture wired, and expected nodes present."""
    with open(out_path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise RuntimeError(f"Invalid GLB header in {out_path}")
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        if chunk_type != b"JSON":
            raise RuntimeError(f"Missing JSON chunk in {out_path}")
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    mats = gltf.get("materials", [])
    base_color_tex_count = 0
    occ_tex_count = 0
    for m in mats:
        pbr = m.get("pbrMetallicRoughness", {})
        if "baseColorTexture" in pbr:
            base_color_tex_count += 1
        if "occlusionTexture" in m:
            occ_tex_count += 1

    if base_color_tex_count != 0:
        raise RuntimeError(f"[ALBEDO_CHECK FAIL] {os.path.basename(out_path)} has baseColorTex={base_color_tex_count} (MUST BE 0)!")
    if occ_tex_count == 0:
        raise RuntimeError(f"[AO_CHECK FAIL] {os.path.basename(out_path)} has 0 occlusionTexture mats!")

    nodes_map = {}
    for n in gltf.get("nodes", []):
        name = n.get("name", "")
        if name:
            nodes_map[name] = [round(v, 3) for v in n.get("translation", [0.0, 0.0, 0.0])]

    if expected_nodes:
        for ename in expected_nodes:
            if ename not in nodes_map:
                raise RuntimeError(f"[NODE_CHECK FAIL] {os.path.basename(out_path)} missing node '{ename}' (found: {list(nodes_map.keys())})")

    print(
        f"  [GLB_VERIFY OK] {os.path.basename(out_path)}: mats={len(mats)}, baseColorTex={base_color_tex_count}, "
        f"occTex={occ_tex_count}, nodes={nodes_map}"
    )
    return {"mats": len(mats), "baseColorTex": base_color_tex_count, "occTex": occ_tex_count, "nodes": nodes_map}


def render_silent_preview(objs, tag, cam_dist=14.0, cam_az_deg=-38.0, cam_el_deg=24.0, target_z=2.4):
    """Render a quick silent OptiX GPU preview PNG into %TEMP%/rcr_r54_previews/ for visual QA."""
    prev_dir = os.path.join(tempfile.gettempdir(), "rcr_r54_previews")
    os.makedirs(prev_dir, exist_ok=True)
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=32, use_denoising=True)
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.film_transparent = False

    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.40, 0.62, 0.86, 1.0)
        bg.inputs["Strength"].default_value = 0.90

    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.95, 0.84)
    sun = bpy.data.objects.new("SunKey", sun_d)
    link_obj(sun)
    sun.rotation_euler = (math.radians(46), math.radians(14), math.radians(-36))

    az = math.radians(cam_az_deg)
    el = math.radians(cam_el_deg)
    cx = math.sin(az) * math.cos(el) * cam_dist
    cy = -math.cos(az) * math.cos(el) * cam_dist
    cz = target_z + math.sin(el) * cam_dist

    cam_d = bpy.data.cameras.new("PrevCam")
    cam_d.lens = 35.0
    cam = bpy.data.objects.new("PrevCam", cam_d)
    link_obj(cam)
    cam.location = (cx, cy, cz)
    direction = Vector((0.0, 0.0, target_z)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    out_png = os.path.join(prev_dir, f"{tag}.png")
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"  [PREVIEW] Rendered {out_png}")

    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)
    return out_png


def export_r54_glb(
    objs,
    glb_name,
    ao_name,
    ao_size=1024,
    dist=0.65,
    openings=None,
    expected_nodes=None,
    preview_cfg=None,
):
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
        multiply_into_albedo=False,  # MANDATORY Blender 5.3 vibrant Ghibli PBR rule!
        skip_mat_keywords=("glow", "eye", "steam", "water"),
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
    verify_info = inspect_glb_json(out_path, expected_nodes=expected_nodes)
    print(
        f"[R54_SKY] Exported {glb_name} ({size_bytes:,} bytes) | Godot AABB size={bounds_gd['size']} "
        f"y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]"
    )
    if "--render-previews" in sys.argv and preview_cfg is not None:
        render_silent_preview(objs, glb_name.replace(".glb", ""), **preview_cfg)
    return out_path, bounds_gd, verify_info


# ===========================================================================
# 1. ghibli_laputa_floating_citadel.glb
#    Laputa Floating Sky Citadel Island (r=12.0m, deck y=0.0, underside y=-9.5m)
#    + Open Colonnade Stone Sanctuary Hall (~9.6x8.8m, 4 open cardinal archways)
#    + Separate pivoted LaputaLevitationCrystal at Godot (0.0, -5.8, 0.0)
# ===========================================================================
def build_laputa_floating_citadel():
    clear_scene()
    stone_lt = gmat("LaputaCitadel_AncientLimestone", (0.74, 0.73, 0.68), roughness=0.76)
    stone_mid = gmat("LaputaCitadel_CarvedSkyStone", (0.56, 0.58, 0.57), roughness=0.80)
    stone_dk = gmat("LaputaCitadel_SlateBase", (0.37, 0.40, 0.43), roughness=0.84)
    moss = gmat("LaputaCitadel_EmeraldMoss", (0.28, 0.62, 0.30), roughness=0.76)
    moss_lt = gmat("LaputaCitadel_SunlitMeadow", (0.44, 0.74, 0.34), roughness=0.72)
    root_bark = gmat("LaputaCitadel_AncientRoot", (0.38, 0.27, 0.18), roughness=0.84)
    copper_roof = gmat("LaputaCitadel_PatinaDome", (0.26, 0.58, 0.54), roughness=0.44, metallic=0.32, coat=0.20)
    brass = gmat("LaputaCitadel_RoyalBrass", (0.94, 0.75, 0.26), roughness=0.26, metallic=0.74)
    volucite = gmat("LaputaCitadel_VoluciteGlow", (0.18, 0.90, 1.0), roughness=0.08, emission_srgb=(0.18, 0.92, 1.0), emission_strength=3.6)
    gold_glow = gmat("LaputaCitadel_SkyBrazierGlow", (1.0, 0.84, 0.36), roughness=0.12, emission_srgb=(1.0, 0.80, 0.28), emission_strength=3.2)
    flower_gold = gmat("LaputaCitadel_SkyFlower", (0.98, 0.84, 0.28), roughness=0.52)

    body_parts = []

    # 1. Flat Walkable Circular Combat Deck (radius = 12.0m, TOP surface strictly at z = 0.00!)
    # Main island rim disk: z = -0.70 .. 0.00, r = 12.0m
    body_parts.append(add_prim("cyl", "Laputa_CombatDeckDisk", stone_lt, loc=(0.0, 0.0, -0.35), radius=12.0, depth=0.70, vertices=32, bevel_w=0.04))
    # Outer carved stone cornice trim collar flush at deck edge (z = -0.82 .. -0.02, r = 12.18)
    body_parts.append(add_prim("torus", "Laputa_DeckBrassRim", brass, loc=(0.0, 0.0, -0.06), major_radius=11.96, minor_radius=0.09, major_segments=40, minor_segments=8))
    body_parts.append(add_prim("cyl", "Laputa_DeckSubRing", stone_mid, loc=(0.0, 0.0, -1.05), radius=11.55, depth=0.85, vertices=32, bevel_w=0.05))

    # Flush central inlaid brass & Volucite altar mandala at (0, 0, 0) for Sky-Forged Mythic Relic Chest!
    body_parts.append(add_prim("cyl", "Laputa_AltarPad", stone_mid, loc=(0.0, 0.0, -0.015), radius=2.35, depth=0.05, vertices=24))
    body_parts.append(add_prim("torus", "Laputa_AltarBrassOuter", brass, loc=(0.0, 0.0, 0.005), major_radius=2.25, minor_radius=0.045, major_segments=32, minor_segments=6))
    body_parts.append(add_prim("torus", "Laputa_AltarCyanRing", volucite, loc=(0.0, 0.0, 0.008), major_radius=1.55, minor_radius=0.036, major_segments=28, minor_segments=6))
    body_parts.append(add_prim("torus", "Laputa_AltarBrassInner", brass, loc=(0.0, 0.0, 0.008), major_radius=0.92, minor_radius=0.032, major_segments=24, minor_segments=6))
    # 4 cardinal golden inlaid path stripes extending out from altar to the 4 open glide-in edges!
    for ang_d in (0.0, 90.0):
        body_parts.append(add_prim("cube", f"Laputa_PathBand_{int(ang_d)}", brass, loc=(0.0, 0.0, 0.002), rot_deg=(0, 0, ang_d), scale=(22.4, 0.24, 0.014)))

    # 2. Sculpted Conical Floating-Rock Underside extending cleanly down to z = -9.50m
    #    with carved concentric Laputa stone rings, mossy cliff crags, glowing cyan-gold crystal roots,
    #    and an open dramatic central crystal cradle framing LaputaLevitationCrystal at (0, 0, -5.8)!
    underside_rings = [
        ("Ring1", -1.95, 10.65, 9.55, 1.05, stone_dk),
        ("Ring2", -3.05, 9.25, 7.60, 1.15, stone_mid),
        ("Ring3", -4.05, 7.35, 5.20, 0.95, stone_dk),
    ]
    for rname, rz, r_top, r_bot, rh, rmat in underside_rings:
        body_parts.append(add_prim("cone", f"Laputa_Under_{rname}", rmat, loc=(0.0, 0.0, rz), radius1=r_bot, radius2=r_top, depth=rh, vertices=24, bevel_w=0.06))
        body_parts.append(add_prim("torus", f"Laputa_BrassBand_{rname}", brass, loc=(0.0, 0.0, rz + rh * 0.42), major_radius=(r_top + r_bot) * 0.505, minor_radius=0.11, major_segments=32, minor_segments=8))

    # 12 sculpted tapered ancient-stone corbel buttresses & glowing underside crystal roots around upper rim
    for bi in range(12):
        ang = bi * math.tau / 12.0 + math.pi / 12.0
        ca, sa = math.cos(ang), math.sin(ang)
        if bi % 2 == 0:
            c_pts = [
                Vector((ca * 11.45, sa * 11.45, -0.55)),
                Vector((ca * 10.60, sa * 10.60, -1.75)),
                Vector((ca * 9.05, sa * 9.05, -2.95)),
            ]
            body_parts.append(add_loft_tube(f"Laputa_RimCorbel_{bi}", stone_mid, c_pts, [0.92, 0.74, 0.42], n_seg=6, flat_shade=True))
            body_parts.append(add_soft_puff(
                f"Laputa_CliffMoss_{bi}", moss, (ca * 11.55, sa * 11.55, -0.58),
                scale=(1.10, 1.05, 0.54), seed=5400 + bi, wob=0.16,
            ))
        else:
            c_pts = [
                Vector((ca * 10.20, sa * 10.20, -1.35)),
                Vector((ca * 8.95, sa * 8.95, -2.55)),
                Vector((ca * 7.35, sa * 7.35, -3.65)),
            ]
            body_parts.append(add_loft_tube(f"Laputa_MidCorbel_{bi}", stone_dk, c_pts, [0.76, 0.58, 0.34], n_seg=6, flat_shade=True))
            # Glowing underside Volucite crystal root spikes peeking out from the underside stone rings!
            body_parts.append(add_prism_crystal(
                f"Laputa_UnderCrystalSpike_{bi}", volucite,
                (ca * 8.15, sa * 8.15, -2.95), 0.24, 0.24, 0.85, 0.55,
                rot_deg=(180.0 - 24.0 * sa, 24.0 * ca, math.degrees(ang)), sides=6,
            ))

    # 4 Massive Curved Ancient-Stone & Giant Laputa Root Prongs descending from z=-3.6 down to conical tip z=-9.50m
    # Sweeping WIDE at r=3.65m around z=-5.8 so LaputaLevitationCrystal (halo r=2.25m) rotates in 100% open air!
    for pi in range(4):
        ang = math.radians(45.0 + pi * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        prong_pts = [
            Vector((ca * 6.40, sa * 6.40, -3.20)),
            Vector((ca * 4.55, sa * 4.55, -4.65)),
            Vector((ca * 3.75, sa * 3.75, -5.85)),
            Vector((ca * 2.75, sa * 2.75, -7.35)),
            Vector((ca * 1.15, sa * 1.15, -8.65)),
            Vector((0.0, 0.0, -9.45)),
        ]
        body_parts.append(add_loft_tube(f"Laputa_StoneProng_{pi}", stone_dk, prong_pts, [1.28, 1.04, 0.86, 0.68, 0.48, 0.24], n_seg=8, flat_shade=True))
        # Intertwined gnarled Laputa tree-root wrapping the outer spine of each stone prong!
        root_pts = [
            Vector((ca * 7.60 - sa * 0.55, sa * 7.60 + ca * 0.55, -2.55)),
            Vector((ca * 5.20 - sa * 0.40, sa * 5.20 + ca * 0.40, -4.40)),
            Vector((ca * 4.10 + sa * 0.25, sa * 4.10 - ca * 0.25, -6.10)),
            Vector((ca * 2.20 + sa * 0.30, sa * 2.20 - ca * 0.30, -7.90)),
            Vector((ca * 0.55, sa * 0.55, -9.10)),
        ]
        body_parts.append(add_loft_tube(f"Laputa_AncientRoot_{pi}", root_bark, root_pts, [0.52, 0.42, 0.34, 0.24, 0.14], n_seg=8))
        # Glowing cyan Volucite crystal root vein running along inner face of each prong!
        crys_pts = [
            Vector((ca * 5.30, sa * 5.30, -3.75)),
            Vector((ca * 3.65, sa * 3.65, -5.10)),
            Vector((ca * 3.05, sa * 3.05, -6.20)),
            Vector((ca * 1.95, sa * 1.95, -7.70)),
        ]
        body_parts.append(add_loft_tube(f"Laputa_CrystalRootVein_{pi}", volucite, crys_pts, [0.16, 0.14, 0.12, 0.08], n_seg=6))

    # Carved conical underside keystone tip anchoring strictly at z = -9.50m + lower concentric brass ring!
    body_parts.append(add_prim("cone", "Laputa_BottomKeystone", stone_mid, loc=(0.0, 0.0, -8.80), radius1=0.14, radius2=1.45, depth=1.40, vertices=8, bevel_w=0.04))
    body_parts.append(add_prim("torus", "Laputa_LowerConcentricRing", brass, loc=(0.0, 0.0, -8.15), major_radius=1.88, minor_radius=0.12, major_segments=24, minor_segments=8))
    body_parts.append(add_octa_crystal("Laputa_TipCrystal", volucite, (0.0, 0.0, -9.28), 0.28, 0.28, 0.22))

    # 3. Open Colonnade Stone Sanctuary Hall (~9.6m W x 8.8m D, z = 0.00 .. 9.15m)
    #    8 Fluted Ancient-Stone Pillars framing 4 WIDE OPEN cardinal archways (>= 3.20m W x 3.60m H!)
    #    Pillar coords:
    #      Front -Y (+Z_gd): (-2.30, -4.00) and (+2.30, -4.00) -> 3.64m clear width!
    #      Rear  +Y (-Z_gd): (-2.30, +4.00) and (+2.30, +4.00) -> 3.64m clear width!
    #      Left  -X (-X_gd): (-4.40, -2.05) and (-4.40, +2.05) -> 3.14m -> use y=±2.15 -> 3.34m clear width!
    #      Right +X (+X_gd): (+4.40, -2.15) and (+4.40, +2.15) -> 3.34m clear width!
    pillar_coords = [
        ("FL", -2.30, -4.00),
        ("FR", 2.30, -4.00),
        ("BL", -2.30, 4.00),
        ("BR", 2.30, 4.00),
        ("LF", -4.40, -2.15),
        ("LB", -4.40, 2.15),
        ("RF", 4.40, -2.15),
        ("RB", 4.40, 2.15),
    ]
    for pname, px, py in pillar_coords:
        # Carved square stone plinth base (0.92 x 0.92m, z = 0.00..0.46)
        body_parts.append(add_box(f"Laputa_PillarPlinth_{pname}", stone_dk, px - 0.46, px + 0.46, py - 0.46, py + 0.46, 0.00, 0.46, bevel_w=0.03))
        body_parts.append(add_prim("torus", f"Laputa_PillarBaseBrass_{pname}", brass, loc=(px, py, 0.50), major_radius=0.39, minor_radius=0.055, major_segments=18, minor_segments=6))
        # Fluted tall ancient-stone pillar shaft (z = 0.46..3.66, radius = 0.36m)
        shaft_pts = [
            Vector((px, py, 0.46)),
            Vector((px, py, 1.40)),
            Vector((px, py, 2.60)),
            Vector((px, py, 3.66)),
        ]
        body_parts.append(add_loft_tube(f"Laputa_FlutedPillar_{pname}", stone_lt, shaft_pts, [0.38, 0.35, 0.33, 0.34], n_seg=18, flute_amp=0.075, flute_freq=9))
        # Glowing vertical Volucite rune strip inlaid on inward-facing shaft side!
        in_dir = Vector((-px, -py, 0.0)).normalized()
        rx = px + in_dir.x * 0.34
        ry = py + in_dir.y * 0.34
        ang_in = math.degrees(math.atan2(in_dir.y, in_dir.x))
        body_parts.append(add_prim("cube", f"Laputa_PillarRune_{pname}", volucite, loc=(rx, ry, 2.05), rot_deg=(0, 0, ang_in), scale=(0.06, 0.14, 1.95)))
        # Stepped brass & stone capital (z = 3.66..4.02)
        body_parts.append(add_prim("torus", f"Laputa_PillarCapBrass_{pname}", brass, loc=(px, py, 3.68), major_radius=0.38, minor_radius=0.055, major_segments=18, minor_segments=6))
        body_parts.append(add_box(f"Laputa_PillarCapStone_{pname}", stone_mid, px - 0.48, px + 0.48, py - 0.48, py + 0.48, 3.72, 4.02, bevel_w=0.025))

    # Low sculpted diagonal corner balustrade curbs linking diagonal pillar pairs (great tactical cover, NEVER blocking the 4 cardinal archways!)
    diag_pairs = [
        ("NW", (-4.40, 2.15), (-2.30, 4.00)),
        ("NE", (4.40, 2.15), (2.30, 4.00)),
        ("SW", (-4.40, -2.15), (-2.30, -4.00)),
        ("SE", (4.40, -2.15), (2.30, -4.00)),
    ]
    for dname, (x0, y0), (x1, y1) in diag_pairs:
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        # Low mossy stone wall curb (h = 0.92m) + overhead entablature beam (z = 3.80..4.42m)
        body_parts.append(add_prim("cube", f"Laputa_CornerCurb_{dname}", stone_mid, loc=(mx, my, 0.46), rot_deg=(0, 0, ang), scale=(dist - 0.55, 0.44, 0.92), bevel_w=0.03))
        body_parts.append(add_prim("cube", f"Laputa_CornerCap_{dname}", brass, loc=(mx, my, 0.95), rot_deg=(0, 0, ang), scale=(dist - 0.48, 0.50, 0.08), bevel_w=0.015))
        body_parts.append(add_prim("cube", f"Laputa_DiagBeam_{dname}", stone_mid, loc=(mx, my, 4.12), rot_deg=(0, 0, ang), scale=(dist + 0.35, 0.74, 0.64), bevel_w=0.03))
        body_parts.append(add_soft_puff(f"Laputa_BeamMoss_{dname}", moss, (mx, my, 4.48), scale=(0.68, 0.56, 0.24), seed=5420 + len(body_parts), wob=0.14))

    # 4 Cardinal Archway Lintels & Sculpted Keystones (strictly z >= 3.74m so all 4 cardinal archways have >= 3.60m clear height!)
    # Front -Y (+Z_gd) & Rear +Y (-Z_gd): span x in [-2.78..+2.78]
    for sname, sy in [("Front", -4.00), ("Rear", 4.00)]:
        body_parts.append(add_box(f"Laputa_ArchLintel_{sname}", stone_mid, -2.78, 2.78, sy - 0.38, sy + 0.38, 3.80, 4.44, bevel_w=0.03))
        body_parts.append(add_box(f"Laputa_ArchBrassTrim_{sname}", brass, -2.86, 2.86, sy - 0.44, sy + 0.44, 3.74, 3.86, bevel_w=0.015))
        body_parts.append(add_box(f"Laputa_ArchKeystone_{sname}", stone_lt, -0.44, 0.44, sy - 0.48, sy + 0.48, 3.74, 4.66, bevel_w=0.025))
        body_parts.append(add_octa_crystal(f"Laputa_ArchJewel_{sname}", volucite, (0.0, sy + (-0.48 if sy < 0 else 0.48), 4.20), 0.16, 0.12, 0.28))

    # Left -X (-X_gd) & Right +X (+X_gd): span y in [-2.62..+2.62]
    for sname, sx in [("Left", -4.40), ("Right", 4.40)]:
        body_parts.append(add_box(f"Laputa_ArchLintel_{sname}", stone_mid, sx - 0.38, sx + 0.38, -2.62, 2.62, 3.80, 4.44, bevel_w=0.03))
        body_parts.append(add_box(f"Laputa_ArchBrassTrim_{sname}", brass, sx - 0.44, sx + 0.44, -2.70, 2.70, 3.74, 3.86, bevel_w=0.015))
        body_parts.append(add_box(f"Laputa_ArchKeystone_{sname}", stone_lt, sx - 0.48, sx + 0.48, -0.44, 0.44, 3.74, 4.66, bevel_w=0.025))
        body_parts.append(add_octa_crystal(f"Laputa_ArchJewel_{sname}", volucite, (sx + (-0.48 if sx < 0 else 0.48), 0.0, 4.20), 0.12, 0.16, 0.28))

    # 4. Carved Laputa Sky-Domed Roof (z = 4.40 .. 7.70m) + Brass Meridian Ribs + Volucite Sky Finial Spire (peaking at z = 9.25m)!
    # Octagonal stone drum collar (z = 4.32..4.95)
    body_parts.append(add_prim("cyl", "Laputa_DomeDrum", stone_lt, loc=(0.0, 0.0, 4.64), scale=(1.04, 0.96, 1.0), radius=4.55, depth=0.66, vertices=8, bevel_w=0.04))
    body_parts.append(add_prim("torus", "Laputa_DomeBrassCollar", brass, loc=(0.0, 0.0, 4.96), scale=(1.04, 0.96, 1.0), major_radius=4.48, minor_radius=0.14, major_segments=32, minor_segments=8))

    # Hollow ribbed patina-copper & ancient-stone open-oculus sky dome (so sunlight pours onto the Sanctuary altar!)
    def dome_fn(u, v):
        ang = u * math.tau
        # v=0 at base (r=4.35, z=4.95) -> v=1 at oculus rim (r=1.18, z=7.55)
        phi = v * (math.pi * 0.43)
        r = 1.18 + (4.35 - 1.18) * math.cos(phi)
        z = 4.95 + 2.68 * (math.sin(phi) ** 0.88)
        return (math.cos(ang) * r * 1.04, math.sin(ang) * r * 0.96, z)

    body_parts.append(add_grid("Laputa_SkyDomeShell", copper_roof, 24, 8, dome_fn, thickness=0.22))
    # 8 Sweeping golden-brass meridian dome ribs + mossy vine drapes on the dome!
    for ri in range(8):
        ang = ri * math.tau / 8.0 + math.pi / 8.0
        rib_pts = []
        for s in range(7):
            v = s / 6.0
            phi = v * (math.pi * 0.43)
            r = (1.18 + (4.35 - 1.18) * math.cos(phi)) + 0.08
            z = 4.95 + 2.68 * (math.sin(phi) ** 0.88) + 0.06
            rib_pts.append(Vector((math.cos(ang) * r * 1.04, math.sin(ang) * r * 0.96, z)))
        body_parts.append(add_loft_tube(f"Laputa_DomeRib_{ri}", brass, rib_pts, [0.14, 0.13, 0.12, 0.11, 0.10, 0.09, 0.08], n_seg=6))

    # Crowning Laputa Sky-Cupola Lantern & Radiant Volucite Beacon Finial (z = 7.45..9.25m)
    body_parts.append(add_prim("torus", "Laputa_OculusRim", brass, loc=(0.0, 0.0, 7.60), major_radius=1.26, minor_radius=0.14, major_segments=24, minor_segments=8))
    for ci in range(4):
        ang = math.radians(45.0 + ci * 90.0)
        body_parts.append(add_prim("cyl", f"Laputa_CupolaStrut_{ci}", brass, loc=(math.cos(ang) * 1.02, math.sin(ang) * 1.02, 8.05), radius=0.09, depth=0.92, vertices=8))
    body_parts.append(add_prim("cone", "Laputa_CupolaCap", stone_lt, loc=(0.0, 0.0, 8.65), radius1=1.28, radius2=0.16, depth=0.52, vertices=8, bevel_w=0.02))
    body_parts.append(add_octa_crystal("Laputa_RoofSkyBeacon", volucite, (0.0, 0.0, 8.12), 0.34, 0.34, 0.56))
    body_parts.append(add_octa_crystal("Laputa_RoofFinialTip", gold_glow, (0.0, 0.0, 9.10), 0.16, 0.16, 0.24))

    # 5. Outer Perimeter Mossy Garden Pads & 8 Golden Sky-Brazier Rim Lanterns (strictly off the 4 cardinal glide paths!)
    brazier_angles = [24, 66, 114, 156, 204, 246, 294, 336]
    for bi, ang_d in enumerate(brazier_angles):
        ang = math.radians(ang_d)
        bx, by = math.cos(ang) * 10.65, math.sin(ang) * 10.65
        body_parts.extend(add_sky_brazier(f"Laputa_RimBrazier_{bi}", stone_mid, brass, gold_glow, bx, by, 0.0, scale=1.05))
    # 4 Diagonal mossy meadow cushions & Laputa sky-wildflowers on outer island quadrants (r = 8.4..10.2m)
    for qi in range(4):
        ang = math.radians(45.0 + qi * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        body_parts.append(add_soft_puff(f"Laputa_GardenMossA_{qi}", moss_lt, (ca * 9.25, sa * 9.25, 0.04), scale=(2.15, 1.45, 0.16), seed=5450 + qi, wob=0.10))
        body_parts.append(add_soft_puff(f"Laputa_GardenMossB_{qi}", moss, (ca * 10.45 - sa * 1.15, sa * 10.45 + ca * 1.15, 0.06), scale=(1.10, 0.95, 0.22), seed=5460 + qi, wob=0.14))
        for fi in (-1, 0, 1):
            fx = ca * 9.45 + (-sa) * fi * 0.72
            fy = sa * 9.45 + ca * fi * 0.72
            body_parts.append(add_prim("sphere", f"Laputa_SkyFlower_{qi}_{fi}", flower_gold, loc=(fx, fy, 0.20), radius=0.12, segments=8, ring_count=6))

    # Low carved ancient-stone rim parapet arcs along the 4 diagonal quadrants (leaving 5.2m wide cardinal glide-in openings!)
    for qi in range(4):
        for seg_off in (-14.0, 0.0, 14.0):
            ang = math.radians(45.0 + qi * 90.0 + seg_off)
            px, py = math.cos(ang) * 11.48, math.sin(ang) * 11.48
            body_parts.append(add_prim("cube", f"Laputa_RimParapet_{qi}_{int(seg_off)}", stone_mid, loc=(px, py, 0.36), rot_deg=(0, 0, math.degrees(ang) + 90.0), scale=(1.85, 0.42, 0.72), bevel_w=0.03))

    body_obj = join_parts(body_parts, "LaputaFloatingCitadelBody", pivot=(0.0, 0.0, 0.0))

    # 6. Separate cleanly pivoted LaputaLevitationCrystal at Blender (0.0, 0.0, -5.80) -> Godot (0.0, -5.80, 0.0)!
    cz_piv = -5.80
    crys_parts = [
        add_octa_crystal("LaputaLevitationCore", volucite, (0.0, 0.0, cz_piv), 1.38, 1.38, 2.10, sides=8),
        add_prim("torus", "LaputaLevitationHaloOuter", brass, loc=(0.0, 0.0, cz_piv), rot_deg=(62, 18, 0), major_radius=2.22, minor_radius=0.11, major_segments=32, minor_segments=8),
        add_prim("torus", "LaputaLevitationHaloInner", gold_glow, loc=(0.0, 0.0, cz_piv), rot_deg=(-54, -26, 0), major_radius=1.86, minor_radius=0.075, major_segments=28, minor_segments=8),
        add_prim("torus", "LaputaLevitationEqRing", brass, loc=(0.0, 0.0, cz_piv), major_radius=2.04, minor_radius=0.085, major_segments=32, minor_segments=8),
    ]
    for si in range(6):
        sa = si * math.tau / 6.0
        crys_parts.append(add_octa_crystal(
            f"LaputaOrbitShard_{si}",
            volucite if si % 2 == 0 else gold_glow,
            (math.cos(sa) * 2.02, math.sin(sa) * 2.02, cz_piv + (0.34 if si % 2 == 0 else -0.34)),
            0.22, 0.22, 0.44,
        ))
    crys_obj = join_parts(crys_parts, "LaputaLevitationCrystal", pivot=(0.0, 0.0, cz_piv))

    openings = [
        ("FrontArch_+Z_gd", -1.75, 1.75, -4.55, -3.45, 0.04, 3.62),
        ("RearArch_-Z_gd", -1.75, 1.75, 3.45, 4.55, 0.04, 3.62),
        ("LeftArch_-X_gd", -4.95, -3.85, -1.60, 1.60, 0.04, 3.62),
        ("RightArch_+X_gd", 3.85, 4.95, -1.60, 1.60, 0.04, 3.62),
        ("CenterAltarChestPad", -1.25, 1.25, -1.25, 1.25, 0.06, 3.60),
    ]
    _, bounds_gd, verify_info = export_r54_glb(
        [body_obj, crys_obj],
        "ghibli_laputa_floating_citadel.glb",
        "GhibliLaputaFloatingCitadel_AO",
        ao_size=1024,
        dist=0.95,
        openings=openings,
        expected_nodes=["LaputaFloatingCitadelBody", "LaputaLevitationCrystal"],
        preview_cfg={"cam_dist": 31.0, "cam_az_deg": -36.0, "cam_el_deg": 12.0, "target_z": -0.2},
    )
    if "--render-previews" in sys.argv:
        render_silent_preview([body_obj, crys_obj], "ghibli_laputa_floating_citadel_underside", cam_dist=29.0, cam_az_deg=-24.0, cam_el_deg=-24.0, target_z=-3.5)

    pillar_boxes_gd = []
    for pname, px, py in pillar_coords:
        pillar_boxes_gd.append({
            "name": f"pillar_{pname}",
            **bl_box_to_gd(px - 0.46, px + 0.46, py - 0.46, py + 0.46, 0.0, 4.02),
        })

    return {
        "file": "ghibli_laputa_floating_citadel.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "deck_y_gd": 0.0,
        "deck_radius": 12.0,
        "deck_cylinder_collider": {"radius": 12.0, "height": 1.0, "center_y_gd": -0.50},
        "sanctuary_bounds_gd": bl_box_to_gd(-4.80, 4.80, -4.40, 4.40, 0.0, 4.44),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.75, 1.75, -4.40, -3.60, 0.0, 3.65),
            "rear_neg_z": bl_box_to_gd(-1.75, 1.75, 3.60, 4.40, 0.0, 3.65),
            "left_neg_x": bl_box_to_gd(-4.80, -4.00, -1.60, 1.60, 0.0, 3.65),
            "right_pos_x": bl_box_to_gd(4.00, 4.80, -1.60, 1.60, 0.0, 3.65),
        },
        "pillar_boxes": pillar_boxes_gd,
        "roof_canopy_box": bl_box_to_gd(-4.85, 4.85, -4.45, 4.45, 3.80, 4.95),
        "crystal_subnode_name": "LaputaLevitationCrystal",
        "crystal_pivot_gd": bl_pt_to_gd(0.0, 0.0, cz_piv),
        "crystal_spin_axis_gd": "Y",
        "chest_local_gd": [0.0, 0.0, 0.0],
        "light_local_gd": [0.0, 3.20, 0.0],
    }


# ===========================================================================
# 2. ghibli_sky_lift_mooring_tower.glb
#    Golden Wind Sky-Lift Updraft Tower (~4.8m tall, rooted y=-0.65m)
#    Open glowing cyan-gold ring deck at y=0.45m (r=1.65m, 0 overhead polys)
#    + 2 Curved brass wind-chime pylons + pivoted spinning SkyLiftWindVane
# ===========================================================================
def build_sky_lift_mooring_tower():
    clear_scene()
    stone_dk = gmat("SkyLift_AncientSlate", (0.36, 0.39, 0.42), roughness=0.82)
    stone_lt = gmat("SkyLift_LaputaLimestone", (0.64, 0.65, 0.62), roughness=0.76)
    moss = gmat("SkyLift_EmeraldMoss", (0.28, 0.62, 0.32), roughness=0.78)
    bronze = gmat("SkyLift_DarkBronze", (0.38, 0.28, 0.16), roughness=0.38, metallic=0.68)
    brass = gmat("SkyLift_PolishedBrass", (0.94, 0.76, 0.26), roughness=0.24, metallic=0.74)
    cyan_wind = gmat("SkyLift_VoluciteWindGlow", (0.18, 0.94, 0.98), roughness=0.10, emission_srgb=(0.16, 0.94, 1.0), emission_strength=3.4)
    gold_glow = gmat("SkyLift_GoldenWindGlow", (1.0, 0.84, 0.30), roughness=0.12, emission_srgb=(1.0, 0.80, 0.24), emission_strength=3.0)
    sail_cream = gmat("SkyLift_VaneCanvas", (0.98, 0.93, 0.80), roughness=0.58)

    body_parts = []

    # 1. Stepped Grounded Mossy-Stone Pedestal rooted at z = -0.65m .. 0.45m
    body_parts.append(add_prim("cyl", "SkyLift_BasePlinth", stone_dk, loc=(0.0, 0.0, -0.24), radius=2.55, depth=0.82, vertices=12, bevel_w=0.05))
    body_parts.append(add_prim("cyl", "SkyLift_MidStep", stone_lt, loc=(0.0, 0.0, 0.24), radius=2.08, depth=0.36, vertices=16, bevel_w=0.04))
    # Open circular glowing cyan-gold wind elevator ring deck strictly at z = 0.45m (r = 1.65m)!
    body_parts.append(add_prim("torus", "SkyLift_OuterBrassRing", brass, loc=(0.0, 0.0, 0.43), major_radius=1.65, minor_radius=0.095, major_segments=32, minor_segments=8))
    body_parts.append(add_prim("cyl", "SkyLift_WindDeckPlate", stone_dk, loc=(0.0, 0.0, 0.415), radius=1.58, depth=0.065, vertices=28))
    body_parts.append(add_prim("cyl", "SkyLift_CyanUpdraftDisc", cyan_wind, loc=(0.0, 0.0, 0.432), radius=1.42, depth=0.040, vertices=28))
    body_parts.append(add_prim("torus", "SkyLift_InnerGoldRing", gold_glow, loc=(0.0, 0.0, 0.450), major_radius=0.92, minor_radius=0.045, major_segments=24, minor_segments=6))
    body_parts.append(add_prim("torus", "SkyLift_CenterRuneRing", brass, loc=(0.0, 0.0, 0.450), major_radius=0.44, minor_radius=0.036, major_segments=20, minor_segments=6))
    # 4 flush golden directional compass spokes across the updraft deck
    for k in range(4):
        body_parts.append(add_prim("cube", f"SkyLift_DeckSpoke_{k}", brass, loc=(0.0, 0.0, 0.448), rot_deg=(0, 0, k * 45.0), scale=(3.08, 0.07, 0.018)))

    # Mossy tufts hugging outer base stone (well clear of deck!)
    for mi, ang_d in enumerate([35, 145, 215, 325]):
        a = math.radians(ang_d)
        body_parts.append(add_soft_puff(f"SkyLift_BaseMoss_{mi}", moss, (math.cos(a) * 2.25, math.sin(a) * 2.25, 0.08), scale=(0.56, 0.48, 0.24), seed=5470 + mi, wob=0.14))

    # 2. Twin Sweeping Curved Brass Wind-Chime Pylons flanking Left (-X) & Right (+X)
    #    Positioned at x = ±2.05..2.35 so the central r <= 1.55m vertical launch shaft has ZERO overhead polys!
    for sgn, sname in [(-1.0, "L"), (1.0, "R")]:
        # Grounded stone-and-bronze pylon foot pier
        body_parts.append(add_prim("cyl", f"SkyLift_PylonFoot_{sname}", stone_lt, loc=(sgn * 2.15, 0.0, 0.20), radius=0.46, depth=1.70, vertices=8, bevel_w=0.03))
        body_parts.append(add_prim("torus", f"SkyLift_PylonCollar_{sname}", brass, loc=(sgn * 2.15, 0.0, 1.06), major_radius=0.44, minor_radius=0.07, major_segments=16, minor_segments=6))
        # Sweeping curved brass pylon spine rising cleanly to z = 4.68m (curving slightly outward then gracefully upright!)
        pylon_pts = [
            Vector((sgn * 2.15, 0.0, 1.02)),
            Vector((sgn * 2.38, 0.0, 2.05)),
            Vector((sgn * 2.32, 0.0, 3.15)),
            Vector((sgn * 2.06, 0.0, 4.15)),
            Vector((sgn * 1.88, 0.0, 4.65)),
        ]
        body_parts.append(add_loft_tube(f"SkyLift_PylonCurve_{sname}", bronze, pylon_pts, [0.30, 0.24, 0.19, 0.14, 0.09], n_seg=10))
        # Glowing cyan wind-channel stripe running up the inner curve of each pylon!
        glow_pts = [
            Vector((sgn * 1.94, 0.0, 1.25)),
            Vector((sgn * 2.16, 0.0, 2.15)),
            Vector((sgn * 2.10, 0.0, 3.15)),
            Vector((sgn * 1.88, 0.0, 4.05)),
        ]
        body_parts.append(add_loft_tube(f"SkyLift_PylonCyanStrip_{sname}", cyan_wind, glow_pts, [0.065, 0.06, 0.055, 0.04], n_seg=6))
        # Crowning golden crescent bracket & crystal lantern tip at z = 4.78m!
        body_parts.append(add_prim("torus", f"SkyLift_PylonCrown_{sname}", brass, loc=(sgn * 1.88, 0.0, 4.58), rot_deg=(0, sgn * 16, 0), major_radius=0.22, minor_radius=0.045, major_segments=16, minor_segments=6))
        body_parts.append(add_octa_crystal(f"SkyLift_PylonGem_{sname}", gold_glow, (sgn * 1.86, 0.0, 4.74), 0.12, 0.12, 0.18))

        # Hanging Golden Brass Wind-Chime Arm extending OUTWARD (sgn * 2.35 .. 2.85) with 3 chime tubes & crescent bell!
        body_parts.append(add_prim("cyl", f"SkyLift_ChimeArm_{sname}", brass, loc=(sgn * 2.60, 0.0, 3.45), rot_deg=(0, 90, 0), radius=0.045, depth=0.72, vertices=10))
        body_parts.append(add_prim("torus", f"SkyLift_ChimeRing_{sname}", brass, loc=(sgn * 2.84, 0.0, 3.36), major_radius=0.16, minor_radius=0.025, major_segments=16, minor_segments=6))
        for ci, (cx_off, cy_off, clen) in enumerate([(-0.08, 0.09, 0.62), (0.08, 0.06, 0.78), (0.0, -0.10, 0.52)]):
            body_parts.append(add_prim(
                "cyl", f"SkyLift_ChimeTube_{sname}_{ci}", brass if ci != 1 else cyan_wind,
                loc=(sgn * 2.84 + cx_off, cy_off, 3.32 - clen * 0.5), radius=0.028, depth=clen, vertices=8,
            ))
        body_parts.append(add_octa_crystal(f"SkyLift_ChimeWeight_{sname}", gold_glow, (sgn * 2.84, 0.0, 2.36), 0.07, 0.07, 0.14))

    # 3. Rear Ornate Brass & Stone Mooring Mast at +Y (y = +2.25m, well outside r=1.65m deck!) holding SkyLiftWindVane!
    mast_y = 2.25
    body_parts.append(add_prim("cyl", "SkyLift_RearPier", stone_lt, loc=(0.0, mast_y, 0.65), radius=0.52, depth=2.60, vertices=8, bevel_w=0.03))
    body_parts.append(add_prim("cyl", "SkyLift_RearBrassMast", bronze, loc=(0.0, mast_y, 2.85), radius=0.16, depth=2.30, vertices=12))
    body_parts.append(add_prim("torus", "SkyLift_RearMastCollarA", brass, loc=(0.0, mast_y, 2.02), major_radius=0.42, minor_radius=0.07, major_segments=18, minor_segments=6))
    body_parts.append(add_prim("torus", "SkyLift_RearMastCollarB", brass, loc=(0.0, mast_y, 3.85), major_radius=0.24, minor_radius=0.055, major_segments=16, minor_segments=6))
    body_parts.append(add_octa_crystal("SkyLift_RearBeacon", cyan_wind, (0.0, mast_y - 0.36, 2.55), 0.14, 0.10, 0.32))
    # Rear spindle post rising smoothly into SkyLiftWindVane pivot at (0.0, 2.25, 4.25)
    body_parts.append(add_prim("cyl", "SkyLift_VaneSpindle", brass, loc=(0.0, mast_y, 4.10), radius=0.065, depth=0.60, vertices=12))

    body_obj = join_parts(body_parts, "SkyLiftMooringTowerBody", pivot=(0.0, 0.0, 0.0))

    # 4. Separate cleanly pivoted SkyLiftWindVane at Blender (0.0, 2.25, 4.25) -> Godot (0.0, 4.25, -2.25)
    #    Spins cleanly around vertical Y axis in Godot (rotate_y)! Outer radius = 0.78m -> y >= 1.47m (100% outside launch shaft!).
    vane_piv = (0.0, mast_y, 4.25)
    vx, vy, vz = vane_piv
    vane_parts = [
        add_prim("cyl", "SkyLift_VaneHub", brass, loc=(vx, vy, vz), radius=0.14, depth=0.34, vertices=14),
        add_octa_crystal("SkyLift_VaneCrown", gold_glow, (vx, vy, vz + 0.36), 0.13, 0.13, 0.22),
        add_prim("torus", "SkyLift_VaneRing", brass, loc=(vx, vy, vz), major_radius=0.68, minor_radius=0.032, major_segments=24, minor_segments=6),
    ]
    # 4 Sweeping Miyazaki golden-brass & cream-sail anemometer wind-vanes around the vertical spindle!
    for vi in range(4):
        ang = vi * math.pi * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        vane_parts.append(add_prim("cyl", f"SkyLift_VaneArm_{vi}", brass, loc=(vx + ca * 0.36, vy + sa * 0.36, vz), rot_deg=(0, 90, math.degrees(ang)), radius=0.032, depth=0.72, vertices=8))
        # Curved brass scoop / mini sail blade at arm tip (r = 0.72m)
        vane_parts.append(add_prim("cube", f"SkyLift_VaneSail_{vi}", sail_cream, loc=(vx + ca * 0.68, vy + sa * 0.68, vz + 0.04), rot_deg=(18, 0, math.degrees(ang) + 22.0), scale=(0.06, 0.34, 0.42), bevel_w=0.01))
        vane_parts.append(add_prim("sphere", f"SkyLift_VaneCup_{vi}", cyan_wind if vi % 2 == 0 else brass, loc=(vx + ca * 0.76, vy + sa * 0.76, vz + 0.02), radius=0.10, segments=10, ring_count=6))
    vane_obj = join_parts(vane_parts, "SkyLiftWindVane", pivot=vane_piv)

    openings = [
        ("SkyLiftUpdraftShaft", -1.35, 1.35, -1.35, 1.35, 0.50, 5.50),
    ]
    _, bounds_gd, verify_info = export_r54_glb(
        [body_obj, vane_obj],
        "ghibli_sky_lift_mooring_tower.glb",
        "GhibliSkyLiftMooringTower_AO",
        ao_size=1024,
        dist=0.58,
        openings=openings,
        expected_nodes=["SkyLiftMooringTowerBody", "SkyLiftWindVane"],
        preview_cfg={"cam_dist": 10.5, "cam_az_deg": -32.0, "cam_el_deg": 20.0, "target_z": 2.2},
    )

    return {
        "file": "ghibli_sky_lift_mooring_tower.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "deck_surface_y_gd": 0.45,
        "deck_center_gd": [0.0, 0.45, 0.0],
        "deck_radius": 1.65,
        "base_collider_cylinder": {"radius": 2.25, "height": 1.10, "center_y_gd": -0.10},
        "pylon_colliders_gd": [
            {"name": "pylon_left", **bl_box_to_gd(-2.60, -1.70, -0.48, 0.48, -0.65, 4.75)},
            {"name": "pylon_right", **bl_box_to_gd(1.70, 2.60, -0.48, 0.48, -0.65, 4.75)},
            {"name": "rear_mast", **bl_box_to_gd(-0.55, 0.55, 1.72, 2.78, -0.65, 4.50)},
        ],
        "vane_subnode_name": "SkyLiftWindVane",
        "vane_pivot_gd": bl_pt_to_gd(*vane_piv),
        "vane_spin_axis_gd": "Y",
    }


# ===========================================================================
# 3. ghibli_enterable_windmill_house.glb
#    Enterable Sunflower Windmill Cottage (~8.0m W x 7.0m D, plinth -0.55..0.35)
#    Open Front +Z (2.50x2.80m) & Side +X (2.20x2.60m), stairs to y=3.70m balcony,
#    Red-ochre Ghibli roof + side windmill drum w/ pivoted WindmillRotorBlades!
# ===========================================================================
def build_enterable_windmill_house():
    clear_scene()
    stone = gmat("WindmillHouse_MeadowStone", (0.58, 0.56, 0.50), roughness=0.82)
    plaster = gmat("WindmillHouse_SunlitStucco", (0.98, 0.94, 0.82), roughness=0.66)
    timber = gmat("WindmillHouse_HoneyTimber", (0.45, 0.27, 0.14), roughness=0.64)
    oak_floor = gmat("WindmillHouse_WarmOak", (0.68, 0.46, 0.24), roughness=0.58)
    ochre_roof = gmat("WindmillHouse_RedOchreRoof", (0.80, 0.30, 0.18), roughness=0.54)
    canvas = gmat("WindmillHouse_SailCanvas", (0.97, 0.92, 0.78), roughness=0.62)
    sack_linen = gmat("WindmillHouse_FlourSack", (0.86, 0.78, 0.62), roughness=0.78)
    rug_teal = gmat("WindmillHouse_TealRug", (0.20, 0.52, 0.54), roughness=0.76)
    brass = gmat("WindmillHouse_WarmBrass", (0.94, 0.76, 0.26), roughness=0.26, metallic=0.72)
    leaf = gmat("WindmillHouse_SunflowerLeaf", (0.24, 0.58, 0.24), roughness=0.62)
    sun_petal = gmat("WindmillHouse_SunflowerGold", (0.99, 0.80, 0.14), roughness=0.50)
    sun_center = gmat("WindmillHouse_SunflowerCore", (0.34, 0.18, 0.08), roughness=0.74)
    win_glow = gmat("WindmillHouse_WindowGlow", (1.0, 0.88, 0.46), roughness=0.14, emission_srgb=(1.0, 0.84, 0.36), emission_strength=2.3)

    body_parts = []

    # 1. Grounded Stone Plinth (-0.55..0.35) + Interior Warm Oak Floor (top at z=0.35)
    body_parts.append(add_box("WM_BasePlinth", stone, -4.25, 4.25, -3.75, 3.75, -0.55, 0.31, bevel_w=0.03))
    body_parts.append(add_box("WM_OakFloor", oak_floor, -3.96, 3.96, -3.46, 3.46, 0.30, 0.35, bevel_w=0.008))
    # Entry stone steps at Front (-Y_bl -> +Z_gd) & Side (+X_bl -> +X_gd)
    body_parts.append(add_box("WM_StepFront", stone, -1.62, 1.62, -4.40, -3.75, -0.55, 0.18, bevel_w=0.02))
    body_parts.append(add_box("WM_StepSide", stone, 4.25, 4.90, -1.45, 1.45, -0.55, 0.18, bevel_w=0.02))
    # Exterior -X staircase ground landing pad & step
    body_parts.append(add_box("WM_StairBotPad", stone, -5.45, -4.00, 3.10, 4.00, -0.55, 0.35, bevel_w=0.02))
    body_parts.append(add_box("WM_StairBotStep", stone, -5.45, -4.00, 4.00, 4.65, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Cottage Walls (8.00m W x 7.00m D, thickness=0.36m, z=0.35..3.40)
    # Front -Y wall (+Z_gd): open wide door x in [-1.25..+1.25] (2.50m W), z in [0.35..3.15] (2.80m H)
    body_parts.append(add_box("WM_WallFrontL", plaster, -4.00, -1.25, -3.50, -3.14, 0.35, 3.40))
    body_parts.append(add_box("WM_WallFrontR", plaster, 1.25, 4.00, -3.50, -3.14, 0.35, 3.40))
    body_parts.append(add_box("WM_WallFrontLintel", plaster, -1.25, 1.25, -3.50, -3.14, 3.15, 3.40))
    body_parts.append(add_box("WM_FrontJambL", timber, -1.43, -1.25, -3.56, -3.08, 0.35, 3.24))
    body_parts.append(add_box("WM_FrontJambR", timber, 1.25, 1.43, -3.56, -3.08, 0.35, 3.24))
    body_parts.append(add_box("WM_FrontHeader", timber, -1.52, 1.52, -3.58, -3.06, 3.15, 3.34))

    # Side +X wall (+X_gd): open wide door y in [-1.10..+1.10] (2.20m W), z in [0.35..2.95] (2.60m H)
    body_parts.append(add_box("WM_WallRightF", plaster, 3.64, 4.00, -3.50, -1.10, 0.35, 3.40))
    body_parts.append(add_box("WM_WallRightB", plaster, 3.64, 4.00, 1.10, 3.50, 0.35, 3.40))
    body_parts.append(add_box("WM_WallRightLintel", plaster, 3.64, 4.00, -1.10, 1.10, 2.95, 3.40))
    body_parts.append(add_box("WM_SideJambF", timber, 3.58, 4.06, -1.26, -1.10, 0.35, 3.08))
    body_parts.append(add_box("WM_SideJambB", timber, 3.58, 4.06, 1.10, 1.26, 0.35, 3.08))
    body_parts.append(add_box("WM_SideHeader", timber, 3.56, 4.08, -1.34, 1.34, 2.95, 3.14))

    # Solid Back +Y wall (-Z_gd) & Solid Left -X wall (-X_gd)
    body_parts.append(add_box("WM_WallBack", plaster, -4.00, 4.00, 3.14, 3.50, 0.35, 3.40))
    body_parts.append(add_box("WM_WallLeft", plaster, -4.00, -3.64, -3.50, 3.50, 0.35, 3.40))

    # Half-timber corner posts, stone quoins, warm cottage windows & front sunflower boxes
    for cx, cy in [(-3.94, -3.44), (3.94, -3.44), (-3.94, 3.44), (3.94, 3.44)]:
        body_parts.append(add_box(f"WM_CornerPost_{cx}_{cy}", timber, cx - 0.14, cx + 0.14, cy - 0.14, cy + 0.14, 0.35, 3.42))
        body_parts.append(add_box(f"WM_CornerStone_{cx}_{cy}", stone, cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, 0.35, 1.05))
    for wx in (-2.62, 2.62):
        body_parts.extend(add_window_frame(f"WM_FrontWin_{wx}", timber, win_glow, wx, -3.52, 2.02, 1.22, 1.10, axis="Y"))
        body_parts.append(add_box(f"WM_WinFBox_{wx}", timber, wx - 0.62, wx + 0.62, -3.82, -3.52, 1.26, 1.48))
        for fi in (-1, 0, 1):
            body_parts.extend(add_sunflower(f"WM_WinSun_{wx}_{fi}", leaf, sun_petal, sun_center, (wx + fi * 0.36, -3.72, 1.70), scale=0.85))
    body_parts.extend(add_window_frame("WM_BackWinL", timber, win_glow, -2.35, 3.52, 2.02, 1.22, 1.10, axis="Y"))
    body_parts.extend(add_window_frame("WM_BackWinC", timber, win_glow, 0.0, 3.52, 2.02, 1.35, 1.10, axis="Y"))
    body_parts.extend(add_window_frame("WM_RightWinF", timber, win_glow, 4.02, -2.30, 2.02, 1.05, 1.05, axis="X"))

    # 3. Cozy Mill Cottage Interior: Hearth Rug, Flour Sacks & Millstone Bench (-X), Country Pantry (+Y) & Lantern!
    body_parts.append(add_box("WM_RugBorder", sun_petal, -1.65, 1.85, -1.45, 1.25, 0.35, 0.365, bevel_w=0.005))
    body_parts.append(add_box("WM_RugCenter", rug_teal, -1.48, 1.68, -1.28, 1.08, 0.355, 0.374, bevel_w=0.005))
    # Wooden miller's workbench + carved stone millwheel & flour sacks tucked along solid -X wall (x in [-3.62..-2.55])
    body_parts.append(add_box("WM_MillerBench", timber, -3.56, -2.62, -1.65, 1.55, 0.35, 1.08, bevel_w=0.02))
    body_parts.append(add_box("WM_MillerTop", oak_floor, -3.62, -2.54, -1.72, 1.62, 1.08, 1.18, bevel_w=0.015))
    body_parts.append(add_prim("cyl", "WM_Millstone", stone, loc=(-3.05, -0.35, 1.30), radius=0.40, depth=0.22, vertices=18, bevel_w=0.02))
    body_parts.append(add_prim("cyl", "WM_MillstoneHub", brass, loc=(-3.05, -0.35, 1.44), radius=0.09, depth=0.12, vertices=10))
    for sy_i, (sx_s, sy_s, sz_s) in enumerate([(-3.08, 0.78, 1.44), (-2.82, 1.18, 1.42), (-3.12, 2.25, 0.72), (-2.55, 2.45, 0.68)]):
        body_parts.append(add_prim("sphere", f"WM_FlourSack_{sy_i}", sack_linen, loc=(sx_s, sy_s, sz_s), scale=(0.28, 0.24, 0.34), segments=12, ring_count=8))
    # Cozy timber country pantry cupboard against solid +Y back wall (x in [-1.25..+1.45], y in [2.35..3.14])
    body_parts.append(add_box("WM_PantryBase", timber, -1.20, 1.35, 2.40, 3.14, 0.35, 1.25, bevel_w=0.02))
    body_parts.append(add_box("WM_PantryShelf", oak_floor, -1.24, 1.39, 2.34, 3.14, 1.25, 1.34, bevel_w=0.015))
    body_parts.append(add_box("WM_PantryUpper", timber, -1.12, 1.26, 2.74, 3.14, 1.34, 2.55, bevel_w=0.015))
    body_parts.append(add_prim("cyl", "WM_HoneyJarA", sun_petal, loc=(-0.55, 2.60, 1.52), radius=0.12, depth=0.28, vertices=12))
    body_parts.append(add_prim("cyl", "WM_HoneyJarB", ochre_roof, loc=(0.45, 2.60, 1.50), radius=0.14, depth=0.24, vertices=12))
    # Ceiling timber beams & hanging warm brass lantern (z >= 2.84 -> clean headroom!)
    for rx in (-2.30, 0.0, 2.30):
        body_parts.append(add_box(f"WM_Rafter_{rx}", timber, rx - 0.10, rx + 0.10, -3.14, 3.14, 3.22, 3.40))
    body_parts.extend(add_hanging_lantern("WM_CenterLantern", brass, win_glow, 0.25, -0.15, 3.24, chain_len=0.18, radius=0.19))

    # 4. Walkable Flower-Rail Balcony Deck (z_top = 3.70m) & Porch Pillars
    body_parts.append(add_box("WM_DeckMain", oak_floor, -4.12, 4.12, -3.62, 3.62, 3.40, 3.70, bevel_w=0.02))
    body_parts.append(add_box("WM_DeckFrontBalcony", oak_floor, -5.45, 4.15, -4.95, -3.62, 3.40, 3.70, bevel_w=0.02))
    body_parts.append(add_box("WM_DeckSideLanding", oak_floor, -5.45, -4.00, -3.62, -1.90, 3.40, 3.70, bevel_w=0.02))
    # Porch timber support posts (strictly outside [-1.25..+1.25] front door!)
    for px in (-5.28, -3.86, -1.80, 1.80, 3.98):
        body_parts.append(add_box(f"WM_PorchPost_{px}", timber, px - 0.13, px + 0.13, -4.86, -4.60, -0.55, 3.42))
        body_parts.append(add_box(f"WM_PorchPlinth_{px}", stone, px - 0.20, px + 0.20, -4.93, -4.53, -0.55, 0.40))
    body_parts.append(add_box("WM_SideLandingPost", timber, -5.36, -5.12, -2.06, -1.82, -0.55, 3.42))

    # Flower-rail balcony balustrades (z = 3.70..4.60) & bursting Sunflower Flower Boxes!
    body_parts.extend(add_railing_span("WM_RailFront", timber, (-5.34, -4.84), (4.04, -4.84), 3.70, height=0.90, finial_mat=brass))
    body_parts.extend(add_railing_span("WM_RailRight", timber, (4.04, -4.84), (4.04, -2.05), 3.70, height=0.90, finial_mat=brass))
    body_parts.extend(add_railing_span("WM_RailLeftCorner", timber, (-5.34, -4.84), (-5.34, -1.90), 3.70, height=0.90, finial_mat=brass))
    for fbx in (-3.95, -1.55, 0.95, 2.95):
        body_parts.append(add_box(f"WM_BalcFBox_{fbx}", timber, fbx - 0.68, fbx + 0.68, -5.18, -4.88, 4.22, 4.48, bevel_w=0.015))
        body_parts.append(add_soft_puff(f"WM_BalcFoliage_{fbx}", leaf, (fbx, -5.03, 4.54), scale=(0.64, 0.22, 0.16), seed=5480 + int(abs(fbx * 11))))
        for fi in (-1, 0, 1):
            body_parts.extend(add_sunflower(f"WM_BalcSun_{fbx}_{fi}", leaf, sun_petal, sun_center, (fbx + fi * 0.38, -5.06, 4.78), scale=0.95))

    # 5. Exterior Timber Staircase (-X side, x in [-5.425..-4.00], climbs y=+3.10 -> y=-1.90, z=0.35 -> 3.70)
    body_parts.extend(add_stair_flight(
        "WM_ExtStair",
        oak_floor,
        timber,
        p_start=(-4.725, 3.10, 0.35),
        p_end=(-4.725, -1.90, 3.70),
        width=1.45,
        n_steps=14,
        rail_side=-1.0,
        under_base_z=None,
        rail_h=0.90,
        slab_thick=0.28,
    ))
    for sy_p, sz_top in [(1.45, 1.45), (-0.20, 2.55)]:
        body_parts.append(add_box(f"WM_StairSupport_{sy_p}", timber, -5.38, -5.16, sy_p - 0.10, sy_p + 0.10, -0.55, sz_top))

    # 6. Upper Dormer Cottage Story (x in [-3.85..+2.80], y in [-2.05..+3.35], z=3.70..5.75) + Red-Ochre Ghibli Roof!
    #    Positioned cleanly leftward so the right-side Windmill Tower Drum & WindmillRotorBlades have >= 0.50m 360° air clearance!
    body_parts.append(add_box("WM_UpperBody", plaster, -3.85, 2.80, -2.05, 3.35, 3.70, 5.75))
    for cx, cy in [(-3.80, -2.00), (2.75, -2.00), (-3.80, 3.30), (2.75, 3.30)]:
        body_parts.append(add_box(f"WM_UpPost_{cx}_{cy}", timber, cx - 0.12, cx + 0.12, cy - 0.12, cy + 0.12, 3.70, 5.78))
    # Upper loft door + warm cottage windows
    body_parts.append(add_box("WM_LoftDoorFrame", timber, -1.18, 0.18, -2.14, -2.02, 3.70, 5.56))
    body_parts.append(add_box("WM_LoftDoorPanel", oak_floor, -1.04, 0.04, -2.10, -2.02, 3.70, 5.44))
    body_parts.append(add_box("WM_LoftDoorGlass", win_glow, -0.88, -0.12, -2.15, -2.08, 4.58, 5.28, bevel_w=0.0))
    body_parts.extend(add_window_frame("WM_UpWinL", timber, win_glow, -2.55, -2.08, 4.78, 1.15, 1.05, axis="Y"))
    body_parts.extend(add_window_frame("WM_UpWinR", timber, win_glow, 1.55, -2.08, 4.78, 1.15, 1.05, axis="Y"))
    body_parts.extend(add_window_frame("WM_UpWinSideL", timber, win_glow, -3.88, 0.65, 4.78, 1.22, 1.02, axis="X"))

    # Sweeping Red-Ochre Ghibli Flared Gable Roof (centered at cx=-0.525, width=6.65 -> overhang right stops cleanly at x=+3.40!)
    body_parts.extend(add_flared_gable_roof(
        "WM_RedOchreRoof",
        mat=ochre_roof,
        trim_mat=timber,
        gable_mat=plaster,
        cx=-0.525,
        cy=0.65,
        z_eave=5.65,
        width_x=6.65,
        depth_y=5.40,
        peak_h=2.45,
        overhang_x=0.60,
        overhang_y=0.65,
        eave_flare=0.26,
        thickness=0.20,
        ridge_along="Y",
    ))

    # 7. Side Cylindrical Stone-and-Plaster Windmill Tower Drum on Rear-Right Flank (cx=+4.95, cy=+2.95)
    #    Ground radius = 1.44m -> y_min = 1.51m (strictly clear of +X doorway y in [-1.10..+1.10] & >= 0.70m rotor clearance!)
    tx, ty = 4.95, 2.95
    body_parts.append(add_prim("cone", "WM_TowerBaseStone", stone, loc=(tx, ty, 1.58), radius1=1.44, radius2=1.36, depth=4.26, vertices=20, bevel_w=0.03))
    body_parts.append(add_prim("torus", "WM_TowerBeltA", timber, loc=(tx, ty, 3.72), major_radius=1.40, minor_radius=0.085, major_segments=24, minor_segments=6))
    body_parts.append(add_prim("cone", "WM_TowerUpperPlaster", plaster, loc=(tx, ty, 6.26), radius1=1.34, radius2=1.22, depth=5.12, vertices=20, bevel_w=0.02))
    body_parts.append(add_prim("torus", "WM_TowerBeltB", timber, loc=(tx, ty, 6.24), major_radius=1.30, minor_radius=0.075, major_segments=24, minor_segments=6))
    body_parts.append(add_prim("torus", "WM_TowerEaveRing", timber, loc=(tx, ty, 8.82), major_radius=1.32, minor_radius=0.09, major_segments=24, minor_segments=6))
    # Conical red-ochre Ghibli windmill cap peaking cleanly at z = 10.55m + brass spire!
    body_parts.append(add_prim("cone", "WM_TowerConicalCap", ochre_roof, loc=(tx, ty, 9.66), radius1=1.62, radius2=0.10, depth=1.74, vertices=20, bevel_w=0.02))
    body_parts.append(add_prim("sphere", "WM_TowerFinial", brass, loc=(tx, ty, 10.58), radius=0.16, segments=12, ring_count=8))
    # Warm round tower window on +X flank + protruding front brass rotor axle sleeve at z = 8.45m!
    body_parts.extend(add_window_frame("WM_TowerWin", timber, win_glow, tx + 1.30, ty, 5.10, 0.85, 0.95, axis="X"))
    hub_piv = (tx, ty - 1.52, 8.45)  # (4.95, 1.43, 8.45) -> Godot (4.95, 8.45, -1.43)
    body_parts.append(add_prim("cyl", "WM_RotorAxleSleeve", timber, loc=(tx, ty - 0.88, 8.45), rot_deg=(90, 0, 0), radius=0.22, depth=1.35, vertices=14))
    body_parts.append(add_prim("torus", "WM_RotorAxleCollar", brass, loc=(tx, ty - 1.38, 8.45), rot_deg=(90, 0, 0), major_radius=0.24, minor_radius=0.05, major_segments=16, minor_segments=6))

    body_obj = join_parts(body_parts, "GhibliEnterableWindmillHouseBody", pivot=(0.0, 0.0, 0.0))

    # 8. Separate cleanly pivoted WindmillRotorBlades at (4.95, 1.43, 8.45) -> Godot (4.95, 8.45, -1.43)
    #    Faces FRONT (-Y_bl -> +Z_gd), spins cleanly around Godot local Z axis (rotate_z), radius = 2.40m!
    hx, hy, hz = hub_piv
    rotor_parts = [
        add_prim("cyl", "WM_RotorHub", brass, loc=(hx, hy, hz), rot_deg=(90, 0, 0), radius=0.28, depth=0.38, vertices=16),
        add_prim("sphere", "WM_RotorNose", sun_petal, loc=(hx, hy - 0.22, hz), scale=(0.24, 0.14, 0.24), segments=14, ring_count=8),
        add_prim("sphere", "WM_RotorNoseCenter", sun_center, loc=(hx, hy - 0.30, hz), scale=(0.14, 0.08, 0.14), segments=12, ring_count=6),
    ]
    for bi in range(4):
        ang_d = 45.0 + bi * 90.0
        a = math.radians(ang_d)
        ux, uz = math.cos(a), math.sin(a)
        tx_dir, tz_dir = -uz, ux  # perpendicular in X-Z plane
        # Timber main spar extending out to r = 2.40m
        spar_len = 2.36
        sx_c = hx + ux * (spar_len * 0.5 + 0.04)
        sz_c = hz + uz * (spar_len * 0.5 + 0.04)
        rotor_parts.append(add_prim("cube", f"WM_BladeSpar_{bi}", timber, loc=(sx_c, hy - 0.02, sz_c), rot_deg=(0, -ang_d, 0), scale=(spar_len, 0.09, 0.11), bevel_w=0.012))
        # Sunlit cream canvas sail panel trailing the spar (r = 0.52 .. 2.34m, slightly canted 10 deg to catch wind!)
        sail_len = 1.80
        sc_r = 1.43
        sc_x = hx + ux * sc_r + tx_dir * 0.26
        sc_z = hz + uz * sc_r + tz_dir * 0.26
        rotor_parts.append(add_prim("cube", f"WM_BladeSail_{bi}", canvas, loc=(sc_x, hy - 0.06, sc_z), rot_deg=(10, -ang_d, 0), scale=(sail_len, 0.045, 0.56), bevel_w=0.008))
        # Warm red-ochre sail stripe & wooden cross-battens
        rotor_parts.append(add_prim("cube", f"WM_BladeTrim_{bi}", ochre_roof, loc=(sc_x, hy - 0.085, sc_z), rot_deg=(10, -ang_d, 0), scale=(sail_len * 0.94, 0.02, 0.12), bevel_w=0.004))
        for ri in (0.62, 1.15, 1.68, 2.20):
            bx = hx + ux * ri + tx_dir * 0.24
            bz = hz + uz * ri + tz_dir * 0.24
            rotor_parts.append(add_prim("cube", f"WM_BladeRib_{bi}_{ri:.1f}", timber, loc=(bx, hy - 0.03, bz), rot_deg=(0, -ang_d, 0), scale=(0.055, 0.075, 0.58), bevel_w=0.006))

    rotor_obj = join_parts(rotor_parts, "WindmillRotorBlades", pivot=hub_piv)

    openings = [
        ("FrontDoor_+Z_gd", -1.25, 1.25, -3.60, -3.05, 0.35, 3.15),
        ("SideDoor_+X_gd", 3.55, 4.10, -1.10, 1.10, 0.35, 2.95),
    ]
    _, bounds_gd, verify_info = export_r54_glb(
        [body_obj, rotor_obj],
        "ghibli_enterable_windmill_house.glb",
        "GhibliEnterableWindmillHouse_AO",
        ao_size=1024,
        dist=0.68,
        openings=openings,
        expected_nodes=["GhibliEnterableWindmillHouseBody", "WindmillRotorBlades"],
        preview_cfg={"cam_dist": 19.5, "cam_az_deg": -26.0, "cam_el_deg": 20.0, "target_z": 4.4},
    )

    return {
        "file": "ghibli_enterable_windmill_house.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.25, 4.25, -3.75, 3.75, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.25, 1.25, -3.50, -3.14, 0.35, 3.15),
            "side_pos_x": bl_box_to_gd(3.64, 4.00, -1.10, 1.10, 0.35, 2.95),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.00, -1.25, -3.50, -3.14, 0.35, 3.40)},
            {"name": "front_right", **bl_box_to_gd(1.25, 4.00, -3.50, -3.14, 0.35, 3.40)},
            {"name": "side_pos_x_front", **bl_box_to_gd(3.64, 4.00, -3.50, -1.10, 0.35, 3.40)},
            {"name": "side_pos_x_back", **bl_box_to_gd(3.64, 4.00, 1.10, 3.50, 0.35, 3.40)},
            {"name": "back_neg_z", **bl_box_to_gd(-4.00, 4.00, 3.14, 3.50, 0.35, 3.40)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.00, -3.64, -3.50, 3.50, 0.35, 3.40)},
            {"name": "upper_attic_solid", **bl_box_to_gd(-3.85, 2.80, -2.05, 3.35, 3.70, 5.75)},
            {"name": "windmill_tower_drum", **bl_box_to_gd(3.55, 6.38, 1.50, 4.40, -0.55, 8.90)},
        ],
        "deck_y": 3.70,
        "deck_boxes": [
            {"name": "front_flower_balcony", **bl_box_to_gd(-5.45, 4.15, -4.95, -2.05, 3.40, 3.70)},
            {"name": "stair_top_landing", **bl_box_to_gd(-5.45, -4.00, -3.62, -1.90, 3.40, 3.70)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.12, 4.12, -2.05, 3.62, 3.40, 3.70)},
            {"name": "stair_bot_pad", **bl_box_to_gd(-5.45, -4.00, 3.10, 4.00, -0.55, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.50, 0.0), "end": bl_pt_to_gd(0.0, -3.70, 0.35), "width": 2.45},
            {"name": "side_door_step", "start": bl_pt_to_gd(5.00, 0.0, 0.0), "end": bl_pt_to_gd(4.20, 0.0, 0.35), "width": 2.15},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(-4.725, 4.70, 0.0), "end": bl_pt_to_gd(-4.725, 3.95, 0.35), "width": 1.45},
            {
                "name": "ext_left_wooden_stair",
                "start": bl_pt_to_gd(-4.725, 3.10, 0.35),
                "end": bl_pt_to_gd(-4.725, -1.90, 3.70),
                "width": 1.45,
                "slope_deg": round(math.degrees(math.atan2(3.35, 5.00)), 1),
            },
        ],
        "rotor_subnode_name": "WindmillRotorBlades",
        "rotor_pivot_gd": bl_pt_to_gd(*hub_piv),
        "rotor_spin_axis_gd": "Z",
        "chest_local_gd": bl_pt_to_gd(0.45, -0.15, 0.36),
        "light_local_gd": bl_pt_to_gd(0.25, -0.15, 2.60),
    }


# ===========================================================================
# 4. ghibli_enterable_boathouse.glb
#    Enterable Seaside Ghibli Boathouse & Pier Loft (~8.2m W x 7.2m D)
#    Wooden stilt plinth -1.20..0.35, open Front +Z & Rear -Z archways 2.60x2.85m,
#    cozy interior pier deck & maritime lanterns, exterior stairs to y=3.65m loft!
# ===========================================================================
def build_enterable_boathouse():
    clear_scene()
    stilt_wood = gmat("Boathouse_SaltCedarPiling", (0.34, 0.25, 0.18), roughness=0.80)
    pier_plank = gmat("Boathouse_SunbleachedDeck", (0.68, 0.54, 0.36), roughness=0.64)
    clapboard_cream = gmat("Boathouse_CoastalCream", (0.96, 0.94, 0.88), roughness=0.64)
    nautical_blue = gmat("Boathouse_AdriaticBlue", (0.18, 0.42, 0.64), roughness=0.52, coat=0.16)
    slate_roof = gmat("Boathouse_HarborTealRoof", (0.16, 0.46, 0.54), roughness=0.46, coat=0.22)
    buoy_red = gmat("Boathouse_LifeBuoyRed", (0.86, 0.22, 0.18), roughness=0.48)
    boat_hull = gmat("Boathouse_DinghyTeak", (0.76, 0.44, 0.22), roughness=0.50, coat=0.20)
    rope_hemp = gmat("Boathouse_HempRope", (0.78, 0.66, 0.44), roughness=0.82)
    brass = gmat("Boathouse_MaritimeBrass", (0.94, 0.76, 0.26), roughness=0.24, metallic=0.74)
    lantern_glow = gmat("Boathouse_MaritimeLanternGlow", (1.0, 0.86, 0.46), roughness=0.14, emission_srgb=(1.0, 0.80, 0.34), emission_strength=2.8)
    win_glow = gmat("Boathouse_PortholeGlow", (0.98, 0.90, 0.56), roughness=0.14, emission_srgb=(1.0, 0.86, 0.44), emission_strength=2.4)

    parts = []

    # 1. Deep Wooden Stilt Plinth (-1.20 .. 0.35m) so it grounds cleanly over coastal shores & sloping beaches!
    # Main heavy cross-beam pier frame + walkable wooden plank pier deck (top strictly at z = 0.35m)
    parts.append(add_box("BH_PierSubFrame", stilt_wood, -4.45, 4.45, -4.05, 4.05, -0.05, 0.24, bevel_w=0.025))
    parts.append(add_box("BH_PierPlankDeck", pier_plank, -4.48, 4.48, -4.08, 4.08, 0.24, 0.35, bevel_w=0.012))
    # 16 stout round wooden stilt pilings plunging cleanly down to z = -1.20m + diagonal coastal cross-braces!
    for px in (-4.20, -1.65, 1.65, 4.20):
        for py in (-3.80, -1.30, 1.30, 3.80):
            parts.append(add_prim("cyl", f"BH_Stilt_{px}_{py}", stilt_wood, loc=(px, py, -0.45), radius=0.20, depth=1.50, vertices=10))
            parts.append(add_prim("torus", f"BH_StiltBand_{px}_{py}", brass, loc=(px, py, 0.08), major_radius=0.21, minor_radius=0.025, major_segments=12, minor_segments=6))
    # Cross-bracing timber joists tying outer stilts together (z = -0.75..-0.15)
    for py in (-3.80, 3.80):
        parts.append(add_box(f"BH_StiltBraceY_{py}", stilt_wood, -4.20, 4.20, py - 0.08, py + 0.08, -0.62, -0.42))
    for px in (-4.20, 4.20):
        parts.append(add_box(f"BH_StiltBraceX_{px}", stilt_wood, px - 0.08, px + 0.08, -3.80, 3.80, -0.62, -0.42))

    # Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) seaside wooden dock entry steps grounded down to z = -1.20m!
    parts.append(add_box("BH_StepFront", pier_plank, -1.68, 1.68, -4.75, -4.08, 0.02, 0.18, bevel_w=0.015))
    parts.append(add_box("BH_StepRear", pier_plank, -1.68, 1.68, 4.08, 4.75, 0.02, 0.18, bevel_w=0.015))
    for sx in (-1.45, 1.45):
        parts.append(add_prim("cyl", f"BH_StepStiltF_{sx}", stilt_wood, loc=(sx, -4.55, -0.55), radius=0.14, depth=1.30, vertices=8))
        parts.append(add_prim("cyl", f"BH_StepStiltB_{sx}", stilt_wood, loc=(sx, 4.55, -0.55), radius=0.14, depth=1.30, vertices=8))
    # Mooring bollards at outer pier corners
    for bx, by in [(-4.26, -3.86), (4.26, -3.86), (-4.26, 3.86), (4.26, 3.86)]:
        parts.append(add_prim("cyl", f"BH_Bollard_{bx}_{by}", stilt_wood, loc=(bx, by, 0.62), radius=0.14, depth=0.56, vertices=10, bevel_w=0.015))
        parts.append(add_prim("torus", f"BH_BollardRope_{bx}_{by}", rope_hemp, loc=(bx, by, 0.56), major_radius=0.16, minor_radius=0.036, major_segments=14, minor_segments=6))

    # Exterior +X staircase ground pier landing pad & stilt supports (x in [4.10..5.55], y in [2.65..3.65])
    parts.append(add_box("BH_StairBotPad", pier_plank, 4.10, 5.55, 2.65, 3.65, 0.15, 0.35, bevel_w=0.015))
    parts.append(add_box("BH_StairBotStep", pier_plank, 4.10, 5.55, 3.65, 4.30, 0.02, 0.18, bevel_w=0.015))
    for sx, sy in [(4.28, 3.55), (5.38, 3.55), (5.38, 2.75), (4.28, 4.15), (5.38, 4.15)]:
        parts.append(add_prim("cyl", f"BH_StairPadStilt_{sx}_{sy}", stilt_wood, loc=(sx, sy, -0.50), radius=0.14, depth=1.40, vertices=8))

    # 2. Hollow Boathouse Walls (8.20m W x 7.20m D, thickness=0.36m, z=0.35..3.35)
    # Front -Y (+Z_gd): wide open waterfront archway x in [-1.30..+1.30] (2.60m W), z in [0.35..3.20] (2.85m H)
    parts.append(add_box("BH_WallFrontL", clapboard_cream, -4.10, -1.30, -3.60, -3.24, 0.35, 3.35))
    parts.append(add_box("BH_WallFrontR", clapboard_cream, 1.30, 4.10, -3.60, -3.24, 0.35, 3.35))
    parts.append(add_box("BH_WallFrontLintel", clapboard_cream, -1.30, 1.30, -3.60, -3.24, 3.20, 3.35))
    parts.append(add_box("BH_FrontJambL", nautical_blue, -1.48, -1.30, -3.66, -3.18, 0.35, 3.28))
    parts.append(add_box("BH_FrontJambR", nautical_blue, 1.30, 1.48, -3.66, -3.18, 0.35, 3.28))
    parts.append(add_box("BH_FrontBeam", nautical_blue, -1.62, 1.62, -3.68, -3.16, 3.20, 3.38))
    parts.append(add_box("BH_FrontPlaque", brass, -0.46, 0.46, -3.72, -3.64, 3.22, 3.44, bevel_w=0.01))

    # Rear +Y (-Z_gd): matching wide open waterfront archway x in [-1.30..+1.30] (2.60m W), z in [0.35..3.20] (2.85m H)
    parts.append(add_box("BH_WallRearL", clapboard_cream, -4.10, -1.30, 3.24, 3.60, 0.35, 3.35))
    parts.append(add_box("BH_WallRearR", clapboard_cream, 1.30, 4.10, 3.24, 3.60, 0.35, 3.35))
    parts.append(add_box("BH_WallRearLintel", clapboard_cream, -1.30, 1.30, 3.24, 3.60, 3.20, 3.35))
    parts.append(add_box("BH_RearJambL", nautical_blue, -1.48, -1.30, 3.18, 3.66, 0.35, 3.28))
    parts.append(add_box("BH_RearJambR", nautical_blue, 1.30, 1.48, 3.18, 3.66, 0.35, 3.28))
    parts.append(add_box("BH_RearBeam", nautical_blue, -1.62, 1.62, 3.16, 3.68, 3.20, 3.38))

    # Solid Left -X & Right +X walls + nautical blue corner boards & wainscoting
    parts.append(add_box("BH_WallLeft", clapboard_cream, -4.10, -3.74, -3.60, 3.60, 0.35, 3.35))
    parts.append(add_box("BH_WallRight", clapboard_cream, 3.74, 4.10, -3.60, 3.60, 0.35, 3.35))
    for cx, cy in [(-4.04, -3.54), (4.04, -3.54), (-4.04, 3.54), (4.04, 3.54)]:
        parts.append(add_box(f"BH_CornerTrim_{cx}_{cy}", nautical_blue, cx - 0.14, cx + 0.14, cy - 0.14, cy + 0.14, 0.35, 3.38))
    # Nautical exterior windows & mounted crimson-white lifebuoy!
    for wx in (-2.70, 2.70):
        parts.extend(add_window_frame(f"BH_WinF_{wx}", nautical_blue, win_glow, wx, -3.62, 2.02, 1.24, 1.12, axis="Y", sill_mat=stilt_wood))
        parts.extend(add_window_frame(f"BH_WinB_{wx}", nautical_blue, win_glow, wx, 3.62, 2.02, 1.24, 1.12, axis="Y", sill_mat=stilt_wood))
    parts.extend(add_window_frame("BH_WinL1", nautical_blue, win_glow, -4.12, -1.85, 2.02, 1.20, 1.10, axis="X", sill_mat=stilt_wood))
    parts.extend(add_window_frame("BH_WinL2", nautical_blue, win_glow, -4.12, 1.85, 2.02, 1.20, 1.10, axis="X", sill_mat=stilt_wood))
    parts.append(add_prim("torus", "BH_FrontLifebuoy", buoy_red, loc=(2.70, -3.68, 1.02), rot_deg=(90, 0, 0), major_radius=0.32, minor_radius=0.085, major_segments=20, minor_segments=8))
    for k in range(4):
        ang = k * 90.0
        a = math.radians(ang)
        parts.append(add_prim("cube", f"BH_BuoyStripe_{k}", clapboard_cream, loc=(2.70 + math.cos(a) * 0.32, -3.68, 1.02 + math.sin(a) * 0.32), rot_deg=(0, -ang, 0), scale=(0.19, 0.19, 0.08)))

    # 3. Cozy Interior: Wooden Skiff Rowboat on Cradles (-X side), Coiled Ropes & Crates (+X side), 4 Maritime Lanterns!
    # Rowboat resting neatly on timber cradles along solid -X wall (x in [-3.62..-1.92], y in [-1.85..+1.85], keeping [-1.30..+1.30] open!)
    for cy_c in (-1.05, 1.05):
        parts.append(add_box(f"BH_Cradle_{cy_c}", stilt_wood, -3.45, -2.08, cy_c - 0.10, cy_c + 0.10, 0.35, 0.72))
    parts.append(add_prim("sphere", "BH_SkiffHull", boat_hull, loc=(-2.76, 0.0, 0.92), scale=(0.66, 1.78, 0.34), segments=18, ring_count=10))
    parts.append(add_prim("torus", "BH_SkiffGunwale", clapboard_cream, loc=(-2.76, 0.0, 1.08), scale=(0.64, 1.72, 0.16), major_radius=1.0, minor_radius=0.08, major_segments=24, minor_segments=8))
    parts.append(add_box("BH_SkiffThwartA", pier_plank, -3.30, -2.22, -0.58, -0.34, 0.98, 1.05))
    parts.append(add_box("BH_SkiffThwartB", pier_plank, -3.30, -2.22, 0.34, 0.58, 0.98, 1.05))
    # Twin wooden oars resting against -X wall
    for oi, oy in enumerate([-2.25, -2.52]):
        parts.append(add_prim("cyl", f"BH_OarShaft_{oi}", pier_plank, loc=(-3.58, oy, 1.38), rot_deg=(0, 8, 0), radius=0.028, depth=2.05, vertices=8))
        parts.append(add_box(f"BH_OarBlade_{oi}", nautical_blue, -3.68, -3.56, oy - 0.09, oy + 0.09, 2.08, 2.55, bevel_w=0.008))

    # Maritime supply crates & coiled mooring rope along solid +X inner wall (x in [2.78..3.68])
    parts.append(add_box("BH_CargoCrateA", pier_plank, 2.86, 3.64, -1.45, -0.58, 0.35, 1.06, bevel_w=0.02))
    parts.append(add_box("BH_CargoCrateB", boat_hull, 2.94, 3.64, -0.42, 0.38, 0.35, 0.94, bevel_w=0.02))
    parts.append(add_box("BH_CargoCrateTop", nautical_blue, 2.98, 3.58, -1.32, -0.68, 1.06, 1.56, bevel_w=0.015))
    for ri in range(3):
        parts.append(add_prim("torus", f"BH_RopeCoil_{ri}", rope_hemp, loc=(3.22, 1.15, 0.42 + ri * 0.11), major_radius=0.34 - ri * 0.03, minor_radius=0.06, major_segments=18, minor_segments=6))

    # Ceiling rafters & 4 warm hanging brass maritime lanterns (z >= 2.76 -> wide open headroom!)
    for rx in (-2.25, 0.0, 2.25):
        parts.append(add_box(f"BH_Rafter_{rx}", stilt_wood, rx - 0.10, rx + 0.10, -3.24, 3.24, 3.16, 3.35))
    for lx, ly in [(-1.80, -1.65), (1.80, -1.65), (-1.80, 1.65), (1.80, 1.65)]:
        parts.extend(add_hanging_lantern(f"BH_InnerLantern_{lx}_{ly}", brass, lantern_glow, lx, ly, 3.18, chain_len=0.14, radius=0.18, accent_mat=nautical_blue))

    # 4. Exterior Timber Staircase (+X side, x in [4.10..5.55], climbs y=+2.65 -> y=-2.35, z=0.35 -> 3.65)
    parts.extend(add_stair_flight(
        "BH_ExtStair",
        pier_plank,
        nautical_blue,
        p_start=(4.825, 2.65, 0.35),
        p_end=(4.825, -2.35, 3.65),
        width=1.45,
        n_steps=14,
        rail_side=1.0,
        under_base_z=None,
        rail_h=0.90,
        slab_thick=0.26,
    ))
    for sy_p, sz_top in [(1.15, 1.35), (-0.60, 2.45)]:
        parts.append(add_prim("cyl", f"BH_StairStilt_{sy_p}", stilt_wood, loc=(5.38, sy_p, (sz_top - 1.20) * 0.5), radius=0.14, depth=sz_top + 1.20, vertices=10))

    # 5. Walkable Seaside Lookout Loft Deck (z_top = 3.65m) & Porch Pilings
    parts.append(add_box("BH_DeckMain", pier_plank, -4.26, 4.26, -3.72, 3.72, 3.35, 3.65, bevel_w=0.02))
    parts.append(add_box("BH_DeckFrontLookout", pier_plank, -4.35, 5.55, -4.95, -3.72, 3.35, 3.65, bevel_w=0.02))
    parts.append(add_box("BH_DeckSideLanding", pier_plank, 4.10, 5.55, -3.72, -2.35, 3.35, 3.65, bevel_w=0.02))
    # Porch timber support posts grounded to z = -1.20m (strictly outside [-1.30..+1.30] front archway!)
    for px in (-4.14, -1.88, 1.88, 4.14, 5.36):
        parts.append(add_prim("cyl", f"BH_PorchPost_{px}", stilt_wood, loc=(px, -4.76, 1.08), radius=0.15, depth=4.56, vertices=10))
    parts.append(add_prim("cyl", "BH_LandingPost", stilt_wood, loc=(5.36, -2.48, 1.08), radius=0.15, depth=4.56, vertices=10))
    # Hanging porch maritime lanterns (strictly outside doorway!)
    for lx in (-2.55, 2.55):
        parts.extend(add_hanging_lantern(f"BH_PorchLantern_{lx}", brass, lantern_glow, lx, -4.54, 3.36, chain_len=0.16, radius=0.20, accent_mat=nautical_blue))

    # Seaside Lookout Loft Railings (z = 3.65..4.55) + brass spyglass & life-ring!
    parts.extend(add_railing_span("BH_RailFront", nautical_blue, (-4.24, -4.84), (5.42, -4.84), 3.65, height=0.90, finial_mat=brass))
    parts.extend(add_railing_span("BH_RailLeft", nautical_blue, (-4.24, -4.84), (-4.24, -2.05), 3.65, height=0.90, finial_mat=brass))
    parts.extend(add_railing_span("BH_RailRightCorner", nautical_blue, (5.42, -4.84), (5.42, -2.35), 3.65, height=0.90, finial_mat=brass))
    # Brass harbor spyglass mounted on front-left lookout rail!
    parts.append(add_prim("cyl", "BH_SpyglassStand", brass, loc=(-2.65, -4.74, 4.78), radius=0.04, depth=0.48, vertices=10))
    parts.append(add_prim("cone", "BH_SpyglassTube", brass, loc=(-2.65, -4.80, 5.04), rot_deg=(78, 0, -14), radius1=0.075, radius2=0.042, depth=0.68, vertices=12))

    # 6. Upper Seaside Pier Loft Cabin & Sweeping Harbor Teal-Slate Flared Ghibli Roof + Porthole & Cupola Bell!
    parts.append(add_box("BH_UpperBody", clapboard_cream, -3.72, 3.72, -2.05, 3.35, 3.65, 5.72))
    for cx, cy in [(-3.66, -2.00), (3.66, -2.00), (-3.66, 3.30), (3.66, 3.30)]:
        parts.append(add_box(f"BH_UpCorner_{cx}_{cy}", nautical_blue, cx - 0.13, cx + 0.13, cy - 0.13, cy + 0.13, 3.65, 5.75))
    # Upper loft door + twin brass portholes!
    parts.append(add_box("BH_LoftDoorFrame", nautical_blue, -0.76, 0.76, -2.14, -2.02, 3.65, 5.52))
    parts.append(add_box("BH_LoftDoorPanel", boat_hull, -0.62, 0.62, -2.10, -2.02, 3.65, 5.40))
    parts.append(add_box("BH_LoftDoorGlass", win_glow, -0.44, 0.44, -2.15, -2.08, 4.52, 5.24, bevel_w=0.0))
    for px in (-2.30, 2.30):
        parts.append(add_prim("torus", f"BH_PortholeRim_{px}", brass, loc=(px, -2.08, 4.78), rot_deg=(90, 0, 0), major_radius=0.52, minor_radius=0.075, major_segments=22, minor_segments=8))
        parts.append(add_prim("cyl", f"BH_PortholeGlass_{px}", win_glow, loc=(px, -2.07, 4.78), rot_deg=(90, 0, 0), radius=0.46, depth=0.08, vertices=20))
    parts.extend(add_window_frame("BH_UpWinBack", nautical_blue, win_glow, 0.0, 3.38, 4.76, 2.10, 1.10, axis="Y", sill_mat=stilt_wood))
    parts.extend(add_window_frame("BH_UpWinL", nautical_blue, win_glow, -3.75, 0.65, 4.76, 1.35, 1.05, axis="X", sill_mat=stilt_wood))
    parts.extend(add_window_frame("BH_UpWinR", nautical_blue, win_glow, 3.75, 0.65, 4.76, 1.35, 1.05, axis="X", sill_mat=stilt_wood))

    # Sweeping Harbor Teal-Slate Gable Roof + Rooftop Brass Bell Cupola!
    parts.extend(add_flared_gable_roof(
        "BH_HarborRoof",
        mat=slate_roof,
        trim_mat=nautical_blue,
        gable_mat=clapboard_cream,
        cx=0.0,
        cy=0.65,
        z_eave=5.62,
        width_x=7.44,
        depth_y=5.40,
        peak_h=2.38,
        overhang_x=0.72,
        overhang_y=0.68,
        eave_flare=0.26,
        thickness=0.20,
        ridge_along="Y",
    ))
    # Seaside harbor cupola lantern & brass fog-bell crowning the roof ridge!
    parts.append(add_box("BH_CupolaBase", clapboard_cream, -0.78, 0.78, -0.15, 1.45, 7.60, 8.28, bevel_w=0.02))
    for cx_c in (-0.64, 0.64):
        for cy_c in (-0.01, 1.31):
            parts.append(add_prim("cyl", f"BH_CupolaPost_{cx_c}_{cy_c}", nautical_blue, loc=(cx_c, cy_c, 8.75), radius=0.07, depth=0.98, vertices=8))
    parts.append(add_prim("cone", "BH_CupolaRoof", slate_roof, loc=(0.0, 0.65, 9.52), radius1=1.18, radius2=0.08, depth=0.72, vertices=4, rot_deg=(0, 0, 45), bevel_w=0.02))
    parts.append(add_prim("cone", "BH_HarborBell", brass, loc=(0.0, 0.65, 8.76), radius1=0.24, radius2=0.10, depth=0.34, vertices=14))
    parts.append(add_prim("sphere", "BH_CupolaFinial", brass, loc=(0.0, 0.65, 9.94), radius=0.12, segments=10, ring_count=6))

    joined = join_parts(parts, "GhibliEnterableBoathouse")
    openings = [
        ("FrontWaterfrontArch_+Z_gd", -1.30, 1.30, -3.70, -3.15, 0.35, 3.20),
        ("RearWaterfrontArch_-Z_gd", -1.30, 1.30, 3.15, 3.70, 0.35, 3.20),
    ]
    _, bounds_gd, verify_info = export_r54_glb(
        [joined],
        "ghibli_enterable_boathouse.glb",
        "GhibliEnterableBoathouse_AO",
        ao_size=1024,
        dist=0.68,
        openings=openings,
        preview_cfg={"cam_dist": 16.5, "cam_az_deg": -34.0, "cam_el_deg": 20.0, "target_z": 3.0},
    )

    return {
        "file": "ghibli_enterable_boathouse.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.48, 4.48, -4.08, 4.08, -1.20, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.30, 1.30, -3.60, -3.24, 0.35, 3.20),
            "rear_neg_z": bl_box_to_gd(-1.30, 1.30, 3.24, 3.60, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.10, -1.30, -3.60, -3.24, 0.35, 3.35)},
            {"name": "front_right", **bl_box_to_gd(1.30, 4.10, -3.60, -3.24, 0.35, 3.35)},
            {"name": "rear_left", **bl_box_to_gd(-4.10, -1.30, 3.24, 3.60, 0.35, 3.35)},
            {"name": "rear_right", **bl_box_to_gd(1.30, 4.10, 3.24, 3.60, 0.35, 3.35)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.10, -3.74, -3.60, 3.60, 0.35, 3.35)},
            {"name": "right_pos_x", **bl_box_to_gd(3.74, 4.10, -3.60, 3.60, 0.35, 3.35)},
            {"name": "upper_loft_cabin", **bl_box_to_gd(-3.72, 3.72, -2.05, 3.35, 3.65, 5.72)},
        ],
        "deck_y": 3.65,
        "deck_boxes": [
            {"name": "front_lookout_loft", **bl_box_to_gd(-4.35, 5.55, -4.95, -2.05, 3.35, 3.65)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.10, 5.55, -3.72, -2.35, 3.35, 3.65)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.26, 4.26, -2.05, 3.72, 3.35, 3.65)},
            {"name": "stair_bot_pad", **bl_box_to_gd(4.10, 5.55, 2.65, 3.65, -1.20, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.80, 0.0), "end": bl_pt_to_gd(0.0, -4.05, 0.35), "width": 2.55},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 4.80, 0.0), "end": bl_pt_to_gd(0.0, 4.05, 0.35), "width": 2.55},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(4.825, 4.35, 0.0), "end": bl_pt_to_gd(4.825, 3.60, 0.35), "width": 1.45},
            {
                "name": "ext_right_pier_stair",
                "start": bl_pt_to_gd(4.825, 2.65, 0.35),
                "end": bl_pt_to_gd(4.825, -2.35, 3.65),
                "width": 1.45,
                "slope_deg": round(math.degrees(math.atan2(3.30, 5.00)), 1),
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.65, 0.0, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.55),
    }


# ===========================================================================
# HELPER: Stout Ghibli Barrel Hull (z = 0.00 .. h_barrel)
# ===========================================================================
def add_barrel_body(prefix, stave_mat, stave_alt_mat, hoop_mat, rivet_mat, h_barrel=0.92, r_end=0.36, r_mid=0.45, n_staves=14):
    parts = []
    # Main stout curved oak/volcanic barrel core lofted with subtle stave fluting
    pts = [
        Vector((0.0, 0.0, 0.00)),
        Vector((0.0, 0.0, h_barrel * 0.16)),
        Vector((0.0, 0.0, h_barrel * 0.50)),
        Vector((0.0, 0.0, h_barrel * 0.84)),
        Vector((0.0, 0.0, h_barrel)),
    ]
    radii = [r_end, r_end + (r_mid - r_end) * 0.64, r_mid, r_end + (r_mid - r_end) * 0.64, r_end]
    parts.append(add_loft_tube(f"{prefix}_CoreHull", stave_mat, pts, radii, n_seg=n_staves * 2, flute_amp=0.028, flute_freq=n_staves))
    # Recessed top oak lid inside raised chime rim
    parts.append(add_prim("cyl", f"{prefix}_TopLid", stave_alt_mat, loc=(0.0, 0.0, h_barrel - 0.03), radius=r_end * 0.94, depth=0.05, vertices=n_staves))
    parts.append(add_prim("torus", f"{prefix}_TopChimeRim", stave_alt_mat, loc=(0.0, 0.0, h_barrel - 0.01), major_radius=r_end * 0.96, minor_radius=0.035, major_segments=22, minor_segments=8))
    # 3 Heavy beveled metal hoops hugging the stout belly curve + decorative rivet studs!
    hoop_specs = [
        (h_barrel * 0.14, r_end + (r_mid - r_end) * 0.62, 0.042),
        (h_barrel * 0.50, r_mid + 0.005, 0.046),
        (h_barrel * 0.86, r_end + (r_mid - r_end) * 0.62, 0.042),
    ]
    for hi, (hz, hr, hthick) in enumerate(hoop_specs):
        parts.append(add_prim("torus", f"{prefix}_Hoop_{hi}", hoop_mat, loc=(0.0, 0.0, hz), scale=(1.0, 1.0, 1.35), major_radius=hr, minor_radius=hthick, major_segments=26, minor_segments=8))
        for ri in range(6):
            ra = ri * math.tau / 6.0 + hi * 0.25
            parts.append(add_prim("sphere", f"{prefix}_Rivet_{hi}_{ri}", rivet_mat, loc=(math.cos(ra) * (hr + hthick * 0.82), math.sin(ra) * (hr + hthick * 0.82), hz), radius=0.022, segments=8, ring_count=6))
    return parts


# ===========================================================================
# 5. ghibli_frost_crystal_barrel.glb
#    Explosive Frost Crystal Keg (~1.25m tall, feet strictly at y=0.0)
# ===========================================================================
def build_frost_crystal_barrel():
    clear_scene()
    oak_frost = gmat("FrostBarrel_FrostedOak", (0.44, 0.34, 0.26), roughness=0.72)
    oak_dark = gmat("FrostBarrel_CedarTrim", (0.30, 0.24, 0.20), roughness=0.76)
    silver_iron = gmat("FrostBarrel_SilverBlueIron", (0.56, 0.68, 0.80), roughness=0.30, metallic=0.72)
    bright_steel = gmat("FrostBarrel_FrostRivet", (0.78, 0.88, 0.96), roughness=0.22, metallic=0.74)
    rime_ice = gmat("FrostBarrel_RimeFrost", (0.74, 0.92, 1.0), roughness=0.26, coat=0.40)
    sapphire_glow = gmat("FrostBarrel_SapphireCrystalGlow", (0.16, 0.78, 1.0), roughness=0.08, emission_srgb=(0.14, 0.80, 1.0), emission_strength=3.4)
    cyan_core = gmat("FrostBarrel_CyanCoreGlow", (0.46, 0.96, 1.0), roughness=0.06, emission_srgb=(0.42, 0.96, 1.0), emission_strength=4.0)

    parts = add_barrel_body("FrostKeg", oak_frost, oak_dark, silver_iron, bright_steel, h_barrel=0.90, r_end=0.37, r_mid=0.45, n_staves=14)

    # Frosted rime-ice collar spilling gently around the top chime rim
    for fi in range(6):
        ang = fi * math.tau / 6.0 + 0.3
        parts.append(add_soft_puff(
            f"FrostKeg_Rime_{fi}", rime_ice,
            (math.cos(ang) * 0.34, math.sin(ang) * 0.34, 0.89),
            scale=(0.14, 0.12, 0.075), seed=5510 + fi, wob=0.14,
        ))

    # Front & Back sapphire frost-emblem badges on middle hoop so players identify it from every angle!
    for sy in (-1.0, 1.0):
        parts.append(add_prim("cyl", f"FrostKeg_BadgeRim_{int(sy)}", silver_iron, loc=(0.0, sy * 0.47, 0.45), rot_deg=(90, 0, 0), radius=0.12, depth=0.05, vertices=6))
        parts.append(add_octa_crystal(f"FrostKeg_BadgeGem_{int(sy)}", sapphire_glow, (0.0, sy * 0.50, 0.45), 0.08, 0.04, 0.11, sides=6))

    # Dramatic Cluster of Glowing Faceted Sapphire-Cyan Frost Crystals crowning cleanly up to z = 1.25m!
    parts.append(add_prim("cyl", "FrostKeg_IcePool", cyan_core, loc=(0.0, 0.0, 0.895), radius=0.31, depth=0.04, vertices=16))
    crystal_specs = [
        ("Main", (0.0, 0.0, 0.86), 0.135, 0.135, 0.24, 0.15, (0, 0, 15), cyan_core),             # top = 1.25m!
        ("SpireA", (-0.15, -0.10, 0.86), 0.095, 0.095, 0.19, 0.12, (-16, -22, 10), sapphire_glow),
        ("SpireB", (0.16, -0.08, 0.86), 0.090, 0.090, 0.20, 0.12, (-14, 24, 25), sapphire_glow),
        ("SpireC", (0.04, 0.16, 0.86), 0.100, 0.100, 0.21, 0.13, (22, 8, 40), sapphire_glow),
        ("SpireD", (-0.14, 0.13, 0.86), 0.080, 0.080, 0.15, 0.10, (18, -24, 5), cyan_core),
        ("SpireE", (0.18, 0.12, 0.86), 0.075, 0.075, 0.14, 0.09, (15, 28, 30), sapphire_glow),
    ]
    for cname, cloc, rx, ry, hb, ht, rot_d, cmat in crystal_specs:
        parts.append(add_prism_crystal(f"FrostKeg_Crys_{cname}", cmat, cloc, rx, ry, hb, ht, rot_deg=rot_d, sides=6))

    joined = join_parts(parts, "GhibliFrostCrystalBarrel")
    _, bounds_gd, verify_info = export_r54_glb(
        [joined],
        "ghibli_frost_crystal_barrel.glb",
        "GhibliFrostCrystalBarrel_AO",
        ao_size=512,
        dist=0.35,
        preview_cfg={"cam_dist": 3.0, "cam_az_deg": -32.0, "cam_el_deg": 24.0, "target_z": 0.62},
    )

    return {
        "file": "ghibli_frost_crystal_barrel.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "recommended_collision_cylinder": {"radius": 0.46, "height": 1.25, "center_y_gd": 0.625},
    }


# ===========================================================================
# 6. ghibli_ember_magma_barrel.glb
#    Explosive Ember Magma Keg (~1.25m tall, feet strictly at y=0.0)
# ===========================================================================
def build_ember_magma_barrel():
    clear_scene()
    terracotta = gmat("EmberBarrel_VolcanicTerracotta", (0.64, 0.22, 0.15), roughness=0.74)
    char_wood = gmat("EmberBarrel_CharredAsh", (0.24, 0.18, 0.17), roughness=0.80)
    char_iron = gmat("EmberBarrel_CharredIron", (0.22, 0.21, 0.24), roughness=0.38, metallic=0.70)
    brass = gmat("EmberBarrel_HazardBrass", (0.92, 0.68, 0.22), roughness=0.28, metallic=0.74)
    magma_glow = gmat("EmberBarrel_MoltenAmberGlow", (1.0, 0.36, 0.04), roughness=0.14, emission_srgb=(1.0, 0.32, 0.03), emission_strength=2.6)
    calcifer_gold = gmat("EmberBarrel_CalciferCoreGlow", (1.0, 0.66, 0.12), roughness=0.10, emission_srgb=(1.0, 0.58, 0.08), emission_strength=3.0)

    parts = add_barrel_body("EmberKeg", terracotta, char_wood, char_iron, brass, h_barrel=0.94, r_end=0.37, r_mid=0.45, n_staves=14)

    # Curved molten volcanic fissure veins hugging the exact barrel belly contour + brass flame badges!
    for ki in range(4):
        ang = math.radians(45.0 + ki * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        v_pts = [
            Vector((ca * 0.415, sa * 0.415, 0.20)),
            Vector((ca * 0.448, sa * 0.448, 0.47)),
            Vector((ca * 0.415, sa * 0.415, 0.74)),
        ]
        parts.append(add_loft_tube(f"EmberKeg_Seam_{ki}", magma_glow, v_pts, [0.016, 0.026, 0.016], n_seg=6))
    for sy in (-1.0, 1.0):
        parts.append(add_prim("cyl", f"EmberKeg_HazardRim_{int(sy)}", brass, loc=(0.0, sy * 0.47, 0.47), rot_deg=(90, 0, 0), radius=0.125, depth=0.05, vertices=8))
        parts.append(add_octa_crystal(f"EmberKeg_HazardEmber_{int(sy)}", calcifer_gold, (0.0, sy * 0.50, 0.47), 0.075, 0.04, 0.10, sides=6))

    # Top Wrought-Iron Volcanic Grate Cage (z = 0.92..1.08m) cradling glowing Calcifer amber-orange embers peaking cleanly at z = 1.25m!
    parts.append(add_prim("cyl", "EmberKeg_MoltenBed", magma_glow, loc=(0.0, 0.0, 0.935), radius=0.33, depth=0.055, vertices=18))
    parts.append(add_prim("torus", "EmberKeg_TopIronCollar", char_iron, loc=(0.0, 0.0, 0.96), major_radius=0.36, minor_radius=0.045, major_segments=22, minor_segments=8))
    parts.append(add_prim("torus", "EmberKeg_GrateUpperRim", char_iron, loc=(0.0, 0.0, 1.08), major_radius=0.32, minor_radius=0.028, major_segments=20, minor_segments=6))
    for gi in range(4):
        ang = gi * 45.0
        parts.append(add_prim("cube", f"EmberKeg_GrateBar_{gi}", char_iron, loc=(0.0, 0.0, 1.08), rot_deg=(0, 0, ang), scale=(0.64, 0.032, 0.032), bevel_w=0.004))
    for pi in range(6):
        pa = pi * math.tau / 6.0
        parts.append(add_prim("cyl", f"EmberKeg_GratePost_{pi}", char_iron, loc=(math.cos(pa) * 0.33, math.sin(pa) * 0.33, 1.02), radius=0.024, depth=0.16, vertices=8))

    # Spirited Glowing Calcifer Amber-Orange Embers & Stylized Flame Tongues rising cleanly to z = 1.25m!
    parts.append(add_soft_puff("EmberKeg_CoreFlame", calcifer_gold, (0.0, 0.0, 1.06), scale=(0.18, 0.18, 0.14), seed=5601, wob=0.12))
    parts.append(add_octa_crystal("EmberKeg_FlameTip", calcifer_gold, (0.0, 0.0, 1.15), 0.085, 0.085, 0.10, sides=6))  # peaks strictly at 1.250m!
    for ei, (ex, ey, ez, esc) in enumerate([
        (-0.15, -0.09, 1.02, (0.11, 0.10, 0.11)),
        (0.16, -0.08, 1.04, (0.11, 0.10, 0.12)),
        (0.02, 0.15, 1.03, (0.11, 0.10, 0.11)),
        (-0.12, 0.13, 1.00, (0.09, 0.09, 0.09)),
    ]):
        parts.append(add_soft_puff(f"EmberKeg_Coal_{ei}", magma_glow, (ex, ey, ez), scale=esc, seed=5610 + ei, wob=0.14))

    joined = join_parts(parts, "GhibliEmberMagmaBarrel")
    _, bounds_gd, verify_info = export_r54_glb(
        [joined],
        "ghibli_ember_magma_barrel.glb",
        "GhibliEmberMagmaBarrel_AO",
        ao_size=512,
        dist=0.35,
        preview_cfg={"cam_dist": 3.0, "cam_az_deg": -32.0, "cam_el_deg": 24.0, "target_z": 0.62},
    )

    return {
        "file": "ghibli_ember_magma_barrel.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "recommended_collision_cylinder": {"radius": 0.46, "height": 1.25, "center_y_gd": 0.625},
    }


# ===========================================================================
# 7. ghibli_training_dummy_knight.glb
#    Charming Ghibli Turnip-Head Training Dummy (~1.85m tall, base at y=0.0)
#    Matches EXACT human capsule & headshot height y >= 1.44m (head 1.44..1.85m)!
#    Faces +Z_gd (-Y_bl)!
# ===========================================================================
def build_training_dummy_knight():
    clear_scene()
    stone_base = gmat("Dummy_MeadowStoneBase", (0.54, 0.54, 0.50), roughness=0.84)
    moss = gmat("Dummy_BaseMoss", (0.30, 0.60, 0.28), roughness=0.78)
    wood_post = gmat("Dummy_CarvedOakPost", (0.44, 0.27, 0.15), roughness=0.72)
    straw = gmat("Dummy_GoldenStraw", (0.92, 0.78, 0.36), roughness=0.76)
    tunic_blue = gmat("Dummy_KnightTunicBlue", (0.22, 0.40, 0.68), roughness=0.68)
    leather = gmat("Dummy_BeltLeather", (0.32, 0.18, 0.10), roughness=0.58)
    brass = gmat("Dummy_KnightBrass", (0.94, 0.75, 0.24), roughness=0.24, metallic=0.74)
    target_red = gmat("Dummy_TargetScarlet", (0.88, 0.18, 0.16), roughness=0.46)
    target_cream = gmat("Dummy_TargetCream", (0.98, 0.95, 0.86), roughness=0.50)
    turnip_ivory = gmat("Dummy_TurnipHeadIvory", (0.98, 0.94, 0.86), roughness=0.52)
    cheek_blush = gmat("Dummy_RosyCheek", (0.96, 0.52, 0.50), roughness=0.56)
    charcoal_face = gmat("Dummy_PaintedFaceInk", (0.12, 0.11, 0.14), roughness=0.38)
    carrot_nose = gmat("Dummy_ButtonNose", (0.94, 0.48, 0.18), roughness=0.52)
    bow_red = gmat("Dummy_BowtieCrimson", (0.84, 0.18, 0.20), roughness=0.54)

    parts = []

    # 1. Round Carved Stone Base strictly grounded at z = 0.00 .. 0.16m
    parts.append(add_prim("cyl", "Dummy_StoneBaseLo", stone_base, loc=(0.0, 0.0, 0.06), radius=0.44, depth=0.12, vertices=20, bevel_w=0.02))
    parts.append(add_prim("cyl", "Dummy_StoneBaseHi", stone_base, loc=(0.0, 0.0, 0.14), radius=0.32, depth=0.08, vertices=16, bevel_w=0.015))
    parts.append(add_prim("torus", "Dummy_BaseBrassRing", brass, loc=(0.0, 0.0, 0.18), major_radius=0.12, minor_radius=0.025, major_segments=16, minor_segments=6))
    for mi, ang_d in enumerate([40, 175, 295]):
        a = math.radians(ang_d)
        parts.append(add_soft_puff(f"Dummy_BaseMoss_{mi}", moss, (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.10), scale=(0.12, 0.10, 0.06), seed=5700 + mi, wob=0.15))

    # 2. Carved Wooden Cross-Post (vertical z = 0.14..1.44m, horizontal crossbar arms at z = 1.18m)
    parts.append(add_prim("cyl", "Dummy_VertPost", wood_post, loc=(0.0, 0.0, 0.79), radius=0.068, depth=1.30, vertices=12))
    parts.append(add_prim("cyl", "Dummy_CrossArms", wood_post, loc=(0.0, 0.0, 1.18), rot_deg=(0, 90, 0), radius=0.052, depth=1.22, vertices=12, bevel_w=0.01))
    # Cute brass knight pauldrons & straw-stuffed wooden arm cuffs on crossbar!
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"Dummy_Pauldron_{int(sgn)}", brass, loc=(sgn * 0.34, 0.0, 1.22), scale=(0.14, 0.15, 0.11), segments=14, ring_count=8))
        parts.append(add_prim("cyl", f"Dummy_Sleeve_{int(sgn)}", tunic_blue, loc=(sgn * 0.44, 0.0, 1.18), rot_deg=(0, 90, 0), radius=0.082, depth=0.24, vertices=12))
        parts.append(add_prim("cone", f"Dummy_ArmStraw_{int(sgn)}", straw, loc=(sgn * 0.60, 0.0, 1.18), rot_deg=(0, sgn * 90, 0), radius1=0.095, radius2=0.03, depth=0.16, vertices=10))

    # 3. Plump Painted Straw-Stuffed Knight Tunic Torso (z = 0.56 .. 1.38m)
    parts.append(add_prim("sphere", "Dummy_TorsoCore", tunic_blue, loc=(0.0, 0.0, 0.98), scale=(0.30, 0.23, 0.38), segments=20, ring_count=14))
    parts.append(add_prim("cone", "Dummy_TunicSkirt", tunic_blue, loc=(0.0, 0.0, 0.66), radius1=0.33, radius2=0.25, depth=0.26, vertices=18, bevel_w=0.01))
    # Fluffy golden straw tufts peeking cleanly from beneath the tunic hem (z = 0.48..0.58m)
    for si in range(8):
        sa = si * math.tau / 8.0
        parts.append(add_prim("cone", f"Dummy_HemStraw_{si}", straw, loc=(math.cos(sa) * 0.24, math.sin(sa) * 0.19, 0.52), rot_deg=(math.sin(sa) * 14, -math.cos(sa) * 14, 0), radius1=0.02, radius2=0.065, depth=0.14, vertices=6))
    # Leather knight belt & gleaming brass buckle around waist (z = 0.78m)
    parts.append(add_prim("torus", "Dummy_Belt", leather, loc=(0.0, 0.0, 0.78), scale=(1.04, 0.80, 1.15), major_radius=0.275, minor_radius=0.042, major_segments=22, minor_segments=8))
    parts.append(add_box("Dummy_Buckle", brass, -0.07, 0.07, -0.27, -0.22, 0.72, 0.84, bevel_w=0.01))

    # High-Contrast Painted Red-and-Cream Chest Target Bullseye Rings on BOTH Front (-Y_bl -> +Z_gd) & Back (+Y_bl -> -Z_gd)!
    for sy in (-1.0, 1.0):
        ty = sy * 0.215
        parts.append(add_prim("cyl", f"Dummy_TargetOuterCream_{int(sy)}", target_cream, loc=(0.0, ty, 1.08), rot_deg=(90, 0, 0), radius=0.20, depth=0.045, vertices=24))
        parts.append(add_prim("cyl", f"Dummy_TargetMidRed_{int(sy)}", target_red, loc=(0.0, ty + sy * 0.012, 1.08), rot_deg=(90, 0, 0), radius=0.148, depth=0.042, vertices=24))
        parts.append(add_prim("cyl", f"Dummy_TargetInCream_{int(sy)}", target_cream, loc=(0.0, ty + sy * 0.022, 1.08), rot_deg=(90, 0, 0), radius=0.096, depth=0.040, vertices=22))
        parts.append(add_prim("cyl", f"Dummy_TargetBullseye_{int(sy)}", target_red, loc=(0.0, ty + sy * 0.030, 1.08), rot_deg=(90, 0, 0), radius=0.048, depth=0.038, vertices=18))

    # Straw neck ruff & charming Howl's Moving Castle crimson neck bowtie cleanly at z = 1.38 .. 1.435m (just below 1.44m headshot line!)
    parts.append(add_prim("torus", "Dummy_StrawCollar", straw, loc=(0.0, 0.0, 1.39), major_radius=0.135, minor_radius=0.045, major_segments=16, minor_segments=8))
    parts.append(add_prim("sphere", "Dummy_BowKnot", bow_red, loc=(0.0, -0.15, 1.39), radius=0.036, segments=10, ring_count=6))
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("cone", f"Dummy_BowWing_{int(sgn)}", bow_red, loc=(sgn * 0.065, -0.15, 1.39), rot_deg=(0, sgn * 90, 0), radius1=0.052, radius2=0.012, depth=0.10, vertices=8))

    # 4. Adorable Turnip-Head Scarecrow Head + Jaunty Brass Cap sitting CLEANLY inside z = 1.44 .. 1.85m!
    #    Head bulb: z = 1.44 .. 1.77m (center z = 1.605, rz = 0.165 -> bottom = 1.440, top = 1.770!)
    parts.append(add_prim("sphere", "Dummy_TurnipHead", turnip_ivory, loc=(0.0, 0.0, 1.605), scale=(0.175, 0.172, 0.165), segments=22, ring_count=14))
    # Cheerful painted Turnip-Head face on FRONT (-Y_bl -> +Z_gd)!
    for sgn in (-1.0, 1.0):
        # Bright cheerful eyes
        parts.append(add_prim("sphere", f"Dummy_Eye_{int(sgn)}", charcoal_face, loc=(sgn * 0.064, -0.158, 1.635), scale=(0.024, 0.016, 0.028), segments=10, ring_count=6))
        # Cute rosy cheeks
        parts.append(add_prim("sphere", f"Dummy_Cheek_{int(sgn)}", cheek_blush, loc=(sgn * 0.105, -0.138, 1.585), scale=(0.034, 0.018, 0.022), segments=10, ring_count=6))
    # Adorable little carrot/button nose
    parts.append(add_prim("cone", "Dummy_Nose", carrot_nose, loc=(0.0, -0.185, 1.595), rot_deg=(-90, 0, 0), radius1=0.026, radius2=0.008, depth=0.065, vertices=10))
    # Friendly curved smile stitches (3 tiny dots forming a cute curved grin!)
    for mx, mz in [(-0.048, 1.545), (0.0, 1.535), (0.048, 1.545)]:
        parts.append(add_prim("sphere", f"Dummy_Smile_{mx:.2f}", charcoal_face, loc=(mx, -0.158, mz), radius=0.014, segments=8, ring_count=6))

    # Jaunty Brass Knight-Bowler Cap crowning cleanly at z = 1.73 .. 1.85m!
    parts.append(add_prim("cyl", "Dummy_BrassCapBrim", brass, loc=(0.0, 0.0, 1.742), radius=0.205, depth=0.024, vertices=22, bevel_w=0.006))
    parts.append(add_prim("sphere", "Dummy_BrassCapDome", brass, loc=(0.0, 0.0, 1.752), scale=(0.145, 0.145, 0.072), segments=18, ring_count=10))
    parts.append(add_prim("torus", "Dummy_CapBand", bow_red, loc=(0.0, 0.0, 1.760), major_radius=0.146, minor_radius=0.014, major_segments=20, minor_segments=6))
    # Tiny brass finial knob peaking strictly at z = 1.850m!
    parts.append(add_prim("sphere", "Dummy_CapFinial", brass, loc=(0.0, 0.0, 1.830), radius=0.020, segments=10, ring_count=6))

    joined = join_parts(parts, "GhibliTrainingDummyKnight")
    _, bounds_gd, verify_info = export_r54_glb(
        [joined],
        "ghibli_training_dummy_knight.glb",
        "GhibliTrainingDummyKnight_AO",
        ao_size=512,
        dist=0.35,
        preview_cfg={"cam_dist": 3.8, "cam_az_deg": -24.0, "cam_el_deg": 14.0, "target_z": 0.95},
    )

    return {
        "file": "ghibli_training_dummy_knight.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "headshot_y_min_gd": 1.44,
        "headshot_y_max_gd": 1.85,
        "recommended_collision_capsule": {"radius": 0.42, "height": 1.85, "center_y_gd": 0.925},
        "recommended_collision_cylinder": {"radius": 0.42, "height": 1.85, "center_y_gd": 0.925},
    }


def main():
    only = {a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")}
    specs = {}
    builders = [
        ("citadel", build_laputa_floating_citadel),
        ("sky_lift", build_sky_lift_mooring_tower),
        ("windmill_house", build_enterable_windmill_house),
        ("boathouse", build_enterable_boathouse),
        ("frost_barrel", build_frost_crystal_barrel),
        ("ember_barrel", build_ember_magma_barrel),
        ("training_dummy", build_training_dummy_knight),
    ]
    for key, fn in builders:
        if only and key not in only:
            continue
        print(f"\n[R54_SKY] === Building {key} ===")
        specs[key] = fn()

    print("\n================ R54_GODOT_COLLIDER_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_R54_GODOT_COLLIDER_SPECS ================\n")
    print("[R54_SKY] ALL REQUESTED ROUND 54 STUDIO GHIBLI GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
