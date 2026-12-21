# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
r"""
Round 63 Studio Ghibli Sakura Moon-Festival & Spirit Night-Market Builder
(Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (strictly ONLY creating this script & these 8 GLBs):
  1. assets/models/custom/ghibli_night_market_food_stall.glb   — Interactive Spirit Night-Market Ramen & Dango Stall (~3.2x2.3x2.9m, MarketStall_*)
  2. assets/models/custom/ghibli_sky_lantern_shrine.glb        — Interactive Moon-Festival Sky Lantern Release Altar (~2.4x2.4x3.2m, LanternAltar_*)
  3. assets/models/heroes_female/ChihiroFestivalYukata.glb     — 29th Female Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  4. assets/models/heroes_male/HakuFestivalHakama.glb          — 28th Male Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  5. assets/models/custom/hero_hair_festival_odango_buns.glb   — 19th Standalone Hero Hairstyle (Hero_Hair + HairAcc_FestivalKanzashi / HairAcc_FestivalTassel)
  6. assets/models/custom/acc_back_festival_taiko_halo.glb     — 33rd Hero Back Accessory (spine_03 halo, TaikoHalo_* untinted)
  7. assets/models/custom/chicken_outfit_taiyaki_festival.glb  — 18th Plush Chicken Costume (TaiyakiFest_* untinted, 0% comb poke-through)
  8. assets/models/custom/mount_hair_sakura_festival_tassels.glb — 12th Pony Hairstyle (Hair + FestivalMane_* untinted, 0% ear/eye clipping)

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_round63_sakura_festival_market.py

Optional flags:
  --only-stall | --only-altar | --only-heroes | --only-hair | --only-halo | --only-chicken | --only-pony
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r63_previews/.
CRITICAL PBR RULE: ALWAYS passes multiply_into_albedo=False to gpu_utils.bake_ao_and_wire_gltf
so vibrant Studio Ghibli baseColorFactor colors are preserved (verified bcTex=0, nullMatPrims=0, occTex>0!).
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
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r63_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(FEMALE_DIR, exist_ok=True)
os.makedirs(MALE_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Pre-neck-drop head center used when building hero outfits (ch.build_chibi_armature drops by 0.055 -> 1.330)
HERO_PRE_HEAD_Z = 1.385
# Post-neck-drop head center & head bone Z used by standalone hero hairstyles
STANDALONE_HEAD_Z = 1.330
HEAD_BONE_Z = 1.125
# Exact spine_03 bone head Z in HeroRig (for auditing acc_back_festival_taiko_halo overlay!)
SPINE_03_BONE_Z = 0.980

# Recommended BACK_SOCKET_SPECS entry for festival_taiko_halo (Godot Y-up spine_03 space):
#   "festival_taiko_halo": {"bone": "spine_03", "slot": "halo",
#       "f_pos": Vector3(0.0, 0.215, -0.240), "m_pos": Vector3(0.0, 0.220, -0.250),
#       "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.94}
TAIKO_HALO_F_SOCKET_GD = (0.0, 0.215, -0.240)
TAIKO_HALO_M_SOCKET_GD = (0.0, 0.220, -0.250)
TAIKO_HALO_F_SCALE = 0.90
TAIKO_HALO_M_SCALE = 0.94
OUTFIT_BACK_PAD_GD = -0.015  # Standard _get_outfit_back_pad for ChihiroFestivalYukata & HakuFestivalHakama


# ===========================================================================
# Shared Material, Architecture & Festival Sculpting Helpers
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


def _add_box(name, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.014):
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = max(0.006, abs(x1 - x0))
    sy = max(0.006, abs(y1 - y0))
    sz = max(0.006, abs(z1 - z0))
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


def _add_sakura_blossom(parts, prefix, petal_mat, center_mat, loc, rot_deg=(0, 0, 0), radius=0.036, thick=0.010):
    """Sculpted 5-petal Studio Ghibli sakura blossom facing local -Y (or rotated via rot_deg)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    for pi in range(5):
        ang = math.radians(90.0 + pi * 72.0)
        px = math.cos(ang) * radius * 0.62
        pz = math.sin(ang) * radius * 0.62
        p_w = ctr + rmat @ Vector((px, 0.0, pz))
        q_w = (rmat @ Euler((0.0, -ang + math.pi * 0.5, 0.0), "XYZ").to_matrix()).to_euler()
        parts.append(gcw.add_prim(
            "sphere", f"{prefix}_Petal_{pi}", petal_mat,
            loc=p_w,
            rot_deg=(math.degrees(q_w.x), math.degrees(q_w.y), math.degrees(q_w.z)),
            scale=(radius * 0.44, thick, radius * 0.58),
            segments=10, ring_count=6,
        ))
    parts.append(gcw.add_prim(
        "sphere", f"{prefix}_Core", center_mat,
        loc=ctr + rmat @ Vector((0.0, -thick * 0.65, 0.0)),
        scale=(radius * 0.30, thick * 1.15, radius * 0.30),
        segments=10, ring_count=6,
    ))


def _add_curved_japanese_roof(name, mat, x0, x1, y0, y1, z_eave, z_peak, ridge_axis="X", overhang_x=0.36, overhang_y=0.34, curve_sag=0.14, tip_lift=0.08, thick=0.11):
    """Graceful Studio Ghibli curved Japanese kawara slate roof with upturned eave flare."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    xa, xb = x0 - overhang_x, x1 + overhang_x
    ya, yb = y0 - overhang_y, y1 + overhang_y
    xm, ym = (xa + xb) * 0.5, (ya + yb) * 0.5
    n_s = 7
    n_len = 8

    verts_top = []
    verts_bot = []
    if ridge_axis == "X":
        for il in range(n_len + 1):
            vl = (il / float(n_len)) * 2.0 - 1.0  # -1..+1 along X
            px = xm + vl * ((xb - xa) * 0.5)
            end_lift = tip_lift * (abs(vl) ** 2.6)
            row_t, row_b = [], []
            for s in range(-n_s, n_s + 1):
                u = s / float(n_s)
                py = ym + u * ((yb - ya) * 0.5)
                au = abs(u)
                # Concave sorimaru Japanese roof curve + slight upturned eave tip!
                pz = z_peak - (z_peak - z_eave) * (au ** 1.10) - curve_sag * math.sin(au * math.pi) + end_lift * (0.4 + 0.6 * au)
                row_t.append(bm.verts.new((px, py, pz)))
                row_b.append(bm.verts.new((px, py, pz - thick)))
            verts_top.append(row_t)
            verts_bot.append(row_b)
    else:
        for il in range(n_len + 1):
            vl = (il / float(n_len)) * 2.0 - 1.0
            py = ym + vl * ((yb - ya) * 0.5)
            end_lift = tip_lift * (abs(vl) ** 2.6)
            row_t, row_b = [], []
            for s in range(-n_s, n_s + 1):
                u = s / float(n_s)
                px = xm + u * ((xb - xa) * 0.5)
                au = abs(u)
                pz = z_peak - (z_peak - z_eave) * (au ** 1.10) - curve_sag * math.sin(au * math.pi) + end_lift * (0.4 + 0.6 * au)
                row_t.append(bm.verts.new((px, py, pz)))
                row_b.append(bm.verts.new((px, py, pz - thick)))
            verts_top.append(row_t)
            verts_bot.append(row_b)

    n_p = 2 * n_s + 1
    for il in range(n_len):
        for ip in range(n_p - 1):
            bm.faces.new((verts_top[il][ip], verts_top[il][ip + 1], verts_top[il + 1][ip + 1], verts_top[il + 1][ip]))
            bm.faces.new((verts_bot[il + 1][ip], verts_bot[il + 1][ip + 1], verts_bot[il][ip + 1], verts_bot[il][ip]))
    # Gable end faces
    for ip in range(n_p - 1):
        bm.faces.new((verts_bot[0][ip], verts_bot[0][ip + 1], verts_top[0][ip + 1], verts_top[0][ip]))
        bm.faces.new((verts_top[-1][ip], verts_top[-1][ip + 1], verts_bot[-1][ip + 1], verts_bot[-1][ip]))
    # Front & back eave faces
    for il in range(n_len):
        bm.faces.new((verts_bot[il][0], verts_top[il][0], verts_top[il + 1][0], verts_bot[il + 1][0]))
        bm.faces.new((verts_top[il][-1], verts_bot[il][-1], verts_bot[il + 1][-1], verts_top[il + 1][-1]))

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


def _add_gable_triangle_wall(name, mat, x0, x1, y0, y1, z_base, z_peak, ridge_axis="X"):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    if ridge_axis == "X":
        ym = (y0 + y1) * 0.5
        f0 = bm.verts.new((x0, y0, z_base))
        f1 = bm.verts.new((x0, y1, z_base))
        f2 = bm.verts.new((x0, ym, z_peak))
        b0 = bm.verts.new((x1, y0, z_base))
        b1 = bm.verts.new((x1, y1, z_base))
        b2 = bm.verts.new((x1, ym, z_peak))
    else:
        xm = (x0 + x1) * 0.5
        f0 = bm.verts.new((x0, y0, z_base))
        f1 = bm.verts.new((x1, y0, z_base))
        f2 = bm.verts.new((xm, y0, z_peak))
        b0 = bm.verts.new((x0, y1, z_base))
        b1 = bm.verts.new((x1, y1, z_base))
        b2 = bm.verts.new((xm, y1, z_peak))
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
    print(f"[ROUND63] Exported {out_folder}/{out_file} ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 1. assets/models/custom/ghibli_night_market_food_stall.glb
#    Interactive Ghibli Spirit Night-Market Ramen & Dango Stall (~3.2W x 2.3D x 2.9H)
#    Grounded cleanly at Blender Z=0 with subtle stone base skirt Z=-0.25..0.0!
#    Materials: MarketStall_* ONLY!
# ===========================================================================
def _add_chochin_lantern(parts, prefix, glow_mat, cap_mat, gold_mat, tassel_mat, loc, radius=0.145, height=0.32):
    cx, cy, cz = loc
    # Top hanging cord + lacquered cap collar
    parts.append(_add_arch_prim("cyl", f"{prefix}_Cord", cap_mat, loc=(cx, cy, cz + height * 0.5 + 0.08), radius=0.012, depth=0.14, vertices=8))
    parts.append(_add_arch_prim("cyl", f"{prefix}_CapTop", cap_mat, loc=(cx, cy, cz + height * 0.48), radius=radius * 0.62, depth=0.045, vertices=16))
    parts.append(_add_arch_prim("cyl", f"{prefix}_CapBot", cap_mat, loc=(cx, cy, cz - height * 0.48), radius=radius * 0.58, depth=0.042, vertices=16))
    # Glowing ribbed paper chochin body
    parts.append(_add_arch_prim("sphere", f"{prefix}_Paper", glow_mat, loc=(cx, cy, cz), scale=(radius, radius, height * 0.50), segments=18, ring_count=12))
    # Subtle bamboo/gold paper lantern ribs
    for ri, rz_f in enumerate([-0.26, -0.09, 0.09, 0.26]):
        r_ring = radius * math.sqrt(max(0.15, 1.0 - (rz_f / 0.50) ** 2)) + 0.003
        parts.append(_add_arch_prim("torus", f"{prefix}_Rib_{ri}", gold_mat, loc=(cx, cy, cz + rz_f * height), major_radius=r_ring, minor_radius=0.0055, major_segments=18, minor_segments=6))
    # Hanging red silk lantern tassel!
    parts.append(_add_arch_prim("sphere", f"{prefix}_TasselBead", gold_mat, loc=(cx, cy, cz - height * 0.55), radius=0.022, segments=10, ring_count=6))
    parts.append(_add_arch_prim("cone", f"{prefix}_Tassel", tassel_mat, loc=(cx, cy, cz - height * 0.66), radius1=0.032, radius2=0.010, depth=0.11, vertices=10))


def _add_ramen_bowl(parts, prefix, bowl_mat, lacquer_mat, broth_mat, cream_mat, pink_mat, green_mat, cedar_mat, steam_mat, loc, scale=1.16):
    cx, cy, cz = loc
    s = scale
    # Sculpted revolved ceramic ramen bowl (hollow top for broth!)
    bowl_prof = [
        (0.010 * s, 0.000 * s),
        (0.072 * s, 0.004 * s),
        (0.074 * s, 0.022 * s),
        (0.118 * s, 0.068 * s),
        (0.146 * s, 0.128 * s),
        (0.152 * s, 0.142 * s),
        (0.140 * s, 0.146 * s),
        (0.126 * s, 0.120 * s),
    ]
    bowl = ch.build_lathe_shell(f"{prefix}_Bowl", bowl_mat, bowl_prof, n_seg=24, cap_bot=True, cap_top=False)
    for v in bowl.data.vertices:
        v.co += Vector((cx, cy, cz))
    bowl.data.update()
    parts.append(bowl)
    # Vermilion lacquer decorative rim band around bowl
    parts.append(_add_arch_prim("torus", f"{prefix}_RedRim", lacquer_mat, loc=(cx, cy, cz + 0.136 * s), major_radius=0.148 * s, minor_radius=0.011 * s, major_segments=24, minor_segments=8))
    parts.append(_add_arch_prim("torus", f"{prefix}_MidBand", lacquer_mat, loc=(cx, cy, cz + 0.088 * s), major_radius=0.126 * s, minor_radius=0.008 * s, major_segments=24, minor_segments=8))
    # Rich golden steaming ramen broth disc
    parts.append(_add_arch_prim("cyl", f"{prefix}_Broth", broth_mat, loc=(cx, cy, cz + 0.122 * s), radius=0.132 * s, depth=0.024 * s, vertices=22))
    # Wavy golden noodle mound peeking out of broth
    for ni in range(3):
        na = ni * 1.15 - 0.8
        parts.append(_add_arch_prim("torus", f"{prefix}_Noodle_{ni}", cream_mat, loc=(cx + math.cos(na) * 0.028 * s, cy + math.sin(na) * 0.024 * s, cz + 0.132 * s), rot_deg=(12, -8, math.degrees(na)), major_radius=0.052 * s, minor_radius=0.011 * s, major_segments=16, minor_segments=6))
    # Iconic NARUTOMAKI fishcake slice tilted proudly toward front (-Y) w/ pink spiral swirl!
    nx, ny, nz = cx - 0.044 * s, cy - 0.038 * s, cz + 0.148 * s
    parts.append(_add_arch_prim("cyl", f"{prefix}_NarutoBase", cream_mat, loc=(nx, ny, nz), rot_deg=(38, -16, 12), radius=0.040 * s, depth=0.015 * s, vertices=16))
    parts.append(_add_arch_prim("torus", f"{prefix}_NarutoSwirl", pink_mat, loc=(nx, ny - 0.006 * s, nz + 0.006 * s), rot_deg=(38, -16, 12), major_radius=0.020 * s, minor_radius=0.0072 * s, major_segments=14, minor_segments=6))
    # Savory chashu pork slice + soft-boiled ajitama egg half + fresh green scallion rings!
    parts.append(_add_arch_prim("cyl", f"{prefix}_Chashu", cedar_mat, loc=(cx + 0.046 * s, cy + 0.020 * s, cz + 0.142 * s), rot_deg=(-16, 22, 10), radius=0.044 * s, depth=0.016 * s, vertices=14))
    parts.append(_add_arch_prim("sphere", f"{prefix}_EggWhite", cream_mat, loc=(cx + 0.038 * s, cy - 0.044 * s, cz + 0.142 * s), scale=(0.036 * s, 0.028 * s, 0.020 * s), segments=12, ring_count=8))
    parts.append(_add_arch_prim("sphere", f"{prefix}_EggYolk", broth_mat, loc=(cx + 0.038 * s, cy - 0.046 * s, cz + 0.150 * s), scale=(0.019 * s, 0.017 * s, 0.013 * s), segments=10, ring_count=6))
    for si, (sx, sy) in enumerate([(-0.008, 0.045), (0.016, 0.052), (-0.032, 0.024), (0.004, 0.008)]):
        parts.append(_add_arch_prim("torus", f"{prefix}_Scallion_{si}", green_mat, loc=(cx + sx * s, cy + sy * s, cz + 0.140 * s), major_radius=0.015 * s, minor_radius=0.0055 * s, major_segments=12, minor_segments=6))
    # Pair of warm cedar chopsticks resting neatly across the rim of the ramen bowl!
    for ci, coff in enumerate([-0.014 * s, 0.016 * s]):
        parts.append(_add_strut(
            f"{prefix}_Chopstick_{ci}", cedar_mat,
            (cx - 0.155 * s, cy - 0.072 * s + coff, cz + 0.156 * s),
            (cx + 0.175 * s, cy - 0.056 * s + coff * 1.4, cz + 0.160 * s),
            radius=0.0075 * s, r_top=0.0045 * s, vertices=8,
        ))
    # Pass 2: Soft Studio Ghibli ascending cloud-puff ramen steam (replaces rigid crossing tubes!)
    puff_specs = [
        (-0.026, -0.008, 0.215, (0.030, 0.026, 0.024)),
        (0.018, 0.010, 0.275, (0.036, 0.032, 0.028)),
        (-0.012, -0.004, 0.345, (0.040, 0.034, 0.030)),
        (0.022, 0.006, 0.415, (0.030, 0.026, 0.024)),
    ]
    for pi, (px, py, pz, psc) in enumerate(puff_specs):
        parts.append(_add_soft_puff(f"{prefix}_SteamPuff_{pi}", steam_mat, (cx + px * s, cy + py * s, cz + pz * s), scale=psc, seed=6350 + pi, wob=0.14, subdivisions=2, flatten_bot=0.88))


def build_ghibli_night_market_food_stall():
    gcw.clear_scene()
    stone_skirt = _gmat("MarketStall_StoneSkirt", (0.56, 0.54, 0.50), roughness=0.84)
    warm_cedar = _gmat("MarketStall_WarmCedar", (0.76, 0.48, 0.25), roughness=0.58)
    dark_cedar = _gmat("MarketStall_DarkCedar", (0.34, 0.19, 0.11), roughness=0.62)
    red_lacquer = _gmat("MarketStall_RedLacquer", (0.86, 0.16, 0.14), roughness=0.32, coat=0.36)
    slate_roof = _gmat("MarketStall_DarkSlateRoof", (0.21, 0.25, 0.34), roughness=0.50, coat=0.08)
    slate_rib = _gmat("MarketStall_SlateRidge", (0.30, 0.35, 0.45), roughness=0.46)
    gold = _gmat("MarketStall_GoldFinial", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.75, coat=0.22)
    indigo_noren = _gmat("MarketStall_IndigoNoren", (0.14, 0.24, 0.52), roughness=0.68, double_sided=True)
    cream = _gmat("MarketStall_CreamCrest", (0.99, 0.96, 0.89), roughness=0.54)
    lantern_red = _gmat(
        "MarketStall_LanternGlowRed", (1.00, 0.42, 0.22), roughness=0.20,
        emission_srgb=(1.00, 0.34, 0.12), emission_strength=2.50,
    )
    lantern_cream = _gmat(
        "MarketStall_LanternGlowCream", (1.00, 0.92, 0.66), roughness=0.18,
        emission_srgb=(1.00, 0.86, 0.46), emission_strength=2.60,
    )
    bowl_dark = _gmat("MarketStall_RamenBowl", (0.17, 0.15, 0.18), roughness=0.26, coat=0.42)
    broth_gold = _gmat(
        "MarketStall_RamenBroth", (0.96, 0.66, 0.18), roughness=0.16, coat=0.55,
        emission_srgb=(0.98, 0.60, 0.14), emission_strength=0.65,
    )
    dango_pink = _gmat("MarketStall_DangoPink", (0.99, 0.64, 0.78), roughness=0.44, coat=0.14)
    dango_matcha = _gmat("MarketStall_DangoMatcha", (0.48, 0.82, 0.42), roughness=0.46, coat=0.12)
    steam_wisp = _gmat(
        "MarketStall_SteamWisp", (0.99, 0.98, 0.94), roughness=0.58,
        emission_srgb=(1.00, 0.98, 0.92), emission_strength=0.55,
    )
    brass = _gmat("MarketStall_BrassKettle", (0.92, 0.58, 0.22), roughness=0.26, metallic=0.72, coat=0.18)

    parts = []

    # 1. Subtle Grounded Stone Base Skirt (Z = -0.25..0.04, ~3.16m W x 2.16m D)
    parts.append(_add_box("MS_StoneSkirtMain", stone_skirt, -1.56, 1.56, -1.06, 1.06, -0.25, 0.03, bevel_w=0.025))
    parts.append(_add_box("MS_StoneCurbFront", stone_skirt, -1.46, 1.46, -1.12, -1.02, -0.25, 0.045, bevel_w=0.015))
    # Subtle stone paving seam slabs on ground top Z=0.035
    for si in range(-2, 3):
        parts.append(_add_box(f"MS_StoneTile_{si}", stone_skirt, si * 0.58 - 0.25, si * 0.58 + 0.25, -1.04, -0.66, 0.01, 0.042, bevel_w=0.008))

    # 2. Yatai Food-Cart Lower Cabinet, Red-Lacquer Frame & Traditional Spoked Wooden Cart Wheels!
    # Main cedar counter body (X=[-1.24..+1.24], Y=[-0.48..+0.64], Z=[0.04..0.92])
    parts.append(_add_box("MS_CartBody", warm_cedar, -1.22, 1.22, -0.46, 0.62, 0.06, 0.92, bevel_w=0.018))
    parts.append(_add_box("MS_CartBaseSkirt", dark_cedar, -1.26, 1.26, -0.50, 0.66, 0.03, 0.14, bevel_w=0.012))
    # Red-lacquer vertical front framing rails & recessed decorative slatted wood front panels!
    for fx in (-1.21, -0.42, 0.42, 1.21):
        parts.append(_add_box(f"MS_FrontRailV_{fx:.2f}", red_lacquer, fx - 0.055, fx + 0.055, -0.51, -0.43, 0.12, 0.94, bevel_w=0.010))
    for fz in (0.16, 0.54, 0.87):
        parts.append(_add_box(f"MS_FrontRailH_{fz:.2f}", red_lacquer, -1.24, 1.24, -0.51, -0.44, fz - 0.038, fz + 0.038, bevel_w=0.009))
    # Warm cedar horizontal decorative paneling slats across front apron
    for si in range(4):
        sz = 0.24 + si * 0.072
        parts.append(_add_box(f"MS_FrontSlatLo_{si}", dark_cedar, -1.16, 1.16, -0.485, -0.455, sz, sz + 0.026, bevel_w=0.005))
    for si in range(3):
        sz = 0.62 + si * 0.075
        parts.append(_add_box(f"MS_FrontSlatHi_{si}", dark_cedar, -1.16, 1.16, -0.485, -0.455, sz, sz + 0.026, bevel_w=0.005))

    # Rear timber privacy backsplash & cozy wood preparation shelf (Y=+0.56..+0.68, Z=0.92..1.66)
    parts.append(_add_box("MS_BackWallLow", warm_cedar, -1.22, 1.22, 0.56, 0.65, 0.92, 1.56, bevel_w=0.012))
    parts.append(_add_box("MS_BackRailTop", red_lacquer, -1.25, 1.25, 0.54, 0.68, 1.52, 1.62, bevel_w=0.010))
    parts.append(_add_box("MS_BackShelf", warm_cedar, -1.16, 1.16, 0.28, 0.58, 1.46, 1.52, bevel_w=0.008))
    # Decorative sake barrel, ceramic spice jars & stacked bowls on back shelf!
    parts.append(_add_arch_prim("cyl", "MS_SakeBarrel", cream, loc=(0.82, 0.42, 1.68), radius=0.145, depth=0.30, vertices=18))
    parts.append(_add_arch_prim("torus", "MS_SakeHoopA", dark_cedar, loc=(0.82, 0.42, 1.76), major_radius=0.148, minor_radius=0.014, major_segments=18, minor_segments=6))
    parts.append(_add_arch_prim("torus", "MS_SakeHoopB", dark_cedar, loc=(0.82, 0.42, 1.60), major_radius=0.148, minor_radius=0.014, major_segments=18, minor_segments=6))
    for ji, (jx, jmat) in enumerate([(-0.88, red_lacquer), (-0.64, bowl_dark), (-0.42, cream)]):
        parts.append(_add_arch_prim("cyl", f"MS_SpiceJar_{ji}", jmat, loc=(jx, 0.43, 1.61), radius=0.068, depth=0.17, vertices=14))
        parts.append(_add_arch_prim("sphere", f"MS_SpiceLid_{ji}", dark_cedar, loc=(jx, 0.43, 1.70), scale=(0.062, 0.062, 0.032), segments=12, ring_count=6))

    # Traditional Spoked Wooden Yatai Cart Wheels tucked cleanly on BOTH sides (X = +-1.29, Y = 0.08, Z = 0.39)!
    for wsgn in (-1.0, 1.0):
        wx = wsgn * 1.29
        parts.append(_add_arch_prim("torus", f"MS_WheelRim_{int(wsgn)}", dark_cedar, loc=(wx, 0.08, 0.39), rot_deg=(0, 90, 0), major_radius=0.35, minor_radius=0.038, major_segments=24, minor_segments=8))
        parts.append(_add_arch_prim("torus", f"MS_WheelTire_{int(wsgn)}", gold, loc=(wx, 0.08, 0.39), rot_deg=(0, 90, 0), major_radius=0.386, minor_radius=0.012, major_segments=24, minor_segments=6))
        parts.append(_add_arch_prim("cyl", f"MS_WheelHub_{int(wsgn)}", red_lacquer, loc=(wx, 0.08, 0.39), rot_deg=(0, 90, 0), radius=0.085, depth=0.10, vertices=14))
        for spi in range(8):
            sa = spi * math.tau / 8.0
            p0 = (wx, 0.08 + math.cos(sa) * 0.06, 0.39 + math.sin(sa) * 0.06)
            p1 = (wx, 0.08 + math.cos(sa) * 0.34, 0.39 + math.sin(sa) * 0.34)
            parts.append(_add_strut(f"MS_WheelSpoke_{int(wsgn)}_{spi}", warm_cedar, p0, p1, radius=0.018, vertices=8))
        # Classic Yatai push-handles projecting subtly at the rear sides (strictly within Y<=0.98!)
        parts.append(_add_strut(f"MS_PushHandle_{int(wsgn)}", dark_cedar, (wsgn * 1.18, 0.54, 0.84), (wsgn * 1.18, 0.96, 0.92), radius=0.034, vertices=10))
        parts.append(_add_arch_prim("sphere", f"MS_PushCap_{int(wsgn)}", gold, loc=(wsgn * 1.18, 0.97, 0.92), radius=0.040, segments=10, ring_count=6))

    # 3. Generous Warm Honey-Cedar Front Countertop & Simmering Brass Ramen Kettle!
    parts.append(_add_box("MS_CounterTop", warm_cedar, -1.40, 1.40, -0.78, 0.66, 0.92, 1.00, bevel_w=0.016))
    parts.append(_add_box("MS_CounterTrimF", red_lacquer, -1.42, 1.42, -0.80, -0.73, 0.90, 0.99, bevel_w=0.010))
    # Curved cedar counter knee brackets supporting front overhang
    for bx in (-1.05, 0.0, 1.05):
        parts.append(_add_strut(f"MS_CounterBrace_{bx:.1f}", dark_cedar, (bx, -0.48, 0.66), (bx, -0.74, 0.92), radius=0.034, vertices=8))

    # Simmering Brass Ramen Broth Boiler Pot behind counter on left-back (X=-0.56, Y=0.20, Z=1.00..1.38)
    parts.append(_add_arch_prim("cyl", "MS_KettleBase", bowl_dark, loc=(-0.56, 0.20, 1.06), radius=0.24, depth=0.12, vertices=20))
    parts.append(_add_arch_prim("cyl", "MS_BrassPot", brass, loc=(-0.56, 0.20, 1.24), radius=0.22, depth=0.28, vertices=22))
    parts.append(_add_arch_prim("torus", "MS_BrassPotRim", gold, loc=(-0.56, 0.20, 1.38), major_radius=0.225, minor_radius=0.018, major_segments=22, minor_segments=8))
    parts.append(_add_arch_prim("cyl", "MS_KettleBroth", broth_gold, loc=(-0.56, 0.20, 1.355), radius=0.205, depth=0.025, vertices=20))
    parts.append(_add_strut("MS_KettleLadle", warm_cedar, (-0.54, 0.18, 1.34), (-0.34, 0.04, 1.56), radius=0.014, vertices=8))
    for kpi, (kpx, kpy, kpz, ksc) in enumerate([
        (-0.56, 0.20, 1.45, (0.046, 0.042, 0.036)),
        (-0.53, 0.18, 1.54, (0.054, 0.048, 0.042)),
        (-0.59, 0.21, 1.64, (0.048, 0.042, 0.038)),
    ]):
        parts.append(_add_soft_puff(f"MS_KettleSteam_{kpi}", steam_wisp, (kpx, kpy, kpz), scale=ksc, seed=6370 + kpi, wob=0.15))

    # 4. 4 Red-Lacquer Corner Pillars, Crossbeams & Curved Dark-Slate Kawara Roof w/ Golden Finials!
    for px in (-1.22, 1.22):
        for py in (-0.58, 0.60):
            parts.append(_add_arch_prim("cyl", f"MS_Pillar_{px:.1f}_{py:.1f}", red_lacquer, loc=(px, py, 1.60), radius=0.068, depth=1.28, vertices=14))
            parts.append(_add_arch_prim("torus", f"MS_PillarCollarLo_{px:.1f}_{py:.1f}", gold, loc=(px, py, 1.03), major_radius=0.076, minor_radius=0.016, major_segments=16, minor_segments=6))
            parts.append(_add_arch_prim("torus", f"MS_PillarCollarHi_{px:.1f}_{py:.1f}", gold, loc=(px, py, 2.18), major_radius=0.076, minor_radius=0.016, major_segments=16, minor_segments=6))
    # Upper red-lacquer & dark-cedar cornice beams supporting roof (Z=2.14..2.26)
    parts.append(_add_box("MS_BeamFront", red_lacquer, -1.36, 1.36, -0.66, -0.50, 2.12, 2.24, bevel_w=0.012))
    parts.append(_add_box("MS_BeamBack", red_lacquer, -1.36, 1.36, 0.52, 0.68, 2.12, 2.24, bevel_w=0.012))
    parts.append(_add_box("MS_BeamSideL", dark_cedar, -1.30, -1.14, -0.66, 0.68, 2.14, 2.26, bevel_w=0.012))
    parts.append(_add_box("MS_BeamSideR", dark_cedar, 1.14, 1.30, -0.66, 0.68, 2.14, 2.26, bevel_w=0.012))
    # Side roof-eave cantilever arms for hanging chochin lanterns!
    for lx in (-1.30, 1.30):
        parts.append(_add_strut(f"MS_LanternArm_{lx:.1f}", dark_cedar, (lx * 0.94, -0.58, 2.16), (lx * 1.04, -0.88, 2.16), radius=0.026, vertices=8))
    for lx in (-0.68, 0.68):
        parts.append(_add_strut(f"MS_InnerLanternArm_{lx:.1f}", dark_cedar, (lx, -0.58, 2.16), (lx, -0.90, 2.18), radius=0.022, vertices=8))

    # Graceful Curved Dark-Slate Roof (W=3.24m X=[-1.62..+1.62], D=2.16m Y=[-1.06..+1.10], eave Z=2.12, peak Z=2.74!)
    parts.append(_add_curved_japanese_roof(
        "MS_CurvedSlateRoof", slate_roof,
        -1.26, 1.26, -0.72, 0.74,
        z_eave=2.14, z_peak=2.72,
        ridge_axis="X", overhang_x=0.36, overhang_y=0.34,
        curve_sag=0.11, tip_lift=0.075, thick=0.11,
    ))
    # Gable triangles sealing the ends cleanly under the curved roof
    parts.append(_add_gable_triangle_wall("MS_GableL", warm_cedar, -1.26, -1.16, -0.66, 0.68, 2.16, 2.70, ridge_axis="X"))
    parts.append(_add_gable_triangle_wall("MS_GableR", warm_cedar, 1.16, 1.26, -0.66, 0.68, 2.16, 2.70, ridge_axis="X"))
    # Sculpted Kawara Roof Barrel-Tile Ribs along front & back slopes
    for ri in range(11):
        rx = -1.46 + ri * 0.292
        end_l = 0.075 * ((abs(rx) / 1.62) ** 2.6)
        parts.append(_add_strut(f"MS_TileRibF_{ri}", slate_rib, (rx, 0.01, 2.73 + end_l * 0.4), (rx, -1.04, 2.16 + end_l), radius=0.030, vertices=8))
        parts.append(_add_strut(f"MS_TileRibB_{ri}", slate_rib, (rx, 0.01, 2.73 + end_l * 0.4), (rx, 1.06, 2.16 + end_l), radius=0.030, vertices=8))
    # Ornamental Curved Slate & Gold Roof Ridge Beam + Center & End GOLDEN FINIALS (Z=2.74..2.94m!)
    parts.append(_add_box("MS_RoofRidge", slate_rib, -1.64, 1.64, -0.08, 0.10, 2.68, 2.81, bevel_w=0.025))
    parts.append(_add_box("MS_RoofRidgeGoldBand", gold, -1.66, 1.66, -0.09, 0.11, 2.76, 2.81, bevel_w=0.010))
    # Central Sacred Golden Lotus-Orb Finial (Hoshu) + Twin Upturned Gable End Finials!
    parts.append(_add_arch_prim("cyl", "MS_CenterFinialBase", gold, loc=(0.0, 0.01, 2.84), radius=0.095, depth=0.06, vertices=16))
    parts.append(_add_arch_prim("sphere", "MS_CenterFinialOrb", gold, loc=(0.0, 0.01, 2.91), scale=(0.088, 0.088, 0.105), segments=16, ring_count=10))
    parts.append(_add_arch_prim("cone", "MS_CenterFinialTip", gold, loc=(0.0, 0.01, 3.01), radius1=0.048, radius2=0.006, depth=0.095, vertices=12))
    for fsgn in (-1.0, 1.0):
        parts.append(_add_arch_prim("sphere", f"MS_EndFinial_{int(fsgn)}", gold, loc=(fsgn * 1.64, 0.01, 2.88), scale=(0.072, 0.065, 0.095), rot_deg=(0, fsgn * 22, 0), segments=14, ring_count=8))

    # 5. FLUTTERING INDIGO NOREN CURTAINS along Front Top Bar (Z = 1.62..2.14, 5 waving cloth panels w/ white moon crests!)
    parts.append(_add_arch_prim("cyl", "MS_NorenRod", dark_cedar, loc=(0.0, -0.64, 2.13), rot_deg=(0, 90, 0), radius=0.022, depth=2.36, vertices=12))
    for ni in range(5):
        nx_c = -0.92 + ni * 0.46
        n_mesh = bpy.data.meshes.new(f"MS_NorenPanel_{ni}_Mesh")
        n_obj = bpy.data.objects.new(f"MS_NorenPanel_{ni}", n_mesh)
        gcw.link_obj(n_obj)
        bm = bmesh.new()
        n_r, n_c = 7, 5
        rows = []
        phase = ni * 0.85
        for r in range(n_r + 1):
            t = r / float(n_r)
            z = 2.12 - t * 0.48
            # Gentle nostalgic Ghibli breeze billowing forward (-Y) toward lower hem!
            flutter_y = -0.64 - 0.085 * (t ** 1.35) - 0.024 * math.sin(t * math.pi * 1.5 + phase) * t
            row = []
            for c in range(n_c + 1):
                u = (c / float(n_c)) * 2.0 - 1.0
                px = nx_c + u * 0.195
                py = flutter_y + 0.012 * math.cos(u * math.pi) * t
                row.append(bm.verts.new((px, py, z)))
            rows.append(row)
        for r in range(n_r):
            for c in range(n_c):
                bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(n_mesh)
        bm.free()
        n_obj.data.materials.append(indigo_noren)
        sol = n_obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = 0.016
        sol.offset = 0.0
        _apply_mods(n_obj)
        gcw.set_smooth(n_obj)
        parts.append(n_obj)
        # Cream hanging rod loops & bold white moon-crest medallion printed on front of each noren panel!
        for l_off in (-0.11, 0.11):
            parts.append(_add_arch_prim("torus", f"MS_NorenLoop_{ni}_{l_off:.2f}", cream, loc=(nx_c + l_off, -0.64, 2.13), rot_deg=(0, 90, 0), major_radius=0.032, minor_radius=0.008, major_segments=12, minor_segments=6))
        crest_y = -0.64 - 0.085 * (0.52 ** 1.35) - 0.024 * math.sin(0.52 * math.pi * 1.5 + phase) * 0.52 - 0.014
        parts.append(_add_arch_prim("torus", f"MS_NorenCrest_{ni}", cream, loc=(nx_c, crest_y, 1.87), rot_deg=(82, 0, 0), major_radius=0.082, minor_radius=0.014, major_segments=18, minor_segments=6))
        parts.append(_add_arch_prim("sphere", f"MS_NorenDot_{ni}", gold if ni == 2 else cream, loc=(nx_c, crest_y - 0.005, 1.87), scale=(0.032, 0.010, 0.032), segments=12, ring_count=6))

    # 6. Pass 2: 4 GLOWING WARM RED-AND-CREAM PAPER CHOCHIN LANTERNS aligned cleanly w/ corner posts & noren slits (ZERO blocked moon crests!)
    lantern_specs = [
        (-1.38, -0.88, 1.84, lantern_red, 0.145, 0.34),
        (-0.69, -0.92, 1.88, lantern_cream, 0.118, 0.28),
        (0.69, -0.92, 1.88, lantern_cream, 0.118, 0.28),
        (1.38, -0.88, 1.84, lantern_red, 0.145, 0.34),
    ]
    for li, (lx, ly, lz, lmat, lrad, lh) in enumerate(lantern_specs):
        _add_chochin_lantern(parts, f"MS_Chochin_{li}", lmat, bowl_dark, gold, red_lacquer, (lx, ly, lz), radius=lrad, height=lh)

    # 7. FRONT WOODEN COUNTER SHOWCASE: 2 STEAMING RAMEN BOWLS w/ NARUTOMAKI & CHOPSTICKS + HANAMI DANGO TRAY!
    _add_ramen_bowl(parts, "MS_RamenL", bowl_dark, red_lacquer, broth_gold, cream, dango_pink, dango_matcha, warm_cedar, steam_wisp, (-0.76, -0.52, 1.00))
    _add_ramen_bowl(parts, "MS_RamenC", bowl_dark, red_lacquer, broth_gold, cream, dango_pink, dango_matcha, warm_cedar, steam_wisp, (-0.14, -0.54, 1.00))

    # Lacquered Vermilion Tray of Pastel Pink-White-Green Hanami Dango Skewers (X=+0.66, Y=-0.52, Z=1.00)!
    tx, ty, tz = 0.66, -0.52, 1.00
    parts.append(_add_box("MS_DangoTrayBase", red_lacquer, tx - 0.32, tx + 0.32, ty - 0.20, ty + 0.20, tz, tz + 0.028, bevel_w=0.008))
    parts.append(_add_box("MS_DangoTrayRimF", red_lacquer, tx - 0.33, tx + 0.33, ty - 0.21, ty - 0.18, tz + 0.015, tz + 0.048, bevel_w=0.005))
    parts.append(_add_box("MS_DangoTrayRimB", red_lacquer, tx - 0.33, tx + 0.33, ty + 0.18, ty + 0.21, tz + 0.015, tz + 0.048, bevel_w=0.005))
    parts.append(_add_box("MS_DangoTrayRimL", red_lacquer, tx - 0.33, tx - 0.30, ty - 0.20, ty + 0.20, tz + 0.015, tz + 0.048, bevel_w=0.005))
    parts.append(_add_box("MS_DangoTrayRimR", red_lacquer, tx + 0.30, tx + 0.33, ty - 0.20, ty + 0.20, tz + 0.015, tz + 0.048, bevel_w=0.005))
    # 4 Fan-Arranged Pastel Pink-White-Green Hanami Dango Skewers!
    dango_mats = [dango_pink, cream, dango_matcha]
    for di in range(4):
        dx_s = tx - 0.19 + di * 0.125
        yaw_d = math.radians(-18.0 + di * 12.0)
        dy_c = ty + (-0.015 if di % 2 == 0 else 0.015)
        dz_s = tz + 0.068
        dir_v = Vector((math.sin(yaw_d), math.cos(yaw_d), 0.08)).normalized()
        p_handle = Vector((dx_s, dy_c, dz_s)) - dir_v * 0.165
        p_tip = Vector((dx_s, dy_c, dz_s)) + dir_v * 0.145
        parts.append(_add_strut(f"MS_DangoSkewer_{di}", warm_cedar, p_handle, p_tip, radius=0.007, vertices=8))
        for bi, bmat in enumerate(dango_mats):
            bp = Vector((dx_s, dy_c, dz_s)) + dir_v * (-0.055 + bi * 0.078)
            parts.append(_add_arch_prim("sphere", f"MS_DangoBall_{di}_{bi}", bmat, loc=bp, scale=(0.042, 0.042, 0.039), segments=14, ring_count=10))
    # Ceramic matcha teacup beside the dango tray
    parts.append(_add_arch_prim("cyl", "MS_TeaCup", dango_matcha, loc=(1.14, -0.56, 1.06), radius=0.056, depth=0.115, vertices=16))
    parts.append(_add_arch_prim("torus", "MS_TeaCupRim", cream, loc=(1.14, -0.56, 1.116), major_radius=0.054, minor_radius=0.009, major_segments=16, minor_segments=6))

    # 8. 3 COZY WOODEN YATAI STOOLS lined cleanly along the front counter (Z = 0.00..0.54, Y = -0.98)!
    for sti, sx in enumerate([-0.82, 0.00, 0.82]):
        sy = -0.96
        parts.append(_add_arch_prim("cyl", f"MS_StoolSeat_{sti}", warm_cedar, loc=(sx, sy, 0.51), radius=0.195, depth=0.060, vertices=18, bevel_w=0.008))
        parts.append(_add_arch_prim("torus", f"MS_StoolCushion_{sti}", red_lacquer, loc=(sx, sy, 0.545), scale=(1.0, 1.0, 0.52), major_radius=0.135, minor_radius=0.042, major_segments=18, minor_segments=8))
        for li in range(4):
            la = math.radians(45.0 + li * 90.0)
            p_top = (sx + math.cos(la) * 0.115, sy + math.sin(la) * 0.115, 0.49)
            p_bot = (sx + math.cos(la) * 0.155, sy + math.sin(la) * 0.155, 0.02)
            parts.append(_add_strut(f"MS_StoolLeg_{sti}_{li}", dark_cedar, p_bot, p_top, radius=0.024, vertices=8))
        parts.append(_add_arch_prim("torus", f"MS_StoolRung_{sti}", dark_cedar, loc=(sx, sy, 0.20), major_radius=0.138, minor_radius=0.015, major_segments=16, minor_segments=6))

    joined = _join_with_pivot(parts, "GhibliNightMarketFoodStall", pivot=(0.0, 0.0, 0.0))
    gcw.export_static_glb(
        [joined], "ghibli_night_market_food_stall.glb", "GhibliNightMarketFoodStall_AO", 1024, 0.55,
        mul_ao=False, join_all=False, skip_mat_keywords=("glow", "broth", "steam"),
    )


# ===========================================================================
# 2. assets/models/custom/ghibli_sky_lantern_shrine.glb
#    Interactive Moon-Festival Sky Lantern Release Altar (~2.4W x 2.4D x 3.2H)
#    Grounded cleanly at Blender Z=0 with octagonal stone skirt Z=-0.35..0.0!
#    Materials: LanternAltar_* ONLY!
# ===========================================================================
def _add_sky_lantern(parts, prefix, glow_mat, flame_mat, bamboo_mat, loc, rot_deg=(0, 0, 0), scale=1.0):
    """Sculpted glowing golden-amber Ghibli Kongming sky lantern w/ tapered paper body, bamboo wire ring & bright flame!"""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale
    # Revolved slightly square-shouldered sky lantern paper silhouette (open bottom rim!)
    prof = [
        (0.115 * s, -0.175 * s),
        (0.145 * s, -0.090 * s),
        (0.178 * s, 0.020 * s),
        (0.186 * s, 0.115 * s),
        (0.158 * s, 0.185 * s),
        (0.088 * s, 0.222 * s),
        (0.010 * s, 0.232 * s),
    ]
    body = ch.build_lathe_shell(f"{prefix}_Paper", glow_mat, prof, n_seg=12, cap_bot=False, cap_top=True)
    for v in body.data.vertices:
        v.co = ctr + rmat @ v.co
    body.data.update()
    parts.append(body)
    # Tapered bottom bamboo wire hoop + cross struts + luminous warm flame core!
    p_bot = ctr + rmat @ Vector((0.0, 0.0, -0.175 * s))
    parts.append(_add_arch_prim("torus", f"{prefix}_WireRim", bamboo_mat, loc=p_bot, rot_deg=rot_deg, major_radius=0.116 * s, minor_radius=0.010 * s, major_segments=16, minor_segments=6))
    for si in range(2):
        a = si * math.pi * 0.5
        p0 = ctr + rmat @ Vector((math.cos(a) * -0.115 * s, math.sin(a) * -0.115 * s, -0.175 * s))
        p1 = ctr + rmat @ Vector((math.cos(a) * 0.115 * s, math.sin(a) * 0.115 * s, -0.175 * s))
        parts.append(_add_strut(f"{prefix}_CrossWire_{si}", bamboo_mat, p0, p1, radius=0.006 * s, vertices=6))
    parts.append(_add_arch_prim("sphere", f"{prefix}_Flame", flame_mat, loc=ctr + rmat @ Vector((0.0, 0.0, -0.135 * s)), scale=(0.044 * s, 0.044 * s, 0.068 * s), segments=10, ring_count=8))
    # Delicate golden horizontal bamboo seam ribs on lantern paper
    for rz_f, rr_f in [(-0.04, 0.165), (0.09, 0.186)]:
        parts.append(_add_arch_prim("torus", f"{prefix}_Seam_{int((rz_f+1)*10)}", bamboo_mat, loc=ctr + rmat @ Vector((0.0, 0.0, rz_f * s)), rot_deg=rot_deg, major_radius=rr_f * s, minor_radius=0.005 * s, major_segments=16, minor_segments=6))


def build_ghibli_sky_lantern_shrine():
    gcw.clear_scene()
    moss_stone = _gmat("LanternAltar_MossStone", (0.62, 0.65, 0.58), roughness=0.82)
    stone_dk = _gmat("LanternAltar_StoneCarving", (0.48, 0.50, 0.45), roughness=0.84)
    moss = _gmat("LanternAltar_StoneMoss", (0.34, 0.58, 0.28), roughness=0.78)
    vermilion = _gmat("LanternAltar_Vermilion", (0.86, 0.18, 0.14), roughness=0.36, coat=0.28)
    dark_cedar = _gmat("LanternAltar_DarkCedar", (0.28, 0.17, 0.12), roughness=0.58)
    gold = _gmat("LanternAltar_GoldTrim", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.75, coat=0.24)
    bamboo = _gmat("LanternAltar_WovenBamboo", (0.82, 0.62, 0.30), roughness=0.66)
    bamboo_rim = _gmat("LanternAltar_BambooRim", (0.58, 0.38, 0.18), roughness=0.62)
    lantern_glow = _gmat(
        "LanternAltar_LanternGlow", (1.00, 0.68, 0.18), roughness=0.18,
        emission_srgb=(1.00, 0.58, 0.10), emission_strength=3.10,
    )
    lantern_flame = _gmat(
        "LanternAltar_LanternFlame", (1.00, 0.94, 0.62), roughness=0.10,
        emission_srgb=(1.00, 0.88, 0.36), emission_strength=4.00,
    )
    brass = _gmat("LanternAltar_BrassBrazier", (0.90, 0.66, 0.22), roughness=0.26, metallic=0.74, coat=0.20)
    ember = _gmat(
        "LanternAltar_IncenseEmber", (0.98, 0.44, 0.16), roughness=0.22,
        emission_srgb=(1.00, 0.42, 0.12), emission_strength=2.20,
    )
    sakura = _gmat(
        "LanternAltar_SakuraPetal", (0.99, 0.66, 0.80), roughness=0.36,
        emission_srgb=(1.00, 0.70, 0.84), emission_strength=0.45,
    )
    rope_white = _gmat("LanternAltar_Shimenawa", (0.97, 0.95, 0.90), roughness=0.72)

    parts = []

    # 1. OCTAGONAL MOSSY STONE PEDESTAL w/ Deep Skirt (Z = -0.35..0.88m, diameter ~2.36m!)
    parts.append(_add_arch_prim("cyl", "LA_OctSkirtBase", stone_dk, loc=(0.0, 0.0, -0.095), rot_deg=(0, 0, 22.5), radius=1.18, depth=0.51, vertices=8, bevel_w=0.022))
    parts.append(_add_arch_prim("cyl", "LA_OctDeckMid", moss_stone, loc=(0.0, 0.0, 0.29), rot_deg=(0, 0, 22.5), radius=1.02, depth=0.28, vertices=8, bevel_w=0.020))
    # Front stone entrance step facing -Y (Godot +Z)
    parts.append(_add_box("LA_FrontStep", moss_stone, -0.58, 0.58, -1.20, -0.92, -0.35, 0.18, bevel_w=0.018))
    # Central Carved Octagonal Offering Plinth supporting the bamboo sky-lantern basket (Z = 0.42..0.88)
    parts.append(_add_arch_prim("cyl", "LA_CenterPlinthBase", stone_dk, loc=(0.0, 0.04, 0.54), rot_deg=(0, 0, 22.5), radius=0.60, depth=0.24, vertices=8, bevel_w=0.015))
    parts.append(_add_arch_prim("cyl", "LA_CenterPlinthTop", moss_stone, loc=(0.0, 0.04, 0.76), rot_deg=(0, 0, 22.5), radius=0.54, depth=0.24, vertices=8, bevel_w=0.015))
    parts.append(_add_arch_prim("torus", "LA_PlinthGoldRim", gold, loc=(0.0, 0.04, 0.88), major_radius=0.51, minor_radius=0.026, major_segments=24, minor_segments=8))
    # Pass 2: Soft flat-draping multi-cluster Ghibli moss mats hugging octagonal stone ledges naturally!
    moss_spots = [
        (-0.88, -0.44, 0.155, (0.28, 0.22, 0.048)), (-0.72, -0.58, 0.155, (0.20, 0.16, 0.040)),
        (0.86, -0.46, 0.155, (0.28, 0.20, 0.048)), (0.70, -0.62, 0.155, (0.19, 0.16, 0.040)),
        (-0.86, 0.46, 0.425, (0.24, 0.22, 0.044)), (0.86, 0.48, 0.425, (0.24, 0.20, 0.044)),
        (-0.46, 0.44, 0.435, (0.22, 0.18, 0.042)), (0.48, 0.40, 0.435, (0.21, 0.18, 0.042)),
    ]
    for mi, (mx, my, mz, msc) in enumerate(moss_spots):
        parts.append(_add_soft_puff(f"LA_Moss_{mi}", moss, (mx, my, mz), scale=msc, seed=6300 + mi, wob=0.22, subdivisions=3, flatten_bot=0.25))

    # 2. ORNATE VERMILION-AND-GOLD CURVED WOODEN LANTERN ARCH (Z = 0.40..3.22m!)
    for sgn in (-1.0, 1.0):
        px = sgn * 0.84
        py = 0.16
        # Dark cedar stone-collar footing + tall slightly inward-canted vermilion shrine column
        parts.append(_add_arch_prim("cyl", f"LA_ColFoot_{int(sgn)}", dark_cedar, loc=(px, py, 0.56), radius=0.145, depth=0.30, vertices=16, bevel_w=0.012))
        parts.append(_add_arch_prim("torus", f"LA_ColGoldFoot_{int(sgn)}", gold, loc=(px, py, 0.71), major_radius=0.135, minor_radius=0.022, major_segments=18, minor_segments=8))
        parts.append(_add_strut(f"LA_VermilionCol_{int(sgn)}", vermilion, (px, py, 0.68), (sgn * 0.78, py, 2.66), radius=0.112, r_top=0.098, vertices=16))
        parts.append(_add_arch_prim("torus", f"LA_ColGoldCap_{int(sgn)}", gold, loc=(sgn * 0.79, py, 2.58), major_radius=0.112, minor_radius=0.024, major_segments=18, minor_segments=8))
        # Curved vermilion diagonal brace struts flanking column base
        parts.append(_add_strut(f"LA_BraceFront_{int(sgn)}", dark_cedar, (px, py - 0.30, 0.42), (px, py - 0.04, 1.02), radius=0.042, vertices=10))
        parts.append(_add_strut(f"LA_BraceBack_{int(sgn)}", dark_cedar, (px, py + 0.30, 0.42), (px, py + 0.04, 1.02), radius=0.042, vertices=10))
        # Mini carved hanging golden shrine bell beneath outer lintel tips!
        bx_t = sgn * 1.04
        parts.append(_add_strut(f"LA_TipBellCord_{int(sgn)}", gold, (bx_t, py, 2.74), (bx_t, py, 2.56), radius=0.012, vertices=8))
        parts.append(_add_arch_prim("sphere", f"LA_TipBell_{int(sgn)}", gold, loc=(bx_t, py, 2.51), radius=0.062, segments=14, ring_count=8))
        parts.append(_add_arch_prim("cone", f"LA_TipBellTassel_{int(sgn)}", vermilion, loc=(bx_t, py, 2.38), radius1=0.034, radius2=0.010, depth=0.14, vertices=10))

    # Graceful Curved Upturned Vermilion-and-Gold Upper Arch Beam (Kasagi) & Lower Tie Beam (Nuki)!
    arch_pts_hi = []
    arch_pts_cap = []
    arch_pts_lo = []
    for k in range(15):
        u = (k / 14.0) * 2.0 - 1.0  # -1..+1
        ax = u * 1.22
        # Iconic Japanese upturned arch sweep!
        az_hi = 2.68 + 0.24 * (u * u)
        arch_pts_hi.append((ax, 0.16, az_hi))
        arch_pts_cap.append((ax, 0.16, az_hi + 0.088))
        if abs(u) <= 0.86:
            arch_pts_lo.append((ax, 0.16, 2.34 + 0.04 * (u * u)))
    parts.append(ch.build_loft_tube("LA_ArchKasagi", vermilion, arch_pts_hi, [0.105] * len(arch_pts_hi), n_seg=12, aspect_y=1.18))
    parts.append(ch.build_loft_tube("LA_ArchTopRoofCap", dark_cedar, arch_pts_cap, [0.068] * len(arch_pts_cap), n_seg=10, aspect_y=1.45))
    parts.append(ch.build_loft_tube("LA_ArchGoldStripe", gold, [(p[0], p[1] - 0.095, p[2]) for p in arch_pts_hi], [0.022] * len(arch_pts_hi), n_seg=8))
    parts.append(ch.build_loft_tube("LA_ArchGoldStripeBack", gold, [(p[0], p[1] + 0.095, p[2]) for p in arch_pts_hi], [0.022] * len(arch_pts_hi), n_seg=8))
    parts.append(ch.build_loft_tube("LA_ArchNukiBeam", vermilion, arch_pts_lo, [0.070] * len(arch_pts_lo), n_seg=10, aspect_y=0.95))
    # Upturned golden end caps on both tips of the curved arch!
    for sgn in (-1.0, 1.0):
        parts.append(_add_arch_prim("sphere", f"LA_ArchTipGold_{int(sgn)}", gold, loc=(sgn * 1.24, 0.16, 2.94), scale=(0.095, 0.12, 0.095), segments=12, ring_count=8))

    # Central Ornate Gold-Framed Festival Plaque + Golden Moon-Lantern Crown Finial atop Arch (Z = 2.40..3.22m!)
    parts.append(_add_box("LA_PlaqueFrame", gold, -0.18, 0.18, 0.06, 0.26, 2.34, 2.68, bevel_w=0.015))
    parts.append(_add_box("LA_PlaqueCore", dark_cedar, -0.14, 0.14, 0.04, 0.28, 2.38, 2.64, bevel_w=0.008))
    parts.append(_add_arch_prim("sphere", "LA_PlaqueMoonEmblem", lantern_glow, loc=(0.0, 0.03, 2.51), scale=(0.075, 0.022, 0.075), segments=14, ring_count=8))
    # Top Golden Crescent-Moon Crown Finial (reaches Z = 3.22m!)
    parts.append(_add_arch_prim("cyl", "LA_CrownStem", gold, loc=(0.0, 0.16, 2.86), radius=0.065, depth=0.14, vertices=14))
    parts.append(_add_arch_prim("torus", "LA_CrownHalo", gold, loc=(0.0, 0.16, 3.05), rot_deg=(90, 0, 0), major_radius=0.155, minor_radius=0.028, major_segments=22, minor_segments=8))
    parts.append(_add_arch_prim("sphere", "LA_CrownPearl", lantern_flame, loc=(0.0, 0.16, 3.05), radius=0.072, segments=14, ring_count=8))
    # Braided White Shimenawa Festoon Rope draping beneath lower tie beam!
    shim_pts = [
        (-0.74, 0.08, 2.32), (-0.42, 0.06, 2.21), (0.0, 0.05, 2.16), (0.42, 0.06, 2.21), (0.74, 0.08, 2.32),
    ]
    parts.append(ch.build_loft_tube("LA_ShimenawaRope", rope_white, shim_pts, [0.030, 0.048, 0.062, 0.048, 0.030], n_seg=10))
    for si, sx in enumerate([-0.46, 0.0, 0.46]):
        sz_s = 2.16 if si == 1 else 2.21
        parts.append(_add_arch_prim("cube", f"LA_ShideTop_{si}", rope_white, loc=(sx, 0.04, sz_s - 0.08), rot_deg=(0, 14, 0), scale=(0.065, 0.014, 0.11)))
        parts.append(_add_arch_prim("cube", f"LA_ShideBot_{si}", rope_white, loc=(sx + 0.02, 0.04, sz_s - 0.17), rot_deg=(0, -14, 0), scale=(0.058, 0.014, 0.10)))

    # 3. WOVEN BAMBOO BASKET CRADLING 5 GLOWING GOLDEN-AMBER PAPER SKY LANTERNS!
    bc = Vector((0.0, 0.04, 0.88))
    basket_prof = [
        (0.010, 0.00),
        (0.320, 0.01),
        (0.375, 0.11),
        (0.425, 0.24),
        (0.450, 0.34),
        (0.415, 0.34),
        (0.380, 0.22),
        (0.300, 0.05),
    ]
    basket = ch.build_lathe_shell("LA_BambooBasketBody", bamboo, basket_prof, n_seg=24, cap_bot=True, cap_top=False)
    for v in basket.data.vertices:
        v.co += bc
    basket.data.update()
    parts.append(basket)
    # Woven bamboo horizontal braid rings & vertical splints around basket exterior
    for bz_r, br_r in [(0.08, 0.360), (0.18, 0.404), (0.28, 0.436), (0.345, 0.445)]:
        parts.append(_add_arch_prim("torus", f"LA_BasketBand_{int(bz_r*100)}", bamboo_rim if bz_r > 0.3 else bamboo, loc=(bc.x, bc.y, bc.z + bz_r), major_radius=br_r, minor_radius=0.020 if bz_r > 0.3 else 0.014, major_segments=26, minor_segments=8))
    for bi in range(12):
        ba = bi * math.tau / 12.0
        p0 = (bc.x + math.cos(ba) * 0.33, bc.y + math.sin(ba) * 0.33, bc.z + 0.02)
        p1 = (bc.x + math.cos(ba) * 0.445, bc.y + math.sin(ba) * 0.445, bc.z + 0.34)
        parts.append(_add_strut(f"LA_BasketRib_{bi}", bamboo_rim, p0, p1, radius=0.012, vertices=6))
    # Twin woven bamboo basket side loop handles
    for sgn in (-1.0, 1.0):
        parts.append(_add_arch_prim("torus", f"LA_BasketHandle_{int(sgn)}", bamboo_rim, loc=(bc.x + sgn * 0.46, bc.y, bc.z + 0.28), rot_deg=(90, 0, 90), major_radius=0.085, minor_radius=0.018, major_segments=14, minor_segments=6))

    # Pass 2: 5 DISTINCT GLOWING GOLDEN-AMBER PAPER SKY LANTERNS (3 nestled cleanly in basket + 2 rising w/ clear air separation!)
    lantern_poses = [
        ((-0.22, -0.08, 1.29), (12, -20, 12), 0.88),
        ((0.22, -0.06, 1.30), (10, 20, -14), 0.88),
        ((0.00, 0.15, 1.34), (-14, 4, 24), 0.90),
        ((-0.30, -0.09, 1.79), (7, -10, -10), 0.94),
        ((0.24, -0.04, 2.01), (-5, 8, 18), 0.96),
    ]
    for li, (lloc, lrot, lsc) in enumerate(lantern_poses):
        _add_sky_lantern(parts, f"LA_SkyLantern_{li}", lantern_glow, lantern_flame, bamboo_rim, lloc, rot_deg=lrot, scale=lsc)

    # 4. WARM BRASS INCENSE BRAZIER perched on front stone deck (X=0, Y=-0.62, Z=0.43..0.92m!)
    bx, by, bz = 0.0, -0.62, 0.43
    for li in range(3):
        la = math.radians(-90.0 + li * 120.0)
        parts.append(_add_strut(f"LA_BrazierLeg_{li}", brass, (bx + math.cos(la) * 0.16, by + math.sin(la) * 0.16, bz), (bx + math.cos(la) * 0.13, by + math.sin(la) * 0.13, bz + 0.17), radius=0.026, vertices=10))
    parts.append(_add_arch_prim("sphere", "LA_BrazierBowl", brass, loc=(bx, by, bz + 0.22), scale=(0.20, 0.20, 0.135), segments=20, ring_count=12))
    parts.append(_add_arch_prim("torus", "LA_BrazierRim", gold, loc=(bx, by, bz + 0.305), major_radius=0.175, minor_radius=0.020, major_segments=22, minor_segments=8))
    for sgn in (-1.0, 1.0):
        parts.append(_add_arch_prim("torus", f"LA_BrazierEar_{int(sgn)}", gold, loc=(bx + sgn * 0.215, by, bz + 0.24), rot_deg=(90, 0, 0), major_radius=0.052, minor_radius=0.013, major_segments=14, minor_segments=6))
    parts.append(_add_arch_prim("cyl", "LA_BrazierEmber", ember, loc=(bx, by, bz + 0.295), radius=0.145, depth=0.032, vertices=18))
    # 3 Upright Golden Incense Sticks & subtle glowing ember tips!
    for isi, (ix, iy, itilt) in enumerate([(-0.035, -0.01, -8), (0.0, 0.015, 2), (0.038, -0.01, 9)]):
        p0 = (bx + ix, by + iy, bz + 0.30)
        p1 = (bx + ix + math.sin(math.radians(itilt)) * 0.16, by + iy, bz + 0.46)
        parts.append(_add_strut(f"LA_IncenseStick_{isi}", bamboo_rim, p0, p1, radius=0.008, vertices=6))
        parts.append(_add_arch_prim("sphere", f"LA_IncenseTip_{isi}", ember, loc=p1, radius=0.013, segments=8, ring_count=6))

    # 5. FLOATING SAKURA PETALS & BLOSSOM CLUSTERS drifting magically around the Altar!
    rng_p = random.Random(6363)
    for pi in range(26):
        t = pi / 25.0
        ang = t * math.tau * 2.1 + 0.4
        rad = 0.56 + 0.48 * math.sin(t * math.pi * 0.85) + rng_p.uniform(-0.08, 0.08)
        px = math.cos(ang) * rad
        py = math.sin(ang) * rad * 0.85
        pz = 0.68 + t * 2.12 + rng_p.uniform(-0.06, 0.06)
        rot_p = (rng_p.uniform(-42, 42), rng_p.uniform(-42, 42), math.degrees(ang))
        parts.append(_add_arch_prim(
            "sphere", f"LA_SakuraPetal_{pi}", sakura,
            loc=(px, py, pz), rot_deg=rot_p,
            scale=(0.054, 0.032, 0.010), segments=10, ring_count=6,
        ))
    # 4 Full 5-Petal Sakura Blossoms accenting the vermilion arch corners & basket rim!
    for sgn in (-1.0, 1.0):
        _add_sakura_blossom(parts, f"LA_ArchBlossom_{int(sgn)}", sakura, gold, (sgn * 0.82, 0.04, 2.34), rot_deg=(0, 0, sgn * -12), radius=0.115, thick=0.022)
        _add_sakura_blossom(parts, f"LA_BasketBlossom_{int(sgn)}", sakura, gold, (sgn * 0.43, -0.18, 1.18), rot_deg=(12, 0, sgn * -24), radius=0.075, thick=0.016)

    joined = _join_with_pivot(parts, "GhibliSkyLanternShrine", pivot=(0.0, 0.0, 0.0))
    gcw.export_static_glb(
        [joined], "ghibli_sky_lantern_shrine.glb", "GhibliSkyLanternShrine_AO", 1024, 0.55,
        mul_ao=False, join_all=False, skip_mat_keywords=("glow", "flame", "ember", "petal"),
    )


# ===========================================================================
# 3. assets/models/heroes_female/ChihiroFestivalYukata.glb — 29th Female Outfit
#    Theme: Sakura Moon-Festival Yukata — luminous sakura-pink & warm ivory
#    floral festival yukata w/ vermilion-and-gold obijime sash & puffy rear obi
#    bow (HeroCape clean single decorative obi/back drape, 0% clipping!),
#    fluttering kimono sleeves & wooden geta sandals w/ white tabi socks!
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_chihiro_yukata_arms(mats):
    """Fluttering sakura-pink & warm ivory kimono sleeves with gold trim + warm chibi hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        l_dir = (W - E).normalized()
        q_l = l_dir.to_track_quat("Z", "Y").to_euler()

        # Softly rounded sakura kimono shoulder & seamless flowing fluttering sleeve
        arm_parts.append(ch.add_prim("sphere", f"YukataSh_{side}", mats["primary"], loc=S, scale=(0.092, 0.088, 0.088), segments=16, ring_count=10))
        mid_f = E.lerp(W, 0.66)
        pts_full = [S, S.lerp(E, 0.45), E, E.lerp(mid_f, 0.50), mid_f]
        arm_parts.append(ch.build_loft_tube(f"YukataFullSlv_{side}", mats["primary"], pts_full, [0.084, 0.088, 0.088, 0.094, 0.100], n_seg=18))
        # Pass 2: Graceful hanging fluttering kimono sleeve drape (tamoto) beneath forearm (zero elbow crease!)
        pouch_pts = [
            S.lerp(E, 0.72) + Vector((sgn * 0.014, 0.008, -0.052)),
            E.lerp(mid_f, 0.35) + Vector((sgn * 0.012, 0.006, -0.098)),
            E.lerp(mid_f, 0.85) + Vector((-sgn * 0.006, 0.004, -0.086)),
            mid_f + Vector((-sgn * 0.012, 0.004, -0.044)),
        ]
        arm_parts.append(ch.build_loft_tube(f"YukataTamoto_{side}", mats["primary"], pouch_pts, [0.044, 0.072, 0.068, 0.042], n_seg=14, aspect_y=0.52))
        # Warm ivory inner kimono cuff border + gleaming gold piping around wide cuff opening!
        arm_parts.append(ch.build_loft_tube(
            f"YukataCuffIvory_{side}", mats["primary_light"],
            [mid_f - l_dir * 0.018, mid_f + l_dir * 0.018],
            [0.100, 0.094], n_seg=16,
        ))
        arm_parts.append(ch.add_prim("torus", f"YukataCuffGold_{side}", mats["bronze"], loc=mid_f - l_dir * 0.018, rot=q_l, major_radius=0.098, minor_radius=0.009, major_segments=20, minor_segments=6))
        # Cute ivory sakura flower badge on outer sleeve!
        arm_parts.append(ch.add_prim("sphere", f"YukataSlvFlower_{side}", mats["primary_light"], loc=E + Vector((sgn * 0.064, -0.052, 0.025)), scale=(0.022, 0.020, 0.022), segments=10, ring_count=6))
        arm_parts.append(ch.add_prim("sphere", f"YukataSlvFlowerC_{side}", mats["bronze"], loc=E + Vector((sgn * 0.072, -0.060, 0.025)), radius=0.010, segments=8, ring_count=6))

        # Bare dainty wrist & warm chibi hands
        arm_parts.append(ch.build_loft_tube(f"YukataWrist_{side}", mats["skin"], [mid_f, mid_f.lerp(W, 0.55), W], [0.044, 0.042, 0.040], n_seg=14))
        H_ctr = W + l_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"YukataHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"YukataFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"YukataFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"YukataFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_chihiro_geta_legs(mats):
    """Crisp snow-white tabi socks & authentic double-tooth wooden geta sandals w/ vermilion-gold hanao straps (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "YukataHipBase", mats["primary_light"], loc=(0.0, 0.0, 0.56), scale=(0.185, 0.155, 0.110), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.104
        # Warm legs & crisp snow-white tabi socks (Z = 0.072..0.42)
        leg_parts.append(ch.build_loft_tube(f"YukataUpperLeg_{side}", mats["skin"], [(lx, 0.0, 0.58), (lx, 0.0, 0.40)], [0.074, 0.066], n_seg=16))
        leg_parts.append(ch.build_loft_tube(f"YukataTabiSock_{side}", mats["primary_light"], [(lx, 0.0, 0.40), (lx, 0.0, 0.24), (lx, -0.006, 0.105)], [0.069, 0.066, 0.064], n_seg=18))
        leg_parts.append(ch.add_prim("torus", f"YukataTabiRim_{side}", mats["primary_light"], loc=(lx, 0.0, 0.402), major_radius=0.068, minor_radius=0.011, major_segments=18, minor_segments=6))
        # Cute rounded white tabi foot resting cleanly atop the wooden geta platform!
        leg_parts.append(ch.add_prim("sphere", f"YukataTabiFoot_{side}", mats["primary_light"], loc=(lx, -0.066, 0.095), scale=(0.068, 0.100, 0.050), segments=16, ring_count=10))

        # Authentic Elevated Wooden Geta Sandals (Z = 0.000..0.068):
        # Twin cedar cross-teeth ("ha") grounded squarely at Z=0.000..0.036!
        leg_parts.append(ch.add_prim("cube", f"YukataGetaToothBack_{side}", mats["leather"], loc=(lx, 0.006, 0.018), scale=(0.146, 0.044, 0.036)))
        leg_parts.append(ch.add_prim("cube", f"YukataGetaToothFront_{side}", mats["leather"], loc=(lx, -0.096, 0.018), scale=(0.146, 0.044, 0.036)))
        # Flat polished wooden geta platform deck ("dai") Z=0.036..0.066
        leg_parts.append(ch.add_prim("cube", f"YukataGetaDeck_{side}", mats["leather"], loc=(lx, -0.048, 0.051), scale=(0.156, 0.232, 0.030)))
        leg_parts.append(ch.add_prim("cyl", f"YukataGetaDeckFront_{side}", mats["leather"], loc=(lx, -0.156, 0.051), radius=0.074, depth=0.030, vertices=16))
        leg_parts.append(ch.add_prim("cyl", f"YukataGetaDeckRear_{side}", mats["leather"], loc=(lx, 0.056, 0.051), radius=0.074, depth=0.030, vertices=16))
        # Plush vermilion-crimson velvet V-thong hanao straps + golden center toe knot!
        leg_parts.append(ch.build_loft_tube(f"YukataGetaStrapL_{side}", mats["cape"], [(lx, -0.132, 0.112), (lx - 0.038, -0.095, 0.128), (lx - 0.072, -0.034, 0.086)], [0.016, 0.018, 0.015], n_seg=8))
        leg_parts.append(ch.build_loft_tube(f"YukataGetaStrapR_{side}", mats["cape"], [(lx, -0.132, 0.112), (lx + 0.038, -0.095, 0.128), (lx + 0.072, -0.034, 0.086)], [0.016, 0.018, 0.015], n_seg=8))
        leg_parts.append(ch.add_prim("sphere", f"YukataGetaStrapGold_{side}", mats["bronze"], loc=(lx, -0.132, 0.116), radius=0.016, segments=10, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def _make_yukata_puffy_obi_cape(mats):
    """Clean single HeroCape puffy vermilion rear festival obi bow (bunko-musubi) & trailing silk drape (0% clipping!).
    Auto-hidden cleanly by skin_applier.gd whenever any Back Accessory / Taiko Halo is equipped!"""
    c_parts = []
    b_parts = []

    # Center puffy vermilion obi knot cushion hugging rear waist obi cleanly (Y = 0.215..0.275, Z = 0.77..0.88)
    c_parts.append(ch.add_prim("cube", "ObiBowCenterKnot", mats["cape"], loc=(0.0, 0.236, 0.822), rot=(math.radians(6), 0, 0), scale=(0.084, 0.068, 0.098)))
    b_parts.append(ch.add_prim("torus", "ObiBowCenterGold", mats["bronze"], loc=(0.0, 0.256, 0.822), rot=(0, math.radians(90), 0), scale=(1.0, 0.80, 1.0), major_radius=0.056, minor_radius=0.012, major_segments=18, minor_segments=8))

    # Twin lush puffy rounded festival obi bow wings (flaring cleanly outward-back at Z=0.835, Y=0.258!)
    for sgn in (-1.0, 1.0):
        c_parts.append(ch.add_prim(
            "sphere", f"ObiBowWingOuter_{sgn}", mats["cape"],
            loc=(sgn * 0.136, 0.264, 0.848),
            rot=(math.radians(10), math.radians(sgn * -16), math.radians(sgn * -18)),
            scale=(0.132, 0.056, 0.086), segments=18, ring_count=12,
        ))
        c_parts.append(ch.add_prim(
            "sphere", f"ObiBowWingFold_{sgn}", mats["cape"],
            loc=(sgn * 0.116, 0.272, 0.806),
            rot=(math.radians(14), math.radians(sgn * -12), math.radians(sgn * -14)),
            scale=(0.110, 0.044, 0.054), segments=16, ring_count=10,
        ))
        # Shimmering gold embroidered border hugging each puffy obi wing!
        b_parts.append(ch.add_prim(
            "torus", f"ObiBowWingGold_{sgn}", mats["bronze"],
            loc=(sgn * 0.138, 0.266, 0.848),
            rot=(math.radians(100), math.radians(sgn * -16), math.radians(sgn * -18)),
            scale=(1.0, 0.66, 1.0), major_radius=0.128, minor_radius=0.011, major_segments=22, minor_segments=8,
        ))

    # Single smooth gracefully curved trailing obi drape panel hanging strictly OUTSIDE rear yukata skirt (Z=0.52..0.80, Y=0.26..0.37 -> ZERO skirt clipping!)
    drape_mesh = bpy.data.meshes.new("ObiDrape_Mesh")
    drape_obj = bpy.data.objects.new("ObiDrape", drape_mesh)
    ch.link_obj(drape_obj)
    bm = bmesh.new()
    n_r, n_c = 8, 10
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        z = 0.802 - t * 0.275
        y = 0.242 + 0.132 * (t ** 0.92)
        hw = 0.095 + 0.075 * (t ** 0.88)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            arch = (1.0 - u * u) * (0.018 + 0.014 * t)
            ripple = math.cos(u * math.pi * 2.0) * 0.008 * t
            row.append(bm.verts.new((u * hw, y + arch + ripple, z)))
        rows.append(row)
    for r in range(n_r):
        for c in range(n_c):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(drape_mesh)
    bm.free()
    drape_obj.data.materials.append(mats["cape"])
    sol = drape_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0.0
    _apply_mods(drape_obj)
    ch.set_smooth(drape_obj)
    c_parts.append(drape_obj)

    # Gold border piping tracing the single obi drape hem cleanly!
    b_pts = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        b_pts.append((-(0.095 + 0.075 * (t ** 0.88)), 0.242 + 0.132 * (t ** 0.92) + 0.005, 0.802 - t * 0.275))
    for c in range(1, n_c):
        u = (c / float(n_c)) * 2.0 - 1.0
        b_pts.append((u * 0.170, 0.374 + (1.0 - u * u) * 0.032 + math.cos(u * math.pi * 2.0) * 0.008, 0.527))
    for r in range(n_r, -1, -1):
        t = r / float(n_r)
        b_pts.append(((0.095 + 0.075 * (t ** 0.88)), 0.242 + 0.132 * (t ** 0.92) + 0.005, 0.802 - t * 0.275))
    b_parts.append(ch.build_loft_tube("ObiDrapeGoldBorder", mats["bronze"], b_pts, [0.009] * len(b_pts), n_seg=8, aspect_y=0.72))

    cape_obj = ch.join_parts(c_parts, "HeroCape")
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


def build_chihiro_festival_yukata_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    roster._set_mat_color(mats["primary"], (0.98, 0.56, 0.72), roughness=0.48, metallic=0.02)       # Luminous sakura-pink floral festival yukata
    roster._set_mat_color(mats["primary_light"], (0.99, 0.96, 0.90), roughness=0.46, metallic=0.02) # Warm ivory under-kimono collar, blossoms & tabi socks
    roster._set_mat_color(mats["cape"], (0.88, 0.16, 0.20), roughness=0.42, metallic=0.03)          # Vermilion festival obi sash & puffy rear obi bow
    roster._set_mat_color(mats["hairband"], (0.94, 0.24, 0.34), roughness=0.38, metallic=0.04)      # Coral-vermilion sakura hair ribbon
    roster._set_mat_color(mats["leather"], (0.58, 0.34, 0.16), roughness=0.44, metallic=0.04)       # Warm cedar wooden geta sandals
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.24), roughness=0.20, metallic=0.78)        # Shimmering gold obijime cord, flower brooch & wave trim
    roster._set_mat_color(mats["hair"], (0.36, 0.20, 0.14), roughness=0.38, metallic=0.04)          # Classic Chihiro glossy warm chestnut festival hair
    roster._set_mat_color(mats["eyebrow"], (0.28, 0.15, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.00, 0.90, 0.52), roughness=0.14, metallic=0.20)           # Luminous pearl-gold sakura gem
    _set_mat_emissive(mats["gem"], (1.00, 0.86, 0.44), 1.15)

    head_obj = ch.build_cute_head_and_face(mats)

    # Pass 2: Smooth tapered back-hair shell blending seamlessly inside HairCapDome (ZERO mid-back crease!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.150, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "ChihiroHairBackShell", mats["hair"],
        [(0.208, HERO_PRE_HEAD_Z + 0.088), (0.244, HERO_PRE_HEAD_Z - 0.018), (0.232, HERO_PRE_HEAD_Z - 0.130), (0.190, HERO_PRE_HEAD_Z - 0.202)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.024, n_arc=28, hem_round_deg=12.0,
    ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"ChihiroSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HERO_PRE_HEAD_Z + 0.086),
                (sgn * 0.244, -0.048, HERO_PRE_HEAD_Z - 0.042),
                (sgn * 0.214, -0.040, HERO_PRE_HEAD_Z - 0.172),
            ],
            [0.044, 0.046, 0.018], n_seg=12, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Cute Chihiro rear tied festival ponytail ("HeroBraids") staying compact so back halos clear 100%!
    braid_parts = [
        ch.add_prim("torus", "ChihiroTieBand", mats["hairband"], loc=(0.0, 0.228, HERO_PRE_HEAD_Z - 0.010), rot=(math.radians(78), 0, 0), major_radius=0.044, minor_radius=0.015, major_segments=16, minor_segments=8),
        ch.build_loft_tube("ChihiroPonytail", mats["hair"], [
            (0.0, 0.232, HERO_PRE_HEAD_Z - 0.012),
            (0.0, 0.258, HERO_PRE_HEAD_Z - 0.118),
            (0.0, 0.248, HERO_PRE_HEAD_Z - 0.242),
            (0.0, 0.230, HERO_PRE_HEAD_Z - 0.312),
        ], [0.042, 0.068, 0.056, 0.018], n_seg=14, aspect_y=0.80),
    ]
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Delicate coral-vermilion festival ribbon headband & gold sakura hair flower ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("ChihiroHeadband", mats["hairband"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.234, HERO_PRE_HEAD_Z + 0.140)
            for a in [math.radians(-70 + 140 * i / 14.0) for i in range(15)]
        ], [0.014] * 15, n_seg=8, aspect_y=0.55),
    ]
    _add_sakura_blossom(t_parts, "ChihiroBrowSakura", mats["primary_light"], mats["bronze"], (-0.118, -0.222, HERO_PRE_HEAD_Z + 0.144), rot_deg=(10, 0, -24), radius=0.038, thick=0.010)
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(-0.118, -0.234, HERO_PRE_HEAD_Z + 0.144), radius=0.014, segments=10, ring_count=8)

    # Luminous Sakura-Pink & Warm Ivory Floral Festival Yukata Torso + Vermilion-and-Gold Obijime Sash!
    t_mesh = [
        ch.build_lathe_shell("YukataNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Graceful wrapped festival yukata bodice & softly flared wrap skirt (Z = 0.375..1.095)
        ch.build_lathe_shell("YukataMainRobe", mats["primary"], [
            (0.116, 1.095),
            (0.186, 1.032),
            (0.196, 0.916),
            (0.186, 0.810),
            (0.246, 0.672),
            (0.308, 0.518),
            (0.342, 0.402),
            (0.332, 0.376),
        ], n_seg=36, scale_y=0.89),
        # Crisp Warm Ivory Layered V-Wrap Kimono Collar (Left-over-Right!) + Golden Inner Piping!
        ch.build_loft_tube("YukataCollarL", mats["primary_light"], [
            (-0.112, -0.020, 1.092), (-0.068, -0.158, 1.034), (0.040, -0.194, 0.912), (0.072, -0.188, 0.855),
        ], [0.028, 0.032, 0.030, 0.022], n_seg=10, aspect_y=0.55),
        ch.build_loft_tube("YukataCollarR", mats["primary_light"], [
            (0.112, -0.020, 1.092), (0.068, -0.158, 1.034), (-0.012, -0.188, 0.946),
        ], [0.028, 0.032, 0.026], n_seg=10, aspect_y=0.55),
        ch.build_loft_tube("YukataCollarGold", mats["bronze"], [
            (-0.092, -0.120, 1.060), (-0.020, -0.192, 0.980), (0.056, -0.196, 0.868),
        ], [0.009, 0.009, 0.008], n_seg=8),
        ch.add_prim("torus", "YukataBackCollar", mats["primary_light"], loc=(0.0, 0.008, 1.086), scale=(1.0, 0.90, 0.76), major_radius=0.126, minor_radius=0.022, major_segments=26, minor_segments=10),
        # Front wrap-over yukata skirt overlap seam & warm ivory lower floral border + gold wave trim!
        ch.build_contoured_cloth_panel(
            "YukataFrontIvoryApron", mats["primary_light"],
            [(0.188, 0.760), (0.248, 0.665), (0.310, 0.518), (0.344, 0.408)],
            ang_start_deg=-18.0, ang_end_deg=34.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.016, n_arc=14, hem_round_deg=4.0,
        ),
        ch.add_prim("torus", "YukataIvoryHem", mats["primary_light"], loc=(0.0, 0.0, 0.382), scale=(1.0, 0.89, 0.80), major_radius=0.340, minor_radius=0.026, major_segments=36, minor_segments=10),
        ch.add_prim("torus", "YukataGoldHemBand", mats["bronze"], loc=(0.0, 0.0, 0.432), scale=(1.0, 0.89, 0.72), major_radius=0.338, minor_radius=0.011, major_segments=36, minor_segments=8),
        # WIDE VERMILION-AND-GOLD FESTIVAL OBI & OBIJIME SASH (Z = 0.745..0.875)!
        ch.build_lathe_shell("YukataObiSash", mats["cape"], [
            (0.196, 0.876),
            (0.208, 0.832),
            (0.214, 0.785),
            (0.216, 0.744),
        ], n_seg=34, scale_y=0.89),
        ch.add_prim("torus", "YukataObiGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.874), scale=(1.0, 0.89, 0.72), major_radius=0.198, minor_radius=0.010, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "YukataObiGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.746), scale=(1.0, 0.89, 0.72), major_radius=0.218, minor_radius=0.010, major_segments=32, minor_segments=8),
        # Shimmering Braided Golden Obijime Cord wrapping center of vermilion obi + glowing Sakura Obidome Clasp!
        ch.add_prim("torus", "YukataObijimeCord", mats["bronze"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.89, 0.90), major_radius=0.216, minor_radius=0.016, major_segments=32, minor_segments=8),
        ch.add_prim("sphere", "YukataObidomeGem", mats["gem"], loc=(0.0, -0.208, 0.812), scale=(0.022, 0.014, 0.022), segments=12, ring_count=8),
    ]
    # Sculpted 5-petal golden-ivory sakura brooch on the obijime front clasp!
    _add_sakura_blossom(t_mesh, "YukataObidomeFlower", mats["primary_light"], mats["bronze"], (0.0, -0.198, 0.812), rot_deg=(0, 0, 0), radius=0.042, thick=0.010)

    # Sculpted Luminous Ivory & Sakura-Gold Floral Motifs blooming gracefully across the lower yukata skirt!
    floral_specs = [
        (-42.0, 0.560, 0.304, mats["primary_light"], mats["bronze"], 0.042),
        (16.0, 0.510, 0.324, mats["primary"], mats["bronze"], 0.040),
        (54.0, 0.575, 0.298, mats["primary_light"], mats["bronze"], 0.042),
        (-22.0, 0.455, 0.340, mats["primary_light"], mats["bronze"], 0.036),
        (132.0, 0.525, 0.314, mats["primary_light"], mats["bronze"], 0.040),
        (-132.0, 0.525, 0.314, mats["primary_light"], mats["bronze"], 0.040),
    ]
    for fi, (fdeg, fz, fr, fp_mat, fc_mat, frad) in enumerate(floral_specs):
        far = math.radians(fdeg)
        fx = math.sin(far) * fr
        fy = -math.cos(far) * fr * 0.89
        _add_sakura_blossom(t_mesh, f"YukataSkirtBloom_{fi}", fp_mat, fc_mat, (fx, fy, fz), rot_deg=(12, 0, fdeg), radius=frad, thick=0.008)

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = _make_yukata_puffy_obi_cape(mats)
    arms_obj = _build_chihiro_yukata_arms(mats)
    legs_obj = _build_chihiro_geta_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "ChihiroFestivalYukata.glb", "Ghibli_ChihiroFestivalYukata_AO")


# ===========================================================================
# 4. assets/models/heroes_male/HakuFestivalHakama.glb — 28th Male Outfit
#    Theme: Starlight Festival Haori & Hakama — deep indigo & jade-teal festival
#    haori jacket over crisp snow-white kimono, shimmering gold wave-crest trim,
#    crimson braided haori cord, pleated hakama trousers & festival sandals!
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_haku_festival_arms(mats):
    """Deep indigo & jade-teal festival haori sleeves w/ shimmering gold wave-trim cuffs & crisp snow-white inner kimono sleeve."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        l_dir = (W - E).normalized()
        q_l = l_dir.to_track_quat("Z", "Y").to_euler()

        # Structured deep-indigo haori shoulder & wide festival jacket sleeve
        arm_parts.append(ch.add_prim("sphere", f"HakuFestSh_{side}", mats["primary"], loc=S, scale=(0.092, 0.086, 0.086), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"HakuFestUpperSlv_{side}", mats["primary"], pts_u, [0.084, 0.088, 0.086, 0.084, 0.082], n_seg=16))
        mid_f = E.lerp(W, 0.64)
        arm_parts.append(ch.build_loft_tube(f"HakuFestLowerSlv_{side}", mats["primary"], [E, E.lerp(mid_f, 0.5), mid_f], [0.082, 0.088, 0.094], n_seg=16))
        # Jade-teal inner haori cuff lining + shimmering gold wave-crest cuff band!
        arm_parts.append(ch.build_loft_tube(f"HakuFestCuffJade_{side}", mats["cape"], [mid_f - l_dir * 0.018, mid_f + l_dir * 0.016], [0.096, 0.090], n_seg=16))
        arm_parts.append(ch.add_prim("torus", f"HakuFestCuffGold_{side}", mats["bronze"], loc=mid_f - l_dir * 0.020, rot=q_l, major_radius=0.096, minor_radius=0.010, major_segments=20, minor_segments=6))
        # Crisp snow-white inner kimono undersleeve peeking out before bare wrist!
        arm_parts.append(ch.build_loft_tube(f"HakuFestInnerSlv_{side}", mats["primary_light"], [mid_f + l_dir * 0.010, mid_f + l_dir * 0.052], [0.068, 0.064], n_seg=14))
        # Warm wrist & chibi hands
        arm_parts.append(ch.build_loft_tube(f"HakuFestWrist_{side}", mats["skin"], [mid_f + l_dir * 0.044, W], [0.044, 0.041], n_seg=14))
        H_ctr = W + l_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"HakuFestHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"HakuFestFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"HakuFestFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"HakuFestFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_haku_festival_legs(mats):
    """Deep starlight indigo pleated hakama trousers w/ gold piping, snow-white tabi socks & festival sandals (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "HakuFestHip", mats["primary"], loc=(0.0, 0.0, 0.62), scale=(0.205, 0.175, 0.115), segments=18, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.110
        # Wide flowing pleated starlight-indigo hakama trousers (Z = 0.22..0.66)
        leg_parts.append(ch.build_loft_tube(
            f"HakuFestHakamaLeg_{side}", mats["primary"],
            [(lx, 0.0, 0.66), (lx, 0.0, 0.48), (lx, 0.0, 0.32), (lx, 0.0, 0.22)],
            [0.118, 0.128, 0.122, 0.104], n_seg=18,
        ))
        # Crisp vertical knife-pleat ridges on front & back of hakama legs!
        for p_ang in (-28.0, 0.0, 28.0, 152.0, 180.0, 208.0):
            ar = math.radians(p_ang)
            leg_parts.append(ch.build_loft_tube(
                f"HakuFestLegPleat_{side}_{int(p_ang)}", mats["primary"],
                [
                    (lx + math.sin(ar) * 0.114, -math.cos(ar) * 0.114, 0.64),
                    (lx + math.sin(ar) * 0.128, -math.cos(ar) * 0.128, 0.44),
                    (lx + math.sin(ar) * 0.108, -math.cos(ar) * 0.108, 0.23),
                ],
                [0.016, 0.018, 0.015], n_seg=6,
            ))
        # Jade-teal & shimmering gold lower hakama cuff piping
        leg_parts.append(ch.add_prim("torus", f"HakuFestHakamaJadeRim_{side}", mats["cape"], loc=(lx, 0.0, 0.224), major_radius=0.105, minor_radius=0.013, major_segments=20, minor_segments=6))
        leg_parts.append(ch.add_prim("torus", f"HakuFestHakamaGoldRim_{side}", mats["bronze"], loc=(lx, 0.0, 0.242), major_radius=0.109, minor_radius=0.008, major_segments=20, minor_segments=6))
        # Crisp snow-white tabi socks & dark cedar festival zori sandals w/ crimson V-thong straps!
        leg_parts.append(ch.build_loft_tube(f"HakuFestTabiAnkle_{side}", mats["primary_light"], [(lx, 0.0, 0.225), (lx, -0.006, 0.095)], [0.072, 0.070], n_seg=16))
        leg_parts.append(ch.add_prim("sphere", f"HakuFestTabiFoot_{side}", mats["primary_light"], loc=(lx, -0.068, 0.074), scale=(0.072, 0.104, 0.056), segments=16, ring_count=10))
        leg_parts.append(ch.add_prim("cyl", f"HakuFestSandalRear_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.078, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"HakuFestSandalFront_{side}", mats["leather"], loc=(lx, -0.072, 0.022), radius=0.078, depth=0.044, vertices=18))
        leg_parts.append(ch.build_loft_tube(f"HakuFestSandalStrapL_{side}", mats["hairband"], [(lx, -0.124, 0.086), (lx - 0.068, -0.036, 0.082)], [0.013, 0.013], n_seg=8))
        leg_parts.append(ch.build_loft_tube(f"HakuFestSandalStrapR_{side}", mats["hairband"], [(lx, -0.124, 0.086), (lx + 0.068, -0.036, 0.082)], [0.013, 0.013], n_seg=8))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def _make_haku_haori_back_drape(mats):
    """Smooth single deep-indigo & jade-teal festival haori back drape w/ golden moon-wave crest (auto-hidden when Taiko Halo equipped!)."""
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    n_r, n_c = 10, 12
    top_z, length = 1.040, 0.42
    top_w, bot_w = 0.172, 0.258
    y0, y1 = 0.168, 0.268
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        z = top_z - t * length
        y = y0 + (y1 - y0) * (t ** 1.08)
        hw = top_w + (bot_w - top_w) * (t ** 0.92)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            ripple = math.cos(u * math.pi * 2.0) * 0.006 * t
            arch = (1.0 - u * u) * (0.020 + 0.014 * t)
            row.append(bm.verts.new((u * hw, y + arch + ripple, z)))
        rows.append(row)
    for r in range(n_r):
        for c in range(n_c):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cape_mesh)
    bm.free()
    cape_obj.data.materials.append(mats["primary"])
    sol = cape_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0.0
    _apply_mods(cape_obj)
    ch.set_smooth(cape_obj)

    # Shimmering gold border + sculpted golden wave-crest kamon medallion on center back!
    b_pts = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        b_pts.append((-(top_w + (bot_w - top_w) * (t ** 0.92)), y0 + (y1 - y0) * (t ** 1.08) + 0.005, top_z - t * length))
    for c in range(1, n_c):
        u = (c / float(n_c)) * 2.0 - 1.0
        b_pts.append((u * bot_w, y1 + (1.0 - u * u) * 0.034 + math.cos(u * math.pi * 2.0) * 0.006, top_z - length))
    for r in range(n_r, -1, -1):
        t = r / float(n_r)
        b_pts.append(((top_w + (bot_w - top_w) * (t ** 0.92)), y0 + (y1 - y0) * (t ** 1.08) + 0.005, top_z - t * length))
    b_parts = [
        ch.build_loft_tube("HakuHaoriGoldBorder", mats["bronze"], b_pts, [0.0095] * len(b_pts), n_seg=8, aspect_y=0.72),
        ch.add_prim("torus", "HakuBackKamonRing", mats["bronze"], loc=(0.0, 0.246, 0.865), rot=(math.radians(78), 0, 0), major_radius=0.068, minor_radius=0.010, major_segments=22, minor_segments=8),
        ch.add_prim("torus", "HakuBackKamonWave", mats["cape"], loc=(0.0, 0.252, 0.858), rot=(math.radians(78), 0, 0), major_radius=0.042, minor_radius=0.009, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "HakuBackKamonGem", mats["gem"], loc=(0.0, 0.256, 0.878), scale=(0.018, 0.010, 0.018), segments=10, ring_count=6),
    ]
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


def build_haku_festival_hakama_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    roster._set_mat_color(mats["primary"], (0.11, 0.19, 0.44), roughness=0.46, metallic=0.04)       # Deep starlight indigo haori jacket & pleated hakama
    roster._set_mat_color(mats["primary_light"], (0.98, 0.98, 0.96), roughness=0.48, metallic=0.02) # Crisp snow-white inner kimono & tabi socks
    roster._set_mat_color(mats["cape"], (0.12, 0.62, 0.56), roughness=0.44, metallic=0.05)          # Luminous jade-teal haori lapels, lining & festival obi
    roster._set_mat_color(mats["hairband"], (0.88, 0.14, 0.20), roughness=0.38, metallic=0.04)      # Crimson braided haori-himo chest cord & sandal straps
    roster._set_mat_color(mats["leather"], (0.26, 0.16, 0.11), roughness=0.42, metallic=0.06)       # Polished dark-cedar festival sandals
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.24), roughness=0.18, metallic=0.80)        # Shimmering gold wave-crest trim & haori clasps
    roster._set_mat_color(mats["hair"], (0.09, 0.17, 0.22), roughness=0.36, metallic=0.05)          # Sleek midnight-teal Haku layered bob hair
    roster._set_mat_color(mats["eyebrow"], (0.08, 0.14, 0.18), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.22, 0.96, 0.88), roughness=0.12, metallic=0.14)           # Glowing starlight-jade spirit pearl
    _set_mat_emissive(mats["gem"], (0.18, 0.94, 0.86), 1.30)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Pass 2: Seamless tapered back-bob hair shell (ZERO horizontal mid-head seam!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.190, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "HakuFestBackBob", mats["hair"],
        [(0.212, HERO_PRE_HEAD_Z + 0.072), (0.244, HERO_PRE_HEAD_Z - 0.028), (0.236, HERO_PRE_HEAD_Z - 0.138), (0.200, HERO_PRE_HEAD_Z - 0.210)],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.95,
        r_inner_pad=-0.015, thickness=0.024, n_arc=28, hem_round_deg=6.0,
    ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"HakuFestSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.048, HERO_PRE_HEAD_Z + 0.086),
                (sgn * 0.242, -0.052, HERO_PRE_HEAD_Z - 0.055),
                (sgn * 0.210, -0.048, HERO_PRE_HEAD_Z - 0.204),
            ],
            [0.046, 0.048, 0.018], n_seg=12, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Subtle gold & crimson festival temple cord ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("HakuFestBrowCord", mats["bronze"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.230, HERO_PRE_HEAD_Z + 0.142)
            for a in [math.radians(-62 + 124 * i / 14.0) for i in range(15)]
        ], [0.0085] * 15, n_seg=8, aspect_y=0.58),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.240, HERO_PRE_HEAD_Z + 0.142), scale=(0.016, 0.011, 0.018), segments=10, ring_count=8)

    # Starlight Festival Haori Jacket over Crisp Snow-White Kimono + Shimmering Gold Wave-Crest Trim + Crimson Braided Haori Cord!
    t_mesh = [
        ch.build_lathe_shell("HakuFestNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Crisp Snow-White Inner Kimono (Z = 0.76..1.095)
        ch.build_lathe_shell("HakuFestWhiteKimono", mats["primary_light"], [
            (0.122, 1.095),
            (0.192, 1.032),
            (0.202, 0.916),
            (0.196, 0.805),
            (0.198, 0.765),
        ], n_seg=34, scale_y=0.89),
        # Traditional Left-over-Right Jade-Teal Inner Kimono V-Collar
        ch.build_loft_tube("HakuFestInnerColL", mats["cape"], [
            (-0.106, -0.022, 1.092), (-0.064, -0.156, 1.034), (0.036, -0.192, 0.910), (0.062, -0.188, 0.850),
        ], [0.024, 0.026, 0.024, 0.018], n_seg=10, aspect_y=0.55),
        ch.build_loft_tube("HakuFestInnerColR", mats["cape"], [
            (0.106, -0.022, 1.092), (0.064, -0.156, 1.034), (-0.012, -0.188, 0.946),
        ], [0.024, 0.026, 0.022], n_seg=10, aspect_y=0.55),
        # Wide Jade-Teal Festival Obi Sash wrapping waist cleanly (Z = 0.738..0.848)!
        ch.build_lathe_shell("HakuFestObi", mats["cape"], [
            (0.204, 0.848), (0.214, 0.812), (0.218, 0.774), (0.216, 0.738),
        ], n_seg=34, scale_y=0.89),
        ch.add_prim("torus", "HakuFestObiGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.846), scale=(1.0, 0.89, 0.72), major_radius=0.206, minor_radius=0.009, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "HakuFestObiGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.740), scale=(1.0, 0.89, 0.72), major_radius=0.218, minor_radius=0.009, major_segments=32, minor_segments=8),
        # Upper Pleated Deep-Indigo Hakama Waist Skirt (Z = 0.51..0.748, blending seamlessly into hakama legs!)
        ch.build_lathe_shell("HakuFestHakamaWaist", mats["primary"], [
            (0.214, 0.748), (0.244, 0.672), (0.278, 0.576), (0.290, 0.506),
        ], n_seg=34, scale_y=0.90),
        # OPEN-FRONT DEEP INDIGO & JADE-TEAL FESTIVAL HAORI JACKET (Left & Right panels opening across front -24..+24 deg!)
        ch.build_contoured_cloth_panel(
            "HakuFestHaoriL", mats["primary"],
            [(0.190, 1.055), (0.208, 1.015), (0.220, 0.905), (0.232, 0.768), (0.268, 0.630), (0.292, 0.562)],
            ang_start_deg=24.0, ang_end_deg=178.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=20, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "HakuFestHaoriR", mats["primary"],
            [(0.190, 1.055), (0.208, 1.015), (0.220, 0.905), (0.232, 0.768), (0.268, 0.630), (0.292, 0.562)],
            ang_start_deg=-178.0, ang_end_deg=-24.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=20, hem_round_deg=5.0,
        ),
        # Jade-teal haori neck collar wrapping cleanly behind shoulders
        ch.add_prim("torus", "HakuFestHaoriCollar", mats["cape"], loc=(0.0, 0.006, 1.078), scale=(1.02, 0.92, 0.80), major_radius=0.136, minor_radius=0.024, major_segments=28, minor_segments=10),
    ]

    # Bold Jade-Teal Haori Front Lapel Bands + SHIMMERING GOLD WAVE-CREST TRIM along edges & lower hem!
    for sgn in (-1.0, 1.0):
        ar_e = math.radians(sgn * 24.5)
        t_mesh.append(ch.build_loft_tube(f"HakuFestLapelJade_{sgn}", mats["cape"], [
            (sgn * 0.088, -0.172, 1.054),
            (math.sin(ar_e) * 0.228, -math.cos(ar_e) * 0.228 * 0.90, 0.920),
            (math.sin(ar_e) * 0.242, -math.cos(ar_e) * 0.242 * 0.90, 0.768),
            (math.sin(ar_e) * 0.298, -math.cos(ar_e) * 0.298 * 0.90, 0.568),
        ], [0.022, 0.026, 0.026, 0.024], n_seg=10, aspect_y=0.62))
        t_mesh.append(ch.build_loft_tube(f"HakuFestLapelGold_{sgn}", mats["bronze"], [
            (sgn * 0.098, -0.174, 1.050),
            (math.sin(ar_e) * 0.236, -math.cos(ar_e) * 0.236 * 0.90, 0.920),
            (math.sin(ar_e) * 0.250, -math.cos(ar_e) * 0.250 * 0.90, 0.768),
            (math.sin(ar_e) * 0.306, -math.cos(ar_e) * 0.306 * 0.90, 0.568),
        ], [0.009] * 4, n_seg=8))
        # Shimmering Gold Wave-Crest (Seigaiha) Embroidered Trim hugging lower haori hem cleanly!
        hem_pts = []
        for k in range(13):
            ad = sgn * (26.0 + k * 12.6)
            ar = math.radians(ad)
            w_z = 0.568 + 0.012 * abs(math.sin(k * math.pi * 0.5))
            hem_pts.append((math.sin(ar) * 0.296, -math.cos(ar) * 0.296 * 0.90, w_z))
        t_mesh.append(ch.build_loft_tube(f"HakuFestWaveTrim_{sgn}", mats["bronze"], hem_pts, [0.010] * len(hem_pts), n_seg=8))
        # Flush-embroidered gold wave-crest scallops hugging haori hem (ZERO protruding wire loops!)
        for wi, wdeg in enumerate([44.0, 74.0, 104.0, 134.0]):
            war = math.radians(sgn * wdeg)
            t_mesh.append(ch.add_prim(
                "sphere", f"HakuFestWaveCrest_{sgn}_{wi}", mats["bronze"],
                loc=(math.sin(war) * 0.295, -math.cos(war) * 0.295 * 0.90, 0.586),
                rot=(0, 0, war), scale=(0.028, 0.010, 0.022), segments=12, ring_count=8,
            ))

    # Signature CRIMSON BRAIDED HAORI-HIMO CHEST CORD + Golden Clasps & Twin Crimson Silk Pompoms!
    t_mesh.extend([
        ch.build_loft_tube("HakuFestHaoriCordTop", mats["hairband"], [
            (-0.098, -0.200, 0.922), (-0.048, -0.218, 0.906), (0.0, -0.222, 0.900), (0.048, -0.218, 0.906), (0.098, -0.200, 0.922),
        ], [0.013, 0.015, 0.016, 0.015, 0.013], n_seg=10),
        ch.add_prim("sphere", "HakuFestCordKnot", mats["hairband"], loc=(0.0, -0.226, 0.900), scale=(0.032, 0.024, 0.028), segments=12, ring_count=8),
        ch.add_prim("torus", "HakuFestCordGoldRing", mats["bronze"], loc=(0.0, -0.230, 0.900), rot=(math.radians(90), 0, 0), major_radius=0.022, minor_radius=0.006, major_segments=14, minor_segments=6),
        # Twin crimson haori-himo silk tassel cords & pompoms hanging cleanly on chest!
        ch.build_loft_tube("HakuFestCordTailL", mats["hairband"], [(-0.012, -0.224, 0.892), (-0.028, -0.224, 0.848)], [0.011, 0.016], n_seg=8),
        ch.build_loft_tube("HakuFestCordTailR", mats["hairband"], [(0.012, -0.224, 0.892), (0.028, -0.224, 0.848)], [0.011, 0.016], n_seg=8),
        ch.add_prim("sphere", "HakuFestCordPomL", mats["hairband"], loc=(-0.030, -0.224, 0.838), radius=0.022, segments=10, ring_count=8),
        ch.add_prim("sphere", "HakuFestCordPomR", mats["hairband"], loc=(0.030, -0.224, 0.838), radius=0.022, segments=10, ring_count=8),
        ch.add_prim("sphere", "HakuFestCordAnchorL", mats["bronze"], loc=(-0.102, -0.198, 0.922), radius=0.016, segments=10, ring_count=6),
        ch.add_prim("sphere", "HakuFestCordAnchorR", mats["bronze"], loc=(0.102, -0.198, 0.922), radius=0.016, segments=10, ring_count=6),
    ])

    # Crisp Vertical Knife-Pleat Ridges down the front-center & rear of the pleated indigo hakama waist!
    for p_deg in (-18.0, -6.0, 6.0, 18.0, 162.0, 174.0, 186.0, 198.0):
        ar = math.radians(p_deg)
        t_mesh.append(ch.build_loft_tube(
            f"HakuFestWaistPleat_{int(p_deg)}", mats["primary"],
            [
                (math.sin(ar) * 0.218, -math.cos(ar) * 0.218 * 0.90, 0.738),
                (math.sin(ar) * 0.254, -math.cos(ar) * 0.254 * 0.90, 0.635),
                (math.sin(ar) * 0.292, -math.cos(ar) * 0.292 * 0.90, 0.514),
            ],
            [0.014, 0.017, 0.018], n_seg=6,
        ))

    # Pass 2: Embroidered Golden Starlight Wave-Crest Kamon directly on smooth contoured Indigo Haori Back (ZERO boxy cape slab!)
    t_mesh.extend([
        ch.add_prim("torus", "HakuBackKamonRing", mats["bronze"], loc=(0.0, 0.208, 0.898), rot=(math.radians(86), 0, 0), major_radius=0.068, minor_radius=0.010, major_segments=24, minor_segments=8),
        ch.add_prim("torus", "HakuBackKamonWave", mats["cape"], loc=(0.0, 0.214, 0.892), rot=(math.radians(86), 0, 0), major_radius=0.042, minor_radius=0.009, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "HakuBackKamonGem", mats["gem"], loc=(0.0, 0.218, 0.910), scale=(0.018, 0.010, 0.018), segments=10, ring_count=6),
    ])

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    arms_obj = _build_haku_festival_arms(mats)
    legs_obj = _build_haku_festival_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": None, "cape_border": None, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HakuFestivalHakama.glb", "Ghibli_HakuFestivalHakama_AO")


# ===========================================================================
# 5. assets/models/custom/hero_hair_festival_odango_buns.glb — 19th Standalone Hero Hairstyle
#    Built at STANDALONE_HEAD_Z = 1.330, shifted -1.125 on Z -> Transform3D.IDENTITY on head bone!
#    Style: Cute high twin Ghibli Odango festival buns + wispy side-framing
#           temple curls + soft straight bangs, decorated w/ sakura kanzashi
#           flower hairpins & dainty swaying golden-red tassels!
#    Materials: Hero_Hair (tintable!) + HairAcc_FestivalKanzashi & HairAcc_FestivalTassel (untinted!)
# ===========================================================================
def build_hero_hair_festival_odango_buns():
    shair.clear_scene()
    m_hair = shair.make_hair_mat((0.32, 0.17, 0.12), roughness=0.38, coat=0.18, spec=0.30)
    m_kanzashi = shair.make_acc_mat("HairAcc_FestivalKanzashi", (0.98, 0.44, 0.62), roughness=0.32, metallic=0.04, coat=0.26)
    m_tassel = shair.make_acc_mat("HairAcc_FestivalTassel", (0.98, 0.72, 0.20), roughness=0.22, metallic=0.68, coat=0.24)

    parts = []

    # 1. Smooth Watertight Chibi Scalp Cap (HEAD_Z = 1.330, fits BOTH Female & Male heads w/ 0% scalp gap!)
    parts.append(shair.build_scalp_cap(
        m_hair, back_drop=0.148, scale_y=0.952, rx_boost=1.0,
        face_cut_z=0.078, top_lift=0.250, center_part_dip=0.008, part_x=0.0,
    ))

    # 2. Soft Straight Studio Ghibli Festival Bangs (strictly z >= HEAD_Z + 0.052 above eyes/brows -> 0% face clipping!)
    parts.extend(shair.build_standard_bangs(
        m_hair, n_bangs=13, span_deg=66.0, drop_center=0.056, drop_edge=0.044,
        part_gap=0.004, part_x_u=0.0, sweep_x=0.004, alternating_lift=0.006,
        r_mid=0.252, w_base=0.036, tip_r=0.012, thick_ratio=0.38, prefix="ODG_StraightBang",
    ))

    # 3. Pass 2: Seamless tapered back-hair nape shell blending flush inside scalp cap (ZERO mid-back horizontal crease!)
    parts.append(ch.build_contoured_cloth_panel(
        "ODG_BackNapeShell", m_hair,
        [
            (0.208, STANDALONE_HEAD_Z + 0.088),
            (0.244, STANDALONE_HEAD_Z - 0.015),
            (0.236, STANDALONE_HEAD_Z - 0.115),
            (0.196, STANDALONE_HEAD_Z - 0.176),
        ],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.952,
        r_inner_pad=-0.014, thickness=0.022, n_arc=28, hem_round_deg=12.0,
    ))
    # Subtle gathered hairline locks sweeping smoothly up the back toward BOTH high odango buns
    for bi in range(6):
        u = (bi / 5.0) * 2.0 - 1.0
        a = math.radians(u * 72.0)
        sx, cy = math.sin(a), math.cos(a)
        bsgn = 1.0 if u >= 0 else -1.0
        parts.append(shair.build_ribbon_tube(
            f"ODG_GatheredBackStrand_{bi}", m_hair,
            [
                (sx * 0.214, cy * 0.210, STANDALONE_HEAD_Z - 0.132),
                (sx * 0.236, cy * 0.228, STANDALONE_HEAD_Z + 0.018),
                (bsgn * 0.188, 0.068, STANDALONE_HEAD_Z + 0.195),
            ],
            [0.028, 0.032, 0.030], [0.012, 0.014, 0.014], n_seg=10,
        ))

    # 4. WISPY SIDE-FRAMING TEMPLE CURLS + CUTE HIGH TWIN ODANGO FESTIVAL BUNS + SAKURA KANZASHI HAIRPINS & SWAYING TASSELS!
    for sgn in (-1.0, 1.0):
        # Wispy S-curved side-framing temple curls (clearing cheeks & eyes with playful inward curl tip!)
        parts.append(shair.build_ribbon_tube(
            f"ODG_TempleCurlMain_{sgn}", m_hair,
            [
                (sgn * 0.212, -0.078, STANDALONE_HEAD_Z + 0.125),
                (sgn * 0.260, -0.074, STANDALONE_HEAD_Z + 0.025),
                (sgn * 0.264, -0.056, STANDALONE_HEAD_Z - 0.065),
                (sgn * 0.236, -0.066, STANDALONE_HEAD_Z - 0.140),
                (sgn * 0.206, -0.088, STANDALONE_HEAD_Z - 0.172),
            ],
            [0.026, 0.030, 0.026, 0.018, 0.008], [0.015, 0.018, 0.016, 0.012, 0.007], n_seg=10,
        ))
        parts.append(shair.build_ribbon_tube(
            f"ODG_TempleCurlWisp_{sgn}", m_hair,
            [
                (sgn * 0.222, -0.020, STANDALONE_HEAD_Z + 0.095),
                (sgn * 0.268, -0.018, STANDALONE_HEAD_Z - 0.015),
                (sgn * 0.250, -0.010, STANDALONE_HEAD_Z - 0.115),
            ],
            [0.022, 0.024, 0.009], [0.013, 0.014, 0.007], n_seg=8,
        ))

        # High Twin Ghibli Odango Festival Bun centered cleanly at (sgn*0.194, +0.028, HEAD_Z + 0.226)!
        bun_c = Vector((sgn * 0.194, 0.028, STANDALONE_HEAD_Z + 0.226))
        # Plump core bun sphere + 3 swirled hair-coil bands wrapping the bun for lush sculpted volume!
        parts.append(gcw.add_prim(
            "sphere", f"ODG_BunCore_{sgn}", m_hair,
            loc=bun_c, rot_deg=(0, sgn * 36, 0),
            scale=(0.114, 0.106, 0.108), segments=20, ring_count=14,
        ))
        for ci, (cr, cz_o, c_tilt) in enumerate([(0.092, -0.038, 12), (0.102, 0.006, -10), (0.074, 0.056, 14)]):
            ax = Vector((sgn * 0.62, 0.12, 0.78)).normalized()
            q_ax = ax.to_track_quat("Z", "Y").to_euler()
            parts.append(gcw.add_prim(
                "torus", f"ODG_BunCoil_{sgn}_{ci}", m_hair,
                loc=bun_c + ax * cz_o,
                rot_deg=(math.degrees(q_ax.x) + c_tilt, math.degrees(q_ax.y), math.degrees(q_ax.z)),
                major_radius=cr, minor_radius=0.026, major_segments=20, minor_segments=8,
            ))

        # Cute playful twin short fluttering hair ribbons peeking out beneath the odango bun!
        parts.append(shair.build_ribbon_tube(
            f"ODG_BunTail_{sgn}", m_hair,
            [
                bun_c + Vector((sgn * 0.042, 0.048, -0.052)),
                bun_c + Vector((sgn * 0.108, 0.072, -0.145)),
                bun_c + Vector((sgn * 0.132, 0.068, -0.235)),
            ],
            [0.036, 0.040, 0.012], [0.024, 0.026, 0.009], n_seg=10,
        ))

        # Decorative Sakura-Pink Bun Base Band ("HairAcc_FestivalKanzashi") + Gold Trim Band ("HairAcc_FestivalTassel")!
        bun_dir = Vector((sgn * 0.64, 0.10, 0.76)).normalized()
        q_bun = bun_dir.to_track_quat("Z", "Y").to_euler()
        base_p = bun_c - bun_dir * 0.074
        parts.append(gcw.add_prim(
            "torus", f"ODG_BunBandSakura_{sgn}", m_kanzashi,
            loc=base_p, rot_deg=(math.degrees(q_bun.x), math.degrees(q_bun.y), math.degrees(q_bun.z)),
            major_radius=0.094, minor_radius=0.022, major_segments=22, minor_segments=8,
        ))
        parts.append(gcw.add_prim(
            "torus", f"ODG_BunBandGold_{sgn}", m_tassel,
            loc=base_p + bun_dir * 0.018, rot_deg=(math.degrees(q_bun.x), math.degrees(q_bun.y), math.degrees(q_bun.z)),
            major_radius=0.098, minor_radius=0.0095, major_segments=22, minor_segments=8,
        ))

        # Slender Golden Kanzashi Hairpin Rod piercing jauntily through each odango bun!
        pin_p0 = bun_c + Vector((-sgn * 0.095, 0.010, -0.055))
        pin_p1 = bun_c + Vector((sgn * 0.132, -0.032, 0.092))
        parts.append(_add_strut(f"ODG_KanzashiRod_{sgn}", m_tassel, pin_p0, pin_p1, radius=0.009, r_top=0.007, vertices=8))
        parts.append(gcw.add_prim("sphere", f"ODG_KanzashiTipBall_{sgn}", m_kanzashi, loc=pin_p1, radius=0.018, segments=10, ring_count=6))

        # Prominent 5-PETAL SAKURA KANZASHI FLOWER HAIRPIN perched proudly at front-outer side of EACH bun (visible Front, 3/4 & Back!)
        fl_c = bun_c + Vector((sgn * 0.088, -0.078, -0.018))
        _add_sakura_blossom(parts, f"ODG_KanzashiMainSakura_{sgn}", m_kanzashi, m_tassel, fl_c, rot_deg=(18, sgn * -16, sgn * -34), radius=0.062, thick=0.016)
        # Smaller secondary sakura blossom tucked beside main flower for rich kanzashi bouquet!
        fl_s = bun_c + Vector((sgn * 0.118, -0.012, 0.026))
        _add_sakura_blossom(parts, f"ODG_KanzashiMiniSakura_{sgn}", m_kanzashi, m_tassel, fl_s, rot_deg=(10, sgn * -24, sgn * -66), radius=0.042, thick=0.013)

        # DAINTY SWAYING GOLDEN-RED KANZASHI TASSELS dangling cleanly from each sakura kanzashi flower!
        tas_top = fl_c + Vector((sgn * 0.026, -0.006, -0.036))
        tas_pts = [
            tas_top,
            tas_top + Vector((sgn * 0.028, -0.004, -0.072)),
            tas_top + Vector((sgn * 0.046, 0.004, -0.145)),
        ]
        parts.append(ch.build_loft_tube(f"ODG_TasselCord_{sgn}", m_tassel, tas_pts, [0.0085, 0.0075, 0.0075], n_seg=8))
        # Dangling sakura bead + flared golden bell tassel + sakura pearl tip!
        parts.append(gcw.add_prim("sphere", f"ODG_TasselBeadHi_{sgn}", m_kanzashi, loc=tas_pts[1], radius=0.017, segments=10, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"ODG_TasselBellCap_{sgn}", m_tassel, loc=tas_pts[2] + Vector((0, 0, 0.016)), radius=0.018, segments=10, ring_count=6))
        parts.append(gcw.add_prim("cone", f"ODG_TasselSkirt_{sgn}", m_tassel, loc=tas_pts[2] + Vector((sgn * 0.006, 0.0, -0.032)), rot_deg=(0, sgn * 10, 0), radius1=0.028, radius2=0.012, depth=0.076, vertices=12))
        parts.append(gcw.add_prim("torus", f"ODG_TasselTie_{sgn}", m_kanzashi, loc=tas_pts[2] + Vector((sgn * 0.002, 0.0, -0.002)), rot_deg=(0, sgn * 10, 0), major_radius=0.018, minor_radius=0.0065, major_segments=14, minor_segments=6))

    return shair.export_standalone_hair_glb(
        parts, "hero_hair_festival_odango_buns.glb",
        "HeroHair_FestivalOdangoBuns", "HeroHair_FestivalOdangoBuns_AO",
    )


# ===========================================================================
# 6. assets/models/custom/acc_back_festival_taiko_halo.glb — 33rd Hero Back Accessory
#    Follows spine_03 "halo" attachment conventions (centered symmetrically at X=0, Z=0, Y=+0.075!)
#    Style: Spirited-Away Festival Drum Halo — graceful golden-arc halo holding
#           5 miniature vermilion-and-cream taiko drums w/ black tomoe crests,
#           braided white shimenawa rope knots & pink sakura blossoms!
#    Materials: TaikoHalo_* ONLY (100% untinted!)
# ===========================================================================
def _add_mini_taiko_drum(parts, prefix, vermilion_mat, cream_mat, tomoe_mat, gold_mat, loc, rot_deg=(0, 0, 0), radius=0.078, depth=0.064):
    """Sculpted Spirited-Away miniature taiko drum facing both +Y (back) and -Y (front) with crisp black triple-tomoe crests!"""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)

    # Plump curved barrel vermilion drum shell along local Y axis!
    barrel_prof = [
        (radius * 0.90, -depth * 0.50),
        (radius * 1.00, -depth * 0.24),
        (radius * 1.04, 0.00),
        (radius * 1.00, depth * 0.24),
        (radius * 0.90, depth * 0.50),
    ]
    barrel = ch.build_lathe_shell(f"{prefix}_Barrel", vermilion_mat, barrel_prof, n_seg=22, cap_bot=True, cap_top=True)
    # Lathe builds around Z -> rotate +90 X so drum faces along +-Y!
    m_rot_y = Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix()
    for v in barrel.data.vertices:
        v.co = ctr + rmat @ (m_rot_y @ v.co)
    barrel.data.update()
    parts.append(barrel)

    # Taut Cream Parchment Drumheads + Gold Tack Rings (Byo) + Crisp Black Triple-Tomoe Crests on BOTH faces!
    for face_sgn, ftag in ((1.0, "Back"), (-1.0, "Front")):
        fy = face_sgn * (depth * 0.50)
        p_head = ctr + rmat @ Vector((0.0, fy, 0.0))
        q_head = (rmat @ Euler((math.radians(90.0), 0.0, 0.0), "XYZ").to_matrix()).to_euler()
        q_deg = (math.degrees(q_head.x), math.degrees(q_head.y), math.degrees(q_head.z))
        parts.append(gcw.add_prim("cyl", f"{prefix}_Head_{ftag}", cream_mat, loc=p_head, rot_deg=q_deg, radius=radius * 0.87, depth=0.012, vertices=22))
        parts.append(gcw.add_prim("torus", f"{prefix}_GoldRim_{ftag}", gold_mat, loc=ctr + rmat @ Vector((0.0, face_sgn * depth * 0.44, 0.0)), rot_deg=q_deg, major_radius=radius * 0.92, minor_radius=0.0085, major_segments=20, minor_segments=6))
        # 8 Tiny Golden Brass Drum Tacks (Byo) ringing drum barrel edge!
        for ti in range(8):
            ta = ti * math.tau / 8.0
            p_tk = ctr + rmat @ Vector((math.cos(ta) * radius * 0.99, face_sgn * depth * 0.30, math.sin(ta) * radius * 0.99))
            parts.append(gcw.add_prim("sphere", f"{prefix}_Tack_{ftag}_{ti}", gold_mat, loc=p_tk, radius=0.0072, segments=6, ring_count=4))
        # Crisp Sculpted Black Mitsudomoe (3 swirling comma crests) proud of drumhead!
        ty = face_sgn * (depth * 0.50 + 0.007)
        for ci in range(3):
            ca = math.radians(90.0 + ci * 120.0)
            # Comma round head
            hx = math.cos(ca) * radius * 0.34
            hz = math.sin(ca) * radius * 0.34
            parts.append(gcw.add_prim("sphere", f"{prefix}_TomoeHead_{ftag}_{ci}", tomoe_mat, loc=ctr + rmat @ Vector((hx, ty, hz)), scale=(radius * 0.21, 0.0065, radius * 0.21), segments=10, ring_count=6))
            # Sweeping curved comma tail curving clockwise into outer ring!
            t_pts = []
            for k in range(5):
                tk = k / 4.0
                ang_k = ca - tk * 1.15
                rk = radius * (0.34 + 0.20 * math.sin(tk * math.pi * 0.72))
                t_pts.append(ctr + rmat @ Vector((math.cos(ang_k) * rk, ty, math.sin(ang_k) * rk)))
            parts.append(ch.build_loft_tube(f"{prefix}_TomoeTail_{ftag}_{ci}", tomoe_mat, t_pts, [radius * 0.14, radius * 0.11, radius * 0.08, radius * 0.05, radius * 0.025], n_seg=6))


def build_acc_back_festival_taiko_halo():
    gcw.clear_scene()
    gold = _gmat(
        "TaikoHalo_GoldArc", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.75, coat=0.26,
        emission_srgb=(1.00, 0.80, 0.24), emission_strength=0.35,
    )
    vermilion = _gmat("TaikoHalo_VermilionDrum", (0.86, 0.11, 0.11), roughness=0.28, coat=0.42)
    cream = _gmat("TaikoHalo_DrumCream", (0.99, 0.95, 0.85), roughness=0.56)
    tomoe_blk = _gmat("TaikoHalo_TomoeBlack", (0.08, 0.08, 0.10), roughness=0.34, coat=0.20)
    shimenawa = _gmat("TaikoHalo_ShimenawaRope", (0.98, 0.97, 0.94), roughness=0.72)
    sakura = _gmat("TaikoHalo_SakuraBlossom", (0.99, 0.52, 0.70), roughness=0.36, coat=0.14)
    gold_glow = _gmat(
        "TaikoHalo_SakuraGoldGlow", (1.00, 0.90, 0.44), roughness=0.12, coat=0.45,
        emission_srgb=(1.00, 0.84, 0.30), emission_strength=1.90,
    )

    parts = []
    hy = 0.082  # Pass 2: Crisp floating plane behind shoulders & hair (w/ socket -0.240 -> >=4.5cm clearance behind hair & odango buns!)
    r_arc = 0.372  # Slightly wider ceremonial arc so ALL 5 drums frame cleanly around head & shoulders!

    # 1. GRACEFUL GOLDEN-ARC HALO (280-deg ceremonial festival golden ring + delicate inner filigree arc!)
    arc_pts = []
    inner_pts = []
    for k in range(31):
        # Sweeps cleanly from -140 deg (lower-left) over 0 deg (12 o'clock top) to +140 deg (lower-right)!
        ang = math.radians(-140.0 + 280.0 * k / 30.0)
        arc_pts.append((math.sin(ang) * r_arc, hy, math.cos(ang) * r_arc))
        inner_pts.append((math.sin(ang) * (r_arc - 0.056), hy - 0.008, math.cos(ang) * (r_arc - 0.056)))
    parts.append(ch.build_loft_tube("TaikoHalo_OuterGoldArc", gold, arc_pts, [0.022] * len(arc_pts), n_seg=12))
    parts.append(ch.build_loft_tube("TaikoHalo_InnerGoldArc", gold, inner_pts, [0.011] * len(inner_pts), n_seg=10))
    # Upturned golden cloud-scroll finials capping the two lower ends of the golden arc!
    for sgn in (-1.0, 1.0):
        ang_e = math.radians(sgn * 140.0)
        pe = (math.sin(ang_e) * r_arc, hy, math.cos(ang_e) * r_arc)
        parts.append(gcw.add_prim("sphere", f"TaikoHalo_ArcEndGem_{int(sgn)}", gold_glow, loc=pe, radius=0.032, segments=12, ring_count=8))
        parts.append(gcw.add_prim("torus", f"TaikoHalo_ArcEndRing_{int(sgn)}", gold, loc=pe, rot_deg=(90, 0, 0), major_radius=0.034, minor_radius=0.010, major_segments=14, minor_segments=6))

    # 2. BRAIDED WHITE SHIMENAWA ROPE TWISTING ALONG THE GOLDEN ARC + KNOTS & WHITE ZIGZAG SHIDE STREAMERS!
    for strand_i, phase in enumerate([0.0, math.pi]):
        rope_pts = []
        rope_rads = []
        for k in range(37):
            t = k / 36.0
            ang = math.radians(-128.0 + 256.0 * t)
            tw = phase + t * math.tau * 7.0
            r_tw = r_arc - 0.028 + math.cos(tw) * 0.016
            y_tw = hy + 0.018 + math.sin(tw) * 0.016
            rope_pts.append((math.sin(ang) * r_tw, y_tw, math.cos(ang) * r_tw))
            rope_rads.append(0.016 + 0.005 * math.sin(t * math.pi))
        parts.append(ch.build_loft_tube(f"TaikoHalo_ShimenawaStrand_{strand_i}", shimenawa, rope_pts, rope_rads, n_seg=8))

    # Prominent Ceremonial Shimenawa Rope Knots & Crisp Hanging White Paper Shide Streamers at lower arc shoulders!
    for sgn in (-1.0, 1.0):
        ka = math.radians(sgn * 124.0)
        kp = Vector((math.sin(ka) * (r_arc - 0.022), hy + 0.022, math.cos(ka) * (r_arc - 0.022)))
        parts.append(gcw.add_prim("sphere", f"TaikoHalo_ShimeKnot_{int(sgn)}", shimenawa, loc=kp, scale=(0.038, 0.032, 0.036), segments=12, ring_count=8))
        parts.append(gcw.add_prim("torus", f"TaikoHalo_ShimeGoldTie_{int(sgn)}", gold, loc=kp, rot_deg=(90, 0, sgn * 32), major_radius=0.034, minor_radius=0.009, major_segments=14, minor_segments=6))
        # Hanging braided rope tail + crisp zigzag white shide lightning paper charm!
        parts.append(ch.build_loft_tube(f"TaikoHalo_ShimeTail_{int(sgn)}", shimenawa, [
            kp, kp + Vector((sgn * 0.024, 0.010, -0.072)), kp + Vector((sgn * 0.034, 0.012, -0.145)),
        ], [0.020, 0.016, 0.008], n_seg=8))
        parts.append(gcw.add_prim("cube", f"TaikoHalo_ShideA_{int(sgn)}", shimenawa, loc=kp + Vector((sgn * -0.022, 0.006, -0.056)), rot_deg=(0, sgn * 18, 0), scale=(0.034, 0.008, 0.052)))
        parts.append(gcw.add_prim("cube", f"TaikoHalo_ShideB_{int(sgn)}", shimenawa, loc=kp + Vector((sgn * -0.010, 0.006, -0.104)), rot_deg=(0, sgn * -18, 0), scale=(0.030, 0.008, 0.048)))

    # 3. 5 MINIATURE VERMILION-AND-CREAM TAIKO DRUMS WITH BLACK TOMOE CRESTS ALONG THE GOLDEN ARC!
    #    Angles from 12 o'clock top: -102 deg, -52 deg, 0 deg (top center!), +52 deg, +102 deg!
    drum_angles = [-102.0, -52.0, 0.0, 52.0, 102.0]
    for di, ddeg in enumerate(drum_angles):
        dar = math.radians(ddeg)
        d_rad = 0.082 if di == 2 else 0.072
        d_pos = (math.sin(dar) * r_arc, hy + 0.008, math.cos(dar) * r_arc)
        # Tiny golden radial bracket clasping drum to inner golden halo arc!
        p_in = (math.sin(dar) * (r_arc - 0.062), hy - 0.004, math.cos(dar) * (r_arc - 0.062))
        parts.append(_add_strut(f"TaikoHalo_DrumMount_{di}", gold, p_in, d_pos, radius=0.014, vertices=8))
        _add_mini_taiko_drum(
            parts, f"TaikoHalo_Drum_{di}", vermilion, cream, tomoe_blk, gold,
            d_pos, rot_deg=(0.0, ddeg * 0.35, 0.0), radius=d_rad, depth=0.062,
        )

    # 4. 6 LUMINOUS PINK SAKURA BLOSSOMS & GOLDEN GLOW PEARLS nestled gracefully between all 5 taiko drums!
    blossom_angles = [-126.0, -77.0, -26.0, 26.0, 77.0, 126.0]
    for bi, bdeg in enumerate(blossom_angles):
        bar = math.radians(bdeg)
        b_rad = r_arc - 0.012
        bp_back = (math.sin(bar) * b_rad, hy + 0.036, math.cos(bar) * b_rad)
        bp_front = (math.sin(bar) * b_rad, hy - 0.026, math.cos(bar) * b_rad)
        # Sakura flowers bloom brightly toward back (+Y) AND softly toward front (-Y) so 3/4 front looks festive too!
        _add_sakura_blossom(parts, f"TaikoHalo_SakuraBack_{bi}", sakura, gold_glow, bp_back, rot_deg=(0, 0, 180.0), radius=0.048, thick=0.012)
        _add_sakura_blossom(parts, f"TaikoHalo_SakuraFront_{bi}", sakura, gold_glow, bp_front, rot_deg=(0, 0, 0.0), radius=0.036, thick=0.010)

    # Subtle glowing floating golden festival pearl orb hovering just above the central top taiko drum!
    parts.append(gcw.add_prim("sphere", "TaikoHalo_CrownOrb", gold_glow, loc=(0.0, hy + 0.008, r_arc + 0.118), radius=0.026, segments=12, ring_count=8))

    gcw.export_static_glb(
        parts, "acc_back_festival_taiko_halo.glb", "AccFestivalTaikoHalo_AO", 512, 0.28,
        mul_ao=False, join_all=True, skip_mat_keywords=("glow",),
    )


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_taiyaki_festival.glb — 18th Plush Chicken Costume
#    Chiikawa-plush Golden Taiyaki Hood & Crimson Festival Happi Coat:
#      - Adorable baked-gold crispy fish-shaped Taiyaki plush hood w/ cute tail
#        fin crest on top, waffle scales & tiny happy fish eyes — 100% swallowing
#        the entire 3-lobe red comb (0% comb poke-through!)
#      - Bright vermilion festival happi jacket patterned w/ white wave trims,
#        braided golden rope belt & cute tri-color dango skewer charm on the hip!
#    Materials: TaiyakiFest_* ONLY (100% untinted!)
# ===========================================================================
def _build_chicken_happi_shell(name, mat_happi, z_min=0.245, z_max=1.095, dr_fn=None, segs=72, rings=46, solid_thick=0.024):
    """Cozy rounded festival happi coat shell hugging chicken_royal.glb with clean face, wing & rear tail cutouts."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_happi)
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


def build_chicken_outfit_taiyaki_festival():
    gcw.clear_scene()
    taiyaki_gold = _gmat("TaiyakiFest_GoldenCrust", (0.90, 0.55, 0.16), roughness=0.68, spec=0.22)
    taiyaki_toast = _gmat("TaiyakiFest_ToastedEdge", (0.58, 0.28, 0.08), roughness=0.66)
    crimson_happi = _gmat("TaiyakiFest_CrimsonHappi", (0.84, 0.11, 0.13), roughness=0.54)
    white_trim = _gmat("TaiyakiFest_WhiteWaveTrim", (0.99, 0.97, 0.92), roughness=0.64)
    gold_rope = _gmat("TaiyakiFest_GoldRope", (0.98, 0.79, 0.22), roughness=0.34, metallic=0.48, coat=0.14)
    fish_eye = _gmat("TaiyakiFest_FishEye", (0.14, 0.10, 0.08), roughness=0.22, coat=0.45)
    eye_spark = _gmat("TaiyakiFest_EyeSpark", (1.0, 1.0, 1.0), roughness=0.06, emission_srgb=(1.0, 1.0, 1.0), emission_strength=0.95)
    cheek_blush = _gmat("TaiyakiFest_DangoPink", (0.99, 0.60, 0.74), roughness=0.48, coat=0.12)
    dango_matcha = _gmat("TaiyakiFest_DangoMatcha", (0.46, 0.82, 0.40), roughness=0.48, coat=0.12)
    skewer_wood = _gmat("TaiyakiFest_BambooSkewer", (0.82, 0.66, 0.36), roughness=0.62)

    parts = []

    # 1. BRIGHT VERMILION FESTIVAL HAPPI JACKET SHELL (with clean face, wing & rear tail cutouts!)
    def dr_happi(v, _ang):
        return 0.042 + 0.025 * math.sin(v * math.pi)

    parts.append(_build_chicken_happi_shell(
        "TaiyakiHappiShell", crimson_happi, z_min=0.245, z_max=1.095,
        dr_fn=dr_happi, segs=72, rings=46, solid_thick=0.024,
    ))
    # Baked-gold toasted crispy Taiyaki mouth-lip collar framing the chicken's adorable face window!
    parts.append(cfo.build_face_window_collar("TaiyakiMouthLip", taiyaki_gold, radius=0.046, z_min=0.245, z_max=1.095, dr_fn=dr_happi))

    # Crisp White Festival Happi Lapel Panels framing front chest V-opening!
    for sgn in (-1.0, 1.0):
        lap_pts = [
            cfo.chicken_egg_pt(0.415, -math.pi * 0.5 + sgn * 0.34, dr=0.084),
            cfo.chicken_egg_pt(0.320, -math.pi * 0.5 + sgn * 0.16, dr=0.088),
            cfo.chicken_egg_pt(0.180, -math.pi * 0.5 + sgn * 0.08, dr=0.082),
        ]
        parts.append(gcw.build_loft_tube(f"TaiyakiHappiLapel_{int(sgn)}", white_trim, lap_pts, [0.036, 0.038, 0.034], n_seg=10, aspect_y=0.55))

    # WHITE WAVE TRIMS (Seigaiha Wave Scallops) ringing the entire lower hem of the crimson happi coat!
    parts.append(cfo.build_body_ring_torus("TaiyakiHappiBotHem", white_trim, z_center=0.256, rad_tube=0.036, dr=0.052, n_u=52))
    n_waves = 18
    for wi in range(n_waves):
        wa = (wi / float(n_waves)) * math.tau
        pw = cfo.chicken_egg_pt(0.185, wa, dr=0.082)
        parts.append(gcw.add_prim(
            "sphere", f"TaiyakiWaveCrest_{wi}", white_trim,
            loc=pw, rot_deg=(0, 0, math.degrees(wa + math.pi * 0.5)),
            scale=(0.058, 0.024, 0.044), segments=10, ring_count=6,
        ))
        # Secondary smaller wave-peak ripple above!
        pw2 = cfo.chicken_egg_pt(0.240, wa + math.pi / n_waves, dr=0.082)
        parts.append(gcw.add_prim(
            "sphere", f"TaiyakiWaveCrestHi_{wi}", white_trim,
            loc=pw2, rot_deg=(0, 0, math.degrees(wa + math.pi / n_waves + math.pi * 0.5)),
            scale=(0.042, 0.020, 0.030), segments=8, ring_count=6,
        ))

    # Crisp White Wing Cuffs & Rear Tail Cuff framing chicken's wings & fluffy tail cleanly!
    parts.extend(cfo.build_wing_cuffs("TaiyakiWingCuff", white_trim, radius=0.042, dr_side=0.050))
    tail_cuff_pts = [Vector((math.cos(ti * math.tau / 20.0) * 0.168, 0.390, 0.440 + math.sin(ti * math.tau / 20.0) * 0.134)) for ti in range(20)]
    parts.append(gcw.build_loft_rings(
        "TaiyakiTailCuff", white_trim,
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

    # BRAIDED GOLDEN ROPE BELT circling waist (Z = 0.445) + Chunky Front Rope Knot & Hanging Golden Tassels!
    parts.append(cfo.build_body_ring_torus("TaiyakiGoldBeltA", gold_rope, z_center=0.452, rad_tube=0.032, dr=0.078, n_u=48))
    parts.append(cfo.build_body_ring_torus("TaiyakiGoldBeltB", gold_rope, z_center=0.422, rad_tube=0.026, dr=0.078, n_u=48))
    p_knot = cfo.chicken_egg_pt(0.300, -math.pi * 0.5, dr=0.102)
    parts.extend([
        gcw.add_prim("sphere", "TaiyakiRopeKnot", gold_rope, loc=p_knot, scale=(0.046, 0.036, 0.042), segments=12, ring_count=8),
        gcw.build_loft_tube("TaiyakiRopeTailL", gold_rope, [p_knot + Vector((-0.022, -0.008, -0.015)), p_knot + Vector((-0.058, -0.016, -0.105))], [0.020, 0.014], n_seg=8),
        gcw.build_loft_tube("TaiyakiRopeTailR", gold_rope, [p_knot + Vector((0.022, -0.008, -0.015)), p_knot + Vector((0.058, -0.016, -0.105))], [0.020, 0.014], n_seg=8),
        gcw.add_prim("sphere", "TaiyakiRopePomL", white_trim, loc=p_knot + Vector((-0.064, -0.018, -0.122)), radius=0.024, segments=10, ring_count=6),
        gcw.add_prim("sphere", "TaiyakiRopePomR", white_trim, loc=p_knot + Vector((0.064, -0.018, -0.122)), radius=0.024, segments=10, ring_count=6),
    ])

    # Bold White Japanese Festival Circle Crest (Kamon) on Back of Crimson Happi Coat!
    p_back = cfo.chicken_egg_pt(0.560, math.pi * 0.5, dr=0.088)
    parts.append(gcw.add_prim("torus", "TaiyakiBackCrestRing", white_trim, loc=p_back, rot_deg=(76, 0, 0), major_radius=0.108, minor_radius=0.018, major_segments=22, minor_segments=8))
    parts.append(gcw.add_prim("sphere", "TaiyakiBackCrestGold", gold_rope, loc=p_back + Vector((0, 0.008, 0)), scale=(0.054, 0.016, 0.054), segments=14, ring_count=8))

    # CUTE TRI-COLOR HANAMI DANGO SKEWER CHARM tucked jauntily on the Right Hip (+X, front-side)!
    p_hip = cfo.chicken_egg_pt(0.320, -math.pi * 0.20, dr=0.102)
    sk_dir = Vector((0.46, -0.28, 0.84)).normalized()
    parts.append(_add_strut("TaiyakiHipSkewer", skewer_wood, p_hip - sk_dir * 0.14, p_hip + sk_dir * 0.17, radius=0.012, vertices=8))
    for di, dmat in enumerate([dango_matcha, white_trim, cheek_blush]):
        dp = p_hip + sk_dir * (-0.045 + di * 0.082)
        parts.append(gcw.add_prim("sphere", f"TaiyakiHipDango_{di}", dmat, loc=dp, scale=(0.048, 0.048, 0.045), segments=14, ring_count=10))

    # 2. ADORABLE BAKED-GOLD CRISPY FISH-SHAPED TAIYAKI PLUSH HOOD (Z = 0.96..1.368 -> 100% SWALLOWS 3-LOBE RED COMB!)
    hood_prof = [
        (0.296, 0.965),
        (0.294, 1.025),
        (0.288, 1.088),
        (0.278, 1.148),
        (0.258, 1.206),
        (0.228, 1.260),
        (0.184, 1.308),
        (0.124, 1.344),
        (0.058, 1.364),
        (0.010, 1.372),
    ]
    hood_dome = ch.build_lathe_shell("TaiyakiHoodDome", taiyaki_gold, hood_prof, n_seg=36, scale_y=0.98)
    for v in hood_dome.data.vertices:
        v.co.y -= 0.008
    hood_dome.data.update()
    parts.append(hood_dome)
    # Toasted crispy Taiyaki waffle pastry edge-seam ridge wrapping smoothly around the hood collar & crown!
    parts.append(cfo.build_body_ring_torus("TaiyakiHoodCollarSeam", taiyaki_toast, z_center=0.985, rad_tube=0.032, dr=0.054, n_u=44))

    # Pass 2: Authentic Embossed Taiyaki Overlapping Crescent Fish Scales (sleek pastry texture, replaces open ring loops!)
    for row_i, (rz_w, rr_w, n_sc, a_off) in enumerate([(1.09, 0.288, 12, 0.0), (1.18, 0.268, 10, 14.0), (1.27, 0.214, 8, 0.0)]):
        for si in range(n_sc):
            ang_w = math.radians(-155.0 + 310.0 * si / max(1, n_sc - 1) + a_off)
            if rz_w < 1.24 and abs(ang_w) < math.radians(52.0):
                continue
            wx = math.sin(ang_w) * rr_w
            wy = -math.cos(ang_w) * rr_w * 0.98 - 0.008
            parts.append(gcw.add_prim(
                "sphere", f"TaiyakiScale_{row_i}_{si}", taiyaki_toast,
                loc=(wx, wy, rz_w), rot_deg=(0, 0, math.degrees(ang_w)),
                scale=(0.044, 0.015, 0.032), segments=10, ring_count=6,
            ))

    # Cute Little Crispy Pectoral Taiyaki Side Fins perched jauntily on BOTH sides of the Taiyaki hood!
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim(
            "sphere", f"TaiyakiSideFin_{int(sgn)}", taiyaki_toast,
            loc=(sgn * 0.294, -0.028, 1.155),
            rot_deg=(12, sgn * 36, sgn * -18),
            scale=(0.068, 0.044, 0.052), segments=14, ring_count=8,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"TaiyakiSideFinGold_{int(sgn)}", taiyaki_gold,
            loc=(sgn * 0.288, -0.032, 1.155),
            rot_deg=(12, sgn * 36, sgn * -18),
            scale=(0.054, 0.034, 0.040), segments=12, ring_count=8,
        ))

    # TINY HAPPY TAIYAKI FISH EYES + CUTE BLUSHING CHEEKS on the front hood brow (Z = 1.205, strictly proud of dome!)
    for sgn, stag in ((-1.0, "L"), (1.0, "R")):
        ex, ey, ez = sgn * 0.118, -0.242, 1.208
        parts.extend([
            gcw.add_prim("sphere", f"TaiyakiEye_{stag}", fish_eye, loc=(ex, ey, ez), scale=(0.034, 0.022, 0.034), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"TaiyakiEyeSpark_{stag}", eye_spark, loc=(ex - sgn * 0.010, ey - 0.018, ez + 0.012), radius=0.012, segments=8, ring_count=6),
            gcw.add_prim("sphere", f"TaiyakiBlush_{stag}", cheek_blush, loc=(sgn * 0.168, -0.206, 1.168), rot_deg=(0, 0, sgn * 34), scale=(0.032, 0.016, 0.020), segments=10, ring_count=6),
        ])
    # Cute sculpted crispy Taiyaki dorsal fin ridge running down upper back of hood!
    for di, (dy, dz, dsc) in enumerate([(0.125, 1.325, 0.048), (0.205, 1.245, 0.056), (0.254, 1.145, 0.050)]):
        parts.append(gcw.add_prim("sphere", f"TaiyakiDorsalFin_{di}", taiyaki_toast, loc=(0.0, dy, dz), rot_deg=(-22, 0, 0), scale=(0.026, dsc * 1.15, dsc), segments=12, ring_count=8))

    # Pass 2: UNMISTAKABLE BROAD FANNED CRISPY TAIYAKI FISH TAIL FIN CREST ON TOP (Z = 1.35..1.55, zero bunny-ear silhouette!)
    # Sculpted triangular fanned caudal fish-tail blade w/ soft central V-notch & 5 crispy toasted fin-ray ribs!
    tail_mesh = bpy.data.meshes.new("TaiyakiCaudalTail_Mesh")
    tail_obj = bpy.data.objects.new("TaiyakiCaudalTail", tail_mesh)
    gcw.link_obj(tail_obj)
    bm = bmesh.new()
    # Profile of broad fanned Taiyaki fish tail in XZ plane extruded thick in Y
    t_outline = [
        (-0.072, 1.355),
        (-0.145, 1.445),
        (-0.195, 1.535),
        (-0.125, 1.555),
        (-0.045, 1.505),
        (0.000, 1.472),   # Crisp V-notch center of fish tail!
        (0.045, 1.505),
        (0.125, 1.555),
        (0.195, 1.535),
        (0.145, 1.445),
        (0.072, 1.355),
    ]
    y_f = -0.024
    y_b = 0.068
    v_f = [bm.verts.new((px, y_f + 0.012 * abs(px / 0.195), pz)) for px, pz in t_outline]
    v_b = [bm.verts.new((px, y_b - 0.012 * abs(px / 0.195), pz)) for px, pz in t_outline]
    bm.faces.new(v_f)
    bm.faces.new(list(reversed(v_b)))
    n_to = len(t_outline)
    for i in range(n_to):
        ni = (i + 1) % n_to
        bm.faces.new((v_f[i], v_b[i], v_b[ni], v_f[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(tail_mesh)
    bm.free()
    tail_obj.data.materials.append(taiyaki_gold)
    bev = tail_obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.016
    bev.segments = 2
    _apply_mods(tail_obj)
    gcw.set_smooth(tail_obj)
    parts.append(tail_obj)
    # Toasted waffle base seam & 5 radiating crispy fish-tail fin-ray ribs on BOTH front & back of the Taiyaki tail!
    parts.append(gcw.add_prim("torus", "TaiyakiTailBaseRim", taiyaki_toast, loc=(0.0, 0.022, 1.364), rot_deg=(-8, 0, 0), major_radius=0.078, minor_radius=0.016, major_segments=18, minor_segments=8))
    for ri, (rx_t, rz_t) in enumerate([(-0.155, 1.525), (-0.095, 1.530), (0.0, 1.468), (0.095, 1.530), (0.155, 1.525)]):
        for y_side in (-0.012, 0.056):
            parts.append(_add_strut(f"TaiyakiTailRay_{ri}_{y_side:.2f}", taiyaki_toast, (rx_t * 0.25, y_side, 1.372), (rx_t, y_side, rz_t), radius=0.012, r_top=0.008, vertices=6))

    gcw.export_static_glb(
        parts, "chicken_outfit_taiyaki_festival.glb", "ChickenOutfitTaiyakiFestival_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("eyespark",),
    )


# ===========================================================================
# 8. assets/models/custom/mount_hair_sakura_festival_tassels.glb — 12th Pony Hairstyle
#    Modeled & audited OVERLAID on Horse_White.glb -> 0% ear/eye clipping!
#    Style: Soft silky parted festival forelock & billowing twin-wave pony mane
#           crowned w/ a braided sakura-pink & crimson-gold hachimaki festival
#           headband + tiny golden shrine bells & hanging festive tassels!
#    Materials: Hair (tintable!) + FestivalMane_* (untinted headband, bells & tassels!)
# ===========================================================================
def _add_shrine_bell(parts, prefix, gold_mat, cord_mat, loc, radius=0.092):
    """Tiny gleaming Japanese golden shrine bell (suzu) w/ horizontal belly belt & lower slit!"""
    cx, cy, cz = loc
    parts.append(gmounts.add_sphere(f"{prefix}_Orb", gold_mat, (cx, cy, cz), scale=(radius, radius, radius * 0.96), segs=16, rings=10, apply_loc=True))
    parts.append(gcw.add_prim("torus", f"{prefix}_Belt", gold_mat, loc=(cx, cy, cz), major_radius=radius * 0.98, minor_radius=radius * 0.16, major_segments=18, minor_segments=6))
    parts.append(gcw.add_prim("torus", f"{prefix}_TopLoop", cord_mat, loc=(cx, cy, cz + radius * 1.06), rot_deg=(90, 0, 0), major_radius=radius * 0.34, minor_radius=radius * 0.12, major_segments=12, minor_segments=6))


def build_mount_hair_sakura_festival_tassels():
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.28, 0.17, 0.15), roughness=0.42, coat=0.16)
    m_sakura = gmounts.make_mat("FestivalMane_SakuraCloth", (0.99, 0.56, 0.72), roughness=0.44, coat=0.14)
    m_crimson = gmounts.make_mat("FestivalMane_CrimsonCord", (0.88, 0.14, 0.18), roughness=0.38, coat=0.16)
    m_gold = gmounts.make_mat("FestivalMane_GoldBell", (0.98, 0.80, 0.22), roughness=0.18, metallic=0.78, coat=0.26)
    m_ivory = gmounts.make_mat("FestivalMane_IvoryPetal", (0.99, 0.96, 0.90), roughness=0.48, coat=0.12)

    parts = []

    # 1. Seamless Watertight 360-deg Cranial Hood (ear roots at (+-0.40, -1.24, 2.98) & unicorn horn dimple respected!)
    parts.append(gmounts.add_cranial_hair_shell(
        "FestMane_SkullCap",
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

    # 2. SOFT SILKY PARTED FESTIVAL FORELOCK curving gracefully ABOVE eyes (Z >= 2.80, eyes top at Z=2.72 -> 0% eye clipping!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        forelock_waves = [
            ((side * 0.04, -1.52, 3.16), (side * 0.18, -1.98, 3.00), (side * 0.31, -2.05, 2.86), (side * 0.42, -1.94, 2.80), 0.124),
            ((side * 0.10, -1.50, 3.14), (side * 0.32, -1.92, 2.98), (side * 0.49, -1.94, 2.83), (side * 0.59, -1.80, 2.77), 0.124),
            ((side * 0.17, -1.46, 3.10), (side * 0.46, -1.80, 2.94), (side * 0.62, -1.78, 2.78), (side * 0.70, -1.62, 2.69), 0.118),
            ((side * 0.24, -1.42, 3.04), (side * 0.57, -1.66, 2.88), (side * 0.71, -1.58, 2.70), (side * 0.76, -1.44, 2.55), 0.108),
        ]
        for bi, (p0, p1, p2, p3, rad) in enumerate(forelock_waves):
            parts.append(gmounts.add_path_loft(
                f"FestMane_Forelock_{tag}_{bi}", m_hair,
                [(p0, rad * 0.88, rad * 0.74), (p1, rad, rad * 0.84), (p2, rad * 0.92, rad * 0.78), (p3, rad * 0.40, rad * 0.34)],
                n_seg=12, closed_caps=True,
            ))

        # 3. Pass 2: SOFT SILKY BILLOWING TWIN-WAVE PONY MANE (blends seamlessly into cranial cap, zero sausage gaps, 0% ear clipping!)
        side_waves = [
            # Primary silky outer twin-wave cascade!
            [
                ((side * 0.64, -1.24, 2.82), 0.175, 0.165),
                ((side * 0.84, -1.16, 2.44), 0.215, 0.200),
                ((side * 0.78, -1.04, 2.08), 0.210, 0.195),
                ((side * 0.88, -0.92, 1.76), 0.180, 0.165),
                ((side * 0.80, -0.82, 1.48), 0.062, 0.056),
            ],
            # Overlapping silky mid-neck wave curtain!
            [
                ((side * 0.60, -1.00, 2.84), 0.195, 0.190),
                ((side * 0.76, -0.86, 2.38), 0.230, 0.215),
                ((side * 0.72, -0.74, 1.98), 0.215, 0.200),
                ((side * 0.78, -0.62, 1.56), 0.068, 0.062),
            ],
            # Rear-flank trailing silk wave merging smoothly into back mane!
            [
                ((side * 0.48, -0.76, 2.86), 0.195, 0.190),
                ((side * 0.60, -0.56, 2.38), 0.220, 0.210),
                ((side * 0.56, -0.40, 1.96), 0.200, 0.190),
                ((side * 0.58, -0.26, 1.56), 0.065, 0.060),
            ],
        ]
        for wi, wpts in enumerate(side_waves):
            parts.append(gmounts.add_path_loft(f"FestMane_TwinWave_{tag}_{wi}", m_hair, wpts, n_seg=14, closed_caps=True))

    # 4. LUSH BILLOWING BACK-NECK CREST MANE riding proudly OUTSIDE Horse_White's neck crest (+Y offset)!
    parts.append(gmounts.add_path_loft("FestMane_BackCrestMain", m_hair, [
        ((0.0, -0.64, 2.94), 0.23, 0.19),
        ((0.0, -0.32, 2.60), 0.26, 0.22),
        ((0.0, -0.10, 2.22), 0.25, 0.21),
        ((0.0, 0.06, 1.84), 0.20, 0.17),
        ((0.0, 0.16, 1.52), 0.08, 0.07),
    ], n_seg=14, closed_caps=True))
    for sgn in (-1.0, 1.0):
        parts.append(gmounts.add_path_loft(f"FestMane_BackTwinWave_{int(sgn)}", m_hair, [
            ((sgn * 0.16, -0.56, 2.86), 0.17, 0.15),
            ((sgn * 0.28, -0.26, 2.48), 0.19, 0.16),
            ((sgn * 0.22, -0.06, 2.08), 0.18, 0.15),
            ((sgn * 0.30, 0.12, 1.72), 0.14, 0.12),
            ((sgn * 0.22, 0.20, 1.48), 0.055, 0.050),
        ], n_seg=12, closed_caps=True))

    # 5. BRAIDED SAKURA-PINK & CRIMSON-GOLD HACHIMAKI FESTIVAL HEADBAND!
    #    Arcs gracefully across brow JUST ABOVE forelock (Z = 3.04..3.18, Y = -2.04..-1.32)
    #    sweeping cleanly AROUND & BELOW the ear roots (+-0.40, -1.24, 2.98) -> 0% ear clipping!
    hachi_base = []
    n_hb = 25
    for k in range(n_hb):
        u = (k / float(n_hb - 1)) * 2.0 - 1.0  # -1..+1 (Right temple -> Center brow -> Left temple)
        ang = u * math.radians(102.0)
        # Elliptic path hugging forehead proudly outside forelock & tucking neatly beneath ears at temples!
        hx = math.sin(ang) * 0.76
        hy = -1.28 - math.cos(ang) * 0.79
        hz = 3.12 - 0.30 * (u * u)
        hachi_base.append(Vector((hx, hy, hz)))

    # 3 Intertwined Braided Hachimaki Strands (Sakura-Pink + Crimson + Shimmering Gold)!
    strand_specs = [
        ("Sakura", m_sakura, 0.0, 0.056),
        ("Crimson", m_crimson, math.tau / 3.0, 0.048),
        ("Gold", m_gold, 2.0 * math.tau / 3.0, 0.036),
    ]
    for sname, smat, sphase, srad in strand_specs:
        s_pts = []
        for k, bp in enumerate(hachi_base):
            t = k / float(n_hb - 1)
            tang = (hachi_base[min(n_hb - 1, k + 1)] - hachi_base[max(0, k - 1)]).normalized()
            up_v = Vector((0, 0, 1))
            n_out = tang.cross(up_v)
            if n_out.length < 1e-4:
                n_out = Vector((0, -1, 0))
            else:
                n_out.normalize()
            # Ensure outward radial normal points forward (-Y) at brow
            if n_out.y > 0 and bp.y < -1.5:
                n_out = -n_out
            b_up = n_out.cross(tang).normalized()
            tw = sphase + t * math.tau * 5.5
            off = n_out * (math.cos(tw) * 0.040) + b_up * (math.sin(tw) * 0.040)
            s_pts.append((tuple(bp + off), srad, srad * 0.92))
        parts.append(gmounts.add_path_loft(f"FestMane_Hachimaki_{sname}", smat, s_pts, n_seg=10, closed_caps=True))

    # Central Forehead Sakura Blossom Crest + Dangling TINY GOLDEN SHRINE BELL right above center part!
    _add_sakura_blossom(parts, "FestMane_BrowSakura", m_sakura, m_gold, (0.0, -2.14, 3.14), rot_deg=(-14, 0, 0), radius=0.145, thick=0.036)
    _add_shrine_bell(parts, "FestMane_BrowBell", m_gold, m_crimson, (0.0, -2.15, 2.98), radius=0.072)

    # 6. TWIN FESTIVE TEMPLE KNOTS + TINY GOLDEN SHRINE BELLS + HANGING FESTIVE TASSELS BELOW BOTH EARS!
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        kx, ky, kz = side * 0.76, -1.24, 2.80
        # Braided Sakura-and-Crimson Hachimaki Temple Knot Bow!
        parts.extend([
            gmounts.add_sphere(f"FestMane_KnotCenter_{tag}", m_gold, (kx + side * 0.04, ky, kz), scale=(0.068, 0.064, 0.064), segs=12, rings=8, apply_loc=True),
            gmounts.add_sphere(f"FestMane_KnotLoopF_{tag}", m_sakura, (kx + side * 0.07, ky - 0.13, kz + 0.04), scale=(0.062, 0.132, 0.086), rot=(math.radians(16), side * math.radians(20), 0), segs=14, rings=10, apply_loc=True),
            gmounts.add_sphere(f"FestMane_KnotLoopB_{tag}", m_crimson, (kx + side * 0.07, ky + 0.13, kz + 0.04), scale=(0.062, 0.132, 0.086), rot=(math.radians(-16), side * math.radians(20), 0), segs=14, rings=10, apply_loc=True),
        ])
        _add_sakura_blossom(parts, f"FestMane_TempleSakura_{tag}", m_ivory, m_gold, (kx + side * 0.11, ky - 0.02, kz + 0.02), rot_deg=(0, 0, side * 90.0), radius=0.115, thick=0.028)

        # Tiny Golden Shrine Bell (Suzu) hanging beneath each temple knot!
        _add_shrine_bell(parts, f"FestMane_TempleBell_{tag}", m_gold, m_crimson, (kx + side * 0.12, ky - 0.02, kz - 0.14), radius=0.088)

        # Twin Hanging Festive Crimson & Sakura-Pink Tassels flaring slightly outward past the twin-wave mane!
        for ti, (tmat, t_yoff, t_len, t_xout) in enumerate([(m_crimson, -0.05, 0.42, 0.18), (m_sakura, 0.08, 0.34, 0.16)]):
            t_top = Vector((kx + side * 0.10, ky + t_yoff, kz - 0.04))
            t_mid = Vector((kx + side * (t_xout + 0.04), ky + t_yoff * 1.4, kz - t_len * 0.56))
            t_bot = Vector((kx + side * (t_xout + 0.06), ky + t_yoff * 1.7, kz - t_len))
            parts.append(gmounts.add_path_loft(f"FestMane_TasselCord_{tag}_{ti}", m_gold, [
                (tuple(t_top), 0.022, 0.022), (tuple(t_mid), 0.020, 0.020), (tuple(t_bot), 0.020, 0.020),
            ], n_seg=8, closed_caps=True))
            parts.append(gmounts.add_sphere(f"FestMane_TasselCap_{tag}_{ti}", m_gold, tuple(t_bot), scale=(0.046, 0.046, 0.042), segs=12, rings=8, apply_loc=True))
            parts.append(gcw.add_prim(
                "cone", f"FestMane_TasselSkirt_{tag}_{ti}", tmat,
                loc=(t_bot.x + side * 0.02, t_bot.y, t_bot.z - 0.13),
                rot_deg=(0, side * 8, 0), radius1=0.072, radius2=0.032, depth=0.22, vertices=12,
            ))

    # Pass 2b: Rear Festive Sakura-Crimson Bow, Twin Golden Shrine Bells & Hanging Tassels perched cleanly ON TOP of upper back-neck mane crest (Z=2.16..2.58, 100% clear of pony withers!)
    parts.extend([
        gmounts.add_sphere("FestMane_BackKnot", m_gold, (0.0, -0.14, 2.54), scale=(0.082, 0.072, 0.076), segs=12, rings=8, apply_loc=True),
        gmounts.add_sphere("FestMane_BackBowL", m_sakura, (-0.21, -0.12, 2.56), scale=(0.175, 0.072, 0.108), rot=(math.radians(22), math.radians(14), math.radians(-16)), segs=14, rings=10, apply_loc=True),
        gmounts.add_sphere("FestMane_BackBowR", m_crimson, (0.21, -0.12, 2.56), scale=(0.175, 0.072, 0.108), rot=(math.radians(22), math.radians(-14), math.radians(16)), segs=14, rings=10, apply_loc=True),
    ])
    for sgn in (-1.0, 1.0):
        _add_shrine_bell(parts, f"FestMane_BackBell_{int(sgn)}", m_gold, m_crimson, (sgn * 0.16, -0.02, 2.38), radius=0.086)
        parts.append(gcw.add_prim(
            "cone", f"FestMane_BackTassel_{int(sgn)}", m_crimson if sgn < 0 else m_sakura,
            loc=(sgn * 0.18, 0.04, 2.18), rot_deg=(-14, sgn * 8, 0), radius1=0.074, radius2=0.028, depth=0.23, vertices=12,
        ))
    _add_sakura_blossom(parts, "FestMane_BackSakura", m_ivory, m_gold, (0.0, -0.05, 2.56), rot_deg=(-20, 0, 180.0), radius=0.140, thick=0.034)

    hair_obj = gmounts.join_objects(parts, "MountHair_SakuraFestivalTassels")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_sakura_festival_tassels.glb"), "MountHairSakuraFestivalTassels_AO", 512)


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
        (os.path.join(CUSTOM_DIR, "ghibli_night_market_food_stall.glb"), 0, lambda n: n.startswith("MarketStall_"), "MarketStall_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_sky_lantern_shrine.glb"), 0, lambda n: n.startswith("LanternAltar_"), "LanternAltar_*"),
        (os.path.join(FEMALE_DIR, "ChihiroFestivalYukata.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(MALE_DIR, "HakuFestivalHakama.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(CUSTOM_DIR, "hero_hair_festival_odango_buns.glb"), 0, lambda n: n in ("Hero_Hair", "HairAcc_FestivalKanzashi", "HairAcc_FestivalTassel"), "Hero_Hair/HairAcc_Festival*"),
        (os.path.join(CUSTOM_DIR, "acc_back_festival_taiko_halo.glb"), 0, lambda n: n.startswith("TaikoHalo_"), "TaikoHalo_*"),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_taiyaki_festival.glb"), 0, lambda n: n.startswith("TaiyakiFest_"), "TaiyakiFest_*"),
        (os.path.join(CUSTOM_DIR, "mount_hair_sakura_festival_tassels.glb"), 0, lambda n: n == "Hair" or n.startswith("FestivalMane_"), "Hair/FestivalMane_*"),
    ]
    all_ok = True
    print("\n================ ROUND 63 GLTF JSON AUDIT ================")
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
# SILENT CYCLES OPTIX PASS 2 VISUAL AUDIT CONTACT SHEETS (%TEMP%/r63_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.89, 0.86), sun_mode=False, twilight=False):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R63AuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 0.72 if twilight else (1.05 if sun_mode else 1.12)

    if sun_mode:
        sun_d = bpy.data.lights.new("SunKey", "SUN")
        sun_d.energy = 2.15 if twilight else 2.85
        sun_d.color = (1.0, 0.91, 0.78) if twilight else (1.0, 0.95, 0.84)
        sun = bpy.data.objects.new("SunKey", sun_d)
        sun.rotation_euler = (math.radians(44), math.radians(14), math.radians(-26))
        scene.collection.objects.link(sun)

        fill_d = bpy.data.lights.new("FillArea", "AREA")
        fill_d.energy = 950.0 if twilight else 1100.0
        fill_d.size = 10.0
        fill_d.color = (0.80, 0.86, 1.0) if twilight else (0.86, 0.93, 1.0)
        fill = bpy.data.objects.new("FillArea", fill_d)
        fill.location = (8.0, -8.5, 6.5)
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


def _render_festival_prop_sheet(glb_name, png_name, sky_col, ground_col, x_span=4.2, cam_y=-11.5, cam_z=2.55, target_z=1.35):
    """Render 3-angle audit contact sheet for a Festival World Prop:
    Left: Front-3/4 (-28 deg) | Center: Straight-On Front (0 deg) | Right: Side-Rear 3/4 (-128 deg)."""
    scene = _setup_studio_scene(sky_col, sun_mode=True, twilight=True)
    ground_mat = _gmat("AuditGround_" + png_name, ground_col, roughness=0.84)
    _add_box("AuditFloor", ground_mat, -22.0, 22.0, -14.0, 14.0, -0.50, 0.0, bevel_w=0.0)

    glb_path = os.path.join(CUSTOM_DIR, glb_name)
    slots = [
        (-x_span, 0.0, -28.0),
        (0.0, -0.35, 0.0),
        (x_span, 0.0, -128.0),
    ]
    for idx, (gx, gy, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"PropSlot_{idx}", None)
        slot.location = (gx, gy, 0.0)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(glb_path, slot)

    cam_d = bpy.data.cameras.new("PropCam")
    cam_d.lens = 38.0
    cam = bpy.data.objects.new("PropCam", cam_d)
    cam.location = Vector((0.0, cam_y, cam_z))
    cam.rotation_euler = (Vector((0.0, 0.0, target_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=44, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 860
    out_png = os.path.join(PREVIEW_DIR, png_name)
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND63] Rendered {png_name} -> {out_png}")


def render_sheet_1_night_market_stall():
    _render_festival_prop_sheet(
        "ghibli_night_market_food_stall.glb",
        "sheet1_night_market_stall.png",
        sky_col=(0.40, 0.44, 0.62),
        ground_col=(0.44, 0.46, 0.36),
        x_span=4.35, cam_y=-11.8, cam_z=2.55, target_z=1.32,
    )


def render_sheet_2_sky_lantern_shrine():
    _render_festival_prop_sheet(
        "ghibli_sky_lantern_shrine.glb",
        "sheet2_sky_lantern_shrine.png",
        sky_col=(0.36, 0.40, 0.58),
        ground_col=(0.42, 0.50, 0.34),
        x_span=3.65, cam_y=-10.8, cam_z=2.65, target_z=1.45,
    )


def render_sheet_3_heroes_and_taiko_halo():
    """Sheet 3: ChihiroFestivalYukata (top) & HakuFestivalHakama (bottom):
    Col 1: Front Bare | Col 2: Back-3/4 Bare (verifies HeroCape obi bow / haori back!)
    Col 3: Front-3/4 w/ acc_back_festival_taiko_halo | Col 4: Back-3/4 w/ acc_back_festival_taiko_halo!"""
    scene = _setup_studio_scene((0.90, 0.88, 0.85))
    ped_mat = _gmat("R63HeroPed", (0.76, 0.70, 0.60), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "ChihiroFestivalYukata.glb")
    male_glb = os.path.join(MALE_DIR, "HakuFestivalHakama.glb")
    halo_glb = os.path.join(CUSTOM_DIR, "acc_back_festival_taiko_halo.glb")

    col_specs = [
        (-2.05, 0.0, False, False),
        (-0.68, 146.0, False, False),
        (0.68, -32.0, True, True),   # Pass 2: Full Theme Set #20 combo check (Odango Buns + Taiko Halo!)
        (2.05, 146.0, True, False),
    ]
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_festival_odango_buns.glb")

    for r_idx, (gz, h_glb, is_male) in enumerate([(0.96, fem_glb, False), (-1.08, male_glb, True)]):
        for c_idx, (gx, yaw, add_halo, add_odango) in enumerate(col_specs):
            slot = bpy.data.objects.new(f"HeroSlot_{r_idx}_{c_idx}", None)
            slot.location = (gx, 0.0, gz)
            slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
            scene.collection.objects.link(slot)
            _, h_objs = _import_glb_under_parent(h_glb, slot)
            _reset_armatures_to_rest(h_objs)
            if add_odango and not is_male:
                _hide_nodes_by_substr(h_objs, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem"])
                _import_glb_under_parent(hair_glb, slot, loc=(0.0, 0.0, HEAD_BONE_Z))
            if add_halo:
                # Exact skin_applier.gd spine_03 "halo" attachment (auto-hides HeroCape & CapeBorder!)
                _hide_nodes_by_substr(h_objs, ["HeroCape", "CapeBorder"])
                sock = TAIKO_HALO_M_SOCKET_GD if is_male else TAIKO_HALO_F_SOCKET_GD
                h_sc = TAIKO_HALO_M_SCALE if is_male else TAIKO_HALO_F_SCALE
                # Godot spine_03 (x, y, z + pad) -> Blender world (x, -(z + pad), SPINE_03_BONE_Z + y)
                bl_loc = (sock[0], -(sock[2] + OUTFIT_BACK_PAD_GD), SPINE_03_BONE_Z + sock[1])
                _import_glb_under_parent(halo_glb, slot, loc=bl_loc, scale=h_sc)
            gcw.add_prim("cyl", f"HeroPed_{r_idx}_{c_idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("OutfitCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 6.15
    cam = bpy.data.objects.new("OutfitCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.85))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.85)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet3_heroes_and_taiko_halo.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND63] Rendered Sheet 3 -> {out_png}")


def render_sheet_4_hero_hair_odango_buns():
    """Sheet 4: hero_hair_festival_odango_buns.glb overlaid on BOTH Female (ChihiroFestivalYukata) & Male (HakuFestivalHakama)
    heads at exact HEAD_BONE_Z = 1.125! Columns: Front (0) | 3/4 (-36) | Side-Back (126) | Back (180)."""
    scene = _setup_studio_scene((0.91, 0.89, 0.85))
    ped_mat = _gmat("R63HairPed", (0.78, 0.72, 0.62), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "ChihiroFestivalYukata.glb")
    male_glb = os.path.join(MALE_DIR, "HakuFestivalHakama.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_festival_odango_buns.glb")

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
    cam.location = Vector((0.0, -7.5, 0.80))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.80)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet4_hero_hair_odango_buns_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND63] Rendered Sheet 4 -> {out_png}")


def render_sheet_5_taiyaki_chicken_and_sakura_pony():
    """Sheet 5:
    Top row:    chicken_outfit_taiyaki_festival.glb overlaid on chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!)
                Front | 3/4 | Side-Back | Back
    Bottom row: mount_hair_sakura_festival_tassels.glb overlaid on Horse_White.glb
                Front | 3/4 | Side | Back-3/4"""
    scene = _setup_studio_scene((0.90, 0.88, 0.84))
    ped_mat = _gmat("R63PetPed", (0.76, 0.74, 0.60), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    taiyaki_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_taiyaki_festival.glb")
    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    mane_glb = os.path.join(CUSTOM_DIR, "mount_hair_sakura_festival_tassels.glb")

    # Top row: Golden Taiyaki Hood & Crimson Happi on chicken_royal.glb (WITH 3-LOBE RED COMB VISIBLE!)
    ch_xs = [-4.65, -1.55, 1.55, 4.65]
    ch_yaws = [0.0, -36.0, 128.0, 180.0]
    for idx, (gx, yaw) in enumerate(zip(ch_xs, ch_yaws)):
        slot = bpy.data.objects.new(f"TaiyakiSlot_{idx}", None)
        slot.location = (gx, 0.0, 1.45)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot, scale=2.25)
        # Hide ONLY built-in gold crown — LEAVE 3-LOBE RED COMB VISIBLE to verify 0% comb poke-through!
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
        _import_glb_under_parent(taiyaki_glb, slot, scale=2.25)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, 1.38), radius=1.22, depth=0.14, vertices=24)

    # Bottom row: Sakura Festival Headband & Bells Mane on Horse_White.glb (Front | 3/4 | Side | Back-3/4)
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
    cam.location = Vector((0.0, -16.0, 1.15))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1180
    out_png = os.path.join(PREVIEW_DIR, "sheet5_taiyaki_chicken_and_sakura_pony_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND63] Rendered Sheet 5 -> {out_png}")


# ===========================================================================
# Main CLI Entry Point
# ===========================================================================
def main():
    args = sys.argv
    only_flags = [a for a in args if a.startswith("--only-")]

    if "--audit-only" in args:
        ok = audit_all_exports()
        sys.exit(0 if ok else 1)

    if "--preview-only" not in args:
        if not only_flags or "--only-stall" in only_flags:
            build_ghibli_night_market_food_stall()
        if not only_flags or "--only-altar" in only_flags:
            build_ghibli_sky_lantern_shrine()
        if not only_flags or "--only-heroes" in only_flags:
            build_chihiro_festival_yukata_female()
            build_haku_festival_hakama_male()
        if not only_flags or "--only-hair" in only_flags:
            build_hero_hair_festival_odango_buns()
        if not only_flags or "--only-halo" in only_flags:
            build_acc_back_festival_taiko_halo()
        if not only_flags or "--only-chicken" in only_flags:
            build_chicken_outfit_taiyaki_festival()
        if not only_flags or "--only-pony" in only_flags:
            build_mount_hair_sakura_festival_tassels()

    if "--no-preview" not in args:
        if not only_flags or "--only-stall" in only_flags:
            render_sheet_1_night_market_stall()
        if not only_flags or "--only-altar" in only_flags:
            render_sheet_2_sky_lantern_shrine()
        if not only_flags or "--only-heroes" in only_flags or "--only-halo" in only_flags:
            render_sheet_3_heroes_and_taiko_halo()
        if not only_flags or "--only-hair" in only_flags or "--only-heroes" in only_flags:
            render_sheet_4_hero_hair_odango_buns()
        if not only_flags or "--only-chicken" in only_flags or "--only-pony" in only_flags:
            render_sheet_5_taiyaki_chicken_and_sakura_pony()

    ok = audit_all_exports()
    print(f"[ROUND63] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
