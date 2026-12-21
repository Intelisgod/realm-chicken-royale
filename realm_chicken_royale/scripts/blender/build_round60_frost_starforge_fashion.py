# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
r"""
Round 60 Studio Ghibli Frostpeak Wyrm, Starforge, Campfire Stew & 60th Anniversary Fashion Builder
(Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (NEVER touching any existing GLB or .gd file):
  1. assets/models/custom/boss_frost_wyrm.glb                 — World Boss #4: Frostpeak Glacier Spirit Wyrm (~4.6m + CrownRing @ Y=4.75m)
                                                                Exact nodes: BossBody, BossCore, BossCrownRing, BossArmL, BossArmR
  2. assets/models/custom/ghibli_campfire_soup_pot.glb        — Cozy Ghibli Campfire Stew Cauldron (r~0.62m tripod, h~1.28m, Z=0)
  3. assets/models/custom/ghibli_starforge_anvil_crystal.glb  — Starforged Mythic Ascension Crystal (~1.25m centered on origin)
  4. assets/models/heroes_female/SanFrostEmissary.glb         — 26th Female Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  5. assets/models/heroes_male/HowlAnniversaryPrince.glb      — 25th Male Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  6. assets/models/custom/hero_hair_aurora_braid_crown.glb    — 16th Standalone Hero Hairstyle (Hero_Hair + HairAcc_AuroraCrystal/Ribbon)
  7. assets/models/custom/chicken_outfit_penguin_parka.glb    — 15th Plush Chicken Costume (PenguinParka_* mats, 0% comb poke-through)
  8. assets/models/custom/mount_hair_starlight_mane.glb       — 10th Pony Hairstyle (Hair + StarMane_* mats, 0% ear/eye clipping)

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_round60_frost_starforge_fashion.py

Optional flags:
  --only-boss | --only-props | --only-heroes | --only-hair | --only-chicken | --only-pony
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r60_previews/.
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
import build_ghibli_mounts as gmounts
import build_standalone_hero_hairstyles as shair

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
FEMALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female")
MALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male")
MOUNTS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "mounts")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r60_previews")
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
    alpha=0.72,
    roughness=0.12,
    metallic=0.0,
    coat=0.55,
    emission_srgb=None,
    emission_strength=0.0,
):
    """Create a glTF BLEND translucent material with baseColorTex=0 (works in Cycles & Godot Forward+)."""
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
    """Faceted tapering ice-crystal shard pointing strictly from p0 -> p1."""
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


def _add_konpeito_star(parts, prefix, mat, loc, radius=0.055, rot_deg=(0, 0, 0)):
    """Sculpt an adorable iconic Studio Ghibli spiky sugar Konpeito star-candy!"""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    parts.append(gcw.add_prim("sphere", f"{prefix}_Core", mat, loc=ctr, radius=radius * 0.72, segments=12, ring_count=8))
    dirs = [
        (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
        (0.7, 0.7, 0.4), (-0.7, 0.7, -0.4), (0.7, -0.7, -0.4), (-0.7, -0.7, 0.4),
    ]
    for di, d in enumerate(dirs):
        dv = (rmat @ Vector(d).normalized()) * (radius * 0.74)
        parts.append(gcw.add_prim(
            "sphere", f"{prefix}_Nub_{di}", mat,
            loc=ctr + dv, radius=radius * 0.39, segments=8, ring_count=6,
        ))


def _add_snowflake_emblem(parts, prefix, mat, core_mat, loc, rot_deg=(0, 0, 0), radius=0.048, thick=0.010):
    """Sculpt a crisp 6-pointed Ghibli snowflake crystal emblem oriented in local XZ plane facing -Y."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    parts.append(gcw.add_prim(
        "sphere", f"{prefix}_Hub", core_mat,
        loc=ctr, rot_deg=rot_deg,
        scale=(radius * 0.28, thick * 1.1, radius * 0.28),
        segments=10, ring_count=6,
    ))
    for i in range(6):
        ang = i * math.tau / 6.0
        d_loc = Vector((math.cos(ang), 0.0, math.sin(ang)))
        p0 = ctr + rmat @ (d_loc * (radius * 0.14))
        p1 = ctr + rmat @ (d_loc * radius)
        parts.append(_add_strut(f"{prefix}_Arm_{i}", mat, p0, p1, radius=thick * 0.42, r_top=thick * 0.24, vertices=6))
        # Tiny diamond tip & chevron barbs
        parts.append(gcw.add_prim("sphere", f"{prefix}_Tip_{i}", mat, loc=p1, radius=thick * 0.56, segments=6, ring_count=4))
        for side_ang in (-0.62, 0.62):
            b_dir = Vector((math.cos(ang + side_ang), 0.0, math.sin(ang + side_ang)))
            b0 = ctr + rmat @ (d_loc * (radius * 0.58))
            b1 = b0 + rmat @ (b_dir * (radius * 0.34))
            parts.append(_add_strut(f"{prefix}_Barb_{i}_{side_ang:.1f}", mat, b0, b1, radius=thick * 0.30, r_top=thick * 0.18, vertices=6))


def _add_ribbon_fin(name, mat, spine_pts, sweep_vecs, thickness=0.020, n_v=5, scallop_freq=4.0, scallop_amp=0.12):
    """Smoothly scalloped translucent aurora fin sheet."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_u = len(spine_pts)
    grid = []
    for iu in range(n_u):
        u = iu / float(max(1, n_u - 1))
        env = math.sin(u * math.pi) ** 0.44
        scallop = 1.0 + scallop_amp * math.sin(u * math.pi * scallop_freq)
        p0 = Vector(spine_pts[iu])
        wv = Vector(sweep_vecs[iu]) * (env * scallop)
        row = []
        for iv in range(n_v + 1):
            v = iv / float(n_v)
            ripple = math.sin(u * math.pi * 2.5 + v * 1.8) * 0.018 * (v * v)
            row.append(bm.verts.new(p0 + wv * v + Vector((ripple, 0.0, 0.0))))
        grid.append(row)
    for iu in range(n_u - 1):
        for iv in range(n_v):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    if thickness > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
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
    print(f"[ROUND60] Exported {out_folder}/{out_file} ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 1. assets/models/custom/boss_frost_wyrm.glb
#    World Boss #4: Frostpeak Glacier Spirit Wyrm (~4.6m tall + CrownRing @ Y=4.75m)
#    Facing -Y_bl (+Z_gd), strictly grounded at Z=0.0
#    Exact subnodes for WorldBoss._process:
#      BossBody, BossCore, BossCrownRing, BossArmL, BossArmR
# ===========================================================================
def build_boss_frost_wyrm():
    gcw.clear_scene()
    snow_ivory = gcw.gmat("FrostWyrm_SnowIvory", (0.94, 0.96, 0.99), roughness=0.52, coat=0.10)
    glacier_arm = gcw.gmat("FrostWyrm_GlacierArmor", (0.28, 0.62, 0.90), roughness=0.28, metallic=0.14, coat=0.36)
    deep_ice = gcw.gmat("FrostWyrm_DeepIcePlate", (0.14, 0.34, 0.64), roughness=0.36, metallic=0.18, coat=0.26)
    frost_fur = gcw.gmat("FrostWyrm_FrostFur", (0.95, 0.99, 1.00), roughness=0.84, spec=0.18)
    frost_gold = gcw.gmat("FrostWyrm_FrostGold", (0.96, 0.80, 0.32), roughness=0.22, metallic=0.72, coat=0.22)
    crystal_cyan = _make_translucent_mat(
        "FrostWyrm_CrystalAntler", (0.44, 0.92, 1.00), alpha=0.82, roughness=0.08, coat=0.76,
        emission_srgb=(0.24, 0.86, 1.00), emission_strength=1.50,
    )
    aurora_teal = _make_translucent_mat(
        "FrostWyrm_AuroraTealFin", (0.18, 0.94, 0.84), alpha=0.80, roughness=0.14, coat=0.55,
        emission_srgb=(0.14, 0.90, 0.80), emission_strength=1.65,
    )
    ice_heart = gcw.gmat(
        "FrostWyrm_CoreIceHeart", (0.64, 0.98, 1.00), roughness=0.08, coat=0.70,
        emission_srgb=(0.36, 0.94, 1.00), emission_strength=3.20,
    )
    eye_glow = gcw.gmat(
        "FrostWyrm_SpiritEye", (0.18, 0.96, 0.92), roughness=0.10, coat=0.65,
        emission_srgb=(0.16, 0.92, 0.88), emission_strength=2.60,
    )
    eye_dark = gcw.gmat("FrostWyrm_EyePupil", (0.06, 0.12, 0.22), roughness=0.10, coat=0.75)
    eye_spark = gcw.gmat("FrostWyrm_EyeSparkle", (1.0, 1.0, 1.0), roughness=0.06, emission_srgb=(1.0, 1.0, 1.0), emission_strength=2.2)

    b_parts = []

    # 1. Coiled Grounded Glacier Wyrm Tail & Plump Upright Dragon Lower Body (strictly grounded Z >= 0.0!)
    # Sweeping Haku-like serpentine tail coiled gracefully behind & beside the base (kept clear of front feet!), planted firmly on Z=0.0!
    tail_pts = [
        (0.00, 0.35, 0.56),
        (0.32, 1.12, 0.42),
        (1.02, 1.56, 0.34),
        (1.62, 1.18, 0.32),
        (1.78, 0.48, 0.36),
        (1.66, -0.02, 0.54),
        (1.52, -0.22, 0.86),
    ]
    tail_rads = [0.64, 0.54, 0.44, 0.36, 0.28, 0.20, 0.12]
    b_parts.append(gcw.build_loft_tube("WyrmTailCore", snow_ivory, tail_pts, tail_rads, n_seg=18, aspect_y=0.90))
    # Armored glacier-blue dorsal scale plates along the coiled tail!
    for ti in range(len(tail_pts) - 1):
        p0, p1 = Vector(tail_pts[ti]), Vector(tail_pts[ti + 1])
        pm = p0.lerp(p1, 0.5)
        rad = (tail_rads[ti] + tail_rads[ti + 1]) * 0.5
        b_parts.append(gcw.add_prim(
            "sphere", f"WyrmTailScale_{ti}", glacier_arm if ti % 2 == 0 else deep_ice,
            loc=(pm.x, pm.y, pm.z + rad * 0.52),
            scale=(rad * 0.72, rad * 0.78, rad * 0.42), segments=12, ring_count=8,
        ))
    # Plush fluffy frost-fur snow-spirit tail plume + aurora-teal ribbon fin at tail tip!
    tip_p = Vector(tail_pts[-1])
    for fi, (ox, oy, oz, sc) in enumerate([
        (0.0, 0.0, 0.08, (0.28, 0.26, 0.28)),
        (-0.08, -0.08, 0.24, (0.22, 0.22, 0.24)),
        (0.08, -0.14, 0.38, (0.16, 0.16, 0.20)),
    ]):
        b_parts.append(_add_soft_puff(f"WyrmTailPlume_{fi}", frost_fur, tip_p + Vector((ox, oy, oz)), scale=sc, seed=6010 + fi, wob=0.14))
    b_parts.append(_add_ribbon_fin(
        "WyrmTailAuroraFin", aurora_teal,
        [tail_pts[2], tail_pts[3], tail_pts[4], tail_pts[5], tail_pts[6]],
        [(0.12, 0.14, 0.36), (0.24, 0.08, 0.44), (0.26, -0.04, 0.46), (0.18, -0.10, 0.42), (0.04, -0.12, 0.32)],
        thickness=0.022, n_v=5, scallop_freq=4.0, scallop_amp=0.12,
    ))

    # Grounded Sturdy Plump Glacier-Clawed Hind Legs (left & right planted solidly at Z = 0.0!)
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        lx = sgn * 0.74
        # Plump thigh & shin blending seamlessly into lower snow-ivory body
        b_parts.append(gcw.add_prim("sphere", f"WyrmHip_{stag}", snow_ivory, loc=(lx, -0.04, 1.02), scale=(0.48, 0.52, 0.56), segments=18, ring_count=12))
        b_parts.append(gcw.add_prim("sphere", f"WyrmHipArmor_{stag}", glacier_arm, loc=(lx + sgn * 0.18, -0.10, 1.08), rot_deg=(0, sgn * -22, 0), scale=(0.36, 0.42, 0.44), segments=14, ring_count=10))
        b_parts.append(gcw.add_prim("cyl", f"WyrmShin_{stag}", snow_ivory, loc=(lx * 1.02, -0.18, 0.46), rot_deg=(12, 0, 0), radius=0.30, depth=0.72, vertices=16))
        # Fluffy snow-fur ankle cuff + grounded flat dragon footpad resting squarely on Z = 0.0!
        b_parts.append(gcw.add_prim("torus", f"WyrmAnkleFur_{stag}", frost_fur, loc=(lx * 1.02, -0.24, 0.28), major_radius=0.30, minor_radius=0.10, major_segments=18, minor_segments=8))
        b_parts.append(gcw.add_prim("cyl", f"WyrmFootBase_{stag}", deep_ice, loc=(lx * 1.02, -0.32, 0.12), radius=0.38, depth=0.24, vertices=16))
        b_parts.append(gcw.add_prim("sphere", f"WyrmFootDome_{stag}", snow_ivory, loc=(lx * 1.02, -0.34, 0.20), scale=(0.36, 0.44, 0.20), segments=16, ring_count=10))
        # 3 Faceted Cyan Frost Claws grounded cleanly at Z >= 0.02 facing -Y (+Z_gd)!
        for ci, cx_off in enumerate([-0.20, 0.0, 0.20]):
            c_base = (lx * 1.02 + cx_off, -0.64, 0.12)
            c_tip = (lx * 1.02 + cx_off * 1.25, -0.94, 0.05)
            b_parts.append(_add_crystal_spike(f"WyrmFootClaw_{stag}_{ci}", crystal_cyan, c_base, c_tip, r_base=0.072, r_mid=0.042, sides=6))

    # 2. Plump Snow-Ivory & Glacier-Blue Armored Wyrm Torso (Z = 0.50..3.25)
    body_pts = [
        (0.0, 0.12, 0.54),
        (0.0, 0.04, 1.15),
        (0.0, -0.06, 1.88),
        (0.0, -0.14, 2.58),
        (0.0, -0.22, 3.12),
    ]
    b_parts.append(gcw.build_loft_tube("WyrmTorsoCore", snow_ivory, body_pts, [0.84, 0.96, 1.04, 0.98, 0.68], n_seg=24, aspect_y=0.92))
    # Pass 2: Contoured Overlapping Glacier-Blue Dragon Belly Armor Scales (Front -58..+58 deg) & Dorsal Carapace Plates (Back 130..230 deg — ZERO hula-hoop poke-through!)
    belly_tiers = [
        (0.84, 1.10, 0.96, 0.99, glacier_arm),
        (1.12, 1.40, 0.99, 1.02, deep_ice),
        (1.42, 1.72, 1.02, 1.04, glacier_arm),
        (1.74, 2.02, 1.04, 1.03, deep_ice),
    ]
    for bi, (zb, zt, rb, rt, bmat) in enumerate(belly_tiers):
        b_parts.append(ch.build_contoured_cloth_panel(
            f"WyrmBellyScale_{bi}", bmat,
            [(rb * 0.97, zt), (rt * 1.01, (zb + zt) * 0.5), (rb * 0.95, zb)],
            ang_start_deg=-52.0 + bi * 2.0, ang_end_deg=52.0 - bi * 2.0, scale_y=0.94,
            r_inner_pad=-0.02, thickness=0.068, n_arc=14, hem_round_deg=10.0,
        ))
        # Subtle frost-gold chevron rivet bar accenting every other belly plate
        if bi % 2 == 0:
            b_parts.append(gcw.add_prim("sphere", f"WyrmBellyGoldStud_{bi}", frost_gold, loc=(0.0, -rt * 0.98, (zb + zt) * 0.5), scale=(0.14, 0.05, 0.045), segments=10, ring_count=6))
    # Sculpted Glacier-Blue Back Carapace Plates hugging rear spine cleanly beneath the aurora dorsal fin!
    for bi, (zb, zt, rb, rt, bmat) in enumerate([
        (1.05, 1.52, 0.96, 1.02, glacier_arm),
        (1.56, 2.10, 1.02, 1.04, deep_ice),
        (2.14, 2.68, 1.03, 0.96, glacier_arm),
    ]):
        b_parts.append(ch.build_contoured_cloth_panel(
            f"WyrmBackCarapace_{bi}", bmat,
            [(rt * 0.96, zt), (max(rb, rt) * 0.99, (zb + zt) * 0.5), (rb * 0.94, zb)],
            ang_start_deg=134.0, ang_end_deg=226.0, scale_y=0.92,
            r_inner_pad=-0.02, thickness=0.064, n_arc=12, hem_round_deg=10.0,
        ))
    # Twin Sculpted Glacier-Blue Pectoral Shoulder Shields + Frost-Gold Trim framing the glowing BossCore cavity!
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        b_parts.append(gcw.add_prim(
            "sphere", f"WyrmPecArmor_{stag}", glacier_arm,
            loc=(sgn * 0.72, -0.58, 2.52), rot_deg=(-10, sgn * 16, -sgn * 22),
            scale=(0.56, 0.36, 0.56), segments=18, ring_count=12,
        ))
        b_parts.append(gcw.add_prim(
            "torus", f"WyrmPecGoldRim_{stag}", frost_gold,
            loc=(sgn * 0.68, -0.68, 2.50), rot_deg=(80, sgn * 18, -sgn * 22),
            scale=(0.82, 1.0, 0.65), major_radius=0.46, minor_radius=0.048,
            major_segments=20, minor_segments=8,
        ))
    # Dark glacier chest cavity recess & golden frost ring cradling BossCore at (0, -0.96, 2.48)!
    b_parts.append(gcw.add_prim("sphere", "WyrmCoreRecess", deep_ice, loc=(0.0, -0.82, 2.48), scale=(0.46, 0.24, 0.54), segments=18, ring_count=10))
    b_parts.append(gcw.add_prim("torus", "WyrmCoreBezel", frost_gold, loc=(0.0, -0.94, 2.48), rot_deg=(90, 0, 0), scale=(0.94, 1.0, 1.12), major_radius=0.48, minor_radius=0.055, major_segments=24, minor_segments=8))

    # 3. Plush Furry Frost Collar (ringing upper chest, shoulders & neck base like Miyazaki snow-spirit ruff!)
    n_ruff = 14
    for ri in range(n_ruff):
        a = (ri / float(n_ruff)) * math.tau
        rx_c = math.sin(a) * 0.94
        ry_c = -0.18 - math.cos(a) * 0.86
        # Dip gently in front so BossCore shines unobstructed!
        rz_c = 2.98 + 0.16 * max(0.0, math.cos(a - math.pi)) + (0.06 if ri % 2 == 0 else -0.04)
        sc_r = 0.34 if abs(math.sin(a)) > 0.5 else 0.30
        b_parts.append(_add_soft_puff(
            f"WyrmFrostCollar_{ri}", frost_fur, (rx_c, ry_c, rz_c),
            scale=(sc_r * 1.12, sc_r * 1.02, sc_r * 0.88), seed=6030 + ri, wob=0.14,
        ))

    # 4. Graceful Upright Snow-Ivory Neck & Expressive Miyazaki Frost-Dragon Head (Z = 3.05..4.15, facing -Y!)
    neck_pts = [
        (0.0, -0.18, 2.98),
        (0.0, -0.28, 3.36),
        (0.0, -0.34, 3.68),
    ]
    b_parts.append(gcw.build_loft_tube("WyrmNeck", snow_ivory, neck_pts, [0.58, 0.46, 0.42], n_seg=20))
    # Fluffy furry throat mane cascade
    for ni, (ny, nz, nsc) in enumerate([(-0.62, 3.16, 0.24), (-0.64, 3.40, 0.20), (-0.60, 3.58, 0.16)]):
        b_parts.append(_add_soft_puff(f"WyrmThroatFur_{ni}", frost_fur, (0.0, ny, nz), scale=(nsc * 1.3, nsc * 0.8, nsc), seed=6050 + ni, wob=0.12))

    # Shimmering Aurora-Teal Dorsal Fins cascading dramatically down the nape & entire spine!
    dorsal_spine = [
        (0.0, -0.05, 3.82),
        (0.0, 0.14, 3.44),
        (0.0, 0.42, 2.96),
        (0.0, 0.72, 2.38),
        (0.0, 0.88, 1.72),
        (0.0, 0.82, 1.08),
        (0.0, 0.65, 0.62),
    ]
    dorsal_sweep = [
        (0.0, 0.38, 0.28),
        (0.0, 0.56, 0.30),
        (0.0, 0.72, 0.24),
        (0.0, 0.76, 0.14),
        (0.0, 0.68, 0.08),
        (0.0, 0.54, 0.06),
        (0.0, 0.38, 0.05),
    ]
    b_parts.append(_add_ribbon_fin("WyrmDorsalAuroraFin", aurora_teal, dorsal_spine, dorsal_sweep, thickness=0.036, n_v=6, scallop_freq=6.0, scallop_amp=0.14))
    # Faceted cyan ice-crystal spine ridges anchoring the aurora dorsal fin!
    for di in range(len(dorsal_spine) - 1):
        sp = Vector(dorsal_spine[di])
        sw = Vector(dorsal_sweep[di])
        b_parts.append(_add_crystal_spike(f"WyrmSpineCrystal_{di}", crystal_cyan, sp, sp + sw * 0.82, r_base=0.11, r_mid=0.06, sides=6))

    # Cute-Yet-Majestic Miyazaki Dragon Head (centered around (0, -0.44, 3.74), snout toward -Y = +Z_gd!)
    hc = Vector((0.0, -0.42, 3.74))
    b_parts.extend([
        gcw.add_prim("sphere", "WyrmHeadCranium", snow_ivory, loc=hc, scale=(0.56, 0.58, 0.48), segments=24, ring_count=16),
        # Armored glacier-blue crown brow plate + golden Laputa forehead diamond crest
        gcw.add_prim("sphere", "WyrmHeadBrowArmor", glacier_arm, loc=hc + Vector((0.0, -0.06, 0.24)), scale=(0.50, 0.52, 0.30), segments=20, ring_count=12),
        _add_faceted_crystal("WyrmForeheadDiamond", ice_heart, hc + Vector((0.0, -0.50, 0.22)), 0.12, 0.08, 0.22, rot_deg=(12, 0, 0), sides=6),
        gcw.add_prim("torus", "WyrmForeheadFrame", frost_gold, loc=hc + Vector((0.0, -0.46, 0.22)), rot_deg=(78, 0, 0), major_radius=0.14, minor_radius=0.028, major_segments=18, minor_segments=8),
        # Soft rounded Miyazaki dragon snout & smiling lower jaw!
        gcw.add_prim("sphere", "WyrmSnoutUpper", snow_ivory, loc=hc + Vector((0.0, -0.52, -0.04)), scale=(0.36, 0.44, 0.24), segments=20, ring_count=12),
        gcw.add_prim("sphere", "WyrmSnoutBridge", glacier_arm, loc=hc + Vector((0.0, -0.48, 0.10)), scale=(0.24, 0.36, 0.12), segments=16, ring_count=10),
        gcw.add_prim("sphere", "WyrmJawLower", snow_ivory, loc=hc + Vector((0.0, -0.46, -0.22)), scale=(0.30, 0.38, 0.15), segments=18, ring_count=10),
        gcw.add_prim("sphere", "WyrmNoseTip", deep_ice, loc=hc + Vector((0.0, -0.92, -0.02)), scale=(0.14, 0.09, 0.09), segments=14, ring_count=10),
    ])
    # Expressive luminous spirit eyes, fluffy cheek tufts, sweeping Haku whiskers, swept ears & FACETED CYAN CRYSTAL ANTLERS!
    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        # Pass 2: Forward-angled noble-cute Miyazaki guardian eyes with glowing teal iris, dark glossy pupil & double sparkle catchlights!
        ex, ey, ez = sgn * 0.28, hc.y - 0.52, hc.z + 0.08
        b_parts.extend([
            gcw.add_prim("sphere", f"WyrmEyeGlow_{stag}", eye_glow, loc=(ex, ey, ez), rot_deg=(0, 0, -sgn * 16), scale=(0.15, 0.085, 0.14), segments=16, ring_count=12),
            gcw.add_prim("sphere", f"WyrmEyePupil_{stag}", eye_dark, loc=(ex + sgn * 0.012, ey - 0.052, ez), rot_deg=(0, 0, -sgn * 16), scale=(0.095, 0.055, 0.108), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"WyrmEyeSpark_{stag}", eye_spark, loc=(ex - sgn * 0.025, ey - 0.082, ez + 0.044), radius=0.036, segments=10, ring_count=6),
            # Expressive glacier-blue dragon brow ridge curving softly above each eye
            gcw.build_loft_tube(f"WyrmEyeBrow_{stag}", deep_ice, [
                (sgn * 0.14, ey - 0.02, ez + 0.15),
                (sgn * 0.28, ey - 0.03, ez + 0.19),
                (sgn * 0.44, ey + 0.06, ez + 0.15),
            ], [0.036, 0.046, 0.032], n_seg=8),
            # Fluffy snow-fur cheek whisker-tufts
            _add_soft_puff(f"WyrmCheekFur_{stag}", frost_fur, (sgn * 0.50, hc.y - 0.18, hc.z - 0.14), scale=(0.24, 0.22, 0.18), seed=6060 + int(sgn + 2), wob=0.14),
            # Graceful flowing Haku-style aurora frost whiskers sweeping gently outward-back!
            gcw.build_loft_tube(f"WyrmWhisker_{stag}", aurora_teal, [
                (sgn * 0.24, hc.y - 0.78, hc.z - 0.08),
                (sgn * 0.62, hc.y - 0.72, hc.z - 0.18),
                (sgn * 0.96, hc.y - 0.40, hc.z - 0.10),
                (sgn * 1.18, hc.y - 0.06, hc.z + 0.12),
            ], [0.048, 0.038, 0.026, 0.010], n_seg=10),
            # Swept glacier-lined fluffy dragon ears
            gcw.add_prim("cone", f"WyrmEarOuter_{stag}", snow_ivory, loc=(sgn * 0.56, hc.y + 0.12, hc.z + 0.16), rot_deg=(-22, sgn * 56, 0), radius1=0.18, radius2=0.03, depth=0.52, vertices=12),
            gcw.add_prim("cone", f"WyrmEarInner_{stag}", aurora_teal, loc=(sgn * 0.56, hc.y + 0.08, hc.z + 0.15), rot_deg=(-22, sgn * 56, 0), radius1=0.11, radius2=0.02, depth=0.40, vertices=10),
            # Golden antler socket ring
            gcw.add_prim("torus", f"WyrmAntlerBase_{stag}", frost_gold, loc=(sgn * 0.28, hc.y + 0.02, hc.z + 0.38), rot_deg=(10, sgn * -24, 0), major_radius=0.14, minor_radius=0.042, major_segments=16, minor_segments=8),
        ])
        # Towering FACETED CYAN CRYSTAL ANTLERS branching majestically up to Z ≈ 4.56m!
        a0 = (sgn * 0.28, hc.y + 0.02, hc.z + 0.36)
        a1 = (sgn * 0.66, hc.y + 0.12, hc.z + 0.68)
        a2 = (sgn * 1.08, hc.y + 0.22, hc.z + 0.84)  # Z = 4.58m!
        t1 = (sgn * 0.56, hc.y - 0.18, hc.z + 0.90)  # forward crystal tine (Z = 4.64m!)
        t2 = (sgn * 0.92, hc.y - 0.04, hc.z + 0.88)  # outer crystal tine
        b_parts.append(_add_crystal_spike(f"WyrmAntlerSegA_{stag}", crystal_cyan, a0, a1, r_base=0.125, r_mid=0.095, sides=6))
        b_parts.append(_add_crystal_spike(f"WyrmAntlerSegB_{stag}", crystal_cyan, a1, a2, r_base=0.092, r_mid=0.058, sides=6))
        b_parts.append(_add_crystal_spike(f"WyrmAntlerTineA_{stag}", crystal_cyan, a1, t1, r_base=0.078, r_mid=0.044, sides=6))
        b_parts.append(_add_crystal_spike(f"WyrmAntlerTineB_{stag}", crystal_cyan, (sgn * 0.82, hc.y + 0.16, hc.z + 0.74), t2, r_base=0.068, r_mid=0.036, sides=6))

    boss_body = _join_with_pivot(b_parts, "BossBody", pivot=(0.0, 0.0, 0.0), preserve_flat=True)

    # 2. BossCore — Glowing Rotating Diamond Ice-Heart (pivot (0.0, -0.98, 2.48) -> Godot (0, 2.48, 0.98))
    core_piv = (0.0, -0.98, 2.48)
    cx, cy, cz = core_piv
    c_parts = [
        _add_faceted_crystal("WyrmCoreDiamond", ice_heart, (cx, cy, cz), 0.28, 0.28, 0.44, sides=8, bot_ratio=1.0),
        gcw.add_prim("torus", "WyrmCoreRingA", frost_gold, loc=(cx, cy, cz), rot_deg=(70, 18, 0), major_radius=0.42, minor_radius=0.038, major_segments=24, minor_segments=8),
        gcw.add_prim("torus", "WyrmCoreRingB", aurora_teal, loc=(cx, cy, cz), rot_deg=(-64, -22, 0), major_radius=0.35, minor_radius=0.026, major_segments=22, minor_segments=6),
    ]
    for ki in range(4):
        ka = ki * math.pi * 0.5 + math.pi * 0.25
        c_parts.append(_add_faceted_crystal(
            f"WyrmCoreShard_{ki}", crystal_cyan,
            (cx + math.cos(ka) * 0.40, cy + math.sin(ka) * 0.18, cz + (0.16 if ki % 2 == 0 else -0.16)),
            0.075, 0.075, 0.14, sides=6,
        ))
    boss_core = _join_with_pivot(c_parts, "BossCore", pivot=core_piv, preserve_flat=True)

    # 3. BossCrownRing — Floating Orbiting Frost-Crystal Halo at Y_gd = 4.75m (Z_bl = 4.75m!)
    cr_piv = (0.0, -0.36, 4.75)
    crx, cry, crz = cr_piv
    cr_parts = [
        gcw.add_prim("torus", "WyrmHaloGold", frost_gold, loc=(crx, cry, crz), major_radius=0.92, minor_radius=0.052, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "WyrmHaloAurora", aurora_teal, loc=(crx, cry, crz - 0.03), major_radius=0.78, minor_radius=0.032, major_segments=28, minor_segments=8),
    ]
    for hi in range(6):
        ha = hi * math.tau / 6.0
        hx = crx + math.cos(ha) * 0.92
        hy = cry + math.sin(ha) * 0.92
        cr_parts.append(_add_faceted_crystal(
            f"WyrmHaloCrystal_{hi}", ice_heart if hi % 2 == 0 else crystal_cyan,
            (hx, hy, crz + 0.06), 0.10, 0.10, 0.22, rot_deg=(0, 0, math.degrees(ha)), sides=6,
        ))
        cr_parts.append(gcw.add_prim("sphere", f"WyrmHaloGoldOrb_{hi}", frost_gold, loc=(hx, hy, crz - 0.06), radius=0.058, segments=10, ring_count=6))
    boss_crown = _join_with_pivot(cr_parts, "BossCrownRing", pivot=cr_piv, preserve_flat=True)

    # 4 & 5. BossArmL (+X_bl) & BossArmR (-X_bl) — Articulated Crystal Wing-Paws!
    arm_objs = []
    for tag, sgn in (("BossArmL", 1.0), ("BossArmR", -1.0)):
        piv = (sgn * 1.24, -0.18, 2.86)
        px, py, pz = piv
        aparts = [
            # Frost-fur & glacier-armor shoulder pauldron cap centered on pivot
            _add_soft_puff(f"{tag}_FurCap", frost_fur, (px, py, pz + 0.10), scale=(0.44, 0.44, 0.34), seed=6080 + int(sgn + 2), wob=0.12),
            gcw.add_prim("sphere", f"{tag}_ShoulderPlate", glacier_arm, loc=(px + sgn * 0.14, py, pz + 0.06), rot_deg=(0, sgn * -22, 0), scale=(0.44, 0.46, 0.36), segments=16, ring_count=10),
            gcw.add_prim("torus", f"{tag}_ShoulderGold", frost_gold, loc=(px + sgn * 0.14, py, pz - 0.12), rot_deg=(0, sgn * -22, 0), major_radius=0.40, minor_radius=0.048, major_segments=18, minor_segments=8),
            # Muscular snow-ivory dragon forelimb reaching gracefully forward-downward to clawed paw!
            gcw.build_loft_tube(f"{tag}_Limb", snow_ivory, [
                (px, py, pz - 0.06),
                (px + sgn * 0.24, py - 0.14, pz - 0.56),
                (px + sgn * 0.28, py - 0.48, pz - 1.02),
                (px + sgn * 0.22, py - 0.78, pz - 1.32),
            ], [0.28, 0.26, 0.28, 0.30], n_seg=16),
            # Armored glacier bracer + wrist fur ring + plump snow paw!
            gcw.add_prim("torus", f"{tag}_BracerGold", frost_gold, loc=(px + sgn * 0.26, py - 0.56, pz - 1.08), rot_deg=(48, 0, sgn * -14), major_radius=0.31, minor_radius=0.045, major_segments=16, minor_segments=8),
            gcw.add_prim("sphere", f"{tag}_Paw", snow_ivory, loc=(px + sgn * 0.20, py - 0.88, pz - 1.38), scale=(0.30, 0.32, 0.24), segments=16, ring_count=10),
        ]
        # 3 Gleaming Cyan Crystal Paw Claws extending forward (-Y)
        for ci, coff in enumerate([-0.14, 0.0, 0.14]):
            aparts.append(_add_crystal_spike(
                f"{tag}_Claw_{ci}", crystal_cyan,
                (px + sgn * 0.20 + coff, py - 1.12, pz - 1.40),
                (px + sgn * 0.20 + coff * 1.2, py - 1.42, pz - 1.50),
                r_base=0.062, r_mid=0.036, sides=6,
            ))
        # Sweeping Crystal Wing-Paw Fan: golden wing spar + 5 dramatic faceted translucent cyan & aurora-teal crystal wing-feathers!
        wing_spar = [
            (px + sgn * 0.22, py - 0.10, pz - 0.32),
            (px + sgn * 0.76, py + 0.16, pz + 0.12),
            (px + sgn * 1.36, py + 0.42, pz + 0.44),
            (px + sgn * 1.88, py + 0.58, pz + 0.34),
        ]
        aparts.append(gcw.build_loft_tube(f"{tag}_WingSpar", frost_gold, wing_spar, [0.075, 0.065, 0.052, 0.032], n_seg=10))
        feather_cfgs = [
            ((px + sgn * 0.52, py + 0.08, pz - 0.04), (px + sgn * 1.18, py + 0.44, pz - 0.56), 0.16, crystal_cyan),
            ((px + sgn * 0.86, py + 0.20, pz + 0.18), (px + sgn * 1.66, py + 0.62, pz - 0.36), 0.18, aurora_teal),
            ((px + sgn * 1.18, py + 0.34, pz + 0.34), (px + sgn * 2.08, py + 0.76, pz - 0.08), 0.19, crystal_cyan),
            ((px + sgn * 1.50, py + 0.46, pz + 0.42), (px + sgn * 2.38, py + 0.84, pz + 0.24), 0.18, aurora_teal),
            ((px + sgn * 1.78, py + 0.54, pz + 0.36), (px + sgn * 2.52, py + 0.88, pz + 0.58), 0.15, ice_heart),
        ]
        for fi, (fp0, fp1, fr, fmat) in enumerate(feather_cfgs):
            aparts.append(_add_crystal_spike(f"{tag}_WingCrystal_{fi}", fmat, fp0, fp1, r_base=fr, r_mid=fr * 0.72, sides=6))
            aparts.append(gcw.add_prim("sphere", f"{tag}_WingGem_{fi}", frost_gold, loc=fp0, radius=0.072, segments=10, ring_count=6))

        arm_objs.append(_join_with_pivot(aparts, tag, pivot=piv, preserve_flat=True))

    objs = [boss_body, boss_core, boss_crown, arm_objs[0], arm_objs[1]]
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name="BossFrostWyrm_AO",
        size=1024,
        samples=16,
        ao_node_samples=16,
        distance=0.58,
        multiply_into_albedo=False,
        skip_mat_keywords=("crystal", "aurora", "core", "eye", "spark", "heart"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = boss_body
    out_path = os.path.join(CUSTOM_DIR, "boss_frost_wyrm.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_materials="EXPORT",
    )
    print(f"[ROUND60] Exported custom/boss_frost_wyrm.glb ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 2. assets/models/custom/ghibli_campfire_soup_pot.glb
#    Cozy Ghibli Campfire Stew Cauldron (r~0.62m lashed birch tripod, h~1.28m, Z=0)
#    Fits cleanly over portable_healing_campfire.glb!
# ===========================================================================
def build_ghibli_campfire_soup_pot():
    gcw.clear_scene()
    birch_bark = gcw.gmat("StewPot_BirchBark", (0.90, 0.87, 0.80), roughness=0.76)
    birch_knot = gcw.gmat("StewPot_BirchStripe", (0.34, 0.28, 0.24), roughness=0.82)
    birch_cut = gcw.gmat("StewPot_BirchWood", (0.76, 0.60, 0.40), roughness=0.74)
    rope = gcw.gmat("StewPot_HempRope", (0.74, 0.58, 0.34), roughness=0.86)
    cast_iron = gcw.gmat("StewPot_CastIron", (0.17, 0.18, 0.21), roughness=0.54, metallic=0.56)
    iron_rim = gcw.gmat("StewPot_ForgedIron", (0.26, 0.27, 0.30), roughness=0.44, metallic=0.66)
    broth_gold = gcw.gmat(
        "StewPot_AmberBroth", (0.96, 0.60, 0.12), roughness=0.14, coat=0.65,
        emission_srgb=(0.98, 0.56, 0.10), emission_strength=0.95,
    )
    carrot_org = gcw.gmat("StewPot_CarrotSlice", (0.98, 0.40, 0.10), roughness=0.42, coat=0.22)
    shroom_cap = gcw.gmat("StewPot_MushroomCap", (0.58, 0.32, 0.18), roughness=0.54)
    shroom_stem = gcw.gmat("StewPot_MushroomStem", (0.96, 0.91, 0.78), roughness=0.62)
    herb_grn = gcw.gmat("StewPot_ForestHerb", (0.24, 0.74, 0.28), roughness=0.52)
    potato_gld = gcw.gmat("StewPot_PotatoChunk", (0.95, 0.84, 0.48), roughness=0.56)
    ladle_wood = gcw.gmat("StewPot_CedarLadle", (0.64, 0.38, 0.18), roughness=0.58, coat=0.12)
    steam_wisp = _make_translucent_mat(
        "StewPot_SteamWisp", (0.99, 0.97, 0.90), alpha=0.38, roughness=0.64, coat=0.0,
        emission_srgb=(1.0, 0.96, 0.86), emission_strength=0.32,
    )

    parts = []
    rng = random.Random(6002)

    # 1. Three Lashed Birch Tripod Poles straddling hearth radius r = 0.62m, height = 1.28m, grounded firmly at Z = 0.0!
    r_base = 0.62
    z_cross = 1.13
    z_top = 1.28
    for i in range(3):
        ang = math.radians(30.0 + i * 120.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Foot strictly grounded at Z >= 0.00 (foot collar rests flat on Z=0.00!)
        p_foot = Vector((ca * r_base, sa * r_base, 0.020))
        # Crossing point slightly offset laterally around center so the 3 birch logs interlock naturally!
        p_cross = Vector((-sa * 0.036 + ca * 0.018, ca * 0.036 + sa * 0.018, z_cross))
        d_pole = (p_cross - p_foot).normalized()
        t_top = (z_top - p_foot.z) / max(1e-4, d_pole.z)
        p_tip = p_foot + d_pole * t_top
        parts.append(_add_strut(f"BirchPole_{i}", birch_bark, p_foot, p_tip, radius=0.040, r_top=0.028, vertices=12))
        # Warm wood-grain cut cap at top tip
        parts.append(gcw.add_prim("sphere", f"BirchTip_{i}", birch_cut, loc=p_tip, radius=0.027, segments=10, ring_count=6))
        # Authentic dark birch-bark horizontal stripe bands & rustic branch knots along each pole!
        for k_frac in (0.18, 0.36, 0.56, 0.74, 0.90):
            pk = p_foot.lerp(p_tip, k_frac)
            q_p = d_pole.to_track_quat("Z", "Y").to_euler()
            r_k = 0.040 + (0.028 - 0.040) * k_frac
            parts.append(gcw.add_prim(
                "torus", f"BirchBand_{i}_{int(k_frac*100)}", birch_knot,
                loc=pk, rot_deg=tuple(math.degrees(a) for a in q_p),
                major_radius=r_k * 0.96, minor_radius=0.0065, major_segments=14, minor_segments=6,
            ))
        # Ground stake collar pad flush at Z = 0.000..0.050!
        parts.append(gcw.add_prim("cyl", f"BirchFootPad_{i}", birch_knot, loc=(p_foot.x, p_foot.y, 0.025), radius=0.048, depth=0.050, vertices=12))

    # Thick coiled rustic hemp rope lashing binding the 3 birch poles tightly at Z = 1.07..1.18!
    for ri in range(5):
        rz = 1.085 + ri * 0.022
        parts.append(gcw.add_prim(
            "torus", f"TripodLash_{ri}", rope,
            loc=(0.0, 0.0, rz), rot_deg=(4 if ri % 2 == 0 else -4, 3, ri * 24),
            major_radius=0.072 - abs(ri - 2) * 0.004, minor_radius=0.015,
            major_segments=20, minor_segments=8,
        ))
    # Hanging knotted hemp rope tail
    parts.append(gcw.build_loft_tube("TripodRopeTail", rope, [
        (0.068, -0.025, 1.08), (0.092, -0.036, 1.00), (0.086, -0.042, 0.92),
    ], [0.013, 0.011, 0.009], n_seg=8))

    # 2. Forged Iron Chain Hook (Z = 0.85..1.12) & Arched Cauldron Bail Handle!
    parts.append(gcw.add_prim("torus", "ChainTopRing", iron_rim, loc=(0.0, 0.0, 1.075), rot_deg=(90, 0, 0), major_radius=0.036, minor_radius=0.010, major_segments=16, minor_segments=6))
    for li in range(4):
        lz = 1.030 - li * 0.042
        parts.append(gcw.add_prim(
            "torus", f"IronChainLink_{li}", iron_rim,
            loc=(0.0, 0.0, lz), rot_deg=(90, 0, 0 if li % 2 == 0 else 90),
            scale=(0.76, 1.0, 1.18), major_radius=0.024, minor_radius=0.0075,
            major_segments=14, minor_segments=6,
        ))
    # Iron S-hook clasping the cauldron's arched bail handle at Z = 0.885!
    parts.append(gcw.add_prim("torus", "IronHookLoop", iron_rim, loc=(0.0, 0.0, 0.885), rot_deg=(90, 0, 35), major_radius=0.028, minor_radius=0.0085, major_segments=14, minor_segments=6))

    # 3. Plump Matte-Iron Stew Cauldron (Z = 0.44..0.82m, fitting cleanly over portable_healing_campfire.glb!)
    # Sculpted revolved thick-walled cast-iron cauldron shell (hollow interior for simmering broth!)
    pot_prof = [
        (0.010, 0.440),
        (0.165, 0.448),
        (0.258, 0.505),
        (0.302, 0.600),
        (0.292, 0.700),
        (0.252, 0.770),
        (0.278, 0.808),
        (0.264, 0.822),
        (0.236, 0.804),
        (0.232, 0.742),
    ]
    parts.append(ch.build_lathe_shell("CauldronBody", cast_iron, pot_prof, n_seg=32, cap_bot=True, cap_top=False))
    # Rolled forged iron lip & mid-belly reinforcing band w/ rivets!
    parts.append(gcw.add_prim("torus", "CauldronLipRim", iron_rim, loc=(0.0, 0.0, 0.812), major_radius=0.268, minor_radius=0.017, major_segments=32, minor_segments=8))
    parts.append(gcw.add_prim("torus", "CauldronBellyBand", iron_rim, loc=(0.0, 0.0, 0.620), major_radius=0.304, minor_radius=0.013, major_segments=32, minor_segments=8))
    for rvi in range(8):
        ra = rvi * math.tau / 8.0
        parts.append(gcw.add_prim("sphere", f"CauldronRivet_{rvi}", iron_rim, loc=(math.cos(ra) * 0.312, math.sin(ra) * 0.312, 0.620), radius=0.012, segments=8, ring_count=6))
    # Twin forged side ear-lugs + gracefully arched iron bail handle rising to hook at Z = 0.89!
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("torus", f"CauldronLug_{sgn}", iron_rim, loc=(sgn * 0.278, 0.0, 0.804), rot_deg=(90, 0, 0), major_radius=0.028, minor_radius=0.010, major_segments=14, minor_segments=6))
    bail_pts = [
        (math.cos(math.radians(a)) * 0.282, 0.0, 0.798 + math.sin(math.radians(a)) * 0.105)
        for a in [180.0 - 180.0 * k / 16.0 for k in range(17)]
    ]
    parts.append(gcw.build_loft_tube("CauldronBailHandle", iron_rim, bail_pts, [0.011] * len(bail_pts), n_seg=8))

    # 4. Vibrant Golden-Amber Simmering Stew Broth (Z = 0.778) Packed w/ Chunky Carrots, Mushrooms, Potatoes & Green Herbs!
    parts.append(gcw.add_prim("cyl", "StewAmberBroth", broth_gold, loc=(0.0, 0.0, 0.778), radius=0.238, depth=0.036, vertices=28))
    # Cute simmering broth bubbles
    for bi, (bx, by, br) in enumerate([
        (-0.12, -0.08, 0.022), (0.09, -0.14, 0.018), (0.14, 0.09, 0.024),
        (-0.04, 0.14, 0.019), (-0.16, 0.06, 0.016), (0.02, -0.02, 0.020),
    ]):
        parts.append(gcw.add_prim("sphere", f"StewBubble_{bi}", broth_gold, loc=(bx, by, 0.796), scale=(br, br, br * 0.65), segments=10, ring_count=6))

    # 6 Vibrant Orange Chunky Carrot Slices!
    carrot_locs = [
        (-0.11, -0.11, 0.802, (18, 12, 20)),
        (0.12, -0.06, 0.804, (-14, 22, -30)),
        (-0.02, 0.11, 0.803, (15, -18, 45)),
        (0.05, -0.15, 0.801, (-12, -14, 10)),
        (-0.16, 0.03, 0.802, (20, 8, -40)),
        (0.09, 0.12, 0.803, (-16, 15, 65)),
    ]
    for ci, (cx, cy, cz, crot) in enumerate(carrot_locs):
        parts.append(gcw.add_prim("cyl", f"StewCarrot_{ci}", carrot_org, loc=(cx, cy, cz), rot_deg=crot, radius=0.044, depth=0.024, vertices=14))

    # 5 Plump Forest Mushrooms (chestnut dome caps + cream stems)!
    shroom_locs = [
        (-0.05, -0.04, 0.806, (22, -18, 12)),
        (0.14, 0.03, 0.804, (-24, 14, -40)),
        (-0.11, 0.11, 0.805, (18, 26, 30)),
        (0.01, -0.12, 0.804, (-20, -22, 50)),
        (-0.03, 0.04, 0.807, (14, 16, -20)),
    ]
    for si, (sx, sy, sz, srot) in enumerate(shroom_locs):
        rmat = Euler(tuple(math.radians(a) for a in srot), "XYZ").to_matrix()
        parts.append(gcw.add_prim("sphere", f"StewShroomCap_{si}", shroom_cap, loc=Vector((sx, sy, sz)) + rmat @ Vector((0, 0, 0.014)), rot_deg=srot, scale=(0.048, 0.044, 0.028), segments=12, ring_count=8))
        parts.append(gcw.add_prim("cyl", f"StewShroomStem_{si}", shroom_stem, loc=Vector((sx, sy, sz)) + rmat @ Vector((0, 0, -0.010)), rot_deg=srot, radius=0.018, depth=0.030, vertices=10))

    # 4 Golden Potato Chunks & 9 Lush Emerald Green Herbs floating on top!
    for pi, (px, py, prot) in enumerate([
        (-0.14, -0.04, (14, 22, 10)), (0.04, 0.06, (-16, 12, 42)),
        (0.11, -0.13, (12, -20, 28)), (-0.06, 0.15, (-12, 18, -15)),
    ]):
        parts.append(gcw.add_prim("sphere", f"StewPotato_{pi}", potato_gld, loc=(px, py, 0.798), rot_deg=prot, scale=(0.040, 0.032, 0.026), segments=10, ring_count=8))
    for hi in range(9):
        ha = hi * math.tau / 9.0 + 0.3
        hr = 0.06 + (hi % 3) * 0.055
        parts.append(gcw.add_prim(
            "sphere", f"StewHerbLeaf_{hi}", herb_grn,
            loc=(math.cos(ha) * hr, math.sin(ha) * hr, 0.804),
            rot_deg=(12 * math.sin(ha), 12 * math.cos(ha), math.degrees(ha)),
            scale=(0.038, 0.018, 0.010), segments=10, ring_count=6,
        ))

    # 5. Rustic Carved Wooden Soup Ladle resting comfortably on the front-right cauldron rim!
    ladle_pts = [
        (0.05, -0.06, 0.760),
        (0.14, -0.14, 0.822),
        (0.24, -0.23, 0.908),
        (0.32, -0.30, 0.998),
    ]
    parts.append(gcw.build_loft_tube("StewLadleHandle", ladle_wood, ladle_pts, [0.014, 0.013, 0.014, 0.017], n_seg=10, aspect_y=0.72))
    parts.append(gcw.add_prim("sphere", "StewLadleBowl", ladle_wood, loc=(0.04, -0.05, 0.764), rot_deg=(28, 22, 0), scale=(0.058, 0.058, 0.036), segments=14, ring_count=10))
    parts.append(gcw.add_prim("sphere", "StewLadleHookEnd", ladle_wood, loc=(0.33, -0.31, 1.008), radius=0.020, segments=10, ring_count=6))

    # 6. Delicate Wispy Pastel Cream Steam Curls rising gently ABOVE stew & clearing tripod rope lashing cleanly!
    steam_ribbons = [
        ([(-0.13, -0.05, 0.88), (-0.16, -0.02, 0.98), (-0.12, 0.02, 1.09), (-0.15, 0.05, 1.22)], [0.024, 0.034, 0.028, 0.012]),
        ([(0.12, 0.06, 0.89), (0.16, 0.04, 1.01), (0.13, -0.02, 1.13), (0.16, -0.04, 1.26)], [0.022, 0.032, 0.026, 0.010]),
        ([(-0.02, 0.13, 0.91), (0.03, 0.15, 1.04), (-0.01, 0.12, 1.17)], [0.020, 0.028, 0.012]),
    ]
    for si, (spts, srads) in enumerate(steam_ribbons):
        parts.append(gcw.build_loft_tube(f"StewSteamWispRibbon_{si}", steam_wisp, spts, srads, n_seg=10, aspect_y=0.72))
        # Tiny delicate rising steam cloudlet at top curl
        parts.append(_add_soft_puff(f"StewSteamCloudlet_{si}", steam_wisp, spts[-1], scale=(0.038, 0.034, 0.032), seed=6210 + si, wob=0.14))

    gcw.export_static_glb(
        parts, "ghibli_campfire_soup_pot.glb", "GhibliCampfireSoupPot_AO", 512, 0.30,
        mul_ao=False, join_all=True, skip_mat_keywords=("broth", "steam"),
    )


# ===========================================================================
# 3. assets/models/custom/ghibli_starforge_anvil_crystal.glb
#    Starforged Mythic Ascension Crystal (~1.25m tall centered on origin (0,0,0))
#    Spins cleanly at Y=2.35m above ForgeStation anvil!
# ===========================================================================
def build_ghibli_starforge_anvil_crystal():
    gcw.clear_scene()
    star_gold = gcw.gmat("StarCrystal_StarGold", (0.98, 0.80, 0.26), roughness=0.20, metallic=0.74, coat=0.26)
    rose_gold = gcw.gmat("StarCrystal_AntiqueGold", (0.92, 0.64, 0.22), roughness=0.26, metallic=0.70, coat=0.18)
    azure_core = gcw.gmat(
        "StarCrystal_AzureCore", (0.24, 0.84, 1.00), roughness=0.08, metallic=0.16, coat=0.72,
        emission_srgb=(0.20, 0.78, 1.00), emission_strength=2.60,
    )
    gold_prism = gcw.gmat(
        "StarCrystal_GoldPrism", (1.00, 0.88, 0.38), roughness=0.10, metallic=0.35, coat=0.68,
        emission_srgb=(1.00, 0.82, 0.28), emission_strength=2.30,
    )
    prism_veil = _make_translucent_mat(
        "StarCrystal_PrismFacet", (0.58, 0.94, 1.00), alpha=0.68, roughness=0.08, coat=0.80,
        emission_srgb=(0.44, 0.90, 1.00), emission_strength=1.40,
    )
    rune_glow = gcw.gmat(
        "StarCrystal_EngravedRune", (0.36, 0.96, 1.00), roughness=0.10,
        emission_srgb=(0.28, 0.94, 1.00), emission_strength=3.10,
    )
    # 6 Pastel Konpeito Star Mote Materials!
    k_mats = [
        gcw.gmat("StarCrystal_KonpeitoPink", (1.00, 0.56, 0.78), roughness=0.22, coat=0.36, emission_srgb=(1.00, 0.48, 0.72), emission_strength=1.25),
        gcw.gmat("StarCrystal_KonpeitoLemon", (1.00, 0.90, 0.34), roughness=0.22, coat=0.36, emission_srgb=(1.00, 0.86, 0.26), emission_strength=1.25),
        gcw.gmat("StarCrystal_KonpeitoAqua", (0.34, 0.92, 1.00), roughness=0.22, coat=0.36, emission_srgb=(0.28, 0.88, 1.00), emission_strength=1.25),
        gcw.gmat("StarCrystal_KonpeitoLilac", (0.78, 0.58, 1.00), roughness=0.22, coat=0.36, emission_srgb=(0.72, 0.50, 1.00), emission_strength=1.20),
        gcw.gmat("StarCrystal_KonpeitoMint", (0.42, 0.98, 0.74), roughness=0.22, coat=0.36, emission_srgb=(0.34, 0.94, 0.68), emission_strength=1.20),
        gcw.gmat("StarCrystal_KonpeitoPeach", (1.00, 0.72, 0.46), roughness=0.22, coat=0.36, emission_srgb=(1.00, 0.66, 0.38), emission_strength=1.20),
    ]

    parts = []

    # 1. Faceted Iridescent Gold-and-Azure Star Crystal Core (centered at (0,0,0), spanning Z = -0.58 .. +0.58 -> ~1.25m total w/ finials!)
    parts.extend([
        # Main faceted 8-sided celestial azure double-obelisk crystal core
        _add_faceted_crystal("StarCoreMainAzure", azure_core, (0.0, 0.0, 0.0), 0.21, 0.21, 0.54, sides=8, bot_ratio=1.0),
        # Translucent outer faceted prism sheath rotated 22.5 deg for iridescent Laputa crystal depth!
        _add_faceted_crystal("StarCoreOuterPrism", prism_veil, (0.0, 0.0, 0.0), 0.26, 0.26, 0.44, rot_deg=(0, 0, 22.5), sides=8, bot_ratio=1.0),
        # Radiant golden equator star-compass crown & top/bottom golden crystal spire caps (exact height = 1.24m!)
        gcw.add_prim("torus", "StarCoreEquatorRing", star_gold, loc=(0.0, 0.0, 0.0), major_radius=0.27, minor_radius=0.024, major_segments=28, minor_segments=8),
        _add_faceted_crystal("StarCoreCapTop", gold_prism, (0.0, 0.0, 0.54), 0.075, 0.075, 0.085, sides=6, bot_ratio=0.7),
        _add_faceted_crystal("StarCoreCapBot", gold_prism, (0.0, 0.0, -0.54), 0.075, 0.075, 0.085, sides=6, bot_ratio=0.7),
    ])
    # 4 Golden-Prismatic Star Rays & Filigree Claws cradling the azure crystal core!
    for ci in range(4):
        ca = ci * math.pi * 0.5
        dx, dy = math.cos(ca), math.sin(ca)
        parts.append(_add_faceted_crystal(
            f"StarCoreRay_{ci}", gold_prism,
            (dx * 0.25, dy * 0.25, 0.0), 0.068, 0.068, 0.14,
            rot_deg=(0, 90, math.degrees(ca)), sides=4, bot_ratio=1.0,
        ))
        parts.append(gcw.build_loft_tube(f"StarCoreClaw_{ci}", star_gold, [
            (dx * 0.07, dy * 0.07, -0.50),
            (dx * 0.24, dy * 0.24, -0.22),
            (dx * 0.27, dy * 0.27, 0.0),
            (dx * 0.24, dy * 0.24, 0.22),
            (dx * 0.07, dy * 0.07, 0.50),
        ], [0.014, 0.018, 0.022, 0.018, 0.014], n_seg=8))

    # 2. Twin Tilted Golden Astrolabe Rings with Engraved Glowing Runes!
    ring_specs = [
        ("AstroOuter", 0.48, 0.026, (28.0, -18.0, 12.0), star_gold, 8),
        ("AstroInner", 0.38, 0.022, (-34.0, 24.0, -16.0), rose_gold, 6),
    ]
    for rtag, r_maj, r_min, r_rot, r_mat, n_runes in ring_specs:
        rmat = Euler(tuple(math.radians(a) for a in r_rot), "XYZ").to_matrix()
        # Flattened architectural brass astrolabe band (wide flat engraved profile!)
        parts.append(gcw.add_prim(
            "torus", f"{rtag}_Band", r_mat,
            loc=(0.0, 0.0, 0.0), rot_deg=r_rot,
            scale=(1.0, 1.0, 1.55), major_radius=r_maj, minor_radius=r_min,
            major_segments=36, minor_segments=10,
        ))
        # Fine raised golden outer bevel edges
        for z_off in (-0.026, 0.026):
            p_off = rmat @ Vector((0.0, 0.0, z_off))
            parts.append(gcw.add_prim(
                "torus", f"{rtag}_Edge_{z_off:.2f}", star_gold,
                loc=p_off, rot_deg=r_rot,
                major_radius=r_maj + 0.008, minor_radius=0.008,
                major_segments=32, minor_segments=6,
            ))
        # Engraved Glowing Laputa Rune Tablets & Cardinal Star Studs around the astrolabe ring!
        for ri in range(n_runes):
            ra = ri * math.tau / n_runes
            local_p = Vector((math.cos(ra) * (r_maj + 0.018), math.sin(ra) * (r_maj + 0.018), 0.0))
            world_p = rmat @ local_p
            # Tangent orientation along ring
            rad_dir = (rmat @ Vector((math.cos(ra), math.sin(ra), 0.0))).normalized()
            q_r = rad_dir.to_track_quat("Y", "Z").to_euler()
            r_deg = tuple(math.degrees(a) for a in q_r)
            if ri % 2 == 0:
                # Glowing engraved Laputa chevron rune tablet
                parts.append(gcw.add_prim(
                    "cube", f"{rtag}_RuneBarA_{ri}", rune_glow,
                    loc=world_p, rot_deg=r_deg, scale=(0.044, 0.014, 0.026), bevel=0.002,
                ))
                parts.append(gcw.add_prim(
                    "sphere", f"{rtag}_RuneDot_{ri}", gold_prism,
                    loc=rmat @ Vector((math.cos(ra) * (r_maj + 0.032), math.sin(ra) * (r_maj + 0.032), 0.0)),
                    radius=0.014, segments=8, ring_count=6,
                ))
            else:
                # Diamond engraved rune gem inlaid on ring face
                parts.append(_add_faceted_crystal(
                    f"{rtag}_RuneGem_{ri}", rune_glow, world_p, 0.022, 0.018, 0.034, rot_deg=r_deg, sides=4,
                ))

    # 3. Six Orbiting Tiny Pastel Konpeito Star Motes arranged in a balanced magical 3D spiral!
    mote_specs = [
        (0.56, 0.16, 0.34, 0.062, (14, 22, 10)),
        (-0.54, 0.22, 0.18, 0.056, (-18, 12, 40)),
        (0.34, -0.50, -0.10, 0.060, (22, -16, 25)),
        (-0.36, -0.48, -0.28, 0.058, (-12, -24, 60)),
        (0.42, 0.42, -0.34, 0.054, (16, 30, -20)),
        (-0.46, -0.18, 0.38, 0.056, (-20, 14, -35)),
    ]
    for mi, (mx, my, mz, mrad, mrot) in enumerate(mote_specs):
        _add_konpeito_star(parts, f"StarMoteKonpeito_{mi}", k_mats[mi], (mx, my, mz), radius=mrad, rot_deg=mrot)

    joined = _join_with_pivot(parts, "StarforgeAnvilCrystal", pivot=(0.0, 0.0, 0.0), preserve_flat=True)
    gpu_utils.bake_ao_and_wire_gltf(
        [joined],
        img_name="GhibliStarforgeAnvilCrystal_AO",
        size=512,
        samples=16,
        ao_node_samples=16,
        distance=0.25,
        multiply_into_albedo=False,
        skip_mat_keywords=("azure", "prism", "rune", "konpeito"),
    )
    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    out_path = os.path.join(CUSTOM_DIR, "ghibli_starforge_anvil_crystal.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_materials="EXPORT",
    )
    print(f"[ROUND60] Exported custom/ghibli_starforge_anvil_crystal.glb ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 4. assets/models/heroes_female/SanFrostEmissary.glb — 26th Female Outfit
#    Frostpeak Aurora Spirit Emissary: plush ice-blue & snow-cream fur-trimmed
#    winter princess coat, ruby crystal collar ribbon, gold-and-ice snowflake
#    skirt embroidery, cozy white muff cuffs & fur-lined alpine snow boots (21 anims!)
# ===========================================================================
def _build_san_frost_arms(mats):
    """Ice-blue winter princess coat sleeves w/ cozy oversized white plush fur muff cuffs & gold trim + chibi hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()

        # Soft puffed ice-blue winter shoulder + tapered sleeve
        arm_parts.append(ch.add_prim("sphere", f"FrostSh_{side}", mats["primary"], loc=S, scale=(0.090, 0.084, 0.084), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"FrostUpperSlv_{side}", mats["primary"], pts_u, [0.076, 0.070, 0.064, 0.060, 0.056], n_seg=16))
        pts_l = [E.lerp(W - cuff_dir * 0.04, k / 3.0) for k in range(4)]
        arm_parts.append(ch.build_loft_tube(f"FrostLowerSlv_{side}", mats["primary"], pts_l, [0.056, 0.055, 0.056, 0.058], n_seg=16))
        # Gold embroidery braid right above plush fur muff cuff!
        arm_parts.append(ch.build_loft_tube(
            f"FrostCuffGold_{side}", mats["bronze"],
            [W - cuff_dir * 0.095, W - cuff_dir * 0.078], [0.062, 0.066], n_seg=14,
        ))
        # Cozy Oversized Fluffy Snow-Cream Plush Winter Muff Cuffs!
        arm_parts.append(ch.build_loft_tube(
            f"FrostMuffCuff_{side}", mats["primary_light"],
            [W - cuff_dir * 0.084, W - cuff_dir * 0.052, W - cuff_dir * 0.016, W + cuff_dir * 0.008],
            [0.068, 0.082, 0.080, 0.062], n_seg=18,
        ))
        # Cute chibi hands peeking out cleanly from the cozy muff cuffs
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"FrostHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"FrostFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"FrostFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"FrostFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_san_frost_legs(mats):
    """Snow-cream winter tights + cozy fur-lined alpine snow boots w/ golden snowflake clasps (grounded at Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "FrostHipTights", mats["primary_light"], loc=(0.0, 0.0, 0.58), scale=(0.188, 0.158, 0.115), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        # Cozy snow-cream winter tights
        leg_parts.append(ch.build_loft_tube(f"FrostTight_{side}", mats["primary_light"], [(lx, 0.0, 0.58), (lx, 0.0, 0.36)], [0.086, 0.074], n_seg=16))
        # Fluffy plush snow-cream fur turn-down cuff topping each alpine snow boot!
        leg_parts.append(ch.add_prim("torus", f"FrostBootFurHi_{side}", mats["primary_light"], loc=(lx, 0.0, 0.348), major_radius=0.078, minor_radius=0.028, major_segments=20, minor_segments=10))
        leg_parts.append(ch.add_prim("torus", f"FrostBootFurLo_{side}", mats["primary_light"], loc=(lx, 0.0, 0.312), major_radius=0.080, minor_radius=0.024, major_segments=20, minor_segments=10))
        leg_parts.append(ch.add_prim("torus", f"FrostBootGoldRing_{side}", mats["bronze"], loc=(lx, 0.0, 0.285), major_radius=0.079, minor_radius=0.010, major_segments=20, minor_segments=8))
        # Deep alpine-blue suede winter snow boots w/ snow-cream winter tread soles!
        leg_parts.append(ch.build_loft_tube(
            f"FrostBootShaft_{side}", mats["leather"],
            [(lx, 0.0, 0.305), (lx, 0.0, 0.185), (lx, -0.008, 0.082)],
            [0.078, 0.076, 0.080], n_seg=18,
        ))
        leg_parts.append(ch.add_prim("sphere", f"FrostBootToe_{side}", mats["leather"], loc=(lx, -0.074, 0.068), scale=(0.080, 0.112, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"FrostBootSoleR_{side}", mats["primary_light"], loc=(lx, 0.002, 0.022), radius=0.082, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"FrostBootSoleF_{side}", mats["primary_light"], loc=(lx, -0.074, 0.022), radius=0.082, depth=0.044, vertices=18))
        # Ruby ribbon pom-pom & golden clasp on boot front!
        leg_parts.append(ch.add_prim("sphere", f"FrostBootRubyPom_{side}", mats["cape"], loc=(lx, -0.088, 0.328), radius=0.022, segments=10, ring_count=8))
        leg_parts.append(ch.add_prim("sphere", f"FrostBootGem_{side}", mats["gem"], loc=(lx, -0.086, 0.215), scale=(0.020, 0.012, 0.024), segments=10, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def _make_smooth_cape(mats, top_z=1.02, length=0.44, top_w=0.16, bot_w=0.28, y0=0.168, y1=0.285, cape_mat_key="cape", with_stars=False):
    """Smooth high-subdivision Studio Ghibli hero cape (ZERO boxy diagonal triangles, ZERO collar clipping!)."""
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    n_r, n_c = 10, 12
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        z = top_z - t * length
        # Smooth graceful bell drape curving outward cleanly over lower coat skirt
        y = y0 + (y1 - y0) * (t ** 1.12)
        hw = top_w + (bot_w - top_w) * (t ** 0.95)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            # Soft pleated drape ripple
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
    # Left edge down, bottom curved hem across, right edge up!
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
    if with_stars:
        # Shimmering 60th Anniversary champagne-gold celestial stars embedded cleanly on back of cape!
        for sti, (u, t, srad) in enumerate([
            (0.0, 0.28, 0.028), (-0.48, 0.44, 0.022), (0.48, 0.44, 0.022),
            (-0.26, 0.72, 0.024), (0.26, 0.72, 0.024), (0.0, 0.84, 0.020),
        ]):
            hw = top_w + (bot_w - top_w) * (t ** 0.95)
            sy = y0 + (y1 - y0) * (t ** 1.12) + (1.0 - u * u) * (0.022 + 0.018 * t) + 0.014
            sz = top_z - t * length
            b_parts.append(gcw.add_star(f"CapeStar_{sti}", mats["bronze"], (u * hw, sy, sz), r_out=srad, r_in=srad * 0.44, depth=0.010, rot_deg=(12, 0, 180)))
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


def build_san_frost_emissary_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    roster._set_mat_color(mats["primary"], (0.30, 0.68, 0.95), roughness=0.46, metallic=0.04)       # Frostpeak ice-blue winter princess coat
    roster._set_mat_color(mats["primary_light"], (0.98, 0.98, 0.99), roughness=0.76, metallic=0.01) # Plush snow-cream fur trim & muff cuffs
    roster._set_mat_color(mats["cape"], (0.84, 0.11, 0.22), roughness=0.42, metallic=0.04)          # Rich ruby crystal collar ribbon & velvet capelet
    roster._set_mat_color(mats["hairband"], (0.84, 0.11, 0.22), roughness=0.40, metallic=0.04)      # Ruby hair ribbon
    roster._set_mat_color(mats["leather"], (0.18, 0.32, 0.58), roughness=0.52, metallic=0.04)       # Alpine twilight-blue suede snow boots
    roster._set_mat_color(mats["bronze"], (0.98, 0.82, 0.30), roughness=0.22, metallic=0.72)        # Frosted gold snowflake embroidery
    roster._set_mat_color(mats["hair"], (0.88, 0.93, 0.99), roughness=0.38, metallic=0.04)          # Silky snow-silver aurora princess hair
    roster._set_mat_color(mats["eyebrow"], (0.48, 0.56, 0.68), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.28, 0.92, 1.00), roughness=0.10, metallic=0.16)           # Glowing aurora ice crystal
    _set_mat_emissive(mats["gem"], (0.24, 0.90, 1.00), 1.55)

    head_obj = ch.build_cute_head_and_face(mats)

    # Silky snow-silver winter princess hair (Pass 2: graceful softly layered back bob tapering gently inward — ZERO squared block!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.155, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "FrostHairBackShell", mats["hair"],
        [(0.238, HERO_PRE_HEAD_Z + 0.055), (0.264, HERO_PRE_HEAD_Z - 0.045), (0.252, HERO_PRE_HEAD_Z - 0.145), (0.198, HERO_PRE_HEAD_Z - 0.228)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.032, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 82.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"FrostBackTaperLock_{bi}", mats["hair"],
            [
                (sx * 0.235, cy * 0.225, HERO_PRE_HEAD_Z + 0.040),
                (sx * 0.266, cy * 0.254, HERO_PRE_HEAD_Z - 0.085),
                (sx * 0.214, cy * 0.210, HERO_PRE_HEAD_Z - 0.232 - 0.018 * (1.0 - abs(u))),
            ],
            [0.042, 0.046, 0.018], n_seg=10, aspect_y=0.62,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"FrostSideWave_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HERO_PRE_HEAD_Z + 0.088),
                (sgn * 0.250, -0.050, HERO_PRE_HEAD_Z - 0.040),
                (sgn * 0.242, -0.044, HERO_PRE_HEAD_Z - 0.155),
                (sgn * 0.206, -0.040, HERO_PRE_HEAD_Z - 0.235),
            ],
            [0.046, 0.052, 0.046, 0.020], n_seg=12, aspect_y=0.70,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Dainty Ruby-and-Snowflake Princess Brow Ribbon (Pass 2: tight front arc +-64 deg tucked cleanly inside bangs — ZERO side poke-through!)
    t_parts = [
        ch.build_loft_tube("FrostBrowBand", mats["cape"], [
            (math.sin(a) * (0.248 - 0.016 * (abs(a) / math.radians(64.0)) ** 2), -math.cos(a) * 0.236, HERO_PRE_HEAD_Z + 0.144)
            for a in [math.radians(-64 + 128 * i / 14.0) for i in range(15)]
        ], [0.008 + 0.007 * math.sin(i * math.pi / 14.0) for i in range(15)], n_seg=8, aspect_y=0.55),
        ch.add_prim("sphere", "FrostTiaraBezel", mats["bronze"], loc=(0.0, -0.244, HERO_PRE_HEAD_Z + 0.146), scale=(0.042, 0.016, 0.040), segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.add_prim("sphere", f"FrostTiaraLoop_{sgn}", mats["cape"], loc=(sgn * 0.052, -0.236, HERO_PRE_HEAD_Z + 0.148), rot=(0, math.radians(-sgn * 14), math.radians(sgn * 20)), scale=(0.038, 0.016, 0.026), segments=10, ring_count=8))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.255, HERO_PRE_HEAD_Z + 0.146), scale=(0.024, 0.015, 0.028), segments=12, ring_count=8)

    # Plush Ice-Blue & Snow-Cream Fur-Trimmed Winter Princess Coat + Ruby Crystal Collar Ribbon + Gold-and-Ice Snowflake Skirt Embroidery!
    t_mesh = [
        ch.build_lathe_shell("FrostNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Flared ice-blue A-line winter princess coat body (Z=0.41..1.095)
        ch.build_lathe_shell("FrostWinterCoat", mats["primary"], [
            (0.120, 1.095),
            (0.186, 1.032),
            (0.194, 0.915),
            (0.182, 0.812),
            (0.248, 0.680),
            (0.322, 0.530),
            (0.362, 0.415),
            (0.348, 0.396),
        ], n_seg=36, scale_y=0.89),
        # Plush Snow-Cream Vertical Front Fur Placket hugging front center of the winter coat!
        ch.build_contoured_cloth_panel(
            "FrostFrontFurPlacket", mats["primary_light"],
            [(0.186, 1.028), (0.195, 0.915), (0.184, 0.812), (0.249, 0.680), (0.323, 0.530), (0.360, 0.422)],
            ang_start_deg=-13.0, ang_end_deg=13.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.022, n_arc=10, hem_round_deg=2.0,
        ),
        # Golden piping bordering the vertical white fur front placket!
        ch.add_prim("torus", "FrostWaistGoldBelt", mats["bronze"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.89, 0.78), major_radius=0.194, minor_radius=0.018, major_segments=32, minor_segments=8),
        ch.add_prim("sphere", "FrostWaistIceBrooch", mats["gem"], loc=(0.0, -0.188, 0.812), scale=(0.032, 0.018, 0.034), segments=12, ring_count=8),
        ch.add_prim("torus", "FrostWaistBroochRim", mats["bronze"], loc=(0.0, -0.184, 0.812), rot=(math.radians(90), 0, 0), major_radius=0.036, minor_radius=0.008, major_segments=16, minor_segments=6),
        # Plush Snow-Cream Fur Shoulder Cape-Collar wrapping shoulders warmly!
        ch.build_contoured_cloth_panel(
            "FrostFurShoulderCollar", mats["primary_light"],
            [(0.128, 1.092), (0.196, 1.036), (0.214, 0.972)],
            ang_start_deg=24.0, ang_end_deg=336.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.028, n_arc=26, hem_round_deg=4.0,
        ),
        ch.add_prim("torus", "FrostNeckFurRoll", mats["primary_light"], loc=(0.0, 0.0, 1.080), scale=(1.0, 0.91, 0.86), major_radius=0.132, minor_radius=0.034, major_segments=28, minor_segments=10),
        # Golden-and-Ice Skirt Embroidery Trim Band right above the plush white fur hem!
        ch.add_prim("torus", "FrostSkirtGoldBorder", mats["bronze"], loc=(0.0, 0.0, 0.464), scale=(1.0, 0.89, 0.72), major_radius=0.354, minor_radius=0.012, major_segments=36, minor_segments=8),
        ch.add_prim("torus", "FrostSkirtFurHem", mats["primary_light"], loc=(0.0, 0.0, 0.410), scale=(1.0, 0.89, 0.88), major_radius=0.362, minor_radius=0.036, major_segments=36, minor_segments=12),
    ]

    # Plush Fluffy Snow-Cream Fur Puffs scalloped around the winter coat hem & upper shoulder collar!
    for fi in range(20):
        fa = fi * math.tau / 20.0
        t_mesh.append(ch.add_prim(
            "sphere", f"FrostHemFurPuff_{fi}", mats["primary_light"],
            loc=(math.cos(fa) * 0.366, math.sin(fa) * 0.366 * 0.89, 0.408),
            scale=(0.056, 0.052, 0.044), segments=10, ring_count=8,
        ))
    # Prominent RUBY CRYSTAL COLLAR RIBBON Bow + Faceted Glowing Aurora Crystal Pendant at Throat (Z=1.015)!
    rx_b, ry_b, rz_b = 0.0, -0.186, 1.016
    t_mesh.extend([
        ch.add_prim("sphere", "FrostRubyBowKnot", mats["cape"], loc=(rx_b, ry_b, rz_b), scale=(0.034, 0.022, 0.030), segments=12, ring_count=8),
        ch.add_prim("cone", "FrostCollarIceTop", mats["gem"], loc=(rx_b, ry_b - 0.022, rz_b + 0.016), radius1=0.024, radius2=0.004, depth=0.028, vertices=6),
        ch.add_prim("cone", "FrostCollarIceBot", mats["gem"], loc=(rx_b, ry_b - 0.022, rz_b - 0.014), rot=(math.radians(180), 0, 0), radius1=0.024, radius2=0.004, depth=0.032, vertices=6),
    ])
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim(
            "sphere", f"FrostRubyBowLoop_{sgn}", mats["cape"],
            loc=(sgn * 0.064, ry_b + 0.006, rz_b + 0.004),
            rot=(0, math.radians(-sgn * 14), math.radians(sgn * 14)),
            scale=(0.056, 0.022, 0.036), segments=14, ring_count=10,
        ))
        t_mesh.append(ch.build_loft_tube(f"FrostRubyBowTail_{sgn}", mats["cape"], [
            (sgn * 0.022, ry_b - 0.004, rz_b - 0.016),
            (sgn * 0.048, ry_b - 0.012, rz_b - 0.075),
            (sgn * 0.060, ry_b - 0.012, rz_b - 0.132),
        ], [0.020, 0.022, 0.012], n_seg=8, aspect_y=0.38))

    # 6 Sculpted Gold-and-Ice SNOWFLAKE SKIRT EMBROIDERY Medallions ringing the flared ice-blue skirt (Z = 0.545)!
    for si, ang_deg in enumerate([-148.0, -96.0, -44.0, 44.0, 96.0, 148.0]):
        ar = math.radians(ang_deg)
        r_sk = 0.322
        sx = math.sin(ar) * r_sk
        sy = -math.cos(ar) * r_sk * 0.89
        _add_snowflake_emblem(
            t_mesh, f"FrostSkirtSnowflake_{si}", mats["bronze"], mats["gem"],
            loc=(sx, sy, 0.545), rot_deg=(-16.0 * math.cos(ar), -16.0 * math.sin(ar), ang_deg),
            radius=0.054, thick=0.012,
        )
    # 3 Gleaming golden coat clasps down the white fur front placket
    for bi, (bz, by_o) in enumerate([(0.935, -0.196), (0.875, -0.190), (0.715, -0.228)]):
        t_mesh.append(ch.add_prim("sphere", f"FrostCoatClasp_{bi}", mats["bronze"], loc=(0.0, by_o, bz), scale=(0.024, 0.014, 0.018), segments=10, ring_count=6))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Pass 2: Smooth high-subdivision ruby-and-gold rear winter cape starting cleanly at Z=1.00 beneath the white fur shoulder collar (ZERO clipping & ZERO boxy triangles!)
    cape_obj, cape_border_obj = _make_smooth_cape(mats, top_z=0.995, length=0.40, top_w=0.165, bot_w=0.275, y0=0.190, y1=0.295, cape_mat_key="cape", with_stars=False)
    arms_obj = _build_san_frost_arms(mats)
    legs_obj = _build_san_frost_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "SanFrostEmissary.glb", "Ghibli_SanFrostEmissary_AO")


# ===========================================================================
# 5. assets/models/heroes_male/HowlAnniversaryPrince.glb — 25th Male Outfit
#    Royal 60th Anniversary Ghibli Star-Prince: deep celestial midnight-navy &
#    champagne-gold ceremonial tailcoat, shimmering starry shoulder capelet,
#    crimson jewel cravat, golden sash & tall royal boots (21 anims!)
# ===========================================================================
def _build_howl_prince_arms(mats):
    """Midnight-navy ceremonial tailcoat sleeves w/ flared champagne-gold royal cuffs & warm bare hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()

        arm_parts.append(ch.add_prim("sphere", f"HowlSh_{side}", mats["primary"], loc=S, scale=(0.088, 0.082, 0.082), segments=14, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"HowlUpperSlv_{side}", mats["primary"], pts_u, [0.074, 0.068, 0.062, 0.058, 0.054], n_seg=14))
        pts_l = [E.lerp(W - cuff_dir * 0.03, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"HowlLowerSlv_{side}", mats["primary"], pts_l, [0.054, 0.052, 0.052, 0.054, 0.056], n_seg=14))
        # Royal flared champagne-gold embroidered ceremonial cuffs + ivory inner ruffle!
        arm_parts.append(ch.build_loft_tube(
            f"HowlGoldCuff_{side}", mats["bronze"],
            [W - cuff_dir * 0.072, W - cuff_dir * 0.042, W - cuff_dir * 0.012],
            [0.064, 0.062, 0.058], n_seg=16,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"HowlIvoryRuffle_{side}", mats["primary_light"],
            [W - cuff_dir * 0.014, W + cuff_dir * 0.008], [0.056, 0.050], n_seg=14,
        ))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"HowlHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"HowlFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"HowlFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"HowlFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_howl_prince_legs(mats):
    """Crisp champagne-ivory royal trousers + tall polished obsidian royal prince boots w/ gold turn-down trim (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "HowlHipTrouser", mats["primary_light"], loc=(0.0, 0.0, 0.62), scale=(0.195, 0.165, 0.115), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.108
        # Crisp champagne-ivory prince riding breeches
        leg_parts.append(ch.build_loft_tube(f"HowlTrouser_{side}", mats["primary_light"], [(lx, 0.0, 0.65), (lx, 0.0, 0.48), (lx, 0.0, 0.38)], [0.098, 0.088, 0.080], n_seg=16))
        # Tall Royal Dress Boots reaching high (Z = 0.00..0.405) w/ champagne-gold cuff band & ruby star buckle!
        leg_parts.append(ch.add_prim("torus", f"HowlBootCuff_{side}", mats["leather"], loc=(lx, 0.0, 0.398), major_radius=0.082, minor_radius=0.022, major_segments=20, minor_segments=8))
        leg_parts.append(ch.add_prim("torus", f"HowlBootGoldTop_{side}", mats["bronze"], loc=(lx, 0.0, 0.412), major_radius=0.084, minor_radius=0.010, major_segments=20, minor_segments=8))
        leg_parts.append(ch.add_prim("torus", f"HowlBootGoldMid_{side}", mats["bronze"], loc=(lx, 0.0, 0.365), major_radius=0.084, minor_radius=0.010, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(
            f"HowlBootShaft_{side}", mats["leather"],
            [(lx, 0.0, 0.390), (lx, 0.0, 0.220), (lx, -0.008, 0.085)],
            [0.082, 0.076, 0.080], n_seg=18,
        ))
        leg_parts.append(ch.add_prim("sphere", f"HowlBootToe_{side}", mats["leather"], loc=(lx, -0.078, 0.068), scale=(0.080, 0.114, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"HowlBootSoleR_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.082, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"HowlBootSoleF_{side}", mats["leather"], loc=(lx, -0.078, 0.022), radius=0.080, depth=0.044, vertices=18))
        # Golden royal boot knee-crest & ankle spur strap
        leg_parts.append(ch.add_prim("cube", f"HowlBootCrest_{side}", mats["bronze"], loc=(lx, -0.088, 0.388), scale=(0.046, 0.018, 0.046)))
        leg_parts.append(ch.add_prim("torus", f"HowlBootSpur_{side}", mats["bronze"], loc=(lx, 0.0, 0.115), major_radius=0.084, minor_radius=0.008, major_segments=18, minor_segments=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_howl_anniversary_prince_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    roster._set_mat_color(mats["primary"], (0.10, 0.14, 0.36), roughness=0.42, metallic=0.08)       # Celestial midnight-navy ceremonial tailcoat
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.85), roughness=0.50, metallic=0.02) # Champagne-ivory silk waistcoat & breeches
    roster._set_mat_color(mats["cape"], (0.80, 0.12, 0.22), roughness=0.44, metallic=0.04)          # Royal crimson cravat & velvet capelet lining
    roster._set_mat_color(mats["leather"], (0.11, 0.12, 0.18), roughness=0.30, metallic=0.08)       # Tall polished obsidian royal boots
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.26), roughness=0.20, metallic=0.74)        # 60th Anniversary champagne-gold trim & sash
    roster._set_mat_color(mats["hair"], (0.95, 0.78, 0.34), roughness=0.38, metallic=0.04)          # Iconic Howl sunlit golden-blond windswept hair
    roster._set_mat_color(mats["eyebrow"], (0.64, 0.48, 0.20), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.98, 0.16, 0.28), roughness=0.10, metallic=0.18)           # Blazing crimson star-jewel cravat gem
    _set_mat_emissive(mats["gem"], (0.96, 0.14, 0.24), 1.75)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Iconic Howl silky golden-blond center-parted windswept prince hair (Pass 2: softly layered back locks — ZERO boxy back!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.165, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "HowlBackCurtain", mats["hair"],
        [(0.238, HERO_PRE_HEAD_Z + 0.050), (0.254, HERO_PRE_HEAD_Z - 0.045), (0.238, HERO_PRE_HEAD_Z - 0.140), (0.194, HERO_PRE_HEAD_Z - 0.214)],
        ang_start_deg=88.0, ang_end_deg=272.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.032, n_arc=26, hem_round_deg=12.0,
    ))
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = math.radians(u * 80.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"HowlBackWindswept_{bi}", mats["hair"],
            [
                (sx * 0.230, cy * 0.222, HERO_PRE_HEAD_Z + 0.035),
                (sx * 0.258, cy * 0.248, HERO_PRE_HEAD_Z - 0.080),
                (sx * 0.210, cy * 0.205, HERO_PRE_HEAD_Z - 0.218 - 0.016 * (1.0 - abs(u))),
            ],
            [0.040, 0.044, 0.016], n_seg=10, aspect_y=0.60,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"HowlCurtainLock_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.055, HERO_PRE_HEAD_Z + 0.100),
                (sgn * 0.248, -0.056, HERO_PRE_HEAD_Z - 0.045),
                (sgn * 0.220, -0.050, HERO_PRE_HEAD_Z - 0.195),
            ],
            [0.046, 0.050, 0.018], n_seg=12, aspect_y=0.66,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Royal 60th Anniversary Champagne-Gold Star-Prince Circlet (Pass 2: tight front arc +-62 deg tucked inside temples — ZERO side poke-through!)
    t_parts = [
        ch.build_loft_tube("HowlPrinceCirclet", mats["bronze"], [
            (math.sin(a) * (0.244 - 0.016 * (abs(a) / math.radians(62.0)) ** 2), -math.cos(a) * 0.232, HERO_PRE_HEAD_Z + 0.144)
            for a in [math.radians(-62 + 124 * i / 14.0) for i in range(15)]
        ], [0.007 + 0.006 * math.sin(i * math.pi / 14.0) for i in range(15)], n_seg=8, aspect_y=0.55),
        gcw.add_star("HowlCircletStar", mats["bronze"], (0.0, -0.244, HERO_PRE_HEAD_Z + 0.162), r_out=0.042, r_in=0.018, depth=0.016),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.252, HERO_PRE_HEAD_Z + 0.160), scale=(0.018, 0.012, 0.020), segments=12, ring_count=8)

    # Deep Celestial Midnight-Navy & Champagne-Gold Ceremonial Tailcoat + Crimson Jewel Cravat + Golden Sash + Starry Shoulder Capelet!
    t_mesh = [
        ch.build_lathe_shell("HowlNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Tailored midnight-navy ceremonial tailcoat bodice (Z=0.77..1.095)
        ch.build_lathe_shell("HowlTailcoatBodice", mats["primary"], [
            (0.122, 1.095),
            (0.194, 1.035),
            (0.204, 0.918),
            (0.188, 0.795),
            (0.198, 0.765),
        ], n_seg=34, scale_y=0.89),
        # Crisp champagne-ivory silk royal waistcoat peeking cleanly at cutaway front & lower vest!
        ch.build_contoured_cloth_panel(
            "HowlIvoryWaistcoat", mats["primary_light"],
            [(0.188, 1.028), (0.204, 0.918), (0.190, 0.795), (0.214, 0.690)],
            ang_start_deg=-26.0, ang_end_deg=26.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.014, n_arc=10, hem_round_deg=6.0,
        ),
        # Graceful Flared Cutaway Ceremonial Coattails (open cleanly at front -34..+34 deg, sweeping down sides & back to Z=0.42!)
        ch.build_contoured_cloth_panel(
            "HowlTailcoatSkirtL", mats["primary"],
            [(0.194, 0.785), (0.236, 0.665), (0.278, 0.535), (0.302, 0.425)],
            ang_start_deg=32.0, ang_end_deg=174.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.018, n_arc=16, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "HowlTailcoatSkirtR", mats["primary"],
            [(0.194, 0.785), (0.236, 0.665), (0.278, 0.535), (0.302, 0.425)],
            ang_start_deg=-174.0, ang_end_deg=-32.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.018, n_arc=16, hem_round_deg=5.0,
        ),
        # High standing regal midnight-navy & champagne-gold collar!
        ch.add_prim("torus", "HowlStandingCollar", mats["primary"], loc=(0.0, 0.0, 1.088), scale=(1.0, 0.90, 1.08), major_radius=0.124, minor_radius=0.025, major_segments=26, minor_segments=10),
        ch.add_prim("torus", "HowlCollarGoldRim", mats["bronze"], loc=(0.0, 0.0, 1.106), scale=(1.0, 0.90, 0.80), major_radius=0.124, minor_radius=0.009, major_segments=26, minor_segments=8),
        # Ceremonial Crimson & Gold Waist Sash Belt + Golden Star Buckle!
        ch.add_prim("torus", "HowlWaistBelt", mats["cape"], loc=(0.0, 0.0, 0.790), scale=(1.0, 0.89, 0.86), major_radius=0.198, minor_radius=0.026, major_segments=30, minor_segments=10),
        ch.add_prim("torus", "HowlBeltGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.89, 0.74), major_radius=0.200, minor_radius=0.009, major_segments=30, minor_segments=8),
        ch.add_prim("torus", "HowlBeltGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.768), scale=(1.0, 0.89, 0.74), major_radius=0.202, minor_radius=0.009, major_segments=30, minor_segments=8),
        ch.add_prim("cube", "HowlBeltBuckle", mats["bronze"], loc=(0.0, -0.192, 0.790), scale=(0.072, 0.024, 0.060)),
        gcw.add_star("HowlBeltStar", mats["gem"], (0.0, -0.208, 0.790), r_out=0.024, r_in=0.011, depth=0.012),
    ]

    # Champagne-Gold Tailcoat Lapel Piping & Hem Gold Border!
    for sgn in (-1.0, 1.0):
        # Gold trim framing front lapels & cutaway coattail edge
        t_mesh.append(ch.build_loft_tube(f"HowlCoatFrontTrim_{sgn}", mats["bronze"], [
            (sgn * 0.074, -0.168, 1.045),
            (sgn * 0.095, -0.186, 0.925),
            (sgn * 0.098, -0.172, 0.788),
            (sgn * 0.132, -0.198, 0.665),
            (sgn * 0.168, -0.236, 0.432),
        ], [0.011] * 5, n_seg=8))
        # Ornate Royal Champagne-Gold Fringed Shoulder Epaulettes!
        t_mesh.append(ch.add_prim("cube", f"HowlEpaulette_{sgn}", mats["bronze"], loc=(sgn * 0.182, 0.0, 1.066), rot=(0, math.radians(-sgn * 16), 0), scale=(0.096, 0.056, 0.020)))
        t_mesh.append(ch.add_prim("sphere", f"HowlEpFringe_{sgn}", mats["bronze"], loc=(sgn * 0.226, 0.0, 1.048), scale=(0.026, 0.042, 0.028), segments=10, ring_count=8))
        # Double-breasted gleaming gold coat buttons!
        for bi, bz in enumerate([0.985, 0.922, 0.858]):
            t_mesh.append(ch.add_prim("sphere", f"HowlCoatBtn_{sgn}_{bi}", mats["bronze"], loc=(sgn * 0.112, -0.176, bz), radius=0.013, segments=10, ring_count=6))
        # Gold coattail bottom hem arcs (each side 34..172 deg)
        hem_pts = [
            (sgn * math.sin(math.radians(a)) * 0.314, -math.cos(math.radians(a)) * 0.314 * 0.90, 0.426)
            for a in [34.0 + 138.0 * k / 12.0 for k in range(13)]
        ]
        t_mesh.append(ch.build_loft_tube(f"HowlTailHemGold_{sgn}", mats["bronze"], hem_pts, [0.011] * len(hem_pts), n_seg=8))

    # CRIMSON JEWEL CRAVAT (Ruffled champagne-ivory jabot + rich crimson silk cravat + glowing crimson star-jewel brooch!)
    t_mesh.extend([
        ch.add_prim("sphere", "HowlCravatJabotA", mats["primary_light"], loc=(0.0, -0.172, 1.018), scale=(0.052, 0.024, 0.046), segments=12, ring_count=8),
        ch.add_prim("sphere", "HowlCravatJabotB", mats["primary_light"], loc=(0.0, -0.184, 0.962), scale=(0.046, 0.022, 0.044), segments=12, ring_count=8),
        ch.add_prim("sphere", "HowlCravatRibbon", mats["cape"], loc=(0.0, -0.180, 1.036), scale=(0.068, 0.024, 0.036), segments=12, ring_count=8),
        ch.add_prim("sphere", "HowlCravatBezel", mats["bronze"], loc=(0.0, -0.196, 1.030), scale=(0.034, 0.016, 0.040), segments=12, ring_count=8),
        ch.add_prim("cone", "HowlCravatGemTop", mats["gem"], loc=(0.0, -0.208, 1.044), radius1=0.023, radius2=0.004, depth=0.028, vertices=6),
        ch.add_prim("cone", "HowlCravatGemBot", mats["gem"], loc=(0.0, -0.208, 1.014), rot=(math.radians(180), 0, 0), radius1=0.023, radius2=0.004, depth=0.030, vertices=6),
    ])

    # GOLDEN CEREMONIAL DIAGONAL SASH hugging flush across chest from left shoulder (+X) to right hip (-X)!
    sash_pts = []
    for k in range(13):
        u = k / 12.0
        ang_d = 46.0 - u * 108.0
        ar = math.radians(ang_d)
        r_s = 0.204 + 0.008 * math.sin(u * math.pi)
        z_s = 1.052 - u * 0.262
        sash_pts.append((math.sin(ar) * r_s, -math.cos(ar) * r_s * 0.89, z_s))
    t_mesh.append(ch.build_loft_tube("HowlGoldenSash", mats["bronze"], sash_pts, [0.024] * len(sash_pts), n_seg=10, aspect_y=0.32))
    # Tiny sculpted champagne-gold 5-point stars shimmering cleanly on rear ceremonial coattails!
    for sti, (stx, sty, stz, strad, st_yaw) in enumerate([
        (-0.205, 0.225, 0.540, 0.024, -135.0),
        (0.205, 0.225, 0.540, 0.024, 135.0),
    ]):
        t_mesh.append(gcw.add_star(f"HowlCoattailStar_{sti}", mats["bronze"], (stx, sty, stz), r_out=strad, r_in=strad * 0.45, depth=0.010, rot_deg=(0, 0, st_yaw)))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Pass 2: Shimmering Starry Midnight-Navy Ceremonial Shoulder Capelet IS HeroCape (gold-bordered + sculpted stars, ZERO two-cape clipping, auto-hides cleanly for backpacks!)
    cape_obj, cape_border_obj = _make_smooth_cape(mats, top_z=1.06, length=0.46, top_w=0.175, bot_w=0.285, y0=0.155, y1=0.280, cape_mat_key="primary", with_stars=True)
    arms_obj = _build_howl_prince_arms(mats)
    legs_obj = _build_howl_prince_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HowlAnniversaryPrince.glb", "Ghibli_HowlAnniversaryPrince_AO")


# ===========================================================================
# 6. assets/models/custom/hero_hair_aurora_braid_crown.glb — 16th Standalone Hero Hairstyle
#    Follows build_standalone_hero_hairstyles.py EXACTLY:
#      - Built at HEAD_Z = 1.330, shifted -1.125 on Z before export (origin = head bone IDENTITY!)
#      - Hair strands = Hero_Hair (tints with all 13 Hair Colors!)
#      - Crystal pins = HairAcc_AuroraCrystal (untinted!)
#      - Satin ribbon = HairAcc_AuroraRibbon (untinted!)
# ===========================================================================
def build_hero_hair_aurora_braid_crown():
    shair.clear_scene()
    # Pass 2: Soft luminous aurora-lavender pearl default (recolored cleanly by all 13 Hair Colors!) so icy cyan crystal pins sparkle with crisp contrast!
    m_hair = shair.make_hair_mat((0.82, 0.80, 0.96), roughness=0.40, coat=0.18, spec=0.32)
    m_crystal = gpu_utils.make_ghibli_mat(
        "HairAcc_AuroraCrystal", (0.24, 0.88, 1.00), roughness=0.10, metallic=0.14, coat=0.72,
        emission_srgb=(0.18, 0.84, 1.00), emission_strength=1.55, reuse=True,
    )
    m_ribbon = shair.make_acc_mat("HairAcc_AuroraRibbon", (0.18, 0.56, 0.90), roughness=0.36, metallic=0.04, coat=0.26)

    parts = []

    # 1. Smooth Watertight Chibi Scalp Cap (HEAD_Z = 1.330, fits BOTH Female & Male heads cleanly w/ 0 scalp gap!)
    parts.append(shair.build_scalp_cap(
        m_hair, back_drop=0.152, scale_y=0.952, rx_boost=1.0,
        face_cut_z=0.078, top_lift=0.252, center_part_dip=0.008, part_x=0.02,
    ))

    # 2. Soft Swept Studio Ghibli Bangs curving gracefully above eyes & brows (strictly z >= HEAD_Z + 0.048!)
    parts.extend(shair.build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.054, drop_edge=0.034,
        part_gap=0.016, part_x_u=0.14, sweep_x=-0.016, alternating_lift=0.009,
        r_mid=0.250, w_base=0.036, tip_r=0.012, thick_ratio=0.40, prefix="ABC_Bang",
    ))

    # Delicate cheek-framing wispy side locks (in front of ears, clear of eyes & cheeks!)
    for sgn in (-1.0, 1.0):
        parts.append(shair.build_ribbon_tube(
            f"ABC_CheekWisp_{sgn}", m_hair,
            [
                (sgn * 0.214, -0.072, STANDALONE_HEAD_Z + 0.140),
                (sgn * 0.262, -0.068, STANDALONE_HEAD_Z + 0.035),
                (sgn * 0.258, -0.058, STANDALONE_HEAD_Z - 0.078),
                (sgn * 0.224, -0.046, STANDALONE_HEAD_Z - 0.175),
            ],
            [0.032, 0.036, 0.028, 0.011], [0.018, 0.022, 0.018, 0.008], n_seg=10,
        ))

    # 3. Woven Braided Halo Crown wrapping seamlessly across upper forehead & circling crown (Pass 2: chunkier r=0.034 sculptural plaits!)
    halo_pts = []
    n_halo = 24
    for hi in range(n_halo + 1):
        a = -math.pi + (hi / float(n_halo)) * math.tau
        hx = math.sin(a) * 0.254
        hy = -math.cos(a) * 0.236
        hz = STANDALONE_HEAD_Z + 0.140 + math.cos(a) * 0.032
        halo_pts.append((hx, hy, hz))
    shair.build_braid_chain(parts, "ABC_HaloBraid", m_hair, halo_pts, [0.034] * len(halo_pts), n_beads_per_seg=26)

    # Silky Satin Aurora Ribbon intertwined cleanly along braided halo crown + graceful bow at rear crown!
    rib_pts = []
    for hi in range(n_halo + 1):
        a = -math.pi + (hi / float(n_halo)) * math.tau
        wave = math.sin(hi * math.pi * 0.75) * 0.014
        rx = math.sin(a) * 0.270
        ry = -math.cos(a) * 0.252
        rz = STANDALONE_HEAD_Z + 0.142 + math.cos(a) * 0.032 + wave
        rib_pts.append((rx, ry, rz))
    parts.append(shair.build_ribbon_tube("ABC_HaloRibbon", m_ribbon, rib_pts, [0.011] * len(rib_pts), [0.0065] * len(rib_pts), n_seg=8))

    # Rear Aurora Satin Ribbon Bow perched at back of braided halo crown!
    shair.add_bow(
        parts, "ABC_RearBow", m_ribbon, m_crystal,
        loc=(0.0, 0.264, STANDALONE_HEAD_Z + 0.106), rot_deg=(-12.0, 0.0, 180.0),
        scale=1.24, with_tails=True, tail_len=0.145,
    )

    # 5 Sparkling Icy Snowflake Crystal Pins (HairAcc_AuroraCrystal) nestled proudly along front & side braided halo crown!
    pin_angles = [-68.0, -34.0, 0.0, 34.0, 68.0]
    for pi, p_deg in enumerate(pin_angles):
        ar = math.radians(p_deg)
        px = math.sin(ar) * 0.274
        py = -math.cos(ar) * 0.258
        pz = STANDALONE_HEAD_Z + 0.148 + math.cos(ar) * 0.032
        p_rad = 0.038 if p_deg == 0.0 else 0.029
        _add_snowflake_emblem(
            parts, f"ABC_CrystalPin_{pi}", m_crystal, m_ribbon,
            loc=(px, py, pz), rot_deg=(-22.0 * math.cos(ar), 0.0, p_deg),
            radius=p_rad, thick=0.0095,
        )

    # 4. Lush Waist-Framing Twin Aurora Waves flowing gracefully down the back (Pass 2: +0.028m rearward arc so ZERO cape grazing!)
    shair.add_back_nape_curtain(parts, "ABC_NapeBase", m_hair, n_locks=11, span_deg=108.0, drop_z=-0.168, flare_y=0.035, w_mid=0.044, thick=0.52)

    for sgn, stag in [(-1.0, "R"), (1.0, "L")]:
        parts.append(shair.build_ribbon_tube(
            f"ABC_AuroraWaveMain_{stag}", m_hair,
            [
                (sgn * 0.145, 0.232, STANDALONE_HEAD_Z + 0.075),
                (sgn * 0.175, 0.300, STANDALONE_HEAD_Z - 0.040),
                (sgn * 0.142, 0.326, STANDALONE_HEAD_Z - 0.175),
                (sgn * 0.192, 0.352, STANDALONE_HEAD_Z - 0.315),
                (sgn * 0.164, 0.354, STANDALONE_HEAD_Z - 0.435),
                (sgn * 0.195, 0.344, STANDALONE_HEAD_Z - 0.515),
            ],
            [0.056, 0.076, 0.078, 0.074, 0.056, 0.018],
            [0.034, 0.048, 0.050, 0.048, 0.036, 0.014],
            n_seg=12,
        ))
        parts.append(shair.build_ribbon_tube(
            f"ABC_AuroraWaveInner_{stag}", m_hair,
            [
                (sgn * 0.068, 0.246, STANDALONE_HEAD_Z + 0.085),
                (sgn * 0.088, 0.316, STANDALONE_HEAD_Z - 0.055),
                (sgn * 0.058, 0.340, STANDALONE_HEAD_Z - 0.195),
                (sgn * 0.105, 0.364, STANDALONE_HEAD_Z - 0.340),
                (sgn * 0.082, 0.356, STANDALONE_HEAD_Z - 0.468),
            ],
            [0.050, 0.068, 0.068, 0.060, 0.018],
            [0.030, 0.044, 0.044, 0.038, 0.014],
            n_seg=12,
        ))
        parts.append(shair.build_ribbon_tube(
            f"ABC_AuroraWaveOuter_{stag}", m_hair,
            [
                (sgn * 0.228, 0.148, STANDALONE_HEAD_Z + 0.055),
                (sgn * 0.264, 0.228, STANDALONE_HEAD_Z - 0.065),
                (sgn * 0.248, 0.284, STANDALONE_HEAD_Z - 0.200),
                (sgn * 0.278, 0.314, STANDALONE_HEAD_Z - 0.335),
                (sgn * 0.248, 0.310, STANDALONE_HEAD_Z - 0.445),
            ],
            [0.044, 0.056, 0.058, 0.050, 0.015],
            [0.028, 0.036, 0.038, 0.032, 0.012],
            n_seg=10,
        ))
        _add_snowflake_emblem(
            parts, f"ABC_WavePin_{stag}", m_crystal, m_ribbon,
            loc=(sgn * 0.172, 0.388, STANDALONE_HEAD_Z - 0.245),
            rot_deg=(10.0, 0.0, 180.0 - sgn * 18.0),
            radius=0.028, thick=0.0085,
        )

    return shair.export_standalone_hair_glb(
        parts, "hero_hair_aurora_braid_crown.glb",
        "HeroHair_AuroraBraidCrown", "HeroHair_AuroraBraidCrown_AO",
    )


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_penguin_parka.glb — 15th Plush Chicken Costume
#    Chiikawa-plush Emperor Penguin Parka onesie: velvety slate-blue & creamy white
#    rounded parka body, full plush penguin hood swallowing the entire 3-lobe red comb
#    cleanly (0% poke-through!), golden brow trim, embroidered snowflake patch,
#    coral-red knitted winter scarf & flippy parka wing cuffs (PenguinParka_* mats!)
# ===========================================================================
def _build_penguin_parka_shell(name, mat_slate, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=46, solid_thick=0.024):
    """Velvety slate-blue rounded penguin parka shell with clean face, wing & rear tail cutouts."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_slate)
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


def _add_egg_belly_patch(name, mat, t_center=0.28, ang_center=-math.pi * 0.5, rx_ang=0.62, rz_t=0.16, dr_pad=0.068):
    """Silky-smooth contoured creamy-white plush penguin belly patch hugging front tummy cleanly (zero z-fighting!)."""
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
            t_cur = max(0.115, min(0.47, t_center + math.sin(a) * rz_t * rf))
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
    sol.thickness = 0.018
    sol.offset = -0.6
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def build_chicken_outfit_penguin_parka():
    gcw.clear_scene()
    slate = gcw.gmat("PenguinParka_SlateBlue", (0.24, 0.34, 0.50), roughness=0.78)
    cream = gcw.gmat("PenguinParka_CreamWhite", (0.98, 0.97, 0.93), roughness=0.82)
    gold = gcw.gmat("PenguinParka_GoldTrim", (0.98, 0.78, 0.22), roughness=0.38, coat=0.14)
    coral = gcw.gmat("PenguinParka_CoralScarf", (0.94, 0.22, 0.20), roughness=0.76)
    coral_dk = gcw.gmat("PenguinParka_CoralRib", (0.78, 0.14, 0.16), roughness=0.80)
    snow_ice = gcw.gmat("PenguinParka_SnowflakePatch", (0.64, 0.92, 1.00), roughness=0.44, coat=0.18)
    btn_dark = gcw.gmat("PenguinParka_HoodEye", (0.10, 0.12, 0.16), roughness=0.18, coat=0.52)
    eye_glint = gcw.gmat("PenguinParka_EyeSpark", (1.0, 1.0, 1.0), roughness=0.10, emission_srgb=(1.0, 1.0, 1.0), emission_strength=0.85)

    parts = []

    # 1. Full Velvety Slate-Blue Plush Parka Onesie Shell (face, wing & tail cutouts clean!)
    def dr_parka(v, _ang):
        return 0.042 + 0.026 * math.sin(v * math.pi)

    parts.append(_build_penguin_parka_shell(
        "PenguinParkaShell", slate, z_min=0.245, z_max=1.105,
        dr_fn=dr_parka, segs=72, rings=46, solid_thick=0.024,
    ))
    # Plush creamy-white fur hood face rim + cozy cream-white parka bottom hem!
    parts.append(cfo.build_face_window_collar("PenguinFaceFurRim", cream, radius=0.046, z_min=0.245, z_max=1.105, dr_fn=dr_parka))
    parts.append(cfo.build_body_ring_torus("PenguinBotHem", cream, z_center=0.256, rad_tube=0.038, dr=0.050, n_u=52))

    # 2. Creamy-White Rounded Penguin Belly Patch hugging the lower front parka tummy seamlessly!
    parts.append(_add_egg_belly_patch("PenguinCreamBelly", cream, t_center=0.275, ang_center=-math.pi * 0.5, rx_ang=0.66, rz_t=0.155, dr_pad=0.068))

    # 3. FULL PLUSH EMPEROR PENGUIN HOOD (Pass 3b: exact egg-tangent plump round dome from Z=0.97..1.335 -> ZERO step/brim, ZERO pointy tip, 100% swallowing 3-lobe red comb!)
    #    Exact parka outer radius at Z=0.97 is ~0.305, at Z=1.03 is ~0.258 -> start smoothly inside at Z=0.97 (r=0.292) & round gently like a Chiikawa plush dome!
    hood_prof = [
        (0.286, 0.975),
        (0.282, 1.020),
        (0.276, 1.070),
        (0.266, 1.120),
        (0.246, 1.175),
        (0.214, 1.225),
        (0.168, 1.270),
        (0.108, 1.308),
        (0.048, 1.330),
        (0.010, 1.338),
    ]
    hood_dome = ch.build_lathe_shell("PenguinHoodLathe", slate, hood_prof, n_seg=36, scale_y=0.96, z_shift=0.0)
    for v in hood_dome.data.vertices:
        v.co.y -= 0.010
    hood_dome.data.update()
    parts.extend([
        hood_dome,
        # Cute plush creamy-white penguin face-brow cap hugging the plump round hood forehead
        gcw.add_prim("sphere", "PenguinHoodBrowWhite", cream, loc=(0.0, -0.145, 1.186), scale=(0.184, 0.136, 0.092), segments=22, ring_count=12),
        # Cute tiny Emperor Penguin golden-orange rounded hood beak puff above face window!
        gcw.add_prim("cone", "PenguinHoodBeak", gold, loc=(0.0, -0.284, 1.168), rot_deg=(-84, 0, 0), scale=(1.12, 0.85, 1.0), radius1=0.052, radius2=0.015, depth=0.086, vertices=16),
        gcw.add_prim("sphere", "PenguinHoodBeakTip", gold, loc=(0.0, -0.322, 1.162), radius=0.019, segments=10, ring_count=8),
    ])
    # Tiny Golden Emperor Penguin Brow/Cheek Trim Crescents hugging the smooth dome + Glossy Hood Eyes!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"PenguinGoldBrowTrim_{stag}", gold, [
            (sgn * 0.122, -0.226, 1.224),
            (sgn * 0.200, -0.162, 1.192),
            (sgn * 0.248, -0.078, 1.145),
            (sgn * 0.258, -0.012, 1.095),
        ], [0.019, 0.024, 0.023, 0.013], n_seg=10, aspect_y=0.58))
        ex, ey, ez = sgn * 0.094, -0.258, 1.216
        parts.append(gcw.add_prim("sphere", f"PenguinHoodEye_{stag}", btn_dark, loc=(ex, ey, ez), scale=(0.029, 0.022, 0.033), segments=14, ring_count=10))
        parts.append(gcw.add_prim("sphere", f"PenguinHoodSpark_{stag}", eye_glint, loc=(ex - sgn * 0.008, ey - 0.018, ez + 0.012), radius=0.010, segments=8, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"PenguinHoodBlush_{stag}", coral, loc=(sgn * 0.142, -0.236, 1.182), scale=(0.024, 0.014, 0.016), segments=10, ring_count=6))

    # 4. Bright Coral-Red Knitted Winter Scarf (Pass 3: cozy plump knitted collar hugging OUTSIDE parka shell, curving cleanly from Z=0.535 under chin up to Z=0.615 in back -> 100% clear of rear tail cuff & 0% buried!)
    n_sc = 52
    scarf_pts = []
    for si in range(n_sc):
        ang = (si / float(n_sc)) * math.tau
        # sin(ang) = -1 at front (-Y), +1 at back (+Y): rise gently toward back so tail cuff at Z<=0.57 is 100% CLEAR!
        z_s = 0.562 + 0.048 * max(0.0, math.sin(ang)) - 0.024 * max(0.0, -math.sin(ang))
        t_s = max(0.08, min(0.92, (z_s - 0.14) / 0.99))
        # Outer shell is at dr_parka + solidify*0.6 (~0.078), so dr=0.082 hugs flush outside with plump 0.038 knit radius!
        scarf_pts.append(cfo.chicken_egg_pt(t_s, ang, dr=0.080))
    # Build smooth cyclic loft ring for the knitted coral scarf
    sc_rings = []
    for i in range(n_sc):
        p = scarf_pts[i]
        tang = (scarf_pts[(i + 1) % n_sc] - scarf_pts[(i - 1) % n_sc]).normalized()
        up = Vector((0.0, 0.0, 1.0))
        out_v = tang.cross(up).normalized()
        if out_v.dot(Vector((p.x, p.y, 0.0))) < 0.0:
            out_v = -out_v
        binrm = tang.cross(out_v).normalized()
        r_rib = 0.038 + 0.005 * math.sin(i * math.tau * 22.0 / n_sc)
        sc_rings.append([p + out_v * (math.cos(s * math.tau / 10.0) * r_rib * 0.82) + binrm * (math.sin(s * math.tau / 10.0) * r_rib * 1.12) for s in range(10)])
    parts.append(gcw.build_loft_rings("PenguinScarfMain", coral, sc_rings, closed_caps=False, cyclic_u=True))
    # Cozy darker coral knitted stitch ribs ringing the scarf!
    for si in range(0, n_sc, 2):
        p = scarf_pts[si]
        parts.append(gcw.add_prim("sphere", f"PenguinScarfStitch_{si}", coral_dk, loc=p * 1.004, scale=(0.028, 0.028, 0.044), segments=8, ring_count=6))
    # Jaunty coral-red scarf knot & fluttering tasseled winter scarf tails on front-right chest!
    parts.append(gcw.add_prim("sphere", "PenguinScarfKnot", coral, loc=(0.155, -0.478, 0.530), scale=(0.066, 0.056, 0.060), segments=14, ring_count=10))
    for ti, (dx_t, dy_t, dz_end, tw) in enumerate([
        (0.028, -0.016, 0.305, 0.046),
        (-0.040, -0.010, 0.348, 0.042),
    ]):
        t_pts = [
            (0.155 + dx_t * 0.4, -0.488 + dy_t, 0.506),
            (0.174 + dx_t, -0.508 + dy_t, 0.424),
            (0.166 + dx_t * 1.35, -0.492 + dy_t, dz_end),
        ]
        parts.append(gcw.build_loft_tube(f"PenguinScarfTail_{ti}", coral, t_pts, [tw * 0.85, tw, tw * 1.06], n_seg=10, aspect_y=0.45))
        parts.append(gcw.add_prim("cube", f"PenguinScarfStripe_{ti}", cream, loc=(0.168 + dx_t * 1.30, -0.496 + dy_t, dz_end + 0.032), rot_deg=(8, 0, -16), scale=(tw * 2.0, 0.042, 0.017), bevel=0.004))
        for fi in (-1, 0, 1):
            parts.append(gcw.add_prim("cyl", f"PenguinScarfFringe_{ti}_{fi}", cream, loc=(0.166 + dx_t * 1.35 + fi * 0.026, -0.492 + dy_t, dz_end - 0.020), radius=0.008, depth=0.040, vertices=8))

    # 5. Embroidered Snowflake Patch stitched proudly on front-left parka chest (clear of coral scarf!)
    px_s, py_s, pz_s = -0.190, -0.448, 0.408
    parts.append(gcw.add_prim("sphere", "PenguinPatchBg", slate, loc=(px_s, py_s, pz_s), rot_deg=(-14, 0, -24), scale=(0.072, 0.022, 0.072), segments=16, ring_count=10))
    parts.append(gcw.add_prim("torus", "PenguinPatchRing", gold, loc=(px_s - 0.004, py_s - 0.008, pz_s), rot_deg=(76, 0, -24), major_radius=0.068, minor_radius=0.008, major_segments=18, minor_segments=6))
    _add_snowflake_emblem(parts, "PenguinSnowflake", snow_ice, gold, loc=(px_s - 0.008, py_s - 0.018, pz_s), rot_deg=(-14, 0, -24), radius=0.052, thick=0.010)

    # 6. Flippy Little Parka Wing Cuffs framing both chicken wing sockets cleanly!
    parts.extend(cfo.build_wing_cuffs("PenguinWingCuff", cream, radius=0.046, dr_side=0.048))
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        # Cute plush slate-blue flippy parka flipper-tabs flaring softly backward from behind each wing cuff!
        parts.append(gcw.add_prim(
            "sphere", f"PenguinFlipperTab_{stag}", slate,
            loc=(sgn * 0.455, 0.135, 0.595), rot_deg=(-14, sgn * 22, sgn * -24),
            scale=(0.058, 0.135, 0.088), segments=14, ring_count=10,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"PenguinFlipperTrim_{stag}", cream,
            loc=(sgn * 0.448, 0.145, 0.575), rot_deg=(-14, sgn * 22, sgn * -24),
            scale=(0.042, 0.102, 0.056), segments=12, ring_count=8,
        ))

    # 7. Cozy Plush Tail Cuff framing the chicken's rear tail opening cleanly + cute little slate penguin parka hood-tail!
    tail_cuff_pts = [Vector((math.cos(ti * math.tau / 20.0) * 0.168, 0.390, 0.440 + math.sin(ti * math.tau / 20.0) * 0.134)) for ti in range(20)]
    parts.append(gcw.build_loft_rings(
        "PenguinTailCuff", cream,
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
    # Cute rounded penguin parka hood pom-pom perched on upper back of hood!
    parts.append(gcw.add_prim("sphere", "PenguinHoodPom", cream, loc=(0.0, 0.315, 1.075), radius=0.072, segments=14, ring_count=10))

    gcw.export_static_glb(
        parts, "chicken_outfit_penguin_parka.glb", "ChickenOutfitPenguinParka_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("eyespark", "hoodeye"),
    )


# ===========================================================================
# 8. assets/models/custom/mount_hair_starlight_mane.glb — 10th Pony Hairstyle
#    Silky celestial wavy mane cascading down the neck + cute parted wavy forelock
#    bangs studded with tiny golden-pink konpeito star beads & a crescent moon hairclip
#    Materials: Hair (tints w/ pony coat!) + StarMane_* (untinted sparkling beads & moon clip!)
#    Audited on Horse_White.glb verifying 0% ear/eye clipping!
# ===========================================================================
def _add_crescent_moon_clip(parts, prefix, m_gold, m_pearl, loc, rot_deg=(0, 0, 0), scale=1.0):
    """Sculpt an unmistakable plump golden crescent moon hairclip cradling a tiny star pearl."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale
    # Graceful 240-deg crescent moon arc tapering to pointed lunar horns
    moon_pts = []
    n_m = 13
    for i in range(n_m):
        u = i / float(n_m - 1)
        a = math.radians(38.0 + u * 256.0)
        rad = 0.095 * s
        # Thick plump belly in middle (u=0.5), crisp tapered moon tips at u=0 and u=1!
        thick = (0.036 * math.sin(u * math.pi) + 0.008) * s
        p = ctr + rmat @ Vector((math.cos(a) * rad, 0.0, math.sin(a) * rad))
        moon_pts.append((p, thick, thick * 0.65))
    parts.append(gmounts.add_path_loft(f"{prefix}_Crescent", m_gold, moon_pts, n_seg=10, closed_caps=True))
    # Glowing lunar pearl & tiny golden star nested inside the crescent moon cradle!
    parts.append(gmounts.add_sphere(f"{prefix}_Pearl", m_pearl, ctr + rmat @ Vector((0.036 * s, -0.012 * s, 0.0)), scale=(0.034 * s, 0.026 * s, 0.034 * s), segs=12, rings=8, apply_loc=True))
    parts.append(gmounts.add_star_pin(f"{prefix}_MiniStar", m_gold, ctr + rmat @ Vector((0.088 * s, -0.016 * s, 0.042 * s)), radius=0.042 * s, thickness=0.018 * s, rot=tuple(math.radians(a) for a in rot_deg)))


def build_mount_hair_starlight_mane():
    gmounts.clear_scene()
    # Pass 2: Dreamy starlight periwinkle-lavender default `Hair` (tints cleanly to every pony mane_tint in-game, stunning contrast on Horse_White!)
    m_hair = gmounts.make_mat("Hair", (0.64, 0.58, 0.88), roughness=0.46, coat=0.14)
    m_moon_gold = gmounts.make_mat("StarMane_MoonGold", (1.00, 0.82, 0.22), roughness=0.20, metallic=0.74, coat=0.28)
    m_moon_pearl = gmounts.make_mat("StarMane_MoonPearl", (0.99, 0.98, 0.94), roughness=0.14, coat=0.55)
    m_k_pink = gmounts.make_mat("StarMane_KonpeitoPink", (1.00, 0.46, 0.74), roughness=0.24, coat=0.34, emission_srgb=(1.00, 0.42, 0.70), emission_strength=0.75)
    m_k_gold = gmounts.make_mat("StarMane_KonpeitoGold", (1.00, 0.84, 0.24), roughness=0.24, coat=0.34, emission_srgb=(1.00, 0.78, 0.18), emission_strength=0.75)
    m_k_aqua = gmounts.make_mat("StarMane_KonpeitoAqua", (0.34, 0.90, 1.00), roughness=0.24, coat=0.34, emission_srgb=(0.28, 0.86, 1.00), emission_strength=0.70)

    parts = []

    # 1. Seamless Watertight 360-deg Celestial Cranial Hood (ear roots at (±0.40,-1.24,2.98) & unicorn horn dimple respected!)
    parts.append(gmounts.add_cranial_hair_shell(
        "StarMane_SkullCap",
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

    # 2. Cute Center-Parted Wavy Forelock Bangs hovering safely ABOVE eyes (Z >= 2.80, eyes top at Z = 2.72!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        wave_bangs = [
            ((side * 0.05, -1.52, 3.16), (side * 0.16, -1.96, 3.01), (side * 0.28, -2.04, 2.86), (side * 0.38, -1.96, 2.81), 0.118),
            ((side * 0.11, -1.50, 3.14), (side * 0.30, -1.92, 2.98), (side * 0.46, -1.94, 2.83), (side * 0.56, -1.82, 2.78), 0.122),
            ((side * 0.18, -1.46, 3.10), (side * 0.44, -1.80, 2.94), (side * 0.60, -1.78, 2.78), (side * 0.68, -1.64, 2.70), 0.118),
            ((side * 0.25, -1.42, 3.04), (side * 0.56, -1.66, 2.88), (side * 0.69, -1.58, 2.70), (side * 0.74, -1.46, 2.56), 0.108),
        ]
        for bi, (p0, p1, p2, p3, rad) in enumerate(wave_bangs):
            parts.append(gmounts.add_path_loft(
                f"StarMane_WaveBang_{tag}_{bi}", m_hair,
                [(p0, rad * 0.88, rad * 0.74), (p1, rad, rad * 0.84), (p2, rad * 0.92, rad * 0.78), (p3, rad * 0.42, rad * 0.36)],
                n_seg=12, closed_caps=True,
            ))

        # 3. Pass 2: Lush Cohesive Overlapping Celestial S-Waved Side Mane Curtain (5 densely overlapped waves BELOW ears Z <= 2.74 — ZERO separate tube gaps!)
        side_wave_specs = [
            # (y0, x_out, z_bot, r_w)
            (-1.42, 0.74, 1.58, 0.195),
            (-1.26, 0.78, 1.52, 0.215),
            (-1.08, 0.75, 1.48, 0.220),
            (-0.90, 0.66, 1.48, 0.215),
            (-0.74, 0.52, 1.50, 0.205),
        ]
        for si, (y0, xo, zb, rw) in enumerate(side_wave_specs):
            ph = 0.055 if si % 2 == 0 else -0.045
            parts.append(gmounts.add_path_loft(f"StarMane_SideWave_{tag}_{si}", m_hair, [
                ((side * (xo * 0.88), y0, 2.74), rw * 0.86, rw * 0.74),
                ((side * (xo * 1.04), y0 + 0.08 + ph * 0.4, 2.38), rw * 1.00, rw * 0.84),
                ((side * (xo * 0.96), y0 + 0.16 - ph * 0.4, 2.02), rw * 0.95, rw * 0.80),
                ((side * (xo * 1.08), y0 + 0.26 + ph * 0.5, 1.72), rw * 0.76, rw * 0.64),
                ((side * (xo * 1.06), y0 + 0.34, zb), rw * 0.32, rw * 0.28),
            ], n_seg=14, closed_caps=True))

    # 4. Silky Celestial Wavy Mane Waterfall Cascading Down Back of Neck (strictly between/behind ears!)
    parts.append(gmounts.add_path_loft("StarMane_CrownCrest", m_hair, [
        ((0.0, -1.20, 3.16), 0.165, 0.145),
        ((0.0, -0.92, 3.04), 0.195, 0.175),
        ((0.0, -0.68, 2.74), 0.225, 0.195),
        ((0.0, -0.52, 2.34), 0.230, 0.198),
        ((0.0, -0.40, 1.94), 0.205, 0.175),
        ((0.0, -0.28, 1.54), 0.105, 0.092),
    ], n_seg=16, closed_caps=True))
    for wi, wx in enumerate([-0.34, -0.17, 0.0, 0.17, 0.34]):
        y_arch = 0.06 * (1.0 - abs(wx) / 0.36)
        phase_x = 0.055 * (1.0 if wi % 2 == 0 else -1.0)
        parts.append(gmounts.add_path_loft(f"StarMane_BackWaterfall_{wi}", m_hair, [
            ((wx * 0.82, -0.76 + y_arch, 2.86), 0.205, 0.172),
            ((wx * 1.00 + phase_x, -0.56 + y_arch, 2.48), 0.224, 0.186),
            ((wx * 0.94 - phase_x, -0.42 + y_arch, 2.10), 0.212, 0.178),
            ((wx * 1.04 + phase_x, -0.28 + y_arch, 1.74), 0.166, 0.142),
            ((wx * 0.96, -0.18 + y_arch, 1.48), 0.068, 0.058),
        ], n_seg=14, closed_caps=True))

    # 5. Prominent Golden CRESCENT MOON HAIRCLIP perched proudly on left-front forelock wave (100% clear of ears & eyes!)
    _add_crescent_moon_clip(
        parts, "StarMane_MoonClip", m_moon_gold, m_moon_pearl,
        loc=(0.44, -2.02, 2.98), rot_deg=(-18.0, -28.0, 16.0), scale=1.50,
    )

    # 6. 14 Sparkling Golden-Pink & Aqua Konpeito Star Beads standing PROUDLY ON TOP of forelock bangs & wavy mane!
    konpeito_spots = [
        # Forelock bangs beads (Front & 3/4!)
        ((-0.24, -2.11, 2.95), 0.080, m_k_pink, (10, -14, 20)),
        ((-0.46, -2.02, 2.90), 0.074, m_k_gold, (-12, 18, -10)),
        ((0.18, -2.10, 2.97), 0.076, m_k_gold, (14, 12, 30)),
        ((0.64, -1.82, 2.84), 0.070, m_k_pink, (-10, -20, 45)),
        ((-0.64, -1.82, 2.84), 0.072, m_k_aqua, (16, 22, -25)),
        # Side celestial waves beads (pushed proudly outward so clearly visible from Side & 3/4!)
        ((-0.95, -1.32, 2.38), 0.080, m_k_pink, (12, 16, 10)),
        ((0.95, -1.32, 2.38), 0.080, m_k_gold, (-14, -12, 35)),
        ((-0.94, -0.98, 1.94), 0.078, m_k_gold, (20, -18, 15)),
        ((0.94, -0.98, 1.94), 0.078, m_k_pink, (-18, 24, -20)),
        # Back cascading wavy mane beads (pushed proudly outward along +Y so clearly visible from Back!)
        ((0.00, -0.34, 2.66), 0.084, m_k_gold, (8, 14, 0)),
        ((-0.30, -0.32, 2.30), 0.080, m_k_pink, (-16, 10, 25)),
        ((0.30, -0.32, 2.24), 0.080, m_k_aqua, (18, -12, -30)),
        ((-0.16, -0.14, 1.86), 0.078, m_k_gold, (-10, 22, 18)),
        ((0.24, -0.12, 1.80), 0.078, m_k_pink, (14, -16, 40)),
    ]
    for ki, (kloc, krad, kmat, krot) in enumerate(konpeito_spots):
        _add_konpeito_star(parts, f"StarMane_Konpeito_{ki}", kmat, kloc, radius=krad, rot_deg=krot)

    hair_obj = gmounts.join_objects(parts, "MountHair_StarlightMane")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_starlight_mane.glb"), "MountHairStarlightMane_AO", 512)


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
        f"[AUDIT] {os.path.basename(glb_path):36s} | {size_bytes:8,d} B | tris={total_tris:6,d} | "
        f"mats={len(mats):2d} occ={occ_tex:2d} bcTex={base_color_tex} nullMat={null_mat_prims} anims={anims:2d} | {bstr} -> {status}"
    )
    if expected_nodes:
        print(f"        nodes: { {k: nodes_map.get(k) for k in expected_nodes} }")
    return ok


def audit_all_exports():
    specs = [
        (os.path.join(CUSTOM_DIR, "boss_frost_wyrm.glb"), 0, ["BossBody", "BossCore", "BossCrownRing", "BossArmL", "BossArmR"], lambda n: n.startswith("FrostWyrm_"), "FrostWyrm_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_campfire_soup_pot.glb"), 0, None, lambda n: n.startswith("StewPot_"), "StewPot_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_starforge_anvil_crystal.glb"), 0, None, lambda n: n.startswith("StarCrystal_"), "StarCrystal_*"),
        (os.path.join(FEMALE_DIR, "SanFrostEmissary.glb"), 21, None, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(MALE_DIR, "HowlAnniversaryPrince.glb"), 21, None, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(CUSTOM_DIR, "hero_hair_aurora_braid_crown.glb"), 0, None, lambda n: n in ("Hero_Hair", "HairAcc_AuroraCrystal", "HairAcc_AuroraRibbon"), "Hero_Hair/HairAcc_Aurora*"),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_penguin_parka.glb"), 0, None, lambda n: n.startswith("PenguinParka_"), "PenguinParka_*"),
        (os.path.join(CUSTOM_DIR, "mount_hair_starlight_mane.glb"), 0, None, lambda n: n == "Hair" or n.startswith("StarMane_"), "Hair/StarMane_*"),
    ]
    all_ok = True
    print("\n================ ROUND 60 GLTF JSON AUDIT ================")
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
# SILENT CYCLES OPTIX PASS 2 VISUAL AUDIT CONTACT SHEETS (%TEMP%/r60_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.86, 0.91, 0.96)):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R60AuditWorld")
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

    add_area("KeyLight", (-4.5, -8.5, 6.8), (52, 0, -24), 2600.0, 6.5, (1.0, 0.97, 0.92))
    add_area("FillLight", (5.5, -6.2, 4.8), (60, 0, 38), 1350.0, 7.0, (0.86, 0.93, 1.0))
    add_area("RimLight", (0.0, 7.5, 5.5), (122, 0, 180), 1450.0, 6.0, (1.0, 0.92, 0.82))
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
    """Sheet 1: Boss Frost Wyrm (Front-3/4, Side-3/4, Back-3/4) + Campfire Soup Pot (Front-3/4 + High-3/4) + Starforge Crystal (Front-3/4 + Side-3/4)."""
    scene = _setup_studio_scene((0.20, 0.28, 0.40))  # Deep twilight alpine backdrop so luminous ice, aurora & gold shine!
    ped_mat = gcw.gmat("R60BossPed", (0.58, 0.68, 0.78), roughness=0.72)

    wyrm_glb = os.path.join(CUSTOM_DIR, "boss_frost_wyrm.glb")
    pot_glb = os.path.join(CUSTOM_DIR, "ghibli_campfire_soup_pot.glb")
    fire_glb = os.path.join(CUSTOM_DIR, "portable_healing_campfire.glb")
    crys_glb = os.path.join(CUSTOM_DIR, "ghibli_starforge_anvil_crystal.glb")

    # Top row: Frost Wyrm Boss from 3 angles (Front-3/4, Side-3/4, Back-3/4)
    for idx, (gx, yaw) in enumerate([(-4.5, -24.0), (0.0, -78.0), (4.5, 146.0)]):
        slot = bpy.data.objects.new(f"WyrmSlot_{idx}", None)
        slot.location = (gx, 0.0, 0.45)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(wyrm_glb, slot, scale=0.76)
        gcw.add_prim("cyl", f"WyrmPed_{idx}", ped_mat, loc=(gx, 0.0, 0.37), radius=1.75, depth=0.16, vertices=28)

    # Bottom-Left: Campfire Stew Cauldron (1: tilted high-3/4 w/ matching tilted base showing stew & grounded feet; 2: upright over portable_healing_campfire.glb!)
    pot1 = bpy.data.objects.new("PotSlot1", None)
    pot1.location = (-4.75, 0.0, -3.55)
    pot1.rotation_euler = (math.radians(20), 0.0, math.radians(-26))
    scene.collection.objects.link(pot1)
    _import_glb_under_parent(pot_glb, pot1, scale=2.15)
    ped1 = gcw.add_prim("cyl", "PotPed1", ped_mat, loc=(0.0, 0.0, -0.06), radius=1.55, depth=0.12, vertices=24)
    ped1.parent = pot1

    pot2 = bpy.data.objects.new("PotSlot2", None)
    pot2.location = (-1.35, 0.0, -3.55)
    pot2.rotation_euler = (0.0, 0.0, math.radians(38))
    scene.collection.objects.link(pot2)
    _import_glb_under_parent(pot_glb, pot2, scale=2.05)
    if os.path.exists(fire_glb):
        _import_glb_under_parent(fire_glb, pot2, scale=2.05 * 0.78)
    gcw.add_prim("cyl", "PotPed2", ped_mat, loc=(-1.35, 0.0, -3.61), radius=1.55, depth=0.12, vertices=24)

    # Bottom-Right: Starforge Anvil Crystal from 2 angles (Front-3/4 + Side-3/4)
    for ci, (cx, yaw) in enumerate([(2.15, -24.0), (5.05, 68.0)]):
        cslot = bpy.data.objects.new(f"CrysSlot_{ci}", None)
        cslot.location = (cx, 0.0, -2.15)
        cslot.rotation_euler = (math.radians(12), 0.0, math.radians(yaw))
        scene.collection.objects.link(cslot)
        _import_glb_under_parent(crys_glb, cslot, scale=2.15)

    cam_d = bpy.data.cameras.new("BossPropCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 14.2
    cam = bpy.data.objects.new("BossPropCam", cam_d)
    cam.location = Vector((0.0, -18.0, 0.45))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1280
    out_png = os.path.join(PREVIEW_DIR, "sheet1_boss_and_props.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND60] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_hero_outfits():
    """Sheet 2: SanFrostEmissary (Front | 3/4 | Back-3/4) & HowlAnniversaryPrince (Front | 3/4 | Back-3/4) in exact REST pose!"""
    scene = _setup_studio_scene((0.86, 0.91, 0.96))
    ped_mat = gcw.gmat("R60HeroPed", (0.74, 0.80, 0.86), roughness=0.74)

    san_glb = os.path.join(FEMALE_DIR, "SanFrostEmissary.glb")
    howl_glb = os.path.join(MALE_DIR, "HowlAnniversaryPrince.glb")

    slots = [
        (-1.45, 0.95, 0.0, san_glb),
        (0.00, 0.95, -30.0, san_glb),
        (1.45, 0.95, 148.0, san_glb),
        (-1.45, -1.05, 0.0, howl_glb),
        (0.00, -1.05, -30.0, howl_glb),
        (1.45, -1.05, 148.0, howl_glb),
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
    cam_d.ortho_scale = 5.15
    cam = bpy.data.objects.new("OutfitCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet2_hero_outfits.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND60] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_hero_hair_aurora():
    """Sheet 3: hero_hair_aurora_braid_crown.glb overlaid on BOTH Female (SanFrostEmissary) & Male (HowlAnniversaryPrince) heads at exact Z=1.125!
    Columns: Front (0) | 3/4 (-36) | Back (156) | 3/4 w/ Elven Crown."""
    scene = _setup_studio_scene((0.86, 0.90, 0.96))
    ped_mat = gcw.gmat("R60HairPed", (0.76, 0.82, 0.88), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "SanFrostEmissary.glb")
    male_glb = os.path.join(MALE_DIR, "HowlAnniversaryPrince.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_aurora_braid_crown.glb")
    crown_glb = os.path.join(CUSTOM_DIR, "acc_head_elven_crown.glb")

    col_xs = [-1.95, -0.65, 0.65, 1.95]
    col_specs = [(0.0, False), (-36.0, False), (156.0, False), (-28.0, True)]

    for r_idx, (gz, h_glb) in enumerate([(0.95, fem_glb), (-1.05, male_glb)]):
        for c_idx, (gx, (yaw, add_crown)) in enumerate(zip(col_xs, col_specs)):
            slot = bpy.data.objects.new(f"HairSlot_{r_idx}_{c_idx}", None)
            slot.location = (gx, 0.0, gz)
            slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
            scene.collection.objects.link(slot)
            _, h_objs = _import_glb_under_parent(h_glb, slot)
            _reset_armatures_to_rest(h_objs)
            _hide_nodes_by_substr(h_objs, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem"])
            # Exact head-bone origin attachment (Transform3D.IDENTITY at Z=1.125!)
            _import_glb_under_parent(hair_glb, slot, loc=(0.0, 0.0, HEAD_BONE_Z))
            if add_crown and os.path.exists(crown_glb):
                _import_glb_under_parent(crown_glb, slot, loc=(0.0, 0.006, HEAD_BONE_Z + 0.376), scale=1.0)
            gcw.add_prim("cyl", f"HairPed_{r_idx}_{c_idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.50, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("HairCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.45
    cam = bpy.data.objects.new("HairCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet3_hero_hair_aurora_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND60] Rendered Sheet 3 -> {out_png}")


def render_sheet_4_chicken_and_pony_fit():
    """Sheet 4:
    Top row:    chicken_outfit_penguin_parka.glb overlaid on chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!)
                Front | 3/4 | Side-Back | Back
    Bottom row: mount_hair_starlight_mane.glb overlaid on Horse_White.glb
                Front | 3/4 | Side | Back-3/4"""
    scene = _setup_studio_scene((0.86, 0.92, 0.94))
    ped_mat = gcw.gmat("R60PetPed", (0.72, 0.82, 0.72), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    parka_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_penguin_parka.glb")
    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    mane_glb = os.path.join(CUSTOM_DIR, "mount_hair_starlight_mane.glb")

    # Top row: Penguin Parka on chicken_royal.glb (scale=2.25 so chicken matches pony scale in unified 2x4 grid!)
    ch_xs = [-4.65, -1.55, 1.55, 4.65]
    ch_yaws = [0.0, -36.0, 128.0, 180.0]
    for idx, (gx, yaw) in enumerate(zip(ch_xs, ch_yaws)):
        slot = bpy.data.objects.new(f"ChickSlot_{idx}", None)
        slot.location = (gx, 0.0, 1.45)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot, scale=2.25)
        # Hide ONLY built-in gold crown — LEAVE RED 3-LOBE COMB VISIBLE to verify 0% comb poke-through!
        for ob in c_objs:
            if ob.type == "MESH" and ob.data:
                has_crown = any(m and "crown" in m.name.lower() for m in ob.data.materials)
                if has_crown:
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
        _import_glb_under_parent(parka_glb, slot, scale=2.25)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, 1.38), radius=1.22, depth=0.14, vertices=24)

    # Bottom row: Starlight Mane on Horse_White.glb (Front | 3/4 | Side | Back-3/4)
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
    cam_d.ortho_scale = 13.4
    cam = bpy.data.objects.new("PetCam", cam_d)
    cam.location = Vector((0.0, -16.0, 1.05))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1180
    out_png = os.path.join(PREVIEW_DIR, "sheet4_chicken_and_pony_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND60] Rendered Sheet 4 -> {out_png}")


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
            build_boss_frost_wyrm()
        if not only_flags or "--only-props" in only_flags:
            build_ghibli_campfire_soup_pot()
            build_ghibli_starforge_anvil_crystal()
        if not only_flags or "--only-heroes" in only_flags:
            build_san_frost_emissary_female()
            build_howl_anniversary_prince_male()
        if not only_flags or "--only-hair" in only_flags:
            build_hero_hair_aurora_braid_crown()
        if not only_flags or "--only-chicken" in only_flags:
            build_chicken_outfit_penguin_parka()
        if not only_flags or "--only-pony" in only_flags:
            build_mount_hair_starlight_mane()

    if "--no-preview" not in args:
        if not only_flags or "--only-boss" in only_flags or "--only-props" in only_flags:
            render_sheet_1_boss_and_props()
        if not only_flags or "--only-heroes" in only_flags:
            render_sheet_2_hero_outfits()
        if not only_flags or "--only-hair" in only_flags or "--only-heroes" in only_flags:
            render_sheet_3_hero_hair_aurora()
        if not only_flags or "--only-chicken" in only_flags or "--only-pony" in only_flags:
            render_sheet_4_chicken_and_pony_fit()

    ok = audit_all_exports()
    print(f"[ROUND60] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
