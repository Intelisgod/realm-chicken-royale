# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
r"""
Round 61 Studio Ghibli Sun Sphinx Boss, Konpeito Starfall, Sun-Sail Pad & Desert Fashion Builder
(Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (strictly ONLY creating this script & these 8 GLBs):
  1. assets/models/custom/boss_sun_sphinx.glb                 — World Boss #5: Dune Sphinx Sun-Guardian (~4.8m + CrownRing @ Y=4.65m)
                                                                Exact nodes: BossBody, BossCore, BossCrownRing, BossArmL, BossArmR
  2. assets/models/custom/ghibli_konpeito_meteor_crystal.glb  — Fallen Konpeito Starfall Meteor Cluster (~1.65m tall, grounded at Z=0)
  3. assets/models/custom/ghibli_desert_sun_sail_pad.glb      — Oasis Sun-Sail Wind Launcher (~2.8m dia pad, ~3.4m sail mast, Z=0)
  4. assets/models/heroes_female/NausicaaOasisDancer.glb      — 27th Female Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  5. assets/models/heroes_male/AshitakaDuneNomad.glb          — 26th Male Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  6. assets/models/custom/hero_hair_desert_ponytail_jewel.glb — 17th Standalone Hero Hairstyle (Hero_Hair + HairAcc_DesertGold/Jewel)
  7. assets/models/custom/chicken_outfit_camel_plush.glb      — 16th Plush Chicken Costume (CamelPlush_* mats, 0% comb poke-through)
  8. assets/models/custom/acc_back_sun_carpet_wings.glb       — 32nd Hero Back Accessory (SunCarpet_* untinted, flush spine_03)

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_round61_desert_starfall_fashion.py

Optional flags:
  --only-boss | --only-props | --only-heroes | --only-hair | --only-chicken | --only-wings
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r61_previews/.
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

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
FEMALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female")
MALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r61_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(FEMALE_DIR, exist_ok=True)
os.makedirs(MALE_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Pre-neck-drop head center used when building hero outfits (ch.build_chibi_armature drops by 0.055 -> 1.330)
HERO_PRE_HEAD_Z = 1.385
# Post-neck-drop head center & head bone Z used by standalone hero hairstyles (matches build_standalone_hero_hairstyles.py)
STANDALONE_HEAD_Z = 1.330
HEAD_BONE_Z = 1.125


# ===========================================================================
# Shared Material, Sculpting & Export Helpers
# ===========================================================================
def _set_mat_emissive(mat, srgb, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        er, eg, eb = ch.srgb_to_lin(srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength


def _make_translucent_mat(
    name,
    base_srgb,
    alpha=0.76,
    roughness=0.12,
    metallic=0.0,
    coat=0.55,
    emission_srgb=None,
    emission_strength=0.0,
):
    """Create a glTF BLEND translucent material with baseColorTex=0."""
    mat = gcw.gmat(
        name,
        base_srgb,
        roughness=roughness,
        metallic=metallic,
        spec=0.50,
        coat=coat,
        emission_srgb=emission_srgb,
        emission_strength=emission_strength,
        double_sided=True,
    )
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def _apply_mods(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass


def _add_strut(name, mat, p0, p1, radius=0.04, r_top=None, vertices=12):
    """Cylinder or tapered pole connecting exact 3D endpoints p0 -> p1."""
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


def _add_faceted_crystal(name, mat, loc, rx, ry, rz, rot_deg=(0, 0, 0), sides=6, bot_ratio=0.88):
    """Crisp flat-shaded faceted Studio Ghibli crystal prism centered at loc."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz * bot_ratio))
    ring = [
        bm.verts.new((math.cos(k * math.tau / sides) * rx, math.sin(k * math.tau / sides) * ry, 0.0))
        for k in range(sides)
    ]
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((ring[k], ring[kn], v_top))
        bm.faces.new((ring[kn], ring[k], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def _add_crystal_spike(name, mat, p0, p1, r_base=0.08, r_mid=0.06, sides=6):
    """Faceted tapering crystal prism pointing strictly from p0 -> p1."""
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    q = diff.normalized().to_track_quat("Z", "Y")
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    r0 = [bm.verts.new((math.cos(k * math.tau / sides) * r_base, math.sin(k * math.tau / sides) * r_base, 0.0)) for k in range(sides)]
    r1 = [bm.verts.new((math.cos(k * math.tau / sides) * r_mid, math.sin(k * math.tau / sides) * r_mid, length * 0.62)) for k in range(sides)]
    v_tip = bm.verts.new((0.0, 0.0, length))
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bm.faces.new((r1[k], r1[kn], v_tip))
    bm.faces.new(list(reversed(r0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = v0
    obj.rotation_euler = q.to_euler()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def _add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.12, subdivisions=2, flatten_bot=0.78):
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


def _add_rock_boulder(name, mat, loc, scale=(0.24, 0.22, 0.16), seed=10, wob=0.22, z_floor=0.0):
    """Chunky warm meteoric stone boulder with flat grounded bottom at >= z_floor."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = name
    rng = random.Random(seed)
    sx, sy, sz = scale
    lx, ly, lz = loc
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        vx = v.co.x * sx * d + lx
        vy = v.co.y * sy * d + ly
        vz = v.co.z * sz * d + lz
        if vz < z_floor:
            vz = z_floor + (vz - z_floor) * 0.08
            vz = max(z_floor, vz)
        v.co = Vector((vx, vy, vz))
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def _add_feather_blade(name, mat, p0, p1, width=0.22, thickness=0.042, up_hint=Vector((0.0, 1.0, 0.0)), arch=0.06):
    """Sculpted tapered Studio Ghibli avian solar wing feather connecting p0 -> p1."""
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    fwd = diff.normalized()
    side = fwd.cross(up_hint)
    if side.length < 1e-4:
        side = fwd.cross(Vector((0.0, 0.0, 1.0)))
    side.normalize()
    nrm = side.cross(fwd).normalized()

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    n_u = 8
    n_seg = 10
    rings = []
    for iu in range(n_u):
        t = iu / float(n_u - 1)
        # Sleek quill-to-vane silhouette: swells quickly, tapers cleanly to an owl-falcon pointed tip!
        env = math.sin(min(1.0, t ** 0.72) * math.pi) ** 0.62
        w_cur = max(0.012, width * (0.28 + 0.72 * env))
        th_cur = max(0.008, thickness * (0.40 + 0.60 * env))
        ctr = v0.lerp(v1, t) + nrm * (math.sin(t * math.pi) * arch)
        ring = []
        for s in range(n_seg):
            a = s * math.tau / n_seg
            ca, sa = math.cos(a), math.sin(a)
            # Subtle central feather quill ridge along dorsal face
            ridge = 1.0 + 0.25 * (abs(sa) ** 2)
            ring.append(bm.verts.new(ctr + side * (ca * w_cur) + nrm * (sa * th_cur * ridge)))
        rings.append(ring)

    for iu in range(n_u - 1):
        r0, r1 = rings[iu], rings[iu + 1]
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_crescent_3d(parts, prefix, mat, loc, rot_deg=(0, 0, 0), radius=0.18, thick=0.045):
    """Plump 3D golden crescent moon arc oriented in local XZ plane."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    pts = []
    rads = []
    n_m = 13
    for i in range(n_m):
        u = i / float(n_m - 1)
        a = math.radians(36.0 + u * 252.0)
        p = ctr + rmat @ Vector((math.cos(a) * radius, 0.0, math.sin(a) * radius))
        pts.append(p)
        rads.append(thick * (0.20 + 0.85 * math.sin(u * math.pi)))
    parts.append(gcw.build_loft_tube(f"{prefix}_Arc", mat, pts, rads, n_seg=10, aspect_y=0.72))


def _add_konpeito_sugar_crystal(parts, prefix, mat, glaze_mat, loc, radius=0.22, rot_deg=(0, 0, 0), faceted=True, n_spikes=14):
    """Iconic Studio Ghibli spiked Konpeito sugar-star crystal (works at both giant & candy-shard scales!)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    # Central faceted polyhedral core
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2 if not faceted else 1, radius=radius * 0.78, location=ctr)
    core = bpy.context.active_object
    core.name = f"{prefix}_Core"
    core.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    core.data.materials.append(mat)
    for p in core.data.polygons:
        p.use_smooth = not faceted
    parts.append(core)

    # Golden-angle Fibonacci directions for crisp evenly spaced Konpeito star spikes!
    golden_ang = math.pi * (3.0 - math.sqrt(5.0))
    for si in range(n_spikes):
        y = 1.0 - (si / float(max(1, n_spikes - 1))) * 2.0
        r_xz = math.sqrt(max(0.0, 1.0 - y * y))
        theta = golden_ang * si
        d_loc = Vector((math.cos(theta) * r_xz, y, math.sin(theta) * r_xz)).normalized()
        d_w = rmat @ d_loc
        p0 = ctr + d_w * (radius * 0.48)
        p1 = ctr + d_w * (radius * (1.24 if si % 3 == 0 else 1.12))
        if faceted:
            parts.append(_add_crystal_spike(
                f"{prefix}_Spike_{si}", mat, p0, p1,
                r_base=radius * 0.34, r_mid=radius * 0.22, sides=5,
            ))
            # Sparkling sugar-glaze crystal facet crown on every 3rd major spike!
            if glaze_mat is not None and si % 3 == 0:
                parts.append(_add_crystal_spike(
                    f"{prefix}_Glaze_{si}", glaze_mat,
                    ctr + d_w * (radius * 0.62), ctr + d_w * (radius * 1.32),
                    r_base=radius * 0.16, r_mid=radius * 0.10, sides=5,
                ))
        else:
            parts.append(gcw.add_prim(
                "sphere", f"{prefix}_Nub_{si}", mat,
                loc=ctr + d_w * (radius * 0.76), radius=radius * 0.36, segments=8, ring_count=6,
            ))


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
    print(f"[ROUND61] Exported {out_folder}/{out_file} ({os.path.getsize(out_path):,} bytes)")
    return out_path


def _make_smooth_cape(mats, top_z=1.02, length=0.44, top_w=0.16, bot_w=0.28, y0=0.168, y1=0.285, cape_mat_key="cape", with_sun_emblem=False):
    """Smooth high-subdivision Studio Ghibli hero cape (ZERO boxy triangles, ZERO two-cape clipping!)."""
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    n_r, n_c = 10, 12
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        z = top_z - t * length
        y = y0 + (y1 - y0) * (t ** 1.12)
        hw = top_w + (bot_w - top_w) * (t ** 0.95)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            ripple = math.cos(u * math.pi * 2.0) * 0.008 * t
            arch = (1.0 - u * u) * (0.022 + 0.018 * t)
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
    sol.thickness = 0.014
    sol.offset = 0.0
    _apply_mods(cape_obj)
    ch.set_smooth(cape_obj)

    border_pts = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        border_pts.append((-(top_w + (bot_w - top_w) * (t ** 0.95)), y0 + (y1 - y0) * (t ** 1.12) + 0.004, top_z - t * length))
    for c in range(1, n_c):
        u = (c / float(n_c)) * 2.0 - 1.0
        border_pts.append((u * bot_w, y1 + (1.0 - u * u) * 0.040 + math.cos(u * math.pi * 2.0) * 0.008, top_z - length))
    for r in range(n_r, -1, -1):
        t = r / float(n_r)
        border_pts.append(((top_w + (bot_w - top_w) * (t ** 0.95)), y0 + (y1 - y0) * (t ** 1.12) + 0.004, top_z - t * length))
    b_parts = [ch.build_loft_tube("CapeBorderTube", mats["bronze"], border_pts, [0.009] * len(border_pts), n_seg=8, aspect_y=0.72)]
    if with_sun_emblem:
        t_em = 0.44
        ey = y0 + (y1 - y0) * (t_em ** 1.12) + 0.036 + 0.014
        ez = top_z - t_em * length
        b_parts.append(ch.add_prim("torus", "CapeSunRing", mats["bronze"], loc=(0.0, ey, ez), rot=(math.radians(78), 0, 0), major_radius=0.056, minor_radius=0.009, major_segments=20, minor_segments=6))
        b_parts.append(gcw.add_star("CapeSunStar", mats["bronze"], (0.0, ey + 0.006, ez), r_out=0.042, r_in=0.018, depth=0.010, rot_deg=(12, 0, 180)))
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


# ===========================================================================
# 1. assets/models/custom/boss_sun_sphinx.glb
#    World Boss #5: Dune Sphinx Sun-Guardian (~4.8m tall + CrownRing @ Y=4.65m)
#    Warm golden-sandstone & cream plush lion-owl sphinx guardian, striped
#    lapis-lazuli & gold nemes mane collar, wise owl-lion eyes w/ gilded eyeliner,
#    feathered solar wings (BossArmL / BossArmR), floating glowing faceted
#    sun-crystal orb (BossCore), orbiting solar-disc + crescent halo (BossCrownRing).
#    Facing -Y_bl (+Z_gd), strictly grounded at Z=0.0!
# ===========================================================================
def build_boss_sun_sphinx():
    gcw.clear_scene()
    sand_gold = gcw.gmat("SunSphinx_SandstoneGold", (0.91, 0.71, 0.36), roughness=0.58, coat=0.06)
    cream_plush = gcw.gmat("SunSphinx_CreamPlush", (0.98, 0.93, 0.80), roughness=0.78, spec=0.20)
    lapis = gcw.gmat("SunSphinx_LapisBlue", (0.12, 0.28, 0.70), roughness=0.34, metallic=0.14, coat=0.30)
    turquoise = gcw.gmat("SunSphinx_Turquoise", (0.14, 0.76, 0.78), roughness=0.24, coat=0.40)
    sun_gold = gcw.gmat("SunSphinx_SunGold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.78, coat=0.24)
    terracotta = gcw.gmat("SunSphinx_Terracotta", (0.86, 0.38, 0.20), roughness=0.50, coat=0.10)
    core_sun = gcw.gmat(
        "SunSphinx_SunCrystalCore", (1.00, 0.88, 0.34), roughness=0.08, coat=0.74,
        emission_srgb=(1.00, 0.78, 0.18), emission_strength=3.20,
    )
    feather_glow = gcw.gmat(
        "SunSphinx_FeatherGlow", (1.00, 0.80, 0.28), roughness=0.18, coat=0.42,
        emission_srgb=(1.00, 0.72, 0.16), emission_strength=1.45,
    )
    eye_iris = gcw.gmat(
        "SunSphinx_EyeIris", (0.20, 0.92, 0.86), roughness=0.10, coat=0.70,
        emission_srgb=(0.18, 0.88, 0.82), emission_strength=2.20,
    )
    eye_pupil = gcw.gmat("SunSphinx_EyePupil", (0.07, 0.08, 0.12), roughness=0.08, coat=0.80)
    eye_spark = gcw.gmat(
        "SunSphinx_EyeSpark", (1.0, 1.0, 1.0), roughness=0.06,
        emission_srgb=(1.0, 1.0, 1.0), emission_strength=2.40,
    )

    b_parts = []

    # 1. Sweeping Coiled Lion-Sphinx Tail w/ Golden Tail-Ring & Cream Plush Tuft (grounded cleanly Z >= 0.02!)
    tail_pts = [
        (0.00, 0.62, 0.76),
        (0.46, 1.18, 0.44),
        (1.12, 1.38, 0.28),
        (1.56, 0.92, 0.26),
        (1.64, 0.28, 0.34),
        (1.48, -0.14, 0.64),
        (1.32, -0.26, 0.96),
    ]
    tail_rads = [0.34, 0.26, 0.20, 0.17, 0.14, 0.12, 0.09]
    b_parts.append(gcw.build_loft_tube("SphinxTail", sand_gold, tail_pts, tail_rads, n_seg=16))
    # Golden cuff ring & lush plush cream lion tail tuft + turquoise gem band at tail tip!
    tip_p = Vector(tail_pts[-1])
    b_parts.append(gcw.add_prim("torus", "SphinxTailGoldBand", sun_gold, loc=tip_p - Vector((0.0, 0.0, 0.04)), rot_deg=(12, -16, 0), major_radius=0.115, minor_radius=0.032, major_segments=16, minor_segments=8))
    for fi, (ox, oy, oz, sc) in enumerate([
        (0.0, 0.0, 0.14, (0.24, 0.22, 0.26)),
        (-0.06, -0.04, 0.30, (0.18, 0.18, 0.22)),
        (0.05, -0.06, 0.44, (0.12, 0.12, 0.16)),
    ]):
        b_parts.append(_add_soft_puff(f"SphinxTailTuft_{fi}", cream_plush if fi != 1 else terracotta, tip_p + Vector((ox, oy, oz)), scale=sc, seed=6110 + fi, wob=0.13))

    # 2. Sturdy Grounded Plush Lion-Sphinx Haunches & Wide Velvety Lion Paws (strictly planted at Z = 0.0!)
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        lx = sgn * 0.76
        # Plush sandstone lion thigh & golden-lapis knee shield
        b_parts.append(gcw.add_prim("sphere", f"SphinxHaunch_{stag}", sand_gold, loc=(lx, 0.08, 1.04), scale=(0.50, 0.56, 0.58), segments=20, ring_count=12))
        b_parts.append(gcw.add_prim("sphere", f"SphinxHaunchPlate_{stag}", lapis, loc=(lx + sgn * 0.20, 0.02, 1.08), rot_deg=(0, sgn * -20, 0), scale=(0.34, 0.42, 0.42), segments=16, ring_count=10))
        b_parts.append(gcw.add_prim("torus", f"SphinxHaunchGold_{stag}", sun_gold, loc=(lx + sgn * 0.24, 0.02, 1.08), rot_deg=(0, sgn * 70, 0), major_radius=0.34, minor_radius=0.036, major_segments=18, minor_segments=8))
        # Sturdy columnar lion leg & golden pharaonic ankle cuff
        b_parts.append(gcw.add_prim("cyl", f"SphinxLeg_{stag}", sand_gold, loc=(lx * 1.02, -0.14, 0.48), rot_deg=(12, 0, 0), radius=0.30, depth=0.76, vertices=18))
        b_parts.append(gcw.add_prim("torus", f"SphinxAnkleGoldHi_{stag}", sun_gold, loc=(lx * 1.02, -0.22, 0.34), major_radius=0.31, minor_radius=0.044, major_segments=20, minor_segments=8))
        b_parts.append(gcw.add_prim("torus", f"SphinxAnkleLapis_{stag}", lapis, loc=(lx * 1.02, -0.23, 0.26), major_radius=0.31, minor_radius=0.036, major_segments=20, minor_segments=8))
        # Wide flat velvety cream plush lion paw planted squarely on Z = 0.00! (Pass 2: strictly Z >= 0.000!)
        b_parts.append(gcw.add_prim("cyl", f"SphinxPawSole_{stag}", sand_gold, loc=(lx * 1.02, -0.32, 0.11), radius=0.39, depth=0.22, vertices=20))
        b_parts.append(gcw.add_prim("sphere", f"SphinxPawMain_{stag}", cream_plush, loc=(lx * 1.02, -0.34, 0.21), scale=(0.38, 0.46, 0.20), segments=18, ring_count=10))
        # 3 Cute Rounded Plush Lion Toes facing forward (-Y_bl = +Z_gd) resting cleanly at Z >= 0.015!
        for ti, tx_off in enumerate([-0.19, 0.0, 0.19]):
            b_parts.append(gcw.add_prim(
                "sphere", f"SphinxPawToe_{stag}_{ti}", cream_plush,
                loc=(lx * 1.02 + tx_off, -0.68 - (0.04 if ti == 1 else 0.0), 0.135),
                scale=(0.125, 0.175, 0.115), segments=14, ring_count=10,
            ))
            b_parts.append(gcw.add_prim(
                "sphere", f"SphinxPawToeGold_{stag}_{ti}", sun_gold,
                loc=(lx * 1.02 + tx_off, -0.82 - (0.04 if ti == 1 else 0.0), 0.095),
                scale=(0.055, 0.068, 0.048), segments=10, ring_count=6,
            ))

    # 3. Plump Warm Golden-Sandstone & Cream Plush Sphinx Torso (Z = 0.50..3.18)
    body_pts = [
        (0.0, 0.14, 0.56),
        (0.0, 0.06, 1.18),
        (0.0, -0.04, 1.90),
        (0.0, -0.10, 2.58),
        (0.0, -0.18, 3.12),
    ]
    b_parts.append(gcw.build_loft_tube("SphinxTorsoCore", sand_gold, body_pts, [0.84, 0.96, 1.02, 0.96, 0.66], n_seg=28, aspect_y=0.92))
    # Plush cream belly fur chest plate softly layered over the front torso
    b_parts.append(ch.build_contoured_cloth_panel(
        "SphinxCreamBelly", cream_plush,
        [(0.96, 2.55), (1.03, 1.90), (0.98, 1.18), (0.86, 0.68)],
        ang_start_deg=-48.0, ang_end_deg=48.0, scale_y=0.93,
        r_inner_pad=-0.02, thickness=0.056, n_arc=16, hem_round_deg=12.0,
    ))
    # Pharaonic Striped Lapis-and-Gold Royal Apron/Sash draping cleanly down front belly!
    b_parts.append(ch.build_contoured_cloth_panel(
        "SphinxRoyalBelt", sun_gold,
        [(1.01, 1.72), (1.03, 1.54), (1.00, 1.38)],
        ang_start_deg=-68.0, ang_end_deg=68.0, scale_y=0.93,
        r_inner_pad=-0.01, thickness=0.088, n_arc=18, hem_round_deg=4.0,
    ))
    b_parts.append(ch.build_contoured_cloth_panel(
        "SphinxRoyalApron", lapis,
        [(1.02, 1.46), (1.00, 1.14), (0.92, 0.72)],
        ang_start_deg=-24.0, ang_end_deg=24.0, scale_y=0.94,
        r_inner_pad=0.01, thickness=0.078, n_arc=12, hem_round_deg=6.0,
    ))
    for ai, az in enumerate([1.28, 1.06, 0.84]):
        r_a = 1.02 if ai == 0 else (0.98 if ai == 1 else 0.93)
        b_parts.append(ch.build_contoured_cloth_panel(
            f"SphinxApronStripe_{ai}", sun_gold if ai != 1 else turquoise,
            [(r_a, az + 0.045), (r_a, az - 0.045)],
            ang_start_deg=-23.0, ang_end_deg=23.0, scale_y=0.95,
            r_inner_pad=0.04, thickness=0.058, n_arc=10, hem_round_deg=2.0,
        ))
    # Sculpted Lapis-and-Gold Dorsal Back Armor Scales along upper spine
    for bi, (zb, zt, rb, rt, bmat) in enumerate([
        (1.06, 1.56, 0.96, 1.02, lapis),
        (1.60, 2.16, 1.02, 1.02, sun_gold),
        (2.20, 2.74, 1.00, 0.92, lapis),
    ]):
        b_parts.append(ch.build_contoured_cloth_panel(
            f"SphinxBackPlate_{bi}", bmat,
            [(rt * 0.96, zt), (max(rb, rt) * 0.99, (zb + zt) * 0.5), (rb * 0.95, zb)],
            ang_start_deg=134.0, ang_end_deg=226.0, scale_y=0.93,
            r_inner_pad=-0.02, thickness=0.058, n_arc=12, hem_round_deg=10.0,
        ))
    # Deep Lapis Chest Core Recess & Gilded Sun-Bezel cradling BossCore cleanly at (0, -1.04, 2.48)!
    b_parts.append(gcw.add_prim("sphere", "SphinxCoreRecess", lapis, loc=(0.0, -0.82, 2.48), scale=(0.48, 0.24, 0.52), segments=18, ring_count=10))
    b_parts.append(gcw.add_prim("torus", "SphinxCoreBezel", sun_gold, loc=(0.0, -0.94, 2.48), rot_deg=(90, 0, 0), major_radius=0.49, minor_radius=0.056, major_segments=28, minor_segments=10))
    # 12 tiny turquoise & gold sun-studs ringing chest bezel
    for bi in range(12):
        ba = bi * math.tau / 12.0
        b_parts.append(gcw.add_prim(
            "sphere", f"SphinxBezelStud_{bi}", turquoise if bi % 2 == 0 else sun_gold,
            loc=(math.cos(ba) * 0.50, -0.98, 2.48 + math.sin(ba) * 0.50), radius=0.044, segments=8, ring_count=6,
        ))

    # 4. Iconic Striped Lapis-Lazuli & Gold NEMES MANE COLLAR + Fluffy Cream Lion Ruff!
    #    Pass 2: Showcase striped lapis/gold/turquoise pharaonic broad collar cleanly below softer cheek mane puffs!
    for ci, (cr_maj, cz_c, cmat, cr_min) in enumerate([
        (1.02, 2.86, sun_gold, 0.072),
        (0.93, 2.97, lapis, 0.068),
        (0.83, 3.07, turquoise, 0.060),
        (0.72, 3.16, sun_gold, 0.054),
    ]):
        b_parts.append(gcw.add_prim(
            "torus", f"SphinxBroadCollar_{ci}", cmat,
            loc=(0.0, -0.14, cz_c), rot_deg=(12, 0, 0), scale=(1.08, 0.94, 0.72),
            major_radius=cr_maj, minor_radius=cr_min, major_segments=32, minor_segments=10,
        ))
    # Fluffy sunlit-cream plush lion cheek-mane puffs framing throat softly WITHOUT obscuring broad collar!
    n_mane = 12
    for mi in range(n_mane):
        a = (mi / float(n_mane)) * math.tau
        mx = math.sin(a) * 0.76
        my = -0.22 - math.cos(a) * 0.68
        mz = 3.28 + 0.06 * max(0.0, math.cos(a - math.pi))
        b_parts.append(_add_soft_puff(
            f"SphinxManePuff_{mi}", cream_plush, (mx, my, mz),
            scale=(0.22, 0.20, 0.19), seed=6130 + mi, wob=0.14,
        ))

    # 5. Cute Wise Owl-Lion Head (centered around (0, -0.34, 3.68), facing -Y!)
    #    Warm golden-sandstone plush cranium, soft cream heart-shaped owl facial disc, wise eyes w/ gilded eyeliner!
    hc = Vector((0.0, -0.34, 3.68))
    b_parts.extend([
        gcw.add_prim("sphere", "SphinxHeadCore", sand_gold, loc=hc, scale=(0.56, 0.54, 0.50), segments=26, ring_count=16),
        # Soft heart-shaped cream plush owl facial disc framing wise owl-lion eyes!
        gcw.add_prim("sphere", "SphinxOwlDiscL", cream_plush, loc=hc + Vector((0.20, -0.34, 0.03)), scale=(0.28, 0.20, 0.30), segments=18, ring_count=12),
        gcw.add_prim("sphere", "SphinxOwlDiscR", cream_plush, loc=hc + Vector((-0.20, -0.34, 0.03)), scale=(0.28, 0.20, 0.30), segments=18, ring_count=12),
        gcw.add_prim("sphere", "SphinxMuzzlePlush", cream_plush, loc=hc + Vector((0.0, -0.48, -0.14)), scale=(0.26, 0.24, 0.17), segments=18, ring_count=12),
        # Cute plush lion cheeks + warm terracotta lion-owl nose + gentle wise smile!
        gcw.add_prim("sphere", "SphinxCheekL", cream_plush, loc=hc + Vector((0.12, -0.56, -0.14)), scale=(0.13, 0.11, 0.10), segments=14, ring_count=10),
        gcw.add_prim("sphere", "SphinxCheekR", cream_plush, loc=hc + Vector((-0.12, -0.56, -0.14)), scale=(0.13, 0.11, 0.10), segments=14, ring_count=10),
        gcw.add_prim("sphere", "SphinxNose", terracotta, loc=hc + Vector((0.0, -0.66, -0.07)), scale=(0.105, 0.072, 0.068), segments=14, ring_count=10),
        gcw.add_prim("sphere", "SphinxChin", cream_plush, loc=hc + Vector((0.0, -0.54, -0.26)), scale=(0.15, 0.14, 0.09), segments=14, ring_count=10),
        # Regal pharaonic striped chin-beard charm (tiny cute gilded ceremonial tassel!)
        gcw.add_prim("cyl", "SphinxPharaohBeard", lapis, loc=hc + Vector((0.0, -0.54, -0.37)), radius=0.052, depth=0.18, vertices=12),
        gcw.add_prim("torus", "SphinxBeardGoldA", sun_gold, loc=hc + Vector((0.0, -0.54, -0.32)), major_radius=0.056, minor_radius=0.015, major_segments=14, minor_segments=6),
        gcw.add_prim("torus", "SphinxBeardGoldB", sun_gold, loc=hc + Vector((0.0, -0.54, -0.40)), major_radius=0.054, minor_radius=0.015, major_segments=14, minor_segments=6),
        gcw.add_prim("sphere", "SphinxBeardTip", sun_gold, loc=hc + Vector((0.0, -0.54, -0.47)), radius=0.052, segments=12, ring_count=8),
    ])

    # Expressive Cute Wise Owl-Lion Eyes with Bold Gilded Egyptian Eyeliner & Plumed Owl-Lion Ears!
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        ex, ey, ez = sgn * 0.23, hc.y - 0.46, hc.z + 0.065
        b_parts.extend([
            # Pass 2: Larger luminous wise owl-lion eyes + bold gilded Egyptian eyeliner wings!
            gcw.add_prim("sphere", f"SphinxEyeIris_{stag}", eye_iris, loc=(ex, ey, ez), rot_deg=(0, 0, -sgn * 14), scale=(0.168, 0.092, 0.166), segments=18, ring_count=12),
            gcw.add_prim("sphere", f"SphinxEyePupil_{stag}", eye_pupil, loc=(ex + sgn * 0.010, ey - 0.056, ez), rot_deg=(0, 0, -sgn * 14), scale=(0.104, 0.060, 0.120), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"SphinxEyeSparkA_{stag}", eye_spark, loc=(ex - sgn * 0.032, ey - 0.092, ez + 0.050), radius=0.042, segments=10, ring_count=6),
            gcw.add_prim("sphere", f"SphinxEyeSparkB_{stag}", eye_spark, loc=(ex + sgn * 0.036, ey - 0.086, ez - 0.038), radius=0.022, segments=8, ring_count=6),
            # Bold Sleek Gilded Egyptian Eyeliner Wing & Lower Gold Eye-Curl!
            gcw.build_loft_tube(f"SphinxGoldEyelinerTop_{stag}", sun_gold, [
                (sgn * 0.08, ey - 0.036, ez + 0.115),
                (sgn * 0.23, ey - 0.048, ez + 0.175),
                (sgn * 0.39, ey + 0.010, ez + 0.125),
                (sgn * 0.54, ey + 0.085, ez + 0.165),
            ], [0.028, 0.042, 0.040, 0.018], n_seg=10),
            gcw.build_loft_tube(f"SphinxGoldEyelinerBot_{stag}", sun_gold, [
                (sgn * 0.11, ey - 0.030, ez - 0.140),
                (sgn * 0.27, ey - 0.025, ez - 0.152),
                (sgn * 0.43, ey + 0.048, ez - 0.072),
                (sgn * 0.49, ey + 0.088, ez - 0.145),
            ], [0.022, 0.028, 0.028, 0.015], n_seg=8),
            # Cute Wise Plumed Owl-Lion Ears rising cleanly through top of the nemes headdress!
            gcw.add_prim("cone", f"SphinxEarOuter_{stag}", sand_gold, loc=(sgn * 0.36, hc.y + 0.02, hc.z + 0.54), rot_deg=(-12, sgn * 22, 0), radius1=0.17, radius2=0.032, depth=0.42, vertices=14),
            gcw.add_prim("cone", f"SphinxEarInner_{stag}", cream_plush, loc=(sgn * 0.36, hc.y - 0.02, hc.z + 0.53), rot_deg=(-12, sgn * 22, 0), radius1=0.10, radius2=0.020, depth=0.32, vertices=12),
            gcw.add_prim("sphere", f"SphinxEarTuft_{stag}", sun_gold, loc=(sgn * 0.44, hc.y + 0.04, hc.z + 0.74), scale=(0.065, 0.055, 0.090), segments=10, ring_count=8),
        ])

    # 6. Striped Lapis-Lazuli & Gold NEMES Headdress Hood + Sweeping Flared Lappets!
    #    Alternating crisp Lapis-Blue & Sun-Gold stripes wrapping over crown & cascading down both shoulders!
    b_parts.append(gcw.add_prim("sphere", "SphinxNemesCrownBase", lapis, loc=hc + Vector((0.0, 0.08, 0.18)), scale=(0.64, 0.60, 0.42), segments=26, ring_count=14))
    # Front brow band + gleaming golden Solar Uraeus forehead emblem!
    b_parts.append(gcw.build_loft_tube("SphinxNemesBrowGold", sun_gold, [
        (math.sin(a) * 0.58, hc.y - math.cos(a) * 0.52, hc.z + 0.24 + math.cos(a) * 0.06)
        for a in [math.radians(-84.0 + 168.0 * k / 16.0) for k in range(17)]
    ], [0.055] * 17, n_seg=10))
    # Gleaming Solar Forehead Uraeus Disc & Turquoise Scarab Gem
    b_parts.append(gcw.add_prim("sphere", "SphinxForeheadSunDisc", sun_gold, loc=hc + Vector((0.0, -0.56, 0.36)), scale=(0.14, 0.06, 0.14), segments=16, ring_count=10))
    b_parts.append(_add_faceted_crystal("SphinxForeheadGem", turquoise, hc + Vector((0.0, -0.60, 0.34)), 0.085, 0.055, 0.115, sides=6))
    # Alternating Lapis & Sun-Gold Striped Sweeping Nemes Wing-Folds framing head & cascading onto shoulders!
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        for si in range(7):
            u = si / 6.0
            smat = sun_gold if si % 2 == 0 else lapis
            z_top = hc.z + 0.40 - u * 0.18
            flare_x = 0.54 + 0.46 * math.sin(u * math.pi * 0.72)
            # Sweeping curved band from top/back of head out across flared nemes lappet and down onto chest shoulder!
            band_pts = [
                (sgn * (0.28 + 0.18 * u), hc.y + 0.46 - 0.10 * u, z_top + 0.06),
                (sgn * (flare_x * 0.92), hc.y + 0.10, z_top - 0.06 - u * 0.20),
                (sgn * (flare_x * 0.86), hc.y - 0.18, hc.z + 0.06 - u * 0.56),
                (sgn * (0.52 + 0.14 * (1.0 - u)), hc.y - 0.34, hc.z - 0.42 - u * 0.34),
            ]
            b_parts.append(gcw.build_loft_tube(
                f"SphinxNemesStripe_{stag}_{si}", smat, band_pts,
                [0.085, 0.115, 0.108, 0.086], n_seg=10, aspect_y=0.58,
            ))
    # Rear pleated nemes tail queue resting neatly down upper back
    b_parts.append(gcw.build_loft_tube("SphinxNemesRearQueue", lapis, [
        (0.0, hc.y + 0.48, hc.z + 0.10),
        (0.0, hc.y + 0.68, hc.z - 0.36),
        (0.0, hc.y + 0.82, hc.z - 0.82),
        (0.0, hc.y + 0.86, hc.z - 1.18),
    ], [0.34, 0.24, 0.16, 0.08], n_seg=14, aspect_y=0.65))
    for qi, qz in enumerate([-0.24, -0.54, -0.84, -1.08]):
        b_parts.append(gcw.add_prim("torus", f"SphinxNemesQueueGold_{qi}", sun_gold, loc=(0.0, hc.y + 0.62 + qi * 0.08, hc.z + qz), rot_deg=(12, 0, 0), major_radius=0.25 - qi * 0.045, minor_radius=0.028, major_segments=18, minor_segments=8))

    boss_body = _join_with_pivot(b_parts, "BossBody", pivot=(0.0, 0.0, 0.0), preserve_flat=False)

    # 2. BossCore — Glowing Rotating Faceted Sun-Crystal Orb floating before chest!
    #    Pivot at (0.0, -1.04, 2.48) -> Godot (0.0, 2.48, +1.04)
    core_piv = (0.0, -1.04, 2.48)
    cx, cy, cz = core_piv
    c_parts = [
        _add_faceted_crystal("SphinxCoreSunOrb", core_sun, (cx, cy, cz), 0.30, 0.30, 0.38, sides=8, bot_ratio=1.0),
        _add_faceted_crystal("SphinxCoreSunOrbRot", core_sun, (cx, cy, cz), 0.34, 0.26, 0.26, rot_deg=(0, 90, 22.5), sides=8, bot_ratio=1.0),
        gcw.add_prim("torus", "SphinxCoreRingA", sun_gold, loc=(cx, cy, cz), rot_deg=(68, 20, 0), major_radius=0.45, minor_radius=0.036, major_segments=26, minor_segments=8),
        gcw.add_prim("torus", "SphinxCoreRingB", turquoise, loc=(cx, cy, cz), rot_deg=(-64, -24, 0), major_radius=0.38, minor_radius=0.024, major_segments=22, minor_segments=6),
    ]
    for ki in range(6):
        ka = ki * math.tau / 6.0
        c_parts.append(_add_faceted_crystal(
            f"SphinxCoreRay_{ki}", feather_glow,
            (cx + math.cos(ka) * 0.42, cy + math.sin(ka) * 0.16, cz + math.sin(ka) * 0.34),
            0.068, 0.068, 0.13, rot_deg=(0, 0, math.degrees(ka)), sides=6,
        ))
    boss_core = _join_with_pivot(c_parts, "BossCore", pivot=core_piv, preserve_flat=True)

    # 3. BossCrownRing — Orbiting Golden Solar-Disc + Crescent Halo at Y_gd = 4.65m (Z_bl = 4.65m, overall top ~4.88m!)
    cr_piv = (0.0, -0.30, 4.65)
    crx, cry, crz = cr_piv
    cr_parts = [
        gcw.add_prim("torus", "SphinxHaloGoldMain", sun_gold, loc=(crx, cry, crz), major_radius=0.92, minor_radius=0.056, major_segments=36, minor_segments=10),
        gcw.add_prim("torus", "SphinxHaloTurqInner", turquoise, loc=(crx, cry, crz - 0.03), major_radius=0.76, minor_radius=0.030, major_segments=32, minor_segments=8),
        # Central floating Solar-Disc & Golden Crescent Crown Crest rising cleanly to Z ≈ 4.86m!
        gcw.add_prim("sphere", "SphinxCrownSunDisc", core_sun, loc=(crx, cry - 0.92, crz + 0.07), scale=(0.17, 0.08, 0.17), segments=18, ring_count=12),
    ]
    _add_crescent_3d(cr_parts, "SphinxCrownFrontCrescent", sun_gold, (crx, cry - 0.92, crz + 0.06), rot_deg=(0, 0, -90), radius=0.22, thick=0.042)
    for hi in range(6):
        ha = hi * math.tau / 6.0 + math.radians(30.0)
        hx = crx + math.cos(ha) * 0.92
        hy = cry + math.sin(ha) * 0.92
        if hi % 2 == 0:
            # Radiant golden solar disc orb
            cr_parts.append(gcw.add_prim("sphere", f"SphinxHaloSun_{hi}", core_sun, loc=(hx, hy, crz + 0.04), radius=0.105, segments=14, ring_count=10))
            cr_parts.append(gcw.add_prim("torus", f"SphinxHaloSunRim_{hi}", sun_gold, loc=(hx, hy, crz + 0.04), rot_deg=(90, 0, math.degrees(ha)), major_radius=0.135, minor_radius=0.022, major_segments=16, minor_segments=6))
        else:
            # Sculpted golden crescent moon emblem!
            _add_crescent_3d(cr_parts, f"SphinxHaloCrescent_{hi}", sun_gold, (hx, hy, crz + 0.05), rot_deg=(0, 0, math.degrees(ha) + 90.0), radius=0.135, thick=0.032)
            cr_parts.append(gcw.add_prim("sphere", f"SphinxHaloTurqGem_{hi}", turquoise, loc=(hx, hy, crz + 0.05), radius=0.050, segments=10, ring_count=6))
    boss_crown = _join_with_pivot(cr_parts, "BossCrownRing", pivot=cr_piv, preserve_flat=False)

    # 4 & 5. BossArmL (+X_bl) & BossArmR (-X_bl) — Articulated Feathered Solar Wings!
    #        Pivot at shoulder socket (±1.16, -0.02, 2.74) so WorldBoss._process X-rotation flaps smoothly!
    arm_objs = []
    for tag, sgn in (("BossArmL", 1.0), ("BossArmR", -1.0)):
        piv = (sgn * 1.16, -0.02, 2.74)
        px, py, pz = piv
        aparts = [
            # Ornate golden sun-disc & lapis shoulder pauldron centered on wing pivot
            gcw.add_prim("sphere", f"{tag}_ShoulderCap", lapis, loc=(px, py, pz), scale=(0.40, 0.42, 0.36), segments=18, ring_count=12),
            gcw.add_prim("torus", f"{tag}_ShoulderGoldRim", sun_gold, loc=(px + sgn * 0.06, py, pz), rot_deg=(0, sgn * 72, 0), major_radius=0.38, minor_radius=0.050, major_segments=22, minor_segments=8),
            gcw.add_prim("sphere", f"{tag}_ShoulderGem", turquoise, loc=(px + sgn * 0.24, py - 0.16, pz + 0.02), radius=0.12, segments=12, ring_count=8),
            # Graceful articulated golden wing-arm spar arching up & outward like a divine solar falcon!
            gcw.build_loft_tube(f"{tag}_WingSpar", sun_gold, [
                (px, py, pz),
                (px + sgn * 0.56, py + 0.14, pz + 0.48),
                (px + sgn * 1.24, py + 0.34, pz + 0.84),
                (px + sgn * 1.94, py + 0.50, pz + 0.72),
                (px + sgn * 2.38, py + 0.56, pz + 0.42),
            ], [0.145, 0.125, 0.105, 0.080, 0.045], n_seg=12),
            # Plush sandstone & cream upper wing covert cushion wrapping the leading edge cleanly
            gcw.build_loft_tube(f"{tag}_WingCovert", sand_gold, [
                (px + sgn * 0.16, py + 0.06, pz - 0.06),
                (px + sgn * 0.66, py + 0.20, pz + 0.34),
                (px + sgn * 1.28, py + 0.38, pz + 0.64),
                (px + sgn * 1.82, py + 0.50, pz + 0.54),
            ], [0.22, 0.24, 0.20, 0.12], n_seg=12, aspect_y=0.65),
        ]
        # Tier 1: 7 Majestic Long Primary Solar Wing Feathers (alternating glowing sun-gold, cream plush & lapis!)
        primary_cfgs = [
            ((0.36, 0.12, 0.14), (0.76, 0.34, -1.24), 0.22, cream_plush),
            ((0.68, 0.20, 0.38), (1.28, 0.48, -1.04), 0.24, sand_gold),
            ((1.00, 0.28, 0.62), (1.76, 0.60, -0.78), 0.25, feather_glow),
            ((1.30, 0.36, 0.76), (2.22, 0.70, -0.44), 0.25, lapis),
            ((1.58, 0.44, 0.78), (2.64, 0.76, -0.06), 0.24, feather_glow),
            ((1.88, 0.50, 0.68), (2.94, 0.80, 0.32), 0.22, sun_gold),
            ((2.16, 0.54, 0.52), (3.08, 0.82, 0.66), 0.18, feather_glow),
        ]
        for fi, (o0, o1, fw, fmat) in enumerate(primary_cfgs):
            p0 = (px + sgn * o0[0], py + o0[1], pz + o0[2])
            p1 = (px + sgn * o1[0], py + o1[1], pz + o1[2])
            aparts.append(_add_feather_blade(f"{tag}_PrimFeather_{fi}", fmat, p0, p1, width=fw, thickness=0.052, up_hint=Vector((0.0, 1.0, 0.0)), arch=0.07))

        # Tier 2: 5 Shorter Overlapping Lapis & Turquoise Secondary Covert Feathers for rich Miyazaki depth!
        sec_cfgs = [
            ((0.38, 0.04, 0.12), (0.68, 0.18, -0.58), 0.18, lapis),
            ((0.72, 0.12, 0.38), (1.16, 0.30, -0.40), 0.19, turquoise),
            ((1.06, 0.22, 0.60), (1.60, 0.42, -0.18), 0.20, lapis),
            ((1.38, 0.30, 0.70), (2.02, 0.52, 0.08), 0.19, terracotta),
            ((1.70, 0.38, 0.64), (2.36, 0.58, 0.30), 0.17, sun_gold),
        ]
        for si, (o0, o1, fw, fmat) in enumerate(sec_cfgs):
            p0 = (px + sgn * o0[0], py + o0[1], pz + o0[2])
            p1 = (px + sgn * o1[0], py + o1[1], pz + o1[2])
            aparts.append(_add_feather_blade(f"{tag}_SecFeather_{si}", fmat, p0, p1, width=fw, thickness=0.046, up_hint=Vector((0.0, 1.0, 0.0)), arch=0.04))

        arm_objs.append(_join_with_pivot(aparts, tag, pivot=piv, preserve_flat=False))

    objs = [boss_body, boss_core, boss_crown, arm_objs[0], arm_objs[1]]
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name="BossSunSphinx_AO",
        size=1024,
        samples=16,
        ao_node_samples=16,
        distance=0.58,
        multiply_into_albedo=False,
        skip_mat_keywords=("core", "glow", "eye", "spark"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = boss_body
    out_path = os.path.join(CUSTOM_DIR, "boss_sun_sphinx.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_materials="EXPORT",
    )
    print(f"[ROUND61] Exported custom/boss_sun_sphinx.glb ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 2. assets/models/custom/ghibli_konpeito_meteor_crystal.glb
#    Fallen Konpeito Starfall Meteor Cluster (~1.65m tall, base grounded Z=0)
#    Dark warm meteoric stone crater ring holding 3 giant luminous spiked
#    Konpeito sugar-star crystals (pastel sakura-pink, mint-aqua, radiant
#    butter-gold) surrounded by tiny glowing candy-star shards (KonpeitoStar_*)
# ===========================================================================
def build_ghibli_konpeito_meteor_crystal():
    gcw.clear_scene()
    meteor_dk = gcw.gmat("KonpeitoStar_MeteorStone", (0.23, 0.19, 0.24), roughness=0.84)
    meteor_warm = gcw.gmat("KonpeitoStar_MeteorWarmRock", (0.37, 0.29, 0.30), roughness=0.78)
    vein_glow = gcw.gmat(
        "KonpeitoStar_ImpactVein", (1.00, 0.68, 0.28), roughness=0.20,
        emission_srgb=(1.00, 0.58, 0.20), emission_strength=1.65,
    )
    sakura_pink = gcw.gmat(
        "KonpeitoStar_SakuraPink", (1.00, 0.44, 0.72), roughness=0.14, coat=0.72,
        emission_srgb=(1.00, 0.36, 0.66), emission_strength=0.95,
    )
    mint_aqua = gcw.gmat(
        "KonpeitoStar_MintAqua", (0.20, 0.92, 0.78), roughness=0.14, coat=0.72,
        emission_srgb=(0.14, 0.86, 0.74), emission_strength=0.95,
    )
    butter_gold = gcw.gmat(
        "KonpeitoStar_ButterGold", (1.00, 0.84, 0.24), roughness=0.12, coat=0.74,
        emission_srgb=(1.00, 0.76, 0.16), emission_strength=1.10,
    )
    sugar_glaze = _make_translucent_mat(
        "KonpeitoStar_SugarGlaze", (0.99, 0.95, 0.84), alpha=0.72, roughness=0.08, coat=0.82,
        emission_srgb=(1.00, 0.92, 0.70), emission_strength=0.75,
    )

    parts = []
    rng = random.Random(6102)

    # 1. Dark Warm Meteoric Stone Crater Ring Base (grounded cleanly at Z = 0.0!)
    #    Low sculpted crater bowl floor + jagged boulder ring (radius ~0.78..0.92m)
    crater_prof = [
        (0.015, 0.000),
        (0.760, 0.000),
        (0.880, 0.065),
        (0.800, 0.220),
        (0.660, 0.285),
        (0.490, 0.190),
        (0.320, 0.145),
        (0.015, 0.135),
    ]
    crater_ring = ch.build_lathe_shell("MeteorCraterBase", meteor_dk, crater_prof, n_seg=28, cap_bot=True, cap_top=True)
    for v in crater_ring.data.vertices:
        if v.co.z > 0.025:
            ang = math.atan2(v.co.y, v.co.x)
            wob = 0.055 * math.sin(ang * 5.0) + 0.035 * math.cos(ang * 9.0 + 0.6)
            v.co.x *= (1.0 + wob * 0.45)
            v.co.y *= (1.0 + wob * 0.45)
            v.co.z = max(0.0, v.co.z + wob * 0.38)
    crater_ring.data.update()
    for p in crater_ring.data.polygons:
        p.use_smooth = False
    parts.append(crater_ring)

    # Glowing amber-gold starfall crater heart glowing softly inside the stone basin!
    parts.append(gcw.add_prim("cyl", "MeteorCraterGlowBed", vein_glow, loc=(0.0, 0.0, 0.148), radius=0.45, depth=0.04, vertices=22))

    # 12 Sculpted Meteoric Stone Crater Rim Boulders + Glowing Impact Veins grounded cleanly at Z=0.0!
    for ri in range(12):
        a = (ri / 12.0) * math.tau + rng.uniform(-0.10, 0.10)
        rad = rng.uniform(0.64, 0.80)
        bx, by = math.cos(a) * rad, math.sin(a) * rad
        bh = rng.uniform(0.16, 0.30)
        parts.append(_add_rock_boulder(
            f"MeteorRimRock_{ri}", meteor_warm if ri % 3 == 0 else meteor_dk,
            (bx, by, bh * 0.62), scale=(rng.uniform(0.18, 0.27), rng.uniform(0.16, 0.24), bh),
            seed=6140 + ri, wob=0.22, z_floor=0.0,
        ))
        if ri % 2 == 0:
            # Glowing meteoric fracture vein radiating between rim boulders!
            p0 = (math.cos(a + 0.22) * 0.44, math.sin(a + 0.22) * 0.44, 0.15)
            p1 = (math.cos(a + 0.22) * 0.80, math.sin(a + 0.22) * 0.80, 0.07)
            parts.append(_add_strut(f"MeteorVein_{ri}", vein_glow, p0, p1, radius=0.028, r_top=0.012, vertices=6))

    # 2. THREE GIANT LUMINOUS SPIKED KONPEITO SUGAR-STAR CRYSTALS (reaching ~1.65m tall!)
    #    Each crystal grows on a faceted crystal stalk emerging from the meteor crater heart
    #    and blooms into an unmistakable giant spiky luminous Studio Ghibli Konpeito star cluster!

    # (A) Hero Center-Tall RADIANT BUTTER-GOLD Konpeito Crystal Spire (top reaches Z = 1.65m!)
    parts.append(_add_crystal_spike(
        "KonpeitoGoldStalk", butter_gold,
        (0.00, 0.04, 0.12), (-0.02, 0.02, 1.38), r_base=0.24, r_mid=0.20, sides=6,
    ))
    _add_konpeito_sugar_crystal(
        parts, "KonpeitoHeroGoldTop", butter_gold, sugar_glaze,
        loc=(-0.02, 0.02, 1.24), radius=0.33, rot_deg=(12, -8, 18), faceted=True, n_spikes=14,
    )
    _add_konpeito_sugar_crystal(
        parts, "KonpeitoHeroGoldMid", butter_gold, None,
        loc=(0.04, 0.08, 0.72), radius=0.25, rot_deg=(-16, 22, 42), faceted=True, n_spikes=12,
    )

    # (B) Left-Front Tilted PASTEL SAKURA-PINK Giant Konpeito Sugar-Star Crystal (~1.16m tall!)
    parts.append(_add_crystal_spike(
        "KonpeitoPinkStalk", sakura_pink,
        (-0.20, -0.14, 0.12), (-0.42, -0.24, 1.02), r_base=0.20, r_mid=0.16, sides=6,
    ))
    _add_konpeito_sugar_crystal(
        parts, "KonpeitoHeroPink", sakura_pink, sugar_glaze,
        loc=(-0.38, -0.22, 0.88), radius=0.28, rot_deg=(18, -24, 14), faceted=True, n_spikes=14,
    )

    # (C) Right-Front Tilted MINT-AQUA Giant Konpeito Sugar-Star Crystal (~1.06m tall!)
    parts.append(_add_crystal_spike(
        "KonpeitoAquaStalk", mint_aqua,
        (0.22, -0.12, 0.12), (0.44, -0.18, 0.94), r_base=0.19, r_mid=0.15, sides=6,
    ))
    _add_konpeito_sugar_crystal(
        parts, "KonpeitoHeroAqua", mint_aqua, sugar_glaze,
        loc=(0.40, -0.16, 0.80), radius=0.26, rot_deg=(-14, 28, -20), faceted=True, n_spikes=14,
    )

    # Secondary translucent flanking crystal shards springing out of the meteor heart
    shard_specs = [
        ((-0.08, 0.24, 0.14), (-0.18, 0.50, 0.68), 0.11, sakura_pink),
        ((0.18, 0.22, 0.14), (0.38, 0.44, 0.62), 0.10, mint_aqua),
        ((0.02, -0.26, 0.14), (0.04, -0.52, 0.56), 0.11, butter_gold),
    ]
    for si, (sp0, sp1, srad, smat) in enumerate(shard_specs):
        parts.append(_add_crystal_spike(f"KonpeitoFlankCrystal_{si}", smat, sp0, sp1, r_base=srad, r_mid=srad * 0.72, sides=6))

    # 3. Tiny Glowing Konpeito Candy-Star Shards (Pass 2: perched visibly atop crater rim boulders + outside rim at Z>=0.07 + 4 floating!)
    mini_spots = [
        # Perched visibly along top/outer slopes of meteor crater boulders
        ((-0.58, -0.50, 0.30), 0.095, sakura_pink, (10, 22, 15)),
        ((0.60, -0.46, 0.31), 0.098, butter_gold, (-14, 18, 40)),
        ((-0.68, 0.28, 0.30), 0.092, mint_aqua, (20, -12, 30)),
        ((0.66, 0.32, 0.31), 0.094, sakura_pink, (-18, -22, 55)),
        ((0.02, -0.68, 0.29), 0.092, mint_aqua, (12, 16, -25)),
        ((-0.34, 0.64, 0.30), 0.090, butter_gold, (-10, 24, 12)),
        ((0.36, 0.62, 0.30), 0.090, sakura_pink, (16, -18, 60)),
        # Scattered glowing candy-stars resting right at ground edge outside the crater ring (Z = 0.08 -> super visible!)
        ((-0.82, -0.42, 0.09), 0.086, butter_gold, (8, -14, 22)),
        ((0.80, -0.38, 0.09), 0.086, sakura_pink, (-12, 20, -15)),
        ((-0.26, -0.84, 0.09), 0.088, sakura_pink, (14, 12, 32)),
        ((0.30, -0.82, 0.09), 0.088, mint_aqua, (-16, -10, 48)),
        # 4 Tiny magical floating starlight Konpeito candy-star motes orbiting gently beside the crystals!
        ((-0.58, -0.02, 1.24), 0.078, sakura_pink, (18, 32, 10)),
        ((0.56, 0.06, 1.18), 0.078, mint_aqua, (-22, 14, 42)),
        ((0.24, -0.34, 1.38), 0.074, butter_gold, (14, -26, 20)),
        ((-0.26, 0.32, 1.34), 0.072, mint_aqua, (-16, 28, -30)),
    ]
    for mi, (mloc, mrad, mmat, mrot) in enumerate(mini_spots):
        _add_konpeito_sugar_crystal(parts, f"KonpeitoMiniShard_{mi}", mmat, None, mloc, radius=mrad, rot_deg=mrot, faceted=True, n_spikes=10)

    joined = _join_with_pivot(parts, "KonpeitoMeteorCluster", pivot=(0.0, 0.0, 0.0), preserve_flat=True)
    gpu_utils.bake_ao_and_wire_gltf(
        [joined],
        img_name="GhibliKonpeitoMeteorCrystal_AO",
        size=1024,
        samples=16,
        ao_node_samples=16,
        distance=0.36,
        multiply_into_albedo=False,
        skip_mat_keywords=("sakura", "mint", "butter", "glaze", "vein"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    out_path = os.path.join(CUSTOM_DIR, "ghibli_konpeito_meteor_crystal.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_materials="EXPORT",
    )
    print(f"[ROUND61] Exported custom/ghibli_konpeito_meteor_crystal.glb ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 3. assets/models/custom/ghibli_desert_sun_sail_pad.glb
#    Oasis Sun-Sail Wind Launcher:
#      - ~2.8m diameter circular gilded sandstone pedestal (r=1.40m, grounded Z=0)
#      - Wide open walkable front platform (-Y_bl = +Z_gd) with glowing turquoise wind compass
#      - ~3.4m tall billowing crimson-and-gold woven cloth wind-sail mast + brass
#        wind-vane anchored cleanly at the back edge (+Y_bl = -Z_gd)!
#    Materials: SunSail_* ONLY
# ===========================================================================
def build_ghibli_desert_sun_sail_pad():
    gcw.clear_scene()
    sandstone = gcw.gmat("SunSail_Sandstone", (0.91, 0.78, 0.56), roughness=0.72)
    sand_trim = gcw.gmat("SunSail_SandstoneTrim", (0.76, 0.58, 0.36), roughness=0.76)
    brass = gcw.gmat("SunSail_BrassGold", (0.96, 0.78, 0.24), roughness=0.22, metallic=0.78, coat=0.22)
    cedar = gcw.gmat("SunSail_CedarWood", (0.52, 0.31, 0.16), roughness=0.60)
    crimson = gcw.gmat("SunSail_CrimsonCloth", (0.85, 0.15, 0.18), roughness=0.62, double_sided=True)
    gold_weave = gcw.gmat("SunSail_GoldWeave", (0.98, 0.80, 0.28), roughness=0.38, metallic=0.32, double_sided=True)
    turq_tile = gcw.gmat("SunSail_TurquoiseTile", (0.14, 0.76, 0.78), roughness=0.24, coat=0.36)
    wind_glow = gcw.gmat(
        "SunSail_WindGlow", (0.28, 0.96, 0.92), roughness=0.12, coat=0.62,
        emission_srgb=(0.22, 0.92, 0.88), emission_strength=2.30,
    )
    rope = gcw.gmat("SunSail_HempRope", (0.84, 0.70, 0.46), roughness=0.84)

    parts = []

    # 1. Circular 2.8m Diameter Gilded Sandstone Pedestal (r = 1.40m, flat walkable top deck at Z = 0.20m!)
    pad_prof = [
        (0.020, 0.000),
        (1.400, 0.000),
        (1.400, 0.075),
        (1.320, 0.130),
        (1.250, 0.200),
        (0.020, 0.200),
    ]
    parts.append(ch.build_lathe_shell("SunSailPedestalStone", sandstone, pad_prof, n_seg=36, cap_bot=True, cap_top=True))
    # Gilded brass outer step ring + flush inner deck trim ring
    parts.append(gcw.add_prim("torus", "SunSailPadBrassOuter", brass, loc=(0.0, 0.0, 0.128), major_radius=1.325, minor_radius=0.028, major_segments=36, minor_segments=8))
    parts.append(gcw.add_prim("torus", "SunSailPadBrassInner", brass, loc=(0.0, 0.0, 0.204), major_radius=1.08, minor_radius=0.022, major_segments=36, minor_segments=8))
    parts.append(gcw.add_prim("torus", "SunSailPadTurqRing", turq_tile, loc=(0.0, 0.0, 0.203), major_radius=0.92, minor_radius=0.036, major_segments=36, minor_segments=8))

    # Recessed Glowing Turquoise-and-Gold 8-Point Oasis Wind-Rose Compass centered on walkable front deck!
    parts.append(gcw.add_prim("cyl", "SunSailCompassDisc", turq_tile, loc=(0.0, -0.08, 0.206), radius=0.46, depth=0.016, vertices=24))
    parts.append(gcw.add_prim("torus", "SunSailCompassBrass", brass, loc=(0.0, -0.08, 0.214), major_radius=0.46, minor_radius=0.020, major_segments=28, minor_segments=8))
    parts.append(gcw.add_prim("cyl", "SunSailCompassGlow", wind_glow, loc=(0.0, -0.08, 0.215), radius=0.18, depth=0.014, vertices=20))
    for ri in range(8):
        ra = ri * math.tau / 8.0
        r_len = 0.84 if ri % 2 == 0 else 0.62
        p0 = (math.cos(ra) * 0.22, -0.08 + math.sin(ra) * 0.22, 0.214)
        p1 = (math.cos(ra) * r_len, -0.08 + math.sin(ra) * r_len, 0.214)
        parts.append(_add_strut(f"SunSailCompassRay_{ri}", brass if ri % 2 == 0 else wind_glow, p0, p1, radius=0.032 if ri % 2 == 0 else 0.020, r_top=0.008, vertices=6))

    # 8 Gilded Sandstone Edge Brackets around pedestal perimeter (low, flush at Z <= 0.22m so walkable!)
    for bi in range(8):
        ba = bi * math.tau / 8.0 + math.radians(22.5)
        parts.append(gcw.add_prim(
            "cube", f"SunSailEdgeBracket_{bi}", sand_trim,
            loc=(math.cos(ba) * 1.32, math.sin(ba) * 1.32, 0.115),
            rot_deg=(0, 0, math.degrees(ba)),
            scale=(0.14, 0.22, 0.16), bevel=0.02,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"SunSailEdgeStud_{bi}", brass,
            loc=(math.cos(ba) * 1.38, math.sin(ba) * 1.38, 0.145),
            radius=0.036, segments=10, ring_count=6,
        ))

    # Low Carved Rear Guard Curb + Twin Glowing Brass Oasis Corner Bollards strictly along the BACK edge (+Y_bl)!
    # Entire front 220 degrees (-Y_bl) remains WIDE OPEN & flat so players walk right onto the pad!
    curb_pts = [
        (math.cos(math.radians(a)) * 1.24, math.sin(math.radians(a)) * 1.24, 0.275)
        for a in [24.0 + 132.0 * k / 16.0 for k in range(17)]
    ]
    parts.append(gcw.build_loft_tube("SunSailRearCurb", sand_trim, curb_pts, [0.095] * len(curb_pts), n_seg=10, aspect_y=0.82))
    parts.append(gcw.build_loft_tube("SunSailRearCurbBrass", brass, [(p[0], p[1], p[2] + 0.075) for p in curb_pts], [0.026] * len(curb_pts), n_seg=8))

    bollard_locs = [(-1.08, 0.56), (1.08, 0.56)]
    for bi, (bx, by) in enumerate(bollard_locs):
        parts.extend([
            gcw.add_prim("cyl", f"SunSailBollardBase_{bi}", sand_trim, loc=(bx, by, 0.34), radius=0.14, depth=0.30, vertices=14),
            gcw.add_prim("cyl", f"SunSailBollardNeck_{bi}", brass, loc=(bx, by, 0.52), radius=0.095, depth=0.12, vertices=14),
            gcw.add_prim("sphere", f"SunSailBollardGlow_{bi}", wind_glow, loc=(bx, by, 0.64), scale=(0.088, 0.088, 0.110), segments=14, ring_count=10),
            gcw.add_prim("cone", f"SunSailBollardCap_{bi}", brass, loc=(bx, by, 0.78), radius1=0.110, radius2=0.015, depth=0.14, vertices=12),
        ])

    # 2. 3.4m Tall Timber & Brass Wind-Sail Mast Anchored Cleanly at Back Edge (X=0.0, Y=+1.06)!
    my = 1.06
    # Heavy carved sandstone-and-brass mast socket pedestal at rear edge
    parts.extend([
        gcw.add_prim("cyl", "SunSailMastSocketStone", sand_trim, loc=(0.0, my, 0.34), radius=0.28, depth=0.38, vertices=16),
        gcw.add_prim("torus", "SunSailMastSocketBrass", brass, loc=(0.0, my, 0.52), major_radius=0.22, minor_radius=0.042, major_segments=20, minor_segments=8),
        # Tall warm desert cedar wind-sail mast rising to Z = 3.22m (wind-vane finial reaches Z = 3.44m!)
        _add_strut("SunSailMainMast", cedar, (0.0, my, 0.20), (0.0, my + 0.04, 3.20), radius=0.105, r_top=0.052, vertices=16),
        # Twin angled wooden rear brace struts anchoring mast solidly into rear curb
        _add_strut("SunSailBraceL", cedar, (-0.52, 0.96, 0.24), (-0.06, my + 0.01, 1.18), radius=0.046, r_top=0.036, vertices=10),
        _add_strut("SunSailBraceR", cedar, (0.52, 0.96, 0.24), (0.06, my + 0.01, 1.18), radius=0.046, r_top=0.036, vertices=10),
    ])
    # Hammered brass reinforcing mast bands
    for ri, rz in enumerate([0.96, 1.56, 2.18, 2.74, 3.12]):
        r_m = 0.105 + (0.052 - 0.105) * ((rz - 0.20) / 3.00)
        parts.append(gcw.add_prim("torus", f"SunSailMastBand_{ri}", brass, loc=(0.0, my + 0.04 * (rz / 3.20), rz), major_radius=r_m + 0.008, minor_radius=0.022, major_segments=18, minor_segments=8))

    # Sweeping Upper Cross-Yardarm & Lower Boom Spar holding the billowing desert wind-sail high above the platform!
    yard_top_pts = [(-1.14, my - 0.06, 2.72), (-0.56, my - 0.04, 2.94), (0.0, my - 0.02, 3.02), (0.56, my - 0.04, 2.94), (1.14, my - 0.06, 2.72)]
    yard_bot_pts = [(-1.02, my - 0.10, 1.38), (-0.50, my - 0.08, 1.32), (0.0, my - 0.06, 1.30), (0.50, my - 0.08, 1.32), (1.02, my - 0.10, 1.38)]
    parts.append(gcw.build_loft_tube("SunSailTopYardarm", cedar, yard_top_pts, [0.036, 0.052, 0.060, 0.052, 0.036], n_seg=12))
    parts.append(gcw.build_loft_tube("SunSailBotBoom", cedar, yard_bot_pts, [0.032, 0.042, 0.048, 0.042, 0.032], n_seg=12))
    # Brass finials capping both ends of the yardarm & boom!
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("sphere", f"SunSailYardTip_{sgn}", brass, loc=(sgn * 1.16, my - 0.06, 2.71), radius=0.056, segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"SunSailBoomTip_{sgn}", brass, loc=(sgn * 1.04, my - 0.10, 1.38), radius=0.046, segments=12, ring_count=8))
        # Rigging ropes tying sail boom corners down cleanly to rear oasis bollards!
        parts.append(_add_strut(f"SunSailRope_{sgn}", rope, (sgn * 1.02, my - 0.10, 1.36), (sgn * 1.08, 0.56, 0.52), radius=0.015, vertices=8))
        parts.append(_add_strut(f"SunSailTopRope_{sgn}", rope, (sgn * 1.08, my - 0.06, 2.74), (0.0, my + 0.04, 3.16), radius=0.012, vertices=8))

    # 3. Billowing Crimson-and-Gold Woven Cloth Wind-Sail (swelling smoothly forward in the oasis breeze!)
    #    Clear height Z = 1.32..3.00m so heroes stand completely unobstructed underneath & in front!
    def _eval_sail_pt(u, v):
        """u in [-1, 1] across width, v in [0, 1] bottom-to-top."""
        z_bot = 1.30 + 0.08 * (u * u)
        z_top = 3.02 - 0.30 * (u * u)
        z = z_bot + (z_top - z_bot) * v
        hw = 1.02 + 0.12 * v + 0.06 * math.sin(v * math.pi)
        x = u * hw
        # Dramatic Studio Ghibli wind-filled billow swelling forward (-Y_bl)!
        billow = 0.52 * math.sin(v * math.pi) * (0.38 + 0.62 * math.cos(u * math.pi * 0.5))
        ripple = 0.032 * math.sin(u * math.pi * 3.0) * math.sin(v * math.pi)
        y = (my - 0.08) - billow - ripple
        return Vector((x, y, z))

    sail_mesh = bpy.data.meshes.new("SunSailBillowCloth_Mesh")
    sail_obj = bpy.data.objects.new("SunSailBillowCloth", sail_mesh)
    gcw.link_obj(sail_obj)
    bm = bmesh.new()
    nu_s, nv_s = 18, 14
    s_grid = [[bm.verts.new(_eval_sail_pt(-1.0 + 2.0 * iu / nu_s, iv / float(nv_s))) for iu in range(nu_s + 1)] for iv in range(nv_s + 1)]
    for iv in range(nv_s):
        for iu in range(nu_s):
            bm.faces.new((s_grid[iv][iu], s_grid[iv][iu + 1], s_grid[iv + 1][iu + 1], s_grid[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(sail_mesh)
    bm.free()
    sail_obj.data.materials.append(crimson)
    sol_s = sail_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol_s.thickness = 0.028
    sol_s.offset = 0.0
    _apply_mods(sail_obj)
    gcw.set_smooth(sail_obj)
    parts.append(sail_obj)

    # Woven Champagne-Gold Border Piping & Turquoise Decorative Stripes hugging the billowing sail contour!
    for v_band, bmat, brad in [(0.04, gold_weave, 0.032), (0.14, turq_tile, 0.024), (0.86, turq_tile, 0.024), (0.96, gold_weave, 0.032)]:
        bpts = [_eval_sail_pt(-1.0 + 2.0 * k / 16.0, v_band) for k in range(17)]
        parts.append(gcw.build_loft_tube(f"SunSailHStripe_{int(v_band*100)}", bmat, bpts, [brad] * len(bpts), n_seg=8, aspect_y=0.68))
    for u_edge in (-1.0, 1.0):
        epts = [_eval_sail_pt(u_edge, k / 12.0) for k in range(13)]
        parts.append(gcw.build_loft_tube(f"SunSailVBorder_{u_edge}", gold_weave, epts, [0.034] * len(epts), n_seg=8))

    # Radiant Sculpted Golden Sun Emblem sewn cleanly onto BOTH front & back faces of the billowing sail (Pass 2: contoured to sail curve!)
    sun_ctr = _eval_sail_pt(0.0, 0.52)
    for y_side, stag_s in [(-0.014, "F"), (0.014, "B")]:
        sc_side = sun_ctr + Vector((0.0, y_side, 0.0))
        parts.append(gcw.add_prim("cyl", f"SunSailEmblemDisc_{stag_s}", gold_weave, loc=sc_side, rot_deg=(90, 0, 0), radius=0.24, depth=0.032, vertices=22))
        parts.append(gcw.add_prim("torus", f"SunSailEmblemRing_{stag_s}", brass, loc=sc_side, rot_deg=(90, 0, 0), major_radius=0.32, minor_radius=0.024, major_segments=26, minor_segments=8))
        parts.append(gcw.add_prim("sphere", f"SunSailEmblemCenter_{stag_s}", wind_glow, loc=sc_side + Vector((0.0, y_side * 0.6, 0.0)), scale=(0.11, 0.032, 0.11), segments=14, ring_count=8))
        for si in range(12):
            sa = si * math.tau / 12.0
            dx_in, dz_in = math.cos(sa) * 0.31, math.sin(sa) * 0.31
            dx_out, dz_out = math.cos(sa) * 0.52, math.sin(sa) * 0.52
            p_in = _eval_sail_pt(dx_in / 1.12, max(0.10, min(0.90, 0.52 + dz_in / 1.68))) + Vector((0.0, y_side * 1.15, 0.0))
            p_out = _eval_sail_pt(dx_out / 1.12, max(0.10, min(0.90, 0.52 + dz_out / 1.68))) + Vector((0.0, y_side * 1.15, 0.0))
            parts.append(_add_strut(f"SunSailSunRay_{stag_s}_{si}", gold_weave, p_in, p_out, radius=0.030, r_top=0.009, vertices=6))

    # Fluttering Golden Tassels along the bottom boom of the sail!
    for ti in range(7):
        tu = -0.84 + ti * 0.28
        tp = _eval_sail_pt(tu, 0.0)
        parts.append(gcw.add_prim("cone", f"SunSailTassel_{ti}", gold_weave, loc=(tp.x, tp.y, tp.z - 0.095), radius1=0.046, radius2=0.014, depth=0.14, vertices=10))

    # 4. Ornate Brass Wind-Vane & Sun-Tail Finial at Mast Peak (Z = 3.16..3.42m — ~3.4m spec!)
    vx, vy, vz = 0.0, my + 0.04, 3.22
    parts.extend([
        gcw.add_prim("sphere", "SunSailVaneHub", brass, loc=(vx, vy, vz), radius=0.084, segments=14, ring_count=10),
        gcw.add_prim("cone", "SunSailVaneSpire", brass, loc=(vx, vy, vz + 0.12), radius1=0.040, radius2=0.008, depth=0.16, vertices=10),
        # Sweeping horizontal brass wind-vane arrow facing forward (-Y_bl) with sun-feather tail!
        _add_strut("SunSailVaneShaft", brass, (vx, vy + 0.44, vz), (vx, vy - 0.52, vz), radius=0.022, vertices=10),
        gcw.add_prim("cone", "SunSailVaneArrow", brass, loc=(vx, vy - 0.56, vz), rot_deg=(90, 0, 0), radius1=0.085, radius2=0.010, depth=0.22, vertices=4),
        gcw.add_prim("cube", "SunSailVaneTailFin", crimson, loc=(vx, vy + 0.36, vz), scale=(0.024, 0.28, 0.20), bevel=0.006),
        gcw.add_prim("torus", "SunSailVaneTailRim", brass, loc=(vx, vy + 0.36, vz), rot_deg=(0, 90, 0), major_radius=0.11, minor_radius=0.018, major_segments=16, minor_segments=6),
    ])
    # 4-Cup Brass Anemometer Cross just below the arrow!
    for ai in range(4):
        aa = ai * math.pi * 0.5 + math.pi * 0.25
        ax, ay = vx + math.cos(aa) * 0.28, vy + math.sin(aa) * 0.28
        parts.append(_add_strut(f"SunSailAnemArm_{ai}", brass, (vx, vy, vz - 0.12), (ax, ay, vz - 0.12), radius=0.012, vertices=8))
        parts.append(gcw.add_prim("sphere", f"SunSailAnemCup_{ai}", turq_tile if ai % 2 == 0 else brass, loc=(ax, ay, vz - 0.12), radius=0.048, segments=10, ring_count=6))

    gcw.export_static_glb(
        parts, "ghibli_desert_sun_sail_pad.glb", "GhibliDesertSunSailPad_AO", 1024, 0.45,
        mul_ao=False, join_all=True, skip_mat_keywords=("glow",),
    )


# ===========================================================================
# 4. assets/models/heroes_female/NausicaaOasisDancer.glb — 27th Female Outfit
#    Golden Oasis Desert Princess: vibrant turquoise & warm champagne-gold
#    layered desert tunic dress, crimson-gold pearl coin waist sash, airy
#    pastel-gold shoulder scarves, golden bangles & curled-toe embroidered
#    desert slippers (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_nausicaa_oasis_arms(mats):
    """Airy champagne-gold puffed cap sleeves, graceful bare warm forearms adorned w/ gleaming golden bangles & chibi hands!"""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        u_dir = (E - S).normalized()
        l_dir = (W - E).normalized()

        # Airy pastel-gold draped shoulder-puff sleeve cap + golden trim ring
        arm_parts.append(ch.add_prim("sphere", f"OasisPuffSh_{side}", mats["primary_light"], loc=S, scale=(0.094, 0.088, 0.086), segments=16, ring_count=10))
        arm_parts.append(ch.build_loft_tube(
            f"OasisPuffTrim_{side}", mats["bronze"],
            [S + u_dir * 0.056, S + u_dir * 0.072], [0.068, 0.062], n_seg=14,
        ))
        # Warm smooth bare arms from mid-bicep to wrist
        pts_u = [S.lerp(E, k / 4.0) for k in range(1, 5)]
        arm_parts.append(ch.build_loft_tube(f"OasisUpperArm_{side}", mats["skin"], pts_u, [0.058, 0.054, 0.050, 0.048], n_seg=16))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"OasisLowerArm_{side}", mats["skin"], pts_l, [0.048, 0.045, 0.043, 0.042, 0.042], n_seg=16))
        # Stacked Gleaming Golden Oasis Upper-Arm & Wrist Bangles + tiny turquoise gem bead!
        q_u = u_dir.to_track_quat("Z", "Y").to_euler()
        q_l = l_dir.to_track_quat("Z", "Y").to_euler()
        arm_parts.append(ch.add_prim("torus", f"OasisArmlet_{side}", mats["bronze"], loc=S.lerp(E, 0.62), rot=q_u, major_radius=0.056, minor_radius=0.011, major_segments=18, minor_segments=8))
        for bi, frac in enumerate([0.72, 0.84, 0.94]):
            bp = E.lerp(W, frac)
            arm_parts.append(ch.add_prim(
                "torus", f"OasisBangle_{side}_{bi}", mats["bronze"] if bi != 1 else mats["primary"],
                loc=bp, rot=q_l, major_radius=0.048 + 0.002 * bi, minor_radius=0.009,
                major_segments=18, minor_segments=8,
            ))
        # Cute chibi hands
        H_ctr = W + l_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"OasisHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"OasisFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"OasisFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"OasisFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_nausicaa_oasis_legs(mats):
    """Flowing champagne-gold silk desert trousers, golden anklets & royal CURLED-TOE embroidered desert slippers (grounded Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "OasisHipSilk", mats["primary_light"], loc=(0.0, 0.0, 0.58), scale=(0.188, 0.158, 0.115), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        # Soft billowing champagne-gold silk desert trousers tapering cleanly at golden ankle cuff!
        leg_parts.append(ch.build_loft_tube(
            f"OasisSilkTrouser_{side}", mats["primary_light"],
            [(lx, 0.0, 0.58), (lx, 0.0, 0.40), (lx, 0.0, 0.24), (lx, 0.0, 0.145)],
            [0.088, 0.092, 0.082, 0.062], n_seg=18,
        ))
        # Gleaming golden ankle cuffs & delicate bare ankle peek
        leg_parts.append(ch.add_prim("torus", f"OasisAnkletHi_{side}", mats["bronze"], loc=(lx, 0.0, 0.155), major_radius=0.066, minor_radius=0.012, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(f"OasisAnkleSkin_{side}", mats["skin"], [(lx, 0.0, 0.150), (lx, 0.0, 0.085)], [0.056, 0.058], n_seg=14))
        # Embroidered Desert Princess CURLED-TOE Slippers (ruby-terracotta velvet w/ gleaming golden upturned curled toes & turquoise pearls!)
        leg_parts.append(ch.add_prim("cyl", f"OasisSlipperSoleR_{side}", mats["bronze"], loc=(lx, 0.002, 0.018), radius=0.072, depth=0.036, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"OasisSlipperSoleF_{side}", mats["bronze"], loc=(lx, -0.072, 0.018), radius=0.068, depth=0.036, vertices=18))
        leg_parts.append(ch.add_prim("sphere", f"OasisSlipperBody_{side}", mats["leather"], loc=(lx, -0.036, 0.058), scale=(0.074, 0.114, 0.056), segments=18, ring_count=12))
        leg_parts.append(ch.add_prim("torus", f"OasisSlipperCollar_{side}", mats["bronze"], loc=(lx, -0.005, 0.092), rot=(math.radians(14), 0, 0), major_radius=0.066, minor_radius=0.011, major_segments=18, minor_segments=8))
        # Iconic upward-curled pointed Arabian/Ghibli slipper toe tip + tiny golden bell pearl!
        curl_pts = [
            (lx, -0.118, 0.052),
            (lx, -0.172, 0.068),
            (lx, -0.194, 0.112),
            (lx, -0.174, 0.146),
        ]
        leg_parts.append(ch.build_loft_tube(f"OasisSlipperCurl_{side}", mats["leather"], curl_pts, [0.044, 0.030, 0.018, 0.010], n_seg=12))
        leg_parts.append(ch.add_prim("sphere", f"OasisSlipperGoldTip_{side}", mats["bronze"], loc=(lx, -0.170, 0.152), radius=0.018, segments=10, ring_count=6))
        leg_parts.append(ch.add_prim("sphere", f"OasisSlipperGem_{side}", mats["gem"], loc=(lx, -0.094, 0.098), radius=0.018, segments=10, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_nausicaa_oasis_dancer_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    roster._set_mat_color(mats["primary"], (0.10, 0.72, 0.76), roughness=0.44, metallic=0.06)       # Vibrant Oasis Turquoise tunic dress
    roster._set_mat_color(mats["primary_light"], (0.98, 0.90, 0.68), roughness=0.48, metallic=0.04) # Warm Champagne-Gold airy silk scarves & inner skirt
    roster._set_mat_color(mats["cape"], (0.86, 0.14, 0.22), roughness=0.42, metallic=0.04)          # Rich Desert Crimson waist sash & veil cape
    roster._set_mat_color(mats["hairband"], (0.86, 0.14, 0.22), roughness=0.42, metallic=0.04)      # Crimson silk trim
    roster._set_mat_color(mats["leather"], (0.76, 0.22, 0.24), roughness=0.46, metallic=0.08)       # Embroidered ruby-terracotta velvet desert slippers
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.26), roughness=0.20, metallic=0.74)        # Burnished Oasis Gold bangles, coins & embroidery
    roster._set_mat_color(mats["hair"], (0.30, 0.16, 0.11), roughness=0.40, metallic=0.04)          # Warm chestnut-mahogany princess hair
    roster._set_mat_color(mats["eyebrow"], (0.24, 0.13, 0.09), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.34, 0.98, 0.94), roughness=0.10, metallic=0.14)           # Luminous Oasis Pearl-Aqua jewel
    _set_mat_emissive(mats["gem"], (0.28, 0.94, 0.90), 1.45)

    head_obj = ch.build_cute_head_and_face(mats)

    # Silky layered desert princess hair (soft side-parted bangs, graceful shoulder-framing waves & tapered back — ZERO boxy block!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.152, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "OasisHairBackShell", mats["hair"],
        [(0.236, HERO_PRE_HEAD_Z + 0.055), (0.262, HERO_PRE_HEAD_Z - 0.045), (0.248, HERO_PRE_HEAD_Z - 0.145), (0.194, HERO_PRE_HEAD_Z - 0.224)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.032, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 80.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"OasisBackWaveLock_{bi}", mats["hair"],
            [
                (sx * 0.234, cy * 0.224, HERO_PRE_HEAD_Z + 0.040),
                (sx * 0.264, cy * 0.252, HERO_PRE_HEAD_Z - 0.085),
                (sx * 0.212, cy * 0.208, HERO_PRE_HEAD_Z - 0.232 - 0.020 * (1.0 - abs(u))),
            ],
            [0.042, 0.046, 0.018], n_seg=10, aspect_y=0.62,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"OasisSideFraming_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HERO_PRE_HEAD_Z + 0.088),
                (sgn * 0.250, -0.050, HERO_PRE_HEAD_Z - 0.042),
                (sgn * 0.242, -0.044, HERO_PRE_HEAD_Z - 0.158),
                (sgn * 0.206, -0.038, HERO_PRE_HEAD_Z - 0.238),
            ],
            [0.046, 0.050, 0.044, 0.018], n_seg=12, aspect_y=0.70,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Delicate Golden Oasis Princess Forehead Chain & Teardrop Gem ("HeroTiara" + "TiaraGem", tight +-62 deg arc — ZERO temple poke!)
    t_parts = [
        ch.build_loft_tube("OasisBrowChain", mats["bronze"], [
            (math.sin(a) * (0.246 - 0.016 * (abs(a) / math.radians(62.0)) ** 2), -math.cos(a) * 0.234, HERO_PRE_HEAD_Z + 0.140 - 0.018 * math.cos(a * 1.4))
            for a in [math.radians(-62 + 124 * i / 14.0) for i in range(15)]
        ], [0.008 + 0.004 * math.sin(i * math.pi / 14.0) for i in range(15)], n_seg=8, aspect_y=0.58),
        ch.add_prim("sphere", "OasisBrowBezel", mats["bronze"], loc=(0.0, -0.242, HERO_PRE_HEAD_Z + 0.126), scale=(0.036, 0.016, 0.044), segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.add_prim("sphere", f"OasisBrowCoin_{sgn}", mats["bronze"], loc=(sgn * 0.068, -0.232, HERO_PRE_HEAD_Z + 0.136), radius=0.014, segments=8, ring_count=6))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.252, HERO_PRE_HEAD_Z + 0.124), scale=(0.022, 0.014, 0.030), segments=12, ring_count=8)

    # Vibrant Turquoise & Warm Champagne-Gold Layered Desert Tunic Dress + Crimson-Gold Pearl Coin Waist Sash + Airy Shoulder Scarves!
    t_mesh = [
        ch.build_lathe_shell("OasisNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Lower flowing warm champagne-gold silk inner skirt tier (Z=0.40..0.64)
        ch.build_lathe_shell("OasisGoldUnderSkirt", mats["primary_light"], [
            (0.248, 0.660),
            (0.320, 0.520),
            (0.362, 0.415),
            (0.346, 0.395),
        ], n_seg=36, scale_y=0.90),
        ch.add_prim("torus", "OasisUnderSkirtGoldHem", mats["bronze"], loc=(0.0, 0.0, 0.412), scale=(1.0, 0.90, 0.72), major_radius=0.358, minor_radius=0.015, major_segments=36, minor_segments=8),
        # Vibrant Oasis Turquoise fitted bodice & flared scalloped mid-tunic layer (Z=0.52..1.095)!
        ch.build_lathe_shell("OasisTurquoiseTunic", mats["primary"], [
            (0.118, 1.095),
            (0.184, 1.032),
            (0.194, 0.915),
            (0.180, 0.812),
            (0.258, 0.675),
            (0.330, 0.545),
            (0.318, 0.520),
        ], n_seg=36, scale_y=0.90),
        # Gleaming scalloped gold embroidery hem on turquoise outer tunic!
        ch.add_prim("torus", "OasisTunicGoldHem", mats["bronze"], loc=(0.0, 0.0, 0.542), scale=(1.0, 0.90, 0.74), major_radius=0.332, minor_radius=0.016, major_segments=36, minor_segments=8),
        # Pass 2: Graceful golden embroidered V-neckline collar + glowing turquoise oasis pendant!
        ch.add_prim("torus", "OasisGoldNecklace", mats["bronze"], loc=(0.0, 0.0, 1.076), scale=(1.02, 0.91, 0.76), major_radius=0.130, minor_radius=0.018, major_segments=28, minor_segments=8),
        ch.build_loft_tube("OasisGoldVNeck", mats["bronze"], [
            (-0.115, -0.118, 1.062), (-0.064, -0.164, 1.005), (0.0, -0.182, 0.968),
            (0.064, -0.164, 1.005), (0.115, -0.118, 1.062),
        ], [0.012, 0.013, 0.015, 0.013, 0.012], n_seg=8),
        ch.add_prim("sphere", "OasisNecklaceGem", mats["gem"], loc=(0.0, -0.188, 0.968), scale=(0.026, 0.016, 0.032), segments=12, ring_count=8),
        # Pass 2: AIRY PASTEL-GOLD SHOULDER SCARVES flowing softly across shoulders & draping gracefully down shoulder blades (ZERO boxy shelf!)
        ch.build_loft_tube("OasisShoulderScarfL", mats["primary_light"], [
            (0.095, -0.128, 1.072), (0.178, -0.092, 1.052), (0.228, 0.008, 1.018), (0.195, 0.125, 0.992), (0.135, 0.182, 0.942),
        ], [0.022, 0.032, 0.036, 0.030, 0.020], n_seg=10, aspect_y=0.48),
        ch.build_loft_tube("OasisShoulderScarfR", mats["primary_light"], [
            (-0.095, -0.128, 1.072), (-0.178, -0.092, 1.052), (-0.228, 0.008, 1.018), (-0.195, 0.125, 0.992), (-0.135, 0.182, 0.942),
        ], [0.022, 0.032, 0.036, 0.030, 0.020], n_seg=10, aspect_y=0.48),
        # CRIMSON-GOLD PEARL COIN WAIST SASH wrapping waist snugly (Z=0.805)!
        ch.add_prim("torus", "OasisCrimsonSash", mats["cape"], loc=(0.0, 0.0, 0.808), scale=(1.0, 0.90, 0.95), major_radius=0.194, minor_radius=0.032, major_segments=32, minor_segments=10),
        ch.add_prim("torus", "OasisSashGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.834), scale=(1.0, 0.90, 0.72), major_radius=0.196, minor_radius=0.010, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "OasisSashGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.778), scale=(1.0, 0.90, 0.72), major_radius=0.202, minor_radius=0.011, major_segments=32, minor_segments=8),
        ch.add_prim("sphere", "OasisSashFrontGem", mats["gem"], loc=(0.0, -0.198, 0.808), scale=(0.032, 0.018, 0.034), segments=12, ring_count=8),
        ch.add_prim("torus", "OasisSashFrontBezel", mats["bronze"], loc=(0.0, -0.194, 0.808), rot=(math.radians(90), 0, 0), major_radius=0.036, minor_radius=0.008, major_segments=16, minor_segments=6),
    ]

    # Row of 14 Gleaming Golden Coins & Luminous Oasis Pearls dangling proudly around the Crimson Waist Sash!
    for ci in range(14):
        ca = ci * math.tau / 14.0
        cx = math.sin(ca) * 0.232
        cy = -math.cos(ca) * 0.232 * 0.90
        t_mesh.append(ch.add_prim(
            "cyl", f"OasisSashCoin_{ci}", mats["bronze"],
            loc=(cx, cy, 0.748), rot=(math.radians(74), 0, ca),
            radius=0.023, depth=0.009, vertices=12,
        ))
        if ci % 2 == 0:
            t_mesh.append(ch.add_prim(
                "sphere", f"OasisSashPearl_{ci}", mats["gem"],
                loc=(cx * 1.04, cy * 1.04, 0.718), radius=0.015, segments=10, ring_count=6,
            ))

    # Graceful Crimson Side Sash Ribbons cascading softly over left hip!
    for ri, (dx_r, z_end) in enumerate([(-0.025, 0.48), (0.028, 0.54)]):
        t_mesh.append(ch.build_loft_tube(f"OasisSashTail_{ri}", mats["cape"], [
            (0.185 + dx_r * 0.4, -0.075, 0.790),
            (0.242 + dx_r * 0.8, -0.095, 0.660),
            (0.295 + dx_r, -0.105, z_end),
        ], [0.026, 0.032, 0.016], n_seg=10, aspect_y=0.38))
        t_mesh.append(ch.add_prim("sphere", f"OasisSashTassel_{ri}", mats["bronze"], loc=(0.298 + dx_r, -0.106, z_end - 0.018), radius=0.017, segments=10, ring_count=6))

    # Decorative Golden Sun-Diamond Motifs ringing the flared turquoise tunic skirt!
    for di in range(8):
        da = di * math.tau / 8.0 + math.pi / 8.0
        t_mesh.append(ch.add_prim(
            "sphere", f"OasisSkirtGoldDrop_{di}", mats["bronze"],
            loc=(math.sin(da) * 0.312, -math.cos(da) * 0.312 * 0.90, 0.590),
            scale=(0.024, 0.016, 0.030), segments=10, ring_count=6,
        ))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Single clean airy crimson-and-gold rear desert veil cape (HeroCape + CapeBorder, starts at Z=0.99 cleanly below shoulder scarves!)
    cape_obj, cape_border_obj = _make_smooth_cape(
        mats, top_z=0.995, length=0.40, top_w=0.160, bot_w=0.270, y0=0.186, y1=0.292,
        cape_mat_key="cape", with_sun_emblem=True,
    )
    arms_obj = _build_nausicaa_oasis_arms(mats)
    legs_obj = _build_nausicaa_oasis_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "NausicaaOasisDancer.glb", "Ghibli_NausicaaOasisDancer_AO")


# ===========================================================================
# 5. assets/models/heroes_male/AshitakaDuneNomad.glb — 26th Male Outfit
#    Sunstone Dune Nomad Prince: warm ivory & terracotta desert traveler coat,
#    lapis-blue & gold ceremonial shoulder cape (HeroCape, single clean cape!),
#    woven crimson waist sash, golden compass clasp & sandstone traveler boots
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_ashitaka_dune_arms(mats):
    """Warm ivory desert linen sleeves, terracotta shoulder caps, sandstone leather wrist bracers w/ gold rivets & bare hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()

        # Terracotta traveler shoulder cap + warm desert ivory rolled-look linen sleeve
        arm_parts.append(ch.add_prim("sphere", f"DuneShCap_{side}", mats["primary"], loc=S, scale=(0.090, 0.084, 0.084), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"DuneUpperSlv_{side}", mats["primary_light"], pts_u, [0.074, 0.070, 0.066, 0.062, 0.058], n_seg=14))
        pts_l = [E.lerp(W - cuff_dir * 0.065, k / 3.0) for k in range(4)]
        arm_parts.append(ch.build_loft_tube(f"DuneLowerSlv_{side}", mats["primary_light"], pts_l, [0.058, 0.056, 0.054, 0.052], n_seg=14))
        # Sandstone leather desert traveler wrist bracer w/ burnished gold trim bands!
        arm_parts.append(ch.build_loft_tube(
            f"DuneBracer_{side}", mats["leather"],
            [W - cuff_dir * 0.092, W - cuff_dir * 0.050, W - cuff_dir * 0.008],
            [0.060, 0.057, 0.054], n_seg=16,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"DuneBracerGoldHi_{side}", mats["bronze"],
            [W - cuff_dir * 0.096, W - cuff_dir * 0.080], [0.063, 0.062], n_seg=14,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"DuneBracerGoldLo_{side}", mats["bronze"],
            [W - cuff_dir * 0.016, W - cuff_dir * 0.002], [0.057, 0.055], n_seg=14,
        ))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"DuneHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"DuneFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"DuneFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"DuneFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_ashitaka_dune_legs(mats):
    """Warm desert ivory nomad trousers tucked into sturdy SANDSTONE TRAVELER BOOTS w/ desert leg wraps & gold buckles (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "DuneHipTrouser", mats["primary_light"], loc=(0.0, 0.0, 0.62), scale=(0.195, 0.165, 0.115), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.108
        # Relaxed desert ivory traveler breeches
        leg_parts.append(ch.build_loft_tube(f"DuneTrouser_{side}", mats["primary_light"], [(lx, 0.0, 0.65), (lx, 0.0, 0.48), (lx, 0.0, 0.36)], [0.098, 0.092, 0.082], n_seg=16))
        # Sandstone leather traveler boots (Z = 0.00..0.385) w/ folded terracotta cuff, leather wrap straps & golden buckles!
        leg_parts.append(ch.add_prim("torus", f"DuneBootCuff_{side}", mats["primary"], loc=(lx, 0.0, 0.376), major_radius=0.082, minor_radius=0.024, major_segments=20, minor_segments=8))
        leg_parts.append(ch.add_prim("torus", f"DuneBootGoldTop_{side}", mats["bronze"], loc=(lx, 0.0, 0.348), major_radius=0.083, minor_radius=0.010, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(
            f"DuneBootShaft_{side}", mats["leather"],
            [(lx, 0.0, 0.368), (lx, 0.0, 0.215), (lx, -0.008, 0.085)],
            [0.082, 0.078, 0.080], n_seg=18,
        ))
        # Desert traveler ankle & shin binding wraps
        for wi, wz in enumerate([0.275, 0.200, 0.130]):
            leg_parts.append(ch.add_prim("torus", f"DuneBootWrap_{side}_{wi}", mats["bronze"] if wi == 1 else mats["primary"], loc=(lx, 0.0, wz), rot=(math.radians(8 if wi % 2 == 0 else -8), 0, 0), major_radius=0.082, minor_radius=0.011, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("sphere", f"DuneBootToe_{side}", mats["leather"], loc=(lx, -0.078, 0.068), scale=(0.082, 0.116, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"DuneBootSoleR_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.084, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"DuneBootSoleF_{side}", mats["leather"], loc=(lx, -0.078, 0.022), radius=0.082, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cube", f"DuneBootBuckle_{side}", mats["bronze"], loc=(lx, -0.088, 0.348), scale=(0.042, 0.018, 0.036)))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_ashitaka_dune_nomad_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    roster._set_mat_color(mats["primary"], (0.74, 0.28, 0.14), roughness=0.50, metallic=0.04)       # Pass 2: Richer sun-baked burnt terracotta traveler coat
    roster._set_mat_color(mats["primary_light"], (0.97, 0.93, 0.82), roughness=0.56, metallic=0.02) # Warm desert ivory linen tunic & trousers
    roster._set_mat_color(mats["cape"], (0.12, 0.30, 0.74), roughness=0.44, metallic=0.06)          # Royal Lapis-Blue ceremonial shoulder cape
    roster._set_mat_color(mats["hairband"], (0.78, 0.08, 0.16), roughness=0.48, metallic=0.04)      # Pass 2: Deeper woven royal crimson desert waist sash
    roster._set_mat_color(mats["leather"], (0.62, 0.42, 0.23), roughness=0.54, metallic=0.06)       # Sandstone traveler boots & bracers
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.26), roughness=0.20, metallic=0.74)        # Burnished Golden compass clasp & cape trim
    roster._set_mat_color(mats["hair"], (0.17, 0.14, 0.18), roughness=0.42, metallic=0.04)          # Deep desert midnight-espresso Ashitaka hair
    roster._set_mat_color(mats["eyebrow"], (0.15, 0.12, 0.15), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.24, 0.94, 0.92), roughness=0.10, metallic=0.16)           # Glowing oasis turquoise compass dial gem
    _set_mat_emissive(mats["gem"], (0.18, 0.90, 0.88), 1.50)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Windswept Ashitaka nomad prince hair (layered tapered back — ZERO boxy block!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.162, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "DuneHairBackCurtain", mats["hair"],
        [(0.236, HERO_PRE_HEAD_Z + 0.050), (0.252, HERO_PRE_HEAD_Z - 0.045), (0.236, HERO_PRE_HEAD_Z - 0.140), (0.192, HERO_PRE_HEAD_Z - 0.212)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.032, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 80.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"DuneBackLock_{bi}", mats["hair"],
            [
                (sx * 0.230, cy * 0.222, HERO_PRE_HEAD_Z + 0.035),
                (sx * 0.258, cy * 0.248, HERO_PRE_HEAD_Z - 0.080),
                (sx * 0.208, cy * 0.204, HERO_PRE_HEAD_Z - 0.216 - 0.016 * (1.0 - abs(u))),
            ],
            [0.040, 0.044, 0.016], n_seg=10, aspect_y=0.60,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"DuneTempleLock_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.054, HERO_PRE_HEAD_Z + 0.098),
                (sgn * 0.248, -0.056, HERO_PRE_HEAD_Z - 0.045),
                (sgn * 0.220, -0.048, HERO_PRE_HEAD_Z - 0.190),
            ],
            [0.044, 0.048, 0.018], n_seg=12, aspect_y=0.66,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Desert Nomad Crimson-and-Gold Brow Band ("HeroTiara" + "TiaraGem", tight front arc +-62 deg — ZERO side poke!)
    t_parts = [
        ch.build_loft_tube("DuneNomadBrowBand", mats["hairband"], [
            (math.sin(a) * (0.246 - 0.016 * (abs(a) / math.radians(62.0)) ** 2), -math.cos(a) * 0.234, HERO_PRE_HEAD_Z + 0.144)
            for a in [math.radians(-62 + 124 * i / 14.0) for i in range(15)]
        ], [0.012 + 0.005 * math.sin(i * math.pi / 14.0) for i in range(15)], n_seg=8, aspect_y=0.58),
        ch.add_prim("torus", "DuneBrowGoldFrame", mats["bronze"], loc=(0.0, -0.244, HERO_PRE_HEAD_Z + 0.146), rot=(math.radians(90), 0, 0), major_radius=0.028, minor_radius=0.007, major_segments=16, minor_segments=6),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.252, HERO_PRE_HEAD_Z + 0.146), scale=(0.020, 0.013, 0.022), segments=12, ring_count=8)

    # Warm Ivory & Terracotta Desert Traveler Coat + Woven Crimson Waist Sash + Golden Compass Clasp!
    t_mesh = [
        ch.build_lathe_shell("DuneNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Warm Desert Ivory Linen Inner Traveler Tunic (Z=0.54..1.095)
        ch.build_lathe_shell("DuneIvoryTunic", mats["primary_light"], [
            (0.122, 1.095),
            (0.194, 1.035),
            (0.204, 0.918),
            (0.192, 0.790),
            (0.238, 0.650),
            (0.268, 0.545),
            (0.256, 0.525),
        ], n_seg=34, scale_y=0.89),
        # Layered Sun-Baked Terracotta Desert Traveler Coat Panels (open cleanly down center front -26..+26 deg to showcase ivory tunic!)
        ch.build_contoured_cloth_panel(
            "DuneCoatSideL", mats["primary"],
            [(0.184, 1.055), (0.198, 1.022), (0.207, 0.918), (0.196, 0.790), (0.250, 0.650), (0.296, 0.445)],
            ang_start_deg=24.0, ang_end_deg=176.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=18, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "DuneCoatSideR", mats["primary"],
            [(0.184, 1.055), (0.198, 1.022), (0.207, 0.918), (0.196, 0.790), (0.250, 0.650), (0.296, 0.445)],
            ang_start_deg=-176.0, ang_end_deg=-24.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=18, hem_round_deg=5.0,
        ),
        # Standing Royal Lapis-and-Gold Nomad Collar wrapping upper neck cleanly!
        ch.add_prim("torus", "DuneCollarLapis", mats["cape"], loc=(0.0, 0.0, 1.084), scale=(1.02, 0.90, 1.06), major_radius=0.130, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("torus", "DuneCollarGoldRim", mats["bronze"], loc=(0.0, 0.0, 1.104), scale=(1.02, 0.90, 0.78), major_radius=0.130, minor_radius=0.009, major_segments=28, minor_segments=8),
        # WOVEN CRIMSON WAIST SASH wrapping waist richly + golden braided edge trim!
        ch.add_prim("torus", "DuneCrimsonSashMain", mats["hairband"], loc=(0.0, 0.0, 0.795), scale=(1.0, 0.90, 1.05), major_radius=0.202, minor_radius=0.036, major_segments=32, minor_segments=12),
        ch.add_prim("torus", "DuneSashGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.826), scale=(1.0, 0.90, 0.72), major_radius=0.204, minor_radius=0.010, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "DuneSashGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.764), scale=(1.0, 0.90, 0.72), major_radius=0.208, minor_radius=0.010, major_segments=32, minor_segments=8),
        # Sandstone leather traveler pouch clipped on right hip
        ch.add_prim("cube", "DuneHipPouch", mats["leather"], loc=(0.214, -0.038, 0.735), scale=(0.068, 0.090, 0.088)),
        ch.add_prim("sphere", "DuneHipPouchStud", mats["bronze"], loc=(0.252, -0.038, 0.748), radius=0.016, segments=10, ring_count=6),
    ]

    # Golden Terracotta Coat Front Lapel Piping & Hem Embroidery Trim!
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(f"DuneCoatLapelGold_{sgn}", mats["bronze"], [
            (sgn * 0.072, -0.172, 1.045),
            (sgn * 0.088, -0.190, 0.922),
            (sgn * 0.090, -0.178, 0.790),
            (sgn * 0.114, -0.218, 0.650),
            (sgn * 0.132, -0.254, 0.452),
        ], [0.011] * 5, n_seg=8))
        # Lapis & Gold shoulder straps anchoring the ceremonial lapis cape!
        t_mesh.append(ch.add_prim("cube", f"DuneShoulderStrap_{sgn}", mats["cape"], loc=(sgn * 0.174, 0.0, 1.066), rot=(0, math.radians(-sgn * 18), 0), scale=(0.092, 0.056, 0.022)))
        t_mesh.append(ch.add_prim("sphere", f"DuneShoulderGoldBtn_{sgn}", mats["bronze"], loc=(sgn * 0.145, -0.022, 1.076), radius=0.018, segments=10, ring_count=6))
        # Gold bottom hem border on terracotta coattails
        hem_pts = [
            (sgn * math.sin(math.radians(a)) * 0.308, -math.cos(math.radians(a)) * 0.308 * 0.90, 0.448)
            for a in [26.0 + 148.0 * k / 12.0 for k in range(13)]
        ]
        t_mesh.append(ch.build_loft_tube(f"DuneCoatHemGold_{sgn}", mats["bronze"], hem_pts, [0.011] * len(hem_pts), n_seg=8))

    # Prominent GOLDEN COMPASS CLASP pinned proudly at upper chest (Z = 1.015) + companion Compass Buckle on Crimson Sash!
    for ctag, cz_c, cy_c, cr_c in [("ChestCompass", 1.012, -0.196, 0.046), ("BeltCompass", 0.795, -0.210, 0.036)]:
        t_mesh.extend([
            ch.add_prim("cyl", f"Dune{ctag}Case", mats["bronze"], loc=(0.0, cy_c, cz_c), rot=(math.radians(90), 0, 0), radius=cr_c, depth=0.020, vertices=20),
            ch.add_prim("torus", f"Dune{ctag}Rim", mats["bronze"], loc=(0.0, cy_c - 0.008, cz_c), rot=(math.radians(90), 0, 0), major_radius=cr_c, minor_radius=0.009, major_segments=20, minor_segments=8),
            ch.add_prim("cyl", f"Dune{ctag}Dial", mats["gem"], loc=(0.0, cy_c - 0.011, cz_c), rot=(math.radians(90), 0, 0), radius=cr_c * 0.70, depth=0.008, vertices=16),
            gcw.add_star(f"Dune{ctag}Needle", mats["bronze"], (0.0, cy_c - 0.017, cz_c), r_out=cr_c * 0.64, r_in=cr_c * 0.24, depth=0.008),
        ])
    # Golden cape chains connecting chest compass clasp neatly to left & right shoulder buttons!
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(f"DuneCompassChain_{sgn}", mats["bronze"], [
            (sgn * 0.042, -0.196, 1.016),
            (sgn * 0.118, -0.168, 1.028),
            (sgn * 0.160, -0.068, 1.064),
        ], [0.008, 0.008, 0.008], n_seg=8))

    # Woven Crimson Waist Sash Draped Front-Left Tails!
    for ri, (dx_r, z_end) in enumerate([(-0.022, 0.50), (0.024, 0.56)]):
        t_mesh.append(ch.build_loft_tube(f"DuneCrimsonTail_{ri}", mats["hairband"], [
            (-0.145 + dx_r * 0.4, -0.142, 0.775),
            (-0.168 + dx_r * 0.8, -0.175, 0.655),
            (-0.184 + dx_r, -0.195, z_end),
        ], [0.028, 0.032, 0.018], n_seg=10, aspect_y=0.38))
        t_mesh.append(ch.add_prim("cube", f"DuneCrimsonFringe_{ri}", mats["bronze"], loc=(-0.184 + dx_r, -0.195, z_end + 0.014), rot=(0, 0, math.radians(-24)), scale=(0.042, 0.018, 0.016)))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # SINGLE CLEAN Royal Lapis-Blue & Gold Ceremonial Shoulder Cape (HeroCape + CapeBorder — ZERO two-cape clipping!)
    cape_obj, cape_border_obj = _make_smooth_cape(
        mats, top_z=1.055, length=0.46, top_w=0.176, bot_w=0.285, y0=0.158, y1=0.282,
        cape_mat_key="cape", with_sun_emblem=True,
    )
    arms_obj = _build_ashitaka_dune_arms(mats)
    legs_obj = _build_ashitaka_dune_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "AshitakaDuneNomad.glb", "Ghibli_AshitakaDuneNomad_AO")


# ===========================================================================
# 6. assets/models/custom/hero_hair_desert_ponytail_jewel.glb — 17th Standalone Hero Hairstyle
#    Built at HEAD_Z = 1.330, shifted -1.125 on Z before export (origin = head bone IDENTITY!)
#    Style: High swept voluminous Ghibli adventure ponytail cascading gracefully down the back,
#           soft side-parted framing bangs, wrapped w/ golden silk hair-cuff bands &
#           a petite turquoise teardrop forehead jewel!
#    Materials: Hero_Hair (tintable across 13 Hair Colors!) + HairAcc_DesertGold & HairAcc_DesertJewel (untinted!)
# ===========================================================================
def build_hero_hair_desert_ponytail_jewel():
    shair.clear_scene()
    m_hair = shair.make_hair_mat((0.36, 0.20, 0.14), roughness=0.42, coat=0.16, spec=0.30)
    m_gold = shair.make_acc_mat("HairAcc_DesertGold", (0.98, 0.80, 0.26), roughness=0.20, metallic=0.76, coat=0.24)
    m_jewel = gpu_utils.make_ghibli_mat(
        "HairAcc_DesertJewel", (0.18, 0.92, 0.90), roughness=0.10, metallic=0.14, coat=0.74,
        emission_srgb=(0.14, 0.86, 0.86), emission_strength=1.40, reuse=True,
    )

    parts = []

    # 1. Smooth Watertight Chibi Scalp Cap (HEAD_Z = 1.330, fits BOTH Female & Male heads cleanly w/ 0% scalp gap!)
    parts.append(shair.build_scalp_cap(
        m_hair, back_drop=0.148, scale_y=0.952, rx_boost=1.0,
        face_cut_z=0.078, top_lift=0.252, center_part_dip=0.008, part_x=-0.036,
    ))

    # 2. Soft Side-Parted Studio Ghibli Framing Bangs (strictly z >= HEAD_Z + 0.048 above eyes/brows -> 0% face clipping!)
    parts.extend(shair.build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.056, drop_edge=0.036,
        part_gap=0.022, part_x_u=-0.26, sweep_x=0.022, alternating_lift=0.009,
        r_mid=0.250, w_base=0.036, tip_r=0.011, thick_ratio=0.40, prefix="DPJ_Bang",
    ))

    # Soft cheek-framing wispy side locks (cleanly in front of ears, clearing cheeks & eyes!)
    for sgn in (-1.0, 1.0):
        parts.append(shair.build_ribbon_tube(
            f"DPJ_SideFrame_{sgn}", m_hair,
            [
                (sgn * 0.210, -0.070, STANDALONE_HEAD_Z + 0.136),
                (sgn * 0.258, -0.066, STANDALONE_HEAD_Z + 0.032),
                (sgn * 0.250, -0.056, STANDALONE_HEAD_Z - 0.072),
                (sgn * 0.214, -0.044, STANDALONE_HEAD_Z - 0.158),
            ],
            [0.030, 0.034, 0.026, 0.010], [0.016, 0.020, 0.016, 0.007], n_seg=10,
        ))
        # Sleek swept-up side hair ridge pulling smoothly toward the high ponytail!
        parts.append(shair.build_ribbon_tube(
            f"DPJ_SweepRidge_{sgn}", m_hair,
            [
                (sgn * 0.236, -0.012, STANDALONE_HEAD_Z + 0.068),
                (sgn * 0.208, 0.150, STANDALONE_HEAD_Z + 0.118),
                (sgn * 0.052, 0.232, STANDALONE_HEAD_Z + 0.152),
            ],
            [0.034, 0.036, 0.028], [0.016, 0.018, 0.015], n_seg=8,
        ))

    # Clean swept-up nape locks feeding seamlessly into the high adventure ponytail!
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = u * math.radians(70.0)
        parts.append(shair.build_ribbon_tube(
            f"DPJ_NapeSweep_{bi}", m_hair,
            [
                (math.sin(a) * 0.222, math.cos(a) * 0.216, STANDALONE_HEAD_Z - 0.145),
                (math.sin(a) * 0.184, math.cos(a) * 0.240, STANDALONE_HEAD_Z - 0.005),
                (math.sin(a) * 0.054, 0.234, STANDALONE_HEAD_Z + 0.140),
            ],
            [0.040, 0.042, 0.028], [0.016, 0.018, 0.015], n_seg=8,
        ))

    # 3. Petite Turquoise Teardrop Forehead Jewel & Delicate Golden Silk Hairline Chain!
    #    Centered gracefully at brow (Y = -0.252, Z = HEAD_Z + 0.100, safely above eyes & brows, tucked inside +-58 deg!)
    chain_pts = [
        (math.sin(a) * (0.252 - 0.014 * (abs(a) / math.radians(58.0)) ** 2),
         -math.cos(a) * 0.242,
         STANDALONE_HEAD_Z + 0.132 - 0.028 * math.cos(a * 1.6))
        for a in [math.radians(-58.0 + 116.0 * i / 14.0) for i in range(15)]
    ]
    parts.append(shair.build_ribbon_tube("DPJ_ForeheadChain", m_gold, chain_pts, [0.0065] * 15, [0.0055] * 15, n_seg=8))
    # Petite sculpted teardrop turquoise jewel in a filigree golden bezel!
    jx, jy, jz = 0.0, -0.254, STANDALONE_HEAD_Z + 0.098
    parts.extend([
        gcw.add_prim("sphere", "DPJ_JewelBezelBot", m_gold, loc=(jx, jy + 0.006, jz - 0.002), scale=(0.026, 0.012, 0.032), segments=14, ring_count=8),
        gcw.add_prim("cone", "DPJ_JewelBezelTop", m_gold, loc=(jx, jy + 0.006, jz + 0.022), radius1=0.018, radius2=0.005, depth=0.026, vertices=12),
        gcw.add_prim("sphere", "DPJ_TurqTeardropBot", m_jewel, loc=(jx, jy - 0.003, jz - 0.003), scale=(0.019, 0.011, 0.023), segments=14, ring_count=10),
        gcw.add_prim("cone", "DPJ_TurqTeardropTop", m_jewel, loc=(jx, jy - 0.003, jz + 0.016), radius1=0.014, radius2=0.003, depth=0.022, vertices=12),
        # Tiny golden accent pearls flanking the forehead chain
        gcw.add_prim("sphere", "DPJ_ChainBeadL", m_gold, loc=(-0.056, -0.244, STANDALONE_HEAD_Z + 0.114), radius=0.0095, segments=8, ring_count=6),
        gcw.add_prim("sphere", "DPJ_ChainBeadR", m_gold, loc=(0.056, -0.244, STANDALONE_HEAD_Z + 0.114), radius=0.0095, segments=8, ring_count=6),
    ])

    # 4. High Swept Voluminous Ghibli Adventure Ponytail Cascading Gracefully Down the Back!
    #    Root cuff at (0.0, 0.242, HEAD_Z + 0.155), sweeping high & back (Y up to 0.44 -> ZERO back/cape clipping!)
    #    Wrapped with 3 Ornate Golden Silk Hair-Cuff Bands + Turquoise Gems!
    cuff_root_loc = (0.0, 0.246, STANDALONE_HEAD_Z + 0.158)
    parts.extend([
        gcw.add_prim("cyl", "DPJ_RootGoldCuff", m_gold, loc=cuff_root_loc, rot_deg=(54, 0, 0), radius=0.068, depth=0.062, vertices=22),
        gcw.add_prim("torus", "DPJ_RootGoldRimA", m_gold, loc=(0.0, 0.230, STANDALONE_HEAD_Z + 0.148), rot_deg=(54, 0, 0), major_radius=0.072, minor_radius=0.015, major_segments=22, minor_segments=8),
        gcw.add_prim("torus", "DPJ_RootGoldRimB", m_gold, loc=(0.0, 0.264, STANDALONE_HEAD_Z + 0.170), rot_deg=(54, 0, 0), major_radius=0.072, minor_radius=0.015, major_segments=22, minor_segments=8),
        gcw.add_prim("sphere", "DPJ_RootCuffGemTop", m_jewel, loc=(0.0, 0.264, STANDALONE_HEAD_Z + 0.228), radius=0.022, segments=12, ring_count=8),
    ])

    # Plump Voluminous Banded Ponytail Core (Pass 2: ultra-smooth high-station Ghibli hair waves — ZERO angular kinks!)
    pony_core_pts = [
        (0.000, 0.258, STANDALONE_HEAD_Z + 0.165),
        (0.000, 0.312, STANDALONE_HEAD_Z + 0.194),
        (0.000, 0.376, STANDALONE_HEAD_Z + 0.186),
        (0.000, 0.418, STANDALONE_HEAD_Z + 0.118),
        (0.000, 0.422, STANDALONE_HEAD_Z + 0.058),
        (0.000, 0.414, STANDALONE_HEAD_Z + 0.012),  # Cinched at Band 1!
        (0.000, 0.426, STANDALONE_HEAD_Z - 0.042),
        (0.000, 0.428, STANDALONE_HEAD_Z - 0.100),
        (0.000, 0.416, STANDALONE_HEAD_Z - 0.148),
        (0.000, 0.404, STANDALONE_HEAD_Z - 0.185),  # Cinched at Band 2!
        (0.000, 0.412, STANDALONE_HEAD_Z - 0.242),
        (0.000, 0.402, STANDALONE_HEAD_Z - 0.305),
        (0.000, 0.382, STANDALONE_HEAD_Z - 0.385),
        (0.000, 0.366, STANDALONE_HEAD_Z - 0.448),
    ]
    pony_core_rx = [0.050, 0.074, 0.094, 0.102, 0.088, 0.066, 0.088, 0.096, 0.082, 0.058, 0.078, 0.076, 0.044, 0.014]
    pony_core_ry = [0.046, 0.068, 0.084, 0.090, 0.078, 0.062, 0.078, 0.086, 0.074, 0.054, 0.070, 0.066, 0.038, 0.012]
    parts.append(shair.build_ribbon_tube("DPJ_PonyCore", m_hair, pony_core_pts, pony_core_rx, pony_core_ry, n_seg=18))

    # 6 Layered Flowing Outer Adventure Ponytail Locks wrapping dynamically across the tiers with flared Ghibli tips!
    lock_specs = [
        # (ox_mid, oy_mid, end_x, end_y, end_z, rw)
        (-0.054, 0.022, -0.092, 0.376, -0.405, 0.046),
        (0.054, 0.022, 0.092, 0.376, -0.405, 0.046),
        (-0.030, 0.046, -0.042, 0.398, -0.468, 0.044),
        (0.030, 0.046, 0.042, 0.398, -0.468, 0.044),
        (-0.068, -0.004, -0.106, 0.360, -0.320, 0.038),
        (0.068, -0.004, 0.106, 0.360, -0.320, 0.038),
    ]
    for li, (ox, oy, ex, ey, ez, rw) in enumerate(lock_specs):
        parts.append(shair.build_ribbon_tube(
            f"DPJ_PonyLock_{li}", m_hair,
            [
                (ox * 0.36, 0.268, STANDALONE_HEAD_Z + 0.168),
                (ox * 0.85, 0.332 + oy * 0.6, STANDALONE_HEAD_Z + 0.200),
                (ox * 1.18, 0.408 + oy, STANDALONE_HEAD_Z + 0.180),
                (ox * 1.24, 0.452 + oy, STANDALONE_HEAD_Z + 0.105),
                (ox * 0.72, 0.422 + oy * 0.4, STANDALONE_HEAD_Z + 0.012),
                (ox * 1.18, 0.454 + oy, STANDALONE_HEAD_Z - 0.092),
                (ox * 0.68, 0.412 + oy * 0.3, STANDALONE_HEAD_Z - 0.185),
                (ex * 0.85, 0.430 + oy * 0.6, STANDALONE_HEAD_Z + ez * 0.70),
                (ex, ey, STANDALONE_HEAD_Z + ez),
            ],
            [rw * 0.55, rw * 0.84, rw * 1.00, rw * 1.04, rw * 0.68, rw * 1.00, rw * 0.62, rw * 0.80, 0.011],
            [rw * 0.42, rw * 0.60, rw * 0.70, rw * 0.72, rw * 0.48, rw * 0.70, rw * 0.44, rw * 0.56, 0.009],
            n_seg=12,
        ))

    # 2 Ornate Lower Golden Silk Hair-Cuff Bands cinching the cascading ponytail + inlaid turquoise gems!
    for bi, (by, bz, brad) in enumerate([(0.416, STANDALONE_HEAD_Z + 0.012, 0.080), (0.405, STANDALONE_HEAD_Z - 0.185, 0.072)]):
        parts.extend([
            gcw.add_prim("cyl", f"DPJ_LowerGoldBand_{bi}", m_gold, loc=(0.0, by, bz), rot_deg=(4, 0, 0), radius=brad, depth=0.044, vertices=22),
            gcw.add_prim("torus", f"DPJ_LowerGoldRimHi_{bi}", m_gold, loc=(0.0, by, bz + 0.020), major_radius=brad + 0.005, minor_radius=0.011, major_segments=22, minor_segments=8),
            gcw.add_prim("torus", f"DPJ_LowerGoldRimLo_{bi}", m_gold, loc=(0.0, by, bz - 0.020), major_radius=brad + 0.005, minor_radius=0.011, major_segments=22, minor_segments=8),
            gcw.add_prim("sphere", f"DPJ_LowerBandGemBack_{bi}", m_jewel, loc=(0.0, by + brad + 0.008, bz), scale=(0.020, 0.012, 0.024), segments=10, ring_count=6),
        ])

    return shair.export_standalone_hair_glb(
        parts, "hero_hair_desert_ponytail_jewel.glb",
        "HeroHair_DesertPonytailJewel", "HeroHair_DesertPonytailJewel_AO",
    )


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_camel_plush.glb — 16th Plush Chicken Costume
#    Chiikawa-plush Baby Desert Camel Hoodie onesie:
#      - Cozy caramel-sand fleece rounded onesie
#      - Full plush camel hood cleanly swallowing entire red 3-lobe comb (0% poke-through!)
#      - Cute floppy baby-camel ears & happy baby-camel embroidered snout on hood brow
#      - Colorful turquoise-crimson-gold woven oasis saddle-blanket cape w/ tiny golden tassels
#    Materials: CamelPlush_* ONLY
# ===========================================================================
def _build_camel_onesie_shell(name, mat_fleece, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=46, solid_thick=0.024):
    """Cozy rounded fleece onesie shell hugging chicken_royal.glb with clean face, wing & rear tail cutouts."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_fleece)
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


def _add_egg_surface_patch(name, mat, t_center=0.28, ang_center=-math.pi * 0.5, rx_ang=0.62, rz_t=0.15, dr_pad=0.068, thickness=0.018):
    """Smooth contoured patch hugging chicken_egg_pt seamlessly (ZERO z-fighting!)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_seg = 32
    n_rings = 5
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


def _build_oasis_saddle_blanket_cape(name, mat, z_top=0.805, z_bot=0.585, ang_half_deg=84.0, dr_pad=0.078, solid_thick=0.022):
    """Contoured woven oasis saddle-blanket cape hugging the upper-mid back of the camel hoodie cleanly!
    Centered on +Y_bl (ang = +pi/2), clearing rear tail window (Z <= 0.57) and wing openings cleanly!"""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_u = 28
    n_v = 10
    grid = []
    for iv in range(n_v + 1):
        vf = iv / float(n_v)
        z_cur = z_top + (z_bot - z_top) * vf
        row = []
        for iu in range(n_u + 1):
            uf = (iu / float(n_u)) * 2.0 - 1.0  # -1..+1
            # Slight graceful bell flare wider at bottom & softly curved up at rear center above tail!
            ang = math.pi * 0.5 + math.radians(uf * (ang_half_deg + 8.0 * vf))
            z_mod = z_cur + 0.032 * vf * (1.0 - uf * uf)  # Gentle arch clearing rear tail cuff!
            t_cur = max(0.14, min(0.86, (z_mod - 0.14) / 0.99))
            dr_cur = dr_pad + 0.016 * vf + 0.008 * math.cos(uf * math.pi * 2.0) * vf
            row.append(bm.verts.new(cfo.chicken_egg_pt(t_cur, ang, dr=dr_cur)))
        grid.append(row)
    for iv in range(n_v):
        for iu in range(n_u):
            bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = solid_thick
    sol.offset = 0.4
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def build_chicken_outfit_camel_plush():
    gcw.clear_scene()
    caramel = gcw.gmat("CamelPlush_CaramelFleece", (0.88, 0.67, 0.40), roughness=0.86, spec=0.18)
    caramel_dk = gcw.gmat("CamelPlush_CaramelShade", (0.74, 0.50, 0.26), roughness=0.84)
    cream = gcw.gmat("CamelPlush_CreamFleece", (0.98, 0.94, 0.84), roughness=0.86, spec=0.18)
    cocoa = gcw.gmat("CamelPlush_CocoaEmbroid", (0.24, 0.14, 0.09), roughness=0.32, coat=0.35)
    blush = gcw.gmat("CamelPlush_RosyBlush", (0.96, 0.54, 0.54), roughness=0.78)
    turq = gcw.gmat("CamelPlush_OasisTurquoise", (0.14, 0.74, 0.76), roughness=0.68)
    crimson = gcw.gmat("CamelPlush_DesertCrimson", (0.86, 0.18, 0.22), roughness=0.68)
    gold = gcw.gmat("CamelPlush_TasselGold", (0.98, 0.80, 0.26), roughness=0.34, metallic=0.46, coat=0.16)
    eye_glint = gcw.gmat("CamelPlush_EyeSpark", (1.0, 1.0, 1.0), roughness=0.08, emission_srgb=(1.0, 1.0, 1.0), emission_strength=0.90)

    parts = []

    # 1. Cozy Caramel-Sand Fleece Rounded Onesie Shell (face, wing & tail cutouts clean!)
    def dr_camel(v, _ang):
        return 0.042 + 0.026 * math.sin(v * math.pi)

    parts.append(_build_camel_onesie_shell(
        "CamelOnesieShell", caramel, z_min=0.245, z_max=1.105,
        dr_fn=dr_camel, segs=72, rings=46, solid_thick=0.024,
    ))
    # Plush warm cream fleece face-window hood trim + cozy cream fleece bottom cuff!
    parts.append(cfo.build_face_window_collar("CamelFaceFurRim", cream, radius=0.046, z_min=0.245, z_max=1.105, dr_fn=dr_camel))
    parts.append(cfo.build_body_ring_torus("CamelBotHem", cream, z_center=0.256, rad_tube=0.038, dr=0.050, n_u=52))

    # Soft cream fleece rounded tummy patch on lower front
    parts.append(_add_egg_surface_patch("CamelCreamTummy", cream, t_center=0.275, ang_center=-math.pi * 0.5, rx_ang=0.62, rz_t=0.145, dr_pad=0.068))
    # Pass 2: Cute woven crimson hoodie drawstrings hugging cleanly OUTSIDE front fleece from chin collar down to golden pom-poms!
    for sgn in (-1.0, 1.0):
        d_pts = [
            cfo.chicken_egg_pt(0.415, -math.pi * 0.5 + sgn * 0.16, dr=0.088),
            cfo.chicken_egg_pt(0.350, -math.pi * 0.5 + sgn * 0.21, dr=0.092),
            cfo.chicken_egg_pt(0.280, -math.pi * 0.5 + sgn * 0.19, dr=0.096),
        ]
        parts.append(gcw.build_loft_tube(f"CamelDrawstring_{sgn}", crimson, d_pts, [0.015, 0.014, 0.013], n_seg=8))
        p_end = d_pts[-1]
        parts.append(gcw.add_prim("sphere", f"CamelDrawPom_{sgn}", gold, loc=(p_end.x, p_end.y - 0.006, p_end.z - 0.016), radius=0.028, segments=10, ring_count=8))

    # 2. FULL PLUSH BABY-CAMEL HOOD (Z = 0.975..1.348 -> 100% swallows entire 3-lobe red comb w/ ZERO poke-through!)
    #    Exact egg-tangent plump round Chiikawa-plush dome!
    hood_prof = [
        (0.290, 0.975),
        (0.286, 1.025),
        (0.280, 1.078),
        (0.270, 1.132),
        (0.250, 1.186),
        (0.218, 1.236),
        (0.172, 1.280),
        (0.112, 1.318),
        (0.050, 1.340),
        (0.010, 1.348),
    ]
    hood_dome = ch.build_lathe_shell("CamelHoodDome", caramel, hood_prof, n_seg=36, scale_y=0.96, z_shift=0.0)
    for v in hood_dome.data.vertices:
        v.co.y -= 0.010
    hood_dome.data.update()
    parts.append(hood_dome)

    # Adorable Fluffy Caramel Baby-Camel Crown Hair-Tuft atop the plush hood!
    for ti, (tx, ty, tz, tsc) in enumerate([
        (0.0, -0.04, 1.365, (0.072, 0.078, 0.056)),
        (-0.045, -0.01, 1.352, (0.054, 0.060, 0.048)),
        (0.048, -0.02, 1.352, (0.052, 0.058, 0.046)),
    ]):
        parts.append(_add_soft_puff(f"CamelCrownTuft_{ti}", caramel_dk, (tx, ty, tz), scale=tsc, seed=6160 + ti, wob=0.14))

    # HAPPY BABY-CAMEL EMBROIDERED SNOUT on the Hood Brow (above chicken face window, Z = 1.15..1.25)!
    parts.extend([
        # Plump warm cream-oat plush baby-camel snout muzzle puff!
        gcw.add_prim("sphere", "CamelSnoutMuzzle", cream, loc=(0.0, -0.258, 1.178), scale=(0.132, 0.088, 0.074), segments=20, ring_count=12),
        gcw.add_prim("sphere", "CamelSnoutBridge", caramel, loc=(0.0, -0.246, 1.224), scale=(0.084, 0.068, 0.044), segments=16, ring_count=10),
        # Embroidered happy 'w' baby-camel smile!
        gcw.build_loft_tube("CamelSmileL", cocoa, [
            (0.0, -0.340, 1.168), (-0.024, -0.336, 1.152), (-0.054, -0.324, 1.160),
        ], [0.0085, 0.009, 0.0075], n_seg=8),
        gcw.build_loft_tube("CamelSmileR", cocoa, [
            (0.0, -0.340, 1.168), (0.024, -0.336, 1.152), (0.054, -0.324, 1.160),
        ], [0.0085, 0.009, 0.0075], n_seg=8),
        gcw.build_loft_tube("CamelPhiltrum", cocoa, [
            (0.0, -0.342, 1.192), (0.0, -0.342, 1.168),
        ], [0.0075, 0.0075], n_seg=8),
    ])
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        # Cute embroidered baby-camel oval nostrils on plush snout
        parts.append(gcw.add_prim("sphere", f"CamelNostril_{stag}", cocoa, loc=(sgn * 0.046, -0.328, 1.194), rot_deg=(0, 0, sgn * 24), scale=(0.018, 0.012, 0.012), segments=10, ring_count=6))
        # Cute glossy embroidered baby-camel eyes + bright catchlight sparkles + rosy plush cheek blush!
        ex, ey, ez = sgn * 0.098, -0.248, 1.246
        parts.append(gcw.add_prim("sphere", f"CamelHoodEye_{stag}", cocoa, loc=(ex, ey, ez), scale=(0.028, 0.022, 0.032), segments=14, ring_count=10))
        parts.append(gcw.add_prim("sphere", f"CamelHoodSpark_{stag}", eye_glint, loc=(ex - sgn * 0.007, ey - 0.018, ez + 0.012), radius=0.010, segments=8, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"CamelHoodBlush_{stag}", blush, loc=(sgn * 0.148, -0.222, 1.202), scale=(0.028, 0.014, 0.018), segments=10, ring_count=6))

        # CUTE FLOPPY BABY-CAMEL EARS drooping adorably off upper-left & upper-right sides of hood!
        ear_pts = [
            (sgn * 0.225, -0.020, 1.235),
            (sgn * 0.315, -0.035, 1.210),
            (sgn * 0.372, -0.042, 1.148),
            (sgn * 0.378, -0.038, 1.088),
        ]
        parts.append(gcw.build_loft_tube(f"CamelFloppyEarOuter_{stag}", caramel, ear_pts, [0.056, 0.072, 0.068, 0.036], n_seg=14, aspect_y=0.58))
        # Soft cream fleece inner-ear pad nestled on front face of each floppy camel ear!
        parts.append(gcw.build_loft_tube(f"CamelFloppyEarInner_{stag}", cream, [
            (sgn * 0.255, -0.048, 1.222),
            (sgn * 0.322, -0.064, 1.192),
            (sgn * 0.360, -0.068, 1.132),
        ], [0.032, 0.046, 0.032], n_seg=10, aspect_y=0.35))

    # 3. COLORFUL TURQUOISE-CRIMSON-GOLD WOVEN OASIS SADDLE-BLANKET CAPE + TINY GOLDEN TASSELS AROUND THE BACK!
    #    Pass 2: Narrowed ang_half_deg=60..64 deg so 100% CLEAR of chicken wing cuffs & feathers, taller rich woven drape (Z=0.58..0.86)!
    parts.append(_build_oasis_saddle_blanket_cape("CamelSaddleTurq", turq, z_top=0.855, z_bot=0.585, ang_half_deg=60.0, dr_pad=0.074, solid_thick=0.022))
    # Rich Crimson woven border stripes along top & bottom edges of the oasis saddle-blanket!
    parts.append(_build_oasis_saddle_blanket_cape("CamelSaddleCrimBot", crimson, z_top=0.648, z_bot=0.590, ang_half_deg=62.0, dr_pad=0.086, solid_thick=0.016))
    parts.append(_build_oasis_saddle_blanket_cape("CamelSaddleCrimTop", crimson, z_top=0.858, z_bot=0.808, ang_half_deg=58.0, dr_pad=0.084, solid_thick=0.015))
    # Gleaming Golden woven piping bands + woven golden diamond tapestry studs on back blanket!
    for gi, gz_b in enumerate([0.804, 0.652, 0.586]):
        bpts = []
        for k in range(21):
            uf = -1.0 + 2.0 * k / 20.0
            ang = math.pi * 0.5 + math.radians(uf * (60.0 + 3.0 * gi))
            z_mod = gz_b + (0.028 if gi == 2 else 0.010) * (1.0 - uf * uf)
            t_cur = max(0.14, min(0.86, (z_mod - 0.14) / 0.99))
            bpts.append(cfo.chicken_egg_pt(t_cur, ang, dr=0.098 + 0.008 * gi))
        parts.append(gcw.build_loft_tube(f"CamelSaddleGoldPiping_{gi}", gold, bpts, [0.013] * len(bpts), n_seg=8))
    # Woven golden oasis diamond studs decorating the turquoise saddle-blanket flanks!
    for di, d_deg in enumerate([-46.0, -24.0, 24.0, 46.0]):
        p_d = cfo.chicken_egg_pt((0.725 - 0.14) / 0.99, math.pi * 0.5 + math.radians(d_deg), dr=0.104)
        parts.append(gcw.add_prim("sphere", f"CamelSaddleDiamond_{di}", gold, loc=p_d, scale=(0.026, 0.020, 0.032), segments=10, ring_count=6))

    # Cute miniature plush Camel Hump puff peeking proudly atop the oasis saddle-blanket on the upper back!
    parts.append(gcw.add_prim("sphere", "CamelPlushHump", caramel_dk, loc=(0.0, 0.415, 0.805), scale=(0.130, 0.120, 0.112), segments=18, ring_count=12))
    parts.append(gcw.add_prim("torus", "CamelHumpGoldRing", gold, loc=(0.0, 0.398, 0.785), rot_deg=(72, 0, 0), major_radius=0.128, minor_radius=0.018, major_segments=20, minor_segments=8))

    # Row of 9 Festive Tiny Golden Tassels dangling cleanly along the scalloped hem (100% clear of wings & tail!)
    for ti in range(9):
        uf = -0.92 + 1.84 * (ti / 8.0)
        ang = math.pi * 0.5 + math.radians(uf * 64.0)
        z_hem = 0.584 + 0.028 * (1.0 - uf * uf)
        t_hem = max(0.14, min(0.86, (z_hem - 0.14) / 0.99))
        p_t = cfo.chicken_egg_pt(t_hem, ang, dr=0.114)
        parts.append(gcw.add_prim("sphere", f"CamelTasselBead_{ti}", crimson if ti % 2 == 0 else turq, loc=(p_t.x, p_t.y, p_t.z - 0.006), radius=0.016, segments=8, ring_count=6))
        parts.append(gcw.add_prim("cone", f"CamelTasselGold_{ti}", gold, loc=(p_t.x, p_t.y, p_t.z - 0.044), radius1=0.022, radius2=0.007, depth=0.062, vertices=10))

    # Cozy Cream Fleece Wing Cuffs & Rear Tail Cuff framing chicken wings & tail cleanly!
    parts.extend(cfo.build_wing_cuffs("CamelWingCuff", cream, radius=0.046, dr_side=0.048))
    tail_cuff_pts = [Vector((math.cos(ti * math.tau / 20.0) * 0.168, 0.390, 0.440 + math.sin(ti * math.tau / 20.0) * 0.134)) for ti in range(20)]
    parts.append(gcw.build_loft_rings(
        "CamelTailCuff", cream,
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
        parts, "chicken_outfit_camel_plush.glb", "ChickenOutfitCamelPlush_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("eyespark", "embroid"),
    )


# ===========================================================================
# 8. assets/models/custom/acc_back_sun_carpet_wings.glb — 32nd Hero Back Accessory
#    Follows spine_03 "wings" attachment convention (origin Y_bl=0 = back contact plane,
#    ALL geometry strictly Y_bl >= -0.006 -> 0% chest poke-through on Female & Male!).
#    Style: Billowing twin crimson-gold & turquoise royal woven desert wind-ribbons
#           unfurling like graceful magic-carpet wings from an ornate golden sun-medallion
#           clasp, accompanied by two tiny dangling brass oasis lantern charms!
#    Materials: SunCarpet_* ONLY (100% untinted!)
# ===========================================================================
def _build_carpet_wing_ribbon(name, mat, sgn=1.0, z_shift=0.0, span_x=0.56, half_h=0.14, y_back=0.025, sweep_back=0.19, arch_z=0.18, thick=0.015):
    """Pass 2: Billowing royal woven desert magic-carpet banner unfurling in an unmistakable flowing tapestry ribbon S-wave!"""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    n_u = 18
    n_v = 8
    grid = []
    for iu in range(n_u + 1):
        u = iu / float(n_u)  # 0 at clasp -> 1 at billowing magic-carpet tapestry tip!
        x = sgn * (0.068 + u * span_x)
        # Dramatic unfurling wind-ribbon S-billow!
        y_base = y_back + sweep_back * (u ** 0.88) + 0.042 * math.sin(u * math.pi * 2.0) * (u ** 0.5)
        z_ctr = z_shift + arch_z * math.sin(u * math.pi * 0.72) + 0.036 * math.sin(u * math.pi * 1.8)
        # Sleek woven tapestry ribbon profile: flares cleanly from clasp into an authentic magic-carpet rectangle-swallowtail end!
        h_env = half_h * (0.34 + 0.66 * (u ** 0.45)) * (1.0 + 0.08 * math.sin(u * math.pi))
        row = []
        for iv in range(n_v + 1):
            v = (iv / float(n_v)) * 2.0 - 1.0  # -1 bottom .. +1 top
            # Subtle magic-carpet swallowtail notch & woven wind ripple
            x_edge = x + sgn * (-0.032 * (1.0 - v * v) * (u ** 3.5))
            y_wave = y_base + 0.016 * math.cos(v * math.pi * 0.5) * u + 0.012 * math.sin(u * math.pi * 3.0 + v * 1.0) * u
            z_pt = z_ctr + v * h_env
            row.append(bm.verts.new((x_edge, y_wave, z_pt)))
        grid.append(row)

    for iu in range(n_u):
        for iv in range(n_v):
            if sgn > 0:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            else:
                bm.faces.new((grid[iu][iv], grid[iu][iv + 1], grid[iu + 1][iv + 1], grid[iu + 1][iv]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = 0.0
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj, grid


def build_acc_back_sun_carpet_wings():
    gcw.clear_scene()
    royal_gold = gcw.gmat("SunCarpet_RoyalGold", (0.98, 0.80, 0.24), roughness=0.20, metallic=0.78, coat=0.26)
    crimson = gcw.gmat("SunCarpet_CrimsonWeave", (0.86, 0.14, 0.20), roughness=0.56, double_sided=True)
    turq = gcw.gmat("SunCarpet_TurquoiseSilk", (0.12, 0.74, 0.78), roughness=0.46, double_sided=True)
    gold_trim = gcw.gmat("SunCarpet_GoldTrim", (0.98, 0.84, 0.34), roughness=0.34, metallic=0.48)
    med_gem = gcw.gmat(
        "SunCarpet_MedallionGem", (0.26, 0.96, 0.94), roughness=0.10, coat=0.72,
        emission_srgb=(0.20, 0.92, 0.90), emission_strength=2.20,
    )
    lantern_glow = gcw.gmat(
        "SunCarpet_LanternGlow", (1.00, 0.88, 0.40), roughness=0.10, coat=0.65,
        emission_srgb=(1.00, 0.78, 0.22), emission_strength=3.00,
    )

    parts = []

    # 1. Ornate Golden Sun-Medallion Clasp sitting flush on hero's upper back (Y_bl = +0.00..+0.04 -> ZERO chest poke-through & ZERO gap!)
    parts.extend([
        gcw.add_prim("cyl", "SunClaspBaseDisc", royal_gold, loc=(0.0, 0.016, 0.00), rot_deg=(90, 0, 0), radius=0.096, depth=0.032, vertices=24),
        gcw.add_prim("torus", "SunClaspOuterRing", royal_gold, loc=(0.0, 0.030, 0.00), rot_deg=(90, 0, 0), major_radius=0.096, minor_radius=0.016, major_segments=26, minor_segments=8),
        gcw.add_prim("torus", "SunClaspInnerRing", turq, loc=(0.0, 0.034, 0.00), rot_deg=(90, 0, 0), major_radius=0.064, minor_radius=0.011, major_segments=22, minor_segments=8),
        gcw.add_prim("sphere", "SunClaspCenterGem", med_gem, loc=(0.0, 0.038, 0.00), scale=(0.048, 0.022, 0.048), segments=16, ring_count=10),
    ])
    # 12 Alternating Sculpted Golden Sun Rays radiating around the medallion clasp!
    for ri in range(12):
        ra = ri * math.tau / 12.0
        r_tip = 0.148 if ri % 2 == 0 else 0.124
        p0 = (math.cos(ra) * 0.092, 0.026, math.sin(ra) * 0.092)
        p1 = (math.cos(ra) * r_tip, 0.032, math.sin(ra) * r_tip)
        parts.append(_add_strut(f"SunClaspRay_{ri}", royal_gold, p0, p1, radius=0.016, r_top=0.004, vertices=6))

    # 2. Billowing Twin Crimson-Gold & Turquoise Royal Woven Desert Wind-Ribbons Unfurling Like Magic-Carpet Wings!
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        # Upper Primary Crimson Woven Magic-Carpet Wing!
        wing_obj, _ = _build_carpet_wing_ribbon(
            f"SunCarpetUpperWing_{stag}", crimson, sgn=sgn,
            z_shift=0.055, span_x=0.56, half_h=0.132, y_back=0.032, sweep_back=0.195, arch_z=0.195, thick=0.015,
        )
        parts.append(wing_obj)

        # Raised Golden Woven Piping along TOP, BOTTOM & INNER-STRIPE borders of the Magic-Carpet Wing + Outer Gold Fringe!
        top_edge, bot_edge, inner_top, inner_bot, mid_spine = [], [], [], [], []
        for iu in range(19):
            u = iu / 18.0
            x = sgn * (0.068 + u * 0.56)
            yb = 0.032 + 0.195 * (u ** 0.88) + 0.042 * math.sin(u * math.pi * 2.0) * (u ** 0.5)
            zc = 0.055 + 0.195 * math.sin(u * math.pi * 0.72) + 0.036 * math.sin(u * math.pi * 1.8)
            h = 0.132 * (0.34 + 0.66 * (u ** 0.45)) * (1.0 + 0.08 * math.sin(u * math.pi))
            top_edge.append((x, yb + 0.012 * math.sin(u * math.pi * 3.0 + 1.0) * u, zc + h))
            bot_edge.append((x, yb + 0.012 * math.sin(u * math.pi * 3.0 - 1.0) * u, zc - h))
            inner_top.append((x, yb + 0.014 * u, zc + h * 0.62))
            inner_bot.append((x, yb + 0.014 * u, zc - h * 0.62))
            mid_spine.append((x, yb + 0.016 * u, zc))
        parts.append(ch.build_loft_tube(f"SunCarpetTopTrim_{stag}", gold_trim, top_edge, [0.012] * 19, n_seg=8))
        parts.append(ch.build_loft_tube(f"SunCarpetBotTrim_{stag}", gold_trim, bot_edge, [0.012] * 19, n_seg=8))
        # Woven Turquoise Inner Carpet Stripes following the magic-carpet ribbon wave!
        parts.append(ch.build_loft_tube(f"SunCarpetTurqBandHi_{stag}", turq, inner_top[3:17], [0.011] * 14, n_seg=8, aspect_y=0.65))
        parts.append(ch.build_loft_tube(f"SunCarpetTurqBandLo_{stag}", turq, inner_bot[3:17], [0.011] * 14, n_seg=8, aspect_y=0.65))
        # Crisp Faceted Woven Turquoise & Gold Carpet Diamond Medallion centered on BOTH sides of each wing!
        med_p = Vector(mid_spine[10])
        parts.append(_add_faceted_crystal(f"SunCarpetWingDiamondTurq_{stag}", turq, med_p, 0.110, 0.022, 0.068, rot_deg=(0, sgn * -10, sgn * -18), sides=4))
        parts.append(_add_faceted_crystal(f"SunCarpetWingDiamondGold_{stag}", royal_gold, med_p, 0.056, 0.026, 0.036, rot_deg=(0, sgn * -10, sgn * -18), sides=4))
        # Festive Magic-Carpet Golden Fringe Tassels fluttering off the outer swallowtail edge!
        for ti, tv in enumerate([-0.92, -0.46, 0.0, 0.46, 0.92]):
            tip_x = sgn * (0.628 - 0.032 * (1.0 - tv * tv))
            tip_y = 0.227 + 0.016 * math.cos(tv * math.pi * 0.5)
            tip_z = 0.194 + tv * 0.132
            parts.append(gcw.add_prim(
                "cone", f"SunCarpetWingTassel_{stag}_{ti}", gold_trim,
                loc=(tip_x + sgn * 0.034, tip_y + 0.008, tip_z),
                rot_deg=(0, sgn * -90, sgn * -12), radius1=0.016, radius2=0.005, depth=0.072, vertices=8,
            ))

        # Lower Secondary Flowing Turquoise & Gold Silk Wind-Ribbon unfurling downward-outward!
        low_obj, _ = _build_carpet_wing_ribbon(
            f"SunCarpetLowerRibbon_{stag}", turq, sgn=sgn,
            z_shift=-0.085, span_x=0.40, half_h=0.064, y_back=0.036, sweep_back=0.175, arch_z=-0.165, thick=0.012,
        )
        parts.append(low_obj)
        # Golden silk border piping & tassel tip on lower turquoise wind-ribbon!
        low_pts = []
        for iu in range(13):
            u = iu / 12.0
            lx = sgn * (0.068 + u * 0.40)
            ly = 0.036 + 0.175 * (u ** 0.88) + 0.042 * math.sin(u * math.pi * 2.0) * (u ** 0.5) + 0.012 * u
            lz = -0.085 - 0.165 * math.sin(u * math.pi * 0.72) + 0.022 * math.sin(u * math.pi * 1.8)
            low_pts.append((lx, ly, lz))
        parts.append(ch.build_loft_tube(f"SunCarpetLowerGoldLine_{stag}", gold_trim, low_pts, [0.010] * 13, n_seg=8))
        ltip = low_pts[-1]
        parts.append(gcw.add_prim("cone", f"SunCarpetLowerTassel_{stag}", gold_trim, loc=(ltip[0] + sgn * 0.018, ltip[1] + 0.008, ltip[2] - 0.034), rot_deg=(0, sgn * -24, 0), radius1=0.018, radius2=0.005, depth=0.068, vertices=8))

        # 3. Pass 2: TWO TINY DANGLING BRASS OASIS LANTERN CHARMS hung clearly behind ribbons (Y=0.112, X=+-0.140 -> 100% unobstructed!)
        lx, ly, lz_top = sgn * 0.142, 0.112, -0.048
        parts.extend([
            # Curved brass suspension bracket & delicate chain
            ch.build_loft_tube(f"SunLanternChain_{stag}", royal_gold, [
                (sgn * 0.065, 0.034, -0.048),
                (lx, ly, lz_top),
                (lx, ly + 0.006, lz_top - 0.058),
            ], [0.007, 0.007, 0.006], n_seg=8),
            # Ornate brass onion-dome lantern cap
            gcw.add_prim("cone", f"SunLanternCap_{stag}", royal_gold, loc=(lx, ly + 0.006, lz_top - 0.078), radius1=0.048, radius2=0.008, depth=0.044, vertices=12),
            # Glowing warm golden oasis glass lantern core!
            gcw.add_prim("sphere", f"SunLanternGlow_{stag}", lantern_glow, loc=(lx, ly + 0.006, lz_top - 0.130), scale=(0.042, 0.042, 0.052), segments=14, ring_count=10),
            # Brass filigree collar bands & miniature crimson-gold silk tassel beneath each lantern!
            gcw.add_prim("torus", f"SunLanternRingTop_{stag}", royal_gold, loc=(lx, ly + 0.006, lz_top - 0.100), major_radius=0.044, minor_radius=0.007, major_segments=14, minor_segments=6),
            gcw.add_prim("torus", f"SunLanternRingBot_{stag}", royal_gold, loc=(lx, ly + 0.006, lz_top - 0.166), major_radius=0.036, minor_radius=0.008, major_segments=14, minor_segments=6),
            gcw.add_prim("cone", f"SunLanternFoot_{stag}", royal_gold, loc=(lx, ly + 0.006, lz_top - 0.184), rot_deg=(180, 0, 0), radius1=0.032, radius2=0.006, depth=0.026, vertices=10),
            gcw.add_prim("cone", f"SunLanternTassel_{stag}", crimson, loc=(lx, ly + 0.006, lz_top - 0.224), radius1=0.017, radius2=0.005, depth=0.052, vertices=8),
        ])

    gcw.export_static_glb(
        parts, "acc_back_sun_carpet_wings.glb", "AccBackSunCarpetWings_AO", 512, 0.26,
        mul_ao=False, join_all=True, skip_mat_keywords=("glow", "gem"),
    )


# ===========================================================================
# AUTOMATED GLTF BINARY JSON, POLY COUNT & GODOT Y-UP BOUNDS AUDIT
# ===========================================================================
def _inspect_glb_stats(glb_path, expected_anims=None, expected_nodes=None, mat_check_fn=None, mat_check_desc=""):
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
    nodes_map = {n.get("name", ""): [round(v, 3) for v in n.get("translation", [0.0, 0.0, 0.0])] for n in j.get("nodes", []) if n.get("name")}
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
    if expected_nodes:
        missing = [en for en in expected_nodes if en not in nodes_map]
        if missing:
            ok = False
            issues.append(f"missingNodes={missing}")
    if mat_check_fn is not None:
        bad = [n for n in mat_names if not mat_check_fn(n)]
        if bad:
            ok = False
            issues.append(f"badMats({mat_check_desc})={bad}")

    status = "PASS" if ok else f"FAIL ({', '.join(issues)})"
    bstr = f"size={bounds[2]} y=[{bounds[0][1]}..{bounds[1][1]}]" if bounds else "bounds=N/A"
    print(
        f"[AUDIT] {os.path.basename(glb_path):38s} | {size_bytes:8,d} B | tris={total_tris:6,d} | "
        f"mats={len(mats):2d} occ={occ_tex:2d} bcTex={base_color_tex} nullMat={null_mat_prims} anims={anims:2d} | {bstr} -> {status}"
    )
    if expected_nodes:
        print(f"        nodes: { {k: nodes_map.get(k) for k in expected_nodes} }")
    return ok


def audit_all_exports():
    specs = [
        (os.path.join(CUSTOM_DIR, "boss_sun_sphinx.glb"), 0, ["BossBody", "BossCore", "BossCrownRing", "BossArmL", "BossArmR"], lambda n: n.startswith("SunSphinx_"), "SunSphinx_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_konpeito_meteor_crystal.glb"), 0, None, lambda n: n.startswith("KonpeitoStar_"), "KonpeitoStar_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_desert_sun_sail_pad.glb"), 0, None, lambda n: n.startswith("SunSail_"), "SunSail_*"),
        (os.path.join(FEMALE_DIR, "NausicaaOasisDancer.glb"), 21, None, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(MALE_DIR, "AshitakaDuneNomad.glb"), 21, None, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(CUSTOM_DIR, "hero_hair_desert_ponytail_jewel.glb"), 0, None, lambda n: n in ("Hero_Hair", "HairAcc_DesertGold", "HairAcc_DesertJewel"), "Hero_Hair/HairAcc_Desert*"),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_camel_plush.glb"), 0, None, lambda n: n.startswith("CamelPlush_"), "CamelPlush_*"),
        (os.path.join(CUSTOM_DIR, "acc_back_sun_carpet_wings.glb"), 0, None, lambda n: n.startswith("SunCarpet_"), "SunCarpet_*"),
    ]
    all_ok = True
    print("\n================ ROUND 61 GLTF JSON AUDIT ================")
    for path, ea, en, mfn, mdesc in specs:
        if os.path.exists(path):
            if not _inspect_glb_stats(path, expected_anims=ea, expected_nodes=en, mat_check_fn=mfn, mat_check_desc=mdesc):
                all_ok = False
        else:
            print(f"[AUDIT] MISSING: {path}")
            all_ok = False
    print("==========================================================\n")
    return all_ok


# ===========================================================================
# SILENT CYCLES OPTIX PASS 2 VISUAL AUDIT CONTACT SHEETS (%TEMP%/r61_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.90, 0.88, 0.84)):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R61AuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 1.12

    def add_area(name, loc, rot_deg, energy, size=6.0, col=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)

    add_area("KeyLight", (-4.5, -8.5, 6.8), (52, 0, -24), 2600.0, 6.5, (1.0, 0.97, 0.90))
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


def render_sheet_1_boss_and_props():
    """Sheet 1:
    Top row:    boss_sun_sphinx.glb (Front-3/4, Side-3/4, Back-3/4)
    Bottom-L:   ghibli_konpeito_meteor_crystal.glb (Front-3/4, High-3/4)
    Bottom-R:   ghibli_desert_sun_sail_pad.glb (Front-3/4, Side-Back-3/4)"""
    scene = _setup_studio_scene((0.24, 0.22, 0.34))  # Warm desert starlight twilight backdrop so glowing gold, turquoise & Konpeito pop!
    ped_mat = gcw.gmat("R61BossPed", (0.76, 0.66, 0.50), roughness=0.76)

    sphinx_glb = os.path.join(CUSTOM_DIR, "boss_sun_sphinx.glb")
    meteor_glb = os.path.join(CUSTOM_DIR, "ghibli_konpeito_meteor_crystal.glb")
    sail_glb = os.path.join(CUSTOM_DIR, "ghibli_desert_sun_sail_pad.glb")

    # Top row: Sun Sphinx Boss from 3 angles (Front-3/4, Side-3/4, Back-3/4)
    for idx, (gx, yaw) in enumerate([(-4.75, -24.0), (0.0, -76.0), (4.75, 148.0)]):
        slot = bpy.data.objects.new(f"SphinxSlot_{idx}", None)
        slot.location = (gx, 0.0, 0.55)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(sphinx_glb, slot, scale=0.72)
        gcw.add_prim("cyl", f"SphinxPed_{idx}", ped_mat, loc=(gx, 0.0, 0.47), radius=1.80, depth=0.16, vertices=28)

    # Bottom-Left: Konpeito Starfall Meteor Cluster from 2 angles (Front-3/4 & High-3/4)
    for mi, (mx, pitch, yaw) in enumerate([(-5.10, 0.0, -24.0), (-2.15, 22.0, 128.0)]):
        mslot = bpy.data.objects.new(f"MeteorSlot_{mi}", None)
        mslot.location = (mx, 0.0, -3.40)
        mslot.rotation_euler = (math.radians(pitch), 0.0, math.radians(yaw))
        scene.collection.objects.link(mslot)
        _import_glb_under_parent(meteor_glb, mslot, scale=1.55)
        mped = gcw.add_prim("cyl", f"MeteorPed_{mi}", ped_mat, loc=(0.0, 0.0, -0.06), radius=1.45, depth=0.12, vertices=24)
        mped.parent = mslot

    # Bottom-Right: Oasis Sun-Sail Wind Launcher from 2 angles (Front-3/4 open pad & Side-Back-3/4 showing mast/vane!)
    for si, (sx, pitch, yaw) in enumerate([(1.65, 12.0, -26.0), (5.05, 10.0, 134.0)]):
        sslot = bpy.data.objects.new(f"SailSlot_{si}", None)
        sslot.location = (sx, 0.0, -3.45)
        sslot.rotation_euler = (math.radians(pitch), 0.0, math.radians(yaw))
        scene.collection.objects.link(sslot)
        _import_glb_under_parent(sail_glb, sslot, scale=0.86)

    cam_d = bpy.data.cameras.new("BossPropCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 14.8
    cam = bpy.data.objects.new("BossPropCam", cam_d)
    cam.location = Vector((0.0, -18.0, 0.40))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.40)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1280
    out_png = os.path.join(PREVIEW_DIR, "sheet1_boss_and_props.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND61] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_hero_outfits():
    """Sheet 2: NausicaaOasisDancer (Front | 3/4 | Back-3/4) & AshitakaDuneNomad (Front | 3/4 | Back-3/4) in exact REST pose!"""
    scene = _setup_studio_scene((0.91, 0.88, 0.82))
    ped_mat = gcw.gmat("R61HeroPed", (0.80, 0.72, 0.60), roughness=0.74)

    naus_glb = os.path.join(FEMALE_DIR, "NausicaaOasisDancer.glb")
    ashi_glb = os.path.join(MALE_DIR, "AshitakaDuneNomad.glb")

    slots = [
        (-1.45, 0.95, 0.0, naus_glb),
        (0.00, 0.95, -32.0, naus_glb),
        (1.45, 0.95, 148.0, naus_glb),
        (-1.45, -1.05, 0.0, ashi_glb),
        (0.00, -1.05, -32.0, ashi_glb),
        (1.45, -1.05, 148.0, ashi_glb),
    ]

    for idx, (gx, gz, yaw, h_glb) in enumerate(slots):
        slot = bpy.data.objects.new(f"HeroSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        _reset_armatures_to_rest(h_objs)
        gcw.add_prim("cyl", f"HeroPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("OutfitCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.55
    cam = bpy.data.objects.new("OutfitCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.78))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.78)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet2_hero_outfits.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND61] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_hero_hair_desert_fit():
    """Sheet 3: hero_hair_desert_ponytail_jewel.glb overlaid on BOTH Female (NausicaaOasisDancer) & Male (AshitakaDuneNomad)
    heads at exact HEAD_BONE_Z = 1.125! Columns: Front (0) | 3/4 (-36) | Side-Back (128) | Back (180)."""
    scene = _setup_studio_scene((0.91, 0.88, 0.83))
    ped_mat = gcw.gmat("R61HairPed", (0.80, 0.72, 0.60), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "NausicaaOasisDancer.glb")
    male_glb = os.path.join(MALE_DIR, "AshitakaDuneNomad.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_desert_ponytail_jewel.glb")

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
            # Exact head-bone origin attachment (Transform3D.IDENTITY at Z=1.125!)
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
    out_png = os.path.join(PREVIEW_DIR, "sheet3_hero_hair_desert_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND61] Rendered Sheet 3 -> {out_png}")


def render_sheet_4_camel_plush_and_sun_wings():
    """Sheet 4:
    Top row:    chicken_outfit_camel_plush.glb overlaid on chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!)
                Front (0) | Front-3/4 (-36) | Side-Back (128) | Back (180)
    Bottom row: acc_back_sun_carpet_wings.glb overlaid on NausicaaOasisDancer (Front, Back, Side-Rear)
                & AshitakaDuneNomad (Front, Back-3/4) verifying flush spine_03 & 0% chest poke-through!"""
    scene = _setup_studio_scene((0.91, 0.89, 0.83))
    ped_mat = gcw.gmat("R61FitPed", (0.78, 0.72, 0.58), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    camel_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_camel_plush.glb")
    fem_glb = os.path.join(FEMALE_DIR, "NausicaaOasisDancer.glb")
    male_glb = os.path.join(MALE_DIR, "AshitakaDuneNomad.glb")
    wings_glb = os.path.join(CUSTOM_DIR, "acc_back_sun_carpet_wings.glb")

    # Top row: Baby Camel Plush Hoodie on chicken_royal.glb (4 angles)
    ch_xs = [-2.25, -0.75, 0.75, 2.25]
    ch_yaws = [0.0, -36.0, 128.0, 180.0]
    for idx, (gx, yaw) in enumerate(zip(ch_xs, ch_yaws)):
        slot = bpy.data.objects.new(f"CamelSlot_{idx}", None)
        slot.location = (gx, 0.0, 1.05)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot, scale=1.08)
        # Hide ONLY gold crown — LEAVE RED 3-LOBE COMB VISIBLE to verify 0% comb poke-through!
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
        _import_glb_under_parent(camel_glb, slot, scale=1.08)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, 1.02), radius=0.58, depth=0.06, vertices=24)

    # Bottom row: acc_back_sun_carpet_wings on NausicaaOasisDancer & AshitakaDuneNomad (exact spine_03 "wings" socket!)
    #   Female: spine_03(0,0,0.98) + f_pos=(0, 0.020, -0.160) -> Blender (0.0, +0.160, 1.000), scale=0.90
    #   Male:   spine_03(0,0,0.98) + m_pos=(0, 0.020, -0.172) -> Blender (0.0, +0.172, 1.000), scale=0.96
    wing_slots = [
        (-2.40, 0.0, fem_glb, (0.0, 0.160, 1.000), 0.90),    # Female Front (0% chest poke-through check!)
        (-1.20, 180.0, fem_glb, (0.0, 0.160, 1.000), 0.90),  # Female Back (wings & medallions!)
        (0.00, 108.0, fem_glb, (0.0, 0.160, 1.000), 0.90),   # Female Side-Rear (flush spine_03 check!)
        (1.20, 0.0, male_glb, (0.0, 0.172, 1.000), 0.96),    # Male Front (0% chest poke-through check!)
        (2.40, 150.0, male_glb, (0.0, 0.172, 1.000), 0.96),  # Male Back-3/4 (flush fit & lanterns!)
    ]
    for idx, (gx, yaw, h_glb, w_loc, w_sc) in enumerate(wing_slots):
        slot = bpy.data.objects.new(f"WingSlot_{idx}", None)
        slot.location = (gx, 0.0, -1.02)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        _reset_armatures_to_rest(h_objs)
        # SkinApplier hides built-in HeroCape/CapeBorder when equipping back accessories!
        _hide_nodes_by_substr(h_objs, ["HeroCape", "CapeBorder"])
        _import_glb_under_parent(wings_glb, slot, loc=w_loc, scale=w_sc)
        gcw.add_prim("cyl", f"WingPed_{idx}", ped_mat, loc=(gx, 0.0, -1.05), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("FitCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 6.35
    cam = bpy.data.objects.new("FitCam", cam_d)
    cam.location = Vector((0.0, -8.5, 0.72))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1180
    out_png = os.path.join(PREVIEW_DIR, "sheet4_camel_plush_and_sun_wings_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND61] Rendered Sheet 4 -> {out_png}")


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
        if not only_flags or "--only-boss" in only_flags:
            build_boss_sun_sphinx()
        if not only_flags or "--only-props" in only_flags:
            build_ghibli_konpeito_meteor_crystal()
            build_ghibli_desert_sun_sail_pad()
        if not only_flags or "--only-heroes" in only_flags:
            build_nausicaa_oasis_dancer_female()
            build_ashitaka_dune_nomad_male()
        if not only_flags or "--only-hair" in only_flags:
            build_hero_hair_desert_ponytail_jewel()
        if not only_flags or "--only-chicken" in only_flags:
            build_chicken_outfit_camel_plush()
        if not only_flags or "--only-wings" in only_flags:
            build_acc_back_sun_carpet_wings()

    if "--no-preview" not in args:
        if not only_flags or "--only-boss" in only_flags or "--only-props" in only_flags:
            render_sheet_1_boss_and_props()
        if not only_flags or "--only-heroes" in only_flags:
            render_sheet_2_hero_outfits()
        if not only_flags or "--only-hair" in only_flags or "--only-heroes" in only_flags:
            render_sheet_3_hero_hair_desert_fit()
        if not only_flags or "--only-chicken" in only_flags or "--only-wings" in only_flags or "--only-heroes" in only_flags:
            render_sheet_4_camel_plush_and_sun_wings()

    ok = audit_all_exports()
    print(f"[ROUND61] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
