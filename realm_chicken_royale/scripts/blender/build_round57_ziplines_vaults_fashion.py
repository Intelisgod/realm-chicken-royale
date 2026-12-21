# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 57 Studio Ghibli World Architecture, Zipline, Spirit Vault & Fashion Builder (Blender 5.3 OptiX)

Builds & exports ONLY these 8 NEW .glb files into assets/models/custom/ (NEVER touching existing GLBs):
  1. ghibli_zipline_anchor_tower.glb      — Ghibli Cable-Car Zipline Pylon Tower (~6.5m tall, y=-0.4..6.5):
                                            warm timber-and-stone alpine pylon, curved red-tile canopy roof,
                                            warm hanging signal lantern, AND pivoted rotatable subnode
                                            ZiplinePulleyWheel at Godot (0.0, 5.35, 0.95)!
  2. ghibli_zipline_trolley.glb           — Brass Clockwork Zipline Trolley (~0.85m tall, y=0.0..0.85):
                                            curved leather-grip hand-bar + grooved brass pulley wheel
                                            (cable groove y=0.68m) + glowing cyan Laputa crystal spark!
  3. ghibli_spirit_vault_gate.glb         — Ancient Spirit Vault Gate (~5.2W x 4.6H x 3.2D, y=-0.3..4.6, +Z):
                                            ornate mossy Laputa-stone & brushed-gold temple facade w/ glowing
                                            sun-keyhole crest, warm side lanterns, hollow walkable stone
                                            vestibule (0 blocking polys!) & TWO separate sliding doors
                                            VaultDoorL / VaultDoorR (slide +-1.35m along local X -> 2.6x3.0m)!
  4. ghibli_golden_vault_key.glb          — Glowing Golden Spirit Vault Key (~0.95m tall, centered on origin):
                                            chunky Studio Ghibli ornate brass-and-gold sun-emblem key w/
                                            glowing emerald-cyan heart gem!
  5. ghibli_enterable_kodama_treehouse.glb — Enterable Building #14: Ancient Kodama Cedar Treehouse
                                            (~9.2W x 8.2H x 8.4D, y=-0.6..8.2, facing +Z): mossy cedar trunk
                                            & timber cabin, open Front +Z arched doorway (2.50x2.85m, 0 blocking
                                            polys), wrap-around lookout balcony (deck_y=3.65m) via gentle
                                            exterior timber stair (29.6 deg <= 31 deg), glowing paper lanterns &
                                            4 smiling mini Kodama forest spirits perched on eaves/posts!
  6. ghibli_enterable_desert_tea_inn.glb  — Enterable Building #15: Oasis Starlight Desert Tea Inn
                                            (~9.8W x 6.8H x 8.2D, y=-0.55..6.8, facing +Z): warm terracotta-
                                            sandstone & turquoise arched bazaar tea pavilion w/ BOTH Front +Z
                                            & Rear -Z open horseshoe arches (2.60x2.85m, 0 blocking polys),
                                            colorful striped canopy curtains, interior tea counter & cushions,
                                            gentle side sandstone stair (30.3 deg <= 31 deg) to stargazing
                                            rooftop terrace (deck_y=3.85m)!
  7. chicken_outfit_frog_raincoat.glb     — 12th Plush Chicken Costume (100% Free): Totoro/Ponyo glossy
                                            sunshine-yellow Frog Raincoat onesie w/ smiling green/yellow
                                            frog-eye hood, emerald leaf-button clasp, white rain-collar, mini
                                            leaf-umbrella pocket emblem, full crown cover (0 comb poke-through),
                                            clean open face/wing/tail cutouts!
  8. acc_back_kodama_lantern_wreath.glb   — 31st Hero Back Accessory (100% Free): Floating mossy cedar ring
                                            wreath w/ 3 warm glowing paper spirit lanterns & 2 smiling white
                                            Kodama bobbleheads perched on the ring, flush against spine_03
                                            (KodamaWreath_* untinted material prefix!).

MANDATORY SILENT CLI USAGE:
  blender.exe -b --factory-startup --python scripts/blender/build_round57_ziplines_vaults_fashion.py
  Optional flags:
    --only=<key>       (zipline_tower, zipline_trolley, spirit_vault, vault_key,
                        kodama_treehouse, desert_tea_inn, frog_raincoat, kodama_wreath)
    --render-previews  (renders silent Cycles OptiX contact sheets into %TEMP%/r57_previews/)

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
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils
import build_ghibli_cosmetics_weapons as gcw
import build_chicken_festive_outfits as cfo
import build_cute_chibi_heroine as ch

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r57_previews")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)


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
    parts = []
    v0 = Vector(p_start)
    v1 = Vector(p_end)
    diff = v1 - v0
    horiz = Vector((diff.x, diff.y, 0.0))
    run = horiz.length
    if run < 0.05:
        return parts
    fwd = horiz / run
    right = Vector((fwd.y, -fwd.x, 0.0))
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


def add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.24, radius=0.17, accent_mat=None):
    return [
        add_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.020, depth=chain_len, vertices=8),
        add_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.06), radius1=radius * 1.18, radius2=0.032, depth=0.13, vertices=10),
        add_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.21), scale=(radius, radius, radius * 1.22), segments=12, ring_count=8),
        add_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.35), major_radius=radius * 0.78, minor_radius=0.022, major_segments=14, minor_segments=6),
    ]


def add_arch_stone_ring(name, mat, cx, cy, z_spring, half_w, thickness_y, arch_h=0.46, axis="Y", n_seg=8):
    """Decorative curved archway molding strictly >= z_spring so doorway stays 100% open."""
    parts = []
    for i in range(n_seg):
        a0 = math.pi * i / float(n_seg)
        a1 = math.pi * (i + 1) / float(n_seg)
        am = (a0 + a1) * 0.5
        du = (math.cos(a1) - math.cos(a0)) * (half_w + 0.08)
        dz = (math.sin(a1) - math.sin(a0)) * arch_h
        seg_len = math.hypot(du, dz) + 0.06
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


def add_mini_kodama(name, ivory_mat, ink_mat, loc, scale=1.0, yaw_deg=0.0, head_tilt_deg=14.0):
    """Adorable smiling Studio Ghibli mini Kodama forest spirit facing -Y_bl (rotated by yaw_deg around Z)."""
    rmat = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale

    def pt(dx, dy, dz):
        return ctr + rmat @ Vector((dx * s, dy * s, dz * s))

    parts = [
        # Plump little seated ivory torso
        add_prim("sphere", f"{name}_Body", ivory_mat, loc=pt(0.0, 0.0, 0.105), rot_deg=(0, 0, yaw_deg), scale=(0.082 * s, 0.074 * s, 0.108 * s), segments=14, ring_count=10),
        # Tiny tucked knees/feet
        add_prim("sphere", f"{name}_KneeL", ivory_mat, loc=pt(-0.044, -0.055, 0.042), scale=(0.036 * s, 0.042 * s, 0.038 * s), segments=10, ring_count=6),
        add_prim("sphere", f"{name}_KneeR", ivory_mat, loc=pt(0.044, -0.055, 0.042), scale=(0.036 * s, 0.042 * s, 0.038 * s), segments=10, ring_count=6),
        # Iconic curious tilted round Kodama head
        add_prim("sphere", f"{name}_Head", ivory_mat, loc=pt(0.008, 0.0, 0.275), rot_deg=(0.0, head_tilt_deg, yaw_deg), scale=(0.118 * s, 0.102 * s, 0.112 * s), segments=16, ring_count=10),
        # 2 cheerful round dark eyes + cute little smiling/O-mouth dot!
        add_prim("sphere", f"{name}_EyeL", ink_mat, loc=pt(-0.036, -0.095, 0.296), radius=0.020 * s, segments=10, ring_count=6),
        add_prim("sphere", f"{name}_EyeR", ink_mat, loc=pt(0.046, -0.092, 0.282), radius=0.017 * s, segments=10, ring_count=6),
        add_prim("sphere", f"{name}_SmileL", ink_mat, loc=pt(-0.014, -0.097, 0.242), radius=0.012 * s, segments=8, ring_count=6),
        add_prim("sphere", f"{name}_SmileC", ink_mat, loc=pt(0.006, -0.099, 0.232), scale=(0.022 * s, 0.012 * s, 0.013 * s), segments=8, ring_count=6),
        add_prim("sphere", f"{name}_SmileR", ink_mat, loc=pt(0.026, -0.097, 0.240), radius=0.012 * s, segments=8, ring_count=6),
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
    """Strictly assert ZERO polygons penetrate any open doorway/archway/vestibule volume (0.05m tolerance)."""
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


def inspect_glb_json(out_path, expected_nodes=None, required_mat_prefix=None):
    """Parse exported binary GLB JSON chunk & assert baseColorTex==0, occlusionTexture>0, nullMatPrims==0, nodes & prefixes."""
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
    mat_names = []
    for m in mats:
        mname = m.get("name", "")
        mat_names.append(mname)
        if required_mat_prefix and not mname.startswith(required_mat_prefix):
            raise RuntimeError(f"[MAT_PREFIX FAIL] {os.path.basename(out_path)} material '{mname}' missing prefix '{required_mat_prefix}'!")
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
        raise RuntimeError(f"[NULL_MAT FAIL] {os.path.basename(out_path)} has {null_mat_prims} null-material primitives!")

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


def export_r57_glb(
    objs,
    glb_name,
    ao_name,
    ao_size=1024,
    dist=0.60,
    openings=None,
    clear_check_objs=None,
    expected_nodes=None,
    required_mat_prefix=None,
    skip_mat_keywords=("glow", "eye", "beam", "glass", "spark", "gem", "crystal"),
):
    if openings:
        verify_clear_volumes(clear_check_objs if clear_check_objs is not None else objs, glb_name, openings)
    bounds_gd = compute_bounds_gd(objs)
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=dist,
        multiply_into_albedo=False,  # MANDATORY Blender 5.3 vibrant Studio Ghibli PBR rule!
        skip_mat_keywords=skip_mat_keywords,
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
    verify_info = inspect_glb_json(out_path, expected_nodes=expected_nodes, required_mat_prefix=required_mat_prefix)
    print(
        f"[R57_WORLD] Exported {glb_name} ({size_bytes:,} bytes) | Godot AABB size={bounds_gd['size']} "
        f"y=[{bounds_gd['min'][1]}..{bounds_gd['max'][1]}]"
    )
    return out_path, bounds_gd, verify_info, size_bytes


# ===========================================================================
# 1. ghibli_zipline_anchor_tower.glb
#    Ghibli Cable-Car Zipline Pylon Tower (~6.5m tall, y=-0.4..6.5, facing +Z):
#    Warm timber-and-stone alpine pylon, curved red-tile canopy roof, warm
#    hanging signal lantern, AND pivoted rotatable ZiplinePulleyWheel at
#    Blender (0.0, -0.95, 5.35) -> Godot (0.0, 5.35, 0.95)!
# ===========================================================================
def build_zipline_anchor_tower():
    clear_scene()
    stone_dk = gmat("ZiplineTower_AlpineGranite", (0.46, 0.48, 0.50), roughness=0.84)
    stone_lt = gmat("ZiplineTower_LimestoneTrim", (0.72, 0.70, 0.64), roughness=0.78)
    moss = gmat("ZiplineTower_AlpineMoss", (0.28, 0.64, 0.30), roughness=0.76)
    cedar = gmat("ZiplineTower_WarmCedar", (0.50, 0.29, 0.15), roughness=0.64)
    timber_lt = gmat("ZiplineTower_PinePlank", (0.72, 0.49, 0.26), roughness=0.62)
    red_tile = gmat("ZiplineTower_RedCanopyTile", (0.82, 0.24, 0.18), roughness=0.52, coat=0.14)
    brass = gmat("ZiplineTower_ClockworkBrass", (0.95, 0.76, 0.25), roughness=0.24, metallic=0.74)
    iron = gmat("ZiplineTower_WroughtIron", (0.26, 0.28, 0.32), roughness=0.44, metallic=0.62)
    lantern_glow = gmat("ZiplineTower_SignalLanternGlow", (1.0, 0.88, 0.44), roughness=0.10, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.4)
    cyan_glow = gmat("ZiplineTower_PulleyCrystalGlow", (0.20, 0.94, 1.0), roughness=0.10, emission_srgb=(0.18, 0.92, 1.0), emission_strength=3.2)

    body_parts = []

    # 1. Stepped Mossy Alpine Stone Plinth (grounded z = -0.40 .. 1.35m, centered around Y_bl = +0.25m)
    body_parts.append(add_box("ZT_StoneBaseLo", stone_dk, -1.16, 1.16, -0.68, 1.18, -0.40, 0.58, bevel_w=0.04))
    body_parts.append(add_box("ZT_StoneBaseHi", stone_lt, -0.96, 0.96, -0.52, 1.02, 0.54, 1.26, bevel_w=0.03))
    body_parts.append(add_box("ZT_StoneCapSlab", stone_dk, -1.06, 1.06, -0.60, 1.10, 1.24, 1.38, bevel_w=0.02))
    # Heavy brass corner base anchor plates + alpine moss cushions
    for sx in (-1.0, 1.0):
        for sy_o in (-0.52, 1.02):
            body_parts.append(add_box(f"ZT_AnchorPlate_{int(sx)}_{sy_o:.1f}", iron, sx * 0.86 - 0.14, sx * 0.86 + 0.14, sy_o - 0.10, sy_o + 0.10, 1.36, 1.48, bevel_w=0.015))
    for mi, (mx, my, mz, msc) in enumerate([
        (-1.05, -0.55, 0.52, (0.34, 0.28, 0.16)),
        (1.06, -0.42, 0.48, (0.30, 0.26, 0.15)),
        (-0.98, 1.08, 0.54, (0.38, 0.30, 0.18)),
        (0.92, 1.04, 1.28, (0.28, 0.24, 0.12)),
    ]):
        body_parts.append(add_soft_puff(f"ZT_Moss_{mi}", moss, (mx, my, mz), scale=msc, seed=5710 + mi, wob=0.14))

    # Cute alpine cable-car wooden directional badge plaque on front stone face (-Y_bl -> +Z_gd)
    body_parts.append(add_box("ZT_FrontSignBoard", timber_lt, -0.58, 0.58, -0.64, -0.52, 0.72, 1.16, bevel_w=0.015))
    body_parts.append(add_prim("torus", "ZT_FrontEmblemRing", brass, loc=(0.0, -0.64, 0.94), rot_deg=(90, 0, 0), major_radius=0.14, minor_radius=0.024, major_segments=18, minor_segments=6))
    body_parts.append(add_octa_crystal("ZT_FrontEmblemGem", cyan_glow, (0.0, -0.66, 0.94), 0.08, 0.04, 0.10, sides=6))

    # 2. Sturdy Tapered Alpine Cedar Timber Pylon Frame (z = 1.36 .. 5.72m)
    #    4 angled battered corner timber posts tapering smoothly from base to upper gantry deck!
    posts_cfg = [
        ("FL", (-0.80, -0.38, 1.38), (-0.56, -0.18, 5.66)),
        ("FR", (0.80, -0.38, 1.38), (0.56, -0.18, 5.66)),
        ("BL", (-0.80, 0.88, 1.38), (-0.56, 0.78, 5.66)),
        ("BR", (0.80, 0.88, 1.38), (0.56, 0.78, 5.66)),
    ]
    for pname, p0, p1 in posts_cfg:
        body_parts.append(add_strut(f"ZT_Post_{pname}", cedar, p0, p1, radius=0.115, vertices=10))

    # Horizontal timber tie beams & diagonal alpine X-bracing bays (3 vertical tiers!)
    tier_zs = [2.45, 3.65, 4.85]
    for ti, tz in enumerate(tier_zs):
        frac = (tz - 1.38) / (5.66 - 1.38)
        rx = 0.80 + (0.56 - 0.80) * frac
        yf = -0.38 + (-0.18 - (-0.38)) * frac
        yb = 0.88 + (0.78 - 0.88) * frac
        body_parts.append(add_strut(f"ZT_TieF_{ti}", cedar, (-rx, yf, tz), (rx, yf, tz), radius=0.072, vertices=8))
        body_parts.append(add_strut(f"ZT_TieB_{ti}", cedar, (-rx, yb, tz), (rx, yb, tz), radius=0.072, vertices=8))
        body_parts.append(add_strut(f"ZT_TieL_{ti}", cedar, (-rx, yf, tz), (-rx, yb, tz), radius=0.072, vertices=8))
        body_parts.append(add_strut(f"ZT_TieR_{ti}", cedar, (rx, yf, tz), (rx, yb, tz), radius=0.072, vertices=8))
        # Iron corner bolt plates
        for sx in (-1.0, 1.0):
            for sy_p in (yf, yb):
                body_parts.append(add_prim("cube", f"ZT_BoltPlate_{ti}_{int(sx)}_{sy_p:.1f}", iron, loc=(sx * rx, sy_p, tz), scale=(0.24, 0.24, 0.16), bevel_w=0.01))

    # Diagonal X-bracing struts on front, back, left & right faces (between z=1.45..4.85)
    for bi, (z_lo, z_hi) in enumerate([(1.48, 2.45), (2.45, 3.65), (3.65, 4.85)]):
        f0 = (z_lo - 1.38) / (5.66 - 1.38)
        f1 = (z_hi - 1.38) / (5.66 - 1.38)
        x0, x1 = 0.80 - 0.24 * f0, 0.80 - 0.24 * f1
        yf0, yf1 = -0.38 + 0.20 * f0, -0.38 + 0.20 * f1
        yb0, yb1 = 0.88 - 0.10 * f0, 0.88 - 0.10 * f1
        # Front & Back X-braces
        body_parts.append(add_strut(f"ZT_XFrontA_{bi}", timber_lt, (-x0, yf0, z_lo), (x1, yf1, z_hi), radius=0.048, vertices=8))
        body_parts.append(add_strut(f"ZT_XFrontB_{bi}", timber_lt, (x0, yf0, z_lo), (-x1, yf1, z_hi), radius=0.048, vertices=8))
        body_parts.append(add_strut(f"ZT_XBackA_{bi}", timber_lt, (-x0, yb0, z_lo), (x1, yb1, z_hi), radius=0.048, vertices=8))
        body_parts.append(add_strut(f"ZT_XBackB_{bi}", timber_lt, (x0, yb0, z_lo), (-x1, yb1, z_hi), radius=0.048, vertices=8))
        # Side diagonal braces
        for sgn in (-1.0, 1.0):
            body_parts.append(add_strut(f"ZT_XSide_{bi}_{int(sgn)}", timber_lt, (sgn * x0, yf0, z_lo), (sgn * x1, yb1, z_hi), radius=0.045, vertices=8))

    # Rear timber maintenance ladder climbing up the +Y_bl back of the pylon!
    for sgn in (-1.0, 1.0):
        body_parts.append(add_strut(f"ZT_LadderRail_{int(sgn)}", timber_lt, (sgn * 0.24, 0.96, 1.36), (sgn * 0.24, 0.86, 5.10), radius=0.032, vertices=8))
    for ri in range(10):
        rz = 1.65 + ri * 0.35
        ry = 0.95 - (rz - 1.36) * 0.026
        body_parts.append(add_strut(f"ZT_LadderRung_{ri}", cedar, (-0.24, ry, rz), (0.24, ry, rz), radius=0.022, vertices=6))

    # 3. Cantilevered Heavy Timber Pulley Gantry Arm extending forward along -Y_bl (+Z_gd) to Y_bl = -1.25!
    #    Pulley hub sits cleanly at Blender (0.0, -0.95, 5.35) -> Godot (0.0, 5.35, 0.95)!
    body_parts.append(add_box("ZT_GantryDeck", cedar, -0.78, 0.78, -0.32, 0.96, 5.52, 5.76, bevel_w=0.02))
    # Twin cantilevered overhanging cedar beams cradling the pulley hanger forks
    for sgn in (-1.0, 1.0):
        body_parts.append(add_box(f"ZT_CantBeam_{int(sgn)}", cedar, sgn * 0.26 - 0.09, sgn * 0.26 + 0.09, -1.28, 1.02, 5.62, 5.84, bevel_w=0.018))
        # Strong angled timber knee brace supporting cantilever arm (strictly >= z=4.72 so riders clear easily!)
        body_parts.append(add_strut(f"ZT_CantKnee_{int(sgn)}", cedar, (sgn * 0.56, -0.22, 4.72), (sgn * 0.26, -1.06, 5.66), radius=0.072, vertices=8))
        # Forged brass & iron pulley clevis hanger forks dropping to pulley axle at Y=-0.95, Z=5.35!
        body_parts.append(add_box(f"ZT_PulleyFork_{int(sgn)}", iron, sgn * 0.14 - 0.032, sgn * 0.14 + 0.032, -1.05, -0.85, 5.26, 5.72, bevel_w=0.008))
        body_parts.append(add_prim("cyl", f"ZT_AxleCap_{int(sgn)}", brass, loc=(sgn * 0.185, -0.95, 5.35), rot_deg=(0, 90, 0), radius=0.075, depth=0.05, vertices=12))
    # Central horizontal steel axle pin spanning across both forks through the pulley wheel
    body_parts.append(add_prim("cyl", "ZT_PulleyAxlePin", iron, loc=(0.0, -0.95, 5.35), rot_deg=(0, 90, 0), radius=0.048, depth=0.38, vertices=12))
    # Rear brass tension counterweight anchor drum behind the pulley gantry
    body_parts.append(add_prim("cyl", "ZT_RearAnchorDrum", brass, loc=(0.0, 0.52, 5.32), rot_deg=(0, 90, 0), radius=0.22, depth=0.78, vertices=18))
    body_parts.append(add_strut("ZT_TensionCableTop", iron, (0.0, -0.95, 5.60), (0.0, 0.52, 5.52), radius=0.028, vertices=8))

    # 4. Curved Studio Ghibli Red-Tile Canopy Roof (z = 5.68 .. 6.50m, graceful upturned eaves!)
    def canopy_roof_fn(u, v):
        # u in [0..1] along Y_bl [-1.52 .. +1.36], v in [0..1] across X [-1.54 .. +1.54]
        y = -1.52 + u * 2.88
        s = (v - 0.5) * 2.0  # -1 .. +1
        x = s * 1.54
        t = abs(s)
        # Concave Studio Ghibli swooped pagoda/alpine tile curve!
        z = 5.76 + 0.64 * ((1.0 - t) ** 1.38) + 0.10 * (t ** 3.2)
        return (x, y, z)

    body_parts.append(add_grid("ZT_RedTileCanopyRoof", red_tile, 12, 14, canopy_roof_fn, thickness=0.095))
    # Sculpted curved terracotta ridge tile + gleaming brass ridge beam & finials peaking strictly at z = 6.50m!
    body_parts.append(add_prim("cyl", "ZT_RoofRidgeBeam", brass, loc=(0.0, -0.08, 6.44), rot_deg=(90, 0, 0), radius=0.062, depth=3.02, vertices=14))
    for fy in (-1.58, 1.42):
        body_parts.append(add_prim("sphere", f"ZT_RidgeFinial_{fy:.1f}", brass, loc=(0.0, fy, 6.44), radius=0.095, segments=12, ring_count=8))
    # Timber gable fascia triangles & underside roof rafters
    for gy in (-1.28, 1.12):
        body_parts.append(add_prim("cone", f"ZT_GableFascia_{gy:.1f}", cedar, loc=(0.0, gy, 6.06), rot_deg=(0, 0, 45), scale=(1.55, 0.14, 0.54), radius1=0.72, radius2=0.02, depth=1.0, vertices=4))
    for ry in (-1.30, -0.60, 0.10, 0.80, 1.25):
        body_parts.append(add_strut(f"ZT_RafterL_{ry:.1f}", cedar, (0.0, ry, 6.32), (-1.42, ry, 5.76), radius=0.042, vertices=6))
        body_parts.append(add_strut(f"ZT_RafterR_{ry:.1f}", cedar, (0.0, ry, 6.32), (1.42, ry, 5.76), radius=0.042, vertices=6))

    # 5. Warm Hanging Signal Lantern suspended on a scrolled wrought-iron arm at right-front eave!
    body_parts.append(add_strut("ZT_LanternBracket", iron, (0.56, -0.18, 5.38), (1.18, -0.82, 5.46), radius=0.032, vertices=8))
    body_parts.append(add_strut("ZT_LanternBrace", iron, (0.56, -0.18, 4.92), (0.98, -0.62, 5.42), radius=0.024, vertices=8))
    body_parts.extend(add_hanging_lantern("ZT_SignalLantern", brass, lantern_glow, 1.18, -0.82, 5.44, chain_len=0.22, radius=0.20, accent_mat=red_tile))

    body_obj = join_parts(body_parts, "ZiplineAnchorTowerBody", pivot=(0.0, 0.0, 0.0))

    # 6. Separate Cleanly Pivoted Rotatable Subnode: ZiplinePulleyWheel at Blender (0.0, -0.95, 5.35) -> Godot (0.0, 5.35, 0.95)!
    #    Wheel sits in Blender Y-Z plane (= Godot Y-Z plane), axle along X -> wheel.rotate_x(delta * speed) in Godot!
    wheel_piv = (0.0, -0.95, 5.35)
    wx, wy, wz = wheel_piv
    wp = [
        # Deep double-flanged grooved brass cable sheave rim!
        add_prim("torus", "ZPW_OuterFlangeL", brass, loc=(wx - 0.055, wy, wz), rot_deg=(0, 90, 0), major_radius=0.35, minor_radius=0.036, major_segments=28, minor_segments=8),
        add_prim("torus", "ZPW_OuterFlangeR", brass, loc=(wx + 0.055, wy, wz), rot_deg=(0, 90, 0), major_radius=0.35, minor_radius=0.036, major_segments=28, minor_segments=8),
        add_prim("cyl", "ZPW_CableGrooveDrum", iron, loc=(wx, wy, wz), rot_deg=(0, 90, 0), radius=0.31, depth=0.11, vertices=24),
        add_prim("cyl", "ZPW_CentralHub", brass, loc=(wx, wy, wz), rot_deg=(0, 90, 0), radius=0.11, depth=0.16, vertices=16),
        add_prim("sphere", "ZPW_HubGemL", cyan_glow, loc=(wx - 0.088, wy, wz), scale=(0.028, 0.068, 0.068), segments=12, ring_count=8),
        add_prim("sphere", "ZPW_HubGemR", cyan_glow, loc=(wx + 0.088, wy, wz), scale=(0.028, 0.068, 0.068), segments=12, ring_count=8),
    ]
    # 6 Bold radial brass pulley spokes so rotation is super clear and unmistakable in motion!
    for si in range(6):
        sa = si * math.tau / 6.0
        sy_e = wy + math.cos(sa) * 0.31
        sz_e = wz + math.sin(sa) * 0.31
        wp.append(add_strut(f"ZPW_Spoke_{si}", brass, (wx, wy, wz), (wx, sy_e, sz_e), radius=0.026, vertices=8))
        # Tiny decorative brass rivet knob on spoke rim
        wp.append(add_prim("sphere", f"ZPW_Rivet_{si}", brass, loc=(wx, wy + math.cos(sa) * 0.24, wz + math.sin(sa) * 0.24), radius=0.034, segments=8, ring_count=6))

    wheel_obj = join_parts(wp, "ZiplinePulleyWheel", pivot=wheel_piv)

    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [body_obj, wheel_obj],
        "ghibli_zipline_anchor_tower.glb",
        "GhibliZiplineAnchorTower_AO",
        ao_size=1024,
        dist=0.65,
        expected_nodes=["ZiplineAnchorTowerBody", "ZiplinePulleyWheel"],
    )

    return {
        "file": "ghibli_zipline_anchor_tower.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "pulley_subnode_name": "ZiplinePulleyWheel",
        "cable_attach_local": bl_pt_to_gd(*wheel_piv),
        "pulley_spin_axis_gd": "X",
        "tower_collider_box": bl_box_to_gd(-1.15, 1.15, -0.68, 1.18, -0.40, 5.75),
    }


# ===========================================================================
# 2. ghibli_zipline_trolley.glb
#    Brass Clockwork Zipline Trolley (~0.85m tall, y=0.00..0.85, facing +Z):
#    Cute arched leather-grip hand-bar + grooved brass pulley wheel at y=0.68m
#    + glowing cyan Laputa crystal spark core!
# ===========================================================================
def build_zipline_trolley():
    clear_scene()
    brass = gmat("ZiplineTrolley_PolishedBrass", (0.96, 0.77, 0.25), roughness=0.22, metallic=0.75)
    copper = gmat("ZiplineTrolley_ClockworkCopper", (0.82, 0.44, 0.22), roughness=0.30, metallic=0.68)
    iron = gmat("ZiplineTrolley_SteelWheel", (0.28, 0.30, 0.35), roughness=0.38, metallic=0.65)
    leather = gmat("ZiplineTrolley_GripLeather", (0.44, 0.23, 0.12), roughness=0.58)
    leather_dk = gmat("ZiplineTrolley_GripStitch", (0.26, 0.14, 0.08), roughness=0.64)
    cyan_spark = gmat("ZiplineTrolley_LaputaCrystalGlow", (0.20, 0.96, 1.0), roughness=0.08, emission_srgb=(0.18, 0.94, 1.0), emission_strength=3.8)
    gold_spark = gmat("ZiplineTrolley_SparkCoreGlow", (1.0, 0.92, 0.56), roughness=0.10, emission_srgb=(1.0, 0.88, 0.44), emission_strength=2.8)

    parts = []

    # 1. Grooved Brass Pulley Wheel & Arched Clockwork Carriage Hood (z = 0.55 .. 0.85m, cable groove at z = 0.68m!)
    pz = 0.68
    parts.extend([
        # Double-flanged brass trolley pulley wheel aligned in Blender Y-Z plane (cable runs along Y_bl / Z_gd!)
        add_prim("torus", "ZTr_WheelFlangeL", brass, loc=(-0.032, 0.0, pz), rot_deg=(0, 90, 0), major_radius=0.125, minor_radius=0.020, major_segments=24, minor_segments=8),
        add_prim("torus", "ZTr_WheelFlangeR", brass, loc=(0.032, 0.0, pz), rot_deg=(0, 90, 0), major_radius=0.125, minor_radius=0.020, major_segments=24, minor_segments=8),
        add_prim("cyl", "ZTr_WheelGroove", iron, loc=(0.0, 0.0, pz), rot_deg=(0, 90, 0), radius=0.102, depth=0.064, vertices=22),
        add_prim("cyl", "ZTr_WheelAxle", brass, loc=(0.0, 0.0, pz), rot_deg=(0, 90, 0), radius=0.036, depth=0.165, vertices=14),
    ])
    # Sculpted curved copper & brass upper carriage guard arch crowning cleanly at z = 0.850m!
    arch_pts = []
    for i in range(9):
        a = math.radians(-22.0 + 224.0 * i / 8.0)
        arch_pts.append(Vector((0.0, math.cos(a) * 0.160, pz + math.sin(a) * 0.150)))
    parts.append(add_loft_tube("ZTr_CarriageArch", copper, arch_pts, [0.024] * len(arch_pts), n_seg=10, aspect_y=1.45))
    # Side carriage cheeks linking pulley axle smoothly down to central crystal lantern housing
    for sgn in (-1.0, 1.0):
        parts.append(add_box(f"ZTr_Cheek_{int(sgn)}", brass, sgn * 0.072 - 0.016, sgn * 0.072 + 0.016, -0.055, 0.055, 0.44, 0.72, bevel_w=0.008))
        # Cute clockwork brass gear wheel decorative boss on left/right cheeks!
        parts.append(add_prim("torus", f"ZTr_GearRim_{int(sgn)}", brass, loc=(sgn * 0.095, 0.0, 0.56), rot_deg=(0, 90, 0), major_radius=0.058, minor_radius=0.012, major_segments=16, minor_segments=6))
        parts.append(add_prim("sphere", f"ZTr_AxleCap_{int(sgn)}", gold_spark, loc=(sgn * 0.092, 0.0, pz), radius=0.024, segments=10, ring_count=6))

    # 2. Glowing Cyan Laputa Volucite Crystal Spark Housing (z = 0.30 .. 0.52m)
    parts.extend([
        add_prim("torus", "ZTr_CrystalRingTop", brass, loc=(0.0, 0.0, 0.49), major_radius=0.092, minor_radius=0.016, major_segments=20, minor_segments=8),
        add_prim("torus", "ZTr_CrystalRingBot", brass, loc=(0.0, 0.0, 0.34), major_radius=0.088, minor_radius=0.016, major_segments=20, minor_segments=8),
        add_octa_crystal("ZTr_LaputaCrystal", cyan_spark, (0.0, 0.0, 0.415), 0.072, 0.072, 0.115, sides=6),
    ])
    # 4 Slim brass cage ribs & twin tiny wing fins flaring out beside the glowing crystal!
    for ci in range(4):
        ca = math.radians(45.0 + ci * 90.0)
        parts.append(add_strut(f"ZTr_CageRib_{ci}", brass, (math.cos(ca) * 0.086, math.sin(ca) * 0.086, 0.34), (math.cos(ca) * 0.090, math.sin(ca) * 0.090, 0.49), radius=0.012, vertices=6))
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("cube", f"ZTr_WingFin_{int(sgn)}", brass, loc=(sgn * 0.145, 0.015, 0.435), rot_deg=(0, -sgn * 22, 0), scale=(0.11, 0.024, 0.048), bevel_w=0.006))

    # 3. Cute Ergonomic Overhead Hand-Bar Yoke & Twin Stitched-Leather Handgrips (z = 0.00 .. 0.34m)
    #    Wide curved yoke clears hero's head cleanly while twin handgrips sit comfortably at X = ±0.26..0.38m, Z = 0.056m!
    for sgn in (-1.0, 1.0):
        yoke_pts = [
            (sgn * 0.055, 0.0, 0.345),
            (sgn * 0.210, 0.0, 0.315),
            (sgn * 0.365, 0.0, 0.220),
            (sgn * 0.395, 0.0, 0.098),
            (sgn * 0.340, 0.0, 0.056),
        ]
        parts.append(add_loft_tube(f"ZTr_YokeArm_{int(sgn)}", brass, yoke_pts, [0.022, 0.022, 0.021, 0.020, 0.020], n_seg=10))
        # Plump stitched chestnut-leather ergonomic handgrip sleeve on bottom bar!
        parts.append(add_prim("cyl", f"ZTr_GripLeather_{int(sgn)}", leather, loc=(sgn * 0.255, 0.0, 0.056), rot_deg=(0, 90, 0), radius=0.042, depth=0.195, vertices=16))
        parts.append(add_prim("torus", f"ZTr_GripCollarOut_{int(sgn)}", brass, loc=(sgn * 0.352, 0.0, 0.056), rot_deg=(0, 90, 0), major_radius=0.044, minor_radius=0.012, major_segments=16, minor_segments=6))
        parts.append(add_prim("torus", f"ZTr_GripCollarIn_{int(sgn)}", brass, loc=(sgn * 0.158, 0.0, 0.056), rot_deg=(0, 90, 0), major_radius=0.044, minor_radius=0.012, major_segments=16, minor_segments=6))
        parts.append(add_prim("torus", f"ZTr_GripRib_{int(sgn)}", leather_dk, loc=(sgn * 0.255, 0.0, 0.056), rot_deg=(0, 90, 0), major_radius=0.043, minor_radius=0.008, major_segments=14, minor_segments=6))
    # Continuous center brass crossbar joining both leather grips at z = 0.056m (bottom collar strictly z = 0.000m!)
    parts.append(add_prim("cyl", "ZTr_CenterHandleBar", brass, loc=(0.0, 0.0, 0.056), rot_deg=(0, 90, 0), radius=0.022, depth=0.33, vertices=12))
    # Tiny glowing spark crystal pommel under the central yoke arch
    parts.append(add_prim("sphere", "ZTr_CenterSparkBead", cyan_spark, loc=(0.0, 0.0, 0.305), radius=0.028, segments=10, ring_count=6))

    trolley_obj = join_parts(parts, "ZiplineTrolleyBody", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [trolley_obj],
        "ghibli_zipline_trolley.glb",
        "GhibliZiplineTrolley_AO",
        ao_size=512,
        dist=0.30,
        expected_nodes=["ZiplineTrolleyBody"],
    )

    return {
        "file": "ghibli_zipline_trolley.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "cable_groove_local_y": 0.68,
        "handle_bar_local_y": 0.056,
        "recommended_hero_attach_local": [0.0, 1.27, 0.0],
    }


# ===========================================================================
# 3. ghibli_spirit_vault_gate.glb
#    Ancient Spirit Vault Gate (~5.2W x 4.6H x 3.2D, y=-0.3..4.6, facing +Z):
#    Ornate mossy Laputa-stone & brushed-gold temple facade, glowing sun-keyhole
#    crest, warm side lanterns, hollow walkable stone vestibule (0 blocking polys!)
#    AND TWO SEPARATE pivoted sliding door subnodes VaultDoorL & VaultDoorR
#    sliding +-1.35m along local X to open a 2.60m x 3.00m walkable doorway!
# ===========================================================================
def build_spirit_vault_gate():
    clear_scene()
    stone = gmat("VaultGate_LaputaStone", (0.58, 0.59, 0.54), roughness=0.82)
    stone_dk = gmat("VaultGate_AncientBasalt", (0.38, 0.40, 0.42), roughness=0.86)
    stone_lt = gmat("VaultGate_CarvedSandstone", (0.76, 0.73, 0.65), roughness=0.76)
    moss = gmat("VaultGate_TempleMoss", (0.26, 0.62, 0.30), roughness=0.76)
    gold = gmat("VaultGate_BrushedGold", (0.94, 0.75, 0.24), roughness=0.25, metallic=0.74)
    bronze = gmat("VaultGate_TempleBronze", (0.48, 0.34, 0.18), roughness=0.38, metallic=0.68)
    sun_glow = gmat("VaultGate_SunKeyholeGlow", (1.0, 0.86, 0.30), roughness=0.10, emission_srgb=(1.0, 0.80, 0.22), emission_strength=3.6)
    cyan_rune = gmat("VaultGate_LaputaRuneGlow", (0.18, 0.94, 0.86), roughness=0.10, emission_srgb=(0.16, 0.92, 0.84), emission_strength=3.2)
    lantern_glow = gmat("VaultGate_SideLanternGlow", (1.0, 0.88, 0.46), roughness=0.10, emission_srgb=(1.0, 0.82, 0.34), emission_strength=3.4)

    body_parts = []

    # 1. Grounded Mossy Laputa Stone Plinth & Interior Vestibule Floor (z = -0.30 .. 0.20m)
    body_parts.append(add_box("VG_BasePlinth", stone_dk, -2.62, 2.62, -1.60, 1.60, -0.30, 0.16, bevel_w=0.03))
    body_parts.append(add_box("VG_FloorPaving", stone_lt, -2.52, 2.52, -1.56, 1.54, 0.14, 0.20, bevel_w=0.01))
    # Subtle front entry threshold step (-Y_bl -> +Z_gd)
    body_parts.append(add_box("VG_EntryStep", stone_lt, -1.56, 1.56, -1.94, -1.58, -0.30, 0.10, bevel_w=0.02))
    # Brushed-gold inset floor threshold runner strip leading straight into the vault!
    body_parts.append(add_box("VG_FloorGoldLineL", gold, -1.26, -1.16, -1.56, 1.08, 0.185, 0.206, bevel_w=0.004))
    body_parts.append(add_box("VG_FloorGoldLineR", gold, 1.16, 1.26, -1.56, 1.08, 0.185, 0.206, bevel_w=0.004))
    # Low carved gold-rimmed treasure pedestal dais at back of hollow vestibule (Y_bl in [+0.22 .. +1.08], z = 0.20..0.34m)
    body_parts.append(add_box("VG_TreasureDais", stone, -1.35, 1.35, 0.22, 1.08, 0.19, 0.32, bevel_w=0.02))
    body_parts.append(add_box("VG_TreasureDaisTrim", gold, -1.38, 1.38, 0.20, 1.10, 0.29, 0.335, bevel_w=0.008))

    # 2. Hollow Walkable Stone Vestibule & Double-Walled Sliding Door Pockets!
    #    Doorway opening: X in [-1.30 .. +1.30] (2.60m W!), Z in [0.20 .. 3.20] (3.00m H!) -> 0 blocking polys!
    #    Sliding doors occupy Y_bl in [-1.33 .. -1.09], so Front Cheek is [-1.60 .. -1.36] and Rear Cheek is [-1.06 .. -0.82]!
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        x0 = -2.60 if sgn < 0 else 1.30
        x1 = -1.30 if sgn < 0 else 2.60
        xm = (x0 + x1) * 0.5
        # Front facade cheek + rear pocket wall (leaving a clean 0.30m internal pocket slot for VaultDoorL/R to slide into!)
        body_parts.append(add_box(f"VG_FrontCheek_{tag}", stone, x0, x1, -1.60, -1.36, 0.20, 3.65, bevel_w=0.025))
        body_parts.append(add_box(f"VG_RearPocket_{tag}", stone_dk, x0, x1, -1.06, -0.82, 0.20, 3.65, bevel_w=0.02))
        # Carved temple pilaster column with brushed-gold base & capital framing front facade
        body_parts.append(add_box(f"VG_PilasterShaft_{tag}", stone_lt, xm - 0.36, xm + 0.36, -1.72, -1.56, 0.42, 3.28, bevel_w=0.02))
        body_parts.append(add_box(f"VG_PilasterBase_{tag}", gold, xm - 0.42, xm + 0.42, -1.76, -1.54, 0.20, 0.46, bevel_w=0.015))
        body_parts.append(add_box(f"VG_PilasterCap_{tag}", gold, xm - 0.44, xm + 0.44, -1.78, -1.54, 3.24, 3.48, bevel_w=0.015))
        # Glowing cyan Laputa rune strip inlaid vertically down each front temple pilaster!
        body_parts.append(add_box(f"VG_PilasterRune_{tag}", cyan_rune, xm - 0.06, xm + 0.06, -1.745, -1.70, 0.72, 2.98, bevel_w=0.005))
        # Warm glowing temple side lanterns hanging from sculpted gold scroll brackets on front pillars!
        lx = sgn * 1.92
        body_parts.append(add_strut(f"VG_LanternArm_{tag}", gold, (lx, -1.66, 2.86), (lx, -2.02, 2.94), radius=0.036, vertices=8))
        body_parts.append(add_strut(f"VG_LanternBrace_{tag}", bronze, (lx, -1.66, 2.52), (lx, -1.94, 2.90), radius=0.026, vertices=8))
        body_parts.extend(add_hanging_lantern(f"VG_SideLantern_{tag}", gold, lantern_glow, lx, -2.00, 2.92, chain_len=0.16, radius=0.19, accent_mat=bronze))

    # Solid Left (-X) & Right (+X) Vestibule Side Walls (X in [-2.60..-2.14] and [+2.14..+2.60], Y in [-0.82..+1.60])
    body_parts.append(add_box("VG_SideWallL", stone, -2.60, -2.14, -0.82, 1.60, 0.20, 3.65, bevel_w=0.025))
    body_parts.append(add_box("VG_SideWallR", stone, 2.14, 2.60, -0.82, 1.60, 0.20, 3.65, bevel_w=0.025))
    # Solid Rear Stone Wall (Y in [+1.12..+1.60], leaving hollow interior Y in [-0.82..+1.12], X in [-2.14..+2.14]!)
    body_parts.append(add_box("VG_RearWall", stone, -2.60, 2.60, 1.12, 1.60, 0.20, 3.65, bevel_w=0.025))
    # Ornate glowing Laputa Spirit Medallion & gold arch inlaid flush on rear wall (Y >= 1.06m -> vestibule 100% clear!)
    body_parts.append(add_prim("torus", "VG_InteriorCrestRing", gold, loc=(0.0, 1.13, 2.05), rot_deg=(90, 0, 0), major_radius=0.68, minor_radius=0.055, major_segments=24, minor_segments=8))
    body_parts.append(add_prim("torus", "VG_InteriorRuneRing", cyan_rune, loc=(0.0, 1.12, 2.05), rot_deg=(90, 0, 0), major_radius=0.50, minor_radius=0.032, major_segments=24, minor_segments=6))
    body_parts.append(add_octa_crystal("VG_InteriorCenterGem", sun_glow, (0.0, 1.12, 2.05), 0.22, 0.055, 0.30, sides=6))

    # 3. Massive Stepped Mossy Laputa Stone Lintel, Ceiling & Ornate Sun-Crest Pediment (Z_bl = 3.20 .. 4.60m!)
    body_parts.append(add_box("VG_DoorLintel", stone_dk, -2.64, 2.64, -1.66, 1.64, 3.20, 3.68, bevel_w=0.03))
    body_parts.append(add_box("VG_FriezeGoldBand", gold, -2.68, 2.68, -1.72, 1.68, 3.52, 3.74, bevel_w=0.015))
    body_parts.append(add_box("VG_CorniceSlab", stone_lt, -2.74, 2.74, -1.78, 1.74, 3.72, 4.02, bevel_w=0.03))
    body_parts.append(add_box("VG_UpperTempleRoof", stone, -2.35, 2.35, -1.42, 1.44, 4.00, 4.38, bevel_w=0.03))
    # Prominent Laputa Sun-Crest Emblem crowning the front pediment (peaking cleanly at z = 4.60m!)
    body_parts.append(add_box("VG_PedimentPlinth", stone_lt, -1.25, 1.25, -1.76, -1.24, 3.98, 4.42, bevel_w=0.02))
    body_parts.append(add_prim("torus", "VG_PedimentSunRing", gold, loc=(0.0, -1.76, 4.24), rot_deg=(90, 0, 0), major_radius=0.30, minor_radius=0.055, major_segments=22, minor_segments=8))
    body_parts.append(add_prim("sphere", "VG_PedimentSunOrb", sun_glow, loc=(0.0, -1.78, 4.24), scale=(0.20, 0.10, 0.20), segments=14, ring_count=8))
    for ri in range(7):
        ra = math.radians(-75.0 + ri * 25.0)
        body_parts.append(add_prim(
            "cone", f"VG_PedimentRay_{ri}", gold,
            loc=(math.sin(ra) * 0.44, -1.76, 4.24 + math.cos(ra) * 0.36),
            rot_deg=(0, math.degrees(ra), 0),
            radius1=0.055, radius2=0.012, depth=0.22, vertices=8,
        ))
    # Interior warm ceiling recessed lantern dome tucked flush at z = 3.18m (bottom at 3.10m -> clear of walk height!)
    body_parts.append(add_prim("sphere", "VG_CeilingGlowOrb", lantern_glow, loc=(0.0, 0.10, 3.18), scale=(0.24, 0.24, 0.08), segments=12, ring_count=6))

    # Lush emerald Laputa temple moss tufts & hanging vines along cornice & base corners
    for mi, (mx, my, mz, msc) in enumerate([
        (-2.45, -1.68, 3.92, (0.48, 0.32, 0.24)),
        (-1.45, -1.72, 4.02, (0.38, 0.28, 0.18)),
        (1.65, -1.70, 3.98, (0.42, 0.30, 0.22)),
        (2.42, -1.66, 3.88, (0.46, 0.32, 0.24)),
        (-2.55, 1.40, 3.94, (0.50, 0.42, 0.26)),
        (2.50, 1.35, 3.92, (0.48, 0.40, 0.24)),
        (-2.58, -1.52, 0.28, (0.36, 0.32, 0.18)),
        (2.58, -1.50, 0.28, (0.36, 0.32, 0.18)),
    ]):
        body_parts.append(add_soft_puff(f"VG_Moss_{mi}", moss, (mx, my, mz), scale=msc, seed=5730 + mi, wob=0.14))

    body_obj = join_parts(body_parts, "SpiritVaultGateBody", pivot=(0.0, 0.0, 0.0))

    # 4. TWO SEPARATE Pivoted Sliding Door Subnodes: VaultDoorL & VaultDoorR!
    #    Closed span: X in [-1.30 .. +1.30], Y_bl in [-1.33 .. -1.09], Z_bl in [0.205 .. 3.195].
    #    When unlocked, VaultDoorL slides -1.35m along X and VaultDoorR slides +1.35m along X into the pockets!
    def build_vault_door_half(node_name, is_left):
        sgn = -1.0 if is_left else 1.0
        x0 = -1.30 if is_left else 0.006
        x1 = -0.006 if is_left else 1.30
        xm = (x0 + x1) * 0.5
        piv = (sgn * 0.65, -1.21, 1.70)
        dp = [
            # Heavy carved Laputa temple stone door leaf
            add_box(f"{node_name}_Slab", stone, x0, x1, -1.32, -1.10, 0.21, 3.19, bevel_w=0.02),
            # Recessed dark basalt inner panel & gleaming brushed-gold outer border trim
            add_box(f"{node_name}_Recess", stone_dk, x0 + 0.14, x1 - 0.14, -1.34, -1.08, 0.42, 2.98, bevel_w=0.012),
            add_box(f"{node_name}_GoldTop", gold, x0 + 0.02, x1 - 0.02, -1.35, -1.07, 3.04, 3.18, bevel_w=0.01),
            add_box(f"{node_name}_GoldBot", gold, x0 + 0.02, x1 - 0.02, -1.35, -1.07, 0.22, 0.36, bevel_w=0.01),
            add_box(f"{node_name}_GoldOuter", gold, (x0 + 0.02) if is_left else (x1 - 0.14), (x0 + 0.14) if is_left else (x1 - 0.02), -1.35, -1.07, 0.34, 3.06, bevel_w=0.01),
            add_box(f"{node_name}_GoldSeam", gold, (-0.10 if is_left else 0.008), (-0.008 if is_left else 0.10), -1.355, -1.065, 0.34, 3.06, bevel_w=0.008),
            # Horizontal bronze interlocking seal bars
            add_box(f"{node_name}_BarLo", bronze, x0 + 0.08, x1 - 0.04, -1.36, -1.26, 0.88, 1.04, bevel_w=0.01),
            add_box(f"{node_name}_BarHi", bronze, x0 + 0.08, x1 - 0.04, -1.36, -1.26, 2.38, 2.54, bevel_w=0.01),
        ]
        # Glowing Split Sun-Keyhole Crest right across the center seam (centered at X=0, Z=1.72m)!
        n_arc = 7
        for ai in range(n_arc):
            a_start = math.pi * 0.5 if is_left else -math.pi * 0.5
            a0 = a_start + math.pi * (ai / float(n_arc))
            a1 = a_start + math.pi * ((ai + 1) / float(n_arc))
            am = (a0 + a1) * 0.5
            r_sun = 0.50
            px = math.cos(am) * r_sun
            pz = 1.72 + math.sin(am) * r_sun
            dp.append(add_prim("cube", f"{node_name}_SunArc_{ai}", gold, loc=(px, -1.365, pz), rot_deg=(0, -math.degrees(am), 0), scale=(0.11, 0.06, 0.24), bevel_w=0.01))
            rx = math.cos(am) * (r_sun + 0.16)
            rz = 1.72 + math.sin(am) * (r_sun + 0.16)
            dp.append(add_prim("cone", f"{node_name}_SunRay_{ai}", sun_glow, loc=(rx, -1.375, rz), rot_deg=(0, 90.0 - math.degrees(am), 0), radius1=0.048, radius2=0.008, depth=0.18, vertices=6))
        # Tight seamless split Sun-Keyhole Core
        dp.append(add_box(f"{node_name}_KeyholeDisc", sun_glow, (-0.19 if is_left else 0.008), (-0.008 if is_left else 0.19), -1.375, -1.31, 1.64, 1.98, bevel_w=0.02))
        dp.append(add_box(f"{node_name}_KeyholeSlot", cyan_rune, (-0.11 if is_left else 0.008), (-0.008 if is_left else 0.11), -1.385, -1.31, 1.32, 1.68, bevel_w=0.015))
        dp.append(add_box(f"{node_name}_KeyholeCore", cyan_rune, (-0.095 if is_left else 0.008), (-0.008 if is_left else 0.095), -1.39, -1.31, 1.72, 1.90, bevel_w=0.015))
        return join_parts(dp, node_name, pivot=piv), piv

    door_l, piv_l = build_vault_door_half("VaultDoorL", True)
    door_r, piv_r = build_vault_door_half("VaultDoorR", False)

    openings = [
        ("VaultDoorway_2.6x3.0m", -1.28, 1.28, -1.70, -0.82, 0.22, 3.18),
        ("VaultHollowVestibule", -2.05, 2.05, -0.78, 1.00, 0.36, 3.05),
    ]
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [body_obj, door_l, door_r],
        "ghibli_spirit_vault_gate.glb",
        "GhibliSpiritVaultGate_AO",
        ao_size=1024,
        dist=0.65,
        openings=openings,
        clear_check_objs=[body_obj],  # Assert 0 blocking polys inside doorway & vestibule once doors open!
        expected_nodes=["SpiritVaultGateBody", "VaultDoorL", "VaultDoorR"],
    )

    return {
        "file": "ghibli_spirit_vault_gate.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "facing_gd": "+Z",
        "door_subnodes": {
            "VaultDoorL": {"pivot_gd": bl_pt_to_gd(*piv_l), "open_slide_delta_gd": [-1.35, 0.0, 0.0]},
            "VaultDoorR": {"pivot_gd": bl_pt_to_gd(*piv_r), "open_slide_delta_gd": [1.35, 0.0, 0.0]},
        },
        "doorway_clear_size_gd": [2.60, 3.00],
        "floor_box": bl_box_to_gd(-2.62, 2.62, -1.60, 1.60, -0.30, 0.20),
        "entry_ramp": {"start": bl_pt_to_gd(0.0, -2.00, 0.0), "end": bl_pt_to_gd(0.0, -1.55, 0.20), "width": 2.60},
        "solid_wall_boxes": [
            {"name": "front_pier_left", **bl_box_to_gd(-2.60, -1.30, -1.60, -0.82, 0.20, 3.65)},
            {"name": "front_pier_right", **bl_box_to_gd(1.30, 2.60, -1.60, -0.82, 0.20, 3.65)},
            {"name": "side_wall_left", **bl_box_to_gd(-2.60, -2.14, -0.82, 1.60, 0.20, 3.65)},
            {"name": "side_wall_right", **bl_box_to_gd(2.14, 2.60, -0.82, 1.60, 0.20, 3.65)},
            {"name": "rear_wall", **bl_box_to_gd(-2.60, 2.60, 1.12, 1.60, 0.20, 3.65)},
            {"name": "roof_lintel", **bl_box_to_gd(-2.74, 2.74, -1.78, 1.74, 3.20, 4.60)},
        ],
        "door_blocker_box": bl_box_to_gd(-1.30, 1.30, -1.36, -1.06, 0.20, 3.20),
        "treasure_room_center_local": bl_pt_to_gd(0.0, 0.58, 0.34),
        "light_local": bl_pt_to_gd(0.0, 0.0, 2.60),
    }


# ===========================================================================
# 4. ghibli_golden_vault_key.glb
#    Glowing Golden Spirit Vault Key (~0.95m tall, centered neatly on origin):
#    Chunky adorable Studio Ghibli ornate brass-and-gold sun-emblem key with
#    glowing emerald-cyan heart gem!
# ===========================================================================
def build_golden_vault_key():
    clear_scene()
    gold = gmat("VaultKey_SunGold", (0.98, 0.79, 0.22), roughness=0.20, metallic=0.74, coat=0.25)
    brass = gmat("VaultKey_BurnishedBrass", (0.84, 0.58, 0.16), roughness=0.30, metallic=0.70)
    sun_rim = gmat("VaultKey_SunGlowRim", (1.0, 0.90, 0.42), roughness=0.14, emission_srgb=(1.0, 0.84, 0.28), emission_strength=1.45)
    heart_gem = gmat("VaultKey_EmeraldCyanHeartGlow", (0.14, 0.96, 0.78), roughness=0.08, metallic=0.10, coat=0.50, emission_srgb=(0.12, 0.96, 0.78), emission_strength=3.6)

    parts = []

    # 1. Chunky Ornate Sun-Emblem Key Bow centered at Z_bl = +0.205m (top sun ray tip strictly at Z_bl = +0.475m!)
    cz = 0.205
    parts.extend([
        add_prim("torus", "VK_SunBowOuter", gold, loc=(0.0, 0.0, cz), rot_deg=(90, 0, 0), major_radius=0.195, minor_radius=0.044, major_segments=32, minor_segments=12),
        add_prim("torus", "VK_SunBowInner", brass, loc=(0.0, 0.0, cz), rot_deg=(90, 0, 0), major_radius=0.142, minor_radius=0.022, major_segments=28, minor_segments=10),
        add_prim("torus", "VK_SunGlowFiligree", sun_rim, loc=(0.0, 0.0, cz), rot_deg=(90, 0, 0), major_radius=0.170, minor_radius=0.014, major_segments=28, minor_segments=8),
    ])
    # 8 Chunky sculpted golden sun-rays radiating symmetrically around the key bow!
    for ri in range(8):
        ang = ri * math.tau / 8.0
        # Top ray at pi/2 peaks strictly at cz + 0.270 = +0.475m!
        is_cardinal = (ri % 2 == 0)
        ray_h = 0.115 if is_cardinal else 0.082
        r_mid = 0.220 + ray_h * 0.42
        rx = math.cos(ang) * r_mid
        rz = cz + math.sin(ang) * r_mid
        parts.append(add_prim(
            "cone", f"VK_SunRay_{ri}", gold if is_cardinal else sun_rim,
            loc=(rx, 0.0, rz),
            rot_deg=(0.0, 90.0 - math.degrees(ang), 0.0),
            radius1=0.042 if is_cardinal else 0.032,
            radius2=0.008,
            depth=ray_h,
            vertices=8,
        ))

    # 2. Glowing Emerald-Cyan Faceted Heart Gem nestled at the center of the Sun Bow (visible front & back!)
    parts.extend([
        # Sculpted plump heart: twin upper crystal lobes + faceted lower heart point
        add_prim("sphere", "VK_HeartLobeL", heart_gem, loc=(-0.044, 0.0, cz + 0.034), scale=(0.056, 0.048, 0.058), segments=14, ring_count=10),
        add_prim("sphere", "VK_HeartLobeR", heart_gem, loc=(0.044, 0.0, cz + 0.034), scale=(0.056, 0.048, 0.058), segments=14, ring_count=10),
        add_prim("cone", "VK_HeartPoint", heart_gem, loc=(0.0, 0.0, cz - 0.042), rot_deg=(180, 0, 0), scale=(1.18, 0.78, 1.0), radius1=0.084, radius2=0.008, depth=0.125, vertices=8),
        # Golden heart prongs clasping the gem cleanly to the sun ring
        add_strut("VK_HeartProngL", gold, (-0.145, 0.0, cz + 0.02), (-0.075, 0.0, cz + 0.02), radius=0.018, vertices=8),
        add_strut("VK_HeartProngR", gold, (0.145, 0.0, cz + 0.02), (0.075, 0.0, cz + 0.02), radius=0.018, vertices=8),
        add_strut("VK_HeartProngB", gold, (0.0, 0.0, cz - 0.145), (0.0, 0.0, cz - 0.085), radius=0.020, vertices=8),
    ])

    # 3. Fluted Chunky Brushed-Gold Shaft & Decorative Cross-Collar (Z_bl = -0.475 .. +0.02m!)
    parts.extend([
        add_prim("cyl", "VK_ShaftBarrel", gold, loc=(0.0, 0.0, -0.215), radius=0.048, depth=0.47, vertices=16),
        add_prim("torus", "VK_CollarTop", brass, loc=(0.0, 0.0, 0.005), major_radius=0.068, minor_radius=0.024, major_segments=20, minor_segments=8),
        add_prim("torus", "VK_CollarMid", gold, loc=(0.0, 0.0, -0.058), major_radius=0.058, minor_radius=0.018, major_segments=18, minor_segments=8),
        # Cute mini winged gold scroll ears flanking top of shaft
        add_prim("sphere", "VK_ShaftWingL", brass, loc=(-0.092, 0.0, -0.015), rot_deg=(0, -24, 0), scale=(0.058, 0.026, 0.032), segments=12, ring_count=8),
        add_prim("sphere", "VK_ShaftWingR", brass, loc=(0.092, 0.0, -0.015), rot_deg=(0, 24, 0), scale=(0.058, 0.026, 0.032), segments=12, ring_count=8),
        # Rounded pommel tip strictly hitting Z_bl = -0.475m!
        add_prim("sphere", "VK_PommelTip", gold, loc=(0.0, 0.0, -0.435), radius=0.040, segments=14, ring_count=10),
        add_prim("torus", "VK_PommelRing", brass, loc=(0.0, 0.0, -0.410), major_radius=0.054, minor_radius=0.016, major_segments=18, minor_segments=8),
    ])

    # 4. Chunky Ornate Laputa Rune Key Bit (Teeth along +X, Z_bl = -0.41 .. -0.14m!)
    parts.extend([
        add_box("VK_BitSpine", gold, 0.035, 0.245, -0.032, 0.032, -0.395, -0.325, bevel_w=0.012),
        add_box("VK_BitToothTop", gold, 0.035, 0.215, -0.030, 0.030, -0.220, -0.150, bevel_w=0.012),
        add_box("VK_BitToothMid", brass, 0.035, 0.175, -0.028, 0.028, -0.305, -0.245, bevel_w=0.010),
        add_box("VK_BitEndBar", gold, 0.190, 0.255, -0.034, 0.034, -0.395, -0.150, bevel_w=0.012),
        # Glowing emerald-cyan rune bar inlaid into the ornate key bit!
        add_box("VK_BitRuneGlow", heart_gem, 0.210, 0.264, -0.020, 0.020, -0.355, -0.190, bevel_w=0.006),
    ])

    key_obj = join_parts(parts, "GoldenVaultKey", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [key_obj],
        "ghibli_golden_vault_key.glb",
        "GhibliGoldenVaultKey_AO",
        ao_size=512,
        dist=0.30,
        expected_nodes=["GoldenVaultKey"],
    )

    return {
        "file": "ghibli_golden_vault_key.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
    }


# ===========================================================================
# 5. ghibli_enterable_kodama_treehouse.glb
#    Enterable Building #14: Ancient Kodama Cedar Treehouse (~9.2W x 8.2H x 8.4D,
#    rooted y=-0.6..8.2, facing +Z): warm mossy ancient cedar trunk & timber cabin,
#    open Front +Z arched doorway (2.50x2.85m, 0 blocking polys!), wrap-around
#    wooden lookout balcony (deck_y=3.65m) via gentle exterior timber stair (29.6 deg),
#    glowing paper lanterns & 4 smiling mini Kodama forest spirits perched on eaves!
# ===========================================================================
def build_enterable_kodama_treehouse():
    clear_scene()
    cedar_bark = gmat("KodamaTH_AncientCedarBark", (0.40, 0.25, 0.14), roughness=0.78)
    timber_warm = gmat("KodamaTH_WarmCabinTimber", (0.60, 0.38, 0.20), roughness=0.64)
    plank_floor = gmat("KodamaTH_HoneyCedarPlank", (0.72, 0.50, 0.28), roughness=0.60)
    plaster_cream = gmat("KodamaTH_SunlitPlaster", (0.95, 0.91, 0.80), roughness=0.68)
    shingle_moss = gmat("KodamaTH_ForestShingle", (0.24, 0.46, 0.32), roughness=0.62)
    moss = gmat("KodamaTH_VelvetMoss", (0.26, 0.64, 0.28), roughness=0.76)
    foliage_dk = gmat("KodamaTH_CedarFoliageDark", (0.16, 0.48, 0.22), roughness=0.68)
    foliage_lt = gmat("KodamaTH_CedarFoliageSun", (0.34, 0.72, 0.28), roughness=0.64)
    stone = gmat("KodamaTH_RootStone", (0.54, 0.54, 0.48), roughness=0.84)
    brass = gmat("KodamaTH_LanternBrass", (0.94, 0.76, 0.26), roughness=0.24, metallic=0.74)
    mush_red = gmat("KodamaTH_MushroomRed", (0.86, 0.24, 0.20), roughness=0.52)
    lantern_glow = gmat("KodamaTH_PaperLanternGlow", (1.0, 0.88, 0.48), roughness=0.12, emission_srgb=(1.0, 0.82, 0.34), emission_strength=3.0)
    win_glow = gmat("KodamaTH_WindowAmberGlow", (1.0, 0.86, 0.42), roughness=0.12, emission_srgb=(1.0, 0.80, 0.30), emission_strength=2.6)
    kodama_ivory = gmat("KodamaTH_KodamaIvory", (0.97, 0.98, 0.93), roughness=0.40, emission_srgb=(0.84, 0.98, 0.90), emission_strength=0.48)
    kodama_ink = gmat("KodamaTH_KodamaInk", (0.08, 0.10, 0.10), roughness=0.28)

    parts = []

    # 1. Grounded Mossy Stone & Ancient Cedar Buttress Root Plinth (z = -0.60 .. 0.35m)
    parts.append(add_box("KT_BaseStonePlinth", stone, -3.55, 3.55, -3.50, 3.50, -0.60, 0.26, bevel_w=0.04))
    parts.append(add_box("KT_InteriorPlankFloor", plank_floor, -3.12, 3.12, -3.12, 3.12, 0.24, 0.35, bevel_w=0.012))
    # Front (+Z_gd / -Y_bl) Entry Stone & Log Step
    parts.append(add_box("KT_FrontEntryStep", stone, -1.55, 1.55, -4.18, -3.48, -0.60, 0.18, bevel_w=0.025))

    # Gnarled ancient cedar buttress roots flaring organically at the 4 corners (100% clear of front doorway & East stair!)
    root_cfgs = [
        ("FL", [(-2.90, -2.90, 2.20), (-3.25, -3.35, 0.85), (-3.85, -3.70, -0.45)], [0.46, 0.40, 0.28]),
        ("FR", [(2.85, -2.90, 2.10), (3.08, -3.42, 0.80), (3.18, -3.88, -0.45)], [0.42, 0.36, 0.26]),
        ("BL", [(-2.90, 2.90, 2.40), (-3.40, 3.40, 0.95), (-4.05, 3.85, -0.45)], [0.48, 0.42, 0.30]),
        ("BR", [(2.85, 2.95, 2.25), (3.00, 3.55, 0.90), (2.95, 3.95, -0.45)], [0.42, 0.35, 0.25]),
    ]
    for rname, rpts, rrads in root_cfgs:
        parts.append(add_loft_tube(f"KT_ButtressRoot_{rname}", cedar_bark, rpts, rrads, n_seg=10, flute_amp=0.08, flute_freq=5))

    # Velvety forest moss cushions tucked around roots & plinth edges
    for mi, (mx, my, mz, msc) in enumerate([
        (-3.65, -3.25, 0.24, (0.55, 0.46, 0.24)),
        (-3.55, -0.80, 0.24, (0.48, 0.54, 0.22)),
        (-3.60, 2.95, 0.26, (0.58, 0.50, 0.26)),
        (2.35, -3.55, 0.22, (0.44, 0.38, 0.20)),
        (-2.25, -3.55, 0.22, (0.44, 0.38, 0.20)),
    ]):
        parts.append(add_soft_puff(f"KT_BaseMoss_{mi}", moss, (mx, my, mz), scale=msc, seed=5750 + mi, wob=0.14))

    # 2. Hollow Ancient Cedar Trunk Ground-Floor Cabin (X in [-3.05..+3.05], Y in [-3.05..+3.05], z = 0.35 .. 3.45m)
    #    Open Front (-Y_bl -> +Z_gd) Arched Doorway: X in [-1.25 .. +1.25] (2.50m W!), Z in [0.35 .. 3.20] (2.85m H!)
    #    Wall thickness = 0.45m -> spacious hollow interior [-2.60..+2.60] x [-2.60..+2.60]!
    parts.append(add_box("KT_WallFrontL", cedar_bark, -3.05, -1.25, -3.05, -2.60, 0.35, 3.45, bevel_w=0.025))
    parts.append(add_box("KT_WallFrontR", cedar_bark, 1.25, 3.05, -3.05, -2.60, 0.35, 3.45, bevel_w=0.025))
    parts.append(add_box("KT_WallFrontLintel", timber_warm, -1.35, 1.35, -3.05, -2.60, 3.20, 3.45, bevel_w=0.02))
    # Warm timber doorway jamb posts & curved mossy cedar arch molding strictly >= z=3.20m!
    parts.append(add_prim("cyl", "KT_DoorJambL", timber_warm, loc=(-1.34, -2.92, 1.78), radius=0.14, depth=2.86, vertices=12))
    parts.append(add_prim("cyl", "KT_DoorJambR", timber_warm, loc=(1.34, -2.92, 1.78), radius=0.14, depth=2.86, vertices=12))
    parts.extend(add_arch_stone_ring("KT_FrontCedarArch", timber_warm, 0.0, -2.94, 3.20, 1.28, 0.40, arch_h=0.40, axis="Y", n_seg=8))
    # Twin warm paper lanterns hanging outside Front doorway jambs!
    for sgn in (-1.0, 1.0):
        parts.append(add_strut(f"KT_EntryLanternArm_{int(sgn)}", cedar_bark, (sgn * 1.44, -3.05, 3.08), (sgn * 1.72, -3.38, 3.12), radius=0.032, vertices=8))
        parts.extend(add_hanging_lantern(f"KT_EntryLantern_{int(sgn)}", brass, lantern_glow, sgn * 1.70, -3.36, 3.10, chain_len=0.16, radius=0.17, accent_mat=cedar_bark))

    # Solid Left (-X), Right (+X), Rear (+Y_bl) mossy cedar trunk walls + organic vertical cedar bark ridges!
    parts.append(add_box("KT_WallLeft", cedar_bark, -3.05, -2.60, -3.05, 3.05, 0.35, 3.45, bevel_w=0.025))
    parts.append(add_box("KT_WallRight", cedar_bark, 2.60, 3.05, -3.05, 3.05, 0.35, 3.45, bevel_w=0.025))
    parts.append(add_box("KT_WallRear", cedar_bark, -3.05, 3.05, 2.60, 3.05, 0.35, 3.45, bevel_w=0.025))
    # Sculpted gnarled vertical cedar bark ribs & moss drapes wrapping the lower tree trunk exterior!
    for rib_x in (-2.42, -1.86, 1.86, 2.42):
        parts.append(add_prim("cyl", f"KT_BarkRibF_{rib_x:.1f}", timber_warm, loc=(rib_x, -3.06, 1.88), radius=0.14, depth=3.02, vertices=8))
    for rib_y in (-2.10, -1.10, 1.10, 2.10):
        parts.append(add_prim("cyl", f"KT_BarkRibL_{rib_y:.1f}", timber_warm, loc=(-3.06, rib_y, 1.88), radius=0.15, depth=3.02, vertices=8))
        parts.append(add_prim("cyl", f"KT_BarkRibR_{rib_y:.1f}", timber_warm, loc=(3.06, rib_y, 1.88), radius=0.13, depth=3.02, vertices=8))
    for rib_x in (-2.10, -1.05, 1.05, 2.10):
        parts.append(add_prim("cyl", f"KT_BarkRibB_{rib_x:.1f}", timber_warm, loc=(rib_x, 3.06, 1.88), radius=0.15, depth=3.02, vertices=8))
    for mv_i, (mvx, mvy, mvz, mvsc) in enumerate([
        (-2.20, -3.12, 3.22, (0.58, 0.16, 0.24)),
        (2.20, -3.12, 3.20, (0.54, 0.16, 0.22)),
        (-3.12, -1.55, 3.22, (0.18, 0.62, 0.26)),
        (-3.12, 1.65, 3.18, (0.18, 0.58, 0.24)),
    ]):
        parts.append(add_soft_puff(f"KT_TrunkMossDrape_{mv_i}", moss, (mvx, mvy, mvz), scale=mvsc, seed=5755 + mv_i, wob=0.14))
    # Warm sunlit plaster inset panels + round glowing Ghibli cabin windows on Left & Rear walls
    for wname, wx, wy, rdeg in [("Left", -3.08, 0.0, (0, 90, 0)), ("Rear", 0.0, 3.08, (90, 0, 0))]:
        parts.append(add_prim("torus", f"KT_WinFrame_{wname}", timber_warm, loc=(wx, wy, 1.88), rot_deg=rdeg, major_radius=0.52, minor_radius=0.08, major_segments=20, minor_segments=8))
        parts.append(add_prim("cyl", f"KT_WinGlass_{wname}", win_glow, loc=(wx, wy, 1.88), rot_deg=rdeg, radius=0.48, depth=0.10, vertices=18))

    # Cozy Ground-Floor Interior Details (tucked tightly against rear & side walls -> wide open center for Gold Chest!)
    parts.append(add_box("KT_IntTeaShelf", timber_warm, -1.65, 1.65, 1.98, 2.58, 0.35, 1.24, bevel_w=0.02))
    parts.append(add_prim("cyl", "KT_IntTeaPot", brass, loc=(0.85, 2.26, 1.38), radius=0.14, depth=0.26, vertices=12))
    parts.append(add_prim("sphere", "KT_IntHearthOrb", lantern_glow, loc=(-1.05, 2.26, 1.44), radius=0.16, segments=12, ring_count=8))
    # Cute Ghibli red-cap mushroom stools along Left & Right inner walls!
    for mi, (mx, my) in enumerate([(-2.08, -0.85), (-2.08, 0.65), (2.08, 0.45)]):
        parts.append(add_prim("cyl", f"KT_MushStem_{mi}", plaster_cream, loc=(mx, my, 0.56), radius=0.15, depth=0.42, vertices=12))
        parts.append(add_prim("sphere", f"KT_MushCap_{mi}", mush_red, loc=(mx, my, 0.80), scale=(0.30, 0.30, 0.14), segments=14, ring_count=8))
    # Hanging paper lantern suspended from interior ceiling center (bottom at z=2.92m -> completely clear of players!)
    parts.extend(add_hanging_lantern("KT_InteriorLantern", brass, lantern_glow, 0.0, 0.0, 3.40, chain_len=0.14, radius=0.17, accent_mat=cedar_bark))

    # 3. Wrap-Around Wooden Lookout Balcony Deck at strictly deck_y = 3.65m (Z_bl = 3.35 .. 3.65m)!
    #    Wraps Front (-4.20..-3.05), West (-4.25..-3.05), Rear (+3.05..+4.10) + East Arrival Apron (3.05..4.45, -4.20..-3.30)!
    parts.append(add_box("KT_MainBalconyDeck", plank_floor, -4.25, 3.12, -4.20, 4.10, 3.35, 3.65, bevel_w=0.025))
    parts.append(add_box("KT_EastArrivalDeck", plank_floor, 3.05, 4.45, -4.20, -3.30, 3.35, 3.65, bevel_w=0.025))
    # Heavy cedar log trim rim & gnarled branch corbel knee-braces supporting the overhanging wrap-around balcony!
    for bx, by0, by1 in [(-3.95, -3.05, -4.05), (-1.80, -3.05, -4.05), (1.80, -3.05, -4.05), (3.85, -3.05, -4.05)]:
        parts.append(add_strut(f"KT_FrontCorbel_{bx:.1f}", cedar_bark, (bx * 0.76, by0, 2.55), (bx, by1, 3.38), radius=0.085, vertices=8))
    for by in (-2.20, 0.0, 2.20):
        parts.append(add_strut(f"KT_WestCorbel_{by:.1f}", cedar_bark, (-3.05, by, 2.55), (-4.12, by, 3.38), radius=0.085, vertices=8))
    for bx in (-2.20, 0.0, 2.20):
        parts.append(add_strut(f"KT_RearCorbel_{bx:.1f}", cedar_bark, (bx, 3.05, 2.55), (bx, 3.98, 3.38), radius=0.085, vertices=8))
    # Support post under East top stair arrival landing
    parts.append(add_prim("cyl", "KT_EastDeckPost", cedar_bark, loc=(4.26, -3.98, 1.40), radius=0.14, depth=4.00, vertices=10))

    # Wrap-around rustic cedar balcony railings (leaving East stair arrival opening X in [3.08..4.40] at Y = -3.32 OPEN!)
    parts.extend(add_railing_span("KT_BalcRailFront", timber_warm, (-4.18, -4.12), (4.38, -4.12), 3.65, height=0.92, post_step=1.20, finial_mat=brass))
    parts.extend(add_railing_span("KT_BalcRailWest", timber_warm, (-4.18, -4.12), (-4.18, 4.02), 3.65, height=0.92, post_step=1.25, finial_mat=brass))
    parts.extend(add_railing_span("KT_BalcRailRear", timber_warm, (-4.18, 4.02), (3.04, 4.02), 3.65, height=0.92, post_step=1.20, finial_mat=brass))
    parts.extend(add_railing_span("KT_BalcRailEastBack", timber_warm, (3.04, 4.02), (3.04, -3.32), 3.65, height=0.92, post_step=1.20))
    parts.extend(add_railing_span("KT_BalcRailEastArr", timber_warm, (4.38, -4.12), (4.38, -3.32), 3.65, height=0.92, post_step=0.80, finial_mat=brass))

    # Glowing paper balcony corner lantern posts!
    for ltag, lx, ly in [("FL", -4.18, -4.12), ("FR", 4.38, -4.12), ("BL", -4.18, 4.02)]:
        parts.append(add_prim("cyl", f"KT_DeckLampPole_{ltag}", cedar_bark, loc=(lx, ly, 4.92), radius=0.055, depth=0.72, vertices=8))
        parts.append(add_prim("sphere", f"KT_DeckLampOrb_{ltag}", lantern_glow, loc=(lx, ly, 5.40), scale=(0.17, 0.17, 0.20), segments=12, ring_count=8))
        parts.append(add_prim("cone", f"KT_DeckLampCap_{ltag}", shingle_moss, loc=(lx, ly, 5.62), radius1=0.25, radius2=0.03, depth=0.14, vertices=8))

    # 4. Gentle Exterior Timber Staircase along East (+X) Flank (exact slope = 29.6 deg <= 31 deg!)
    #    Foot pad: X in [3.10..4.45], Y_bl in [+2.45..+3.35], top z = 0.35m + ground step Y_bl in [+3.35..+4.05]!
    parts.append(add_box("KT_StairFootPad", plank_floor, 3.10, 4.45, 2.45, 3.35, -0.60, 0.35, bevel_w=0.02))
    parts.append(add_box("KT_StairFootStep", stone, 3.10, 4.45, 3.35, 4.05, -0.60, 0.18, bevel_w=0.02))
    #    Single continuous 1.35m-wide gentle cedar plank staircase: (3.775, +2.45, 0.35) -> (3.775, -3.35, 3.65)!
    parts.extend(add_stair_flight_3d(
        "KT_EastTimberStair", plank_floor, timber_warm,
        (3.775, 2.45, 0.35), (3.775, -3.35, 3.65),
        1.35, 14, rail_side=-1.0, slab_thick=0.32, finial_mat=brass,
    ))
    # Sturdy cedar timber support posts underneath the exterior staircase
    for pi, (py, pz_top) in enumerate([(1.00, 1.05), (-0.50, 1.90), (-2.00, 2.75)]):
        parts.append(add_prim("cyl", f"KT_StairSupport_{pi}", cedar_bark, loc=(4.26, py, (pz_top - 0.60) * 0.5), radius=0.11, depth=pz_top + 0.60, vertices=8))

    # 5. Upper Treehouse Loft Cabin, Flared Forest-Shingle Roof & Lush Ancient Cedar Crown (z = 3.65 .. 8.20m!)
    parts.append(add_box("KT_UpperLoftBody", plaster_cream, -2.18, 2.18, -2.10, 2.10, 3.65, 5.75, bevel_w=0.03))
    # Corner cedar half-timber framing posts & cross-beams on upper loft
    for sx in (-2.16, 2.16):
        for sy in (-2.08, 2.08):
            parts.append(add_prim("cyl", f"KT_LoftPost_{sx:.0f}_{sy:.0f}", cedar_bark, loc=(sx, sy, 4.72), radius=0.14, depth=2.16, vertices=10))
    # Warm glowing loft windows on Front, Left, Right & Rear
    for wname, wx, wy, rdeg in [
        ("Front", 0.0, -2.14, (90, 0, 0)),
        ("Rear", 0.0, 2.14, (90, 0, 0)),
        ("Left", -2.22, 0.0, (0, 90, 0)),
        ("Right", 2.22, 0.0, (0, 90, 0)),
    ]:
        parts.append(add_prim("torus", f"KT_LoftWinRim_{wname}", timber_warm, loc=(wx, wy, 4.72), rot_deg=rdeg, major_radius=0.46, minor_radius=0.075, major_segments=18, minor_segments=8))
        parts.append(add_prim("cyl", f"KT_LoftWinGlow_{wname}", win_glow, loc=(wx, wy, 4.72), rot_deg=rdeg, radius=0.42, depth=0.10, vertices=16))

    # Flared Studio Ghibli Mossy Shingle Gable Roof over upper treehouse loft (z = 5.50 .. 7.12m)
    def th_roof_fn(u, v):
        y = -2.85 + u * 5.70
        s = (v - 0.5) * 2.0
        x = s * 3.15
        t = abs(s)
        z = 5.58 + 1.48 * ((1.0 - t) ** 1.32) + 0.16 * (t ** 3.0)
        return (x, y, z)

    parts.append(add_grid("KT_ShingleRoof", shingle_moss, 12, 14, th_roof_fn, thickness=0.12))
    parts.append(add_prim("cyl", "KT_RoofRidgeLog", cedar_bark, loc=(0.0, 0.0, 7.08), rot_deg=(90, 0, 0), radius=0.12, depth=6.05, vertices=12))
    # Flush triangular cream-plaster gable walls strictly matching upper loft width [-2.18..+2.18] at Y = ±2.06 (ZERO sticking-out wings!)
    for gname, gy0, gy1 in [("Front", -2.14, -1.96), ("Rear", 1.96, 2.14)]:
        m_g = bpy.data.meshes.new(f"KT_Gable_{gname}_Mesh")
        o_g = bpy.data.objects.new(f"KT_Gable_{gname}", m_g)
        link_obj(o_g)
        bm_g = bmesh.new()
        v_f = [bm_g.verts.new((-2.16, gy0, 5.72)), bm_g.verts.new((2.16, gy0, 5.72)), bm_g.verts.new((0.0, gy0, 7.04))]
        v_b = [bm_g.verts.new((-2.16, gy1, 5.72)), bm_g.verts.new((2.16, gy1, 5.72)), bm_g.verts.new((0.0, gy1, 7.04))]
        bm_g.faces.new((v_f[0], v_f[1], v_f[2]))
        bm_g.faces.new((v_b[2], v_b[1], v_b[0]))
        for k in range(3):
            kn = (k + 1) % 3
            bm_g.faces.new((v_f[k], v_b[k], v_b[kn], v_f[kn]))
        bmesh.ops.recalc_face_normals(bm_g, faces=bm_g.faces)
        bm_g.to_mesh(m_g)
        bm_g.free()
        o_g.data.materials.append(plaster_cream)
        set_smooth(o_g, False)
        parts.append(o_g)
    # Front decorative cedar gable shelf beam & hanging paper spirit lanterns dangling from front roof eaves!
    parts.append(add_box("KT_FrontGableLedge", timber_warm, -2.26, 2.26, -2.36, -2.10, 5.66, 5.82, bevel_w=0.015))
    for sgn in (-1.0, 1.0):
        parts.extend(add_hanging_lantern(f"KT_EaveLantern_{int(sgn)}", brass, lantern_glow, sgn * 2.55, -2.65, 5.62, chain_len=0.20, radius=0.18, accent_mat=shingle_moss))

    # Ancient Gnarled Cedar Canopy Limbs & Lush Rounded Layered Emerald Cedar Foliage Crown peaking cleanly at z = 8.20m!
    canopy_branches = [
        ("NW", [(-1.80, 1.10, 5.20), (-3.15, 1.85, 6.20), (-3.75, 2.15, 6.72)], [0.34, 0.26, 0.16]),
        ("NE", [(1.80, 1.25, 5.30), (3.10, 2.00, 6.25), (3.70, 2.30, 6.76)], [0.32, 0.24, 0.15]),
        ("SW", [(-1.90, -1.20, 5.45), (-3.10, -1.85, 6.25), (-3.65, -2.15, 6.70)], [0.30, 0.22, 0.14]),
        ("Top", [(0.0, 0.55, 6.40), (-0.12, 0.40, 7.35)], [0.46, 0.30]),
    ]
    for bname, bpts, brads in canopy_branches:
        parts.append(add_loft_tube(f"KT_CanopyBranch_{bname}", cedar_bark, bpts, brads, n_seg=10))

    foliage_puffs = [
        # Fluffier rounded Miyazaki treetop canopy puffs (higher Z fullness, rich multi-tier silhouette, apex <= 8.20m!)
        ((0.0, 0.30, 7.32), (1.75, 1.60, 0.88), True, 5760),      # peak ~8.20m!
        ((-1.65, 0.75, 7.12), (1.48, 1.38, 0.82), False, 5761),
        ((1.65, 0.90, 7.14), (1.44, 1.35, 0.80), True, 5762),
        ((-3.20, 1.75, 6.78), (1.28, 1.18, 0.74), False, 5763),
        ((3.15, 1.85, 6.82), (1.25, 1.16, 0.72), False, 5764),
        ((-3.05, -1.80, 6.76), (1.20, 1.12, 0.70), True, 5765),
        ((2.65, -1.55, 6.68), (1.15, 1.08, 0.66), False, 5766),
        ((0.0, -1.35, 7.04), (1.38, 1.15, 0.72), True, 5767),
        ((0.0, 2.25, 6.95), (1.55, 1.25, 0.78), False, 5768),
        ((-1.20, -0.55, 7.38), (1.12, 1.05, 0.68), True, 5769),
        ((1.15, -0.45, 7.36), (1.08, 1.02, 0.66), False, 5770),
    ]
    for fi, (floc, fsc, is_sun, fseed) in enumerate(foliage_puffs):
        parts.append(add_soft_puff(f"KT_CedarCrown_{fi}", foliage_lt if is_sun else foliage_dk, floc, scale=fsc, seed=fseed, wob=0.11, flatten_bot=0.72))

    # 6. 4 Adorable Smiling Mini Kodama Forest Spirits seated cleanly on roof ledge & balcony railings (ZERO clipping!)
    kodama_spots = [
        ("GableLedgeL", (-0.52, -2.24, 5.82), 1.32, 8.0, 14.0),
        ("GableLedgeR", (0.52, -2.24, 5.82), 1.18, -10.0, -16.0),
        ("BalcRailFL", (-2.60, -4.12, 4.56), 1.22, 16.0, 15.0),
        ("BalcRailFR", (2.60, -4.12, 4.56), 1.22, -18.0, -14.0),
    ]
    for kname, kloc, ksc, kyaw, ktilt in kodama_spots:
        parts.extend(add_mini_kodama(f"KT_Kodama_{kname}", kodama_ivory, kodama_ink, kloc, scale=ksc, yaw_deg=kyaw, head_tilt_deg=ktilt))

    joined = join_parts(parts, "KodamaTreehouseBody", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("FrontCedarArch_+Z_gd", -1.25, 1.25, -3.15, -2.50, 0.36, 3.18),
        ("InteriorChestCenter", -1.55, 1.55, -1.60, 1.40, 0.40, 2.85),
    ]
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [joined],
        "ghibli_enterable_kodama_treehouse.glb",
        "GhibliEnterableKodamaTreehouse_AO",
        ao_size=1024,
        dist=0.70,
        openings=openings,
        expected_nodes=["KodamaTreehouseBody"],
    )

    stair_slope_deg = round(math.degrees(math.atan2(3.65 - 0.35, 2.45 - (-3.35))), 1)
    return {
        "file": "ghibli_enterable_kodama_treehouse.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-3.55, 3.55, -3.50, 3.50, -0.60, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.25, 1.25, -3.05, -2.60, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-3.05, -1.25, -3.05, -2.60, 0.35, 3.45)},
            {"name": "front_right", **bl_box_to_gd(1.25, 3.05, -3.05, -2.60, 0.35, 3.45)},
            {"name": "left_neg_x", **bl_box_to_gd(-3.05, -2.60, -3.05, 3.05, 0.35, 3.45)},
            {"name": "right_pos_x", **bl_box_to_gd(2.60, 3.05, -3.05, 3.05, 0.35, 3.45)},
            {"name": "rear_neg_z", **bl_box_to_gd(-3.05, 3.05, 2.60, 3.05, 0.35, 3.45)},
            {"name": "upper_loft_cabin", **bl_box_to_gd(-2.22, 2.22, -2.14, 2.14, 3.65, 6.20)},
        ],
        "deck_y": 3.65,
        "deck_boxes": [
            {"name": "balcony_wrap_main", **bl_box_to_gd(-4.25, 3.12, -4.20, 4.10, 3.35, 3.65)},
            {"name": "balcony_east_arrival", **bl_box_to_gd(3.05, 4.45, -4.20, -3.30, 3.35, 3.65)},
            {"name": "stair_foot_pad", **bl_box_to_gd(3.10, 4.45, 2.45, 3.35, -0.60, 0.35)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.25, 0.0), "end": bl_pt_to_gd(0.0, -3.45, 0.35), "width": 2.50},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(3.775, 4.10, 0.0), "end": bl_pt_to_gd(3.775, 3.30, 0.35), "width": 1.35},
            {
                "name": "east_timber_stair",
                "start": bl_pt_to_gd(3.775, 2.45, 0.35),
                "end": bl_pt_to_gd(3.775, -3.35, 3.65),
                "width": 1.35,
                "slope_deg": stair_slope_deg,
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.0, 0.45, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.55),
        "light_col": [1.0, 0.88, 0.56],
    }


# ===========================================================================
# 6. ghibli_enterable_desert_tea_inn.glb
#    Enterable Building #15: Oasis Starlight Desert Tea Inn (~9.8W x 6.8H x 8.2D,
#    rooted y=-0.55..6.8, facing +Z): warm terracotta-sandstone & turquoise arched
#    bazaar tea pavilion w/ BOTH Front +Z & Rear -Z open horseshoe arches (2.60x2.85m,
#    0 blocking polys!), colorful striped canopy curtains, interior tea counter &
#    cushions, gentle side sandstone stair (30.3 deg <= 31 deg) to stargazing
#    rooftop terrace (deck_y=3.85m)!
# ===========================================================================
def build_enterable_desert_tea_inn():
    clear_scene()
    sandstone = gmat("DesertInn_WarmSandstone", (0.88, 0.72, 0.50), roughness=0.76)
    terracotta = gmat("DesertInn_TerracottaClay", (0.82, 0.40, 0.24), roughness=0.68)
    sand_dk = gmat("DesertInn_CarvedOchre", (0.68, 0.50, 0.32), roughness=0.80)
    turquoise = gmat("DesertInn_OasisTurquoise", (0.14, 0.68, 0.70), roughness=0.36, coat=0.28)
    turq_lt = gmat("DesertInn_GlazedTeal", (0.28, 0.82, 0.78), roughness=0.34, coat=0.25)
    crimson = gmat("DesertInn_BazaarCrimson", (0.86, 0.18, 0.22), roughness=0.58)
    saffron = gmat("DesertInn_SaffronSilk", (0.98, 0.74, 0.18), roughness=0.54)
    indigo = gmat("DesertInn_StarlightIndigo", (0.20, 0.28, 0.62), roughness=0.58)
    cedar = gmat("DesertInn_CarvedCedar", (0.48, 0.28, 0.15), roughness=0.62)
    brass = gmat("DesertInn_SamovarBrass", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.74)
    lantern_glow = gmat("DesertInn_StarLanternGlow", (1.0, 0.88, 0.44), roughness=0.10, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.2)

    parts = []

    # 1. Warm Terracotta-Sandstone Plinth & Oasis Mosaic Interior Floor (z = -0.55 .. 0.35m)
    parts.append(add_box("DTI_BasePlinth", sand_dk, -4.15, 4.15, -3.72, 3.72, -0.55, 0.28, bevel_w=0.03))
    parts.append(add_box("DTI_InteriorMosaic", sandstone, -3.98, 3.98, -3.56, 3.56, 0.26, 0.35, bevel_w=0.01))
    # Turquoise & gold mosaic runner stripe guiding straight through Front +Z <-> Rear -Z arches!
    parts.append(add_box("DTI_CenterTileRunner", turquoise, -1.32, 1.32, -3.54, 3.54, 0.29, 0.355, bevel_w=0.006))
    parts.append(add_box("DTI_CenterTileCarpet", crimson, -0.96, 0.96, -2.75, 2.75, 0.30, 0.362, bevel_w=0.005))
    # Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) Entry Steps
    parts.append(add_box("DTI_FrontStep", sandstone, -1.62, 1.62, -4.32, -3.70, -0.55, 0.18, bevel_w=0.02))
    parts.append(add_box("DTI_RearStep", sandstone, -1.62, 1.62, 3.70, 4.32, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Bazaar Tea Pavilion Walls (X in [-3.95..+3.95], Y in [-3.50..+3.50], z = 0.35 .. 3.55m, thick 0.40m)
    #    BOTH Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) open horseshoe arches:
    #      X in [-1.30 .. +1.30] (2.60m W!), Z in [0.35 .. 3.20] (2.85m H!) -> 0 blocking polys!
    for sname, y0, y1, sgn_out in [("Front", -3.50, -3.10, -1.0), ("Rear", 3.10, 3.50, 1.0)]:
        ym = (y0 + y1) * 0.5
        parts.append(add_box(f"DTI_{sname}WallL", sandstone, -3.95, -1.30, y0, y1, 0.35, 3.55, bevel_w=0.025))
        parts.append(add_box(f"DTI_{sname}WallR", sandstone, 1.30, 3.95, y0, y1, 0.35, 3.55, bevel_w=0.025))
        parts.append(add_box(f"DTI_{sname}Lintel", terracotta, -1.42, 1.42, y0, y1, 3.20, 3.55, bevel_w=0.02))
        # Glazed turquoise dado tile band along exterior lower walls
        parts.append(add_box(f"DTI_{sname}DadoL", turquoise, -3.98, -1.32, ym + sgn_out * 0.14, ym + sgn_out * 0.24, 0.35, 1.10, bevel_w=0.01))
        parts.append(add_box(f"DTI_{sname}DadoR", turquoise, 1.32, 3.98, ym + sgn_out * 0.14, ym + sgn_out * 0.24, 0.35, 1.10, bevel_w=0.01))
        # Proud Moorish Turquoise Horseshoe Arch Portal projecting strictly OUTWARD so the iconic curved arch reads boldly!
        jy0 = (y0 - 0.16) if sgn_out < 0 else (y0 - 0.04)
        jy1 = (y1 + 0.04) if sgn_out < 0 else (y1 + 0.16)
        parts.append(add_box(f"DTI_{sname}JambL", turquoise, -1.52, -1.30, jy0, jy1, 0.35, 3.26, bevel_w=0.015))
        parts.append(add_box(f"DTI_{sname}JambR", turquoise, 1.30, 1.52, jy0, jy1, 0.35, 3.26, bevel_w=0.015))
        # Bold sculpted Moorish horseshoe arch strictly >= z=3.24m (0 blocking polys inside 2.60x2.85m doorway!)
        parts.extend(add_arch_stone_ring(f"DTI_{sname}HorseshoeArch", turquoise, 0.0, ym + sgn_out * 0.42, 3.24, 1.38, 0.34, arch_h=0.66, axis="Y", n_seg=12))
        parts.extend(add_arch_stone_ring(f"DTI_{sname}HorseshoeGoldRim", brass, 0.0, ym + sgn_out * 0.50, 3.26, 1.50, 0.16, arch_h=0.76, axis="Y", n_seg=12))
        # Proud terracotta gateway tympanum crown framing the glowing brass crescent keystone above the cornice!
        parts.append(add_prim("sphere", f"DTI_{sname}ArchKeyGem", brass, loc=(0.0, ym + sgn_out * 0.56, 4.04), radius=0.16, segments=12, ring_count=8))
        parts.append(add_prim("sphere", f"DTI_{sname}ArchLamp", lantern_glow, loc=(0.0, ym + sgn_out * 0.54, 3.52), radius=0.14, segments=10, ring_count=6))
        # Tied-back colorful striped bazaar doorway curtains hugging outer jambs (strictly |X| >= 1.38m -> 0 obstruction!)
        for csgn in (-1.0, 1.0):
            cx_c = csgn * 1.48
            cy_c = ym + sgn_out * 0.26
            parts.append(add_loft_tube(
                f"DTI_{sname}Curtain_{int(csgn)}", crimson if csgn < 0 else saffron,
                [(cx_c, cy_c, 3.20), (cx_c + csgn * 0.16, cy_c, 2.20), (cx_c + csgn * 0.06, cy_c, 1.35), (cx_c + csgn * 0.18, cy_c, 0.48)],
                [0.14, 0.16, 0.09, 0.17], n_seg=10, aspect_y=0.55,
            ))
            parts.append(add_prim("torus", f"DTI_{sname}CurtainTie_{int(csgn)}", brass, loc=(cx_c + csgn * 0.06, cy_c, 1.35), major_radius=0.11, minor_radius=0.024, major_segments=14, minor_segments=6))
        # Colorful Striped Bazaar Canopy Awnings over left & right front/rear facade bays (strictly |X| >= 1.50m!)
        stripe_mats = [crimson, saffron, turquoise, saffron, crimson]
        for side_s, x_base in [(-1.0, -3.80), (1.0, 1.56)]:
            for si, smat in enumerate(stripe_mats):
                sx0 = x_base + si * 0.44
                sx1 = sx0 + 0.44
                parts.append(add_prim(
                    "cube", f"DTI_{sname}Awning_{int(side_s)}_{si}", smat,
                    loc=((sx0 + sx1) * 0.5, ym + sgn_out * 0.62, 2.94),
                    rot_deg=(sgn_out * -24.0, 0.0, 0.0),
                    scale=(0.45, 0.96, 0.075),
                    bevel_w=0.008,
                ))
            # Brass awning support rods
            parts.append(add_strut(f"DTI_{sname}AwnRodA_{int(side_s)}", brass, (x_base + 0.12, ym + sgn_out * 0.18, 2.40), (x_base + 0.12, ym + sgn_out * 1.00, 2.78), radius=0.022, vertices=6))
            parts.append(add_strut(f"DTI_{sname}AwnRodB_{int(side_s)}", brass, (x_base + 2.08, ym + sgn_out * 0.18, 2.40), (x_base + 2.08, ym + sgn_out * 1.00, 2.78), radius=0.022, vertices=6))

    # Solid Left (-X) & Right (+X) Sandstone Pavilion Walls (X in [-3.95..-3.55] and [+3.55..+3.95])
    parts.append(add_box("DTI_WallLeft", sandstone, -3.95, -3.55, -3.50, 3.50, 0.35, 3.55, bevel_w=0.025))
    parts.append(add_box("DTI_WallRight", sandstone, 3.55, 3.95, -3.50, 3.50, 0.35, 3.55, bevel_w=0.025))
    # Exterior arched bazaar niches & colorful side canopy awning on West (-X) flank
    for ny in (-1.45, 1.45):
        parts.append(add_box(f"DTI_WestNiche_{ny:.1f}", turquoise, -4.02, -3.92, ny - 0.58, ny + 0.58, 1.35, 2.65, bevel_w=0.015))
        parts.append(add_prim("sphere", f"DTI_WestNicheLamp_{ny:.1f}", lantern_glow, loc=(-4.04, ny, 2.15), radius=0.14, segments=10, ring_count=6))
    # Decorative terracotta & turquoise exterior cornice bands
    parts.append(add_box("DTI_CorniceBand", terracotta, -4.18, 4.18, -3.76, 3.76, 3.40, 3.62, bevel_w=0.02))

    # 3. Cozy Interior Desert Tea Counter, Brass Samovar, Floor Cushions & Hanging Starlight Lanterns!
    #    West wall tea bar counter (X in [-3.52..-2.38]), East wall cushions & low tables (X in [+2.38..+3.52]),
    #    leaving a huge 4.76m wide open central corridor!
    parts.append(add_box("DTI_TeaCounterBase", terracotta, -3.52, -2.42, -2.35, 2.35, 0.35, 1.12, bevel_w=0.02))
    parts.append(add_box("DTI_TeaCounterTop", cedar, -3.54, -2.34, -2.40, 2.40, 1.10, 1.20, bevel_w=0.015))
    # Gleaming hammered brass Samovar tea urn + delicate turquoise teacups on the counter!
    parts.append(add_prim("cyl", "DTI_SamovarBase", brass, loc=(-2.88, -0.35, 1.30), radius=0.18, depth=0.20, vertices=14))
    parts.append(add_prim("sphere", "DTI_SamovarUrn", brass, loc=(-2.88, -0.35, 1.56), scale=(0.24, 0.24, 0.28), segments=16, ring_count=10))
    parts.append(add_prim("cone", "DTI_SamovarSpire", brass, loc=(-2.88, -0.35, 1.92), radius1=0.16, radius2=0.03, depth=0.22, vertices=12))
    for ti, ty in enumerate([0.45, 0.85, 1.25, -1.15]):
        parts.append(add_prim("cyl", f"DTI_TeaCup_{ti}", turq_lt, loc=(-2.65, ty, 1.28), radius=0.075, depth=0.14, vertices=10))
    # East wall plush colorful oasis floor cushions & low carved cedar tea tables!
    cushion_mats = [crimson, saffron, indigo, turquoise]
    for li, ly in enumerate([-1.35, 1.15]):
        parts.append(add_prim("cyl", f"DTI_LowTable_{li}", cedar, loc=(2.85, ly, 0.62), radius=0.46, depth=0.10, vertices=14))
        parts.append(add_prim("cyl", f"DTI_LowTableLeg_{li}", cedar, loc=(2.85, ly, 0.47), radius=0.16, depth=0.24, vertices=10))
        parts.append(add_prim("sphere", f"DTI_TableTeapot_{li}", brass, loc=(2.85, ly, 0.78), scale=(0.14, 0.14, 0.12), segments=12, ring_count=8))
        for ci, (dx, dy) in enumerate([(-0.42, -0.45), (0.38, -0.42), (-0.40, 0.45), (0.38, 0.42)]):
            parts.append(add_prim("sphere", f"DTI_Cushion_{li}_{ci}", cushion_mats[(li * 2 + ci) % 4], loc=(2.85 + dx, ly + dy, 0.48), scale=(0.28, 0.28, 0.14), segments=12, ring_count=8))
    # 3 Warm glowing hanging Moroccan brass star-lanterns down the open central hall (bottom z >= 2.94m!)
    for ly in (-1.55, 0.0, 1.55):
        parts.extend(add_hanging_lantern(f"DTI_HallLantern_{ly:.1f}", brass, lantern_glow, 0.0, ly, 3.52, chain_len=0.22, radius=0.17, accent_mat=turquoise))

    # 4. Gentle Side Sandstone Staircase along East (+X) Flank (exact slope = 30.3 deg <= 31 deg!)
    #    Foot pad: X in [3.95..5.30], Y_bl in [+2.75..+3.65], top z = 0.35m + ground step Y_bl in [+3.65..+4.25]!
    parts.append(add_box("DTI_StairFootPad", sandstone, 3.95, 5.30, 2.75, 3.65, -0.55, 0.35, bevel_w=0.02))
    parts.append(add_box("DTI_StairFootStep", sand_dk, 3.95, 5.30, 3.65, 4.25, -0.55, 0.18, bevel_w=0.02))
    #    Single continuous 1.35m-wide sandstone stair flight: (4.625, +2.75, 0.35) -> (4.625, -3.25, 3.85)!
    parts.extend(add_stair_flight_3d(
        "DTI_EastSandstoneStair", sandstone, terracotta,
        (4.625, 2.75, 0.35), (4.625, -3.25, 3.85),
        1.35, 15, rail_side=-1.0, slab_thick=0.38, finial_mat=brass,
    ))
    # Sculpted Moorish sandstone arches & terracotta piers supporting the East staircase underside (instead of solid vertical stripes!)
    for pi, (py, pz_top) in enumerate([(1.30, 1.15), (-0.50, 2.15), (-2.30, 3.20)]):
        parts.append(add_box(f"DTI_StairArchPier_{pi}", sand_dk, 4.02, 5.26, py - 0.26, py + 0.26, -0.55, pz_top, bevel_w=0.02))
        parts.append(add_box(f"DTI_StairPierTrim_{pi}", turquoise, 4.00, 5.29, py - 0.28, py + 0.28, pz_top - 0.24, pz_top - 0.08, bevel_w=0.01))
    # Smooth angled sandstone stair stringer beam uniting all steps seamlessly!
    parts.append(add_strut("DTI_StairStringerOut", sand_dk, (5.20, 2.75, 0.20), (5.20, -3.25, 3.68), radius=0.16, vertices=8))
    # Top Rooftop Arrival Landing seamlessly flush with Stargazing Rooftop Terrace at deck_y = 3.85m!
    parts.append(add_box("DTI_StairTopLand", sandstone, 3.95, 5.30, -3.80, -3.20, 3.50, 3.85, bevel_w=0.025))
    parts.append(add_box("DTI_StairTopPier", sand_dk, 4.18, 5.18, -3.72, -3.25, -0.55, 3.52, bevel_w=0.03))
    parts.extend(add_railing_span("DTI_TopLandRailF", terracotta, (5.24, -3.74), (4.10, -3.74), 3.85, height=0.88, post_step=0.65, finial_mat=brass))
    parts.extend(add_railing_span("DTI_TopLandRailE", terracotta, (5.24, -3.74), (5.24, -3.22), 3.85, height=0.88, post_step=0.55))

    # 5. Stargazing Rooftop Terrace strictly at deck_y = 3.85m (Z_bl = 3.55 .. 3.85m) + Turquoise Onion-Dome Gazebo!
    parts.append(add_box("DTI_RoofTerraceSlab", sandstone, -4.15, 4.15, -3.80, 3.80, 3.55, 3.85, bevel_w=0.025))
    parts.append(add_box("DTI_RoofTerraceTrim", turquoise, -4.18, 4.18, -3.82, 3.82, 3.74, 3.86, bevel_w=0.01))
    # Low scalloped terracotta desert parapet walls (leaving East-Front stair entry Y in [-3.80..-2.55] WIDE OPEN!)
    parapet_segs = [
        ("Front", -4.12, 4.12, -3.78, -3.54),
        ("Rear", -4.12, 4.12, 3.54, 3.78),
        ("West", -4.12, -3.88, -3.54, 3.54),
        ("EastRear", 3.88, 4.12, -2.55, 3.54),
    ]
    for pname, x0, x1, y0, y1 in parapet_segs:
        parts.append(add_box(f"DTI_Parapet_{pname}", terracotta, x0, x1, y0, y1, 3.85, 4.56, bevel_w=0.02))
        parts.append(add_box(f"DTI_ParapetCap_{pname}", sandstone, x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, 4.54, 4.66, bevel_w=0.015))
    # Decorative merlon battlements along front & west parapets
    for mx in [-3.40, -2.20, -1.00, 0.20, 1.40, 2.60, 3.60]:
        parts.append(add_prim("sphere", f"DTI_MerlonF_{mx:.1f}", turquoise, loc=(mx, -3.66, 4.74), scale=(0.24, 0.14, 0.16), segments=10, ring_count=6))
    # 4 Warm glowing rooftop corner star-lantern posts!
    for ltag, lx, ly in [("FL", -4.00, -3.66), ("FR", 4.00, -3.66), ("BL", -4.00, 3.66), ("BR", 4.00, 3.66)]:
        parts.append(add_prim("cyl", f"DTI_RoofLampPost_{ltag}", brass, loc=(lx, ly, 4.98), radius=0.048, depth=0.68, vertices=8))
        parts.append(add_prim("sphere", f"DTI_RoofLampOrb_{ltag}", lantern_glow, loc=(lx, ly, 5.44), scale=(0.17, 0.17, 0.22), segments=12, ring_count=8))
        parts.append(add_prim("cone", f"DTI_RoofLampCap_{ltag}", brass, loc=(lx, ly, 5.72), radius1=0.22, radius2=0.02, depth=0.18, vertices=8))

    # Rear-West Shaded Turquoise Onion-Dome Starlight Gazebo (center (-2.05, +1.70), taller bulbous dome spire at z = 6.80m!)
    gx, gy = -2.05, 1.70
    for sx in (-1.18, 1.18):
        for sy in (-1.18, 1.18):
            parts.append(add_prim("cyl", f"DTI_GazeboCol_{sx:.0f}_{sy:.0f}", sandstone, loc=(gx + sx, gy + sy, 4.65), radius=0.13, depth=1.60, vertices=12))
            parts.append(add_prim("torus", f"DTI_GazeboCap_{sx:.0f}_{sy:.0f}", brass, loc=(gx + sx, gy + sy, 5.42), major_radius=0.17, minor_radius=0.038, major_segments=14, minor_segments=6))
    parts.append(add_box("DTI_GazeboRingBase", terracotta, gx - 1.34, gx + 1.34, gy - 1.34, gy + 1.34, 5.38, 5.60, bevel_w=0.02))
    # Graceful Tall Bulbous Glazed-Turquoise Moorish Onion Dome (z = 5.56 .. 6.56m) + Golden Crescent Finial peaking at z = 6.80m!
    onion_pts = [
        Vector((gx, gy, 5.56)),
        Vector((gx, gy, 5.80)),
        Vector((gx, gy, 6.12)),
        Vector((gx, gy, 6.38)),
        Vector((gx, gy, 6.56)),
    ]
    parts.append(add_loft_tube("DTI_TurquoiseOnionDome", turquoise, onion_pts, [1.14, 1.32, 1.06, 0.52, 0.08], n_seg=24, flute_amp=0.04, flute_freq=10))
    parts.append(add_prim("torus", "DTI_DomeBrassCollar", brass, loc=(gx, gy, 5.60), major_radius=1.18, minor_radius=0.06, major_segments=24, minor_segments=8))
    parts.append(add_prim("sphere", "DTI_DomeFinialOrb", brass, loc=(gx, gy, 6.62), radius=0.085, segments=12, ring_count=8))
    parts.append(add_prim("cone", "DTI_DomeSpire", brass, loc=(gx, gy, 6.72), radius1=0.065, radius2=0.012, depth=0.16, vertices=10))  # peak = 6.80m!
    parts.extend(add_hanging_lantern("DTI_GazeboCenterLantern", brass, lantern_glow, gx, gy, 5.40, chain_len=0.20, radius=0.17, accent_mat=turq_lt))

    # Open Rooftop Stargazing Lounge: woven desert carpet, plush cushions & brass stargazing telescope!
    parts.append(add_box("DTI_RoofCarpet", indigo, 0.15, 3.15, -2.55, 2.35, 3.84, 3.88, bevel_w=0.008))
    parts.append(add_box("DTI_RoofCarpetBorder", saffron, 0.35, 2.95, -2.35, 2.15, 3.85, 3.89, bevel_w=0.005))
    for ri, (rx, ry, rmat) in enumerate([
        (1.05, 1.35, crimson), (2.25, 1.35, saffron), (1.65, 1.85, turquoise),
        (1.05, -0.35, saffron), (2.35, 0.15, crimson),
    ]):
        parts.append(add_prim("sphere", f"DTI_RoofCushion_{ri}", rmat, loc=(rx, ry, 4.00), scale=(0.34, 0.34, 0.15), segments=12, ring_count=8))
    # Gleaming brass rooftop stargazing telescope looking toward front sky horizon!
    parts.append(add_prim("cyl", "DTI_ScopeTripod", brass, loc=(0.25, -2.75, 4.46), radius=0.055, depth=1.22, vertices=10))
    parts.append(add_prim("cone", "DTI_ScopeBarrel", brass, loc=(0.25, -2.85, 5.14), rot_deg=(68, 0, -14), radius1=0.12, radius2=0.065, depth=1.05, vertices=14))

    joined = join_parts(parts, "DesertTeaInnBody", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("FrontHorseshoeArch_+Z_gd", -1.30, 1.30, -3.65, -3.02, 0.36, 3.18),
        ("RearHorseshoeArch_-Z_gd", -1.30, 1.30, 3.02, 3.65, 0.36, 3.18),
        ("InteriorCentralAisle", -1.55, 1.55, -2.50, 2.50, 0.40, 2.85),
    ]
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [joined],
        "ghibli_enterable_desert_tea_inn.glb",
        "GhibliEnterableDesertTeaInn_AO",
        ao_size=1024,
        dist=0.70,
        openings=openings,
        expected_nodes=["DesertTeaInnBody"],
    )

    stair_slope_deg = round(math.degrees(math.atan2(3.85 - 0.35, 2.75 - (-3.25))), 1)
    return {
        "file": "ghibli_enterable_desert_tea_inn.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "floor_y": 0.35,
        "floor_box": bl_box_to_gd(-4.15, 4.15, -3.72, 3.72, -0.55, 0.35),
        "door_openings": {
            "front_pos_z": bl_box_to_gd(-1.30, 1.30, -3.50, -3.10, 0.35, 3.20),
            "rear_neg_z": bl_box_to_gd(-1.30, 1.30, 3.10, 3.50, 0.35, 3.20),
        },
        "wall_boxes": [
            {"name": "front_left", **bl_box_to_gd(-3.95, -1.30, -3.50, -3.10, 0.35, 3.55)},
            {"name": "front_right", **bl_box_to_gd(1.30, 3.95, -3.50, -3.10, 0.35, 3.55)},
            {"name": "rear_left", **bl_box_to_gd(-3.95, -1.30, 3.10, 3.50, 0.35, 3.55)},
            {"name": "rear_right", **bl_box_to_gd(1.30, 3.95, 3.10, 3.50, 0.35, 3.55)},
            {"name": "left_neg_x", **bl_box_to_gd(-3.95, -3.55, -3.50, 3.50, 0.35, 3.55)},
            {"name": "right_pos_x", **bl_box_to_gd(3.55, 3.95, -3.50, 3.50, 0.35, 3.55)},
        ],
        "deck_y": 3.85,
        "deck_boxes": [
            {"name": "rooftop_terrace_main", **bl_box_to_gd(-4.15, 4.15, -3.80, 3.80, 3.55, 3.85)},
            {"name": "stair_foot_pad", **bl_box_to_gd(3.95, 5.30, 2.75, 3.65, -0.55, 0.35)},
            {"name": "stair_top_landing", **bl_box_to_gd(3.95, 5.30, -3.80, -3.20, 3.50, 3.85)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -4.35, 0.0), "end": bl_pt_to_gd(0.0, -3.68, 0.35), "width": 2.60},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 4.35, 0.0), "end": bl_pt_to_gd(0.0, 3.68, 0.35), "width": 2.60},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(4.625, 4.30, 0.0), "end": bl_pt_to_gd(4.625, 3.60, 0.35), "width": 1.35},
            {
                "name": "east_sandstone_stair",
                "start": bl_pt_to_gd(4.625, 2.75, 0.35),
                "end": bl_pt_to_gd(4.625, -3.25, 3.85),
                "width": 1.35,
                "slope_deg": stair_slope_deg,
            },
        ],
        "chest_local_gd": bl_pt_to_gd(0.45, 0.0, 0.36),
        "light_local_gd": bl_pt_to_gd(0.0, 0.0, 2.60),
        "light_col": [1.0, 0.84, 0.48],
    }


# ===========================================================================
# 7. chicken_outfit_frog_raincoat.glb
#    12th Plush Chicken Costume (100% Free): Adorable Totoro/Ponyo glossy
#    sunshine-yellow Frog Raincoat onesie w/ smiling green/yellow frog-eye hood,
#    emerald leaf-button clasp, white rain-collar & mini leaf-umbrella pocket!
#    Full crown cover (ZERO comb poke-through!) + clean open face/wing/tail cutouts!
# ===========================================================================
def _build_frog_raincoat_shell(name, mat, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=44, solid_thick=0.020):
    """Egg garment shell with snapped oval face cutout + wing cutouts + clean rear TAIL cutout!"""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    t0 = max(0.02, (z_min - 0.14) / 0.99)
    t1 = min(0.985, (z_max - 0.14) / 0.99)
    d_ang, d_z, cz = 0.78, 0.258, 0.812

    grid = []
    ruv_grid = []
    for ri in range(rings + 1):
        v_frac = ri / float(rings)
        t = t0 + (t1 - t0) * v_frac
        row_pts = []
        row_r = []
        for si in range(segs):
            ang = (si / float(segs)) * math.tau
            z_cur = 0.14 + t * 0.99
            ruv, da, dz_f = cfo.face_oval_ruv(ang, z_cur, d_ang, d_z, cz)
            t_use, ang_use, v_use = t, ang, v_frac
            if ruv < 1.0 and ruv > 1e-4:
                scale_r = 1.0 / ruv
                ang_use = -math.pi * 0.5 + da * scale_r
                z_snap = max(z_min, min(z_max, cz + dz_f * scale_r))
                t_use = max(0.02, min(0.985, (z_snap - 0.14) / 0.99))
                v_use = (t_use - t0) / max(1e-5, (t1 - t0))
            dr = dr_fn(v_use, ang_use) if dr_fn else 0.036
            p = cfo.chicken_egg_pt(t_use, ang_use, dr=dr)
            row_pts.append(p)
            row_r.append(ruv)
        grid.append(row_pts)
        ruv_grid.append(row_r)

    def tail_window_sdf(pt):
        if pt.y < 0.20:
            return 1.0
        dx = abs(pt.x) / 0.155
        dz = abs(pt.z - 0.44) / 0.125
        return (dx * dx + dz * dz) - 1.0

    v_grid = [[None for _ in range(segs)] for _ in range(rings + 1)]
    quads = []
    for ri in range(rings):
        for si in range(segs):
            sn = (si + 1) % segs
            rs = [ruv_grid[ri][si], ruv_grid[ri][sn], ruv_grid[ri + 1][sn], ruv_grid[ri + 1][si]]
            if max(rs) <= 1.001:
                continue
            pts_q = [grid[ri][si], grid[ri][sn], grid[ri + 1][sn], grid[ri + 1][si]]
            center = (pts_q[0] + pts_q[1] + pts_q[2] + pts_q[3]) * 0.25
            if cfo.wing_window_sdf(center) < 0.0:
                continue
            if tail_window_sdf(center) < 0.0:
                continue
            quads.append((ri, si, ri, sn, ri + 1, sn, ri + 1, si))

    for q in quads:
        verts_q = []
        for rr, ss in [(q[0], q[1]), (q[2], q[3]), (q[4], q[5]), (q[6], q[7])]:
            if v_grid[rr][ss] is None:
                v_grid[rr][ss] = bm.verts.new(grid[rr][ss])
            verts_q.append(v_grid[rr][ss])
        if len(set(verts_q)) < 3:
            continue
        try:
            f = bm.faces.new(verts_q)
            f.smooth = True
        except ValueError:
            pass

    # Cap top cleanly
    top_verts = [v_grid[rings][si] for si in range(segs) if v_grid[rings][si] is not None]
    if len(top_verts) >= 3:
        try:
            f = bm.faces.new(top_verts)
            f.smooth = True
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)

    if solid_thick > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = solid_thick
        sol.offset = 0.2
        sol.use_rim = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=sol.name)
        gcw.set_smooth(obj)
    return obj


def build_chicken_frog_raincoat():
    gcw.clear_scene()
    sunny_yel = gmat("ChFrog_SunnyYellow", (1.00, 0.78, 0.06), roughness=0.24, coat=0.52)
    sunny_dk = gmat("ChFrog_SunnyTrim", (0.94, 0.64, 0.04), roughness=0.28, coat=0.44)
    leaf_green = gmat("ChFrog_LeafEmerald", (0.20, 0.72, 0.28), roughness=0.40, coat=0.24)
    frog_lime = gmat("ChFrog_FrogLime", (0.48, 0.86, 0.30), roughness=0.36, coat=0.30)
    collar_w = gmat("ChFrog_RainCollarWhite", (0.99, 0.99, 0.96), roughness=0.38, coat=0.24)
    eye_w = gmat("ChFrog_EyeWhite", (0.99, 0.99, 0.98), roughness=0.14, coat=0.45)
    eye_ink = gmat("ChFrog_InkPupil", (0.08, 0.09, 0.11), roughness=0.14, coat=0.50)
    blush = gmat("ChFrog_BlushPink", (1.0, 0.56, 0.64), roughness=0.44)
    umb_wood = gmat("ChFrog_UmbrellaWood", (0.62, 0.34, 0.15), roughness=0.52)

    parts = []

    # 1. Glossy Sunshine-Yellow Frog Raincoat Onesie Shell (face + wing + tail openings!)
    def dr_raincoat(v, _ang):
        # Gentle adorable A-line raincoat flare near bottom hem + snug cozy hood upper curve!
        return 0.038 + 0.032 * (1.0 - v) ** 1.6 + 0.016 * math.sin(v * math.pi)

    parts.append(_build_frog_raincoat_shell(
        "FrogRaincoatShell", sunny_yel,
        z_min=0.245, z_max=1.105,
        dr_fn=dr_raincoat, segs=72, rings=44, solid_thick=0.022,
    ))
    # Plush rolled raincoat hood face rim, crisp white bottom rain-hem piping & wing sleeve cuffs!
    parts.append(cfo.build_face_window_collar("FrogFaceRim", sunny_yel, radius=0.044, z_min=0.245, z_max=1.105, dr_fn=dr_raincoat))
    parts.append(cfo.build_body_ring_torus("FrogBottomHemWhite", collar_w, z_center=0.256, rad_tube=0.032, dr=0.070, n_u=52))
    parts.extend(cfo.build_wing_cuffs("FrogWingCuff", collar_w, radius=0.046, dr_side=0.048))
    # Cute rolled sunshine-yellow & frog-lime tail opening cuff framing the chicken's rear tail feathers!
    tail_cuff_pts = []
    for ti in range(20):
        ta = (ti / 20.0) * math.tau
        tail_cuff_pts.append(Vector((math.cos(ta) * 0.160, 0.390, 0.440 + math.sin(ta) * 0.130)))
    parts.append(gcw.build_loft_rings(
        "FrogTailCuff", frog_lime,
        [
            [
                tail_cuff_pts[i] + Vector((math.cos(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.030, math.sin(s * math.tau / 10.0) * 0.032, math.sin(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.030))
                for s in range(10)
            ]
            for i in range(20)
        ],
        closed_caps=False, cyclic_u=True,
    ))

    # 2. Seamless Full Glossy Raincoat Crown Hood (equator blended cleanly inside upper egg shell at Z=1.055 so
    #    ZERO shelf lip AND ZERO pinch crease appear, reaching Z=1.305m to completely swallow 3-lobe comb at Z_max=1.248!)
    parts.append(gcw.add_prim("sphere", "FrogHoodCrownDome", sunny_yel, loc=(0.0, -0.015, 1.055), scale=(0.292, 0.284, 0.252), segments=32, ring_count=18))
    parts.append(gcw.add_prim("torus", "FrogHoodSeamBand", sunny_dk, loc=(0.0, -0.015, 1.055), rot_deg=(0, 90, 0), scale=(0.86, 0.99, 1.01), major_radius=0.290, minor_radius=0.011, major_segments=28, minor_segments=8))

    # 3. Cute Round Smiling Green/Yellow Frog-Eye Hood perched atop the seamless glossy raincoat hood!
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        ex, ey, ez = sgn * 0.136, -0.108, 1.296
        parts.extend([
            # Plump emerald-lime frog eye dome + glossy sunny-yellow hood socket collar
            gcw.add_prim("sphere", f"FrogEyeHoodOuter_{tag}", frog_lime, loc=(ex, ey, ez), scale=(0.096, 0.092, 0.096), segments=18, ring_count=12),
            gcw.add_prim("torus", f"FrogEyeBaseRim_{tag}", sunny_yel, loc=(ex, ey, ez - 0.050), rot_deg=(-18, sgn * 18, 0), major_radius=0.086, minor_radius=0.022, major_segments=18, minor_segments=8),
            # Cheerful big round glossy white frog eyeball + big dark ink pupil + bright sparkle catchlights!
            gcw.add_prim("sphere", f"FrogEyeSclera_{tag}", eye_w, loc=(ex, ey - 0.066, ez + 0.006), scale=(0.063, 0.038, 0.065), segments=16, ring_count=10),
            gcw.add_prim("sphere", f"FrogEyePupil_{tag}", eye_ink, loc=(ex, ey - 0.094, ez + 0.008), scale=(0.038, 0.022, 0.042), segments=14, ring_count=8),
            gcw.add_prim("sphere", f"FrogEyeSpark1_{tag}", eye_w, loc=(ex - sgn * 0.014, ey - 0.112, ez + 0.025), radius=0.014, segments=10, ring_count=6),
            gcw.add_prim("sphere", f"FrogEyeSpark2_{tag}", eye_w, loc=(ex + sgn * 0.015, ey - 0.110, ez - 0.008), radius=0.008, segments=8, ring_count=6),
            # Rosy pink frog blush cheeks on the hood visor right beneath each frog eye!
            gcw.add_prim("sphere", f"FrogHoodBlush_{tag}", blush, loc=(sgn * 0.148, -0.232, 1.174), rot_deg=(-14, 0, sgn * -24), scale=(0.040, 0.020, 0.024), segments=12, ring_count=8),
        ])
    # Adorable wide happy curved frog smile stitched across the front yellow hood brow (Z = 1.150..1.180, cleanly above chicken brows!)
    smile_pts = [
        (-0.106, -0.246, 1.180),
        (-0.056, -0.268, 1.160),
        (0.000, -0.276, 1.152),
        (0.056, -0.268, 1.160),
        (0.106, -0.246, 1.180),
    ]
    parts.append(gcw.build_loft_tube("FrogHoodSmile", leaf_green, smile_pts, [0.013, 0.015, 0.016, 0.015, 0.013], n_seg=8))
    # Cute emerald crown leaf-sprout ribbon bow tucked right between the frog eyes at top!
    parts.append(gcw.add_prim("sphere", "FrogCrownSproutL", leaf_green, loc=(-0.032, -0.042, 1.335), rot_deg=(0, -34, 0), scale=(0.048, 0.022, 0.026), segments=12, ring_count=8))
    parts.append(gcw.add_prim("sphere", "FrogCrownSproutR", leaf_green, loc=(0.032, -0.042, 1.335), rot_deg=(0, 34, 0), scale=(0.048, 0.022, 0.026), segments=12, ring_count=8))

    # 4. Crisp White Scalloped Rain-Collar, Front Placket & Bold Emerald Leaf-Button Clasp sitting proudly ON TOP of collar!
    parts.append(cfo.build_body_ring_torus("FrogWhiteRainCollar", collar_w, z_center=0.528, rad_tube=0.044, dr=0.064, n_u=52, z_wave=0.014, freq=10))
    parts.append(gcw.add_prim("cube", "FrogFrontPlacket", sunny_dk, loc=(0.0, -0.474, 0.392), rot_deg=(-11, 0, 0), scale=(0.072, 0.026, 0.245), bevel=0.010))
    # Prominent Sculpted Emerald Leaf-Button Clasp proudly forward of the white rain-collar!
    parts.append(gcw.add_prim("sphere", "FrogLeafClaspL", leaf_green, loc=(-0.048, -0.532, 0.516), rot_deg=(-14, 0, 26), scale=(0.066, 0.022, 0.040), segments=12, ring_count=8))
    parts.append(gcw.add_prim("sphere", "FrogLeafClaspR", leaf_green, loc=(0.048, -0.532, 0.516), rot_deg=(-14, 0, -26), scale=(0.066, 0.022, 0.040), segments=12, ring_count=8))
    parts.append(gcw.add_prim("sphere", "FrogLeafClaspKnot", frog_lime, loc=(0.0, -0.544, 0.514), radius=0.028, segments=12, ring_count=8))
    # 2 Chunky glossy emerald leaf buttons down the front raincoat placket!
    for bi, (by, bz) in enumerate([(-0.488, 0.422), (-0.496, 0.335)]):
        parts.append(gcw.add_prim("sphere", f"FrogLeafBtn_{bi}", leaf_green, loc=(0.0, by, bz), rot_deg=(-12, 0, 0), scale=(0.034, 0.018, 0.030), segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"FrogLeafBtnDot_{bi}", collar_w, loc=(0.0, by - 0.016, bz), radius=0.008, segments=8, ring_count=6))

    # 5. Twin Patch Raincoat Pockets + Sculpted Mini Leaf-Umbrella Emblem on right-front pocket!
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.add_prim("cube", f"FrogPocket_{tag}", sunny_dk, loc=(sgn * 0.195, -0.428, 0.355), rot_deg=(-10, 0, sgn * 24), scale=(0.125, 0.032, 0.105), bevel=0.012))
        parts.append(gcw.add_prim("cube", f"FrogPocketFlap_{tag}", collar_w, loc=(sgn * 0.200, -0.440, 0.404), rot_deg=(-10, 0, sgn * 24), scale=(0.130, 0.024, 0.026), bevel=0.006))

    # Adorable Mini Leaf-Umbrella Emblem stitched proudly onto the right-front pocket (X=+0.205, Y=-0.452, Z=0.352)!
    ux, uy, uz = 0.208, -0.452, 0.356
    parts.extend([
        # Scalloped emerald Totoro leaf umbrella dome
        gcw.add_prim("sphere", "FrogUmbCanopy", leaf_green, loc=(ux, uy, uz + 0.016), rot_deg=(-10, 0, 24), scale=(0.056, 0.022, 0.030), segments=14, ring_count=8),
        gcw.add_prim("sphere", "FrogUmbTopTip", frog_lime, loc=(ux, uy, uz + 0.044), radius=0.010, segments=8, ring_count=6),
        # Cute curved wooden J-handle shaft!
        gcw.add_prim("cyl", "FrogUmbShaft", umb_wood, loc=(ux, uy, uz - 0.014), rot_deg=(-10, 0, 24), radius=0.008, depth=0.062, vertices=8),
        gcw.add_prim("torus", "FrogUmbHook", umb_wood, loc=(ux + 0.010, uy - 0.004, uz - 0.042), rot_deg=(80, 0, 24), major_radius=0.014, minor_radius=0.006, major_segments=12, minor_segments=6),
    ])

    joined = join_parts(parts, "ChickenOutfitFrogRaincoat", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [joined],
        "chicken_outfit_frog_raincoat.glb",
        "ChickenOutfitFrogRaincoat_AO",
        ao_size=512,
        dist=0.24,
        expected_nodes=["ChickenOutfitFrogRaincoat"],
        skip_mat_keywords=("eye", "blush"),
    )

    return {
        "file": "chicken_outfit_frog_raincoat.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
    }


# ===========================================================================
# 8. acc_back_kodama_lantern_wreath.glb
#    31st Hero Back Accessory (100% Free): Floating mossy cedar ring wreath w/
#    3 warm glowing paper spirit lanterns & 2 tiny smiling white Kodama
#    bobbleheads perched on the ring, flush against spine_03!
#    ALL materials MUST use KodamaWreath_* prefix (untinted by outfit skins!).
# ===========================================================================
def build_kodama_lantern_wreath():
    gcw.clear_scene()
    cedar = gmat("KodamaWreath_CedarBark", (0.44, 0.26, 0.14), roughness=0.66)
    cedar_lt = gmat("KodamaWreath_VineBranch", (0.56, 0.36, 0.20), roughness=0.62)
    moss = gmat("KodamaWreath_ForestMoss", (0.24, 0.64, 0.28), roughness=0.74)
    leaf = gmat("KodamaWreath_BrightLeaf", (0.44, 0.82, 0.32), roughness=0.58)
    brass = gmat("KodamaWreath_BellBrass", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.74)
    lantern_cap = gmat("KodamaWreath_LanternCapWood", (0.34, 0.19, 0.11), roughness=0.54)
    lantern_glow = gmat("KodamaWreath_LanternPaperGlow", (1.0, 0.88, 0.46), roughness=0.12, emission_srgb=(1.0, 0.82, 0.32), emission_strength=3.0)
    kodama_ivory = gmat("KodamaWreath_KodamaIvory", (0.98, 0.99, 0.95), roughness=0.38, emission_srgb=(0.86, 0.99, 0.92), emission_strength=0.48)
    kodama_ink = gmat("KodamaWreath_KodamaInk", (0.08, 0.10, 0.11), roughness=0.24)
    rope = gmat("KodamaWreath_ShrineRopeGold", (0.90, 0.76, 0.44), roughness=0.66)

    parts = []

    # 1. Flush Spine_03 Carved Mossy Cedar Mount Pad & Subtle Braided Vine C-Straps (Y_bl extends forward to -0.010 -> ZERO floating gap!)
    parts.extend([
        add_prim("cyl", "KW_FlushBackMedallion", cedar, loc=(0.0, 0.024, 0.010), rot_deg=(90, 0, 0), radius=0.098, depth=0.068, vertices=18),
        add_prim("torus", "KW_MedallionRim", brass, loc=(0.0, 0.056, 0.010), rot_deg=(90, 0, 0), major_radius=0.088, minor_radius=0.014, major_segments=20, minor_segments=8),
        add_soft_puff("KW_MedallionMoss", moss, (0.0, 0.062, 0.010), scale=(0.072, 0.032, 0.072), seed=5780, wob=0.14),
    ])
    # Standard Open Shoulder Vine C-Straps (Y_bl >= -0.095, X=+-0.106 -> hugs female & male shoulders cleanly!)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(
            f"KW_VineStrap_{int(sgn)}", cedar_lt,
            [
                (sgn * 0.072, 0.018, 0.055),
                (sgn * 0.108, -0.032, 0.098),
                (sgn * 0.108, -0.074, 0.076),
                (sgn * 0.106, -0.096, 0.048),
            ],
            [0.014, 0.014, 0.013, 0.011], n_seg=8, aspect_y=0.48,
        ))
        parts.append(add_prim("sphere", f"KW_StrapLeaf_{int(sgn)}", leaf, loc=(sgn * 0.108, -0.078, 0.070), rot_deg=(28, sgn * -20, 0), scale=(0.022, 0.012, 0.032), segments=10, ring_count=6))

    # Twin curved gnarled cedar stem struts anchoring the floating wreath ring solidly behind the hero's head & braids!
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(
            f"KW_MountStem_{int(sgn)}", cedar,
            [
                (sgn * 0.058, 0.045, 0.005),
                (sgn * 0.125, 0.112, -0.040),
                (sgn * 0.185, 0.175, -0.095),
            ],
            [0.022, 0.020, 0.018], n_seg=10,
        ))

    # 2. Floating Mossy Cedar Ring Wreath centered at (X=0, Y_bl=0.185, Z_bl=-0.015), major_radius = 0.248m!
    #    Completely clears chibi head (Y_back=0.23m vs ring inner Y_hero=0.29m) AND twin braids while framing upper back cleanly!
    wy, wz, wr = 0.185, -0.015, 0.248
    parts.append(add_prim("torus", "KW_CedarMainRing", cedar, loc=(0.0, wy, wz), rot_deg=(90, 0, 0), major_radius=wr, minor_radius=0.034, major_segments=36, minor_segments=12))

    # Spiraling intertwined cedar vine ribbon & golden shrine rope wrapping organically around the wreath ring!
    vine_pts = []
    rope_pts = []
    n_tw = 48
    for i in range(n_tw + 1):
        a = (i / float(n_tw)) * math.tau
        tw = a * 5.0
        r_v = wr + math.cos(tw) * 0.036
        y_v = wy + math.sin(tw) * 0.034
        vine_pts.append((math.cos(a) * r_v, y_v, wz + math.sin(a) * r_v))
        r_r = wr - math.cos(tw) * 0.034
        y_r = wy - math.sin(tw) * 0.032
        rope_pts.append((math.cos(a) * r_r, y_r, wz + math.sin(a) * r_r))
    parts.append(ch.build_loft_tube("KW_TwistedVine", cedar_lt, vine_pts, [0.013] * len(vine_pts), n_seg=8, closed_caps=False))
    parts.append(ch.build_loft_tube("KW_ShrineRope", rope, rope_pts, [0.010] * len(rope_pts), n_seg=8, closed_caps=False))

    # Velvety forest moss cushions & tiny bright cedar leaf tufts dotted lovingly around the wreath ring!
    for mi in range(12):
        ma = mi * math.tau / 12.0
        mx = math.cos(ma) * (wr + 0.012 * (1 if mi % 2 == 0 else -1))
        mz = wz + math.sin(ma) * (wr + 0.012 * (1 if mi % 2 == 0 else -1))
        my = wy + (0.020 if mi % 3 != 0 else -0.014)
        parts.append(add_soft_puff(f"KW_RingMoss_{mi}", moss if mi % 2 == 0 else leaf, (mx, my, mz), scale=(0.044, 0.032, 0.040), seed=5785 + mi, wob=0.15))
        if mi % 2 == 0:
            parts.append(add_prim(
                "sphere", f"KW_RingLeaf_{mi}", leaf,
                loc=(math.cos(ma + 0.16) * (wr + 0.044), wy + 0.014, wz + math.sin(ma + 0.16) * (wr + 0.044)),
                rot_deg=(12, -math.degrees(ma), 18),
                scale=(0.036, 0.012, 0.019), segments=10, ring_count=6,
            ))

    # 3. 3 Warm Glowing Paper Spirit Lanterns hung symmetrically around the mossy cedar ring!
    #    Top centerpiece lantern glowing inside upper wreath + Lower-Left & Lower-Right flanking lanterns!
    lantern_cfgs = [
        ("Top", 0.0, wy + 0.012, wz + wr - 0.012, 0.054, 0.056),
        ("LowL", -math.cos(math.radians(24.0)) * (wr + 0.022), wy + 0.014, wz - math.sin(math.radians(24.0)) * (wr + 0.022), 0.050, 0.054),
        ("LowR", math.cos(math.radians(24.0)) * (wr + 0.022), wy + 0.014, wz - math.sin(math.radians(24.0)) * (wr + 0.022), 0.050, 0.054),
    ]
    for ltag, lx, ly, lz_top, lrad, cord_l in lantern_cfgs:
        parts.extend([
            add_prim("cyl", f"KW_LanternCord_{ltag}", brass, loc=(lx, ly, lz_top - cord_l * 0.5), radius=0.008, depth=cord_l, vertices=8),
            add_prim("cone", f"KW_LanternCap_{ltag}", lantern_cap, loc=(lx, ly, lz_top - cord_l - 0.018), radius1=lrad * 1.15, radius2=0.016, depth=0.040, vertices=12),
            add_prim("sphere", f"KW_LanternOrb_{ltag}", lantern_glow, loc=(lx, ly, lz_top - cord_l - 0.070), scale=(lrad, lrad, lrad * 1.24), segments=16, ring_count=10),
            add_prim("torus", f"KW_LanternBandMid_{ltag}", lantern_cap, loc=(lx, ly, lz_top - cord_l - 0.070), major_radius=lrad * 1.02, minor_radius=0.007, major_segments=18, minor_segments=6),
            add_prim("torus", f"KW_LanternRimBot_{ltag}", brass, loc=(lx, ly, lz_top - cord_l - 0.128), major_radius=lrad * 0.72, minor_radius=0.009, major_segments=14, minor_segments=6),
            add_prim("sphere", f"KW_LanternTassel_{ltag}", rope, loc=(lx, ly, lz_top - cord_l - 0.154), scale=(0.013, 0.013, 0.022), segments=10, ring_count=6),
        ])

    # 4. 2 Tiny Smiling White Kodama Bobbleheads perched adorably on Upper-Left & Upper-Right ring arcs!
    #    100% clear behind hero's head & braids (Y_local = 0.192 -> Y_hero = 0.328m vs head back = 0.23m!)
    for ktag, kx, kz, kyaw, ktilt in [
        ("L", -0.178, wz + 0.196, 165.0, 14.0),
        ("R", 0.178, wz + 0.196, -165.0, -14.0),
    ]:
        parts.extend(add_mini_kodama(
            f"KW_Kodama_{ktag}", kodama_ivory, kodama_ink,
            (kx, wy + 0.008, kz), scale=0.42, yaw_deg=kyaw, head_tilt_deg=ktilt,
        ))

    joined = join_parts(parts, "KodamaLanternWreath", pivot=(0.0, 0.0, 0.0))
    _, bounds_gd, verify_info, size_bytes = export_r57_glb(
        [joined],
        "acc_back_kodama_lantern_wreath.glb",
        "AccBackKodamaLanternWreath_AO",
        ao_size=512,
        dist=0.28,
        expected_nodes=["KodamaLanternWreath"],
        required_mat_prefix="KodamaWreath_",
        skip_mat_keywords=("glow", "ink"),
    )

    return {
        "file": "acc_back_kodama_lantern_wreath.glb",
        "size_bytes": size_bytes,
        "bounds_gd": bounds_gd,
        "verify": verify_info,
        "untinted_prefix": "KodamaWreath_",
    }


# ===========================================================================
# SILENT CYCLES OPTIX VISUAL AUDIT SHEETS (%TEMP%/r57_previews/)
# ===========================================================================
def _setup_audit_scene(bg_col=(0.68, 0.84, 0.96), sun_energy=3.0):
    clear_scene()
    scene = bpy.context.scene
    world = bpy.data.worlds.new("R57AuditWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 0.95

    sun_d = bpy.data.lights.new("SunKey", "SUN")
    sun_d.energy = sun_energy
    sun_d.color = (1.0, 0.96, 0.86)
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(48), math.radians(14), math.radians(-32))
    scene.collection.objects.link(sun)

    fill_d = bpy.data.lights.new("FillArea", "AREA")
    fill_d.energy = 800.0
    fill_d.size = 8.0
    fill_d.color = (0.85, 0.93, 1.0)
    fill = bpy.data.objects.new("FillArea", fill_d)
    fill.location = (8.0, -7.0, 6.5)
    fill.rotation_euler = (math.radians(56), 0.0, math.radians(40))
    scene.collection.objects.link(fill)
    return scene


def _import_glb_into_slot(glb_path, parent_obj, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    holder = bpy.data.objects.new("Holder_" + os.path.basename(glb_path), None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = parent_obj
    holder.location = Vector(loc)
    holder.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    holder.scale = (scale, scale, scale)
    for r in roots:
        r.parent = holder
    return holder, added


def _render_cam(scene, loc, target, out_name, res=(1400, 950), lens=36.0, ortho_scale=None, samples=36):
    cam_d = bpy.data.cameras.new("AuditCam")
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.lens = lens
    cam = bpy.data.objects.new("AuditCam", cam_d)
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
    print(f"  [R57_PREVIEW] Rendered {out_png}")
    bpy.data.objects.remove(cam, do_unlink=True)
    return out_png


def render_all_r57_audit_sheets():
    # ------------------------------------------------------------------
    # Sheet 1: Zipline Anchor Tower + Zipline Trolley + Spirit Vault Gate
    #          (Closed & OPEN sliding doors!) + Golden Vault Key
    # ------------------------------------------------------------------
    scene = _setup_audit_scene((0.68, 0.84, 0.96), sun_energy=2.8)
    ground_mat = gmat("AuditGrass", (0.44, 0.66, 0.36), roughness=0.82)
    add_box("AuditFloor", ground_mat, -16.0, 16.0, -10.0, 10.0, -0.45, 0.0, bevel_w=0.0)

    slot_tower = bpy.data.objects.new("Slot_Tower", None)
    slot_tower.location = (-7.0, 0.0, 0.0)
    slot_tower.rotation_euler = (0, 0, math.radians(-26))
    scene.collection.objects.link(slot_tower)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_zipline_anchor_tower.glb"), slot_tower)

    # Zipline Trolley enlarged 2.4x on stone display plinth so details read crystal clear
    slot_trol = bpy.data.objects.new("Slot_Trolley", None)
    slot_trol.location = (-3.6, -1.8, 0.35)
    slot_trol.rotation_euler = (0, 0, math.radians(-30))
    scene.collection.objects.link(slot_trol)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_zipline_trolley.glb"), slot_trol, scale=2.4)

    # Golden Vault Key enlarged 2.2x floating beside Trolley
    slot_key = bpy.data.objects.new("Slot_Key", None)
    slot_key.location = (-1.6, -1.8, 1.50)
    slot_key.rotation_euler = (0, 0, math.radians(-22))
    scene.collection.objects.link(slot_key)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_golden_vault_key.glb"), slot_key, scale=2.2)

    # Spirit Vault Gate CLOSED (center-right)
    slot_vc = bpy.data.objects.new("Slot_VaultClosed", None)
    slot_vc.location = (2.6, 0.2, 0.0)
    slot_vc.rotation_euler = (0, 0, math.radians(14))
    scene.collection.objects.link(slot_vc)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_spirit_vault_gate.glb"), slot_vc)

    # Spirit Vault Gate OPEN (far right — doors slid +-1.35m along local X to audit clean pockets & hollow vestibule!)
    slot_vo = bpy.data.objects.new("Slot_VaultOpen", None)
    slot_vo.location = (9.2, 0.2, 0.0)
    slot_vo.rotation_euler = (0, 0, math.radians(18))
    scene.collection.objects.link(slot_vo)
    _, vo_objs = _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_spirit_vault_gate.glb"), slot_vo)
    for ob in vo_objs:
        if "VaultDoorL" in ob.name:
            ob.location.x -= 1.35
        elif "VaultDoorR" in ob.name:
            ob.location.x += 1.35

    _render_cam(scene, (1.4, -24.5, 6.2), (1.4, 0.0, 2.3), "sheet1_zipline_vault_key.png", res=(1600, 960), lens=35.0)

    # ------------------------------------------------------------------
    # Sheet 2: Enterable #14 Ancient Kodama Cedar Treehouse (Front + Stair Side)
    # ------------------------------------------------------------------
    scene = _setup_audit_scene((0.66, 0.84, 0.94), sun_energy=2.8)
    ground_mat = gmat("AuditGrassTH", (0.36, 0.62, 0.30), roughness=0.84)
    add_box("AuditFloorTH", ground_mat, -18.0, 18.0, -14.0, 14.0, -0.65, 0.0, bevel_w=0.0)

    s_th1 = bpy.data.objects.new("Slot_TH_Front", None)
    s_th1.location = (-5.8, 0.0, 0.0)
    s_th1.rotation_euler = (0, 0, math.radians(-24))
    scene.collection.objects.link(s_th1)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_enterable_kodama_treehouse.glb"), s_th1)

    s_th2 = bpy.data.objects.new("Slot_TH_Stairs", None)
    s_th2.location = (5.8, 0.0, 0.0)
    s_th2.rotation_euler = (0, 0, math.radians(-116))
    scene.collection.objects.link(s_th2)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_enterable_kodama_treehouse.glb"), s_th2)

    _render_cam(scene, (0.0, -22.0, 7.6), (0.0, 0.0, 3.3), "sheet2_kodama_treehouse.png", res=(1600, 960), lens=38.0)

    # ------------------------------------------------------------------
    # Sheet 3: Enterable #15 Oasis Starlight Desert Tea Inn (Front + Stair/Rear)
    # ------------------------------------------------------------------
    scene = _setup_audit_scene((0.86, 0.88, 0.95), sun_energy=3.0)
    sand_mat = gmat("AuditSand", (0.86, 0.74, 0.50), roughness=0.86)
    add_box("AuditFloorDTI", sand_mat, -18.0, 18.0, -14.0, 14.0, -0.60, 0.0, bevel_w=0.0)

    s_dti1 = bpy.data.objects.new("Slot_DTI_Front", None)
    s_dti1.location = (-6.2, 0.0, 0.0)
    s_dti1.rotation_euler = (0, 0, math.radians(-26))
    scene.collection.objects.link(s_dti1)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_enterable_desert_tea_inn.glb"), s_dti1)

    s_dti2 = bpy.data.objects.new("Slot_DTI_RearStairs", None)
    s_dti2.location = (6.2, 0.0, 0.0)
    s_dti2.rotation_euler = (0, 0, math.radians(-128))
    scene.collection.objects.link(s_dti2)
    _import_glb_into_slot(os.path.join(OUT_DIR, "ghibli_enterable_desert_tea_inn.glb"), s_dti2)

    _render_cam(scene, (0.0, -23.0, 7.2), (0.0, 0.0, 2.8), "sheet3_desert_tea_inn.png", res=(1600, 960), lens=38.0)

    # ------------------------------------------------------------------
    # Sheet 4: Fashion Fit Audit —
    #   Top row:    chicken_outfit_frog_raincoat overlaid on chicken_royal.glb
    #               (WITH 3-lobe comb left VISIBLE!) from Front, 3/4, Back-Side!
    #   Bottom row: acc_back_kodama_lantern_wreath on RoyalHeroine.glb
    #               from Back, Back-3/4, and Side-Rear (auditing flush spine_03!)
    # ------------------------------------------------------------------
    scene = _setup_audit_scene((0.88, 0.92, 0.94), sun_energy=2.4)
    ped_mat = gmat("AuditPed", (0.74, 0.82, 0.68), roughness=0.74)

    chick_glb = os.path.join(OUT_DIR, "chicken_royal.glb")
    frog_glb = os.path.join(OUT_DIR, "chicken_outfit_frog_raincoat.glb")
    heroine_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "RoyalHeroine.glb")
    wreath_glb = os.path.join(OUT_DIR, "acc_back_kodama_lantern_wreath.glb")

    # Top row (Z = +0.88): Frog Raincoat on chicken_royal.glb (Front, 3/4, Back-Side showing tail cutout!)
    for idx, (gx, yaw) in enumerate([(-1.45, 0.0), (0.0, -34.0), (1.45, 142.0)]):
        slot = bpy.data.objects.new(f"FrogSlot_{idx}", None)
        slot.location = (gx, 0.0, 0.88)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_into_slot(chick_glb, slot)
        # Delete ONLY mini royal crown faces; LEAVE 3-lobe comb VISIBLE on purpose to verify ZERO comb poke-through!
        for ob in c_objs:
            if ob.type == "MESH" and ob.data:
                if any(m and "crown" in m.name.lower() for m in ob.data.materials):
                    bpy.ops.object.select_all(action="DESELECT")
                    ob.select_set(True)
                    bpy.context.view_layer.objects.active = ob
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.select_all(action="DESELECT")
                    bpy.ops.object.mode_set(mode="OBJECT")
                    for p in ob.data.polygons:
                        m = ob.data.materials[p.material_index] if p.material_index < len(ob.data.materials) else None
                        if m and "crown" in m.name.lower():
                            p.select = True
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.delete(type="FACE")
                    bpy.ops.object.mode_set(mode="OBJECT")
        _import_glb_into_slot(frog_glb, slot)
        add_prim("cyl", f"FrogPed_{idx}", ped_mat, loc=(gx, 0.0, 0.85), radius=0.52, depth=0.06, vertices=24)

    # Bottom row (Z = -0.96): Kodama Lantern Wreath on RoyalHeroine.glb (Back 180, Back-3/4 142, Side-Rear 102!)
    for idx, (gx, yaw) in enumerate([(-1.45, 180.0), (0.0, 142.0), (1.45, 102.0)]):
        slot = bpy.data.objects.new(f"WreathSlot_{idx}", None)
        slot.location = (gx, 0.0, -0.96)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_into_slot(heroine_glb, slot)
        for ob in h_objs:
            if any(s in ob.name for s in ["HeroCape", "CapeBorder"]):
                ob.hide_render = True
                ob.hide_viewport = True
        # Exact skin_applier.gd default spine_03 back socket for Female:
        #   Godot f_pos=(0, 0.010, -0.155) on spine_03 (y=0.98) -> Blender (0.0, +0.155, 0.990), scale=0.90
        _import_glb_into_slot(wreath_glb, slot, loc=(0.0, 0.155, 0.990), scale=0.90)
        add_prim("cyl", f"WreathPed_{idx}", ped_mat, loc=(gx, 0.0, -0.99), radius=0.52, depth=0.06, vertices=24)

    _render_cam(scene, (0.0, -7.8, 0.65), (0.0, 0.0, 0.65), "sheet4_fashion_frog_wreath_fit.png", res=(1600, 1200), ortho_scale=5.05, samples=44)


def main():
    only = {a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")}
    specs = {}
    builders = [
        ("zipline_tower", build_zipline_anchor_tower),
        ("zipline_trolley", build_zipline_trolley),
        ("spirit_vault", build_spirit_vault_gate),
        ("vault_key", build_golden_vault_key),
        ("kodama_treehouse", build_enterable_kodama_treehouse),
        ("desert_tea_inn", build_enterable_desert_tea_inn),
        ("frog_raincoat", build_chicken_frog_raincoat),
        ("kodama_wreath", build_kodama_lantern_wreath),
    ]
    for key, fn in builders:
        if only and key not in only:
            continue
        print(f"\n[R57_WORLD] === Building {key} ===")
        specs[key] = fn()

    if "--render-previews" in sys.argv:
        print("\n[R57_WORLD] === Rendering Silent Cycles Visual Audit Sheets ===")
        render_all_r57_audit_sheets()

    print("\n================ R57_GODOT_COLLIDER_SPECS_JSON ================")
    print(json.dumps(specs, indent=2))
    print("================ END_R57_GODOT_COLLIDER_SPECS ================\n")
    print("[R57_WORLD] ALL REQUESTED ROUND 57 STUDIO GHIBLI GLBs EXPORTED & VERIFIED CLEANLY!")


if __name__ == "__main__":
    main()
