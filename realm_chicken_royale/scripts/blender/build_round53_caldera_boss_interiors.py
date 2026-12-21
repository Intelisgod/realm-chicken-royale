"""
Round 53 Studio Ghibli World, Boss #3 & Enterable Mini-POIs 3D Models Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 7 NEW .glb files into assets/models/custom/ (NEVER touching existing GLBs):
  1. ghibli_volcanic_caldera_forge.glb       — Enterable Calcifer Obsidian Caldera Hall (~8.6m W x 7.8m D, y=4.0m deck)
  2. ghibli_enterable_kiki_bakery.glb        — Enterable Kiki's Bakery & Loft (~7.8m W x 6.8m D, y=3.65m loft balcony)
  3. ghibli_enterable_bathhouse_pavilion.glb — Enterable Spirit Onsen Bathhouse Annex (~8.2m W x 7.4m D, y=3.75m veranda)
  4. ghibli_magma_colossus_boss.glb          — World Boss #3: Calcifer Magma Colossus (~5.4m tall, facing +Z_gd)
  5. ghibli_basalt_geyser_spire.glb          — Volcanic Basalt Spire & Thermal Geyser Vent (~4.6m spire, y=0.45 vent)
  6. ghibli_caldera_lantern_shrine.glb       — Regional Shrine #5: Calcifer Hearth Shrine (~5.2m, CalderaEmberCore subnode)
  7. ghibli_volcanic_ember_cedar.glb         — Volcanic Golden-Ember Cedar Tree (~6.8m tall, crimson-gold puffs + ember buds)

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python scripts/blender/build_round53_caldera_boss_interiors.py
  Optional flags:
    --only=caldera_forge  (or kiki_bakery, bathhouse, magma_boss, geyser, shrine, ember_cedar)
    --render-previews     (renders silent Cycles 3/4 preview PNGs into %TEMP%/rcr_r53_previews/)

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


def add_octa_crystal(name, mat, loc, rx, ry, rz, rot_deg=(0, 0, 0)):
    """Faceted Miyazaki double-pyramid crystal centered at loc."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    n = 6
    ring = []
    for k in range(n):
        a = k * math.tau / n
        ring.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
    for k in range(n):
        kn = (k + 1) % n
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


def add_loft_tube(name, mat, pts, radii, n_seg=12, aspect_y=1.0, closed_caps=True, flute_amp=0.0, flute_freq=5, flat_shade=False):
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


def add_pagoda_swept_roof(name, tile_mat, trim_mat, gold_mat, cx, cy, z_eave, hx, hy, peak_h, corner_lift=0.44, thickness=0.18, ridge_half_x=1.45):
    """Spirited-Away sweeping curved Japanese hip-gable pagoda roof with dramatic upturned eaves & gold ridge finials."""
    parts = []

    def roof_pt(u, v):
        sx = (u - 0.5) * 2.0  # -1..+1
        sy = (v - 0.5) * 2.0  # -1..+1
        x = cx + sx * hx
        y = cy + sy * hy
        # Hip-gable distance from top ridge segment [-ridge_half_x..+ridge_half_x] along X
        dx_r = max(0.0, abs(sx * hx) - ridge_half_x) / max(0.01, hx - ridge_half_x)
        dy_r = abs(sy)
        t = min(1.0, max(dx_r, dy_r))
        # Concave pagoda sweep + upturned eave corners
        z = z_eave + peak_h * ((1.0 - t) ** 1.48)
        corner_fac = (abs(sx) ** 2.6) * (abs(sy) ** 2.6)
        eave_curl = max(0.0, (t - 0.72) / 0.28) ** 2.0
        z += corner_lift * corner_fac + 0.14 * eave_curl
        return (x, y, z)

    parts.append(add_grid(name + "_TileShell", tile_mat, 16, 16, roof_pt, thickness=thickness))
    # Main horizontal crimson-and-gold ridge beam along X
    z_top = z_eave + peak_h + 0.10
    parts.append(add_box(f"{name}_MainRidge", trim_mat, cx - ridge_half_x - 0.22, cx + ridge_half_x + 0.22, cy - 0.16, cy + 0.16, z_top - 0.08, z_top + 0.24, bevel_w=0.02))
    parts.append(add_box(f"{name}_GoldRidgeCap", gold_mat, cx - ridge_half_x - 0.28, cx + ridge_half_x + 0.28, cy - 0.11, cy + 0.11, z_top + 0.24, z_top + 0.36, bevel_w=0.015))
    # Upturned golden shachihoko/horn ridge end finials
    for sgn in (-1.0, 1.0):
        fx = cx + sgn * (ridge_half_x + 0.24)
        parts.append(add_prim("cone", f"{name}_EndHorn_{int(sgn)}", gold_mat, loc=(fx, cy, z_top + 0.56), rot_deg=(0, sgn * 18, 0), radius1=0.16, radius2=0.03, depth=0.62, vertices=10))
    # Corner eave gold ornament bells at the 4 upturned tips
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            ex, ey, ez = roof_pt(1.0 if sx > 0 else 0.0, 1.0 if sy > 0 else 0.0)
            parts.append(add_prim("sphere", f"{name}_TipOrb_{int(sx)}_{int(sy)}", gold_mat, loc=(ex, ey, ez + 0.08), radius=0.12, segments=10, ring_count=6))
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


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.32, radius=0.20, accent_mat=None):
    parts = [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.028, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.15, radius2=0.04, depth=0.14, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.22), scale=(radius, radius, radius * 1.18), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.35), major_radius=radius * 0.80, minor_radius=0.028, major_segments=14, minor_segments=6),
    ]
    return parts


def add_volcanic_brazier(name, basalt_mat, brass_mat, flame_mat, cx, cy, z_base, scale=1.0):
    s = scale
    parts = [
        add_prim("cyl", f"{name}_Ped", basalt_mat, loc=(cx, cy, z_base + 0.36 * s), radius=0.34 * s, depth=0.72 * s, vertices=8, bevel_w=0.02),
        add_prim("torus", f"{name}_BowlRim", brass_mat, loc=(cx, cy, z_base + 0.78 * s), major_radius=0.38 * s, minor_radius=0.08 * s, major_segments=16, minor_segments=8),
        add_prim("cyl", f"{name}_Bowl", basalt_mat, loc=(cx, cy, z_base + 0.70 * s), radius=0.36 * s, depth=0.20 * s, vertices=12),
        add_soft_puff(f"{name}_FlameA", flame_mat, (cx, cy, z_base + 1.04 * s), scale=(0.28 * s, 0.28 * s, 0.42 * s), seed=int(abs(cx * 31 + cy * 17)) + 5, wob=0.12),
        add_soft_puff(f"{name}_FlameB", flame_mat, (cx + 0.08 * s, cy - 0.06 * s, z_base + 1.24 * s), scale=(0.16 * s, 0.16 * s, 0.28 * s), seed=int(abs(cx * 19 + cy * 29)) + 9, wob=0.14),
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
    """Render a quick silent OptiX GPU preview PNG into %TEMP%/rcr_r53_previews/ for visual QA."""
    prev_dir = os.path.join(tempfile.gettempdir(), "rcr_r53_previews")
    os.makedirs(prev_dir, exist_ok=True)
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=32, use_denoising=True)
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.film_transparent = False

    # Warm Ghibli twilight/sky world
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.34, 0.44, 0.56, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Warm key sun + soft sky fill
    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.92, 0.78)
    sun = bpy.data.objects.new("SunKey", sun_d)
    link_obj(sun)
    sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(-35))

    az = math.radians(cam_az_deg)
    el = math.radians(cam_el_deg)
    cx = math.sin(az) * math.cos(el) * cam_dist
    cy = -math.cos(az) * math.cos(el) * cam_dist
    cz = target_z + math.sin(el) * cam_dist

    cam_d = bpy.data.cameras.new("PrevCam")
    cam_d.lens = 36.0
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

    # Clean up camera/light so scene stays tidy
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(sun, do_unlink=True)
    return out_png


def export_r53_glb(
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
        # Note: bake_ao_and_wire_gltf automatically skips all emissive materials (Emission Strength > 0.2),
        # so keep skip_mat_keywords narrow and never include biome/asset prefix words like "magma" or "ember"!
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
        f"[R53_CALDERA] Exported {glb_name} ({size_bytes:,} bytes) | Godot AABB size={bounds_gd['size']} "
        f"y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]"
    )
    if "--render-previews" in sys.argv and preview_cfg is not None:
        render_silent_preview(objs, glb_name.replace(".glb", ""), **preview_cfg)
    return out_path, bounds_gd, verify_info


# ===========================================================================
# 1. ghibli_volcanic_caldera_forge.glb
#    Enterable Calcifer Obsidian Caldera Hall (~8.6m W x 7.8m D, y=4.0m deck)
# ===========================================================================
def build_volcanic_caldera_forge():
    clear_scene()
    obsidian = gmat("CalderaHall_ObsidianBasalt", (0.22, 0.21, 0.25), roughness=0.76)
    basalt_mid = gmat("CalderaHall_VolcanicSlate", (0.33, 0.30, 0.34), roughness=0.78)
    basalt_lt = gmat("CalderaHall_CarvedAshStone", (0.48, 0.43, 0.42), roughness=0.72)
    floor_tile = gmat("CalderaHall_PolishedBasalt", (0.28, 0.26, 0.30), roughness=0.52)
    brass = gmat("CalderaHall_WarmBrass", (0.90, 0.68, 0.24), roughness=0.28, metallic=0.72)
    iron = gmat("CalderaHall_ForgeIron", (0.24, 0.23, 0.27), roughness=0.40, metallic=0.66)
    magma_glow = gmat("CalderaHall_MagmaGlow", (1.0, 0.44, 0.10), roughness=0.14, emission_srgb=(1.0, 0.42, 0.08), emission_strength=3.2)
    flame_glow = gmat("CalderaHall_CalciferFlame", (1.0, 0.72, 0.18), roughness=0.12, emission_srgb=(1.0, 0.68, 0.14), emission_strength=3.6)
    eye_glow = gmat("CalderaHall_CalciferEye", (1.0, 0.96, 0.78), roughness=0.10, emission_srgb=(1.0, 0.96, 0.72), emission_strength=4.2)

    parts = []

    # 1. Deeply Grounded Basalt Plinth (-0.65..0.35) + Polished Volcanic Interior Floor (top at z=0.35)
    parts.append(add_box("Caldera_BasePlinth", obsidian, -4.60, 4.60, -4.20, 4.20, -0.65, 0.31, bevel_w=0.04))
    parts.append(add_box("Caldera_InteriorFloor", floor_tile, -4.26, 4.26, -3.86, 3.86, 0.30, 0.35, bevel_w=0.008))
    # Entry basalt steps at front (-Y_bl -> +Z_gd) & side (-X_bl -> -X_gd)
    parts.append(add_box("Caldera_StepFront", basalt_mid, -1.80, 1.80, -4.85, -4.20, -0.65, 0.18, bevel_w=0.025))
    parts.append(add_box("Caldera_StepSideNegX", basalt_mid, -5.25, -4.60, -1.60, 1.60, -0.65, 0.18, bevel_w=0.025))
    # Exterior +X staircase ground landing pad & approach step
    parts.append(add_box("Caldera_StairBotPad", basalt_mid, 4.30, 5.75, 3.35, 4.40, -0.65, 0.35, bevel_w=0.025))
    parts.append(add_box("Caldera_StairBotStep", obsidian, 4.30, 5.75, 4.40, 5.05, -0.65, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Walls (8.60m W x 7.80m D, thickness=0.42m, z=0.35..3.70)
    # Front -Y wall (+Z_gd): open wide arch x in [-1.40..+1.40] (2.80m W), z in [0.35..3.25] (2.90m H)
    parts.append(add_box("Caldera_WallFrontL", basalt_mid, -4.30, -1.40, -3.90, -3.48, 0.35, 3.70, bevel_w=0.025))
    parts.append(add_box("Caldera_WallFrontR", basalt_mid, 1.40, 4.30, -3.90, -3.48, 0.35, 3.70, bevel_w=0.025))
    parts.append(add_box("Caldera_WallFrontLintel", basalt_mid, -1.40, 1.40, -3.90, -3.48, 3.25, 3.70, bevel_w=0.02))
    # Front sculpted obsidian-and-brass arch trim (strictly outside [-1.40..+1.40, 0.35..3.25]!)
    parts.append(add_box("Caldera_FrontJambL", basalt_lt, -1.64, -1.40, -3.98, -3.40, 0.35, 3.40, bevel_w=0.02))
    parts.append(add_box("Caldera_FrontJambR", basalt_lt, 1.40, 1.64, -3.98, -3.40, 0.35, 3.40, bevel_w=0.02))
    parts.append(add_box("Caldera_FrontHeader", brass, -1.76, 1.76, -4.02, -3.38, 3.25, 3.48, bevel_w=0.02))
    parts.append(add_box("Caldera_FrontKeystone", magma_glow, -0.26, 0.26, -4.05, -3.92, 3.30, 3.66, bevel_w=0.015))

    # Left -X wall (-X_gd): open wide arch y in [-1.20..+1.20] (2.40m W), z in [0.35..3.15] (2.80m H)
    parts.append(add_box("Caldera_WallLeftF", basalt_mid, -4.30, -3.88, -3.90, -1.20, 0.35, 3.70, bevel_w=0.025))
    parts.append(add_box("Caldera_WallLeftB", basalt_mid, -4.30, -3.88, 1.20, 3.90, 0.35, 3.70, bevel_w=0.025))
    parts.append(add_box("Caldera_WallLeftLintel", basalt_mid, -4.30, -3.88, -1.20, 1.20, 3.15, 3.70, bevel_w=0.02))
    parts.append(add_box("Caldera_SideJambF", basalt_lt, -4.38, -3.80, -1.42, -1.20, 0.35, 3.30, bevel_w=0.02))
    parts.append(add_box("Caldera_SideJambB", basalt_lt, -4.38, -3.80, 1.20, 1.42, 0.35, 3.30, bevel_w=0.02))
    parts.append(add_box("Caldera_SideHeader", brass, -4.42, -3.78, -1.52, 1.52, 3.15, 3.38, bevel_w=0.02))
    parts.append(add_box("Caldera_SideKeystone", magma_glow, -4.45, -4.32, -0.22, 0.22, 3.20, 3.55, bevel_w=0.015))

    # Solid Back +Y wall (-Z_gd) & Solid Right +X wall (+X_gd)
    parts.append(add_box("Caldera_WallBack", basalt_mid, -4.30, 4.30, 3.48, 3.90, 0.35, 3.70, bevel_w=0.025))
    parts.append(add_box("Caldera_WallRight", basalt_mid, 3.88, 4.30, -3.90, 3.90, 0.35, 3.70, bevel_w=0.025))

    # Monumental corner basalt buttresses with vertical glowing magma rune channels & brass bands!
    for cx, cy in [(-4.26, -3.86), (4.26, -3.86), (-4.26, 3.86), (4.26, 3.86)]:
        parts.append(add_box(f"Caldera_CornerPier_{cx}_{cy}", obsidian, cx - 0.28, cx + 0.28, cy - 0.28, cy + 0.28, -0.65, 3.96, bevel_w=0.035))
        parts.append(add_box(f"Caldera_CornerBrass_{cx}_{cy}", brass, cx - 0.32, cx + 0.32, cy - 0.32, cy + 0.32, 1.85, 2.02, bevel_w=0.015))
        sx = 1.0 if cx > 0 else -1.0
        sy = 1.0 if cy > 0 else -1.0
        parts.append(add_box(f"Caldera_MagmaVein_{cx}_{cy}", magma_glow, cx + sx * 0.24, cx + sx * 0.31, cy + sy * 0.08, cy + sy * 0.20, 0.55, 3.55, bevel_w=0.008))

    # Glowing amber furnace-slit clerestory windows on solid wall faces
    for wx in (-2.85, 2.85):
        parts.extend(add_window_frame(f"Caldera_WinF_{wx}", brass, magma_glow, wx, -3.92, 2.15, 0.92, 1.35, axis="Y", sill_mat=basalt_lt))
        parts.extend(add_window_frame(f"Caldera_WinB_{wx}", brass, magma_glow, wx, 3.92, 2.15, 1.05, 1.25, axis="Y", sill_mat=basalt_lt))
    parts.extend(add_window_frame("Caldera_WinLeftF", brass, magma_glow, -4.32, -2.55, 2.15, 0.92, 1.20, axis="X", sill_mat=basalt_lt))
    parts.extend(add_window_frame("Caldera_WinLeftB", brass, magma_glow, -4.32, 2.55, 2.15, 0.92, 1.20, axis="X", sill_mat=basalt_lt))

    # 3. Interior Calcifer Magma Hearth Altar (+Y back wall), Floor Brass Mandala & Forge Anvil (+X wall)
    parts.append(add_prim("torus", "Caldera_FloorRingOuter", brass, loc=(0.0, -0.25, 0.358), major_radius=1.55, minor_radius=0.04, major_segments=28, minor_segments=8))
    parts.append(add_prim("torus", "Caldera_FloorRingInner", magma_glow, loc=(0.0, -0.25, 0.360), major_radius=1.18, minor_radius=0.025, major_segments=24, minor_segments=6))
    # Calcifer Magma Hearth Altar (tucked cleanly at y in [2.32..3.48])
    parts.append(add_box("Caldera_HearthBase", obsidian, -1.68, 1.68, 2.32, 3.48, 0.35, 0.78, bevel_w=0.03))
    parts.append(add_box("Caldera_HearthBrassTrim", brass, -1.72, 1.72, 2.28, 3.48, 0.74, 0.86, bevel_w=0.015))
    parts.append(add_box("Caldera_HearthPillarL", basalt_lt, -1.56, -0.92, 2.48, 3.48, 0.86, 2.45, bevel_w=0.025))
    parts.append(add_box("Caldera_HearthPillarR", basalt_lt, 0.92, 1.56, 2.48, 3.48, 0.86, 2.45, bevel_w=0.025))
    parts.append(add_box("Caldera_HearthBack", obsidian, -0.96, 0.96, 3.16, 3.48, 0.86, 2.45, bevel_w=0.02))
    parts.append(add_box("Caldera_HearthMantel", brass, -1.76, 1.76, 2.34, 3.48, 2.42, 2.66, bevel_w=0.02))
    parts.append(add_box("Caldera_HearthHood", obsidian, -1.25, 1.25, 2.64, 3.48, 2.66, 3.72, bevel_w=0.03))
    # Glowing magma pool + spirited Calcifer hearth flame creature inside the altar!
    parts.append(add_box("Caldera_LavaBed", magma_glow, -0.90, 0.90, 2.52, 3.16, 0.82, 0.96, bevel_w=0.015))
    parts.append(add_soft_puff("Caldera_CalciferBody", flame_glow, (0.0, 2.78, 1.38), scale=(0.48, 0.32, 0.56), seed=5301, wob=0.14))
    parts.append(add_soft_puff("Caldera_CalciferCrestL", magma_glow, (-0.34, 2.82, 1.26), scale=(0.24, 0.20, 0.38), seed=5302, wob=0.14))
    parts.append(add_soft_puff("Caldera_CalciferCrestR", magma_glow, (0.34, 2.82, 1.26), scale=(0.24, 0.20, 0.38), seed=5303, wob=0.14))
    parts.append(add_prim("sphere", "Caldera_CalciferEyeL", eye_glow, loc=(-0.15, 2.48, 1.46), radius=0.075, segments=10, ring_count=6))
    parts.append(add_prim("sphere", "Caldera_CalciferEyeR", eye_glow, loc=(0.15, 2.48, 1.46), radius=0.075, segments=10, ring_count=6))

    # Forge Anvil & Work Bench tucked along solid +X wall (x in [2.85..3.86])
    parts.append(add_box("Caldera_AnvilBlock", basalt_lt, 2.95, 3.72, -0.75, 0.55, 0.35, 0.92, bevel_w=0.02))
    parts.append(add_box("Caldera_AnvilWaist", iron, 3.12, 3.56, -0.45, 0.25, 0.92, 1.16, bevel_w=0.015))
    parts.append(add_box("Caldera_AnvilTop", iron, 3.00, 3.64, -0.62, 0.42, 1.16, 1.38, bevel_w=0.02))
    parts.append(add_prim("cone", "Caldera_AnvilHorn", iron, loc=(3.32, -0.82, 1.28), rot_deg=(90, 0, 0), radius1=0.16, radius2=0.03, depth=0.45, vertices=10))
    parts.append(add_box("Caldera_HotIngot", flame_glow, 3.20, 3.44, -0.32, 0.14, 1.38, 1.46, bevel_w=0.01))
    # Interior basalt ceiling rafters + central brass ember chandelier (z >= 3.02 -> wide open headroom!)
    for rx in (-2.40, 0.0, 2.40):
        parts.append(add_box(f"Caldera_Rafter_{rx}", obsidian, rx - 0.14, rx + 0.14, -3.48, 3.48, 3.48, 3.70))
    parts.extend(add_hanging_lantern("Caldera_CenterChandelier", brass, flame_glow, 0.0, -0.25, 3.52, chain_len=0.18, radius=0.24))

    # 4. Exterior Basalt Staircase along solid +X wall (x in [4.30..5.75], climbs y=+3.35 -> y=-2.15, z=0.35 -> 4.00)
    parts.extend(add_stair_flight(
        "Caldera_ExtStair",
        basalt_mid,
        brass,
        p_start=(5.025, 3.35, 0.35),
        p_end=(5.025, -2.15, 4.00),
        width=1.45,
        n_steps=16,
        rail_side=1.0,
        under_base_z=-0.65,
        rail_h=0.92,
    ))
    # Upper stair arrival landing at +X/-Y (x in [4.30..5.75], y in [-4.05..-2.15], z_top = 4.00) grounded cleanly!
    parts.append(add_box("Caldera_StairTopLanding", obsidian, 4.30, 5.75, -4.05, -2.15, 3.70, 4.00, bevel_w=0.025))
    parts.append(add_box("Caldera_StairLandingPierF", obsidian, 5.20, 5.72, -4.02, -3.50, -0.65, 3.72, bevel_w=0.03))
    parts.append(add_box("Caldera_StairLandingPierB", obsidian, 5.20, 5.72, -2.55, -2.05, -0.65, 3.72, bevel_w=0.03))
    parts.append(add_box("Caldera_StairLandingWallF", basalt_mid, 4.30, 5.75, -4.05, -3.77, 4.00, 4.88, bevel_w=0.02))
    parts.append(add_box("Caldera_StairLandingWallR", basalt_mid, 5.47, 5.75, -4.05, -2.15, 4.00, 4.88, bevel_w=0.02))

    # 5. Crenellated Volcanic Lookout Deck (z_top = 4.00m) + 4 Glowing Amber Braziers + Chimney!
    parts.append(add_box("Caldera_RoofDeck", obsidian, -4.45, 4.45, -4.05, 4.05, 3.70, 4.00, bevel_w=0.025))
    parts.append(add_box("Caldera_RoofCornice", brass, -4.55, 4.55, -4.15, 4.15, 3.82, 3.98, bevel_w=0.015))
    # Parapet walls around rooftop (leaving +X stair arrival gap y in [-3.75..-2.20] 100% OPEN!)
    parts.append(add_box("Caldera_ParapetF", basalt_mid, -4.45, 4.45, -4.05, -3.77, 4.00, 4.84, bevel_w=0.02))
    parts.append(add_box("Caldera_ParapetB", basalt_mid, -4.45, 4.45, 3.77, 4.05, 4.00, 4.84, bevel_w=0.02))
    parts.append(add_box("Caldera_ParapetL", basalt_mid, -4.45, -4.17, -4.05, 4.05, 4.00, 4.84, bevel_w=0.02))
    parts.append(add_box("Caldera_ParapetR_Back", basalt_mid, 4.17, 4.45, -2.18, 4.05, 4.00, 4.84, bevel_w=0.02))
    # Crenellated obsidian merlons crowning the battlements
    for mx in (-3.25, -1.65, 0.0, 1.65, 3.25):
        parts.append(add_box(f"Caldera_MerlonF_{mx}", basalt_lt, mx - 0.42, mx + 0.42, -4.08, -3.74, 4.84, 5.20, bevel_w=0.02))
        parts.append(add_box(f"Caldera_MerlonB_{mx}", basalt_lt, mx - 0.42, mx + 0.42, 3.74, 4.08, 4.84, 5.20, bevel_w=0.02))
    for my in (-2.55, -0.85, 0.85, 2.55):
        parts.append(add_box(f"Caldera_MerlonL_{my}", basalt_lt, -4.48, -4.14, my - 0.42, my + 0.42, 4.84, 5.20, bevel_w=0.02))
    for my in (-1.20, 0.55, 2.35):
        parts.append(add_box(f"Caldera_MerlonR_{my}", basalt_lt, 4.14, 4.48, my - 0.42, my + 0.42, 4.84, 5.20, bevel_w=0.02))

    # 4 Glowing Amber Volcanic Braziers on corner pedestals crowning the lookout deck!
    # (Front-right brazier sits on the outer stair-landing corner at x=5.48 so the stair-to-deck entry is 100% clear!)
    for bx, by in [(-4.20, -3.80), (5.48, -3.80), (-4.20, 3.80), (4.20, 3.80)]:
        parts.extend(add_volcanic_brazier(f"Caldera_DeckBrazier_{bx}_{by}", obsidian, brass, flame_glow, bx, by, 4.78, scale=0.95))
    # Twin welcoming amber braziers solidly bolted to front plinth flanks (well outside [-1.40..+1.40]!)
    for bx in (-2.35, 2.35):
        parts.extend(add_volcanic_brazier(f"Caldera_EntryBrazier_{bx}", obsidian, brass, magma_glow, bx, -4.08, 0.22, scale=0.82))

    # Volcanic Forge Chimney rising cleanly at rear back wall (y in [2.75..3.88], keeping lookout deck open!)
    parts.append(add_box("Caldera_ChimneyStack", obsidian, -0.92, 0.92, 2.76, 3.88, 4.00, 6.45, bevel_w=0.03))
    parts.append(add_box("Caldera_ChimneyCrown", brass, -1.08, 1.08, 2.64, 4.00, 6.38, 6.66, bevel_w=0.02))
    parts.append(add_box("Caldera_ChimneyGlowSlitF", magma_glow, -0.58, 0.58, 2.72, 2.82, 5.35, 6.15, bevel_w=0.01))
    parts.append(add_soft_puff("Caldera_ChimneyEmberTop", flame_glow, (0.0, 3.32, 6.82), scale=(0.48, 0.36, 0.34), seed=5310, wob=0.15))

    joined = join_parts(parts, "GhibliVolcanicCalderaForge")
    openings = [
        ("FrontArch_+Z_gd", -1.40, 1.40, -3.98, -3.40, 0.35, 3.25),
        ("SideArch_-X_gd", -4.38, -3.80, -1.20, 1.20, 0.35, 3.15),
        ("RoofStairGap_+X", 4.10, 4.50, -3.72, -2.22, 4.00, 5.90),
    ]
    _, bounds_gd, verify_info = export_r53_glb(
        [joined],
        "ghibli_volcanic_caldera_forge.glb",
        "GhibliVolcanicCalderaForge_AO",
        ao_size=1024,
        dist=0.70,
        openings=openings,
        preview_cfg={"cam_dist": 16.0, "cam_az_deg": -36.0, "cam_el_deg": 24.0, "target_z": 2.6},
    )

    return {
        "file": "ghibli_volcanic_caldera_forge.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.60, 4.60, -4.20, 4.20, -0.65, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.40, 1.40, -3.90, -3.48, 0.35, 3.25),
            "side_neg_x": bl_box_to_gd(-4.30, -3.88, -1.20, 1.20, 0.35, 3.15),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.30, -1.40, -3.90, -3.48, 0.35, 3.70)},
            {"name": "front_right", **bl_box_to_gd(1.40, 4.30, -3.90, -3.48, 0.35, 3.70)},
            {"name": "side_neg_x_front", **bl_box_to_gd(-4.30, -3.88, -3.90, -1.20, 0.35, 3.70)},
            {"name": "side_neg_x_back", **bl_box_to_gd(-4.30, -3.88, 1.20, 3.90, 0.35, 3.70)},
            {"name": "back_neg_z", **bl_box_to_gd(-4.30, 4.30, 3.48, 3.90, 0.35, 3.70)},
            {"name": "right_pos_x", **bl_box_to_gd(3.88, 4.30, -3.90, 3.90, 0.35, 3.70)},
            {"name": "chimney_upper", **bl_box_to_gd(-0.92, 0.92, 2.76, 3.88, 4.00, 6.45)},
        ],
        "deck_y": 4.00,
        "deck_boxes": [
            {"name": "crenellated_lookout_deck", **bl_box_to_gd(-4.45, 4.45, -4.05, 4.05, 3.70, 4.00)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.30, 5.75, -4.05, -2.15, 3.70, 4.00)},
            {"name": "stair_bot_pad", **bl_box_to_gd(4.30, 5.75, 3.35, 4.40, -0.65, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.95, 0.0), "end": bl_pt_to_gd(0.0, -4.15, 0.35), "width": 2.75},
            {"name": "side_door_step", "start": bl_pt_to_gd(-5.35, 0.0, 0.0), "end": bl_pt_to_gd(-4.55, 0.0, 0.35), "width": 2.35},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(5.025, 5.10, 0.0), "end": bl_pt_to_gd(5.025, 4.35, 0.35), "width": 1.45},
            {
                "name": "ext_right_basalt_stair",
                "start": bl_pt_to_gd(5.025, 3.35, 0.35),
                "end": bl_pt_to_gd(5.025, -2.15, 4.00),
                "width": 1.45,
                "slope_deg": round(math.degrees(math.atan2(3.65, 5.50)), 1),
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.0, -0.25, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.55, 2.55),
    }


# ===========================================================================
# 2. ghibli_enterable_kiki_bakery.glb
#    Enterable Kiki's Bakery & Loft (~7.8m W x 6.8m D, y=3.65m loft balcony)
# ===========================================================================
def build_enterable_kiki_bakery():
    clear_scene()
    stone = gmat("KikiBakery_CobbleStone", (0.60, 0.57, 0.52), roughness=0.82)
    plaster = gmat("KikiBakery_WarmCreamStucco", (0.98, 0.93, 0.82), roughness=0.66)
    timber = gmat("KikiBakery_HoneyWalnut", (0.42, 0.25, 0.14), roughness=0.64)
    oak_floor = gmat("KikiBakery_WarmOakPlanks", (0.64, 0.43, 0.24), roughness=0.58)
    terra = gmat("KikiBakery_TerracottaRoof", (0.82, 0.31, 0.20), roughness=0.56)
    brick = gmat("KikiBakery_OvenBrick", (0.68, 0.30, 0.21), roughness=0.76)
    bread = gmat("KikiBakery_GoldenCrust", (0.88, 0.58, 0.24), roughness=0.56)
    rug_blue = gmat("KikiBakery_GhibliBlueRug", (0.24, 0.48, 0.68), roughness=0.76)
    rug_cream = gmat("KikiBakery_RugTrim", (0.96, 0.90, 0.74), roughness=0.72)
    iron = gmat("KikiBakery_WroughtIron", (0.20, 0.21, 0.24), roughness=0.38, metallic=0.68)
    brass = gmat("KikiBakery_WarmBrass", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.72)
    leaf = gmat("KikiBakery_BoxGreenery", (0.20, 0.56, 0.24), roughness=0.62)
    flower_red = gmat("KikiBakery_GeraniumRed", (0.92, 0.26, 0.28), roughness=0.54)
    flower_yel = gmat("KikiBakery_ButtercupYel", (0.98, 0.82, 0.22), roughness=0.54)
    win_glow = gmat("KikiBakery_WindowGlow", (1.0, 0.88, 0.48), roughness=0.14, emission_srgb=(1.0, 0.84, 0.36), emission_strength=2.3)
    oven_glow = gmat("KikiBakery_OvenFireGlow", (1.0, 0.52, 0.14), roughness=0.14, emission_srgb=(1.0, 0.48, 0.10), emission_strength=3.4)

    parts = []

    # 1. Grounded Cobble Plinth (-0.55..0.35) + Honey-Oak Plank Floor (z_top = 0.35)
    parts.append(add_box("Bakery_BasePlinth", stone, -4.15, 4.15, -3.65, 3.65, -0.55, 0.31, bevel_w=0.03))
    parts.append(add_box("Bakery_OakFloor", oak_floor, -3.86, 3.86, -3.36, 3.36, 0.30, 0.35, bevel_w=0.008))
    # Entry steps at front (-Y_bl -> +Z_gd) and side (+X_bl -> +X_gd)
    parts.append(add_box("Bakery_StepFront", stone, -1.60, 1.60, -4.30, -3.65, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Bakery_StepSide", stone, 4.15, 4.80, -1.45, 1.45, -0.55, 0.18, bevel_w=0.02))
    # Ground pad for exterior -X staircase
    parts.append(add_box("Bakery_StairBotPad", stone, -5.35, -3.90, 3.10, 3.95, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("Bakery_StairBotStep", stone, -5.35, -3.90, 3.95, 4.60, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Walls (7.80m W x 6.80m D, thickness=0.36m, z=0.35..3.35)
    # Front -Y wall (+Z_gd): open bakery arch x in [-1.25..+1.25] (2.50m W), z in [0.35..3.15] (2.80m H)
    parts.append(add_box("Bakery_WallFrontL", plaster, -3.90, -1.25, -3.40, -3.04, 0.35, 3.35))
    parts.append(add_box("Bakery_WallFrontR", plaster, 1.25, 3.90, -3.40, -3.04, 0.35, 3.35))
    parts.append(add_box("Bakery_WallFrontLintel", plaster, -1.25, 1.25, -3.40, -3.04, 3.15, 3.35))
    parts.append(add_box("Bakery_FrontJambL", timber, -1.43, -1.25, -3.46, -2.98, 0.35, 3.24))
    parts.append(add_box("Bakery_FrontJambR", timber, 1.25, 1.43, -3.46, -2.98, 0.35, 3.24))
    parts.append(add_box("Bakery_FrontHeader", timber, -1.52, 1.52, -3.48, -2.96, 3.15, 3.33))

    # Side +X wall (+X_gd): open door y in [-1.10..+1.10] (2.20m W), z in [0.35..2.95] (2.60m H)
    parts.append(add_box("Bakery_WallRightF", plaster, 3.54, 3.90, -3.40, -1.10, 0.35, 3.35))
    parts.append(add_box("Bakery_WallRightB", plaster, 3.54, 3.90, 1.10, 3.40, 0.35, 3.35))
    parts.append(add_box("Bakery_WallRightLintel", plaster, 3.54, 3.90, -1.10, 1.10, 2.95, 3.35))
    parts.append(add_box("Bakery_SideJambF", timber, 3.48, 3.96, -1.26, -1.10, 0.35, 3.08))
    parts.append(add_box("Bakery_SideJambB", timber, 3.48, 3.96, 1.10, 1.26, 0.35, 3.08))
    parts.append(add_box("Bakery_SideHeader", timber, 3.46, 3.98, -1.34, 1.34, 2.95, 3.14))

    # Solid Back +Y wall (-Z_gd) & Solid Left -X wall (-X_gd)
    parts.append(add_box("Bakery_WallBack", plaster, -3.90, 3.90, 3.04, 3.40, 0.35, 3.35))
    parts.append(add_box("Bakery_WallLeft", plaster, -3.90, -3.54, -3.40, 3.40, 0.35, 3.35))

    # Warm half-timber corner posts, bakery display windows & red-cream striped window awnings!
    for cx, cy in [(-3.84, -3.34), (3.84, -3.34), (-3.84, 3.34), (3.84, 3.34)]:
        parts.append(add_box(f"Bakery_CornerPost_{cx}_{cy}", timber, cx - 0.14, cx + 0.14, cy - 0.14, cy + 0.14, 0.35, 3.38))
        parts.append(add_box(f"Bakery_CornerStone_{cx}_{cy}", stone, cx - 0.18, cx + 0.18, cy - 0.18, cy + 0.18, 0.35, 1.05))
    for wx in (-2.55, 2.55):
        parts.extend(add_window_frame(f"Bakery_FrontWin_{wx}", timber, win_glow, wx, -3.42, 2.02, 1.25, 1.12, axis="Y"))
        # Flower box under bakery front display windows
        parts.append(add_box(f"Bakery_WinFBox_{wx}", timber, wx - 0.65, wx + 0.65, -3.72, -3.42, 1.26, 1.48))
        for fi in range(-2, 3):
            fmat = flower_red if fi % 2 == 0 else (flower_yel if fi == 1 else leaf)
            parts.append(add_soft_puff(f"Bakery_WinFlw_{wx}_{fi}", fmat, (wx + fi * 0.24, -3.58, 1.58), scale=(0.17, 0.15, 0.14), seed=610 + fi))
    parts.extend(add_window_frame("Bakery_BackWinL", timber, win_glow, -2.40, 3.42, 2.02, 1.18, 1.08, axis="Y"))
    parts.extend(add_window_frame("Bakery_BackWinR", timber, win_glow, 2.40, 3.42, 2.02, 1.18, 1.08, axis="Y"))
    parts.extend(add_window_frame("Bakery_RightWinF", timber, win_glow, 3.92, -2.25, 2.02, 1.05, 1.05, axis="X"))
    parts.extend(add_window_frame("Bakery_RightWinB", timber, win_glow, 3.92, 2.25, 2.02, 1.05, 1.05, axis="X"))

    # 3. Cozy Interior: Wooden Bread Counter (-X wall), Glowing Brick Hearth Oven (+Y wall), Rug & Lantern!
    parts.append(add_box("Bakery_RugBorder", rug_cream, -1.65, 1.85, -1.45, 1.25, 0.35, 0.366, bevel_w=0.005))
    parts.append(add_box("Bakery_RugBody", rug_blue, -1.48, 1.68, -1.28, 1.08, 0.355, 0.375, bevel_w=0.005))

    # Wooden Bread Counter along solid -X wall (x in [-3.54..-2.48], y in [-1.85..+1.75])
    parts.append(add_box("Bakery_CounterBody", timber, -3.44, -2.56, -1.78, 1.68, 0.35, 1.14, bevel_w=0.02))
    parts.append(add_box("Bakery_CounterTop", oak_floor, -3.52, -2.46, -1.86, 1.76, 1.14, 1.24, bevel_w=0.015))
    # Golden sourdough loaves, round boules & brass bakery bell on the counter!
    for ly in (-1.35, -0.68, 0.05, 0.72, 1.32):
        parts.append(add_prim("sphere", f"Bakery_Loaf_{ly}", bread, loc=(-2.82, ly, 1.34), scale=(0.24, 0.16, 0.12), segments=12, ring_count=8))
    parts.append(add_prim("sphere", "Bakery_ServiceBell", brass, loc=(-2.66, -0.32, 1.30), scale=(0.08, 0.08, 0.065), segments=10, ring_count=6))
    # Rear wooden bread shelf on -X wall above counter
    parts.append(add_box("Bakery_WallShelf1", oak_floor, -3.54, -3.14, -1.65, 1.55, 1.92, 2.00))
    parts.append(add_box("Bakery_WallShelf2", oak_floor, -3.54, -3.14, -1.65, 1.55, 2.48, 2.56))
    for ly in (-1.15, -0.35, 0.45, 1.15):
        parts.append(add_prim("sphere", f"Bakery_ShelfLoaf_{ly}", bread, loc=(-3.32, ly, 2.10), scale=(0.15, 0.22, 0.11), segments=10, ring_count=6))

    # Glowing Brick Hearth Bread Oven against solid +Y back wall (x in [-1.32..+1.32], y in [1.98..3.04])
    parts.append(add_box("Bakery_OvenPlinth", brick, -1.32, 1.32, 1.98, 3.04, 0.35, 1.05, bevel_w=0.025))
    parts.append(add_box("Bakery_OvenStoneSlab", stone, -1.40, 1.40, 1.90, 3.04, 1.05, 1.18, bevel_w=0.02))
    parts.append(add_prim("sphere", "Bakery_OvenDome", brick, loc=(0.0, 2.52, 1.38), scale=(1.18, 0.62, 0.96), segments=18, ring_count=12))
    parts.append(add_box("Bakery_OvenCheekL", brick, -0.82, -0.46, 1.94, 2.52, 1.18, 1.98, bevel_w=0.02))
    parts.append(add_box("Bakery_OvenCheekR", brick, 0.46, 0.82, 1.94, 2.52, 1.18, 1.98, bevel_w=0.02))
    parts.append(add_box("Bakery_OvenArchTop", brick, -0.86, 0.86, 1.94, 2.52, 1.88, 2.16, bevel_w=0.02))
    parts.append(add_box("Bakery_OvenFlue", brick, -0.58, 0.58, 2.30, 3.04, 2.15, 3.38, bevel_w=0.02))
    # Glowing baking fire embers inside the oven mouth!
    parts.append(add_soft_puff("Bakery_OvenFireA", oven_glow, (0.0, 2.28, 1.42), scale=(0.38, 0.24, 0.34), seed=620))
    parts.append(add_soft_puff("Bakery_OvenFireB", oven_glow, (-0.22, 2.30, 1.34), scale=(0.22, 0.18, 0.24), seed=621))
    # Wooden baker's peel leaning beside oven
    parts.append(add_prim("cyl", "Bakery_PeelHandle", oak_floor, loc=(1.55, 2.74, 1.25), rot_deg=(-8, 12, 0), radius=0.032, depth=1.85, vertices=8))
    parts.append(add_box("Bakery_PeelPaddle", oak_floor, 1.36, 1.68, 2.66, 2.74, 1.96, 2.34, bevel_w=0.01))

    # Ceiling beams & hanging warm brass bakery lantern (z >= 2.78 -> clean headroom!)
    for rx in (-2.25, 0.0, 2.25):
        parts.append(add_box(f"Bakery_Rafter_{rx}", timber, rx - 0.10, rx + 0.10, -3.04, 3.04, 3.16, 3.35))
    parts.extend(add_hanging_lantern("Bakery_CenterLantern", brass, win_glow, 0.20, -0.15, 3.18, chain_len=0.18, radius=0.19))

    # 4. Walkable Flower-Box Loft Balcony Deck (z_top = 3.65m) & Porch Pillars
    parts.append(add_box("Bakery_DeckMain", oak_floor, -4.02, 4.02, -3.52, 3.52, 3.35, 3.65, bevel_w=0.02))
    parts.append(add_box("Bakery_DeckFrontBalcony", oak_floor, -5.35, 4.05, -4.85, -3.52, 3.35, 3.65, bevel_w=0.02))
    parts.append(add_box("Bakery_DeckSideLanding", oak_floor, -5.35, -3.90, -3.52, -1.90, 3.35, 3.65, bevel_w=0.02))
    # Porch timber support posts (strictly outside [-1.25..+1.25] front arch!)
    for px in (-5.18, -3.76, -1.78, 1.78, 3.88):
        parts.append(add_box(f"Bakery_PorchPost_{px}", timber, px - 0.13, px + 0.13, -4.76, -4.50, -0.55, 3.38))
        parts.append(add_box(f"Bakery_PorchPlinth_{px}", stone, px - 0.20, px + 0.20, -4.83, -4.43, -0.55, 0.40))
    parts.append(add_box("Bakery_SideLandingPost", timber, -5.28, -5.04, -2.06, -1.82, -0.55, 3.38))

    # Loft balcony railings (z=3.65..4.55) + abundant Ghibli flower-boxes!
    parts.extend(add_railing_span("Bakery_RailFront", timber, (-5.24, -4.74), (3.94, -4.74), 3.65, height=0.90))
    parts.extend(add_railing_span("Bakery_RailRight", timber, (3.94, -4.74), (3.94, -1.95), 3.65, height=0.90))
    parts.extend(add_railing_span("Bakery_RailLeftCorner", timber, (-5.24, -4.74), (-5.24, -1.90), 3.65, height=0.90))
    # Hanging flower-boxes along the front loft balcony rail!
    for fbx in (-3.85, -1.45, 1.05, 2.95):
        parts.append(add_box(f"Bakery_BalcFBox_{fbx}", timber, fbx - 0.65, fbx + 0.65, -5.06, -4.78, 4.18, 4.44, bevel_w=0.015))
        for fi in range(-2, 3):
            fmat = flower_red if fi % 2 == 0 else (flower_yel if (fi + int(fbx)) % 3 == 0 else leaf)
            parts.append(add_soft_puff(f"Bakery_BalcFlw_{fbx}_{fi}", fmat, (fbx + fi * 0.24, -4.92, 4.54), scale=(0.18, 0.16, 0.15), seed=640 + fi + int(abs(fbx * 7))))

    # Iconic Kiki's Bakery Wrought-Iron Hanging Pretzel Sign on front-right porch post (+X, well outside doorway!)
    parts.append(add_box("Bakery_SignArm", iron, 1.78, 2.92, -4.68, -4.58, 2.96, 3.06, bevel_w=0.01))
    parts.append(add_prim("cyl", "Bakery_SignChainL", iron, loc=(2.20, -4.63, 2.84), radius=0.018, depth=0.26, vertices=8))
    parts.append(add_prim("cyl", "Bakery_SignChainR", iron, loc=(2.68, -4.63, 2.84), radius=0.018, depth=0.26, vertices=8))
    parts.append(add_prim("torus", "Bakery_PretzelHoop", brass, loc=(2.44, -4.63, 2.48), rot_deg=(90, 0, 0), major_radius=0.36, minor_radius=0.028, major_segments=22, minor_segments=8))
    # Golden twisted Ghibli Pretzel emblem inside the hanging brass hoop!
    parts.append(add_prim("torus", "Bakery_PretzelRing", bread, loc=(2.44, -4.63, 2.48), rot_deg=(90, 0, 0), scale=(1.05, 1.0, 0.88), major_radius=0.22, minor_radius=0.048, major_segments=20, minor_segments=8))
    parts.append(add_prim("cyl", "Bakery_PretzelTwistA", bread, loc=(2.44, -4.63, 2.47), rot_deg=(0, 38, 0), radius=0.042, depth=0.38, vertices=10))
    parts.append(add_prim("cyl", "Bakery_PretzelTwistB", bread, loc=(2.44, -4.63, 2.47), rot_deg=(0, -38, 0), radius=0.042, depth=0.38, vertices=10))

    # 5. Exterior Wooden Staircase (-X side, x in [-5.30..-3.90], climbs y=+3.10 -> y=-1.90, z=0.35 -> 3.65)
    parts.extend(add_stair_flight(
        "Bakery_ExtStair",
        oak_floor,
        timber,
        p_start=(-4.60, 3.10, 0.35),
        p_end=(-4.60, -1.90, 3.65),
        width=1.40,
        n_steps=14,
        rail_side=-1.0,
        under_base_z=None,
        rail_h=0.90,
        slab_thick=0.28,
    ))
    for sy_p, sz_top in [(1.45, 1.40), (-0.20, 2.50)]:
        parts.append(add_box(f"Bakery_StairSupport_{sy_p}", timber, -5.26, -5.04, sy_p - 0.10, sy_p + 0.10, -0.55, sz_top))

    # 6. Upper Attic Loft Story & Red-Terracotta Pitched Ghibli Roof w/ Brick Chimney!
    parts.append(add_box("Bakery_UpperBody", plaster, -3.70, 3.70, -1.95, 3.25, 3.65, 5.75))
    for cx, cy in [(-3.65, -1.90), (3.65, -1.90), (-3.65, 3.20), (3.65, 3.20)]:
        parts.append(add_box(f"Bakery_UpPost_{cx}_{cy}", timber, cx - 0.12, cx + 0.12, cy - 0.12, cy + 0.12, 3.65, 5.78))
    # Upper loft balcony door with perimeter timber frame & proud warm glowing window panes!
    parts.append(add_box("Bakery_LoftDoorJambL", timber, -0.78, -0.62, -2.06, -1.92, 3.65, 5.54))
    parts.append(add_box("Bakery_LoftDoorJambR", timber, 0.62, 0.78, -2.06, -1.92, 3.65, 5.54))
    parts.append(add_box("Bakery_LoftDoorTop", timber, -0.82, 0.82, -2.08, -1.92, 5.40, 5.56))
    parts.append(add_box("Bakery_LoftDoorPanel", oak_floor, -0.62, 0.62, -2.00, -1.92, 3.65, 5.40))
    parts.append(add_box("Bakery_LoftDoorGlass", win_glow, -0.44, 0.44, -2.05, -1.98, 4.54, 5.26, bevel_w=0.0))
    parts.append(add_box("Bakery_LoftDoorMullV", timber, -0.035, 0.035, -2.07, -1.97, 4.54, 5.26, bevel_w=0.005))
    parts.append(add_box("Bakery_LoftDoorMullH", timber, -0.44, 0.44, -2.07, -1.97, 4.86, 4.94, bevel_w=0.005))
    parts.extend(add_window_frame("Bakery_UpWinL", timber, win_glow, -2.30, -1.98, 4.78, 1.18, 1.05, axis="Y"))
    parts.extend(add_window_frame("Bakery_UpWinR", timber, win_glow, 2.30, -1.98, 4.78, 1.18, 1.05, axis="Y"))
    parts.extend(add_window_frame("Bakery_UpWinSideL", timber, win_glow, -3.72, 0.65, 4.78, 1.25, 1.02, axis="X"))
    parts.extend(add_window_frame("Bakery_UpWinSideR", timber, win_glow, 3.72, 0.65, 4.78, 1.25, 1.02, axis="X"))

    parts.extend(add_flared_gable_roof(
        "Bakery_Roof",
        mat=terra,
        trim_mat=timber,
        gable_mat=plaster,
        cx=0.0,
        cy=0.65,
        z_eave=5.65,
        width_x=7.40,
        depth_y=5.20,
        peak_h=2.45,
        overhang_x=0.72,
        overhang_y=0.68,
        eave_flare=0.26,
        thickness=0.20,
        ridge_along="Y",
    ))
    # Brick bakery chimney rising cleanly from the bread oven + clay pots
    parts.append(add_box("Bakery_ChimneyShaft", brick, -0.62, 0.62, 2.25, 3.18, 5.30, 8.45, bevel_w=0.03))
    parts.append(add_box("Bakery_ChimneyCap", stone, -0.74, 0.74, 2.13, 3.30, 8.38, 8.62, bevel_w=0.02))
    parts.append(add_prim("cyl", "Bakery_ChimneyPotL", terra, loc=(-0.25, 2.72, 8.84), radius=0.15, depth=0.45, vertices=12))
    parts.append(add_prim("cyl", "Bakery_ChimneyPotR", terra, loc=(0.25, 2.72, 8.84), radius=0.15, depth=0.45, vertices=12))

    joined = join_parts(parts, "GhibliEnterableKikiBakery")
    openings = [
        ("FrontBakeryArch_+Z_gd", -1.25, 1.25, -3.50, -2.95, 0.35, 3.15),
        ("SideDoor_+X_gd", 3.45, 4.00, -1.10, 1.10, 0.35, 2.95),
    ]
    _, bounds_gd, verify_info = export_r53_glb(
        [joined],
        "ghibli_enterable_kiki_bakery.glb",
        "GhibliEnterableKikiBakery_AO",
        ao_size=1024,
        dist=0.68,
        openings=openings,
        preview_cfg={"cam_dist": 15.5, "cam_az_deg": -34.0, "cam_el_deg": 22.0, "target_z": 3.0},
    )

    return {
        "file": "ghibli_enterable_kiki_bakery.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.15, 4.15, -3.65, 3.65, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.25, 1.25, -3.40, -3.04, 0.35, 3.15),
            "side_pos_x": bl_box_to_gd(3.54, 3.90, -1.10, 1.10, 0.35, 2.95),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-3.90, -1.25, -3.40, -3.04, 0.35, 3.35)},
            {"name": "front_right", **bl_box_to_gd(1.25, 3.90, -3.40, -3.04, 0.35, 3.35)},
            {"name": "side_pos_x_front", **bl_box_to_gd(3.54, 3.90, -3.40, -1.10, 0.35, 3.35)},
            {"name": "side_pos_x_back", **bl_box_to_gd(3.54, 3.90, 1.10, 3.40, 0.35, 3.35)},
            {"name": "back_neg_z", **bl_box_to_gd(-3.90, 3.90, 3.04, 3.40, 0.35, 3.35)},
            {"name": "left_neg_x", **bl_box_to_gd(-3.90, -3.54, -3.40, 3.40, 0.35, 3.35)},
            {"name": "upper_loft_solid", **bl_box_to_gd(-3.70, 3.70, -1.95, 3.25, 3.65, 5.75)},
        ],
        "deck_y": 3.65,
        "deck_boxes": [
            {"name": "front_loft_balcony", **bl_box_to_gd(-5.35, 4.05, -4.85, -1.95, 3.35, 3.65)},
            {"name": "stair_top_landing", **bl_box_to_gd(-5.35, -3.90, -3.52, -1.90, 3.35, 3.65)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.02, 4.02, -1.95, 3.52, 3.35, 3.65)},
            {"name": "stair_bot_pad", **bl_box_to_gd(-5.35, -3.90, 3.10, 3.95, -0.55, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.40, 0.0), "end": bl_pt_to_gd(0.0, -3.60, 0.35), "width": 2.45},
            {"name": "side_door_step", "start": bl_pt_to_gd(4.90, 0.0, 0.0), "end": bl_pt_to_gd(4.10, 0.0, 0.35), "width": 2.15},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(-4.60, 4.65, 0.0), "end": bl_pt_to_gd(-4.60, 3.90, 0.35), "width": 1.40},
            {
                "name": "ext_left_wooden_stair",
                "start": bl_pt_to_gd(-4.60, 3.10, 0.35),
                "end": bl_pt_to_gd(-4.60, -1.90, 3.65),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(3.30, 5.00)), 1),
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.45, -0.15, 0.36),
        "light_local_gd": bl_pt_to_gd(0.20, -0.15, 2.55),
    }


# ===========================================================================
# 3. ghibli_enterable_bathhouse_pavilion.glb
#    Enterable Spirit Onsen Bathhouse Annex (~8.2m W x 7.4m D, y=3.75m veranda)
# ===========================================================================
def build_enterable_bathhouse_pavilion():
    clear_scene()
    river_stone = gmat("Bathhouse_RiverStone", (0.44, 0.46, 0.48), roughness=0.80)
    crimson = gmat("Bathhouse_AburayaCrimson", (0.76, 0.14, 0.14), roughness=0.40, coat=0.35)
    cream = gmat("Bathhouse_ShojiPlaster", (0.97, 0.93, 0.84), roughness=0.66)
    hinoki = gmat("Bathhouse_HinokiCedar", (0.74, 0.54, 0.32), roughness=0.58)
    hinoki_dk = gmat("Bathhouse_DarkCypress", (0.46, 0.30, 0.16), roughness=0.62)
    teal_tile = gmat("Bathhouse_JadePagodaTile", (0.12, 0.44, 0.40), roughness=0.44, coat=0.22)
    gold = gmat("Bathhouse_TempleGold", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.74)
    shoji_glow = gmat("Bathhouse_ShojiGlow", (1.0, 0.88, 0.52), roughness=0.18, emission_srgb=(1.0, 0.84, 0.42), emission_strength=2.2)
    lantern_glow = gmat("Bathhouse_PaperLanternGlow", (1.0, 0.74, 0.32), roughness=0.16, emission_srgb=(1.0, 0.68, 0.24), emission_strength=2.8)
    onsen_water = gmat("Bathhouse_TurquoiseOnsenWater", (0.18, 0.86, 0.86), roughness=0.08, metallic=0.10, emission_srgb=(0.14, 0.82, 0.84), emission_strength=1.45)
    steam_mat = gmat("Bathhouse_WarmSteam", (0.96, 0.98, 1.0), roughness=0.45, emission_srgb=(0.86, 0.96, 0.98), emission_strength=0.65)
    bamboo = gmat("Bathhouse_SpoutBamboo", (0.36, 0.60, 0.28), roughness=0.58)

    parts = []

    # 1. Grounded River-Stone Plinth (-0.55..0.35) + Hinoki Cypress Floor (z_top = 0.35)
    parts.append(add_box("Bath_BasePlinth", river_stone, -4.45, 4.45, -4.05, 4.05, -0.55, 0.31, bevel_w=0.03))
    parts.append(add_box("Bath_HinokiFloor", hinoki, -4.12, 4.12, -3.72, 3.72, 0.30, 0.35, bevel_w=0.008))
    # Entry stone steps on BOTH Front (-Y_bl -> +Z_gd) and Rear (+Y_bl -> -Z_gd)
    parts.append(add_box("Bath_StepFront", river_stone, -1.68, 1.68, -4.70, -4.05, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("Bath_StepRear", river_stone, -1.68, 1.68, 4.05, 4.70, -0.55, 0.18, bevel_w=0.02))
    # Exterior +X staircase ground landing pad & step
    parts.append(add_box("Bath_StairBotPad", river_stone, 4.10, 5.55, 2.65, 3.65, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("Bath_StairBotStep", river_stone, 4.10, 5.55, 3.65, 4.30, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground-Floor Walls (8.20m W x 7.40m D, thickness=0.36m, z=0.35..3.45)
    # Front -Y wall (+Z_gd): open wide archway x in [-1.30..+1.30] (2.60m W), z in [0.35..3.20] (2.85m H)
    parts.append(add_box("Bath_WallFrontL", cream, -4.10, -1.30, -3.70, -3.34, 0.35, 3.45))
    parts.append(add_box("Bath_WallFrontR", cream, 1.30, 4.10, -3.70, -3.34, 0.35, 3.45))
    parts.append(add_box("Bath_WallFrontLintel", cream, -1.30, 1.30, -3.70, -3.34, 3.20, 3.45))
    # Crimson-lacquered torii-style archway frame (strictly outside [-1.30..+1.30, 0.35..3.20]!)
    parts.append(add_prim("cyl", "Bath_FrontColL", crimson, loc=(-1.46, -3.52, 1.88), radius=0.16, depth=3.08, vertices=14))
    parts.append(add_prim("cyl", "Bath_FrontColR", crimson, loc=(1.46, -3.52, 1.88), radius=0.16, depth=3.08, vertices=14))
    parts.append(add_box("Bath_FrontBeam", crimson, -1.78, 1.78, -3.78, -3.26, 3.20, 3.42, bevel_w=0.02))
    parts.append(add_box("Bath_FrontGoldPlaque", gold, -0.45, 0.45, -3.82, -3.72, 3.22, 3.50, bevel_w=0.01))

    # Rear +Y wall (-Z_gd): matching open archway x in [-1.30..+1.30] (2.60m W), z in [0.35..3.20] (2.85m H)
    parts.append(add_box("Bath_WallRearL", cream, -4.10, -1.30, 3.34, 3.70, 0.35, 3.45))
    parts.append(add_box("Bath_WallRearR", cream, 1.30, 4.10, 3.34, 3.70, 0.35, 3.45))
    parts.append(add_box("Bath_WallRearLintel", cream, -1.30, 1.30, 3.34, 3.70, 3.20, 3.45))
    parts.append(add_prim("cyl", "Bath_RearColL", crimson, loc=(-1.46, 3.52, 1.88), radius=0.16, depth=3.08, vertices=14))
    parts.append(add_prim("cyl", "Bath_RearColR", crimson, loc=(1.46, 3.52, 1.88), radius=0.16, depth=3.08, vertices=14))
    parts.append(add_box("Bath_RearBeam", crimson, -1.78, 1.78, 3.26, 3.78, 3.20, 3.42, bevel_w=0.02))

    # Solid Left -X & Right +X walls
    parts.append(add_box("Bath_WallLeft", cream, -4.10, -3.74, -3.70, 3.70, 0.35, 3.45))
    parts.append(add_box("Bath_WallRight", cream, 3.74, 4.10, -3.70, 3.70, 0.35, 3.45))

    # Crimson-lacquered corner columns, horizontal waist trim & warm shoji lattice windows
    for cx, cy in [(-4.04, -3.64), (4.04, -3.64), (-4.04, 3.64), (4.04, 3.64)]:
        parts.append(add_prim("cyl", f"Bath_CornerPillar_{cx}_{cy}", crimson, loc=(cx, cy, 1.90), radius=0.18, depth=3.12, vertices=14))
        parts.append(add_prim("cyl", f"Bath_CornerBase_{cx}_{cy}", river_stone, loc=(cx, cy, 0.50), radius=0.24, depth=0.32, vertices=12))
        parts.append(add_prim("torus", f"Bath_CornerRing_{cx}_{cy}", gold, loc=(cx, cy, 3.26), major_radius=0.19, minor_radius=0.035, major_segments=14, minor_segments=6))
    for wx in (-2.70, 2.70):
        parts.extend(add_window_frame(f"Bath_WinF_{wx}", crimson, shoji_glow, wx, -3.72, 2.02, 1.32, 1.25, axis="Y", sill_mat=hinoki_dk))
        parts.extend(add_window_frame(f"Bath_WinB_{wx}", crimson, shoji_glow, wx, 3.72, 2.02, 1.32, 1.25, axis="Y", sill_mat=hinoki_dk))
    parts.extend(add_window_frame("Bath_WinL1", crimson, shoji_glow, -4.12, -1.95, 2.05, 1.25, 1.20, axis="X", sill_mat=hinoki_dk))
    parts.extend(add_window_frame("Bath_WinL2", crimson, shoji_glow, -4.12, 1.95, 2.05, 1.25, 1.20, axis="X", sill_mat=hinoki_dk))

    # 3. Interior Steaming Turquoise Cypress Cedar Bath Basin (-X side), Hinoki Bench (+X) & Paper Lanterns!
    # Cedar Bath Basin tucked along -X inner wall (x in [-3.70..-1.56], y in [-2.05..+2.05]), keeping [-1.30..+1.30] walk-through 100% open!
    parts.append(add_box("Bath_TubWallFront", hinoki_dk, -3.70, -1.56, -2.05, -1.82, 0.35, 0.86, bevel_w=0.02))
    parts.append(add_box("Bath_TubWallBack", hinoki_dk, -3.70, -1.56, 1.82, 2.05, 0.35, 0.86, bevel_w=0.02))
    parts.append(add_box("Bath_TubWallInner", hinoki_dk, -1.78, -1.56, -2.05, 2.05, 0.35, 0.86, bevel_w=0.02))
    parts.append(add_box("Bath_TubWallOuter", hinoki_dk, -3.70, -3.48, -2.05, 2.05, 0.35, 0.86, bevel_w=0.02))
    parts.append(add_box("Bath_TubWater", onsen_water, -3.50, -1.76, -1.84, 1.84, 0.64, 0.78, bevel_w=0.01))
    # Bamboo spring water spout pouring into the cypress bath + gentle rising steam wisps!
    parts.append(add_box("Bath_SpoutBackPlate", river_stone, -3.74, -3.50, -0.35, 0.35, 0.86, 1.65, bevel_w=0.02))
    parts.append(add_prim("cyl", "Bath_BambooSpout", bamboo, loc=(-3.26, 0.0, 1.28), rot_deg=(0, 102, 0), radius=0.08, depth=0.68, vertices=10))
    parts.append(add_prim("cyl", "Bath_WaterStream", onsen_water, loc=(-2.95, 0.0, 1.00), radius=0.05, depth=0.48, vertices=8))
    for si, (sx, sy, sz, sc) in enumerate([
        (-2.85, -1.10, 1.08, (0.26, 0.24, 0.16)),
        (-2.45, 0.85, 1.22, (0.28, 0.26, 0.18)),
        (-3.00, 0.15, 1.48, (0.22, 0.22, 0.16)),
    ]):
        parts.append(add_soft_puff(f"Bath_SteamPuff_{si}", steam_mat, (sx, sy, sz), scale=sc, seed=710 + si, wob=0.14))

    # Hinoki cedar bathhouse bench & wooden soaking buckets (oke) along +X inner wall (x in [2.90..3.70])
    parts.append(add_box("Bath_BenchTop", hinoki, 2.95, 3.68, -1.65, 1.65, 0.78, 0.88, bevel_w=0.015))
    for by in (-1.35, 0.0, 1.35):
        parts.append(add_box(f"Bath_BenchLeg_{by}", hinoki_dk, 3.04, 3.60, by - 0.08, by + 0.08, 0.35, 0.78))
    parts.append(add_prim("cyl", "Bath_BucketA", hinoki, loc=(3.28, -0.75, 1.02), radius=0.18, depth=0.24, vertices=14))
    parts.append(add_prim("torus", "Bath_BucketBandA", gold, loc=(3.28, -0.75, 1.04), major_radius=0.185, minor_radius=0.018, major_segments=14, minor_segments=6))
    parts.append(add_prim("cyl", "Bath_BucketB", hinoki, loc=(3.28, 0.85, 1.02), radius=0.18, depth=0.24, vertices=14))
    parts.append(add_prim("torus", "Bath_BucketBandB", gold, loc=(3.28, 0.85, 1.04), major_radius=0.185, minor_radius=0.018, major_segments=14, minor_segments=6))

    # Interior ceiling beams & 4 warm hanging Japanese paper lanterns (chochin, z >= 2.86 -> clear headroom!)
    for rx in (-2.25, 0.0, 2.25):
        parts.append(add_box(f"Bath_Rafter_{rx}", crimson, rx - 0.10, rx + 0.10, -3.34, 3.34, 3.26, 3.45))
    for lx, ly in [(-1.85, -1.65), (1.85, -1.65), (-1.85, 1.65), (1.85, 1.65)]:
        parts.extend(add_hanging_lantern(f"Bath_InnerLantern_{lx}_{ly}", crimson, lantern_glow, lx, ly, 3.30, chain_len=0.14, radius=0.19, accent_mat=crimson))

    # 4. Exterior Crimson-Railed Staircase (+X side, x in [4.10..5.50], climbs y=+2.65 -> y=-2.45, z=0.35 -> 3.75)
    parts.extend(add_stair_flight(
        "Bath_ExtStair",
        hinoki_dk,
        crimson,
        p_start=(4.80, 2.65, 0.35),
        p_end=(4.80, -2.45, 3.75),
        width=1.40,
        n_steps=14,
        rail_side=1.0,
        under_base_z=-0.55,
        rail_h=0.92,
    ))

    # 5. Walkable Tiled Pagoda Veranda (z_top = 3.75m) + Crimson Columns + Balustrade!
    parts.append(add_box("Bath_DeckMain", hinoki, -4.26, 4.26, -3.82, 3.82, 3.45, 3.75, bevel_w=0.02))
    parts.append(add_box("Bath_DeckFrontVeranda", hinoki, -4.35, 5.55, -5.05, -3.82, 3.45, 3.75, bevel_w=0.02))
    parts.append(add_box("Bath_DeckSideLanding", hinoki, 4.10, 5.55, -3.82, -2.45, 3.45, 3.75, bevel_w=0.02))
    # Crimson veranda support columns (strictly clear of [-1.30..+1.30] front archway!)
    for px in (-4.14, -1.88, 1.88, 4.14, 5.34):
        parts.append(add_prim("cyl", f"Bath_PorchCol_{px}", crimson, loc=(px, -4.84, 1.72), radius=0.14, depth=3.55, vertices=14))
        parts.append(add_prim("cyl", f"Bath_PorchBase_{px}", river_stone, loc=(px, -4.84, -0.06), radius=0.22, depth=0.98, vertices=12))
    parts.append(add_prim("cyl", "Bath_LandingCol", crimson, loc=(5.34, -2.58, 1.72), radius=0.14, depth=3.55, vertices=14))
    parts.append(add_prim("cyl", "Bath_LandingBase", river_stone, loc=(5.34, -2.58, -0.06), radius=0.22, depth=0.98, vertices=12))
    # Twin glowing paper lanterns welcoming guests at front veranda porch (well outside doorway!)
    for lx in (-2.55, 2.55):
        parts.extend(add_hanging_lantern(f"Bath_PorchLantern_{lx}", crimson, lantern_glow, lx, -4.60, 3.46, chain_len=0.16, radius=0.21, accent_mat=crimson))

    # Crimson-and-gold pagoda veranda balustrade (stair arrival x=[4.10..5.55], y=-2.45 100% open!)
    parts.extend(add_railing_span("Bath_RailFront", crimson, (-4.24, -4.92), (5.42, -4.92), 3.75, height=0.92, finial_mat=gold))
    parts.extend(add_railing_span("Bath_RailLeft", crimson, (-4.24, -4.92), (-4.24, -2.20), 3.75, height=0.92, finial_mat=gold))
    parts.extend(add_railing_span("Bath_RailRightCorner", crimson, (5.42, -4.92), (5.42, -2.45), 3.75, height=0.92, finial_mat=gold))

    # 6. Upper Spirit Bathhouse Gallery & Two-Tier Sweeping Jade-Teal Pagoda Roof!
    parts.append(add_box("Bath_UpperBody", cream, -3.65, 3.65, -2.20, 3.35, 3.75, 5.85))
    for cx, cy in [(-3.60, -2.15), (3.60, -2.15), (-3.60, 3.30), (3.60, 3.30)]:
        parts.append(add_prim("cyl", f"Bath_UpCol_{cx}_{cy}", crimson, loc=(cx, cy, 4.80), radius=0.14, depth=2.14, vertices=12))
    parts.append(add_box("Bath_UpBandF", crimson, -3.72, 3.72, -2.26, -2.14, 5.65, 5.88))
    parts.append(add_box("Bath_UpBandB", crimson, -3.72, 3.72, 3.29, 3.41, 5.65, 5.88))
    parts.extend(add_window_frame("Bath_UpWinC", crimson, shoji_glow, 0.0, -2.22, 4.80, 1.75, 1.32, axis="Y", sill_mat=gold))
    parts.extend(add_window_frame("Bath_UpWinL", crimson, shoji_glow, -2.35, -2.22, 4.80, 1.15, 1.20, axis="Y", sill_mat=gold))
    parts.extend(add_window_frame("Bath_UpWinR", crimson, shoji_glow, 2.35, -2.22, 4.80, 1.15, 1.20, axis="Y", sill_mat=gold))
    parts.extend(add_window_frame("Bath_UpWinB", crimson, shoji_glow, 0.0, 3.38, 4.80, 2.20, 1.25, axis="Y", sill_mat=gold))

    # Lower sweeping pagoda roof skirt & upper crowning temple cupola roof!
    parts.extend(add_pagoda_swept_roof(
        "Bath_PagodaRoofMain",
        tile_mat=teal_tile,
        trim_mat=crimson,
        gold_mat=gold,
        cx=0.0,
        cy=0.58,
        z_eave=5.72,
        hx=4.85,
        hy=3.95,
        peak_h=2.05,
        corner_lift=0.48,
        thickness=0.19,
        ridge_half_x=1.55,
    ))
    # Ornate Spirited-Away upper lantern turret peaking at ~9.05m!
    parts.append(add_box("Bath_TurretBody", crimson, -1.15, 1.15, -0.35, 1.50, 7.35, 8.10, bevel_w=0.02))
    parts.append(add_box("Bath_TurretGlowF", shoji_glow, -0.82, 0.82, -0.39, -0.30, 7.50, 7.98, bevel_w=0.0))
    parts.append(add_box("Bath_TurretGlowB", shoji_glow, -0.82, 0.82, 1.45, 1.54, 7.50, 7.98, bevel_w=0.0))
    parts.extend(add_pagoda_swept_roof(
        "Bath_PagodaRoofTop",
        tile_mat=teal_tile,
        trim_mat=crimson,
        gold_mat=gold,
        cx=0.0,
        cy=0.58,
        z_eave=8.04,
        hx=1.78,
        hy=1.52,
        peak_h=0.88,
        corner_lift=0.22,
        thickness=0.12,
        ridge_half_x=0.45,
    ))

    joined = join_parts(parts, "GhibliEnterableBathhousePavilion")
    openings = [
        ("FrontArch_+Z_gd", -1.30, 1.30, -3.80, -3.26, 0.35, 3.20),
        ("RearArch_-Z_gd", -1.30, 1.30, 3.26, 3.80, 0.35, 3.20),
    ]
    _, bounds_gd, verify_info = export_r53_glb(
        [joined],
        "ghibli_enterable_bathhouse_pavilion.glb",
        "GhibliEnterableBathhousePavilion_AO",
        ao_size=1024,
        dist=0.68,
        openings=openings,
        preview_cfg={"cam_dist": 16.5, "cam_az_deg": -32.0, "cam_el_deg": 23.0, "target_z": 3.2},
    )

    return {
        "file": "ghibli_enterable_bathhouse_pavilion.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.45, 4.45, -4.05, 4.05, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.30, 1.30, -3.70, -3.34, 0.35, 3.20),
            "rear_neg_z": bl_box_to_gd(-1.30, 1.30, 3.34, 3.70, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.10, -1.30, -3.70, -3.34, 0.35, 3.45)},
            {"name": "front_right", **bl_box_to_gd(1.30, 4.10, -3.70, -3.34, 0.35, 3.45)},
            {"name": "rear_left", **bl_box_to_gd(-4.10, -1.30, 3.34, 3.70, 0.35, 3.45)},
            {"name": "rear_right", **bl_box_to_gd(1.30, 4.10, 3.34, 3.70, 0.35, 3.45)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.10, -3.74, -3.70, 3.70, 0.35, 3.45)},
            {"name": "right_pos_x", **bl_box_to_gd(3.74, 4.10, -3.70, 3.70, 0.35, 3.45)},
            {"name": "upper_gallery_solid", **bl_box_to_gd(-3.65, 3.65, -2.20, 3.35, 3.75, 5.85)},
        ],
        "deck_y": 3.75,
        "deck_boxes": [
            {"name": "front_pagoda_veranda", **bl_box_to_gd(-4.35, 5.55, -5.05, -2.20, 3.45, 3.75)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.10, 5.55, -3.82, -2.45, 3.45, 3.75)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.26, 4.26, -2.20, 3.82, 3.45, 3.75)},
            {"name": "stair_bot_pad", **bl_box_to_gd(4.10, 5.55, 2.65, 3.65, -0.55, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.80, 0.0), "end": bl_pt_to_gd(0.0, -4.00, 0.35), "width": 2.55},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 4.80, 0.0), "end": bl_pt_to_gd(0.0, 4.00, 0.35), "width": 2.55},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(4.80, 4.35, 0.0), "end": bl_pt_to_gd(4.80, 3.60, 0.35), "width": 1.40},
            {
                "name": "ext_right_pagoda_stair",
                "start": bl_pt_to_gd(4.80, 2.65, 0.35),
                "end": bl_pt_to_gd(4.80, -2.45, 3.75),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(3.40, 5.10)), 1),
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.85, 0.0, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.60),
    }


# ===========================================================================
# 4. ghibli_magma_colossus_boss.glb
#    World Boss #3: Calcifer Magma Colossus (~5.4m tall, facing -Y_bl / +Z_gd)
#    Animated subnodes matching world_boss.gd:
#      BossBody, BossCore, BossArmL (left fist gauntlet, +X),
#      BossArmR (right Molten Runic Greatsword, -X), BossCrownRing
# ===========================================================================
def build_magma_colossus_boss():
    clear_scene()
    obsidian = gmat("MagmaBoss_ObsidianArmor", (0.20, 0.19, 0.24), roughness=0.62)
    basalt = gmat("MagmaBoss_VolcanicBasalt", (0.32, 0.29, 0.33), roughness=0.72)
    char_slate = gmat("MagmaBoss_CharredPlate", (0.42, 0.36, 0.36), roughness=0.66)
    bronze = gmat("MagmaBoss_ForgeBronze", (0.90, 0.68, 0.24), roughness=0.26, metallic=0.74)
    magma = gmat("MagmaBoss_MoltenVeins", (1.0, 0.42, 0.08), roughness=0.14, emission_srgb=(1.0, 0.40, 0.06), emission_strength=3.2)
    core_gold = gmat("MagmaBoss_CalciferCoreGold", (1.0, 0.78, 0.20), roughness=0.10, emission_srgb=(1.0, 0.74, 0.16), emission_strength=3.8)
    eye_ember = gmat("MagmaBoss_EmberEyes", (1.0, 0.92, 0.45), roughness=0.10, emission_srgb=(1.0, 0.88, 0.32), emission_strength=4.2)

    # 1. BossBody (Grounded feet at Z=0.0, broad articulated obsidian chest plates, horned crown helm, facing -Y -> +Z_gd!)
    b_parts = []
    # Sturdy basalt legs & grounded obsidian sabaton boots (strictly z >= 0.0!)
    for sgn in (-1.0, 1.0):
        lx = sgn * 0.74
        # Foot sole resting cleanly on z=0.0..0.38
        b_parts.append(add_box(f"Col_FootBase_{sgn}", obsidian, lx - 0.42, lx + 0.42, -0.68, 0.42, 0.0, 0.38, bevel_w=0.05))
        b_parts.append(add_box(f"Col_FootToePlate_{sgn}", bronze, lx - 0.36, lx + 0.36, -0.74, -0.20, 0.04, 0.30, bevel_w=0.04))
        b_parts.append(add_box(f"Col_FootMagma_{sgn}", magma, lx - 0.16, lx + 0.16, -0.76, -0.45, 0.12, 0.26, bevel_w=0.01))
        # Armored volcanic greave / shin (z=0.35..1.28)
        b_parts.append(add_prim("cyl", f"Col_Shin_{sgn}", basalt, loc=(lx, -0.04, 0.82), radius=0.40, depth=0.96, vertices=12, bevel_w=0.04))
        b_parts.append(add_prim("torus", f"Col_AnkleRing_{sgn}", bronze, loc=(lx, -0.04, 0.44), major_radius=0.42, minor_radius=0.06, major_segments=16, minor_segments=6))
        # Articulated basalt knee guard with glowing magma seam
        b_parts.append(add_box(f"Col_KneePlate_{sgn}", obsidian, lx - 0.36, lx + 0.36, -0.52, 0.12, 1.12, 1.56, bevel_w=0.05))
        b_parts.append(add_box(f"Col_KneeGlow_{sgn}", magma, lx - 0.14, lx + 0.14, -0.55, -0.46, 1.24, 1.44, bevel_w=0.01))
        # Heavy thigh pillar (z=1.35..2.08)
        b_parts.append(add_prim("cyl", f"Col_Thigh_{sgn}", obsidian, loc=(lx * 0.94, 0.0, 1.72), radius=0.44, depth=0.80, vertices=12, bevel_w=0.04))

    # Pelvis, armored volcanic waist & hanging basalt tasset plates (z=1.70..2.35)
    b_parts.append(add_prim("cyl", "Col_Pelvis", obsidian, loc=(0.0, 0.0, 2.02), radius=0.98, depth=0.62, vertices=14, bevel_w=0.05))
    b_parts.append(add_prim("torus", "Col_BeltBronze", bronze, loc=(0.0, 0.0, 2.24), major_radius=1.04, minor_radius=0.10, major_segments=22, minor_segments=8))
    b_parts.append(add_box("Col_BeltBuckle", magma, -0.28, 0.28, -1.14, -0.96, 2.08, 2.40, bevel_w=0.02))
    # Front/back/side articulated tasset skirt plates
    for tx, ty, rot_z in [(0.0, -0.96, 0), (-0.78, -0.62, -38), (0.78, -0.62, 38), (0.0, 0.96, 180)]:
        b_parts.append(add_prim("cube", f"Col_Tasset_{tx}_{ty}", basalt, loc=(tx, ty, 1.76), rot_deg=(12 if ty < 0 else -12, 0, rot_z), scale=(0.64, 0.18, 0.68), bevel_w=0.03))

    # Colossal Laputa-Golem x Calcifer Articulated Torso & Open Molten Furnace Ribcage (z=2.28..4.05)
    b_parts.append(add_prim("cyl", "Col_AbdomenCore", magma, loc=(0.0, 0.0, 2.70), radius=0.82, depth=0.84, vertices=16))
    b_parts.append(add_prim("sphere", "Col_UpperChestCore", obsidian, loc=(0.0, 0.10, 3.24), scale=(1.42, 0.96, 0.98), segments=20, ring_count=14))
    # Sculpted Left & Right Pectoral Obsidian Plates framing the glowing chest Calcifer cavity!
    for sgn in (-1.0, 1.0):
        b_parts.append(add_prim("cube", f"Col_PecPlate_{sgn}", basalt, loc=(sgn * 0.90, -0.72, 3.26), rot_deg=(-8, sgn * 14, -sgn * 24), scale=(0.76, 0.42, 0.92), bevel_w=0.05))
        b_parts.append(add_prim("cube", f"Col_PecRim_{sgn}", bronze, loc=(sgn * 0.58, -0.84, 3.22), rot_deg=(-8, sgn * 10, -sgn * 26), scale=(0.12, 0.18, 0.84), bevel_w=0.02))
        # Sweeping volcanic shoulder mantle arch flanking neck
        b_parts.append(add_prim("cube", f"Col_MantleArch_{sgn}", char_slate, loc=(sgn * 1.15, -0.05, 3.92), rot_deg=(0, sgn * 22, 0), scale=(0.86, 1.18, 0.42), bevel_w=0.05))
        b_parts.append(add_prim("cube", f"Col_MantleGlow_{sgn}", magma, loc=(sgn * 1.12, -0.45, 3.96), rot_deg=(0, sgn * 22, 0), scale=(0.68, 0.12, 0.14), bevel_w=0.015))
        # Twin dorsal volcanic exhaust chimneys rising behind shoulders (iconic silhouette!)
        b_parts.append(add_prim("cyl", f"Col_BackVent_{sgn}", obsidian, loc=(sgn * 0.74, 0.86, 3.96), rot_deg=(-18, sgn * 16, 0), radius=0.26, depth=1.18, vertices=10, bevel_w=0.03))
        b_parts.append(add_prim("torus", f"Col_BackVentRim_{sgn}", bronze, loc=(sgn * 0.90, 1.04, 4.46), rot_deg=(-18, sgn * 16, 0), major_radius=0.28, minor_radius=0.055, major_segments=14, minor_segments=6))
        b_parts.append(add_soft_puff(f"Col_BackVentFlame_{sgn}", core_gold, (sgn * 0.94, 1.10, 4.66), scale=(0.24, 0.24, 0.34), seed=5400 + int(sgn)))

    # Armored bronze gorget collar & sculpted Horned Basalt Crown Head (z=4.00..5.16, facing -Y!)
    b_parts.append(add_prim("torus", "Col_Collar", bronze, loc=(0.0, -0.08, 3.98), major_radius=0.86, minor_radius=0.11, major_segments=22, minor_segments=8))
    b_parts.append(add_prim("cyl", "Col_HeadHelm", obsidian, loc=(0.0, -0.14, 4.46), radius=0.56, depth=0.80, vertices=14, bevel_w=0.06))
    b_parts.append(add_prim("sphere", "Col_HeadDome", basalt, loc=(0.0, -0.14, 4.86), scale=(0.54, 0.56, 0.28), segments=16, ring_count=10))
    # Armored basalt jawplate & brow ridge
    b_parts.append(add_box("Col_HeadBrow", char_slate, -0.52, 0.52, -0.78, -0.44, 4.54, 4.74, bevel_w=0.03))
    b_parts.append(add_box("Col_HeadJaw", basalt, -0.36, 0.36, -0.72, -0.44, 4.06, 4.28, bevel_w=0.03))
    # Twin blazing Calcifer Ember Eyes facing -Y (+Z_gd)!
    for sgn in (-1.0, 1.0):
        b_parts.append(add_prim("sphere", f"Col_EmberEye_{sgn}", eye_ember, loc=(sgn * 0.22, -0.68, 4.44), scale=(0.13, 0.08, 0.095), segments=12, ring_count=8))
        b_parts.append(add_box(f"Col_CheekRune_{sgn}", magma, sgn * 0.34 - 0.05, sgn * 0.34 + 0.05, -0.68, -0.56, 4.18, 4.38, bevel_w=0.01))
        # Sweeping volcanic obsidian-and-gold Crown Horns curving proudly up to z=5.22m!
        horn_pts = [
            Vector((sgn * 0.44, -0.16, 4.68)),
            Vector((sgn * 0.78, -0.22, 4.92)),
            Vector((sgn * 0.94, -0.30, 5.18)),
            Vector((sgn * 0.76, -0.38, 5.34)),
        ]
        b_parts.append(add_loft_tube(f"Col_CrownHorn_{sgn}", obsidian, horn_pts, [0.16, 0.12, 0.075, 0.025], n_seg=10))
        b_parts.append(add_prim("torus", f"Col_HornBand_{sgn}", bronze, loc=(sgn * 0.68, -0.20, 4.86), rot_deg=(0, sgn * 52, 0), major_radius=0.145, minor_radius=0.032, major_segments=14, minor_segments=6))
    # Central forehead bronze-and-amber crown crest
    b_parts.append(add_octa_crystal("Col_ForeheadCrest", core_gold, (0.0, -0.70, 4.78), 0.14, 0.08, 0.26))

    boss_body = join_parts(b_parts, "BossBody", pivot=(0.0, 0.0, 0.0))

    # 2. BossCore — Glowing Molten-Gold Calcifer Flame Core nested cleanly in chest cavity (pivot (0, -0.82, 3.16))
    core_piv = (0.0, -0.82, 3.16)
    cx, cy, cz = core_piv
    core_parts = [
        add_octa_crystal("Col_FlameHeart", core_gold, (cx, cy, cz), 0.30, 0.26, 0.44),
        add_soft_puff("Col_FlameAura", magma, (cx, cy + 0.04, cz + 0.04), scale=(0.30, 0.18, 0.36), seed=5411, wob=0.14),
        add_prim("torus", "Col_CoreRingA", bronze, loc=(cx, cy, cz), rot_deg=(76, 14, 0), major_radius=0.45, minor_radius=0.044, major_segments=22, minor_segments=8),
        add_prim("torus", "Col_CoreRingB", core_gold, loc=(cx, cy, cz), rot_deg=(-68, -18, 0), major_radius=0.38, minor_radius=0.028, major_segments=20, minor_segments=6),
    ]
    boss_core = join_parts(core_parts, "BossCore", pivot=core_piv)

    # 3. BossArmR — Anatomical RIGHT arm on -X_bl, wielding the towering glowing MOLTEN RUNIC GREATSWORD!
    #    Pivot cleanly at right shoulder (-1.74, -0.04, 3.64)
    r_piv = (-1.74, -0.04, 3.64)
    rx, ry, rz = r_piv
    arm_r_parts = [
        # Broad sculpted obsidian-basalt pauldron w/ magma crack & bronze trim
        add_prim("sphere", "Col_PauldronR", obsidian, loc=(rx, ry, rz + 0.10), scale=(0.64, 0.66, 0.56), segments=16, ring_count=12),
        add_prim("torus", "Col_PauldronRimR", bronze, loc=(rx - 0.06, ry, rz - 0.16), rot_deg=(0, 18, 0), major_radius=0.58, minor_radius=0.075, major_segments=18, minor_segments=8),
        add_box("Col_PauldronLavaR", magma, rx - 0.56, rx - 0.40, ry - 0.28, ry + 0.28, rz + 0.08, rz + 0.38, bevel_w=0.02),
        # Upper arm & armored forearm angled forward toward -Y (+Z_gd)
        add_prim("cyl", "Col_UpperArmR", basalt, loc=(rx - 0.12, ry - 0.08, rz - 0.68), rot_deg=(-10, 8, 0), radius=0.30, depth=1.08, vertices=12, bevel_w=0.03),
        add_prim("sphere", "Col_ElbowR", bronze, loc=(rx - 0.18, ry - 0.18, rz - 1.18), radius=0.32, segments=12, ring_count=8),
        add_prim("cyl", "Col_ForearmR", obsidian, loc=(rx - 0.18, ry - 0.56, rz - 1.62), rot_deg=(42, 0, 0), radius=0.36, depth=1.02, vertices=14, bevel_w=0.04),
        add_prim("torus", "Col_WristRuneR", magma, loc=(rx - 0.18, ry - 0.86, rz - 1.94), rot_deg=(42, 0, 0), major_radius=0.38, minor_radius=0.055, major_segments=16, minor_segments=6),
        add_box("Col_FistR", obsidian, rx - 0.44, rx + 0.08, ry - 1.24, ry - 0.74, rz - 2.28, rz - 1.78, bevel_w=0.05),
    ]
    # Towering MOLTEN RUNIC GREATSWORD (~3.5m long!) held heroically outward-upward-forward so it reads dramatically from ALL angles!
    hx, hy, hz = rx - 0.18, ry - 1.02, rz - 2.04
    b_dir = Vector((-0.34, -0.44, 0.83)).normalized()
    sw_quat = Vector((0.0, 0.0, 1.0)).rotation_difference(b_dir)
    sw_rot_deg = tuple(math.degrees(a) for a in sw_quat.to_euler("XYZ"))
    sw_right = (sw_quat @ Vector((1.0, 0.0, 0.0))).normalized()

    def sw_pt(d, side_off=0.0):
        p = Vector((hx, hy, hz)) + b_dir * d + sw_right * side_off
        return (p.x, p.y, p.z)

    arm_r_parts.extend([
        # Pommel & grip
        add_prim("sphere", "Sword_Pommel", bronze, loc=sw_pt(-0.54), radius=0.16, segments=12, ring_count=8),
        add_prim("cyl", "Sword_Grip", char_slate, loc=sw_pt(-0.14), rot_deg=sw_rot_deg, radius=0.095, depth=0.76, vertices=10),
        # Sculpted volcanic obsidian-and-bronze crossguard + glowing Calcifer gem
        add_prim("cube", "Sword_Crossguard", bronze, loc=sw_pt(0.30), rot_deg=sw_rot_deg, scale=(1.02, 0.24, 0.24), bevel_w=0.03),
        add_octa_crystal("Sword_GuardGem", core_gold, sw_pt(0.34), 0.15, 0.15, 0.19, rot_deg=sw_rot_deg),
        # Broad obsidian greatsword blade + blazing molten-gold fuller spine & glowing runic edges!
        add_prim("cube", "Sword_BladeObsidian", obsidian, loc=sw_pt(1.52), rot_deg=sw_rot_deg, scale=(0.48, 0.11, 2.24), bevel_w=0.025),
        add_prim("cube", "Sword_BladeMagmaCore", core_gold, loc=sw_pt(1.55), rot_deg=sw_rot_deg, scale=(0.18, 0.14, 2.12), bevel_w=0.015),
        add_prim("cube", "Sword_BladeEdgeL", magma, loc=sw_pt(1.52, -0.23), rot_deg=sw_rot_deg, scale=(0.07, 0.085, 2.18), bevel_w=0.01),
        add_prim("cube", "Sword_BladeEdgeR", magma, loc=sw_pt(1.52, 0.23), rot_deg=sw_rot_deg, scale=(0.07, 0.085, 2.18), bevel_w=0.01),
        # Tapered blazing molten blade tip rising to heroic height!
        add_prim("cone", "Sword_BladeTip", magma, loc=sw_pt(2.96), rot_deg=sw_rot_deg, scale=(1.0, 0.30, 1.0), radius1=0.26, radius2=0.02, depth=0.68, vertices=6),
    ])
    boss_arm_r = join_parts(arm_r_parts, "BossArmR", pivot=r_piv)

    # 4. BossArmL — Anatomical LEFT arm on +X_bl, wielding the colossal LEFT FIST BASALT GAUNTLET!
    #    Pivot cleanly at left shoulder (+1.74, -0.04, 3.64)
    l_piv = (1.74, -0.04, 3.64)
    lx, ly, lz = l_piv
    arm_l_parts = [
        add_prim("sphere", "Col_PauldronL", obsidian, loc=(lx, ly, lz + 0.10), scale=(0.64, 0.66, 0.56), segments=16, ring_count=12),
        add_prim("torus", "Col_PauldronRimL", bronze, loc=(lx + 0.06, ly, lz - 0.16), rot_deg=(0, -18, 0), major_radius=0.58, minor_radius=0.075, major_segments=18, minor_segments=8),
        add_box("Col_PauldronLavaL", magma, lx + 0.40, lx + 0.56, ly - 0.28, ly + 0.28, lz + 0.08, lz + 0.38, bevel_w=0.02),
        add_prim("cyl", "Col_UpperArmL", basalt, loc=(lx + 0.12, ly - 0.06, lz - 0.68), rot_deg=(-8, -8, 0), radius=0.30, depth=1.08, vertices=12, bevel_w=0.03),
        add_prim("sphere", "Col_ElbowL", bronze, loc=(lx + 0.18, ly - 0.16, lz - 1.18), radius=0.32, segments=12, ring_count=8),
        # Massive armored basalt gauntlet forearm & seismic slam fist!
        add_prim("cyl", "Col_GauntletForearmL", obsidian, loc=(lx + 0.22, ly - 0.34, lz - 1.66), rot_deg=(22, 0, 0), radius=0.44, depth=1.06, vertices=14, bevel_w=0.05),
        add_prim("torus", "Col_GauntletCuffL", bronze, loc=(lx + 0.22, ly - 0.44, lz - 1.92), rot_deg=(22, 0, 0), major_radius=0.48, minor_radius=0.07, major_segments=16, minor_segments=6),
        add_box("Col_GauntletFistL", basalt, lx - 0.16, lx + 0.62, ly - 0.90, ly - 0.14, lz - 2.54, lz - 1.84, bevel_w=0.06),
        # Glowing molten knuckle spikes on the left gauntlet!
        add_box("Col_GauntletKnuckleBar", bronze, lx - 0.12, lx + 0.58, ly - 0.96, ly - 0.78, lz - 2.40, lz - 2.12, bevel_w=0.02),
        add_octa_crystal("Col_KnuckleGem1", core_gold, (lx + 0.04, ly - 0.98, lz - 2.26), 0.10, 0.09, 0.12),
        add_octa_crystal("Col_KnuckleGem2", core_gold, (lx + 0.24, ly - 0.98, lz - 2.26), 0.11, 0.09, 0.14),
        add_octa_crystal("Col_KnuckleGem3", core_gold, (lx + 0.44, ly - 0.98, lz - 2.26), 0.10, 0.09, 0.12),
    ]
    boss_arm_l = join_parts(arm_l_parts, "BossArmL", pivot=l_piv)

    # 5. BossCrownRing — Floating Volcanic Magma Halo orbiting crown at Z=5.18m (total boss height ~5.42m!)
    cr_piv = (0.0, -0.14, 5.18)
    crx, cry, crz = cr_piv
    cr_parts = [
        add_prim("torus", "Col_CrownHaloBronze", bronze, loc=(crx, cry, crz), major_radius=0.88, minor_radius=0.062, major_segments=26, minor_segments=8),
        add_prim("torus", "Col_CrownHaloMagma", magma, loc=(crx, cry, crz - 0.03), major_radius=0.78, minor_radius=0.032, major_segments=24, minor_segments=6),
    ]
    for k in range(6):
        ang = k * math.tau / 6.0
        cr_parts.append(add_octa_crystal(
            f"Col_CrownShard_{k}",
            core_gold if k % 2 == 0 else magma,
            (crx + math.cos(ang) * 0.88, cry + math.sin(ang) * 0.88, crz + 0.10),
            0.09, 0.09, 0.18,
        ))
    boss_crown = join_parts(cr_parts, "BossCrownRing", pivot=cr_piv)

    objs = [boss_body, boss_core, boss_arm_l, boss_arm_r, boss_crown]
    _, bounds_gd, verify_info = export_r53_glb(
        objs,
        "ghibli_magma_colossus_boss.glb",
        "GhibliMagmaColossusBoss_AO",
        ao_size=1024,
        dist=0.58,
        expected_nodes=["BossBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        preview_cfg={"cam_dist": 10.5, "cam_az_deg": -28.0, "cam_el_deg": 16.0, "target_z": 2.7},
    )

    return {
        "file": "ghibli_magma_colossus_boss.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "height_m": round(bounds_gd["max"][1] - bounds_gd["min"][1], 3),
        "feet_y_gd": bounds_gd["min"][1],
        "animated_subnodes_gd": {
            "BossBody": bl_pt_to_gd(0.0, 0.0, 0.0),
            "BossCore": bl_pt_to_gd(*core_piv),
            "BossArmL": bl_pt_to_gd(*l_piv),
            "BossArmR": bl_pt_to_gd(*r_piv),
            "BossCrownRing": bl_pt_to_gd(*cr_piv),
        },
        "recommended_collision_cylinder": {"radius": 1.75, "height": 5.2, "center_y": 2.6},
        "recommended_hp_label_y": 5.95,
    }


# ===========================================================================
# 5. ghibli_basalt_geyser_spire.glb
#    Volcanic Basalt Spire (~4.6m tall) & Flat Thermal Steam Ring Vent (y=0.45m)
# ===========================================================================
def build_basalt_geyser_spire():
    clear_scene()
    basalt_dk = gmat("Geyser_ObsidianBasalt", (0.21, 0.20, 0.25), roughness=0.78)
    basalt_mid = gmat("Geyser_VolcanicBasalt", (0.33, 0.31, 0.36), roughness=0.76)
    basalt_lt = gmat("Geyser_MineralCrust", (0.50, 0.47, 0.45), roughness=0.72)
    brass = gmat("Geyser_ThermalBrass", (0.90, 0.70, 0.26), roughness=0.28, metallic=0.72)
    amber_fissure = gmat("Geyser_MagmaAmberGlow", (1.0, 0.50, 0.10), roughness=0.14, emission_srgb=(1.0, 0.46, 0.08), emission_strength=3.1)
    cyan_thermal = gmat("Geyser_ThermalCyanGlow", (0.18, 0.94, 0.92), roughness=0.12, emission_srgb=(0.14, 0.92, 0.90), emission_strength=3.0)
    steam_wisp = gmat("Geyser_SteamWisp", (0.94, 0.98, 1.0), roughness=0.35, emission_srgb=(0.76, 0.96, 0.98), emission_strength=1.1)

    parts = []

    # 1. Flat Walkable Thermal Steam Ring Vent centered at (0, 0, z_top = 0.45m), rooted -0.60m!
    parts.append(add_prim("cyl", "Geyser_BaseMound", basalt_dk, loc=(0.0, 0.0, -0.11), radius=2.15, depth=0.98, vertices=12, bevel_w=0.06))
    parts.append(add_prim("cyl", "Geyser_VentCollar", basalt_mid, loc=(0.0, 0.0, 0.21), radius=1.72, depth=0.42, vertices=16, bevel_w=0.04))
    # Flat brass-rimmed steam launch ring + vibrant glowing cyan-turquoise thermal pool at EXACTLY z=0.45m!
    parts.append(add_prim("torus", "Geyser_VentOuterRing", brass, loc=(0.0, 0.0, 0.43), major_radius=1.34, minor_radius=0.09, major_segments=24, minor_segments=8))
    parts.append(add_prim("cyl", "Geyser_ThermalPool", cyan_thermal, loc=(0.0, 0.0, 0.415), radius=1.28, depth=0.068, vertices=24))
    parts.append(add_prim("torus", "Geyser_InnerMagmaRing", amber_fissure, loc=(0.0, 0.0, 0.452), major_radius=0.76, minor_radius=0.048, major_segments=22, minor_segments=6))
    # 4 slim bronze thermal grate bars flush across the glowing cyan mineral spring at z=0.450
    for k in range(4):
        ang = k * 45.0
        parts.append(add_prim("cube", f"Geyser_Grate_{k}", basalt_lt, loc=(0.0, 0.0, 0.450), rot_deg=(0, 0, ang), scale=(2.32, 0.085, 0.022), bevel_w=0.005))

    # 2. Dramatic Curved ~4.6m Volcanic Basalt Spire rising cleanly along +Y rear rim (keeping (0,0) launch chimney 100% CLEAR!)
    main_pts = [
        Vector((0.0, 1.88, -0.60)),
        Vector((0.08, 1.96, 0.65)),
        Vector((0.14, 1.88, 1.95)),
        Vector((0.06, 1.66, 3.30)),
        Vector((-0.04, 1.38, 4.58)),
    ]
    parts.append(add_loft_tube("Geyser_MainBasaltSpire", basalt_dk, main_pts, [0.84, 0.72, 0.58, 0.40, 0.18], n_seg=6, flat_shade=True))

    # Glowing amber-cyan magma fissures hugging the front face of the curved basalt spire!
    fissure_a = [
        Vector((-0.18, 1.24, 0.35)),
        Vector((-0.14, 1.32, 1.45)),
        Vector((-0.08, 1.28, 2.55)),
        Vector((-0.02, 1.18, 3.65)),
    ]
    parts.append(add_loft_tube("Geyser_AmberFissure", amber_fissure, fissure_a, [0.11, 0.09, 0.07, 0.04], n_seg=6))
    fissure_b = [
        Vector((0.24, 1.34, 0.45)),
        Vector((0.28, 1.38, 1.65)),
        Vector((0.18, 1.26, 2.85)),
    ]
    parts.append(add_loft_tube("Geyser_CyanFissure", cyan_thermal, fissure_b, [0.09, 0.075, 0.045], n_seg=6))

    # Flanking hexagonal volcanic basalt columns framing the rear semicircle (leaving front & center wide open!)
    col_specs = [
        ("ColL1", -1.48, 1.45, 2.75, 0.52, basalt_mid, 12, -10),
        ("ColL2", -1.88, 0.72, 1.65, 0.42, basalt_lt, 6, -16),
        ("ColR1", 1.48, 1.45, 3.10, 0.56, basalt_mid, 10, 12),
        ("ColR2", 1.92, 0.65, 1.80, 0.44, basalt_lt, 5, 15),
        ("ColBack", 0.45, 2.48, 2.25, 0.50, basalt_dk, -10, 8),
    ]
    for cname, cx, cy, ch_top, crad, cmat, rx_d, ry_d in col_specs:
        depth = ch_top + 0.60
        parts.append(add_prim("cyl", f"Geyser_{cname}", cmat, loc=(cx, cy, -0.60 + depth * 0.5), rot_deg=(rx_d, ry_d, 0), radius=crad, depth=depth, vertices=6, bevel_w=0.03))
        # Glowing mineral fissure band on inner face of flanking columns
        parts.append(add_prim("cyl", f"Geyser_{cname}_Glow", cyan_thermal if "L" in cname else amber_fissure, loc=(cx * 0.80, cy * 0.80, ch_top * 0.45), radius=0.07, depth=ch_top * 0.62, vertices=6))

    # Stylized curled Ghibli thermal steam puffs hovering softly around the outer rim (never blocking center!)
    for si, (sx, sy, sz, sc) in enumerate([
        (-1.05, 0.92, 0.95, (0.28, 0.24, 0.20)),
        (1.08, 0.88, 1.15, (0.30, 0.26, 0.22)),
        (0.0, 1.25, 2.15, (0.26, 0.22, 0.26)),
    ]):
        parts.append(add_soft_puff(f"Geyser_SteamRing_{si}", steam_wisp, (sx, sy, sz), scale=sc, seed=5500 + si, wob=0.14))

    joined = join_parts(parts, "GhibliBasaltGeyserSpire")
    openings = [
        ("ThermalLaunchColumn", -0.78, 0.78, -0.78, 0.78, 0.48, 4.20),
    ]
    _, bounds_gd, verify_info = export_r53_glb(
        [joined],
        "ghibli_basalt_geyser_spire.glb",
        "GhibliBasaltGeyserSpire_AO",
        ao_size=512,
        dist=0.55,
        openings=openings,
        preview_cfg={"cam_dist": 9.5, "cam_az_deg": -32.0, "cam_el_deg": 20.0, "target_z": 2.0},
    )

    return {
        "file": "ghibli_basalt_geyser_spire.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "vent_surface_y_gd": 0.45,
        "vent_center_gd": [0.0, 0.45, 0.0],
        "vent_radius": 1.35,
        "spire_collider_gd": bl_box_to_gd(-0.90, 0.90, 1.15, 2.75, -0.60, 4.58),
    }


# ===========================================================================
# 6. ghibli_caldera_lantern_shrine.glb
#    Regional Shrine #5: Calcifer Hearth Shrine (~5.2m tall, CalderaEmberCore)
# ===========================================================================
def build_caldera_lantern_shrine():
    clear_scene()
    obsidian = gmat("CalderaShrine_Obsidian", (0.21, 0.20, 0.25), roughness=0.72)
    basalt = gmat("CalderaShrine_CarvedBasalt", (0.36, 0.33, 0.36), roughness=0.74)
    bronze = gmat("CalderaShrine_HearthBrass", (0.94, 0.74, 0.26), roughness=0.22, metallic=0.76)
    crimson = gmat("CalderaShrine_LanternLacquer", (0.78, 0.18, 0.16), roughness=0.40, coat=0.30)
    lava_glass = gmat("CalderaShrine_LavaPool", (1.0, 0.46, 0.10), roughness=0.12, emission_srgb=(1.0, 0.42, 0.08), emission_strength=2.4)
    ember_core = gmat("CalderaShrine_EmberCrystal", (1.0, 0.80, 0.22), roughness=0.08, metallic=0.22, emission_srgb=(1.0, 0.74, 0.16), emission_strength=3.6)
    paper_glow = gmat("CalderaShrine_LanternGlow", (1.0, 0.86, 0.48), roughness=0.14, emission_srgb=(1.0, 0.80, 0.36), emission_strength=2.6)

    body_parts = [
        # Deeply grounded stepped octagonal obsidian-and-brass dais (z = -0.60..0.60)
        add_prim("cyl", "Shrine_DaisLow", obsidian, loc=(0.0, 0.0, -0.10), radius=3.35, depth=1.00, vertices=8, bevel_w=0.04),
        add_prim("cyl", "Shrine_DaisTop", basalt, loc=(0.0, 0.0, 0.50), radius=2.68, depth=0.30, vertices=8, bevel_w=0.03),
        add_prim("torus", "Shrine_DaisBrassRim", bronze, loc=(0.0, 0.0, 0.64), major_radius=2.55, minor_radius=0.08, major_segments=24, minor_segments=8),
        # Central glowing hearth-rune pool right beneath floating CalderaEmberCore
        add_prim("cyl", "Shrine_HearthPool", lava_glass, loc=(0.0, 0.0, 0.66), radius=1.22, depth=0.08, vertices=16),
        add_prim("torus", "Shrine_PoolRing", bronze, loc=(0.0, 0.0, 0.70), major_radius=1.26, minor_radius=0.10, major_segments=20, minor_segments=8),
        # Upper octagonal pagoda eaves cornice & flared obsidian-and-brass lantern roof (peaking cleanly at ~5.20m!)
        add_prim("cyl", "Shrine_UpperRing", obsidian, loc=(0.0, 0.0, 3.42), radius=2.36, depth=0.34, vertices=8, bevel_w=0.03),
        add_prim("torus", "Shrine_BrassEaveRing", bronze, loc=(0.0, 0.0, 3.58), major_radius=2.32, minor_radius=0.09, major_segments=24, minor_segments=8),
        add_prim("cone", "Shrine_RoofLower", obsidian, loc=(0.0, 0.0, 3.98), radius1=2.76, radius2=1.42, depth=0.76, vertices=8, bevel_w=0.03),
        add_prim("cyl", "Shrine_RoofNeck", crimson, loc=(0.0, 0.0, 4.38), radius=1.28, depth=0.26, vertices=8),
        add_prim("cone", "Shrine_RoofUpper", basalt, loc=(0.0, 0.0, 4.66), radius1=1.52, radius2=0.22, depth=0.48, vertices=8, bevel_w=0.02),
        # Glowing brass lotus finial spire topping cleanly at z = 5.22m!
        add_prim("torus", "Shrine_LotusCollar", bronze, loc=(0.0, 0.0, 4.90), major_radius=0.28, minor_radius=0.06, major_segments=16, minor_segments=6),
        add_octa_crystal("Shrine_FinialFlameJewel", ember_core, (0.0, 0.0, 5.08), 0.16, 0.16, 0.18),
    ]

    # 4 Sculpted Obsidian-and-Brass Lantern Pillars & 4 Glowing Corner Ember Braziers!
    for ci in range(4):
        ang = math.radians(45.0 + ci * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = ca * 1.98, sa * 1.98
        body_parts.extend([
            add_prim("cyl", f"Shrine_PillarBase_{ci}", obsidian, loc=(px, py, 0.92), radius=0.28, depth=0.58, vertices=8, bevel_w=0.02),
            add_prim("cyl", f"Shrine_PillarShaft_{ci}", basalt, loc=(px, py, 2.15), radius=0.20, depth=2.18, vertices=8, bevel_w=0.02),
            add_prim("torus", f"Shrine_PillarBand_{ci}", crimson, loc=(px, py, 2.15), major_radius=0.23, minor_radius=0.048, major_segments=14, minor_segments=6),
            add_prim("cyl", f"Shrine_PillarCap_{ci}", bronze, loc=(px, py, 3.24), radius=0.30, depth=0.18, vertices=8),
            # Hanging warm amber paper shrine lantern under each eave corner!
            *add_hanging_lantern(f"Shrine_EaveLantern_{ci}", bronze, paper_glow, ca * 2.48, sa * 2.48, 3.55, chain_len=0.18, radius=0.17, accent_mat=crimson),
            # Ground corner volcanic brazier bowl
            *add_volcanic_brazier(f"Shrine_Brazier_{ci}", obsidian, bronze, lava_glass, ca * 2.75, sa * 2.75, 0.25, scale=0.68),
        ])

    # 8 radial brass ribs flaring along the octagonal roof ridges
    for ri in range(8):
        ang = ri * math.tau / 8.0 + math.pi / 8.0
        rx, ry = math.cos(ang) * 2.52, math.sin(ang) * 2.52
        body_parts.append(add_prim("sphere", f"Shrine_EaveTip_{ri}", bronze, loc=(rx, ry, 3.64), radius=0.10, segments=10, ring_count=6))

    body_obj = join_parts(body_parts, "CalderaLanternShrineBody", pivot=(0.0, 0.0, 0.0))

    # Separate cleanly-pivoted CalderaEmberCore hovering at center (0, 0, 2.15) for live bob/spin in WorldBuilder!
    c_z = 2.15
    core_parts = [
        add_octa_crystal("CalderaEmberCrystalMain", ember_core, (0.0, 0.0, c_z), 0.42, 0.42, 0.68),
        add_prim("torus", "CalderaEmberHaloA", bronze, loc=(0.0, 0.0, c_z), rot_deg=(66, 20, 0), major_radius=0.72, minor_radius=0.046, major_segments=26, minor_segments=8),
        add_prim("torus", "CalderaEmberHaloB", lava_glass, loc=(0.0, 0.0, c_z), rot_deg=(-58, -28, 0), major_radius=0.86, minor_radius=0.032, major_segments=26, minor_segments=8),
    ]
    for si in range(4):
        sa_ang = si * math.pi * 0.5
        core_parts.append(add_octa_crystal(
            f"CalderaEmberSpark_{si}",
            ember_core,
            (math.cos(sa_ang) * 0.68, math.sin(sa_ang) * 0.68, c_z + (0.16 if si % 2 == 0 else -0.16)),
            0.09, 0.09, 0.16,
        ))
    core_obj = join_parts(core_parts, "CalderaEmberCore", pivot=(0.0, 0.0, c_z))

    _, bounds_gd, verify_info = export_r53_glb(
        [body_obj, core_obj],
        "ghibli_caldera_lantern_shrine.glb",
        "GhibliCalderaLanternShrine_AO",
        ao_size=1024,
        dist=0.58,
        expected_nodes=["CalderaLanternShrineBody", "CalderaEmberCore"],
        preview_cfg={"cam_dist": 10.5, "cam_az_deg": -35.0, "cam_el_deg": 20.0, "target_z": 2.4},
    )

    return {
        "file": "ghibli_caldera_lantern_shrine.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "crystal_subnode_name": "CalderaEmberCore",
        "crystal_pivot_gd": bl_pt_to_gd(0.0, 0.0, c_z),
        "dais_radius": 3.35,
        "dais_top_y_gd": 0.65,
    }


# ===========================================================================
# 7. ghibli_volcanic_ember_cedar.glb
#    Volcanic Golden-Ember Cedar Tree (~6.8m tall, rooted -0.55m)
# ===========================================================================
def build_volcanic_ember_cedar():
    clear_scene()
    bark_dk = gmat("EmberCedar_BasaltBark", (0.24, 0.17, 0.16), roughness=0.86)
    bark_lt = gmat("EmberCedar_CharredTimber", (0.34, 0.23, 0.19), roughness=0.82)
    foliage_crim = gmat("EmberCedar_CrimsonFoliage", (0.78, 0.22, 0.15), roughness=0.66)
    foliage_amb = gmat("EmberCedar_AmberFoliage", (0.94, 0.45, 0.14), roughness=0.62)
    foliage_gold = gmat("EmberCedar_MoltenGoldCrown", (0.99, 0.72, 0.20), roughness=0.58)
    ember_bud = gmat("EmberCedar_FireflyEmberBud", (1.0, 0.80, 0.24), roughness=0.12, emission_srgb=(1.0, 0.76, 0.20), emission_strength=3.2)

    parts = []

    # 1. Four Gnarled Volcanic Buttress Roots plunged cleanly to z = -0.55m
    for ri in range(4):
        ang = math.radians(32.0 + ri * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, ty = -sa, ca
        r_pts = [
            Vector((ca * 0.22, sa * 0.22, 0.85)),
            Vector((ca * 0.68 + tx * 0.10, sa * 0.68 + ty * 0.10, 0.28)),
            Vector((ca * 1.18 + tx * 0.16, sa * 1.18 + ty * 0.16, -0.18)),
            Vector((ca * 1.50 + tx * 0.18, sa * 1.50 + ty * 0.18, -0.55)),
        ]
        parts.append(add_loft_tube(f"EmberRoot_{ri}", bark_dk, r_pts, [0.34, 0.26, 0.18, 0.10], n_seg=8))

    # 2. Gnarled S-Curved Dark-Basalt-Bark Cedar Trunk (z = -0.55..4.75m)
    trunk_pts = [
        Vector((0.0, 0.0, -0.55)),
        Vector((0.04, -0.02, 0.55)),
        Vector((0.14, 0.06, 1.75)),
        Vector((0.08, 0.14, 2.95)),
        Vector((-0.06, 0.05, 4.05)),
        Vector((0.0, 0.0, 4.78)),
    ]
    parts.append(add_loft_tube("EmberCedarTrunk", bark_dk, trunk_pts, [0.54, 0.44, 0.36, 0.30, 0.22, 0.14], n_seg=12, flute_amp=0.11, flute_freq=5))

    # 3. Five Sweeping Miyazaki Mountain-Cedar Boughs + Hanging Tiny Calcifer Firefly-Ember Buds!
    bough_specs = [
        (0.15, 2.85, 2.05, 3.55, foliage_crim),
        (1.42, 3.20, 1.92, 3.95, foliage_amb),
        (2.68, 2.95, 2.15, 3.65, foliage_crim),
        (3.92, 3.40, 1.88, 4.18, foliage_amb),
        (5.18, 3.10, 1.98, 3.85, foliage_crim),
    ]
    for bi, (ang, z0, reach, z1, fmat) in enumerate(bough_specs):
        ca, sa = math.cos(ang), math.sin(ang)
        b_pts = [
            Vector((ca * 0.22, sa * 0.22, z0)),
            Vector((ca * (reach * 0.54), sa * (reach * 0.54), z0 + (z1 - z0) * 0.62 + 0.18)),
            Vector((ca * reach, sa * reach, z1)),
        ]
        parts.append(add_loft_tube(f"EmberBough_{bi}", bark_lt, b_pts, [0.20, 0.14, 0.08], n_seg=8))
        # Tiered lush volcanic-autumn cloud puffs crowning each sweeping bough!
        px, py = ca * (reach * 0.88), sa * (reach * 0.88)
        parts.append(add_soft_puff(f"EmberPuffLow_{bi}", fmat, (px, py, z1 + 0.35), scale=(1.18, 1.12, 0.62), seed=5700 + bi, wob=0.12))
        parts.append(add_soft_puff(f"EmberPuffMid_{bi}", foliage_amb if fmat == foliage_crim else foliage_gold, (px * 0.85, py * 0.85, z1 + 0.72), scale=(0.88, 0.84, 0.48), seed=5720 + bi, wob=0.11))
        # Tiny glowing Calcifer firefly-ember buds nestled beneath bough tips!
        for ei in range(2):
            e_ang = ang + (0.28 if ei == 0 else -0.28)
            er = reach * (0.72 + ei * 0.24)
            parts.append(add_prim("sphere", f"EmberBud_{bi}_{ei}", ember_bud, loc=(math.cos(e_ang) * er, math.sin(e_ang) * er, z1 - 0.08 + ei * 0.28), radius=0.095, segments=8, ring_count=6))

    # 4. Mid & Upper Sunlit Crimson-Amber-Gold Layered Cedar Canopy Peaking Cleanly at ~6.80m!
    for ci in range(5):
        ang = ci * math.tau / 5.0 + 0.55
        r = 1.18
        parts.append(add_soft_puff(
            f"EmberTierUpper_{ci}",
            foliage_amb if ci % 2 == 0 else foliage_gold,
            (math.cos(ang) * r, math.sin(ang) * r, 5.18 + (ci % 2) * 0.28),
            scale=(1.12, 1.06, 0.64),
            seed=5750 + ci,
            wob=0.11,
        ))
    parts.append(add_soft_puff("EmberCrownCore", foliage_amb, (0.0, 0.0, 5.55), scale=(1.38, 1.32, 0.78), seed=5780, wob=0.10))
    parts.append(add_soft_puff("EmberCrownPeak", foliage_gold, (0.08, -0.06, 6.22), scale=(1.04, 0.98, 0.58), seed=5781, wob=0.09))
    # Extra crown & lower-canopy firefly-ember buds glimmering visibly at player eye-level!
    for ki in range(4):
        ang = ki * math.pi * 0.5 + 0.4
        parts.append(add_prim("sphere", f"EmberCrownBud_{ki}", ember_bud, loc=(math.cos(ang) * 1.08, math.sin(ang) * 1.08, 5.75 + (ki % 2) * 0.35), radius=0.095, segments=8, ring_count=6))
    for li in range(6):
        ang = li * math.tau / 6.0 + 0.25
        parts.append(add_prim("sphere", f"EmberHangBud_{li}", ember_bud, loc=(math.cos(ang) * 2.15, math.sin(ang) * 2.15, 3.22 + (li % 2) * 0.25), radius=0.11, segments=8, ring_count=6))

    joined = join_parts(parts, "GhibliVolcanicEmberCedar")
    _, bounds_gd, verify_info = export_r53_glb(
        [joined],
        "ghibli_volcanic_ember_cedar.glb",
        "GhibliVolcanicEmberCedar_AO",
        ao_size=512,
        dist=0.58,
        preview_cfg={"cam_dist": 11.5, "cam_az_deg": -35.0, "cam_el_deg": 18.0, "target_z": 3.2},
    )

    return {
        "file": "ghibli_volcanic_ember_cedar.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "trunk_collider": {"radius": 0.48, "height": 4.2, "center_y": 2.1},
    }


def main():
    only = {a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")}
    specs = {}
    builders = [
        ("caldera_forge", build_volcanic_caldera_forge),
        ("kiki_bakery", build_enterable_kiki_bakery),
        ("bathhouse", build_enterable_bathhouse_pavilion),
        ("magma_boss", build_magma_colossus_boss),
        ("geyser", build_basalt_geyser_spire),
        ("shrine", build_caldera_lantern_shrine),
        ("ember_cedar", build_volcanic_ember_cedar),
    ]
    for key, fn in builders:
        if only and key not in only:
            continue
        print(f"\n[R53_CALDERA] === Building {key} ===")
        specs[key] = fn()

    print("\n================ R53_GODOT_COLLIDER_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_R53_GODOT_COLLIDER_SPECS ================\n")
    print("[R53_CALDERA] ALL REQUESTED ROUND 53 STUDIO GHIBLI GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
