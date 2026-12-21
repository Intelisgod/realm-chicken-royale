import gzip
import json
import math
import os
import sys
import tempfile
import urllib.request
import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils
PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(PROJECT_DIR, ".."))
CACHE_DIR = os.path.join(ROOT_DIR, "blender_source", "mpfb_cache")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "royal_heroine.blend")
GLB_OUT = os.path.join(PROJECT_DIR, "assets", "models", "heroes_female", "RoyalHeroine.glb")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"

MPFB_BASE_URL = "https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/src/mpfb/data/"

MORPH_TARGETS = [
    ("targets/macrodetails/universal-female-young-averagemuscle-averageweight.target.gz", 1.00),
    ("targets/macrodetails/caucasian-female-young.target.gz", 0.62),
    ("targets/macrodetails/asian-female-young.target.gz", 0.38),
    ("targets/macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions.target.gz", 0.85),
    ("targets/breast/female-young-averagemuscle-averageweight-averagecup-maxfirmness.target.gz", 0.78),
    ("targets/head/head-age-decr.target.gz", 0.85),
    ("targets/head/head-round.target.gz", 0.42),
    ("targets/head/head-scale-vert-decr.target.gz", 0.25),
    ("targets/chin/chin-height-decr.target.gz", 0.55),
    ("targets/chin/chin-width-decr.target.gz", 0.45),
    ("targets/chin/chin-prominent-decr.target.gz", 0.40),
    ("targets/cheek/l-cheek-volume-incr.target.gz", 0.38),
    ("targets/cheek/r-cheek-volume-incr.target.gz", 0.38),
    ("targets/cheek/l-cheek-bones-decr.target.gz", 0.30),
    ("targets/cheek/r-cheek-bones-decr.target.gz", 0.30),
    ("targets/nose/nose-scale-vert-decr.target.gz", 0.50),
    ("targets/nose/nose-scale-depth-decr.target.gz", 0.35),
    ("targets/nose/nose-point-up.target.gz", 0.45),
    ("targets/nose/nose-point-width-decr.target.gz", 0.40),
    ("targets/nose/nose-nostrils-width-decr.target.gz", 0.45),
    ("targets/mouth/mouth-angles-up.target.gz", 0.72),
    ("targets/mouth/mouth-scale-horiz-decr.target.gz", 0.45),
    ("targets/mouth/mouth-cupidsbow-incr.target.gz", 0.25),
    ("targets/eyes/l-eye-scale-incr.target.gz", 1.00),
    ("targets/eyes/r-eye-scale-incr.target.gz", 1.00),
    ("targets/eyes/l-eye-height1-incr.target.gz", 1.15),
    ("targets/eyes/r-eye-height1-incr.target.gz", 1.15),
    ("targets/eyes/l-eye-height2-incr.target.gz", 1.15),
    ("targets/eyes/r-eye-height2-incr.target.gz", 1.15),
    ("targets/eyes/l-eye-height3-incr.target.gz", 0.90),
    ("targets/eyes/r-eye-height3-incr.target.gz", 0.90),
    ("targets/eyes/l-eye-trans-down.target.gz", 0.28),
    ("targets/eyes/r-eye-trans-down.target.gz", 0.28),
    ("targets/eyes/l-eye-trans-out.target.gz", 0.20),
    ("targets/eyes/r-eye-trans-out.target.gz", 0.20),
    ("targets/eyes/l-eye-bag-decr.target.gz", 1.00),
    ("targets/eyes/r-eye-bag-decr.target.gz", 1.00),
    ("targets/eyebrows/eyebrows-angle-up.target.gz", 0.22),
    ("targets/eyebrows/eyebrows-trans-up.target.gz", 0.16),
]

REQUIRED_ASSETS = [
    "3dobjs/base.obj",
    "mesh_metadata/basemesh_vertex_groups.json",
    "rigs/standard/rig.game_engine.json",
    "rigs/standard/weights.game_engine.json",
    "textures/mpfb_lips.jpg",
    "textures/mpfb_eyelids.jpg",
    "textures/mpfb_face.jpg",
] + [t[0] for t in MORPH_TARGETS]


def ensure_cached_assets():
    os.makedirs(CACHE_DIR, exist_ok=True)
    for rel in REQUIRED_ASSETS:
        dst = os.path.join(CACHE_DIR, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or os.path.getsize(dst) < 64:
            url = MPFB_BASE_URL + rel
            print("Downloading CC0 asset:", url)
            req = urllib.request.Request(url, headers={"User-Agent": "Antigravity"})
            with urllib.request.urlopen(req, timeout=30) as resp, open(dst, "wb") as fh:
                fh.write(resp.read())


def cache_path(rel):
    return os.path.join(CACHE_DIR, rel.replace("/", os.sep))


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf_input(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_pbr_mat(name, base_srgb, roughness=0.45, metallic=0.0, emission_srgb=None, emission_strength=0.0, sss=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    set_bsdf_input(bsdf, "Base Color", (*lin, 1.0))
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, "Metallic", metallic)
    if sss > 0.0:
        set_bsdf_input(bsdf, "Subsurface Weight", sss)
        set_bsdf_input(bsdf, "Subsurface Scale", 0.012)
    if coat > 0.0:
        set_bsdf_input(bsdf, "Coat Weight", coat)
        set_bsdf_input(bsdf, "Coat Roughness", 0.06)
    if emission_srgb is not None and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        set_bsdf_input(bsdf, "Emission Color", (*elin, 1.0))
        set_bsdf_input(bsdf, "Emission Strength", emission_strength)
    return mat


def pack_np_rgba_material(name, rgba_lin, roughness=0.45, metallic=0.0, sss=0.0, coat=0.0):
    h, w, _ = rgba_lin.shape
    img = bpy.data.images.new(name + "_Img", width=w, height=h, alpha=False)
    img.pixels.foreach_set(rgba_lin.astype(np.float32).ravel())
    tmp_path = os.path.join(tempfile.gettempdir(), f"{name}_packed.png")
    img.filepath_raw = tmp_path
    img.file_format = "PNG"
    img.save()
    img.pack()

    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, "Metallic", metallic)
    if sss > 0.0:
        set_bsdf_input(bsdf, "Subsurface Weight", sss)
        set_bsdf_input(bsdf, "Subsurface Scale", 0.012)
    if coat > 0.0:
        set_bsdf_input(bsdf, "Coat Weight", coat)
        set_bsdf_input(bsdf, "Coat Roughness", 0.05)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def parse_base_obj(obj_path):
    verts = []
    uvs = []
    groups = {}
    cur_group = "default"
    with open(obj_path, "r", encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("v "):
                p = line.split()
                verts.append([float(p[1]), float(p[2]), float(p[3])])
            elif line.startswith("vt "):
                p = line.split()
                uvs.append([float(p[1]), float(p[2])])
            elif line.startswith("g "):
                cur_group = line[2:].strip()
                groups.setdefault(cur_group, [])
            elif line.startswith("f "):
                parts = line.split()[1:]
                face_v = []
                face_vt = []
                for token in parts:
                    sp = token.split("/")
                    vi = int(sp[0]) - 1
                    vti = (int(sp[1]) - 1) if len(sp) > 1 and sp[1] else -1
                    face_v.append(vi)
                    face_vt.append(vti)
                groups.setdefault(cur_group, []).append((face_v, face_vt))
    return np.array(verts, dtype=np.float64), np.array(uvs, dtype=np.float64), groups


def apply_morph_targets(raw_verts):
    morphed = raw_verts.copy()
    for rel, weight in MORPH_TARGETS:
        path = cache_path(rel)
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = s.split()
                if len(parts) < 4:
                    continue
                idx = int(parts[0])
                dx, dy, dz = float(parts[1]), float(parts[2]), float(parts[3])
                morphed[idx, 0] += dx * weight
                morphed[idx, 1] += dy * weight
                morphed[idx, 2] += dz * weight
    return morphed


def expand_vgroup_ranges(vgroups_dict, key):
    out = []
    for rng in vgroups_dict.get(key, []):
        out.extend(range(int(rng[0]), int(rng[1]) + 1))
    return out


HEAD_PIVOT = np.array([0.0, -0.005, 1.495], dtype=np.float64)
HEAD_SCALE = 1.12


def hpt(x, y, z):
    """Maps unscaled head coordinates onto the cute 1.12x scaled head space."""
    return Vector((
        x * HEAD_SCALE,
        HEAD_PIVOT[1] + (y - HEAD_PIVOT[1]) * HEAD_SCALE,
        HEAD_PIVOT[2] + (z - HEAD_PIVOT[2]) * HEAD_SCALE,
    ))


def transform_to_blender(morphed_raw, vgroups):
    pts = np.empty_like(morphed_raw)
    pts[:, 0] = morphed_raw[:, 0] * 0.1
    pts[:, 1] = -morphed_raw[:, 2] * 0.1
    pts[:, 2] = morphed_raw[:, 1] * 0.1

    body_ids = expand_vgroup_ranges(vgroups, "body")
    body_z = pts[body_ids, 2]
    min_z = float(body_z.min())
    max_z = float(body_z.max())
    # Keep body & neck natural at 1.70m, then smoothly scale ONLY the head >1.44m by 1.12x!
    scale_factor = 1.70 / (max_z - min_z)
    pts[:, 2] -= min_z
    pts *= scale_factor

    t = np.clip((pts[:, 2] - 1.44) / 0.08, 0.0, 1.0)
    w = t * t * (3.0 - 2.0 * t)
    s_vec = 1.0 + (HEAD_SCALE - 1.0) * w[:, None]
    pts = HEAD_PIVOT[None, :] + (pts - HEAD_PIVOT[None, :]) * s_vec
    return pts, scale_factor


def compute_head_info(pts_bl, vgroups):
    eye_l = pts_bl[expand_vgroup_ranges(vgroups, "helper-l-eye")].mean(axis=0)
    eye_r = pts_bl[expand_vgroup_ranges(vgroups, "helper-r-eye")].mean(axis=0)
    head_c = pts_bl[expand_vgroup_ranges(vgroups, "joint-head")].mean(axis=0)
    bpts = pts_bl[expand_vgroup_ranges(vgroups, "body")]
    return {
        "eye_l": eye_l,
        "eye_r": eye_r,
        "eye_z": float(0.5 * (eye_l[2] + eye_r[2])),
        "head_c": head_c,
        "head_top_z": float(bpts[:, 2].max()),
    }


def build_dominant_bones(weights_data, n_body_verts):
    dom_bone = ["spine_02"] * n_body_verts
    best_w = np.zeros(n_body_verts, dtype=np.float64)
    for bname, pairs in weights_data["weights"].items():
        for vid, wt in pairs:
            if vid < n_body_verts and wt > best_w[vid]:
                best_w[vid] = wt
                dom_bone[vid] = bname
    return dom_bone


def blur_2d(arr, passes=2):
    out = arr.copy()
    for _ in range(passes):
        out = (
            out
            + np.roll(out, 1, axis=0)
            + np.roll(out, -1, axis=0)
            + np.roll(out, 1, axis=1)
            + np.roll(out, -1, axis=1)
        ) * 0.2
    return out


def load_resized_mask(rel_path, size=1024):
    img = bpy.data.images.load(cache_path(rel_path))
    w, h = img.size[0], img.size[1]
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, 0]
    bpy.data.images.remove(img)
    if w != size or h != size:
        ys = (np.arange(size) * h) // size
        xs = (np.arange(size) * w) // size
        arr = arr[np.ix_(ys, xs)]
    return arr


def paint_hero_skin_material(pts_bl, uvs, body_faces, head_info):
    S = 1024
    face_mask = load_resized_mask("textures/mpfb_face.jpg", S)
    lips_mask = blur_2d(load_resized_mask("textures/mpfb_lips.jpg", S), passes=2)
    eyelid_mask = load_resized_mask("textures/mpfb_eyelids.jpg", S)

    # Creamy luminous anime-peach skin
    base_lin = np.array(srgb_to_lin((0.97, 0.82, 0.72)), dtype=np.float32)
    rgb = np.ones((S, S, 3), dtype=np.float32) * base_lin[None, None, :]
    vv, uu = np.mgrid[0:S, 0:S].astype(np.float32) / float(S - 1)

    ez = head_info["eye_z"]
    cheek_uvs = []
    nose_uvs = []
    upper_lid_uvs = []
    lower_lid_uvs = []
    for f_v, f_vt in body_faces:
        for vi, vti in zip(f_v, f_vt):
            if vti < 0:
                continue
            p = pts_bl[vi]
            u, v = uvs[vti]
            if u < 0.72:
                continue
            if 0.032 < abs(p[0]) < 0.064 and (ez - 0.068) < p[2] < (ez - 0.022) and p[1] < -0.118:
                cheek_uvs.append((u, v))
            if abs(p[0]) < 0.014 and (ez - 0.062) < p[2] < (ez - 0.008) and p[1] < -0.145:
                nose_uvs.append((u, v))
            if 0.016 < abs(p[0]) < 0.056 and p[1] < -0.125:
                if (ez + 0.002) < p[2] < (ez + 0.018):
                    upper_lid_uvs.append((u, v))
                elif (ez - 0.018) < p[2] < (ez - 0.002):
                    lower_lid_uvs.append((u, v))

    # Sweet rosy pink-peach cheek blush
    if cheek_uvs:
        ca = np.array(cheek_uvs)
        c_u = float(np.mean(ca[:, 0]))
        v_top = ca[ca[:, 1] > 0.483, 1]
        v_bot = ca[ca[:, 1] < 0.483, 1]
        for cv in ([float(np.mean(v_top))] if len(v_top) else []) + ([float(np.mean(v_bot))] if len(v_bot) else []):
            dist2 = ((uu - c_u) / 0.034) ** 2 + ((vv - cv) / 0.036) ** 2
            blush_w = np.exp(-dist2 * 1.25) * face_mask * 0.36
            blush_col = np.array(srgb_to_lin((0.98, 0.55, 0.58)), dtype=np.float32)
            rgb = rgb * (1.0 - blush_w[:, :, None]) + blush_col[None, None, :] * blush_w[:, :, None]

    # Cute subtle peach blush on nose bridge/tip + soft highlight
    if nose_uvs:
        na = np.array(nose_uvs)
        nu_min, nu_max = float(na[:, 0].min()), float(na[:, 0].max())
        nv_mid = float(np.mean(na[:, 1]))
        nose_w = np.exp(-((vv - nv_mid) / 0.009) ** 2) * np.clip((uu - nu_min + 0.005) / 0.01, 0, 1) * np.clip((nu_max + 0.005 - uu) / 0.01, 0, 1)
        nose_w *= face_mask * 0.16
        hi_col = np.array(srgb_to_lin((1.0, 0.88, 0.80)), dtype=np.float32)
        rgb = rgb * (1.0 - nose_w[:, :, None]) + hi_col[None, None, :] * nose_w[:, :, None]
        tip_w = np.exp(-(((uu - nu_max) / 0.014) ** 2 + ((vv - nv_mid) / 0.016) ** 2)) * face_mask * 0.16
        tip_col = np.array(srgb_to_lin((0.98, 0.62, 0.60)), dtype=np.float32)
        rgb = rgb * (1.0 - tip_w[:, :, None]) + tip_col[None, None, :] * tip_w[:, :, None]

    # Clean upper-eyelid liner ONLY (strictly u <= u_split so lower eyelid stays 100% clean!)
    u_split = 0.8375
    if upper_lid_uvs and lower_lid_uvs:
        u_up = float(np.mean(np.array(upper_lid_uvs)[:, 0]))
        u_lo = float(np.mean(np.array(lower_lid_uvs)[:, 0]))
        u_split = u_up * 0.45 + u_lo * 0.55 - 0.0020

    upper_gate = np.clip((u_split - uu) / 0.003, 0.0, 1.0)
    eye_shadow_w = np.clip(blur_2d(eyelid_mask * upper_gate, passes=10), 0.0, 1.0) * face_mask * upper_gate * 0.22
    shadow_col = np.array(srgb_to_lin((0.86, 0.60, 0.52)), dtype=np.float32)
    rgb = rgb * (1.0 - eye_shadow_w[:, :, None]) + shadow_col[None, None, :] * eye_shadow_w[:, :, None]

    liner_up = np.clip(eyelid_mask * 1.45, 0.0, 1.0) * face_mask * upper_gate
    liner_w = np.clip(liner_up, 0.0, 1.0)
    liner_col = np.array(srgb_to_lin((0.022, 0.018, 0.028)), dtype=np.float32)
    rgb = rgb * (1.0 - liner_w[:, :, None]) + liner_col[None, None, :] * liner_w[:, :, None]

    # Sweet rosy-pink lips
    lip_w = np.clip(lips_mask * 0.92, 0.0, 0.75)
    lip_col = np.array(srgb_to_lin((0.91, 0.49, 0.52)), dtype=np.float32)
    rgb = rgb * (1.0 - lip_w[:, :, None]) + lip_col[None, None, :] * lip_w[:, :, None]

    rgba = np.ones((S, S, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    return pack_np_rgba_material("Hero_Skin", rgba, roughness=0.56, sss=0.14)


def paint_eye_material():
    S = 512
    vv, uu = np.mgrid[0:S, 0:S].astype(np.float32) / float(S - 1)
    r = 1.0 - vv

    sclera_lin = np.array(srgb_to_lin((0.99, 0.99, 1.00)), dtype=np.float32)
    sclera_shadow = np.array(srgb_to_lin((0.88, 0.91, 0.97)), dtype=np.float32)
    limbal_lin = np.array(srgb_to_lin((0.02, 0.06, 0.22)), dtype=np.float32)
    iris_deep = np.array(srgb_to_lin((0.05, 0.16, 0.62)), dtype=np.float32)
    iris_mid = np.array(srgb_to_lin((0.12, 0.48, 0.96)), dtype=np.float32)
    iris_glow = np.array(srgb_to_lin((0.34, 0.86, 1.00)), dtype=np.float32)
    pupil_lin = np.array(srgb_to_lin((0.012, 0.012, 0.022)), dtype=np.float32)
    catch_lin = np.array(srgb_to_lin((1.0, 1.0, 1.0)), dtype=np.float32)

    rgb = np.ones((S, S, 3), dtype=np.float32) * sclera_lin[None, None, :]
    ang = uu * math.tau
    top_shade = np.clip(0.5 + 0.5 * np.sin(ang), 0.0, 1.0) * 0.14
    rgb = rgb * (1.0 - top_shade[:, :, None]) + sclera_shadow[None, None, :] * top_shade[:, :, None]

    # Big starry anime iris (deep royal-blue upper shading into bright glowing cyan lower crescent!)
    radial_ray = 0.5 + 0.5 * np.sin(ang * 32.0 + np.cos(ang * 12.0) * 1.3)
    lower_arc = np.clip(0.5 - 0.5 * np.sin(ang), 0.0, 1.0)
    iris_grad = np.clip((r - 0.12) / 0.18, 0.0, 1.0)
    iris_col = iris_mid[None, None, :] * (1.0 - iris_grad[:, :, None] * 0.55) + iris_deep[None, None, :] * (iris_grad[:, :, None] * 0.55)
    glow_w = np.clip((r - 0.14) / 0.14, 0.0, 1.0) * (lower_arc ** 1.4) * 0.85
    iris_col = iris_col * (1.0 - glow_w[:, :, None]) + iris_glow[None, None, :] * glow_w[:, :, None]
    iris_col = iris_col * (0.88 + 0.24 * radial_ray[:, :, None])

    iris_mask = np.clip((0.315 - r) / 0.014, 0.0, 1.0)
    limbal_mask = np.clip((r - 0.262) / 0.016, 0.0, 1.0) * iris_mask
    rgb = rgb * (1.0 - iris_mask[:, :, None]) + iris_col * iris_mask[:, :, None]
    rgb = rgb * (1.0 - limbal_mask[:, :, None] * 0.85) + limbal_lin[None, None, :] * (limbal_mask[:, :, None] * 0.85)

    pupil_mask = np.clip((0.130 - r) / 0.011, 0.0, 1.0)
    rgb = rgb * (1.0 - pupil_mask[:, :, None]) + pupil_lin[None, None, :] * pupil_mask[:, :, None]

    # Big crisp anime upper-left catchlight + cute lower-right sparkle dot!
    cx1 = r * np.cos(ang) - (-0.088)
    cy1 = r * np.sin(ang) - 0.095
    c1 = np.clip((0.044 - np.sqrt(cx1 * cx1 + cy1 * cy1)) / 0.008, 0.0, 1.0)
    cx2 = r * np.cos(ang) - 0.082
    cy2 = r * np.sin(ang) - (-0.082)
    c2 = np.clip((0.022 - np.sqrt(cx2 * cx2 + cy2 * cy2)) / 0.005, 0.0, 1.0) * 0.88
    cw = np.clip(c1 + c2, 0.0, 1.0)
    rgb = rgb * (1.0 - cw[:, :, None]) + catch_lin[None, None, :] * cw[:, :, None]

    rgba = np.ones((S, S, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    mat_eye = pack_np_rgba_material("Hero_Eyes", rgba, roughness=0.36, coat=0.0)
    set_bsdf_input(mat_eye.node_tree.nodes.get("Principled BSDF"), "Specular IOR Level", 0.10)
    return mat_eye


def paint_hair_material():
    S = 512
    vv, uu = np.mgrid[0:S, 0:S].astype(np.float32) / float(S - 1)
    # Periodic horizontal strand frequencies (exact integer multiples of 2*pi so u wraps seamlessly!)
    strands = (
        0.5
        + 0.28 * np.sin(uu * math.tau * 18.0 + np.sin(vv * math.pi) * 1.1)
        + 0.16 * np.sin(uu * math.tau * 42.0 + 0.8)
    )
    strands = np.clip(strands, 0.0, 1.0)

    root_col = np.array(srgb_to_lin((0.68, 0.47, 0.16)), dtype=np.float32)
    mid_col = np.array(srgb_to_lin((0.88, 0.65, 0.25)), dtype=np.float32)
    hi_col = np.array(srgb_to_lin((0.98, 0.82, 0.44)), dtype=np.float32)

    # Smooth subtle root darkening near v=0 and golden sheen band near v=0.45
    root_w = np.clip(1.0 - vv * 4.5, 0.0, 1.0) * 0.38
    rgb = mid_col[None, None, :] * (1.0 - strands[:, :, None] * 0.45) + hi_col[None, None, :] * (strands[:, :, None] * 0.45)
    sheen = np.exp(-((vv - 0.45) / 0.22) ** 2) * (0.35 + 0.65 * strands) * 0.30
    rgb = rgb * (1.0 - sheen[:, :, None]) + hi_col[None, None, :] * sheen[:, :, None]
    rgb = rgb * (1.0 - root_w[:, :, None]) + root_col[None, None, :] * root_w[:, :, None]

    rgba = np.ones((S, S, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    return pack_np_rgba_material("Hero_Hair", rgba, roughness=0.46)


def create_materials(pts_bl, uvs, body_faces, head_info):
    return {
        "skin": paint_hero_skin_material(pts_bl, uvs, body_faces, head_info),
        "eyes": paint_eye_material(),
        "eyelash": make_pbr_mat("Hero_Eyelash", (0.02, 0.018, 0.025), roughness=0.35),
        "eyebrow": make_pbr_mat("Hero_Eyebrow", (0.50, 0.31, 0.12), roughness=0.45),
        "hair": paint_hair_material(),
        "hairband": make_pbr_mat("Hero_HairBand", (0.06, 0.22, 0.72), roughness=0.45),
        "blue": make_pbr_mat("Hero_Primary_Blue", (0.050, 0.185, 0.60), roughness=0.48),
        "light_blue": make_pbr_mat("Hero_Primary_Light", (0.11, 0.36, 0.82), roughness=0.30, metallic=0.16),
        "cape": make_pbr_mat("Hero_Cape", (0.042, 0.155, 0.52), roughness=0.58),
        "bronze": make_pbr_mat("Hero_Trim_Bronze", (0.62, 0.39, 0.22), roughness=0.28, metallic=0.82),
        "leather": make_pbr_mat("Hero_Secondary_Leather", (0.22, 0.13, 0.075), roughness=0.50, metallic=0.04),
        "gem": make_pbr_mat("Hero_Gem_Sapphire", (0.14, 0.48, 1.00), roughness=0.06, metallic=0.10, emission_srgb=(0.12, 0.42, 1.0), emission_strength=0.55),
    }


def build_hero_body_and_inset(pts_bl, uvs, body_faces, dom_bone, mats):
    used_set = set()
    for f_v, _ in body_faces:
        used_set.update(f_v)
    used_sorted = sorted(used_set)
    base_to_body = {bv: i for i, bv in enumerate(used_sorted)}

    bm = bmesh.new()
    for bv in used_sorted:
        bm.verts.new(tuple(pts_bl[bv]))
    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for f_v, f_vt in body_faces:
        bverts = [bm.verts[base_to_body[bv]] for bv in f_v]
        try:
            f = bm.faces.new(bverts)
            f.smooth = True
            for loop, vti in zip(f.loops, f_vt):
                if 0 <= vti < len(uvs):
                    loop[uv_layer].uv = (float(uvs[vti, 0]), float(uvs[vti, 1]))
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()

    # Gently inset skin inside covered armor/trouser/boot zones (-3.5mm) & softly close mouth gap
    for v in bm.verts:
        bv = used_sorted[v.index]
        p = v.co
        db = dom_bone[bv]
        # Gently bring inner lip edges together so mouth is softly closed & poised
        if abs(p.x) < 0.028 and p.y < -0.135 and 1.522 < p.z < 1.535:
            p.z = p.z * 0.75 + 1.5285 * 0.25
        covered = False
        if db in ("foot_l", "foot_r", "ball_l", "ball_r"):
            # Shrink bare foot inside sculpted leather boot foot so toes never poke out
            v.co -= v.normal * 0.014
        elif db in ("thigh_l", "thigh_r", "calf_l", "calf_r", "pelvis"):
            covered = True
        elif db in ("spine_01", "spine_02") and p.z < 1.26:
            covered = True
        elif db == "spine_03" and p.z < 1.32 and abs(p.x) < 0.145:
            covered = True
        if covered:
            v.co -= v.normal * 0.0035

    mesh = bpy.data.meshes.new("HeroBody_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("HeroBody", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mats["skin"])
    return obj, used_sorted, base_to_body


def link_obj(obj, mat=None):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def eval_catmull_rom(pts, samples=18):
    vec_pts = [Vector(p) for p in pts]
    if len(vec_pts) < 2:
        return vec_pts
    padded = [vec_pts[0] + (vec_pts[0] - vec_pts[1])] + vec_pts + [vec_pts[-1] + (vec_pts[-1] - vec_pts[-2])]
    out = []
    segs = len(vec_pts) - 1
    for i in range(samples):
        u = (i / float(max(1, samples - 1))) * segs
        idx = min(int(u), segs - 1)
        t = u - idx
        p0, p1, p2, p3 = padded[idx], padded[idx + 1], padded[idx + 2], padded[idx + 3]
        t2, t3 = t * t, t * t * t
        pos = 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )
        out.append(pos)
    return out


def make_swept_ribbon(name, ctrl_pts, radii, aspect_y=1.0, mat=None, ring_pts=10, samples=22, ridge=0.0):
    curve = eval_catmull_rom(ctrl_pts, samples=samples)
    r_arr = np.interp(np.linspace(0, 1, samples), np.linspace(0, 1, len(radii)), radii)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    prev_n = None
    for i, pos in enumerate(curve):
        if i == 0:
            tan = (curve[1] - curve[0]).normalized()
        elif i == len(curve) - 1:
            tan = (curve[-1] - curve[-2]).normalized()
        else:
            tan = (curve[i + 1] - curve[i - 1]).normalized()
        ref = Vector((0, -1, 0)) if abs(tan.y) < 0.92 else Vector((1, 0, 0))
        if prev_n is None:
            n = tan.cross(ref).normalized()
        else:
            n = prev_n - tan * prev_n.dot(tan)
            if n.length < 1e-4:
                n = tan.cross(ref)
            n.normalize()
        prev_n = n
        b = tan.cross(n).normalized()

        rad = float(r_arr[i])
        ring = []
        for k in range(ring_pts):
            ang = (k / float(ring_pts)) * math.tau
            ca, sa = math.cos(ang), math.sin(ang)
            r_mod = rad * (1.0 + ridge * math.cos(ang * 2.0))
            off = n * (ca * r_mod) + b * (sa * r_mod * aspect_y)
            ring.append(bm.verts.new(pos + off))
        rings.append(ring)

    n_rings = len(rings)
    for i in range(n_rings - 1):
        v0 = i / float(max(1, n_rings - 1))
        v1 = (i + 1) / float(max(1, n_rings - 1))
        r0, r1 = rings[i], rings[i + 1]
        for k in range(ring_pts):
            k2 = (k + 1) % ring_pts
            u0 = k / float(ring_pts)
            u1 = (k + 1) / float(ring_pts)
            f = bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv

    f_start = bm.faces.new(tuple(reversed(rings[0])))
    f_start.smooth = True
    for loop in f_start.loops:
        loop[uv_layer].uv = (0.5, 0.0)
    f_end = bm.faces.new(tuple(rings[-1]))
    f_end.smooth = True
    for loop in f_end.loops:
        loop[uv_layer].uv = (0.5, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, mat)
    return obj


def join_objects(objs, name, mat=None):
    valid = [o for o in objs if o is not None]
    if not valid:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()
    out = bpy.context.active_object
    out.name = name
    if mat is not None:
        link_obj(out, mat)
    return out


def build_eyes_lashes_brows(pts_bl, vgroups, mats):
    objs = []
    # Eyeballs centered cleanly on morphed eye sockets (slightly fuller & level gaze!)
    for side, key in [("L", "helper-l-eye"), ("R", "helper-r-eye")]:
        ids = expand_vgroup_ranges(vgroups, key)
        sub = pts_bl[ids]
        center = sub.mean(axis=0)
        rad = float((sub.max(axis=0) - sub.min(axis=0)).mean() * 0.53)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=rad, location=(center[0], center[1] - 0.0026, center[2] - 0.0012))
        eye = bpy.context.active_object
        eye.name = f"Eye_{side}"
        eye.rotation_euler = (math.radians(94.0), 0.0, 0.0)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        link_obj(eye, mats["eyes"])
        objs.append(eye)

    # 3D Winged Upper Eyelashes + Confident Heroine Arched Eyebrows
    for side, sx in [("L", 1.0), ("R", -1.0)]:
        eye_c = pts_bl[expand_vgroup_ranges(vgroups, "helper-l-eye" if sx > 0 else "helper-r-eye")].mean(axis=0)
        ctrl = [
            Vector((eye_c[0] - sx * 0.0145, eye_c[1] - 0.0212, eye_c[2] + 0.0040)),
            Vector((eye_c[0] - sx * 0.0075, eye_c[1] - 0.0238, eye_c[2] + 0.0082)),
            Vector((eye_c[0] + sx * 0.0010, eye_c[1] - 0.0242, eye_c[2] + 0.0096)),
            Vector((eye_c[0] + sx * 0.0095, eye_c[1] - 0.0226, eye_c[2] + 0.0086)),
            Vector((eye_c[0] + sx * 0.0160, eye_c[1] - 0.0190, eye_c[2] + 0.0062)),
            Vector((eye_c[0] + sx * 0.0205, eye_c[1] - 0.0160, eye_c[2] + 0.0078)),
        ]
        objs.append(make_swept_ribbon(f"Eyelash_{side}", ctrl, [0.0010, 0.0019, 0.0024, 0.0025, 0.0023, 0.0009], aspect_y=1.2, mat=mats["eyelash"]))

        # Sweet friendly curved anime-fantasy eyebrows positioned relative to scaled eye_c
        brow_pts = [
            Vector((eye_c[0] - sx * 0.016, eye_c[1] - 0.0285, eye_c[2] + 0.0195)),
            Vector((eye_c[0] - sx * 0.004, eye_c[1] - 0.0298, eye_c[2] + 0.0235)),
            Vector((eye_c[0] + sx * 0.010, eye_c[1] - 0.0278, eye_c[2] + 0.0235)),
            Vector((eye_c[0] + sx * 0.022, eye_c[1] - 0.0220, eye_c[2] + 0.0200)),
            Vector((eye_c[0] + sx * 0.030, eye_c[1] - 0.0155, eye_c[2] + 0.0155)),
        ]
        objs.append(make_swept_ribbon(f"Eyebrow_{side}", brow_pts, [0.0022, 0.0029, 0.0026, 0.0018, 0.0008], aspect_y=0.75, mat=mats["eyebrow"]))

    return objs


def build_hair_and_tiara(pts_bl, vgroups, mats):
    # 1. Smooth Combed-Back Scalp Cap mapped cleanly onto cute 1.13x head space!
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs_u, segs_v = 32, 16
    grid = []
    for iv in range(segs_v + 1):
        tv = iv / float(segs_v)
        row = []
        for iu in range(segs_u + 1):
            u_frac = iu / float(segs_u)
            ang = u_frac * math.tau
            sx = math.sin(ang)
            cy = -math.cos(ang)
            if cy < 0.0:
                z_rim = 1.656 + 0.008 * (-cy)
                r_scale = 1.04
            else:
                z_rim = 1.662 - 0.160 * (cy ** 1.15)
                r_scale = 1.07
            top_p = Vector((0.0, 0.018, 1.724))
            rim_p = Vector((sx * 0.080 * r_scale, -0.032 + cy * 0.102 * r_scale, z_rim))
            w_arc = math.sin(tv * math.pi * 0.5)
            pos = top_p.lerp(rim_p, w_arc)
            pos.z += math.sin(tv * math.pi) * 0.011
            pos.x += sx * math.sin(tv * math.pi) * 0.009
            groove = math.cos(ang * 16.0) * 0.0012 * math.sin(tv * math.pi)
            dir_out = (pos - Vector((0.0, -0.030, 1.635))).normalized()
            pos += dir_out * groove
            row.append(bm.verts.new(hpt(pos.x, pos.y, pos.z)))
        grid.append(row)

    for iv in range(segs_v):
        v0 = 1.0 - iv / float(segs_v)
        v1 = 1.0 - (iv + 1) / float(segs_v)
        for iu in range(segs_u):
            u0 = iu / float(segs_u)
            u1 = (iu + 1) / float(segs_u)
            f = bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    scalp_mesh = bpy.data.meshes.new("HeroScalp_Mesh")
    bm.to_mesh(scalp_mesh)
    bm.free()
    scalp_obj = bpy.data.objects.new("HeroScalp", scalp_mesh)
    link_obj(scalp_obj, mats["hair"])
    mod = scalp_obj.modifiers.new("Solidify", "SOLIDIFY")
    mod.thickness = 0.008
    mod.offset = 1.0
    bpy.context.view_layer.objects.active = scalp_obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

    hair_parts = [scalp_obj]

    # 2. Cute Soft Curtain Forehead Bangs (overlapping plush crescent locks, roots tucked UNDER tiara band!) + Fluffy Cheek Locks
    curtain_specs = [
        # Center-inner gentle parted locks framing brow softly without center forehead gap
        (0.000, -0.120, 1.656, 0.011, -0.144, 1.646, 0.024, -0.142, 1.622, 0.013),
        (0.000, -0.120, 1.656, -0.011, -0.144, 1.646, -0.024, -0.142, 1.622, 0.013),
        # Mid sweeping curtain bangs
        (0.006, -0.118, 1.656, 0.028, -0.141, 1.644, 0.044, -0.132, 1.616, 0.0135),
        (-0.006, -0.118, 1.656, -0.028, -0.141, 1.644, -0.044, -0.132, 1.616, 0.0135),
        # Outer temple blend bangs connecting seamlessly into cheek-framing locks
        (0.018, -0.114, 1.654, 0.046, -0.131, 1.642, 0.060, -0.116, 1.610, 0.0135),
        (-0.018, -0.114, 1.654, -0.046, -0.131, 1.642, -0.060, -0.116, 1.610, 0.0135),
    ]
    for bi, (x0, y0, z0, x1, y1, z1, x2, y2, z2, rad_b) in enumerate(curtain_specs):
        bpts = [hpt(x0, y0, z0), hpt(x1, y1, z1), hpt(x2, y2, z2)]
        hair_parts.append(make_swept_ribbon(f"ForeheadBang_{bi}", bpts, [0.0065, rad_b, 0.0022], aspect_y=0.38, mat=mats["hair"], samples=22, ridge=0.06))

    # Fluffy soft cheek-framing side locks curving gently inward around jawline
    for sx in (-1.0, 1.0):
        p_main = [
            hpt(sx * 0.036, -0.094, 1.662),
            hpt(sx * 0.064, -0.104, 1.650),
            hpt(sx * 0.074, -0.094, 1.592),
            hpt(sx * 0.064, -0.088, 1.540),
            hpt(sx * 0.046, -0.092, 1.498),
        ]
        hair_parts.append(make_swept_ribbon(f"SideBangMain_{sx}", p_main, [0.007, 0.019, 0.017, 0.013, 0.0025], aspect_y=0.45, mat=mats["hair"], ridge=0.10))

        p_outer = [
            hpt(sx * 0.056, -0.064, 1.662),
            hpt(sx * 0.080, -0.066, 1.630),
            hpt(sx * 0.078, -0.066, 1.568),
            hpt(sx * 0.060, -0.076, 1.515),
        ]
        hair_parts.append(make_swept_ribbon(f"SideBangOuter_{sx}", p_outer, [0.007, 0.017, 0.013, 0.003], aspect_y=0.50, mat=mats["hair"], ridge=0.10))

    # 3. High Voluminous Bouncy Ponytail + Cute Cobalt Ribbon Bow!
    anchor = hpt(0.0, 0.032, 1.704)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.036, minor_radius=0.012, location=anchor, rotation=(math.radians(54.0), 0.0, 0.0))
    band_obj = bpy.context.active_object
    band_obj.name = "PonytailBand"
    link_obj(band_obj, mats["hairband"])

    # Cute compact cobalt hair ribbon bow tucked neatly on back of ponytail band!
    bow_parts = [band_obj]
    for sx in (-1.0, 1.0):
        loop_pts = [
            anchor + Vector((sx * 0.008, 0.024, 0.004)),
            anchor + Vector((sx * 0.048, 0.046, 0.026)),
            anchor + Vector((sx * 0.056, 0.042, 0.004)),
            anchor + Vector((sx * 0.040, 0.036, -0.016)),
            anchor + Vector((sx * 0.008, 0.024, 0.000)),
        ]
        bow_parts.append(make_swept_ribbon(f"PonytailBowLoop_{sx}", loop_pts, [0.006, 0.011, 0.013, 0.010, 0.006], aspect_y=0.45, mat=mats["hairband"], samples=18))
        tail_pts = [
            anchor + Vector((sx * 0.010, 0.026, 0.000)),
            anchor + Vector((sx * 0.036, 0.052, -0.045)),
            anchor + Vector((sx * 0.050, 0.064, -0.092)),
        ]
        bow_parts.append(make_swept_ribbon(f"PonytailBowTail_{sx}", tail_pts, [0.007, 0.009, 0.003], aspect_y=0.35, mat=mats["hairband"], samples=14))
    band_combined = join_objects(bow_parts, "PonytailBand", mats["hairband"])

    for i in range(18):
        ang = (i / 18.0) * math.tau
        ring_layer = 1.0 if i % 2 == 0 else 0.58
        rx = math.cos(ang) * 0.022 * ring_layer
        rz = math.sin(ang) * 0.020 * ring_layer
        spread_x = math.cos(ang) * 0.062 * ring_layer
        spread_y = 0.032 + 0.028 * math.sin(ang) * ring_layer
        length_drop = 0.28 + (0.04 if i % 2 == 0 else -0.02)
        c_pts = [
            anchor + Vector((rx * 0.5, -0.004, rz * 0.5)),
            anchor + Vector((rx * 1.4, 0.045, 0.095 + rz * 1.2)),
            anchor + Vector((spread_x * 1.08, 0.112 + spread_y * 0.5, 0.052 + rz * 0.6)),
            anchor + Vector((spread_x * 1.18, 0.140 + spread_y, -length_drop * 0.48)),
            anchor + Vector((spread_x * 0.72, 0.106 + spread_y * 0.8, -length_drop)),
        ]
        rad_base = 0.024 if i % 2 == 0 else 0.018
        hair_parts.append(make_swept_ribbon(f"PonytailStrand_{i}", c_pts, [rad_base * 0.65, rad_base * 1.28, rad_base * 1.15, rad_base * 0.82, 0.003], aspect_y=0.75, mat=mats["hair"], samples=24, ridge=0.14))

    hair_obj = join_objects(hair_parts, "HeroHair", mats["hair"])

    # 4. Burnished Copper-Bronze Winged Tiara + Faceted Sapphire Gem mapped onto cute 1.13x head!
    tiara_parts = []
    band_pts = []
    n_b = 19
    for i in range(n_b):
        t = (i / float(n_b - 1)) * 2.0 - 1.0
        ang = t * 1.45
        bx = math.sin(ang) * 0.090
        by = -0.040 - math.cos(ang) * 0.105
        bz = 1.658 + 0.016 * (1.0 - min(1.0, abs(t) * 2.2)) + 0.022 * (abs(t) ** 1.3)
        band_pts.append(hpt(bx, by, bz))
    tiara_parts.append(make_swept_ribbon("TiaraBand", band_pts, [0.0045, 0.009, 0.012, 0.015, 0.012, 0.009, 0.0045], aspect_y=0.32, mat=mats["bronze"], samples=30))

    for sx in (-1.0, 1.0):
        wing_top = [
            hpt(sx * 0.014, -0.144, 1.678),
            hpt(sx * 0.048, -0.134, 1.668),
            hpt(sx * 0.085, -0.098, 1.685),
            hpt(sx * 0.108, -0.056, 1.706),
        ]
        tiara_parts.append(make_swept_ribbon(f"TiaraWingTop_{sx}", wing_top, [0.0065, 0.011, 0.013, 0.003], aspect_y=0.26, mat=mats["bronze"], samples=18))

        wing_mid = [
            hpt(sx * 0.022, -0.140, 1.664),
            hpt(sx * 0.058, -0.125, 1.658),
            hpt(sx * 0.094, -0.090, 1.668),
            hpt(sx * 0.105, -0.056, 1.680),
        ]
        tiara_parts.append(make_swept_ribbon(f"TiaraWingMid_{sx}", wing_mid, [0.0055, 0.009, 0.010, 0.0025], aspect_y=0.26, mat=mats["bronze"], samples=16))

    bezel_pts = [
        hpt(0.0, -0.151, 1.686),
        hpt(0.020, -0.147, 1.664),
        hpt(0.0, -0.152, 1.640),
        hpt(-0.020, -0.147, 1.664),
        hpt(0.0, -0.151, 1.686),
    ]
    tiara_parts.append(make_swept_ribbon("TiaraBezel", bezel_pts, [0.005] * 5, aspect_y=0.8, mat=mats["bronze"], samples=20))
    tiara_obj = join_objects(tiara_parts, "HeroTiara", mats["bronze"])

    gem_obj = make_faceted_diamond_gem("TiaraGem", hpt(0.0, -0.153, 1.664), (0.017, 0.009, 0.022), rot_deg=(4.0, 0.0, 0.0), mat=mats["gem"])
    return [hair_obj, band_combined, tiara_obj, gem_obj]


def make_faceted_diamond_gem(name, loc, scale_xyz, rot_deg, mat):
    bm = bmesh.new()
    w, d, h = scale_xyz
    top = bm.verts.new((0, 0, h))
    bot = bm.verts.new((0, 0, -h))
    left = bm.verts.new((-w, 0, 0))
    right = bm.verts.new((w, 0, 0))
    ft = bm.verts.new((0, -d, h * 0.55))
    fb = bm.verts.new((0, -d, -h * 0.55))
    fl = bm.verts.new((-w * 0.55, -d, 0))
    fr = bm.verts.new((w * 0.55, -d, 0))
    back = bm.verts.new((0, d * 0.4, 0))

    faces = [
        (ft, fr, fb, fl),
        (top, right, fr, ft),
        (top, ft, fl, left),
        (bot, fl, fb, left),
        (bot, right, fr, fb),
        (top, left, back),
        (top, back, right),
        (bot, back, left),
        (bot, right, back),
    ]
    for fv in faces:
        f = bm.faces.new(fv)
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def extract_smooth_clipped_shell(name, body_obj, used_sorted, face_coarse_pred, sdf_fn, thickness, offset, mat, smooth_iters=1, chest_flatten=False):
    """Extracts a smooth garment shell from HeroBody and cleanly slices every boundary quad along sdf_fn(pos) == 0."""
    bm_src = bmesh.new()
    bm_src.from_mesh(body_obj.data)
    bm_src.verts.ensure_lookup_table()
    bm_src.faces.ensure_lookup_table()

    bm = bmesh.new()
    vmap = {}
    uv_out = bm.loops.layers.uv.new("UVMap")
    uv_src = bm_src.loops.layers.uv.active

    for f in bm_src.faces:
        if not face_coarse_pred(f, used_sorted):
            continue
        new_vs = []
        for v in f.verts:
            if v.index not in vmap:
                co = v.co + v.normal * offset
                vmap[v.index] = bm.verts.new(co)
            new_vs.append(vmap[v.index])
        nf = bm.faces.new(new_vs)
        nf.smooth = True
        if uv_src is not None:
            for nl, ol in zip(nf.loops, f.loops):
                nl[uv_out].uv = ol[uv_src].uv
    bm_src.free()

    if len(bm.faces) == 0:
        bm.free()
        return None

    # Exact iso-contour clipping along sdf_fn(p) <= 0 (eliminates stair-step jagged polygons!)
    if sdf_fn is not None:
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        vals = {v: float(sdf_fn(v.co)) for v in bm.verts}
        cut_edges = {}
        for e in list(bm.edges):
            v0, v1 = e.verts[0], e.verts[1]
            s0, s1 = vals[v0], vals[v1]
            if (s0 < 0.0 and s1 > 0.0) or (s1 < 0.0 and s0 > 0.0):
                t = abs(s0) / (abs(s0) + abs(s1))
                cut_edges[e] = t

        if cut_edges:
            split_res = bmesh.ops.subdivide_edges(bm, edges=list(cut_edges.keys()), cuts=1, use_grid_fill=False)
            # Reposition newly inserted edge-midpoint vertices onto exact sdf == 0 root!
            for elem in split_res.get("geom_inner", []):
                if isinstance(elem, bmesh.types.BMVert):
                    pass
            # Snap every newly created vertex along its two neighbors with opposite sdf signs
            bm.verts.ensure_lookup_table()
            for v in bm.verts:
                if v not in vals:
                    nbrs = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in vals]
                    if len(nbrs) >= 2:
                        va, vb = nbrs[0], nbrs[1]
                        sa, sb = vals[va], vals[vb]
                        if (sa < 0.0 and sb > 0.0) or (sb < 0.0 and sa > 0.0):
                            t = abs(sa) / (abs(sa) + abs(sb))
                            v.co = va.co.lerp(vb.co, t)
                    vals[v] = float(sdf_fn(v.co))

        # Rebuild faces clipped cleanly to sdf <= 1e-4
        # Delete any face that has a vertex outside (+1e-4) AFTER splitting crossing quads via vertex-cut
        to_split_faces = []
        for f in list(bm.faces):
            in_vs = [v for v in f.verts if vals[v] <= 1e-4]
            out_vs = [v for v in f.verts if vals[v] > 1e-4]
            if len(in_vs) > 0 and len(out_vs) > 0:
                to_split_faces.append(f)

        for f in to_split_faces:
            # Connect pairs of boundary verts (|vals[v]| <= 1e-3) across the face
            bverts = [v for v in f.verts if abs(vals[v]) <= 1.5e-3]
            if len(bverts) >= 2:
                try:
                    bmesh.ops.connect_vert_pair(bm, verts=[bverts[0], bverts[-1]])
                except Exception:
                    pass

        del_verts = [v for v in list(bm.verts) if vals[v] > 1.5e-3]
        if del_verts:
            bmesh.ops.delete(bm, geom=del_verts, context="VERTS")

    if len(bm.faces) == 0:
        bm.free()
        return None

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    if chest_flatten:
        bm_ch = bmesh.new()
        bm_ch.from_mesh(mesh)
        chest_vs = [v for v in bm_ch.verts if v.co.y < -0.06 and abs(v.co.x) < 0.13 and 1.12 < v.co.z < 1.32]
        for _ in range(6):
            if chest_vs:
                bmesh.ops.smooth_vert(bm_ch, verts=chest_vs, factor=0.65, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm_ch, faces=bm_ch.faces)
        bm_ch.to_mesh(mesh)
        bm_ch.free()

    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, mat)
    if smooth_iters > 0:
        sm = obj.modifiers.new("Smooth", "SMOOTH")
        sm.factor = 0.35
        sm.iterations = smooth_iters
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=sm.name)
    if thickness > 0.0:
        mod = obj.modifiers.new("Solidify", "SOLIDIFY")
        mod.thickness = thickness
        mod.offset = 1.0
        mod.use_rim = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def snap_front_points_to_mesh(pts, target_obj, push_out=0.005):
    """Samples the outermost FRONT (-Y) surface of target_obj near each (x, z) so trims never sink inside!"""
    verts = np.array([v.co[:] for v in target_obj.data.vertices])
    norms = np.array([v.normal[:] for v in target_obj.data.vertices])
    front_mask = verts[:, 1] < 0.01
    fverts = verts[front_mask]
    fnorms = norms[front_mask]
    out = []
    for p in pts:
        vp = np.array([p[0], p[1], p[2]])
        dxz = (fverts[:, 0] - vp[0]) ** 2 + (fverts[:, 2] - vp[2]) ** 2
        near = np.argsort(dxz)[:8]
        best_i = near[int(np.argmin(fverts[near, 1]))]
        n = Vector(fnorms[best_i])
        if n.length > 1e-4:
            n.normalize()
        else:
            n = Vector((0, -1, 0))
        out.append(Vector(fverts[best_i]) + n * push_out)
    return out


def snap_back_points_to_mesh(pts, target_obj, push_out=0.005):
    verts = np.array([v.co[:] for v in target_obj.data.vertices])
    norms = np.array([v.normal[:] for v in target_obj.data.vertices])
    back_mask = verts[:, 1] > -0.02
    bverts = verts[back_mask]
    bnorms = norms[back_mask]
    out = []
    for p in pts:
        vp = np.array([p[0], p[1], p[2]])
        dxz = (bverts[:, 0] - vp[0]) ** 2 + (bverts[:, 2] - vp[2]) ** 2
        near = np.argsort(dxz)[:8]
        best_i = near[int(np.argmax(bverts[near, 1]))]
        n = Vector(bnorms[best_i])
        if n.length > 1e-4:
            n.normalize()
        else:
            n = Vector((0, 1, 0))
        out.append(Vector(bverts[best_i]) + n * push_out)
    return out


def snap_curve_to_mesh(pts, target_obj, push_out=0.004):
    deps = bpy.context.evaluated_depsgraph_get()
    eo = target_obj.evaluated_get(deps)
    out = []
    for p in pts:
        vp = Vector(p)
        ok, loc, norm, _ = eo.closest_point_on_mesh(vp)
        if ok:
            out.append(loc + norm.normalized() * push_out)
        else:
            out.append(vp)
    return out


def build_armor_and_clothing(body_obj, used_sorted, dom_bone, mats):
    armored_objs = []
    trim_parts = []
    leather_parts = []

    # 1. Royal Blue Inner Bodice / Tunic (razor-clean V-neck & sleeveless armholes!)
    def pred_tunic(f, u):
        c = f.calc_center_median()
        bones = [dom_bone[u[v.index]] for v in f.verts]
        if not any(b in ("spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "pelvis") for b in bones):
            return False
        if any(b in ("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r") for b in bones):
            return False
        return 0.96 <= c.z <= 1.44 and abs(c.x) <= 0.175

    def sdf_tunic(p):
        max_z = (1.376 - max(0.0, 0.068 - abs(p.x)) * 1.20) if p.y < 0.0 else 1.402
        return max(p.z - max_z, 0.995 - p.z, abs(p.x) - 0.156)

    tunic = extract_smooth_clipped_shell("HeroBodice", body_obj, used_sorted, pred_tunic, sdf_tunic, thickness=0.0045, offset=0.003, mat=mats["blue"], smooth_iters=2)
    armored_objs.append(tunic)

    # 2. Sky-Cobalt Armored Cuirass / Bustier Overlay (cleanly sits OUTSIDE tunic with zero poke-through!)
    def pred_cuirass(f, u):
        c = f.calc_center_median()
        bones = [dom_bone[u[v.index]] for v in f.verts]
        if not any(b in ("spine_01", "spine_02", "spine_03") for b in bones):
            return False
        if any(b in ("upperarm_l", "upperarm_r") for b in bones):
            return False
        return 1.02 <= c.z <= 1.40 and abs(c.x) <= 0.165

    def sdf_cuirass(p):
        min_z = (1.050 + abs(p.x) * 0.56) if p.y < 0.0 else 1.110
        max_z = (1.320 - max(0.0, 0.052 - abs(p.x)) * 0.92) if p.y < 0.0 else 1.370
        return max(min_z - p.z, p.z - max_z, abs(p.x) - 0.144)

    cuirass = extract_smooth_clipped_shell("HeroCuirass", body_obj, used_sorted, pred_cuirass, sdf_cuirass, thickness=0.006, offset=0.011, mat=mats["light_blue"], smooth_iters=3, chest_flatten=True)
    armored_objs.append(cuirass)

    # Snap bronze filigree trims & sapphire gems PROUDLY outside the outermost front surface of cuirass!
    waist_v = snap_front_points_to_mesh([
        (-0.140, -0.02, 1.125), (-0.105, -0.095, 1.100), (-0.050, -0.120, 1.076),
        (0.0, -0.128, 1.050),
        (0.050, -0.120, 1.076), (0.105, -0.095, 1.100), (0.140, -0.02, 1.125)
    ], cuirass, push_out=0.0045)
    trim_parts.append(make_swept_ribbon("CuirassWaistTrim", waist_v, [0.005, 0.0065, 0.0075, 0.009, 0.0075, 0.0065, 0.005], aspect_y=0.55, mat=mats["bronze"], samples=26))

    neck_v = snap_front_points_to_mesh([
        (-0.128, -0.045, 1.340), (-0.072, -0.095, 1.318), (0.0, -0.115, 1.272),
        (0.072, -0.095, 1.318), (0.128, -0.045, 1.340)
    ], cuirass, push_out=0.0045)
    trim_parts.append(make_swept_ribbon("CuirassNeckTrim", neck_v, [0.0058] * 5, aspect_y=0.55, mat=mats["bronze"], samples=24))

    for sx in (-1.0, 1.0):
        rib = snap_front_points_to_mesh([
            (sx * 0.072, -0.102, 1.318), (sx * 0.068, -0.160, 1.245),
            (sx * 0.040, -0.135, 1.162), (sx * 0.010, -0.125, 1.062)
        ], cuirass, push_out=0.0045)
        trim_parts.append(make_swept_ribbon(f"CuirassRib_{sx}", rib, [0.0046] * 4, aspect_y=0.60, mat=mats["bronze"], samples=20))

    # Snap 3 sapphire chest gems cleanly outside front cuirass surface
    for gname, g_pos, gs in [
        ("ChestGemC", (0.0, -0.140, 1.274), (0.011, 0.008, 0.015)),
        ("ChestGemL", (0.062, -0.115, 1.320), (0.0085, 0.006, 0.011)),
        ("ChestGemR", (-0.062, -0.115, 1.320), (0.0085, 0.006, 0.011)),
    ]:
        snapped_g = snap_front_points_to_mesh([g_pos], cuirass, push_out=0.007)[0]
        armored_objs.append(make_faceted_diamond_gem(gname, snapped_g, gs, (-14.0, 0.0, 0.0), mats["gem"]))

    # 3. Swept Fan-Shaped Shoulder Pauldrons
    for side, sx in [("L", 1.0), ("R", -1.0)]:
        bm_p = bmesh.new()
        nx_p, ny_p = 10, 10
        pgrid = []
        for ix in range(nx_p + 1):
            tx = ix / float(nx_p)
            row = []
            for iy in range(ny_p + 1):
                ty = (iy / float(ny_p)) * 2.0 - 1.0
                px = sx * (0.116 + tx * 0.148)
                fan_w = 0.074 + 0.054 * (tx ** 0.85)
                py = -0.022 + ty * fan_w
                arch = math.sin(tx * math.pi * 0.72) * 0.036 - (tx ** 2.2) * 0.030
                curl = -(ty * ty) * (0.024 + 0.022 * tx)
                pz = 1.385 + arch + curl
                row.append(bm_p.verts.new((px, py, pz)))
            pgrid.append(row)
        for ix in range(nx_p):
            for iy in range(ny_p):
                f = bm_p.faces.new((pgrid[ix][iy], pgrid[ix + 1][iy], pgrid[ix + 1][iy + 1], pgrid[ix][iy + 1]))
                f.smooth = True
        bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
        pmesh = bpy.data.meshes.new(f"Pauldron_{side}_Mesh")
        bm_p.to_mesh(pmesh)
        bm_p.free()
        pobj = bpy.data.objects.new(f"Pauldron_{side}", pmesh)
        link_obj(pobj, mats["light_blue"])
        mod = pobj.modifiers.new("Solidify", "SOLIDIFY")
        mod.thickness = 0.011
        mod.offset = 0.5
        bpy.context.view_layer.objects.active = pobj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        armored_objs.append(pobj)

        outer_rim = [Vector((sx * (0.116 + (i / 10.0) * 0.148), -0.022 - (0.074 + 0.054 * ((i / 10.0) ** 0.85)), 1.385 + math.sin((i / 10.0) * math.pi * 0.72) * 0.036 - ((i / 10.0) ** 2.2) * 0.030 - (0.024 + 0.022 * (i / 10.0)) + 0.005)) for i in range(11)]
        tip_rim = [Vector((sx * 0.264, -0.022 + t * 0.128, 1.385 + math.sin(math.pi * 0.72) * 0.036 - 0.030 - (t * t) * 0.046 + 0.005)) for t in np.linspace(-1.0, 1.0, 9)]
        back_rim = [Vector((sx * (0.116 + (1.0 - i / 10.0) * 0.148), -0.022 + (0.074 + 0.054 * (((1.0 - i / 10.0)) ** 0.85)), 1.385 + math.sin((1.0 - i / 10.0) * math.pi * 0.72) * 0.036 - ((1.0 - i / 10.0) ** 2.2) * 0.030 - (0.024 + 0.022 * (1.0 - i / 10.0)) + 0.005)) for i in range(11)]
        full_rim = outer_rim + tip_rim[1:-1] + back_rim
        trim_parts.append(make_swept_ribbon(f"PauldronRim_{side}", full_rim, [0.0072] * len(full_rim), aspect_y=0.65, mat=mats["bronze"], samples=32))

        for rib_ty in (-0.36, 0.0, 0.36):
            rpts = []
            for tx in np.linspace(0.05, 0.96, 6):
                fan_w = 0.074 + 0.054 * (tx ** 0.85)
                py = -0.022 + rib_ty * fan_w
                pz = 1.385 + math.sin(tx * math.pi * 0.72) * 0.036 - (tx ** 2.2) * 0.030 - (rib_ty * rib_ty) * (0.024 + 0.022 * tx) + 0.007
                rpts.append(Vector((sx * (0.116 + tx * 0.148), py, pz)))
            trim_parts.append(make_swept_ribbon(f"PauldronRib_{side}_{rib_ty}", rpts, [0.0046] * 6, aspect_y=0.55, mat=mats["bronze"], samples=14))

    # 4. Upper Arm Leather Straps (smooth clipped horizontal rings!)
    for side, sx in [("L", 1.0), ("R", -1.0)]:
        def pred_arm_band(f, u, sx=sx):
            c = f.calc_center_median()
            bones = [dom_bone[u[v.index]] for v in f.verts]
            tb = "upperarm_l" if sx > 0 else "upperarm_r"
            return (tb in bones) and (1.22 <= c.z <= 1.31)
        def sdf_arm_band(p):
            return max(1.246 - p.z, p.z - 1.278)
        armored_objs.append(extract_smooth_clipped_shell(f"ArmBand_{side}", body_obj, used_sorted, pred_arm_band, sdf_arm_band, thickness=0.006, offset=0.003, mat=mats["leather"], smooth_iters=2))

    # 5. Fingerless Royal Blue Forearm Gloves (razor-clean elbow rim & palm edge!)
    for side, sx in [("L", 1.0), ("R", -1.0)]:
        def pred_glove(f, u, sx=sx):
            c = f.calc_center_median()
            bones = [dom_bone[u[v.index]] for v in f.verts]
            la = "lowerarm_l" if sx > 0 else "lowerarm_r"
            ha = "hand_l" if sx > 0 else "hand_r"
            return any(b in (la, ha) for b in bones) and (0.35 <= c.x * sx <= 0.51) and (c.y >= -0.25)

        def sdf_glove(p, sx=sx):
            return max(0.376 - p.x * sx, p.x * sx - 0.492, -0.222 - p.y)

        glove = extract_smooth_clipped_shell(f"Glove_{side}", body_obj, used_sorted, pred_glove, sdf_glove, thickness=0.005, offset=0.0035, mat=mats["blue"], smooth_iters=2)
        armored_objs.append(glove)

        # Clean bronze cuff band along exact upper edge of glove
        def pred_gcuff(f, u, sx=sx):
            c = f.calc_center_median()
            return (0.36 <= c.x * sx <= 0.42) and (1.04 < c.z < 1.19)
        def sdf_gcuff(p, sx=sx):
            return max(0.376 - p.x * sx, p.x * sx - 0.398)
        gcuff = extract_smooth_clipped_shell(f"GloveCuff_{side}", body_obj, used_sorted, pred_gcuff, sdf_gcuff, thickness=0.006, offset=0.0065, mat=mats["bronze"], smooth_iters=2)
        armored_objs.append(gcuff)

    # 6. Heraldic Diamond-Pointed Royal Blue Back Cape + Bronze Border & Inner Arches
    bm_c = bmesh.new()
    nx_c, nz_c = 12, 16
    cgrid = []
    for iz in range(nz_c + 1):
        t = iz / float(nz_c)
        cz = 1.375 - t * 0.600
        if t < 0.58:
            half_w = 0.135 + 0.045 * math.sin((t / 0.58) * math.pi * 0.5)
        else:
            u_tip = (t - 0.58) / 0.42
            half_w = 0.180 * (1.0 - u_tip * 0.92)
        cy_base = 0.092 + t * 0.068
        row = []
        for ix in range(nx_c + 1):
            ux = (ix / float(nx_c)) * 2.0 - 1.0
            px = ux * half_w
            z_drop = -0.055 * (1.0 - abs(ux)) * (t ** 1.6)
            pleat = math.cos(ux * math.pi * 1.5) * 0.012 * t - (1.0 - ux * ux) * 0.018
            row.append(bm_c.verts.new((px, cy_base + pleat, cz + z_drop)))
        cgrid.append(row)
    for iz in range(nz_c):
        for ix in range(nx_c):
            f = bm_c.faces.new((cgrid[iz][ix], cgrid[iz][ix + 1], cgrid[iz + 1][ix + 1], cgrid[iz + 1][ix]))
            f.smooth = True

    left_edge = [cgrid[iz][0].co.copy() + Vector((0, 0.005, 0)) for iz in range(nz_c + 1)]
    right_edge = [cgrid[iz][-1].co.copy() + Vector((0, 0.005, 0)) for iz in range(nz_c, -1, -1)]
    bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
    cmesh = bpy.data.meshes.new("HeroCape_Mesh")
    bm_c.to_mesh(cmesh)
    bm_c.free()
    cape_obj = bpy.data.objects.new("HeroCape", cmesh)
    link_obj(cape_obj, mats["cape"])
    cmod = cape_obj.modifiers.new("Solidify", "SOLIDIFY")
    cmod.thickness = 0.010
    cmod.offset = 0.0
    bpy.context.view_layer.objects.active = cape_obj
    bpy.ops.object.modifier_apply(modifier=cmod.name)
    armored_objs.append(cape_obj)

    cape_border = left_edge + right_edge
    trim_parts.append(make_swept_ribbon("CapeBorder", cape_border, [0.0065] * len(cape_border), aspect_y=0.65, mat=mats["bronze"], samples=40))
    for sx in (-1.0, 1.0):
        inner_arch = [
            Vector((sx * 0.045, 0.100, 1.365)),
            Vector((sx * 0.065, 0.130, 1.180)),
            Vector((sx * 0.095, 0.155, 1.000)),
            Vector((sx * 0.025, 0.156, 0.850)),
        ]
        trim_parts.append(make_swept_ribbon(f"CapeFiligree_{sx}", inner_arch, [0.0045] * 4, aspect_y=0.55, mat=mats["bronze"], samples=20))

    # 7. Fitted Royal Blue Trousers (razor-clean waist & ankle cuts) + Proud Bronze Piping
    def pred_trousers(f, u):
        c = f.calc_center_median()
        bones = [dom_bone[u[v.index]] for v in f.verts]
        if not any(b in ("pelvis", "spine_01", "thigh_l", "thigh_r", "calf_l", "calf_r") for b in bones):
            return False
        if any(b in ("upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "hand_l", "hand_r") for b in bones):
            return False
        return 0.24 <= c.z <= 1.07

    def sdf_trousers(p):
        return max(0.28 - p.z, p.z - 1.032)

    trousers = extract_smooth_clipped_shell("HeroTrousers", body_obj, used_sorted, pred_trousers, sdf_trousers, thickness=0.005, offset=0.0035, mat=mats["blue"], smooth_iters=2)
    armored_objs.append(trousers)

    # Snap trouser filigree piping PROUDLY outside outermost front & back trousers
    for sx in (-1.0, 1.0):
        leg_front_trim = snap_front_points_to_mesh([
            (sx * 0.155, -0.025, 0.945),
            (sx * 0.152, -0.088, 0.820),
            (sx * 0.115, -0.102, 0.660),
            (sx * 0.105, -0.095, 0.515),
            (sx * 0.138, -0.095, 0.425),
        ], trousers, push_out=0.0042)
        trim_parts.append(make_swept_ribbon(f"TrouserTrimFront_{sx}", leg_front_trim, [0.0045] * 5, aspect_y=0.60, mat=mats["bronze"], samples=22))

        leg_back_trim = snap_back_points_to_mesh([
            (sx * 0.140, 0.055, 0.940),
            (sx * 0.142, 0.080, 0.790),
            (sx * 0.132, 0.042, 0.620),
            (sx * 0.145, 0.028, 0.425),
        ], trousers, push_out=0.0042)
        trim_parts.append(make_swept_ribbon(f"TrouserTrimBack_{sx}", leg_back_trim, [0.0045] * 4, aspect_y=0.60, mat=mats["bronze"], samples=20))

    # 8. Knee-High Dark Brown Leather Boots (Shaft clipped cleanly above ankle + Smooth Sculpted Leather Boot Foot!)
    def pred_boots(f, u):
        c = f.calc_center_median()
        bones = [dom_bone[u[v.index]] for v in f.verts]
        return any(b in ("calf_l", "calf_r", "foot_l", "foot_r") for b in bones) and (0.06 <= c.z <= 0.46)

    def sdf_boots(p):
        top_z = 0.405 + 0.026 * max(0.0, (-p.y - 0.03) / 0.08)
        return max(p.z - top_z, 0.082 - p.z)

    boot_shaft = extract_smooth_clipped_shell("HeroBootShaft", body_obj, used_sorted, pred_boots, sdf_boots, thickness=0.0075, offset=0.007, mat=mats["leather"], smooth_iters=2)

    # Sculpt sleek smooth almond leather BootFoot_L/R resting flush at Z=0.0 (zero bare toes!)
    boot_parts = [boot_shaft]
    for side, sx in [("L", 1.0), ("R", -1.0)]:
        bm_f = bmesh.new()
        cx = sx * 0.175
        # Profile rings from back heel/ankle smoothly forward to rounded almond toe tip
        # Each tuple: (y_center, z_bot, z_top, half_w, yaw_deg)
        sections = [
            (0.015, 0.012, 0.088, 0.042),
            (-0.018, 0.000, 0.118, 0.052),
            (-0.062, 0.000, 0.088, 0.053),
            (-0.112, 0.000, 0.068, 0.051),
            (-0.158, 0.000, 0.056, 0.046),
            (-0.194, 0.002, 0.042, 0.035),
            (-0.214, 0.010, 0.028, 0.018),
        ]
        n_ring = 16
        f_rings = []
        for si, (sy, zb, zt, hw) in enumerate(sections):
            ring = []
            for k in range(n_ring):
                ang = (k / float(n_ring)) * math.tau
                ca = math.cos(ang)
                sa = math.sin(ang)
                px = cx + ca * hw
                if sa < 0.0:
                    # Flat sole bottom
                    pz = zb + (1.0 + sa) * 0.008
                else:
                    # Smooth domed leather instep
                    pz = zb + 0.014 + (zt - zb - 0.014) * (sa ** 0.82)
                # Slight natural toe-out yaw (~5 deg)
                py = sy - sx * (px - cx) * 0.08
                ring.append(bm_f.verts.new((px, py, pz)))
            f_rings.append(ring)

        for i in range(len(f_rings) - 1):
            r0, r1 = f_rings[i], f_rings[i + 1]
            for k in range(n_ring):
                k2 = (k + 1) % n_ring
                f = bm_f.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
                f.smooth = True

        # Cap heel & toe tip cleanly
        heel_c = bm_f.verts.new((cx, 0.024, 0.048))
        for k in range(n_ring):
            k2 = (k + 1) % n_ring
            f = bm_f.faces.new((heel_c, f_rings[0][k2], f_rings[0][k]))
            f.smooth = True
        toe_c = bm_f.verts.new((cx, -0.224, 0.016))
        for k in range(n_ring):
            k2 = (k + 1) % n_ring
            f = bm_f.faces.new((f_rings[-1][k], f_rings[-1][k2], toe_c))
            f.smooth = True

        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        fmesh = bpy.data.meshes.new(f"BootFoot_{side}_Mesh")
        bm_f.to_mesh(fmesh)
        bm_f.free()
        fobj = bpy.data.objects.new(f"BootFoot_{side}", fmesh)
        link_obj(fobj, mats["leather"])
        boot_parts.append(fobj)

    boots = join_objects(boot_parts, "HeroBoots", mats["leather"])
    armored_objs.append(boots)

    for side, sx in [("L", 1.0), ("R", -1.0)]:
        def pred_cuff(f, u, sx=sx):
            c = f.calc_center_median()
            return (c.x * sx > 0.04) and (0.35 <= c.z <= 0.46)
        def sdf_cuff(p):
            top_z = 0.412 + 0.026 * max(0.0, (-p.y - 0.03) / 0.08)
            return max(0.376 - p.z, p.z - top_z)
        cuff = extract_smooth_clipped_shell(f"BootCuff_{side}", body_obj, used_sorted, pred_cuff, sdf_cuff, thickness=0.007, offset=0.011, mat=mats["leather"], smooth_iters=2)
        armored_objs.append(cuff)

        # Bronze cuff top trim & ankle band snapped cleanly outside post-Solidify boots/cuff
        for bz, tgt_obj, rad_s in [(0.416, cuff, 0.0052), (0.145, boots, 0.0046)]:
            ring_pts = []
            cx, cy = sx * 0.155, -0.038
            for k in range(15):
                ang = (k / 14.0) * math.tau
                pz_off = 0.022 * max(0.0, -math.sin(ang)) if bz > 0.3 else 0.0
                ring_pts.append(Vector((cx + math.cos(ang) * 0.072, cy + math.sin(ang) * 0.076, bz + pz_off)))
            snapped = snap_curve_to_mesh(ring_pts, tgt_obj, push_out=0.0038)
            trim_parts.append(make_swept_ribbon(f"BootBronze_{side}_{bz}", snapped, [rad_s] * len(snapped), aspect_y=0.65, mat=mats["bronze"], samples=24))

        for sz in (0.320, 0.240):
            spts = snap_curve_to_mesh([
                Vector((sx * 0.152 + math.cos(a) * 0.068, -0.042 + math.sin(a) * 0.072, sz))
                for a in np.linspace(0, math.tau, 15)
            ], boots, push_out=0.0042)
            leather_parts.append(make_swept_ribbon(f"BootStrap_{side}_{sz}", spts, [0.0085] * len(spts), aspect_y=0.45, mat=mats["leather"], samples=24))

    # 9. Left-Thigh Strap + Prominent Angled Waist Utility Belt + Buckle + Twin Back-Right Canisters!
    thigh_strap_pts = snap_curve_to_mesh([
        Vector((0.118 + math.cos(a) * 0.095, -0.020 + math.sin(a) * 0.095, 0.720))
        for a in np.linspace(0, math.tau, 17)
    ], trousers, push_out=0.006)
    leather_parts.append(make_swept_ribbon("LeftThighStrap", thigh_strap_pts, [0.012] * len(thigh_strap_pts), aspect_y=0.42, mat=mats["leather"], samples=26))

    # Prominent flat wide angled waist belt sitting proudly outside trousers
    belt_pts = []
    for k in range(25):
        ang = (k / 24.0) * math.tau
        bx = math.cos(ang) * 0.175
        by = math.sin(ang) * 0.145
        bz = 1.002 - 0.024 * math.cos(ang) - 0.010 * math.sin(ang)
        belt_pts.append(Vector((bx, by, bz)))
    snapped_belt = snap_curve_to_mesh(belt_pts, trousers, push_out=0.013)
    leather_parts.append(make_swept_ribbon("WaistBelt", snapped_belt, [0.028] * len(snapped_belt), aspect_y=0.30, mat=mats["leather"], samples=36))

    # Bronze front belt buckle snapped proudly in front of belt
    buckle_pos = snap_front_points_to_mesh([(0.0, -0.155, 1.002)], trousers, push_out=0.024)[0]
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=buckle_pos)
    buckle = bpy.context.active_object
    buckle.name = "BeltBuckle"
    buckle.scale = (0.060, 0.022, 0.056)
    buckle.rotation_euler = (math.radians(8.0), math.radians(-8.0), 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bv = buckle.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.005
    bv.segments = 2
    bpy.ops.object.modifier_apply(modifier=bv.name)
    link_obj(buckle, mats["bronze"])
    trim_parts.append(buckle)

    # Twin Hanging Scroll Canisters on Back-Right Hip (X < 0, Y > 0)
    for ci, (cx, cy, cz, rz) in enumerate([(-0.148, 0.112, 0.895, 6.0), (-0.186, 0.078, 0.905, -4.0)]):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.024, depth=0.175, location=(cx, cy, cz), rotation=(math.radians(10.0), math.radians(rz), 0.0))
        can = bpy.context.active_object
        can.name = f"Canister_{ci}"
        link_obj(can, mats["leather"])
        leather_parts.append(can)
        for end_z in (-0.088, 0.088):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.027, depth=0.022, location=(cx, cy - end_z * 0.16, cz + end_z), rotation=(math.radians(10.0), math.radians(rz), 0.0))
            cap = bpy.context.active_object
            cap.name = f"CanisterCap_{ci}_{end_z}"
            link_obj(cap, mats["bronze"])
            trim_parts.append(cap)

    bronze_obj = join_objects(trim_parts, "HeroTrimBronze", mats["bronze"])
    leather_obj = join_objects(leather_parts, "HeroLeatherExtras", mats["leather"])
    armored_objs.extend([bronze_obj, leather_obj])
    return [o for o in armored_objs if o is not None]


def build_armature_and_weights(pts_bl, vgroups, rig_data, weights_data, body_obj, used_sorted, base_to_body, head_objs, armor_objs):
    def eval_joint_spec(spec):
        strat = spec.get("strategy", "CUBE")
        if strat == "CUBE":
            ids = expand_vgroup_ranges(vgroups, spec["cube_name"])
            if ids:
                return Vector(tuple(pts_bl[ids].mean(axis=0)))
        elif strat == "MEAN":
            ids = spec.get("vertex_indices", [])
            if ids:
                return Vector(tuple(pts_bl[ids].mean(axis=0)))
        dp = spec.get("default_position", [0, 0, 0])
        return Vector((dp[0] * 0.1, dp[1] * 0.1, dp[2] * 0.1 + 0.9))

    arm_data = bpy.data.armatures.new("HeroArmature")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = {}
    for bname, binfo in rig_data.items():
        eb = arm_data.edit_bones.new(bname)
        eb.head = eval_joint_spec(binfo["head"])
        eb.tail = eval_joint_spec(binfo["tail"])
        if (eb.tail - eb.head).length < 0.005:
            eb.tail = eb.head + Vector((0.0, 0.0, 0.05))
        eb.roll = float(binfo.get("roll", 0.0))
        eb.use_connect = False
        ebones[bname] = eb

    for bname, binfo in rig_data.items():
        par = binfo.get("parent", "")
        if par and par in ebones:
            ebones[bname].parent = ebones[par]

    eb_pony = arm_data.edit_bones.new("ponytail_01")
    eb_pony.head = hpt(0.0, 0.042, 1.695)
    eb_pony.tail = hpt(0.0, 0.165, 1.410)
    eb_pony.parent = ebones["head"]

    eb_c1 = arm_data.edit_bones.new("cape_01")
    eb_c1.head = Vector((0.0, 0.095, 1.370))
    eb_c1.tail = Vector((0.0, 0.130, 1.090))
    eb_c1.parent = ebones["spine_03"]

    eb_c2 = arm_data.edit_bones.new("cape_02")
    eb_c2.head = Vector((0.0, 0.130, 1.090))
    eb_c2.tail = Vector((0.0, 0.160, 0.785))
    eb_c2.parent = eb_c1

    hand_r_h = ebones["hand_r"].head.copy()
    hand_r_t = ebones["hand_r"].tail.copy()
    eb_wep = arm_data.edit_bones.new("WeaponHold.R")
    eb_wep.head = (hand_r_h + hand_r_t) * 0.5 + Vector((0.015, -0.025, -0.015))
    eb_wep.tail = eb_wep.head + Vector((0.0, 0.0, 0.10))
    eb_wep.roll = 0.0
    eb_wep.parent = ebones["hand_r"]

    hand_l_h = ebones["hand_l"].head.copy()
    hand_l_t = ebones["hand_l"].tail.copy()
    eb_wep_l = arm_data.edit_bones.new("WeaponHold.L")
    eb_wep_l.head = (hand_l_h + hand_l_t) * 0.5 + Vector((-0.015, -0.025, -0.015))
    eb_wep_l.tail = eb_wep_l.head + Vector((0.0, 0.0, 0.10))
    eb_wep_l.roll = 0.0
    eb_wep_l.parent = ebones["hand_l"]

    bpy.ops.object.mode_set(mode="OBJECT")

    for bname in rig_data.keys():
        body_obj.vertex_groups.new(name=bname)
    for bname, pairs in weights_data["weights"].items():
        if bname not in body_obj.vertex_groups:
            continue
        vg = body_obj.vertex_groups[bname]
        for orig_vid, wt in pairs:
            if orig_vid in base_to_body:
                vg.add([base_to_body[orig_vid]], float(wt), "REPLACE")
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    body_obj.parent = arm_obj

    for obj in head_objs:
        if obj is None:
            continue
        if obj.name == "HeroHair":
            vg_h = obj.vertex_groups.new(name="head")
            vg_p = obj.vertex_groups.new(name="ponytail_01")
            pony_y_cut = hpt(0.0, 0.065, 1.70).y
            pony_z_cut = hpt(0.0, 0.065, 1.70).z
            for v in obj.data.vertices:
                if v.co.y > pony_y_cut and v.co.z < pony_z_cut:
                    pw = min(0.95, max(0.0, (pony_z_cut - v.co.z) / 0.28))
                    vg_p.add([v.index], pw, "REPLACE")
                    vg_h.add([v.index], 1.0 - pw, "REPLACE")
                else:
                    vg_h.add([v.index], 1.0, "REPLACE")
        else:
            vg = obj.vertex_groups.new(name="head")
            vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
        amod = obj.modifiers.new("Armature", "ARMATURE")
        amod.object = arm_obj
        obj.parent = arm_obj

    for obj in armor_objs:
        if obj is None:
            continue
        if obj.name == "HeroCape":
            vg_s = obj.vertex_groups.new(name="spine_03")
            vg_c1 = obj.vertex_groups.new(name="cape_01")
            vg_c2 = obj.vertex_groups.new(name="cape_02")
            for v in obj.data.vertices:
                t = max(0.0, min(1.0, (1.375 - v.co.z) / 0.60))
                if t < 0.25:
                    vg_s.add([v.index], 1.0 - t * 2.0, "REPLACE")
                    vg_c1.add([v.index], t * 2.0, "REPLACE")
                elif t < 0.60:
                    u = (t - 0.25) / 0.35
                    vg_s.add([v.index], 0.5 * (1.0 - u), "REPLACE")
                    vg_c1.add([v.index], 0.5 + 0.35 * math.sin(u * math.pi), "REPLACE")
                    vg_c2.add([v.index], 0.5 * u, "REPLACE")
                else:
                    u = (t - 0.60) / 0.40
                    vg_c1.add([v.index], 0.45 * (1.0 - u), "REPLACE")
                    vg_c2.add([v.index], 0.55 + 0.45 * u, "REPLACE")
        elif obj.name.startswith("Pauldron_"):
            side = "l" if obj.name.endswith("_L") else "r"
            vg_cl = obj.vertex_groups.new(name=f"clavicle_{side}")
            vg_ua = obj.vertex_groups.new(name=f"upperarm_{side}")
            vg_sp = obj.vertex_groups.new(name="spine_03")
            for v in obj.data.vertices:
                ax = abs(v.co.x)
                u = max(0.0, min(1.0, (ax - 0.12) / 0.14))
                vg_sp.add([v.index], 0.35 * (1.0 - u), "REPLACE")
                vg_cl.add([v.index], 0.45 * (1.0 - u) + 0.25, "REPLACE")
                vg_ua.add([v.index], 0.20 + 0.55 * u, "REPLACE")
        else:
            for bname in rig_data.keys():
                obj.vertex_groups.new(name=bname)
            dt = obj.modifiers.new("WeightTransfer", "DATA_TRANSFER")
            dt.object = body_obj
            dt.use_vert_data = True
            dt.data_types_verts = {"VGROUP_WEIGHTS"}
            dt.vert_mapping = "POLYINTERP_NEAREST"
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=dt.name)

        amod = obj.modifiers.new("Armature", "ARMATURE")
        amod.object = arm_obj
        obj.parent = arm_obj

    return arm_obj


def bake_humanoid_animations(arm_obj):
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")

    rest_world_rot = {}
    rest_world_dir = {}
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"
        rest_world_rot[pb.name] = pb.bone.matrix_local.to_3x3()
        d = (pb.bone.tail_local - pb.bone.head_local)
        rest_world_dir[pb.name] = d.normalized() if d.length > 1e-5 else Vector((0, 0, 1))

    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()

    def set_pose_world_eulers(pbones, frame, world_eulers_deg, root_delta=None):
        for bn, deg in world_eulers_deg.items():
            if bn not in pbones:
                continue
            pb = pbones[bn]
            w_rot = Euler(tuple(math.radians(a) for a in deg), "XYZ").to_matrix()
            r_mat = rest_world_rot[bn]
            pb.rotation_quaternion = (r_mat.inverted() @ w_rot @ r_mat).to_quaternion()
            pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        if root_delta is not None and "pelvis" in pbones:
            pb = pbones["pelvis"]
            pb.location = rest_world_rot["pelvis"].inverted() @ Vector(root_delta)
            pb.keyframe_insert(data_path="location", frame=frame)

    def point_limb_chain(pbones, frame, b_upper, b_lower, dir_upper_world, dir_lower_world, extra_twist_deg=0.0):
        # Compute exact hierarchical swing quaternions so upper & lower limb bones point cleanly in world space!
        du = Vector(dir_upper_world).normalized()
        ru = rest_world_dir[b_upper]
        q_u_world = ru.rotation_difference(du)
        rm_u = rest_world_rot[b_upper]
        pb_u = pbones[b_upper]
        pb_u.rotation_quaternion = (rm_u.inverted() @ q_u_world.to_matrix() @ rm_u).to_quaternion()
        pb_u.keyframe_insert(data_path="rotation_quaternion", frame=frame)

        # Lower bone's rest direction after parent upper rotation is q_u_world @ rest_dir(lower)
        dl = Vector(dir_lower_world).normalized()
        rl_after_parent = (q_u_world @ rest_world_dir[b_lower]).normalized()
        q_l_delta_world = rl_after_parent.rotation_difference(dl)
        w_l_rot = q_l_delta_world.to_matrix() @ q_u_world.to_matrix()
        # Local rotation relative to parent's world rotation (q_u_world)
        w_l_rel_parent = q_u_world.to_matrix().inverted() @ w_l_rot
        rm_l = rest_world_rot[b_lower]
        pb_l = pbones[b_lower]
        pb_l.rotation_quaternion = (rm_l.inverted() @ w_l_rel_parent @ rm_l).to_quaternion()
        pb_l.keyframe_insert(data_path="rotation_quaternion", frame=frame)

    def _curl_fingers(pbones, frame, side, curl_on):
        # Tested against MakeHuman rest bone axes: positive local +X curls both left and right digits inward into palm
        curls = (
            {
                f"index_01_{side}": 62.0, f"index_02_{side}": 78.0, f"index_03_{side}": 55.0,
                f"middle_01_{side}": 66.0, f"middle_02_{side}": 82.0, f"middle_03_{side}": 55.0,
                f"thumb_01_{side}": 26.0, f"thumb_02_{side}": 34.0,
            }
            if curl_on else
            {
                f"index_01_{side}": 14.0, f"index_02_{side}": 18.0, f"index_03_{side}": 12.0,
                f"middle_01_{side}": 16.0, f"middle_02_{side}": 20.0, f"middle_03_{side}": 14.0,
                f"thumb_01_{side}": 8.0, f"thumb_02_{side}": 10.0,
            }
        )
        for bn, deg in curls.items():
            pb = pbones.get(bn)
            if pb is None:
                continue
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Euler((math.radians(deg), 0.0, 0.0), "XYZ").to_quaternion()
            pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)

    def solve_arm_ik(pbones, frame, side, target_hand_pos, pole_dir, curl_fingers=True):
        b_u = f"upperarm_{side}"
        b_l = f"lowerarm_{side}"
        b_h = f"hand_{side}"
        pb_u = pbones[b_u]
        pb_l = pbones[b_l]
        pb_h = pbones[b_h]
        pb_u.rotation_quaternion = (1, 0, 0, 0)
        pb_l.rotation_quaternion = (1, 0, 0, 0)
        pb_h.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()

        S = pb_u.matrix.translation.copy()
        L1 = pb_u.bone.length
        L2 = pb_l.bone.length
        tgt = Vector(target_hand_pos)
        D = tgt - S
        d_raw = D.length
        u_dir = D.normalized() if d_raw > 1e-5 else Vector((0, -1, 0))
        d = max(abs(L1 - L2) + 0.015, min(L1 + L2 - 0.004, d_raw))

        pvec = Vector(pole_dir)
        perp = pvec - u_dir * pvec.dot(u_dir)
        if perp.length < 1e-4:
            perp = Vector((0, 0, -1)).cross(u_dir)
        perp.normalize()
        cos_a = max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d)))
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
        E = S + u_dir * (L1 * cos_a) + perp * (L1 * sin_a)

        # Solve upper arm relative to its evaluated parent (shoulder/clavicle)
        par_u = pb_u.parent.matrix.to_3x3() if pb_u.parent else Matrix.Identity(3)
        rest_rel_u = (pb_u.parent.bone.matrix_local.to_3x3().inverted() @ rest_world_rot[b_u]) if pb_u.parent else rest_world_rot[b_u]
        cur_u_dir = pb_u.matrix.to_3x3().col[1].normalized()
        q_u_swing = cur_u_dir.rotation_difference((E - S).normalized())
        w_u_target = q_u_swing.to_matrix() @ pb_u.matrix.to_3x3()
        pb_u.rotation_quaternion = (rest_rel_u.inverted() @ par_u.inverted() @ w_u_target).to_quaternion()
        pb_u.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        bpy.context.view_layer.update()

        # Solve lower arm relative to evaluated upper arm
        par_l = pb_u.matrix.to_3x3()
        rest_rel_l = rest_world_rot[b_u].inverted() @ rest_world_rot[b_l]
        cur_l_dir = pb_l.matrix.to_3x3().col[1].normalized()
        actual_tgt = S + u_dir * d
        q_l_swing = cur_l_dir.rotation_difference((actual_tgt - E).normalized())
        w_l_target = q_l_swing.to_matrix() @ pb_l.matrix.to_3x3()
        pb_l.rotation_quaternion = (rest_rel_l.inverted() @ par_l.inverted() @ w_l_target).to_quaternion()
        pb_l.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        pb_h.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        bpy.context.view_layer.update()
        _curl_fingers(pbones, frame, side, curl_fingers)
        return pb_h.matrix.translation.copy()

    def orient_weapon_bone(pbones, frame, bone_name, fwd_world, up_world):
        if bone_name not in pbones:
            return Vector((0, 0, 0))
        bpy.context.view_layer.update()
        pb = pbones[bone_name]
        z_c = Vector(fwd_world).normalized()
        y_c = Vector(up_world).normalized()
        x_c = y_c.cross(z_c)
        if x_c.length < 1e-4:
            x_c = Vector((1, 0, 0))
        x_c.normalize()
        y_c = z_c.cross(x_c).normalized()
        target_world = Matrix((x_c, y_c, z_c)).transposed()
        par_eval = pb.parent.matrix.to_3x3() if pb.parent else Matrix.Identity(3)
        rest_rel = (pb.parent.bone.matrix_local.to_3x3().inverted() @ rest_world_rot[bone_name]) if pb.parent else rest_world_rot[bone_name]
        pb.rotation_quaternion = (rest_rel.inverted() @ par_eval.inverted() @ target_world).to_quaternion()
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        bpy.context.view_layer.update()
        return pb.matrix.translation.copy()

    def make_action(name, fps_len, fn):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        for pb in arm_obj.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_quaternion = (1, 0, 0, 0)
        for frame in range(0, fps_len + 1, 2):
            t = frame / float(fps_len)
            fn(arm_obj.pose.bones, t, frame)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, act)
        strip.action_frame_end = fps_len
        arm_obj.animation_data.action = None

    def anim_idle(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (1.0 + s * 0.8, 0, 0),
            "spine_02": (1.0 + c * 0.8, 0, 0),
            "spine_03": (0.8, 0, s * 1.0),
            "head": (2.4 - s * 0.6, 0, s * 1.5),
            "ponytail_01": (3.0 + c * 2.5, 0, s * 2.0),
            "cape_01": (3.0 + s * 1.8, 0, 0),
            "cape_02": (4.0 + c * 2.2, 0, 0),
            "thigh_l": (-2.0, -3.5, 2.0), "calf_l": (4.0, 0, 0),
            "thigh_r": (1.5, 3.5, -2.0), "calf_r": (4.0, 0, 0),
            "index_01_r": (0, -32.0, 0), "index_02_r": (0, -46.0, 0),
            "middle_01_r": (0, -36.0, 0), "middle_02_r": (0, -48.0, 0),
            "ring_01_r": (0, -36.0, 0), "ring_02_r": (0, -48.0, 0),
            "pinky_01_r": (0, -34.0, 0), "pinky_02_r": (0, -44.0, 0),
        })
        # Graceful relaxed arms hanging beside hips (forearms angled gently forward-down!)
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.34, 0.04 + s * 0.02, -0.94), (0.20, -0.26, -0.94))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.34, 0.02 - s * 0.02, -0.94), (-0.18, -0.34, -0.92))

    def anim_run(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_knee = max(8.0, 42.0 - c * 38.0)
        r_knee = max(8.0, 42.0 + c * 38.0)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-10.0, s * 3.0, -s * 8.0),
            "spine_01": (-4.0, 0, s * 5.0),
            "spine_03": (-3.0, 0, s * 8.0),
            "head": (12.0, 0, -s * 5.0),
            "ponytail_01": (26.0 + abs(s) * 10.0, s * 5.0, -s * 8.0),
            "cape_01": (24.0 + c * 6.0, 0, s * 4.0),
            "cape_02": (28.0 + s * 8.0, 0, s * 6.0),
            "thigh_l": (-38.0 * s - 8.0, -4.0, 0),
            "calf_l": (l_knee, 0, 0),
            "foot_l": (-l_knee * 0.35, 0, 0),
            "thigh_r": (38.0 * s - 8.0, 4.0, 0),
            "calf_r": (r_knee, 0, 0),
            "foot_r": (-r_knee * 0.35, 0, 0),
            "index_01_r": (0, -32.0, 0), "middle_01_r": (0, -36.0, 0),
            "ring_01_r": (0, -36.0, 0), "pinky_01_r": (0, -34.0, 0),
        }, (0, 0, abs(c) * 0.045))
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.28, s * 0.65, -0.75), (0.14, -0.75 + s * 0.25, -0.35))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.28, -s * 0.65, -0.75), (-0.14, -0.75 - s * 0.25, -0.35))

    def anim_jump(pb, t, f):
        s = math.sin(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_02": (-8.0, 0, 0),
            "head": (8.0, 0, 0),
            "ponytail_01": (30.0 + s * 8.0, 0, 0),
            "cape_01": (30.0 + s * 6.0, 0, 0),
            "cape_02": (36.0 + s * 8.0, 0, 0),
            "thigh_l": (-36.0, -5.0, 0), "calf_l": (58.0, 0, 0),
            "thigh_r": (-16.0, 5.0, 0), "calf_r": (34.0, 0, 0),
        })
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.72, -0.15, -0.58), (0.45, -0.55, -0.60))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.72, -0.15, -0.58), (-0.45, -0.55, -0.60))

    def anim_sit(pb, t, f):
        s = math.sin(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (-5.0 + s * 1.5, 0, 0),
            "head": (5.0, 0, 0),
            "ponytail_01": (12.0 + s * 3.0, 0, 0),
            "cape_01": (18.0, 0, 0),
            "cape_02": (24.0, 0, 0),
            "thigh_l": (-72.0, -14.0, 14.0), "calf_l": (72.0, 0, 0),
            "thigh_r": (-72.0, 14.0, -14.0), "calf_r": (72.0, 0, 0),
        }, (0, 0, -0.05))
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.28, -0.35, -0.88), (-0.08, -0.88, -0.45))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.28, -0.35, -0.88), (0.08, -0.88, -0.45))

    def anim_attack(pb, t, f):
        sw = math.sin(t * math.pi)
        set_pose_world_eulers(pb, f, {
            "spine_02": (-6.0, 0, -16.0 * sw),
            "spine_03": (-8.0, 0, -18.0 * sw),
            "head": (8.0, 0, 14.0 * sw),
            "ponytail_01": (18.0 * sw, 0, 16.0 * sw),
            "cape_01": (18.0 * sw, 0, 14.0 * sw),
            "thigh_l": (-18.0 * sw, -5.0, 0), "calf_l": (24.0 * sw, 0, 0),
            "thigh_r": (16.0 * sw, 5.0, 0), "calf_r": (18.0 * sw, 0, 0),
        })
        _curl_fingers(pb, f, "r", True)
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.36, 0.15 * sw, -0.92), (0.22, -0.38, -0.88))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.38 + 0.25 * sw, -0.85 * sw - 0.12, -0.65 + 0.55 * sw), (-0.10 + 0.35 * sw, -0.92, -0.15 + 0.25 * sw))

    def anim_dodge(pb, t, f):
        lean = math.sin(t * math.pi)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-22.0 * lean, 0, 0),
            "spine_02": (-18.0 * lean, 0, 0),
            "head": (22.0 * lean, 0, 0),
            "ponytail_01": (36.0 * lean, 0, 0),
            "cape_01": (32.0 * lean, 0, 0),
            "thigh_l": (-40.0 * lean, -4.0, 0), "calf_l": (52.0 * lean, 0, 0),
            "thigh_r": (26.0 * lean, 4.0, 0), "calf_r": (38.0 * lean, 0, 0),
        })
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.35, 0.45 * lean, -0.85), (0.18, -0.45, -0.80))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.35, 0.45 * lean, -0.85), (-0.18, -0.45, -0.80))

    def anim_idle_rifle(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (2.0 + s * 0.8, 0, -9.0),
            "spine_02": (2.0 + c * 0.8, 0, -10.0),
            "spine_03": (1.5, 0, -8.0),
            "head": (-2.0, 0, 22.0 + s * 1.2),
            "ponytail_01": (6.0 + c * 2.0, 0, 18.0),
            "cape_01": (5.0 + s * 1.6, 0, 0),
            "cape_02": (6.0 + c * 2.0, 0, 0),
            "thigh_l": (-5.0, -4.0, 3.0), "calf_l": (10.0, 0, 0),
            "thigh_r": (5.0, 4.0, -3.0), "calf_r": (8.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((0.02 * sc, -0.26, -0.17 + s * 0.006))
        solve_arm_ik(pb, f, "r", r_target, (-0.72, 0.35, -0.60), True)
        fwd = Vector((0.46, -0.88, -0.07 + s * 0.012)).normalized()
        p_grip = orient_weapon_bone(pb, f, "WeaponHold.R", fwd, (0.0, 0.0, 1.0))
        l_target = p_grip + fwd * (0.21 * sc) + Vector((0.0, 0.0, 0.010))
        solve_arm_ik(pb, f, "l", l_target, (0.58, 0.22, -0.78), True)

    def anim_run_rifle(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_knee = max(8.0, 42.0 - c * 38.0)
        r_knee = max(8.0, 42.0 + c * 38.0)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-10.0, s * 2.5, -10.0 - s * 5.0),
            "spine_01": (-5.0, 0, -10.0),
            "spine_03": (-4.0, 0, -12.0),
            "head": (12.0, 0, 26.0),
            "ponytail_01": (26.0 + abs(s) * 10.0, 0, 18.0),
            "cape_01": (24.0 + c * 6.0, 0, 0),
            "cape_02": (28.0 + s * 8.0, 0, 0),
            "thigh_l": (-38.0 * s - 8.0, -4.0, 0), "calf_l": (l_knee, 0, 0), "foot_l": (-l_knee * 0.35, 0, 0),
            "thigh_r": (38.0 * s - 8.0, 4.0, 0), "calf_r": (r_knee, 0, 0), "foot_r": (-r_knee * 0.35, 0, 0),
        }, (0, 0, abs(c) * 0.045))
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((0.07 * sc, -0.26, -0.14 + c * 0.015))
        solve_arm_ik(pb, f, "r", r_target, (-0.68, 0.32, -0.66), True)
        fwd = Vector((0.52, -0.84, 0.14)).normalized()
        p_grip = orient_weapon_bone(pb, f, "WeaponHold.R", fwd, (0.0, 0.0, 1.0))
        l_target = p_grip + fwd * (0.21 * sc) + Vector((0.0, 0.0, 0.012))
        solve_arm_ik(pb, f, "l", l_target, (0.58, 0.22, -0.78), True)

    def anim_attack_rifle(pb, t, f):
        kick = math.sin(min(1.0, t / 0.32) * math.pi) if t < 0.32 else 0.0
        set_pose_world_eulers(pb, f, {
            "spine_01": (1.0 - kick * 4.0, 0, -12.0),
            "spine_02": (1.0 - kick * 5.0, 0, -12.0),
            "spine_03": (0.5 - kick * 4.0, 0, -10.0),
            "head": (-2.0 + kick * 3.0, 0, 32.0),
            "ponytail_01": (10.0 + kick * 8.0, 0, 24.0),
            "cape_01": (8.0 + kick * 8.0, 0, 0),
            "thigh_l": (-8.0, -4.0, 3.0), "calf_l": (14.0, 0, 0),
            "thigh_r": (10.0, 4.0, -3.0), "calf_r": (12.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((-0.02 * sc, -0.33 + kick * 0.055, -0.05 + kick * 0.02))
        solve_arm_ik(pb, f, "r", r_target, (-0.74, 0.34, -0.58), True)
        fwd = Vector((0.16, -0.985, 0.03 + kick * 0.12)).normalized()
        p_grip = orient_weapon_bone(pb, f, "WeaponHold.R", fwd, (0.0, 0.0, 1.0))
        l_target = p_grip + fwd * (0.21 * sc) + Vector((0.0, 0.0, 0.012))
        solve_arm_ik(pb, f, "l", l_target, (0.56, 0.25, -0.78), True)

    def anim_idle_bow(pb, t, f):
        # World-class heroic archer idle (Genshin/Zelda style): open 3/4 stance, BOTH arms 100% visible outside torso,
        # left hand carries recurve bow gracefully upright-forward at side, right hand poised freely near waist/quiver!
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (1.5 + s * 0.8, 0, -5.0),
            "spine_02": (1.5 + c * 0.6, 0, -5.0),
            "spine_03": (1.0, 0, -4.0),
            "head": (-1.5, 0, 12.0 + s * 1.2),
            "ponytail_01": (5.0 + s * 2.0, 0, 10.0),
            "cape_01": (5.0 + s * 1.5, 0, 0),
            "cape_02": (6.0 + c * 1.5, 0, 0),
            "thigh_l": (-4.5, -4.0, 3.0), "calf_l": (9.0, 0, 0),
            "thigh_r": (4.5, 4.0, -3.0), "calf_r": (8.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_l"].bone.length + pb["lowerarm_l"].bone.length) / 0.481
        # Left hand holds bow grip slightly outside & ahead of left hip so string clears forearm, braid & skirt 100%!
        l_target = S_l + Vector((0.15 * sc, -0.20 * sc, -0.22 * sc + s * 0.008))
        solve_arm_ik(pb, f, "l", l_target, (0.92, 0.34, -0.20), True)
        # Bow canted gracefully outward-forward so curved recurve silhouette clears braids, arm & skirt 100%!
        fwd = Vector((0.28, -0.942, -0.185)).normalized()
        up_b = Vector((0.18, -0.170, 0.968)).normalized()
        orient_weapon_bone(pb, f, "WeaponHold.L", fwd, up_b)
        # Right hand poised gracefully outside right hip/waist (zero arm-crossing or chest clipping!)
        r_target = S_r + Vector((-0.10 * sc, -0.13 * sc, -0.25 * sc - s * 0.006))
        solve_arm_ik(pb, f, "r", r_target, (-0.84, 0.42, -0.34), False)

    def anim_run_bow(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_knee = max(8.0, 42.0 - c * 38.0)
        r_knee = max(8.0, 42.0 + c * 38.0)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-10.0, s * 3.0, -s * 8.0),
            "spine_01": (-4.0, 0, s * 5.0),
            "spine_03": (-3.0, 0, s * 8.0),
            "head": (12.0, 0, -s * 5.0),
            "ponytail_01": (26.0 + abs(s) * 10.0, s * 5.0, -s * 8.0),
            "cape_01": (24.0 + c * 6.0, 0, s * 4.0),
            "cape_02": (28.0 + s * 8.0, 0, s * 6.0),
            "thigh_l": (-38.0 * s - 8.0, -4.0, 0), "calf_l": (l_knee, 0, 0), "foot_l": (-l_knee * 0.35, 0, 0),
            "thigh_r": (38.0 * s - 8.0, 4.0, 0), "calf_r": (r_knee, 0, 0), "foot_r": (-r_knee * 0.35, 0, 0),
        }, (0, 0, abs(c) * 0.045))
        bpy.context.view_layer.update()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        sc = (pb["upperarm_l"].bone.length + pb["lowerarm_l"].bone.length) / 0.481
        l_target = S_l + Vector((0.13 * sc, -0.21 * sc, -0.20 * sc + c * 0.018))
        solve_arm_ik(pb, f, "l", l_target, (0.90, 0.36, -0.22), True)
        orient_weapon_bone(pb, f, "WeaponHold.L", (0.24, -0.922, -0.305), (0.12, -0.295, 0.948))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.34, -s * 0.62, -0.72), (-0.22, -0.70 - s * 0.24, -0.36))
        _curl_fingers(pb, f, "r", False)

    def anim_attack_bow(pb, t, f):
        # True archery draw-and-loose biomechanics: 52-deg sideways archer stance, extended left bow arm,
        # high-and-outside right draw elbow pulling straight back to cheek/jaw with crisp follow-through release!
        if t < 0.48:
            draw = t / 0.48
        elif t < 0.64:
            draw = 1.0 - (t - 0.48) / 0.16
        else:
            draw = 0.0
        snap = math.sin(max(0.0, min(1.0, (t - 0.48) / 0.18)) * math.pi) if 0.48 <= t < 0.66 else 0.0
        set_pose_world_eulers(pb, f, {
            "pelvis": (0.0, 0.0, -24.0),
            "spine_01": (0.0, 0.0, -10.0),
            "spine_02": (-1.0, 0.0, -10.0),
            "spine_03": (-1.0, 0.0, -8.0),
            "head": (-1.0, 0.0, 52.0),
            "ponytail_01": (8.0 + snap * 10.0, 0.0, 42.0),
            "cape_01": (8.0 + snap * 8.0, 0.0, 12.0),
            "thigh_l": (-10.0, -4.0, 4.0), "calf_l": (16.0, 0, 0),
            "thigh_r": (10.0, 4.0, -4.0), "calf_r": (12.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        sc = (pb["upperarm_l"].bone.length + pb["lowerarm_l"].bone.length) / 0.481
        # Extend left bow arm straight ahead along target line
        l_target = S_l + Vector((-0.06 * sc, -0.38 * sc, -0.02))
        solve_arm_ik(pb, f, "l", l_target, (0.90, 0.24, -0.36), True)
        fwd = Vector((0.0, -0.998, 0.02)).normalized()
        up_b = Vector((-0.14, 0.02, 0.990)).normalized()
        p_bow = orient_weapon_bone(pb, f, "WeaponHold.L", fwd, up_b)
        # Draw hand anchors smoothly to right cheek/jaw with proud high-and-outside archery draw elbow!
        draw_dist = (0.20 + 0.17 * draw) * sc
        r_target = p_bow - fwd * draw_dist + Vector((-0.065 * sc - snap * 0.05, snap * 0.06, 0.025 * draw + snap * 0.015))
        solve_arm_ik(pb, f, "r", r_target, (-0.96, 0.25, 0.34), True)

    def anim_idle_axe(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (1.8 + s * 0.8, 0, 3.0),
            "spine_02": (1.8 + c * 0.8, 0, 3.0),
            "spine_03": (1.2, 0, 3.0),
            "head": (-1.5, 0, -6.0 + s * 1.2),
            "ponytail_01": (5.0 + c * 2.0, 0, -4.0),
            "cape_01": (5.0 + s * 1.8, 0, 0),
            "cape_02": (6.0 + c * 2.0, 0, 0),
            "thigh_l": (-4.5, -4.5, 3.0), "calf_l": (9.0, 0, 0),
            "thigh_r": (4.5, 4.5, -3.0), "calf_r": (8.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        # Heroic side-carry stance: hold Runic Battleaxe proudly outside right shoulder so chibi face stays 100% clear!
        r_target = S_r + Vector((-0.14 * sc, -0.18, -0.22 + s * 0.008))
        solve_arm_ik(pb, f, "r", r_target, (-0.82, 0.22, -0.52), True)
        shaft_up = Vector((-0.56, -0.10, 0.82)).normalized()
        fwd_a = Vector((-0.18, -0.98, -0.08)).normalized()
        orient_weapon_bone(pb, f, "WeaponHold.R", fwd_a, shaft_up)
        # Left hand poised gracefully at side/waist (zero clipping across dress or tunic)
        l_target = S_l + Vector((0.08 * sc, -0.14, -0.26 + c * 0.008))
        solve_arm_ik(pb, f, "l", l_target, (0.72, 0.26, -0.64), False)

    def anim_run_axe(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_knee = max(8.0, 42.0 - c * 38.0)
        r_knee = max(8.0, 42.0 + c * 38.0)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-12.0, s * 2.5, -s * 6.0),
            "spine_01": (-6.0, 0, 4.0),
            "spine_03": (-5.0, 0, 4.0),
            "head": (12.0, 0, -6.0),
            "ponytail_01": (26.0 + abs(s) * 10.0, 0, -6.0),
            "cape_01": (24.0 + c * 6.0, 0, 0),
            "cape_02": (28.0 + s * 8.0, 0, 0),
            "thigh_l": (-38.0 * s - 8.0, -4.0, 0), "calf_l": (l_knee, 0, 0), "foot_l": (-l_knee * 0.35, 0, 0),
            "thigh_r": (38.0 * s - 8.0, 4.0, 0), "calf_r": (r_knee, 0, 0), "foot_r": (-r_knee * 0.35, 0, 0),
        }, (0, 0, abs(c) * 0.045))
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((0.04 * sc, -0.26, -0.10 + c * 0.02))
        solve_arm_ik(pb, f, "r", r_target, (-0.76, 0.30, -0.58), True)
        shaft_up = Vector((-0.48, -0.34, 0.81)).normalized()
        fwd_a = Vector((0.28, -0.92, -0.26)).normalized()
        p_grip = orient_weapon_bone(pb, f, "WeaponHold.R", fwd_a, shaft_up)
        l_target = p_grip - shaft_up * (0.24 * sc)
        solve_arm_ik(pb, f, "l", l_target, (0.64, 0.25, -0.72), True)

    def anim_attack_axe(pb, t, f):
        if t < 0.30:
            u = t / 0.30
            torso_z = 26.0 * u
            r_off = Vector((-0.02 - 0.06 * u, -0.14 + 0.08 * u, 0.10 + 0.14 * u))
            shaft_up = Vector((-0.55, 0.38 * u, 0.78)).normalized()
            fwd_a = Vector((0.36, -0.88, -0.22)).normalized()
        elif t < 0.62:
            u = (t - 0.30) / 0.32
            torso_z = 26.0 - 52.0 * u
            r_off = Vector((-0.08 + 0.26 * u, -0.06 - 0.30 * u, 0.24 - 0.42 * u))
            shaft_up = Vector((-0.55 + 1.05 * u, -0.78 * u, 0.78 - 0.56 * u)).normalized()
            fwd_a = Vector((0.36 - 0.50 * u, -0.92, -0.22 - 0.30 * u)).normalized()
        else:
            u = (t - 0.62) / 0.38
            torso_z = -26.0 * (1.0 - u)
            r_off = Vector((0.18 * (1.0 - u) + 0.04 * u, -0.36 * (1.0 - u) - 0.27 * u, -0.18 * (1.0 - u) - 0.07 * u))
            shaft_up = Vector((0.50 * (1.0 - u) - 0.46 * u, -0.78 * (1.0 - u) - 0.22 * u, 0.22 * (1.0 - u) + 0.86 * u)).normalized()
            fwd_a = Vector((-0.14 * (1.0 - u) + 0.30 * u, -0.92, -0.52 * (1.0 - u) - 0.20 * u)).normalized()
        sw = math.sin(t * math.pi)
        set_pose_world_eulers(pb, f, {
            "spine_01": (-6.0 * sw, 0, torso_z * 0.4),
            "spine_02": (-6.0 * sw, 0, torso_z * 0.6),
            "head": (6.0 * sw, 0, -torso_z * 0.7),
            "ponytail_01": (18.0 * sw, 0, -torso_z * 0.5),
            "cape_01": (20.0 * sw, 0, -torso_z * 0.4),
            "thigh_l": (-18.0 * sw, -4.0, 0), "calf_l": (22.0 * sw, 0, 0),
            "thigh_r": (14.0 * sw, 4.0, 0), "calf_r": (16.0 * sw, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + r_off * sc
        solve_arm_ik(pb, f, "r", r_target, (-0.75, 0.32, -0.58), True)
        p_grip = orient_weapon_bone(pb, f, "WeaponHold.R", fwd_a, shaft_up)
        l_target = p_grip - shaft_up * (0.24 * sc)
        solve_arm_ik(pb, f, "l", l_target, (0.64, 0.25, -0.72), True)

    def anim_idle_staff(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "spine_01": (1.0 + s * 0.8, 0, 0),
            "spine_02": (1.0 + c * 0.8, 0, 0),
            "spine_03": (0.8, 0, s * 1.0),
            "head": (2.0 - s * 0.6, 0, s * 1.5),
            "ponytail_01": (4.0 + c * 2.5, 0, 0),
            "cape_01": (4.0 + s * 1.8, 0, 0),
            "cape_02": (5.0 + c * 2.0, 0, 0),
            "thigh_l": (-2.0, -3.5, 2.0), "calf_l": (4.0, 0, 0),
            "thigh_r": (1.5, 3.5, -2.0), "calf_r": (4.0, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((-0.12 * sc, -0.19, -0.21 + s * 0.008))
        solve_arm_ik(pb, f, "r", r_target, (-0.76, 0.30, -0.58), True)
        orient_weapon_bone(pb, f, "WeaponHold.R", (0.04, -0.985, -0.14), (-0.22, -0.12, 0.968))
        l_target = S_l + Vector((0.06 * sc, -0.22, -0.17 + c * 0.012))
        solve_arm_ik(pb, f, "l", l_target, (0.72, 0.28, -0.64), False)

    def anim_run_staff(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_knee = max(8.0, 42.0 - c * 38.0)
        r_knee = max(8.0, 42.0 + c * 38.0)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-10.0, s * 3.0, -s * 8.0),
            "spine_01": (-4.0, 0, s * 5.0),
            "spine_03": (-3.0, 0, s * 8.0),
            "head": (12.0, 0, -s * 5.0),
            "ponytail_01": (26.0 + abs(s) * 10.0, s * 5.0, -s * 8.0),
            "cape_01": (24.0 + c * 6.0, 0, s * 4.0),
            "cape_02": (28.0 + s * 8.0, 0, s * 6.0),
            "thigh_l": (-38.0 * s - 8.0, -4.0, 0), "calf_l": (l_knee, 0, 0), "foot_l": (-l_knee * 0.35, 0, 0),
            "thigh_r": (38.0 * s - 8.0, 4.0, 0), "calf_r": (r_knee, 0, 0), "foot_r": (-r_knee * 0.35, 0, 0),
        }, (0, 0, abs(c) * 0.045))
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((-0.04 * sc, -0.24 - s * 0.06, -0.20))
        solve_arm_ik(pb, f, "r", r_target, (-0.72, 0.38, -0.58), True)
        orient_weapon_bone(pb, f, "WeaponHold.R", (0.0, -0.89, -0.44), (-0.14, -0.42, 0.89))
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.28, s * 0.65, -0.75), (0.14, -0.75 + s * 0.25, -0.35))
        _curl_fingers(pb, f, "l", False)

    def anim_attack_staff(pb, t, f):
        sw = math.sin(t * math.pi)
        set_pose_world_eulers(pb, f, {
            "spine_02": (-5.0 * sw, 0, -14.0 * sw),
            "spine_03": (-6.0 * sw, 0, -14.0 * sw),
            "head": (5.0 * sw, 0, 12.0 * sw),
            "ponytail_01": (16.0 * sw, 0, 14.0 * sw),
            "cape_01": (16.0 * sw, 0, 12.0 * sw),
            "thigh_l": (-14.0 * sw, -4.0, 0), "calf_l": (20.0 * sw, 0, 0),
            "thigh_r": (14.0 * sw, 4.0, 0), "calf_r": (16.0 * sw, 0, 0),
        })
        bpy.context.view_layer.update()
        S_r = pb["upperarm_r"].matrix.translation.copy()
        S_l = pb["upperarm_l"].matrix.translation.copy()
        sc = (pb["upperarm_r"].bone.length + pb["lowerarm_r"].bone.length) / 0.481
        r_target = S_r + Vector((-0.02 * sc, -0.24 - 0.16 * sw, -0.16 + 0.14 * sw))
        solve_arm_ik(pb, f, "r", r_target, (-0.70, 0.35, -0.62), True)
        staff_up = Vector((-0.06, -0.15 - 0.72 * sw, 0.98 - 0.42 * sw)).normalized()
        staff_fwd = Vector((0.0, -0.98 + 0.40 * sw, -0.18 - 0.65 * sw)).normalized()
        orient_weapon_bone(pb, f, "WeaponHold.R", staff_fwd, staff_up)
        l_target = S_l + Vector((-0.02 * sc, -0.26 - 0.14 * sw, -0.12 + 0.10 * sw))
        solve_arm_ik(pb, f, "l", l_target, (0.68, 0.30, -0.66), False)

    def anim_emote_cheer(pb, t, f):
        hop = math.sin(t * math.pi)
        wiggle = math.sin(t * math.tau * 2.0)
        dip = math.sin(min(1.0, t / 0.22) * math.pi) * 0.045 if t < 0.22 else 0.0
        jump_z = max(0.0, math.sin(max(0.0, (t - 0.16) / 0.72) * math.pi)) * 0.11 - dip
        set_pose_world_eulers(pb, f, {
            "pelvis": (4.0 * hop, 0, wiggle * 5.0),
            "spine_01": (6.0 * hop, 0, wiggle * 4.0),
            "spine_02": (7.0 * hop, 0, -wiggle * 4.0),
            "spine_03": (5.0 * hop, 0, 0),
            "head": (-10.0 * hop, wiggle * 6.0, wiggle * 8.0),
            "ponytail_01": (26.0 * hop + 6.0, wiggle * 8.0, 0),
            "cape_01": (24.0 * hop + 4.0, 0, wiggle * 5.0),
            "cape_02": (30.0 * hop + 5.0, 0, wiggle * 6.0),
            "thigh_l": (-22.0 * hop - 14.0 * (1.0 - hop), -8.0, 6.0), "calf_l": (36.0 * hop + 18.0 * (1.0 - hop), 0, 0),
            "thigh_r": (-18.0 * hop - 14.0 * (1.0 - hop), 8.0, -6.0), "calf_r": (32.0 * hop + 18.0 * (1.0 - hop), 0, 0),
        }, (0, 0, jump_z))
        # Joyful double-arm skyward cheer!
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.52, -0.18, 0.84), (0.28 + wiggle * 0.18, -0.15, 0.94))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.52, -0.18, 0.84), (-0.28 + wiggle * 0.18, -0.15, 0.94))
        _curl_fingers(pb, f, "l", True)
        _curl_fingers(pb, f, "r", True)

    def anim_emote_wave(pb, t, f):
        s = math.sin(t * math.tau)
        wave = math.sin(t * math.tau * 2.0)
        set_pose_world_eulers(pb, f, {
            "spine_01": (2.0 + s * 1.5, 4.0, -4.0),
            "spine_02": (2.5, 4.0, -5.0),
            "spine_03": (2.0, 3.0, -4.0),
            "head": (-3.0, 8.0 + wave * 3.0, 6.0 + wave * 4.0),
            "ponytail_01": (8.0 + s * 3.0, 6.0, 4.0),
            "cape_01": (6.0 + s * 2.0, 0, 0),
            "cape_02": (8.0 - s * 2.0, 0, 0),
            "thigh_l": (-3.0, -5.0, 3.0), "calf_l": (6.0, 0, 0),
            "thigh_r": (2.0, 5.0, -3.0), "calf_r": (5.0, 0, 0),
        })
        # Left hand resting cheerfully at hip, right arm raised high waving warmly!
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.55, 0.05, -0.82), (-0.25, -0.25, -0.92))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.72, -0.22, 0.66), (-0.18 + wave * 0.42, -0.16, 0.94))
        _curl_fingers(pb, f, "r", False)

    def anim_emote_dance(pb, t, f):
        s = math.sin(t * math.tau)
        b = abs(math.sin(t * math.tau))
        c = math.cos(t * math.tau)
        set_pose_world_eulers(pb, f, {
            "pelvis": (-4.0, s * 10.0, s * 14.0),
            "spine_01": (2.0, -s * 8.0, -s * 10.0),
            "spine_02": (3.0, -s * 6.0, s * 8.0),
            "spine_03": (2.0, s * 5.0, s * 10.0),
            "head": (-2.0 + b * 4.0, -s * 10.0, -s * 12.0),
            "ponytail_01": (14.0 + b * 10.0, -s * 14.0, -s * 12.0),
            "cape_01": (12.0 + b * 8.0, 0, -s * 10.0),
            "cape_02": (16.0 + b * 10.0, 0, -s * 12.0),
            "thigh_l": (-18.0 * b - 10.0 * max(0.0, s), -6.0, 4.0), "calf_l": (28.0 * b + 12.0 * max(0.0, s), 0, 0),
            "thigh_r": (-18.0 * b - 10.0 * max(0.0, -s), 6.0, -4.0), "calf_r": (28.0 * b + 12.0 * max(0.0, -s), 0, 0),
        }, (s * 0.04, 0, -0.03 * b + 0.035 * (1.0 - b)))
        point_limb_chain(pb, f, "upperarm_l", "lowerarm_l", (0.62, -0.25, 0.25 + s * 0.55), (0.20 + c * 0.25, -0.45, 0.55 + s * 0.40))
        point_limb_chain(pb, f, "upperarm_r", "lowerarm_r", (-0.62, -0.25, 0.25 - s * 0.55), (-0.20 + c * 0.25, -0.45, 0.55 - s * 0.40))

    make_action("Idle", 36, anim_idle)
    make_action("Running_A", 24, anim_run)
    make_action("Jump_Idle", 20, anim_jump)
    make_action("Sit_Chair_Idle", 20, anim_sit)
    make_action("Attack", 16, anim_attack)
    make_action("Dodge_Forward", 18, anim_dodge)
    make_action("Idle_Rifle", 36, anim_idle_rifle)
    make_action("Run_Rifle", 24, anim_run_rifle)
    make_action("Attack_Rifle", 16, anim_attack_rifle)
    make_action("Idle_Bow", 36, anim_idle_bow)
    make_action("Run_Bow", 24, anim_run_bow)
    make_action("Attack_Bow", 18, anim_attack_bow)
    make_action("Idle_Axe", 36, anim_idle_axe)
    make_action("Run_Axe", 24, anim_run_axe)
    make_action("Attack_Axe", 18, anim_attack_axe)
    make_action("Idle_Staff", 36, anim_idle_staff)
    make_action("Run_Staff", 24, anim_run_staff)
    make_action("Attack_Staff", 16, anim_attack_staff)
    make_action("Emote_Cheer", 28, anim_emote_cheer)
    make_action("Emote_Wave", 32, anim_emote_wave)
    make_action("Emote_Dance", 32, anim_emote_dance)

    arm_obj.animation_data.action = None
    arm_obj.animation_data.use_nla = True
    for pb in arm_obj.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()

    bpy.ops.object.mode_set(mode="OBJECT")


def render_turnaround_previews(arm_obj, head_info):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("StudioWorld")
    w = scene.world
    if hasattr(w, "use_nodes") and not w.use_nodes:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.045, 0.048, 0.056, 1.0)
        bg.inputs[1].default_value = 0.65

    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.image_settings.file_format = "PNG"

    def add_area(name, loc, target, energy, sz, col=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = sz
        ld.color = col
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = loc
        lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)
        return lo

    lights = [
        add_area("Key", (-1.8, -2.6, 2.2), (0, 0, 0.9), 300.0, 2.0, (1.0, 0.96, 0.92)),
        add_area("Fill", (2.2, -2.0, 1.3), (0, 0, 0.9), 130.0, 2.6, (0.86, 0.92, 1.0)),
        add_area("Rim", (0.2, 2.4, 2.1), (0, 0, 0.9), 210.0, 1.6, (0.90, 0.95, 1.0)),
        add_area("FaceFill", (0.0, -1.6, 1.65), (0, -0.1, 1.60), 55.0, 1.2, (1.0, 0.95, 0.90)),
    ]

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ez = head_info["eye_z"]
    shots = [
        ("heroine_front_apose.png", None, Vector((-0.32, -3.25, 0.96)), Vector((0.0, 0.0, 0.90)), 52.0, (768, 960)),
        ("heroine_back_apose.png", None, Vector((0.38, 3.25, 0.98)), Vector((0.0, 0.0, 0.90)), 52.0, (768, 960)),
        ("heroine_face_closeup.png", None, Vector((-0.14, -0.82, ez + 0.030)), Vector((0.0, -0.10, ez + 0.015)), 78.0, (768, 768)),
        ("heroine_idle_pose.png", "Idle", Vector((-0.55, -3.15, 0.98)), Vector((0.0, 0.0, 0.90)), 52.0, (768, 960)),
    ]

    for fname, act_name, cam_pos, tgt, lens, (rx, ry) in shots:
        if arm_obj.animation_data:
            arm_obj.animation_data.use_nla = bool(act_name)
        if act_name and arm_obj.animation_data:
            act = bpy.data.actions.get(act_name)
            arm_obj.animation_data.action = act
            scene.frame_set(4)
        else:
            if arm_obj.animation_data:
                arm_obj.animation_data.action = None
            for pb in arm_obj.pose.bones:
                pb.location = (0, 0, 0)
                pb.rotation_quaternion = (1, 0, 0, 0)
            scene.frame_set(0)

        cam_data.lens = lens
        cam_obj.location = cam_pos
        cam_obj.rotation_euler = (tgt - cam_pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        out_path = os.path.join(PREVIEW_DIR, fname)
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        print("RENDERED PREVIEW:", out_path)

    for o in lights + [cam_obj]:
        bpy.data.objects.remove(o, do_unlink=True)
    if arm_obj.animation_data:
        arm_obj.animation_data.action = None
        arm_obj.animation_data.use_nla = True


def main():
    do_render = "--render-preview" in sys.argv
    ensure_cached_assets()
    reset_scene()

    raw_verts, uvs, groups = parse_base_obj(cache_path("3dobjs/base.obj"))
    morphed = apply_morph_targets(raw_verts)
    vgroups = json.load(open(cache_path("mesh_metadata/basemesh_vertex_groups.json"), "r", encoding="utf-8"))
    rig_data = json.load(open(cache_path("rigs/standard/rig.game_engine.json"), "r", encoding="utf-8"))
    weights_data = json.load(open(cache_path("rigs/standard/weights.game_engine.json"), "r", encoding="utf-8"))

    pts_bl, _ = transform_to_blender(morphed, vgroups)
    head_info = compute_head_info(pts_bl, vgroups)
    dom_bone = build_dominant_bones(weights_data, 13380)

    mats = create_materials(pts_bl, uvs, groups["body"], head_info)
    body_obj, used_sorted, base_to_body = build_hero_body_and_inset(pts_bl, uvs, groups["body"], dom_bone, mats)
    head_objs = build_eyes_lashes_brows(pts_bl, vgroups, mats)
    head_objs.extend(build_hair_and_tiara(pts_bl, vgroups, mats))
    armor_objs = build_armor_and_clothing(body_obj, used_sorted, dom_bone, mats)

    arm_obj = build_armature_and_weights(pts_bl, vgroups, rig_data, weights_data, body_obj, used_sorted, base_to_body, head_objs, armor_objs)
    bake_humanoid_animations(arm_obj)

    bpy.context.scene.frame_set(0)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="RoyalHeroine_AO",
        size=1024,
        samples=16,
        distance=0.30,
        multiply_into_albedo=False,
    )

    if do_render:
        render_turnaround_previews(arm_obj, head_info)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
    )
    print(f"SUCCESSFULLY BUILT & EXPORTED: {GLB_OUT} ({os.path.getsize(GLB_OUT)} bytes)")


if __name__ == "__main__":
    main()
