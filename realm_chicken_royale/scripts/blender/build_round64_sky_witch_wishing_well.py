# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
r"""
Round 64 Studio Ghibli Sky-Witch & Enchanted Wishing Garden Builder (Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (strictly ONLY creating this script & these 8 GLBs):
  1. assets/models/custom/ghibli_wishing_well_fountain.glb       — Enchanted Totoro Mossy Stone Wishing Well (~2.5m diam, 3.3m tall, WishingWell_*)
  2. assets/models/custom/ghibli_sky_glider_ring.glb             — Aerial Sky-Glider Golden Wind-Chime Boost Ring (4.4m open center, SkyRing_*)
  3. assets/models/heroes_female/KikiSkyStarWitch.glb            — 30th Female Outfit MILESTONE! (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330)
  4. assets/models/heroes_male/PazuSkyNavigator.glb              — 29th Male Outfit (21 HeroRig anims, Hero_* mats, HEAD_Z=1.330, cape=None)
  5. assets/models/custom/hero_hair_celestial_halfup_ribbon.glb — 20th Standalone Hero Hairstyle MILESTONE! (Hero_Hair + HairAcc_SkyRibbon/SkyStar)
  6. assets/models/custom/acc_head_starlight_witch_hat.glb       — 34th Hero Headgear (StarWitchHat_* untinted, calibrated to default head socket)
  7. assets/models/custom/chicken_outfit_cloud_sheep.glb         — 19th Plush Chicken Costume (CloudSheep_* untinted, 0% comb poke-through)
  8. assets/models/custom/mount_hair_cloud_puff_curls.glb        — 13th Pony Hairstyle (Hair + CloudMane_* untinted, 0% ear/eye clipping)

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_round64_sky_witch_wishing_well.py

Optional flags:
  --only-well | --only-ring | --only-heroes | --only-hair | --only-hat | --only-chicken | --only-pony
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r64_previews/.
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
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r64_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(FEMALE_DIR, exist_ok=True)
os.makedirs(MALE_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Pre-neck-drop head center used when building hero outfits (ch.build_chibi_armature drops by 0.055 -> 1.330)
HERO_PRE_HEAD_Z = 1.385
# Post-neck-drop head center & head bone Z used by standalone hero hairstyles & headgear audit
STANDALONE_HEAD_Z = 1.330
HEAD_BONE_Z = 1.125

# Exact skin_applier.gd default head socket matching acc_head_clockwork_tophat.glb in Round 62:
#   Female: Vector3(0.0, 0.340, -0.008) in Godot head space -> Blender (0.0, +0.008, 1.465), scale=0.96
#   Male:   Vector3(0.0, 0.360, -0.002) in Godot head space -> Blender (0.0, +0.002, 1.485), scale=1.00
WITCH_HAT_F_SOCKET_BL = (0.0, 0.008, 1.465)
WITCH_HAT_M_SOCKET_BL = (0.0, 0.002, 1.485)
WITCH_HAT_F_SCALE = 0.96
WITCH_HAT_M_SCALE = 1.00


# ===========================================================================
# Shared Material, Architecture & Ghibli Sculpting Helpers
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


def _add_blossom_5petal(parts, prefix, petal_mat, center_mat, loc, rot_deg=(0, 0, 0), radius=0.036, thick=0.010):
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


def _add_star_5pt(name, mat, loc, r_out=0.045, r_in=0.020, thick=0.014, rot_deg=(0, 0, 0)):
    """Crisp beveled chubby 5-point Ghibli star facing local -Y (or rotated via rot_deg)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)

    ring_f = []
    ring_b = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        rad = r_out if (k % 2 == 0) else r_in
        px = math.cos(ang) * rad
        pz = math.sin(ang) * rad
        ring_f.append(bm.verts.new((px, -thick * 0.38, pz)))
        ring_b.append(bm.verts.new((px, thick * 0.38, pz)))
    v_fc = bm.verts.new((0.0, -thick * 0.72, 0.0))
    v_bc = bm.verts.new((0.0, thick * 0.72, 0.0))
    for k in range(10):
        kn = (k + 1) % 10
        bm.faces.new((v_fc, ring_f[k], ring_f[kn]))
        bm.faces.new((v_bc, ring_b[kn], ring_b[k]))
        bm.faces.new((ring_f[k], ring_b[k], ring_b[kn], ring_f[kn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        v.co = ctr + rmat @ v.co
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_crescent_moon(name, mat, loc, r_out=0.042, thick=0.012, rot_deg=(0, 0, 0), tilt_z=24.0):
    """Sculpted crescent moon charm in local X-Z plane facing -Y, rotated by rot_deg."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    rmat = (Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
            @ Euler((0.0, math.radians(tilt_z), 0.0), "XYZ").to_matrix())
    ctr = Vector(loc)

    n_seg = 18
    rings = []
    for k in range(n_seg + 1):
        t = k / float(n_seg)
        ang = math.radians(-128.0 + 256.0 * t)
        w = r_out * 0.34 * math.sin(t * math.pi)
        r_mid = r_out * 0.78
        cx = math.cos(ang) * r_mid
        cz = math.sin(ang) * r_mid
        rad_n = Vector((math.cos(ang), 0.0, math.sin(ang)))
        fwd_n = Vector((0.0, 1.0, 0.0))
        ring = []
        for s in range(8):
            sa = s * math.tau / 8.0
            off = rad_n * (math.cos(sa) * max(0.002, w)) + fwd_n * (math.sin(sa) * max(0.002, thick * 0.55 * (0.3 + 0.7 * math.sin(t * math.pi))))
            ring.append(bm.verts.new(ctr + rmat @ (Vector((cx, 0.0, cz)) + off)))
        rings.append(ring)
    for k in range(n_seg):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(8):
            sn = (s + 1) % 8
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_mini_kodama(parts, name, ivory_mat, ink_mat, loc, scale=1.0, yaw_deg=0.0, head_tilt_deg=15.0):
    """Adorable smiling Studio Ghibli mini Kodama forest spirit facing -Y_bl (rotated by yaw_deg around Z)."""
    rmat = Euler((0.0, 0.0, math.radians(yaw_deg)), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale

    def pt(dx, dy, dz):
        return ctr + rmat @ Vector((dx * s, dy * s, dz * s))

    parts.extend([
        # Plump little seated pearl-white torso
        gcw.add_prim("sphere", f"{name}_Body", ivory_mat, loc=pt(0.0, 0.0, 0.108), rot_deg=(0, 0, yaw_deg), scale=(0.082 * s, 0.074 * s, 0.108 * s), segments=14, ring_count=10),
        # Cute little dangling / seated arms & knees
        gcw.add_prim("sphere", f"{name}_KneeL", ivory_mat, loc=pt(-0.044, -0.056, 0.042), scale=(0.036 * s, 0.042 * s, 0.038 * s), segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{name}_KneeR", ivory_mat, loc=pt(0.044, -0.056, 0.042), scale=(0.036 * s, 0.042 * s, 0.038 * s), segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{name}_ArmL", ivory_mat, loc=pt(-0.078, -0.022, 0.125), rot_deg=(12, -18, yaw_deg), scale=(0.028 * s, 0.028 * s, 0.054 * s), segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{name}_ArmR", ivory_mat, loc=pt(0.078, -0.022, 0.125), rot_deg=(12, 18, yaw_deg), scale=(0.028 * s, 0.028 * s, 0.054 * s), segments=10, ring_count=6),
        # Iconic curious tilted round Kodama head
        gcw.add_prim("sphere", f"{name}_Head", ivory_mat, loc=pt(0.008, 0.0, 0.278), rot_deg=(0.0, head_tilt_deg, yaw_deg), scale=(0.122 * s, 0.104 * s, 0.114 * s), segments=16, ring_count=10),
        # Cheerful round dark eyes + cute O-mouth / smile!
        gcw.add_prim("sphere", f"{name}_EyeL", ink_mat, loc=pt(-0.036, -0.098, 0.298), radius=0.020 * s, segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{name}_EyeR", ink_mat, loc=pt(0.046, -0.094, 0.284), radius=0.017 * s, segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{name}_MouthO", ink_mat, loc=pt(0.006, -0.101, 0.238), scale=(0.022 * s, 0.013 * s, 0.020 * s), segments=10, ring_count=6),
    ])


def _add_curved_japanese_roof(name, mat, x0, x1, y0, y1, z_eave, z_peak, ridge_axis="X", overhang_x=0.30, overhang_y=0.30, curve_sag=0.10, tip_lift=0.06, thick=0.09):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    xa, xb = x0 - overhang_x, x1 + overhang_x
    ya, yb = y0 - overhang_y, y1 + overhang_y
    xm, ym = (xa + xb) * 0.5, (ya + yb) * 0.5
    n_s = 7
    n_len = 8

    verts_top, verts_bot = [], []
    if ridge_axis == "X":
        for il in range(n_len + 1):
            vl = (il / float(n_len)) * 2.0 - 1.0
            px = xm + vl * ((xb - xa) * 0.5)
            end_lift = tip_lift * (abs(vl) ** 2.5)
            row_t, row_b = [], []
            for s in range(-n_s, n_s + 1):
                u = s / float(n_s)
                py = ym + u * ((yb - ya) * 0.5)
                au = abs(u)
                pz = z_peak - (z_peak - z_eave) * (au ** 1.08) - curve_sag * math.sin(au * math.pi) + end_lift * (0.4 + 0.6 * au)
                row_t.append(bm.verts.new((px, py, pz)))
                row_b.append(bm.verts.new((px, py, pz - thick)))
            verts_top.append(row_t)
            verts_bot.append(row_b)
    else:
        for il in range(n_len + 1):
            vl = (il / float(n_len)) * 2.0 - 1.0
            py = ym + vl * ((yb - ya) * 0.5)
            end_lift = tip_lift * (abs(vl) ** 2.5)
            row_t, row_b = [], []
            for s in range(-n_s, n_s + 1):
                u = s / float(n_s)
                px = xm + u * ((xb - xa) * 0.5)
                au = abs(u)
                pz = z_peak - (z_peak - z_eave) * (au ** 1.08) - curve_sag * math.sin(au * math.pi) + end_lift * (0.4 + 0.6 * au)
                row_t.append(bm.verts.new((px, py, pz)))
                row_b.append(bm.verts.new((px, py, pz - thick)))
            verts_top.append(row_t)
            verts_bot.append(row_b)

    n_p = 2 * n_s + 1
    for il in range(n_len):
        for ip in range(n_p - 1):
            bm.faces.new((verts_top[il][ip], verts_top[il][ip + 1], verts_top[il + 1][ip + 1], verts_top[il + 1][ip]))
            bm.faces.new((verts_bot[il + 1][ip], verts_bot[il + 1][ip + 1], verts_bot[il][ip + 1], verts_bot[il][ip]))
    for ip in range(n_p - 1):
        bm.faces.new((verts_bot[0][ip], verts_bot[0][ip + 1], verts_top[0][ip + 1], verts_top[0][ip]))
        bm.faces.new((verts_top[-1][ip], verts_top[-1][ip + 1], verts_bot[-1][ip + 1], verts_bot[-1][ip]))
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
    print(f"[ROUND64] Exported {out_folder}/{out_file} ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 1. assets/models/custom/ghibli_wishing_well_fountain.glb
#    Enchanted Totoro Mossy Stone Wishing Well (~2.5m diam, 3.3m tall)
#    Grounded cleanly at Blender Z=0 with mossy stone skirt Z=-0.35..0.0!
#    Materials: WishingWell_* ONLY!
# ===========================================================================
def build_ghibli_wishing_well_fountain():
    gcw.clear_scene()
    stone_skirt = _gmat("WishingWell_StoneSkirt", (0.52, 0.53, 0.47), roughness=0.86)
    cobble_lt = _gmat("WishingWell_CobbleLight", (0.68, 0.67, 0.60), roughness=0.84)
    cobble_mid = _gmat("WishingWell_CobbleMid", (0.54, 0.56, 0.49), roughness=0.84)
    mortar_dk = _gmat("WishingWell_MortarDark", (0.28, 0.31, 0.25), roughness=0.90)
    velvet_moss = _gmat("WishingWell_VelvetMoss", (0.31, 0.62, 0.25), roughness=0.78)
    blossom_pink = _gmat("WishingWell_BlossomPink", (0.99, 0.60, 0.77), roughness=0.42, coat=0.10)
    blossom_white = _gmat("WishingWell_BlossomWhite", (0.99, 0.97, 0.92), roughness=0.44, coat=0.08)
    warm_cedar = _gmat("WishingWell_WarmCedar", (0.66, 0.40, 0.20), roughness=0.58)
    cedar_shingle = _gmat("WishingWell_CedarShingle", (0.48, 0.28, 0.15), roughness=0.64)
    dark_timber = _gmat("WishingWell_DarkTimber", (0.29, 0.18, 0.11), roughness=0.62)
    wrought_iron = _gmat("WishingWell_WroughtIron", (0.20, 0.22, 0.26), roughness=0.34, metallic=0.68)
    hemp_rope = _gmat("WishingWell_HempRope", (0.85, 0.71, 0.45), roughness=0.76)
    water_glow = _gmat(
        "WishingWell_EnchantedWater", (0.16, 0.88, 0.86), roughness=0.10, coat=0.70,
        emission_srgb=(0.12, 0.88, 0.86), emission_strength=1.90,
    )
    water_ripple = _gmat(
        "WishingWell_WaterRipple", (0.76, 0.99, 0.98), roughness=0.10,
        emission_srgb=(0.66, 0.98, 0.96), emission_strength=1.90,
    )
    gold_coin = _gmat(
        "WishingWell_GoldCoin", (0.99, 0.82, 0.24), roughness=0.16, metallic=0.76, coat=0.24,
        emission_srgb=(0.98, 0.76, 0.16), emission_strength=0.75,
    )
    kodama_ivory = _gmat(
        "WishingWell_KodamaIvory", (0.97, 0.99, 0.95), roughness=0.36, coat=0.14,
        emission_srgb=(0.86, 0.99, 0.92), emission_strength=0.42,
    )
    kodama_ink = _gmat("WishingWell_KodamaInk", (0.08, 0.10, 0.10), roughness=0.26)
    lantern_glow = _gmat(
        "WishingWell_LanternGlow", (1.00, 0.84, 0.42), roughness=0.16,
        emission_srgb=(1.00, 0.78, 0.28), emission_strength=2.50,
    )

    parts = []
    rng = random.Random(6401)

    # 1. MOSSY STONE FOUNDATION SKIRT & CIRCULAR APRON (~2.50m diameter, Z = -0.35 .. +0.06!)
    parts.append(_add_arch_prim("cyl", "WW_SkirtCore", stone_skirt, loc=(0.0, 0.0, -0.155), radius=1.22, depth=0.39, vertices=24, bevel_w=0.022))
    parts.append(_add_arch_prim("cyl", "WW_ApronDeck", cobble_mid, loc=(0.0, 0.0, 0.028), radius=1.16, depth=0.065, vertices=24, bevel_w=0.016))
    # 14 Sculpted radial apron flagstones around perimeter (~2.50m outer diameter!)
    for fi in range(14):
        fa = fi * math.tau / 14.0
        fx = math.cos(fa) * 1.04
        fy = math.sin(fa) * 1.04
        parts.append(_add_arch_prim(
            "cube", f"WW_Flagstone_{fi}", cobble_lt if fi % 2 == 0 else cobble_mid,
            loc=(fx, fy, 0.032 + rng.uniform(-0.006, 0.006)),
            rot_deg=(0.0, 0.0, math.degrees(fa)),
            scale=(0.38, 0.44, 0.072), bevel_w=0.016,
        ))

    # 2. HAND-LAID COBBLESTONE WELL WALL (Z = 0.04 .. 0.94, r_in = 0.64m, r_out = 0.90m)
    # Dark mossy mortar core ring (hollow interior r=0.63..0.83 -> 100% open shaft revealing turquoise water & coins!)
    wall_prof = [
        (0.63, 0.04), (0.83, 0.04), (0.83, 0.93), (0.63, 0.93), (0.63, 0.04),
    ]
    wall_core = ch.build_lathe_shell("WW_MortarWallCore", mortar_dk, wall_prof, n_seg=32, cap_bot=False, cap_top=False)
    parts.append(wall_core)

    # 5 Staggered courses of sculpted hand-laid exterior cobblestones!
    n_courses = 5
    n_stones = 18
    for ci in range(n_courses):
        cz = 0.12 + ci * 0.165
        ang_off = (ci % 2) * (math.pi / n_stones)
        for si in range(n_stones):
            sa = ang_off + si * math.tau / n_stones
            # Leave slight clearance around timber support posts at sa ~ 0 / pi on top courses? No, timber posts stand OUTSIDE at X=+-0.92!
            sr = 0.835 + rng.uniform(-0.018, 0.022)
            sx = math.cos(sa) * sr
            sy = math.sin(sa) * sr
            st_mat = cobble_lt if (ci + si) % 3 == 0 else cobble_mid
            parts.append(_add_arch_prim(
                "cube", f"WW_Cobble_{ci}_{si}", st_mat,
                loc=(sx, sy, cz),
                rot_deg=(rng.uniform(-4, 4), rng.uniform(-4, 4), math.degrees(sa)),
                scale=(0.14, 0.275, 0.148), bevel_w=0.028,
            ))

    # Inner circular stone wall lining above water (Z = 0.72..0.92, r ~ 0.63m)
    for ci in range(2):
        cz = 0.76 + ci * 0.11
        for si in range(16):
            sa = si * math.tau / 16.0 + ci * 0.19
            parts.append(_add_arch_prim(
                "cube", f"WW_InnerCobble_{ci}_{si}", cobble_mid,
                loc=(math.cos(sa) * 0.625, math.sin(sa) * 0.625, cz),
                rot_deg=(0, 0, math.degrees(sa)),
                scale=(0.08, 0.23, 0.095), bevel_w=0.018,
            ))

    # Carved 16-segment bevelled stone coping rim cap (Z = 0.91 .. 1.03, r_in = 0.60m, r_out = 0.96m)
    for ri in range(16):
        ra = ri * math.tau / 16.0
        parts.append(_add_arch_prim(
            "cube", f"WW_RimBlock_{ri}", cobble_lt if ri % 2 == 0 else cobble_mid,
            loc=(math.cos(ra) * 0.785, math.sin(ra) * 0.785, 0.97),
            rot_deg=(0, 0, math.degrees(ra)),
            scale=(0.37, 0.315, 0.125), bevel_w=0.022,
        ))

    # 3. SHIMMERING GLOWING TURQUOISE ENCHANTED WATER + SPARKLING GOLD COINS!
    parts.append(_add_arch_prim("cyl", "WW_WaterDisc", water_glow, loc=(0.0, 0.0, 0.80), radius=0.63, depth=0.06, vertices=28))
    parts.append(_add_arch_prim("torus", "WW_WaterRippleA", water_ripple, loc=(0.04, -0.02, 0.832), major_radius=0.22, minor_radius=0.011, major_segments=24, minor_segments=6))
    parts.append(_add_arch_prim("torus", "WW_WaterRippleB", water_ripple, loc=(0.04, -0.02, 0.830), major_radius=0.42, minor_radius=0.010, major_segments=28, minor_segments=6))
    # 12 Sparkling Gold Wishing Coins shimmering on water + 4 lucky coins on rim!
    coin_spots = [
        (0.18, -0.24, 0.836, (10, -8, 12)), (-0.22, -0.18, 0.836, (-12, 6, 40)),
        (0.32, 0.10, 0.836, (8, 12, 85)), (-0.12, 0.30, 0.836, (-6, -14, 25)),
        (0.06, -0.36, 0.836, (14, 4, 60)), (-0.36, 0.08, 0.836, (-10, 10, 110)),
        (0.24, 0.28, 0.836, (6, -12, 50)), (-0.28, -0.30, 0.836, (-8, -8, 95)),
        (0.02, 0.16, 0.836, (12, 10, 32)), (0.42, -0.08, 0.836, (-6, 12, 74)),
        (-0.08, -0.06, 0.836, (8, -6, 14)), (0.14, 0.40, 0.836, (-10, 8, 45)),
        # 4 Coins stacked on the front-right stone well rim!
        (0.48, -0.62, 1.038, (0, 0, 12)), (0.50, -0.61, 1.052, (4, -6, 44)),
        (0.41, -0.66, 1.038, (0, 0, 82)), (0.04, -0.78, 1.038, (0, 0, 22)),
    ]
    for ci, (cx, cy, cz, crot) in enumerate(coin_spots):
        parts.append(_add_arch_prim("cyl", f"WW_GoldCoin_{ci}", gold_coin, loc=(cx, cy, cz), rot_deg=crot, radius=0.044, depth=0.015, vertices=14))

    # 4. LUSH VELVET MOSS DRAPING WELL WALL, RIM & BASE + TINY PINK-WHITE BLOSSOMS!
    moss_clusters = [
        # Base apron moss clumps
        (-0.92, -0.46, 0.06, (0.24, 0.20, 0.08)), (-0.78, -0.64, 0.06, (0.20, 0.18, 0.07)),
        (0.88, -0.50, 0.06, (0.24, 0.18, 0.08)), (0.72, 0.68, 0.06, (0.22, 0.20, 0.08)),
        (-0.84, 0.62, 0.06, (0.24, 0.20, 0.08)), (0.18, -0.96, 0.055, (0.26, 0.18, 0.07)),
        # Mid cobblestone moss tufts
        (-0.68, -0.56, 0.56, (0.16, 0.15, 0.09)), (0.64, -0.60, 0.48, (0.16, 0.15, 0.09)),
        (-0.76, 0.44, 0.64, (0.17, 0.14, 0.10)), (0.72, 0.48, 0.54, (0.16, 0.14, 0.09)),
        (0.06, -0.88, 0.42, (0.18, 0.12, 0.09)),
        # Coping rim draped moss mats (hugging stone rim naturally!)
        (-0.34, -0.74, 1.035, (0.20, 0.14, 0.048)), (-0.18, -0.79, 1.035, (0.16, 0.12, 0.044)),
        (0.32, -0.74, 1.035, (0.18, 0.14, 0.046)), (0.74, -0.34, 1.035, (0.15, 0.18, 0.046)),
        (-0.74, 0.36, 1.035, (0.15, 0.18, 0.046)), (0.22, 0.78, 1.035, (0.20, 0.14, 0.048)),
    ]
    for mi, (mx, my, mz, msc) in enumerate(moss_clusters):
        parts.append(_add_soft_puff(f"WW_Moss_{mi}", velvet_moss, (mx, my, mz), scale=msc, seed=6420 + mi, wob=0.22, subdivisions=2, flatten_bot=0.35))

    # Tiny sculpted 5-petal pink & white blossoms nestled on moss mats around well & roof eaves!
    blossom_spots = [
        (-0.36, -0.78, 1.072, (28, 0, 12), True, 0.046),
        (-0.26, -0.82, 1.062, (36, 0, -18), False, 0.040),
        (0.30, -0.78, 1.072, (26, 0, -14), True, 0.044),
        (0.38, -0.72, 1.062, (34, 0, 22), False, 0.038),
        (-0.74, -0.58, 0.62, (62, 0, 42), True, 0.048),
        (-0.64, -0.64, 0.56, (68, 0, 24), False, 0.042),
        (0.66, -0.64, 0.53, (64, 0, -32), True, 0.046),
        (0.08, -0.92, 0.46, (68, 0, 6), False, 0.045),
        (-0.92, -0.44, 0.13, (22, 0, 24), True, 0.050),
        (-0.80, -0.58, 0.12, (28, 0, -8), False, 0.044),
        (0.88, -0.48, 0.13, (24, 0, -28), True, 0.050),
        (0.20, -0.98, 0.12, (20, 0, 10), False, 0.046),
        (-0.76, 0.46, 0.68, (64, 0, 138), True, 0.046),
        (0.74, 0.50, 0.58, (64, 0, -134), False, 0.046),
        (0.24, 0.82, 1.068, (28, 0, 168), True, 0.046),
    ]
    for bi, (bx, by, bz, brot, is_pk, brad) in enumerate(blossom_spots):
        pmat = blossom_pink if is_pk else blossom_white
        _add_blossom_5petal(parts, f"WW_Blossom_{bi}", pmat, gold_coin, (bx, by, bz), rot_deg=brot, radius=brad * 1.24, thick=brad * 0.32)

    # 5. TWIN TIMBER SUPPORT POSTS, CURVED CEDAR-SHINGLE GABLED ROOF (Z=3.30m!)
    for sgn in (-1.0, 1.0):
        px = sgn * 0.94
        # Stone plinth collar anchoring timber post at base
        parts.append(_add_arch_prim("cyl", f"WW_PostPlinth_{int(sgn)}", stone_skirt, loc=(px, 0.0, 0.18), radius=0.145, depth=0.28, vertices=12, bevel_w=0.015))
        # Sturdy warm cedar support post rising cleanly from stone plinth to roof tie-beam
        parts.append(_add_box(f"WW_Post_{int(sgn)}", warm_cedar, px - 0.075, px + 0.075, -0.075, 0.075, 0.26, 2.38, bevel_w=0.012))
        parts.append(_add_box(f"WW_PostCap_{int(sgn)}", dark_timber, px - 0.095, px + 0.095, -0.105, 0.105, 2.24, 2.38, bevel_w=0.010))
        # Diagonal carved timber knee braces & front/back eave brackets
        parts.append(_add_strut(f"WW_KneeBrace_{int(sgn)}", dark_timber, (px, 0.0, 1.82), (px - sgn * 0.34, 0.0, 2.22), radius=0.048, vertices=8))
        parts.append(_add_strut(f"WW_EaveStrutF_{int(sgn)}", dark_timber, (px, -0.05, 1.98), (px, -0.48, 2.28), radius=0.038, vertices=8))
        parts.append(_add_strut(f"WW_EaveStrutB_{int(sgn)}", dark_timber, (px, 0.05, 1.98), (px, 0.48, 2.28), radius=0.038, vertices=8))

    # Horizontal upper crossbeam (tie beam) & longitudinal roof purlins
    parts.append(_add_box("WW_TieBeam", warm_cedar, -1.08, 1.08, -0.085, 0.085, 2.20, 2.36, bevel_w=0.012))
    parts.append(_add_box("WW_GableL", warm_cedar, -1.06, -0.94, -0.84, 0.84, 2.22, 2.34, bevel_w=0.010))
    parts.append(_add_box("WW_GableR", warm_cedar, 0.94, 1.06, -0.84, 0.84, 2.22, 2.34, bevel_w=0.010))
    parts.append(_add_gable_triangle_wall("WW_GableWallL", warm_cedar, -1.02, -0.92, -0.80, 0.80, 2.32, 3.00, ridge_axis="X"))
    parts.append(_add_gable_triangle_wall("WW_GableWallR", warm_cedar, 0.92, 1.02, -0.80, 0.80, 2.32, 3.00, ridge_axis="X"))

    # Curved Cedar-Shingle Gabled Roof (X=[-1.26..+1.26], Y=[-1.16..+1.16], eave Z=2.22, peak Z=3.04)
    parts.append(_add_curved_japanese_roof(
        "WW_RoofBase", dark_timber,
        -0.96, 0.96, -0.86, 0.86,
        z_eave=2.22, z_peak=3.02,
        ridge_axis="X", overhang_x=0.30, overhang_y=0.30,
        curve_sag=0.10, tip_lift=0.055, thick=0.085,
    ))
    # 5 Overlapping Tiered Cedar Shingle Courses on BOTH Front & Back slopes!
    for tier_i in range(5):
        u_lo = tier_i / 5.0
        u_hi = (tier_i + 1) / 5.0
        u_mid = (u_lo + u_hi) * 0.5
        z_lo = 3.03 - (3.03 - 2.24) * (u_hi ** 1.08) - 0.10 * math.sin(u_hi * math.pi)
        z_hi = 3.03 - (3.03 - 2.24) * (u_lo ** 1.08) - 0.10 * math.sin(u_lo * math.pi)
        y_lo = u_lo * 1.16
        y_hi = u_hi * 1.16
        slope_len = math.hypot(y_hi - y_lo, z_hi - z_lo) + 0.04
        slope_ang = math.degrees(math.atan2(z_hi - z_lo, y_hi - y_lo))
        n_sh = 11
        for sh_i in range(n_sh):
            sx = -1.14 + sh_i * (2.28 / float(n_sh - 1))
            if (tier_i + sh_i) % 2 == 1:
                sx += 0.03
            sh_mat = cedar_shingle if (tier_i + sh_i) % 3 != 0 else warm_cedar
            for ysgn in (-1.0, 1.0):
                ym_s = ysgn * ((y_lo + y_hi) * 0.5)
                zm_s = (z_lo + z_hi) * 0.5 + 0.025
                rx = slope_ang if ysgn < 0 else -slope_ang
                parts.append(_add_arch_prim(
                    "cube", f"WW_Shingle_{tier_i}_{sh_i}_{int(ysgn)}", sh_mat,
                    loc=(sx, ym_s, zm_s), rot_deg=(rx, 0.0, 0.0),
                    scale=(0.20, slope_len, 0.034), bevel_w=0.008,
                ))
    # Moss tufts resting softly on the weathered cedar shingles!
    for rmi, (rmx, rmy, rmz) in enumerate([(-0.66, -0.58, 2.58), (-0.52, -0.68, 2.50), (0.58, 0.46, 2.68)]):
        parts.append(_add_soft_puff(f"WW_RoofMoss_{rmi}", velvet_moss, (rmx, rmy, rmz), scale=(0.16, 0.14, 0.042), seed=6440 + rmi, wob=0.20, flatten_bot=0.30))

    # Carved Cedar Ridge Beam & Turned Gold-Timber Finial Orb reaching exact 3.30m height!
    parts.append(_add_box("WW_RidgeBeam", dark_timber, -1.30, 1.30, -0.075, 0.075, 2.98, 3.12, bevel_w=0.018))
    parts.append(_add_arch_prim("cyl", "WW_FinialBase", warm_cedar, loc=(0.0, 0.0, 3.14), radius=0.075, depth=0.05, vertices=16))
    parts.append(_add_arch_prim("sphere", "WW_FinialOrb", gold_coin, loc=(0.0, 0.0, 3.21), scale=(0.068, 0.068, 0.078), segments=14, ring_count=10))
    parts.append(_add_arch_prim("cone", "WW_FinialSpire", gold_coin, loc=(0.0, 0.0, 3.285), radius1=0.034, radius2=0.004, depth=0.065, vertices=12))

    # Cute Glowing Paper Wishing Lantern hanging from the front-right eave (+X, -Y)
    lx_lan, ly_lan, lz_lan = 1.06, -0.84, 1.94
    parts.extend([
        _add_strut("WW_LanternCord", wrought_iron, (lx_lan, ly_lan, 2.24), (lx_lan, ly_lan, 2.06), radius=0.010, vertices=6),
        _add_arch_prim("cyl", "WW_LanternCapHi", dark_timber, loc=(lx_lan, ly_lan, 2.05), radius=0.062, depth=0.025, vertices=14),
        _add_arch_prim("sphere", "WW_LanternBody", lantern_glow, loc=(lx_lan, ly_lan, lz_lan), scale=(0.092, 0.092, 0.112), segments=14, ring_count=10),
        _add_arch_prim("cyl", "WW_LanternCapLo", dark_timber, loc=(lx_lan, ly_lan, 1.83), radius=0.056, depth=0.024, vertices=14),
    ])

    # 6. WROUGHT-IRON CRANK, WINDLASS ROLLER, HEMP ROPE & HANGING WOODEN BUCKET!
    wz = 1.86
    parts.append(_add_arch_prim("cyl", "WW_WindlassAxle", wrought_iron, loc=(0.0, 0.0, wz), rot_deg=(0, 90, 0), radius=0.036, depth=1.92, vertices=12))
    parts.append(_add_arch_prim("cyl", "WW_WindlassDrum", warm_cedar, loc=(0.0, 0.0, wz), rot_deg=(0, 90, 0), radius=0.105, depth=0.66, vertices=18, bevel_w=0.010))
    for bsgn in (-1.0, 1.0):
        parts.append(_add_arch_prim("torus", f"WW_DrumIronBand_{int(bsgn)}", wrought_iron, loc=(bsgn * 0.28, 0.0, wz), rot_deg=(0, 90, 0), major_radius=0.108, minor_radius=0.014, major_segments=18, minor_segments=6))
        parts.append(_add_arch_prim("torus", f"WW_PostBearing_{int(bsgn)}", wrought_iron, loc=(bsgn * 0.86, 0.0, wz), rot_deg=(0, 90, 0), major_radius=0.056, minor_radius=0.016, major_segments=14, minor_segments=6))

    # Forged Wrought-Iron S-Crank Handle on Right Post (+X)
    cx_cr = 1.04
    parts.extend([
        _add_strut("WW_CrankShaftOut", wrought_iron, (0.94, 0.0, wz), (cx_cr, 0.0, wz), radius=0.024, vertices=10),
        _add_strut("WW_CrankArm", wrought_iron, (cx_cr, 0.0, wz), (cx_cr + 0.02, -0.14, wz - 0.19), radius=0.022, vertices=10),
        _add_arch_prim("cyl", "WW_CrankWoodGrip", warm_cedar, loc=(cx_cr + 0.12, -0.14, wz - 0.19), rot_deg=(0, 90, 0), radius=0.028, depth=0.20, vertices=12, bevel_w=0.008),
        _add_arch_prim("sphere", "WW_CrankKnob", wrought_iron, loc=(cx_cr + 0.22, -0.14, wz - 0.19), radius=0.032, segments=10, ring_count=6),
    ])

    # Coiled Hemp Rope around Windlass + Vertical Drop Rope to Wooden Wishing Bucket (offset slightly +X so turquoise water & coins shine cleanly!)
    for ri in range(8):
        rx = -0.10 + ri * 0.044
        parts.append(_add_arch_prim("torus", f"WW_RopeCoil_{ri}", hemp_rope, loc=(rx, 0.0, wz), rot_deg=(0, 90, 0), major_radius=0.118, minor_radius=0.021, major_segments=18, minor_segments=6))
    bk_x = 0.16
    parts.append(_add_strut("WW_RopeDrop", hemp_rope, (bk_x, -0.02, wz - 0.06), (bk_x, -0.02, 1.46), radius=0.020, vertices=10))
    parts.append(_add_arch_prim("sphere", "WW_RopeBailKnot", hemp_rope, loc=(bk_x, -0.02, 1.46), radius=0.034, segments=10, ring_count=6))

    # Charming Iron-Banded Wooden Wishing Bucket suspended cleanly at Z = 1.10 .. 1.38 (leaving shimmering water visible!)
    bk_z = 1.10
    bk_prof = [
        (0.01, bk_z),
        (0.145, bk_z + 0.006),
        (0.175, bk_z + 0.250),
        (0.155, bk_z + 0.250),
        (0.130, bk_z + 0.032),
        (0.01, bk_z + 0.032),
    ]
    bk_mesh = ch.build_lathe_shell("WW_WoodenBucket", dark_timber, bk_prof, n_seg=18, cap_bot=True, cap_top=False)
    for v in bk_mesh.data.vertices:
        v.co.x += bk_x
    bk_mesh.data.update()
    parts.append(bk_mesh)
    parts.append(_add_arch_prim("torus", "WW_BucketHoopLo", wrought_iron, loc=(bk_x, 0.0, bk_z + 0.06), major_radius=0.155, minor_radius=0.012, major_segments=20, minor_segments=6))
    parts.append(_add_arch_prim("torus", "WW_BucketHoopHi", wrought_iron, loc=(bk_x, 0.0, bk_z + 0.21), major_radius=0.172, minor_radius=0.012, major_segments=20, minor_segments=6))
    # Water & gold coin inside the wishing bucket + arched iron bail handle
    parts.append(_add_arch_prim("cyl", "WW_BucketWater", water_glow, loc=(bk_x, 0.0, bk_z + 0.19), radius=0.152, depth=0.022, vertices=16))
    parts.append(_add_arch_prim("cyl", "WW_BucketCoin", gold_coin, loc=(bk_x + 0.03, -0.02, bk_z + 0.205), rot_deg=(12, -8, 22), radius=0.032, depth=0.010, vertices=12))
    bail_pts = [
        (bk_x - 0.175, 0.0, bk_z + 0.22),
        (bk_x - 0.145, -0.01, bk_z + 0.31),
        (bk_x, -0.02, bk_z + 0.36),
        (bk_x + 0.145, -0.01, bk_z + 0.31),
        (bk_x + 0.175, 0.0, bk_z + 0.22),
    ]
    parts.append(ch.build_loft_tube("WW_BucketBail", wrought_iron, bail_pts, [0.012] * len(bail_pts), n_seg=8))

    # 7. ADORABLE TINY PEARL-WHITE KODAMA FOREST SPIRIT perched happily on the front-left well rim!
    _add_mini_kodama(
        parts, "WW_KodamaRim", kodama_ivory, kodama_ink,
        loc=(-0.54, -0.56, 1.032), scale=0.86, yaw_deg=32.0, head_tilt_deg=16.0,
    )
    # Second tiny curious Kodama sitting softly in the moss on the stone apron at front-right!
    _add_mini_kodama(
        parts, "WW_KodamaBase", kodama_ivory, kodama_ink,
        loc=(0.76, -0.74, 0.058), scale=0.72, yaw_deg=-26.0, head_tilt_deg=-14.0,
    )

    joined = _join_with_pivot(parts, "GhibliWishingWellFountain", pivot=(0.0, 0.0, 0.0))
    gcw.export_static_glb(
        [joined], "ghibli_wishing_well_fountain.glb", "GhibliWishingWellFountain_AO", 1024, 0.55,
        mul_ao=False, join_all=False, skip_mat_keywords=("water", "ripple", "coin", "kodama", "glow"),
    )


# ===========================================================================
# 2. assets/models/custom/ghibli_sky_glider_ring.glb
#    Aerial Sky-Glider Golden Wind-Chime Boost Ring
#    Centered around origin (0, 0, 0) in Blender X-Z plane -> Godot X-Y plane
#    facing +Z/-Z so heroes fly cleanly through its wide open 4.4m inner diameter!
#    Materials: SkyRing_* ONLY!
# ===========================================================================
def build_ghibli_sky_glider_ring():
    gcw.clear_scene()
    gold = _gmat("SkyRing_LaputaGold", (0.96, 0.77, 0.24), roughness=0.22, metallic=0.76, coat=0.22)
    gold_hi = _gmat("SkyRing_GoldFiligree", (0.99, 0.89, 0.44), roughness=0.16, metallic=0.82, coat=0.26)
    bronze = _gmat("SkyRing_BronzeFrame", (0.58, 0.41, 0.18), roughness=0.34, metallic=0.62)
    crystal = _gmat(
        "SkyRing_TurquoiseCrystal", (0.06, 0.78, 0.88), roughness=0.10, coat=0.60,
        emission_srgb=(0.05, 0.76, 0.88), emission_strength=1.75,
    )
    rune_glow = _gmat(
        "SkyRing_EmeraldRuneGlow", (0.12, 0.94, 0.48), roughness=0.10, coat=0.50,
        emission_srgb=(0.10, 0.92, 0.44), emission_strength=2.70,
    )
    feather = _gmat("SkyRing_FeatherIvory", (0.98, 0.95, 0.86), roughness=0.40, coat=0.16)
    rib_pink = _gmat(
        "SkyRing_PastelRibbonPink", (0.99, 0.64, 0.78), roughness=0.50, double_sided=True,
        emission_srgb=(0.98, 0.56, 0.74), emission_strength=0.28,
    )
    rib_mint = _gmat(
        "SkyRing_PastelRibbonMint", (0.54, 0.96, 0.88), roughness=0.50, double_sided=True,
        emission_srgb=(0.44, 0.92, 0.84), emission_strength=0.28,
    )

    parts = []
    # Ring lies in X-Z plane (Y_bl = 0). Inner hole radius = 2.20m (4.4m inner diameter!), outer ring = 2.65m!
    r_mid = 2.43

    # 1. ORNATE LAPUTA-GOLD & TURQUOISE-CRYSTAL CIRCULAR RING (inner r = 2.20m, outer r = 2.65m)
    # Inner gold bevelled flight collar (r_maj = 2.255, minor = 0.055 -> inner boundary at 2.200m!)
    parts.append(_add_arch_prim("torus", "SR_InnerGoldCollar", gold, loc=(0, 0, 0), rot_deg=(90, 0, 0), major_radius=2.26, minor_radius=0.055, major_segments=64, minor_segments=12))
    # Outer ornate Laputa-gold & bronze rim chassis (r_maj = 2.58, minor = 0.072 -> outer rim 2.652m)
    parts.append(_add_arch_prim("torus", "SR_OuterGoldRim", gold, loc=(0, 0, 0), rot_deg=(90, 0, 0), major_radius=2.58, minor_radius=0.072, major_segments=64, minor_segments=12))
    # Central bronze structural spine web connecting inner & outer gold rings cleanly at Y=0
    parts.append(_add_arch_prim("torus", "SR_CenterBronzeCore", bronze, loc=(0, 0, 0), rot_deg=(90, 0, 0), scale=(1.0, 1.0, 0.55), major_radius=2.42, minor_radius=0.14, major_segments=64, minor_segments=10))
    # Luminous Turquoise-Crystal Ring Inlays along BOTH front (-Y) and back (+Y) ring faces!
    for ysgn in (-1.0, 1.0):
        parts.append(_add_arch_prim(
            "torus", f"SR_TurquoiseArc_{int(ysgn)}", crystal,
            loc=(0, ysgn * 0.068, 0), rot_deg=(90, 0, 0),
            scale=(1.0, 1.0, 0.48), major_radius=2.42, minor_radius=0.068, major_segments=64, minor_segments=10,
        ))
    # 24 Delicate Laputa Golden Stud Beads around outer & inner rim edges
    for bi in range(24):
        ba = bi * math.tau / 24.0
        parts.append(_add_arch_prim(
            "sphere", f"SR_RimStud_{bi}", gold_hi,
            loc=(math.sin(ba) * 2.645, 0.0, math.cos(ba) * 2.645),
            radius=0.036, segments=10, ring_count=6,
        ))

    # 2. 4 SYMMETRICAL CARVED WING-FEATHER WIND VANES AT N / S / E / W (0, 90, 180, 270 deg -> strictly OUTSIDE r >= 2.55m!)
    for vi, deg_v in enumerate([0.0, 90.0, 180.0, 270.0]):
        ar = math.radians(deg_v)
        rad_dir = Vector((math.sin(ar), 0.0, math.cos(ar)))
        tang_dir = Vector((math.cos(ar), 0.0, -math.sin(ar)))
        hub_p = rad_dir * 2.62

        # Ornate Laputa-gold mounting bracket & turquoise gem clasp on outer rim
        parts.append(_add_arch_prim("sphere", f"SR_VaneHub_{vi}", gold, loc=hub_p, radius=0.145, segments=14, ring_count=10))
        parts.append(_add_arch_prim("sphere", f"SR_VaneGemF_{vi}", crystal, loc=hub_p + Vector((0, -0.11, 0)), radius=0.072, segments=12, ring_count=8))
        parts.append(_add_arch_prim("sphere", f"SR_VaneGemB_{vi}", crystal, loc=hub_p + Vector((0, 0.11, 0)), radius=0.072, segments=12, ring_count=8))

        # 7 Fanned Symmetrical Carved Wing-Feathers sweeping cleanly OUTWARD from the rim (r = 2.64 .. 3.64m!)
        for fi, (ang_off, flen, fwid, fmat) in enumerate([
            (-45.0, 0.52, 0.070, feather),
            (-30.0, 0.68, 0.084, feather),
            (-15.0, 0.84, 0.096, feather),
            (0.0,   0.98, 0.112, gold_hi),
            (15.0,  0.84, 0.096, feather),
            (30.0,  0.68, 0.084, feather),
            (45.0,  0.52, 0.070, feather),
        ]):
            fa = math.radians(deg_v + ang_off)
            f_dir = Vector((math.sin(fa), 0.0, math.cos(fa)))
            f_p0 = hub_p + f_dir * 0.08
            f_p1 = hub_p + f_dir * (0.08 + flen * 0.52) + tang_dir * (0.02 * (1 if ang_off >= 0 else -1))
            f_p2 = hub_p + f_dir * (0.08 + flen)
            q_f = f_dir.to_track_quat("Z", "Y").to_euler()
            # Sculpted tapered carved feather blade
            parts.append(ch.build_loft_tube(
                f"SR_WingFeather_{vi}_{fi}", fmat,
                [f_p0, f_p1, f_p2],
                [fwid * 0.62, fwid, fwid * 0.18], n_seg=10, aspect_y=0.35,
            ))
            # Gold midrib quill on ivory feathers
            if fmat is feather:
                parts.append(_add_strut(f"SR_FeatherQuill_{vi}_{fi}", gold, f_p0, f_p1.lerp(f_p2, 0.75), radius=0.015, r_top=0.006, vertices=6))

    # 3. 4 GLOWING EMERALD-GOLD WIND RUNES AT DIAGONAL QUADRANTS (45, 135, 225, 315 deg, r = 2.43m -> strictly >= 2.22m!)
    for ri, rdeg in enumerate([45.0, 135.0, 225.0, 315.0]):
        ar = math.radians(rdeg)
        rad_dir = Vector((math.sin(ar), 0.0, math.cos(ar)))
        tang_dir = Vector((math.cos(ar), 0.0, -math.sin(ar)))
        rc = rad_dir * r_mid

        # Ornate octagonal Laputa-gold rune plaque casing
        parts.append(_add_arch_prim(
            "cyl", f"SR_RuneCasing_{ri}", gold,
            loc=rc, rot_deg=(90.0, rdeg, 0.0), radius=0.205, depth=0.185, vertices=8, bevel_w=0.014,
        ))
        parts.append(_add_arch_prim(
            "torus", f"SR_RuneBezelF_{ri}", gold_hi,
            loc=rc + Vector((0, -0.095, 0)), rot_deg=(90.0, 0, 0), major_radius=0.185, minor_radius=0.018, major_segments=16, minor_segments=6,
        ))
        parts.append(_add_arch_prim(
            "torus", f"SR_RuneBezelB_{ri}", gold_hi,
            loc=rc + Vector((0, 0.095, 0)), rot_deg=(90.0, 0, 0), major_radius=0.185, minor_radius=0.018, major_segments=16, minor_segments=6,
        ))
        # Glowing Emerald Wind-Swirl Rune Glyph on BOTH front (-Y) and back (+Y) plaque faces!
        for ysgn in (-1.0, 1.0):
            rf = rc + Vector((0.0, ysgn * 0.102, 0.0))
            parts.append(_add_arch_prim("sphere", f"SR_RuneCore_{ri}_{int(ysgn)}", rune_glow, loc=rf, scale=(0.056, 0.016, 0.056), segments=12, ring_count=8))
            parts.append(_add_arch_prim("torus", f"SR_RuneRing_{ri}_{int(ysgn)}", rune_glow, loc=rf, rot_deg=(90, 0, 0), major_radius=0.118, minor_radius=0.016, major_segments=18, minor_segments=6))
            # 3 Radial glowing emerald wind-chevron arms inside rune ring
            for arm_i in range(3):
                aa = math.radians(rdeg + arm_i * 120.0)
                a_dir = Vector((math.sin(aa), 0.0, math.cos(aa)))
                parts.append(_add_strut(f"SR_RuneArm_{ri}_{int(ysgn)}_{arm_i}", rune_glow, rf + a_dir * 0.035, rf + a_dir * 0.118, radius=0.015, vertices=6))

    # 4. DELICATE PASTEL STREAMING WIND RIBBONS & TINY GOLDEN WIND-CHIMES AROUND OUTER RIM (r >= 2.66m!)
    for q_idx, base_deg in enumerate([22.0, 68.0, 112.0, 158.0, 202.0, 248.0, 292.0, 338.0]):
        rmat = rib_pink if q_idx % 2 == 0 else rib_mint
        ar = math.radians(base_deg)
        rad_dir = Vector((math.sin(ar), 0.0, math.cos(ar)))
        tang_dir = Vector((math.cos(ar), 0.0, -math.sin(ar)))
        anchor = rad_dir * 2.66
        # Golden ribbon eyelet clasp on outer rim
        parts.append(_add_arch_prim("torus", f"SR_RibbonRing_{q_idx}", gold_hi, loc=anchor, rot_deg=(0, base_deg, 0), major_radius=0.048, minor_radius=0.014, major_segments=14, minor_segments=6))

        # Sculpted flowing sinusoidal pastel wind ribbon spiraling gracefully around outer rim (r = 2.68 .. 3.16m, trailing slightly in +-Y!)
        rib_mesh = bpy.data.meshes.new(f"SR_WindRibbon_{q_idx}_Mesh")
        rib_obj = bpy.data.objects.new(f"SR_WindRibbon_{q_idx}", rib_mesh)
        gcw.link_obj(rib_obj)
        bm = bmesh.new()
        n_steps = 16
        rows = []
        y_flow_sgn = 1.0 if q_idx % 2 == 0 else -1.0
        for k in range(n_steps + 1):
            t = k / float(n_steps)
            ang_k = math.radians(base_deg + t * 28.0)
            rk = 2.68 + 0.36 * t + 0.08 * math.sin(t * math.pi * 2.0)
            yk = y_flow_sgn * (0.28 * t + 0.10 * math.sin(t * math.pi * 2.5))
            w_k = 0.090 * (1.0 - 0.58 * (t ** 1.4))
            c_pt = Vector((math.sin(ang_k) * rk, yk, math.cos(ang_k) * rk))
            r_out_v = Vector((math.sin(ang_k), 0.0, math.cos(ang_k)))
            v0 = bm.verts.new(c_pt - r_out_v * w_k * 0.45)
            v1 = bm.verts.new(c_pt + r_out_v * w_k * 0.55)
            rows.append((v0, v1))
        for k in range(n_steps):
            bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(rib_mesh)
        bm.free()
        rib_obj.data.materials.append(rmat)
        sol = rib_obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = 0.012
        sol.offset = 0.0
        _apply_mods(rib_obj)
        gcw.set_smooth(rib_obj)
        parts.append(rib_obj)

        # Tiny golden wind-chime bell + turquoise crystal pendant on alternating outer clasps (strictly r >= 2.72m!)
        if q_idx % 2 == 1:
            chime_p = rad_dir * 2.80
            parts.extend([
                _add_strut(f"SR_ChimeCord_{q_idx}", gold_hi, anchor, chime_p, radius=0.010, vertices=6),
                _add_arch_prim("cone", f"SR_ChimeBell_{q_idx}", gold_hi, loc=chime_p, rot_deg=(0, base_deg, 0), radius1=0.068, radius2=0.024, depth=0.11, vertices=14),
                _add_arch_prim("sphere", f"SR_ChimePearl_{q_idx}", crystal, loc=chime_p + rad_dir * 0.08, radius=0.036, segments=10, ring_count=6),
            ])

    joined = _join_with_pivot(parts, "GhibliSkyGliderRing", pivot=(0.0, 0.0, 0.0))

    # Hard geometric verification: ZERO vertices may enter the open 4.4m inner flight hole (r < 2.195m)!
    min_hole_r = min(math.hypot(v.co.x, v.co.z) for v in joined.data.vertices)
    print(f"[ROUND64] SkyGliderRing min inner flight-hole radius = {min_hole_r:.4f}m (diam = {min_hole_r * 2.0:.4f}m)")
    assert min_hole_r >= 2.195, f"SkyGliderRing flight hole obstructed! min_r={min_hole_r:.4f} < 2.195"

    gcw.export_static_glb(
        [joined], "ghibli_sky_glider_ring.glb", "GhibliSkyGliderRing_AO", 1024, 0.50,
        mul_ao=False, join_all=False, skip_mat_keywords=("crystal", "glow", "ribbon"),
    )


# ===========================================================================
# 3. assets/models/heroes_female/KikiSkyStarWitch.glb — 30th Female Outfit MILESTONE!
#    Theme: Starlight Sky-Witch Apprentice — deep twilight-indigo & starlight-gold
#    ruffled witch dress w/ constellation hem embroidery, oversized coral-pink
#    satin waist bow, crisp single star-clasp shoulder cloak (HeroCape),
#    white lace cuffs & buckled witch ankle boots!
#    (EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_kiki_witch_arms(mats):
    """Puffed deep twilight-indigo witch sleeves, flared white lace cuffs w/ gold trim & warm chibi hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        l_dir = (W - E).normalized()
        q_l = l_dir.to_track_quat("Z", "Y").to_euler()

        # Puffed twilight-indigo upper witch shoulder & tapered sleeve
        arm_parts.append(ch.add_prim("sphere", f"KikiWitchPuff_{side}", mats["primary"], loc=S, scale=(0.098, 0.092, 0.092), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"KikiWitchUpperSlv_{side}", mats["primary"], pts_u, [0.088, 0.094, 0.086, 0.070, 0.062], n_seg=16))
        mid_f = E.lerp(W, 0.64)
        arm_parts.append(ch.build_loft_tube(f"KikiWitchForeSlv_{side}", mats["primary"], [E, E.lerp(mid_f, 0.5), mid_f], [0.062, 0.060, 0.058], n_seg=14))
        # Crisp Flared White Lace Cuffs + Starlight-Gold Piping!
        arm_parts.append(ch.add_prim("torus", f"KikiWitchCuffGold_{side}", mats["bronze"], loc=mid_f - l_dir * 0.012, rot=q_l, major_radius=0.064, minor_radius=0.009, major_segments=18, minor_segments=6))
        arm_parts.append(ch.build_loft_tube(f"KikiWitchLaceCuff_{side}", mats["primary_light"], [mid_f - l_dir * 0.010, mid_f + l_dir * 0.030], [0.064, 0.078], n_seg=18))
        for ri in range(8):
            ra = ri * math.tau / 8.0
            q_m = l_dir.to_track_quat("Z", "Y").to_matrix()
            p_sc = (mid_f + l_dir * 0.026) + q_m @ Vector((math.cos(ra) * 0.074, math.sin(ra) * 0.074, 0.0))
            arm_parts.append(ch.add_prim("sphere", f"KikiWitchLaceScallop_{side}_{ri}", mats["primary_light"], loc=p_sc, radius=0.018, segments=8, ring_count=6))

        # Bare dainty wrist & warm chibi hands
        arm_parts.append(ch.build_loft_tube(f"KikiWitchWrist_{side}", mats["skin"], [mid_f + l_dir * 0.024, W], [0.043, 0.040], n_seg=14))
        H_ctr = W + l_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"KikiWitchHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"KikiWitchFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"KikiWitchFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"KikiWitchFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_kiki_witch_legs(mats):
    """Snow-white lace-trimmed ankle socks & buckled midnight-plum witch ankle boots (grounded Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "KikiWitchHipBase", mats["primary_light"], loc=(0.0, 0.0, 0.56), scale=(0.185, 0.155, 0.110), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.104
        # Warm legs & crisp snow-white lace-cuffed knee/ankle socks (Z = 0.25..0.58)
        leg_parts.append(ch.build_loft_tube(f"KikiWitchThigh_{side}", mats["skin"], [(lx, 0.0, 0.58), (lx, 0.0, 0.34)], [0.074, 0.066], n_seg=16))
        leg_parts.append(ch.build_loft_tube(f"KikiWitchSock_{side}", mats["primary_light"], [(lx, 0.0, 0.34), (lx, 0.0, 0.24)], [0.068, 0.070], n_seg=16))
        leg_parts.append(ch.add_prim("torus", f"KikiWitchSockLace_{side}", mats["primary_light"], loc=(lx, 0.0, 0.342), major_radius=0.070, minor_radius=0.013, major_segments=18, minor_segments=6))
        # Buckled Witch Ankle Boots (Z = 0.00..0.265)
        leg_parts.append(ch.build_loft_tube(f"KikiWitchBootShaft_{side}", mats["leather"], [(lx, 0.0, 0.258), (lx, -0.004, 0.082)], [0.076, 0.076], n_seg=18))
        leg_parts.append(ch.add_prim("torus", f"KikiWitchBootCuff_{side}", mats["leather"], loc=(lx, 0.0, 0.258), major_radius=0.078, minor_radius=0.015, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("torus", f"KikiWitchBootStrap_{side}", mats["leather"], loc=(lx, -0.004, 0.156), major_radius=0.079, minor_radius=0.011, major_segments=18, minor_segments=6))
        # Gleaming golden ankle buckle on outer side & tiny star vamp clasp!
        leg_parts.append(ch.add_prim("cube", f"KikiWitchBootBuckle_{side}", mats["bronze"], loc=(lx + sgn * 0.078, -0.012, 0.158), scale=(0.016, 0.036, 0.032)))
        leg_parts.append(ch.add_prim("cube", f"KikiWitchBootFrontStrap_{side}", mats["bronze"], loc=(lx, -0.078, 0.156), scale=(0.044, 0.018, 0.024)))
        leg_parts.append(ch.add_prim("sphere", f"KikiWitchBootToe_{side}", mats["leather"], loc=(lx, -0.078, 0.064), scale=(0.076, 0.116, 0.058), segments=18, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"KikiWitchBootSoleR_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.078, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"KikiWitchBootSoleF_{side}", mats["leather"], loc=(lx, -0.078, 0.022), radius=0.076, depth=0.044, vertices=18))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def _make_kiki_star_shoulder_cloak(mats):
    """Crisp single twilight-indigo star-clasp shoulder cloak (HeroCape + CapeBorder) w/ gracefully rounded shawl hem."""
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    n_r, n_c = 10, 14
    top_z, length = 1.038, 0.34
    top_w, bot_w = 0.168, 0.295
    y0, y1 = 0.165, 0.268
    rows = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        row = []
        for c in range(n_c + 1):
            u = (c / float(n_c)) * 2.0 - 1.0
            # Graceful rounded shawl drop (center drops lower, outer edges curve softly up!)
            hem_curve = 1.0 - 0.24 * (u * u)
            z = top_z - t * length * hem_curve
            hw = top_w + (bot_w - top_w) * math.sin(t * math.pi * 0.62)
            # Wrap shoulder edges slightly forward around upper back for tailored drape!
            y = y0 + (y1 - y0) * (t ** 1.05) - 0.032 * (u * u) * (1.0 - 0.4 * t)
            ripple = math.cos(u * math.pi * 2.0) * 0.006 * t
            arch = (1.0 - u * u) * (0.022 + 0.016 * t)
            row.append(bm.verts.new((u * hw, y + arch + ripple, z)))
        rows.append(row)
    for r in range(n_r):
        for c in range(n_c):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cape_mesh)
    bm.free()
    cape_obj.data.materials.append(mats["cape"])
    sol = cape_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0.0
    _apply_mods(cape_obj)
    ch.set_smooth(cape_obj)

    border_pts = []
    for r in range(n_r + 1):
        t = r / float(n_r)
        hw = top_w + (bot_w - top_w) * math.sin(t * math.pi * 0.62)
        y_side = y0 + (y1 - y0) * (t ** 1.05) - 0.032 * (1.0 - 0.4 * t) + 0.005
        border_pts.append((-hw, y_side, top_z - t * length * 0.76))
    for c in range(1, n_c):
        u = (c / float(n_c)) * 2.0 - 1.0
        hem_curve = 1.0 - 0.24 * (u * u)
        hw_b = top_w + (bot_w - top_w) * math.sin(math.pi * 0.62)
        y_b = y1 - 0.032 * 0.6 * (u * u) + (1.0 - u * u) * 0.038 + math.cos(u * math.pi * 2.0) * 0.006
        border_pts.append((u * hw_b, y_b, top_z - length * hem_curve))
    for r in range(n_r, -1, -1):
        t = r / float(n_r)
        hw = top_w + (bot_w - top_w) * math.sin(t * math.pi * 0.62)
        y_side = y0 + (y1 - y0) * (t ** 1.05) - 0.032 * (1.0 - 0.4 * t) + 0.005
        border_pts.append((hw, y_side, top_z - t * length * 0.76))
    b_parts = [
        ch.build_loft_tube("KikiCapeGoldBorder", mats["bronze"], border_pts, [0.009] * len(border_pts), n_seg=8, aspect_y=0.72),
        # Golden star emblem centered proudly on the cloak back!
        _add_star_5pt("KikiCapeBackStar", mats["bronze"], (0.0, 0.242, 0.875), r_out=0.056, r_in=0.025, thick=0.014, rot_deg=(12, 0, 180)),
        ch.add_prim("sphere", "KikiCapeBackGem", mats["gem"], loc=(0.0, 0.250, 0.875), radius=0.016, segments=10, ring_count=6),
    ]
    cape_border_obj = ch.join_parts(b_parts, "CapeBorder")
    return cape_obj, cape_border_obj


def build_kiki_sky_star_witch_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    roster._set_mat_color(mats["primary"], (0.15, 0.17, 0.44), roughness=0.46, metallic=0.04)       # Deep twilight-indigo ruffled witch dress
    roster._set_mat_color(mats["primary_light"], (0.98, 0.97, 0.95), roughness=0.48, metallic=0.02) # Crisp snow-white lace collar, cuffs & petticoat
    roster._set_mat_color(mats["cape"], (0.21, 0.16, 0.48), roughness=0.44, metallic=0.04)          # Crisp twilight-violet star-clasp shoulder cloak
    roster._set_mat_color(mats["hairband"], (0.98, 0.42, 0.56), roughness=0.34, metallic=0.04)      # Oversized coral-pink satin waist bow & Kiki hair bow
    roster._set_mat_color(mats["leather"], (0.18, 0.12, 0.16), roughness=0.30, metallic=0.06)       # Dark midnight-plum witch ankle boots
    roster._set_mat_color(mats["bronze"], (0.98, 0.80, 0.24), roughness=0.18, metallic=0.78)        # Starlight-gold constellation embroidery, stars & buckles
    roster._set_mat_color(mats["hair"], (0.24, 0.14, 0.11), roughness=0.38, metallic=0.04)          # Cozy Kiki warm dark cocoa-chestnut bob hair
    roster._set_mat_color(mats["eyebrow"], (0.20, 0.11, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.00, 0.90, 0.44), roughness=0.12, metallic=0.16)           # Glowing starlight-gold star-clasp crystal
    _set_mat_emissive(mats["gem"], (1.00, 0.84, 0.34), 1.25)

    head_obj = ch.build_cute_head_and_face(mats)

    # Cozy Kiki chin-length rounded bob + soft parted bangs (compact crown so Starlight Witch Hat fits 100% FLUSH!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.148, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "KikiHairBackBob", mats["hair"],
        [(0.214, HERO_PRE_HEAD_Z + 0.086), (0.248, HERO_PRE_HEAD_Z - 0.020), (0.236, HERO_PRE_HEAD_Z - 0.124), (0.194, HERO_PRE_HEAD_Z - 0.186)],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.95,
        r_inner_pad=-0.014, thickness=0.026, n_arc=28, hem_round_deg=10.0,
    ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"KikiSideBob_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HERO_PRE_HEAD_Z + 0.086),
                (sgn * 0.248, -0.048, HERO_PRE_HEAD_Z - 0.038),
                (sgn * 0.214, -0.040, HERO_PRE_HEAD_Z - 0.148),
            ],
            [0.044, 0.046, 0.020], n_seg=12, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic Kiki coral-pink ribbon headband & top bow ("HeroTiara" + "TiaraGem" — auto-hidden when witch hat is worn!)
    t_parts = [
        ch.build_loft_tube("KikiHeadband", mats["hairband"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.232, HERO_PRE_HEAD_Z + 0.146)
            for a in [math.radians(-70 + 140 * i / 14.0) for i in range(15)]
        ], [0.014] * 15, n_seg=8, aspect_y=0.55),
        ch.add_prim("sphere", "KikiBowKnot", mats["hairband"], loc=(0.0, -0.055, HERO_PRE_HEAD_Z + 0.250), scale=(0.034, 0.028, 0.028), segments=12, ring_count=8),
        ch.add_prim("sphere", "KikiBowLoopL", mats["hairband"], loc=(-0.092, -0.048, HERO_PRE_HEAD_Z + 0.268), rot=(0, math.radians(-16), math.radians(-12)), scale=(0.088, 0.042, 0.062), segments=14, ring_count=10),
        ch.add_prim("sphere", "KikiBowLoopR", mats["hairband"], loc=(0.092, -0.048, HERO_PRE_HEAD_Z + 0.268), rot=(0, math.radians(16), math.radians(12)), scale=(0.088, 0.042, 0.062), segments=14, ring_count=10),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = _add_star_5pt("TiaraGem", mats["gem"], (0.0, -0.086, HERO_PRE_HEAD_Z + 0.252), r_out=0.022, r_in=0.010, thick=0.012)

    # DEEP TWILIGHT-INDIGO & STARLIGHT-GOLD RUFFLED WITCH DRESS + CONSTELLATION HEM + CORAL-PINK WAIST BOW!
    t_mesh = [
        ch.build_lathe_shell("KikiWitchNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Fitted witch bodice & flared A-line twilight-indigo skirt (Z = 0.39..1.095)
        ch.build_lathe_shell("KikiWitchBodiceSkirt", mats["primary"], [
            (0.116, 1.095),
            (0.184, 1.032),
            (0.194, 0.916),
            (0.172, 0.808),
            (0.256, 0.672),
            (0.328, 0.525),
            (0.372, 0.415),
            (0.354, 0.394),
        ], n_seg=36, scale_y=0.89),
        # Crisp white lace petticoat ruffle layer peeking beneath indigo witch skirt (Z = 0.370..0.415)
        ch.add_prim("torus", "KikiWitchLacePetticoat", mats["primary_light"], loc=(0.0, 0.0, 0.386), scale=(1.0, 0.89, 0.85), major_radius=0.362, minor_radius=0.028, major_segments=36, minor_segments=10),
        # Secondary upper indigo waist peplum ruffle tier (Z = 0.675..0.805)
        ch.build_lathe_shell("KikiWitchPeplumRuffle", mats["primary"], [
            (0.180, 0.804),
            (0.224, 0.745),
            (0.278, 0.678),
            (0.264, 0.665),
        ], n_seg=34, scale_y=0.89),
        ch.add_prim("torus", "KikiWitchPeplumGold", mats["bronze"], loc=(0.0, 0.0, 0.678), scale=(1.0, 0.89, 0.72), major_radius=0.276, minor_radius=0.010, major_segments=34, minor_segments=8),
        # Crisp scalloped snow-white lace collar draping cleanly around neckline
        ch.add_prim("torus", "KikiWitchNeckCollar", mats["primary_light"], loc=(0.0, 0.0, 1.084), scale=(1.02, 0.90, 0.78), major_radius=0.128, minor_radius=0.024, major_segments=28, minor_segments=10),
        ch.add_prim("sphere", "KikiWitchCollarLobeL", mats["primary_light"], loc=(-0.072, -0.156, 1.028), rot=(math.radians(18), math.radians(-14), math.radians(18)), scale=(0.076, 0.034, 0.052), segments=16, ring_count=10),
        ch.add_prim("sphere", "KikiWitchCollarLobeR", mats["primary_light"], loc=(0.072, -0.156, 1.028), rot=(math.radians(18), math.radians(14), math.radians(-18)), scale=(0.076, 0.034, 0.052), segments=16, ring_count=10),
        # Front star-clasp shoulder cloak chain & gleaming 5-point gold star clasp at throat!
        ch.build_loft_tube("KikiCloakChainL", mats["bronze"], [(-0.028, -0.194, 1.022), (-0.112, -0.165, 1.036), (-0.158, -0.020, 1.055)], [0.0085] * 3, n_seg=8),
        ch.build_loft_tube("KikiCloakChainR", mats["bronze"], [(0.028, -0.194, 1.022), (0.112, -0.165, 1.036), (0.158, -0.020, 1.055)], [0.0085] * 3, n_seg=8),
        _add_star_5pt("KikiFrontClaspStar", mats["bronze"], (0.0, -0.200, 1.022), r_out=0.030, r_in=0.013, thick=0.012),
        ch.add_prim("sphere", "KikiFrontClaspGem", mats["gem"], loc=(0.0, -0.207, 1.022), radius=0.011, segments=10, ring_count=6),
        # Tiny gold star buttons down front bodice
        _add_star_5pt("KikiBodiceStar0", mats["bronze"], (0.0, -0.190, 0.945), r_out=0.015, r_in=0.007, thick=0.008),
        _add_star_5pt("KikiBodiceStar1", mats["bronze"], (0.0, -0.184, 0.892), r_out=0.015, r_in=0.007, thick=0.008),
    ]

    # Scalloped white lace hem ruffles + STARLIGHT-GOLD CONSTELLATION HEM EMBROIDERY!
    n_sc = 18
    star_nodes = []
    for si in range(n_sc):
        sa = si * math.tau / float(n_sc)
        # White lace ruffle scallop along bottom petticoat hem
        t_mesh.append(ch.add_prim(
            "sphere", f"KikiSkirtLaceScallop_{si}", mats["primary_light"],
            loc=(math.sin(sa) * 0.368, -math.cos(sa) * 0.368 * 0.89, 0.388),
            rot=(0, 0, sa), scale=(0.044, 0.024, 0.032), segments=10, ring_count=6,
        ))
    # 10 Alternating High/Low Constellation Stars + Golden Connecting Constellation Threads around indigo skirt!
    n_const = 10
    for ci in range(n_const):
        ca = ci * math.tau / float(n_const)
        is_hi = (ci % 2 == 0)
        cz = 0.515 if is_hi else 0.445
        cr = 0.336 if is_hi else 0.368
        sx = math.sin(ca) * cr
        sy = -math.cos(ca) * cr * 0.89
        star_nodes.append(Vector((sx, sy, cz)))
        t_mesh.append(_add_star_5pt(
            f"KikiConstStar_{ci}", mats["bronze"], (sx, sy, cz),
            r_out=0.026 if is_hi else 0.021, r_in=0.011 if is_hi else 0.009, thick=0.010,
            rot_deg=(18.0, 0.0, math.degrees(ca)),
        ))
    for ci in range(n_const):
        p_a = star_nodes[ci]
        p_b = star_nodes[(ci + 1) % n_const]
        p_mid = (p_a + p_b) * 0.5
        r_m = math.hypot(p_mid.x, p_mid.y / 0.89)
        if r_m > 1e-4:
            am = math.atan2(p_mid.x, -p_mid.y / 0.89)
            p_mid = Vector((math.sin(am) * (r_m + 0.004), -math.cos(am) * (r_m + 0.004) * 0.89, p_mid.z))
        t_mesh.append(ch.build_loft_tube(f"KikiConstLine_{ci}", mats["bronze"], [p_a, p_mid, p_b], [0.0055, 0.006, 0.0055], n_seg=6))
    # Lower starlight-gold skirt border band
    t_mesh.append(ch.add_prim("torus", "KikiSkirtGoldBand", mats["bronze"], loc=(0.0, 0.0, 0.415), scale=(1.0, 0.89, 0.72), major_radius=0.372, minor_radius=0.010, major_segments=36, minor_segments=8))

    # OVERSIZED CORAL-PINK SATIN WAIST BOW (sculpted wrap sash + bold front-left bow & flowing tails, 0% cape collision!)
    t_mesh.extend([
        ch.add_prim("torus", "KikiCoralWaistSash", mats["hairband"], loc=(0.0, 0.0, 0.806), scale=(1.0, 0.89, 1.15), major_radius=0.180, minor_radius=0.028, major_segments=34, minor_segments=10),
        ch.add_prim("torus", "KikiSashGoldTop", mats["bronze"], loc=(0.0, 0.0, 0.834), scale=(1.0, 0.89, 0.72), major_radius=0.180, minor_radius=0.0085, major_segments=34, minor_segments=8),
        ch.add_prim("torus", "KikiSashGoldBot", mats["bronze"], loc=(0.0, 0.0, 0.778), scale=(1.0, 0.89, 0.72), major_radius=0.188, minor_radius=0.0085, major_segments=34, minor_segments=8),
    ])
    # Sculpted oversized coral-pink satin bow nestled on front-left waist (X=-0.085, Y=-0.168, Z=0.806, angled jauntily!)
    bow_c = Vector((-0.092, -0.164, 0.806))
    bow_rmat = Euler((math.radians(8.0), math.radians(10.0), math.radians(-30.0)), "XYZ").to_matrix()
    t_mesh.extend([
        ch.add_prim("sphere", "KikiWaistBowKnot", mats["hairband"], loc=bow_c, scale=(0.044, 0.036, 0.042), segments=14, ring_count=10),
        _add_star_5pt("KikiWaistBowStar", mats["bronze"], bow_c + bow_rmat @ Vector((0.0, -0.034, 0.0)), r_out=0.024, r_in=0.011, thick=0.009, rot_deg=(8, 10, -30)),
        ch.add_prim("sphere", "KikiWaistBowLoopL", mats["hairband"], loc=bow_c + bow_rmat @ Vector((-0.094, -0.010, 0.014)), rot=(math.radians(8), math.radians(10), math.radians(-42)), scale=(0.088, 0.040, 0.064), segments=16, ring_count=10),
        ch.add_prim("sphere", "KikiWaistBowLoopR", mats["hairband"], loc=bow_c + bow_rmat @ Vector((0.094, -0.010, 0.014)), rot=(math.radians(8), math.radians(10), math.radians(-18)), scale=(0.088, 0.040, 0.064), segments=16, ring_count=10),
        # Twin gracefully draped coral satin bow tails hugging front-left skirt cleanly!
        ch.build_loft_tube("KikiWaistBowTailL", mats["hairband"], [
            bow_c + bow_rmat @ Vector((-0.022, -0.016, -0.018)),
            (-0.155, -0.215, 0.675),
            (-0.205, -0.238, 0.525),
            (-0.220, -0.245, 0.438),
        ], [0.024, 0.036, 0.040, 0.015], n_seg=10, aspect_y=0.45),
        ch.build_loft_tube("KikiWaistBowTailR", mats["hairband"], [
            bow_c + bow_rmat @ Vector((0.022, -0.016, -0.018)),
            (-0.068, -0.248, 0.665),
            (-0.096, -0.282, 0.530),
            (-0.106, -0.292, 0.455),
        ], [0.024, 0.034, 0.038, 0.014], n_seg=10, aspect_y=0.45),
    ])

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = _make_kiki_star_shoulder_cloak(mats)
    arms_obj = _build_kiki_witch_arms(mats)
    legs_obj = _build_kiki_witch_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "KikiSkyStarWitch.glb", "Ghibli_KikiSkyStarWitch_AO")


# ===========================================================================
# 4. assets/models/heroes_male/PazuSkyNavigator.glb — 29th Male Outfit
#    Theme: Laputa Cloud-Navigator Aviator — warm cream & cerulean-blue sky-
#    explorer vest over rolled-sleeve tunic, golden compass & brass spyglass
#    belt pouch, fluttering amber neck-scarf & sturdy chestnut airship boots
#    (cape=None, clean back! EXACT 21 HeroRig animations, Hero_* mats, HEAD_Z=1.330!)
# ===========================================================================
def _build_pazu_navigator_arms(mats):
    """Cerulean shoulder vest trim, rolled-sleeve warm cream tunic cuffs, bare chibi forearms & hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()
        q_l = cuff_dir.to_track_quat("Z", "Y").to_euler()

        # Cerulean sky-explorer shoulder cap + warm cream rolled-sleeve tunic ending cleanly below elbow!
        arm_parts.append(ch.add_prim("sphere", f"PazuVestShCap_{side}", mats["primary"], loc=S, scale=(0.088, 0.084, 0.084), segments=16, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"PazuTunicUpperSlv_{side}", mats["primary_light"], pts_u, [0.078, 0.074, 0.070, 0.068, 0.066], n_seg=14))
        roll_p = E + cuff_dir * 0.065
        arm_parts.append(ch.build_loft_tube(f"PazuTunicMidSlv_{side}", mats["primary_light"], [E, roll_p], [0.066, 0.064], n_seg=14))
        # Thick folded rolled-sleeve linen cuff ring!
        arm_parts.append(ch.add_prim("torus", f"PazuRolledCuff_{side}", mats["primary_light"], loc=roll_p, rot=q_l, major_radius=0.064, minor_radius=0.018, major_segments=18, minor_segments=8))
        arm_parts.append(ch.add_prim("torus", f"PazuCuffPiping_{side}", mats["primary"], loc=roll_p - cuff_dir * 0.016, rot=q_l, major_radius=0.064, minor_radius=0.007, major_segments=18, minor_segments=6))
        # Warm bare forearm & chibi hands
        arm_parts.append(ch.build_loft_tube(f"PazuForearm_{side}", mats["skin"], [roll_p, E.lerp(W, 0.72), W], [0.048, 0.045, 0.041], n_seg=14))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"PazuHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"PazuFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"PazuFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"PazuFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_pazu_navigator_legs(mats):
    """Warm cream explorer trousers (100% cohesive hip+legs!) tucked into sturdy chestnut airship boots w/ brass buckles (Z=0.0!)."""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "PazuHipTrouser", mats["primary_light"], loc=(0.0, 0.0, 0.62), scale=(0.202, 0.172, 0.114), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.108
        # Cerulean-trimmed warm-cream airship trousers (Z = 0.34..0.66)
        leg_parts.append(ch.build_loft_tube(f"PazuTrouser_{side}", mats["primary_light"], [(lx, 0.0, 0.65), (lx, 0.0, 0.50), (lx, 0.0, 0.35)], [0.098, 0.092, 0.082], n_seg=16))
        # Sturdy Chestnut Airship Boots (Z = 0.00..0.38) w/ folded leather collar & brass buckles!
        leg_parts.append(ch.add_prim("torus", f"PazuBootCuff_{side}", mats["leather"], loc=(lx, 0.0, 0.372), major_radius=0.084, minor_radius=0.018, major_segments=20, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(f"PazuBootShaft_{side}", mats["leather"], [(lx, 0.0, 0.372), (lx, 0.0, 0.230), (lx, -0.006, 0.084)], [0.084, 0.076, 0.080], n_seg=18))
        leg_parts.append(ch.add_prim("torus", f"PazuBootStrapA_{side}", mats["bronze"], loc=(lx, -0.003, 0.312), major_radius=0.082, minor_radius=0.009, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("torus", f"PazuBootStrapB_{side}", mats["bronze"], loc=(lx, -0.005, 0.155), major_radius=0.080, minor_radius=0.009, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("cube", f"PazuBootBuckle_{side}", mats["bronze"], loc=(lx + sgn * 0.080, -0.010, 0.312), scale=(0.016, 0.036, 0.032)))
        leg_parts.append(ch.add_prim("sphere", f"PazuBootToe_{side}", mats["leather"], loc=(lx, -0.080, 0.068), scale=(0.082, 0.120, 0.064), segments=18, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"PazuBootSoleR_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.084, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"PazuBootSoleF_{side}", mats["leather"], loc=(lx, -0.080, 0.022), radius=0.082, depth=0.044, vertices=18))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_pazu_sky_navigator_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    roster._set_mat_color(mats["primary"], (0.20, 0.54, 0.86), roughness=0.46, metallic=0.04)       # Cerulean-blue Laputa sky-explorer vest
    roster._set_mat_color(mats["primary_light"], (0.98, 0.94, 0.82), roughness=0.48, metallic=0.02) # Warm cream rolled-sleeve tunic & trousers
    roster._set_mat_color(mats["cape"], (0.96, 0.62, 0.14), roughness=0.46, metallic=0.03)          # Fluttering warm amber neck-scarf
    roster._set_mat_color(mats["hairband"], (0.18, 0.44, 0.76), roughness=0.42, metallic=0.04)      # Cerulean aviator goggle strap
    roster._set_mat_color(mats["leather"], (0.44, 0.23, 0.12), roughness=0.38, metallic=0.06)       # Sturdy chestnut airship boots & belt pouch
    roster._set_mat_color(mats["bronze"], (0.96, 0.78, 0.24), roughness=0.18, metallic=0.80)        # Golden compass, brass spyglass & buckles
    roster._set_mat_color(mats["hair"], (0.34, 0.19, 0.11), roughness=0.40, metallic=0.04)          # Playful Pazu tousled warm chestnut hair
    roster._set_mat_color(mats["eyebrow"], (0.26, 0.14, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.24, 0.94, 0.98), roughness=0.10, metallic=0.14)           # Glowing Laputa aether-sky compass crystal
    _set_mat_emissive(mats["gem"], (0.18, 0.88, 0.96), 1.35)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Playful tousled Laputa Pazu short chestnut hair (compact crown & short boyish nape so Witch Hat & Hairstyles overlay cleanly!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.122, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "spiky", 11))
    # Short boyish tapered nape locks (no long chin-bob curtains!)
    for bi in range(9):
        u = (bi / 8.0) * 2.0 - 1.0
        a = math.radians(u * 82.0)
        sx, cy = math.sin(a), math.cos(a)
        hair_parts.append(ch.build_loft_tube(
            f"PazuBackTuft_{bi}", mats["hair"],
            [
                (sx * 0.214, cy * 0.208, HERO_PRE_HEAD_Z + 0.025),
                (sx * 0.244, cy * 0.232, HERO_PRE_HEAD_Z - 0.068),
                (sx * 0.208, cy * 0.198, HERO_PRE_HEAD_Z - 0.155 - 0.014 * (bi % 2)),
            ],
            [0.036, 0.038, 0.012], n_seg=10, aspect_y=0.60,
        ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"PazuSideTuft_{sgn}", mats["hair"],
            [
                (sgn * 0.206, -0.056, HERO_PRE_HEAD_Z + 0.095),
                (sgn * 0.244, -0.058, HERO_PRE_HEAD_Z + 0.015),
                (sgn * 0.228, -0.050, HERO_PRE_HEAD_Z - 0.065),
            ],
            [0.036, 0.036, 0.014], n_seg=10, aspect_y=0.62,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Classic Brass Aviator Goggles perched on forehead ("HeroTiara" + "TiaraGem", auto-hidden when headgear equipped!)
    t_parts = [
        ch.build_loft_tube("PazuGoggleStrap", mats["hairband"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.232, HERO_PRE_HEAD_Z + 0.146)
            for a in [math.radians(-68 + 136 * i / 14.0) for i in range(15)]
        ], [0.015] * 15, n_seg=8, aspect_y=0.52),
    ]
    gem_parts = []
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.add_prim("torus", f"PazuGoggleRim_{sgn}", mats["bronze"], loc=(sgn * 0.072, -0.228, HERO_PRE_HEAD_Z + 0.152), rot=(math.radians(82), 0, math.radians(-sgn * 14)), major_radius=0.050, minor_radius=0.012, major_segments=18, minor_segments=8))
        gem_parts.append(ch.add_prim("sphere", f"PazuGoggleLens_{sgn}", mats["gem"], loc=(sgn * 0.072, -0.230, HERO_PRE_HEAD_Z + 0.152), scale=(0.042, 0.016, 0.042), segments=12, ring_count=8))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.join_parts(gem_parts, "TiaraGem")

    # WARM CREAM TUNIC + CERULEAN SKY-EXPLORER VEST + GOLDEN COMPASS & SPYGLASS BELT + FLUTTERING AMBER SCARF!
    t_mesh = [
        ch.build_lathe_shell("PazuNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Warm Cream Sky-Explorer Tunic (Z = 0.61..1.095)
        ch.build_lathe_shell("PazuCreamTunic", mats["primary_light"], [
            (0.120, 1.095),
            (0.190, 1.032),
            (0.202, 0.916),
            (0.196, 0.790),
            (0.222, 0.675),
            (0.214, 0.610),
        ], n_seg=34, scale_y=0.89),
        # Cerulean-Blue Open-Front Sky-Explorer Vest (single continuous seamless back panel from +24..+336 deg -> ZERO back seam!)
        ch.build_contoured_cloth_panel(
            "PazuVestSeamless", mats["primary"],
            [(0.184, 1.055), (0.204, 1.015), (0.216, 0.908), (0.212, 0.785), (0.226, 0.695)],
            ang_start_deg=24.0, ang_end_deg=336.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.020, n_arc=34, hem_round_deg=5.0,
        ),
        # Clean back seam & cerulean vest gold-stitched hem ring
        ch.add_prim("torus", "PazuVestBottomTrim", mats["bronze"], loc=(0.0, 0.0, 0.695), scale=(1.0, 0.90, 0.72), major_radius=0.228, minor_radius=0.009, major_segments=32, minor_segments=8),
        # Open tunic front placket buttons & chest sky-wing navigator badge on left chest (+X)
        ch.add_prim("sphere", "PazuTunicBtn0", mats["bronze"], loc=(0.0, -0.194, 0.960), radius=0.011, segments=10, ring_count=6),
        ch.add_prim("sphere", "PazuTunicBtn1", mats["bronze"], loc=(0.0, -0.188, 0.905), radius=0.011, segments=10, ring_count=6),
        ch.add_prim("sphere", "PazuTunicBtn2", mats["bronze"], loc=(0.0, -0.182, 0.850), radius=0.011, segments=10, ring_count=6),
        # Cerulean vest front lapel piping & brass shoulder clasps
        ch.add_prim("sphere", "PazuWingBadge", mats["bronze"], loc=(0.126, -0.168, 0.955), rot=(0, 0, math.radians(-26)), scale=(0.036, 0.012, 0.020), segments=12, ring_count=8),
        ch.add_prim("sphere", "PazuWingGem", mats["gem"], loc=(0.128, -0.174, 0.955), radius=0.011, segments=10, ring_count=6),
    ]
    for sgn in (-1.0, 1.0):
        ar_e = math.radians(sgn * 24.5)
        t_mesh.append(ch.build_loft_tube(f"PazuVestLapelPipe_{sgn}", mats["bronze"], [
            (sgn * 0.088, -0.172, 1.052),
            (math.sin(ar_e) * 0.222, -math.cos(ar_e) * 0.222 * 0.90, 0.912),
            (math.sin(ar_e) * 0.218, -math.cos(ar_e) * 0.218 * 0.90, 0.785),
            (math.sin(ar_e) * 0.232, -math.cos(ar_e) * 0.232 * 0.90, 0.695),
        ], [0.0085] * 4, n_seg=8))
        t_mesh.append(ch.add_prim("sphere", f"PazuShSnap_{sgn}", mats["bronze"], loc=(sgn * 0.148, -0.020, 1.072), radius=0.016, segments=10, ring_count=6))

    # FLUTTERING AMBER NECK-SCARF (hugging neck cleanly + two lively wind-swept amber tails over left shoulder!)
    t_mesh.extend([
        ch.add_prim("torus", "PazuAmberScarfRing", mats["cape"], loc=(0.0, 0.006, 1.076), scale=(1.02, 0.92, 0.88), major_radius=0.132, minor_radius=0.032, major_segments=28, minor_segments=10),
        ch.add_prim("sphere", "PazuScarfKnot", mats["cape"], loc=(-0.056, -0.148, 1.045), rot=(0, math.radians(-14), math.radians(18)), scale=(0.046, 0.034, 0.036), segments=12, ring_count=8),
        # Front-left scarf tail draping softly down chest
        ch.build_loft_tube("PazuScarfTailFront", mats["cape"], [
            (-0.058, -0.156, 1.036),
            (-0.098, -0.184, 0.948),
            (-0.128, -0.188, 0.848),
        ], [0.030, 0.042, 0.018], n_seg=10, aspect_y=0.48),
        # Wind-swept fluttering amber scarf tail trailing cleanly over left shoulder & upper back (<= Y=0.22 -> clean back!)
        ch.build_loft_tube("PazuScarfTailFlutter", mats["cape"], [
            (-0.068, -0.088, 1.072),
            (-0.136, 0.042, 1.066),
            (-0.168, 0.178, 1.005),
            (-0.145, 0.212, 0.920),
            (-0.118, 0.218, 0.842),
        ], [0.032, 0.040, 0.046, 0.042, 0.016], n_seg=10, aspect_y=0.44),
    ])

    # CHESTNUT EXPLORER BELT + GOLDEN COMPASS & BRASS SPYGLASS BELT POUCH!
    t_mesh.extend([
        ch.add_prim("torus", "PazuLeatherBelt", mats["leather"], loc=(0.0, 0.0, 0.796), scale=(1.0, 0.89, 1.12), major_radius=0.204, minor_radius=0.028, major_segments=32, minor_segments=10),
        ch.add_prim("cube", "PazuBeltBuckle", mats["bronze"], loc=(0.0, -0.198, 0.796), scale=(0.064, 0.024, 0.054)),
        ch.add_prim("cube", "PazuBeltBuckleIn", mats["leather"], loc=(0.0, -0.202, 0.796), scale=(0.040, 0.018, 0.034)),
        # Leather Navigator Belt Pouch on Left Hip (-X, front-side)
        ch.add_prim("cube", "PazuBeltPouch", mats["leather"], loc=(-0.188, -0.098, 0.728), rot=(0, 0, math.radians(-58)), scale=(0.094, 0.062, 0.105)),
        ch.add_prim("cube", "PazuPouchFlap", mats["leather"], loc=(-0.194, -0.102, 0.764), rot=(0, 0, math.radians(-58)), scale=(0.098, 0.066, 0.036)),
        ch.add_prim("sphere", "PazuPouchClasp", mats["bronze"], loc=(-0.212, -0.114, 0.742), radius=0.015, segments=10, ring_count=6),
        # GOLDEN SKY-COMPASS clipped on Right-Front Belt (+X)!
        ch.add_prim("cyl", "PazuCompassCase", mats["bronze"], loc=(0.172, -0.128, 0.745), rot=(math.radians(80), 0, math.radians(48)), radius=0.052, depth=0.024, vertices=22),
        ch.add_prim("torus", "PazuCompassBezel", mats["bronze"], loc=(0.180, -0.134, 0.745), rot=(math.radians(80), 0, math.radians(48)), major_radius=0.052, minor_radius=0.010, major_segments=22, minor_segments=8),
        ch.add_prim("sphere", "PazuCompassDial", mats["gem"], loc=(0.184, -0.136, 0.745), scale=(0.038, 0.016, 0.038), segments=14, ring_count=8),
        ch.add_prim("torus", "PazuCompassLoop", mats["bronze"], loc=(0.170, -0.126, 0.802), rot=(math.radians(90), 0, math.radians(48)), major_radius=0.016, minor_radius=0.005, major_segments=12, minor_segments=6),
        # BRASS COLLAPSIBLE SPYGLASS strapped snugly beside the right-rear belt pouch (+X, tilted)!
        _add_strut("PazuSpyglassBody", mats["bronze"], (0.212, -0.020, 0.785), (0.242, 0.085, 0.680), radius=0.026, r_top=0.018, vertices=16),
        ch.add_prim("torus", "PazuSpyglassLensRim", mats["bronze"], loc=(0.212, -0.020, 0.785), rot=(math.radians(52), 0, math.radians(16)), major_radius=0.028, minor_radius=0.007, major_segments=16, minor_segments=6),
        ch.add_prim("sphere", "PazuSpyglassGlass", mats["gem"], loc=(0.210, -0.024, 0.788), radius=0.021, segments=10, ring_count=6),
        ch.add_prim("torus", "PazuSpyglassStrap", mats["leather"], loc=(0.226, 0.032, 0.732), rot=(math.radians(52), 0, math.radians(16)), major_radius=0.026, minor_radius=0.008, major_segments=14, minor_segments=6),
    ])

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    arms_obj = _build_pazu_navigator_arms(mats)
    legs_obj = _build_pazu_navigator_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": None, "cape_border": None, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "PazuSkyNavigator.glb", "Ghibli_PazuSkyNavigator_AO")


# ===========================================================================
# 5. assets/models/custom/hero_hair_celestial_halfup_ribbon.glb
#    20th Standalone Hero Hairstyle MILESTONE!
#    Built at STANDALONE_HEAD_Z = 1.330, shifted -1.125 on Z -> Transform3D.IDENTITY on head bone!
#    Style: Silky waist-framing Ghibli waves swept into a fluffy half-up twist
#           secured with a big coral-gold star ribbon bow & dainty dangling
#           golden star charms!
#    Materials: Hero_Hair (tintable!) + HairAcc_SkyRibbon & HairAcc_SkyStar (untinted!)
# ===========================================================================
def build_hero_hair_celestial_halfup_ribbon():
    shair.clear_scene()
    m_hair = shair.make_hair_mat((0.28, 0.16, 0.14), roughness=0.38, coat=0.18, spec=0.30)
    m_ribbon = shair.make_acc_mat("HairAcc_SkyRibbon", (0.98, 0.42, 0.56), roughness=0.34, metallic=0.04, coat=0.22)
    m_star = shair.make_acc_mat("HairAcc_SkyStar", (0.99, 0.81, 0.24), roughness=0.18, metallic=0.78, coat=0.24)

    parts = []

    # 1. Smooth Watertight Chibi Scalp Cap (HEAD_Z = 1.330 -> fits BOTH Female & Male heads w/ 0% scalp gap!)
    parts.append(shair.build_scalp_cap(
        m_hair, back_drop=0.150, scale_y=0.952, rx_boost=1.0,
        face_cut_z=0.078, top_lift=0.250, center_part_dip=0.010, part_x=0.0,
    ))

    # 2. Silky Wispy Parted Ghibli Bangs (strictly z >= HEAD_Z + 0.050 above eyes/brows -> 0% face clipping!)
    parts.extend(shair.build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.048, drop_edge=0.036,
        part_gap=0.012, part_x_u=0.0, sweep_x=0.018, alternating_lift=0.007,
        r_mid=0.252, w_base=0.035, tip_r=0.011, thick_ratio=0.38, prefix="CHR_Bang",
    ))

    # 3. Soft Cheek & Shoulder-Framing Front Side Tendrils (clear of arms & shoulders!)
    for sgn in (-1.0, 1.0):
        # Swept upper temple twist pulling softly back toward the half-up crown knot!
        parts.append(shair.build_ribbon_tube(
            f"CHR_HalfUpTwist_{sgn}", m_hair,
            [
                (sgn * 0.205, -0.068, STANDALONE_HEAD_Z + 0.145),
                (sgn * 0.256, 0.010, STANDALONE_HEAD_Z + 0.115),
                (sgn * 0.228, 0.135, STANDALONE_HEAD_Z + 0.082),
                (sgn * 0.115, 0.226, STANDALONE_HEAD_Z + 0.056),
                (0.0, 0.238, STANDALONE_HEAD_Z + 0.045),
            ],
            [0.032, 0.040, 0.038, 0.034, 0.026], [0.018, 0.022, 0.022, 0.020, 0.016], n_seg=12,
        ))
        # Soft S-curved face-framing waist-swept front curl locks (wavy tendrils clearing shoulders!)
        parts.append(shair.build_ribbon_tube(
            f"CHR_FaceTendril_{sgn}", m_hair,
            [
                (sgn * 0.214, -0.072, STANDALONE_HEAD_Z + 0.118),
                (sgn * 0.260, -0.068, STANDALONE_HEAD_Z + 0.010),
                (sgn * 0.246, -0.060, STANDALONE_HEAD_Z - 0.090),
                (sgn * 0.228, -0.088, STANDALONE_HEAD_Z - 0.190),
                (sgn * 0.194, -0.125, STANDALONE_HEAD_Z - 0.280),
                (sgn * 0.180, -0.110, STANDALONE_HEAD_Z - 0.340),
            ],
            [0.028, 0.036, 0.034, 0.028, 0.018, 0.008], [0.016, 0.022, 0.020, 0.016, 0.011, 0.006], n_seg=10,
        ))
        parts.append(shair.build_ribbon_tube(
            f"CHR_EarSideLock_{sgn}", m_hair,
            [
                (sgn * 0.224, -0.012, STANDALONE_HEAD_Z + 0.088),
                (sgn * 0.266, -0.008, STANDALONE_HEAD_Z - 0.035),
                (sgn * 0.246, 0.018, STANDALONE_HEAD_Z - 0.165),
            ],
            [0.024, 0.028, 0.010], [0.015, 0.018, 0.007], n_seg=8,
        ))

    # 4. LUSH COHESIVE WAIST-FRAMING SILKY GHIBLI BACK WAVE CURTAIN (ZERO separated strand gaps, ZERO cape clipping!)
    parts.append(ch.build_contoured_cloth_panel(
        "CHR_BackWaveCurtain", m_hair,
        [
            (0.212, STANDALONE_HEAD_Z + 0.088),
            (0.248, STANDALONE_HEAD_Z - 0.015),
            (0.262, STANDALONE_HEAD_Z - 0.125),
            (0.282, STANDALONE_HEAD_Z - 0.245),
            (0.298, STANDALONE_HEAD_Z - 0.365),
            (0.286, STANDALONE_HEAD_Z - 0.455),
        ],
        ang_start_deg=92.0, ang_end_deg=268.0, scale_y=0.98,
        r_inner_pad=-0.012, thickness=0.026, n_arc=32, hem_round_deg=18.0,
    ))

    # 9 Overlapping Lush S-Curved Silky Back Wave Ribbons sculpting rich hair volume OVER the curtain (zero gaps!)
    for wi in range(9):
        u = (wi / 8.0) * 2.0 - 1.0  # -1..+1 across rear hemisphere
        ang = math.radians(u * 78.0)
        sx, cy = math.sin(ang), math.cos(ang)
        wave_drop = 0.48 - 0.07 * (u * u)
        phase = wi * 0.65
        pts_w = []
        rxs = []
        rys = []
        for si in range(7):
            t = si / 6.0
            # Hug smoothly along the contoured outer wave curtain (+Y = 0.22..0.32 -> 0% cape/torso clipping!)
            r_x = 0.226 + 0.072 * math.sin(t * math.pi * 0.72) + 0.014 * math.sin(t * math.tau * 1.2 + phase) * t
            y_out = 0.232 * cy + (0.092 * (t ** 0.80) + 0.018 * math.sin(t * math.tau * 1.2 + phase)) * (0.50 + 0.50 * cy)
            px = sx * r_x + 0.012 * math.cos(t * math.tau + phase) * t
            py = max(0.06, y_out) if abs(u) < 0.75 else y_out + 0.05 * t
            pz = STANDALONE_HEAD_Z + 0.045 - t * wave_drop
            pts_w.append((px, py, pz))
            w_rad = 0.048 * (0.76 + 0.36 * math.sin(t * math.pi * 0.75)) * (1.0 - 0.68 * (t ** 2.6))
            rxs.append(max(0.010, w_rad))
            rys.append(max(0.007, w_rad * 0.60))
        parts.append(shair.build_ribbon_tube(f"CHR_BackWave_{wi}", m_hair, pts_w, rxs, rys, n_seg=10))

    # Fluffy Half-Up Twist Puff & Cascading Center Curly Wave below the bow!
    twist_c = Vector((0.0, 0.244, STANDALONE_HEAD_Z + 0.048))
    parts.append(gcw.add_prim("sphere", "CHR_HalfUpTwistCore", m_hair, loc=twist_c, scale=(0.090, 0.058, 0.072), segments=16, ring_count=10))
    parts.append(shair.build_ribbon_tube(
        "CHR_CenterWaveCascade", m_hair,
        [
            twist_c + Vector((0.0, 0.022, -0.018)),
            (0.016, 0.312, STANDALONE_HEAD_Z - 0.095),
            (-0.014, 0.340, STANDALONE_HEAD_Z - 0.245),
            (0.012, 0.326, STANDALONE_HEAD_Z - 0.390),
            (0.0, 0.308, STANDALONE_HEAD_Z - 0.485),
        ],
        [0.056, 0.072, 0.066, 0.044, 0.012], [0.036, 0.042, 0.038, 0.024, 0.008], n_seg=12,
    ))

    # 5. BIG CORAL-GOLD STAR RIBBON BOW & DAINTY DANGLING GOLDEN STAR CHARMS (proud of hair waves!)
    bow_c = Vector((0.0, 0.292, STANDALONE_HEAD_Z + 0.052))
    parts.extend([
        gcw.add_prim("sphere", "CHR_BowKnot", m_ribbon, loc=bow_c, scale=(0.048, 0.040, 0.044), segments=14, ring_count=10),
        # Central sculpted starlight-gold star clasp over the coral ribbon knot!
        _add_star_5pt("CHR_BowCenterStar", m_star, bow_c + Vector((0.0, 0.038, 0.0)), r_out=0.036, r_in=0.016, thick=0.014, rot_deg=(0, 0, 180)),
    ])
    for sgn in (-1.0, 1.0):
        # Lush sculpted oversized coral-pink satin bow loops (visible from Back, Side-Back & 3/4!)
        parts.append(gcw.add_prim(
            "sphere", f"CHR_BowLoopMain_{sgn}", m_ribbon,
            loc=bow_c + Vector((sgn * 0.122, 0.006, 0.018)),
            rot_deg=(-10, sgn * -16, sgn * 18),
            scale=(0.120, 0.044, 0.074), segments=18, ring_count=12,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"CHR_BowLoopFold_{sgn}", m_ribbon,
            loc=bow_c + Vector((sgn * 0.104, -0.004, -0.016)),
            rot_deg=(-14, sgn * -10, sgn * 12),
            scale=(0.094, 0.036, 0.048), segments=14, ring_count=10,
        ))
        # Gold ribbon edge piping hugging each coral bow wing!
        parts.append(gcw.add_prim(
            "torus", f"CHR_BowGoldTrim_{sgn}", m_star,
            loc=bow_c + Vector((sgn * 0.122, 0.008, 0.018)),
            rot_deg=(80, sgn * -16, sgn * 18),
            scale=(1.0, 0.62, 1.0), major_radius=0.118, minor_radius=0.0095, major_segments=22, minor_segments=8,
        ))
        # Gracefully fluttering coral satin ribbon tails cascading OVER back waves!
        parts.append(shair.build_ribbon_tube(
            f"CHR_BowTail_{sgn}", m_ribbon,
            [
                bow_c + Vector((sgn * 0.028, 0.020, -0.024)),
                bow_c + Vector((sgn * 0.095, 0.070, -0.140)),
                bow_c + Vector((sgn * 0.126, 0.082, -0.285)),
            ],
            [0.028, 0.046, 0.016], [0.010, 0.012, 0.007], n_seg=10,
        ))
        # Dainty Dangling Golden Star Charms suspended CLEARLY PROUD outside back waves!
        c_top = bow_c + Vector((sgn * 0.056, 0.044, -0.032))
        c_mid = bow_c + Vector((sgn * 0.096, 0.084, -0.115))
        c_bot = bow_c + Vector((sgn * 0.122, 0.096, -0.205))
        parts.append(ch.build_loft_tube(f"CHR_StarChain_{sgn}", m_star, [c_top, c_mid, c_bot], [0.0065, 0.0065, 0.0065], n_seg=6))
        parts.append(gcw.add_prim("sphere", f"CHR_ChainBead_{sgn}", m_star, loc=c_mid, radius=0.014, segments=8, ring_count=6))
        parts.append(_add_star_5pt(f"CHR_DangleStar_{sgn}", m_star, c_bot, r_out=0.036, r_in=0.016, thick=0.012, rot_deg=(0, sgn * 10, 180)))

        # Tiny Golden Star Hairpins tucked delicately at front-side temple twists (visible Front & 3/4!)
        parts.append(_add_star_5pt(
            f"CHR_FrontTempleStar_{sgn}", m_star,
            (sgn * 0.214, -0.106, STANDALONE_HEAD_Z + 0.132),
            r_out=0.030, r_in=0.013, thick=0.010, rot_deg=(-12, 0, sgn * -58),
        ))

    return shair.export_standalone_hair_glb(
        parts, "hero_hair_celestial_halfup_ribbon.glb",
        "HeroHair_CelestialHalfUpRibbon", "HeroHair_CelestialHalfUpRibbon_AO",
    )


# ===========================================================================
# 6. assets/models/custom/acc_head_starlight_witch_hat.glb — 34th Hero Headgear
#    Calibrated to exact skin_applier.gd default head socket (matching Round 62 TopHat!):
#      Female: (0, +0.008, 1.465), sc=0.96 | Male: (0, +0.002, 1.485), sc=1.00
#    Style: Enchanted crooked Studio Ghibli starlight witch hat in velvet
#           twilight-indigo w/ wide curved brim, coral-pink satin ribbon band,
#           golden buckle & miniature glowing crescent-moon charm dangling
#           from the crooked pointed tip!
#    Materials: StarWitchHat_* ONLY (100% untinted!)
# ===========================================================================
def build_acc_head_starlight_witch_hat():
    gcw.clear_scene()
    velvet = _gmat("StarWitchHat_VelvetIndigo", (0.14, 0.16, 0.44), roughness=0.68, coat=0.04)
    lining = _gmat("StarWitchHat_DarkLining", (0.09, 0.10, 0.28), roughness=0.74)
    coral = _gmat("StarWitchHat_CoralRibbon", (0.98, 0.42, 0.56), roughness=0.34, coat=0.18)
    gold = _gmat("StarWitchHat_GoldBuckle", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.80, coat=0.22)
    moon_glow = _gmat(
        "StarWitchHat_MoonGlow", (1.00, 0.92, 0.52), roughness=0.12, coat=0.45,
        emission_srgb=(1.00, 0.86, 0.34), emission_strength=1.75,
    )

    # Calibrated seat base: sits deeply flush on BOTH F & M hair crowns while front brim lifts cleanly above eyes!
    tilt_deg = (5.0, -5.0, 0.0)
    tilt_m = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ").to_matrix()
    base_c = Vector((0.006, 0.006, 0.046))

    def hpt(x, y, z):
        return base_c + tilt_m @ Vector((x, y, z))

    def hrot(rx, ry, rz):
        q = (tilt_m @ Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()).to_euler()
        return (math.degrees(q.x), math.degrees(q.y), math.degrees(q.z))

    parts = []

    # 1. INNER DARK VELVET CROWN CUSHION RING (seating deeply flush into hair dome -> 0% scalp gap!)
    parts.append(gcw.add_prim("cyl", "SWH_InnerCushion", lining, loc=hpt(0, 0, -0.018), rot_deg=tilt_deg, radius=0.186, depth=0.064, vertices=32))

    # 2. WIDE CURVED STUDIO GHIBLI WITCH HAT BRIM (undulating brim w/ front arch clear above eyes & gold edge piping!)
    brim_mesh = bpy.data.meshes.new("StarWitchHat_Brim_Mesh")
    brim_obj = bpy.data.objects.new("StarWitchHat_Brim", brim_mesh)
    gcw.link_obj(brim_obj)
    bm = bmesh.new()
    n_seg, n_rad = 44, 6
    rings = []
    for ir in range(n_rad + 1):
        rf = ir / float(n_rad)
        rx = 0.192 + rf * 0.198
        ry = 0.188 + rf * 0.196
        ring = []
        for iseg in range(n_seg):
            a = iseg * math.tau / float(n_seg)
            ca, sa = math.cos(a), math.sin(a)
            # Front (-Y -> sa < 0) lifts gently up (+0.036) so eyes & brows stay 100% clear; sides flare with organic wave!
            front_arch = max(0.0, -sa) * 0.036 * (rf ** 1.15)
            brim_wave = (rf ** 1.45) * (0.016 * math.cos(2.0 * a) - 0.012 * sa + front_arch)
            z_droop = -0.014 * (rf ** 1.3) + brim_wave
            ring.append(bm.verts.new(hpt(ca * rx, sa * ry, 0.010 + z_droop)))
        rings.append(ring)
    for ir in range(n_rad):
        for iseg in range(n_seg):
            ns = (iseg + 1) % n_seg
            bm.faces.new((rings[ir][iseg], rings[ir + 1][iseg], rings[ir + 1][ns], rings[ir][ns]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(brim_mesh)
    bm.free()
    brim_obj.data.materials.append(velvet)
    sol = brim_obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.016
    sol.offset = 0.0
    _apply_mods(brim_obj)
    gcw.set_smooth(brim_obj)
    parts.append(brim_obj)

    # Crisp gold celestial piping hugging the outer wavy edge of the witch brim!
    rim_pts = []
    for iseg in range(n_seg + 1):
        a = (iseg % n_seg) * math.tau / float(n_seg)
        ca, sa = math.cos(a), math.sin(a)
        front_arch = max(0.0, -sa) * 0.036
        brim_wave = 0.016 * math.cos(2.0 * a) - 0.012 * sa + front_arch
        z_droop = -0.014 + brim_wave
        rim_pts.append(hpt(ca * 0.390, sa * 0.384, 0.010 + z_droop))
    parts.append(ch.build_loft_tube("SWH_BrimGoldPipe", gold, rim_pts, [0.009] * len(rim_pts), n_seg=8))

    # 3. CROOKED POINTED VELVET WITCH SPIRE (bent playfully sideways & back w/ soft cloth fold creases!)
    cone_rings = [
        ((0.000, 0.000, 0.005), 0.194, 0.190),
        ((0.000, 0.002, 0.068), 0.178, 0.174),
        ((-0.010, 0.010, 0.145), 0.146, 0.142),
        ((-0.038, 0.030, 0.232), 0.112, 0.110),
        ((-0.094, 0.070, 0.318), 0.072, 0.070),
        ((-0.168, 0.125, 0.382), 0.034, 0.034),
        ((-0.236, 0.178, 0.358), 0.014, 0.014),
        ((-0.264, 0.200, 0.320), 0.004, 0.004),
    ]
    cone_mesh = bpy.data.meshes.new("SWH_CrookedCone_Mesh")
    cone_obj = bpy.data.objects.new("SWH_CrookedCone", cone_mesh)
    gcw.link_obj(cone_obj)
    bm = bmesh.new()
    n_cseg = 32
    c_rings = []
    for ri, (c_xyz, rx_c, ry_c) in enumerate(cone_rings):
        cp = Vector(c_xyz)
        if ri < len(cone_rings) - 1:
            tang = (Vector(cone_rings[ri + 1][0]) - cp).normalized()
        else:
            tang = (cp - Vector(cone_rings[ri - 1][0])).normalized()
        fwd_r = Vector((0.0, 1.0, 0.0))
        if abs(tang.dot(fwd_r)) > 0.92:
            fwd_r = Vector((1.0, 0.0, 0.0))
        side_x = fwd_r.cross(tang).normalized()
        side_y = tang.cross(side_x).normalized()
        # Soft Ghibli witch-hat fabric pinch fold near mid-crook (ri == 3,4)
        fold = 0.010 if ri in (3, 4) else 0.0
        ring = []
        for s in range(n_cseg):
            a = s * math.tau / float(n_cseg)
            pinch = 1.0 - fold * math.cos(3.0 * a)
            p_loc = cp + side_x * (math.cos(a) * rx_c * pinch) + side_y * (math.sin(a) * ry_c * pinch)
            ring.append(bm.verts.new(hpt(p_loc.x, p_loc.y, p_loc.z)))
        c_rings.append(ring)
    for ri in range(len(c_rings) - 1):
        r0, r1 = c_rings[ri], c_rings[ri + 1]
        for s in range(n_cseg):
            ns = (s + 1) % n_cseg
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    bm.faces.new(c_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cone_mesh)
    bm.free()
    cone_obj.data.materials.append(velvet)
    gcw.set_smooth(cone_obj)
    parts.append(cone_obj)

    # 4. CORAL-PINK SATIN RIBBON BAND + GOLDEN STAR BUCKLE + STAR APPLIQUES!
    band_prof = [
        (0.198, 0.012),
        (0.191, 0.040),
        (0.184, 0.070),
    ]
    band_obj = ch.build_lathe_shell("SWH_CoralBand", coral, band_prof, n_seg=36, scale_y=0.98)
    for v in band_obj.data.vertices:
        v.co = hpt(v.co.x, v.co.y, v.co.z)
    band_obj.data.update()
    parts.append(band_obj)
    parts.append(gcw.add_prim("torus", "SWH_BandPipeLo", gold, loc=hpt(0, 0, 0.014), rot_deg=tilt_deg, scale=(1.0, 0.98, 1.0), major_radius=0.198, minor_radius=0.008, major_segments=34, minor_segments=8))
    parts.append(gcw.add_prim("torus", "SWH_BandPipeHi", gold, loc=hpt(0, 0, 0.068), rot_deg=tilt_deg, scale=(1.0, 0.98, 1.0), major_radius=0.184, minor_radius=0.008, major_segments=34, minor_segments=8))

    # Ornate Golden Buckle & Starlight Gem on Front-Left of Coral Ribbon Band!
    bk_loc = hpt(-0.044, -0.188, 0.042)
    bk_rot = hrot(4, 0, -14)
    parts.extend([
        gcw.add_prim("cube", "SWH_BuckleOuter", gold, loc=bk_loc, rot_deg=bk_rot, scale=(0.068, 0.018, 0.060)),
        gcw.add_prim("cube", "SWH_BuckleInner", coral, loc=bk_loc + tilt_m @ Vector((-0.002, -0.006, 0.0)), rot_deg=bk_rot, scale=(0.040, 0.014, 0.036)),
        _add_star_5pt("SWH_BuckleStar", gold, bk_loc + tilt_m @ Vector((0.056, 0.010, 0.002)), r_out=0.024, r_in=0.011, thick=0.010, rot_deg=hrot(4, 0, 12)),
    ])

    # Tiny golden star appliques twinkling around the velvet spire!
    for si, (sx, sy, sz, srot, srad) in enumerate([
        (0.095, -0.138, 0.145, hrot(-10, 8, 32), 0.024),
        (-0.118, -0.088, 0.195, hrot(-8, -12, -52), 0.020),
        (0.040, 0.148, 0.165, hrot(12, 0, 168), 0.022),
        (-0.042, -0.042, 0.285, hrot(-16, -10, -24), 0.018),
    ]):
        parts.append(_add_star_5pt(f"SWH_ConeStar_{si}", gold, hpt(sx, sy, sz), r_out=srad, r_in=srad * 0.45, thick=0.009, rot_deg=srot))

    # 5. MINIATURE GLOWING CRESCENT-MOON CHARM DANGLING FROM THE CROOKED POINTED TIP!
    tip_p = hpt(-0.264, 0.200, 0.320)
    drop_p = tip_p + Vector((0.0, 0.0, -0.082))
    parts.extend([
        gcw.add_prim("torus", "SWH_TipRing", gold, loc=tip_p, rot_deg=(0, 90, 0), major_radius=0.018, minor_radius=0.0055, major_segments=12, minor_segments=6),
        _add_strut("SWH_MoonChain", gold, tip_p + Vector((0, 0, -0.010)), drop_p + Vector((0, 0, 0.040)), radius=0.0055, vertices=6),
        gcw.add_prim("sphere", "SWH_MoonBail", gold, loc=drop_p + Vector((0, 0, 0.044)), radius=0.012, segments=8, ring_count=6),
        _add_crescent_moon("SWH_DanglingMoon", moon_glow, drop_p, r_out=0.056, thick=0.016, rot_deg=(0, 0, -28), tilt_z=22.0),
    ])

    gcw.export_static_glb(
        parts, "acc_head_starlight_witch_hat.glb", "AccStarlightWitchHat_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("glow",),
    )


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_cloud_sheep.glb — 19th Plush Chicken Costume
#    Modeled & audited OVERLAID on chicken_royal.glb WITH 3-lobe red comb left visible ->
#    0% comb poke-through!
#    Style: Chiikawa-plush Fluffy Sky-Cloud Lamb Hoodie onesie — super-fluffy scalloped
#           pastel-cream cloud-wool rounded onesie, full puffy sheep hood w/ cute
#           droopy pastel-pink inner-lined lamb ears & tiny golden cloud-star brow
#           completely swallowing the red comb cleanly, sky-blue pastel collar w/
#           shiny golden bell & puffy fleece cuffs!
#    Materials: CloudSheep_* ONLY (100% untinted!)
# ===========================================================================
def _build_chicken_cloud_shell(name, mat_wool, z_min=0.245, z_max=1.095, dr_fn=None, segs=72, rings=46, solid_thick=0.026):
    """Super-fluffy rounded cloud-lamb fleece onesie shell hugging chicken_royal.glb w/ clean face, wing & rear tail cutouts."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_wool)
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
            dr = dr_fn(v_use, ang_use) if dr_fn else 0.048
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


def build_chicken_outfit_cloud_sheep():
    gcw.clear_scene()
    cloud_wool = _gmat("CloudSheep_CloudWool", (0.99, 0.97, 0.93), roughness=0.86, spec=0.16)
    wool_warm = _gmat("CloudSheep_WoolWarm", (0.95, 0.91, 0.84), roughness=0.88, spec=0.14)
    lamb_pink = _gmat("CloudSheep_LambPink", (0.99, 0.66, 0.78), roughness=0.54, coat=0.06)
    sky_collar = _gmat("CloudSheep_SkyCollar", (0.46, 0.82, 0.98), roughness=0.46, coat=0.12)
    gold_bell = _gmat("CloudSheep_GoldBell", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.78, coat=0.24)
    star_glow = _gmat(
        "CloudSheep_CloudStarGlow", (1.00, 0.92, 0.56), roughness=0.14, coat=0.35,
        emission_srgb=(1.00, 0.88, 0.40), emission_strength=1.10,
    )
    hood_eye = _gmat("CloudSheep_HoodEye", (0.10, 0.09, 0.12), roughness=0.22, coat=0.30)

    parts = []

    # 1. SUPER-FLUFFY SCALLOPED PASTEL-CREAM CLOUD-WOOL ROUNDED ONESIE SHELL
    def dr_sheep(v, ang):
        # Gentle organic fluffy wool billow across belly & sides
        return 0.048 + 0.026 * math.sin(v * math.pi) + 0.008 * math.cos(ang * 6.0)

    parts.append(_build_chicken_cloud_shell(
        "CloudSheepShell", cloud_wool, z_min=0.245, z_max=1.095,
        dr_fn=dr_sheep, segs=72, rings=46, solid_thick=0.026,
    ))
    # Fluffy scalloped cumulus cloud-wool trim framing the face oval & lower onesie hem!
    parts.append(cfo.build_face_window_collar("CloudSheepFaceTrim", wool_warm, radius=0.048, z_min=0.245, z_max=1.095, dr_fn=dr_sheep))
    parts.append(cfo.build_body_ring_torus("CloudSheepBotRim", wool_warm, z_center=0.256, rad_tube=0.036, dr=0.056, n_u=52))

    # Soft overlapping scalloped cloud-wool hem ruffles (continuous fluffy fleece skirt + cute fluffy tail cloud!)
    for pi in range(16):
        pa = pi * math.tau / 16.0
        pp = cfo.chicken_egg_pt(0.145, pa, dr=0.082)
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepHemPuff_{pi}", cloud_wool if pi % 2 == 0 else wool_warm,
            loc=pp, scale=(0.092, 0.088, 0.072), segments=12, ring_count=8,
        ))
    # Secondary overlapping scalloped fleece cloud row hugging smoothly above lower hem (zero isolated polka-dots!)
    for pi in range(14):
        pa = (pi + 0.5) * math.tau / 14.0
        pp = cfo.chicken_egg_pt(0.225, pa, dr=0.068)
        # Skip front face oval area
        ruv, _, _ = cfo.face_oval_ruv(pa, pp.z, 0.88, 0.30, 0.812)
        if ruv < 1.05:
            continue
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepMidRuffle_{pi}", cloud_wool,
            loc=pp, scale=(0.105, 0.095, 0.062), segments=12, ring_count=8,
        ))

    # Puffy Fleece Wing Cuffs & Rear Fluffy Sheep Tail Puff Collar!
    parts.extend(cfo.build_wing_cuffs("CloudSheepWingCuff", cloud_wool, radius=0.048, dr_side=0.056))
    for w_sgn in (-1.0, 1.0):
        for wi in range(6):
            wa = wi * math.tau / 6.0
            parts.append(gcw.add_prim(
                "sphere", f"CloudSheepWingPuff_{int(w_sgn)}_{wi}", wool_warm,
                loc=(w_sgn * (0.375 + 0.056), 0.01 + math.cos(wa) * 0.125, 0.62 + math.sin(wa) * 0.115),
                radius=0.054, segments=10, ring_count=6,
            ))
    tail_cuff_pts = [Vector((math.cos(ti * math.tau / 20.0) * 0.170, 0.394, 0.440 + math.sin(ti * math.tau / 20.0) * 0.136)) for ti in range(20)]
    parts.append(gcw.build_loft_rings(
        "CloudSheepTailCuff", cloud_wool,
        [
            [
                tail_cuff_pts[i] + Vector((
                    math.cos(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.040,
                    math.sin(s * math.tau / 10.0) * 0.042,
                    math.sin(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.040,
                ))
                for s in range(10)
            ]
            for i in range(20)
        ],
        closed_caps=False, cyclic_u=True,
    ))

    # 2. SKY-BLUE PASTEL COLLAR WITH A SHINY GOLDEN BELL (below chicken wattle/beak window at front throat!)
    for ci in range(12):
        ca = -math.pi * 0.5 + (-0.95 + 1.90 * ci / 11.0)
        cp = cfo.chicken_egg_pt(0.415, ca, dr=0.088)
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepCollarRuffle_{ci}", sky_collar,
            loc=cp, rot_deg=(0, 0, math.degrees(ca + math.pi * 0.5)),
            scale=(0.068, 0.046, 0.052), segments=12, ring_count=8,
        ))
    # Wrapping sky-blue pastel neck ribbon around upper chest/collar
    parts.append(cfo.build_body_ring_torus("CloudSheepCollarBand", sky_collar, z_center=0.565, rad_tube=0.028, dr=0.072, n_u=48))
    # Shiny Golden Sheep Bell & Ribbon Bow at center chest!
    p_bell_top = cfo.chicken_egg_pt(0.405, -math.pi * 0.5, dr=0.118)
    parts.extend([
        gcw.add_prim("sphere", "CloudSheepBellBowL", sky_collar, loc=p_bell_top + Vector((-0.052, -0.008, 0.012)), rot_deg=(0, -14, -18), scale=(0.052, 0.024, 0.036), segments=12, ring_count=8),
        gcw.add_prim("sphere", "CloudSheepBellBowR", sky_collar, loc=p_bell_top + Vector((0.052, -0.008, 0.012)), rot_deg=(0, 14, 18), scale=(0.052, 0.024, 0.036), segments=12, ring_count=8),
        gcw.add_prim("torus", "CloudSheepBellRing", gold_bell, loc=p_bell_top + Vector((0.0, -0.018, -0.018)), rot_deg=(90, 0, 0), major_radius=0.022, minor_radius=0.007, major_segments=14, minor_segments=6),
        gcw.add_prim("sphere", "CloudSheepGoldBell", gold_bell, loc=p_bell_top + Vector((0.0, -0.026, -0.064)), scale=(0.054, 0.054, 0.052), segments=16, ring_count=10),
        gcw.add_prim("torus", "CloudSheepBellBelt", gold_bell, loc=p_bell_top + Vector((0.0, -0.026, -0.064)), major_radius=0.054, minor_radius=0.009, major_segments=18, minor_segments=6),
    ])

    # 3. FULL PUFFY CLOUD-LAMB HOOD (Z = 0.96..1.39 + cloud wool puffs up to 1.44 -> 100% SWALLOWS 3-LOBE RED COMB!)
    hood_prof = [
        (0.304, 0.960),
        (0.302, 1.025),
        (0.296, 1.090),
        (0.286, 1.155),
        (0.268, 1.215),
        (0.240, 1.272),
        (0.198, 1.322),
        (0.138, 1.362),
        (0.068, 1.384),
        (0.010, 1.392),
    ]
    hood_dome = ch.build_lathe_shell("CloudSheepHoodDome", cloud_wool, hood_prof, n_seg=36, scale_y=0.98)
    for v in hood_dome.data.vertices:
        v.co.y -= 0.010
    hood_dome.data.update()
    parts.append(hood_dome)
    parts.append(cfo.build_body_ring_torus("CloudSheepHoodCollarSeam", cloud_wool, z_center=0.985, rad_tube=0.036, dr=0.058, n_u=44))

    # Puffy Scalloped Cumulus Cloud-Wool Tufts crowning the sheep hood top & brow!
    hood_puffs = [
        (0.0, -0.01, 1.395, 0.115),
        (-0.10, -0.08, 1.355, 0.098), (0.10, -0.08, 1.355, 0.098),
        (-0.12, 0.08, 1.345, 0.098), (0.12, 0.08, 1.345, 0.098),
        (0.0, -0.14, 1.335, 0.094), (0.0, 0.15, 1.325, 0.098),
        (-0.18, -0.16, 1.265, 0.086), (0.18, -0.16, 1.265, 0.086),
        (-0.22, 0.00, 1.245, 0.090), (0.22, 0.00, 1.245, 0.090),
        (-0.18, 0.16, 1.245, 0.088), (0.18, 0.16, 1.245, 0.088),
        (0.0, 0.24, 1.205, 0.092),
    ]
    for hi, (hx, hy, hz, hrad) in enumerate(hood_puffs):
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepCrownPuff_{hi}", cloud_wool if hi % 3 != 1 else wool_warm,
            loc=(hx, hy, hz), scale=(hrad, hrad * 0.96, hrad * 0.88), segments=14, ring_count=10,
        ))

    # 4. CUTE DROOPY PASTEL-PINK INNER-LINED LAMB EARS ON BOTH SIDES OF HOOD!
    for sgn in (-1.0, 1.0):
        ear_root = Vector((sgn * 0.268, -0.015, 1.195))
        # Plump cream cloud-wool outer droopy lamb ear
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepEarOuter_{int(sgn)}", cloud_wool,
            loc=ear_root + Vector((sgn * 0.098, -0.012, -0.072)),
            rot_deg=(10, sgn * 34, sgn * -12),
            scale=(0.084, 0.056, 0.138), segments=16, ring_count=10,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepEarPuffTip_{int(sgn)}", wool_warm,
            loc=ear_root + Vector((sgn * 0.136, -0.014, -0.155)),
            scale=(0.056, 0.044, 0.058), segments=12, ring_count=8,
        ))
        # Cute concave-style pastel-pink inner lamb ear lining facing front/down!
        parts.append(gcw.add_prim(
            "sphere", f"CloudSheepEarInnerPink_{int(sgn)}", lamb_pink,
            loc=ear_root + Vector((sgn * 0.088, -0.050, -0.076)),
            rot_deg=(10, sgn * 34, sgn * -12),
            scale=(0.056, 0.028, 0.104), segments=14, ring_count=10,
        ))

    # 5. TINY GOLDEN CLOUD-STAR BROW + CUTE LAMB EYES & BLUSH ON HOOD FOREHEAD (Z = 1.20..1.29)
    # Fluffy mini sky-blue/cream cumulus cloud puff + crisp golden 5-point star emblem on center brow!
    cb_c = Vector((0.0, -0.268, 1.245))
    parts.extend([
        gcw.add_prim("sphere", "CloudSheepBrowCloudC", sky_collar, loc=cb_c, scale=(0.062, 0.028, 0.044), segments=12, ring_count=8),
        gcw.add_prim("sphere", "CloudSheepBrowCloudL", sky_collar, loc=cb_c + Vector((-0.046, 0.008, -0.006)), scale=(0.044, 0.024, 0.034), segments=10, ring_count=6),
        gcw.add_prim("sphere", "CloudSheepBrowCloudR", sky_collar, loc=cb_c + Vector((0.046, 0.008, -0.006)), scale=(0.044, 0.024, 0.034), segments=10, ring_count=6),
        _add_star_5pt("CloudSheepBrowStarRim", gold_bell, cb_c + Vector((0.0, -0.024, 0.004)), r_out=0.046, r_in=0.021, thick=0.015, rot_deg=(-12, 0, 0)),
        _add_star_5pt("CloudSheepBrowStar", star_glow, cb_c + Vector((0.0, -0.030, 0.004)), r_out=0.030, r_in=0.014, thick=0.012, rot_deg=(-12, 0, 0)),
    ])
    # Cute dark sheep hood eyes & soft pink blush cheeks flanking the cloud-star brow!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("sphere", f"CloudSheepHoodEye_{int(sgn)}", hood_eye, loc=(sgn * 0.118, -0.236, 1.198), scale=(0.026, 0.018, 0.030), segments=12, ring_count=8),
            gcw.add_prim("sphere", f"CloudSheepHoodBlush_{int(sgn)}", lamb_pink, loc=(sgn * 0.168, -0.202, 1.164), rot_deg=(0, 0, sgn * 32), scale=(0.032, 0.016, 0.020), segments=10, ring_count=6),
        ])

    gcw.export_static_glb(
        parts, "chicken_outfit_cloud_sheep.glb", "ChickenOutfitCloudSheep_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("glow",),
    )


# ===========================================================================
# 8. assets/models/custom/mount_hair_cloud_puff_curls.glb — 13th Pony Hairstyle
#    Modeled & audited OVERLAID on Horse_White.glb -> 0% ear/eye clipping!
#    Style: Dreamy voluminous pastel cumulus-cloud puff curls & swept bangs
#           accented w/ tiny golden star pins & iridescent pearl crescent clips!
#    Materials: Hair (tintable!) + CloudMane_* (untinted stars & pearl clips!)
# ===========================================================================
def build_mount_hair_cloud_puff_curls():
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.76, 0.83, 0.99), roughness=0.44, coat=0.14)
    m_gold_star = gmounts.make_mat("CloudMane_GoldStar", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.78, coat=0.24)
    m_pearl = gmounts.make_mat(
        "CloudMane_PearlCrescent", (0.88, 0.96, 1.00), roughness=0.10, coat=0.75,
        emission_srgb=(0.76, 0.92, 1.00), emission_strength=0.45,
    )
    m_pastel_rib = gmounts.make_mat("CloudMane_PastelBlue", (0.64, 0.86, 0.99), roughness=0.42, coat=0.16)

    parts = []

    # 1. Seamless Watertight Cranial Hood (ear roots at (+-0.40, -1.24, 2.98) & unicorn horn dimple respected!)
    parts.append(gmounts.add_cranial_hair_shell(
        "CloudMane_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=142.0,
        r_pad=0.040,
        thickness=0.048,
        nape_flare=0.20,
        nape_curl=0.036,
        horn_dimple=0.022,
        center_part_notch_deg=6.0,
    ))

    # 2. VOLUMINOUS SWEPT CUMULUS-CLOUD FORELOCK BANGS (strictly Z >= 2.78 -> 0% eye clipping!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        bang_curls = [
            ((side * 0.04, -1.52, 3.18), (side * 0.20, -2.00, 3.04), (side * 0.36, -2.06, 2.90), (side * 0.46, -1.94, 2.82), 0.140),
            ((side * 0.12, -1.48, 3.14), (side * 0.36, -1.92, 3.00), (side * 0.54, -1.92, 2.84), (side * 0.64, -1.76, 2.78), 0.138),
            ((side * 0.20, -1.44, 3.08), (side * 0.50, -1.78, 2.94), (side * 0.66, -1.72, 2.78), (side * 0.72, -1.56, 2.66), 0.128),
        ]
        for bi, (p0, p1, p2, p3, rad) in enumerate(bang_curls):
            parts.append(gmounts.add_path_loft(
                f"CloudMane_SweptBang_{tag}_{bi}", m_hair,
                [(p0, rad * 0.85, rad * 0.74), (p1, rad, rad * 0.84), (p2, rad * 0.94, rad * 0.80), (p3, rad * 0.42, rad * 0.36)],
                n_seg=12, closed_caps=True,
            ))
        # Plump pillowy cumulus puff curls nestled along upper forehead sweep!
        for pi, (px, py, pz, pr) in enumerate([
            (side * 0.24, -1.98, 3.06, 0.165),
            (side * 0.46, -1.86, 2.96, 0.155),
            (side * 0.62, -1.66, 2.84, 0.140),
        ]):
            parts.append(gmounts.add_sphere(f"CloudMane_BangPuff_{tag}_{pi}", m_hair, (px, py, pz), scale=(pr, pr * 0.94, pr * 0.88), segs=14, rings=10, apply_loc=True))

    # 3. DREAMY VOLUMINOUS CUMULUS-CLOUD PUFF CURLS CASCADING DOWN BOTH SIDES OF NECK (0% ear clipping!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Two billowing cloud-curl ribbons per side behind ears (starting strictly at Y >= -1.16, Z <= 2.86 -> clears ears!)
        side_curls = [
            [
                ((side * 0.62, -1.16, 2.82), 0.185, 0.175),
                ((side * 0.82, -1.04, 2.46), 0.235, 0.220),
                ((side * 0.76, -0.92, 2.12), 0.230, 0.215),
                ((side * 0.86, -0.78, 1.80), 0.210, 0.195),
                ((side * 0.78, -0.68, 1.50), 0.085, 0.078),
            ],
            [
                ((side * 0.56, -0.92, 2.84), 0.195, 0.185),
                ((side * 0.74, -0.74, 2.42), 0.240, 0.225),
                ((side * 0.68, -0.60, 2.04), 0.225, 0.210),
                ((side * 0.76, -0.46, 1.66), 0.185, 0.175),
                ((side * 0.66, -0.36, 1.44), 0.075, 0.070),
            ],
        ]
        for ci, cpts in enumerate(side_curls):
            parts.append(gmounts.add_path_loft(f"CloudMane_SideCurl_{tag}_{ci}", m_hair, cpts, n_seg=14, closed_caps=True))

        # Sculpted Cumulus Cloud-Puff Lobes layering along side curl cascades!
        cloud_lobes = [
            (side * 0.76, -1.08, 2.66, 0.195),
            (side * 0.88, -0.96, 2.38, 0.225),
            (side * 0.82, -0.80, 2.08, 0.220),
            (side * 0.90, -0.68, 1.78, 0.195),
            (side * 0.72, -0.66, 2.52, 0.205),
            (side * 0.78, -0.48, 2.16, 0.210),
            (side * 0.74, -0.36, 1.82, 0.185),
        ]
        for li, (lx, ly, lz, lrad) in enumerate(cloud_lobes):
            parts.append(gmounts.add_sphere(
                f"CloudMane_SideCloudPuff_{tag}_{li}", m_hair,
                (lx, ly, lz), scale=(lrad, lrad * 0.94, lrad * 0.92),
                segs=14, rings=10, apply_loc=True,
            ))

    # 4. VOLUMINOUS BACK-NECK CUMULUS CLOUD MANE CREST (riding proudly outside Horse_White neck!)
    parts.append(gmounts.add_path_loft("CloudMane_BackCrestCore", m_hair, [
        ((0.0, -0.62, 2.94), 0.24, 0.20),
        ((0.0, -0.30, 2.58), 0.28, 0.24),
        ((0.0, -0.06, 2.20), 0.27, 0.23),
        ((0.0, 0.10, 1.82), 0.22, 0.19),
        ((0.0, 0.18, 1.50), 0.09, 0.08),
    ], n_seg=14, closed_caps=True))
    for bi, (bx, by, bz, brad) in enumerate([
        (0.0, -0.48, 2.86, 0.23), (-0.18, -0.38, 2.66, 0.20), (0.18, -0.38, 2.66, 0.20),
        (0.0, -0.18, 2.42, 0.25), (-0.22, -0.10, 2.22, 0.21), (0.22, -0.10, 2.22, 0.21),
        (0.0, 0.04, 2.02, 0.23), (-0.16, 0.12, 1.76, 0.19), (0.16, 0.12, 1.76, 0.19),
        (0.0, 0.18, 1.58, 0.17),
    ]):
        parts.append(gmounts.add_sphere(f"CloudMane_BackPuff_{bi}", m_hair, (bx, by, bz), scale=(brad, brad * 0.94, brad * 0.92), segs=14, rings=10, apply_loc=True))

    # 5. TINY GOLDEN STAR PINS & IRIDESCENT PEARL CRESCENT CLIPS (w/ crisp gold bezels so they pop vividly!)
    # Center forehead iridescent pearl crescent moon + twin golden star brow pins!
    parts.append(_add_crescent_moon("CloudMane_BrowCrescentRim", m_gold_star, (0.0, -2.12, 3.09), r_out=0.165, thick=0.040, rot_deg=(-16, 0, 0), tilt_z=24.0))
    parts.append(_add_crescent_moon("CloudMane_BrowCrescent", m_pearl, (0.0, -2.14, 3.09), r_out=0.145, thick=0.046, rot_deg=(-16, 0, 0), tilt_z=24.0))
    parts.append(gmounts.add_sphere("CloudMane_BrowPearlTop", m_pearl, (0.0, -2.10, 3.22), scale=(0.048, 0.044, 0.048), segs=12, rings=8, apply_loc=True))
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Tiny golden star hairpins nestled along the swept cloud-puff bangs!
        parts.append(_add_star_5pt(
            f"CloudMane_BangStarPin_{tag}", m_gold_star,
            (side * 0.34, -2.02, 3.02), r_out=0.098, r_in=0.045, thick=0.032,
            rot_deg=(-18, 0, side * -26),
        ))
        parts.append(gmounts.add_sphere(
            f"CloudMane_BangPearlDot_{tag}", m_pearl,
            (side * 0.54, -1.86, 2.94), scale=(0.048, 0.048, 0.048), segs=10, rings=8, apply_loc=True,
        ))
        # Iridescent pearl crescent clip & golden star pin below ears on the cascading cumulus side curls!
        parts.append(_add_crescent_moon(
            f"CloudMane_SideCrescentRim_{tag}", m_gold_star,
            (side * 0.87, -1.04, 2.66), r_out=0.132, thick=0.034,
            rot_deg=(0, side * 10, side * 84), tilt_z=18.0,
        ))
        parts.append(_add_crescent_moon(
            f"CloudMane_SideCrescent_{tag}", m_pearl,
            (side * 0.89, -1.04, 2.66), r_out=0.115, thick=0.040,
            rot_deg=(0, side * 10, side * 84), tilt_z=18.0,
        ))
        parts.append(gmounts.add_sphere(
            f"CloudMane_SideRibbonKnot_{tag}", m_pastel_rib,
            (side * 0.94, -0.96, 2.38), scale=(0.064, 0.058, 0.058), segs=12, rings=8, apply_loc=True,
        ))
        parts.append(_add_star_5pt(
            f"CloudMane_SideStar_{tag}", m_gold_star,
            (side * 0.98, -0.98, 2.38), r_out=0.088, r_in=0.040, thick=0.030,
            rot_deg=(0, 0, side * 92),
        ))
        parts.append(_add_star_5pt(
            f"CloudMane_LowerCurlStar_{tag}", m_gold_star,
            (side * 0.96, -0.78, 1.98), r_out=0.072, r_in=0.033, thick=0.026,
            rot_deg=(0, 0, side * 88),
        ))
        parts.append(gmounts.add_sphere(
            f"CloudMane_LowerPearl_{tag}", m_pearl,
            (side * 0.98, -0.68, 1.78), scale=(0.048, 0.048, 0.048), segs=10, rings=8, apply_loc=True,
        ))

    # Back-neck crest crescent clip & golden star pins!
    parts.append(_add_crescent_moon("CloudMane_BackCrescent", m_pearl, (0.0, 0.05, 2.52), r_out=0.125, thick=0.040, rot_deg=(-18, 0, 180), tilt_z=20.0))
    parts.append(_add_star_5pt("CloudMane_BackStarL", m_gold_star, (-0.18, 0.04, 2.26), r_out=0.078, r_in=0.035, thick=0.028, rot_deg=(-14, 0, 165)))
    parts.append(_add_star_5pt("CloudMane_BackStarR", m_gold_star, (0.18, 0.04, 2.26), r_out=0.078, r_in=0.035, thick=0.028, rot_deg=(-14, 0, -165)))

    hair_obj = gmounts.join_objects(parts, "MountHair_CloudPuffCurls")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_cloud_puff_curls.glb"), "MountHairCloudPuffCurls_AO", 512)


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
        (os.path.join(CUSTOM_DIR, "ghibli_wishing_well_fountain.glb"), 0, lambda n: n.startswith("WishingWell_"), "WishingWell_*"),
        (os.path.join(CUSTOM_DIR, "ghibli_sky_glider_ring.glb"), 0, lambda n: n.startswith("SkyRing_"), "SkyRing_*"),
        (os.path.join(FEMALE_DIR, "KikiSkyStarWitch.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(MALE_DIR, "PazuSkyNavigator.glb"), 21, lambda n: n.startswith("Hero_"), "Hero_*"),
        (os.path.join(CUSTOM_DIR, "hero_hair_celestial_halfup_ribbon.glb"), 0, lambda n: n in ("Hero_Hair", "HairAcc_SkyRibbon", "HairAcc_SkyStar"), "Hero_Hair/HairAcc_Sky*"),
        (os.path.join(CUSTOM_DIR, "acc_head_starlight_witch_hat.glb"), 0, lambda n: n.startswith("StarWitchHat_"), "StarWitchHat_*"),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_cloud_sheep.glb"), 0, lambda n: n.startswith("CloudSheep_"), "CloudSheep_*"),
        (os.path.join(CUSTOM_DIR, "mount_hair_cloud_puff_curls.glb"), 0, lambda n: n == "Hair" or n.startswith("CloudMane_"), "Hair/CloudMane_*"),
    ]
    all_ok = True
    print("\n================ ROUND 64 GLTF JSON AUDIT ================")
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
# SILENT CYCLES OPTIX PASS 2 VISUAL AUDIT CONTACT SHEETS (%TEMP%/r64_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.89, 0.86), sun_mode=False, twilight=False):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R64AuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 0.78 if twilight else (1.05 if sun_mode else 1.12)

    if sun_mode:
        sun_d = bpy.data.lights.new("SunKey", "SUN")
        sun_d.energy = 2.45 if twilight else 2.85
        sun_d.color = (1.0, 0.94, 0.84) if twilight else (1.0, 0.95, 0.84)
        sun = bpy.data.objects.new("SunKey", sun_d)
        sun.rotation_euler = (math.radians(44), math.radians(14), math.radians(-26))
        scene.collection.objects.link(sun)

        fill_d = bpy.data.lights.new("FillArea", "AREA")
        fill_d.energy = 1050.0
        fill_d.size = 10.0
        fill_d.color = (0.84, 0.91, 1.0)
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


def render_sheet_1_wishing_well():
    """Sheet 1: ghibli_wishing_well_fountain.glb — Front-3/4 (-28 deg) | Front (0 deg) | Side-3/4 (-118 deg)."""
    scene = _setup_studio_scene((0.56, 0.72, 0.88), sun_mode=True, twilight=False)
    ground_mat = _gmat("AuditGround_Well", (0.44, 0.56, 0.34), roughness=0.84)
    _add_box("AuditFloor", ground_mat, -22.0, 22.0, -14.0, 14.0, -0.50, 0.0, bevel_w=0.0)

    glb_path = os.path.join(CUSTOM_DIR, "ghibli_wishing_well_fountain.glb")
    slots = [(-3.65, 0.0, -28.0), (0.0, -0.25, 0.0), (3.65, 0.0, -118.0)]
    for idx, (gx, gy, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"WellSlot_{idx}", None)
        slot.location = (gx, gy, 0.0)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(glb_path, slot)

    cam_d = bpy.data.cameras.new("WellCam")
    cam_d.lens = 38.0
    cam = bpy.data.objects.new("WellCam", cam_d)
    cam.location = Vector((0.0, -10.6, 4.95))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=44, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 860
    out_png = os.path.join(PREVIEW_DIR, "sheet1_wishing_well_fountain.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND64] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_sky_glider_ring():
    """Sheet 2: ghibli_sky_glider_ring.glb — Straight-On +Z/-Z Open Flight Hole Check (0 deg) | 3/4 (-36 deg) | Edge-Side (-82 deg)."""
    scene = _setup_studio_scene((0.32, 0.46, 0.72), sun_mode=True, twilight=False)
    glb_path = os.path.join(CUSTOM_DIR, "ghibli_sky_glider_ring.glb")
    slots = [(-6.2, 0.0, 0.0), (0.0, 0.0, -36.0), (6.2, 0.0, -80.0)]
    for idx, (gx, gy, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"RingSlot_{idx}", None)
        slot.location = (gx, gy, 0.0)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(glb_path, slot)

    cam_d = bpy.data.cameras.new("RingCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 19.5
    cam = bpy.data.objects.new("RingCam", cam_d)
    cam.location = Vector((0.0, -16.0, 0.0))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=44, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 860
    out_png = os.path.join(PREVIEW_DIR, "sheet2_sky_glider_ring.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND64] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_heroes_and_witch_hat():
    """Sheet 3: KikiSkyStarWitch (top) & PazuSkyNavigator (bottom):
    Col 1: Front Bare | Col 2: Back-3/4 Bare (verifies Kiki star cloak & Pazu clean back!)
    Col 3: Front w/ acc_head_starlight_witch_hat | Col 4: 3/4-Back w/ acc_head_starlight_witch_hat!"""
    scene = _setup_studio_scene((0.90, 0.89, 0.86))
    ped_mat = _gmat("R64HeroPed", (0.76, 0.71, 0.62), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "KikiSkyStarWitch.glb")
    male_glb = os.path.join(MALE_DIR, "PazuSkyNavigator.glb")
    hat_glb = os.path.join(CUSTOM_DIR, "acc_head_starlight_witch_hat.glb")

    col_specs = [
        (-2.05, 0.0, False),
        (-0.68, 148.0, False),
        (0.68, -22.0, True),
        (2.05, 138.0, True),
    ]

    for r_idx, (gz, h_glb, is_male) in enumerate([(0.96, fem_glb, False), (-1.08, male_glb, True)]):
        for c_idx, (gx, yaw, add_hat) in enumerate(col_specs):
            slot = bpy.data.objects.new(f"HeroSlot_{r_idx}_{c_idx}", None)
            slot.location = (gx, 0.0, gz)
            slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
            scene.collection.objects.link(slot)
            _, h_objs = _import_glb_under_parent(h_glb, slot)
            _reset_armatures_to_rest(h_objs)
            if add_hat:
                _hide_nodes_by_substr(h_objs, ["HeroTiara", "TiaraGem"])
                h_loc = WITCH_HAT_M_SOCKET_BL if is_male else WITCH_HAT_F_SOCKET_BL
                h_sc = WITCH_HAT_M_SCALE if is_male else WITCH_HAT_F_SCALE
                _import_glb_under_parent(hat_glb, slot, loc=h_loc, scale=h_sc)
            gcw.add_prim("cyl", f"HeroPed_{r_idx}_{c_idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("OutfitCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 6.25
    cam = bpy.data.objects.new("OutfitCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1220
    out_png = os.path.join(PREVIEW_DIR, "sheet3_heroes_and_witch_hat.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND64] Rendered Sheet 3 -> {out_png}")


def render_sheet_4_hero_hair_celestial():
    """Sheet 4: hero_hair_celestial_halfup_ribbon.glb overlaid on BOTH Female (KikiSkyStarWitch) & Male (PazuSkyNavigator)
    heads at exact HEAD_BONE_Z = 1.125! Columns: Front (0) | 3/4 (-36) | Side-Back (126) | Back (180)."""
    scene = _setup_studio_scene((0.91, 0.89, 0.85))
    ped_mat = _gmat("R64HairPed", (0.78, 0.72, 0.62), roughness=0.74)

    fem_glb = os.path.join(FEMALE_DIR, "KikiSkyStarWitch.glb")
    male_glb = os.path.join(MALE_DIR, "PazuSkyNavigator.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "hero_hair_celestial_halfup_ribbon.glb")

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
    out_png = os.path.join(PREVIEW_DIR, "sheet4_hero_hair_celestial_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND64] Rendered Sheet 4 -> {out_png}")


def render_sheet_5_cloud_sheep_chicken_and_pony():
    """Sheet 5:
    Top row:    chicken_outfit_cloud_sheep.glb overlaid on chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!)
                Front | 3/4 | Side-Back | Back
    Bottom row: mount_hair_cloud_puff_curls.glb overlaid on Horse_White.glb
                Front | 3/4 | Side | Back-3/4"""
    scene = _setup_studio_scene((0.86, 0.88, 0.90))
    ped_mat = _gmat("R64PetPed", (0.76, 0.74, 0.60), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    sheep_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_cloud_sheep.glb")
    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    mane_glb = os.path.join(CUSTOM_DIR, "mount_hair_cloud_puff_curls.glb")

    # Top row: Cloud Sheep Hoodie on chicken_royal.glb (WITH 3-LOBE RED COMB LEFT VISIBLE!)
    ch_xs = [-4.65, -1.55, 1.55, 4.65]
    ch_yaws = [0.0, -36.0, 128.0, 180.0]
    for idx, (gx, yaw) in enumerate(zip(ch_xs, ch_yaws)):
        slot = bpy.data.objects.new(f"SheepSlot_{idx}", None)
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
        _import_glb_under_parent(sheep_glb, slot, scale=2.25)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, 1.38), radius=1.22, depth=0.14, vertices=24)

    # Bottom row: Cumulus Cloud-Puff Curls Mane on Horse_White.glb (Front | 3/4 | Side | Back-3/4)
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
    out_png = os.path.join(PREVIEW_DIR, "sheet5_cloud_sheep_and_cloud_pony_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND64] Rendered Sheet 5 -> {out_png}")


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
        if not only_flags or "--only-well" in only_flags:
            build_ghibli_wishing_well_fountain()
        if not only_flags or "--only-ring" in only_flags:
            build_ghibli_sky_glider_ring()
        if not only_flags or "--only-heroes" in only_flags:
            build_kiki_sky_star_witch_female()
            build_pazu_sky_navigator_male()
        if not only_flags or "--only-hair" in only_flags:
            build_hero_hair_celestial_halfup_ribbon()
        if not only_flags or "--only-hat" in only_flags:
            build_acc_head_starlight_witch_hat()
        if not only_flags or "--only-chicken" in only_flags:
            build_chicken_outfit_cloud_sheep()
        if not only_flags or "--only-pony" in only_flags:
            build_mount_hair_cloud_puff_curls()

    if "--no-preview" not in args:
        if not only_flags or "--only-well" in only_flags:
            render_sheet_1_wishing_well()
        if not only_flags or "--only-ring" in only_flags:
            render_sheet_2_sky_glider_ring()
        if not only_flags or "--only-heroes" in only_flags or "--only-hat" in only_flags:
            render_sheet_3_heroes_and_witch_hat()
        if not only_flags or "--only-hair" in only_flags or "--only-heroes" in only_flags:
            render_sheet_4_hero_hair_celestial()
        if not only_flags or "--only-chicken" in only_flags or "--only-pony" in only_flags:
            render_sheet_5_cloud_sheep_chicken_and_pony()

    ok = audit_all_exports()
    print(f"[ROUND64] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
