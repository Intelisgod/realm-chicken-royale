# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 42 Studio Ghibli Valley-of-the-Wind, Emishi & Clockwork Train Station Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/NausicaaGlider.glb       — 15th Female Outfit: Valley-of-the-Wind cerulean tunic, ivory wind-crest chest tabard, aviator belt & auburn bob + 21 HeroRig anims
  2. assets/models/heroes_male/AshitakaEmishi.glb         — 14th Male Outfit: Prince Ashitaka navy Emishi kimono tunic, crimson arm/shoulder sash, woven gold cord & dark topknot + 21 HeroRig anims
  3. assets/models/custom/acc_back_ohmu_plush_pack.glb    — 22nd Back Accessory: Cute chibi turquoise segmented Ohmu plush backpack with 6 glowing calm-blue pearl eyes & leaf charm
  4. assets/models/custom/acc_head_mononoke_clay_mask.glb — 22nd Headgear: White wolf-fur headband hood with tilted terracotta Mononoke tribal clay mask above brow & twin wolf-ear tufts
  5. assets/models/custom/chicken_hat_jiji_basket.glb     — 35th Chicken Hat: Woven picnic basket tied with crimson satin bow & tiny wide-eyed black kitten Jiji peeking out
  6. assets/models/custom/chicken_hat_teto_squirrel.glb   — 36th Chicken Hat: Meadow leaf-pad beret crowned by a curled-up golden-amber fox-squirrel buddy (Teto) with bushy tail
  7. assets/models/custom/ghibli_clockwork_train_station.glb — World Landmark #1: Spirited-Away/Miyazaki countryside clockwork train station pavilion with glowing station clock, arched ticket window & brass bell
  8. assets/models/custom/ghibli_spirit_bridge_shrine.glb — World Landmark #2: Crimson-lacquered arched spirit footbridge gate with glowing warm bridge lanterns, braided shimenawa rope & shide slips
"""

import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils
import build_royal_heroine as rh
import build_cute_chibi_heroine as ch
import build_royal_hero as rboy
import build_ghibli_chibi_roster as roster
import build_ghibli_cosmetics_weapons as gcw

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
HEAD_Z = 1.385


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
    print(f"[ROUND42] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_nausicaa_glider_female():
    """1. heroes_female/NausicaaGlider.glb — Valley of the Wind cerulean tunic, ivory chest emblem, aviator belt, auburn bob & gold wind-ear clips."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Iconic Valley of the Wind Nausicaa palette: cerulean-cobalt tunic, ivory tabard & cuffs, warm burnt-sienna auburn hair, cognac leather belt, coral-gold wind emblem!
    roster._set_mat_color(mats["primary"], (0.18, 0.44, 0.78), roughness=0.62, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.96, 0.94, 0.88), roughness=0.68, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.34, 0.30), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.54, 0.32, 0.18), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.64, 0.28, 0.16), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.48, 0.20, 0.12), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.42, 0.90, 0.98), roughness=0.16, metallic=0.12)

    head_obj = ch.build_cute_head_and_face(mats)

    # Full, breezy auburn wind-swept Ghibli pageboy bob (back_drop=0.195 ensures 100% rear coverage!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.195, scale_y=0.98)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"NausicaaBobSide_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.04, HEAD_Z + 0.08),
                (sgn * 0.236, -0.05, HEAD_Z - 0.07),
                (sgn * 0.228, 0.01, HEAD_Z - 0.20),
                (sgn * 0.195, 0.05, HEAD_Z - 0.24),
            ],
            [0.058, 0.068, 0.054, 0.022], n_seg=12, aspect_y=0.78,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic crimson-and-gold wind-valley aviator headband with tiny brass wing-clips at temples!
    tiara_parts = [
        ch.build_loft_tube("NausicaaHeadband", mats["cape"], [
            (math.sin(a) * 0.242, -math.cos(a) * 0.225, HEAD_Z + 0.125)
            for a in [math.radians(-115 + 230 * i / 16.0) for i in range(17)]
        ], [0.020] * 17, n_seg=8, aspect_y=0.58),
    ]
    for sgn in (-1.0, 1.0):
        tiara_parts.append(ch.add_prim("sphere", f"NausicaaEarRing_{sgn}", mats["bronze"], loc=(sgn * 0.246, -0.03, HEAD_Z - 0.03), scale=(0.018, 0.034, 0.034), segments=10, ring_count=6))
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.238, HEAD_Z + 0.130), scale=(0.030, 0.018, 0.028), segments=12, ring_count=8)

    # Cerulean wind-valley tunic dress, ivory wing-crest chest embroidery, leather glider belt & hip pouches!
    t_mesh = [
        ch.build_lathe_shell("NausicaaNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("NausicaaTunic", mats["primary"], [
            (0.118, 1.095),
            (0.182, 1.035),
            (0.192, 0.920),
            (0.174, 0.815),
            (0.232, 0.690),
            (0.300, 0.545),
            (0.328, 0.435),
            (0.322, 0.410),
        ], n_seg=32, scale_y=0.90),
        # Iconic ivory-and-coral Valley of the Wind chest tabard & twin sweeping wing motifs
        ch.add_prim("cube", "NausicaaChestCrest", mats["primary_light"], loc=(0.0, -0.175, 0.955), rot_deg=(6, 0, 0), scale=(0.175, 0.026, 0.135)),
        ch.add_prim("sphere", "NausicaaChestEmblem", mats["cape"], loc=(0.0, -0.192, 0.960), scale=(0.056, 0.014, 0.044), segments=12, ring_count=8),
        ch.add_prim("torus", "NausicaaCollarRim", mats["primary_light"], loc=(0.0, 0.0, 1.088), scale=(1.0, 0.92, 0.72), major_radius=0.125, minor_radius=0.018, major_segments=24, minor_segments=8),
        # Warm aviator leather waist belt, brass buckle & twin utility hip pouches
        ch.build_lathe_shell("NausicaaBelt", mats["leather"], [
            (0.184, 0.850), (0.192, 0.812), (0.190, 0.774),
        ], n_seg=28, scale_y=0.90),
        ch.add_prim("cube", "NausicaaBuckle", mats["bronze"], loc=(0.0, -0.185, 0.812), scale=(0.058, 0.024, 0.050)),
        ch.add_prim("cube", "NausicaaPouchL", mats["leather"], loc=(-0.190, -0.055, 0.775), rot_deg=(0, 10, 16), scale=(0.052, 0.072, 0.088)),
        ch.add_prim("cube", "NausicaaPouchR", mats["leather"], loc=(0.190, -0.055, 0.775), rot_deg=(0, -10, -16), scale=(0.052, 0.072, 0.088)),
        ch.add_prim("torus", "NausicaaHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.425), scale=(1.0, 0.90, 0.72), major_radius=0.324, minor_radius=0.020, major_segments=32, minor_segments=8),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.48, top_w=0.15, bot_w=0.24, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "leather", "primary_light")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "NausicaaGlider.glb", "Ghibli_NausicaaGlider_AO")


def build_ashitaka_emishi_male():
    """2. heroes_male/AshitakaEmishi.glb — Prince Ashitaka navy Emishi kimono tunic, crimson wrap sash, woven gold cord & dark topknot."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Authentic Prince Ashitaka palette: deep indigo-navy tunic, cream sleeves/obi, warm vermilion-crimson Emishi cape/arm wrap, espresso hair, emerald crystal dagger gem!
    roster._set_mat_color(mats["primary"], (0.16, 0.24, 0.44), roughness=0.64, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.95, 0.92, 0.84), roughness=0.68, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.78, 0.20, 0.18), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.42, 0.26, 0.15), roughness=0.62, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.14, 0.12, 0.14), roughness=0.46, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.12, 0.10, 0.12), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.28, 0.92, 0.66), roughness=0.14, metallic=0.14)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Full dark Emishi warrior hair with jaunty back topknot tied with cream ribbon (back_drop=0.20!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.20, scale_y=0.97)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"AshitakaSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.05, HEAD_Z + 0.06),
                (sgn * 0.222, -0.06, HEAD_Z - 0.09),
                (sgn * 0.195, -0.04, HEAD_Z - 0.18),
            ],
            [0.044, 0.046, 0.020], n_seg=10, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic Emishi short ponytail/topknot at upper back crown (HeroBraids)
    knot_parts = [
        ch.add_prim("torus", "AshitakaKnotTie", mats["primary_light"], loc=(0.0, 0.205, HEAD_Z + 0.125), rot_deg=(65, 0, 0), major_radius=0.055, minor_radius=0.018, major_segments=14, minor_segments=8),
        ch.build_loft_tube("AshitakaTopknot", mats["hair"], [
            (0.0, 0.205, HEAD_Z + 0.130),
            (0.0, 0.295, HEAD_Z + 0.155),
            (0.0, 0.345, HEAD_Z + 0.085),
            (0.0, 0.335, HEAD_Z - 0.030),
        ], [0.048, 0.072, 0.068, 0.024], n_seg=12, aspect_y=0.88),
    ]
    braids_obj = ch.join_parts(knot_parts, "HeroBraids")

    # Crimson-and-gold Emishi forehead cloth band & jade crystal charm!
    tiara_obj = ch.build_loft_tube("HeroTiara", mats["cape"], [
        (math.sin(a) * 0.242, -math.cos(a) * 0.224, HEAD_Z + 0.130)
        for a in [math.radians(-115 + 230 * i / 16.0) for i in range(17)]
    ], [0.018] * 17, n_seg=8, aspect_y=0.55)
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.238, HEAD_Z + 0.134), scale=(0.028, 0.018, 0.034), segments=12, ring_count=8)

    # Navy Emishi pleated tunic, cream collar trim, diagonal crimson leather quiver strap, gold chest cord & ivory waist obi!
    t_mesh = [
        ch.build_lathe_shell("AshitakaNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("AshitakaTunic", mats["primary"], [
            (0.122, 1.095),
            (0.188, 1.035),
            (0.198, 0.915),
            (0.186, 0.805),
            (0.230, 0.680),
            (0.268, 0.540),
            (0.285, 0.450),
        ], n_seg=30, scale_y=0.88),
        # Ivory kimono under-collar & gold braided Emishi chest cord
        ch.build_loft_tube("AshitakaCollarL", mats["primary_light"], [
            (-0.112, -0.02, 1.095), (-0.068, -0.150, 1.040), (0.030, -0.184, 0.935),
        ], [0.028, 0.030, 0.024], n_seg=10),
        ch.build_loft_tube("AshitakaCollarR", mats["primary_light"], [
            (0.112, -0.02, 1.095), (0.068, -0.150, 1.040), (-0.014, -0.180, 0.960),
        ], [0.028, 0.030, 0.024], n_seg=10),
        # Diagonal crimson hunter shoulder strap + emerald crystal dagger amulet on chest!
        ch.build_loft_tube("AshitakaCrossStrap", mats["cape"], [
            (-0.160, -0.045, 1.060), (-0.030, -0.186, 0.945), (0.165, -0.115, 0.815),
        ], [0.026, 0.026, 0.024], n_seg=10),
        ch.add_prim("sphere", "AshitakaCrystalDagger", mats["gem"], loc=(-0.035, -0.205, 0.945), rot_deg=(0, 0, -28), scale=(0.022, 0.018, 0.056), segments=12, ring_count=8),
        # Wide ivory-and-gold Emishi waist sash
        ch.build_lathe_shell("AshitakaObi", mats["primary_light"], [
            (0.192, 0.855), (0.204, 0.800), (0.206, 0.748),
        ], n_seg=28, scale_y=0.88),
        ch.add_prim("torus", "AshitakaObiGold", mats["bronze"], loc=(0.0, 0.0, 0.800), scale=(1.0, 0.89, 1.0), major_radius=0.206, minor_radius=0.015, major_segments=26, minor_segments=8),
        ch.add_prim("torus", "AshitakaHemGold", mats["bronze"], loc=(0.0, 0.0, 0.455), scale=(1.0, 0.89, 0.72), major_radius=0.284, minor_radius=0.018, major_segments=28, minor_segments=8),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.52, top_w=0.16, bot_w=0.25, y0=0.140, y1=0.255, with_border=True, fur_collar=True)
    arms_obj = roster._build_arms(mats, "primary_light", "cape", "leather", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary", "primary_light", "leather")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "AshitakaEmishi.glb", "Ghibli_AshitakaEmishi_AO")


def build_ohmu_plush_pack():
    """3. acc_back_ohmu_plush_pack.glb — 22nd Back Accessory! Chibi turquoise-jade segmented Ohmu plush backpack with 6 glowing calm-blue pearl eyes."""
    gcw.clear_scene()
    shell_a = gcw.gmat("OhmuPack_ShellTeal", (0.24, 0.62, 0.56), roughness=0.52, metallic=0.08)
    shell_b = gcw.gmat("OhmuPack_ShellLight", (0.34, 0.74, 0.64), roughness=0.56, metallic=0.06)
    belly = gcw.gmat("OhmuPack_BellyCream", (0.86, 0.84, 0.72), roughness=0.72)
    eye_glow = gcw.gmat("OhmuPack_CalmBlueEye", (0.34, 0.88, 1.0), roughness=0.12, emission_srgb=(0.28, 0.86, 1.0), emission_strength=2.2)
    leather = gcw.gmat("OhmuPack_LeatherStrap", (0.50, 0.30, 0.16), roughness=0.64)
    gold = gcw.gmat("OhmuPack_BrassTrim", (0.94, 0.76, 0.28), roughness=0.28, metallic=0.80)
    leaf = gcw.gmat("OhmuPack_LeafCharm", (0.30, 0.74, 0.36), roughness=0.56)

    parts = [
        # Cozy padded harness backplate flush at Y_bl=0.0 (NO rigid torus chest rings!)
        gcw.add_prim("cube", "OhmuHarness", leather, loc=(0.0, 0.018, 0.00), scale=(0.18, 0.036, 0.20), bevel=0.012),
        # Soft cream plush underside cushion seated flush against backplate (Y_min >= 0.0)
        gcw.add_prim("sphere", "OhmuBellyPad", belly, loc=(0.0, 0.080, -0.02), scale=(0.178, 0.078, 0.228), segments=18, ring_count=12),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.114 -> 0.100 at scale=0.88, adjusted for pos_y=-0.015)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"OhmuCStrap_{sgn}", leather, [
            (sgn * 0.114, 0.020, 0.092),
            (sgn * 0.114, -0.030, 0.120),
            (sgn * 0.114, -0.072, 0.098),
            (sgn * 0.114, -0.096, 0.068),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"OhmuStrapBuckle_{sgn}", gold, loc=(sgn * 0.114, 0.024, 0.092), radius=0.018, segments=10, ring_count=6))
    # 5 plump layered overlapping turquoise Ohmu shell segments curving adorably down the pack!
    seg_specs = [
        (0.180, 0.095, 0.142, 0.105, shell_a),
        (0.092, 0.122, 0.158, 0.116, shell_b),
        (0.000, 0.140, 0.168, 0.122, shell_a),
        (-0.095, 0.130, 0.156, 0.112, shell_b),
        (-0.180, 0.102, 0.128, 0.094, shell_a),
    ]
    for si, (sz, sy, rx, ry, smat) in enumerate(seg_specs):
        parts.append(gcw.add_prim("sphere", f"OhmuShellSeg_{si}", smat, loc=(0.0, sy, sz), scale=(rx, ry, 0.076), segments=20, ring_count=10))
        parts.append(gcw.add_prim("torus", f"OhmuShellRim_{si}", gold, loc=(0.0, sy, sz - 0.030), rot_deg=(8, 0, 0), scale=(1.0, 0.72, 1.0), major_radius=rx * 0.94, minor_radius=0.012, major_segments=18, minor_segments=6))

    # 6 luminous calm-state azure pearl eyes arranged in iconic cute dome cluster on top Ohmu dome!
    eye_locs = [
        (0.0, 0.198, 0.190, 0.033),
        (-0.066, 0.184, 0.170, 0.029),
        (0.066, 0.184, 0.170, 0.029),
        (-0.042, 0.200, 0.128, 0.027),
        (0.042, 0.200, 0.128, 0.027),
        (0.0, 0.188, 0.232, 0.025),
    ]
    for ei, (ex, ey, ez, er) in enumerate(eye_locs):
        parts.append(gcw.add_prim("sphere", f"OhmuCalmEye_{ei}", eye_glow, loc=(ex, ey, ez), radius=er, segments=12, ring_count=8))

    # Cute miniature sprouting valley leaf & tiny brass bell charm dangling from lower shell!
    parts.extend([
        gcw.add_prim("sphere", "OhmuLeafA", leaf, loc=(-0.044, 0.165, 0.260), rot_deg=(-22, 0, 26), scale=(0.042, 0.018, 0.064), segments=10, ring_count=6),
        gcw.add_prim("sphere", "OhmuLeafB", leaf, loc=(0.044, 0.165, 0.254), rot_deg=(-22, 0, -26), scale=(0.038, 0.018, 0.058), segments=10, ring_count=6),
        gcw.add_prim("sphere", "OhmuBellCharm", gold, loc=(0.0, 0.150, -0.256), radius=0.030, segments=12, ring_count=8),
    ])
    gcw.export_static_glb(parts, "acc_back_ohmu_plush_pack.glb", "AccOhmuPlushPack_AO", 512, 0.26, join_all=True)


def build_mononoke_clay_mask():
    """4. acc_head_mononoke_clay_mask.glb — 22nd Headgear! White wolf-fur headband hood & tilted terracotta Mononoke tribal clay mask perched above brow."""
    gcw.clear_scene()
    fur = gcw.gmat("MononokeMask_WolfFur", (0.97, 0.96, 0.93), roughness=0.78)
    clay = gcw.gmat("MononokeMask_TerraRed", (0.84, 0.24, 0.20), roughness=0.52)
    ivory = gcw.gmat("MononokeMask_IvoryPaint", (0.98, 0.95, 0.88), roughness=0.42)
    dark = gcw.gmat("MononokeMask_EyeHollow", (0.10, 0.08, 0.10), roughness=0.22)
    gold = gcw.gmat("MononokeMask_GoldStud", (0.96, 0.78, 0.28), roughness=0.26, metallic=0.80)

    parts = [
        # Cozy plush white wolf-fur headband hugging crown snugly at sc=0.94 F / 0.98 M
        ch.build_loft_tube("MononokeFurBand", fur, [
            (math.sin(a) * 0.220, -math.cos(a) * 0.204, -0.028 + math.cos(a) * 0.022)
            for a in [math.radians(-140 + 280 * i / 20.0) for i in range(21)]
        ], [0.032] * 21, n_seg=10, aspect_y=0.72),
        # Soft wolf-fur capelet crest over top-back of head
        gcw.add_prim("sphere", "MononokeFurCrown", fur, loc=(0.0, 0.038, 0.072), scale=(0.218, 0.208, 0.118), segments=20, ring_count=12),
        # Iconic tilted terracotta-red Mononoke tribal clay mask resting jauntily above forehead (facing forward-up!)
        gcw.add_prim("sphere", "MononokeClayDisc", clay, loc=(0.0, -0.194, 0.096), rot_deg=(-36, 0, 0), scale=(0.132, 0.040, 0.145), segments=20, ring_count=12),
        # Iconic 3 big ivory-rimmed tribal eye rings & smiling mouth cutout on the mask!
        gcw.add_prim("torus", "MononokeEyeRingL", ivory, loc=(-0.050, -0.218, 0.118), rot_deg=(54, 0, 0), major_radius=0.030, minor_radius=0.011, major_segments=14, minor_segments=6),
        gcw.add_prim("torus", "MononokeEyeRingR", ivory, loc=(0.050, -0.218, 0.118), rot_deg=(54, 0, 0), major_radius=0.030, minor_radius=0.011, major_segments=14, minor_segments=6),
        gcw.add_prim("torus", "MononokeThirdEye", ivory, loc=(0.0, -0.184, 0.170), rot_deg=(54, 0, 0), major_radius=0.023, minor_radius=0.009, major_segments=14, minor_segments=6),
        gcw.add_prim("sphere", "MononokeEyeDotL", dark, loc=(-0.050, -0.220, 0.116), radius=0.020, segments=10, ring_count=6),
        gcw.add_prim("sphere", "MononokeEyeDotR", dark, loc=(0.050, -0.220, 0.116), radius=0.020, segments=10, ring_count=6),
        gcw.add_prim("sphere", "MononokeEyeDotC", dark, loc=(0.0, -0.186, 0.168), radius=0.015, segments=10, ring_count=6),
        gcw.add_prim("sphere", "MononokeMaskMouth", ivory, loc=(0.0, -0.240, 0.052), rot_deg=(-36, 0, 0), scale=(0.040, 0.016, 0.023), segments=12, ring_count=8),
    ]
    # Twin fluffy pointed white wolf ears & tucked gold-beaded ivory ear charms hugging temples!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("cone", f"MononokeWolfEar_{sgn}", fur, loc=(sgn * 0.164, 0.012, 0.165), rot_deg=(-8, sgn * -22, 0), radius1=0.064, radius2=0.012, depth=0.168, vertices=12),
            gcw.add_prim("cone", f"MononokeWolfEarIn_{sgn}", clay, loc=(sgn * 0.162, -0.012, 0.162), rot_deg=(-8, sgn * -22, 0), radius1=0.032, radius2=0.007, depth=0.115, vertices=10),
            gcw.add_prim("sphere", f"MononokeGoldBead_{sgn}", gold, loc=(sgn * 0.202, -0.055, -0.038), radius=0.019, segments=10, ring_count=6),
            gcw.add_prim("cone", f"MononokeFangCharm_{sgn}", ivory, loc=(sgn * 0.200, -0.055, -0.078), rot_deg=(180, sgn * -12, 0), radius1=0.015, radius2=0.004, depth=0.056, vertices=8),
        ])
    gcw.export_static_glb(parts, "acc_head_mononoke_clay_mask.glb", "AccMononokeClayMask_AO", 512, 0.24, join_all=True)


def build_chicken_jiji_basket():
    """5. chicken_hat_jiji_basket.glb — 35th Chicken Hat! Woven picnic basket with crimson satin bow & tiny wide-eyed black kitten Jiji peeking out."""
    gcw.clear_scene()
    wicker = gcw.gmat("JijiHat_WickerGold", (0.82, 0.62, 0.34), roughness=0.76)
    wicker_dk = gcw.gmat("JijiHat_WickerTrim", (0.64, 0.44, 0.22), roughness=0.78)
    ribbon = gcw.gmat("JijiHat_CrimsonBow", (0.88, 0.18, 0.22), roughness=0.46)
    cat_fur = gcw.gmat("JijiHat_BlackCat", (0.11, 0.11, 0.15), roughness=0.58)
    ear_pink = gcw.gmat("JijiHat_InnerEar", (0.94, 0.56, 0.66), roughness=0.56)
    eye_w = gcw.gmat("JijiHat_EyeWhite", (0.99, 0.99, 0.98), roughness=0.14)
    eye_p = gcw.gmat("JijiHat_Pupil", (0.06, 0.06, 0.08), roughness=0.10)
    cz = 0.990

    parts = [
        # Cozy woven picnic basket cup sitting cleanly over chicken comb
        gcw.add_prim("cone", "JijiBasketCup", wicker, loc=(0.0, 0.0, cz + 0.125), radius1=0.255, radius2=0.305, depth=0.175, vertices=22),
        gcw.add_prim("torus", "JijiBasketRimTop", wicker_dk, loc=(0.0, 0.0, cz + 0.205), major_radius=0.302, minor_radius=0.028, major_segments=26, minor_segments=10),
        gcw.add_prim("torus", "JijiBasketRimBot", ribbon, loc=(0.0, 0.0, cz + 0.065), major_radius=0.268, minor_radius=0.024, major_segments=26, minor_segments=8),
        # Cute front crimson ribbon bow on the basket
        gcw.add_prim("sphere", "JijiBowCenter", ribbon, loc=(0.0, -0.295, cz + 0.135), radius=0.036, segments=12, ring_count=8),
        gcw.add_prim("sphere", "JijiBowLoopL", ribbon, loc=(-0.068, -0.285, cz + 0.140), rot_deg=(0, 14, 18), scale=(0.064, 0.026, 0.044), segments=12, ring_count=8),
        gcw.add_prim("sphere", "JijiBowLoopR", ribbon, loc=(0.068, -0.285, cz + 0.140), rot_deg=(0, -14, -18), scale=(0.064, 0.026, 0.044), segments=12, ring_count=8),
        # Tiny adorable wide-eyed black kitten Jiji peeking happily out of the basket!
        gcw.add_prim("sphere", "JijiCatHead", cat_fur, loc=(0.0, -0.02, cz + 0.305), scale=(0.152, 0.142, 0.135), segments=20, ring_count=12),
        gcw.add_prim("sphere", "JijiCatPawL", cat_fur, loc=(-0.115, -0.225, cz + 0.215), scale=(0.046, 0.052, 0.038), segments=12, ring_count=8),
        gcw.add_prim("sphere", "JijiCatPawR", cat_fur, loc=(0.115, -0.225, cz + 0.215), scale=(0.046, 0.052, 0.038), segments=12, ring_count=8),
        # Tall perky Jiji kitten ears + rosy inner ear cups!
        gcw.add_prim("cone", "JijiEarL", cat_fur, loc=(-0.095, -0.015, cz + 0.455), rot_deg=(-4, -14, 0), radius1=0.054, radius2=0.012, depth=0.145, vertices=12),
        gcw.add_prim("cone", "JijiEarR", cat_fur, loc=(0.095, -0.015, cz + 0.455), rot_deg=(-4, 14, 0), radius1=0.054, radius2=0.012, depth=0.145, vertices=12),
        gcw.add_prim("cone", "JijiEarInL", ear_pink, loc=(-0.094, -0.036, cz + 0.448), rot_deg=(-4, -14, 0), radius1=0.028, radius2=0.006, depth=0.095, vertices=10),
        gcw.add_prim("cone", "JijiEarInR", ear_pink, loc=(0.094, -0.036, cz + 0.448), rot_deg=(-4, 14, 0), radius1=0.028, radius2=0.006, depth=0.095, vertices=10),
        # Huge curious anime kitten eyes & tiny pink nose!
        gcw.add_prim("sphere", "JijiEyeWL", eye_w, loc=(-0.058, -0.142, cz + 0.322), scale=(0.038, 0.024, 0.046), segments=12, ring_count=8),
        gcw.add_prim("sphere", "JijiEyeWR", eye_w, loc=(0.058, -0.142, cz + 0.322), scale=(0.038, 0.024, 0.046), segments=12, ring_count=8),
        gcw.add_prim("sphere", "JijiPupilL", eye_p, loc=(-0.056, -0.162, cz + 0.322), scale=(0.020, 0.014, 0.026), segments=10, ring_count=6),
        gcw.add_prim("sphere", "JijiPupilR", eye_p, loc=(0.056, -0.162, cz + 0.322), scale=(0.020, 0.014, 0.026), segments=10, ring_count=6),
        gcw.add_prim("sphere", "JijiNose", ear_pink, loc=(0.0, -0.158, cz + 0.286), scale=(0.018, 0.014, 0.014), segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "chicken_hat_jiji_basket.glb", "ChickenHatJijiBasket_AO", 512, 0.24, join_all=True)


def build_chicken_teto_squirrel():
    """6. chicken_hat_teto_squirrel.glb — 36th Chicken Hat! Meadow leaf-pad beret crowned by a curled golden-amber fox-squirrel (Teto) buddy."""
    gcw.clear_scene()
    leaf = gcw.gmat("TetoHat_MeadowLeaf", (0.28, 0.68, 0.36), roughness=0.62)
    fur = gcw.gmat("TetoHat_AmberFur", (0.86, 0.48, 0.20), roughness=0.62)
    cream = gcw.gmat("TetoHat_CreamBelly", (0.98, 0.92, 0.80), roughness=0.68)
    stripe = gcw.gmat("TetoHat_WarmStripe", (0.52, 0.24, 0.10), roughness=0.64)
    ink = gcw.gmat("TetoHat_EyeBlack", (0.08, 0.07, 0.10), roughness=0.14)
    cz = 0.990

    parts = [
        # Cozy emerald meadow leaf-pad beret sitting snugly on chicken crown
        gcw.add_prim("sphere", "TetoLeafPad", leaf, loc=(0.0, 0.0, cz + 0.088), scale=(0.310, 0.300, 0.085), segments=24, ring_count=12),
        gcw.add_prim("torus", "TetoLeafRim", cream, loc=(0.0, 0.0, cz + 0.055), major_radius=0.275, minor_radius=0.022, major_segments=24, minor_segments=8),
        # Curled plush amber fox-squirrel body + cream tummy patch + dorsal stripe
        gcw.add_prim("sphere", "TetoBody", fur, loc=(0.02, 0.04, cz + 0.205), scale=(0.175, 0.155, 0.112), segments=18, ring_count=12),
        gcw.add_prim("sphere", "TetoBackStripe", stripe, loc=(0.02, 0.06, cz + 0.285), scale=(0.095, 0.095, 0.042), segments=12, ring_count=8),
        # Cute round head facing forward (-Y), cream cheek snout, dark glossy button eyes & huge signature fox-squirrel ears!
        gcw.add_prim("sphere", "TetoHead", fur, loc=(-0.03, -0.105, cz + 0.285), scale=(0.125, 0.118, 0.108), segments=18, ring_count=12),
        gcw.add_prim("sphere", "TetoMuzzle", cream, loc=(-0.03, -0.195, cz + 0.268), scale=(0.062, 0.052, 0.046), segments=12, ring_count=8),
        gcw.add_prim("sphere", "TetoNose", ink, loc=(-0.03, -0.242, cz + 0.278), radius=0.016, segments=10, ring_count=6),
        gcw.add_prim("sphere", "TetoEyeL", ink, loc=(-0.085, -0.200, cz + 0.305), radius=0.022, segments=10, ring_count=6),
        gcw.add_prim("sphere", "TetoEyeR", ink, loc=(0.025, -0.200, cz + 0.305), radius=0.022, segments=10, ring_count=6),
        gcw.add_prim("cone", "TetoEarL", fur, loc=(-0.125, -0.095, cz + 0.405), rot_deg=(-8, -32, 0), radius1=0.048, radius2=0.012, depth=0.145, vertices=12),
        gcw.add_prim("cone", "TetoEarR", fur, loc=(0.065, -0.095, cz + 0.405), rot_deg=(-8, 32, 0), radius1=0.048, radius2=0.012, depth=0.145, vertices=12),
        gcw.add_prim("sphere", "TetoEarTipL", stripe, loc=(-0.165, -0.092, cz + 0.468), radius=0.022, segments=8, ring_count=6),
        gcw.add_prim("sphere", "TetoEarTipR", stripe, loc=(0.105, -0.092, cz + 0.468), radius=0.022, segments=8, ring_count=6),
        # Big fluffy curved fox-squirrel tail curling joyfully around the right side!
        ch.build_loft_tube("TetoFluffyTail", fur, [
            Vector((0.06, 0.16, cz + 0.19)),
            Vector((0.20, 0.14, cz + 0.24)),
            Vector((0.24, 0.00, cz + 0.32)),
            Vector((0.18, -0.08, cz + 0.39)),
        ], [0.055, 0.088, 0.095, 0.062], n_seg=14),
        gcw.add_prim("sphere", "TetoTailTip", cream, loc=(0.175, -0.095, cz + 0.405), radius=0.056, segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "chicken_hat_teto_squirrel.glb", "ChickenHatTetoSquirrel_AO", 512, 0.24, join_all=True)


def build_clockwork_train_station():
    """7. ghibli_clockwork_train_station.glb — Miyazaki countryside wooden-and-cream clockwork train station with sage tin roof, glowing golden clock face & brass bell!"""
    gcw.clear_scene()
    stone = gcw.gmat("Station_StonePlatform", (0.56, 0.54, 0.48), roughness=0.86)
    cream = gcw.gmat("Station_CreamStucco", (0.96, 0.92, 0.82), roughness=0.72)
    timber = gcw.gmat("Station_WarmTimber", (0.48, 0.28, 0.15), roughness=0.70)
    roof_sage = gcw.gmat("Station_SageTinRoof", (0.24, 0.54, 0.44), roughness=0.52, metallic=0.16)
    brass = gcw.gmat("Station_BrassGold", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.84)
    clock_glow = gcw.gmat("Station_ClockGlow", (1.0, 0.94, 0.72), roughness=0.18, emission_srgb=(1.0, 0.88, 0.48), emission_strength=1.9)
    win_glow = gcw.gmat("Station_WindowAmber", (1.0, 0.86, 0.48), roughness=0.20, emission_srgb=(1.0, 0.78, 0.34), emission_strength=1.4)
    vermilion = gcw.gmat("Station_SignRed", (0.82, 0.24, 0.22), roughness=0.52)

    parts = [
        # Grounded stone station boarding platform & front step (facing -Y!)
        gcw.add_prim("cube", "StationPlatform", stone, loc=(0.0, 0.0, 0.22), scale=(6.8, 4.6, 0.44)),
        gcw.add_prim("cube", "StationStep", stone, loc=(0.0, -2.55, 0.12), scale=(2.8, 0.70, 0.24)),
        # Cozy cream stucco ticket booth pavilion
        gcw.add_prim("cube", "StationBoothWall", cream, loc=(0.0, 0.55, 1.75), scale=(4.6, 2.7, 2.65)),
        gcw.add_prim("cube", "StationTimberBase", timber, loc=(0.0, 0.55, 0.72), scale=(4.75, 2.82, 0.58)),
        # Glowing arched ticket booth window + brass shelf counter facing front (-Y)
        gcw.add_prim("cube", "StationTicketWindow", win_glow, loc=(0.0, -0.82, 1.78), scale=(1.55, 0.14, 1.20)),
        gcw.add_prim("cyl", "StationTicketArch", win_glow, loc=(0.0, -0.82, 2.38), rot_deg=(90, 0, 0), radius=0.77, depth=0.14, vertices=16),
        gcw.add_prim("cube", "StationTicketShelf", timber, loc=(0.0, -1.04, 1.18), scale=(1.90, 0.42, 0.12)),
        gcw.add_prim("cube", "StationSideWinL", win_glow, loc=(-1.55, -0.82, 1.85), scale=(0.82, 0.14, 1.05)),
        gcw.add_prim("cube", "StationSideWinR", win_glow, loc=(1.55, -0.82, 1.85), scale=(0.82, 0.14, 1.05)),
        # Timber platform porch canopy posts & warm overhanging beams
        gcw.add_prim("cyl", "StationPostFL", timber, loc=(-2.75, -1.85, 1.75), radius=0.14, depth=2.68, vertices=10),
        gcw.add_prim("cyl", "StationPostFR", timber, loc=(2.75, -1.85, 1.75), radius=0.14, depth=2.68, vertices=10),
        gcw.add_prim("cyl", "StationPostML", timber, loc=(-1.15, -1.85, 1.75), radius=0.13, depth=2.68, vertices=10),
        gcw.add_prim("cyl", "StationPostMR", timber, loc=(1.15, -1.85, 1.75), radius=0.13, depth=2.68, vertices=10),
        gcw.add_prim("cube", "StationPorchBeam", timber, loc=(0.0, -1.85, 3.05), scale=(6.2, 0.26, 0.24)),
        # Sloped sage-green gabled station roof (left & right pitched eaves + ridge beam)
        gcw.add_prim("cube", "StationRoofFront", roof_sage, loc=(0.0, -1.10, 3.72), rot_deg=(24, 0, 0), scale=(6.8, 3.10, 0.24)),
        gcw.add_prim("cube", "StationRoofBack", roof_sage, loc=(0.0, 1.40, 3.72), rot_deg=(-24, 0, 0), scale=(6.8, 3.10, 0.24)),
        gcw.add_prim("cube", "StationRoofRidge", brass, loc=(0.0, 0.15, 4.38), scale=(6.95, 0.22, 0.22)),
        # Iconic Miyazaki central clockwork dormer turret with luminous round golden station clock!
        gcw.add_prim("cube", "StationClockTower", cream, loc=(0.0, -0.45, 4.78), scale=(1.75, 1.55, 1.65)),
        gcw.add_prim("cone", "StationClockRoof", roof_sage, loc=(0.0, -0.45, 6.25), rot_deg=(0, 0, 45), radius1=1.45, radius2=0.06, depth=1.35, vertices=4),
        gcw.add_prim("sphere", "StationClockFinial", brass, loc=(0.0, -0.45, 7.02), radius=0.16, segments=12, ring_count=8),
        gcw.add_prim("cyl", "StationClockFace", clock_glow, loc=(0.0, -1.24, 4.82), rot_deg=(90, 0, 0), radius=0.58, depth=0.12, vertices=24),
        gcw.add_prim("torus", "StationClockRim", brass, loc=(0.0, -1.26, 4.82), rot_deg=(90, 0, 0), major_radius=0.60, minor_radius=0.065, major_segments=24, minor_segments=8),
        gcw.add_prim("cube", "StationClockHandH", timber, loc=(0.0, -1.32, 4.98), scale=(0.06, 0.04, 0.34)),
        gcw.add_prim("cube", "StationClockHandM", timber, loc=(0.16, -1.32, 4.82), scale=(0.34, 0.05, 0.05)),
        # Hanging brass express departure bell on right porch post + vintage leather luggage trunk + crimson station sign!
        gcw.add_prim("cone", "StationExpressBell", brass, loc=(1.68, -1.85, 2.38), radius1=0.22, radius2=0.08, depth=0.34, vertices=16),
        gcw.add_prim("sphere", "StationBellClapper", brass, loc=(1.68, -1.85, 2.18), radius=0.06, segments=10, ring_count=6),
        gcw.add_prim("cube", "StationSignBoard", vermilion, loc=(0.0, -1.96, 3.24), scale=(2.35, 0.10, 0.44)),
        gcw.add_prim("cube", "StationLuggageTrunk", timber, loc=(-2.15, -1.35, 0.72), rot_deg=(0, 0, 14), scale=(0.86, 0.56, 0.56)),
        gcw.add_prim("cube", "StationTrunkBandA", brass, loc=(-2.35, -1.35, 0.72), rot_deg=(0, 0, 14), scale=(0.08, 0.60, 0.60)),
        gcw.add_prim("cube", "StationTrunkBandB", brass, loc=(-1.95, -1.35, 0.72), rot_deg=(0, 0, 14), scale=(0.08, 0.60, 0.60)),
        # Twin glowing warm platform lanterns hanging beneath canopy eaves
        gcw.add_prim("sphere", "StationLanternL", clock_glow, loc=(-1.95, -1.85, 2.58), scale=(0.18, 0.18, 0.24), segments=14, ring_count=8),
        gcw.add_prim("sphere", "StationLanternR", clock_glow, loc=(2.35, -1.85, 2.58), scale=(0.18, 0.18, 0.24), segments=14, ring_count=8),
        # Rustic wooden railway sleepers hinting at the spirit express track in front (-Y)!
        gcw.add_prim("cube", "StationRailL", brass, loc=(0.0, -3.28, 0.08), scale=(6.8, 0.09, 0.08)),
        gcw.add_prim("cube", "StationRailR", brass, loc=(0.0, -3.98, 0.08), scale=(6.8, 0.09, 0.08)),
    ]
    for si in range(-3, 4):
        parts.append(gcw.add_prim("cube", f"StationSleeper_{si}", timber, loc=(si * 0.98, -3.63, 0.04), scale=(0.24, 1.15, 0.08)))

    gcw.export_static_glb(parts, "ghibli_clockwork_train_station.glb", "GhibliClockworkTrainStation_AO", 1024, 0.65, join_all=True)


def build_spirit_bridge_shrine():
    """8. ghibli_spirit_bridge_shrine.glb — Vermilion arched Ghibli spirit footbridge gate with warm post lanterns, braided rope & shide charms."""
    gcw.clear_scene()
    stone = gcw.gmat("BridgeShrine_MossStone", (0.50, 0.52, 0.44), roughness=0.88)
    vermilion = gcw.gmat("BridgeShrine_Vermilion", (0.86, 0.20, 0.18), roughness=0.46)
    charcoal = gcw.gmat("BridgeShrine_RoofTile", (0.18, 0.22, 0.24), roughness=0.64)
    gold = gcw.gmat("BridgeShrine_Brass", (0.95, 0.78, 0.28), roughness=0.28, metallic=0.82)
    rope = gcw.gmat("BridgeShrine_StrawRope", (0.86, 0.74, 0.44), roughness=0.82)
    paper = gcw.gmat("BridgeShrine_ShideWhite", (0.99, 0.98, 0.95), roughness=0.48, emission_srgb=(0.92, 0.96, 1.0), emission_strength=0.45)
    lantern = gcw.gmat("BridgeShrine_LanternGlow", (1.0, 0.86, 0.44), roughness=0.16, emission_srgb=(1.0, 0.80, 0.30), emission_strength=2.5)

    parts = [
        # Grounded mossy carved stone step deck & twin arched vermilion bridge rails
        gcw.add_prim("cube", "BridgeShrineDeck", stone, loc=(0.0, 0.0, 0.18), scale=(3.4, 2.8, 0.36)),
        # Twin tall vermilion shrine gate pillars with carved stone plinths
        gcw.add_prim("cyl", "BridgePlinthL", stone, loc=(-1.42, 0.0, 0.36), radius=0.30, depth=0.52, vertices=12),
        gcw.add_prim("cyl", "BridgePlinthR", stone, loc=(1.42, 0.0, 0.36), radius=0.30, depth=0.52, vertices=12),
        gcw.add_prim("cyl", "BridgePillarL", vermilion, loc=(-1.42, 0.0, 1.98), radius=0.18, depth=2.95, vertices=14),
        gcw.add_prim("cyl", "BridgePillarR", vermilion, loc=(1.42, 0.0, 1.98), radius=0.18, depth=2.95, vertices=14),
        # Lower tie-beam (nuki) & gently upturned curved upper lintel roof (kasagi)!
        gcw.add_prim("cube", "BridgeTieBeam", vermilion, loc=(0.0, 0.0, 2.88), scale=(3.65, 0.24, 0.22)),
        ch.build_loft_tube("BridgeUpperArch", vermilion, [
            Vector((-2.15, 0.0, 3.64)),
            Vector((-1.20, 0.0, 3.44)),
            Vector((0.0, 0.0, 3.38)),
            Vector((1.20, 0.0, 3.44)),
            Vector((2.15, 0.0, 3.64)),
        ], [0.14, 0.17, 0.18, 0.17, 0.14], n_seg=12),
        ch.build_loft_tube("BridgeRoofCap", charcoal, [
            Vector((-2.25, 0.0, 3.80)),
            Vector((-1.22, 0.0, 3.60)),
            Vector((0.0, 0.0, 3.55)),
            Vector((1.22, 0.0, 3.60)),
            Vector((2.25, 0.0, 3.80)),
        ], [0.16, 0.20, 0.22, 0.20, 0.16], n_seg=12),
        # Center plaque tablet with brass trim
        gcw.add_prim("cube", "BridgeCenterTablet", charcoal, loc=(0.0, -0.02, 3.16), scale=(0.48, 0.16, 0.54)),
        gcw.add_prim("cube", "BridgeTabletGold", gold, loc=(0.0, -0.09, 3.16), scale=(0.30, 0.06, 0.36)),
        # Braided sacred shimenawa straw rope draped softly beneath lower beam!
        ch.build_loft_tube("BridgeShimenawa", rope, [
            Vector((-1.32, -0.14, 2.74)),
            Vector((-0.65, -0.15, 2.54)),
            Vector((0.0, -0.16, 2.48)),
            Vector((0.65, -0.15, 2.54)),
            Vector((1.32, -0.14, 2.74)),
        ], [0.065, 0.11, 0.135, 0.11, 0.065], n_seg=12),
    ]
    # 4 fluttering white zigzag shide paper slips hanging from shimenawa rope!
    for si, sx in enumerate((-0.82, -0.28, 0.28, 0.82)):
        parts.append(gcw.add_prim("cube", f"BridgeShide_{si}", paper, loc=(sx, -0.18, 2.24), rot_deg=(0, 0, -10 if si % 2 == 0 else 10), scale=(0.11, 0.024, 0.34)))

    # Low vermilion side bridge balustrades topped with glowing golden giboshi finials & paper lanterns!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("cube", f"BridgeRail_{sgn}", vermilion, loc=(sgn * 1.48, 0.0, 0.92), scale=(0.14, 2.65, 0.14)),
            gcw.add_prim("cyl", f"BridgeFrontPost_{sgn}", vermilion, loc=(sgn * 1.48, -1.25, 0.72), radius=0.11, depth=1.08, vertices=10),
            gcw.add_prim("cyl", f"BridgeBackPost_{sgn}", vermilion, loc=(sgn * 1.48, 1.25, 0.72), radius=0.11, depth=1.08, vertices=10),
            gcw.add_prim("sphere", f"BridgeGiboshiF_{sgn}", gold, loc=(sgn * 1.48, -1.25, 1.32), scale=(0.13, 0.13, 0.16), segments=12, ring_count=8),
            gcw.add_prim("sphere", f"BridgeGiboshiB_{sgn}", gold, loc=(sgn * 1.48, 1.25, 1.32), scale=(0.13, 0.13, 0.16), segments=12, ring_count=8),
            gcw.add_prim("sphere", f"BridgeLantern_{sgn}", lantern, loc=(sgn * 1.42, -0.34, 2.26), scale=(0.20, 0.20, 0.26), segments=14, ring_count=10),
            gcw.add_prim("cyl", f"BridgeLanternCap_{sgn}", charcoal, loc=(sgn * 1.42, -0.34, 2.52), radius=0.20, depth=0.06, vertices=12),
        ])

    gcw.export_static_glb(parts, "ghibli_spirit_bridge_shrine.glb", "GhibliSpiritBridgeShrine_AO", 512, 0.55, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_nausicaa_glider_female()
        build_ashitaka_emishi_male()
        print("[ROUND42] Re-exported Round 42 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_ohmu_plush_pack()
        build_mononoke_clay_mask()
        print("[ROUND42] Re-exported Round 42 hero accessories cleanly!")
        return
    build_nausicaa_glider_female()
    build_ashitaka_emishi_male()
    build_ohmu_plush_pack()
    build_mononoke_clay_mask()
    build_chicken_jiji_basket()
    build_chicken_teto_squirrel()
    build_clockwork_train_station()
    build_spirit_bridge_shrine()
    print("[ROUND42] Exported all 8 Round 42 Studio Ghibli Valley, Emishi & Clockwork Train Station models cleanly!")


if __name__ == "__main__":
    main()
