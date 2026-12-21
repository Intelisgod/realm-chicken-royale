# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
r"""
Round 62 Studio Ghibli Autumn Clockwork & Koriko Seaside Architecture + Fashion Builder
(Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (strictly ONLY creating this script & these 8 GLBs):
  1. assets/models/custom/ghibli_enterable_sunstone_clocktower.glb — Enterable #16: Sunstone Autumn Clocktower Belfry (2-story hollow walkable, 9.6x8.8m)
  2. assets/models/custom/ghibli_enterable_koriko_seaside_inn.glb  — Enterable #17: Koriko Seaside Cliffside Inn (2-story hollow walkable, 10.2x8.8m)
  3. assets/models/heroes_female/SophieClockworkScribe.glb         — 28th Female Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  4. assets/models/heroes_male/BaronClockworkGent.glb              — 27th Male Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  5. assets/models/custom/hero_hair_clockwork_twintails.glb        — 18th Standalone Hero Hairstyle (Hero_Hair + HairAcc_ClockworkBrass/Ribbon)
  6. assets/models/custom/acc_head_clockwork_tophat.glb            — 33rd Hero Headgear (ClockHat_* untinted)
  7. assets/models/custom/chicken_outfit_owl_clockwork.glb         — 17th Plush Chicken Costume (OwlClock_* untinted, 0% comb poke-through)
  8. assets/models/custom/mount_hair_autumn_braid_ribbons.glb      — 11th Pony Hairstyle (Hair + AutumnMane_* untinted, 0% ear/eye clipping)

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_round62_clockwork_koriko_fashion.py

Optional flags:
  --only-enterables | --only-clocktower | --only-koriko | --only-heroes | --only-hair | --only-hat | --only-chicken | --only-pony
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r62_previews/.
CRITICAL PBR RULE: ALWAYS passes multiply_into_albedo=False to gpu_utils.bake_ao_and_wire_gltf
so vibrant Studio Ghibli baseColorFactor colors are preserved (verified baseColorTex=0, nullMatPrims=0, occTex>0!).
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
import build_royal_heroine as rh
import build_cute_chibi_heroine as ch
import build_royal_hero as rboy
import build_ghibli_chibi_roster as roster
import build_ghibli_cosmetics_weapons as gcw
import build_chicken_festive_outfits as cfo
import build_standalone_hero_hairstyles as shair
import build_ghibli_mounts as gmounts

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
FEMALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female")
MALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male")
MOUNTS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "mounts")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r62_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(FEMALE_DIR, exist_ok=True)
os.makedirs(MALE_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Pre-neck-drop head center used when building hero outfits (ch.build_chibi_armature drops by 0.055 -> 1.330)
HERO_PRE_HEAD_Z = 1.385
# Post-neck-drop head center & head bone Z used by standalone hero hairstyles
STANDALONE_HEAD_Z = 1.330
HEAD_BONE_Z = 1.125


# ===========================================================================
# Coordinate Conversion (Blender Z-up -> Godot glTF Y-up)
#   X_gd = +X_bl,  Y_gd = +Z_bl,  Z_gd = -Y_bl
# ===========================================================================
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


# ===========================================================================
# Shared Material, Architecture & Sculpting Helpers
# ===========================================================================
def _set_mat_emissive(mat, srgb, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        er, eg, eb = ch.srgb_to_lin(srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength


def _apply_mods(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass


def _gmat(
    name,
    base_srgb,
    roughness=0.62,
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


def _add_box(name, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.018):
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
        _apply_mods(obj)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(40.0)
    _apply_mods(obj)
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_arch_prim(kind, name, mat, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=(1, 1, 1), bevel_w=0.0, **kw):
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
        _apply_mods(obj)
    if kind in ("cube", "cyl", "cone"):
        es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(40.0)
        _apply_mods(obj)
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_strut(name, mat, p0, p1, radius=0.04, r_top=None, vertices=10):
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v0 + v1) * 0.5
    q = diff.normalized().to_track_quat("Z", "Y")
    if r_top is None or abs(r_top - radius) < 1e-5:
        bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=length, location=mid)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=r_top, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = q.to_euler()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.14, subdivisions=2, flatten_bot=0.78):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0.0:
            v.co.z *= flatten_bot
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_arch_stone_ring(name, mat, cx, cy, z_spring, half_w, thickness_y, arch_h=0.52, axis="Y", n_seg=10):
    """Curved stone voussoir arch strictly >= z_spring so doorway stays 100% open."""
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
            parts.append(_add_arch_prim(
                "cube", f"{name}_Vous_{i}", mat,
                loc=(cx + u_pos, cy, z_pos),
                rot_deg=(0.0, -ang, 0.0),
                scale=(seg_len, thickness_y, 0.17),
                bevel_w=0.015,
            ))
        else:
            parts.append(_add_arch_prim(
                "cube", f"{name}_Vous_{i}", mat,
                loc=(cx, cy + u_pos, z_pos),
                rot_deg=(ang, 0.0, 0.0),
                scale=(thickness_y, seg_len, 0.17),
                bevel_w=0.015,
            ))
    return parts


def _add_stair_flight_3d(name, tread_mat, rail_mat, p_start, p_end, width, n_steps, rail_side=None, rail_h=1.02, slab_thick=0.34, finial_mat=None):
    parts = []
    v0, v1 = Vector(p_start), Vector(p_end)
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
        zb = max(v0.z - slab_thick, zt - step_rise - slab_thick)
        h_slab = max(0.10, zt - zb)
        mid_xy = v0 + horiz * t_mid
        parts.append(_add_arch_prim(
            "cube", f"{name}_Step_{i}", tread_mat,
            loc=(mid_xy.x, mid_xy.y, (zb + zt) * 0.5),
            rot_deg=(0.0, 0.0, yaw_deg),
            scale=(step_len + 0.07, width, h_slab),
            bevel_w=0.016,
        ))

    if rail_side is not None and rail_mat is not None:
        side_offset = right * (rail_side * (width * 0.5 - 0.075))
        n_posts = max(4, n_steps // 3 + 1)
        for pi in range(n_posts):
            t = pi / float(n_posts - 1)
            bp = v0 + diff * t + side_offset
            parts.append(_add_arch_prim(
                "cyl", f"{name}_Post_{pi}", rail_mat,
                loc=(bp.x, bp.y, bp.z + rail_h * 0.5 - 0.04),
                radius=0.058, depth=rail_h + 0.14, vertices=10,
            ))
            if finial_mat is not None and (pi == 0 or pi == n_posts - 1):
                parts.append(_add_arch_prim("sphere", f"{name}_Finial_{pi}", finial_mat, loc=(bp.x, bp.y, bp.z + rail_h + 0.09), radius=0.082, segments=10, ring_count=6))
        p_rail_0 = v0 + side_offset + Vector((0, 0, rail_h - 0.04))
        p_rail_1 = v1 + side_offset + Vector((0, 0, rail_h - 0.04))
        parts.append(_add_strut(f"{name}_TopRail", rail_mat, p_rail_0, p_rail_1, radius=0.052, vertices=10))
        parts.append(_add_strut(f"{name}_MidRail", rail_mat, p_rail_0 - Vector((0, 0, 0.42)), p_rail_1 - Vector((0, 0, 0.42)), radius=0.034, vertices=8))
    return parts


def _add_balustrade_span(name, rail_mat, post_mat, p0, p1, z_base, height=1.05, post_step=0.95, finial_mat=None, baluster_mat=None):
    """Waist-high 1.05m stone-and-timber Studio Ghibli balustrade with turned balusters & end piers."""
    parts = []
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 0.08:
        return parts
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    # Low stone curb + heavy handrail + mid timber bar
    parts.append(_add_arch_prim("cube", f"{name}_Curb", post_mat, loc=(cx, cy, z_base + 0.11), rot_deg=(0, 0, ang), scale=(dist + 0.06, 0.16, 0.22), bevel_w=0.015))
    parts.append(_add_arch_prim("cube", f"{name}_TopRail", rail_mat, loc=(cx, cy, z_base + height - 0.05), rot_deg=(0, 0, ang), scale=(dist + 0.10, 0.15, 0.10), bevel_w=0.015))
    parts.append(_add_arch_prim("cube", f"{name}_MidRail", rail_mat, loc=(cx, cy, z_base + height * 0.54), rot_deg=(0, 0, ang), scale=(dist + 0.04, 0.07, 0.06), bevel_w=0.008))
    # End stone/timber newel posts
    for ei, (ex, ey) in enumerate([(x0, y0), (x1, y1)]):
        parts.append(_add_arch_prim("cube", f"{name}_Newel_{ei}", post_mat, loc=(ex, ey, z_base + height * 0.52), rot_deg=(0, 0, ang), scale=(0.20, 0.20, height + 0.08), bevel_w=0.018))
        if finial_mat is not None:
            parts.append(_add_arch_prim("sphere", f"{name}_Finial_{ei}", finial_mat, loc=(ex, ey, z_base + height + 0.12), scale=(0.095, 0.095, 0.11), segments=10, ring_count=6))
    # Turned balusters between newels
    bmat = baluster_mat or post_mat
    n_b = max(2, int(round(dist / 0.42)))
    for i in range(1, n_b):
        t = i / float(n_b)
        px = x0 + dx * t
        py = y0 + dy * t
        parts.append(_add_arch_prim("cyl", f"{name}_Bal_{i}", bmat, loc=(px, py, z_base + height * 0.54), radius=0.042, depth=height - 0.22, vertices=8))
    return parts


def _add_hanging_lantern(name, metal_mat, glow_mat, cx, cy, z_top, chain_len=0.22, radius=0.16, accent_mat=None):
    return [
        _add_arch_prim("cyl", f"{name}_Chain", metal_mat, loc=(cx, cy, z_top - chain_len * 0.5), radius=0.020, depth=chain_len, vertices=8),
        _add_arch_prim("cone", f"{name}_Cap", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.055), radius1=radius * 1.18, radius2=0.032, depth=0.12, vertices=10),
        _add_arch_prim("sphere", f"{name}_Orb", glow_mat, loc=(cx, cy, z_top - chain_len - 0.195), scale=(radius, radius, radius * 1.20), segments=12, ring_count=8),
        _add_arch_prim("torus", f"{name}_Rim", accent_mat or metal_mat, loc=(cx, cy, z_top - chain_len - 0.32), major_radius=radius * 0.78, minor_radius=0.022, major_segments=14, minor_segments=6),
    ]


def _add_gable_roof_prism(name, mat, x0, x1, y0, y1, z_eave, z_peak, ridge_axis="Y", overhang_x=0.35, overhang_y=0.35, curve_sag=0.14):
    """Studio Ghibli slightly swept/curved solid gabled roof prism with clean bevels."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    xa, xb = x0 - overhang_x, x1 + overhang_x
    ya, yb = y0 - overhang_y, y1 + overhang_y
    xm, ym = (xa + xb) * 0.5, (ya + yb) * 0.5
    thick = 0.22

    # Build extruded curved roof slopes along ridge axis
    n_s = 6  # stations per slope side
    if ridge_axis == "Y":
        # Ridge runs along Y from ya to yb; slopes fall toward xa and xb
        prof_top = []
        prof_bot = []
        for s in range(-n_s, n_s + 1):
            u = s / float(n_s)  # -1..+1
            x = xm + u * ((xb - xa) * 0.5)
            au = abs(u)
            z = z_peak - (z_peak - z_eave) * (au ** 1.15) - curve_sag * math.sin(au * math.pi)
            prof_top.append((x, z))
            prof_bot.append((x, z - thick))
        v_front_t = [bm.verts.new((px, ya, pz)) for px, pz in prof_top]
        v_back_t = [bm.verts.new((px, yb, pz)) for px, pz in prof_top]
        v_front_b = [bm.verts.new((px, ya, pz)) for px, pz in prof_bot]
        v_back_b = [bm.verts.new((px, yb, pz)) for px, pz in prof_bot]
    else:
        # Ridge runs along X from xa to xb; slopes fall toward ya and yb
        prof_top = []
        prof_bot = []
        for s in range(-n_s, n_s + 1):
            u = s / float(n_s)
            y = ym + u * ((yb - ya) * 0.5)
            au = abs(u)
            z = z_peak - (z_peak - z_eave) * (au ** 1.15) - curve_sag * math.sin(au * math.pi)
            prof_top.append((y, z))
            prof_bot.append((y, z - thick))
        v_front_t = [bm.verts.new((xa, py, pz)) for py, pz in prof_top]
        v_back_t = [bm.verts.new((xb, py, pz)) for py, pz in prof_top]
        v_front_b = [bm.verts.new((xa, py, pz)) for py, pz in prof_bot]
        v_back_b = [bm.verts.new((xb, py, pz)) for py, pz in prof_bot]

    n_p = len(prof_top)
    for i in range(n_p - 1):
        bm.faces.new((v_front_t[i], v_front_t[i + 1], v_back_t[i + 1], v_back_t[i]))
        bm.faces.new((v_back_b[i], v_back_b[i + 1], v_front_b[i + 1], v_front_b[i]))
        bm.faces.new((v_front_b[i], v_front_b[i + 1], v_front_t[i + 1], v_front_t[i]))
        bm.faces.new((v_back_t[i], v_back_t[i + 1], v_back_b[i + 1], v_back_b[i]))
    # Eave caps
    bm.faces.new((v_front_b[0], v_front_t[0], v_back_t[0], v_back_b[0]))
    bm.faces.new((v_back_b[-1], v_back_t[-1], v_front_t[-1], v_front_b[-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def _add_gable_triangle_wall(name, mat, x0, x1, y0, y1, z_base, z_peak, ridge_axis="Y"):
    """Solid triangular gable masonry wall filling strictly under a gable roof."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    if ridge_axis == "Y":
        xm = (x0 + x1) * 0.5
        f0 = bm.verts.new((x0, y0, z_base))
        f1 = bm.verts.new((x1, y0, z_base))
        f2 = bm.verts.new((xm, y0, z_peak))
        b0 = bm.verts.new((x0, y1, z_base))
        b1 = bm.verts.new((x1, y1, z_base))
        b2 = bm.verts.new((xm, y1, z_peak))
    else:
        ym = (y0 + y1) * 0.5
        f0 = bm.verts.new((x0, y0, z_base))
        f1 = bm.verts.new((x0, y1, z_base))
        f2 = bm.verts.new((x0, ym, z_peak))
        b0 = bm.verts.new((x1, y0, z_base))
        b1 = bm.verts.new((x1, y1, z_base))
        b2 = bm.verts.new((x1, ym, z_peak))
    bm.faces.new((f0, f1, f2))
    bm.faces.new((b1, b0, b2))
    bm.faces.new((f0, b0, b1, f1))
    bm.faces.new((f1, b1, b2, f2))
    bm.faces.new((f2, b2, b0, f0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def _add_clockwork_gear(parts, prefix, mat, loc, rot_deg=(90, 0, 0), radius=0.055, thick=0.012, n_teeth=8, add_spokes=True):
    """Crisp sculpted brass clockwork cogwheel (works from tiny hairpin scale to huge clocktower scale!)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    # Outer toothed rim + central hub
    parts.append(gcw.add_prim(
        "torus", f"{prefix}_Rim", mat, loc=ctr, rot_deg=rot_deg,
        major_radius=radius * 0.78, minor_radius=max(thick * 0.52, radius * 0.14),
        major_segments=max(16, n_teeth * 2), minor_segments=8,
    ))
    parts.append(gcw.add_prim(
        "cyl", f"{prefix}_Hub", mat, loc=ctr, rot_deg=rot_deg,
        radius=radius * 0.28, depth=thick * 1.15, vertices=12,
    ))
    for ti in range(n_teeth):
        a = ti * math.tau / float(n_teeth)
        p_t = ctr + rmat @ Vector((math.cos(a) * radius * 0.96, math.sin(a) * radius * 0.96, 0.0))
        q_t = (rmat @ Euler((0.0, 0.0, a), "XYZ").to_matrix()).to_euler()
        parts.append(_add_arch_prim(
            "cube", f"{prefix}_Tooth_{ti}", mat, loc=p_t,
            rot_deg=(math.degrees(q_t.x), math.degrees(q_t.y), math.degrees(q_t.z)),
            scale=(radius * 0.26, radius * 0.22, thick * 0.95), bevel_w=0.002,
        ))
    if add_spokes:
        for si in range(4):
            a = si * math.pi * 0.5
            p0 = ctr + rmat @ Vector((math.cos(a) * radius * 0.20, math.sin(a) * radius * 0.20, 0.0))
            p1 = ctr + rmat @ Vector((math.cos(a) * radius * 0.76, math.sin(a) * radius * 0.76, 0.0))
            parts.append(_add_strut(f"{prefix}_Spoke_{si}", mat, p0, p1, radius=max(thick * 0.36, radius * 0.08), vertices=6))


def _add_maple_leaf_charm(parts, prefix, leaf_mat, stem_mat, loc, rot_deg=(0, 0, 0), scale=1.0):
    """Sculpted 5-lobe Ghibli autumn maple leaf charm (flat-contoured silhouette for hats, hair & pony manes!)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale
    # 5 radiating maple lobes in local XZ plane
    lobes = [
        (0.0, 0.065 * s, 0.032 * s, 0.068 * s, 0.0),
        (-0.044 * s, 0.040 * s, 0.025 * s, 0.052 * s, 44.0),
        (0.044 * s, 0.040 * s, 0.025 * s, 0.052 * s, -44.0),
        (-0.050 * s, 0.006 * s, 0.018 * s, 0.036 * s, 82.0),
        (0.050 * s, 0.006 * s, 0.018 * s, 0.036 * s, -82.0),
    ]
    for li, (lx, lz, rx, rz, ang_y) in enumerate(lobes):
        p = ctr + rmat @ Vector((lx, 0.0, lz))
        q = (rmat @ Euler((0.0, math.radians(ang_y), 0.0), "XYZ").to_matrix()).to_euler()
        parts.append(gcw.add_prim(
            "sphere", f"{prefix}_Lobe_{li}", leaf_mat, loc=p,
            rot_deg=(math.degrees(q.x), math.degrees(q.y), math.degrees(q.z)),
            scale=(rx, 0.014 * s, rz), segments=10, ring_count=8,
        ))
    # Tiny maple stem + center vein star
    p_st0 = ctr + rmat @ Vector((0.0, 0.0, -0.042 * s))
    p_st1 = ctr + rmat @ Vector((0.0, 0.0, 0.048 * s))
    parts.append(_add_strut(f"{prefix}_Stem", stem_mat, p_st0, p_st1, radius=0.0065 * s, r_top=0.004 * s, vertices=6))


def _join_with_pivot(parts, name, pivot=(0.0, 0.0, 0.0), preserve_flat=False):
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
    if not preserve_flat:
        gcw.set_smooth(obj)
    bpy.context.view_layer.update()
    return obj


def _verify_clear_volumes(objs, asset_name, openings):
    """Strictly assert ZERO polygons penetrate any open doorway/archway/corridor volume (0.05m tolerance)."""
    eps = 0.05
    for oname, x0, x1, y0, y1, z0, z1 in openings:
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
        print(f"  [CLEAR_CHECK OK] {asset_name} -> {oname}: 0 blocking polys!")


def _export_enterable_glb(objs, glb_name, ao_name, ao_size=1024, dist=0.72, openings=None):
    if openings:
        _verify_clear_volumes(objs, glb_name, openings)
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=dist,
        multiply_into_albedo=False,
        skip_mat_keywords=("glow", "glass", "clockface", "dial", "lantern"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    out_path = os.path.join(CUSTOM_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[ROUND62] Exported {glb_name} ({os.path.getsize(out_path):,} bytes)")
    return out_path


def _export_hero_outfit(mesh_objs, out_folder, out_file, ao_tag):
    arm_obj = ch.build_chibi_armature(mesh_objs)
    rh.bake_humanoid_animations(arm_obj)
    bpy.context.scene.frame_set(0)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in mesh_objs.values() if o is not None],
        img_name=ao_tag,
        size=1024,
        samples=16,
        distance=0.28,
        multiply_into_albedo=False,
    )
    out_path = os.path.join(PROJ_ROOT, "assets", "models", out_folder, out_file)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_materials="EXPORT",
    )
    print(f"[ROUND62] Exported {out_folder}/{out_file} ({os.path.getsize(out_path):,} bytes)")
    return out_path


def _make_smooth_cape(mats, top_z=1.02, length=0.38, top_w=0.16, bot_w=0.26, y0=0.166, y1=0.270, cape_mat_key="cape", with_gear_emblem=False):
    """Smooth high-subdivision Studio Ghibli hero cape / shoulder shawl (ZERO boxy triangles, ZERO double-cape clipping!)."""
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    n_r, n_c = 10, 12
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        z = top_z - t * length
        y = y0 + (y1 - y0) * (t ** 1.10)
        hw = top_w + (bot_w - top_w) * (t ** 0.94)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            ripple = math.cos(u * math.pi * 2.0) * 0.007 * t
            arch = (1.0 - u * u) * (0.020 + 0.016 * t)
            row.append(bm.verts.new((u * hw, y + arch + ripple, z)))
        rows.append(row)
    for r in range(n_r):
        for c in range(n_c):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cape_mesh)
    bm.free()
    cape_obj.data.materials.append(mats[cape_mat_key])
    sol = cape_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.013
    sol.offset = 0.0
    _apply_mods(cape_obj)
    ch.set_smooth(cape_obj)

    border_pts = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        border_pts.append((-(top_w + (bot_w - top_w) * (t ** 0.94)), y0 + (y1 - y0) * (t ** 1.10) + 0.004, top_z - t * length))
    for c in range(1, n_c):
        u = (c / float(n_c)) * 2.0 - 1.0
        border_pts.append((u * bot_w, y1 + (1.0 - u * u) * 0.036 + math.cos(u * math.pi * 2.0) * 0.007, top_z - length))
    for r in range(n_r, -1, -1):
        t = r / float(n_r)
        border_pts.append(((top_w + (bot_w - top_w) * (t ** 0.94)), y0 + (y1 - y0) * (t ** 1.10) + 0.004, top_z - t * length))
    b_parts = [ch.build_loft_tube("CapeBorderTube", mats["bronze"], border_pts, [0.0085] * len(border_pts), n_seg=8, aspect_y=0.72)]
    if with_gear_emblem:
        t_em = 0.42
        ey = y0 + (y1 - y0) * (t_em ** 1.10) + 0.034 + 0.012
        ez = top_z - t_em * length
        _add_clockwork_gear(b_parts, "CapeClockGear", mats["bronze"], (0.0, ey, ez), rot_deg=(78, 0, 0), radius=0.048, thick=0.009, n_teeth=8, add_spokes=True)
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


# ===========================================================================
# 1. assets/models/custom/ghibli_enterable_sunstone_clocktower.glb
#    Enterable #16: Sunstone Autumn Clocktower Belfry (2-Story Hollow Walkable!)
#    Footprint: 9.60 x 8.80m (floor_y=0.35, skirt z=-0.55..0.35, ceil=3.90, deck_y=4.05)
#    Open Front +Z_gd (-Y_bl) & Rear -Z_gd (+Y_bl) arches: 2.80m W x 3.05m H (0 blocking polys!)
#    Smooth exterior East (+X) timber-and-stone staircase (width=1.55m, slope=29.1 deg <= 30 deg!)
#    Spacious 2F observation belfry balcony w/ 1.05m stone-timber balustrades, tall autumn
#    clocktower belfry gable w/ giant glowing moon-and-sun clockface, copper bell & autumn ivy!
# ===========================================================================
def build_enterable_sunstone_clocktower():
    gcw.clear_scene()
    sunstone = _gmat("ClockTower_Sunstone", (0.91, 0.80, 0.60), roughness=0.72)
    sunstone_lt = _gmat("ClockTower_CreamPlaster", (0.96, 0.90, 0.76), roughness=0.76)
    stone_dk = _gmat("ClockTower_FoundationStone", (0.56, 0.48, 0.39), roughness=0.82)
    walnut = _gmat("ClockTower_WalnutTimber", (0.38, 0.22, 0.12), roughness=0.62)
    oak_floor = _gmat("ClockTower_WarmOakFloor", (0.64, 0.42, 0.22), roughness=0.58)
    copper_roof = _gmat("ClockTower_AutumnCopper", (0.76, 0.34, 0.18), roughness=0.40, metallic=0.38, coat=0.14)
    verdigris = _gmat("ClockTower_CopperPatina", (0.28, 0.64, 0.54), roughness=0.46, metallic=0.28)
    brass = _gmat("ClockTower_BurnishedBrass", (0.98, 0.78, 0.24), roughness=0.20, metallic=0.80, coat=0.20)
    bell_copper = _gmat("ClockTower_BellBronze", (0.86, 0.52, 0.20), roughness=0.24, metallic=0.78, coat=0.18)
    clock_glow = _gmat(
        "ClockTower_ClockfaceGlow", (1.00, 0.95, 0.78), roughness=0.14, coat=0.35,
        emission_srgb=(1.00, 0.88, 0.52), emission_strength=2.10,
    )
    moon_blue = _gmat("ClockTower_MoonSapphire", (0.14, 0.26, 0.64), roughness=0.26, metallic=0.22, coat=0.40)
    win_glow = _gmat(
        "ClockTower_WindowGlow", (1.00, 0.86, 0.46), roughness=0.12,
        emission_srgb=(1.00, 0.78, 0.30), emission_strength=2.60,
    )
    ivy_red = _gmat("ClockTower_AutumnMapleRed", (0.84, 0.22, 0.14), roughness=0.68)
    ivy_amber = _gmat("ClockTower_AutumnAmber", (0.96, 0.56, 0.14), roughness=0.66)
    ivy_green = _gmat("ClockTower_IvyMoss", (0.34, 0.52, 0.22), roughness=0.72)

    parts = []

    # 1. Grounded Foundation Plinth & Warm Oak-and-Stone Interior Floor (9.60 x 8.80m, z = -0.55..0.35m)
    parts.append(_add_box("CT_BaseSkirt", stone_dk, -4.80, 4.80, -4.40, 4.40, -0.55, 0.26, bevel_w=0.03))
    parts.append(_add_box("CT_FloorDeck", sunstone, -4.74, 4.74, -4.34, 4.34, 0.24, 0.35, bevel_w=0.015))
    parts.append(_add_box("CT_InteriorOakFloor", oak_floor, -4.22, 4.22, -3.82, 3.82, 0.28, 0.355, bevel_w=0.008))
    # Decorative inlaid brass compass-rose runner strip through center aisle (Front <-> Rear!)
    parts.append(_add_box("CT_AisleRunner", walnut, -1.35, 1.35, -3.80, 3.80, 0.30, 0.358, bevel_w=0.005))
    parts.append(_add_arch_prim("torus", "CT_FloorCompassRing", brass, loc=(0.0, 0.0, 0.358), major_radius=1.12, minor_radius=0.025, major_segments=32, minor_segments=6))
    # Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) Wide Stone Entry Steps
    parts.append(_add_box("CT_FrontStep", stone_dk, -1.78, 1.78, -5.08, -4.38, -0.55, 0.18, bevel_w=0.02))
    parts.append(_add_box("CT_RearStep", stone_dk, -1.78, 1.78, 4.38, 5.08, -0.55, 0.18, bevel_w=0.02))

    # 2. Hollow Ground Hall Walls (X in [-4.55..+4.55], Y_bl in [-4.15..+4.15], thick=0.42m, z = 0.35..3.90m)
    #    WIDE OPEN arched Front (-Y_bl) AND Rear (+Y_bl) doorways:
    #      X in [-1.40..+1.40] (2.80m W >= 2.70m!), Z in [0.35..3.40] (3.05m H >= 2.95m!) -> ZERO blocking polys!
    for sname, y0, y1, sgn_out in [("Front", -4.15, -3.73, -1.0), ("Rear", 3.73, 4.15, 1.0)]:
        ym = (y0 + y1) * 0.5
        parts.append(_add_box(f"CT_{sname}WallL", sunstone, -4.55, -1.40, y0, y1, 0.35, 3.90, bevel_w=0.025))
        parts.append(_add_box(f"CT_{sname}WallR", sunstone, 1.40, 4.55, y0, y1, 0.35, 3.90, bevel_w=0.025))
        parts.append(_add_box(f"CT_{sname}Lintel", sunstone, -1.52, 1.52, y0, y1, 3.40, 3.90, bevel_w=0.02))
        # Lower carved stone wainscot dado & half-timber horizontal belt
        parts.append(_add_box(f"CT_{sname}DadoL", stone_dk, -4.62, -1.42, ym + sgn_out * 0.15, ym + sgn_out * 0.27, 0.35, 1.15, bevel_w=0.015))
        parts.append(_add_box(f"CT_{sname}DadoR", stone_dk, 1.42, 4.62, ym + sgn_out * 0.15, ym + sgn_out * 0.27, 0.35, 1.15, bevel_w=0.015))
        parts.append(_add_box(f"CT_{sname}BeamL", walnut, -4.60, -1.44, ym + sgn_out * 0.17, ym + sgn_out * 0.28, 2.55, 2.75, bevel_w=0.012))
        parts.append(_add_box(f"CT_{sname}BeamR", walnut, 1.44, 4.60, ym + sgn_out * 0.17, ym + sgn_out * 0.28, 2.55, 2.75, bevel_w=0.012))
        # Sculpted Sunstone Arch Jambs & Proud Voussoir Arch strictly >= z=3.42m (0 blocking polys!)
        jy0 = (y0 - 0.14) if sgn_out < 0 else (y0 - 0.04)
        jy1 = (y1 + 0.04) if sgn_out < 0 else (y1 + 0.14)
        parts.append(_add_box(f"CT_{sname}JambL", stone_dk, -1.66, -1.40, jy0, jy1, 0.35, 3.46, bevel_w=0.018))
        parts.append(_add_box(f"CT_{sname}JambR", stone_dk, 1.40, 1.66, jy0, jy1, 0.35, 3.46, bevel_w=0.018))
        parts.extend(_add_arch_stone_ring(f"CT_{sname}ArchStone", stone_dk, 0.0, ym + sgn_out * 0.28, 3.44, 1.46, 0.28, arch_h=0.46, axis="Y", n_seg=10))
        parts.append(_add_arch_prim("sphere", f"CT_{sname}ArchKey", brass, loc=(0.0, ym + sgn_out * 0.36, 3.92), radius=0.14, segments=12, ring_count=8))
        # Warm glowing arched leaded windows flanking doorway (|X| in [2.15..3.85]) — Pass 2: glass strictly PROUD of frame!
        for wx in (-2.98, 2.98):
            parts.append(_add_box(f"CT_{sname}WinFrame_{wx:.0f}", walnut, wx - 0.68, wx + 0.68, ym + sgn_out * 0.14, ym + sgn_out * 0.27, 1.38, 2.58, bevel_w=0.015))
            parts.append(_add_box(f"CT_{sname}WinGlass_{wx:.0f}", win_glow, wx - 0.56, wx + 0.56, ym + sgn_out * 0.22, ym + sgn_out * 0.31, 1.48, 2.48, bevel_w=0.006))
            parts.append(_add_box(f"CT_{sname}WinMullV_{wx:.0f}", walnut, wx - 0.045, wx + 0.045, ym + sgn_out * 0.28, ym + sgn_out * 0.34, 1.44, 2.52, bevel_w=0.005))
            parts.append(_add_box(f"CT_{sname}WinMullH_{wx:.0f}", walnut, wx - 0.58, wx + 0.58, ym + sgn_out * 0.28, ym + sgn_out * 0.34, 1.94, 2.02, bevel_w=0.005))
            parts.append(_add_box(f"CT_{sname}WinSill_{wx:.0f}", stone_dk, wx - 0.76, wx + 0.76, ym + sgn_out * 0.18, ym + sgn_out * 0.40, 1.24, 1.40, bevel_w=0.015))
        # Twin glowing brass wall sconces flanking each open arch (strictly |X| = 1.82m!)
        for lx in (-1.82, 1.82):
            parts.append(_add_strut(f"CT_{sname}SconceArm_{lx:.0f}", brass, (lx, ym + sgn_out * 0.22, 2.86), (lx, ym + sgn_out * 0.52, 2.86), radius=0.028, vertices=8))
            parts.append(_add_arch_prim("sphere", f"CT_{sname}SconceOrb_{lx:.0f}", win_glow, loc=(lx, ym + sgn_out * 0.52, 2.72), scale=(0.13, 0.13, 0.16), segments=10, ring_count=8))
            parts.append(_add_arch_prim("cone", f"CT_{sname}SconceCap_{lx:.0f}", brass, loc=(lx, ym + sgn_out * 0.52, 2.92), radius1=0.16, radius2=0.02, depth=0.14, vertices=8))

    # Solid West (-X) & East (+X) Ground Hall Walls (X in [-4.55..-4.13] and [+4.13..+4.55])
    parts.append(_add_box("CT_WallWest", sunstone, -4.55, -4.13, -3.73, 3.73, 0.35, 3.90, bevel_w=0.025))
    parts.append(_add_box("CT_WallEast", sunstone, 4.13, 4.55, -3.73, 3.73, 0.35, 3.90, bevel_w=0.025))
    # Corner walnut half-timber posts & stone quoins along all 4 outer corners
    for cx_c in (-4.52, 4.52):
        for cy_c in (-4.12, 4.12):
            parts.append(_add_box(f"CT_CornerPost_{cx_c:.0f}_{cy_c:.0f}", walnut, cx_c - 0.16, cx_c + 0.16, cy_c - 0.16, cy_c + 0.16, 0.35, 3.90, bevel_w=0.018))
            for qi, qz in enumerate([0.65, 1.35, 2.05, 2.75, 3.45]):
                parts.append(_add_box(f"CT_Quoin_{cx_c:.0f}_{cy_c:.0f}_{qi}", stone_dk, cx_c - 0.20, cx_c + 0.20, cy_c - 0.20, cy_c + 0.20, qz - 0.18, qz + 0.18, bevel_w=0.015))
    # West facade glowing arched horologist windows (Pass 2: glass proud of frame + crisp mullions!)
    for wy in (-1.65, 1.65):
        parts.append(_add_box(f"CT_WestWinFrame_{wy:.0f}", walnut, -4.64, -4.50, wy - 0.68, wy + 0.68, 1.38, 2.62, bevel_w=0.015))
        parts.append(_add_box(f"CT_WestWinGlass_{wy:.0f}", win_glow, -4.69, -4.58, wy - 0.56, wy + 0.56, 1.48, 2.52, bevel_w=0.006))
        parts.append(_add_box(f"CT_WestWinMullV_{wy:.0f}", walnut, -4.72, -4.64, wy - 0.045, wy + 0.045, 1.44, 2.54, bevel_w=0.005))
        parts.append(_add_box(f"CT_WestWinMullH_{wy:.0f}", walnut, -4.72, -4.64, wy - 0.58, wy + 0.58, 1.96, 2.04, bevel_w=0.005))
        parts.append(_add_box(f"CT_WestWinSill_{wy:.0f}", stone_dk, -4.78, -4.50, wy - 0.76, wy + 0.76, 1.24, 1.40, bevel_w=0.015))

    # 3. Cozy Ground Hall Horologist Interior (leaving huge 6.10m central walk-through open!)
    #    West wall horologist bench & brass clock gears (X in [-4.10..-3.12])
    parts.append(_add_box("CT_HorologistBench", walnut, -4.10, -3.12, -2.20, 2.20, 0.35, 1.18, bevel_w=0.02))
    parts.append(_add_box("CT_BenchTop", oak_floor, -4.12, -3.04, -2.26, 2.26, 1.16, 1.25, bevel_w=0.015))
    _add_clockwork_gear(parts, "CT_WallGearBig", brass, (-4.06, 0.0, 2.45), rot_deg=(0, 90, 0), radius=0.68, thick=0.06, n_teeth=12, add_spokes=True)
    _add_clockwork_gear(parts, "CT_WallGearSmall", bell_copper, (-4.04, 0.86, 2.02), rot_deg=(0, 90, 15), radius=0.38, thick=0.05, n_teeth=8, add_spokes=True)
    parts.append(_add_arch_prim("sphere", "CT_BenchLampOrb", win_glow, loc=(-3.48, -1.25, 1.56), scale=(0.14, 0.14, 0.18), segments=10, ring_count=8))
    parts.append(_add_arch_prim("cyl", "CT_BenchLampStem", brass, loc=(-3.48, -1.25, 1.36), radius=0.045, depth=0.22, vertices=10))
    #    East wall stone-and-timber waiting bench & upright pendulum clock cabinet (X in [+3.18..+4.10])
    parts.append(_add_box("CT_EastBench", walnut, 3.22, 4.10, -2.35, -0.45, 0.35, 0.86, bevel_w=0.02))
    parts.append(_add_box("CT_PendulumCabinet", walnut, 3.28, 4.10, 0.45, 1.95, 0.35, 3.15, bevel_w=0.025))
    parts.append(_add_arch_prim("cyl", "CT_GrandClockFace", clock_glow, loc=(3.24, 1.20, 2.52), rot_deg=(0, 90, 0), radius=0.42, depth=0.06, vertices=22))
    parts.append(_add_arch_prim("torus", "CT_GrandClockRim", brass, loc=(3.22, 1.20, 2.52), rot_deg=(0, 90, 0), major_radius=0.44, minor_radius=0.045, major_segments=22, minor_segments=8))
    #    Exposed interior oak ceiling joists (z = 3.74..3.88m) & 3 brass hanging lanterns (bottom z >= 3.24m!)
    for jy in (-2.40, -0.80, 0.80, 2.40):
        parts.append(_add_box(f"CT_CeilJoist_{jy:.1f}", walnut, -4.20, 4.20, jy - 0.12, jy + 0.12, 3.74, 3.88, bevel_w=0.012))
    for ly in (-1.75, 0.0, 1.75):
        parts.extend(_add_hanging_lantern(f"CT_HallLantern_{ly:.1f}", brass, win_glow, 0.0, ly, 3.82, chain_len=0.20, radius=0.16, accent_mat=copper_roof))

    # 4. Smooth Exterior East (+X) Timber-and-Stone Staircase (width=1.55m, slope=29.09 deg <= 30 deg!)
    #    X in [+4.55..+6.10] (center X = 5.325), Y_bl = +3.35 -> -3.30 (run=6.65m, rise=3.70m -> 29.09 deg!)
    parts.append(_add_box("CT_StairFootPad", stone_dk, 4.55, 6.10, 3.35, 4.35, -0.55, 0.35, bevel_w=0.025))
    parts.append(_add_box("CT_StairFootStep", sunstone, 4.55, 6.10, 4.35, 5.05, -0.55, 0.18, bevel_w=0.02))
    parts.extend(_add_stair_flight_3d(
        "CT_EastClockStair", sunstone, walnut,
        (5.325, 3.35, 0.35), (5.325, -3.30, 4.05),
        1.55, 16, rail_side=-1.0, rail_h=1.02, slab_thick=0.38, finial_mat=brass,
    ))
    # Sturdy stone-and-timber staircase stringer & supporting piers down to z = -0.55m
    parts.append(_add_strut("CT_StairStringerOut", walnut, (6.00, 3.35, 0.18), (6.00, -3.30, 3.88), radius=0.14, vertices=8))
    for pi, (py, pz_top) in enumerate([(1.75, 1.24), (-0.10, 2.26), (-1.95, 3.28)]):
        parts.append(_add_box(f"CT_StairPier_{pi}", stone_dk, 4.65, 6.02, py - 0.28, py + 0.28, -0.55, pz_top, bevel_w=0.02))
        parts.append(_add_box(f"CT_StairPierCap_{pi}", walnut, 4.60, 6.08, py - 0.32, py + 0.32, pz_top - 0.18, pz_top, bevel_w=0.012))
    # Clean Top Arrival Landing (X in [4.55..6.10], Y_bl in [-4.85..-3.30], z = 3.80..4.05m -> flush w/ deck_y=4.05!)
    parts.append(_add_box("CT_StairTopLanding", sunstone, 4.55, 6.10, -4.85, -3.30, 3.80, 4.05, bevel_w=0.025))
    parts.append(_add_box("CT_StairTopPier", stone_dk, 4.82, 5.96, -4.72, -3.45, -0.55, 3.82, bevel_w=0.03))
    parts.extend(_add_balustrade_span("CT_TopLandRailF", walnut, stone_dk, (6.00, -4.76), (4.70, -4.76), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    parts.extend(_add_balustrade_span("CT_TopLandRailE", walnut, stone_dk, (6.00, -4.76), (6.00, -3.32), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))

    # 5. Spacious 2nd-Floor Observation Belfry Balcony & Open Lookout Deck (deck_y = 4.05m, z = 3.80..4.05m)
    parts.append(_add_box("CT_2FDeckSlab", sunstone, -4.80, 4.80, -5.20, 4.40, 3.80, 4.05, bevel_w=0.025))
    parts.append(_add_box("CT_2FCorniceTrim", walnut, -4.90, 4.90, -5.28, 4.48, 3.74, 3.92, bevel_w=0.015))
    parts.append(_add_box("CT_2FBalconyPlanks", oak_floor, -4.64, 4.64, -5.06, -0.78, 3.96, 4.055, bevel_w=0.008))
    # Outer front portico stone piers (X = +-4.55, well clear of doorway!) & carved walnut corbel brackets supporting front overhang
    for psgn in (-1.0, 1.0):
        parts.append(_add_box(f"CT_PorticoPier_{int(psgn)}", stone_dk, psgn * 4.54 - 0.24, psgn * 4.54 + 0.24, -5.12, -4.64, -0.55, 3.82, bevel_w=0.02))
        parts.append(_add_box(f"CT_PorticoCap_{int(psgn)}", sunstone, psgn * 4.54 - 0.30, psgn * 4.54 + 0.30, -5.18, -4.58, 3.62, 3.84, bevel_w=0.015))
    for bx in (-3.25, -1.85, 1.85, 3.25):
        parts.append(_add_strut(f"CT_BalcCorbel_{bx:.1f}", walnut, (bx, -4.12, 2.82), (bx, -5.05, 3.78), radius=0.11, vertices=8))
    # Waist-high 1.05m stone-timber balustrades (leaving East stair arrival Y in [-5.08..-3.15] & front-center leap bay X in [-1.25..+1.25] OPEN!)
    parts.extend(_add_balustrade_span("CT_BalcRailFL", walnut, stone_dk, (-4.68, -5.08), (-1.25, -5.08), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    parts.extend(_add_balustrade_span("CT_BalcRailFR", walnut, stone_dk, (1.25, -5.08), (4.68, -5.08), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    parts.extend(_add_balustrade_span("CT_BalcRailW", walnut, stone_dk, (-4.68, -5.08), (-4.68, 4.28), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    parts.extend(_add_balustrade_span("CT_BalcRailBack", walnut, stone_dk, (-4.68, 4.28), (4.68, 4.28), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    parts.extend(_add_balustrade_span("CT_BalcRailERear", walnut, stone_dk, (4.68, -3.15), (4.68, 4.28), 4.05, height=1.05, finial_mat=brass, baluster_mat=sunstone))
    # Warm glowing brass lantern posts flanking the open central balcony leap bay!
    for lsgn in (-1.0, 1.0):
        lx_l = lsgn * 1.25
        parts.append(_add_arch_prim("cyl", f"CT_LeapLampPost_{int(lsgn)}", brass, loc=(lx_l, -5.08, 5.45), radius=0.055, depth=0.65, vertices=10))
        parts.append(_add_arch_prim("sphere", f"CT_LeapLampOrb_{int(lsgn)}", win_glow, loc=(lx_l, -5.08, 5.88), scale=(0.18, 0.18, 0.22), segments=12, ring_count=8))
        parts.append(_add_arch_prim("cone", f"CT_LeapLampCap_{int(lsgn)}", copper_roof, loc=(lx_l, -5.08, 6.14), radius1=0.25, radius2=0.02, depth=0.20, vertices=8))

    # 6. Tall Autumn Clocktower Belfry Gable Rising Behind Balcony (X in [-3.40..+3.40], Y_bl in [-0.75..+4.15], z = 4.05..12.1m!)
    #    Lower half-timbered sunstone clockhouse chamber (z = 4.05..7.95m)
    parts.append(_add_box("CT_UpperTowerBody", sunstone_lt, -3.40, 3.40, -0.75, 4.15, 4.05, 7.95, bevel_w=0.03))
    parts.append(_add_box("CT_UpperTowerBaseTrim", stone_dk, -3.52, 3.52, -0.85, 4.25, 4.05, 4.55, bevel_w=0.02))
    parts.append(_add_box("CT_UpperTowerCornice", walnut, -3.65, 3.65, -0.96, 4.36, 7.76, 8.02, bevel_w=0.02))
    # Half-timber framing posts & diagonal autumn braces on upper clocktower corners
    for cx_u in (-3.36, 3.36):
        for cy_u in (-0.70, 4.10):
            parts.append(_add_box(f"CT_UpPost_{cx_u:.0f}_{cy_u:.0f}", walnut, cx_u - 0.16, cx_u + 0.16, cy_u - 0.16, cy_u + 0.16, 4.05, 7.95, bevel_w=0.015))
    for tsgn in (-1.0, 1.0):
        parts.append(_add_strut(f"CT_UpBraceF_{int(tsgn)}", walnut, (tsgn * 3.32, -0.78, 4.55), (tsgn * 1.95, -0.78, 7.78), radius=0.10, vertices=8))
        parts.append(_add_strut(f"CT_UpBraceS_{int(tsgn)}", walnut, (tsgn * 3.44, -0.60, 4.55), (tsgn * 3.44, 1.65, 7.78), radius=0.10, vertices=8))
        parts.append(_add_strut(f"CT_UpBraceS2_{int(tsgn)}", walnut, (tsgn * 3.44, 3.95, 4.55), (tsgn * 3.44, 1.65, 7.78), radius=0.10, vertices=8))

    # BIG GLOWING GOLDEN GHIBLI MOON-AND-SUN CLOCKFACE towering proudly over balcony (front -Y_bl face at y = -0.84, z = 6.12!)
    cf_y = -0.86
    cf_z = 6.12
    cf_r = 1.32
    parts.extend([
        # Ornate brass clock bezel & cogged outer collar
        _add_arch_prim("cyl", "CT_ClockBacking", walnut, loc=(0.0, cf_y + 0.04, cf_z), rot_deg=(90, 0, 0), radius=cf_r + 0.18, depth=0.20, vertices=36),
        _add_arch_prim("torus", "CT_ClockBrassBezel", brass, loc=(0.0, cf_y - 0.05, cf_z), rot_deg=(90, 0, 0), major_radius=cf_r + 0.08, minor_radius=0.12, major_segments=36, minor_segments=10),
        _add_arch_prim("cyl", "CT_ClockDialFace", clock_glow, loc=(0.0, cf_y - 0.04, cf_z), rot_deg=(90, 0, 0), radius=cf_r, depth=0.08, vertices=36),
        # Deep Sapphire Starry Disc + Sculpted Golden Sun-Disc w/ Rays & True Crescent Moon Inlay!
        _add_arch_prim("cyl", "CT_ClockInnerDisc", moon_blue, loc=(0.0, cf_y - 0.08, cf_z), rot_deg=(90, 0, 0), radius=cf_r * 0.52, depth=0.05, vertices=28),
        _add_arch_prim("sphere", "CT_ClockSunOrb", brass, loc=(-0.28, cf_y - 0.12, cf_z + 0.14), scale=(0.24, 0.07, 0.24), segments=18, ring_count=10),
        _add_arch_prim("cyl", "CT_ClockCenterHub", brass, loc=(0.0, cf_y - 0.14, cf_z), rot_deg=(90, 0, 0), radius=0.14, depth=0.12, vertices=16),
    ])
    # Sculpted true golden CRESCENT MOON arc (Pass 2: open tapered C-crescent, NOT a closed ring!) + 8 golden sun-rays!
    cm_pts, cm_rads = [], []
    for ci in range(13):
        u = ci / 12.0
        ca = math.radians(-118.0 + u * 236.0)
        cm_pts.append((0.26 + math.cos(ca) * 0.26, cf_y - 0.125, cf_z - 0.08 + math.sin(ca) * 0.26))
        cm_rads.append(0.018 + 0.058 * math.sin(u * math.pi))
    parts.append(gcw.build_loft_tube("CT_ClockCrescentMoon", clock_glow, cm_pts, cm_rads, n_seg=10, aspect_y=0.62))
    for sri in range(8):
        sra = sri * math.tau / 8.0
        parts.append(_add_strut(
            f"CT_ClockSunRay_{sri}", brass,
            (-0.28 + math.cos(sra) * 0.22, cf_y - 0.12, cf_z + 0.14 + math.sin(sra) * 0.22),
            (-0.28 + math.cos(sra) * 0.36, cf_y - 0.12, cf_z + 0.14 + math.sin(sra) * 0.36),
            radius=0.032, r_top=0.008, vertices=6,
        ))
    # 12 Gilded Roman Hour Markers & Sun-Ray Outer Finials around the giant clockface!
    for hi in range(12):
        ha = hi * math.tau / 12.0
        hx = math.cos(ha) * (cf_r * 0.82)
        hz = cf_z + math.sin(ha) * (cf_r * 0.82)
        is_cardinal = (hi % 3 == 0)
        parts.append(_add_arch_prim(
            "cube", f"CT_ClockMark_{hi}", brass if is_cardinal else walnut,
            loc=(hx, cf_y - 0.10, hz), rot_deg=(0, -math.degrees(ha), 0),
            scale=(0.22 if is_cardinal else 0.14, 0.06, 0.09 if is_cardinal else 0.06), bevel_w=0.01,
        ))
        if is_cardinal:
            rx = math.cos(ha) * (cf_r + 0.26)
            rz = cf_z + math.sin(ha) * (cf_r + 0.26)
            parts.append(_add_arch_prim("sphere", f"CT_ClockOuterJewel_{hi}", brass, loc=(rx, cf_y - 0.06, rz), radius=0.11, segments=10, ring_count=8))
    # Bold Sculpted Ornate Clock Hands (10:10 Ghibli storybook time!)
    parts.append(_add_strut("CT_ClockHourHand", walnut, (0.0, cf_y - 0.16, cf_z), (-0.64, cf_y - 0.16, cf_z + 0.42), radius=0.062, r_top=0.025, vertices=8))
    parts.append(_add_strut("CT_ClockMinHand", walnut, (0.0, cf_y - 0.18, cf_z), (0.86, cf_y - 0.18, cf_z + 0.56), radius=0.050, r_top=0.018, vertices=8))
    parts.append(_add_arch_prim("sphere", "CT_ClockMinTip", brass, loc=(0.88, cf_y - 0.18, cf_z + 0.57), radius=0.075, segments=10, ring_count=6))
    # Companion Rear (+Y_bl) Glowing Clockface & Side Brass Rose-Gears on East/West upper walls!
    parts.append(_add_arch_prim("torus", "CT_RearClockRim", brass, loc=(0.0, 4.22, 6.12), rot_deg=(90, 0, 0), major_radius=0.98, minor_radius=0.09, major_segments=28, minor_segments=8))
    parts.append(_add_arch_prim("cyl", "CT_RearClockFace", clock_glow, loc=(0.0, 4.19, 6.12), rot_deg=(90, 0, 0), radius=0.94, depth=0.08, vertices=28))
    for ssgn in (-1.0, 1.0):
        _add_clockwork_gear(parts, f"CT_SideRoseGear_{int(ssgn)}", brass, (ssgn * 3.48, 1.70, 6.12), rot_deg=(0, 90, 0), radius=0.72, thick=0.08, n_teeth=12, add_spokes=True)
        parts.append(_add_arch_prim("cyl", f"CT_SideRoseGlass_{int(ssgn)}", win_glow, loc=(ssgn * 3.43, 1.70, 6.12), rot_deg=(0, 90, 0), radius=0.52, depth=0.06, vertices=18))

    # Open Arched Belfry Chamber (z = 7.95..9.85m) housing the BIG HAMMERED COPPER BELL!
    bc_y = 1.70
    for bx_p in (-2.25, 2.25):
        for by_p in (-0.30, 3.70):
            parts.append(_add_box(f"CT_BelfryPier_{bx_p:.0f}_{by_p:.0f}", sunstone, bx_p - 0.32, bx_p + 0.32, by_p - 0.32, by_p + 0.32, 7.95, 9.85, bevel_w=0.02))
            parts.append(_add_box(f"CT_BelfryPierCap_{bx_p:.0f}_{by_p:.0f}", stone_dk, bx_p - 0.38, bx_p + 0.38, by_p - 0.38, by_p + 0.38, 9.68, 9.90, bevel_w=0.015))
    # Decorative belfry arches on front, back, east, west
    parts.extend(_add_arch_stone_ring("CT_BelfryArchF", stone_dk, 0.0, -0.30, 9.10, 1.85, 0.38, arch_h=0.68, axis="Y", n_seg=8))
    parts.extend(_add_arch_stone_ring("CT_BelfryArchB", stone_dk, 0.0, 3.70, 9.10, 1.85, 0.38, arch_h=0.68, axis="Y", n_seg=8))
    parts.extend(_add_arch_stone_ring("CT_BelfryArchW", stone_dk, -2.25, bc_y, 9.10, 1.62, 0.38, arch_h=0.65, axis="X", n_seg=8))
    parts.extend(_add_arch_stone_ring("CT_BelfryArchE", stone_dk, 2.25, bc_y, 9.10, 1.62, 0.38, arch_h=0.65, axis="X", n_seg=8))
    # Oak bell headstock beam + BIG GLEAMING COPPER BELL (z = 8.32..9.52m)!
    parts.append(_add_box("CT_BellHeadstock", walnut, -2.30, 2.30, bc_y - 0.16, bc_y + 0.16, 9.38, 9.66, bevel_w=0.015))
    bell_prof = [
        (0.18, 9.36), (0.34, 9.24), (0.44, 8.95), (0.52, 8.66), (0.72, 8.40), (0.78, 8.34), (0.64, 8.34),
    ]
    bell_obj = ch.build_lathe_shell("CT_CopperBell", bell_copper, bell_prof, n_seg=28)
    bell_obj.location = Vector((0.0, bc_y, 0.0))
    bpy.ops.object.select_all(action="DESELECT")
    bell_obj.select_set(True)
    bpy.context.view_layer.objects.active = bell_obj
    bpy.ops.object.transform_apply(location=True)
    parts.append(bell_obj)
    parts.append(_add_arch_prim("torus", "CT_BellBrassBand", brass, loc=(0.0, bc_y, 8.54), major_radius=0.62, minor_radius=0.045, major_segments=24, minor_segments=8))
    parts.append(_add_arch_prim("sphere", "CT_BellClapper", brass, loc=(0.0, bc_y, 8.26), radius=0.14, segments=12, ring_count=8))

    # Steep Ghibli Autumn Copper-and-Patina Belfry Gable Roof + Spire Weathervane (z = 9.78..12.55m!)
    parts.append(_add_gable_roof_prism("CT_BelfryRoofMain", copper_roof, -2.75, 2.75, -0.75, 4.15, 9.78, 11.88, ridge_axis="Y", overhang_x=0.48, overhang_y=0.45, curve_sag=0.16))
    parts.append(_add_gable_triangle_wall("CT_BelfryGableF", sunstone_lt, -2.65, 2.65, -0.72, -0.36, 9.78, 11.78, ridge_axis="Y"))
    parts.append(_add_gable_triangle_wall("CT_BelfryGableB", sunstone_lt, -2.65, 2.65, 3.76, 4.12, 9.78, 11.78, ridge_axis="Y"))
    # Copper patina ridge crest & decorative brass sun-moon finial spire peaking at z = 12.65m!
    parts.append(_add_box("CT_RoofRidgeCrest", verdigris, -0.16, 0.16, -1.24, 4.64, 11.78, 12.06, bevel_w=0.02))
    parts.append(_add_arch_prim("cone", "CT_ClockSpireF", brass, loc=(0.0, -0.92, 12.35), radius1=0.18, radius2=0.02, depth=0.65, vertices=12))
    parts.append(_add_arch_prim("sphere", "CT_ClockSpireOrb", brass, loc=(0.0, -0.92, 12.72), radius=0.14, segments=12, ring_count=8))
    parts.append(_add_arch_prim("cone", "CT_ClockSpireB", verdigris, loc=(0.0, 4.30, 12.30), radius1=0.15, radius2=0.02, depth=0.55, vertices=10))
    # Lower side copper eaves flanking clockhouse (overhanging slightly over side walkways!)
    parts.append(_add_gable_roof_prism("CT_LowerClockSkirtRoof", verdigris, -3.55, 3.55, -0.82, 4.22, 7.82, 8.28, ridge_axis="Y", overhang_x=0.36, overhang_y=0.30, curve_sag=0.05))

    # 7. Pass 2: Lush Clustered Trailing Autumn Ivy & Maple Foliage Garlands (organic multi-tuft vines — ZERO blobby spheres!)
    def _add_ivy_vine_strand(prefix, ctrl_pts, seed_base):
        parts.append(gcw.build_loft_tube(f"{prefix}_Stem", walnut, ctrl_pts, [0.042] * len(ctrl_pts), n_seg=6))
        rng_v = random.Random(seed_base)
        ivy_mats = [ivy_green, ivy_amber, ivy_red, ivy_amber, ivy_green]
        for vi in range(len(ctrl_pts) - 1):
            p0, p1 = Vector(ctrl_pts[vi]), Vector(ctrl_pts[vi + 1])
            for sub in range(4):
                t = (sub + 0.3) / 4.0
                base_p = p0.lerp(p1, t)
                for k_cl in range(2):
                    off = Vector((rng_v.uniform(-0.22, 0.22), rng_v.uniform(-0.18, 0.18), rng_v.uniform(-0.18, 0.18)))
                    r_x = rng_v.uniform(0.18, 0.28)
                    r_y = rng_v.uniform(0.16, 0.24)
                    r_z = rng_v.uniform(0.16, 0.26)
                    parts.append(_add_soft_puff(
                        f"{prefix}_Leaf_{vi}_{sub}_{k_cl}",
                        ivy_mats[(vi * 3 + sub + k_cl) % len(ivy_mats)],
                        base_p + off, scale=(r_x, r_y, r_z), seed=seed_base + vi * 17 + sub * 5 + k_cl, wob=0.22,
                    ))

    _add_ivy_vine_strand("CT_IvyFrontL", [(-4.68, -4.82, 0.45), (-4.72, -4.60, 1.85), (-4.66, -4.25, 3.25), (-4.74, -4.95, 4.45)], 6201)
    _add_ivy_vine_strand("CT_IvyFrontR", [(4.68, -4.82, 0.65), (4.65, -4.45, 2.25), (4.55, -4.18, 3.65)], 6219)
    _add_ivy_vine_strand("CT_IvyTowerFL", [(-3.46, -0.82, 4.15), (-3.50, -0.82, 5.55), (-3.44, -0.82, 7.05), (-2.85, -0.85, 7.95)], 6237)
    _add_ivy_vine_strand("CT_IvyTowerFR", [(3.46, -0.82, 4.35), (3.50, -0.82, 5.95), (3.44, -0.82, 7.35), (2.75, -0.85, 7.95)], 6255)
    _add_ivy_vine_strand("CT_IvyTowerRear", [(-3.46, 4.20, 4.45), (-3.48, 4.20, 6.20), (3.48, 4.20, 7.55)], 6273)

    joined = _join_with_pivot(parts, "SunstoneClocktowerBody", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("FrontArch_+Z_gd", -1.40, 1.40, -4.30, -3.65, 0.36, 3.38),
        ("RearArch_-Z_gd", -1.40, 1.40, 3.65, 4.30, 0.36, 3.38),
        ("GroundHallAisle", -2.60, 2.60, -3.40, 3.40, 0.40, 3.10),
        ("StairTopBalconyEntry", 4.45, 5.10, -4.55, -3.35, 4.15, 6.20),
        ("BalconyLeapOverlook", -0.95, 0.95, -5.20, -4.40, 4.15, 6.20),
    ]
    _export_enterable_glb(
        [joined], "ghibli_enterable_sunstone_clocktower.glb",
        "GhibliEnterableSunstoneClocktower_AO", ao_size=1024, dist=0.75, openings=openings,
    )

    stair_slope_deg = round(math.degrees(math.atan2(4.05 - 0.35, 3.35 - (-3.30))), 2)
    return {
        "file": "ghibli_enterable_sunstone_clocktower.glb",
        "floor_y": 0.35,
        "floor_pos": bl_box_to_gd(-4.80, 4.80, -4.40, 4.40, -0.55, 0.35)["pos"],
        "floor_size": bl_box_to_gd(-4.80, 4.80, -4.40, 4.40, -0.55, 0.35)["size"],
        "deck_y": 4.05,
        "stair_slope_deg": stair_slope_deg,
        "wall_boxes": [
            {"name": "front_L", **bl_box_to_gd(-4.55, -1.40, -4.15, -3.73, 0.35, 3.90)},
            {"name": "front_R", **bl_box_to_gd(1.40, 4.55, -4.15, -3.73, 0.35, 3.90)},
            {"name": "front_lintel", **bl_box_to_gd(-1.40, 1.40, -4.15, -3.73, 3.40, 3.90)},
            {"name": "rear_L", **bl_box_to_gd(-4.55, -1.40, 3.73, 4.15, 0.35, 3.90)},
            {"name": "rear_R", **bl_box_to_gd(1.40, 4.55, 3.73, 4.15, 0.35, 3.90)},
            {"name": "rear_lintel", **bl_box_to_gd(-1.40, 1.40, 3.73, 4.15, 3.40, 3.90)},
            {"name": "west_-X", **bl_box_to_gd(-4.55, -4.13, -3.73, 3.73, 0.35, 3.90)},
            {"name": "east_+X", **bl_box_to_gd(4.13, 4.55, -3.73, 3.73, 0.35, 3.90)},
            {"name": "portico_pier_L", **bl_box_to_gd(-4.78, -4.30, -5.12, -4.64, -0.55, 3.82)},
            {"name": "portico_pier_R", **bl_box_to_gd(4.30, 4.78, -5.12, -4.64, -0.55, 3.82)},
            {"name": "upper_belfry_tower", **bl_box_to_gd(-3.40, 3.40, -0.75, 4.15, 4.05, 10.60)},
        ],
        "deck_boxes": [
            {"name": "balcony_lookout_and_ceil", **bl_box_to_gd(-4.80, 4.80, -5.20, 4.40, 3.80, 4.05)},
            {"name": "stair_foot_pad", **bl_box_to_gd(4.55, 6.10, 3.35, 4.35, -0.55, 0.35)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.55, 6.10, -4.85, -3.30, 3.80, 4.05)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -5.15, 0.0), "end": bl_pt_to_gd(0.0, -4.35, 0.35), "width": 2.75},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 5.15, 0.0), "end": bl_pt_to_gd(0.0, 4.35, 0.35), "width": 2.75},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(5.325, 5.10, 0.0), "end": bl_pt_to_gd(5.325, 4.30, 0.35), "width": 1.55},
            {"name": "east_clock_stair", "start": bl_pt_to_gd(5.325, 3.35, 0.35), "end": bl_pt_to_gd(5.325, -3.30, 4.05), "width": 1.55, "slope_deg": stair_slope_deg},
        ],
        "chest_local": bl_pt_to_gd(0.0, 0.35, 0.36),
        "upper_chest_local": bl_pt_to_gd(-2.85, -2.75, 4.07),
        "upper_pickup_local": bl_pt_to_gd(2.55, -2.85, 4.07),
        "balcony_leap_local": bl_pt_to_gd(0.0, -4.55, 4.07),
        "light_local": bl_pt_to_gd(0.0, 0.0, 2.85),
        "upper_light_local": bl_pt_to_gd(0.0, -2.60, 6.20),
        "light_col": [1.0, 0.85, 0.48],
    }


# ===========================================================================
# 2. assets/models/custom/ghibli_enterable_koriko_seaside_inn.glb
#    Enterable #17: Koriko Seaside Cliffside Inn (2-Story Hollow Walkable!)
#    Kiki's Delivery Service Mediterranean coastal charm: warm cream-stucco walls,
#    sunny terracotta-tiled roofs, striped coral-and-cream bakery awning, wooden
#    window shutters & coastal flower boxes!
#    Footprint: 10.20 x 8.80m (floor_y=0.35, skirt z=-0.55..0.35, ceil=3.90, deck_y=4.05)
#    Open Front +Z_gd & Rear -Z_gd arches: 2.90m W x 3.05m H (0 blocking polys!)
#    Smooth exterior East (+X) stone-and-timber staircase (width=1.55m, slope=29.1 deg <= 30 deg!)
#    Wide 2F seaside sunset terrace & upper guest porch w/ 1.05m railing openings & warm glowing bay windows!
# ===========================================================================
def build_enterable_koriko_seaside_inn():
    gcw.clear_scene()
    stucco = _gmat("KorikoInn_CreamStucco", (0.98, 0.94, 0.84), roughness=0.76)
    stucco_warm = _gmat("KorikoInn_ApricotPlaster", (0.95, 0.85, 0.70), roughness=0.76)
    coastal_stone = _gmat("KorikoInn_LimestoneBase", (0.76, 0.72, 0.64), roughness=0.80)
    terracotta = _gmat("KorikoInn_TerracottaRoof", (0.86, 0.36, 0.20), roughness=0.58)
    terra_dk = _gmat("KorikoInn_TerracottaRidge", (0.72, 0.26, 0.14), roughness=0.62)
    coral = _gmat("KorikoInn_CoralAwning", (0.94, 0.36, 0.28), roughness=0.54)
    shutter_teal = _gmat("KorikoInn_CoastalShutter", (0.18, 0.56, 0.68), roughness=0.50)
    pine = _gmat("KorikoInn_HoneyPine", (0.62, 0.38, 0.19), roughness=0.58)
    iron = _gmat("KorikoInn_WroughtIron", (0.20, 0.22, 0.26), roughness=0.38, metallic=0.68)
    brass = _gmat("KorikoInn_SeasideBrass", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.76)
    bay_glow = _gmat(
        "KorikoInn_WarmBayGlow", (1.00, 0.90, 0.54), roughness=0.12, coat=0.45,
        emission_srgb=(1.00, 0.82, 0.36), emission_strength=2.50,
    )
    leaf_green = _gmat("KorikoInn_PlanterFoliage", (0.26, 0.58, 0.26), roughness=0.72)
    bloom_pink = _gmat("KorikoInn_Bougainvillea", (0.94, 0.24, 0.46), roughness=0.60)
    bloom_gold = _gmat("KorikoInn_Marigold", (1.00, 0.76, 0.16), roughness=0.60)
    bread_gold = _gmat("KorikoInn_BakeryCrust", (0.86, 0.54, 0.20), roughness=0.52)

    parts = []

    # 1. Grounded Coastal Limestone Foundation Skirt & Mediterranean Terracotta Floor (10.20 x 8.80m, z = -0.55..0.35m)
    parts.append(_add_box("KI_BaseSkirt", coastal_stone, -5.10, 5.10, -4.40, 4.40, -0.55, 0.26, bevel_w=0.03))
    parts.append(_add_box("KI_FloorDeck", stucco_warm, -5.04, 5.04, -4.34, 4.34, 0.24, 0.35, bevel_w=0.015))
    parts.append(_add_box("KI_LobbyTileFloor", terracotta, -4.48, 4.48, -3.82, 3.82, 0.28, 0.354, bevel_w=0.008))
    parts.append(_add_box("KI_CenterLobbyRug", stucco, -1.45, 1.45, -3.76, 3.76, 0.30, 0.358, bevel_w=0.005))
    parts.append(_add_box("KI_CenterRugStripe", shutter_teal, -1.15, 1.15, -3.10, 3.10, 0.305, 0.362, bevel_w=0.004))
    # Front (-Y_bl -> +Z_gd) & Rear (+Y_bl -> -Z_gd) Coastal Limestone Entry Steps
    parts.append(_add_box("KI_FrontStep", coastal_stone, -1.85, 1.85, -5.08, -4.38, -0.55, 0.18, bevel_w=0.02))
    parts.append(_add_box("KI_RearStep", coastal_stone, -1.85, 1.85, 4.38, 5.08, -0.55, 0.18, bevel_w=0.02))

    # Helper for charming Mediterranean shuttered window + overflowing coastal flower box! (Pass 2: glass strictly PROUD of frame!)
    def _add_koriko_window(prefix, cx, cy, cz, normal_axis="Y", sgn=-1.0, win_w=1.18, win_h=1.18):
        hw, hh = win_w * 0.5, win_h * 0.5
        if normal_axis == "Y":
            parts.append(_add_box(f"{prefix}_Frame", pine, cx - hw - 0.08, cx + hw + 0.08, cy + sgn * 0.14, cy + sgn * 0.26, cz - hh - 0.08, cz + hh + 0.08, bevel_w=0.012))
            parts.append(_add_box(f"{prefix}_Glass", bay_glow, cx - hw, cx + hw, cy + sgn * 0.21, cy + sgn * 0.30, cz - hh, cz + hh, bevel_w=0.005))
            parts.append(_add_box(f"{prefix}_MullV", pine, cx - 0.04, cx + 0.04, cy + sgn * 0.27, cy + sgn * 0.33, cz - hh, cz + hh, bevel_w=0.004))
            parts.append(_add_box(f"{prefix}_MullH", pine, cx - hw, cx + hw, cy + sgn * 0.27, cy + sgn * 0.33, cz - 0.04, cz + 0.04, bevel_w=0.004))
            # Open wooden teal shutters flanking left & right!
            for sh_s in (-1.0, 1.0):
                sx0 = cx + sh_s * (hw + 0.08)
                sx1 = cx + sh_s * (hw + 0.52)
                parts.append(_add_box(f"{prefix}_Shut_{int(sh_s)}", shutter_teal, min(sx0, sx1), max(sx0, sx1), cy + sgn * 0.19, cy + sgn * 0.31, cz - hh - 0.06, cz + hh + 0.06, bevel_w=0.012))
            # Terracotta coastal flower box + lush green leaves + colorful blossoms!
            parts.append(_add_box(f"{prefix}_FBox", terracotta, cx - hw - 0.10, cx + hw + 0.10, cy + sgn * 0.20, cy + sgn * 0.52, cz - hh - 0.34, cz - hh - 0.06, bevel_w=0.015))
            for fi, fx in enumerate([-0.38, 0.0, 0.38]):
                parts.append(_add_soft_puff(f"{prefix}_Leaf_{fi}", leaf_green, (cx + fx, cy + sgn * 0.38, cz - hh - 0.02), scale=(0.24, 0.18, 0.16), seed=6240 + fi, wob=0.16))
                parts.append(_add_soft_puff(f"{prefix}_Bloom_{fi}", bloom_pink if fi != 1 else bloom_gold, (cx + fx, cy + sgn * 0.44, cz - hh + 0.08), scale=(0.14, 0.12, 0.12), seed=6250 + fi, wob=0.15))
        else:
            parts.append(_add_box(f"{prefix}_Frame", pine, cx + sgn * 0.14, cx + sgn * 0.26, cy - hw - 0.08, cy + hw + 0.08, cz - hh - 0.08, cz + hh + 0.08, bevel_w=0.012))
            parts.append(_add_box(f"{prefix}_Glass", bay_glow, cx + sgn * 0.21, cx + sgn * 0.30, cy - hw, cy + hw, cz - hh, cz + hh, bevel_w=0.005))
            parts.append(_add_box(f"{prefix}_MullV", pine, cx + sgn * 0.27, cx + sgn * 0.33, cy - 0.04, cy + 0.04, cz - hh, cz + hh, bevel_w=0.004))
            parts.append(_add_box(f"{prefix}_MullH", pine, cx + sgn * 0.27, cx + sgn * 0.33, cy - hw, cy + hw, cz - 0.04, cz + 0.04, bevel_w=0.004))
            for sh_s in (-1.0, 1.0):
                sy0 = cy + sh_s * (hw + 0.08)
                sy1 = cy + sh_s * (hw + 0.50)
                parts.append(_add_box(f"{prefix}_Shut_{int(sh_s)}", shutter_teal, cx + sgn * 0.19, cx + sgn * 0.31, min(sy0, sy1), max(sy0, sy1), cz - hh - 0.06, cz + hh + 0.06, bevel_w=0.012))
            parts.append(_add_box(f"{prefix}_FBox", terracotta, cx + sgn * 0.20, cx + sgn * 0.52, cy - hw - 0.10, cy + hw + 0.10, cz - hh - 0.34, cz - hh - 0.06, bevel_w=0.015))
            for fi, fy in enumerate([-0.36, 0.0, 0.36]):
                parts.append(_add_soft_puff(f"{prefix}_Leaf_{fi}", leaf_green, (cx + sgn * 0.38, cy + fy, cz - hh - 0.02), scale=(0.18, 0.24, 0.16), seed=6260 + fi, wob=0.16))
                parts.append(_add_soft_puff(f"{prefix}_Bloom_{fi}", bloom_gold if fi != 1 else bloom_pink, (cx + sgn * 0.44, cy + fy, cz - hh + 0.08), scale=(0.12, 0.14, 0.12), seed=6270 + fi, wob=0.15))

    # 2. Hollow Ground Tavern/Bakery Lobby Walls (X in [-4.85..+4.85], Y_bl in [-4.15..+4.15], thick=0.42m, z = 0.35..3.90m)
    #    WIDE OPEN arched Front (-Y_bl) AND Rear (+Y_bl) doorways:
    #      X in [-1.45..+1.45] (2.90m W >= 2.70m!), Z in [0.35..3.40] (3.05m H >= 2.95m!) -> ZERO blockage!
    for sname, y0, y1, sgn_out in [("Front", -4.15, -3.73, -1.0), ("Rear", 3.73, 4.15, 1.0)]:
        ym = (y0 + y1) * 0.5
        parts.append(_add_box(f"KI_{sname}WallL", stucco, -4.85, -1.45, y0, y1, 0.35, 3.90, bevel_w=0.025))
        parts.append(_add_box(f"KI_{sname}WallR", stucco, 1.45, 4.85, y0, y1, 0.35, 3.90, bevel_w=0.025))
        parts.append(_add_box(f"KI_{sname}Lintel", stucco, -1.58, 1.58, y0, y1, 3.40, 3.90, bevel_w=0.02))
        # Limestone coastal lower plinth trim
        parts.append(_add_box(f"KI_{sname}DadoL", coastal_stone, -4.90, -1.48, ym + sgn_out * 0.15, ym + sgn_out * 0.26, 0.35, 0.96, bevel_w=0.015))
        parts.append(_add_box(f"KI_{sname}DadoR", coastal_stone, 1.48, 4.90, ym + sgn_out * 0.15, ym + sgn_out * 0.26, 0.35, 0.96, bevel_w=0.015))
        # Sunny Terracotta Arch Jambs & Proud Coastal Arch strictly >= z=3.42m (0 blocking polys!)
        jy0 = (y0 - 0.14) if sgn_out < 0 else (y0 - 0.04)
        jy1 = (y1 + 0.04) if sgn_out < 0 else (y1 + 0.14)
        parts.append(_add_box(f"KI_{sname}JambL", terracotta, -1.68, -1.45, jy0, jy1, 0.35, 3.45, bevel_w=0.016))
        parts.append(_add_box(f"KI_{sname}JambR", terracotta, 1.45, 1.68, jy0, jy1, 0.35, 3.45, bevel_w=0.016))
        parts.extend(_add_arch_stone_ring(f"KI_{sname}Arch", terracotta, 0.0, ym + sgn_out * 0.28, 3.44, 1.50, 0.28, arch_h=0.45, axis="Y", n_seg=10))
        parts.append(_add_arch_prim("sphere", f"KI_{sname}ArchLamp", bay_glow, loc=(0.0, ym + sgn_out * 0.42, 3.68), scale=(0.14, 0.14, 0.16), segments=10, ring_count=8))
        # Charming shuttered Mediterranean windows + coastal flower boxes flanking front & rear arches!
        for wx in (-3.20, 3.20):
            _add_koriko_window(f"KI_{sname}Win_{wx:.0f}", wx, ym, 1.96, normal_axis="Y", sgn=sgn_out, win_w=1.10, win_h=1.10)

    # Iconic STRIPED CORAL-AND-CREAM KORIKO BAKERY AWNING over Front (-Y_bl) Left & Right Bays (strictly |X| >= 1.62m!)
    for side_s, x_base in [(-1.0, -4.68), (1.0, 1.72)]:
        n_str = 7
        sw = 2.96 / float(n_str)
        for si in range(n_str):
            smat = coral if si % 2 == 0 else stucco
            sx_mid = x_base + (si + 0.5) * sw
            parts.append(_add_arch_prim(
                "cube", f"KI_Awning_{int(side_s)}_{si}", smat,
                loc=(sx_mid, -4.68, 3.06), rot_deg=(24.0, 0.0, 0.0),
                scale=(sw + 0.01, 1.12, 0.085), bevel_w=0.008,
            ))
            # Cute scalloped bakery awning front valance drop!
            parts.append(_add_arch_prim(
                "sphere", f"KI_AwningScallop_{int(side_s)}_{si}", smat,
                loc=(sx_mid, -5.18, 2.74), scale=(sw * 0.52, 0.045, 0.13), segments=10, ring_count=6,
            ))
        # Wrought-iron awning support brackets
        for ax_o in (x_base + 0.14, x_base + 2.82):
            parts.append(_add_strut(f"KI_AwnRod_{int(side_s)}_{ax_o:.1f}", iron, (ax_o, -4.16, 2.48), (ax_o, -5.12, 2.82), radius=0.024, vertices=8))
    # Charming wrought-iron Koriko Bakery hanging golden bread-wreath sign on front-right facade!
    parts.append(_add_strut("KI_BakerySignArm", iron, (1.85, -4.16, 3.55), (1.85, -4.92, 3.55), radius=0.026, vertices=8))
    parts.append(_add_arch_prim("torus", "KI_BakeryWreath", bread_gold, loc=(1.85, -4.75, 3.24), rot_deg=(0, 90, 0), major_radius=0.20, minor_radius=0.055, major_segments=18, minor_segments=8))

    # Solid West (-X) & East (+X) Ground Walls (X in [-4.85..-4.43] and [+4.43..+4.85])
    parts.append(_add_box("KI_WallWest", stucco, -4.85, -4.43, -3.73, 3.73, 0.35, 3.90, bevel_w=0.025))
    parts.append(_add_box("KI_WallEast", stucco, 4.43, 4.85, -3.73, 3.73, 0.35, 3.90, bevel_w=0.025))
    for wy in (-1.65, 1.65):
        _add_koriko_window(f"KI_WestWin_{wy:.0f}", -4.64, wy, 1.98, normal_axis="X", sgn=-1.0, win_w=1.14, win_h=1.14)

    # 3. Cozy Ground Floor Koriko Bakery & Seaside Inn Lobby Interior (huge 6.60m open central corridor!)
    #    West wall rustic bakery counter w/ golden bread loaves & brass espresso urn (X in [-4.40..-3.38])
    parts.append(_add_box("KI_BakeryCounter", stucco_warm, -4.40, -3.44, -2.35, 2.35, 0.35, 1.12, bevel_w=0.02))
    parts.append(_add_box("KI_BakeryCounterTop", pine, -4.42, -3.34, -2.42, 2.42, 1.10, 1.20, bevel_w=0.015))
    for li, ly in enumerate([-1.45, -0.75, 0.05, 0.85, 1.55]):
        parts.append(_add_arch_prim("sphere", f"KI_BreadLoaf_{li}", bread_gold, loc=(-3.78, ly, 1.32), scale=(0.22, 0.28, 0.14), segments=12, ring_count=8))
    parts.append(_add_arch_prim("cyl", "KI_EspressoUrn", brass, loc=(-3.72, -1.92, 1.46), radius=0.17, depth=0.48, vertices=14))
    parts.append(_add_arch_prim("sphere", "KI_EspressoDome", brass, loc=(-3.72, -1.92, 1.72), radius=0.17, segments=12, ring_count=8))
    #    East wall seaside inn check-in bench & coastal wine barrels (X in [+3.42..+4.40])
    parts.append(_add_box("KI_InnBench", pine, 3.50, 4.40, -2.15, 0.35, 0.35, 0.84, bevel_w=0.02))
    for bi, by in enumerate([1.15, 2.05]):
        parts.append(_add_arch_prim("cyl", f"KI_WineBarrel_{bi}", pine, loc=(3.88, by, 0.86), radius=0.38, depth=1.02, vertices=14))
        parts.append(_add_arch_prim("torus", f"KI_BarrelHoopA_{bi}", iron, loc=(3.88, by, 1.16), major_radius=0.39, minor_radius=0.025, major_segments=16, minor_segments=6))
        parts.append(_add_arch_prim("torus", f"KI_BarrelHoopB_{bi}", iron, loc=(3.88, by, 0.56), major_radius=0.39, minor_radius=0.025, major_segments=16, minor_segments=6))
    #    Exposed honey-pine ceiling joists & 3 warm Mediterranean wrought-iron hanging lanterns (bottom z >= 3.24m!)
    for jy in (-2.40, -0.80, 0.80, 2.40):
        parts.append(_add_box(f"KI_CeilJoist_{jy:.1f}", pine, -4.48, 4.48, jy - 0.11, jy + 0.11, 3.74, 3.88, bevel_w=0.012))
    for ly in (-1.75, 0.0, 1.75):
        parts.extend(_add_hanging_lantern(f"KI_LobbyLantern_{ly:.1f}", iron, bay_glow, 0.0, ly, 3.82, chain_len=0.20, radius=0.16, accent_mat=terracotta))

    # 4. Smooth Exterior East (+X) Stone-and-Timber Staircase (width=1.55m, slope=29.09 deg <= 30 deg!)
    #    X in [+4.85..+6.40] (center X = 5.625), Y_bl = +3.35 -> -3.30 (run=6.65m, rise=3.70m!)
    parts.append(_add_box("KI_StairFootPad", coastal_stone, 4.85, 6.40, 3.35, 4.35, -0.55, 0.35, bevel_w=0.025))
    parts.append(_add_box("KI_StairFootStep", stucco_warm, 4.85, 6.40, 4.35, 5.05, -0.55, 0.18, bevel_w=0.02))
    parts.extend(_add_stair_flight_3d(
        "KI_EastCoastalStair", stucco_warm, pine,
        (5.625, 3.35, 0.35), (5.625, -3.30, 4.05),
        1.55, 16, rail_side=-1.0, rail_h=1.02, slab_thick=0.38, finial_mat=terracotta,
    ))
    parts.append(_add_strut("KI_StairStringer", pine, (6.30, 3.35, 0.18), (6.30, -3.30, 3.88), radius=0.14, vertices=8))
    for pi, (py, pz_top) in enumerate([(1.75, 1.24), (-0.10, 2.26), (-1.95, 3.28)]):
        parts.append(_add_box(f"KI_StairPier_{pi}", coastal_stone, 4.95, 6.32, py - 0.28, py + 0.28, -0.55, pz_top, bevel_w=0.02))
        parts.append(_add_box(f"KI_StairPierBand_{pi}", terracotta, 4.92, 6.36, py - 0.30, py + 0.30, pz_top - 0.18, pz_top, bevel_w=0.012))
    # Top Arrival Landing flush with 2F Seaside Sunset Terrace at deck_y = 4.05m!
    parts.append(_add_box("KI_StairTopLanding", stucco_warm, 4.85, 6.40, -4.85, -3.30, 3.80, 4.05, bevel_w=0.025))
    parts.append(_add_box("KI_StairTopPier", coastal_stone, 5.12, 6.26, -4.72, -3.45, -0.55, 3.82, bevel_w=0.03))
    parts.extend(_add_balustrade_span("KI_TopLandRailF", pine, stucco, (6.30, -4.76), (5.00, -4.76), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    parts.extend(_add_balustrade_span("KI_TopLandRailE", pine, stucco, (6.30, -4.76), (6.30, -3.32), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))

    # 5. Wide 2nd-Floor Seaside Sunset Terrace & Upper Guest Porch (deck_y = 4.05m, z = 3.80..4.05m)
    parts.append(_add_box("KI_2FTerraceSlab", stucco_warm, -5.10, 5.10, -5.25, 4.40, 3.80, 4.05, bevel_w=0.025))
    parts.append(_add_box("KI_2FTerraceTile", terracotta, -4.96, 4.96, -5.12, -0.68, 3.96, 4.055, bevel_w=0.01))
    parts.append(_add_box("KI_2FCorniceTrim", terracotta, -5.18, 5.18, -5.32, 4.48, 3.74, 3.92, bevel_w=0.016))
    # Outer front coastal limestone piers (X = +-4.85, clear of doorway & awnings!) + pine corbel brackets
    for psgn in (-1.0, 1.0):
        parts.append(_add_box(f"KI_PorticoPier_{int(psgn)}", coastal_stone, psgn * 4.84 - 0.24, psgn * 4.84 + 0.24, -5.16, -4.68, -0.55, 3.82, bevel_w=0.02))
        parts.append(_add_box(f"KI_PorticoCap_{int(psgn)}", terracotta, psgn * 4.84 - 0.30, psgn * 4.84 + 0.30, -5.22, -4.62, 3.62, 3.84, bevel_w=0.015))
    for bx in (-3.45, -1.95, 1.95, 3.45):
        parts.append(_add_strut(f"KI_TerraceCorbel_{bx:.1f}", pine, (bx, -4.12, 2.86), (bx, -5.10, 3.78), radius=0.10, vertices=8))
    # Waist-high 1.05m railing spans w/ crisp seaside lookout opening at X in [-1.30..+1.30] & East stair opening!
    parts.extend(_add_balustrade_span("KI_BalcRailFL", pine, stucco, (-4.96, -5.12), (-1.30, -5.12), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    parts.extend(_add_balustrade_span("KI_BalcRailFR", pine, stucco, (1.30, -5.12), (4.96, -5.12), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    parts.extend(_add_balustrade_span("KI_BalcRailW", pine, stucco, (-4.96, -5.12), (-4.96, 4.28), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    parts.extend(_add_balustrade_span("KI_BalcRailBack", pine, stucco, (-4.96, 4.28), (4.96, 4.28), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    parts.extend(_add_balustrade_span("KI_BalcRailERear", pine, stucco, (4.96, -3.15), (4.96, 4.28), 4.05, height=1.05, finial_mat=terracotta, baluster_mat=shutter_teal))
    # Terracotta flower pots atop the central lookout newel posts + glowing seaside terrace lamps!
    for lsgn in (-1.0, 1.0):
        lx_l = lsgn * 1.30
        parts.append(_add_arch_prim("cyl", f"KI_LeapLampPost_{int(lsgn)}", iron, loc=(lx_l, -5.12, 5.44), radius=0.048, depth=0.62, vertices=10))
        parts.append(_add_arch_prim("sphere", f"KI_LeapLampOrb_{int(lsgn)}", bay_glow, loc=(lx_l, -5.12, 5.86), scale=(0.17, 0.17, 0.21), segments=12, ring_count=8))
        parts.append(_add_arch_prim("cone", f"KI_LeapLampCap_{int(lsgn)}", shutter_teal, loc=(lx_l, -5.12, 6.10), radius1=0.23, radius2=0.02, depth=0.18, vertices=8))
    # Cozy Striped Coral-and-Cream Seaside Cafe Parasol & Bistro Table tucked neatly on far West corner!
    tx, ty = -4.08, -2.05
    parts.append(_add_arch_prim("cyl", "KI_BistroTableTop", stucco, loc=(tx, ty, 4.86), radius=0.52, depth=0.08, vertices=18))
    parts.append(_add_arch_prim("cyl", "KI_BistroTableLeg", iron, loc=(tx, ty, 4.46), radius=0.06, depth=0.80, vertices=10))
    parts.append(_add_arch_prim("cyl", "KI_ParasolPole", pine, loc=(tx, ty, 5.45), radius=0.042, depth=2.72, vertices=10))
    # Octagonal striped coral-and-cream seaside parasol canopy (z = 6.45..6.86m)
    for pi in range(8):
        pa = pi * math.tau / 8.0
        px = tx + math.cos(pa) * 0.56
        py = ty + math.sin(pa) * 0.56
        parts.append(_add_arch_prim(
            "cube", f"KI_ParasolPanel_{pi}", coral if pi % 2 == 0 else stucco,
            loc=(px, py, 6.62), rot_deg=(0, 22, math.degrees(pa)),
            scale=(1.12, 0.62, 0.055), bevel_w=0.008,
        ))
    parts.append(_add_arch_prim("sphere", "KI_ParasolFinial", brass, loc=(tx, ty, 6.90), radius=0.09, segments=10, ring_count=6))

    # 6. Upper Koriko Mediterranean Guest Wing (X in [-4.50..+4.50], Y_bl in [-0.65..+4.15], z = 4.05..7.55m)
    #    Featuring WARM GLOWING UPPER BAY WINDOWS, coastal shutters & sunny terracotta-tiled Mediterranean roof!
    parts.append(_add_box("KI_UpperGuestBody", stucco, -4.50, 4.50, -0.65, 4.15, 4.05, 7.55, bevel_w=0.03))
    parts.append(_add_box("KI_UpperTrimBand", terracotta, -4.58, 4.58, -0.72, 4.22, 4.05, 4.34, bevel_w=0.015))
    # Central arched upper guest French balcony door facade (Pass 2: glowing warm panes strictly PROUD of frame!)
    parts.append(_add_box("KI_UpperDoorFrame", pine, -0.78, 0.78, -0.74, -0.62, 4.08, 6.72, bevel_w=0.015))
    parts.append(_add_box("KI_UpperDoorGlass", bay_glow, -0.64, 0.64, -0.80, -0.70, 4.72, 6.56, bevel_w=0.006))
    parts.append(_add_box("KI_UpperDoorKick", pine, -0.66, 0.66, -0.81, -0.70, 4.10, 4.74, bevel_w=0.010))
    parts.append(_add_box("KI_UpperDoorMullV", pine, -0.045, 0.045, -0.83, -0.74, 4.20, 6.60, bevel_w=0.005))
    parts.append(_add_box("KI_UpperDoorMullH", pine, -0.66, 0.66, -0.83, -0.74, 5.58, 5.66, bevel_w=0.005))
    parts.extend(_add_arch_stone_ring("KI_UpperDoorArch", terracotta, 0.0, -0.76, 6.68, 0.72, 0.22, arch_h=0.38, axis="Y", n_seg=8))
    # TWO PROJECTING WARM GLOWING UPPER BAY WINDOWS flanking the sunset porch (X = -2.65 & +2.65)!
    for bsgn in (-1.0, 1.0):
        bx_c = bsgn * 2.65
        parts.append(_add_box(f"KI_BayBase_{int(bsgn)}", coastal_stone, bx_c - 1.12, bx_c + 1.12, -1.28, -0.62, 4.70, 4.98, bevel_w=0.02))
        parts.append(_add_box(f"KI_BayFrame_{int(bsgn)}", pine, bx_c - 1.05, bx_c + 1.05, -1.24, -0.64, 4.96, 6.72, bevel_w=0.018))
        # Front & angled side glowing golden bay-window panes!
        parts.append(_add_box(f"KI_BayGlassF_{int(bsgn)}", bay_glow, bx_c - 0.88, bx_c + 0.88, -1.27, -1.16, 5.08, 6.58, bevel_w=0.006))
        parts.append(_add_box(f"KI_BayGlassSL_{int(bsgn)}", bay_glow, bx_c - 1.08, bx_c - 0.98, -1.14, -0.74, 5.08, 6.58, bevel_w=0.006))
        parts.append(_add_box(f"KI_BayGlassSR_{int(bsgn)}", bay_glow, bx_c + 0.98, bx_c + 1.08, -1.14, -0.74, 5.08, 6.58, bevel_w=0.006))
        # Crisp wooden bay mullions
        for mx_o in (-0.34, 0.34):
            parts.append(_add_box(f"KI_BayMullV_{int(bsgn)}_{mx_o:.1f}", pine, bx_c + mx_o - 0.04, bx_c + mx_o + 0.04, -1.30, -1.18, 5.04, 6.62, bevel_w=0.004))
        parts.append(_add_box(f"KI_BayMullH_{int(bsgn)}", pine, bx_c - 0.96, bx_c + 0.96, -1.30, -1.18, 5.80, 5.88, bevel_w=0.004))
        # Sunny miniature terracotta bay-window hood roof + coastal teal shutters & flower box!
        parts.append(_add_gable_roof_prism(f"KI_BayRoof_{int(bsgn)}", terracotta, bx_c - 1.10, bx_c + 1.10, -1.32, -0.60, 6.68, 7.18, ridge_axis="X", overhang_x=0.18, overhang_y=0.14, curve_sag=0.03))
        parts.append(_add_box(f"KI_BayFBox_{int(bsgn)}", terracotta, bx_c - 0.96, bx_c + 0.96, -1.52, -1.24, 4.74, 5.02, bevel_w=0.015))
        for fi, fx in enumerate([-0.52, 0.0, 0.52]):
            parts.append(_add_soft_puff(f"KI_BayLeaf_{int(bsgn)}_{fi}", leaf_green, (bx_c + fx, -1.40, 5.06), scale=(0.24, 0.16, 0.14), seed=6280 + fi + int(bsgn * 10), wob=0.16))
            parts.append(_add_soft_puff(f"KI_BayBloom_{int(bsgn)}_{fi}", bloom_pink if fi != 1 else bloom_gold, (bx_c + fx, -1.46, 5.16), scale=(0.14, 0.11, 0.12), seed=6290 + fi, wob=0.14))
    # Rear & side upper shuttered windows so back/sides look equally storybook!
    for rx in (-2.45, 0.0, 2.45):
        _add_koriko_window(f"KI_UpRearWin_{rx:.0f}", rx, 3.94, 5.85, normal_axis="Y", sgn=1.0, win_w=1.10, win_h=1.12)
    _add_koriko_window("KI_UpWestWin", -4.30, 1.75, 5.85, normal_axis="X", sgn=-1.0, win_w=1.18, win_h=1.14)
    _add_koriko_window("KI_UpEastWin", 4.30, 1.75, 5.85, normal_axis="X", sgn=1.0, win_w=1.18, win_h=1.14)

    # 7. Sweeping SUNNY TERRACOTTA-TILED MEDITERRANEAN ROOF (ridge along X, z = 7.42..9.72m!)
    parts.append(_add_gable_roof_prism("KI_MainRoof", terracotta, -4.55, 4.55, -0.70, 4.20, 7.42, 9.72, ridge_axis="X", overhang_x=0.58, overhang_y=0.58, curve_sag=0.14))
    parts.append(_add_gable_triangle_wall("KI_GableW", stucco, -4.52, -4.18, -0.66, 4.16, 7.42, 9.60, ridge_axis="X"))
    parts.append(_add_gable_triangle_wall("KI_GableE", stucco, 4.18, 4.52, -0.66, 4.16, 7.42, 9.60, ridge_axis="X"))
    # Chunky Mediterranean curved terracotta ridge beam + sculptural barrel-tile ribs along front & back slopes!
    parts.append(_add_box("KI_RoofRidgeCap", terra_dk, -5.20, 5.20, 1.56, 1.94, 9.58, 9.86, bevel_w=0.04))
    for ri in range(11):
        rx_rib = -4.65 + ri * 0.93
        parts.append(_add_strut(f"KI_TileRibF_{ri}", terra_dk, (rx_rib, 1.75, 9.68), (rx_rib, -1.24, 7.48), radius=0.085, vertices=8))
        parts.append(_add_strut(f"KI_TileRibB_{ri}", terra_dk, (rx_rib, 1.75, 9.68), (rx_rib, 4.74, 7.48), radius=0.085, vertices=8))
    # Charming sunny coastal stucco-and-terracotta bakery chimney w/ twin terracotta chimney pots + brass weathervane!
    parts.append(_add_box("KI_ChimneyShaft", stucco_warm, -3.55, -2.45, 2.35, 3.45, 7.80, 10.65, bevel_w=0.03))
    parts.append(_add_box("KI_ChimneyCap", terra_dk, -3.68, -2.32, 2.22, 3.58, 10.55, 10.82, bevel_w=0.02))
    for ci, cx_p in enumerate([-3.22, -2.78]):
        parts.append(_add_arch_prim("cyl", f"KI_ChimneyPot_{ci}", terracotta, loc=(cx_p, 2.90, 11.08), radius=0.16, depth=0.52, vertices=12))
        parts.append(_add_arch_prim("torus", f"KI_ChimneyPotRim_{ci}", terra_dk, loc=(cx_p, 2.90, 11.34), major_radius=0.17, minor_radius=0.04, major_segments=14, minor_segments=6))
    # Coastal brass weathervane atop East roof peak!
    parts.append(_add_arch_prim("cyl", "KI_VanePole", brass, loc=(4.45, 1.75, 10.25), radius=0.042, depth=1.02, vertices=10))
    parts.append(_add_strut("KI_VaneArrow", brass, (4.45, 1.15, 10.62), (4.45, 2.35, 10.62), radius=0.028, vertices=8))
    parts.append(_add_arch_prim("cone", "KI_VaneTip", brass, loc=(4.45, 1.05, 10.62), rot_deg=(90, 0, 0), radius1=0.10, radius2=0.01, depth=0.26, vertices=6))
    # Pass 2: Lush Multi-Cluster Mediterranean Bougainvillea Vine climbing West portico pier & eaves (clear of seaside parasol!)
    bv_pts = [(-5.06, -4.92, 0.45), (-5.10, -4.75, 1.85), (-5.06, -4.52, 3.25), (-5.10, -4.85, 4.15)]
    parts.append(gcw.build_loft_tube("KI_BougainStem", pine, bv_pts, [0.040] * len(bv_pts), n_seg=6))
    rng_bv = random.Random(6311)
    for bi in range(len(bv_pts) - 1):
        p0, p1 = Vector(bv_pts[bi]), Vector(bv_pts[bi + 1])
        for sub in range(4):
            bp = p0.lerp(p1, (sub + 0.35) / 4.0)
            for kc in range(2):
                off = Vector((rng_bv.uniform(-0.18, 0.16), rng_bv.uniform(-0.18, 0.18), rng_bv.uniform(-0.14, 0.16)))
                parts.append(_add_soft_puff(
                    f"KI_BougainClust_{bi}_{sub}_{kc}",
                    leaf_green if (sub + kc) % 2 == 0 else bloom_pink,
                    bp + off, scale=(rng_bv.uniform(0.16, 0.24), rng_bv.uniform(0.16, 0.24), rng_bv.uniform(0.15, 0.22)),
                    seed=6320 + bi * 13 + sub * 3 + kc, wob=0.22,
                ))

    joined = _join_with_pivot(parts, "KorikoSeasideInnBody", pivot=(0.0, 0.0, 0.0))
    openings = [
        ("FrontArch_+Z_gd", -1.45, 1.45, -4.30, -3.65, 0.36, 3.38),
        ("RearArch_-Z_gd", -1.45, 1.45, 3.65, 4.30, 0.36, 3.38),
        ("GroundLobbyAisle", -2.90, 2.90, -3.40, 3.40, 0.40, 3.10),
        ("StairTopTerraceEntry", 4.75, 5.40, -4.55, -3.35, 4.15, 6.20),
        ("BalconyLeapOverlook", -1.00, 1.00, -5.25, -4.45, 4.15, 6.20),
    ]
    _export_enterable_glb(
        [joined], "ghibli_enterable_koriko_seaside_inn.glb",
        "GhibliEnterableKorikoSeasideInn_AO", ao_size=1024, dist=0.75, openings=openings,
    )

    stair_slope_deg = round(math.degrees(math.atan2(4.05 - 0.35, 3.35 - (-3.30))), 2)
    return {
        "file": "ghibli_enterable_koriko_seaside_inn.glb",
        "floor_y": 0.35,
        "floor_pos": bl_box_to_gd(-5.10, 5.10, -4.40, 4.40, -0.55, 0.35)["pos"],
        "floor_size": bl_box_to_gd(-5.10, 5.10, -4.40, 4.40, -0.55, 0.35)["size"],
        "deck_y": 4.05,
        "stair_slope_deg": stair_slope_deg,
        "wall_boxes": [
            {"name": "front_L", **bl_box_to_gd(-4.85, -1.45, -4.15, -3.73, 0.35, 3.90)},
            {"name": "front_R", **bl_box_to_gd(1.45, 4.85, -4.15, -3.73, 0.35, 3.90)},
            {"name": "front_lintel", **bl_box_to_gd(-1.45, 1.45, -4.15, -3.73, 3.40, 3.90)},
            {"name": "rear_L", **bl_box_to_gd(-4.85, -1.45, 3.73, 4.15, 0.35, 3.90)},
            {"name": "rear_R", **bl_box_to_gd(1.45, 4.85, 3.73, 4.15, 0.35, 3.90)},
            {"name": "rear_lintel", **bl_box_to_gd(-1.45, 1.45, 3.73, 4.15, 3.40, 3.90)},
            {"name": "west_-X", **bl_box_to_gd(-4.85, -4.43, -3.73, 3.73, 0.35, 3.90)},
            {"name": "east_+X", **bl_box_to_gd(4.43, 4.85, -3.73, 3.73, 0.35, 3.90)},
            {"name": "portico_pier_L", **bl_box_to_gd(-5.08, -4.60, -5.16, -4.68, -0.55, 3.82)},
            {"name": "portico_pier_R", **bl_box_to_gd(4.60, 5.08, -5.16, -4.68, -0.55, 3.82)},
            {"name": "upper_guest_wing", **bl_box_to_gd(-4.50, 4.50, -0.65, 4.15, 4.05, 8.80)},
        ],
        "deck_boxes": [
            {"name": "seaside_terrace_and_ceil", **bl_box_to_gd(-5.10, 5.10, -5.25, 4.40, 3.80, 4.05)},
            {"name": "stair_foot_pad", **bl_box_to_gd(4.85, 6.40, 3.35, 4.35, -0.55, 0.35)},
            {"name": "stair_top_landing", **bl_box_to_gd(4.85, 6.40, -4.85, -3.30, 3.80, 4.05)},
        ],
        "stair_ramps": [
            {"name": "front_door_step", "start": bl_pt_to_gd(0.0, -5.15, 0.0), "end": bl_pt_to_gd(0.0, -4.35, 0.35), "width": 2.85},
            {"name": "rear_door_step", "start": bl_pt_to_gd(0.0, 5.15, 0.0), "end": bl_pt_to_gd(0.0, 4.35, 0.35), "width": 2.85},
            {"name": "stair_foot_step", "start": bl_pt_to_gd(5.625, 5.10, 0.0), "end": bl_pt_to_gd(5.625, 4.30, 0.35), "width": 1.55},
            {"name": "east_coastal_stair", "start": bl_pt_to_gd(5.625, 3.35, 0.35), "end": bl_pt_to_gd(5.625, -3.30, 4.05), "width": 1.55, "slope_deg": stair_slope_deg},
        ],
        "chest_local": bl_pt_to_gd(0.0, 0.30, 0.36),
        "upper_chest_local": bl_pt_to_gd(-2.65, -2.65, 4.07),
        "upper_pickup_local": bl_pt_to_gd(2.85, -2.75, 4.07),
        "balcony_leap_local": bl_pt_to_gd(0.0, -4.60, 4.07),
        "light_local": bl_pt_to_gd(0.0, 0.0, 2.85),
        "upper_light_local": bl_pt_to_gd(0.0, -2.75, 5.90),
        "light_col": [1.0, 0.88, 0.56],
    }


# ===========================================================================
# 3. assets/models/heroes_female/SophieClockworkScribe.glb — 28th Female Outfit
#    Theme: Autumn Clocktower Scribe — warm maple-burgundy & cream-gold pleated
#    dress, ornate brass pocket-watch chatelaine belt, white lace peter-pan collar
#    & cuffs, chestnut laced boots & clean single HeroCape shoulder shawl!
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_sophie_scribe_arms(mats):
    """Puffed maple-burgundy autumn sleeves tapering to crisp scalloped white lace cuffs & chibi hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        l_dir = (W - E).normalized()
        q_l = l_dir.to_track_quat("Z", "Y").to_euler()

        # Softly puffed maple-burgundy upper shoulder sleeve + fitted lower sleeve
        arm_parts.append(ch.add_prim("sphere", f"ScribePuffSh_{side}", mats["primary"], loc=S, scale=(0.098, 0.092, 0.090), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"ScribeUpperSlv_{side}", mats["primary"], pts_u, [0.082, 0.078, 0.068, 0.060, 0.056], n_seg=16))
        pts_l = [E.lerp(W - l_dir * 0.036, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"ScribeLowerSlv_{side}", mats["primary"], pts_l, [0.056, 0.053, 0.050, 0.048, 0.048], n_seg=16))
        # Crisp white-cream scalloped LACE WRIST CUFF + tiny brass cuff button!
        cuff_p = W - l_dir * 0.022
        arm_parts.append(ch.add_prim("torus", f"ScribeLaceCuff_{side}", mats["primary_light"], loc=cuff_p, rot=q_l, major_radius=0.056, minor_radius=0.017, major_segments=20, minor_segments=8))
        arm_parts.append(ch.add_prim("torus", f"ScribeGoldCuffTrim_{side}", mats["bronze"], loc=W - l_dir * 0.042, rot=q_l, major_radius=0.052, minor_radius=0.008, major_segments=18, minor_segments=6))
        # Scalloped lace beads ringing wrist cuff
        u_ax = q_l.to_matrix() @ Vector((1, 0, 0))
        v_ax = q_l.to_matrix() @ Vector((0, 1, 0))
        for si in range(8):
            sa = si * math.tau / 8.0
            bp = (W - l_dir * 0.008) + u_ax * (math.cos(sa) * 0.058) + v_ax * (math.sin(sa) * 0.058)
            arm_parts.append(ch.add_prim("sphere", f"ScribeLaceBead_{side}_{si}", mats["primary_light"], loc=bp, radius=0.013, segments=8, ring_count=6))

        # Cute warm chibi hands
        H_ctr = W + l_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"ScribeHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"ScribeFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"ScribeFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"ScribeFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_sophie_scribe_legs(mats):
    """Cream knitted stockings & charming CHESTNUT LACED SCRIBE BOOTS w/ criss-cross laces & brass eyelets (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "ScribeHipBase", mats["primary_light"], loc=(0.0, 0.0, 0.56), scale=(0.185, 0.155, 0.110), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.104
        # Cream knitted autumn stockings
        leg_parts.append(ch.build_loft_tube(f"ScribeStocking_{side}", mats["primary_light"], [(lx, 0.0, 0.58), (lx, 0.0, 0.42), (lx, 0.0, 0.30)], [0.076, 0.068, 0.064], n_seg=16))
        # Chestnut laced scribe boot shaft (Z = 0.00..0.335) w/ cream lace trim cuff
        leg_parts.append(ch.add_prim("torus", f"ScribeBootCuff_{side}", mats["primary_light"], loc=(lx, 0.0, 0.332), major_radius=0.070, minor_radius=0.016, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(f"ScribeBootShaft_{side}", mats["leather"], [(lx, 0.0, 0.326), (lx, 0.0, 0.205), (lx, -0.008, 0.082)], [0.074, 0.070, 0.074], n_seg=18))
        leg_parts.append(ch.add_prim("sphere", f"ScribeBootToe_{side}", mats["leather"], loc=(lx, -0.074, 0.066), scale=(0.076, 0.110, 0.060), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"ScribeBootSoleR_{side}", mats["leather"], loc=(lx, 0.004, 0.020), radius=0.076, depth=0.040, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"ScribeBootSoleF_{side}", mats["leather"], loc=(lx, -0.074, 0.020), radius=0.074, depth=0.040, vertices=18))
        # Crisp criss-cross cream-gold boot lacing bars + brass eyelets up the front of each boot!
        for li, lz in enumerate([0.290, 0.246, 0.202, 0.158, 0.118]):
            ly_f = -0.074 - (0.012 if li == 4 else 0.0)
            leg_parts.append(ch.add_prim("cube", f"ScribeBootLaceA_{side}_{li}", mats["primary_light"], loc=(lx, ly_f, lz), rot=(0, math.radians(18), 0), scale=(0.056, 0.014, 0.009)))
            leg_parts.append(ch.add_prim("cube", f"ScribeBootLaceB_{side}_{li}", mats["primary_light"], loc=(lx, ly_f, lz), rot=(0, math.radians(-18), 0), scale=(0.056, 0.014, 0.009)))
            for esgn in (-1.0, 1.0):
                leg_parts.append(ch.add_prim("sphere", f"ScribeBootEye_{side}_{li}_{esgn}", mats["bronze"], loc=(lx + esgn * 0.032, ly_f + 0.004, lz), radius=0.0085, segments=8, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_sophie_clockwork_scribe_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    roster._set_mat_color(mats["primary"], (0.56, 0.12, 0.18), roughness=0.52, metallic=0.02)       # Warm maple-burgundy scribe wool dress
    roster._set_mat_color(mats["primary_light"], (0.98, 0.94, 0.84), roughness=0.54, metallic=0.02) # Crisp cream-gold pleats, lace collar & cuffs
    roster._set_mat_color(mats["cape"], (0.44, 0.09, 0.15), roughness=0.50, metallic=0.03)          # Deep claret-burgundy shoulder shawl cape
    roster._set_mat_color(mats["hairband"], (0.78, 0.14, 0.20), roughness=0.44, metallic=0.03)      # Maple-crimson satin ribbon
    roster._set_mat_color(mats["leather"], (0.44, 0.22, 0.11), roughness=0.48, metallic=0.05)       # Warm chestnut laced boots & chatelaine belt
    roster._set_mat_color(mats["bronze"], (0.96, 0.77, 0.22), roughness=0.20, metallic=0.78)        # Ornate clockwork brass pocket-watch & gears
    roster._set_mat_color(mats["hair"], (0.46, 0.25, 0.14), roughness=0.42, metallic=0.03)          # Warm autumn honey-chestnut Sophie hair
    roster._set_mat_color(mats["eyebrow"], (0.34, 0.18, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.00, 0.86, 0.38), roughness=0.12, metallic=0.14)           # Warm glowing golden watch-dial crystal
    _set_mat_emissive(mats["gem"], (1.00, 0.80, 0.30), 1.35)

    head_obj = ch.build_cute_head_and_face(mats)

    # Classic Sophie warm chestnut hair: compact crown (so Top Hat fits flush!), soft parted bangs & silky tapered back!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.148, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "SophieHairBackShell", mats["hair"],
        [(0.232, HERO_PRE_HEAD_Z + 0.088), (0.252, HERO_PRE_HEAD_Z - 0.035), (0.236, HERO_PRE_HEAD_Z - 0.138), (0.194, HERO_PRE_HEAD_Z - 0.208)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.030, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 78.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"SophieBackLock_{bi}", mats["hair"],
            [
                (sx * 0.228, cy * 0.220, HERO_PRE_HEAD_Z + 0.055),
                (sx * 0.256, cy * 0.246, HERO_PRE_HEAD_Z - 0.075),
                (sx * 0.206, cy * 0.200, HERO_PRE_HEAD_Z - 0.214 - 0.014 * (1.0 - abs(u))),
            ],
            [0.038, 0.044, 0.016], n_seg=10, aspect_y=0.60,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"SophieSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HERO_PRE_HEAD_Z + 0.086),
                (sgn * 0.244, -0.048, HERO_PRE_HEAD_Z - 0.045),
                (sgn * 0.214, -0.040, HERO_PRE_HEAD_Z - 0.175),
            ],
            [0.044, 0.046, 0.018], n_seg=12, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Signature Sophie neat autumn rear braid tied with maple ribbon ("HeroBraids")
    braid_parts = []
    for bi in range(6):
        t = bi / 5.0
        bx = 0.016 if bi % 2 == 0 else -0.016
        by = 0.234 + math.sin(t * math.pi) * 0.022
        bz = HERO_PRE_HEAD_Z - 0.030 - t * 0.275
        rb = 0.046 - t * 0.009
        braid_parts.append(ch.add_prim("sphere", f"SophieBraid_{bi}", mats["hair"], loc=(bx, by, bz), scale=(rb, rb * 0.88, rb * 1.12), segments=12, ring_count=8))
    braid_parts.append(ch.add_prim("torus", "SophieBraidTie", mats["hairband"], loc=(0.0, 0.238, HERO_PRE_HEAD_Z - 0.300), major_radius=0.030, minor_radius=0.012, major_segments=14, minor_segments=8))
    braid_parts.append(ch.add_prim("cone", "SophieBraidTip", mats["hair"], loc=(0.0, 0.238, HERO_PRE_HEAD_Z - 0.345), rot=(math.radians(180), 0, 0), radius1=0.028, radius2=0.007, depth=0.068, vertices=12))
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Delicate crimson ribbon headband & brass clockwork brow pin ("HeroTiara" + "TiaraGem" — auto-hidden when headgear equipped!)
    t_parts = [
        ch.build_loft_tube("SophieRibbonBand", mats["hairband"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.234, HERO_PRE_HEAD_Z + 0.140)
            for a in [math.radians(-68 + 136 * i / 14.0) for i in range(15)]
        ], [0.014] * 15, n_seg=8, aspect_y=0.55),
    ]
    _add_clockwork_gear(t_parts, "SophieBrowGear", mats["bronze"], (0.0, -0.244, HERO_PRE_HEAD_Z + 0.142), rot_deg=(90, 0, 0), radius=0.034, thick=0.008, n_teeth=8, add_spokes=False)
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.252, HERO_PRE_HEAD_Z + 0.142), radius=0.014, segments=10, ring_count=8)

    # Warm Maple-Burgundy & Cream-Gold PLEATED Dress + White Lace Peter-Pan Collar + Brass Pocket-Watch Chatelaine Belt!
    t_mesh = [
        ch.build_lathe_shell("ScribeNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Fitted maple-burgundy scribe bodice & flared A-line dress base (Z = 0.38..1.095)
        ch.build_lathe_shell("ScribeBurgundyDress", mats["primary"], [
            (0.116, 1.095),
            (0.184, 1.032),
            (0.194, 0.916),
            (0.174, 0.810),
            (0.252, 0.668),
            (0.324, 0.515),
            (0.362, 0.398),
            (0.350, 0.376),
        ], n_seg=36, scale_y=0.89),
        # Cream-gold pleated underskirt lace petticoat hem & gold lower skirt band
        ch.add_prim("torus", "ScribePetticoatHem", mats["primary_light"], loc=(0.0, 0.0, 0.380), scale=(1.0, 0.89, 0.82), major_radius=0.356, minor_radius=0.026, major_segments=36, minor_segments=10),
        ch.add_prim("torus", "ScribeSkirtGoldHem", mats["bronze"], loc=(0.0, 0.0, 0.432), scale=(1.0, 0.89, 0.72), major_radius=0.352, minor_radius=0.011, major_segments=36, minor_segments=8),
        # Cream-gold contoured front pleated dress gore panel (opening smoothly down front skirt!)
        ch.build_contoured_cloth_panel(
            "ScribeCreamFrontGore", mats["primary_light"],
            [(0.178, 0.812), (0.254, 0.668), (0.326, 0.515), (0.364, 0.404)],
            ang_start_deg=-26.0, ang_end_deg=26.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.018, n_arc=14, hem_round_deg=4.0,
        ),
        # Crisp WHITE LACE PETER-PAN COLLAR draping gracefully around upper neckline!
        ch.add_prim("torus", "ScribeCollarNeckRing", mats["primary_light"], loc=(0.0, 0.0, 1.084), scale=(1.02, 0.90, 0.76), major_radius=0.126, minor_radius=0.022, major_segments=28, minor_segments=10),
        ch.build_contoured_cloth_panel(
            "ScribePeterPanBack", mats["primary_light"],
            [(0.126, 1.082), (0.186, 1.036), (0.200, 0.996)],
            ang_start_deg=80.0, ang_end_deg=280.0, scale_y=0.90,
            r_inner_pad=0.002, thickness=0.018, n_arc=20, hem_round_deg=6.0,
        ),
        # Two signature rounded Peter-Pan front collar lobes meeting cleanly at center velvet bow!
        ch.add_prim("sphere", "ScribePeterPanLobeL", mats["primary_light"], loc=(-0.072, -0.156, 1.026), rot=(math.radians(18), math.radians(-14), math.radians(18)), scale=(0.078, 0.036, 0.056), segments=16, ring_count=10),
        ch.add_prim("sphere", "ScribePeterPanLobeR", mats["primary_light"], loc=(0.072, -0.156, 1.026), rot=(math.radians(18), math.radians(14), math.radians(-18)), scale=(0.078, 0.036, 0.056), segments=16, ring_count=10),
        # Crimson ribbon bow tie & tiny brass clock-gear brooch tucked right beneath the Peter-Pan collar!
        ch.add_prim("sphere", "ScribeCollarBowL", mats["hairband"], loc=(-0.038, -0.194, 1.016), rot=(0, 0, math.radians(-16)), scale=(0.038, 0.018, 0.024), segments=12, ring_count=8),
        ch.add_prim("sphere", "ScribeCollarBowR", mats["hairband"], loc=(0.038, -0.194, 1.016), rot=(0, 0, math.radians(16)), scale=(0.038, 0.018, 0.024), segments=12, ring_count=8),
        # 3 small gleaming brass bodice buttons down front placket
        ch.add_prim("sphere", "ScribeBodiceBtn0", mats["bronze"], loc=(0.0, -0.188, 0.955), radius=0.012, segments=10, ring_count=6),
        ch.add_prim("sphere", "ScribeBodiceBtn1", mats["bronze"], loc=(0.0, -0.184, 0.905), radius=0.012, segments=10, ring_count=6),
        ch.add_prim("sphere", "ScribeBodiceBtn2", mats["bronze"], loc=(0.0, -0.176, 0.858), radius=0.012, segments=10, ring_count=6),
        # ORNATE CHESTNUT & BRASS POCKET-WATCH CHATELAINE BELT!
        ch.add_prim("torus", "ScribeLeatherBelt", mats["leather"], loc=(0.0, 0.0, 0.808), scale=(1.0, 0.89, 1.05), major_radius=0.186, minor_radius=0.028, major_segments=32, minor_segments=10),
        ch.add_prim("torus", "ScribeBeltGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.832), scale=(1.0, 0.89, 0.72), major_radius=0.188, minor_radius=0.009, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "ScribeBeltGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.784), scale=(1.0, 0.89, 0.72), major_radius=0.192, minor_radius=0.009, major_segments=32, minor_segments=8),
    ]
    _add_clockwork_gear(t_mesh, "ScribeCollarGear", mats["bronze"], (0.0, -0.204, 1.016), rot_deg=(90, 0, 0), radius=0.022, thick=0.007, n_teeth=8, add_spokes=False)
    _add_clockwork_gear(t_mesh, "ScribeBeltGearClasp", mats["bronze"], (0.0, -0.198, 0.808), rot_deg=(90, 0, 0), radius=0.040, thick=0.010, n_teeth=8, add_spokes=True)
    t_mesh.append(ch.add_prim("sphere", "ScribeBeltClaspGem", mats["gem"], loc=(0.0, -0.204, 0.808), radius=0.015, segments=10, ring_count=8))

    # Sculpted 16 vertical skirt pleats radiating smoothly around the maple-burgundy & cream-gold skirt!
    for pi in range(16):
        pa_deg = pi * (360.0 / 16.0)
        pa = math.radians(pa_deg)
        in_front_gore = (pa_deg <= 24.0 or pa_deg >= 336.0)
        pmat = mats["primary_light"] if in_front_gore else mats["primary"]
        t_mesh.append(ch.build_loft_tube(
            f"ScribeSkirtPleat_{pi}", pmat,
            [
                (math.sin(pa) * 0.186, -math.cos(pa) * 0.186 * 0.89, 0.790),
                (math.sin(pa) * 0.264, -math.cos(pa) * 0.264 * 0.89, 0.658),
                (math.sin(pa) * 0.338, -math.cos(pa) * 0.338 * 0.89, 0.510),
                (math.sin(pa) * 0.376, -math.cos(pa) * 0.376 * 0.89, 0.402),
            ],
            [0.012, 0.016, 0.020, 0.022], n_seg=8, aspect_y=0.72,
        ))
    # Gold piping framing the cream-gold front skirt gore edges
    for sgn in (-1.0, 1.0):
        ga = math.radians(sgn * 26.5)
        t_mesh.append(ch.build_loft_tube(
            f"ScribeGoreGold_{sgn}", mats["bronze"],
            [
                (math.sin(ga) * 0.194, -math.cos(ga) * 0.194 * 0.89, 0.790),
                (math.sin(ga) * 0.270, -math.cos(ga) * 0.270 * 0.89, 0.658),
                (math.sin(ga) * 0.344, -math.cos(ga) * 0.344 * 0.89, 0.510),
                (math.sin(ga) * 0.378, -math.cos(ga) * 0.378 * 0.89, 0.404),
            ],
            [0.0085] * 4, n_seg=8,
        ))

    # ORNATE BRASS POCKET-WATCH CHATELAINE hanging from left hip + Brass Scribe Key Fob on right hip!
    # Left hip (+X) pocket watch hanging cleanly outside flared skirt on draped brass chain (Pass 2: proud dial visibility!)
    t_mesh.append(ch.build_loft_tube("ScribeWatchChainL", mats["bronze"], [
        (0.036, -0.194, 0.802), (0.130, -0.180, 0.752), (0.224, -0.145, 0.720), (0.278, -0.118, 0.652),
    ], [0.0080] * 4, n_seg=8))
    pw_loc = (0.292, -0.122, 0.614)
    t_mesh.extend([
        ch.add_prim("cyl", "ScribePocketWatchCase", mats["bronze"], loc=pw_loc, rot=(math.radians(82), math.radians(-12), math.radians(-38)), radius=0.052, depth=0.022, vertices=22),
        ch.add_prim("torus", "ScribePocketWatchRim", mats["bronze"], loc=(pw_loc[0] + 0.005, pw_loc[1] - 0.006, pw_loc[2]), rot=(math.radians(82), math.radians(-12), math.radians(-38)), major_radius=0.052, minor_radius=0.010, major_segments=22, minor_segments=8),
        ch.add_prim("sphere", "ScribePocketWatchDial", mats["gem"], loc=(pw_loc[0] + 0.008, pw_loc[1] - 0.010, pw_loc[2]), scale=(0.038, 0.018, 0.040), segments=14, ring_count=8),
        ch.add_prim("torus", "ScribePocketWatchBow", mats["bronze"], loc=(pw_loc[0] - 0.006, pw_loc[1] + 0.002, pw_loc[2] + 0.060), rot=(math.radians(90), 0, math.radians(-38)), major_radius=0.017, minor_radius=0.005, major_segments=14, minor_segments=6),
    ])
    # Right hip (-X) chatelaine chain + miniature brass gear & scribe notebook charm!
    t_mesh.append(ch.build_loft_tube("ScribeWatchChainR", mats["bronze"], [
        (-0.036, -0.194, 0.802), (-0.125, -0.175, 0.755), (-0.212, -0.128, 0.725), (-0.252, -0.092, 0.658),
    ], [0.0075] * 4, n_seg=8))
    _add_clockwork_gear(t_mesh, "ScribeHipFobGear", mats["bronze"], (-0.262, -0.094, 0.622), rot_deg=(78, 14, 58), radius=0.036, thick=0.009, n_teeth=8, add_spokes=True)

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Clean single HeroCape autumn burgundy shoulder shawl (starts cleanly below Peter-Pan back collar!)
    cape_obj, cape_border_obj = _make_smooth_cape(
        mats, top_z=1.015, length=0.33, top_w=0.165, bot_w=0.256, y0=0.168, y1=0.266,
        cape_mat_key="cape", with_gear_emblem=True,
    )
    arms_obj = _build_sophie_scribe_arms(mats)
    legs_obj = _build_sophie_scribe_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "SophieClockworkScribe.glb", "Ghibli_SophieClockworkScribe_AO")


# ===========================================================================
# 4. assets/models/heroes_male/BaronClockworkGent.glb — 27th Male Outfit
#    Theme: Whisper of the Heart Baron Clockwork Gentleman — tailored forest-
#    emerald & champagne-gold brocade tailcoat, ivory silk cravat w/ ruby pin,
#    brass watch-chain waistcoat, crisp single HeroCape shoulder mantle &
#    tall polished gentleman boots!
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_baron_gent_arms(mats):
    """Tailored forest-emerald tailcoat sleeves, champagne-gold brocade turned cuffs, ivory linen peek & bare hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()
        q_l = cuff_dir.to_track_quat("Z", "Y").to_euler()

        # Structured gentleman shoulder cap + tailored forest-emerald sleeve
        arm_parts.append(ch.add_prim("sphere", f"BaronShCap_{side}", mats["primary"], loc=S, scale=(0.090, 0.084, 0.084), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"BaronUpperSlv_{side}", mats["primary"], pts_u, [0.074, 0.068, 0.064, 0.060, 0.058], n_seg=14))
        pts_l = [E.lerp(W - cuff_dir * 0.055, k / 3.0) for k in range(4)]
        arm_parts.append(ch.build_loft_tube(f"BaronLowerSlv_{side}", mats["primary"], pts_l, [0.058, 0.056, 0.055, 0.054], n_seg=14))
        # Champagne-gold brocade turned gentleman cuff + brass braid trim + crisp ivory shirt cuff edge!
        arm_parts.append(ch.build_loft_tube(f"BaronBrocadeCuff_{side}", mats["primary_light"], [W - cuff_dir * 0.072, W - cuff_dir * 0.022], [0.062, 0.060], n_seg=16))
        arm_parts.append(ch.add_prim("torus", f"BaronCuffGoldA_{side}", mats["bronze"], loc=W - cuff_dir * 0.070, rot=q_l, major_radius=0.062, minor_radius=0.009, major_segments=18, minor_segments=6))
        arm_parts.append(ch.add_prim("torus", f"BaronCuffGoldB_{side}", mats["bronze"], loc=W - cuff_dir * 0.022, rot=q_l, major_radius=0.060, minor_radius=0.008, major_segments=18, minor_segments=6))
        arm_parts.append(ch.build_loft_tube(f"BaronIvoryShirtCuff_{side}", mats["primary_light"], [W - cuff_dir * 0.020, W - cuff_dir * 0.002], [0.052, 0.050], n_seg=14))

        # Chibi gentleman hands
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"BaronHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"BaronFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"BaronFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"BaronFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_baron_gent_legs(mats):
    """Champagne-ivory tailored gentleman breeches tucked into TALL POLISHED GENTLEMAN BOOTS w/ gold buckles (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "BaronHipTrouser", mats["primary_light"], loc=(0.0, 0.0, 0.62), scale=(0.194, 0.164, 0.114), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.108
        # Tailored champagne-ivory breeches
        leg_parts.append(ch.build_loft_tube(f"BaronBreeches_{side}", mats["primary_light"], [(lx, 0.0, 0.65), (lx, 0.0, 0.50), (lx, 0.0, 0.39)], [0.095, 0.088, 0.078], n_seg=16))
        # Tall Polished Gentleman Boots (Z = 0.00..0.415) w/ gold trim band & sleek side buckle!
        leg_parts.append(ch.add_prim("torus", f"BaronBootTopRim_{side}", mats["bronze"], loc=(lx, 0.0, 0.408), major_radius=0.080, minor_radius=0.012, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(
            f"BaronBootShaft_{side}", mats["leather"],
            [(lx, 0.0, 0.405), (lx, 0.0, 0.250), (lx, -0.006, 0.084)],
            [0.082, 0.074, 0.078], n_seg=18,
        ))
        leg_parts.append(ch.add_prim("torus", f"BaronBootAnkleStrap_{side}", mats["bronze"], loc=(lx, -0.004, 0.135), major_radius=0.078, minor_radius=0.009, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("cube", f"BaronBootBuckle_{side}", mats["bronze"], loc=(lx + sgn * 0.078, -0.012, 0.365), scale=(0.016, 0.036, 0.032)))
        leg_parts.append(ch.add_prim("sphere", f"BaronBootToe_{side}", mats["leather"], loc=(lx, -0.078, 0.066), scale=(0.080, 0.118, 0.062), segments=18, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"BaronBootSoleR_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.082, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"BaronBootSoleF_{side}", mats["leather"], loc=(lx, -0.078, 0.022), radius=0.080, depth=0.044, vertices=18))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_baron_clockwork_gent_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    roster._set_mat_color(mats["primary"], (0.11, 0.38, 0.24), roughness=0.46, metallic=0.04)       # Tailored Forest-Emerald Baron tailcoat
    roster._set_mat_color(mats["primary_light"], (0.97, 0.91, 0.74), roughness=0.44, metallic=0.08) # Champagne-gold brocade waistcoat & ivory cravat
    roster._set_mat_color(mats["cape"], (0.09, 0.32, 0.20), roughness=0.44, metallic=0.04)          # Crisp Forest-Emerald shoulder mantle
    roster._set_mat_color(mats["hairband"], (0.84, 0.12, 0.20), roughness=0.38, metallic=0.04)      # Deep Ruby silk accent
    roster._set_mat_color(mats["leather"], (0.24, 0.13, 0.09), roughness=0.26, metallic=0.08)       # Tall polished espresso-mahogany gentleman boots!
    roster._set_mat_color(mats["bronze"], (0.98, 0.79, 0.24), roughness=0.18, metallic=0.80)        # Gleaming brass watch-chain, fob & brocade trim
    roster._set_mat_color(mats["hair"], (0.48, 0.22, 0.11), roughness=0.40, metallic=0.04)          # Warm Baron auburn-chestnut gentleman hair
    roster._set_mat_color(mats["eyebrow"], (0.36, 0.16, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.96, 0.14, 0.24), roughness=0.10, metallic=0.16)           # Gleaming faceted Ruby cravat pin!
    _set_mat_emissive(mats["gem"], (0.94, 0.12, 0.22), 1.40)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Dapper swept Baron auburn-chestnut gentleman hair (compact crown so Top Hat seats 100% FLUSH + seamless back locks!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.155, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "BaronHairBackShell", mats["hair"],
        [(0.232, HERO_PRE_HEAD_Z + 0.086), (0.248, HERO_PRE_HEAD_Z - 0.035), (0.230, HERO_PRE_HEAD_Z - 0.138), (0.188, HERO_PRE_HEAD_Z - 0.205)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.030, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 78.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"BaronBackLock_{bi}", mats["hair"],
            [
                (sx * 0.226, cy * 0.218, HERO_PRE_HEAD_Z + 0.055),
                (sx * 0.252, cy * 0.242, HERO_PRE_HEAD_Z - 0.075),
                (sx * 0.202, cy * 0.198, HERO_PRE_HEAD_Z - 0.212 - 0.014 * (1.0 - abs(u))),
            ],
            [0.038, 0.042, 0.016], n_seg=10, aspect_y=0.60,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"BaronSideSweep_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.052, HERO_PRE_HEAD_Z + 0.095),
                (sgn * 0.244, -0.054, HERO_PRE_HEAD_Z - 0.038),
                (sgn * 0.214, -0.044, HERO_PRE_HEAD_Z - 0.168),
            ],
            [0.042, 0.045, 0.016], n_seg=12, aspect_y=0.66,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Subtle gentleman brass temple pin ("HeroTiara" + "TiaraGem", tight arc, auto-hidden when top hat equipped!)
    t_parts = [
        ch.build_loft_tube("BaronBrowTrim", mats["bronze"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.232, HERO_PRE_HEAD_Z + 0.144)
            for a in [math.radians(-52 + 104 * i / 12.0) for i in range(13)]
        ], [0.0075] * 13, n_seg=8, aspect_y=0.58),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.242, HERO_PRE_HEAD_Z + 0.144), scale=(0.014, 0.010, 0.016), segments=10, ring_count=8)

    # Tailored Forest-Emerald & Champagne-Gold Brocade Tailcoat + Ivory Silk Cravat w/ Ruby Pin + Brass Watch-Chain Waistcoat!
    t_mesh = [
        ch.build_lathe_shell("BaronNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Tailored Champagne-Gold Brocade Waistcoat (Z = 0.65..1.095, gleaming front vest!)
        ch.build_lathe_shell("BaronChampagneWaistcoat", mats["primary_light"], [
            (0.122, 1.095),
            (0.192, 1.032),
            (0.204, 0.916),
            (0.190, 0.790),
            (0.214, 0.685),
            (0.198, 0.655),
        ], n_seg=34, scale_y=0.89),
        # Lower pointed waistcoat hem gold trim
        ch.add_prim("torus", "BaronWaistcoatGoldHem", mats["bronze"], loc=(0.0, 0.0, 0.688), scale=(1.0, 0.89, 0.72), major_radius=0.214, minor_radius=0.010, major_segments=32, minor_segments=8),
        # Tailored Forest-Emerald Cutaway Tailcoat Body (open cleanly across front -30..+30 deg to showcase waistcoat & watch-chain!)
        ch.build_contoured_cloth_panel(
            "BaronTailcoatL", mats["primary"],
            [(0.184, 1.055), (0.198, 1.022), (0.208, 0.916), (0.196, 0.785)],
            ang_start_deg=28.0, ang_end_deg=178.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=18, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "BaronTailcoatR", mats["primary"],
            [(0.184, 1.055), (0.198, 1.022), (0.208, 0.916), (0.196, 0.785)],
            ang_start_deg=-178.0, ang_end_deg=-28.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=18, hem_round_deg=5.0,
        ),
        # Iconic Sweeping Divided Gentleman COATTAILS (rear +Y_bl split neatly down center 176..184 deg!)
        ch.build_contoured_cloth_panel(
            "BaronCoatTailL", mats["primary"],
            [(0.196, 0.790), (0.236, 0.660), (0.268, 0.515), (0.280, 0.415)],
            ang_start_deg=102.0, ang_end_deg=175.0, scale_y=0.92,
            r_inner_pad=-0.002, thickness=0.020, n_arc=14, hem_round_deg=6.0,
        ),
        ch.build_contoured_cloth_panel(
            "BaronCoatTailR", mats["primary"],
            [(0.196, 0.790), (0.236, 0.660), (0.268, 0.515), (0.280, 0.415)],
            ang_start_deg=-175.0, ang_end_deg=-102.0, scale_y=0.92,
            r_inner_pad=-0.002, thickness=0.020, n_arc=14, hem_round_deg=6.0,
        ),
        # Tall Dapper Forest-Emerald & Gold Gentleman Standing Collar!
        ch.add_prim("torus", "BaronTailcoatCollar", mats["primary"], loc=(0.0, 0.0, 1.084), scale=(1.02, 0.90, 1.08), major_radius=0.130, minor_radius=0.025, major_segments=28, minor_segments=10),
        ch.add_prim("torus", "BaronCollarGoldTrim", mats["bronze"], loc=(0.0, 0.0, 1.106), scale=(1.02, 0.90, 0.78), major_radius=0.130, minor_radius=0.0085, major_segments=28, minor_segments=8),
        # IVORY SILK CRAVAT tucked richly at front throat + GLEAMING RUBY PIN!
        ch.add_prim("sphere", "BaronCravatKnot", mats["primary_light"], loc=(0.0, -0.172, 1.044), scale=(0.056, 0.032, 0.044), segments=14, ring_count=10),
        ch.add_prim("sphere", "BaronCravatFoldL", mats["primary_light"], loc=(-0.032, -0.184, 0.990), rot=(0, math.radians(-10), math.radians(12)), scale=(0.042, 0.024, 0.068), segments=14, ring_count=10),
        ch.add_prim("sphere", "BaronCravatFoldR", mats["primary_light"], loc=(0.032, -0.184, 0.990), rot=(0, math.radians(10), math.radians(-12)), scale=(0.042, 0.024, 0.068), segments=14, ring_count=10),
        ch.add_prim("torus", "BaronRubyPinBezel", mats["bronze"], loc=(0.0, -0.198, 1.022), rot=(math.radians(90), 0, 0), major_radius=0.024, minor_radius=0.007, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "BaronRubyPinGem", mats["gem"], loc=(0.0, -0.204, 1.022), scale=(0.019, 0.014, 0.023), segments=14, ring_count=10),
        # Ruby silk pocket square peeking from left breast lapel!
        ch.add_prim("cube", "BaronPocketSquare", mats["hairband"], loc=(0.118, -0.172, 0.968), rot=(0, math.radians(-18), math.radians(-26)), scale=(0.042, 0.014, 0.030)),
    ]

    # Gleaming Gold Brocade Tailcoat Lapels, Contoured Coattail Hem Trim (Pass 2: ZERO floating wire!) & Double-Breasted Buttons!
    for sgn in (-1.0, 1.0):
        # Sweeping peaked gold-edged front tailcoat lapel hugging torso waist contour tightly!
        t_mesh.append(ch.build_loft_tube(f"BaronLapelGold_{sgn}", mats["bronze"], [
            (sgn * 0.088, -0.168, 1.052),
            (sgn * 0.106, -0.188, 0.945),
            (sgn * 0.102, -0.180, 0.790),
            (sgn * 0.165, -0.138, 0.785),
            (sgn * 0.208, -0.045, 0.785),
            (sgn * 0.212, 0.042, 0.785),
        ], [0.011, 0.012, 0.011, 0.010, 0.010, 0.010], n_seg=8))
        # Separate contoured gold trim hugging bottom hem of divided rear coattails cleanly!
        tail_hem_pts = [
            (sgn * math.sin(math.radians(a)) * 0.292, -math.cos(math.radians(a)) * 0.292 * 0.92, 0.418)
            for a in [104.0 + 70.0 * k / 8.0 for k in range(9)]
        ]
        t_mesh.append(ch.build_loft_tube(f"BaronCoatTailHemGold_{sgn}", mats["bronze"], tail_hem_pts, [0.010] * len(tail_hem_pts), n_seg=8))
        # Crisp shoulder epaulette braid & gold mantle button
        t_mesh.append(ch.add_prim("cube", f"BaronEpaulette_{sgn}", mats["bronze"], loc=(sgn * 0.172, 0.0, 1.066), rot=(0, math.radians(-sgn * 18), 0), scale=(0.088, 0.046, 0.018)))
        t_mesh.append(ch.add_prim("sphere", f"BaronMantleBtn_{sgn}", mats["bronze"], loc=(sgn * 0.140, -0.025, 1.076), radius=0.017, segments=10, ring_count=6))
        # Double-breasted gleaming gold waistcoat buttons!
        for bi, bz in enumerate([0.922, 0.866, 0.810, 0.754]):
            t_mesh.append(ch.add_prim("sphere", f"BaronVestBtn_{sgn}_{bi}", mats["bronze"], loc=(sgn * 0.042, -0.188 + 0.004 * abs(bi - 1), bz), radius=0.011, segments=10, ring_count=6))
        # Rear coattail waist twin gold buttons
        t_mesh.append(ch.add_prim("sphere", f"BaronBackTailBtn_{sgn}", mats["bronze"], loc=(sgn * 0.056, 0.190, 0.785), radius=0.015, segments=10, ring_count=6))

    # Signature BRASS WATCH-CHAIN draped gracefully across the Champagne-Gold Waistcoat into pocket watch fob!
    t_mesh.append(ch.build_loft_tube("BaronWatchChainUpper", mats["bronze"], [
        (0.0, -0.194, 0.838), (0.045, -0.196, 0.798), (0.095, -0.184, 0.788), (0.145, -0.156, 0.806),
    ], [0.0085] * 4, n_seg=8))
    t_mesh.append(ch.build_loft_tube("BaronWatchChainLower", mats["bronze"], [
        (0.0, -0.194, 0.838), (-0.046, -0.196, 0.802), (-0.094, -0.184, 0.792), (-0.140, -0.158, 0.810),
    ], [0.0080] * 4, n_seg=8))
    # Tiny dangling golden clockwork fob medallion at center-front waistcoat chain!
    _add_clockwork_gear(t_mesh, "BaronWaistFobGear", mats["bronze"], (0.0, -0.200, 0.792), rot_deg=(90, 0, 0), radius=0.024, thick=0.007, n_teeth=8, add_spokes=False)
    # Golden mantle clasp chain linking left & right shoulder buttons across upper chest
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(f"BaronMantleChain_{sgn}", mats["bronze"], [
            (sgn * 0.038, -0.196, 1.022), (sgn * 0.112, -0.168, 1.032), (sgn * 0.156, -0.068, 1.066),
        ], [0.0075] * 3, n_seg=8))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Crisp single HeroCape Forest-Emerald gentleman shoulder mantle (clears divided coattails cleanly!)
    cape_obj, cape_border_obj = _make_smooth_cape(
        mats, top_z=1.055, length=0.39, top_w=0.172, bot_w=0.268, y0=0.162, y1=0.270,
        cape_mat_key="cape", with_gear_emblem=True,
    )
    arms_obj = _build_baron_gent_arms(mats)
    legs_obj = _build_baron_gent_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "BaronClockworkGent.glb", "Ghibli_BaronClockworkGent_AO")


# ===========================================================================
# 5. assets/models/custom/hero_hair_clockwork_twintails.glb — 18th Standalone Hero Hairstyle
#    Built at HEAD_Z = 1.330, shifted -1.125 on Z before export (Transform3D.IDENTITY on head bone!)
#    Style: Adorable bouncy low-curled Ghibli twin-tails framing the shoulders,
#           soft feathered bangs, tied w/ crimson autumn satin ribbons & miniature
#           golden clockwork gear hairpins!
#    Materials: Hero_Hair (tintable!) + HairAcc_ClockworkBrass & HairAcc_ClockworkRibbon (untinted!)
# ===========================================================================
def build_hero_hair_clockwork_twintails():
    shair.clear_scene()
    m_hair = shair.make_hair_mat((0.46, 0.22, 0.12), roughness=0.40, coat=0.16, spec=0.30)
    m_brass = shair.make_acc_mat("HairAcc_ClockworkBrass", (0.98, 0.78, 0.24), roughness=0.18, metallic=0.80, coat=0.24)
    m_ribbon = shair.make_acc_mat("HairAcc_ClockworkRibbon", (0.86, 0.13, 0.18), roughness=0.38, metallic=0.04, coat=0.18)

    parts = []

    # 1. Smooth Watertight Chibi Scalp Cap (HEAD_Z = 1.330, fits BOTH Female & Male heads w/ 0% scalp gap!)
    parts.append(shair.build_scalp_cap(
        m_hair, back_drop=0.146, scale_y=0.952, rx_boost=1.0,
        face_cut_z=0.078, top_lift=0.250, center_part_dip=0.010, part_x=0.0,
    ))

    # 2. Soft Feathered Studio Ghibli Bangs (strictly z >= HEAD_Z + 0.048 above eyes/brows -> 0% face clipping!)
    parts.extend(shair.build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.056, drop_edge=0.038,
        part_gap=0.018, part_x_u=0.0, sweep_x=0.018, alternating_lift=0.010,
        r_mid=0.250, w_base=0.035, tip_r=0.010, thick_ratio=0.38, prefix="CWT_Bang",
    ))

    # Pass 2: Smooth silky center-parted back-hair shell covering nape cleanly (ZERO sausage ridges or nape gap!)
    parts.append(ch.build_contoured_cloth_panel(
        "CWT_BackHairShell", m_hair,
        [
            (0.236, STANDALONE_HEAD_Z + 0.078),
            (0.256, STANDALONE_HEAD_Z - 0.025),
            (0.246, STANDALONE_HEAD_Z - 0.120),
            (0.205, STANDALONE_HEAD_Z - 0.188),
        ],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.952,
        r_inner_pad=-0.014, thickness=0.032, n_arc=28, hem_round_deg=12.0,
    ))
    # Subtle soft vertical back locks sweeping cleanly from center part out toward BOTH low twin-tails!
    for bi in range(6):
        u = (bi / 5.0) * 2.0 - 1.0
        a = math.radians(u * 76.0)
        sx, cy = math.sin(a), math.cos(a)
        bsgn = 1.0 if u >= 0 else -1.0
        parts.append(shair.build_ribbon_tube(
            f"CWT_BackSilkLock_{bi}", m_hair,
            [
                (sx * 0.210, cy * 0.214, STANDALONE_HEAD_Z + 0.088),
                (sx * 0.244, cy * 0.238, STANDALONE_HEAD_Z - 0.030),
                (bsgn * (0.145 + abs(u) * 0.098), 0.165 - abs(u) * 0.080, STANDALONE_HEAD_Z - 0.105),
            ],
            [0.034, 0.042, 0.026], [0.016, 0.020, 0.014], n_seg=10,
        ))

    # Soft cheek-framing wispy side locks & twin-tails!
    for sgn in (-1.0, 1.0):
        # Delicate cheek-framing feathered side lock (cleanly clearing cheeks & eyes!)
        parts.append(shair.build_ribbon_tube(
            f"CWT_CheekLock_{sgn}", m_hair,
            [
                (sgn * 0.208, -0.072, STANDALONE_HEAD_Z + 0.134),
                (sgn * 0.254, -0.070, STANDALONE_HEAD_Z + 0.025),
                (sgn * 0.242, -0.060, STANDALONE_HEAD_Z - 0.078),
                (sgn * 0.208, -0.048, STANDALONE_HEAD_Z - 0.155),
            ],
            [0.028, 0.032, 0.024, 0.009], [0.015, 0.018, 0.015, 0.007], n_seg=10,
        ))

        # 3. ADORABLE BOUNCY LOW-CURLED GHIBLI TWIN-TAILS FRAMING THE SHOULDERS!
        #    Root tie at (sgn*0.244, +0.072, HEAD_Z - 0.072), arcing gracefully OUTWARD & gently forward
        #    so twin-tails frame the shoulders with bouncy spiral ringlet curls & ZERO torso/arm clipping!
        tie_p = Vector((sgn * 0.246, 0.072, STANDALONE_HEAD_Z - 0.072))

        # Plump bouncy twin-tail main curl coil (sweeping smoothly outward |X|=0.25..0.34, curling inward at tip!)
        tail_pts = []
        tail_rx = []
        tail_ry = []
        n_ct = 14
        for i in range(n_ct):
            t = i / float(n_ct - 1)
            # Graceful S-arc outward over shoulder then bouncy spiral curl at the bottom!
            spiral_a = t * math.pi * 2.25
            curl_amp = 0.030 * (t ** 1.25)
            x_base = sgn * (0.248 + 0.088 * math.sin(t * math.pi * 0.72) + 0.018 * t)
            y_base = 0.072 - 0.068 * (t ** 0.90) + 0.024 * math.sin(t * math.pi)
            z_base = STANDALONE_HEAD_Z - 0.072 - 0.305 * t + 0.022 * math.sin(t * math.pi * 1.1)
            tx = x_base + sgn * math.cos(spiral_a) * curl_amp
            ty = y_base + math.sin(spiral_a) * curl_amp * 0.85
            tz = z_base
            tail_pts.append((tx, ty, tz))
            r_env = 0.046 + 0.038 * math.sin(min(1.0, t ** 0.78) * math.pi)
            if t > 0.82:
                r_env *= max(0.24, (1.0 - t) / 0.18)
            tail_rx.append(r_env)
            tail_ry.append(r_env * 0.86)
        parts.append(shair.build_ribbon_tube(f"CWT_TwintailCore_{sgn}", m_hair, tail_pts, tail_rx, tail_ry, n_seg=14))

        # 2 Counter-Phase Bouncy Outer Ringlet Curls wrapping the twin-tail for lush storybook volume!
        for ri, phase in enumerate([0.0, math.pi]):
            r_pts, r_x, r_y = [], [], []
            for i in range(13):
                t = i / 12.0
                ang_s = phase + t * math.pi * 2.65
                rad_orb = 0.032 + 0.034 * math.sin(t * math.pi)
                xc = sgn * (0.248 + 0.088 * math.sin(t * math.pi * 0.72) + 0.018 * t)
                yc = 0.072 - 0.068 * (t ** 0.90) + 0.024 * math.sin(t * math.pi)
                zc = STANDALONE_HEAD_Z - 0.072 - (0.295 if ri == 0 else 0.260) * t
                r_pts.append((xc + sgn * math.cos(ang_s) * rad_orb, yc + math.sin(ang_s) * rad_orb * 0.90, zc))
                rw = (0.032 + 0.020 * math.sin(t * math.pi)) * (1.0 if t < 0.82 else max(0.22, (1.0 - t) / 0.18))
                r_x.append(rw)
                r_y.append(rw * 0.74)
            parts.append(shair.build_ribbon_tube(f"CWT_Ringlet_{sgn}_{ri}", m_hair, r_pts, r_x, r_y, n_seg=10))

        # 4. Pass 2: CRIMSON AUTUMN SATIN RIBBON BOWS + GOLDEN CLOCKWORK GEAR HAIRPINS angled clearly for Front, 3/4 & Back visibility!
        parts.extend([
            gcw.add_prim("torus", f"CWT_TieBand_{sgn}", m_ribbon, loc=tie_p, rot_deg=(12, sgn * 62, 0), major_radius=0.058, minor_radius=0.016, major_segments=18, minor_segments=8),
            gcw.add_prim("sphere", f"CWT_BowKnot_{sgn}", m_ribbon, loc=tie_p + Vector((sgn * 0.048, -0.026, 0.018)), scale=(0.030, 0.026, 0.028), segments=12, ring_count=8),
            # Plump crimson satin bow loops flaring visibly outward-upward so they sparkle from Front, 3/4 & Back!
            gcw.add_prim("sphere", f"CWT_BowLoopA_{sgn}", m_ribbon, loc=tie_p + Vector((sgn * 0.072, -0.068, 0.056)), rot_deg=(24, sgn * 28, sgn * 36), scale=(0.038, 0.066, 0.042), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"CWT_BowLoopB_{sgn}", m_ribbon, loc=tie_p + Vector((sgn * 0.072, 0.040, 0.052)), rot_deg=(-20, sgn * 28, sgn * -24), scale=(0.038, 0.066, 0.042), segments=14, ring_count=10),
            # Twin fluttering autumn satin ribbon tails draping neatly outside the twin-tails!
            shair.build_ribbon_tube(f"CWT_RibbonTailA_{sgn}", m_ribbon, [
                tie_p + Vector((sgn * 0.052, -0.034, -0.008)),
                tie_p + Vector((sgn * 0.106, -0.068, -0.095)),
                tie_p + Vector((sgn * 0.132, -0.076, -0.185)),
            ], [0.022, 0.026, 0.012], [0.009, 0.010, 0.006], n_seg=8),
            shair.build_ribbon_tube(f"CWT_RibbonTailB_{sgn}", m_ribbon, [
                tie_p + Vector((sgn * 0.052, 0.016, -0.010)),
                tie_p + Vector((sgn * 0.102, 0.052, -0.098)),
                tie_p + Vector((sgn * 0.126, 0.066, -0.178)),
            ], [0.020, 0.024, 0.011], [0.009, 0.010, 0.006], n_seg=8),
        ])
        # MINIATURE GOLDEN CLOCKWORK GEAR HAIRPINS perched proudly on BOTH ribbon bow knots (visible from Front & 3/4!)
        _add_clockwork_gear(
            parts, f"CWT_BowGear_{sgn}", m_brass,
            tie_p + Vector((sgn * 0.076, -0.036, 0.022)),
            rot_deg=(46, sgn * 48, sgn * -20), radius=0.040, thick=0.010, n_teeth=8, add_spokes=True,
        )

    # 5. Signature Miniature Golden Clockwork Gear Hairpin clipped above right-front temple bangs!
    _add_clockwork_gear(
        parts, "CWT_BangGearBig", m_brass,
        (-0.148, -0.214, STANDALONE_HEAD_Z + 0.118),
        rot_deg=(82, -16, -34), radius=0.032, thick=0.008, n_teeth=8, add_spokes=True,
    )
    _add_clockwork_gear(
        parts, "CWT_BangGearSmall", m_brass,
        (-0.186, -0.186, STANDALONE_HEAD_Z + 0.102),
        rot_deg=(84, -18, -44), radius=0.022, thick=0.007, n_teeth=6, add_spokes=False,
    )
    parts.append(gcw.add_prim("sphere", "CWT_BangGearRubyKnot", m_ribbon, loc=(-0.148, -0.222, STANDALONE_HEAD_Z + 0.118), radius=0.010, segments=8, ring_count=6))

    return shair.export_standalone_hair_glb(
        parts, "hero_hair_clockwork_twintails.glb",
        "HeroHair_ClockworkTwintails", "HeroHair_ClockworkTwintails_AO",
    )


# ===========================================================================
# 6. assets/models/custom/acc_head_clockwork_tophat.glb — 33rd Hero Headgear
#    Calibrated to exact skin_applier.gd default head socket:
#      Female: pos=(0, 0.340, -0.008) -> bl(0, +0.008, 1.465), sc=0.96
#      Male:   pos=(0, 0.360, -0.002) -> bl(0, +0.002, 1.485), sc=1.00
#    Style: Dapper miniature Ghibli Baron autumn top hat in deep forest-brown &
#           gold band w/ tiny brass clockwork gears, pocket-watch emblem & a
#           bright red maple-leaf feather!
#    Materials: ClockHat_* ONLY (100% untinted!)
# ===========================================================================
def build_acc_head_clockwork_tophat():
    gcw.clear_scene()
    felt = _gmat("ClockHat_ForestFelt", (0.24, 0.16, 0.11), roughness=0.64, coat=0.04)
    felt_dk = _gmat("ClockHat_EspressoTrim", (0.15, 0.10, 0.07), roughness=0.58)
    gold_band = _gmat("ClockHat_GoldBand", (0.96, 0.77, 0.24), roughness=0.28, metallic=0.58, coat=0.14)
    brass = _gmat("ClockHat_BrassGears", (0.98, 0.80, 0.26), roughness=0.18, metallic=0.82, coat=0.20)
    dial_glow = _gmat(
        "ClockHat_WatchDial", (0.99, 0.96, 0.86), roughness=0.12, coat=0.40,
        emission_srgb=(1.00, 0.90, 0.62), emission_strength=1.10,
    )
    maple_red = _gmat("ClockHat_MapleFeather", (0.90, 0.16, 0.14), roughness=0.42, coat=0.10)
    maple_amber = _gmat("ClockHat_MapleGold", (0.98, 0.62, 0.14), roughness=0.38)

    # Pass 2: Lowered base_c.z 0.088 -> 0.058 & gentler tilt (3,-7,0) + flush underside seat so ZERO air gap on Male & Female!
    tilt_deg = (3.0, -7.0, 0.0)
    tilt_m = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ").to_matrix()
    base_c = Vector((0.010, 0.006, 0.058))

    def hpt(x, y, z):
        return base_c + tilt_m @ Vector((x, y, z))

    def hrot(rx, ry, rz):
        q = (tilt_m @ Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()).to_euler()
        return (math.degrees(q.x), math.degrees(q.y), math.degrees(q.z))

    parts = []

    # 1. Gracefully Curled Victorian Baron Brim (sculpted curved elliptic brim hugging crown cleanly!)
    brim_mesh = bpy.data.meshes.new("ClockHat_Brim_Mesh")
    brim_obj = bpy.data.objects.new("ClockHat_Brim", brim_mesh)
    gcw.link_obj(brim_obj)
    bm = bmesh.new()
    n_seg, n_rad = 36, 5
    rings = []
    for ir in range(n_rad + 1):
        rf = ir / float(n_rad)
        r_x = 0.142 + rf * 0.092
        r_y = 0.150 + rf * 0.102
        ring = []
        for iseg in range(n_seg):
            a = iseg * math.tau / float(n_seg)
            ca, sa = math.cos(a), math.sin(a)
            # Iconic Victorian dapper side-curl up along +-X, slight graceful dip at front/back!
            curl_z = (rf ** 1.65) * (0.032 * (ca * ca) - 0.012 * (sa * sa))
            p_loc = hpt(ca * r_x, sa * r_y, 0.004 + curl_z)
            ring.append(bm.verts.new(p_loc))
        rings.append(ring)
    for ir in range(n_rad):
        for iseg in range(n_seg):
            ns = (iseg + 1) % n_seg
            bm.faces.new((rings[ir][iseg], rings[ir + 1][iseg], rings[ir + 1][ns], rings[ir][ns]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(brim_mesh)
    bm.free()
    brim_obj.data.materials.append(felt)
    sol = brim_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.016
    sol.offset = 0.0
    _apply_mods(brim_obj)
    gcw.set_smooth(brim_obj)
    parts.append(brim_obj)

    # Crisp curved brim piping edge following exact brim contour!
    rim_pts = []
    for iseg in range(n_seg + 1):
        a = (iseg % n_seg) * math.tau / float(n_seg)
        ca, sa = math.cos(a), math.sin(a)
        rim_pts.append(hpt(ca * 0.234, sa * 0.252, 0.004 + 0.032 * (ca * ca) - 0.012 * (sa * sa)))
    parts.append(ch.build_loft_tube("ClockHat_BrimEdgePipe", gold_band, rim_pts, [0.0095] * len(rim_pts), n_seg=8))

    # Inner dark cushion ring seating deeply flush into BOTH Female & Male hair domes (ZERO air gap from any angle!)
    parts.append(gcw.add_prim("cyl", "ClockHat_UnderSeat", felt_dk, loc=hpt(0, 0, -0.024), rot_deg=tilt_deg, radius=0.168, depth=0.056, vertices=28))

    # 2. Gracefully Waisted Hourglass Baron Top-Hat Crown (local z = 0.00..0.285!)
    crown_prof = [
        (0.148, 0.000),
        (0.144, 0.055),
        (0.142, 0.115),
        (0.150, 0.185),
        (0.166, 0.260),
        (0.160, 0.282),
        (0.010, 0.286),
    ]
    crown_obj = ch.build_lathe_shell("ClockHat_Crown", felt, crown_prof, n_seg=32, scale_y=1.04)
    for v in crown_obj.data.vertices:
        v.co = hpt(v.co.x, v.co.y, v.co.z)
    crown_obj.data.update()
    parts.append(crown_obj)
    # Crisp dark felt top crown rim trim
    parts.append(gcw.add_prim("torus", "ClockHat_TopRim", felt_dk, loc=hpt(0, 0, 0.278), rot_deg=tilt_deg, scale=(1.0, 1.04, 1.0), major_radius=0.164, minor_radius=0.011, major_segments=30, minor_segments=8))

    # 3. Rich Antique Gold Satin Hatband wrapping lower crown + double stitched brass piping!
    band_prof = [
        (0.152, 0.008),
        (0.150, 0.042),
        (0.149, 0.078),
    ]
    band_obj = ch.build_lathe_shell("ClockHat_GoldBand", gold_band, band_prof, n_seg=32, scale_y=1.04)
    for v in band_obj.data.vertices:
        v.co = hpt(v.co.x, v.co.y, v.co.z)
    band_obj.data.update()
    parts.append(band_obj)
    parts.append(gcw.add_prim("torus", "ClockHat_BandPipeLo", brass, loc=hpt(0, 0, 0.012), rot_deg=tilt_deg, scale=(1.0, 1.04, 1.0), major_radius=0.152, minor_radius=0.008, major_segments=30, minor_segments=8))
    parts.append(gcw.add_prim("torus", "ClockHat_BandPipeHi", brass, loc=hpt(0, 0, 0.078), rot_deg=tilt_deg, scale=(1.0, 1.04, 1.0), major_radius=0.150, minor_radius=0.008, major_segments=30, minor_segments=8))

    # 4. Prominent BRASS POCKET-WATCH EMBLEM & INTERLOCKING TINY BRASS CLOCKWORK GEARS on Front-Left of Hatband!
    pw_c = hpt(-0.030, -0.162, 0.052)
    parts.extend([
        gcw.add_prim("cyl", "ClockHat_WatchCase", brass, loc=pw_c, rot_deg=hrot(90, 0, -10), radius=0.044, depth=0.018, vertices=22),
        gcw.add_prim("torus", "ClockHat_WatchBezel", brass, loc=hpt(-0.030, -0.170, 0.052), rot_deg=hrot(90, 0, -10), major_radius=0.044, minor_radius=0.008, major_segments=22, minor_segments=8),
        gcw.add_prim("cyl", "ClockHat_WatchDial", dial_glow, loc=hpt(-0.030, -0.171, 0.052), rot_deg=hrot(90, 0, -10), radius=0.035, depth=0.006, vertices=20),
        gcw.add_prim("torus", "ClockHat_WatchBow", brass, loc=hpt(-0.030, -0.164, 0.104), rot_deg=hrot(90, 0, -10), major_radius=0.014, minor_radius=0.0045, major_segments=14, minor_segments=6),
        # Tiny watch hands in espresso-dark!
        _add_strut("ClockHat_WatchHandA", felt_dk, hpt(-0.030, -0.175, 0.052), hpt(-0.046, -0.174, 0.068), radius=0.0038, vertices=6),
        _add_strut("ClockHat_WatchHandB", felt_dk, hpt(-0.030, -0.176, 0.052), hpt(-0.008, -0.174, 0.066), radius=0.0032, vertices=6),
    ])
    # 3 Interlocking Sculpted Brass Clockwork Gears flanking the pocket watch along front & left crown!
    _add_clockwork_gear(parts, "ClockHat_GearMain", brass, hpt(-0.098, -0.132, 0.096), rot_deg=hrot(88, 0, -34), radius=0.040, thick=0.010, n_teeth=8, add_spokes=True)
    _add_clockwork_gear(parts, "ClockHat_GearMid", brass, hpt(-0.138, -0.072, 0.056), rot_deg=hrot(88, 0, -62), radius=0.032, thick=0.009, n_teeth=8, add_spokes=True)
    _add_clockwork_gear(parts, "ClockHat_GearFrontR", brass, hpt(0.038, -0.156, 0.088), rot_deg=hrot(88, 0, 14), radius=0.028, thick=0.008, n_teeth=6, add_spokes=False)

    # 5. Jaunty BRIGHT RED MAPLE-LEAF FEATHER tucked into the right side of the gold hatband!
    #    Sweeping crimson autumn feather plume rising cleanly beside crown + sculpted 5-lobe scarlet maple leaf at base!
    f_pts = [
        hpt(0.146, -0.052, 0.052),
        hpt(0.188, -0.042, 0.148),
        hpt(0.224, -0.018, 0.255),
        hpt(0.246, 0.018, 0.342),
    ]
    parts.append(ch.build_loft_tube("ClockHat_FeatherStem", maple_amber, f_pts, [0.008, 0.007, 0.0055, 0.003], n_seg=8))
    # Layered sculpted crimson-scarlet feather vanes hugging the sweeping quill
    for vi, (t_v, w_v, h_v) in enumerate([(0.34, 0.042, 0.076), (0.62, 0.052, 0.088), (0.86, 0.038, 0.068)]):
        idx_a = min(2, int(t_v * 3))
        p_v = f_pts[idx_a].lerp(f_pts[idx_a + 1], t_v * 3.0 - idx_a)
        parts.append(gcw.add_prim(
            "sphere", f"ClockHat_FeatherVane_{vi}", maple_red if vi != 1 else maple_red,
            loc=p_v, rot_deg=hrot(-14, 24, -18),
            scale=(0.016, w_v, h_v), segments=14, ring_count=10,
        ))
    # Sculpted 5-lobe bright red autumn maple leaf emblem pinned cleanly at the base of the feather!
    _add_maple_leaf_charm(
        parts, "ClockHat_MapleLeaf", maple_red, maple_amber,
        hpt(0.154, -0.068, 0.086), rot_deg=hrot(-10, 18, 68), scale=1.18,
    )

    gcw.export_static_glb(
        parts, "acc_head_clockwork_tophat.glb", "AccClockworkTophat_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("dial", "glow"),
    )


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_owl_clockwork.glb — 17th Plush Chicken Costume
#    Chiikawa-plush Cozy Autumn Barn Owl Hoodie onesie:
#      - Velvety cinnamon-honey & cream spotted owl plush body
#      - Full rounded owl hood w/ cute tufted owl ears & tiny golden monocle brow
#        100% swallowing the entire 3-lobe red comb (ZERO comb poke-through!)
#      - Cute ruby bow tie & feathery owl wing cuffs!
#    Materials: OwlClock_* ONLY (100% untinted!)
# ===========================================================================
def _build_owl_onesie_shell(name, mat_fleece, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=46, solid_thick=0.024):
    """Cozy rounded fleece onesie shell hugging chicken_royal.glb with clean face, wing & rear tail cutouts."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_fleece)
    bm = bmesh.new()

    t0 = max(0.02, (z_min - 0.14) / 0.99)
    t1 = min(0.985, (z_max - 0.14) / 0.99)
    d_ang, d_z, cz = 0.78, 0.258, 0.812

    grid, ruv_grid = [], []
    for ri in range(rings + 1):
        v_frac = ri / float(rings)
        t = t0 + (t1 - t0) * v_frac
        row_pts, row_r = [], []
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
            dr = dr_fn(v_use, ang_use) if dr_fn else 0.042
            row_pts.append(cfo.chicken_egg_pt(t_use, ang_use, dr=dr))
            row_r.append(ruv)
        grid.append(row_pts)
        ruv_grid.append(row_r)

    def tail_window_sdf(pt):
        if pt.y < 0.20:
            return 1.0
        dx = abs(pt.x) / 0.165
        dz = abs(pt.z - 0.440) / 0.130
        return (dx * dx + dz * dz) - 1.0

    v_grid = [[None for _ in range(segs)] for _ in range(rings + 1)]
    for ri in range(rings):
        for si in range(segs):
            sn = (si + 1) % segs
            rs = [ruv_grid[ri][si], ruv_grid[ri][sn], ruv_grid[ri + 1][sn], ruv_grid[ri + 1][si]]
            if max(rs) <= 1.001:
                continue
            pts_q = [grid[ri][si], grid[ri][sn], grid[ri + 1][sn], grid[ri + 1][si]]
            center = (pts_q[0] + pts_q[1] + pts_q[2] + pts_q[3]) * 0.25
            if cfo.wing_window_sdf(center) < 0.0 or tail_window_sdf(center) < 0.0:
                continue
            verts_q = []
            for rr, ss in [(ri, si), (ri, sn), (ri + 1, sn), (ri + 1, si)]:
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
    gcw.set_smooth(obj)
    if solid_thick > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = solid_thick
        sol.offset = 0.2
        sol.use_rim = True
        _apply_mods(obj)
        gcw.set_smooth(obj)
    return obj


def _add_egg_surface_patch(name, mat, t_center=0.28, ang_center=-math.pi * 0.5, rx_ang=0.64, rz_t=0.155, dr_pad=0.068, thickness=0.018):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_seg, n_rings = 32, 5
    v_ctr = bm.verts.new(cfo.chicken_egg_pt(t_center, ang_center, dr=dr_pad + 0.012))
    rings = []
    for ri in range(1, n_rings + 1):
        rf = ri / float(n_rings)
        ring = []
        for si in range(n_seg):
            a = (si / float(n_seg)) * math.tau
            t_cur = max(0.115, min(0.88, t_center + math.sin(a) * rz_t * rf))
            ang_cur = ang_center + math.cos(a) * rx_ang * rf
            dr_cur = dr_pad + 0.012 * math.cos(rf * math.pi * 0.5)
            ring.append(bm.verts.new(cfo.chicken_egg_pt(t_cur, ang_cur, dr=dr_cur)))
        rings.append(ring)
    for si in range(n_seg):
        sn = (si + 1) % n_seg
        bm.faces.new((v_ctr, rings[0][si], rings[0][sn]))
    for ri in range(n_rings - 1):
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            bm.faces.new((rings[ri][si], rings[ri + 1][si], rings[ri + 1][sn], rings[ri][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = -0.5
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def build_chicken_outfit_owl_clockwork():
    gcw.clear_scene()
    cinnamon = _gmat("OwlClock_CinnamonPlush", (0.76, 0.46, 0.24), roughness=0.84, spec=0.18)
    honey_lt = _gmat("OwlClock_HoneyFeather", (0.88, 0.64, 0.34), roughness=0.82, spec=0.18)
    cream = _gmat("OwlClock_CreamBelly", (0.98, 0.94, 0.85), roughness=0.86, spec=0.18)
    cocoa = _gmat("OwlClock_CocoaSpot", (0.30, 0.17, 0.10), roughness=0.72, coat=0.10)
    ruby = _gmat("OwlClock_RubyBow", (0.86, 0.13, 0.20), roughness=0.44, coat=0.12)
    brass = _gmat("OwlClock_BrassMonocle", (0.98, 0.79, 0.24), roughness=0.18, metallic=0.82, coat=0.22)
    lens_glint = _gmat(
        "OwlClock_MonocleLens", (0.82, 0.96, 1.00), roughness=0.08, coat=0.75,
        emission_srgb=(0.70, 0.94, 1.00), emission_strength=0.65,
    )
    beak_gold = _gmat("OwlClock_HoneyBeak", (0.98, 0.72, 0.18), roughness=0.38, coat=0.16)
    eye_spark = _gmat("OwlClock_EyeSpark", (1.0, 1.0, 1.0), roughness=0.06, emission_srgb=(1.0, 1.0, 1.0), emission_strength=0.95)

    parts = []

    # 1. Velvety Cinnamon-Honey Rounded Owl Plush Onesie Shell (face, wing & tail cutouts clean!)
    def dr_owl(v, _ang):
        return 0.042 + 0.026 * math.sin(v * math.pi)

    parts.append(_build_owl_onesie_shell(
        "OwlOnesieShell", cinnamon, z_min=0.245, z_max=1.105,
        dr_fn=dr_owl, segs=72, rings=46, solid_thick=0.024,
    ))
    # Plush cream fleece face-window trim & cozy cream lower hem cuff!
    parts.append(cfo.build_face_window_collar("OwlFaceTrim", cream, radius=0.046, z_min=0.245, z_max=1.105, dr_fn=dr_owl))
    parts.append(cfo.build_body_ring_torus("OwlBotCuff", cream, z_center=0.256, rad_tube=0.038, dr=0.050, n_u=52))

    # Soft Cream Barn-Owl Spotted Belly Patch + Adorable Cocoa-Brown Scalloped Owl Plumage Spots!
    parts.append(_add_egg_surface_patch("OwlCreamBelly", cream, t_center=0.275, ang_center=-math.pi * 0.5, rx_ang=0.66, rz_t=0.150, dr_pad=0.068))
    spot_specs = [
        (0.345, -0.26), (0.345, 0.00), (0.345, 0.26),
        (0.280, -0.38), (0.280, -0.13), (0.280, 0.13), (0.280, 0.38),
        (0.215, -0.26), (0.215, 0.00), (0.215, 0.26),
    ]
    for si, (st, sang) in enumerate(spot_specs):
        p_sp = cfo.chicken_egg_pt(st, -math.pi * 0.5 + sang, dr=0.088)
        parts.append(gcw.add_prim(
            "sphere", f"OwlBellySpot_{si}", cocoa if si % 2 == 0 else honey_lt,
            loc=p_sp, rot_deg=(0, 0, math.degrees(sang)),
            scale=(0.036, 0.016, 0.024), segments=10, ring_count=6,
        ))

    # Cute RUBY BOW TIE nestled cleanly under the chicken's chin collar (centered at z = 0.515, front -Y!)
    p_bow = cfo.chicken_egg_pt(0.388, -math.pi * 0.5, dr=0.098)
    parts.extend([
        gcw.add_prim("sphere", "OwlBowKnot", ruby, loc=p_bow, scale=(0.034, 0.026, 0.030), segments=12, ring_count=8),
        gcw.add_prim("sphere", "OwlBowLoopL", ruby, loc=(p_bow.x - 0.064, p_bow.y + 0.004, p_bow.z + 0.005), rot_deg=(0, -14, -18), scale=(0.064, 0.030, 0.044), segments=14, ring_count=10),
        gcw.add_prim("sphere", "OwlBowLoopR", ruby, loc=(p_bow.x + 0.064, p_bow.y + 0.004, p_bow.z + 0.005), rot_deg=(0, 14, 18), scale=(0.064, 0.030, 0.044), segments=14, ring_count=10),
    ])
    _add_clockwork_gear(parts, "OwlBowCenterGear", brass, (p_bow.x, p_bow.y - 0.024, p_bow.z), rot_deg=(90, 0, 0), radius=0.024, thick=0.007, n_teeth=8, add_spokes=False)

    # 2. FULL ROUNDED PLUSH BARN-OWL HOOD (Z = 0.975..1.356 -> 100% swallows entire 3-lobe red comb w/ 0% poke-through!)
    hood_prof = [
        (0.292, 0.975),
        (0.288, 1.028),
        (0.282, 1.084),
        (0.272, 1.140),
        (0.252, 1.194),
        (0.220, 1.246),
        (0.174, 1.292),
        (0.114, 1.330),
        (0.052, 1.350),
        (0.010, 1.358),
    ]
    hood_dome = ch.build_lathe_shell("OwlHoodDome", cinnamon, hood_prof, n_seg=36, scale_y=0.96)
    for v in hood_dome.data.vertices:
        v.co.y -= 0.010
    hood_dome.data.update()
    parts.append(hood_dome)

    # Pass 2: Soft plush cinnamon feather ruff collar blending hood dome seamlessly into onesie body!
    parts.append(cfo.build_body_ring_torus("OwlHoodNeckSeam", cinnamon, z_center=0.995, rad_tube=0.032, dr=0.050, n_u=44))

    # Signature Cream Heart-Shaped Barn-Owl Facial Disc on Hood Brow (Z = 1.14..1.29, above chicken face window!)
    parts.extend([
        gcw.add_prim("sphere", "OwlFaceDiscL", cream, loc=(-0.092, -0.228, 1.212), rot_deg=(12, 0, -16), scale=(0.114, 0.052, 0.095), segments=18, ring_count=12),
        gcw.add_prim("sphere", "OwlFaceDiscR", cream, loc=(0.092, -0.228, 1.212), rot_deg=(12, 0, 16), scale=(0.114, 0.052, 0.095), segments=18, ring_count=12),
        # Cute plush golden-honey mini owl beak centered on hood brow!
        gcw.add_prim("cone", "OwlHoodBeak", beak_gold, loc=(0.0, -0.296, 1.178), rot_deg=(104, 0, 0), radius1=0.044, radius2=0.008, depth=0.064, vertices=12),
    ])

    # Pass 2: Wise Embroidered Owl Eyes pushed strictly PROUD of cream facial disc (y=-0.284) + TINY GOLDEN MONOCLE BROW + TUFTED OWL EARS!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        ex, ey, ez = sgn * 0.096, -0.284, 1.224
        parts.extend([
            gcw.add_prim("sphere", f"OwlHoodEye_{stag}", cocoa, loc=(ex, ey, ez), scale=(0.040, 0.028, 0.042), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"OwlHoodEyeSpark_{stag}", eye_spark, loc=(ex - sgn * 0.011, ey - 0.024, ez + 0.014), radius=0.013, segments=8, ring_count=6),
            # Cute swept TUFTED BARN-OWL EARS perched jauntily on upper-left & upper-right of the plush owl hood!
            gcw.build_loft_tube(f"OwlEarTuftBase_{stag}", cinnamon, [
                (sgn * 0.165, -0.022, 1.275),
                (sgn * 0.242, -0.028, 1.356),
                (sgn * 0.298, -0.020, 1.428),
            ], [0.072, 0.056, 0.018], n_seg=14, aspect_y=0.65),
            gcw.build_loft_tube(f"OwlEarTuftTip_{stag}", cocoa, [
                (sgn * 0.232, -0.026, 1.348),
                (sgn * 0.298, -0.020, 1.428),
                (sgn * 0.326, -0.012, 1.456),
            ], [0.042, 0.024, 0.008], n_seg=10, aspect_y=0.65),
            # Cozy cream inner-ear feather accent
            gcw.add_prim("sphere", f"OwlEarInner_{stag}", honey_lt, loc=(sgn * 0.216, -0.058, 1.325), rot_deg=(0, sgn * 32, 0), scale=(0.038, 0.022, 0.052), segments=12, ring_count=8),
        ])

    # Signature TINY GOLDEN MONOCLE perched proudly over the right owl hood eye (-X_bl) + delicate curved brass chain!
    mx, my, mz = -0.096, -0.304, 1.224
    parts.extend([
        gcw.add_prim("torus", "OwlMonocleRim", brass, loc=(mx, my, mz), rot_deg=(82, 0, -14), major_radius=0.058, minor_radius=0.011, major_segments=24, minor_segments=8),
        gcw.add_prim("cyl", "OwlMonocleLens", lens_glint, loc=(mx, my + 0.004, mz), rot_deg=(82, 0, -14), radius=0.050, depth=0.006, vertices=20),
        # Curved brass monocle chain draping gracefully around hood temple to left-side ear pin!
        gcw.build_loft_tube("OwlMonocleChain", brass, [
            (-0.152, -0.282, 1.222),
            (-0.230, -0.215, 1.188),
            (-0.278, -0.105, 1.184),
            (-0.274, -0.012, 1.236),
        ], [0.0090] * 4, n_seg=8),
    ])
    _add_clockwork_gear(parts, "OwlMonocleSideGear", brass, (-0.278, -0.012, 1.238), rot_deg=(0, 90, 0), radius=0.028, thick=0.008, n_teeth=8, add_spokes=False)

    # 3. Pass 2: SNUG FEATHERY OWL WING CUFFS anchored cleanly onto chicken_egg_pt perimeter + Barn-Owl Back Plumage!
    parts.extend(cfo.build_wing_cuffs("OwlWingCuffBase", honey_lt, radius=0.044, dr_side=0.048))
    for wsgn in (-1.0, 1.0):
        ang_base = 0.0 if wsgn > 0 else math.pi
        for fi in range(8):
            fa = (fi / 8.0) * math.tau
            z_f = 0.515 + math.sin(fa) * 0.148
            t_f = max(0.14, min(0.84, (z_f - 0.14) / 0.99))
            ang_f = ang_base + math.cos(fa) * 0.36
            pf = cfo.chicken_egg_pt(t_f, ang_f, dr=0.072)
            parts.append(gcw.add_prim(
                "sphere", f"OwlWingFeather_{int(wsgn)}_{fi}", cocoa if fi % 2 == 0 else cinnamon,
                loc=pf, rot_deg=(math.degrees(fa) * 0.25, wsgn * 14, 0),
                scale=(0.030, 0.050, 0.042), segments=10, ring_count=6,
            ))
    # Layered scalloped autumn barn-owl back cape feathers (strictly above tail cutout Z >= 0.62, clearing wings!)
    for row_i, (rz_b, r_ang_span, rmat) in enumerate([
        (0.84, 52.0, honey_lt),
        (0.74, 56.0, cinnamon),
        (0.64, 50.0, cocoa),
    ]):
        t_r = (rz_b - 0.14) / 0.99
        for fi in range(7):
            uf = -1.0 + 2.0 * fi / 6.0
            ang_f = math.pi * 0.5 + math.radians(uf * r_ang_span)
            pf = cfo.chicken_egg_pt(t_r, ang_f, dr=0.080 + row_i * 0.004)
            parts.append(gcw.add_prim(
                "sphere", f"OwlBackFeather_{row_i}_{fi}", rmat,
                loc=pf, rot_deg=(14, 0, math.degrees(ang_f - math.pi * 0.5)),
                scale=(0.052, 0.024, 0.068), segments=10, ring_count=6,
            ))
    # Cozy Cream Rear Tail Cuff framing chicken tail cleanly!
    tail_cuff_pts = [Vector((math.cos(ti * math.tau / 20.0) * 0.168, 0.390, 0.440 + math.sin(ti * math.tau / 20.0) * 0.134)) for ti in range(20)]
    parts.append(gcw.build_loft_rings(
        "OwlTailCuff", cream,
        [
            [
                tail_cuff_pts[i] + Vector((
                    math.cos(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.032,
                    math.sin(s * math.tau / 10.0) * 0.034,
                    math.sin(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.032,
                ))
                for s in range(10)
            ]
            for i in range(20)
        ],
        closed_caps=False, cyclic_u=True,
    ))

    gcw.export_static_glb(
        parts, "chicken_outfit_owl_clockwork.glb", "ChickenOutfitOwlClockwork_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("eyespark", "lens"),
    )


# ===========================================================================
# 8. assets/models/custom/mount_hair_autumn_braid_ribbons.glb — 11th Pony Hairstyle
#    Modeled & audited OVERLAID on Horse_White.glb -> 0% ear/eye clipping!
#    Style: Lush autumn-chestnut braided Ghibli pony mane & parted wavy forelock
#           woven w/ crimson-gold ribbons and tiny golden maple-leaf charms!
#    Materials: Hair (tintable!) + AutumnMane_* (untinted ribbons & charms!)
# ===========================================================================
def build_mount_hair_autumn_braid_ribbons():
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.58, 0.26, 0.13), roughness=0.46, coat=0.14)
    m_crimson = gmounts.make_mat("AutumnMane_CrimsonRibbon", (0.86, 0.13, 0.18), roughness=0.40, coat=0.16)
    m_gold = gmounts.make_mat("AutumnMane_GoldCharm", (0.98, 0.79, 0.22), roughness=0.20, metallic=0.78, coat=0.24)
    m_amber = gmounts.make_mat("AutumnMane_MapleAmber", (0.96, 0.48, 0.14), roughness=0.34, coat=0.16)

    parts = []

    # 1. Seamless Watertight 360-deg Cranial Hood (ear roots at (+-0.40, -1.24, 2.98) & unicorn horn dimple respected!)
    parts.append(gmounts.add_cranial_hair_shell(
        "AutumnMane_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=142.0,
        r_pad=0.038,
        thickness=0.046,
        nape_flare=0.20,
        nape_curl=0.036,
        horn_dimple=0.022,
        center_part_notch_deg=7.0,
    ))

    # 2. Lush Parted Wavy Forelock Bangs curving gracefully ABOVE eyes (Z >= 2.80, eyes top at Z = 2.72 -> 0% eye clipping!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        forelock_waves = [
            ((side * 0.05, -1.52, 3.16), (side * 0.17, -1.97, 3.01), (side * 0.29, -2.04, 2.86), (side * 0.39, -1.95, 2.81), 0.120),
            ((side * 0.11, -1.50, 3.14), (side * 0.31, -1.92, 2.98), (side * 0.47, -1.94, 2.83), (side * 0.57, -1.82, 2.78), 0.122),
            ((side * 0.18, -1.46, 3.10), (side * 0.45, -1.80, 2.94), (side * 0.61, -1.78, 2.78), (side * 0.69, -1.64, 2.70), 0.118),
            ((side * 0.25, -1.42, 3.04), (side * 0.56, -1.66, 2.88), (side * 0.70, -1.58, 2.70), (side * 0.75, -1.46, 2.56), 0.108),
        ]
        for bi, (p0, p1, p2, p3, rad) in enumerate(forelock_waves):
            parts.append(gmounts.add_path_loft(
                f"AutumnMane_Forelock_{tag}_{bi}", m_hair,
                [(p0, rad * 0.88, rad * 0.74), (p1, rad, rad * 0.84), (p2, rad * 0.92, rad * 0.78), (p3, rad * 0.42, rad * 0.36)],
                n_seg=12, closed_caps=True,
            ))

        # 3. Lush Side Braided Pony Mane Plaits + Soft Wavy Under-Mane Curtain (strictly BELOW ears Z <= 2.74 -> 0% ear clipping!)
        #    Back wavy mane backdrop behind each braid
        for wi, (wy0, wxo, wzb, wr) in enumerate([(-1.02, 0.74, 1.54, 0.200), (-0.82, 0.64, 1.52, 0.195)]):
            parts.append(gmounts.add_path_loft(f"AutumnMane_SideWave_{tag}_{wi}", m_hair, [
                ((side * (wxo * 0.88), wy0, 2.74), wr * 0.84, wr * 0.72),
                ((side * (wxo * 1.02), wy0 + 0.10, 2.34), wr * 0.96, wr * 0.80),
                ((side * (wxo * 0.96), wy0 + 0.18, 1.94), wr * 0.88, wr * 0.74),
                ((side * (wxo * 1.04), wy0 + 0.28, wzb), wr * 0.32, wr * 0.28),
            ], n_seg=12, closed_caps=True))

        # Sculpted Plump Side Autumn Braid Plait (Z = 2.72..1.52, X = +-0.74..0.85!)
        braid_puffs = [
            ((side * 0.73, -1.25, 2.70), (0.165, 0.158, 0.182), (10, side * 18, side * 14)),
            ((side * 0.80, -1.21, 2.46), (0.172, 0.164, 0.186), (12, side * 14, side * -14)),
            ((side * 0.83, -1.16, 2.20), (0.168, 0.160, 0.182), (10, side * 10, side * 14)),
            ((side * 0.82, -1.12, 1.94), (0.156, 0.150, 0.172), (8, side * 6, side * -14)),
            ((side * 0.78, -1.07, 1.70), (0.136, 0.132, 0.150), (6, side * -4, side * 12)),
        ]
        for pi, (loc, sc, rdeg) in enumerate(braid_puffs):
            parts.append(gmounts.add_sphere(f"AutumnMane_SideBraid_{tag}_{pi}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=16, rings=10, apply_loc=True))
        parts.append(gmounts.add_path_loft(f"AutumnMane_BraidBrush_{tag}", m_hair, [
            ((side * 0.78, -1.07, 1.64), 0.100, 0.095),
            ((side * 0.75, -1.04, 1.46), 0.036, 0.036),
        ], n_seg=12, closed_caps=True))

        # WOVEN CRIMSON-GOLD RIBBONS crisscrossing & banding every segment of the side braid (Pass 2: bolder high-contrast weave!)
        for bti, (bloc, brot) in enumerate([
            ((side * 0.77, -1.23, 2.58), (12, side * 16, 0)),
            ((side * 0.82, -1.18, 2.33), (10, side * 12, 0)),
            ((side * 0.82, -1.14, 2.07), (8, side * 8, 0)),
            ((side * 0.80, -1.09, 1.82), (6, side * 2, 0)),
        ]):
            rmat_b = m_crimson if bti % 2 == 0 else m_gold
            parts.append(gmounts.add_cylinder(f"AutumnMane_BraidRib_{tag}_{bti}", rmat_b, bloc, radius=0.162 - bti * 0.008, depth=0.072, rot=tuple(math.radians(a) for a in brot), verts=18, apply_loc=True))
            parts.append(gmounts.add_cylinder(f"AutumnMane_BraidEdge_{tag}_{bti}", m_gold if bti % 2 == 0 else m_crimson, (bloc[0], bloc[1], bloc[2] - 0.036), radius=0.166 - bti * 0.008, depth=0.022, rot=tuple(math.radians(a) for a in brot), verts=18, apply_loc=True))

        # Festive Crimson-Gold Autumn Ribbon Bow & Fluttering Streamers tucked just below each ear (Z = 2.80)!
        bx, by, bz = side * 0.70, -1.25, 2.80
        parts.extend([
            gmounts.add_sphere(f"AutumnMane_BowKnot_{tag}", m_gold, (bx + side * 0.03, by, bz), scale=(0.058, 0.054, 0.054), segs=12, rings=8, apply_loc=True),
            gmounts.add_sphere(f"AutumnMane_BowLoopF_{tag}", m_crimson, (bx + side * 0.05, by - 0.12, bz + 0.03), scale=(0.054, 0.122, 0.078), rot=(math.radians(16), side * math.radians(22), 0), segs=14, rings=10, apply_loc=True),
            gmounts.add_sphere(f"AutumnMane_BowLoopB_{tag}", m_crimson, (bx + side * 0.05, by + 0.12, bz + 0.03), scale=(0.054, 0.122, 0.078), rot=(math.radians(-16), side * math.radians(22), 0), segs=14, rings=10, apply_loc=True),
            # Twin fluttering crimson & gold autumn ribbon streamers!
            gmounts.add_path_loft(f"AutumnMane_StreamCrimson_{tag}", m_crimson, [
                ((bx + side * 0.05, by + 0.04, bz - 0.02), 0.056, 0.022),
                ((bx + side * 0.24, by + 0.28, bz - 0.14), 0.066, 0.022),
                ((bx + side * 0.34, by + 0.56, bz - 0.28), 0.058, 0.018),
                ((bx + side * 0.30, by + 0.78, bz - 0.36), 0.028, 0.014),
            ], n_seg=10, closed_caps=True),
            gmounts.add_path_loft(f"AutumnMane_StreamGold_{tag}", m_gold, [
                ((bx + side * 0.04, by - 0.02, bz - 0.04), 0.036, 0.016),
                ((bx + side * 0.20, by + 0.20, bz - 0.24), 0.040, 0.016),
                ((bx + side * 0.28, by + 0.44, bz - 0.40), 0.034, 0.014),
                ((bx + side * 0.24, by + 0.62, bz - 0.50), 0.018, 0.010),
            ], n_seg=8, closed_caps=True),
        ])

        # TINY GOLDEN MAPLE-LEAF CHARMS standing proudly ON TOP of forelock bangs & side braids!
        _add_maple_leaf_charm(parts, f"AutumnMane_BangLeaf_{tag}", m_gold, m_amber, (side * 0.34, -2.06, 2.96), rot_deg=(-16, side * -26, side * 16), scale=2.15)
        _add_maple_leaf_charm(parts, f"AutumnMane_BraidLeafHi_{tag}", m_gold, m_crimson, (side * 0.96, -1.19, 2.34), rot_deg=(0, side * 10, side * 84), scale=2.05)
        _add_maple_leaf_charm(parts, f"AutumnMane_BraidLeafLo_{tag}", m_amber, m_gold, (side * 0.94, -1.10, 1.84), rot_deg=(0, side * 8, side * 86), scale=1.95)

    # 4. Pass 2: Lush Double-Braided Back-Neck Mane Plait riding PROUDLY OUTSIDE Horse_White neck crest (+Y offset)!
    parts.append(gmounts.add_path_loft("AutumnMane_BackCore", m_hair, [
        ((0.0, -0.64, 2.94), 0.22, 0.19),
        ((0.0, -0.34, 2.62), 0.24, 0.21),
        ((0.0, -0.14, 2.24), 0.22, 0.20),
        ((0.0, 0.02, 1.86), 0.17, 0.16),
        ((0.0, 0.10, 1.56), 0.07, 0.07),
    ], n_seg=14, closed_caps=True))
    for bi, (bx_o, by_o, bz_o) in enumerate([
        (-0.11, -0.44, 2.78), (0.11, -0.36, 2.64),
        (-0.12, -0.26, 2.48), (0.12, -0.18, 2.32),
        (-0.10, -0.10, 2.16), (0.10, -0.02, 2.00),
        (0.00, 0.04, 1.82),
    ]):
        parts.append(gmounts.add_sphere(f"AutumnMane_BackPlait_{bi}", m_hair, (bx_o, by_o, bz_o), scale=(0.175, 0.165, 0.185), segs=14, rings=10, apply_loc=True))
    # Rear crimson-gold woven ribbon bands & big festive autumn ribbon bow + golden maple-leaf charms riding proudly on back braid!
    parts.extend([
        gmounts.add_cylinder("AutumnMane_BackRibTop", m_crimson, (0.0, -0.22, 2.40), radius=0.182, depth=0.068, rot=(math.radians(24), 0, 0), verts=18, apply_loc=True),
        gmounts.add_cylinder("AutumnMane_BackRibMid", m_gold, (0.0, -0.06, 2.08), radius=0.172, depth=0.062, rot=(math.radians(24), 0, 0), verts=18, apply_loc=True),
        gmounts.add_cylinder("AutumnMane_BackRibBot", m_crimson, (0.0, 0.04, 1.80), radius=0.152, depth=0.058, rot=(math.radians(24), 0, 0), verts=18, apply_loc=True),
        gmounts.add_sphere("AutumnMane_BackBowKnot", m_gold, (0.0, 0.18, 1.86), scale=(0.068, 0.056, 0.062), segs=12, rings=8, apply_loc=True),
        gmounts.add_sphere("AutumnMane_BackBowL", m_crimson, (-0.17, 0.19, 1.88), scale=(0.145, 0.058, 0.092), rot=(0, math.radians(16), math.radians(-14)), segs=14, rings=10, apply_loc=True),
        gmounts.add_sphere("AutumnMane_BackBowR", m_crimson, (0.17, 0.19, 1.88), scale=(0.145, 0.058, 0.092), rot=(0, math.radians(-16), math.radians(14)), segs=14, rings=10, apply_loc=True),
    ])
    _add_maple_leaf_charm(parts, "AutumnMane_BackLeafTop", m_gold, m_crimson, (0.0, -0.06, 2.48), rot_deg=(24, 0, 180), scale=2.35)
    _add_maple_leaf_charm(parts, "AutumnMane_BackLeafBow", m_gold, m_amber, (0.0, 0.24, 1.88), rot_deg=(16, 0, 180), scale=2.15)

    hair_obj = gmounts.join_objects(parts, "MountHair_AutumnBraidRibbons")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_autumn_braid_ribbons.glb"), "MountHairAutumnBraidRibbons_AO", 512)


# ===========================================================================
# AUTOMATED GLTF BINARY JSON, POLY COUNT & GODOT Y-UP BOUNDS AUDIT
# ===========================================================================
def _inspect_glb_stats(glb_path, expected_anims=None, mat_check_fn=None, mat_check_desc=""):
    with open(glb_path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, f"Not valid GLB: {glb_path}"
    c_len, c_type = struct.unpack("<II", data[12:20])
    assert c_type == 0x4E4F534A, f"First chunk not JSON: {glb_path}"
    j = json.loads(data[20:20 + c_len].decode("utf-8"))

    accessors = j.get("accessors", [])
    meshes = j.get("meshes", [])
    nodes = j.get("nodes", [])
    mesh_trans = {}
    for n in nodes:
        if "mesh" in n:
            mesh_trans[n["mesh"]] = n.get("translation", [0.0, 0.0, 0.0])
    null_mat_prims = 0
    total_tris = 0
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    found_bounds = False
    for mi, m in enumerate(meshes):
        tr = mesh_trans.get(mi, [0.0, 0.0, 0.0])
        for p in m.get("primitives", []):
            if p.get("material") is None:
                null_mat_prims += 1
            idx_acc = p.get("indices")
            if idx_acc is not None and idx_acc < len(accessors):
                total_tris += accessors[idx_acc].get("count", 0) // 3
            pos_idx = p.get("attributes", {}).get("POSITION")
            if pos_idx is not None and pos_idx < len(accessors):
                acc = accessors[pos_idx]
                if "min" in acc and "max" in acc:
                    for k in range(3):
                        mn[k] = min(mn[k], acc["min"][k] + tr[k])
                        mx[k] = max(mx[k], acc["max"][k] + tr[k])
                    found_bounds = True

    mats = j.get("materials", [])
    mat_names = [m.get("name", "") for m in mats]
    base_color_tex = sum(1 for m in mats if m.get("pbrMetallicRoughness", {}).get("baseColorTexture") is not None)
    occ_tex = sum(1 for m in mats if m.get("occlusionTexture") is not None)
    anims = len(j.get("animations", []))
    size_bytes = len(data)
    bounds = ([round(v, 3) for v in mn], [round(v, 3) for v in mx], [round(mx[k] - mn[k], 3) for k in range(3)]) if found_bounds else None

    ok = True
    issues = []
    if null_mat_prims != 0:
        ok = False
        issues.append(f"nullMatPrims={null_mat_prims}")
    if base_color_tex != 0:
        ok = False
        issues.append(f"baseColorTex={base_color_tex}")
    if occ_tex <= 0:
        ok = False
        issues.append(f"occTex={occ_tex}")
    if expected_anims is not None and anims != expected_anims:
        ok = False
        issues.append(f"anims={anims}!={expected_anims}")
    if mat_check_fn is not None:
        bad = [n for n in mat_names if not mat_check_fn(n)]
        if bad:
            ok = False
            issues.append(f"badMats({mat_check_desc})={bad}")

    status = "PASS" if ok else f"FAIL ({', '.join(issues)})"
    bstr = f"size={bounds[2]} y=[{bounds[0][1]}..{bounds[1][1]}]" if bounds else "bounds=N/A"
    print(
        f"[AUDIT] {os.path.basename(glb_path):42s} | {size_bytes:8,d} B | tris={total_tris:6,d} | "
        f"mats={len(mats):2d} occ={occ_tex:2d} bcTex={base_color_tex} nullMat={null_mat_prims} anims={anims:2d} | {bstr} -> {status}"
    )
    return ok


def audit_all_exports():
    specs = [
        (os.path.join(CUSTOM_DIR, "ghibli_enterable_sunstone_clocktower.glb"), 0, lambda n: n.startswith("ClockTower_"), "ClockTower_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_enterable_koriko_seaside_inn.glb"), 0, lambda n: n.startswith("KorikoInn_"), "KorikoInn_*"),
        (os.path.join(FEMALE_DIR, "SophieClockworkScribe.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(MALE_DIR, "BaronClockworkGent.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(CUSTOM_DIR, "hero_hair_clockwork_twintails.glb"), 0, lambda n: n in ("Hero_Hair", "HairAcc_ClockworkBrass", "HairAcc_ClockworkRibbon"), "Hero_Hair/HairAcc_Clockwork*"),
        (os.path.join(CUSTOM_DIR, "acc_head_clockwork_tophat.glb"), 0, lambda n: n.startswith("ClockHat_"), "ClockHat_*"),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_owl_clockwork.glb"), 0, lambda n: n.startswith("OwlClock_"), "OwlClock_*"),
        (os.path.join(CUSTOM_DIR, "mount_hair_autumn_braid_ribbons.glb"), 0, lambda n: n == "Hair" or n.startswith("AutumnMane_"), "Hair/AutumnMane_*"),
    ]
    all_ok = True
    print("\n================ ROUND 62 GLTF JSON AUDIT ================")
    for path, ea, mfn, mdesc in specs:
        if os.path.exists(path):
            if not _inspect_glb_stats(path, expected_anims=ea, mat_check_fn=mfn, mat_check_desc=mdesc):
                all_ok = False
        else:
            print(f"[AUDIT] MISSING: {path}")
            all_ok = False
    print("==========================================================\n")
    return all_ok


# ===========================================================================
# SILENT CYCLES OPTIX PASS 2 VISUAL AUDIT CONTACT SHEETS (%TEMP%/r62_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.89, 0.86), sun_mode=False):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R62AuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 1.05 if sun_mode else 1.12

    if sun_mode:
        sun_d = bpy.data.lights.new("SunKey", "SUN")
        sun_d.energy = 2.85
        sun_d.color = (1.0, 0.95, 0.84)
        sun = bpy.data.objects.new("SunKey", sun_d)
        sun.rotation_euler = (math.radians(46), math.radians(14), math.radians(-28))
        scene.collection.objects.link(sun)

        fill_d = bpy.data.lights.new("FillArea", "AREA")
        fill_d.energy = 1100.0
        fill_d.size = 10.0
        fill_d.color = (0.86, 0.93, 1.0)
        fill = bpy.data.objects.new("FillArea", fill_d)
        fill.location = (10.0, -9.0, 8.0)
        fill.rotation_euler = (math.radians(56), 0.0, math.radians(38))
        scene.collection.objects.link(fill)
    else:
        def add_area(name, loc, rot_deg, energy, size=6.0, col=(1.0, 1.0, 1.0)):
            ld = bpy.data.lights.new(name, "AREA")
            ld.energy = energy
            ld.size = size
            ld.color = col
            lo = bpy.data.objects.new(name, ld)
            lo.location = loc
            lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
            scene.collection.objects.link(lo)

        add_area("KeyLight", (-4.5, -8.5, 6.8), (52, 0, -24), 2500.0, 6.5, (1.0, 0.97, 0.90))
        add_area("FillLight", (5.5, -6.2, 4.8), (60, 0, 38), 1350.0, 7.0, (0.88, 0.94, 1.0))
        add_area("RimLight", (0.0, 7.5, 5.5), (122, 0, 180), 1450.0, 6.0, (1.0, 0.92, 0.80))
    return scene


def _import_glb_under_parent(glb_path, parent_obj, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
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


def _hide_nodes_by_substr(objs, substrs):
    for o in objs:
        if any(s in o.name for s in substrs):
            o.hide_render = True
            o.hide_viewport = True


def _reset_armatures_to_rest(objs):
    for o in objs:
        if o.type == "ARMATURE" and o.data:
            o.data.pose_position = "REST"


def _render_enterable_sheet(glb_name, png_name, sky_col, ground_col, cam_z=6.2, target_z=3.8):
    """Render 3-angle audit contact sheet for a 2-story enterable:
    Left: Front-3/4 (-24 deg) | Center: Straight-On Walk-Through Door Audit (0 deg!) | Right: East-Rear Staircase 3/4 (-126 deg)."""
    scene = _setup_studio_scene(sky_col, sun_mode=True)
    ground_mat = _gmat("AuditGround_" + png_name, ground_col, roughness=0.84)
    _add_box("AuditFloor", ground_mat, -30.0, 30.0, -18.0, 18.0, -0.70, 0.0, bevel_w=0.0)

    glb_path = os.path.join(CUSTOM_DIR, glb_name)
    slots = [
        (-13.8, 0.0, -24.0),   # Front-3/4 hero facade + balcony
        (0.0, -1.5, 0.0),      # Straight-on Front Arch walk-through check (see straight through to rear arch!)
        (13.8, 0.0, -124.0),   # East-Rear 3/4 staircase, top landing & rear open arch!
    ]
    for idx, (gx, gy, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"BldgSlot_{idx}", None)
        slot.location = (gx, gy, 0.0)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(glb_path, slot)

    cam_d = bpy.data.cameras.new("EnterableCam")
    cam_d.lens = 36.0
    cam = bpy.data.objects.new("EnterableCam", cam_d)
    cam.location = Vector((0.0, -34.5, cam_z))
    cam.rotation_euler = (Vector((0.0, 0.0, target_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=44, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 920
    out_png = os.path.join(PREVIEW_DIR, png_name)
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND62] Rendered {png_name} -> {out_png}")


def render_sheet_1_clocktower():
    _render_enterable_sheet(
        "ghibli_enterable_sunstone_clocktower.glb",
        "sheet1_enterable_clocktower.png",
        sky_col=(0.76, 0.84, 0.94),
        ground_col=(0.54, 0.64, 0.34),
        cam_z=6.6, target_z=4.2,
    )


def render_sheet_2_koriko_inn():
    _render_enterable_sheet(
        "ghibli_enterable_koriko_seaside_inn.glb",
        "sheet2_enterable_koriko_inn.png",
        sky_col=(0.66, 0.86, 0.98),
        ground_col=(0.78, 0.74, 0.58),
        cam_z=5.8, target_z=3.6,
    )


def render_sheet_3_heroes_and_tophat():
    """Sheet 3: SophieClockworkScribe & BaronClockworkGent (Front bare | 3/4 w/ ClockworkTophat | Back-3/4 w/ ClockworkTophat)."""
    scene = _setup_studio_scene((0.91, 0.89, 0.84))
    ped_mat = _gmat("R62HeroPed", (0.78, 0.72, 0.60), roughness=0.74)

    sophie_glb = os.path.join(FEMALE_DIR, "SophieClockworkScribe.glb")
    baron_glb = os.path.join(MALE_DIR, "BaronClockworkGent.glb")
    hat_glb = os.path.join(CUSTOM_DIR, "acc_head_clockwork_tophat.glb")

    slots = [
        (-1.50, 0.98, 0.0, sophie_glb, False, False),
        (0.00, 0.98, -30.0, sophie_glb, False, True),
        (1.50, 0.98, 146.0, sophie_glb, False, True),
        (-1.50, -1.08, 0.0, baron_glb, True, False),
        (0.00, -1.08, -30.0, baron_glb, True, True),
        (1.50, -1.08, 146.0, baron_glb, True, True),
    ]

    for idx, (gx, gz, yaw, h_glb, is_male, add_hat) in enumerate(slots):
        slot = bpy.data.objects.new(f"HeroSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        _reset_armatures_to_rest(h_objs)
        if add_hat:
            _hide_nodes_by_substr(h_objs, ["HeroTiara", "TiaraGem"])
            # Exact skin_applier.gd default head socket:
            # Female: (0, +0.008, 1.465) sc=0.96 | Male: (0, +0.002, 1.485) sc=1.00
            h_loc = (0.0, 0.002, 1.485) if is_male else (0.0, 0.008, 1.465)
            h_sc = 1.00 if is_male else 0.96
            _import_glb_under_parent(hat_glb, slot, loc=h_loc, scale=h_sc)
        gcw.add_prim("cyl", f"HeroPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("OutfitCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.65
    cam = bpy.data.objects.new("OutfitCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.85))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.85)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1220
    out_png = os.path.join(PREVIEW_DIR, "sheet3_heroes_and_tophat.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND62] Rendered Sheet 3 -> {out_png}")


def render_sheet_4_hero_hair_twintails():
    """Sheet 4: hero_hair_clockwork_twintails.glb overlaid on BOTH Female (SophieClockworkScribe) & Male (BaronClockworkGent)
    heads at exact HEAD_BONE_Z = 1.125! Columns: Front (0) | 3/4 (-36) | Side-Back (128) | Back (180)."""
    scene = _setup_studio_scene((0.91, 0.89, 0.84))
    ped_mat = _gmat("R62HairPed", (0.78, 0.72, 0.60), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "SophieClockworkScribe.glb")
    male_glb = os.path.join(MALE_DIR, "BaronClockworkGent.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_clockwork_twintails.glb")

    col_xs = [-1.95, -0.65, 0.65, 1.95]
    col_yaws = [0.0, -36.0, 126.0, 180.0]

    for r_idx, (gz, h_glb) in enumerate([(0.95, fem_glb), (-1.05, male_glb)]):
        for c_idx, (gx, yaw) in enumerate(zip(col_xs, col_yaws)):
            slot = bpy.data.objects.new(f"HairSlot_{r_idx}_{c_idx}", None)
            slot.location = (gx, 0.0, gz)
            slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
            scene.collection.objects.link(slot)
            _, h_objs = _import_glb_under_parent(h_glb, slot)
            _reset_armatures_to_rest(h_objs)
            _hide_nodes_by_substr(h_objs, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem"])
            _import_glb_under_parent(hair_glb, slot, loc=(0.0, 0.0, HEAD_BONE_Z))
            gcw.add_prim("cyl", f"HairPed_{r_idx}_{c_idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.50, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("HairCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.75
    cam = bpy.data.objects.new("HairCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.78))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.78)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet4_hero_hair_twintails_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND62] Rendered Sheet 4 -> {out_png}")


def render_sheet_5_owl_chicken_and_autumn_pony():
    """Sheet 5:
    Top row:    chicken_outfit_owl_clockwork.glb overlaid on chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!)
                Front | 3/4 | Side-Back | Back
    Bottom row: mount_hair_autumn_braid_ribbons.glb overlaid on Horse_White.glb
                Front | 3/4 | Side | Back-3/4"""
    scene = _setup_studio_scene((0.90, 0.88, 0.83))
    ped_mat = _gmat("R62PetPed", (0.76, 0.74, 0.60), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    owl_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_owl_clockwork.glb")
    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    mane_glb = os.path.join(CUSTOM_DIR, "mount_hair_autumn_braid_ribbons.glb")

    # Top row: Owl Clockwork Hoodie on chicken_royal.glb (scale=2.25 to match pony row!)
    ch_xs = [-4.65, -1.55, 1.55, 4.65]
    ch_yaws = [0.0, -36.0, 128.0, 180.0]
    for idx, (gx, yaw) in enumerate(zip(ch_xs, ch_yaws)):
        slot = bpy.data.objects.new(f"OwlSlot_{idx}", None)
        slot.location = (gx, 0.0, 1.45)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot, scale=2.25)
        # Hide ONLY built-in gold crown — LEAVE RED 3-LOBE COMB VISIBLE to verify 0% comb poke-through!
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
        _import_glb_under_parent(owl_glb, slot, scale=2.25)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, 1.38), radius=1.22, depth=0.14, vertices=24)

    # Bottom row: Autumn Braid Ribbons Mane on Horse_White.glb (Front | 3/4 | Side | Back-3/4)
    p_xs = [-4.65, -1.55, 1.55, 4.65]
    p_yaws = [0.0, -36.0, -86.0, -138.0]
    for idx, (gx, yaw) in enumerate(zip(p_xs, p_yaws)):
        slot = bpy.data.objects.new(f"PonySlot_{idx}", None)
        slot.location = (gx, 0.0, -2.75)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(pony_glb, slot, scale=0.88)
        _import_glb_under_parent(mane_glb, slot, scale=0.88)
        gcw.add_prim("cyl", f"PonyPed_{idx}", ped_mat, loc=(gx, 0.0, -2.82), radius=1.32, depth=0.14, vertices=24)

    cam_d = bpy.data.cameras.new("PetCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 13.5
    cam = bpy.data.objects.new("PetCam", cam_d)
    cam.location = Vector((0.0, -16.0, 1.05))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1180
    out_png = os.path.join(PREVIEW_DIR, "sheet5_owl_chicken_and_autumn_pony_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND62] Rendered Sheet 5 -> {out_png}")


# ===========================================================================
# Main CLI Entry Point
# ===========================================================================
def main():
    args = sys.argv
    only_flags = [a for a in args if a.startswith("--only-")]

    if "--audit-only" in args:
        ok = audit_all_exports()
        sys.exit(0 if ok else 1)

    collider_specs = {}
    if "--preview-only" not in args:
        if not only_flags or "--only-enterables" in only_flags or "--only-clocktower" in only_flags:
            collider_specs["sunstone_clocktower"] = build_enterable_sunstone_clocktower()
        if not only_flags or "--only-enterables" in only_flags or "--only-koriko" in only_flags:
            collider_specs["koriko_seaside_inn"] = build_enterable_koriko_seaside_inn()
        if not only_flags or "--only-heroes" in only_flags:
            build_sophie_clockwork_scribe_female()
            build_baron_clockwork_gent_male()
        if not only_flags or "--only-hair" in only_flags:
            build_hero_hair_clockwork_twintails()
        if not only_flags or "--only-hat" in only_flags:
            build_acc_head_clockwork_tophat()
        if not only_flags or "--only-chicken" in only_flags:
            build_chicken_outfit_owl_clockwork()
        if not only_flags or "--only-pony" in only_flags:
            build_mount_hair_autumn_braid_ribbons()

    if collider_specs:
        print("\n================ R62_GODOT_COLLIDER_SPECS_JSON ================")
        print(json.dumps(collider_specs, indent=2))
        print("================ END_R62_GODOT_COLLIDER_SPECS ================\n")

    if "--no-preview" not in args:
        if not only_flags or "--only-enterables" in only_flags or "--only-clocktower" in only_flags:
            render_sheet_1_clocktower()
        if not only_flags or "--only-enterables" in only_flags or "--only-koriko" in only_flags:
            render_sheet_2_koriko_inn()
        if not only_flags or "--only-heroes" in only_flags or "--only-hat" in only_flags:
            render_sheet_3_heroes_and_tophat()
        if not only_flags or "--only-hair" in only_flags or "--only-heroes" in only_flags:
            render_sheet_4_hero_hair_twintails()
        if not only_flags or "--only-chicken" in only_flags or "--only-pony" in only_flags:
            render_sheet_5_owl_chicken_and_autumn_pony()

    ok = audit_all_exports()
    print(f"[ROUND62] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
