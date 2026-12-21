"""
AAA Grand 2-Story Studio Ghibli Architecture Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 3 NEW Flagship Grand 2-Story Enterable .glb buildings into
assets/models/custom/ (NEVER touching any existing .glb or .gd files!):
  1. ghibli_grand_tavern_2f.glb       — Crown Forge & Highland Forge Centerpiece
                                        (14.4m W x 12.0m D main + 3.2m Front Sniper Balcony,
                                        floor1_y=0.35, floor2_y=4.55, roof ridge ~10.8m, facing +Z)
  2. ghibli_grand_alpine_lodge_2f.glb — Timberwood Alpine Centerpiece
                                        (14.2m W x 11.8m D main + 3.2m Front Sniper Balcony,
                                        floor1_y=0.35, floor2_y=4.55, roof ridge ~10.6m, facing +Z)
  3. ghibli_grand_bazaar_villa_2f.glb — Sunstone Autumn & Oasis Bazaar Centerpiece
                                        (14.4m W x 12.0m D main + 3.2m Front Sniper Terrace,
                                        floor1_y=0.35, floor2_y=4.55, dome apex ~10.4m, facing +Z)

AAA THIRD-PERSON BATTLE ROYALE ARCHITECTURE FEATURES (ALL 3 BUILDINGS):
  - Floor 1 ceiling height: 4.00m (floor1_y=0.35, slab 4.25..4.55, floor2_y=4.55)
  - Twin wide open Floor 1 double-archways (Front +Z & Rear -Z): 3.20m W x 3.20m H (0 blocking polys!)
  - Wide 2.10m interior staircase (<= 28 deg slope!) along -X wall climbing through a clean open
    stairwell cutout straight onto Floor 2 (floor2_y=4.55)
  - REAL HOLLOW walkable 2nd-floor interior room (y = 4.55..8.45, 3.90m tall walls + vaulted ceiling!)
  - 4 WIDE OPEN waist-high tactical firing windows on Floor 2 (2.40m W x 1.95m H, solid 1.05m sill
    y=4.55..5.60, 100% OPEN aperture y=5.60..7.55 — 0 glass/mullion/wall polys!)
  - Wide open Front +Z Balcony Archway (3.00m W x 3.10m H) leading onto a spacious 3.20m-deep
    Sniper Balcony (y=4.55) with low 0.95m balustrade for downward peeking OR Sky-Glider leaps!
  - Millimeter-exact Python clear-volume verification on BOTH mesh polygons AND Godot collider boxes!

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python scripts/blender/build_aaa_grand_two_story_houses.py
  Optional flags:
    --only=grand_tavern_2f   (or grand_alpine_lodge_2f, grand_bazaar_villa_2f)
    --render-previews        (renders silent Cycles OptiX exterior + 2F interior previews into %TEMP%/aaa_2f_previews/)

CRITICAL BLENDER 5.3 PBR RULE:
  ALWAYS calls gpu_utils.bake_ao_and_wire_gltf(..., multiply_into_albedo=False) so vibrant painted
  Ghibli baseColorFactor PBR colors are preserved AND OptiX occlusionTexture is wired cleanly
  (strictly verified baseColorTex=0, occTex>0, nullMatPrims=0 on every single GLB!).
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
from mathutils import Euler, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "aaa_2f_previews")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# COORDINATE CONVERSION (Blender Z-up -> Godot glTF Y-up)
#   X_gd = +X_bl,  Y_gd = +Z_bl,  Z_gd = -Y_bl
#   Facing +Z in Godot == -Y in Blender (Front); -Z in Godot == +Y in Blender (Rear)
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
        "bl_bounds": [
            round(min(x0, x1), 3), round(max(x0, x1), 3),
            round(min(y0, y1), 3), round(max(y0, y1), 3),
            round(min(z0, z1), 3), round(max(z0, z1), 3),
        ],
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
    roughness=0.64,
    metallic=0.02,
    spec=0.25,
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


def add_box(name, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.020):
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
    bw = min(bevel_w, sx * 0.14, sy * 0.14, sz * 0.14)
    if bw > 0.002:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bw
        bev.segments = 1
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
            vertices=kw.get("vertices", 14),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 14),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 16),
            ring_count=kw.get("ring_count", 10),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 20),
            minor_segments=kw.get("minor_segments", 8),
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
        bev.segments = 1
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


def add_strut(name, mat, p0, p1, radius=0.06, vertices=8):
    """Cylinder connecting exact 3D endpoints p0 -> p1."""
    v0 = Vector(p0)
    v1 = Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v0 + v1) * 0.5
    q = diff.normalized().to_track_quat("Z", "Y")
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = q.to_euler()
    obj.data.materials.append(mat)
    set_smooth(obj, True)
    return obj


def add_beam_rect(name, mat, p0, p1, width=0.16, depth=0.16, bevel_w=0.012):
    """Rectangular timber/stone beam connecting exact 3D endpoints p0 -> p1."""
    v0 = Vector(p0)
    v1 = Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v0 + v1) * 0.5
    q = diff.normalized().to_track_quat("Z", "Y")
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, depth, length)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = q.to_euler()
    if bevel_w > 0.002:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = min(bevel_w, width * 0.15, depth * 0.15)
        bev.segments = 1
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


def add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.11, subdivisions=2, flatten_bot=0.76):
    obj = add_prim("ico", name, mat, loc=loc, scale=scale, subdivisions=subdivisions)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0.0:
            v.co.z *= flatten_bot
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


def add_gable_triangle(name, mat, y0, y1, half_w, z_base, z_apex):
    """Solid extruded triangular gable wall at Y in [y0..y1], X in [-half_w..+half_w], Z in [z_base..z_apex]."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    vf = [bm.verts.new((-half_w, y0, z_base)), bm.verts.new((half_w, y0, z_base)), bm.verts.new((0.0, y0, z_apex))]
    vb = [bm.verts.new((-half_w, y1, z_base)), bm.verts.new((half_w, y1, z_base)), bm.verts.new((0.0, y1, z_apex))]
    bm.faces.new((vf[0], vf[1], vf[2]))
    bm.faces.new((vb[2], vb[1], vb[0]))
    for k in range(3):
        kn = (k + 1) % 3
        bm.faces.new((vf[k], vb[k], vb[kn], vf[kn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj, False)
    return obj


def add_arch_voussoirs(name, mat, cx, cy, z_spring, half_w, thickness, arch_h=0.42, axis="Y", n_seg=9, accent_mat=None):
    """Decorative curved arch ring strictly >= z_spring so opening beneath stays 100% open!"""
    parts = []
    for i in range(n_seg):
        a0 = math.pi * i / float(n_seg)
        a1 = math.pi * (i + 1) / float(n_seg)
        am = (a0 + a1) * 0.5
        du = (math.cos(a1) - math.cos(a0)) * (half_w + 0.08)
        dz = (math.sin(a1) - math.sin(a0)) * arch_h
        seg_len = math.hypot(du, dz) + 0.05
        ang = math.degrees(math.atan2(dz, du))
        u_pos = math.cos(am) * (half_w + 0.08)
        z_pos = z_spring + math.sin(am) * arch_h + 0.09
        m_use = accent_mat if (accent_mat is not None and i % 2 == 1) else mat
        if axis == "Y":
            parts.append(add_prim(
                "cube", f"{name}_V{i}", m_use,
                loc=(cx + u_pos, cy, z_pos),
                rot_deg=(0.0, -ang, 0.0),
                scale=(seg_len, thickness, 0.18),
                bevel_w=0.015,
            ))
        else:
            parts.append(add_prim(
                "cube", f"{name}_V{i}", m_use,
                loc=(cx, cy + u_pos, z_pos),
                rot_deg=(ang, 0.0, 0.0),
                scale=(thickness, seg_len, 0.18),
                bevel_w=0.015,
            ))
    return parts


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.20, radius=0.17, accent_mat=None):
    return [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.022, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.24, radius2=0.032, depth=0.13, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.21), scale=(radius, radius, radius * 1.22), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.35), major_radius=radius * 0.78, minor_radius=0.022, major_segments=12, minor_segments=6),
    ]


def add_railing_span(name, mat, p0, p1, z_base, height=0.95, post_step=1.15, finial_mat=None, picket_mat=None, thick=0.095):
    parts = []
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 0.05:
        return parts
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    # Top rail, mid rail, and bottom shoe rail
    parts.append(add_prim("cube", f"{name}_Top", mat, loc=(cx, cy, z_base + height - 0.045), rot_deg=(0, 0, ang), scale=(dist + 0.10, thick * 1.15, 0.09), bevel_w=0.012))
    parts.append(add_prim("cube", f"{name}_Mid", mat, loc=(cx, cy, z_base + height * 0.50), rot_deg=(0, 0, ang), scale=(dist + 0.04, thick * 0.72, 0.065), bevel_w=0.008))
    parts.append(add_prim("cube", f"{name}_Bot", mat, loc=(cx, cy, z_base + 0.085), rot_deg=(0, 0, ang), scale=(dist + 0.06, thick * 0.90, 0.08), bevel_w=0.008))
    # Major posts
    n_p = max(2, int(round(dist / post_step)) + 1)
    for i in range(n_p):
        t = i / float(n_p - 1)
        px = x0 + dx * t
        py = y0 + dy * t
        is_end = (i == 0 or i == n_p - 1)
        parts.append(add_prim(
            "cube", f"{name}_Post_{i}", mat,
            loc=(px, py, z_base + height * 0.5),
            rot_deg=(0, 0, ang),
            scale=(0.13 if is_end else 0.095, 0.13 if is_end else 0.095, height + 0.04),
            bevel_w=0.012,
        ))
        if finial_mat is not None and is_end:
            parts.append(add_prim("sphere", f"{name}_Fin_{i}", finial_mat, loc=(px, py, z_base + height + 0.08), scale=(0.085, 0.085, 0.10), segments=10, ring_count=6))
    # Intermediate balusters for rich Ghibli craftsmanship
    if picket_mat is not None:
        n_bal = max(2, int(dist / 0.38))
        for bi in range(1, n_bal):
            tb = bi / float(n_bal)
            bx = x0 + dx * tb
            by = y0 + dy * tb
            parts.append(add_prim("cyl", f"{name}_Bal_{bi}", picket_mat, loc=(bx, by, z_base + height * 0.5), radius=0.028, depth=height - 0.14, vertices=6))
    return parts


def add_interior_stair_flight(
    name, tread_mat, stringer_mat, rail_mat, finial_mat,
    x_center, y_foot, y_top, z_foot, z_top, width, n_steps=18,
    inner_rail_x=None, rail_h=0.92,
):
    """
    Wide, smooth interior staircase climbing strictly along -Y_bl (from y_foot -> y_top,
    where y_foot > y_top, so climbing from Rear toward Front!) along the -X wall.
    Inner side (+X edge) gets clean stringer carriage + handrail, strictly outside the
    walkable stair clearance corridor above the treads.
    """
    parts = []
    run = abs(y_foot - y_top)
    rise = z_top - z_foot
    step_y = (y_top - y_foot) / float(n_steps)  # negative (climbing toward -Y_bl)
    step_z = rise / float(n_steps)
    x0 = x_center - width * 0.5
    x1 = x_center + width * 0.5

    # Chunky beveled treads with deep supportive risers so zero gaps show from underneath!
    for i in range(n_steps):
        ya = y_foot + step_y * i
        yb = y_foot + step_y * (i + 1)
        zt = z_foot + step_z * (i + 1)
        zb = max(z_foot, zt - step_z - 0.24)
        # Overlap slightly along Y for watertight shadow-free treads
        y_lo = min(ya, yb) - 0.03
        y_hi = max(ya, yb) + 0.03
        parts.append(add_box(f"{name}_Step_{i}", tread_mat, x0, x1, y_lo, y_hi, zb, zt, bevel_w=0.014))

    # Twin sloped structural side stringer beams hugging outer (-X) and inner (+X) stair edges
    for stag, sx in [("WallSide", x0 + 0.06), ("OpenSide", x1 - 0.06)]:
        parts.append(add_beam_rect(
            f"{name}_Stringer_{stag}", stringer_mat,
            (sx, y_foot + 0.05, z_foot - 0.04),
            (sx, y_top - 0.05, z_top - 0.16),
            width=0.14, depth=0.34, bevel_w=0.012,
        ))

    # Sturdy vertical support columns under the open inner stringer so staircase feels anchored!
    for pi, frac in enumerate((0.35, 0.70, 0.96)):
        py = y_foot + (y_top - y_foot) * frac
        pz_top = z_foot + rise * frac - 0.22
        if pz_top > z_foot + 0.35:
            parts.append(add_box(
                f"{name}_SupportCol_{pi}", stringer_mat,
                x1 - 0.16, x1, py - 0.09, py + 0.09, z_foot, pz_top, bevel_w=0.012,
            ))

    # Sloped inner (+X) handrail + newel posts strictly aligned to stair edge x = inner_rail_x
    rx = inner_rail_x if inner_rail_x is not None else (x1 - 0.05)
    n_posts = 6
    for pi in range(n_posts):
        t = pi / float(n_posts - 1)
        py = y_foot + (y_top - y_foot) * t
        pz = z_foot + rise * t
        is_end = (pi == 0 or pi == n_posts - 1)
        parts.append(add_prim(
            "cube", f"{name}_RailPost_{pi}", rail_mat,
            loc=(rx, py, pz + rail_h * 0.5),
            scale=(0.11 if is_end else 0.075, 0.11 if is_end else 0.075, rail_h + 0.06),
            bevel_w=0.010,
        ))
        if finial_mat is not None and is_end:
            parts.append(add_prim("sphere", f"{name}_NewelFin_{pi}", finial_mat, loc=(rx, py, pz + rail_h + 0.09), radius=0.085, segments=10, ring_count=6))
    parts.append(add_strut(f"{name}_HandrailTop", rail_mat, (rx, y_foot, z_foot + rail_h), (rx, y_top, z_top + rail_h), radius=0.048, vertices=10))
    parts.append(add_strut(f"{name}_HandrailMid", rail_mat, (rx, y_foot, z_foot + rail_h * 0.54), (rx, y_top, z_top + rail_h * 0.54), radius=0.030, vertices=8))
    return parts


def add_open_window_trim(
    name, frame_mat, sill_mat, shutter_mat,
    axis, wall_mid, wall_thick, u0, u1, z_sill, z_head,
    exterior_sign, has_shutters=True, has_flowerbox=False, moss_mat=None, flower_mat=None,
    is_moorish_arch=False, arch_accent_mat=None,
):
    """
    Architectural trim around a 100% OPEN Floor 2 waist-high firing window!
    GUARANTEES ZERO polygons intrude into the open aperture [u0..u1] x [z_sill..z_head]!
    - axis == 'Y': wall runs along X (Front/Rear wall), u is X, wall_mid is Y_bl center.
    - axis == 'X': wall runs along Y (East/West wall), u is Y_bl, wall_mid is X center.
    - exterior_sign: -1 or +1 indicating the outward normal side of the wall.
    """
    parts = []
    half_t = wall_thick * 0.5
    ext_face = wall_mid + exterior_sign * half_t
    int_face = wall_mid - exterior_sign * half_t
    u_mid = (u0 + u1) * 0.5
    win_w = u1 - u0
    win_h = z_head - z_sill

    def place_box(tag, mat, ua, ub, wa, wb, za, zb, bw=0.014):
        if axis == "Y":
            parts.append(add_box(f"{name}_{tag}", mat, ua, ub, min(wa, wb), max(wa, wb), za, zb, bevel_w=bw))
        else:
            parts.append(add_box(f"{name}_{tag}", mat, min(wa, wb), max(wa, wb), ua, ub, za, zb, bevel_w=bw))

    # 1. Protruding tactical sill ledge strictly z <= z_sill!
    place_box(
        "SillLedge", sill_mat,
        u0 - 0.22, u1 + 0.22,
        int_face - exterior_sign * 0.06, ext_face + exterior_sign * 0.18,
        z_sill - 0.14, z_sill,
    )
    # 2. Heavy header lintel strictly z >= z_head!
    place_box(
        "HeaderBeam", frame_mat,
        u0 - 0.24, u1 + 0.24,
        int_face - exterior_sign * 0.05, ext_face + exterior_sign * 0.16,
        z_head, z_head + 0.20,
    )
    # 3. Flanking jamb pilasters strictly OUTSIDE [u0..u1]!
    place_box(
        "JambLo", frame_mat,
        u0 - 0.18, u0,
        int_face - exterior_sign * 0.04, ext_face + exterior_sign * 0.12,
        z_sill - 0.14, z_head + 0.18,
    )
    place_box(
        "JambHi", frame_mat,
        u1, u1 + 0.18,
        int_face - exterior_sign * 0.04, ext_face + exterior_sign * 0.12,
        z_sill - 0.14, z_head + 0.18,
    )
    # 4. Swung-open wooden shutters pinned flat against exterior wall strictly OUTSIDE [u0-0.18, u1+0.18]!
    if has_shutters and shutter_mat is not None:
        sh_w = 0.52
        sh_ext0 = ext_face + exterior_sign * 0.02
        sh_ext1 = ext_face + exterior_sign * 0.11
        place_box("ShutterLo", shutter_mat, u0 - 0.18 - sh_w, u0 - 0.18, sh_ext0, sh_ext1, z_sill + 0.04, z_head - 0.04, bw=0.010)
        place_box("ShutterHi", shutter_mat, u1 + 0.18, u1 + 0.18 + sh_w, sh_ext0, sh_ext1, z_sill + 0.04, z_head - 0.04, bw=0.010)
        # Cross slats on shutters for authentic Miyazaki charm
        for sz in (z_sill + 0.42, z_head - 0.42):
            place_box(f"ShutterBarLo_{sz:.1f}", frame_mat, u0 - 0.18 - sh_w + 0.04, u0 - 0.22, sh_ext0, ext_face + exterior_sign * 0.13, sz - 0.05, sz + 0.05, bw=0.006)
            place_box(f"ShutterBarHi_{sz:.1f}", frame_mat, u1 + 0.22, u1 + 0.18 + sh_w - 0.04, sh_ext0, ext_face + exterior_sign * 0.13, sz - 0.05, sz + 0.05, bw=0.006)

    # 5. Optional Moorish arched hood strictly >= z_head!
    if is_moorish_arch:
        if axis == "Y":
            parts.extend(add_arch_voussoirs(
                f"{name}_MoorArch", frame_mat, u_mid, ext_face + exterior_sign * 0.08,
                z_head, win_w * 0.5, 0.24, arch_h=0.46, axis="Y", n_seg=9, accent_mat=arch_accent_mat,
            ))
        else:
            parts.extend(add_arch_voussoirs(
                f"{name}_MoorArch", frame_mat, ext_face + exterior_sign * 0.08, u_mid,
                z_head, win_w * 0.5, 0.24, arch_h=0.46, axis="X", n_seg=9, accent_mat=arch_accent_mat,
            ))

    # 6. Optional hanging Miyazaki flowerbox strictly BELOW z_sill - 0.06!
    if has_flowerbox and moss_mat is not None:
        fb_w0 = ext_face + exterior_sign * 0.04
        fb_w1 = ext_face + exterior_sign * 0.38
        place_box("FlowerBox", frame_mat, u0 + 0.15, u1 - 0.15, fb_w0, fb_w1, z_sill - 0.44, z_sill - 0.14, bw=0.012)
        for fi in range(5):
            fu = u0 + 0.36 + (win_w - 0.72) * (fi / 4.0)
            fw = ext_face + exterior_sign * 0.22
            loc = (fu, fw, z_sill - 0.11) if axis == "Y" else (fw, fu, z_sill - 0.11)
            parts.append(add_soft_puff(f"{name}_FBLeaf_{fi}", moss_mat, loc, scale=(0.24, 0.20, 0.13), seed=200 + fi, wob=0.14))
            if flower_mat is not None and fi % 2 == 0:
                floc = (fu, fw + exterior_sign * 0.06, z_sill - 0.06) if axis == "Y" else (fw + exterior_sign * 0.06, fu, z_sill - 0.06)
                parts.append(add_prim("sphere", f"{name}_FBBloom_{fi}", flower_mat, loc=floc, radius=0.075, segments=8, ring_count=6))

    return parts


def build_common_two_story_shell(
    prefix,
    hx, hy, wt,
    balc_hx, balc_depth,
    stair_w, stair_y_foot, stair_y_top,
    win_fl_u, win_fr_u,
    mat_plinth, mat_floor1, mat_floor2, mat_balc_floor,
    mat_wall_f1, mat_wall_f2, mat_trim, mat_sill,
    mat_stair_tread, mat_stair_stringer, mat_rail, mat_finial, mat_picket,
    mat_shutter=None,
    mat_arch_accent=None,
    mat_moss=None, mat_flower=None,
    is_moorish=False,
    has_flowerboxes=False,
):
    """
    Builds the exact watertight hollow 2-story architectural shell & returns BOTH:
      - parts: list of Blender mesh objects
      - colliders: dict with exact Godot Y-up specs (floor_box, wall_boxes, deck_boxes, stair_ramps)
      - openings: list of clear-volume bounding boxes for strict polygon + collider verification!
    """
    parts = []
    wall_boxes = []
    deck_boxes = []
    stair_ramps = []

    ix = hx - wt
    iy = hy - wt
    f1_z = 0.35
    slab_z0 = 4.25
    f2_z = 4.55
    f2_top = 8.65     # AAA 4.10m tall Floor 2 walls for roomy 3rd-person camera!
    door_hw = 1.65    # 3.30m W x 3.25m H Floor 1 twin archways!
    door_top = 3.60
    balc_arch_hw = 1.60  # 3.20m W x 3.15m H Floor 2 Front Balcony archway!
    balc_arch_top = 7.70
    win_sill = 5.53   # 0.98m above floor2_y=4.55 (ideal Chibi downward firing angle + solid waist cover!)
    win_head = 7.58   # 2.05m tall wide open firing window!

    # Stairwell cutout along -X interior wall
    stair_x_ctr = -ix + stair_w * 0.5
    cutout_x1 = -ix + stair_w + 0.06  # clean 6cm clearance along inner edge
    cutout_y_rear = stair_y_foot + 0.15

    # AAA 2nd Way Up: Exterior East (+X) Side Landing + Exterior Staircase onto Floor 2!
    ext_stair_w = 1.95
    ext_stair_x0 = hx + 0.04
    ext_stair_x1 = ext_stair_x0 + ext_stair_w
    ext_stair_xc = (ext_stair_x0 + ext_stair_x1) * 0.5
    east_door_y0 = -3.80   # Front-East Floor 2 side doorway (2.60m W x 3.05m H) onto Exterior Landing!
    east_door_y1 = -1.20
    east_door_top = 7.60
    ext_land_y0 = -hy - balc_depth  # Connects seamlessly flush with Front Sniper Balcony!
    ext_land_y1 = -0.90
    ext_stair_y_top = -0.90
    ext_stair_y_foot = min(hy - 0.55, ext_stair_y_top + 7.45)  # ~29.4 deg smooth exterior ascent!
    # Rear-East Floor 2 firing window (clear of East side doorway!)
    east_win_y0 = 1.40
    east_win_y1 = 3.80
    # Dual Rear Floor 2 firing windows for full 360-degree town overwatch!
    win_rl_u = (-3.60, -1.20)
    win_rr_u = (1.60, 4.00)

    def add_wall(tag, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.0):
        parts.append(add_box(f"{prefix}_{tag}", mat, x0, x1, y0, y1, z0, z1, bevel_w=bevel_w))
        wall_boxes.append({"name": tag, **bl_box_to_gd(x0, x1, y0, y1, z0, z1)})

    def add_deck(tag, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.012):
        parts.append(add_box(f"{prefix}_{tag}", mat, x0, x1, y0, y1, z0, z1, bevel_w=bevel_w))
        deck_boxes.append({"name": tag, **bl_box_to_gd(x0, x1, y0, y1, z0, z1)})

    # ------------------------------------------------------------------
    # 1. GROUNDED STONE PLINTH & FLOOR 1 SURFACE (z = -1.10 .. +0.35)
    # ------------------------------------------------------------------
    plinth_hx = hx + 0.38
    plinth_hy = hy + 0.38
    parts.append(add_box(f"{prefix}_StonePlinth", mat_plinth, -plinth_hx, plinth_hx, -plinth_hy, plinth_hy, -1.10, 0.26, bevel_w=0.04))
    parts.append(add_box(f"{prefix}_Floor1Planks", mat_floor1, -ix - 0.12, ix + 0.12, -iy - 0.12, iy + 0.12, 0.24, f1_z, bevel_w=0.010))
    # Stone doorway thresholds flush at z=0.35
    parts.append(add_box(f"{prefix}_FrontThresh", mat_plinth, -door_hw - 0.25, door_hw + 0.25, -plinth_hy, -iy + 0.08, 0.22, f1_z, bevel_w=0.012))
    parts.append(add_box(f"{prefix}_RearThresh", mat_plinth, -door_hw - 0.25, door_hw + 0.25, iy - 0.08, plinth_hy, 0.22, f1_z, bevel_w=0.012))
    floor_box = bl_box_to_gd(-plinth_hx, plinth_hx, -plinth_hy, plinth_hy, -1.10, f1_z)

    # Gentle stone entry steps outside BOTH Front (-Y_bl / +Z_gd) & Rear (+Y_bl / -Z_gd) doors!
    step_out = plinth_hy + 0.92
    parts.append(add_box(f"{prefix}_FrontStep", mat_plinth, -door_hw - 0.22, door_hw + 0.22, -step_out, -plinth_hy, -1.10, 0.18, bevel_w=0.025))
    parts.append(add_box(f"{prefix}_RearStep", mat_plinth, -door_hw - 0.22, door_hw + 0.22, plinth_hy, step_out, -1.10, 0.18, bevel_w=0.025))
    stair_ramps.append({
        "name": "front_door_step",
        "start": bl_pt_to_gd(0.0, -(step_out + 0.12), 0.0),
        "end": bl_pt_to_gd(0.0, -(plinth_hy - 0.06), f1_z),
        "width": 3.20,
    })
    stair_ramps.append({
        "name": "rear_door_step",
        "start": bl_pt_to_gd(0.0, +(step_out + 0.12), 0.0),
        "end": bl_pt_to_gd(0.0, +(plinth_hy - 0.06), f1_z),
        "width": 3.20,
    })

    # ------------------------------------------------------------------
    # 2. FLOOR 1 HOLLOW WALLS (z = 0.35 .. 4.25, 3.20m W x 3.20m H twin doors!)
    # ------------------------------------------------------------------
    # Front (-Y_bl) wall split cleanly around [-1.60..+1.60] x [0.35..3.55]
    add_wall("f1_front_L", mat_wall_f1, -hx, -door_hw, -hy, -iy, f1_z, slab_z0)
    add_wall("f1_front_R", mat_wall_f1, door_hw, hx, -hy, -iy, f1_z, slab_z0)
    add_wall("f1_front_lintel", mat_wall_f1, -door_hw, door_hw, -hy, -iy, door_top, slab_z0)
    # Rear (+Y_bl) wall split cleanly around [-1.60..+1.60] x [0.35..3.55]
    add_wall("f1_rear_L", mat_wall_f1, -hx, -door_hw, iy, hy, f1_z, slab_z0)
    add_wall("f1_rear_R", mat_wall_f1, door_hw, hx, iy, hy, f1_z, slab_z0)
    add_wall("f1_rear_lintel", mat_wall_f1, -door_hw, door_hw, iy, hy, door_top, slab_z0)
    # Left (-X) & Right (+X) solid Floor 1 walls
    add_wall("f1_west", mat_wall_f1, -hx, -ix, -iy, iy, f1_z, slab_z0)
    add_wall("f1_east", mat_wall_f1, ix, hx, -iy, iy, f1_z, slab_z0)

    # Doorway jamb pilasters & arches strictly OUTSIDE [-1.60..+1.60] and >= 3.55m!
    for dtag, dy_mid, ext_s in [("Front", -hy + wt * 0.5, -1.0), ("Rear", hy - wt * 0.5, 1.0)]:
        ext_f = dy_mid + ext_s * (wt * 0.5)
        for sgn in (-1.0, 1.0):
            jx0 = sgn * door_hw - (0.24 if sgn < 0 else 0.0)
            jx1 = sgn * door_hw + (0.24 if sgn > 0 else 0.0)
            parts.append(add_box(f"{prefix}_{dtag}DoorJamb_{int(sgn)}", mat_trim, jx0, jx1, dy_mid - 0.30, dy_mid + 0.30, f1_z, door_top + 0.22, bevel_w=0.02))
        parts.append(add_box(f"{prefix}_{dtag}DoorBeam", mat_trim, -door_hw - 0.28, door_hw + 0.28, dy_mid - 0.30, dy_mid + 0.30, door_top, door_top + 0.24, bevel_w=0.02))
        parts.extend(add_arch_voussoirs(
            f"{prefix}_{dtag}DoorArch", mat_trim, 0.0, ext_f + ext_s * 0.08,
            door_top, door_hw, 0.28, arch_h=0.46 if is_moorish else 0.38, axis="Y", n_seg=9,
            accent_mat=mat_arch_accent,
        ))

    # ------------------------------------------------------------------
    # 3. FLOOR 2 SPLIT DECK SLABS (z = 4.25 .. 4.55) — OPEN STAIRWELL CUTOUT!
    # ------------------------------------------------------------------
    # Main Hall Slab (East of stairwell cutout: X in [cutout_x1 .. +hx], Y in [-hy .. +hy])
    add_deck("f2_main_hall_slab", mat_floor2, cutout_x1, hx, -hy, hy, slab_z0, f2_z)
    # Front-Left Stair Arrival Landing Slab (X in [-hx .. cutout_x1], Y in [-hy .. stair_y_top])
    add_deck("f2_stair_arrival_slab", mat_floor2, -hx, cutout_x1, -hy, stair_y_top, slab_z0, f2_z)
    # Rear-Left Corner Slab (X in [-hx .. cutout_x1], Y in [cutout_y_rear .. +hy])
    add_deck("f2_rear_left_slab", mat_floor2, -hx, cutout_x1, cutout_y_rear, hy, slab_z0, f2_z)
    # Front +Z Sniper Balcony Slab (deep cantilevered terrace at Y in [-hy - balc_depth .. -hy])
    balc_y_front = -hy - balc_depth
    add_deck("f2_front_sniper_balcony", mat_balc_floor, -balc_hx, balc_hx, balc_y_front, -hy, slab_z0, f2_z)
    # AAA Wrap-Around East Side Sniper Terrace & Exterior Stair Landing (connects Front Balcony -> East 2F Archway -> Exterior Stair!)
    add_deck("f2_east_side_terrace", mat_balc_floor, balc_hx, ext_stair_x1, balc_y_front, -hy, slab_z0, f2_z)
    add_deck("f2_east_stair_landing", mat_balc_floor, hx, ext_stair_x1, -hy, ext_land_y1, slab_z0, f2_z)
    # Grounded stone pad at base of Exterior East Staircase
    parts.append(add_box(f"{prefix}_ExtStairPad", mat_plinth, ext_stair_x0 - 0.12, ext_stair_x1 + 0.12, ext_stair_y_foot - 0.10, ext_stair_y_foot + 1.15, -1.10, f1_z, bevel_w=0.025))
    deck_boxes.append({"name": "ext_east_stair_pad", **bl_box_to_gd(ext_stair_x0 - 0.12, ext_stair_x1 + 0.12, ext_stair_y_foot - 0.10, ext_stair_y_foot + 1.15, -1.10, f1_z)})
    # Support columns under East Side Terrace & Landing
    for ey_c in (balc_y_front + 0.28, -hy + 0.15, ext_land_y1 - 0.22):
        parts.append(add_box(f"{prefix}_EastTerrPed_{ey_c:.1f}", mat_plinth, ext_stair_x1 - 0.42, ext_stair_x1, ey_c - 0.24, ey_c + 0.24, -1.10, 0.42, bevel_w=0.02))
        parts.append(add_prim("cube", f"{prefix}_EastTerrCol_{ey_c:.1f}", mat_trim, loc=(ext_stair_x1 - 0.21, ey_c, 2.34), scale=(0.34, 0.34, 3.86), bevel_w=0.018))
        wall_boxes.append({"name": f"east_terrace_col_{ey_c:+.1f}".replace(".", "_"), **bl_box_to_gd(ext_stair_x1 - 0.38, ext_stair_x1, ey_c - 0.20, ey_c + 0.20, 0.0, 4.25)})

    # Exposed Floor 1 interior ceiling joists strictly at z = 4.10 .. 4.25m (east of stairwell, well above 3.60m clear check!)
    for jy in (-3.60, -1.20, 1.20, 3.60):
        parts.append(add_box(f"{prefix}_F1CeilJoist_{jy:.1f}", mat_trim, cutout_x1 + 0.04, ix, jy - 0.10, jy + 0.10, 4.10, slab_z0, bevel_w=0.010))
    # Clean interior baseboard molding on both floors (0.04m proud, strictly hugging solid walls — split around ALL doorways!)
    for z_base, z_tag in [(f1_z, "F1"), (f2_z, "F2")]:
        if z_tag == "F2":
            parts.append(add_box(f"{prefix}_{z_tag}BaseEF", mat_trim, ix - 0.04, ix, -iy, east_door_y0, z_base, z_base + 0.16, bevel_w=0.008))
            parts.append(add_box(f"{prefix}_{z_tag}BaseEB", mat_trim, ix - 0.04, ix, east_door_y1, iy, z_base, z_base + 0.16, bevel_w=0.008))
        else:
            parts.append(add_box(f"{prefix}_{z_tag}BaseE", mat_trim, ix - 0.04, ix, -iy, iy, z_base, z_base + 0.16, bevel_w=0.008))
        parts.append(add_box(f"{prefix}_{z_tag}BaseW", mat_trim, -ix, -ix + 0.04, -iy, iy, z_base, z_base + 0.16, bevel_w=0.008))
        for btag, by_in, by_out in [("F", -iy, -iy + 0.04), ("B", iy - 0.04, iy)]:
            hw_open = door_hw if z_tag == "F1" else (balc_arch_hw if btag == "F" else 0.0)
            if hw_open > 0.1:
                parts.append(add_box(f"{prefix}_{z_tag}Base{btag}L", mat_trim, -ix, -hw_open, by_in, by_out, z_base, z_base + 0.16, bevel_w=0.008))
                parts.append(add_box(f"{prefix}_{z_tag}Base{btag}R", mat_trim, hw_open, ix, by_in, by_out, z_base, z_base + 0.16, bevel_w=0.008))
            else:
                parts.append(add_box(f"{prefix}_{z_tag}Base{btag}", mat_trim, -ix, ix, by_in, by_out, z_base, z_base + 0.16, bevel_w=0.008))
    # Interior corner pilasters on Floor 2 for rich handcrafted room framing!
    for csx in (-ix + 0.06, ix - 0.06):
        for csy in (-iy + 0.06, iy - 0.06):
            parts.append(add_box(f"{prefix}_F2IntCorner_{csx:.0f}_{csy:.0f}", mat_trim, csx - 0.09, csx + 0.09, csy - 0.09, csy + 0.09, f2_z, f2_top, bevel_w=0.010))

    # Decorative stringcourse band wrapping the exterior between Floor 1 & Floor 2
    parts.append(add_box(f"{prefix}_BeltCourseW", mat_trim, -hx - 0.14, -hx + 0.04, -hy - 0.14, hy + 0.14, slab_z0 - 0.04, f2_z + 0.04, bevel_w=0.015))
    parts.append(add_box(f"{prefix}_BeltCourseE", mat_trim, hx - 0.04, hx + 0.14, -hy - 0.14, hy + 0.14, slab_z0 - 0.04, f2_z + 0.04, bevel_w=0.015))
    parts.append(add_box(f"{prefix}_BeltCourseB", mat_trim, -hx - 0.14, hx + 0.14, hy - 0.04, hy + 0.14, slab_z0 - 0.04, f2_z + 0.04, bevel_w=0.015))
    parts.append(add_box(f"{prefix}_BalcRimF", mat_trim, -balc_hx - 0.10, ext_stair_x1 + 0.10, balc_y_front - 0.10, balc_y_front + 0.06, slab_z0 - 0.06, f2_z + 0.04, bevel_w=0.016))
    parts.append(add_box(f"{prefix}_BalcRimL", mat_trim, -balc_hx - 0.10, -balc_hx + 0.06, balc_y_front - 0.08, -hy + 0.06, slab_z0 - 0.06, f2_z + 0.04, bevel_w=0.016))
    parts.append(add_box(f"{prefix}_BalcRimR", mat_trim, ext_stair_x1 - 0.06, ext_stair_x1 + 0.10, balc_y_front - 0.08, ext_land_y1 + 0.06, slab_z0 - 0.06, f2_z + 0.04, bevel_w=0.016))

    # Portico Columns supporting the Front Sniper Balcony (wide open 5.0m center clear of Front doorway!)
    col_y = balc_y_front + 0.28
    for cx_col in (-balc_hx + 0.28, -2.55, 2.55, balc_hx - 0.28):
        parts.append(add_box(f"{prefix}_PorticoPed_{cx_col:.1f}", mat_plinth, cx_col - 0.28, cx_col + 0.28, col_y - 0.28, col_y + 0.28, -1.10, 0.42, bevel_w=0.025))
        parts.append(add_prim("cube", f"{prefix}_PorticoCol_{cx_col:.1f}", mat_trim, loc=(cx_col, col_y, 2.34), scale=(0.36, 0.36, 3.86), bevel_w=0.02))
        parts.append(add_box(f"{prefix}_PorticoCap_{cx_col:.1f}", mat_sill, cx_col - 0.26, cx_col + 0.26, col_y - 0.26, col_y + 0.26, 4.08, 4.26, bevel_w=0.018))
        # Diagonal knee-braces supporting balcony joists
        parts.append(add_beam_rect(f"{prefix}_PorticoBrace_{cx_col:.1f}", mat_trim, (cx_col, col_y + 0.14, 3.45), (cx_col, col_y + 0.92, 4.24), width=0.16, depth=0.16))
        wall_boxes.append({"name": f"portico_col_{cx_col:+.1f}".replace(".", "_"), **bl_box_to_gd(cx_col - 0.22, cx_col + 0.22, col_y - 0.22, col_y + 0.22, 0.0, 4.25)})

    # ------------------------------------------------------------------
    # 4. WIDE 2.10m INTERIOR STAIRCASE (<= 28 deg!) + FLOOR 2 GUARD RAILING
    # ------------------------------------------------------------------
    parts.extend(add_interior_stair_flight(
        f"{prefix}_IntStair", mat_stair_tread, mat_stair_stringer, mat_rail, mat_finial,
        x_center=stair_x_ctr,
        y_foot=stair_y_foot, y_top=stair_y_top,
        z_foot=f1_z, z_top=f2_z,
        width=stair_w, n_steps=18,
        inner_rail_x=cutout_x1 - 0.02,
        rail_h=0.92,
    ))
    stair_ramps.append({
        "name": "interior_2f_staircase",
        "start": bl_pt_to_gd(stair_x_ctr, stair_y_foot, f1_z),
        "end": bl_pt_to_gd(stair_x_ctr, stair_y_top, f2_z),
        "width": stair_w,
    })

    # Floor 2 Stairwell Guard Balustrade along open right edge & rear edge of stairwell cutout
    rail_x = cutout_x1 + 0.08
    parts.extend(add_railing_span(
        f"{prefix}_StairGuardLong", mat_rail,
        (rail_x, stair_y_top + 0.06), (rail_x, cutout_y_rear + 0.06),
        f2_z, height=0.92, post_step=1.35, finial_mat=mat_finial, picket_mat=mat_picket,
    ))
    parts.extend(add_railing_span(
        f"{prefix}_StairGuardRear", mat_rail,
        (-ix + 0.06, cutout_y_rear + 0.06), (rail_x, cutout_y_rear + 0.06),
        f2_z, height=0.92, post_step=1.10, finial_mat=mat_finial, picket_mat=mat_picket,
    ))
    # Clean guard colliders so players don't accidentally walk sideways into the stair hole
    wall_boxes.append({"name": "f2_stairwell_guard_long", **bl_box_to_gd(rail_x - 0.09, rail_x + 0.09, stair_y_top + 0.06, cutout_y_rear + 0.14, f2_z, f2_z + 0.92)})
    wall_boxes.append({"name": "f2_stairwell_guard_rear", **bl_box_to_gd(-ix, rail_x + 0.09, cutout_y_rear - 0.04, cutout_y_rear + 0.14, f2_z, f2_z + 0.92)})

    # 4b. AAA 2nd WAY UP: Exterior East Side Staircase climbing straight onto Floor 2 East Terrace!
    parts.extend(add_interior_stair_flight(
        f"{prefix}_ExtEastStair", mat_stair_tread, mat_stair_stringer, mat_rail, mat_finial,
        x_center=ext_stair_xc,
        y_foot=ext_stair_y_foot, y_top=ext_stair_y_top,
        z_foot=f1_z, z_top=f2_z,
        width=ext_stair_w, n_steps=16,
        inner_rail_x=ext_stair_x1 - 0.06,
        rail_h=0.92,
    ))
    stair_ramps.append({
        "name": "exterior_east_stair_approach",
        "start": bl_pt_to_gd(ext_stair_xc, ext_stair_y_foot + 1.25, 0.0),
        "end": bl_pt_to_gd(ext_stair_xc, ext_stair_y_foot + 0.10, f1_z),
        "width": ext_stair_w,
    })
    stair_ramps.append({
        "name": "exterior_east_2f_staircase",
        "start": bl_pt_to_gd(ext_stair_xc, ext_stair_y_foot, f1_z),
        "end": bl_pt_to_gd(ext_stair_xc, ext_stair_y_top, f2_z),
        "width": ext_stair_w,
    })
    # Outer East Terrace Balustrade (low 0.78m collider so players can peek & leap!)
    parts.extend(add_railing_span(
        f"{prefix}_EastTerrRailOut", mat_rail,
        (ext_stair_x1 - 0.10, balc_y_front + 0.12), (ext_stair_x1 - 0.10, ext_land_y1 - 0.04),
        f2_z, height=0.95, post_step=1.35, finial_mat=mat_finial, picket_mat=mat_picket,
    ))
    wall_boxes.append({"name": "east_terrace_rail_outer", **bl_box_to_gd(ext_stair_x1 - 0.24, ext_stair_x1, balc_y_front, ext_land_y1, f2_z, f2_z + 0.78)})

    # 4c. AAA FLOOR 2 MULTI-ROOM PARTITION ARCHWAY & INTERIOR TACTICAL COVER (PUBG / Fortnite Style!)
    #     Divides the huge Floor 2 hall cleanly at Y = +1.35m (Rear Room vs Front Overwatch Hall) with a WIDE 3.80m central archway
    #     + 2 waist-high (1.06m) sturdy interior cover counters so heroes can peek, reload & heal upstairs!
    part_y0, part_y1 = 0.55, 0.91
    part_open_x0, part_open_x1 = -1.60, 2.20
    # Left partition pier (strictly east of stairwell guard rail + wide walkway!)
    if part_open_x0 > rail_x + 0.90:
        add_wall("f2_partition_L", mat_wall_f2, rail_x + 0.75, part_open_x0, part_y0, part_y1, f2_z, f2_top)
        parts.append(add_box(f"{prefix}_PartTrimL", mat_trim, part_open_x0 - 0.14, part_open_x0, part_y0 - 0.06, part_y1 + 0.06, f2_z, f2_top, bevel_w=0.012))
    # Right partition pier (gives hard cover separating Front Overwatch from Rear Room!)
    add_wall("f2_partition_R", mat_wall_f2, part_open_x1, ix, part_y0, part_y1, f2_z, f2_top)
    parts.append(add_box(f"{prefix}_PartTrimR", mat_trim, part_open_x1, part_open_x1 + 0.14, part_y0 - 0.06, part_y1 + 0.06, f2_z, f2_top, bevel_w=0.012))
    # Overhead lintel beam spanning the wide interior room archway (Z >= 7.75m -> 3.20m headroom!)
    add_wall("f2_partition_lintel", mat_trim, part_open_x0, part_open_x1, part_y0, part_y1, 7.75, f2_top)
    # Tactical Waist-High Cover Desk #1 (Front-Right Overwatch Wing — cover behind Front-Right & East doorway!)
    cov1_x0, cov1_x1 = min(3.20, ix - 3.60), min(5.20, ix - 1.60)
    cov1_y0, cov1_y1 = -3.20, -2.25
    parts.append(add_box(f"{prefix}_F2CoverDeskBase1", mat_trim, cov1_x0 + 0.08, cov1_x1 - 0.08, cov1_y0 + 0.08, cov1_y1 - 0.08, f2_z, f2_z + 0.96, bevel_w=0.016))
    parts.append(add_box(f"{prefix}_F2CoverDeskTop1", mat_stair_tread, cov1_x0, cov1_x1, cov1_y0, cov1_y1, f2_z + 0.94, f2_z + 1.06, bevel_w=0.016))
    wall_boxes.append({"name": "f2_tactical_cover_front", **bl_box_to_gd(cov1_x0, cov1_x1, cov1_y0, cov1_y1, f2_z, f2_z + 1.06)})
    # Tactical Waist-High Cover Stack #2 (Rear Study Wing — cover facing Rear firing windows!)
    cov2_x0, cov2_x1 = -2.20, -0.35
    cov2_y0, cov2_y1 = 3.15, 4.05
    parts.append(add_box(f"{prefix}_F2CoverCrate2A", mat_trim, cov2_x0, cov2_x1, cov2_y0, cov2_y1, f2_z, f2_z + 1.04, bevel_w=0.018))
    parts.append(add_box(f"{prefix}_F2CoverCrate2Top", mat_stair_tread, cov2_x0 - 0.04, cov2_x1 + 0.04, cov2_y0 - 0.04, cov2_y1 + 0.04, f2_z + 0.96, f2_z + 1.08, bevel_w=0.014))
    wall_boxes.append({"name": "f2_tactical_cover_rear", **bl_box_to_gd(cov2_x0, cov2_x1, cov2_y0, cov2_y1, f2_z, f2_z + 1.08)})

    # ------------------------------------------------------------------
    # 5. FLOOR 2 REAL HOLLOW WALLS (z = 4.55 .. 8.45, 3.90m TALL!)
    #    - Front Balcony Archway: 3.00m W x 3.10m H (X in [-1.50..+1.50], Z in [4.55..7.65])
    #    - 4 Wide Open Waist-High Firing Windows: 2.40m W x 1.95m H (sill 4.55..5.60, OPEN 5.60..7.55)
    # ------------------------------------------------------------------
    wfl0, wfl1 = win_fl_u
    wfr0, wfr1 = win_fr_u

    # Front (-Y_bl) Floor 2 wall — 9 cleanly split non-overlapping boxes!
    add_wall("f2_front_pier_LL", mat_wall_f2, -hx, wfl0, -hy, -iy, f2_z, f2_top)
    add_wall("f2_front_sill_L", mat_wall_f2, wfl0, wfl1, -hy, -iy, f2_z, win_sill)
    add_wall("f2_front_head_L", mat_wall_f2, wfl0, wfl1, -hy, -iy, win_head, f2_top)
    add_wall("f2_front_pier_ML", mat_wall_f2, wfl1, -balc_arch_hw, -hy, -iy, f2_z, f2_top)
    add_wall("f2_front_arch_head", mat_wall_f2, -balc_arch_hw, balc_arch_hw, -hy, -iy, balc_arch_top, f2_top)
    add_wall("f2_front_pier_MR", mat_wall_f2, balc_arch_hw, wfr0, -hy, -iy, f2_z, f2_top)
    add_wall("f2_front_sill_R", mat_wall_f2, wfr0, wfr1, -hy, -iy, f2_z, win_sill)
    add_wall("f2_front_head_R", mat_wall_f2, wfr0, wfr1, -hy, -iy, win_head, f2_top)
    add_wall("f2_front_pier_RR", mat_wall_f2, wfr1, hx, -hy, -iy, f2_z, f2_top)

    # Balcony Archway trim strictly OUTSIDE [-1.50..+1.50] and >= 7.65m!
    fy_mid = -hy + wt * 0.5
    for sgn in (-1.0, 1.0):
        bx0 = sgn * balc_arch_hw - (0.20 if sgn < 0 else 0.0)
        bx1 = sgn * balc_arch_hw + (0.20 if sgn > 0 else 0.0)
        parts.append(add_box(f"{prefix}_BalcArchJamb_{int(sgn)}", mat_trim, bx0, bx1, fy_mid - 0.28, fy_mid + 0.28, f2_z, balc_arch_top + 0.20, bevel_w=0.016))
    parts.append(add_box(f"{prefix}_BalcArchBeam", mat_trim, -balc_arch_hw - 0.22, balc_arch_hw + 0.22, fy_mid - 0.28, fy_mid + 0.28, balc_arch_top, balc_arch_top + 0.22, bevel_w=0.016))
    parts.extend(add_arch_voussoirs(
        f"{prefix}_BalcArchRing", mat_trim, 0.0, -hy - 0.08,
        balc_arch_top, balc_arch_hw, 0.26, arch_h=0.44 if is_moorish else 0.36, axis="Y", n_seg=9,
        accent_mat=mat_arch_accent,
    ))

    # East (+X) Floor 2 wall — BOTH Front-East 2F Side Doorway [-3.80..-1.20] (onto Exterior Stair Terrace!) AND Rear-East Firing Window [1.40..3.80]!
    add_wall("f2_east_pier_FF", mat_wall_f2, ix, hx, -iy, east_door_y0, f2_z, f2_top)
    add_wall("f2_east_door_head", mat_wall_f2, ix, hx, east_door_y0, east_door_y1, east_door_top, f2_top)
    add_wall("f2_east_pier_MID", mat_wall_f2, ix, hx, east_door_y1, east_win_y0, f2_z, f2_top)
    add_wall("f2_east_sill", mat_wall_f2, ix, hx, east_win_y0, east_win_y1, f2_z, win_sill)
    add_wall("f2_east_head", mat_wall_f2, ix, hx, east_win_y0, east_win_y1, win_head, f2_top)
    add_wall("f2_east_pier_BB", mat_wall_f2, ix, hx, east_win_y1, iy, f2_z, f2_top)
    # East 2F Side Doorway Jambs & Beam
    ex_mid = hx - wt * 0.5
    parts.append(add_box(f"{prefix}_East2FDoorJambA", mat_trim, ex_mid - 0.28, ex_mid + 0.28, east_door_y0 - 0.18, east_door_y0, f2_z, east_door_top + 0.18, bevel_w=0.015))
    parts.append(add_box(f"{prefix}_East2FDoorJambB", mat_trim, ex_mid - 0.28, ex_mid + 0.28, east_door_y1, east_door_y1 + 0.18, f2_z, east_door_top + 0.18, bevel_w=0.015))
    parts.append(add_box(f"{prefix}_East2FDoorBeam", mat_trim, ex_mid - 0.28, ex_mid + 0.28, east_door_y0 - 0.20, east_door_y1 + 0.20, east_door_top, east_door_top + 0.20, bevel_w=0.015))

    # Rear (+Y_bl) Floor 2 wall — TWO Wide Firing Windows (win_rl_u & win_rr_u) for full rear overwatch!
    wrl0, wrl1 = win_rl_u
    wrr0, wrr1 = win_rr_u
    add_wall("f2_rear_pier_LL", mat_wall_f2, -hx, wrl0, iy, hy, f2_z, f2_top)
    add_wall("f2_rear_sill_L", mat_wall_f2, wrl0, wrl1, iy, hy, f2_z, win_sill)
    add_wall("f2_rear_head_L", mat_wall_f2, wrl0, wrl1, iy, hy, win_head, f2_top)
    add_wall("f2_rear_pier_MID", mat_wall_f2, wrl1, wrr0, iy, hy, f2_z, f2_top)
    add_wall("f2_rear_sill_R", mat_wall_f2, wrr0, wrr1, iy, hy, f2_z, win_sill)
    add_wall("f2_rear_head_R", mat_wall_f2, wrr0, wrr1, iy, hy, win_head, f2_top)
    add_wall("f2_rear_pier_RR", mat_wall_f2, wrr1, hx, iy, hy, f2_z, f2_top)

    # West (-X) Floor 2 solid wall along the interior staircase flank
    add_wall("f2_west_wall", mat_wall_f2, -hx, -ix, -iy, iy, f2_z, f2_top)

    # Window architectural frames, sills, open shutters & Moorish arches on ALL 5 open firing windows!
    win_defs = [
        ("WinFrontL", "Y", -hy + wt * 0.5, wfl0, wfl1, -1.0),
        ("WinFrontR", "Y", -hy + wt * 0.5, wfr0, wfr1, -1.0),
        ("WinEast", "X", hx - wt * 0.5, east_win_y0, east_win_y1, 1.0),
        ("WinRearL", "Y", hy - wt * 0.5, wrl0, wrl1, 1.0),
        ("WinRearR", "Y", hy - wt * 0.5, wrr0, wrr1, 1.0),
    ]
    for wtag, wax, wmid, wu0, wu1, wext in win_defs:
        # Keep lush hanging flowerboxes on exterior Rear windows (keep Front Balcony & East Stair Landing flush!)
        fb_here = has_flowerboxes and (wtag in ("WinRearL", "WinRearR"))
        parts.extend(add_open_window_trim(
            f"{prefix}_{wtag}", mat_trim, mat_sill, mat_shutter,
            axis=wax, wall_mid=wmid, wall_thick=wt,
            u0=wu0, u1=wu1, z_sill=win_sill, z_head=win_head,
            exterior_sign=wext,
            has_shutters=(not is_moorish and mat_shutter is not None),
            has_flowerbox=fb_here,
            moss_mat=mat_moss, flower_mat=mat_flower,
            is_moorish_arch=is_moorish,
            arch_accent_mat=mat_arch_accent,
        ))

    # ------------------------------------------------------------------
    # 6. FRONT & WRAP-AROUND EAST SNIPER BALCONY LOW 0.95m BALUSTRADE (visual 0.95m, collider 0.78m for easy Sky-Glider jump!)
    # ------------------------------------------------------------------
    by_rail = balc_y_front + 0.12
    bx_rail_l = -balc_hx + 0.12
    bx_rail_r = ext_stair_x1 - 0.10
    parts.extend(add_railing_span(
        f"{prefix}_BalcRailFront", mat_rail,
        (bx_rail_l, by_rail), (bx_rail_r, by_rail),
        f2_z, height=0.95, post_step=1.55, finial_mat=mat_finial, picket_mat=mat_picket,
    ))
    parts.extend(add_railing_span(
        f"{prefix}_BalcRailLeft", mat_rail,
        (bx_rail_l, by_rail), (bx_rail_l, -hy + 0.04),
        f2_z, height=0.95, post_step=1.15, finial_mat=mat_finial, picket_mat=mat_picket,
    ))
    # Low 0.78m balcony rail colliders -> reliable tactical low cover + effortless single-jump into Sky-Glider + clean downward aiming!
    wall_boxes.append({"name": "balc_rail_front", **bl_box_to_gd(-balc_hx, ext_stair_x1, balc_y_front, balc_y_front + 0.24, f2_z, f2_z + 0.78)})
    wall_boxes.append({"name": "balc_rail_left", **bl_box_to_gd(-balc_hx, -balc_hx + 0.24, balc_y_front, -hy, f2_z, f2_z + 0.78)})

    # Roof/attic ceiling cap collider strictly ABOVE f2_top=8.45 (z=8.50..8.95)
    deck_boxes.append({"name": "f2_roof_ceiling_cap", **bl_box_to_gd(-hx, hx, -hy, hy, f2_top + 0.05, f2_top + 0.50)})

    # ------------------------------------------------------------------
    # 7. MANDATORY CLEAR-VOLUME POLYGON & COLLIDER CHECK REGIONS
    # ------------------------------------------------------------------
    openings = [
        # Floor 1 wide open twin doorways (width >= 3.0m, y = 0.45..3.42)
        ("F1_FrontDoorway_+Z", -1.52, 1.52, -hy - 0.30, -iy + 0.25, 0.45, 3.45),
        ("F1_RearDoorway_-Z", -1.52, 1.52, iy - 0.25, hy + 0.30, 0.45, 3.45),
        ("F1_HallCenter", -3.40, 2.90, -4.40, 4.40, 0.45, 3.60),
        # Interior stairwell foot entry + arrival landing!
        ("Stair_FootEntry_F1", -ix + 0.12, cutout_x1 - 0.14, stair_y_foot + 0.16, iy - 0.12, 0.45, 3.95),
        ("Stair_TopArrival_F2", -ix + 0.12, cutout_x1 - 0.14, -iy + 0.12, stair_y_top - 0.12, 4.65, 7.60),
        # Floor 2 REAL HOLLOW Front Overwatch Lounge + Interior Partition Archway + Rear Room (strictly clear of cover counters!)
        ("F2_FrontLoungeClear", -2.40, 2.40, -4.60, 0.35, 4.65, 7.65),
        ("F2_PartitionArchway", part_open_x0 + 0.12, part_open_x1 - 0.12, part_y0 - 0.25, part_y1 + 0.25, 4.65, 7.65),
        ("F2_RearRoomClear", 0.15, min(5.20, ix - 1.20), 1.50, min(5.20, iy - 0.55), 4.65, 7.65),
        # Floor 2 Front Balcony Archway & East Side Terrace Doorway (2 Ways Up, 3 Ways Out!)
        ("F2_BalconyArchway_+Z", -1.50, 1.50, -hy - 0.32, -iy + 0.28, 4.65, 7.55),
        ("F2_EastSideDoorway_+X", ix - 0.30, hx + 0.35, east_door_y0 + 0.10, east_door_y1 - 0.10, 4.65, 7.50),
        # Floor 2 Front Sniper Balcony & Wrap-Around East Terrace walkable surface
        ("F2_FrontSniperBalcony", -balc_hx + 0.45, ext_stair_x1 - 0.40, balc_y_front + 0.40, -hy - 0.42, 4.65, 7.55),
        ("F2_EastLandingWalkway", hx + 0.42, ext_stair_x1 - 0.32, -hy + 0.12, ext_land_y1 - 0.18, 4.65, 7.55),
        # ALL 5 Floor 2 Waist-High Firing Windows (solid 0.98m sill, 2.05m open aperture y = 5.62..7.48)
        ("F2_Win1_FrontLeft", wfl0 + 0.08, wfl1 - 0.08, -hy - 0.40, -iy + 0.35, 5.62, 7.48),
        ("F2_Win2_FrontRight", wfr0 + 0.08, wfr1 - 0.08, -hy - 0.40, -iy + 0.35, 5.62, 7.48),
        ("F2_Win3_EastRear", ix - 0.35, hx + 0.40, east_win_y0 + 0.08, east_win_y1 - 0.08, 5.62, 7.48),
        ("F2_Win4_RearLeft", wrl0 + 0.08, wrl1 - 0.08, iy - 0.35, hy + 0.40, 5.62, 7.48),
        ("F2_Win5_RearRight", wrr0 + 0.08, wrr1 - 0.08, iy - 0.35, hy + 0.40, 5.62, 7.48),
    ]
    # Add 8 stepped headroom clear volumes along the ENTIRE interior staircase ascent (y = z_tread+0.15 .. 7.55)!
    n_sl = 8
    for si in range(n_sl):
        t0 = si / float(n_sl)
        t1 = (si + 1) / float(n_sl)
        sy0 = stair_y_foot + (stair_y_top - stair_y_foot) * t1  # more negative (higher step)
        sy1 = stair_y_foot + (stair_y_top - stair_y_foot) * t0  # more positive (lower step)
        z_tread_hi = f1_z + (f2_z - f1_z) * t1
        openings.append((
            f"Stair_AscentSlice_{si}",
            -ix + 0.14, cutout_x1 - 0.18,
            sy0 + 0.06, sy1 - 0.06,
            z_tread_hi + 0.16, 7.55,
        ))

    return parts, {
        "floor_y": f1_z,
        "floor2_y": f2_z,
        "floor_box": floor_box,
        "wall_boxes": wall_boxes,
        "deck_boxes": deck_boxes,
        "stair_ramps": stair_ramps,
        "stair_slope_deg": round(math.degrees(math.atan2(f2_z - f1_z, abs(stair_y_foot - stair_y_top))), 2),
    }, openings


def add_decorative_exterior_window(name, frame_mat, glass_mat, axis, ext_face, ext_sign, u_ctr, z_ctr, w=1.25, h=1.45, shutter_mat=None):
    """Flush exterior decorative glowing window for Floor 1 & West stairwell facade (never penetrates interior!)."""
    parts = []
    w0 = ext_face - ext_sign * 0.02
    w1 = ext_face + ext_sign * 0.11
    wg0 = ext_face + ext_sign * 0.01
    wg1 = ext_face + ext_sign * 0.06
    u0, u1 = u_ctr - w * 0.5, u_ctr + w * 0.5
    z0, z1 = z_ctr - h * 0.5, z_ctr + h * 0.5

    def pbox(tag, mat, ua, ub, wa, wb, za, zb, bw=0.010):
        if axis == "Y":
            parts.append(add_box(f"{name}_{tag}", mat, ua, ub, min(wa, wb), max(wa, wb), za, zb, bevel_w=bw))
        else:
            parts.append(add_box(f"{name}_{tag}", mat, min(wa, wb), max(wa, wb), ua, ub, za, zb, bevel_w=bw))

    pbox("Glass", glass_mat, u0 + 0.06, u1 - 0.06, wg0, wg1, z0 + 0.06, z1 - 0.06, bw=0.004)
    pbox("Sill", frame_mat, u0 - 0.12, u1 + 0.12, w0, ext_face + ext_sign * 0.16, z0 - 0.08, z0 + 0.06)
    pbox("Head", frame_mat, u0 - 0.12, u1 + 0.12, w0, ext_face + ext_sign * 0.14, z1 - 0.06, z1 + 0.10)
    pbox("SideL", frame_mat, u0 - 0.08, u0 + 0.07, w0, w1, z0, z1)
    pbox("SideR", frame_mat, u1 - 0.07, u1 + 0.08, w0, w1, z0, z1)
    # Cross mullions
    pbox("MullV", frame_mat, u_ctr - 0.035, u_ctr + 0.035, wg0, ext_face + ext_sign * 0.09, z0 + 0.05, z1 - 0.05, bw=0.005)
    pbox("MullH", frame_mat, u0 + 0.05, u1 - 0.05, wg0, ext_face + ext_sign * 0.09, z_ctr - 0.035, z_ctr + 0.035, bw=0.005)
    if shutter_mat is not None:
        pbox("ShL", shutter_mat, u0 - 0.44, u0 - 0.08, w0, ext_face + ext_sign * 0.10, z0 + 0.03, z1 - 0.03)
        pbox("ShR", shutter_mat, u1 + 0.08, u1 + 0.44, w0, ext_face + ext_sign * 0.10, z0 + 0.03, z1 - 0.03)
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


# ---------------------------------------------------------------------------
# STRICT CLEAR-VOLUME VERIFICATION (MESH POLYGONS + GODOT COLLIDER BOXES)
# ---------------------------------------------------------------------------
def verify_clear_volumes(objs, asset_name, openings, colliders=None):
    """Strictly assert ZERO mesh polygons AND ZERO wall/deck collider boxes penetrate any open volume."""
    eps = 0.04
    for op in openings:
        oname, x0, x1, y0, y1, z0, z1 = op
        bx0, bx1 = min(x0, x1) + eps, max(x0, x1) - eps
        by0, by1 = min(y0, y1) + eps, max(y0, y1) - eps
        bz0, bz1 = min(z0, z1) + eps, max(z0, z1) - eps

        # 1. Mesh polygon check (exact AABB + centroid/vertex + edge midpoint sampling)
        hits = 0
        sample_bbox = None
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
                    pts_check = [c] + pvs + [(pvs[k] + pvs[(k + 1) % len(pvs)]) * 0.5 for k in range(len(pvs))]
                    if any((bx0 < p.x < bx1 and by0 < p.y < by1 and bz0 < p.z < bz1) for p in pts_check):
                        hits += 1
                        if sample_bbox is None:
                            sample_bbox = (round(px0, 2), round(px1, 2), round(py0, 2), round(py1, 2), round(pz0, 2), round(pz1, 2))
                    else:
                        # Catch large wall/slab face spanning completely across the opening box!
                        # Check if face plane intersects the center point of the clear box
                        n = (pvs[1] - pvs[0]).cross(pvs[2] - pvs[0])
                        if n.length_squared > 1e-10:
                            n.normalize()
                            box_c = Vector(((bx0 + bx1) * 0.5, (by0 + by1) * 0.5, (bz0 + bz1) * 0.5))
                            box_r = Vector(((bx1 - bx0) * 0.5, (by1 - by0) * 0.5, (bz1 - bz0) * 0.5))
                            dist = abs((box_c - pvs[0]).dot(n))
                            proj_r = abs(n.x) * box_r.x + abs(n.y) * box_r.y + abs(n.z) * box_r.z
                            if dist < proj_r:
                                hits += 1
                                if sample_bbox is None:
                                    sample_bbox = (round(px0, 2), round(px1, 2), round(py0, 2), round(py1, 2), round(pz0, 2), round(pz1, 2))
        if hits > 0:
            raise RuntimeError(
                f"[CLEAR_VOLUME_MESH_BLOCKED] {asset_name} '{oname}' "
                f"X[{x0:.2f}..{x1:.2f}] Y[{y0:.2f}..{y1:.2f}] Z[{z0:.2f}..{z1:.2f}] has {hits} obstructing polygons! "
                f"(sample_bbox={sample_bbox})"
            )

        # 2. Godot wall_boxes & deck_boxes collider check
        if colliders is not None:
            for grp_key in ("wall_boxes", "deck_boxes"):
                for box in colliders.get(grp_key, []):
                    cx0, cx1, cy0, cy1, cz0, cz1 = box["bl_bounds"]
                    if cx1 > bx0 and cx0 < bx1 and cy1 > by0 and cy0 < by1 and cz1 > bz0 and cz0 < bz1:
                        raise RuntimeError(
                            f"[CLEAR_VOLUME_COLLIDER_BLOCKED] {asset_name} '{oname}' blocked by {grp_key}['{box['name']}'] "
                            f"{box['bl_bounds']}!"
                        )
        print(f"  [CLEAR_OK] {asset_name} -> {oname}: 0 blocking polys, 0 blocking colliders")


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
    with open(out_path, "rb") as f:
        magic, version, length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise RuntimeError(f"Invalid GLB header in {out_path}")
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        if chunk_type != b"JSON":
            raise RuntimeError(f"Missing JSON chunk in {out_path}")
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    mats = gltf.get("materials", [])
    base_color_tex = 0
    occ_tex = 0
    for m in mats:
        pbr = m.get("pbrMetallicRoughness", {})
        if "baseColorTexture" in pbr:
            base_color_tex += 1
        if "occlusionTexture" in m:
            occ_tex += 1

    null_mat_prims = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if "material" not in prim:
                null_mat_prims += 1

    if base_color_tex != 0:
        raise RuntimeError(f"[ALBEDO_CHECK FAIL] {os.path.basename(out_path)} baseColorTex={base_color_tex} (MUST BE 0!)")
    if occ_tex == 0:
        raise RuntimeError(f"[AO_CHECK FAIL] {os.path.basename(out_path)} occTex=0!")
    if null_mat_prims != 0:
        raise RuntimeError(f"[NULL_MAT FAIL] {os.path.basename(out_path)} nullMatPrims={null_mat_prims}!")

    nodes_map = {}
    for n in gltf.get("nodes", []):
        if n.get("name"):
            nodes_map[n["name"]] = [round(v, 3) for v in n.get("translation", [0.0, 0.0, 0.0])]
    if expected_nodes:
        for en in expected_nodes:
            if en not in nodes_map:
                raise RuntimeError(f"[NODE_CHECK FAIL] {os.path.basename(out_path)} missing node '{en}'")

    print(
        f"  [GLB_VERIFY OK] {os.path.basename(out_path)}: mats={len(mats)}, baseColorTex={base_color_tex}, "
        f"occTex={occ_tex}, nullMatPrims={null_mat_prims}, nodes={list(nodes_map.keys())}"
    )
    return {
        "mats": len(mats),
        "baseColorTex": base_color_tex,
        "occTex": occ_tex,
        "nullMatPrims": null_mat_prims,
        "nodes": nodes_map,
    }


def export_2f_glb(objs, glb_name, ao_name, openings, colliders, expected_nodes, ao_size=1024, dist=0.85):
    verify_clear_volumes(objs, glb_name, openings, colliders=colliders)
    bounds_gd = compute_bounds_gd(objs)
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=dist,
        multiply_into_albedo=False,  # MANDATORY vibrant Studio Ghibli PBR rule!
        skip_mat_keywords=("glow", "glass", "ember", "lantern", "brazier"),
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
        f"[AAA_2F] Exported {glb_name} ({size_bytes:,} B) | Godot AABB={bounds_gd['size']} "
        f"Y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]"
    )
    return out_path, bounds_gd, verify_info, size_bytes


# ===========================================================================
# 1. ghibli_grand_tavern_2f.glb (Crown Forge & Highland Forge Centerpiece)
#    14.4m W x 12.0m D main + 3.2m Front Sniper Balcony, ridge ~10.8m, facing +Z
# ===========================================================================
def build_grand_tavern_2f():
    clear_scene()
    hx, hy, wt = 9.20, 7.60, 0.46
    ix, iy = hx - wt, hy - wt
    balc_hx, balc_depth = 7.60, 3.60

    # Vibrant Studio Ghibli Miyazaki Tavern Palette
    stone = gmat("GrandTavern_WarmStone", (0.60, 0.58, 0.52), roughness=0.84)
    stone_dk = gmat("GrandTavern_ChimneyStone", (0.50, 0.49, 0.46), roughness=0.86)
    plaster = gmat("GrandTavern_SunlitCreamPlaster", (0.96, 0.92, 0.82), roughness=0.68)
    plaster_warm = gmat("GrandTavern_UpperPlaster", (0.98, 0.94, 0.84), roughness=0.66)
    timber_dk = gmat("GrandTavern_RoastedWalnutTimber", (0.40, 0.24, 0.14), roughness=0.64)
    oak_plank = gmat("GrandTavern_HoneyOakPlank", (0.74, 0.52, 0.28), roughness=0.58)
    oak_bar = gmat("GrandTavern_PolishedBarOak", (0.58, 0.35, 0.17), roughness=0.42, coat=0.22)
    tile_red = gmat("GrandTavern_TerracottaRoofTile", (0.84, 0.28, 0.18), roughness=0.54, coat=0.14)
    tile_ridge = gmat("GrandTavern_DeepTerracottaRidge", (0.64, 0.18, 0.12), roughness=0.52, coat=0.16)
    shutter_grn = gmat("GrandTavern_GhibliSageShutter", (0.28, 0.52, 0.36), roughness=0.60)
    brass = gmat("GrandTavern_TavernBrass", (0.95, 0.76, 0.26), roughness=0.24, metallic=0.72)
    iron = gmat("GrandTavern_WroughtIron", (0.24, 0.26, 0.30), roughness=0.44, metallic=0.64)
    ivy = gmat("GrandTavern_LushIvy", (0.26, 0.64, 0.28), roughness=0.72)
    bloom_red = gmat("GrandTavern_GeraniumRed", (0.92, 0.24, 0.24), roughness=0.50)
    carpet_red = gmat("GrandTavern_TavernCarpet", (0.74, 0.20, 0.18), roughness=0.76)
    lantern_glow = gmat("GrandTavern_BrassLanternGlow", (1.0, 0.88, 0.46), roughness=0.10, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.2)
    win_glow = gmat("GrandTavern_WarmWindowGlow", (1.0, 0.85, 0.40), roughness=0.12, emission_srgb=(1.0, 0.78, 0.28), emission_strength=2.5)

    parts, colliders, openings = build_common_two_story_shell(
        prefix="GTav",
        hx=hx, hy=hy, wt=wt,
        balc_hx=balc_hx, balc_depth=balc_depth,
        stair_w=2.25, stair_y_foot=5.10, stair_y_top=-3.70,
        win_fl_u=(-6.50, -3.90), win_fr_u=(3.90, 6.50),
        mat_plinth=stone, mat_floor1=oak_plank, mat_floor2=oak_plank, mat_balc_floor=oak_plank,
        mat_wall_f1=plaster, mat_wall_f2=plaster_warm, mat_trim=timber_dk, mat_sill=stone,
        mat_stair_tread=oak_plank, mat_stair_stringer=timber_dk, mat_rail=timber_dk,
        mat_finial=brass, mat_picket=oak_bar,
        mat_shutter=shutter_grn, mat_moss=ivy, mat_flower=bloom_red,
        is_moorish=False, has_flowerboxes=True,
    )

    # 1. Miyazaki Half-Timber Exterior Framing (Corner posts & top eaves at Z=8.65, ZERO crossing windows/East door!)
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            parts.append(add_box(f"GTav_CornerTimber_{sx:.0f}_{sy:.0f}", timber_dk, sx - 0.22, sx + 0.22, sy - 0.22, sy + 0.22, 0.30, 8.70, bevel_w=0.02))
    parts.append(add_box("GTav_TopPlateF", timber_dk, -hx - 0.16, hx + 0.16, -hy - 0.16, -hy + 0.08, 8.52, 8.76, bevel_w=0.015))
    parts.append(add_box("GTav_TopPlateB", timber_dk, -hx - 0.16, hx + 0.16, hy - 0.08, hy + 0.16, 8.52, 8.76, bevel_w=0.015))
    parts.append(add_box("GTav_TopPlateL", timber_dk, -hx - 0.16, -hx + 0.08, -hy - 0.16, hy + 0.16, 8.52, 8.76, bevel_w=0.015))
    parts.append(add_box("GTav_TopPlateR", timber_dk, hx - 0.08, hx + 0.16, -hy - 0.16, hy + 0.16, 8.52, 8.76, bevel_w=0.015))
    for vx in (-7.40, -2.60, 2.60, 7.40):
        parts.append(add_box(f"GTav_StudF_{vx:.1f}", timber_dk, vx - 0.10, vx + 0.10, -hy - 0.10, -hy + 0.04, 0.35, 8.65, bevel_w=0.012))
    for vx_b in (-7.40, -4.55, 0.20, 4.95, 7.40):
        z0_b = 4.55 if abs(vx_b) < 2.10 else 0.35
        parts.append(add_box(f"GTav_StudB_{vx_b:.1f}", timber_dk, vx_b - 0.10, vx_b + 0.10, hy - 0.04, hy + 0.10, z0_b, 8.65, bevel_w=0.012))
    for vy in (-5.20, -0.30, 5.20):
        parts.append(add_box(f"GTav_StudW_{vy:.1f}", timber_dk, -hx - 0.10, -hx + 0.04, vy - 0.10, vy + 0.10, 0.35, 8.65, bevel_w=0.012))
    # Corner X-braces strictly inside outer corner bays!
    for bay_x0, bay_x1 in [(-hx + 0.18, -7.45), (7.45, hx - 0.18)]:
        for z_lo, z_hi in [(0.45, 4.18), (4.62, 8.54)]:
            parts.append(add_beam_rect(f"GTav_KneeFA_{bay_x0:.1f}_{z_lo:.1f}", timber_dk, (bay_x0, -hy - 0.06, z_lo), (bay_x1, -hy - 0.06, z_hi), width=0.13, depth=0.13))
            parts.append(add_beam_rect(f"GTav_KneeFB_{bay_x0:.1f}_{z_lo:.1f}", timber_dk, (bay_x1, -hy - 0.06, z_lo), (bay_x0, -hy - 0.06, z_hi), width=0.13, depth=0.13))
            parts.append(add_beam_rect(f"GTav_KneeBA_{bay_x0:.1f}_{z_lo:.1f}", timber_dk, (bay_x0, hy + 0.06, z_lo), (bay_x1, hy + 0.06, z_hi), width=0.13, depth=0.13))
            parts.append(add_beam_rect(f"GTav_KneeBB_{bay_x0:.1f}_{z_lo:.1f}", timber_dk, (bay_x1, hy + 0.06, z_lo), (bay_x0, hy + 0.06, z_hi), width=0.13, depth=0.13))

    # Decorative warm glowing Floor 1 & West-stairwell exterior windows
    parts.extend(add_decorative_exterior_window("GTav_F1WinFL", timber_dk, win_glow, "Y", -hy, -1.0, -5.20, 2.25, 1.60, 1.55, shutter_grn))
    parts.extend(add_decorative_exterior_window("GTav_F1WinFR", timber_dk, win_glow, "Y", -hy, -1.0, 5.20, 2.25, 1.60, 1.55, shutter_grn))
    parts.extend(add_decorative_exterior_window("GTav_F1WinW", timber_dk, win_glow, "X", -hx, -1.0, -1.80, 2.25, 1.55, 1.55, shutter_grn))
    parts.extend(add_decorative_exterior_window("GTav_F2WinW_Stair", timber_dk, win_glow, "X", -hx, -1.0, -1.80, 6.50, 1.75, 1.80, shutter_grn))
    parts.extend(add_decorative_exterior_window("GTav_F1WinBL", timber_dk, win_glow, "Y", hy, 1.0, -5.20, 2.25, 1.50, 1.50, shutter_grn))
    parts.extend(add_decorative_exterior_window("GTav_F1WinBR", timber_dk, win_glow, "Y", hy, 1.0, 5.20, 2.25, 1.50, 1.50, shutter_grn))

    # 2. Sweeping Warm Red-Terracotta Ghibli Pitched Tile Roof (eaves cleanly >= 8.38m, ridge ~11.15m!)
    def tavern_roof_fn(u, v):
        y = (-hy - 1.25) + u * (2.0 * (hy + 1.25))
        s = (v - 0.5) * 2.0
        x = s * (hx + 1.35)
        t = abs(s)
        z = 8.38 + 2.68 * ((1.0 - t) ** 1.24) + 0.16 * (t ** 3.0)
        return (x, y, z)

    parts.append(add_grid("GTav_TerracottaRoof", tile_red, 16, 18, tavern_roof_fn, thickness=0.22))
    for ri in range(15):
        u_r = 0.02 + 0.96 * (ri / 14.0)
        for sgn in (-1.0, 1.0):
            ts = [0.02, 0.34, 0.68, 0.99]
            pts = []
            for tv in ts:
                v_par = 0.5 + sgn * 0.5 * tv
                rx, ry, rz = tavern_roof_fn(u_r, v_par)
                pts.append((rx, ry, rz + 0.11))
            for k in range(len(pts) - 1):
                parts.append(add_strut(f"GTav_TileRib_{ri}_{int(sgn)}_{k}", tile_ridge, pts[k], pts[k + 1], radius=0.078, vertices=6))
    for ri in range(12):
        ry = (-hy - 0.80) + ri * ((2.0 * (hy + 0.80)) / 11.0)
        for sgn in (-1.0, 1.0):
            parts.append(add_box(f"GTav_RafterTail_{ri}_{int(sgn)}", timber_dk, sgn * (hx + 0.02), sgn * (hx + 1.22), ry - 0.08, ry + 0.08, 8.26, 8.44, bevel_w=0.012))
    parts.append(add_prim("cyl", "GTav_RidgeTile", tile_ridge, loc=(0.0, 0.0, 11.12), rot_deg=(90, 0, 0), radius=0.20, depth=2.0 * (hy + 1.50), vertices=10))
    for fy in (-(hy + 1.52), hy + 1.52):
        parts.append(add_prim("sphere", f"GTav_RidgeFinial_{fy:.0f}", brass, loc=(0.0, fy, 11.14), radius=0.22, segments=10, ring_count=8))

    parts.append(add_gable_triangle("GTav_GableFront", plaster_warm, -hy, -iy, hx, 8.62, 11.02))
    parts.append(add_gable_triangle("GTav_GableRear", plaster_warm, iy, hy, hx, 8.62, 11.02))
    for gtag, gy in [("F", -hy - 0.08), ("B", hy + 0.08)]:
        parts.append(add_beam_rect(f"GTav_BargeL_{gtag}", timber_dk, (-hx - 1.28, gy, 8.44), (0.0, gy, 11.04), width=0.20, depth=0.24))
        parts.append(add_beam_rect(f"GTav_BargeR_{gtag}", timber_dk, (hx + 1.28, gy, 8.44), (0.0, gy, 11.04), width=0.20, depth=0.24))
        parts.append(add_beam_rect(f"GTav_GableStudL_{gtag}", timber_dk, (-3.20, gy, 8.66), (-3.20, gy, 10.05), width=0.14, depth=0.14))
        parts.append(add_beam_rect(f"GTav_GableStudR_{gtag}", timber_dk, (3.20, gy, 8.66), (3.20, gy, 10.05), width=0.14, depth=0.14))
        parts.append(add_prim("torus", f"GTav_AtticWinRim_{gtag}", timber_dk, loc=(0.0, gy, 9.62), rot_deg=(90, 0, 0), major_radius=0.64, minor_radius=0.09, major_segments=18, minor_segments=8))
        parts.append(add_prim("cyl", f"GTav_AtticWinGlow_{gtag}", win_glow, loc=(0.0, gy, 9.62), rot_deg=(90, 0, 0), radius=0.58, depth=0.12, vertices=16))

    for ty in (-3.80, 0.0, 3.80):
        parts.append(add_box(f"GTav_IntRafterTie_{ty:.0f}", timber_dk, -ix, ix, ty - 0.13, ty + 0.13, 8.72, 8.96, bevel_w=0.014))
        parts.append(add_prim("cube", f"GTav_IntKingPost_{ty:.0f}", timber_dk, loc=(0.0, ty, 9.85), scale=(0.24, 0.24, 1.95), bevel_w=0.012))

    # 3. Handcrafted Cobblestone Tavern Chimney placed cleanly on WEST (-X) flank (clear of East exterior staircase!)
    parts.append(add_box("GTav_ChimneyBase", stone_dk, -hx - 1.05, -hx + 0.05, 2.75, 4.55, -1.10, 4.50, bevel_w=0.04))
    parts.append(add_box("GTav_ChimneyShoulder", stone, -hx - 1.12, -hx + 0.08, 2.68, 4.62, 4.40, 4.66, bevel_w=0.025))
    parts.append(add_box("GTav_ChimneyShaft", stone_dk, -hx - 0.88, -hx + 0.05, 2.95, 4.35, 4.60, 10.65, bevel_w=0.03))
    for qz in (1.55, 3.05, 6.20, 7.85, 9.55):
        hw_q = 1.10 if qz < 4.5 else 0.94
        y0_q = 2.70 if qz < 4.5 else 2.88
        y1_q = 4.60 if qz < 4.5 else 4.42
        parts.append(add_box(f"GTav_ChimBand_{qz:.1f}", stone, -hx - hw_q, -hx + 0.04, y0_q, y1_q, qz, qz + 0.22, bevel_w=0.016))
    parts.append(add_box("GTav_ChimneyCap", stone, -hx - 1.02, -hx + 0.14, 2.82, 4.48, 10.60, 10.84, bevel_w=0.02))
    for cy_pot in (3.32, 3.98):
        parts.append(add_prim("cyl", f"GTav_ChimneyPot_{cy_pot:.1f}", tile_red, loc=(-hx - 0.42, cy_pot, 10.98), radius=0.18, depth=0.34, vertices=10))
        parts.append(add_prim("torus", f"GTav_ChimneyPotRim_{cy_pot:.1f}", brass, loc=(-hx - 0.42, cy_pot, 11.12), major_radius=0.18, minor_radius=0.035, major_segments=14, minor_segments=6))
    colliders["wall_boxes"].append({"name": "exterior_chimney", **bl_box_to_gd(-hx - 1.05, -hx, 2.75, 4.55, 0.0, 4.50)})

    # 4. Hanging Wrought-Iron & Brass Tavern Signboard on LEFT (-X) front portico corner (clear of East terrace!)
    sb_y = -hy - balc_depth - 0.08
    parts.append(add_strut("GTav_SignBracketTop", iron, (-balc_hx + 0.28, sb_y + 0.20, 3.85), (-balc_hx - 0.85, sb_y + 0.20, 3.85), radius=0.04, vertices=8))
    parts.append(add_strut("GTav_SignBracketDiag", iron, (-balc_hx + 0.28, sb_y + 0.20, 3.30), (-balc_hx - 0.65, sb_y + 0.20, 3.85), radius=0.032, vertices=8))
    parts.append(add_box("GTav_SignBoard", oak_bar, -balc_hx - 0.82, -balc_hx - 0.05, sb_y + 0.13, sb_y + 0.27, 3.00, 3.70, bevel_w=0.016))
    parts.append(add_prim("cyl", "GTav_SignEmblem", brass, loc=(-balc_hx - 0.435, sb_y + 0.12, 3.35), rot_deg=(90, 0, 0), radius=0.22, depth=0.06, vertices=14))
    parts.append(add_prim("cyl", "GTav_SignEmblemB", brass, loc=(-balc_hx - 0.435, sb_y + 0.28, 3.35), rot_deg=(90, 0, 0), radius=0.22, depth=0.06, vertices=14))

    # 5. Glowing Brass Lanterns on BOTH Floors + Balcony Corners!
    for sgn in (-1.0, 1.0):
        parts.extend(add_hanging_lantern(f"GTav_F1PorticoLant_{int(sgn)}", brass, lantern_glow, sgn * 2.35, -hy - 0.65, 4.22, chain_len=0.18, radius=0.17, accent_mat=iron))
        parts.extend(add_hanging_lantern(f"GTav_F1RearLant_{int(sgn)}", brass, lantern_glow, sgn * 2.30, hy + 0.48, 3.92, chain_len=0.16, radius=0.16, accent_mat=iron))
    parts.extend(add_hanging_lantern("GTav_F1CenterChandelier", brass, lantern_glow, 0.60, 0.0, 4.24, chain_len=0.16, radius=0.20, accent_mat=iron))
    parts.extend(add_hanging_lantern("GTav_F2ChandelierF", brass, lantern_glow, 0.85, -2.40, 8.72, chain_len=0.20, radius=0.22, accent_mat=iron))
    parts.extend(add_hanging_lantern("GTav_F2ChandelierB", brass, lantern_glow, 1.20, 3.50, 8.72, chain_len=0.20, radius=0.22, accent_mat=iron))
    for lx in (-balc_hx + 0.12, hx + 1.89):
        ly = -hy - balc_depth + 0.12
        parts.append(add_prim("cyl", f"GTav_BalcLampPole_{lx:.1f}", iron, loc=(lx, ly, 5.95), radius=0.048, depth=0.90, vertices=8))
        parts.append(add_prim("sphere", f"GTav_BalcLampOrb_{lx:.1f}", lantern_glow, loc=(lx, ly, 6.46), scale=(0.17, 0.17, 0.21), segments=10, ring_count=8))
        parts.append(add_prim("cone", f"GTav_BalcLampCap_{lx:.1f}", tile_red, loc=(lx, ly, 6.72), radius1=0.26, radius2=0.03, depth=0.14, vertices=8))

    # 6. Warm Wooden Tavern Interior Bar Counter (Floor 1 East tactical cover!)
    parts.append(add_box("GTav_BarBase", timber_dk, 4.65, 5.65, -2.35, 2.35, 0.35, 1.32, bevel_w=0.02))
    parts.append(add_box("GTav_BarTop", oak_bar, 4.52, 5.78, -2.45, 2.45, 1.30, 1.44, bevel_w=0.018))
    parts.append(add_box("GTav_BarShelfBack", timber_dk, ix - 0.62, ix, -2.40, 2.40, 0.35, 2.25, bevel_w=0.02))
    for ki, ky in enumerate((-1.40, 0.0, 1.40)):
        parts.append(add_prim("cyl", f"GTav_Keg_{ki}", oak_bar, loc=(ix - 0.34, ky, 1.65), rot_deg=(0, 90, 0), radius=0.28, depth=0.58, vertices=12))
        parts.append(add_prim("cyl", f"GTav_Mug_{ki}", brass, loc=(5.05, ky * 0.72, 1.54), radius=0.075, depth=0.18, vertices=10))
    colliders["wall_boxes"].append({"name": "f1_tavern_bar_cover", **bl_box_to_gd(4.52, 5.78, -2.45, 2.45, 0.35, 1.44)})

    # Rich woven tavern carpets flush on Floor 1 & Floor 2 + flat wall tapestries!
    parts.append(add_box("GTav_F1CarpetRim", brass, -1.80, 3.20, -2.80, 2.80, 0.35, 0.362, bevel_w=0.003))
    parts.append(add_box("GTav_F1Carpet", carpet_red, -1.65, 3.05, -2.65, 2.65, 0.35, 0.368, bevel_w=0.004))
    parts.append(add_box("GTav_F2CarpetRim", brass, -2.20, 2.40, -4.40, 0.40, 4.55, 4.562, bevel_w=0.003))
    parts.append(add_box("GTav_F2Carpet", carpet_red, -2.05, 2.25, -4.25, 0.25, 4.55, 4.568, bevel_w=0.004))
    for bi, by_t in enumerate((-2.2, 2.8)):
        parts.append(add_box(f"GTav_F2BannerRod_{bi}", timber_dk, -ix, -ix + 0.06, by_t - 0.65, by_t + 0.65, 7.72, 7.82, bevel_w=0.008))
        parts.append(add_box(f"GTav_F2BannerCloth_{bi}", carpet_red, -ix, -ix + 0.04, by_t - 0.52, by_t + 0.52, 6.15, 7.72, bevel_w=0.005))
        parts.append(add_box(f"GTav_F2BannerCrest_{bi}", brass, -ix, -ix + 0.055, by_t - 0.18, by_t + 0.18, 6.82, 7.18, bevel_w=0.005))

    # Lush balcony rail geranium flowerboxes hanging on OUTER front balcony edge
    by_fb = -hy - balc_depth
    for fbi, fx0 in enumerate((-5.60, 2.40)):
        fx1 = fx0 + 2.80
        parts.append(add_box(f"GTav_BalcFlowerBox_{fbi}", timber_dk, fx0, fx1, by_fb - 0.36, by_fb - 0.04, 4.68, 5.02, bevel_w=0.012))
        for fi in range(5):
            fu = fx0 + 0.28 + 2.24 * (fi / 4.0)
            parts.append(add_soft_puff(f"GTav_BalcFBLeaf_{fbi}_{fi}", ivy, (fu, by_fb - 0.20, 5.08), scale=(0.25, 0.20, 0.14), seed=150 + fbi * 10 + fi, wob=0.14))
            if fi % 2 == 0:
                parts.append(add_prim("sphere", f"GTav_BalcFBBloom_{fbi}_{fi}", bloom_red, loc=(fu, by_fb - 0.26, 5.14), radius=0.08, segments=8, ring_count=6))

    for ii, (ix_p, iy_p, iz_p) in enumerate([
        (-hx - 0.24, -hy - 0.18, 0.55), (-hx - 0.24, hy + 0.18, 0.55), (hx + 0.24, hy + 0.18, 0.55),
    ]):
        parts.append(add_soft_puff(f"GTav_CornerIvy_{ii}", ivy, (ix_p, iy_p, iz_p), scale=(0.55, 0.48, 0.42), seed=101 + ii, wob=0.14))

    body = join_parts(parts, "GrandTavern2FBody", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_2f_glb(
        [body], "ghibli_grand_tavern_2f.glb", "GhibliGrandTavern2F_AO",
        openings=openings, colliders=colliders, expected_nodes=["GrandTavern2FBody"],
    )

    return {
        "kind": "grand_tavern_2f",
        "file": "ghibli_grand_tavern_2f.glb",
        "path": "res://assets/models/custom/ghibli_grand_tavern_2f.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "clear_volumes_checked": len(openings),
        "stair_slope_deg": colliders["stair_slope_deg"],
        "floor_y": colliders["floor_y"],
        "floor2_y": colliders["floor2_y"],
        "floor_pos": colliders["floor_box"]["pos"],
        "floor_size": colliders["floor_box"]["size"],
        "wall_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["wall_boxes"]],
        "deck_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["deck_boxes"]],
        "stair_ramps": colliders["stair_ramps"],
        "chest_local": bl_pt_to_gd(1.10, 0.25, 0.36),
        "upper_chest_local": bl_pt_to_gd(3.40, 3.60, 4.57),
        "upper_pickup_local": bl_pt_to_gd(0.0, -9.40, 4.57),
        "upper_pickup_bonus_local": bl_pt_to_gd(-1.40, -1.60, 4.57),
        "balcony_leap_local": bl_pt_to_gd(0.0, -10.55, 4.57),
        "light_local": bl_pt_to_gd(0.60, 0.0, 3.35),
        "upper_light_local": bl_pt_to_gd(0.85, -0.50, 7.50),
        "light_col": [1.0, 0.86, 0.50],
    }


# ===========================================================================
# 2. ghibli_grand_alpine_lodge_2f.glb (Timberwood Alpine Centerpiece — AAA 18.0x14.8m!)
# ===========================================================================
def build_grand_alpine_lodge_2f():
    clear_scene()
    hx, hy, wt = 9.00, 7.40, 0.46
    ix, iy = hx - wt, hy - wt
    balc_hx, balc_depth = 7.40, 3.60

    frost_stone = gmat("AlpineLodge_FrostedGranite", (0.54, 0.57, 0.62), roughness=0.84)
    stone_dk = gmat("AlpineLodge_SlateFoundation", (0.42, 0.45, 0.50), roughness=0.86)
    cedar_dk = gmat("AlpineLodge_DarkAlpineCedar", (0.34, 0.21, 0.13), roughness=0.68)
    cedar_mid = gmat("AlpineLodge_WarmCedarLog", (0.48, 0.30, 0.18), roughness=0.64)
    pine_warm = gmat("AlpineLodge_HoneyPineInterior", (0.76, 0.55, 0.32), roughness=0.60)
    snow = gmat("AlpineLodge_SunlitAlpineSnow", (0.94, 0.97, 1.00), roughness=0.52, coat=0.14)
    slate_roof = gmat("AlpineLodge_EvergreenSlateRoof", (0.22, 0.35, 0.42), roughness=0.58)
    iron = gmat("AlpineLodge_WroughtIron", (0.24, 0.27, 0.32), roughness=0.42, metallic=0.65)
    brass = gmat("AlpineLodge_AlpineBrass", (0.94, 0.75, 0.26), roughness=0.25, metallic=0.72)
    evergreen = gmat("AlpineLodge_PineWreath", (0.18, 0.50, 0.26), roughness=0.70)
    berry_red = gmat("AlpineLodge_AlpineBerryRed", (0.86, 0.20, 0.18), roughness=0.48)
    hearth_glow = gmat("AlpineLodge_HearthEmberGlow", (1.0, 0.52, 0.16), roughness=0.14, emission_srgb=(1.0, 0.48, 0.12), emission_strength=3.6)
    lantern_glow = gmat("AlpineLodge_WarmLanternGlow", (1.0, 0.86, 0.42), roughness=0.10, emission_srgb=(1.0, 0.80, 0.30), emission_strength=3.2)
    win_glow = gmat("AlpineLodge_CabinWindowGlow", (1.0, 0.84, 0.38), roughness=0.12, emission_srgb=(1.0, 0.78, 0.28), emission_strength=2.4)
    ice_col = gmat("AlpineLodge_CrystalIcicle", (0.80, 0.94, 1.00), roughness=0.18, coat=0.40)

    parts, colliders, openings = build_common_two_story_shell(
        prefix="GAlp",
        hx=hx, hy=hy, wt=wt,
        balc_hx=balc_hx, balc_depth=balc_depth,
        stair_w=2.25, stair_y_foot=4.90, stair_y_top=-3.70,
        win_fl_u=(-6.30, -3.70), win_fr_u=(3.70, 6.30),
        mat_plinth=frost_stone, mat_floor1=pine_warm, mat_floor2=pine_warm, mat_balc_floor=cedar_mid,
        mat_wall_f1=cedar_mid, mat_wall_f2=cedar_mid, mat_trim=cedar_dk, mat_sill=frost_stone,
        mat_stair_tread=pine_warm, mat_stair_stringer=cedar_dk, mat_rail=cedar_dk,
        mat_finial=snow, mat_picket=cedar_mid,
        mat_shutter=slate_roof, mat_moss=evergreen, mat_flower=berry_red,
        is_moorish=False, has_flowerboxes=False,
    )

    for sx in (-hx, hx):
        for sy in (-hy, hy):
            parts.append(add_box(f"GAlp_CornerLog_{sx:.0f}_{sy:.0f}", cedar_dk, sx - 0.26, sx + 0.26, sy - 0.26, sy + 0.26, 0.30, 8.68, bevel_w=0.03))
            if sx < 0:
                for lz in (1.15, 2.35, 3.55, 5.25, 6.45, 7.65):
                    parts.append(add_prim("cyl", f"GAlp_NotchX_{sx:.0f}_{sy:.0f}_{lz:.1f}", cedar_dk, loc=(sx - 0.28, sy, lz), rot_deg=(0, 90, 0), radius=0.15, depth=0.46, vertices=8))
    for vx in (-7.20, -2.50, 2.50, 7.20):
        parts.append(add_box(f"GAlp_PilasterF_{vx:.1f}", cedar_dk, vx - 0.11, vx + 0.11, -hy - 0.10, -hy + 0.04, 1.55, 8.65, bevel_w=0.014))
    for vx_b in (-7.20, -4.40, 0.20, 4.80, 7.20):
        z0_b = 4.55 if abs(vx_b) < 2.10 else 1.55
        parts.append(add_box(f"GAlp_PilasterB_{vx_b:.1f}", cedar_dk, vx_b - 0.11, vx_b + 0.11, hy - 0.04, hy + 0.10, z0_b, 8.65, bevel_w=0.014))
    for vy in (-4.80, -0.30, 4.80):
        parts.append(add_box(f"GAlp_PilasterW_{vy:.1f}", cedar_dk, -hx - 0.10, -hx + 0.04, vy - 0.11, vy + 0.11, 1.55, 8.65, bevel_w=0.014))
    balc_y_f = -hy - balc_depth
    for gi in range(9):
        gx = -6.20 + gi * (12.40 / 8.0)
        parts.append(add_soft_puff(f"GAlp_BalcGarland_{gi}", evergreen, (gx, balc_y_f - 0.08, 4.98), scale=(0.48, 0.16, 0.18), seed=240 + gi, wob=0.14))
        if gi % 2 == 0:
            parts.append(add_prim("sphere", f"GAlp_BalcBerry_{gi}", berry_red, loc=(gx, balc_y_f - 0.18, 4.96), radius=0.07, segments=8, ring_count=6))

    for vx in (-5.20, 5.20):
        parts.append(add_beam_rect(f"GAlp_BalcStrutA_{vx:.0f}", cedar_dk, (vx, -hy - 0.05, 2.85), (vx - 0.90, balc_y_f + 0.35, 4.24), width=0.20, depth=0.20))
        parts.append(add_beam_rect(f"GAlp_BalcStrutB_{vx:.0f}", cedar_dk, (vx, -hy - 0.05, 2.85), (vx + 0.90, balc_y_f + 0.35, 4.24), width=0.20, depth=0.20))

    for sx0, sx1 in [(-hx - 0.08, -1.90), (1.90, hx + 0.08)]:
        parts.append(add_box(f"GAlp_StoneSkirtF_{sx0:.1f}", stone_dk, sx0, sx1, -hy - 0.12, -hy + 0.04, 0.35, 1.55, bevel_w=0.025))
        parts.append(add_box(f"GAlp_StoneSkirtB_{sx0:.1f}", stone_dk, sx0, sx1, hy - 0.04, hy + 0.12, 0.35, 1.55, bevel_w=0.025))
    parts.append(add_box("GAlp_StoneSkirtL", stone_dk, -hx - 0.12, -hx + 0.04, -hy - 0.08, hy + 0.08, 0.35, 1.55, bevel_w=0.025))

    parts.extend(add_decorative_exterior_window("GAlp_F1WinFL", cedar_dk, win_glow, "Y", -hy, -1.0, -5.00, 2.35, 1.45, 1.45, slate_roof))
    parts.extend(add_decorative_exterior_window("GAlp_F1WinFR", cedar_dk, win_glow, "Y", -hy, -1.0, 5.00, 2.35, 1.45, 1.45, slate_roof))
    parts.extend(add_decorative_exterior_window("GAlp_F1WinW", cedar_dk, win_glow, "X", -hx, -1.0, -1.60, 2.35, 1.50, 1.45, slate_roof))
    parts.extend(add_decorative_exterior_window("GAlp_F2WinW_Stair", cedar_dk, win_glow, "X", -hx, -1.0, -1.60, 6.50, 1.70, 1.75, slate_roof))
    parts.extend(add_decorative_exterior_window("GAlp_F1WinBL", cedar_dk, win_glow, "Y", hy, 1.0, -5.00, 2.35, 1.45, 1.45, slate_roof))
    parts.extend(add_decorative_exterior_window("GAlp_F1WinBR", cedar_dk, win_glow, "Y", hy, 1.0, 5.00, 2.35, 1.45, 1.45, slate_roof))

    def alpine_roof_fn(u, v):
        y = (-hy - 1.40) + u * (2.0 * (hy + 1.40))
        s = (v - 0.5) * 2.0
        x = s * (hx + 1.40)
        t = abs(s)
        z = 8.28 + 2.58 * ((1.0 - t) ** 1.15) + 0.14 * (t ** 3.0)
        return (x, y, z)

    def alpine_snow_fn(u, v):
        x, y, z = alpine_roof_fn(u, v)
        drift = 0.06 * math.sin(u * math.tau * 2.0) * math.cos(v * math.tau * 1.5)
        return (x * 0.996, y * 0.996, z + 0.24 + drift)

    parts.append(add_grid("GAlp_SlateRoof", slate_roof, 14, 16, alpine_roof_fn, thickness=0.22))
    parts.append(add_grid("GAlp_SnowBlanket", snow, 14, 16, alpine_snow_fn, thickness=0.20))
    parts.append(add_prim("cyl", "GAlp_RidgeLog", cedar_dk, loc=(0.0, 0.0, 10.76), rot_deg=(90, 0, 0), radius=0.18, depth=2.0 * (hy + 1.50), vertices=10))
    for gtag, gy in [("F", -hy - 1.38), ("B", hy + 1.38)]:
        parts.append(add_beam_rect(f"GAlp_HornL_{gtag}", cedar_dk, (-0.75, gy, 10.25), (0.50, gy, 11.30), width=0.15, depth=0.15))
        parts.append(add_beam_rect(f"GAlp_HornR_{gtag}", cedar_dk, (0.75, gy, 10.25), (-0.50, gy, 11.30), width=0.15, depth=0.15))

    parts.append(add_gable_triangle("GAlp_GableFront", cedar_mid, -hy, -iy, hx, 8.62, 10.88))
    parts.append(add_gable_triangle("GAlp_GableRear", cedar_mid, iy, hy, hx, 8.62, 10.88))
    for gtag, gy in [("F", -hy - 0.10), ("B", hy + 0.10)]:
        parts.append(add_beam_rect(f"GAlp_BargeL_{gtag}", cedar_dk, (-hx - 1.32, gy, 8.34), (0.0, gy, 10.90), width=0.20, depth=0.24))
        parts.append(add_beam_rect(f"GAlp_BargeR_{gtag}", cedar_dk, (hx + 1.32, gy, 8.34), (0.0, gy, 10.90), width=0.20, depth=0.24))
        parts.append(add_prim("torus", f"GAlp_AtticWinRim_{gtag}", cedar_dk, loc=(0.0, gy, 9.55), rot_deg=(90, 0, 0), major_radius=0.60, minor_radius=0.09, major_segments=18, minor_segments=8))
        parts.append(add_prim("cyl", f"GAlp_AtticWinGlow_{gtag}", win_glow, loc=(0.0, gy, 9.55), rot_deg=(90, 0, 0), radius=0.54, depth=0.12, vertices=16))

    for ii in range(10):
        iy_ic = (-hy - 0.90) + ii * ((2.0 * (hy + 0.90)) / 9.0)
        for sgn in (-1.0, 1.0):
            ic_len = 0.28 + 0.14 * ((ii % 3) * 0.5)
            parts.append(add_prim(
                "cone", f"GAlp_Icicle_{ii}_{int(sgn)}", ice_col,
                loc=(sgn * (hx + 1.28), iy_ic, 8.26 - ic_len * 0.5),
                rot_deg=(180, 0, 0), radius1=0.065, radius2=0.008, depth=ic_len, vertices=6,
            ))

    for si, (sx_p, sy_p, sz_p, ssc) in enumerate([
        (-hx - 0.30, -hy - 0.22, 0.38, (0.75, 0.62, 0.34)),
        (-hx - 0.30, hy + 0.22, 0.38, (0.78, 0.65, 0.36)),
        (hx + 0.30, hy + 0.22, 0.38, (0.74, 0.60, 0.34)),
        (-balc_hx + 0.12, balc_y_f - 0.08, 5.52, (0.34, 0.24, 0.14)),
        (hx + 1.88, balc_y_f - 0.08, 5.52, (0.34, 0.24, 0.14)),
    ]):
        parts.append(add_soft_puff(f"GAlp_SnowDrift_{si}", snow, (sx_p, sy_p, sz_p), scale=ssc, seed=201 + si, wob=0.12))

    for wtag, wy in [("F", -hy - 0.16), ("B", hy + 0.16)]:
        parts.append(add_prim("torus", f"GAlp_Wreath_{wtag}", evergreen, loc=(0.0, wy, 4.02), rot_deg=(90, 0, 0), major_radius=0.28, minor_radius=0.08, major_segments=16, minor_segments=8))
        for bi in range(6):
            ba = bi * math.tau / 6.0
            parts.append(add_prim("sphere", f"GAlp_Berry_{wtag}_{bi}", berry_red, loc=(math.cos(ba) * 0.28, wy + (-0.07 if wy < 0 else 0.07), 4.02 + math.sin(ba) * 0.28), radius=0.04, segments=8, ring_count=6))

    for ty in (-3.60, 0.0, 3.60):
        parts.append(add_box(f"GAlp_IntTie_{ty:.0f}", cedar_dk, -ix, ix, ty - 0.13, ty + 0.13, 8.72, 8.98, bevel_w=0.014))
        parts.append(add_prim("cube", f"GAlp_IntKingPost_{ty:.0f}", cedar_dk, loc=(0.0, ty, 9.75), scale=(0.22, 0.22, 1.65), bevel_w=0.012))

    parts.append(add_box("GAlp_F1RugRim", berry_red, -1.80, 3.10, -2.70, 2.70, 0.35, 0.362, bevel_w=0.003))
    parts.append(add_box("GAlp_F1Rug", evergreen, -1.64, 2.94, -2.54, 2.54, 0.35, 0.368, bevel_w=0.004))
    parts.append(add_box("GAlp_F2RugRim", berry_red, -2.10, 2.30, -4.20, 0.40, 4.55, 4.562, bevel_w=0.003))
    parts.append(add_box("GAlp_F2Rug", evergreen, -1.94, 2.14, -4.04, 0.24, 4.55, 4.568, bevel_w=0.004))
    for bi, by_t in enumerate((-2.2, 2.8)):
        parts.append(add_box(f"GAlp_F2TapRod_{bi}", cedar_dk, -ix, -ix + 0.06, by_t - 0.65, by_t + 0.65, 7.72, 7.82, bevel_w=0.008))
        parts.append(add_box(f"GAlp_F2TapCloth_{bi}", berry_red, -ix, -ix + 0.04, by_t - 0.52, by_t + 0.52, 6.15, 7.72, bevel_w=0.005))
        parts.append(add_box(f"GAlp_F2TapGold_{bi}", brass, -ix, -ix + 0.055, by_t - 0.20, by_t + 0.20, 6.82, 7.18, bevel_w=0.005))

    # 3. Frosted Stone Fireplace Chimney cleanly on WEST (-X) flank (clear of East exterior staircase!)
    parts.append(add_box("GAlp_ChimneyBase", frost_stone, -hx - 1.02, -hx + 0.06, 2.65, 4.45, -1.10, 4.50, bevel_w=0.04))
    parts.append(add_box("GAlp_ChimneyShoulder", stone_dk, -hx - 1.08, -hx + 0.10, 2.58, 4.52, 4.40, 4.65, bevel_w=0.02))
    parts.append(add_box("GAlp_ChimneyShaft", frost_stone, -hx - 0.86, -hx + 0.06, 2.85, 4.25, 4.55, 10.60, bevel_w=0.03))
    for qz in (1.55, 3.05, 6.25, 7.90, 9.55):
        hw_q = 1.06 if qz < 4.5 else 0.92
        y0_q = 2.60 if qz < 4.5 else 2.78
        y1_q = 4.50 if qz < 4.5 else 4.32
        parts.append(add_box(f"GAlp_ChimBand_{qz:.1f}", stone_dk, -hx - hw_q, -hx + 0.04, y0_q, y1_q, qz, qz + 0.22, bevel_w=0.015))
    parts.append(add_box("GAlp_ChimneyCap", stone_dk, -hx - 0.98, -hx + 0.14, 2.74, 4.36, 10.55, 10.78, bevel_w=0.02))
    parts.append(add_soft_puff("GAlp_ChimneySnow", snow, (-hx - 0.42, 3.55, 10.86), scale=(0.56, 0.72, 0.18), seed=219, wob=0.10))
    colliders["wall_boxes"].append({"name": "exterior_alpine_chimney", **bl_box_to_gd(-hx - 1.02, -hx, 2.65, 4.45, 0.0, 4.50)})

    # 4. Floor 1 Interior Crackling Stone Hearth + Tactical Timber War-Table Cover!
    parts.append(add_box("GAlp_HearthBack", frost_stone, ix - 0.85, ix, 2.40, 4.50, 0.35, 3.30, bevel_w=0.03))
    parts.append(add_box("GAlp_HearthMantel", cedar_dk, ix - 1.02, ix, 2.28, 4.62, 1.85, 2.06, bevel_w=0.018))
    parts.append(add_soft_puff("GAlp_HearthEmbers", hearth_glow, (ix - 0.62, 3.45, 0.62), scale=(0.30, 0.65, 0.24), seed=225, wob=0.14))
    parts.append(add_box("GAlp_WarTableBase", cedar_dk, 4.50, 5.55, -1.95, 1.95, 0.35, 1.24, bevel_w=0.02))
    parts.append(add_box("GAlp_WarTableTop", pine_warm, 4.35, 5.70, -2.10, 2.10, 1.22, 1.36, bevel_w=0.018))
    colliders["wall_boxes"].append({"name": "f1_alpine_wartable_cover", **bl_box_to_gd(4.35, 5.70, -2.10, 2.10, 0.35, 1.36)})

    # 5. Glowing Iron & Brass Alpine Lanterns
    for sgn in (-1.0, 1.0):
        parts.extend(add_hanging_lantern(f"GAlp_F1PorticoLant_{int(sgn)}", iron, lantern_glow, sgn * 2.30, -hy - 0.62, 4.22, chain_len=0.18, radius=0.17, accent_mat=brass))
        parts.extend(add_hanging_lantern(f"GAlp_F1RearLant_{int(sgn)}", iron, lantern_glow, sgn * 2.25, hy + 0.48, 3.92, chain_len=0.16, radius=0.16, accent_mat=brass))
    parts.extend(add_hanging_lantern("GAlp_F1CenterChandelier", iron, lantern_glow, 0.55, 0.0, 4.24, chain_len=0.16, radius=0.20, accent_mat=brass))
    parts.extend(add_hanging_lantern("GAlp_F2ChandelierF", iron, lantern_glow, 0.80, -2.20, 8.72, chain_len=0.20, radius=0.22, accent_mat=brass))
    parts.extend(add_hanging_lantern("GAlp_F2ChandelierB", iron, lantern_glow, 1.10, 3.40, 8.72, chain_len=0.20, radius=0.22, accent_mat=brass))
    for lx in (-balc_hx + 0.12, hx + 1.89):
        ly = balc_y_f + 0.12
        parts.append(add_prim("cyl", f"GAlp_BalcLampPole_{lx:.1f}", iron, loc=(lx, ly, 5.95), radius=0.05, depth=0.90, vertices=8))
        parts.append(add_prim("sphere", f"GAlp_BalcLampOrb_{lx:.1f}", lantern_glow, loc=(lx, ly, 6.46), scale=(0.17, 0.17, 0.21), segments=10, ring_count=8))
        parts.append(add_prim("cone", f"GAlp_BalcLampCap_{lx:.1f}", snow, loc=(lx, ly, 6.72), radius1=0.26, radius2=0.04, depth=0.15, vertices=8))

    body = join_parts(parts, "GrandAlpineLodge2FBody", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_2f_glb(
        [body], "ghibli_grand_alpine_lodge_2f.glb", "GhibliGrandAlpineLodge2F_AO",
        openings=openings, colliders=colliders, expected_nodes=["GrandAlpineLodge2FBody"],
    )

    return {
        "kind": "grand_alpine_lodge_2f",
        "file": "ghibli_grand_alpine_lodge_2f.glb",
        "path": "res://assets/models/custom/ghibli_grand_alpine_lodge_2f.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "clear_volumes_checked": len(openings),
        "stair_slope_deg": colliders["stair_slope_deg"],
        "floor_y": colliders["floor_y"],
        "floor2_y": colliders["floor2_y"],
        "floor_pos": colliders["floor_box"]["pos"],
        "floor_size": colliders["floor_box"]["size"],
        "wall_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["wall_boxes"]],
        "deck_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["deck_boxes"]],
        "stair_ramps": colliders["stair_ramps"],
        "chest_local": bl_pt_to_gd(1.10, 0.25, 0.36),
        "upper_chest_local": bl_pt_to_gd(3.20, 3.50, 4.57),
        "upper_pickup_local": bl_pt_to_gd(0.0, -9.20, 4.57),
        "upper_pickup_bonus_local": bl_pt_to_gd(-1.40, -1.60, 4.57),
        "balcony_leap_local": bl_pt_to_gd(0.0, -10.35, 4.57),
        "light_local": bl_pt_to_gd(0.55, 0.0, 3.35),
        "upper_light_local": bl_pt_to_gd(0.80, -0.50, 7.50),
        "light_col": [1.0, 0.84, 0.46],
    }


# ===========================================================================
# 3. ghibli_grand_bazaar_villa_2f.glb (Sunstone Autumn & Oasis Bazaar — AAA 18.4x15.2m!)
# ===========================================================================
def build_grand_bazaar_villa_2f():
    clear_scene()
    hx, hy, wt = 9.20, 7.60, 0.46
    ix, iy = hx - wt, hy - wt
    balc_hx, balc_depth = 7.60, 3.60

    sandstone = gmat("BazaarVilla_WarmSandstone", (0.90, 0.72, 0.48), roughness=0.76)
    sandstone_dk = gmat("BazaarVilla_TerracottaPlinth", (0.78, 0.54, 0.34), roughness=0.80)
    stucco = gmat("BazaarVilla_SunlitDesertStucco", (0.96, 0.89, 0.74), roughness=0.70)
    mosaic_floor = gmat("BazaarVilla_SandstoneTileFloor", (0.86, 0.72, 0.52), roughness=0.66)
    turquoise = gmat("BazaarVilla_TurquoiseGlaze", (0.12, 0.72, 0.74), roughness=0.32, coat=0.35)
    cobalt = gmat("BazaarVilla_CobaltTile", (0.16, 0.36, 0.76), roughness=0.34, coat=0.30)
    gold = gmat("BazaarVilla_DesertGold", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.74, coat=0.18)
    awning_red = gmat("BazaarVilla_CrimsonAwning", (0.86, 0.24, 0.20), roughness=0.68)
    awning_cream = gmat("BazaarVilla_CreamAwning", (0.98, 0.94, 0.82), roughness=0.70)
    rug_purple = gmat("BazaarVilla_RoyalCrimsonRug", (0.56, 0.13, 0.18), roughness=0.74)
    lantern_glow = gmat("BazaarVilla_BrassLanternGlow", (1.0, 0.86, 0.42), roughness=0.10, emission_srgb=(1.0, 0.80, 0.30), emission_strength=3.2)
    win_glow = gmat("BazaarVilla_AmberLatticeGlow", (1.0, 0.82, 0.36), roughness=0.14, emission_srgb=(1.0, 0.76, 0.26), emission_strength=2.4)

    parts, colliders, openings = build_common_two_story_shell(
        prefix="GBaz",
        hx=hx, hy=hy, wt=wt,
        balc_hx=balc_hx, balc_depth=balc_depth,
        stair_w=2.25, stair_y_foot=5.10, stair_y_top=-3.70,
        win_fl_u=(-6.50, -3.90), win_fr_u=(3.90, 6.50),
        mat_plinth=sandstone_dk, mat_floor1=mosaic_floor, mat_floor2=mosaic_floor, mat_balc_floor=mosaic_floor,
        mat_wall_f1=sandstone, mat_wall_f2=stucco, mat_trim=turquoise, mat_sill=sandstone_dk,
        mat_stair_tread=sandstone, mat_stair_stringer=sandstone_dk, mat_rail=sandstone,
        mat_finial=gold, mat_picket=turquoise,
        mat_shutter=None, mat_arch_accent=gold,
        is_moorish=True, has_flowerboxes=False,
    )

    for sx in (-hx, hx):
        for sy in (-hy, hy):
            parts.append(add_box(f"GBaz_CornerTower_{sx:.0f}_{sy:.0f}", sandstone_dk, sx - 0.34, sx + 0.34, sy - 0.34, sy + 0.34, 0.30, 9.35, bevel_w=0.03))
            parts.append(add_box(f"GBaz_CornerBand_{sx:.0f}_{sy:.0f}", turquoise, sx - 0.38, sx + 0.38, sy - 0.38, sy + 0.38, 8.60, 8.92, bevel_w=0.015))
            parts.append(add_prim("sphere", f"GBaz_MiniDome_{sx:.0f}_{sy:.0f}", turquoise, loc=(sx, sy, 9.40), scale=(0.42, 0.42, 0.50), segments=14, ring_count=8))
            parts.append(add_prim("cone", f"GBaz_MiniSpire_{sx:.0f}_{sy:.0f}", gold, loc=(sx, sy, 9.98), radius1=0.09, radius2=0.01, depth=0.38, vertices=8))

    parts.append(add_box("GBaz_ParapetF", sandstone, -hx - 0.16, hx + 0.16, -hy - 0.16, -iy + 0.08, 8.64, 9.22, bevel_w=0.02))
    parts.append(add_box("GBaz_ParapetB", sandstone, -hx - 0.16, hx + 0.16, iy - 0.08, hy + 0.16, 8.64, 9.22, bevel_w=0.02))
    parts.append(add_box("GBaz_ParapetL", sandstone, -hx - 0.16, -ix + 0.08, -hy - 0.16, hy + 0.16, 8.64, 9.22, bevel_w=0.02))
    parts.append(add_box("GBaz_ParapetR", sandstone, ix - 0.08, hx + 0.16, -hy - 0.16, hy + 0.16, 8.64, 9.22, bevel_w=0.02))
    parts.append(add_box("GBaz_FriezeF", turquoise, -hx - 0.20, hx + 0.20, -hy - 0.20, -hy + 0.02, 8.70, 8.96, bevel_w=0.012))
    parts.append(add_box("GBaz_FriezeB", turquoise, -hx - 0.20, hx + 0.20, hy - 0.02, hy + 0.20, 8.70, 8.96, bevel_w=0.012))
    parts.append(add_box("GBaz_FriezeL", turquoise, -hx - 0.20, -hx + 0.02, -hy - 0.20, hy + 0.20, 8.70, 8.96, bevel_w=0.012))
    parts.append(add_box("GBaz_FriezeR", turquoise, hx - 0.02, hx + 0.20, -hy - 0.20, hy + 0.20, 8.70, 8.96, bevel_w=0.012))
    for mx in (-6.8, -4.6, -2.3, 0.0, 2.3, 4.6, 6.8):
        parts.append(add_box(f"GBaz_MerlonF_{mx:.1f}", gold if abs(mx) < 0.5 else sandstone_dk, mx - 0.40, mx + 0.40, -hy - 0.12, -hy + 0.18, 9.20, 9.52, bevel_w=0.018))
        parts.append(add_box(f"GBaz_MerlonB_{mx:.1f}", gold if abs(mx) < 0.5 else sandstone_dk, mx - 0.40, mx + 0.40, hy - 0.18, hy + 0.12, 9.20, 9.52, bevel_w=0.018))
    for my in (-4.8, -2.4, 0.0, 2.4, 4.8):
        parts.append(add_box(f"GBaz_MerlonL_{my:.1f}", sandstone_dk, -hx - 0.12, -hx + 0.18, my - 0.40, my + 0.40, 9.20, 9.52, bevel_w=0.018))
        parts.append(add_box(f"GBaz_MerlonR_{my:.1f}", sandstone_dk, hx - 0.18, hx + 0.12, my - 0.40, my + 0.40, 9.20, 9.52, bevel_w=0.018))

    r_dome_hole = 2.85

    def bazaar_roof_ring_fn(u, v):
        ang = u * math.tau
        ca = math.cos(ang)
        sa = math.sin(ang)
        t_rect = min(hx / max(abs(ca), 1e-6), hy / max(abs(sa), 1e-6))
        x_in, y_in = ca * r_dome_hole, sa * r_dome_hole
        x_out, y_out = ca * t_rect, sa * t_rect
        return (x_in + v * (x_out - x_in), y_in + v * (y_out - y_in), 8.82)

    parts.append(add_grid("GBaz_RoofDeckRing", sandstone, 48, 4, bazaar_roof_ring_fn, thickness=0.28))

    def bazaar_drum_fn(u, v):
        ang = u * math.tau
        return (math.cos(ang) * 2.98, math.sin(ang) * 2.98, 8.68 + v * 0.44)

    parts.append(add_grid("GBaz_HollowDomeDrum", stucco, 32, 2, bazaar_drum_fn, thickness=0.24))
    parts.append(add_prim("torus", "GBaz_DomeInteriorGoldRing", gold, loc=(0.0, 0.0, 8.70), major_radius=2.88, minor_radius=0.12, major_segments=32, minor_segments=8))
    parts.append(add_prim("torus", "GBaz_DomeExteriorGoldRing", gold, loc=(0.0, 0.0, 9.12), major_radius=3.06, minor_radius=0.14, major_segments=32, minor_segments=8))
    parts.append(add_prim("torus", "GBaz_DomeCobaltBand", cobalt, loc=(0.0, 0.0, 8.94), major_radius=3.08, minor_radius=0.09, major_segments=32, minor_segments=8))

    def moorish_dome_fn(u, v):
        ang = u * math.tau
        phi = v * (math.pi * 0.5)
        bulge = 1.0 + 0.14 * math.sin(v * math.pi)
        flute = 1.0 + 0.03 * math.cos(ang * 12.0) * math.sin(v * math.pi)
        r = max(0.05, 2.94 * math.cos(phi) * bulge * flute)
        z = 9.10 + 1.50 * (math.sin(phi) ** 0.84)
        return (math.cos(ang) * r, math.sin(ang) * r, z)

    parts.append(add_grid("GBaz_TurquoiseDome", turquoise, 32, 12, moorish_dome_fn, thickness=0.16))
    for ri in range(12):
        u_rib = ri / 12.0
        pts = []
        for tv in (0.02, 0.28, 0.56, 0.82, 0.98):
            dx, dy, dz = moorish_dome_fn(u_rib, tv)
            r_xy = math.hypot(dx, dy)
            scale_out = (r_xy + 0.07) / max(r_xy, 1e-4)
            pts.append((dx * scale_out, dy * scale_out, dz + 0.05))
        for k in range(len(pts) - 1):
            parts.append(add_strut(f"GBaz_DomeRib_{ri}_{k}", gold, pts[k], pts[k + 1], radius=0.062, vertices=6))
    parts.append(add_prim("sphere", "GBaz_DomeFinialOrb", gold, loc=(0.0, 0.0, 10.64), radius=0.22, segments=12, ring_count=8))
    parts.append(add_prim("cone", "GBaz_DomeFinialTip", gold, loc=(0.0, 0.0, 10.88), radius1=0.09, radius2=0.01, depth=0.38, vertices=8))

    balc_y_f = -hy - balc_depth
    n_stripes = 18
    aw_span = (hx + 1.99) - (-balc_hx)
    aw_w = aw_span / float(n_stripes)
    for si in range(n_stripes):
        sx0 = -balc_hx + si * aw_w
        sx1 = sx0 + aw_w
        smat = awning_red if si % 2 == 0 else awning_cream
        parts.append(add_prim(
            "cube", f"GBaz_FrontAwning_{si}", smat,
            loc=((sx0 + sx1) * 0.5, balc_y_f - 0.42, 4.04),
            rot_deg=(24.0, 0.0, 0.0),
            scale=(aw_w + 0.01, 1.05, 0.08),
            bevel_w=0.008,
        ))

    parts.extend(add_decorative_exterior_window("GBaz_F1WinFL", turquoise, win_glow, "Y", -hy, -1.0, -5.20, 2.25, 1.50, 1.45))
    parts.extend(add_decorative_exterior_window("GBaz_F1WinFR", turquoise, win_glow, "Y", -hy, -1.0, 5.20, 2.25, 1.50, 1.45))
    parts.extend(add_decorative_exterior_window("GBaz_F1WinW", turquoise, win_glow, "X", -hx, -1.0, 0.0, 2.25, 1.55, 1.50))
    parts.extend(add_decorative_exterior_window("GBaz_F2WinW_Stair", turquoise, win_glow, "X", -hx, -1.0, 0.0, 6.50, 1.75, 1.80))
    parts.extend(add_decorative_exterior_window("GBaz_F1WinBL", turquoise, win_glow, "Y", hy, 1.0, -5.20, 2.25, 1.50, 1.45))
    parts.extend(add_decorative_exterior_window("GBaz_F1WinBR", turquoise, win_glow, "Y", hy, 1.0, 5.20, 2.25, 1.50, 1.45))

    # 4. Floor 1 Interior Bazaar Counter & Silk Carpets
    parts.append(add_box("GBaz_BazaarCounterBase", sandstone_dk, 4.65, 5.65, -2.30, 2.30, 0.35, 1.28, bevel_w=0.02))
    parts.append(add_box("GBaz_BazaarCounterTop", turquoise, 4.55, 5.75, -2.40, 2.40, 1.26, 1.40, bevel_w=0.016))
    for ai, ay in enumerate((-1.40, 0.0, 1.40)):
        parts.append(add_prim("sphere", f"GBaz_Amphora_{ai}", cobalt if ai % 2 == 0 else gold, loc=(ix - 0.45, ay, 0.82), scale=(0.30, 0.30, 0.48), segments=12, ring_count=8))
        parts.append(add_prim("cyl", f"GBaz_SpiceJar_{ai}", gold, loc=(5.15, ay * 0.72, 1.54), radius=0.11, depth=0.26, vertices=10))
    colliders["wall_boxes"].append({"name": "f1_bazaar_counter_cover", **bl_box_to_gd(4.55, 5.75, -2.40, 2.40, 0.35, 1.40)})

    parts.append(add_box("GBaz_F1RugRim", gold, -1.80, 3.20, -2.80, 2.80, 0.35, 0.362, bevel_w=0.003))
    parts.append(add_box("GBaz_F1Rug", rug_purple, -1.64, 3.04, -2.64, 2.64, 0.35, 0.368, bevel_w=0.004))
    parts.append(add_box("GBaz_F2RugRim", gold, -2.10, 2.30, -4.30, 0.40, 4.55, 4.562, bevel_w=0.003))
    parts.append(add_box("GBaz_F2Rug", rug_purple, -1.94, 2.14, -4.14, 0.24, 4.55, 4.568, bevel_w=0.004))
    for bi, by_t in enumerate((-2.2, 2.8)):
        parts.append(add_box(f"GBaz_F2TapRod_{bi}", gold, -ix, -ix + 0.06, by_t - 0.65, by_t + 0.65, 7.72, 7.82, bevel_w=0.008))
        parts.append(add_box(f"GBaz_F2TapCloth_{bi}", cobalt, -ix, -ix + 0.04, by_t - 0.52, by_t + 0.52, 6.15, 7.72, bevel_w=0.005))
        parts.append(add_box(f"GBaz_F2TapGold_{bi}", gold, -ix, -ix + 0.055, by_t - 0.18, by_t + 0.18, 6.82, 7.18, bevel_w=0.005))

    for sgn in (-1.0, 1.0):
        parts.extend(add_hanging_lantern(f"GBaz_F1PorticoLant_{int(sgn)}", gold, lantern_glow, sgn * 2.35, -hy - 0.65, 4.22, chain_len=0.18, radius=0.17, accent_mat=turquoise))
        parts.extend(add_hanging_lantern(f"GBaz_F1RearLant_{int(sgn)}", gold, lantern_glow, sgn * 2.30, hy + 0.48, 3.92, chain_len=0.16, radius=0.16, accent_mat=turquoise))
    parts.extend(add_hanging_lantern("GBaz_F1CenterChandelier", gold, lantern_glow, 0.60, 0.0, 4.24, chain_len=0.16, radius=0.20, accent_mat=turquoise))
    parts.extend(add_hanging_lantern("GBaz_F2ChandelierF", gold, lantern_glow, 0.85, -2.40, 8.72, chain_len=0.20, radius=0.22, accent_mat=turquoise))
    parts.extend(add_hanging_lantern("GBaz_F2ChandelierB", gold, lantern_glow, 1.20, 3.50, 8.72, chain_len=0.20, radius=0.22, accent_mat=turquoise))
    for lx in (-balc_hx + 0.12, hx + 1.89):
        ly = balc_y_f + 0.12
        parts.append(add_prim("cyl", f"GBaz_TerracePed_{lx:.1f}", sandstone_dk, loc=(lx, ly, 5.72), radius=0.16, depth=0.45, vertices=10))
        parts.append(add_prim("cone", f"GBaz_BrazierBowl_{lx:.1f}", gold, loc=(lx, ly, 6.04), rot_deg=(180, 0, 0), radius1=0.24, radius2=0.10, depth=0.22, vertices=12))
        parts.append(add_prim("sphere", f"GBaz_BrazierGlow_{lx:.1f}", lantern_glow, loc=(lx, ly, 6.24), scale=(0.17, 0.17, 0.22), segments=10, ring_count=8))

    body = join_parts(parts, "GrandBazaarVilla2FBody", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_2f_glb(
        [body], "ghibli_grand_bazaar_villa_2f.glb", "GhibliGrandBazaarVilla2F_AO",
        openings=openings, colliders=colliders, expected_nodes=["GrandBazaarVilla2FBody"],
    )

    return {
        "kind": "grand_bazaar_villa_2f",
        "file": "ghibli_grand_bazaar_villa_2f.glb",
        "path": "res://assets/models/custom/ghibli_grand_bazaar_villa_2f.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "clear_volumes_checked": len(openings),
        "stair_slope_deg": colliders["stair_slope_deg"],
        "floor_y": colliders["floor_y"],
        "floor2_y": colliders["floor2_y"],
        "floor_pos": colliders["floor_box"]["pos"],
        "floor_size": colliders["floor_box"]["size"],
        "wall_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["wall_boxes"]],
        "deck_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["deck_boxes"]],
        "stair_ramps": colliders["stair_ramps"],
        "chest_local": bl_pt_to_gd(1.10, 0.25, 0.36),
        "upper_chest_local": bl_pt_to_gd(3.40, 3.60, 4.57),
        "upper_pickup_local": bl_pt_to_gd(0.0, -9.40, 4.57),
        "upper_pickup_bonus_local": bl_pt_to_gd(-1.40, -1.60, 4.57),
        "balcony_leap_local": bl_pt_to_gd(0.0, -10.55, 4.57),
        "light_local": bl_pt_to_gd(0.60, 0.0, 3.35),
        "upper_light_local": bl_pt_to_gd(0.85, -0.50, 7.50),
        "light_col": [1.0, 0.85, 0.48],
    }


# ===========================================================================
# 4. ghibli_aaa_townhouse_2f.glb (NEW Companion Forge-Plaza 2-Story Townhouse — 15.6x12.6m!)
#    Faces across Forge plazas toward Grand 2F buildings for epic balcony-to-balcony combat!
# ===========================================================================
def build_aaa_townhouse_2f():
    clear_scene()
    hx, hy, wt = 7.80, 6.30, 0.46
    ix, iy = hx - wt, hy - wt
    balc_hx, balc_depth = 6.20, 3.20

    # Sunlit Miyazaki Storybook Sage-Roof & Buttercream Townhouse Palette
    stone = gmat("AAATownhouse_LimestonePlinth", (0.66, 0.64, 0.58), roughness=0.84)
    plaster = gmat("AAATownhouse_ButtercreamPlaster", (0.98, 0.94, 0.80), roughness=0.68)
    plaster_f2 = gmat("AAATownhouse_WarmIvoryF2", (0.99, 0.96, 0.86), roughness=0.66)
    timber_dk = gmat("AAATownhouse_ChestnutTimber", (0.38, 0.24, 0.14), roughness=0.62)
    oak_plank = gmat("AAATownhouse_WarmOakFloor", (0.76, 0.54, 0.30), roughness=0.58)
    roof_sage = gmat("AAATownhouse_GhibliSageTile", (0.24, 0.56, 0.44), roughness=0.52, coat=0.14)
    roof_dk = gmat("AAATownhouse_DeepEmeraldRidge", (0.16, 0.40, 0.32), roughness=0.50, coat=0.16)
    shutter_blue = gmat("AAATownhouse_SkyCobaltShutter", (0.24, 0.46, 0.78), roughness=0.58)
    brass = gmat("AAATownhouse_HoneyBrass", (0.95, 0.78, 0.28), roughness=0.24, metallic=0.72)
    iron = gmat("AAATownhouse_WroughtIron", (0.24, 0.26, 0.30), roughness=0.44, metallic=0.64)
    ivy = gmat("AAATownhouse_GardenMoss", (0.26, 0.66, 0.30), roughness=0.72)
    bloom_gold = gmat("AAATownhouse_MarigoldBloom", (0.98, 0.72, 0.18), roughness=0.48)
    rug_teal = gmat("AAATownhouse_EmeraldRug", (0.18, 0.50, 0.48), roughness=0.76)
    lantern_glow = gmat("AAATownhouse_WarmLanternGlow", (1.0, 0.88, 0.46), roughness=0.10, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.2)
    win_glow = gmat("AAATownhouse_SunlitWindowGlow", (1.0, 0.85, 0.40), roughness=0.12, emission_srgb=(1.0, 0.78, 0.28), emission_strength=2.5)

    parts, colliders, openings = build_common_two_story_shell(
        prefix="ATwn",
        hx=hx, hy=hy, wt=wt,
        balc_hx=balc_hx, balc_depth=balc_depth,
        stair_w=2.15, stair_y_foot=4.40, stair_y_top=-3.60,
        win_fl_u=(-5.40, -3.00), win_fr_u=(3.00, 5.40),
        mat_plinth=stone, mat_floor1=oak_plank, mat_floor2=oak_plank, mat_balc_floor=oak_plank,
        mat_wall_f1=plaster, mat_wall_f2=plaster_f2, mat_trim=timber_dk, mat_sill=stone,
        mat_stair_tread=oak_plank, mat_stair_stringer=timber_dk, mat_rail=timber_dk,
        mat_finial=brass, mat_picket=oak_plank,
        mat_shutter=shutter_blue, mat_moss=ivy, mat_flower=bloom_gold,
        is_moorish=False, has_flowerboxes=True,
    )

    for sx in (-hx, hx):
        for sy in (-hy, hy):
            parts.append(add_box(f"ATwn_CornerTimber_{sx:.0f}_{sy:.0f}", timber_dk, sx - 0.20, sx + 0.20, sy - 0.20, sy + 0.20, 0.30, 8.70, bevel_w=0.02))
    parts.append(add_box("ATwn_TopPlateF", timber_dk, -hx - 0.14, hx + 0.14, -hy - 0.14, -hy + 0.08, 8.52, 8.74, bevel_w=0.015))
    parts.append(add_box("ATwn_TopPlateB", timber_dk, -hx - 0.14, hx + 0.14, hy - 0.08, hy + 0.14, 8.52, 8.74, bevel_w=0.015))
    parts.append(add_box("ATwn_TopPlateL", timber_dk, -hx - 0.14, -hx + 0.08, -hy - 0.14, hy + 0.14, 8.52, 8.74, bevel_w=0.015))
    parts.append(add_box("ATwn_TopPlateR", timber_dk, hx - 0.08, hx + 0.14, -hy - 0.14, hy + 0.14, 8.52, 8.74, bevel_w=0.015))

    parts.extend(add_decorative_exterior_window("ATwn_F1WinFL", timber_dk, win_glow, "Y", -hy, -1.0, -4.35, 2.25, 1.45, 1.45, shutter_blue))
    parts.extend(add_decorative_exterior_window("ATwn_F1WinFR", timber_dk, win_glow, "Y", -hy, -1.0, 4.35, 2.25, 1.45, 1.45, shutter_blue))
    parts.extend(add_decorative_exterior_window("ATwn_F1WinW", timber_dk, win_glow, "X", -hx, -1.0, 0.0, 2.25, 1.45, 1.45, shutter_blue))
    parts.extend(add_decorative_exterior_window("ATwn_F2WinW_Stair", timber_dk, win_glow, "X", -hx, -1.0, 0.0, 6.50, 1.65, 1.75, shutter_blue))
    parts.extend(add_decorative_exterior_window("ATwn_F1WinBL", timber_dk, win_glow, "Y", hy, 1.0, -4.35, 2.25, 1.45, 1.45, shutter_blue))
    parts.extend(add_decorative_exterior_window("ATwn_F1WinBR", timber_dk, win_glow, "Y", hy, 1.0, 4.35, 2.25, 1.45, 1.45, shutter_blue))

    def townhouse_roof_fn(u, v):
        y = (-hy - 1.15) + u * (2.0 * (hy + 1.15))
        s = (v - 0.5) * 2.0
        x = s * (hx + 1.25)
        t = abs(s)
        z = 8.38 + 2.45 * ((1.0 - t) ** 1.22) + 0.15 * (t ** 3.0)
        return (x, y, z)

    parts.append(add_grid("ATwn_SageRoof", roof_sage, 14, 16, townhouse_roof_fn, thickness=0.22))
    for ri in range(13):
        u_r = 0.02 + 0.96 * (ri / 12.0)
        for sgn in (-1.0, 1.0):
            ts = [0.02, 0.35, 0.68, 0.99]
            pts = []
            for tv in ts:
                v_par = 0.5 + sgn * 0.5 * tv
                rx, ry, rz = townhouse_roof_fn(u_r, v_par)
                pts.append((rx, ry, rz + 0.11))
            for k in range(len(pts) - 1):
                parts.append(add_strut(f"ATwn_TileRib_{ri}_{int(sgn)}_{k}", roof_dk, pts[k], pts[k + 1], radius=0.072, vertices=6))
    parts.append(add_prim("cyl", "ATwn_RidgeTile", roof_dk, loc=(0.0, 0.0, 10.90), rot_deg=(90, 0, 0), radius=0.18, depth=2.0 * (hy + 1.38), vertices=10))
    for fy in (-(hy + 1.40), hy + 1.40):
        parts.append(add_prim("sphere", f"ATwn_RidgeFinial_{fy:.0f}", brass, loc=(0.0, fy, 10.92), radius=0.20, segments=10, ring_count=8))

    parts.append(add_gable_triangle("ATwn_GableFront", plaster_f2, -hy, -iy, hx, 8.62, 10.82))
    parts.append(add_gable_triangle("ATwn_GableRear", plaster_f2, iy, hy, hx, 8.62, 10.82))
    for gtag, gy in [("F", -hy - 0.08), ("B", hy + 0.08)]:
        parts.append(add_beam_rect(f"ATwn_BargeL_{gtag}", timber_dk, (-hx - 1.18, gy, 8.44), (0.0, gy, 10.84), width=0.18, depth=0.22))
        parts.append(add_beam_rect(f"ATwn_BargeR_{gtag}", timber_dk, (hx + 1.18, gy, 8.44), (0.0, gy, 10.84), width=0.18, depth=0.22))
        parts.append(add_prim("torus", f"ATwn_AtticWinRim_{gtag}", timber_dk, loc=(0.0, gy, 9.52), rot_deg=(90, 0, 0), major_radius=0.56, minor_radius=0.08, major_segments=16, minor_segments=8))
        parts.append(add_prim("cyl", f"ATwn_AtticWinGlow_{gtag}", win_glow, loc=(0.0, gy, 9.52), rot_deg=(90, 0, 0), radius=0.50, depth=0.12, vertices=14))

    for ty in (-2.80, 0.0, 2.80):
        parts.append(add_box(f"ATwn_IntTie_{ty:.0f}", timber_dk, -ix, ix, ty - 0.12, ty + 0.12, 8.72, 8.94, bevel_w=0.012))

    # Floor 1 tactical side counter & rugs
    parts.append(add_box("ATwn_F1CounterBase", timber_dk, 3.85, 4.85, -1.90, 1.90, 0.35, 1.28, bevel_w=0.02))
    parts.append(add_box("ATwn_F1CounterTop", oak_plank, 3.72, 4.98, -2.00, 2.00, 1.26, 1.38, bevel_w=0.016))
    colliders["wall_boxes"].append({"name": "f1_townhouse_counter_cover", **bl_box_to_gd(3.72, 4.98, -2.00, 2.00, 0.35, 1.38)})
    parts.append(add_box("ATwn_F1Rug", rug_teal, -1.50, 2.60, -2.20, 2.20, 0.35, 0.366, bevel_w=0.004))
    parts.append(add_box("ATwn_F2Rug", rug_teal, -1.80, 2.00, -3.60, 0.40, 4.55, 4.566, bevel_w=0.004))

    for sgn in (-1.0, 1.0):
        parts.extend(add_hanging_lantern(f"ATwn_F1PorticoLant_{int(sgn)}", brass, lantern_glow, sgn * 2.15, -hy - 0.62, 4.22, chain_len=0.18, radius=0.16, accent_mat=iron))
    parts.extend(add_hanging_lantern("ATwn_F1CenterChandelier", brass, lantern_glow, 0.50, 0.0, 4.24, chain_len=0.16, radius=0.19, accent_mat=iron))
    parts.extend(add_hanging_lantern("ATwn_F2ChandelierF", brass, lantern_glow, 0.70, -2.00, 8.72, chain_len=0.20, radius=0.20, accent_mat=iron))
    parts.extend(add_hanging_lantern("ATwn_F2ChandelierB", brass, lantern_glow, 0.90, 2.90, 8.72, chain_len=0.20, radius=0.20, accent_mat=iron))
    balc_y_f = -hy - balc_depth
    for lx in (-balc_hx + 0.12, hx + 1.89):
        ly = balc_y_f + 0.12
        parts.append(add_prim("cyl", f"ATwn_BalcLampPole_{lx:.1f}", iron, loc=(lx, ly, 5.95), radius=0.048, depth=0.90, vertices=8))
        parts.append(add_prim("sphere", f"ATwn_BalcLampOrb_{lx:.1f}", lantern_glow, loc=(lx, ly, 6.46), scale=(0.16, 0.16, 0.20), segments=10, ring_count=8))
        parts.append(add_prim("cone", f"ATwn_BalcLampCap_{lx:.1f}", roof_sage, loc=(lx, ly, 6.72), radius1=0.24, radius2=0.03, depth=0.14, vertices=8))

    body = join_parts(parts, "AAATownhouse2FBody", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_2f_glb(
        [body], "ghibli_aaa_townhouse_2f.glb", "GhibliAAATownhouse2F_AO",
        openings=openings, colliders=colliders, expected_nodes=["AAATownhouse2FBody"],
    )

    return {
        "kind": "aaa_townhouse_2f",
        "file": "ghibli_aaa_townhouse_2f.glb",
        "path": "res://assets/models/custom/ghibli_aaa_townhouse_2f.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "clear_volumes_checked": len(openings),
        "stair_slope_deg": colliders["stair_slope_deg"],
        "floor_y": colliders["floor_y"],
        "floor2_y": colliders["floor2_y"],
        "floor_pos": colliders["floor_box"]["pos"],
        "floor_size": colliders["floor_box"]["size"],
        "wall_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["wall_boxes"]],
        "deck_boxes": [{"name": b["name"], "pos": b["pos"], "size": b["size"]} for b in colliders["deck_boxes"]],
        "stair_ramps": colliders["stair_ramps"],
        "chest_local": bl_pt_to_gd(0.95, 0.25, 0.36),
        "upper_chest_local": bl_pt_to_gd(2.80, 3.10, 4.57),
        "upper_pickup_local": bl_pt_to_gd(0.0, -7.85, 4.57),
        "upper_pickup_bonus_local": bl_pt_to_gd(-1.20, -1.50, 4.57),
        "balcony_leap_local": bl_pt_to_gd(0.0, -8.85, 4.57),
        "light_local": bl_pt_to_gd(0.50, 0.0, 3.35),
        "upper_light_local": bl_pt_to_gd(0.75, -0.40, 7.50),
        "light_col": [1.0, 0.87, 0.52],
    }


# ===========================================================================
# SILENT CYCLES OPTIX EXTERIOR + 2ND-FLOOR INTERIOR PREVIEWS (%TEMP%/aaa_2f_previews/)
# ===========================================================================
def _setup_preview_scene(bg_col=(0.64, 0.83, 0.96), sun_energy=3.0):
    clear_scene()
    scene = bpy.context.scene
    world = bpy.data.worlds.new("AAA2FPreviewWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 1.05

    sun_d = bpy.data.lights.new("SunKey", "SUN")
    sun_d.energy = sun_energy
    sun_d.color = (1.0, 0.96, 0.86)
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(46), math.radians(16), math.radians(-30))
    scene.collection.objects.link(sun)

    fill_d = bpy.data.lights.new("FillArea", "AREA")
    fill_d.energy = 1400.0
    fill_d.size = 12.0
    fill_d.color = (0.85, 0.93, 1.0)
    fill = bpy.data.objects.new("FillArea", fill_d)
    fill.location = (12.0, -14.0, 9.0)
    fill.rotation_euler = (math.radians(56), 0.0, math.radians(42))
    scene.collection.objects.link(fill)
    return scene


def _import_glb_at(glb_path, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    holder = bpy.data.objects.new("Holder_" + os.path.basename(glb_path), None)
    bpy.context.scene.collection.objects.link(holder)
    holder.location = Vector(loc)
    holder.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    for r in roots:
        r.parent = holder
    return holder, added


def _render_view(scene, loc, target, out_name, res=(1440, 900), lens=32.0, samples=36):
    cam_d = bpy.data.cameras.new("PreviewCam")
    cam_d.lens = lens
    cam_d.clip_start = 0.1
    cam_d.clip_end = 200.0
    cam = bpy.data.objects.new("PreviewCam", cam_d)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=samples, use_denoising=True)
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.image_settings.file_format = "PNG"
    out_png = os.path.join(PREVIEW_DIR, out_name)
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"  [AAA_2F_PREVIEW] Rendered {out_png}")
    bpy.data.objects.remove(cam, do_unlink=True)
    return out_png


def render_all_previews():
    configs = [
        (
            "tavern",
            "ghibli_grand_tavern_2f.glb",
            (0.62, 0.84, 0.96),
            (0.42, 0.65, 0.34),
        ),
        (
            "alpine",
            "ghibli_grand_alpine_lodge_2f.glb",
            (0.70, 0.86, 0.98),
            (0.88, 0.93, 0.98),
        ),
        (
            "bazaar",
            "ghibli_grand_bazaar_villa_2f.glb",
            (0.76, 0.88, 0.98),
            (0.86, 0.72, 0.48),
        ),
    ]

    for tag, glb_file, sky_col, ground_col in configs:
        glb_path = os.path.join(OUT_DIR, glb_file)
        if not os.path.exists(glb_path):
            continue

        # 1. Exterior 2-angle Contact Sheet (Front-East 3/4 + Rear-West 3/4 side-by-side!)
        scene = _setup_preview_scene(sky_col, sun_energy=3.0)
        gnd_mat = gmat(f"PrevGround_{tag}", ground_col, roughness=0.84)
        add_box(f"PrevFloor_{tag}", gnd_mat, -32.0, 32.0, -24.0, 24.0, -1.20, 0.0, bevel_w=0.0)

        _import_glb_at(glb_path, loc=(-10.8, 0.0, 0.0), rot_deg=(0.0, 0.0, -32.0))
        _import_glb_at(glb_path, loc=(10.8, 0.0, 0.0), rot_deg=(0.0, 0.0, 146.0))
        _render_view(
            scene,
            loc=(0.0, -42.5, 12.2),
            target=(0.0, 0.0, 4.5),
            out_name=f"{tag}_exterior_sheet.png",
            res=(1600, 920),
            lens=35.0,
            samples=36,
        )

        # 2. Interior 2nd-Floor Camera View looking OUT through the open firing windows, Balcony Archway & Open Stairwell!
        scene_int = _setup_preview_scene(sky_col, sun_energy=3.4)
        gnd_mat_i = gmat(f"PrevGroundInt_{tag}", ground_col, roughness=0.84)
        add_box(f"PrevFloorInt_{tag}", gnd_mat_i, -40.0, 40.0, -40.0, 40.0, -1.20, 0.0, bevel_w=0.0)
        _import_glb_at(glb_path, loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0))

        # Add warm interior practical point lights matching Godot Floor 1 & Floor 2 OmniLight3Ds
        for lname, lpos, lpow in [
            ("IntLightF1", (0.5, 0.0, 3.35), 900.0),
            ("IntLightF2", (1.2, 0.5, 7.20), 1400.0),
            ("IntLightStair", (-5.5, 0.0, 5.80), 650.0),
        ]:
            ld = bpy.data.lights.new(lname, "POINT")
            ld.energy = lpow
            ld.color = (1.0, 0.88, 0.62)
            ld.shadow_soft_size = 0.65
            lo = bpy.data.objects.new(lname, ld)
            lo.location = Vector(lpos)
            scene_int.collection.objects.link(lo)

        # Wide 22mm interior camera standing in Rear-East of Floor 2 looking forward-left across the room,
        # clearly framing the open stairwell + BOTH Front firing windows + Front Balcony Archway + Sniper Balcony!
        _render_view(
            scene_int,
            loc=(4.90, 4.45, 6.25),
            target=(-1.55, -7.80, 5.55),
            out_name=f"{tag}_interior_2f_balcony_view.png",
            res=(1440, 900),
            lens=21.0,
            samples=40,
        )

        # Second interior view standing in Floor 1 center-rear looking forward across Bar/Counter + Front Doorway + Wide Interior Staircase!
        _render_view(
            scene_int,
            loc=(1.90, 4.85, 2.25),
            target=(-1.55, -4.60, 2.20),
            out_name=f"{tag}_interior_1f_stairs_view.png",
            res=(1440, 900),
            lens=19.0,
            samples=36,
        )


def main():
    only = {a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")}
    specs = {}
    builders = [
        ("grand_tavern_2f", build_grand_tavern_2f),
        ("grand_alpine_lodge_2f", build_grand_alpine_lodge_2f),
        ("grand_bazaar_villa_2f", build_grand_bazaar_villa_2f),
        ("aaa_townhouse_2f", build_aaa_townhouse_2f),
    ]
    for key, fn in builders:
        if only and key not in only:
            continue
        print(f"\n[AAA_2F] === Building {key} ===")
        specs[key] = fn()

    if "--render-previews" in sys.argv:
        print("\n[AAA_2F] === Rendering Silent Cycles Exterior + Interior 2F Previews ===")
        render_all_previews()

    spec_path = os.path.join(PREVIEW_DIR, "aaa_2f_specs.json")
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(specs, f, indent=2)
    print(f"\n[AAA_2F] Saved exact Godot Y-up specs JSON -> {spec_path}")
    print("================ AAA_2F_GODOT_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_AAA_2F_GODOT_SPECS ================\n")
    print("[AAA_2F] ALL REQUESTED GRAND 2-STORY STUDIO GHIBLI GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
