"""
Round 55 Studio Ghibli Sky Airship, Enterable Lighthouse/Greenhouse & Bounty Props Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 7 NEW .glb files into assets/models/custom/ (NEVER touching existing GLBs):
  1. ghibli_royal_sky_airship.glb         — Patrolling Studio Ghibli Royal Sky Airship (~16.0m L along Z facing +Z,
                                            ~6.8m W, ~7.4m H: cream-and-crimson sculpted dirigible gasbag hull,
                                            golden equatorial band, Porco/Laputa tail stabilizer fins, mahogany &
                                            brass gondola bridge w/ glowing cabin windows, cargo drop hatch, and
                                            pivoted AirshipPropellerL & AirshipPropellerR spinning around Z!)
  2. ghibli_sky_parachute_crate.glb       — Ghibli Parachute Supply Crate (royal blue & gold brass-bound crate
                                            1.2x1.0x1.2m seated at y=0, 4 taut cream rigging cords + wide striped
                                            crimson-and-cream domed parachute canopy in subnode ParachuteCanopy
                                            pivoted at y=3.4m so game_world.gd can hide ParachuteCanopy cleanly!)
  3. ghibli_enterable_harbor_lighthouse.glb — Enterable Coastal Sapphire Lighthouse & Watch-Gallery (~6.6m octagonal
                                            mossy-stone plinth -0.90..0.35, open Front +Z arched stone doorway
                                            2.30x2.80m w/ 0 blocking polys, blue-and-white coastal tower, 3-flight
                                            wrap-around stone staircase to +7.40m ocean-view lantern gallery deck,
                                            domed turquoise cupola & pivoted glowing LighthouseLampBeam!)
  4. ghibli_enterable_spirit_greenhouse.glb — Enterable Botanical Glass Conservatory (Arrietty/Totoro Greenhouse,
                                            ~8.2m W x 7.2m D, warm stone plinth -0.55..0.35, open arched Front +Z
                                            & Rear -Z wrought-iron doors 2.60x2.85m w/ 0 blocking polys, pastel-teal
                                            glasshouse arches & vaulted skylight roof, cozy interior flower beds &
                                            hanging lanterns, exterior curved garden stairs to y=3.75m rooftop deck!)
  5. ghibli_bounty_notice_board.glb       — Interactive Ghibli Wanted / Bounty Quest Board (~2.4m tall, rooted -0.25m,
                                            carved cedar & brass guild posts, terracotta shingle mini-roof, glowing
                                            golden parchment bounty scrolls, hanging brass guild lantern!)
  6. ghibli_heal_totem_lantern.glb        — Ghibli Kodama Spirit Lantern Totem (~1.65m tall, feet strictly at y=0.0,
                                            mossy carved stone shrine pedestal w/ cute sitting Kodama, glowing
                                            emerald-cyan paper spirit lantern & hanging wooden chime tags!)
  7. ghibli_gale_jump_geyser_pad.glb      — Laputa Brass Wind-Ring Launcher Pad (~3.4m wide circular brass-and-marble
                                            ring dais rooted -0.45m, flat launch ring y=0.35m, glowing cyan wind
                                            runes & 0 overhead blocking polys!)

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python scripts/blender/build_round55_sky_airship_interiors.py
  Optional flags:
    --only=airship  (or parachute_crate, lighthouse, greenhouse, bounty_board, heal_totem, gale_pad)
    --render-previews  (renders silent Cycles OptiX preview PNGs into %TEMP%/rcr_r55_previews/)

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


def add_strut(name, mat, p0, p1, radius=0.04, vertices=10):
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


def add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.12, subdivisions=2, flatten_bot=0.78):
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


def add_stair_flight_3d(name, tread_mat, rail_mat, p_start, p_end, width, n_steps, rail_side=None, under_base_z=None, rail_h=0.90, slab_thick=0.30, finial_mat=None):
    """3D straight stair flight supporting arbitrary horizontal direction (straight or angled!)."""
    parts = []
    v0 = Vector(p_start)
    v1 = Vector(p_end)
    diff = v1 - v0
    horiz = Vector((diff.x, diff.y, 0.0))
    run = horiz.length
    if run < 0.05:
        return parts
    fwd = horiz / run
    right = Vector((fwd.y, -fwd.x, 0.0))  # perpendicular horizontal vector
    yaw_deg = math.degrees(math.atan2(fwd.y, fwd.x))
    step_len = run / float(n_steps)
    step_rise = diff.z / float(n_steps)

    for i in range(n_steps):
        t_mid = (i + 0.5) / float(n_steps)
        zt = v0.z + diff.z * ((i + 1) / float(n_steps))
        zb = under_base_z if under_base_z is not None else max(v0.z - slab_thick, zt - step_rise - slab_thick)
        h_slab = max(0.08, zt - zb)
        mid_xy = v0 + horiz * t_mid
        parts.append(add_prim(
            "cube",
            f"{name}_Step_{i}",
            tread_mat,
            loc=(mid_xy.x, mid_xy.y, (zb + zt) * 0.5),
            rot_deg=(0.0, 0.0, yaw_deg),
            scale=(step_len + 0.06, width, h_slab),
            bevel_w=0.015,
        ))

    if rail_side is not None and rail_mat is not None:
        side_offset = right * (rail_side * (width * 0.5 - 0.07))
        n_posts = max(3, n_steps // 3 + 1)
        for pi in range(n_posts):
            t = pi / float(n_posts - 1)
            bp = v0 + diff * t + side_offset
            parts.append(add_prim(
                "cyl",
                f"{name}_Post_{pi}",
                rail_mat,
                loc=(bp.x, bp.y, bp.z + rail_h * 0.5 - 0.04),
                radius=0.052,
                depth=rail_h + 0.12,
                vertices=8,
            ))
            if finial_mat is not None and (pi == 0 or pi == n_posts - 1):
                parts.append(add_prim("sphere", f"{name}_Finial_{pi}", finial_mat, loc=(bp.x, bp.y, bp.z + rail_h + 0.08), radius=0.075, segments=10, ring_count=6))
        p_rail_0 = v0 + side_offset + Vector((0, 0, rail_h - 0.04))
        p_rail_1 = v1 + side_offset + Vector((0, 0, rail_h - 0.04))
        parts.append(add_strut(f"{name}_TopRail", rail_mat, p_rail_0, p_rail_1, radius=0.048, vertices=10))
        parts.append(add_strut(f"{name}_MidRail", rail_mat, p_rail_0 - Vector((0, 0, 0.36)), p_rail_1 - Vector((0, 0, 0.36)), radius=0.032, vertices=8))
    return parts


def add_railing_span(name, mat, p0, p1, z_base, height=0.92, post_step=1.10, finial_mat=None):
    parts = []
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 0.05:
        return parts
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    parts.append(add_prim("cube", f"{name}_TopBar", mat, loc=(cx, cy, z_base + height - 0.04), rot_deg=(0, 0, ang), scale=(dist + 0.08, 0.095, 0.085), bevel_w=0.012))
    parts.append(add_prim("cube", f"{name}_MidBar", mat, loc=(cx, cy, z_base + height * 0.50), rot_deg=(0, 0, ang), scale=(dist + 0.04, 0.06, 0.06), bevel_w=0.008))
    parts.append(add_prim("cube", f"{name}_BotBar", mat, loc=(cx, cy, z_base + 0.10), rot_deg=(0, 0, ang), scale=(dist + 0.04, 0.07, 0.07), bevel_w=0.008))
    n_p = max(2, int(round(dist / post_step)) + 1)
    for i in range(n_p):
        t = i / float(n_p - 1)
        px = x0 + dx * t
        py = y0 + dy * t
        parts.append(add_prim("cyl", f"{name}_Post_{i}", mat, loc=(px, py, z_base + height * 0.5), radius=0.052, depth=height + 0.06, vertices=8))
        if finial_mat is not None and (i == 0 or i == n_p - 1):
            parts.append(add_prim("sphere", f"{name}_Finial_{i}", finial_mat, loc=(px, py, z_base + height + 0.09), scale=(0.075, 0.075, 0.095), segments=10, ring_count=6))
    return parts


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.26, radius=0.18, accent_mat=None):
    return [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.022, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.18, radius2=0.035, depth=0.14, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.21), scale=(radius, radius, radius * 1.18), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.34), major_radius=radius * 0.80, minor_radius=0.024, major_segments=14, minor_segments=6),
    ]


def add_arch_stone_ring(name, mat, cx, cy, z_spring, half_w, thickness_y, arch_h=0.52, axis="Y", n_seg=8):
    """Decorative curved stone/iron archway molding ABOVE z_spring (strictly >= z_spring so doorway stays 100% open!)."""
    parts = []
    for i in range(n_seg):
        a0 = math.pi * i / float(n_seg)
        a1 = math.pi * (i + 1) / float(n_seg)
        am = (a0 + a1) * 0.5
        du = (math.cos(a1) - math.cos(a0)) * (half_w + 0.08)
        dz = (math.sin(a1) - math.sin(a0)) * arch_h
        seg_len = math.hypot(du, dz) + 0.06
        # In Blender, rot_y(+theta) maps +X -> (cos(theta), 0, -sin(theta)), so to align +X along (du, dz) use rot_y = -atan2(dz, du)!
        ang = math.degrees(math.atan2(dz, du))
        u_pos = math.cos(am) * (half_w + 0.08)
        z_pos = z_spring + math.sin(am) * arch_h
        if axis == "Y":
            parts.append(add_prim(
                "cube", f"{name}_Voussoir_{i}", mat,
                loc=(cx + u_pos, cy, z_pos),
                rot_deg=(0.0, -ang, 0.0),
                scale=(seg_len, thickness_y, 0.16),
                bevel_w=0.015,
            ))
        else:
            parts.append(add_prim(
                "cube", f"{name}_Voussoir_{i}", mat,
                loc=(cx, cy + u_pos, z_pos),
                rot_deg=(ang, 0.0, 0.0),
                scale=(thickness_y, seg_len, 0.16),
                bevel_w=0.015,
            ))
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
    """Strictly assert ZERO polygons penetrate any open doorway/archway/launch volume (0.05m tolerance)."""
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
    """Parse exported binary GLB JSON chunk & assert baseColorTex==0, occlusionTexture wired, 0 null mats, expected nodes present."""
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

    null_mat_prims = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if "material" not in prim:
                null_mat_prims += 1

    if base_color_tex_count != 0:
        raise RuntimeError(f"[ALBEDO_CHECK FAIL] {os.path.basename(out_path)} has baseColorTex={base_color_tex_count} (MUST BE 0)!")
    if occ_tex_count == 0:
        raise RuntimeError(f"[AO_CHECK FAIL] {os.path.basename(out_path)} has 0 occlusionTexture mats!")
    if null_mat_prims != 0:
        raise RuntimeError(f"[NULL_MAT FAIL] {os.path.basename(out_path)} has {null_mat_prims} untextured/null-material primitives!")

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
        f"occTex={occ_tex_count}, nullMatPrims={null_mat_prims}, nodes={nodes_map}"
    )
    return {
        "mats": len(mats),
        "baseColorTex": base_color_tex_count,
        "occTex": occ_tex_count,
        "nullMatPrims": null_mat_prims,
        "nodes": nodes_map,
    }


def render_silent_preview(objs, tag, cam_dist=14.0, cam_az_deg=-38.0, cam_el_deg=22.0, target_z=2.0):
    """Render a quick silent OptiX GPU preview PNG into %TEMP%/rcr_r55_previews/ for visual QA."""
    prev_dir = os.path.join(tempfile.gettempdir(), "rcr_r55_previews")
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
        bg.inputs["Color"].default_value = (0.42, 0.66, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 0.92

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


def export_r55_glb(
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
        skip_mat_keywords=("glow", "eye", "steam", "water", "beam", "glass"),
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
        f"[R55_SKY] Exported {glb_name} ({size_bytes:,} bytes) | Godot AABB size={bounds_gd['size']} "
        f"y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]"
    )
    if "--render-previews" in sys.argv and preview_cfg is not None:
        render_silent_preview(objs, glb_name.replace(".glb", ""), **preview_cfg)
    return out_path, bounds_gd, verify_info


# ===========================================================================
# 1. ghibli_royal_sky_airship.glb
#    Patrolling Studio Ghibli Royal Sky Airship (~16.0m L facing +Z_gd/-Y_bl,
#    ~6.8m W, ~7.4m H) with separate AirshipPropellerL & AirshipPropellerR!
# ===========================================================================
def build_royal_sky_airship():
    clear_scene()
    hull_cream = gmat("Airship_EnvelopeCream", (0.97, 0.92, 0.80), roughness=0.58)
    hull_crimson = gmat("Airship_RoyalCrimson", (0.82, 0.16, 0.16), roughness=0.50, coat=0.14)
    royal_blue = gmat("Airship_AdriaticBlue", (0.16, 0.38, 0.68), roughness=0.50, coat=0.15)
    mahogany = gmat("Airship_WarmMahogany", (0.46, 0.24, 0.12), roughness=0.54, coat=0.18)
    deck_teak = gmat("Airship_BridgeTeak", (0.68, 0.44, 0.22), roughness=0.58)
    brass = gmat("Airship_PolishedBrass", (0.95, 0.76, 0.24), roughness=0.24, metallic=0.74)
    bronze = gmat("Airship_EngineBronze", (0.40, 0.28, 0.16), roughness=0.36, metallic=0.68)
    rope_cream = gmat("Airship_RiggingCord", (0.88, 0.80, 0.62), roughness=0.78)
    win_glow = gmat("Airship_CabinWindowGlow", (1.0, 0.88, 0.44), roughness=0.12, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.0)
    cyan_glow = gmat("Airship_NavigationCyanGlow", (0.20, 0.92, 1.0), roughness=0.10, emission_srgb=(0.18, 0.92, 1.0), emission_strength=3.2)

    body_parts = []

    # 1. Sculpted Dirigible Gasbag Hull (center z=2.10, Y_bl from -7.65 [nose +Z_gd] to +7.65 [tail -Z_gd])
    #    Built as custom multi-material faceted-ribbed Miyazaki dirigible loft with cream & crimson gores!
    hull_z = 2.10
    hull_half_l = 7.65
    rx_max = 2.42
    rz_max = 2.18

    def hull_radius(t_norm):
        """t_norm in [-1 (nose -Y_bl) .. +1 (tail +Y_bl)]: fuller Porco nose, sleekly tapered tail."""
        u = max(-0.999, min(0.999, t_norm))
        # Asymmetric aerodynamic dirigible profile
        if u < 0.0:
            # Fuller rounded nose
            s = abs(u)
            return math.sqrt(max(0.0, 1.0 - (s ** 2.15)))
        else:
            # Sleeker tapering stern
            s = u
            return math.sqrt(max(0.0, 1.0 - (s ** 1.68))) * (1.0 - 0.10 * s)

    mesh = bpy.data.meshes.new("Airship_GasbagHull_Mesh")
    hull_obj = bpy.data.objects.new("Airship_GasbagHull", mesh)
    link_obj(hull_obj)
    hull_obj.data.materials.append(hull_cream)   # mat 0
    hull_obj.data.materials.append(hull_crimson) # mat 1
    hull_obj.data.materials.append(brass)        # mat 2

    bm = bmesh.new()
    n_ax = 24
    n_rad = 28
    rings = []
    v_nose = bm.verts.new((0.0, -hull_half_l, hull_z))
    v_tail = bm.verts.new((0.0, +hull_half_l, hull_z))

    for ia in range(1, n_ax):
        t = -1.0 + 2.0 * (ia / float(n_ax))
        y = t * hull_half_l
        r_fac = hull_radius(t)
        ring = []
        for ir in range(n_rad):
            ang = math.tau * ir / float(n_rad)
            # Subtle gasbag rib puffing between 14 longitudinal ribs!
            rib = 1.0 + 0.018 * abs(math.sin(ang * 7.0))
            x = math.cos(ang) * rx_max * r_fac * rib
            z = hull_z + math.sin(ang) * rz_max * r_fac * rib
            ring.append(bm.verts.new((x, y, z)))
        rings.append((t, ring))

    # Nose cap faces (crimson nose cone!)
    t0, r0 = rings[0]
    for ir in range(n_rad):
        irn = (ir + 1) % n_rad
        f = bm.faces.new((v_nose, r0[irn], r0[ir]))
        f.material_index = 1

    # Axial hull quads: cream belly/flanks, crimson royal upper saddle & tail stripes, golden equatorial band!
    for idx in range(len(rings) - 1):
        ta, ra = rings[idx]
        tb, rb = rings[idx + 1]
        tm = (ta + tb) * 0.5
        for ir in range(n_rad):
            irn = (ir + 1) % n_rad
            f = bm.faces.new((ra[ir], ra[irn], rb[irn], rb[ir]))
            ang_m = math.tau * (ir + 0.5) / float(n_rad)
            sin_a = math.sin(ang_m)
            # Equatorial golden band right along sin_a in [-0.14 .. +0.14]
            if abs(sin_a) < 0.15 and abs(tm) < 0.84:
                f.material_index = 2
            # Royal crimson nose cap, stern cap, and bold crimson dorsal crown!
            elif tm < -0.74 or tm > 0.68 or sin_a > 0.55:
                f.material_index = 1
            else:
                f.material_index = 0

    # Tail cap faces (crimson)
    t_last, r_last = rings[-1]
    for ir in range(n_rad):
        irn = (ir + 1) % n_rad
        f = bm.faces.new((v_tail, r_last[ir], r_last[irn]))
        f.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    set_smooth(hull_obj, True)
    body_parts.append(hull_obj)

    # Prominent Raised Golden Equatorial Belt & 5 Circumferential Brass Structural Bands + Nose/Tail Brass Finials!
    # Nose mooring cone reaching Y_bl = -8.00m (+Z_gd = +8.00m) & tail finial at Y_bl = +8.00m (-Z_gd = -8.00m)
    body_parts.append(add_prim("cone", "Airship_NoseBrassCap", brass, loc=(0.0, -7.75, hull_z), rot_deg=(90, 0, 0), radius1=0.68, radius2=0.06, depth=0.52, vertices=20))
    body_parts.append(add_prim("sphere", "Airship_NoseTipOrb", brass, loc=(0.0, -7.94, hull_z), radius=0.09, segments=12, ring_count=8))
    body_parts.append(add_prim("cone", "Airship_TailBrassCone", brass, loc=(0.0, 7.75, hull_z), rot_deg=(-90, 0, 0), radius1=0.52, radius2=0.05, depth=0.50, vertices=18))

    for bi, ty in enumerate([-0.68, -0.34, 0.0, 0.34, 0.66]):
        y_b = ty * hull_half_l
        rf = hull_radius(ty)
        body_parts.append(add_prim(
            "torus", f"Airship_BrassRing_{bi}", brass,
            loc=(0.0, y_b, hull_z),
            rot_deg=(90, 0, 0),
            scale=(rx_max * rf / 2.40, rz_max * rf / 2.40, 1.0),
            major_radius=2.44,
            minor_radius=0.075,
            major_segments=32,
            minor_segments=8,
        ))
    # Equatorial raised golden trim strips along both flanks (Y_bl from -6.2 to +5.8)
    for sgn in (-1.0, 1.0):
        eq_pts = []
        eq_rads = []
        for si in range(13):
            t = -0.80 + 1.56 * (si / 12.0)
            rf = hull_radius(t)
            eq_pts.append(Vector((sgn * (rx_max * rf + 0.06), t * hull_half_l, hull_z)))
            eq_rads.append(0.11 if abs(t) < 0.55 else 0.08)
        body_parts.append(add_loft_tube(f"Airship_EqBrassRail_{int(sgn)}", brass, eq_pts, eq_rads, n_seg=8))
        # Royal Sapphire & Gold Crest Medallion on midship hull flank!
        body_parts.append(add_prim("cyl", f"Airship_CrestRim_{int(sgn)}", brass, loc=(sgn * 2.46, -0.60, hull_z + 0.55), rot_deg=(0, 90, 0), radius=0.62, depth=0.14, vertices=18))
        body_parts.append(add_prim("cyl", f"Airship_CrestField_{int(sgn)}", royal_blue, loc=(sgn * 2.51, -0.60, hull_z + 0.55), rot_deg=(0, 90, 0), radius=0.50, depth=0.12, vertices=18))
        body_parts.append(add_octa_crystal(f"Airship_CrestStar_{int(sgn)}", brass, (sgn * 2.58, -0.60, hull_z + 0.55), 0.08, 0.30, 0.34, sides=6))

    # 2. Porco Rosso / Laputa Swept Tail Stabilizer Fins (4 cruciform framed crimson-cream airfoil fins!)
    #    Horizontal elevators span X in [-3.40 .. +3.40] (~6.8m total wingspan!); Dorsal fin peaks at Z_bl = +4.95m!
    def add_airship_fin(fname, orientation):
        """Build a sleek tapered swept stabilizer fin with mahogany frame, cream inner panel & crimson edge stripe."""
        fp = []
        if orientation in ("L", "R"):
            s = -1.0 if orientation == "L" else 1.0
            # Main horizontal stabilizer blade (Y: 3.85..7.55, X: s*1.15 .. s*3.40)
            bm_f = bmesh.new()
            m_f = bpy.data.meshes.new(fname + "_Mesh")
            o_f = bpy.data.objects.new(fname, m_f)
            link_obj(o_f)
            # Swept trapezoidal airfoil vertices (top & bottom)
            pts_2d = [
                (s * 0.95, 3.70, 0.11),
                (s * 3.38, 5.45, 0.055),
                (s * 3.22, 7.35, 0.045),
                (s * 0.45, 7.55, 0.08),
            ]
            top_v = [bm_f.verts.new((px, py, hull_z + th)) for px, py, th in pts_2d]
            bot_v = [bm_f.verts.new((px, py, hull_z - th)) for px, py, th in pts_2d]
            bm_f.faces.new(top_v if s > 0 else list(reversed(top_v)))
            bm_f.faces.new(list(reversed(bot_v)) if s > 0 else bot_v)
            for k in range(4):
                kn = (k + 1) % 4
                bm_f.faces.new((top_v[k], top_v[kn], bot_v[kn], bot_v[k]))
            bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
            bm_f.to_mesh(m_f)
            bm_f.free()
            o_f.data.materials.append(hull_crimson)
            es = o_f.modifiers.new("EdgeSplit", "EDGE_SPLIT")
            es.use_edge_angle = True
            es.split_angle = math.radians(40.0)
            apply_modifiers(o_f)
            set_smooth(o_f, True)
            fp.append(o_f)
            # Cream stripe panel & brass leading edge trim
            fp.append(add_strut(f"{fname}_LeadBrass", brass, (s * 1.15, 3.78, hull_z), (s * 3.38, 5.45, hull_z), radius=0.075, vertices=10))
            fp.append(add_strut(f"{fname}_TipBrass", brass, (s * 3.38, 5.45, hull_z), (s * 3.22, 7.35, hull_z), radius=0.065, vertices=10))
            fp.append(add_strut(f"{fname}_BraceStrut", brass, (s * 1.25, 5.20, hull_z - 1.15), (s * 2.55, 5.65, hull_z - 0.06), radius=0.055, vertices=8))
            fp.append(add_prim("cube", f"{fname}_CreamBand", hull_cream, loc=(s * 2.30, 6.15, hull_z), rot_deg=(0, 0, s * 18.0), scale=(1.45, 0.52, 0.16), bevel_w=0.02))
        else:
            s = 1.0 if orientation == "TOP" else -1.0
            z_out = hull_z + (2.82 if s > 0 else -2.30)  # Top fin peaks at 4.92m; bottom rudder to -0.20m
            bm_f = bmesh.new()
            m_f = bpy.data.meshes.new(fname + "_Mesh")
            o_f = bpy.data.objects.new(fname, m_f)
            link_obj(o_f)
            pts_2d = [
                (3.75, hull_z + s * 0.90, 0.11),
                (5.55, z_out, 0.055),
                (7.45, z_out - s * 0.25, 0.045),
                (7.55, hull_z + s * 0.35, 0.08),
            ]
            r_v = [bm_f.verts.new((+th, py, pz)) for py, pz, th in pts_2d]
            l_v = [bm_f.verts.new((-th, py, pz)) for py, pz, th in pts_2d]
            bm_f.faces.new(r_v if s > 0 else list(reversed(r_v)))
            bm_f.faces.new(list(reversed(l_v)) if s > 0 else l_v)
            for k in range(4):
                kn = (k + 1) % 4
                bm_f.faces.new((r_v[k], r_v[kn], l_v[kn], l_v[k]))
            bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
            bm_f.to_mesh(m_f)
            bm_f.free()
            o_f.data.materials.append(hull_crimson)
            es = o_f.modifiers.new("EdgeSplit", "EDGE_SPLIT")
            es.use_edge_angle = True
            es.split_angle = math.radians(40.0)
            apply_modifiers(o_f)
            set_smooth(o_f, True)
            fp.append(o_f)
            fp.append(add_strut(f"{fname}_LeadBrass", brass, (0.0, 3.82, hull_z + s * 1.05), (0.0, 5.55, z_out), radius=0.075, vertices=10))
            fp.append(add_strut(f"{fname}_TipBrass", brass, (0.0, 5.55, z_out), (0.0, 7.45, z_out - s * 0.25), radius=0.065, vertices=10))
            fp.append(add_prim("cube", f"{fname}_CreamBand", hull_cream, loc=(0.0, 6.25, hull_z + s * 1.75), rot_deg=(-s * 16.0, 0, 0), scale=(0.16, 0.56, 1.35), bevel_w=0.02))
            if s > 0:
                # Tiny fluttering crimson royal pennant atop the dorsal tail fin (reaches Z_bl = 4.98m -> total H = 7.42m!)
                fp.append(add_prim("cyl", "Airship_TailMast", brass, loc=(0.0, 5.55, z_out + 0.04), radius=0.035, depth=0.18, vertices=8))
        return fp

    for ori in ("L", "R", "TOP", "BOT"):
        body_parts.extend(add_airship_fin(f"Airship_TailFin_{ori}", ori))

    # 3. Warm Mahogany & Brass Gondola Bridge beneath the hull (Z_bl = -2.42 .. -0.35m, Y_bl = -4.85 .. +3.25m)
    #    Lofted boat-prow wooden gondola cabin!
    gond_pts = [
        Vector((0.0, -4.75, -1.25)),
        Vector((0.0, -3.65, -1.30)),
        Vector((0.0, -1.60, -1.35)),
        Vector((0.0, +0.90, -1.35)),
        Vector((0.0, +2.65, -1.22)),
        Vector((0.0, +3.35, -1.05)),
    ]
    gond_rads = [0.22, 1.08, 1.44, 1.40, 1.02, 0.34]
    body_parts.append(add_loft_tube("Airship_GondolaHull", mahogany, gond_pts, gond_rads, n_seg=14, aspect_y=0.68))

    # Brass keel runner & armored rub-rails along the gondola flanks
    body_parts.append(add_box("Airship_GondolaKeel", brass, -0.20, 0.20, -3.35, 2.45, -2.26, -2.06, bevel_w=0.03))
    for sgn in (-1.0, 1.0):
        body_parts.append(add_strut(f"Airship_GondRubRailA_{int(sgn)}", brass, (sgn * 1.06, -3.55, -1.18), (sgn * 1.44, -1.55, -1.22), radius=0.07, vertices=10))
        body_parts.append(add_strut(f"Airship_GondRubRailB_{int(sgn)}", brass, (sgn * 1.44, -1.55, -1.22), (sgn * 1.40, +0.90, -1.22), radius=0.07, vertices=10))
        body_parts.append(add_strut(f"Airship_GondRubRailC_{int(sgn)}", brass, (sgn * 1.40, +0.90, -1.22), (sgn * 1.00, +2.60, -1.12), radius=0.07, vertices=10))

    # Forward Captain's Wheelhouse & Panoramic Glowing Cabin Windows (-Y_bl = Front +Z_gd!)
    body_parts.append(add_box("Airship_BridgeCabin", mahogany, -1.18, 1.18, -3.45, 1.35, -0.82, -0.22, bevel_w=0.04))
    body_parts.append(add_box("Airship_BridgeRoof", royal_blue, -1.28, 1.28, -3.58, 1.48, -0.24, -0.08, bevel_w=0.03))
    body_parts.append(add_box("Airship_BridgeBrassTrim", brass, -1.32, 1.32, -3.62, 1.52, -0.28, -0.20, bevel_w=0.015))
    # Front panoramic glowing bridge windows (3 bays facing +Z_gd!)
    for wx in (-0.72, 0.0, 0.72):
        body_parts.append(add_box(f"Airship_FrontWin_{wx}", win_glow, wx - 0.24, wx + 0.24, -3.52, -3.38, -0.74, -0.34, bevel_w=0.005))
        body_parts.append(add_box(f"Airship_FrontMull_{wx}", brass, wx - 0.30, wx + 0.30, -3.55, -3.42, -0.78, -0.72, bevel_w=0.005))
    # Glowing brass porthole cabin windows along Port (-X) & Starboard (+X) flanks!
    for sgn in (-1.0, 1.0):
        for py in (-2.55, -1.50, -0.45, 0.60):
            body_parts.append(add_prim("torus", f"Airship_PortRim_{int(sgn)}_{py}", brass, loc=(sgn * 1.22, py, -0.54), rot_deg=(0, 90, 0), major_radius=0.25, minor_radius=0.048, major_segments=16, minor_segments=6))
            body_parts.append(add_prim("cyl", f"Airship_PortGlass_{int(sgn)}_{py}", win_glow, loc=(sgn * 1.20, py, -0.54), rot_deg=(0, 90, 0), radius=0.22, depth=0.08, vertices=14))
        # Lower hull brass portholes
        for py in (-2.00, -0.70, 0.60):
            body_parts.append(add_prim("torus", f"Airship_LowPortRim_{int(sgn)}_{py}", brass, loc=(sgn * 1.38, py, -1.36), rot_deg=(0, 90, 0), major_radius=0.20, minor_radius=0.040, major_segments=14, minor_segments=6))
            body_parts.append(add_prim("cyl", f"Airship_LowPortGlass_{int(sgn)}_{py}", win_glow, loc=(sgn * 1.36, py, -1.36), rot_deg=(0, 90, 0), radius=0.17, depth=0.08, vertices=14))

    # Aft Teak Promenade Deck & Brass Railing (Y_bl = 1.35..2.85)
    body_parts.append(add_box("Airship_AftDeck", deck_teak, -1.04, 1.04, 1.35, 2.75, -0.82, -0.68, bevel_w=0.02))
    body_parts.extend(add_railing_span("Airship_AftRailL", brass, (-0.98, 1.40), (-0.88, 2.68), -0.68, height=0.62, post_step=0.65))
    body_parts.extend(add_railing_span("Airship_AftRailR", brass, (0.98, 1.40), (0.88, 2.68), -0.68, height=0.62, post_step=0.65))
    body_parts.extend(add_railing_span("Airship_AftRailB", brass, (-0.88, 2.68), (0.88, 2.68), -0.68, height=0.62, post_step=0.65))

    # Brass Prow Bow-Sprit & Glowing Cyan Sky-Navigation Headlamp at nose of gondola!
    body_parts.append(add_prim("cone", "Airship_ProwSpike", brass, loc=(0.0, -5.05, -1.20), rot_deg=(90, 0, 0), radius1=0.22, radius2=0.03, depth=0.82, vertices=12))
    body_parts.append(add_prim("sphere", "Airship_BowLamp", cyan_glow, loc=(0.0, -4.65, -0.94), radius=0.18, segments=12, ring_count=8))

    # 4. Prominent Bottom Cargo Drop Hatch at Gondola Underside (center Y_bl = -0.35 -> Z_gd = +0.35, Z_bl = -2.42m!)
    body_parts.append(add_box("Airship_CargoHatchFrame", brass, -0.82, 0.82, -1.18, 0.48, -2.42, -2.12, bevel_w=0.03))
    body_parts.append(add_box("Airship_CargoBayDoorL", royal_blue, -0.72, -0.04, -1.08, 0.38, -2.45, -2.26, bevel_w=0.015))
    body_parts.append(add_box("Airship_CargoBayDoorR", royal_blue, 0.04, 0.72, -1.08, 0.38, -2.45, -2.26, bevel_w=0.015))
    # Glowing amber cargo drop beacon lamps at the 4 corners of the cargo bay hatch!
    for hx in (-0.76, 0.76):
        for hy in (-1.12, 0.42):
            body_parts.append(add_prim("sphere", f"Airship_HatchBeacon_{hx}_{hy}", win_glow, loc=(hx, hy, -2.42), radius=0.085, segments=10, ring_count=6))

    # 5. Heavy Brass Suspension Struts & Taut Rigging Cables linking Gondola to Dirigible Hull
    for sgn in (-1.0, 1.0):
        for sy_g, sy_h in [(-3.10, -3.50), (-1.10, -1.20), (0.95, 1.05), (2.40, 2.75)]:
            body_parts.append(add_strut(
                f"Airship_SuspStrut_{int(sgn)}_{sy_g}", brass,
                (sgn * 1.15, sy_g, -0.20), (sgn * 1.75, sy_h, hull_z - 1.42),
                radius=0.068, vertices=10,
            ))
            body_parts.append(add_strut(
                f"Airship_RigWire_{int(sgn)}_{sy_g}", rope_cream,
                (sgn * 1.25, sy_g, -0.60), (sgn * 2.28, sy_h, hull_z - 0.12),
                radius=0.030, vertices=8,
            ))

    # 6. Twin Outrigger Engine Pylons & Streamlined Crimson-and-Brass Nacelles (at X_bl = ±2.95, Z_bl = -0.95)
    prop_y = -0.68
    prop_z = -0.95
    prop_x = 2.95
    for sgn, side in [(-1.0, "L"), (1.0, "R")]:
        # Swept outrigger wing spar from gondola to engine nacelle
        body_parts.append(add_prim(
            "cube", f"Airship_OutriggerWing_{side}", mahogany,
            loc=(sgn * 2.08, 0.15, prop_z),
            rot_deg=(0, 0, sgn * 8.0),
            scale=(1.92, 0.84, 0.18),
            bevel_w=0.03,
        ))
        body_parts.append(add_strut(f"Airship_WingUpperBrace_{side}", brass, (sgn * 1.24, 0.15, -0.25), (sgn * 2.78, 0.15, prop_z + 0.25), radius=0.055, vertices=8))
        body_parts.append(add_strut(f"Airship_WingLowerBrace_{side}", brass, (sgn * 1.18, 0.15, -1.78), (sgn * 2.78, 0.15, prop_z - 0.22), radius=0.055, vertices=8))
        # Streamlined engine pod nacelle (Y_bl = -0.58 .. +1.35)
        nac_pts = [
            Vector((sgn * prop_x, -0.55, prop_z)),
            Vector((sgn * prop_x, -0.20, prop_z)),
            Vector((sgn * prop_x, +0.55, prop_z)),
            Vector((sgn * prop_x, +1.25, prop_z)),
            Vector((sgn * prop_x, +1.58, prop_z)),
        ]
        body_parts.append(add_loft_tube(f"Airship_EngineNacelle_{side}", hull_crimson, nac_pts, [0.34, 0.44, 0.45, 0.30, 0.10], n_seg=16))
        body_parts.append(add_prim("torus", f"Airship_NacelleCowl_{side}", brass, loc=(sgn * prop_x, -0.45, prop_z), rot_deg=(90, 0, 0), major_radius=0.38, minor_radius=0.065, major_segments=18, minor_segments=8))
        body_parts.append(add_prim("cyl", f"Airship_PropShaft_{side}", bronze, loc=(sgn * prop_x, -0.60, prop_z), rot_deg=(90, 0, 0), radius=0.11, depth=0.30, vertices=12))
        # Twin angled brass exhaust stacks & glowing amber exhaust ports!
        for ez in (-0.22, 0.22):
            body_parts.append(add_prim("cyl", f"Airship_Exhaust_{side}_{ez}", bronze, loc=(sgn * (prop_x + 0.34), 0.35, prop_z + ez), rot_deg=(72, sgn * 18, 0), radius=0.065, depth=0.68, vertices=10))
        body_parts.append(add_prim("sphere", f"Airship_TailGlow_{side}", win_glow, loc=(sgn * prop_x, 1.50, prop_z), radius=0.14, segments=10, ring_count=6))

    body_obj = join_parts(body_parts, "RoyalSkyAirshipBody", pivot=(0.0, 0.0, 0.0))

    # 7. Separate Cleanly Pivoted Propeller Subnodes: AirshipPropellerL & AirshipPropellerR
    #    Blades lie in Blender X-Z plane (= Godot X-Y plane), shaft along Y_bl (= Godot Z_gd),
    #    so prop.rotate_z(delta * speed) in Godot spins cleanly around each hub!
    def build_propeller(node_name, px, py, pz):
        pp = []
        # Brass spinner cone facing forward (-Y_bl -> +Z_gd)
        pp.append(add_prim("cone", f"{node_name}_Spinner", brass, loc=(px, py - 0.16, pz), rot_deg=(90, 0, 0), radius1=0.17, radius2=0.03, depth=0.36, vertices=16))
        pp.append(add_prim("cyl", f"{node_name}_Hub", bronze, loc=(px, py, pz), rot_deg=(90, 0, 0), radius=0.18, depth=0.16, vertices=16))
        # 4 sculpted pitched mahogany propeller blades with bright golden-brass safety tips (radius = 1.02m!)
        # In Blender XYZ Euler, rot_x=20 pitches around local +X (blade length), then rot_y=-ang_d maps +X -> (cos(a), 0, +sin(a))!
        for bi in range(4):
            ang = bi * math.pi * 0.5 + math.pi * 0.25
            ca, sa = math.cos(ang), math.sin(ang)
            ang_d = math.degrees(ang)
            # Blade body (spans r = 0.14 .. 0.88)
            bx = px + ca * 0.51
            bz = pz + sa * 0.51
            pp.append(add_prim(
                "cube", f"{node_name}_Blade_{bi}", mahogany,
                loc=(bx, py, bz),
                rot_deg=(20.0, -ang_d, 0.0),
                scale=(0.74, 0.048, 0.19),
                bevel_w=0.015,
            ))
            # Golden brass blade tip cap (spans r = 0.84 .. 1.02)
            tx = px + ca * 0.93
            tz = pz + sa * 0.93
            pp.append(add_prim(
                "cube", f"{node_name}_Tip_{bi}", brass,
                loc=(tx, py, tz),
                rot_deg=(20.0, -ang_d, 0.0),
                scale=(0.20, 0.044, 0.155),
                bevel_w=0.012,
            ))
        return join_parts(pp, node_name, pivot=(px, py, pz))

    prop_l = build_propeller("AirshipPropellerL", -prop_x, prop_y, prop_z)
    prop_r = build_propeller("AirshipPropellerR", +prop_x, prop_y, prop_z)

    _, bounds_gd, verify_info = export_r55_glb(
        [body_obj, prop_l, prop_r],
        "ghibli_royal_sky_airship.glb",
        "GhibliRoyalSkyAirship_AO",
        ao_size=1024,
        dist=0.95,
        expected_nodes=["RoyalSkyAirshipBody", "AirshipPropellerL", "AirshipPropellerR"],
        preview_cfg={"cam_dist": 22.0, "cam_az_deg": -38.0, "cam_el_deg": 14.0, "target_z": 1.2},
    )

    return {
        "file": "ghibli_royal_sky_airship.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "propeller_subnodes": ["AirshipPropellerL", "AirshipPropellerR"],
        "propeller_pivots_gd": {
            "AirshipPropellerL": bl_pt_to_gd(-prop_x, prop_y, prop_z),
            "AirshipPropellerR": bl_pt_to_gd(+prop_x, prop_y, prop_z),
        },
        "propeller_spin_axis_gd": "Z",
        "cargo_hatch_local_gd": bl_pt_to_gd(0.0, -0.35, -2.45),
    }


# ===========================================================================
# 2. ghibli_sky_parachute_crate.glb
#    Brass-bound royal blue & gold crate (1.2x1.0x1.2m at y=0) + ParachuteCanopy
#    subnode centered at y=3.4m (incl. 4 taut cream rigging cords so hiding
#    ParachuteCanopy hides cords + canopy together on landing/pop!)
# ===========================================================================
def build_sky_parachute_crate():
    clear_scene()
    royal_blue = gmat("Crate_RoyalSapphireWood", (0.14, 0.34, 0.72), roughness=0.52, coat=0.18)
    deep_navy = gmat("Crate_DeepIndigoRecess", (0.09, 0.22, 0.50), roughness=0.60)
    brass = gmat("Crate_GuildGoldBrass", (0.95, 0.76, 0.24), roughness=0.24, metallic=0.74)
    chute_red = gmat("Crate_ChuteCrimson", (0.86, 0.18, 0.18), roughness=0.56, double_sided=True)
    chute_cream = gmat("Crate_ChuteCream", (0.98, 0.94, 0.82), roughness=0.58, double_sided=True)
    cord_cream = gmat("Crate_RiggingCord", (0.94, 0.88, 0.72), roughness=0.72)
    gold_glow = gmat("Crate_SupplyBeaconGlow", (1.0, 0.86, 0.34), roughness=0.12, emission_srgb=(1.0, 0.82, 0.26), emission_strength=3.2)

    # 1. SupplyCrateBody (strictly 1.20 x 1.00 x 1.20m seated at z = 0.00 .. 1.00!)
    crate_parts = []
    # Main recessed sapphire body core
    crate_parts.append(add_box("Crate_InnerCore", deep_navy, -0.54, 0.54, -0.54, 0.54, 0.04, 0.92, bevel_w=0.015))
    # Sculpted royal-blue paneled outer planks (leaving recessed shadow reveals)
    crate_parts.append(add_box("Crate_BasePlinth", royal_blue, -0.58, 0.58, -0.58, 0.58, 0.00, 0.14, bevel_w=0.018))
    crate_parts.append(add_box("Crate_MidBeltWood", royal_blue, -0.57, 0.57, -0.57, 0.57, 0.42, 0.56, bevel_w=0.015))
    # Domed royal-blue treasure chest lid (z = 0.78 .. 0.99), layered cleanly inside brass corner posts (0 z-fighting!)
    crate_parts.append(add_box("Crate_LidBase", royal_blue, -0.582, 0.582, -0.582, 0.582, 0.78, 0.93, bevel_w=0.022))
    crate_parts.append(add_box("Crate_LidCrown", royal_blue, -0.47, 0.47, -0.47, 0.47, 0.92, 0.99, bevel_w=0.020))

    # Heavy Riveted Brass Corner Straps, Belly Band & Cross-Braces (proud outer layer -0.600 .. +0.600)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            crate_parts.append(add_box(f"Crate_CornerPost_{int(sx)}_{int(sy)}", brass, sx * 0.52 - 0.08, sx * 0.52 + 0.08, sy * 0.52 - 0.08, sy * 0.52 + 0.08, 0.00, 0.955, bevel_w=0.014))
            # Top brass tie-down D-rings for the 4 parachute rigging cords!
            crate_parts.append(add_prim("torus", f"Crate_TieRing_{int(sx)}_{int(sy)}", brass, loc=(sx * 0.50, sy * 0.50, 0.96), rot_deg=(90, 0, 45 * sx * sy), major_radius=0.075, minor_radius=0.022, major_segments=14, minor_segments=6))
    # Horizontal brass straps wrapping top & bottom of crate (cleanly recessed 7mm inside corner posts -> 0 coplanar faces!)
    for bz in (0.14, 0.49, 0.80):
        crate_parts.append(add_box(f"Crate_BrassBelt_{bz:.2f}", brass, -0.592, 0.592, -0.592, 0.592, bz - 0.035, bz + 0.035, bevel_w=0.008))
    # Diagonal X-trim & glowing royal supply lock badges on all 4 vertical faces!
    for fidx, (fx, fy, rot_z) in enumerate([(0.0, -0.59, 0.0), (0.0, 0.59, 180.0), (-0.59, 0.0, -90.0), (0.59, 0.0, 90.0)]):
        crate_parts.append(add_prim("cyl", f"Crate_BadgeRim_{fidx}", brass, loc=(fx, fy, 0.50), rot_deg=(90, 0, rot_z), radius=0.18, depth=0.05, vertices=8))
        crate_parts.append(add_octa_crystal(f"Crate_BadgeGem_{fidx}", gold_glow, (fx * 1.04, fy * 1.04, 0.50), 0.11, 0.05, 0.14, rot_deg=(0, 0, rot_z), sides=6))
    # Top glowing royal beacon crystal on lid center
    crate_parts.append(add_prim("torus", "Crate_TopCrownRing", brass, loc=(0.0, 0.0, 0.99), major_radius=0.24, minor_radius=0.038, major_segments=20, minor_segments=6))
    crate_parts.append(add_octa_crystal("Crate_TopGem", gold_glow, (0.0, 0.0, 1.00), 0.16, 0.16, 0.09, sides=6))

    crate_obj = join_parts(crate_parts, "SupplyCrateBody", pivot=(0.0, 0.0, 0.0))

    # 2. Separate ParachuteCanopy subnode pivoted cleanly at Blender (0.0, 0.0, 3.40) -> Godot (0.0, 3.40, 0.0)!
    #    Includes domed 12-gore striped crimson & cream canopy + scalloped hem + brass vent + 4 taut cream cords!
    chute_piv = (0.0, 0.0, 3.40)
    chute_parts = []

    # Sculpted buoyant domed canopy (rim at z=2.92m, apex at z=4.08m, radius=1.96m -> centered at z=3.40m!)
    m_c = bpy.data.meshes.new("Parachute_Dome_Mesh")
    o_c = bpy.data.objects.new("Parachute_Dome", m_c)
    link_obj(o_c)
    o_c.data.materials.append(chute_red)   # 0
    o_c.data.materials.append(chute_cream) # 1

    bm = bmesh.new()
    n_gores = 12
    sub_per_gore = 2
    n_seg = n_gores * sub_per_gore  # 24 around
    n_lat = 8
    r_max = 1.96
    z_rim = 2.94
    z_top = 4.06
    c_rings = []
    for il in range(n_lat + 1):
        u = il / float(n_lat)  # 0 = top vent (r=0.22), 1 = scalloped outer hem (r=r_max)
        theta = 0.14 + u * (math.pi * 0.46)  # smooth hemispherical dome
        r_base = r_max * math.sin(theta)
        z_base = z_rim + (z_top - z_rim) * math.cos(theta)
        ring = []
        for iseg in range(n_seg):
            ang = math.tau * iseg / float(n_seg)
            # Gentle gore billowing puffing out between seams!
            gore_phase = (iseg % sub_per_gore) / float(sub_per_gore)
            puff = 1.0 + 0.048 * math.sin(gore_phase * math.pi) * math.sin(u * math.pi)
            scallop_z = -0.09 * math.sin(gore_phase * math.pi) if il == n_lat else 0.0
            ring.append(bm.verts.new((math.cos(ang) * r_base * puff, math.sin(ang) * r_base * puff, z_base + scallop_z)))
        c_rings.append(ring)

    for il in range(n_lat):
        ra, rb = c_rings[il], c_rings[il + 1]
        for iseg in range(n_seg):
            isn = (iseg + 1) % n_seg
            f = bm.faces.new((ra[iseg], ra[isn], rb[isn], rb[iseg]))
            gore_idx = iseg // sub_per_gore
            f.material_index = gore_idx % 2

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(m_c)
    bm.free()
    sol = o_c.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.045
    sol.offset = 0.0
    apply_modifiers(o_c)
    set_smooth(o_c, True)
    chute_parts.append(o_c)

    # Brass apex crown cap & vent ring at top of canopy + brass harness collector ring at z=2.02m
    chute_parts.append(add_prim("torus", "Chute_ApexBrassRing", brass, loc=(0.0, 0.0, z_top - 0.02), major_radius=0.28, minor_radius=0.042, major_segments=20, minor_segments=6))
    chute_parts.append(add_prim("sphere", "Chute_ApexCap", brass, loc=(0.0, 0.0, z_top + 0.03), scale=(0.24, 0.24, 0.12), segments=14, ring_count=8))
    chute_parts.append(add_prim("torus", "Chute_HarnessRing", brass, loc=(0.0, 0.0, 2.02), major_radius=0.18, minor_radius=0.036, major_segments=18, minor_segments=6))

    # 8 Upper shroud lines from canopy perimeter seams down to central harness ring
    for si in range(8):
        sa = math.radians(22.5 + si * 45.0)
        p_rim = (math.cos(sa) * (r_max * 0.96), math.sin(sa) * (r_max * 0.96), z_rim + 0.02)
        p_hub = (math.cos(sa) * 0.16, math.sin(sa) * 0.16, 2.02)
        chute_parts.append(add_strut(f"Chute_UpperShroud_{si}", cord_cream, p_rim, p_hub, radius=0.018, vertices=6))

    # 4 Taut Lower Cream Rigging Cords from central harness ring directly to the 4 crate corner brass tie-rings!
    for ci, (sx, sy) in enumerate([(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]):
        p_top = (sx * 0.12, sy * 0.12, 2.02)
        p_bot = (sx * 0.50, sy * 0.50, 0.98)
        chute_parts.append(add_strut(f"Chute_LowerCord_{ci}", cord_cream, p_top, p_bot, radius=0.024, vertices=8))

    chute_obj = join_parts(chute_parts, "ParachuteCanopy", pivot=chute_piv)

    _, bounds_gd, verify_info = export_r55_glb(
        [crate_obj, chute_obj],
        "ghibli_sky_parachute_crate.glb",
        "GhibliSkyParachuteCrate_AO",
        ao_size=512,
        dist=0.55,
        expected_nodes=["SupplyCrateBody", "ParachuteCanopy"],
        preview_cfg={"cam_dist": 6.8, "cam_az_deg": -32.0, "cam_el_deg": 14.0, "target_z": 2.1},
    )

    return {
        "file": "ghibli_sky_parachute_crate.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "crate_size_gd": [1.20, 1.00, 1.20],
        "canopy_subnode_name": "ParachuteCanopy",
        "canopy_pivot_gd": bl_pt_to_gd(*chute_piv),
        "recommended_crate_collider_box": bl_box_to_gd(-0.60, 0.60, -0.60, 0.60, 0.0, 1.00),
    }


# ===========================================================================
# 3. ghibli_enterable_harbor_lighthouse.glb
#    Enterable Coastal Sapphire Lighthouse & Watch-Gallery (~6.6m octagonal
#    mossy-stone plinth -0.90..0.35, open Front +Z arched doorway 2.30x2.80m,
#    blue-and-white coastal tower, 3-flight exterior wrap-around stone stairs
#    climbing smoothly to +7.40m ocean-view lantern gallery deck + pivoted
#    glowing LighthouseLampBeam!)
# ===========================================================================
def build_enterable_harbor_lighthouse():
    clear_scene()
    stone_dk = gmat("Lighthouse_SeaBasalt", (0.42, 0.44, 0.46), roughness=0.84)
    stone_lt = gmat("Lighthouse_HarborLimestone", (0.68, 0.67, 0.62), roughness=0.78)
    moss = gmat("Lighthouse_CoastalMoss", (0.28, 0.62, 0.30), roughness=0.76)
    plaster_w = gmat("Lighthouse_SeafoamWhite", (0.97, 0.96, 0.91), roughness=0.62)
    sapphire = gmat("Lighthouse_AdriaticSapphire", (0.14, 0.42, 0.76), roughness=0.50, coat=0.16)
    turquoise = gmat("Lighthouse_TurquoiseCupola", (0.14, 0.60, 0.64), roughness=0.38, metallic=0.28, coat=0.26)
    oak_floor = gmat("Lighthouse_KeeperOak", (0.64, 0.44, 0.24), roughness=0.60)
    timber = gmat("Lighthouse_DriftwoodTimber", (0.42, 0.26, 0.15), roughness=0.68)
    brass = gmat("Lighthouse_MaritimeBrass", (0.95, 0.76, 0.25), roughness=0.24, metallic=0.74)
    win_glow = gmat("Lighthouse_PortholeGlow", (1.0, 0.88, 0.46), roughness=0.12, emission_srgb=(1.0, 0.84, 0.36), emission_strength=2.6)
    beam_glow = gmat("Lighthouse_FresnelBeamGlow", (1.0, 0.94, 0.58), roughness=0.06, emission_srgb=(1.0, 0.90, 0.48), emission_strength=4.2)
    cyan_prism = gmat("Lighthouse_PrismCoreGlow", (0.42, 0.96, 1.0), roughness=0.06, emission_srgb=(0.38, 0.94, 1.0), emission_strength=3.8)
    buoy_red = gmat("Lighthouse_LifeBuoyRed", (0.86, 0.20, 0.18), roughness=0.48)

    body_parts = []

    # 1. Grounded Octagonal Mossy-Stone Plinth (-0.90 .. 0.35m, width ~6.6m across flats!)
    #    Octagon circumradius for 6.6m flat-to-flat = 3.30 / cos(22.5 deg) = 3.572m (rotated 22.5 deg so flats face N/S/E/W!)
    body_parts.append(add_prim("cyl", "LH_OctPlinth", stone_dk, loc=(0.0, 0.0, -0.295), rot_deg=(0, 0, 22.5), radius=3.58, depth=1.21, vertices=8, bevel_w=0.04))
    body_parts.append(add_prim("cyl", "LH_PlinthCapTrim", stone_lt, loc=(0.0, 0.0, 0.32), rot_deg=(0, 0, 22.5), radius=3.48, depth=0.08, vertices=8, bevel_w=0.015))
    # Interior warm oak keeper's floor strictly at z = 0.35m
    body_parts.append(add_prim("cyl", "LH_InteriorOakFloor", oak_floor, loc=(0.0, 0.0, 0.33), rot_deg=(0, 0, 22.5), radius=2.72, depth=0.04, vertices=8))

    # Front (+Z_gd / -Y_bl) Entry Stone Step Slab (y in [-4.05..-3.30], z in [-0.90..0.18])
    body_parts.append(add_box("LH_FrontStepLo", stone_lt, -1.55, 1.55, -4.05, -3.30, -0.90, 0.18, bevel_w=0.025))
    # Mossy coastal tufts tucked along outer plinth faces (strictly clear of Front door & stairs!)
    for mi, (mx, my, msc) in enumerate([
        (-3.28, -1.45, (0.58, 0.44, 0.24)),
        (-2.25, -2.95, (0.48, 0.42, 0.22)),
        (2.15, -3.05, (0.48, 0.42, 0.22)),
        (-2.90, 1.75, (0.52, 0.46, 0.26)),
        (1.60, 3.20, (0.56, 0.44, 0.24)),
    ]):
        body_parts.append(add_soft_puff(f"LH_PlinthMoss_{mi}", moss, (mx, my, 0.24), scale=msc, seed=5530 + mi, wob=0.14))

    # 2. Enterable Hollow Ground-Floor Keeper's Chamber (z = 0.35 .. 3.70m)
    #    Clean square-chamfered/octagonal wall shell (inner open room X in [-2.55..+2.55], Y in [-2.55..+2.55]):
    #    Front (-Y_bl -> +Z_gd) wall sits at Y_bl in [-3.05..-2.55], with WIDE OPEN ARCHED DOORWAY:
    #      X_bl in [-1.15 .. +1.15] (2.30m wide!), Z_bl in [0.35 .. 3.15] (2.80m tall!) -> 0 blocking polys!
    #    Front wall Left & Right piers + header lintel (z = 3.15..3.70), flush to octagon corners at x = ±2.15!
    body_parts.append(add_box("LH_WallFrontL", plaster_w, -2.18, -1.15, -3.05, -2.55, 0.35, 3.70, bevel_w=0.02))
    body_parts.append(add_box("LH_WallFrontR", plaster_w, 1.15, 2.18, -3.05, -2.55, 0.35, 3.70, bevel_w=0.02))
    body_parts.append(add_box("LH_WallFrontLintel", sapphire, -1.25, 1.25, -3.05, -2.55, 3.15, 3.70, bevel_w=0.02))
    # Carved stone doorway jambs & decorative curved stone archway ring strictly >= z=3.15m!
    body_parts.append(add_box("LH_DoorJambL", stone_lt, -1.36, -1.15, -3.14, -2.48, 0.35, 3.18, bevel_w=0.015))
    body_parts.append(add_box("LH_DoorJambR", stone_lt, 1.15, 1.36, -3.14, -2.48, 0.35, 3.18, bevel_w=0.015))
    body_parts.extend(add_arch_stone_ring("LH_FrontArch", stone_lt, 0.0, -2.85, 3.16, 1.16, 0.66, arch_h=0.46, axis="Y", n_seg=8))
    # Glowing brass harbor lantern mounted cleanly above Front arch keystone (z = 3.68m!)
    body_parts.append(add_prim("sphere", "LH_EntryKeyLamp", win_glow, loc=(0.0, -3.22, 3.56), radius=0.17, segments=12, ring_count=8))
    body_parts.append(add_prim("cone", "LH_EntryKeyCap", brass, loc=(0.0, -3.22, 3.74), radius1=0.24, radius2=0.04, depth=0.14, vertices=10))

    # Solid Left (-X), Right (+X), Rear (+Y_bl) ground walls + 4 flush tangent chamfered octagonal stone corners!
    body_parts.append(add_box("LH_WallLeft", plaster_w, -3.05, -2.55, -2.18, 2.18, 0.35, 3.70, bevel_w=0.02))
    body_parts.append(add_box("LH_WallRight", plaster_w, 2.55, 3.05, -2.18, 2.18, 0.35, 3.70, bevel_w=0.02))
    body_parts.append(add_box("LH_WallRear", plaster_w, -2.18, 2.18, 2.55, 3.05, 0.35, 3.70, bevel_w=0.02))
    for cname, (cx, cy, ang) in [
        ("FL", (-2.42, -2.42, -45.0)),
        ("FR", (2.42, -2.42, 45.0)),
        ("BL", (-2.42, 2.42, 45.0)),
        ("BR", (2.42, 2.42, -45.0)),
    ]:
        body_parts.append(add_prim("cube", f"LH_ChamferWall_{cname}", stone_lt, loc=(cx, cy, 2.025), rot_deg=(0, 0, ang), scale=(1.42, 0.54, 3.35), bevel_w=0.025))

    # Sapphire coastal belt ring around ground floor top (z = 3.45..3.90m) + interior ceiling slab!
    body_parts.append(add_prim("cyl", "LH_GroundCeiling", timber, loc=(0.0, 0.0, 3.64), rot_deg=(0, 0, 22.5), radius=2.88, depth=0.22, vertices=8))
    body_parts.append(add_prim("torus", "LH_CorniceBand", sapphire, loc=(0.0, 0.0, 3.74), major_radius=2.88, minor_radius=0.14, major_segments=16, minor_segments=8))

    # Cozy Keeper's Chamber Interior Details (tucked tightly against solid rear/side walls, center clear for Gold Chest!)
    body_parts.append(add_box("LH_KeeperChartTable", timber, -1.45, 1.45, 1.72, 2.48, 0.35, 1.12, bevel_w=0.02))
    body_parts.append(add_box("LH_ChartMap", plaster_w, -0.85, 0.85, 1.84, 2.36, 1.12, 1.16, bevel_w=0.005))
    body_parts.append(add_prim("cyl", "LH_ChartLamp", win_glow, loc=(1.10, 2.08, 1.32), radius=0.11, depth=0.32, vertices=10))
    body_parts.append(add_prim("torus", "LH_WallLifeBuoy", buoy_red, loc=(-2.50, 0.0, 1.95), rot_deg=(0, 90, 0), major_radius=0.38, minor_radius=0.10, major_segments=16, minor_segments=8))
    body_parts.append(add_prim("cyl", "LH_SupplyKegA", timber, loc=(2.05, 1.35, 0.78), radius=0.32, depth=0.86, vertices=12))
    body_parts.append(add_prim("cyl", "LH_SupplyKegB", timber, loc=(-2.05, 1.35, 0.72), radius=0.28, depth=0.74, vertices=12))
    body_parts.extend(add_hanging_lantern("LH_InteriorLantern", brass, win_glow, 0.0, 0.0, 3.54, chain_len=0.12, radius=0.16, accent_mat=sapphire))

    # 3. Blue-and-White Striped Tapered Coastal Lighthouse Tower Shaft (z = 3.72 .. 7.40m)
    #    Alternating bold Studio Ghibli Adriatic Sapphire & Seafoam White tapered cylindrical rings!
    stripe_specs = [
        ("Band1_Sapphire", 3.72, 4.62, 2.66, 2.52, sapphire),
        ("Band2_White",    4.62, 5.56, 2.52, 2.38, plaster_w),
        ("Band3_Sapphire", 5.56, 6.48, 2.38, 2.25, sapphire),
        ("Band4_White",    6.48, 7.22, 2.25, 2.18, plaster_w),
    ]
    for sname, zb, zt, rb, rt, smat in stripe_specs:
        body_parts.append(add_prim("cone", f"LH_{sname}", smat, loc=(0.0, 0.0, (zb + zt) * 0.5), radius1=rb, radius2=rt, depth=(zt - zb) + 0.02, vertices=24))
    # Warm glowing brass porthole windows on upper shaft (pushed cleanly proud of sloped cone so full glowing disc shows!)
    for pa_deg, pz in [(-90.0, 5.10), (0.0, 5.10), (180.0, 6.00), (-90.0, 6.85)]:
        pa = math.radians(pa_deg)
        pr = 2.51 if pz < 5.5 else (2.37 if pz < 6.4 else 2.27)
        body_parts.append(add_prim("torus", f"LH_ShaftPortRim_{int(pa_deg)}_{pz:.1f}", brass, loc=(math.cos(pa) * pr, math.sin(pa) * pr, pz), rot_deg=(0, 90, pa_deg), major_radius=0.34, minor_radius=0.065, major_segments=18, minor_segments=6))
        body_parts.append(add_prim("cyl", f"LH_ShaftPortGlass_{int(pa_deg)}_{pz:.1f}", win_glow, loc=(math.cos(pa) * (pr - 0.03), math.sin(pa) * (pr - 0.03), pz), rot_deg=(0, 90, pa_deg), radius=0.30, depth=0.18, vertices=16))

    # 4. Exterior Wrap-Around Stone Staircase climbing cleanly up to +7.40m Gallery Deck!
    #    All 3 flights < 30 deg slope, zero interference with Front +Z doorway!
    #    Foot pad (+X, -Y_bl): x in [3.05..4.35], y in [-3.40..-2.25], top z=0.35
    body_parts.append(add_box("LH_StairFootPad", stone_lt, 3.05, 4.35, -3.40, -2.25, -0.90, 0.35, bevel_w=0.02))
    body_parts.append(add_box("LH_StairFootStep", stone_lt, 3.05, 4.35, -4.05, -3.40, -0.90, 0.18, bevel_w=0.02))
    #    Flight 1 (East +X flank): (3.70, -2.25, 0.35) -> (3.70, +2.35, 2.70), width=1.30, slope=27.1 deg!
    body_parts.extend(add_stair_flight_3d("LH_StairF1", stone_lt, brass, (3.70, -2.25, 0.35), (3.70, 2.35, 2.70), 1.30, 12, rail_side=1.0, slab_thick=0.36, finial_mat=brass))
    #    Stone arch support under Flight 1 & Mid-Landing 1 (NE corner: x in [3.05..4.35], y in [2.35..3.70], top z=2.70)
    body_parts.append(add_box("LH_Landing1Slab", stone_lt, 3.05, 4.35, 2.35, 3.70, 2.34, 2.70, bevel_w=0.02))
    body_parts.append(add_box("LH_Landing1Pier", stone_dk, 3.25, 4.15, 2.55, 3.50, -0.90, 2.36, bevel_w=0.03))
    body_parts.extend(add_railing_span("LH_Land1RailE", brass, (4.28, 2.38), (4.28, 3.63), 2.70, height=0.90, post_step=0.65, finial_mat=brass))
    body_parts.extend(add_railing_span("LH_Land1RailN", brass, (4.28, 3.63), (3.08, 3.63), 2.70, height=0.90, post_step=0.65))
    #    Flight 2 (Rear +Y_bl flank): (3.05, 3.025, 2.70) -> (-2.35, 3.025, 5.25), width=1.30, slope=25.3 deg!
    body_parts.extend(add_stair_flight_3d("LH_StairF2", stone_lt, brass, (3.05, 3.025, 2.70), (-2.35, 3.025, 5.25), 1.30, 13, rail_side=1.0, slab_thick=0.36, finial_mat=brass))
    #    Corbel stone bracket midway under Flight 2
    body_parts.append(add_prim("cube", "LH_F2Corbel", stone_dk, loc=(0.35, 3.025, 3.15), rot_deg=(18, 0, 0), scale=(0.56, 0.90, 1.30), bevel_w=0.03))
    #    Mid-Landing 2 (NW corner: x in [-3.65..-2.35], y in [2.35..3.70], top z=5.25)
    body_parts.append(add_box("LH_Landing2Slab", stone_lt, -3.65, -2.35, 2.35, 3.70, 4.89, 5.25, bevel_w=0.02))
    body_parts.append(add_box("LH_Landing2Pier", stone_dk, -3.45, -2.55, 2.55, 3.50, -0.90, 4.91, bevel_w=0.03))
    body_parts.extend(add_railing_span("LH_Land2RailN", brass, (-2.38, 3.63), (-3.58, 3.63), 5.25, height=0.90, post_step=0.65, finial_mat=brass))
    body_parts.extend(add_railing_span("LH_Land2RailW", brass, (-3.58, 3.63), (-3.58, 2.38), 5.25, height=0.90, post_step=0.65))
    #    Flight 3 (West -X flank): (-3.00, 2.35, 5.25) -> (-3.00, -1.45, 7.40), width=1.30, slope=29.5 deg!
    body_parts.extend(add_stair_flight_3d("LH_StairF3", stone_lt, brass, (-3.00, 2.35, 5.25), (-3.00, -1.45, 7.40), 1.30, 11, rail_side=1.0, slab_thick=0.36, finial_mat=brass))
    #    Corbel stone bracket midway under Flight 3
    body_parts.append(add_prim("cube", "LH_F3Corbel", stone_dk, loc=(-3.00, 0.45, 5.60), rot_deg=(0, 20, 0), scale=(0.90, 0.56, 1.35), bevel_w=0.03))
    #    Deck entry apron slab uniting Flight 3 (-3.00, -1.45) smoothly into the circular +7.40m gallery deck!
    body_parts.append(add_box("LH_StairTopApron", stone_lt, -3.68, -2.32, -2.30, -1.40, 7.04, 7.40, bevel_w=0.02))

    # 5. Ocean-View Lantern Gallery Deck at z = +7.40m (outer radius = 3.68m, corbelled stone cornice beneath!)
    body_parts.append(add_prim("cone", "LH_GalleryCorbel", stone_lt, loc=(0.0, 0.0, 6.72), radius1=2.24, radius2=3.54, depth=0.98, vertices=24, bevel_w=0.03))
    body_parts.append(add_prim("cyl", "LH_GalleryDeck", stone_lt, loc=(0.0, 0.0, 7.22), radius=3.68, depth=0.36, vertices=24, bevel_w=0.03))
    body_parts.append(add_prim("torus", "LH_GalleryBrassRim", brass, loc=(0.0, 0.0, 7.36), major_radius=3.66, minor_radius=0.075, major_segments=32, minor_segments=8))
    # 12 decorative stone corbel teeth under the gallery deck rim
    for ci in range(12):
        ca = ci * math.tau / 12.0
        body_parts.append(add_prim("cube", f"LH_CorbelTooth_{ci}", stone_dk, loc=(math.cos(ca) * 2.90, math.sin(ca) * 2.90, 6.75), rot_deg=(0, 0, math.degrees(ca)), scale=(0.88, 0.24, 0.48), bevel_w=0.02))

    # Perimeter Brass Gallery Railings at r = 3.54m (leaving a wide clean stair arrival opening around West-South-West: angle 192..224 deg -> (-3.00, -1.45) is at angle 205.8 deg!)
    n_rail_segs = 16
    r_rail = 3.54
    for ri in range(n_rail_segs):
        a0 = ri * math.tau / n_rail_segs
        a1 = (ri + 1) * math.tau / n_rail_segs
        am_deg = math.degrees((a0 + a1) * 0.5)
        # Leave clean arrival gap spanning ~190..230 deg right where Flight 3 meets the deck!
        if 186.0 <= am_deg <= 232.0:
            continue
        p0 = (math.cos(a0) * r_rail, math.sin(a0) * r_rail)
        p1 = (math.cos(a1) * r_rail, math.sin(a1) * r_rail)
        body_parts.extend(add_railing_span(f"LH_GalRail_{ri}", brass, p0, p1, 7.40, height=0.94, post_step=1.40, finial_mat=brass if ri % 2 == 0 else None))
    # Cute brass ocean-watching telescope mounted at Front (-Y_bl -> +Z_gd) edge of gallery deck!
    body_parts.append(add_prim("cyl", "LH_ScopeStand", brass, loc=(0.0, -3.10, 7.98), radius=0.06, depth=1.16, vertices=10))
    body_parts.append(add_prim("cone", "LH_ScopeTube", brass, loc=(0.0, -3.15, 8.62), rot_deg=(82, 0, 0), radius1=0.11, radius2=0.065, depth=0.88, vertices=14))

    # 6. Lantern Watch-House Drum, Brass Mullions & Domed Turquoise Cupola (z = 7.40 .. 12.65m)
    #    Solid sapphire waist drum (z = 7.40..8.18m, r = 1.46m), open lantern glass cage (z = 8.18..9.95m, 8 slim brass mullions),
    #    allowing LighthouseLampBeam (pivoted at z = 9.05m) to shine cleanly 360 degrees!
    body_parts.append(add_prim("cyl", "LH_LanternDrum", sapphire, loc=(0.0, 0.0, 7.79), radius=1.48, depth=0.78, vertices=16, bevel_w=0.02))
    body_parts.append(add_prim("torus", "LH_LanternSill", brass, loc=(0.0, 0.0, 8.18), major_radius=1.50, minor_radius=0.08, major_segments=24, minor_segments=8))
    body_parts.append(add_prim("torus", "LH_LanternEave", brass, loc=(0.0, 0.0, 9.95), major_radius=1.54, minor_radius=0.09, major_segments=24, minor_segments=8))
    for mi in range(8):
        ma = math.radians(22.5 + mi * 45.0)
        body_parts.append(add_prim("cyl", f"LH_LanternMullion_{mi}", brass, loc=(math.cos(ma) * 1.44, math.sin(ma) * 1.44, 9.06), radius=0.055, depth=1.78, vertices=8))
    # Pedestal spindle rising to hold LighthouseLampBeam
    body_parts.append(add_prim("cyl", "LH_LampPedestal", brass, loc=(0.0, 0.0, 8.38), radius=0.38, depth=0.44, vertices=16))

    # Sweeping Domed Turquoise Copper Cupola (z = 9.95 .. 11.75m) + Brass Meridian Ribs + Golden Spire Finial (z = 12.65m!)
    dome_pts = [
        Vector((0.0, 0.0, 9.92)),
        Vector((0.0, 0.0, 10.22)),
        Vector((0.0, 0.0, 10.75)),
        Vector((0.0, 0.0, 11.25)),
        Vector((0.0, 0.0, 11.62)),
        Vector((0.0, 0.0, 11.82)),
    ]
    body_parts.append(add_loft_tube("LH_TurquoiseCupola", turquoise, dome_pts, [1.74, 1.56, 1.32, 0.92, 0.42, 0.08], n_seg=24))
    body_parts.append(add_prim("torus", "LH_CupolaRim", brass, loc=(0.0, 0.0, 9.98), major_radius=1.74, minor_radius=0.07, major_segments=28, minor_segments=8))
    body_parts.append(add_prim("sphere", "LH_CupolaOrb", brass, loc=(0.0, 0.0, 11.96), radius=0.22, segments=14, ring_count=8))
    body_parts.append(add_prim("cone", "LH_CupolaSpire", brass, loc=(0.0, 0.0, 12.36), radius1=0.09, radius2=0.015, depth=0.62, vertices=10))

    body_obj = join_parts(body_parts, "HarborLighthouseBody", pivot=(0.0, 0.0, 0.0))

    # 7. Separate Cleanly Pivoted Glowing LighthouseLampBeam Subnode at Blender (0.0, 0.0, 9.05) -> Godot (0.0, 9.05, 0.0)!
    #    Spins cleanly around Godot Y-axis (rotate_y) inside the open lantern gallery!
    lamp_piv = (0.0, 0.0, 9.05)
    lx, ly, lz = lamp_piv
    lamp_parts = [
        # Faceted glowing cyan-gold Fresnel core crystal
        add_octa_crystal("LH_FresnelCore", cyan_prism, (lx, ly, lz), 0.48, 0.48, 0.68, sides=8),
        add_prim("torus", "LH_FresnelRingA", brass, loc=(lx, ly, lz), major_radius=0.58, minor_radius=0.048, major_segments=24, minor_segments=6),
        add_prim("torus", "LH_FresnelRingB", brass, loc=(lx, ly, lz + 0.34), major_radius=0.44, minor_radius=0.038, major_segments=20, minor_segments=6),
        add_prim("torus", "LH_FresnelRingC", brass, loc=(lx, ly, lz - 0.34), major_radius=0.44, minor_radius=0.038, major_segments=20, minor_segments=6),
    ]
    # Twin opposing sculpted Fresnel lens projector bells + sweeping golden light-beam cones along ±X!
    for sgn in (-1.0, 1.0):
        lamp_parts.append(add_prim("torus", f"LH_LensRim_{int(sgn)}", brass, loc=(lx + sgn * 0.60, ly, lz), rot_deg=(0, 90, 0), major_radius=0.38, minor_radius=0.052, major_segments=20, minor_segments=6))
        lamp_parts.append(add_prim("sphere", f"LH_LensBulb_{int(sgn)}", beam_glow, loc=(lx + sgn * 0.66, ly, lz), scale=(0.18, 0.34, 0.34), segments=14, ring_count=8))
        # Sweeping sculpted glowing sunlight Fresnel beacon beam flaring cleanly outward!
        lamp_parts.append(add_prim("cone", f"LH_BeamCone_{int(sgn)}", beam_glow, loc=(lx + sgn * 1.18, ly, lz), rot_deg=(0, -sgn * 90, 0), radius1=0.22, radius2=0.46, depth=0.92, vertices=14))
    lamp_obj = join_parts(lamp_parts, "LighthouseLampBeam", pivot=lamp_piv)

    openings = [
        ("FrontStoneArch_+Z_gd", -1.15, 1.15, -3.15, -2.48, 0.36, 3.14),
        ("InteriorChestCenter", -1.20, 1.20, -1.20, 1.20, 0.40, 3.00),
    ]
    _, bounds_gd, verify_info = export_r55_glb(
        [body_obj, lamp_obj],
        "ghibli_enterable_harbor_lighthouse.glb",
        "GhibliEnterableHarborLighthouse_AO",
        ao_size=1024,
        dist=0.72,
        openings=openings,
        expected_nodes=["HarborLighthouseBody", "LighthouseLampBeam"],
        preview_cfg={"cam_dist": 21.0, "cam_az_deg": -36.0, "cam_el_deg": 20.0, "target_z": 5.0},
    )
    if "--render-previews" in sys.argv:
        render_silent_preview([body_obj, lamp_obj], "ghibli_enterable_harbor_lighthouse_back", cam_dist=21.0, cam_az_deg=142.0, cam_el_deg=24.0, target_z=5.0)

    return {
        "file": "ghibli_enterable_harbor_lighthouse.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-3.32, 3.32, -3.32, 3.32, -0.90, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.15, 1.15, -3.05, -2.55, 0.35, 3.15),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-2.55, -1.15, -3.05, -2.55, 0.35, 3.70)},
            {"name": "front_right", **bl_box_to_gd(1.15, 2.55, -3.05, -2.55, 0.35, 3.70)},
            {"name": "left_neg_x", **bl_box_to_gd(-3.05, -2.55, -2.55, 2.55, 0.35, 3.70)},
            {"name": "right_pos_x", **bl_box_to_gd(2.55, 3.05, -2.55, 2.55, 0.35, 3.70)},
            {"name": "rear_neg_z", **bl_box_to_gd(-2.55, 2.55, 2.55, 3.05, 0.35, 3.70)},
            {"name": "upper_tower_shaft", **bl_box_to_gd(-2.32, 2.32, -2.32, 2.32, 3.70, 7.20)},
            {"name": "lantern_core_drum", **bl_box_to_gd(-1.46, 1.46, -1.46, 1.46, 7.40, 10.20)},
        ],
        "deck_y": 7.40,
        "deck_boxes": [
            {"name": "ground_ceiling", **bl_box_to_gd(-2.85, 2.85, -2.85, 2.85, 3.45, 3.72)},
            {"name": "stair_foot_pad", **bl_box_to_gd(3.05, 4.35, -3.40, -2.25, -0.90, 0.35)},
            {"name": "stair_landing_1_ne", **bl_box_to_gd(3.05, 4.35, 2.35, 3.70, 2.34, 2.70)},
            {"name": "stair_landing_2_nw", **bl_box_to_gd(-3.65, -2.35, 2.35, 3.70, 4.89, 5.25)},
            {"name": "stair_top_apron", **bl_box_to_gd(-3.68, -2.32, -2.30, -1.40, 7.04, 7.40)},
            {"name": "gallery_deck_main", **bl_box_to_gd(-3.55, 3.55, -3.55, 3.55, 7.04, 7.40)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.15, 0.0), "end": bl_pt_to_gd(0.0, -3.30, 0.35), "width": 2.30},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(3.70, -4.10, 0.0), "end": bl_pt_to_gd(3.70, -3.35, 0.35), "width": 1.30},
            {
                "name": "flight_1_east",
                "start": bl_pt_to_gd(3.70, -2.25, 0.35),
                "end": bl_pt_to_gd(3.70, 2.35, 2.70),
                "width": 1.30,
                "slope_deg": round(math.degrees(math.atan2(2.35, 4.60)), 1),
            },
            {
                "name": "flight_2_rear",
                "start": bl_pt_to_gd(3.05, 3.025, 2.70),
                "end": bl_pt_to_gd(-2.35, 3.025, 5.25),
                "width": 1.30,
                "slope_deg": round(math.degrees(math.atan2(2.55, 5.40)), 1),
            },
            {
                "name": "flight_3_west_to_gallery",
                "start": bl_pt_to_gd(-3.00, 2.35, 5.25),
                "end": bl_pt_to_gd(-3.00, -1.45, 7.40),
                "width": 1.30,
                "slope_deg": round(math.degrees(math.atan2(2.15, 3.80)), 1),
            },
        ],
        "lamp_subnode_name": "LighthouseLampBeam",
        "lamp_pivot_gd": bl_pt_to_gd(*lamp_piv),
        "lamp_spin_axis_gd": "Y",
        "chest_local_gd": bl_pt_to_gd(0.0, 0.35, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.65),
    }


# ===========================================================================
# 4. ghibli_enterable_spirit_greenhouse.glb
#    Enterable Botanical Glass Conservatory (Arrietty / Totoro Greenhouse)
#    ~8.2m W x 7.2m D, warm stone plinth -0.55..0.35, wide open arched Front +Z
#    & Rear -Z wrought-iron doors 2.60x2.85m (0 blocking polys!), pastel-teal
#    glasshouse arches & vaulted skylight roof, cozy interior flower beds &
#    hanging lanterns, exterior curved garden stairs to y=3.75m rooftop deck!
# ===========================================================================
def build_enterable_spirit_greenhouse():
    clear_scene()
    stone_warm = gmat("GH_WarmGardenStone", (0.68, 0.63, 0.54), roughness=0.80)
    stone_dk = gmat("GH_CobbleTrim", (0.48, 0.45, 0.40), roughness=0.84)
    tile_floor = gmat("GH_TerracottaTile", (0.76, 0.44, 0.28), roughness=0.66)
    iron_teal = gmat("GH_PastelTealIron", (0.30, 0.68, 0.64), roughness=0.38, metallic=0.36, coat=0.20)
    iron_dk = gmat("GH_WroughtIronDark", (0.20, 0.44, 0.44), roughness=0.42, metallic=0.46)
    glass_sky = gmat("GH_SunlitGlassTint", (0.72, 0.94, 0.94), roughness=0.14, metallic=0.06, coat=0.65)
    soil = gmat("GH_GardenLoam", (0.30, 0.20, 0.14), roughness=0.90)
    leaf_dk = gmat("GH_BotanicalLeaf", (0.22, 0.56, 0.26), roughness=0.66)
    leaf_lt = gmat("GH_SunlitFern", (0.40, 0.76, 0.32), roughness=0.64)
    blossom_pink = gmat("GH_RoseBlossom", (0.96, 0.46, 0.58), roughness=0.50)
    blossom_gold = gmat("GH_MarigoldGold", (0.99, 0.80, 0.20), roughness=0.50)
    blossom_lav = gmat("GH_LavenderBloom", (0.68, 0.52, 0.92), roughness=0.52)
    terracotta = gmat("GH_ClayPot", (0.80, 0.38, 0.22), roughness=0.72)
    brass = gmat("GH_ConservatoryBrass", (0.94, 0.76, 0.26), roughness=0.24, metallic=0.74)
    lantern_glow = gmat("GH_GardenLanternGlow", (1.0, 0.88, 0.48), roughness=0.12, emission_srgb=(1.0, 0.84, 0.38), emission_strength=2.8)

    parts = []

    # 1. Warm Stone Foundation Plinth (-0.55 .. 0.35m) + Warm Terracotta Interior Floor (top at z=0.35m)
    parts.append(add_box("GH_BasePlinth", stone_warm, -4.35, 4.35, -3.85, 3.85, -0.55, 0.31, bevel_w=0.03))
    parts.append(add_box("GH_TerracottaFloor", tile_floor, -4.08, 4.08, -3.58, 3.58, 0.30, 0.35, bevel_w=0.008))
    # Central stone garden stepping aisle running straight through Front +Z to Rear -Z!
    parts.append(add_box("GH_CenterAisleStone", stone_warm, -1.45, 1.45, -3.65, 3.65, 0.31, 0.355, bevel_w=0.006))
    # Entry stone steps at Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd)
    parts.append(add_box("GH_FrontStep", stone_warm, -1.65, 1.65, -4.55, -3.85, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("GH_RearStep", stone_warm, -1.65, 1.65, 3.85, 4.55, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Botanical Conservatory Walls (8.20m W x 7.20m D, X in [-4.10..+4.10], Y in [-3.60..+3.60], z=0.35..3.45m)
    #    Open Arched Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) Wrought-Iron Doors:
    #      X in [-1.30..+1.30] (2.60m W!), Z in [0.35..3.20] (2.85m H!) -> 0 blocking polys!
    for sname, y0, y1 in [("Front", -3.60, -3.24), ("Rear", 3.24, 3.60)]:
        ym = (y0 + y1) * 0.5
        # Low warm stone dwarf-walls flanking the wide open archway (z = 0.35..1.18m)
        parts.append(add_box(f"GH_{sname}DwarfL", stone_warm, -4.10, -1.30, y0, y1, 0.35, 1.18, bevel_w=0.02))
        parts.append(add_box(f"GH_{sname}DwarfR", stone_warm, 1.30, 4.10, y0, y1, 0.35, 1.18, bevel_w=0.02))
        parts.append(add_box(f"GH_{sname}SillL", stone_dk, -4.16, -1.26, y0 - 0.04, y1 + 0.04, 1.15, 1.24, bevel_w=0.012))
        parts.append(add_box(f"GH_{sname}SillR", stone_dk, 1.26, 4.16, y0 - 0.04, y1 + 0.04, 1.15, 1.24, bevel_w=0.012))
        # Pastel-teal glasshouse bays above dwarf walls (recessed glazed upper panes + slender iron frames!)
        for bx0, bx1, tag in [(-4.02, -1.34, "L"), (1.34, 4.02, "R")]:
            bxm = (bx0 + bx1) * 0.5
            parts.append(add_box(f"GH_{sname}Glass_{tag}", glass_sky, bx0 + 0.08, bx1 - 0.08, ym - 0.05, ym + 0.05, 1.24, 3.36, bevel_w=0.0))
            parts.append(add_box(f"GH_{sname}IronMidV_{tag}", iron_teal, bxm - 0.06, bxm + 0.06, ym - 0.12, ym + 0.12, 1.22, 3.44, bevel_w=0.01))
            parts.append(add_box(f"GH_{sname}IronTransom_{tag}", iron_teal, bx0, bx1, ym - 0.11, ym + 0.11, 2.38, 2.50, bevel_w=0.01))
            parts.append(add_box(f"GH_{sname}IronTop_{tag}", iron_teal, bx0 - 0.06, bx1 + 0.06, y0 - 0.04, y1 + 0.04, 3.32, 3.48, bevel_w=0.012))
        # Wide open arched wrought-iron doorway jambs + overhead lintel (strictly z >= 3.20m!)
        parts.append(add_box(f"GH_{sname}DoorJambL", iron_teal, -1.46, -1.30, y0 - 0.06, y1 + 0.06, 0.35, 3.46, bevel_w=0.015))
        parts.append(add_box(f"GH_{sname}DoorJambR", iron_teal, 1.30, 1.46, y0 - 0.06, y1 + 0.06, 0.35, 3.46, bevel_w=0.015))
        parts.append(add_box(f"GH_{sname}DoorLintel", iron_teal, -1.48, 1.48, y0 - 0.06, y1 + 0.06, 3.20, 3.48, bevel_w=0.015))
        # Graceful wrought-iron arch scroll strictly ABOVE z = 3.22m!
        parts.extend(add_arch_stone_ring(f"GH_{sname}ArchMold", iron_teal, 0.0, ym, 3.22, 1.32, 0.24, arch_h=0.38, axis="Y", n_seg=8))
        parts.append(add_prim("sphere", f"GH_{sname}DoorLamp", lantern_glow, loc=(0.0, ym + (-0.28 if y0 < 0 else 0.28), 3.34), radius=0.14, segments=10, ring_count=6))

    # Left (-X) & Right (+X) Glasshouse Botanical Arch Walls (X in [-4.10..-3.74] and [+3.74..+4.10])
    for sname, x0, x1 in [("Left", -4.10, -3.74), ("Right", 3.74, 4.10)]:
        xm = (x0 + x1) * 0.5
        parts.append(add_box(f"GH_{sname}Dwarf", stone_warm, x0, x1, -3.60, 3.60, 0.35, 1.18, bevel_w=0.02))
        parts.append(add_box(f"GH_{sname}Sill", stone_dk, x0 - 0.04, x1 + 0.04, -3.64, 3.64, 1.15, 1.24, bevel_w=0.012))
        parts.append(add_box(f"GH_{sname}GlassWall", glass_sky, xm - 0.05, xm + 0.05, -3.48, 3.48, 1.24, 3.36, bevel_w=0.0))
        parts.append(add_box(f"GH_{sname}TopBeam", iron_teal, x0 - 0.04, x1 + 0.04, -3.64, 3.64, 3.32, 3.48, bevel_w=0.014))
        parts.append(add_box(f"GH_{sname}MidTransom", iron_teal, xm - 0.10, xm + 0.10, -3.54, 3.54, 2.38, 2.50, bevel_w=0.01))
        for py in (-3.52, -1.76, 0.0, 1.76, 3.52):
            parts.append(add_box(f"GH_{sname}Pilaster_{py:.1f}", iron_teal, x0 - 0.05, x1 + 0.05, py - 0.09, py + 0.09, 0.35, 3.50, bevel_w=0.012))

    # 3. Cozy Interior Botanical Flower Beds, Potted Ferns & Warm Hanging Conservatory Lanterns!
    #    Raised stone planter beds tucked strictly along Left (-X: -3.72..-2.58) & Right (+X: +2.58..+3.72),
    #    leaving a super spacious 5.16m wide central hall for movement & Gold Chest!
    blossom_mats = [blossom_pink, blossom_gold, blossom_lav]
    for sgn, sname in [(-1.0, "L"), (1.0, "R")]:
        bx0 = -3.70 if sgn < 0 else 2.62
        bx1 = -2.62 if sgn < 0 else 3.70
        bxm = (bx0 + bx1) * 0.5
        parts.append(add_box(f"GH_IntBedWall_{sname}", stone_warm, bx0, bx1, -2.75, 2.75, 0.35, 0.88, bevel_w=0.02))
        parts.append(add_box(f"GH_IntBedSoil_{sname}", soil, bx0 + 0.08, bx1 - 0.08, -2.65, 2.65, 0.86, 0.92, bevel_w=0.008))
        for fi, fy in enumerate([-2.20, -1.32, -0.44, 0.44, 1.32, 2.20]):
            parts.append(add_soft_puff(f"GH_IntLeaf_{sname}_{fi}", leaf_dk if fi % 2 == 0 else leaf_lt, (bxm, fy, 1.12), scale=(0.42, 0.44, 0.28), seed=5540 + fi + (10 if sgn > 0 else 0), wob=0.14))
            parts.append(add_prim("sphere", f"GH_IntBloomA_{sname}_{fi}", blossom_mats[fi % 3], loc=(bxm - sgn * 0.12, fy + 0.12, 1.34), radius=0.12, segments=10, ring_count=6))
            parts.append(add_prim("sphere", f"GH_IntBloomB_{sname}_{fi}", blossom_mats[(fi + 1) % 3], loc=(bxm + sgn * 0.08, fy - 0.14, 1.30), radius=0.10, segments=10, ring_count=6))
        # Cute terracotta pots along the inner flowerbed curb
        for pi, py in enumerate([-1.75, 0.0, 1.75]):
            parts.append(add_prim("cone", f"GH_Pot_{sname}_{pi}", terracotta, loc=(sgn * 2.38, py, 0.56), radius1=0.14, radius2=0.20, depth=0.42, vertices=12))
            parts.append(add_soft_puff(f"GH_PotFern_{sname}_{pi}", leaf_lt, (sgn * 2.38, py, 0.84), scale=(0.24, 0.24, 0.18), seed=5560 + pi, wob=0.15))

    # 3 Warm Glowing Hanging Brass Conservatory Lanterns suspended along the open hall ceiling (z = 2.90..3.45m!)
    for ly in (-1.65, 0.0, 1.65):
        parts.extend(add_hanging_lantern(f"GH_HangLantern_{ly:.1f}", brass, lantern_glow, 0.0, ly, 3.45, chain_len=0.22, radius=0.18, accent_mat=iron_teal))

    # 4. Rooftop Floor Slab (top strictly at z = 3.75m!) + Vaulted Glass Skylight Conservatory Roof (rear half)
    #    + Lush Open-Air Rooftop Planter Lookout Deck (front half, Y_bl in [-4.50..-0.65], z = 3.75m)!
    parts.append(add_box("GH_UpperDeckMain", stone_warm, -4.32, 4.32, -4.50, 3.75, 3.45, 3.75, bevel_w=0.025))
    parts.append(add_box("GH_RoofTerraceTile", tile_floor, -4.16, 4.16, -4.35, -0.65, 3.71, 3.755, bevel_w=0.008))
    # Front cantilevered iron scroll brackets supporting the overhanging terrace
    for sx in (-3.60, -1.85, 1.85, 3.60):
        parts.append(add_strut(f"GH_TerraceCorbel_{sx}", iron_teal, (sx, -3.60, 2.75), (sx, -4.35, 3.48), radius=0.075, vertices=8))

    # Vaulted Botanical Glass Skylight Pavilion over the rear half (X in [-3.85..+3.85], Y in [-0.65..+3.60], z = 3.75..6.35m)
    def vault_fn(u, v):
        # u in [0..1] -> Y in [-0.65..+3.60], v in [0..1] -> arch angle 0..pi across X
        y = -0.65 + u * 4.25
        ang = v * math.pi
        x = -math.cos(ang) * 3.85
        z = 3.75 + math.sin(ang) * 2.48
        return (x, y, z)

    parts.append(add_grid("GH_VaultedSkylightGlass", glass_sky, 10, 16, vault_fn, thickness=0.09))
    # 5 Prominent Pastel-Teal Wrought-Iron Barrel-Vault Ribs + Golden Brass Cresting Ridge!
    for ri, ry in enumerate([-0.65, 0.41, 1.47, 2.53, 3.60]):
        rib_pts = []
        for k in range(13):
            a = math.pi * k / 12.0
            rib_pts.append(Vector((-math.cos(a) * 3.92, ry, 3.75 + math.sin(a) * 2.54)))
        parts.append(add_loft_tube(f"GH_VaultRib_{ri}", iron_teal, rib_pts, [0.10] * len(rib_pts), n_seg=8))
    # Horizontal purlins & decorative Victorian wrought-iron crest ridge crowning the skylight at z = 6.38m!
    for a_deg in (30.0, 60.0, 90.0, 120.0, 150.0):
        a = math.radians(a_deg)
        px = -math.cos(a) * 3.92
        pz = 3.75 + math.sin(a) * 2.54
        parts.append(add_strut(f"GH_VaultPurlin_{int(a_deg)}", iron_teal, (px, -0.72, pz), (px, 3.68, pz), radius=0.065, vertices=8))
    # Ornate cresting finials along the vault apex ridge
    for ci in range(7):
        cy_f = -0.50 + ci * 0.66
        parts.append(add_prim("cyl", f"GH_RidgeCrest_{ci}", brass, loc=(0.0, cy_f, 6.45), radius=0.045, depth=0.32, vertices=8))
        parts.append(add_prim("sphere", f"GH_RidgeFinial_{ci}", brass, loc=(0.0, cy_f, 6.64), radius=0.085, segments=10, ring_count=6))
    # Closed arched glass & iron gable ends on the skylight vault at Y = -0.65 and Y = +3.60
    for ename, ey in [("FrontVaultEnd", -0.65), ("RearVaultEnd", 3.60)]:
        m_e = bpy.data.meshes.new(f"GH_{ename}_Mesh")
        o_e = bpy.data.objects.new(f"GH_{ename}", m_e)
        link_obj(o_e)
        bm_e = bmesh.new()
        v_ctr = bm_e.verts.new((0.0, ey, 3.75))
        arc_v = []
        for k in range(13):
            a = math.pi * k / 12.0
            arc_v.append(bm_e.verts.new((-math.cos(a) * 3.84, ey, 3.75 + math.sin(a) * 2.46)))
        for k in range(12):
            bm_e.faces.new((v_ctr, arc_v[k], arc_v[k + 1]) if ey < 0 else (v_ctr, arc_v[k + 1], arc_v[k]))
        bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces)
        bm_e.to_mesh(m_e)
        bm_e.free()
        o_e.data.materials.append(glass_sky)
        sol_e = o_e.modifiers.new("Solidify", "SOLIDIFY")
        sol_e.thickness = 0.08
        apply_modifiers(o_e)
        set_smooth(o_e, True)
        parts.append(o_e)
        # Radial wrought-iron sunburst mullions on the front/rear vault lunette
        for a_deg in (30.0, 60.0, 90.0, 120.0, 150.0):
            a = math.radians(a_deg)
            parts.append(add_strut(f"GH_{ename}_Ray_{int(a_deg)}", iron_teal, (0.0, ey, 3.75), (-math.cos(a) * 3.84, ey, 3.75 + math.sin(a) * 2.46), radius=0.055, vertices=8))

    # Rooftop Planter Lookout Deck Railings & Lush Corner Flower Boxes at z = 3.75m!
    #   Leave wide 1.32m East arrival entrance (x = +4.24, y in [-4.42..-3.10]) OPEN for the garden staircase!
    parts.extend(add_railing_span("GH_DeckRailFront", iron_teal, (-4.24, -4.42), (4.24, -4.42), 3.75, height=0.92, post_step=1.20, finial_mat=brass))
    parts.extend(add_railing_span("GH_DeckRailWest", iron_teal, (-4.24, -4.42), (-4.24, -0.68), 3.75, height=0.92, post_step=1.20, finial_mat=brass))
    parts.extend(add_railing_span("GH_DeckRailEastShort", iron_teal, (4.24, -3.10), (4.24, -0.68), 3.75, height=0.92, post_step=1.10, finial_mat=brass))
    # Rooftop flower planter boxes along front corners (generous walkway clear of stair entrance!)
    parts.append(add_box("GH_RoofPlanterW", stone_warm, -4.05, -2.55, -4.22, -3.45, 3.75, 4.30, bevel_w=0.02))
    parts.append(add_box("GH_RoofPlanterE", stone_warm, 1.55, 3.05, -4.22, -3.45, 3.75, 4.30, bevel_w=0.02))
    for ptag, px_list in [("W", [-3.75, -3.30, -2.85]), ("E", [1.85, 2.30, 2.75])]:
        for idx, px in enumerate(px_list):
            parts.append(add_soft_puff(f"GH_RoofLeaf_{ptag}_{idx}", leaf_lt if idx % 2 == 0 else leaf_dk, (px, -3.84, 4.50), scale=(0.36, 0.34, 0.24), seed=5580 + idx, wob=0.14))
            parts.append(add_prim("sphere", f"GH_RoofFlower_{ptag}_{idx}", blossom_mats[idx % 3], loc=(px, -3.84, 4.72), radius=0.13, segments=10, ring_count=6))
    # Warm glowing brass terrace lantern posts flanking the rooftop deck!
    for lx in (-4.24, 4.24):
        parts.append(add_prim("cyl", f"GH_DeckLampPost_{lx}", iron_dk, loc=(lx, -4.42, 5.05), radius=0.05, depth=0.72, vertices=8))
        parts.append(add_prim("sphere", f"GH_DeckLampOrb_{lx}", lantern_glow, loc=(lx, -4.42, 5.52), radius=0.18, segments=12, ring_count=8))
        parts.append(add_prim("cone", f"GH_DeckLampCap_{lx}", brass, loc=(lx, -4.42, 5.72), radius1=0.24, radius2=0.04, depth=0.14, vertices=10))

    # 5. Exterior Bowed/Curved Garden Staircase along East (+X) Flank climbing smoothly to z = 3.75m!
    #    Foot pad: x in [4.10..5.50], y in [3.20..4.15], top z = 0.35 (ground step on +Y_bl from y=4.85)
    parts.append(add_box("GH_StairFootPad", stone_warm, 4.10, 5.50, 3.20, 4.15, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("GH_StairFootStep", stone_warm, 4.10, 5.50, 4.15, 4.80, -0.55, 0.18, bevel_w=0.02))
    #    Flight 1 (bowing gently outward): (4.80, +3.20, 0.35) -> (5.10, +0.40, 2.05), width=1.40, slope=31.1 deg!
    parts.extend(add_stair_flight_3d("GH_GardenStair1", stone_warm, iron_teal, (4.80, 3.20, 0.35), (5.10, 0.40, 2.05), 1.40, 9, rail_side=-1.0, slab_thick=0.34, finial_mat=brass))
    #    Curved Garden Mid-Landing with stone bullnose & matching curved wrought-iron garden balustrade!
    parts.append(add_box("GH_GardenMidLand", stone_warm, 4.40, 5.80, -0.70, 0.40, 1.72, 2.05, bevel_w=0.03))
    parts.append(add_prim("cyl", "GH_GardenMidCurveNose", stone_warm, loc=(5.68, -0.15, 1.885), radius=0.55, depth=0.33, vertices=16, bevel_w=0.02))
    parts.append(add_box("GH_GardenMidPier", stone_dk, 4.65, 5.55, -0.45, 0.15, -0.55, 1.74, bevel_w=0.03))
    parts.append(add_soft_puff("GH_MidLandIvy", leaf_dk, (5.88, -0.15, 1.55), scale=(0.40, 0.54, 0.36), seed=5592, wob=0.16))
    #    3-segment graceful curved outer balustrade hugging the semicircular stone balcony!
    arc_pts = [
        (5.74, 0.36),
        (6.14, 0.12),
        (6.14, -0.42),
        (5.74, -0.66),
    ]
    for ai in range(3):
        parts.extend(add_railing_span(f"GH_MidLandArcRail_{ai}", iron_teal, arc_pts[ai], arc_pts[ai + 1], 2.05, height=0.90, post_step=0.60, finial_mat=brass if ai in (0, 2) else None))
    #    Flight 2 (curving gently inward to rooftop deck): (5.10, -0.70, 2.05) -> (4.80, -3.50, 3.75), width=1.40, slope=31.1 deg!
    parts.extend(add_stair_flight_3d("GH_GardenStair2", stone_warm, iron_teal, (5.10, -0.70, 2.05), (4.80, -3.50, 3.75), 1.40, 9, rail_side=-1.0, slab_thick=0.34, finial_mat=brass))
    #    Top Rooftop Arrival Landing seamlessly flush with Rooftop Planter Lookout Deck at z = 3.75m!
    parts.append(add_box("GH_StairTopLand", stone_warm, 4.10, 5.50, -4.50, -3.50, 3.45, 3.75, bevel_w=0.02))
    parts.append(add_box("GH_StairTopPier", stone_dk, 4.45, 5.25, -4.30, -3.65, -0.55, 3.47, bevel_w=0.03))
    parts.extend(add_railing_span("GH_TopLandRailE", iron_teal, (5.43, -3.52), (5.43, -4.43), 3.75, height=0.92, post_step=0.60, finial_mat=brass))
    parts.extend(add_railing_span("GH_TopLandRailF", iron_teal, (5.43, -4.43), (4.24, -4.43), 3.75, height=0.92, post_step=0.65))

    joined = join_parts(parts, "SpiritGreenhouseBody", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("FrontIronArch_+Z_gd", -1.30, 1.30, -3.70, -3.15, 0.36, 3.18),
        ("RearIronArch_-Z_gd", -1.30, 1.30, 3.15, 3.70, 0.36, 3.18),
        ("InteriorCenterAisle", -1.60, 1.60, -2.50, 2.50, 0.40, 2.80),
    ]
    _, bounds_gd, verify_info = export_r55_glb(
        [joined],
        "ghibli_enterable_spirit_greenhouse.glb",
        "GhibliEnterableSpiritGreenhouse_AO",
        ao_size=1024,
        dist=0.68,
        openings=openings,
        expected_nodes=["SpiritGreenhouseBody"],
        preview_cfg={"cam_dist": 16.5, "cam_az_deg": -34.0, "cam_el_deg": 22.0, "target_z": 2.6},
    )
    if "--render-previews" in sys.argv:
        render_silent_preview([joined], "ghibli_enterable_spirit_greenhouse_stairs", cam_dist=16.5, cam_az_deg=56.0, cam_el_deg=22.0, target_z=2.4)

    return {
        "file": "ghibli_enterable_spirit_greenhouse.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.35, 4.35, -3.85, 3.85, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.30, 1.30, -3.60, -3.24, 0.35, 3.20),
            "rear_neg_z": bl_box_to_gd(-1.30, 1.30, 3.24, 3.60, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-4.10, -1.30, -3.60, -3.24, 0.35, 3.45)},
            {"name": "front_right", **bl_box_to_gd(1.30, 4.10, -3.60, -3.24, 0.35, 3.45)},
            {"name": "rear_left", **bl_box_to_gd(-4.10, -1.30, 3.24, 3.60, 0.35, 3.45)},
            {"name": "rear_right", **bl_box_to_gd(1.30, 4.10, 3.24, 3.60, 0.35, 3.45)},
            {"name": "left_neg_x", **bl_box_to_gd(-4.10, -3.74, -3.60, 3.60, 0.35, 3.45)},
            {"name": "right_pos_x", **bl_box_to_gd(3.74, 4.10, -3.60, 3.60, 0.35, 3.45)},
            {"name": "upper_skylight_vault", **bl_box_to_gd(-3.88, 3.88, -0.65, 3.62, 3.75, 6.25)},
        ],
        "deck_y": 3.75,
        "deck_boxes": [
            {"name": "rooftop_lookout_deck", **bl_box_to_gd(-4.32, 4.32, -4.50, -0.65, 3.45, 3.75)},
            {"name": "interior_ceiling", **bl_box_to_gd(-4.32, 4.32, -0.65, 3.75, 3.45, 3.75)},
            {"name": "stair_foot_pad", **bl_box_to_gd(4.10, 5.50, 3.20, 4.15, -0.55, 0.35)},
            {"name": "stair_mid_landing", **bl_box_to_gd(4.40, 5.80, -0.70, 0.40, 1.72, 2.05)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.10, 5.50, -4.50, -3.50, 3.45, 3.75)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.60, 0.0), "end": bl_pt_to_gd(0.0, -3.80, 0.35), "width": 2.55},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 4.60, 0.0), "end": bl_pt_to_gd(0.0, 3.80, 0.35), "width": 2.55},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(4.80, 4.85, 0.0), "end": bl_pt_to_gd(4.80, 4.10, 0.35), "width": 1.40},
            {
                "name": "garden_stair_flight_1",
                "start": bl_pt_to_gd(4.80, 3.20, 0.35),
                "end": bl_pt_to_gd(5.10, 0.40, 2.05),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(1.70, math.hypot(0.30, 2.80))), 1),
            },
            {
                "name": "garden_stair_flight_2",
                "start": bl_pt_to_gd(5.10, -0.70, 2.05),
                "end": bl_pt_to_gd(4.80, -3.50, 3.75),
                "width": 1.40,
                "slope_deg": round(math.degrees(math.atan2(1.70, math.hypot(0.30, 2.80))), 1),
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.55, 0.0, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.60),
    }


# ===========================================================================
# 5. ghibli_bounty_notice_board.glb
#    Interactive Ghibli Wanted / Bounty Quest Board (~2.4m tall, rooted -0.25m,
#    carved cedar & brass posts, terracotta shingle mini-roof, glowing golden
#    parchment bounty scrolls, hanging brass guild lantern!)
# ===========================================================================
def build_bounty_notice_board():
    clear_scene()
    stone = gmat("BountyBoard_MossStoneShoe", (0.54, 0.54, 0.49), roughness=0.84)
    moss = gmat("BountyBoard_BaseMoss", (0.30, 0.62, 0.28), roughness=0.78)
    cedar = gmat("BountyBoard_CarvedCedar", (0.48, 0.28, 0.14), roughness=0.66)
    oak_panel = gmat("BountyBoard_NoticeCorkOak", (0.64, 0.44, 0.25), roughness=0.72)
    terracotta = gmat("BountyBoard_TerracottaShingle", (0.82, 0.30, 0.18), roughness=0.54)
    brass = gmat("BountyBoard_GuildBrass", (0.95, 0.76, 0.24), roughness=0.24, metallic=0.74)
    wax_red = gmat("BountyBoard_CrimsonSeal", (0.86, 0.16, 0.18), roughness=0.44)
    parchment_glow = gmat("BountyBoard_GoldenScrollGlow", (1.0, 0.91, 0.62), roughness=0.46, emission_srgb=(1.0, 0.84, 0.36), emission_strength=1.15)
    lantern_glow = gmat("BountyBoard_GuildLanternGlow", (1.0, 0.86, 0.40), roughness=0.10, emission_srgb=(1.0, 0.80, 0.28), emission_strength=3.4)

    parts = []

    # 1. Grounded Mossy Carved Stone Post Shoes (rooted strictly z = -0.25 .. 0.30m!)
    for sgn in (-1.0, 1.0):
        px = sgn * 0.88
        parts.append(add_box(f"BB_StoneShoe_{int(sgn)}", stone, px - 0.19, px + 0.19, -0.20, 0.20, -0.25, 0.28, bevel_w=0.025))
        parts.append(add_prim("torus", f"BB_BrassCollar_{int(sgn)}", brass, loc=(px, 0.0, 0.30), major_radius=0.14, minor_radius=0.028, major_segments=16, minor_segments=6))
        parts.append(add_soft_puff(f"BB_BaseMoss_{int(sgn)}", moss, (px + sgn * 0.14, -0.14, 0.06), scale=(0.14, 0.12, 0.07), seed=5550 + int(sgn), wob=0.15))
        # Carved vertical cedar guild posts (z = 0.26 .. 2.06m)
        parts.append(add_box(f"BB_CedarPost_{int(sgn)}", cedar, px - 0.10, px + 0.10, -0.10, 0.10, 0.26, 2.08, bevel_w=0.016))
        # Diagonal timber knee braces framing the notice board
        parts.append(add_strut(f"BB_KneeBrace_{int(sgn)}", cedar, (px, 0.0, 0.72), (px - sgn * 0.30, 0.0, 1.00), radius=0.045, vertices=8))

    # 2. Wide Carved Cedar & Brass Guild Notice Board Frame (z = 0.92 .. 1.98m, X in [-0.84..+0.84])
    parts.append(add_box("BB_NoticeBacking", oak_panel, -0.82, 0.82, -0.065, 0.065, 0.96, 1.92, bevel_w=0.012))
    parts.append(add_box("BB_FrameTop", cedar, -0.94, 0.94, -0.11, 0.11, 1.90, 2.02, bevel_w=0.016))
    parts.append(add_box("BB_FrameBot", cedar, -0.94, 0.94, -0.12, 0.12, 0.88, 1.00, bevel_w=0.016))
    # Decorative brass corner plates & guild crest header plaque!
    for sx in (-0.84, 0.84):
        for sz in (0.94, 1.96):
            parts.append(add_box(f"BB_CornerBrass_{sx}_{sz}", brass, sx - 0.09, sx + 0.09, -0.125, 0.125, sz - 0.07, sz + 0.07, bevel_w=0.01))
    # Prominent Guild Bounty Crest Shield centered above frame
    parts.append(add_prim("cyl", "BB_GuildShield", brass, loc=(0.0, -0.12, 1.96), rot_deg=(90, 0, 0), radius=0.19, depth=0.06, vertices=8))
    parts.append(add_prim("cyl", "BB_GuildEmblem", wax_red, loc=(0.0, -0.15, 1.96), rot_deg=(90, 0, 0), radius=0.13, depth=0.04, vertices=12))

    # 3. Glowing Golden Parchment Bounty Scrolls pinned on Front (-Y_bl -> +Z_gd) & Back (+Y_bl) so it reads great from 360 deg!
    scroll_specs = [
        ("HeroCenter", 0.0, -0.088, 1.44, 0.44, 0.56, 2.0),
        ("LeftWanted", -0.50, -0.085, 1.48, 0.36, 0.48, -6.5),
        ("RightWanted", 0.50, -0.085, 1.42, 0.36, 0.46, 5.5),
        ("SmallNote", -0.26, -0.094, 1.15, 0.26, 0.24, 8.0),
        ("BackScroll", 0.0, +0.085, 1.45, 0.48, 0.54, -2.5),
    ]
    for sname, sx, sy, sz, sw, sh, roll_d in scroll_specs:
        sgn_y = -1.0 if sy < 0 else 1.0
        parts.append(add_prim(
            "cube", f"BB_Scroll_{sname}", parchment_glow,
            loc=(sx, sy, sz), rot_deg=(0, roll_d, 0),
            scale=(sw, 0.025, sh), bevel_w=0.004,
        ))
        # Rolled wooden/parchment top & bottom scroll dowels + crimson wax seal pin!
        parts.append(add_prim("cyl", f"BB_ScrollTop_{sname}", brass, loc=(sx, sy + sgn_y * 0.014, sz + sh * 0.48), rot_deg=(0, 90 + roll_d, 0), radius=0.022, depth=sw + 0.04, vertices=8))
        parts.append(add_prim("cyl", f"BB_WaxSeal_{sname}", wax_red, loc=(sx + 0.06, sy + sgn_y * 0.018, sz - sh * 0.24), rot_deg=(90, 0, 0), radius=0.048, depth=0.022, vertices=10))
        parts.append(add_prim("sphere", f"BB_TackPin_{sname}", brass, loc=(sx, sy + sgn_y * 0.018, sz + sh * 0.38), radius=0.028, segments=8, ring_count=6))

    # 4. Overhanging Flared Terracotta Shingle Mini-Roof (z = 1.98 .. 2.44m, width 2.38m, depth 1.04m)
    def mini_roof_fn(u, v):
        x = -1.18 + u * 2.36
        s = (v - 0.5) * 2.0  # -1..+1 along Y
        y = s * 0.54
        t = abs(s)
        z = 2.00 + 0.36 * ((1.0 - t) ** 1.25) + 0.06 * (t ** 3.0)
        return (x, y, z)

    parts.append(add_grid("BB_TerracottaMiniRoof", terracotta, 8, 10, mini_roof_fn, thickness=0.085))
    parts.append(add_prim("cyl", "BB_RoofRidgeBar", brass, loc=(0.0, 0.0, 2.41), rot_deg=(0, 90, 0), radius=0.052, depth=2.44, vertices=12))
    for sx in (-1.22, 1.22):
        parts.append(add_prim("sphere", f"BB_RidgeEnd_{sx}", brass, loc=(sx, 0.0, 2.41), radius=0.078, segments=10, ring_count=6))
    # Decorative timber gable fascia triangles under roof eaves
    for sx in (-0.90, 0.90):
        parts.append(add_prim("cone", f"BB_GableEnd_{sx}", cedar, loc=(sx, 0.0, 2.16), rot_deg=(0, 0, 0), scale=(0.14, 0.88, 0.34), radius1=0.50, radius2=0.02, depth=1.0, vertices=4))

    # 5. Hanging Brass Guild Lantern suspended from curved iron scroll bracket on Right (+X) post!
    parts.append(add_strut("BB_LanternArm", brass, (0.94, 0.0, 1.88), (1.30, 0.0, 1.96), radius=0.032, vertices=8))
    parts.append(add_strut("BB_LanternArmBrace", brass, (0.94, 0.0, 1.62), (1.18, 0.0, 1.92), radius=0.022, vertices=8))
    parts.extend(add_hanging_lantern("BB_GuildLantern", brass, lantern_glow, 1.28, 0.0, 1.94, chain_len=0.14, radius=0.14, accent_mat=terracotta))

    joined = join_parts(parts, "GhibliBountyNoticeBoard", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info = export_r55_glb(
        [joined],
        "ghibli_bounty_notice_board.glb",
        "GhibliBountyNoticeBoard_AO",
        ao_size=512,
        dist=0.40,
        expected_nodes=["GhibliBountyNoticeBoard"],
        preview_cfg={"cam_dist": 4.8, "cam_az_deg": -28.0, "cam_el_deg": 14.0, "target_z": 1.2},
    )

    return {
        "file": "ghibli_bounty_notice_board.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "recommended_collision_box": bl_box_to_gd(-1.05, 1.05, -0.35, 0.35, -0.25, 2.40),
    }


# ===========================================================================
# 6. ghibli_heal_totem_lantern.glb
#    Ghibli Kodama Spirit Lantern Totem (~1.65m tall, feet strictly at y=0.0,
#    mossy carved stone shrine pedestal w/ cute sitting Kodama, glowing
#    emerald-cyan paper spirit lantern & hanging wooden chime tags!)
# ===========================================================================
def build_heal_totem_lantern():
    clear_scene()
    stone = gmat("HealTotem_ShrineStone", (0.58, 0.59, 0.54), roughness=0.84)
    stone_dk = gmat("HealTotem_CarvedBasalt", (0.42, 0.44, 0.42), roughness=0.86)
    moss = gmat("HealTotem_ForestMoss", (0.28, 0.64, 0.30), roughness=0.76)
    cedar = gmat("HealTotem_ShrineCedar", (0.46, 0.27, 0.15), roughness=0.66)
    slate_cap = gmat("HealTotem_ShrineTealSlate", (0.20, 0.50, 0.48), roughness=0.50, coat=0.16)
    brass = gmat("HealTotem_BellBrass", (0.94, 0.76, 0.25), roughness=0.24, metallic=0.74)
    kodama_ivory = gmat("HealTotem_KodamaIvory", (0.96, 0.97, 0.92), roughness=0.46, emission_srgb=(0.82, 0.98, 0.90), emission_strength=0.45)
    kodama_ink = gmat("HealTotem_KodamaEyeInk", (0.08, 0.10, 0.10), roughness=0.32)
    chime_wood = gmat("HealTotem_ChimeTagWood", (0.86, 0.68, 0.40), roughness=0.64)
    spirit_glow = gmat("HealTotem_EmeraldSpiritGlow", (0.22, 0.96, 0.72), roughness=0.10, emission_srgb=(0.18, 0.96, 0.70), emission_strength=3.6)

    parts = []

    # 1. Stepped Mossy Carved Stone Shrine Pedestal (strictly seated at z = 0.00 .. 0.74m!)
    parts.append(add_prim("cyl", "HT_BaseLo", stone_dk, loc=(0.0, 0.0, 0.07), radius=0.44, depth=0.14, vertices=8, bevel_w=0.02))
    parts.append(add_prim("cyl", "HT_BaseMid", stone, loc=(0.0, 0.0, 0.20), radius=0.35, depth=0.14, vertices=8, bevel_w=0.02))
    # Fluted carved stone shrine column (z = 0.26 .. 0.68m)
    col_pts = [Vector((0, 0, 0.25)), Vector((0, 0, 0.46)), Vector((0, 0, 0.68))]
    parts.append(add_loft_tube("HT_StoneColumn", stone, col_pts, [0.24, 0.19, 0.26], n_seg=12, flute_amp=0.06, flute_freq=6))
    parts.append(add_prim("cyl", "HT_LanternTray", stone_dk, loc=(0.0, 0.0, 0.72), radius=0.36, depth=0.09, vertices=8, bevel_w=0.015))
    # Lush forest moss cushions hugging the carved stone pedestal
    for mi, (mx, my, mz, msc) in enumerate([
        (-0.26, -0.18, 0.16, (0.15, 0.13, 0.08)),
        (0.28, 0.16, 0.15, (0.16, 0.14, 0.08)),
        (-0.18, 0.24, 0.73, (0.14, 0.12, 0.06)),
        (0.22, -0.20, 0.72, (0.12, 0.11, 0.05)),
    ]):
        parts.append(add_soft_puff(f"HT_Moss_{mi}", moss, (mx, my, mz), scale=msc, seed=5560 + mi, wob=0.15))

    # Adorable Miniature Sitting Kodama Forest Spirit perched on the front-left base step (facing +Z_gd / -Y_bl!)
    kx, ky, kz = -0.22, -0.24, 0.14
    parts.append(add_prim("sphere", "HT_KodamaBody", kodama_ivory, loc=(kx, ky, kz + 0.09), scale=(0.072, 0.068, 0.095), segments=12, ring_count=8))
    # Tilted curious Kodama head with 3 iconic cute dark dots!
    parts.append(add_prim("sphere", "HT_KodamaHead", kodama_ivory, loc=(kx + 0.01, ky, kz + 0.23), rot_deg=(0, 14, -15), scale=(0.095, 0.082, 0.088), segments=14, ring_count=10))
    parts.append(add_prim("sphere", "HT_KodamaEyeL", kodama_ink, loc=(kx - 0.025, ky - 0.078, kz + 0.25), radius=0.017, segments=8, ring_count=6))
    parts.append(add_prim("sphere", "HT_KodamaEyeR", kodama_ink, loc=(kx + 0.042, ky - 0.075, kz + 0.235), radius=0.014, segments=8, ring_count=6))
    parts.append(add_prim("sphere", "HT_KodamaMouth", kodama_ink, loc=(kx + 0.008, ky - 0.078, kz + 0.195), radius=0.015, segments=8, ring_count=6))

    # 2. Glowing Emerald-Cyan Paper Spirit Lantern & Cedar-Brass Cage (z = 0.76 .. 1.38m)
    parts.append(add_prim("sphere", "HT_SpiritLanternOrb", spirit_glow, loc=(0.0, 0.0, 1.07), scale=(0.245, 0.245, 0.285), segments=20, ring_count=12))
    # Delicate glowing paper rib bands & 4 curved cedar corner posts framing the lantern
    for rz in (0.86, 1.07, 1.28):
        r_band = 0.252 if abs(rz - 1.07) < 0.05 else 0.205
        parts.append(add_prim("torus", f"HT_LanternBand_{rz:.2f}", brass, loc=(0.0, 0.0, rz), major_radius=r_band, minor_radius=0.016, major_segments=22, minor_segments=6))
    for pi in range(4):
        pa = math.radians(45.0 + pi * 90.0)
        ca, sa = math.cos(pa), math.sin(pa)
        parts.append(add_prim("cyl", f"HT_CagePost_{pi}", cedar, loc=(ca * 0.29, sa * 0.29, 1.07), radius=0.028, depth=0.64, vertices=8))

    # 3. Flared Miniature Ghibli Pagoda Shrine Cap (z = 1.35 .. 1.65m, peaking strictly at 1.650m!)
    cap_pts = [Vector((0, 0, 1.36)), Vector((0, 0, 1.44)), Vector((0, 0, 1.54)), Vector((0, 0, 1.59))]
    parts.append(add_loft_tube("HT_PagodaRoof", slate_cap, cap_pts, [0.48, 0.34, 0.16, 0.05], n_seg=4, flat_shade=True))
    parts.append(add_prim("torus", "HT_RoofEaveBrass", brass, loc=(0.0, 0.0, 1.36), rot_deg=(0, 0, 45), major_radius=0.38, minor_radius=0.024, major_segments=4, minor_segments=6))
    parts.append(add_prim("sphere", "HT_LotusFinial", brass, loc=(0.0, 0.0, 1.615), scale=(0.055, 0.055, 0.035), segments=10, ring_count=6))  # top = 1.650m!

    # 4. Hanging Wooden Chime Tags (ema talismans) fluttering cleanly from the 4 roof corners!
    for ci in range(4):
        ca = ci * math.pi * 0.5  # aligned with the 4 corners of the 4-sided lofted pagoda roof!
        cx, cy = math.cos(ca) * 0.42, math.sin(ca) * 0.42
        parts.append(add_prim("cyl", f"HT_ChimeCord_{ci}", brass, loc=(cx, cy, 1.27), radius=0.008, depth=0.18, vertices=6))
        parts.append(add_prim("sphere", f"HT_ChimeBell_{ci}", brass, loc=(cx, cy, 1.19), radius=0.030, segments=8, ring_count=6))
        parts.append(add_prim(
            "cube", f"HT_ChimeTag_{ci}", chime_wood,
            loc=(cx, cy, 1.07),
            rot_deg=(6.0 * math.sin(ca), -6.0 * math.cos(ca), math.degrees(ca)),
            scale=(0.018, 0.088, 0.18),
            bevel_w=0.003,
        ))

    joined = join_parts(parts, "GhibliHealTotemLantern", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info = export_r55_glb(
        [joined],
        "ghibli_heal_totem_lantern.glb",
        "GhibliHealTotemLantern_AO",
        ao_size=512,
        dist=0.35,
        expected_nodes=["GhibliHealTotemLantern"],
        preview_cfg={"cam_dist": 3.4, "cam_az_deg": -28.0, "cam_el_deg": 18.0, "target_z": 0.82},
    )

    return {
        "file": "ghibli_heal_totem_lantern.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "recommended_collision_cylinder": {"radius": 0.44, "height": 1.65, "center_y_gd": 0.825},
    }


# ===========================================================================
# 7. ghibli_gale_jump_geyser_pad.glb
#    Laputa Brass Wind-Ring Launcher Pad (~3.4m wide circular brass-and-marble
#    ring dais rooted -0.45m, flat launch ring y=0.35m & glowing cyan wind
#    runes, 0 overhead blocking polys!)
# ===========================================================================
def build_gale_jump_geyser_pad():
    clear_scene()
    marble = gmat("GalePad_LaputaMarble", (0.86, 0.85, 0.80), roughness=0.66)
    stone_dk = gmat("GalePad_AncientSlate", (0.38, 0.42, 0.46), roughness=0.80)
    moss = gmat("GalePad_MossRim", (0.28, 0.62, 0.30), roughness=0.78)
    brass = gmat("GalePad_LaputaBrass", (0.95, 0.76, 0.25), roughness=0.24, metallic=0.74)
    bronze = gmat("GalePad_AgedBronze", (0.44, 0.32, 0.18), roughness=0.38, metallic=0.68)
    cyan_rune = gmat("GalePad_CyanWindRuneGlow", (0.16, 0.94, 1.0), roughness=0.08, emission_srgb=(0.14, 0.94, 1.0), emission_strength=3.6)
    core_mint = gmat("GalePad_CoreGeyserGlow", (0.48, 1.0, 0.96), roughness=0.06, emission_srgb=(0.44, 1.0, 0.96), emission_strength=4.0)

    parts = []

    # 1. Grounded Circular Laputa Marble Dais rooted strictly z = -0.45 .. +0.35m (diameter ~3.40m, r = 1.70m!)
    #    Cleanly layered Z heights (marble top 0.336, dark turbine plate top 0.344, core disc top 0.354) -> ZERO z-fighting!
    parts.append(add_prim("cyl", "GP_BasePlinth", stone_dk, loc=(0.0, 0.0, -0.15), radius=1.70, depth=0.60, vertices=28, bevel_w=0.035))
    parts.append(add_prim("cyl", "GP_MarbleRing", marble, loc=(0.0, 0.0, 0.233), radius=1.58, depth=0.206, vertices=28, bevel_w=0.022))
    # Flat central launch turbine deck strictly at z = 0.344m!
    parts.append(add_prim("cyl", "GP_DarkTurbinePlate", stone_dk, loc=(0.0, 0.0, 0.324), radius=1.36, depth=0.040, vertices=28))
    parts.append(add_prim("torus", "GP_OuterBrassCollar", brass, loc=(0.0, 0.0, 0.328), major_radius=1.52, minor_radius=0.072, major_segments=32, minor_segments=8))
    parts.append(add_prim("torus", "GP_MidBrassRing", brass, loc=(0.0, 0.0, 0.344), major_radius=1.08, minor_radius=0.040, major_segments=28, minor_segments=6))
    parts.append(add_prim("torus", "GP_InnerBrassRing", brass, loc=(0.0, 0.0, 0.346), major_radius=0.54, minor_radius=0.036, major_segments=24, minor_segments=6))

    # 2. Glowing Cyan Volucite Wind Runes inlaid cleanly flush on the launch surface (z = 0.348..0.356m!)
    parts.append(add_prim("torus", "GP_CyanOuterRune", cyan_rune, loc=(0.0, 0.0, 0.350), major_radius=1.28, minor_radius=0.036, major_segments=32, minor_segments=6))
    parts.append(add_prim("torus", "GP_CyanInnerRune", cyan_rune, loc=(0.0, 0.0, 0.352), major_radius=0.80, minor_radius=0.038, major_segments=28, minor_segments=6))
    parts.append(add_prim("cyl", "GP_CoreGeyserDisc", core_mint, loc=(0.0, 0.0, 0.342), radius=0.46, depth=0.026, vertices=24))

    # 8 Swept Brass Wind-Turbine Vanes & 4 Glowing Cyan Spiral Rune Arcs radiating outward!
    for vi in range(8):
        ang = vi * math.tau / 8.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Flush radial brass wind-blade inlaid cleanly above dark turbine plate (z = 0.345..0.357)
        parts.append(add_prim(
            "cube", f"GP_TurbineBlade_{vi}", bronze,
            loc=(ca * 0.90, sa * 0.90, 0.351),
            rot_deg=(0, 0, math.degrees(ang) + 22.0),
            scale=(0.82, 0.11, 0.014),
            bevel_w=0.004,
        ))
        # Outer angled brass fin accent strictly at rim (r = 1.62m, z <= 0.36m — ZERO overhead blocking!)
        parts.append(add_prim(
            "cube", f"GP_RimFin_{vi}", brass,
            loc=(ca * 1.62, sa * 1.62, 0.24),
            rot_deg=(0, 0, math.degrees(ang)),
            scale=(0.24, 0.16, 0.22),
            bevel_w=0.015,
        ))
    # 4 Low-profile Laputa Cyan Rune Node Stones hugging the outer perimeter at r = 1.64m (strictly outside r=1.45m shaft & z <= 0.38m!)
    for ni in range(4):
        na = math.radians(45.0 + ni * 90.0)
        ca, sa = math.cos(na), math.sin(na)
        parts.append(add_prim("cyl", f"GP_RuneNodeBase_{ni}", marble, loc=(ca * 1.64, sa * 1.64, 0.14), radius=0.22, depth=0.46, vertices=8, bevel_w=0.02))
        parts.append(add_prim("sphere", f"GP_RuneNodeGem_{ni}", cyan_rune, loc=(ca * 1.64, sa * 1.64, 0.36), scale=(0.12, 0.12, 0.06), segments=12, ring_count=6))
    # Subtle emerald moss accents tucked around outer marble base
    for mi, ang_d in enumerate([15, 110, 200, 290]):
        a = math.radians(ang_d)
        parts.append(add_soft_puff(f"GP_BaseMoss_{mi}", moss, (math.cos(a) * 1.68, math.sin(a) * 1.68, 0.04), scale=(0.24, 0.22, 0.10), seed=5570 + mi, wob=0.14))

    joined = join_parts(parts, "GhibliGaleJumpGeyserPad", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("GaleLaunchShaft", -1.45, 1.45, -1.45, 1.45, 0.42, 6.00),
    ]
    _, bounds_gd, verify_info = export_r55_glb(
        [joined],
        "ghibli_gale_jump_geyser_pad.glb",
        "GhibliGaleJumpGeyserPad_AO",
        ao_size=512,
        dist=0.42,
        openings=openings,
        expected_nodes=["GhibliGaleJumpGeyserPad"],
        preview_cfg={"cam_dist": 5.4, "cam_az_deg": -32.0, "cam_el_deg": 34.0, "target_z": 0.2},
    )

    return {
        "file": "ghibli_gale_jump_geyser_pad.glb",
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "launch_surface_y_gd": 0.35,
        "launch_radius": 1.65,
        "recommended_collision_cylinder": {"radius": 1.70, "height": 0.80, "center_y_gd": -0.05},
    }


def main():
    only = {a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")}
    specs = {}
    builders = [
        ("airship", build_royal_sky_airship),
        ("parachute_crate", build_sky_parachute_crate),
        ("lighthouse", build_enterable_harbor_lighthouse),
        ("greenhouse", build_enterable_spirit_greenhouse),
        ("bounty_board", build_bounty_notice_board),
        ("heal_totem", build_heal_totem_lantern),
        ("gale_pad", build_gale_jump_geyser_pad),
    ]
    for key, fn in builders:
        if only and key not in only:
            continue
        print(f"\n[R55_SKY] === Building {key} ===")
        specs[key] = fn()

    print("\n================ R55_GODOT_COLLIDER_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_R55_GODOT_COLLIDER_SPECS ================\n")
    print("[R55_SKY] ALL REQUESTED ROUND 55 STUDIO GHIBLI GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
