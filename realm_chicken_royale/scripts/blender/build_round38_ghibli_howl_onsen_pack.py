# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 38 Studio Ghibli Howl Wizard, Spirit Wolf Princess, Calcifer Flame & Yuzu Onsen Pool (Blender 5.3.1 OptiX)
Builds & exports 5 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/SpiritWolfPrincess.glb      — Mononoke-inspired deep-indigo tunic, fluffy wolf-fur shoulder cape, ivory apron, fang necklace & 21 HeroRig anims
  2. assets/models/heroes_male/HowlStarlightWizard.glb       — Howl-inspired coral-and-slate diamond wizard jacket, ivory puffed sleeves, emerald pendant, golden bob & 21 HeroRig anims
  3. assets/models/custom/acc_back_calcifer_lantern_cloak.glb — Wrought-brass hearth lantern backpack cradling adorable smiling Calcifer fire sprite!
  4. assets/models/custom/chicken_hat_calcifer_flame.glb     — Miniature cast-iron hearth skillet & smiling Calcifer fire buddy perched atop Royal Chicken!
  5. assets/models/custom/ghibli_onsen_hot_spring.glb        — Natural mossy boulder outdoor hot-spring pool with glowing aqua mineral water, bamboo spout, hinoki pail & bobbing Yuzu!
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
    print(f"[ROUND38] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def _add_calcifer_sprite(parts, prefix, loc, scale_f, facing_y, m_core, m_mid, m_tip, m_white, m_pupil, m_mouth):
    """Build adorable glowing Studio Ghibli Calcifer fire sprite with big expressive eyes & cheerful grin."""
    cx, cy, cz = loc
    s = scale_f
    fy = 1.0 if facing_y >= 0 else -1.0  # +1 faces +Y (back accessory toward 3P camera), -1 faces -Y (front hat)
    # Plump glowing yellow-orange flame belly + sculpted licking flame tongues!
    parts.extend([
        gcw.add_prim("sphere", f"{prefix}_Belly", m_core, loc=(cx, cy, cz), scale=(0.115 * s, 0.105 * s, 0.110 * s), segments=20, ring_count=14),
        gcw.add_prim("cone", f"{prefix}_CrownMain", m_mid, loc=(cx, cy, cz + 0.135 * s), rot_deg=(0, 8, 0), radius1=0.095 * s, radius2=0.012 * s, depth=0.185 * s, vertices=16),
        gcw.add_prim("cone", f"{prefix}_FlameTipL", m_tip, loc=(cx - 0.068 * s, cy, cz + 0.105 * s), rot_deg=(0, -24, 0), radius1=0.055 * s, radius2=0.008 * s, depth=0.145 * s, vertices=12),
        gcw.add_prim("cone", f"{prefix}_FlameTipR", m_tip, loc=(cx + 0.068 * s, cy, cz + 0.110 * s), rot_deg=(0, 26, 0), radius1=0.052 * s, radius2=0.008 * s, depth=0.150 * s, vertices=12),
        gcw.add_prim("cone", f"{prefix}_FlameCrest", m_tip, loc=(cx + 0.018 * s, cy - fy * 0.025 * s, cz + 0.210 * s), rot_deg=(-fy * 12, 16, 0), radius1=0.042 * s, radius2=0.006 * s, depth=0.110 * s, vertices=10),
        # Cute little flame stub-arms raised cheerfully!
        gcw.add_prim("sphere", f"{prefix}_ArmL", m_mid, loc=(cx - 0.112 * s, cy, cz + 0.015 * s), rot_deg=(0, -35, 0), scale=(0.042 * s, 0.028 * s, 0.026 * s), segments=10, ring_count=6),
        gcw.add_prim("sphere", f"{prefix}_ArmR", m_mid, loc=(cx + 0.112 * s, cy, cz + 0.015 * s), rot_deg=(0, 35, 0), scale=(0.042 * s, 0.028 * s, 0.026 * s), segments=10, ring_count=6),
    ])
    # Big charming Studio Ghibli googly Calcifer eyes & joyful wide smile!
    for sgn in (-1.0, 1.0):
        ex = cx + sgn * 0.044 * s
        ey = cy + fy * 0.092 * s
        ez = cz + 0.028 * s
        parts.append(gcw.add_prim("sphere", f"{prefix}_EyeW_{sgn}", m_white, loc=(ex, ey, ez), scale=(0.036 * s, 0.018 * s, 0.040 * s), segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"{prefix}_EyeP_{sgn}", m_pupil, loc=(ex, ey + fy * 0.014 * s, ez), scale=(0.016 * s, 0.010 * s, 0.018 * s), segments=10, ring_count=6))
    parts.append(gcw.add_prim("sphere", f"{prefix}_Smile", m_mouth, loc=(cx, cy + fy * 0.098 * s, cz - 0.032 * s), scale=(0.042 * s, 0.016 * s, 0.024 * s), segments=12, ring_count=8))


def build_spirit_wolf_princess_female():
    """1. heroes_female/SpiritWolfPrincess.glb — Princess Mononoke inspired forest tunic, wolf-fur shoulder cape & fang necklace."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Deep forest indigo tunic, crisp ivory tabard & wolf pelt, vermilion forest cords, warm chestnut bob hair, jade spirit crystal
    roster._set_mat_color(mats["primary"], (0.14, 0.24, 0.44), roughness=0.68, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.92), roughness=0.76, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.84, 0.22, 0.20), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.44, 0.28, 0.16), roughness=0.60, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.30, 0.18, 0.12), roughness=0.50, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.26, 0.15, 0.10), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.22, 0.86, 0.78), roughness=0.18, metallic=0.10)

    head_obj = ch.build_cute_head_and_face(mats)

    # Wild messy chestnut bob hair with wispy forest strands & iconic ivory headband with crimson forehead stone!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.155, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 11))
    for bi in range(11):
        u = (bi / 10.0) * 2.0 - 1.0
        ang = u * math.radians(135.0)
        sx, cy = math.sin(ang), math.cos(ang)
        if cy < -0.45:
            continue
        hair_parts.append(ch.build_loft_tube(
            f"WolfHair_{bi}", mats["hair"],
            [
                (sx * 0.232, cy * 0.222, HEAD_Z + 0.05),
                (sx * 0.258, cy * 0.242, HEAD_Z - 0.08),
                (sx * 0.270, cy * 0.252, HEAD_Z - 0.185),
            ],
            [0.042, 0.044, 0.016], n_seg=10, aspect_y=0.64,
        ))
    # Forest guardian ivory band + round jade earrings ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("WolfBand", mats["primary_light"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.228, HEAD_Z + 0.145)
            for a in [math.radians(-160 + 320 * i / 20.0) for i in range(21)]
        ], [0.018] * 21, n_seg=8, aspect_y=0.60),
        ch.add_prim("sphere", "WolfEarRingL", mats["primary_light"], loc=(-0.228, -0.02, HEAD_Z - 0.06), radius=0.026, segments=10, ring_count=6),
        ch.add_prim("sphere", "WolfEarRingR", mats["primary_light"], loc=(0.228, -0.02, HEAD_Z - 0.06), radius=0.026, segments=10, ring_count=6),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["cape"], loc=(0.0, -0.238, HEAD_Z + 0.145), scale=(0.032, 0.016, 0.024), segments=12, ring_count=8)
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Sleeveless deep-indigo forest dress + ivory front tabard + lush fluffy white Wolf-Fur Shoulder Mantle + fang necklace!
    t_mesh = [
        ch.build_lathe_shell("WolfNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("WolfTunic", mats["primary"], [
            (0.118, 1.090),
            (0.175, 1.035),
            (0.184, 0.925),
            (0.168, 0.820),
            (0.212, 0.705),
            (0.272, 0.565),
            (0.302, 0.455),
            (0.308, 0.430),
        ], n_seg=32, scale_y=0.88),
        # Crisp ivory front sleeveless apron tabard contoured seamlessly along chest & flared skirt!
        ch.build_contoured_cloth_panel(
            "WolfApronTabard", mats["primary_light"],
            [
                (0.175, 1.030),
                (0.184, 0.925),
                (0.169, 0.820),
                (0.213, 0.705),
                (0.273, 0.565),
                (0.299, 0.468),
            ],
            ang_start_deg=-36.0, ang_end_deg=36.0, scale_y=0.88,
            r_inner_pad=-0.003, thickness=0.015, n_arc=14, hem_round_deg=7.0,
        ),
        # Vermilion woven tribal waist sash
        ch.add_prim("torus", "WolfSash", mats["cape"], loc=(0.0, 0.0, 0.818), scale=(1.0, 0.88, 1.0), major_radius=0.182, minor_radius=0.028, major_segments=26, minor_segments=10),
        # Turquoise & ivory fang necklace resting on chest!
        ch.add_prim("torus", "WolfNecklaceCord", mats["cape"], loc=(0.0, -0.010, 1.062), scale=(1.0, 0.92, 1.0), major_radius=0.125, minor_radius=0.012, major_segments=22, minor_segments=8),
        ch.add_prim("sphere", "WolfJadePendant", mats["gem"], loc=(0.0, -0.145, 1.035), scale=(0.028, 0.018, 0.036), segments=12, ring_count=8),
        ch.add_prim("cone", "WolfFangL", mats["primary_light"], loc=(-0.055, -0.132, 1.035), rot=(math.radians(170), math.radians(-18), 0), radius1=0.016, radius2=0.004, depth=0.052, vertices=10),
        ch.add_prim("cone", "WolfFangR", mats["primary_light"], loc=(0.055, -0.132, 1.035), rot=(math.radians(170), math.radians(18), 0), radius1=0.016, radius2=0.004, depth=0.052, vertices=10),
    ]
    # Lush fluffy white Wolf-Fur Shoulder Mantle tufts wrapping around back & shoulders!
    for fi in range(11):
        fa = math.radians(-140.0 + 280.0 * (fi / 10.0))
        fx = math.sin(fa) * 0.215
        fy = math.cos(fa) * 0.175 + 0.025
        fz = 1.065 - 0.035 * abs(math.sin(fa))
        t_mesh.append(ch.add_prim("sphere", f"WolfFurTuft_{fi}", mats["primary_light"], loc=(fx, fy, fz), scale=(0.072, 0.068, 0.062), segments=12, ring_count=8))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Fluffy white wolf-pelt cape trailing down the back!
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.07, length=0.52, top_w=0.16, bot_w=0.25, y0=0.140, y1=0.265, with_border=True, fur_collar=True)
    # Give cape its signature fluffy white wolf-fur material!
    if cape_obj is not None and cape_obj.data.materials:
        cape_obj.data.materials[0] = mats["primary_light"]
    arms_obj = roster._build_arms(mats, "skin", "primary_light", "cape", "leather", puff_shoulder=False, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary", "primary_light", "cape")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "SpiritWolfPrincess.glb", "Ghibli_SpiritWolfPrincess_AO")


def build_howl_starlight_wizard_male():
    """2. heroes_male/HowlStarlightWizard.glb — Howl-inspired coral-and-slate diamond starlight jacket, puffed ivory sleeves & golden bob!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Iconic Howl palette: rose-coral & sky-slate wizard coat, crisp ivory blouse, emerald-turquoise teardrop gem, silky golden-blond hair!
    roster._set_mat_color(mats["primary"], (0.34, 0.44, 0.62), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["primary_light"], (0.99, 0.97, 0.92), roughness=0.66, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.94, 0.50, 0.56), roughness=0.56, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.30, 0.24, 0.28), roughness=0.52, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.96, 0.80, 0.34), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.78, 0.62, 0.24), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.18, 0.88, 0.68), roughness=0.14, metallic=0.12)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Signature silky golden-blond parted Howl bob hair framing both cheeks!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.175, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 11))
    for bi in range(11):
        u = (bi / 10.0) * 2.0 - 1.0
        ang = u * math.radians(138.0)
        sx, cy = math.sin(ang), math.cos(ang)
        if cy < -0.42:
            continue
        hair_parts.append(ch.build_loft_tube(
            f"HowlHair_{bi}", mats["hair"],
            [
                (sx * 0.232, cy * 0.222, HEAD_Z + 0.06),
                (sx * 0.252, cy * 0.242, HEAD_Z - 0.08),
                (sx * 0.238, cy * 0.235, HEAD_Z - 0.215),
            ],
            [0.042, 0.046, 0.018], n_seg=10, aspect_y=0.62,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")
    # Delicate gold-and-emerald starlight ear-clips & thin crown wire ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.add_prim("sphere", "HowlEarringL", mats["gem"], loc=(-0.225, -0.02, HEAD_Z - 0.075), scale=(0.016, 0.016, 0.032), segments=10, ring_count=6),
        ch.add_prim("sphere", "HowlEarringR", mats["gem"], loc=(0.225, -0.02, HEAD_Z - 0.075), scale=(0.016, 0.016, 0.032), segments=10, ring_count=6),
        ch.add_prim("sphere", "HowlClipL", mats["bronze"], loc=(-0.225, -0.02, HEAD_Z - 0.048), radius=0.013, segments=8, ring_count=6),
        ch.add_prim("sphere", "HowlClipR", mats["bronze"], loc=(0.225, -0.02, HEAD_Z - 0.048), radius=0.013, segments=8, ring_count=6),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.225, HEAD_Z + 0.165), radius=0.012, segments=10, ring_count=6)

    # Ivory puffed wizard blouse + draped pink-coral & sky-slate diamond-patch coat + glowing emerald teardrop pendant!
    t_mesh = [
        ch.build_lathe_shell("HowlNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        # Crisp ivory ruffled wizard blouse underneath
        ch.build_lathe_shell("HowlBlouse", mats["primary_light"], [
            (0.120, 1.095),
            (0.184, 1.035),
            (0.192, 0.920),
            (0.178, 0.800),
            (0.195, 0.690),
            (0.205, 0.590),
        ], n_seg=28, scale_y=0.87),
        # Iconic draped rose-coral & sky-slate Howl open coat contoured seamlessly around blouse!
        ch.build_contoured_cloth_panel(
            "HowlCoatL", mats["cape"],
            [
                (0.170, 1.055),
                (0.186, 1.020),
                (0.193, 0.920),
                (0.180, 0.800),
                (0.198, 0.690),
                (0.212, 0.585),
            ],
            ang_start_deg=-178.0, ang_end_deg=-20.0, scale_y=0.87,
            r_inner_pad=-0.003, thickness=0.017, n_arc=16,
        ),
        ch.build_contoured_cloth_panel(
            "HowlCoatR", mats["primary"],
            [
                (0.170, 1.055),
                (0.186, 1.020),
                (0.193, 0.920),
                (0.180, 0.800),
                (0.198, 0.690),
                (0.212, 0.585),
            ],
            ang_start_deg=20.0, ang_end_deg=178.0, scale_y=0.87,
            r_inner_pad=-0.003, thickness=0.017, n_arc=16,
        ),
        # Flush contoured contrasting Howl geometric patches hugging left & right coat panels!
        ch.build_contoured_cloth_panel(
            "HowlDiaL1", mats["primary"],
            [(0.190, 0.985), (0.193, 0.930), (0.188, 0.875)],
            ang_start_deg=-58.0, ang_end_deg=-30.0, scale_y=0.87,
            r_inner_pad=0.012, thickness=0.023, n_arc=6, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "HowlDiaL2", mats["primary"],
            [(0.186, 0.765), (0.198, 0.695), (0.207, 0.625)],
            ang_start_deg=-58.0, ang_end_deg=-30.0, scale_y=0.87,
            r_inner_pad=0.012, thickness=0.023, n_arc=6, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "HowlDiaR1", mats["cape"],
            [(0.190, 0.985), (0.193, 0.930), (0.188, 0.875)],
            ang_start_deg=30.0, ang_end_deg=58.0, scale_y=0.87,
            r_inner_pad=0.012, thickness=0.023, n_arc=6, hem_round_deg=5.0,
        ),
        ch.build_contoured_cloth_panel(
            "HowlDiaR2", mats["cape"],
            [(0.186, 0.765), (0.198, 0.695), (0.207, 0.625)],
            ang_start_deg=30.0, ang_end_deg=58.0, scale_y=0.87,
            r_inner_pad=0.012, thickness=0.023, n_arc=6, hem_round_deg=5.0,
        ),
        # Open collared gold trim + glowing Howl emerald-and-gold necklace pendant!
        ch.add_prim("torus", "HowlChain", mats["bronze"], loc=(0.0, -0.015, 1.060), scale=(1.0, 0.90, 1.0), major_radius=0.128, minor_radius=0.011, major_segments=22, minor_segments=8),
        ch.add_prim("sphere", "HowlPendantRing", mats["bronze"], loc=(0.0, -0.175, 0.995), scale=(0.036, 0.018, 0.048), segments=14, ring_count=8),
        ch.add_prim("sphere", "HowlPendantGem", mats["gem"], loc=(0.0, -0.186, 0.995), scale=(0.024, 0.015, 0.035), segments=12, ring_count=8),
        # Tailored dark slate waist belt + brass buckle
        ch.add_prim("torus", "HowlBelt", mats["leather"], loc=(0.0, 0.0, 0.790), scale=(1.0, 0.88, 1.0), major_radius=0.196, minor_radius=0.022, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "HowlBeltBuckle", mats["bronze"], loc=(0.0, -0.188, 0.790), scale=(0.048, 0.022, 0.042)),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Sweeping rose-coral wizard shoulder cape with golden trim!
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.08, length=0.58, top_w=0.16, bot_w=0.28, y0=0.135, y1=0.275, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary_light", "primary_light", "bronze", "leather", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "leather", "leather", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HowlStarlightWizard.glb", "Ghibli_HowlStarlightWizard_AO")


def build_calcifer_lantern_pack():
    """3. acc_back_calcifer_lantern_cloak.glb — Cozy wrought-brass castle hearth lantern cradling smiling Calcifer!"""
    gcw.clear_scene()
    iron = gcw.gmat("Calcifer_WroughtIron", (0.20, 0.19, 0.22), roughness=0.46, metallic=0.72)
    brass = gcw.gmat("Calcifer_Brass", (0.92, 0.72, 0.26), roughness=0.28, metallic=0.84)
    wood = gcw.gmat("Calcifer_HearthLog", (0.40, 0.24, 0.14), roughness=0.82)
    f_core = gcw.gmat("Calcifer_FlameCore", (1.0, 0.88, 0.28), roughness=0.18, emission_srgb=(1.0, 0.84, 0.22), emission_strength=2.6)
    f_mid = gcw.gmat("Calcifer_FlameMid", (1.0, 0.54, 0.14), roughness=0.22, emission_srgb=(1.0, 0.48, 0.10), emission_strength=2.2)
    f_tip = gcw.gmat("Calcifer_FlameTip", (0.98, 0.26, 0.12), roughness=0.26, emission_srgb=(0.98, 0.28, 0.12), emission_strength=1.9)
    white = gcw.gmat("Calcifer_EyeW", (0.99, 0.99, 0.98), roughness=0.20)
    pupil = gcw.gmat("Calcifer_EyeP", (0.06, 0.06, 0.09), roughness=0.14)
    mouth = gcw.gmat("Calcifer_Mouth", (0.58, 0.10, 0.08), roughness=0.30)

    cx, cy, cz = 0.0, 0.168, 0.005
    parts = [
        # Flush wrought-iron backplate at Y_bl=0.0 & brass top mount bracket connecting cleanly to lantern
        gcw.add_prim("cube", "CalcBackPlate", iron, loc=(0.0, 0.015, 0.015), scale=(0.20, 0.030, 0.24), bevel=0.008),
        gcw.add_prim("cube", "CalcBracket", brass, loc=(0.0, 0.092, 0.165), scale=(0.18, 0.165, 0.034), bevel=0.006),
        # Cozy cast-iron hearth pan base & domed castle-chimney lantern roof (kept at Y_bl >= 0.0)
        gcw.add_prim("cyl", "CalcBasePan", iron, loc=(cx, cy, cz - 0.155), radius=0.145, depth=0.050, vertices=20),
        gcw.add_prim("torus", "CalcBaseBrass", brass, loc=(cx, cy, cz - 0.128), major_radius=0.145, minor_radius=0.016, major_segments=22, minor_segments=8),
        gcw.add_prim("cone", "CalcRoofCap", iron, loc=(cx, cy, cz + 0.252), radius1=0.164, radius2=0.044, depth=0.125, vertices=16),
        gcw.add_prim("torus", "CalcRoofRing", brass, loc=(cx, cy, cz + 0.335), rot_deg=(90, 0, 0), major_radius=0.038, minor_radius=0.010, major_segments=14, minor_segments=6),
        # Crossed tiny firewood logs nestled inside the hearth!
        gcw.add_prim("cyl", "CalcLogA", wood, loc=(cx, cy, cz - 0.108), rot_deg=(0, 82, 28), radius=0.024, depth=0.20, vertices=10),
        gcw.add_prim("cyl", "CalcLogB", wood, loc=(cx, cy, cz - 0.102), rot_deg=(0, 82, -32), radius=0.024, depth=0.20, vertices=10),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.108, hugging clavicle cleanly)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"CalcCStrap_{sgn}", iron, [
            (sgn * 0.108, 0.020, 0.090),
            (sgn * 0.108, -0.030, 0.118),
            (sgn * 0.108, -0.072, 0.096),
            (sgn * 0.108, -0.096, 0.068),
        ], [0.014, 0.014, 0.014, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"CalcStrapStud_{sgn}", brass, loc=(sgn * 0.108, 0.024, 0.092), radius=0.018, segments=10, ring_count=6))
    # 4 slender wrought-iron corner pillars framing Calcifer cleanly (leaving wide open back view of his cute face!)
    for ca in (math.radians(42), math.radians(138), math.radians(222), math.radians(318)):
        parts.append(gcw.add_prim("cyl", f"CalcBar_{int(math.degrees(ca))}", brass, loc=(cx + math.cos(ca) * 0.130, cy + math.sin(ca) * 0.130, cz + 0.035), radius=0.012, depth=0.33, vertices=8))

    # Adorable glowing Calcifer hearth sprite facing +Y (toward the player camera!)
    _add_calcifer_sprite(parts, "CalcBack", (cx, cy, cz - 0.005), 0.94, +1.0, f_core, f_mid, f_tip, white, pupil, mouth)

    gcw.export_static_glb(parts, "acc_back_calcifer_lantern_cloak.glb", "AccCalciferLantern_AO", 512, 0.24, join_all=True)


def build_chicken_calcifer_flame():
    """4. chicken_hat_calcifer_flame.glb — Miniature Cast-Iron Hearth Skillet & Smiling Calcifer Fire Buddy atop Royal Chicken!"""
    gcw.clear_scene()
    iron = gcw.gmat("ChickCalc_IronPan", (0.18, 0.17, 0.20), roughness=0.46, metallic=0.72)
    brass = gcw.gmat("ChickCalc_BrassRim", (0.92, 0.72, 0.26), roughness=0.28, metallic=0.84)
    wood = gcw.gmat("ChickCalc_Log", (0.42, 0.26, 0.14), roughness=0.82)
    f_core = gcw.gmat("ChickCalc_Core", (1.0, 0.88, 0.28), roughness=0.18, emission_srgb=(1.0, 0.84, 0.22), emission_strength=2.6)
    f_mid = gcw.gmat("ChickCalc_Mid", (1.0, 0.54, 0.14), roughness=0.22, emission_srgb=(1.0, 0.48, 0.10), emission_strength=2.2)
    f_tip = gcw.gmat("ChickCalc_Tip", (0.98, 0.26, 0.12), roughness=0.26, emission_srgb=(0.98, 0.28, 0.12), emission_strength=1.9)
    white = gcw.gmat("ChickCalc_EyeW", (0.99, 0.99, 0.98), roughness=0.20)
    pupil = gcw.gmat("ChickCalc_EyeP", (0.06, 0.06, 0.09), roughness=0.14)
    mouth = gcw.gmat("ChickCalc_Mouth", (0.58, 0.10, 0.08), roughness=0.30)
    cz = 0.990

    parts = [
        # Deep cozy cast-iron miniature skillet cap tucking chicken comb cleanly inside + brass handle sticking playfully to side!
        gcw.add_prim("sphere", "ChickPanCap", iron, loc=(0.0, 0.0, cz + 0.088), scale=(0.285, 0.275, 0.120), segments=22, ring_count=12),
        gcw.add_prim("torus", "ChickPanRim", brass, loc=(0.0, 0.0, cz + 0.135), major_radius=0.245, minor_radius=0.024, major_segments=24, minor_segments=10),
        gcw.add_prim("cyl", "ChickPanHandle", iron, loc=(0.315, 0.0, cz + 0.145), rot_deg=(0, 82, 0), radius=0.024, depth=0.20, vertices=10),
        gcw.add_prim("torus", "ChickPanLoop", brass, loc=(0.415, 0.0, cz + 0.158), major_radius=0.032, minor_radius=0.010, major_segments=12, minor_segments=6),
        # Crossed tiny firewood sticks in the skillet
        gcw.add_prim("cyl", "ChickLogA", wood, loc=(0.0, 0.0, cz + 0.165), rot_deg=(0, 84, 30), radius=0.028, depth=0.32, vertices=10),
        gcw.add_prim("cyl", "ChickLogB", wood, loc=(0.0, 0.0, cz + 0.172), rot_deg=(0, 84, -30), radius=0.028, depth=0.32, vertices=10),
    ]
    # Joyful glowing Mini Calcifer facing forward (-Y in Blender -> +Z front of Royal Chicken in Godot)!
    _add_calcifer_sprite(parts, "ChickCalc", (0.0, -0.015, cz + 0.265), 1.18, -1.0, f_core, f_mid, f_tip, white, pupil, mouth)

    gcw.export_static_glb(parts, "chicken_hat_calcifer_flame.glb", "ChickenHatCalcifer_AO", 512, 0.24, join_all=True)


def build_ghibli_onsen_hot_spring():
    """5. ghibli_onsen_hot_spring.glb — Cozy Mossy Boulder Outdoor Yuzu Onsen Hot Spring Pool with Bamboo Spout & Hinoki Pail!"""
    gcw.clear_scene()
    stone_lt = gcw.gmat("OnsenPool_RiverStoneLt", (0.56, 0.57, 0.54), roughness=0.84)
    stone_dk = gcw.gmat("OnsenPool_RiverStoneDk", (0.40, 0.42, 0.40), roughness=0.88)
    moss = gcw.gmat("OnsenPool_Moss", (0.34, 0.62, 0.30), roughness=0.82)
    water = gcw.gmat("OnsenPool_MineralWater", (0.28, 0.84, 0.88), roughness=0.14, emission_srgb=(0.24, 0.78, 0.86), emission_strength=0.95)
    foam = gcw.gmat("OnsenPool_RippleFoam", (0.90, 0.99, 1.0), roughness=0.24, emission_srgb=(0.86, 0.98, 1.0), emission_strength=0.70)
    bamboo = gcw.gmat("OnsenPool_Bamboo", (0.42, 0.66, 0.26), roughness=0.56)
    hinoki = gcw.gmat("OnsenPool_HinokiWood", (0.86, 0.68, 0.42), roughness=0.66)
    brass = gcw.gmat("OnsenPool_Brass", (0.90, 0.72, 0.26), roughness=0.28, metallic=0.82)
    towel = gcw.gmat("OnsenPool_Towel", (0.98, 0.95, 0.88), roughness=0.84)
    yuzu = gcw.gmat("OnsenPool_Yuzu", (0.99, 0.74, 0.14), roughness=0.36)
    leaf = gcw.gmat("OnsenPool_Leaf", (0.24, 0.68, 0.28), roughness=0.58)

    parts = [
        # Grounded stone pool floor & shimmering glowing turquoise-aqua mineral hot-spring water!
        gcw.add_prim("cyl", "OnsenBasinBase", stone_dk, loc=(0.0, 0.0, 0.14), radius=3.55, depth=0.28, vertices=28),
        gcw.add_prim("cyl", "OnsenWaterSurface", water, loc=(0.0, 0.0, 0.36), radius=3.18, depth=0.18, vertices=28),
        # Soft concentric ripple foam ring where the bamboo spring pours in!
        gcw.add_prim("torus", "OnsenSplashRing1", foam, loc=(0.0, 1.65, 0.46), major_radius=0.42, minor_radius=0.042, major_segments=20, minor_segments=8),
        gcw.add_prim("torus", "OnsenSplashRing2", foam, loc=(0.0, 1.65, 0.45), major_radius=0.78, minor_radius=0.026, major_segments=24, minor_segments=6),
    ]

    # Natural ring of 17 smooth mossy river boulders (leaving wide flat stepping-stone entrance at front -Y!)
    for bi in range(18):
        ang = (bi / 18.0) * math.tau
        # Front entrance is near -Y (sin(ang) ~ -1.0 -> ang ~ 3*pi/2 = 270 deg)
        deg = math.degrees(ang)
        if 242.0 <= deg <= 298.0:
            # Flat inviting stepping stones at the walk-in entrance!
            sx = math.cos(ang) * 3.15
            sy = math.sin(ang) * 3.15
            parts.append(gcw.add_prim("cyl", f"OnsenStep_{bi}", stone_lt, loc=(sx, sy, 0.24), radius=0.58, depth=0.24, vertices=12))
            continue
        r_ring = 3.22 + 0.18 * math.sin(bi * 2.1)
        bx = math.cos(ang) * r_ring
        by = math.sin(ang) * r_ring
        # Taller scenic rocks at the back (+Y) behind the bamboo water spout!
        is_back = (math.sin(ang) > 0.55)
        bh = (0.78 + 0.28 * abs(math.cos(bi))) if is_back else (0.46 + 0.12 * (bi % 3))
        bmat = stone_lt if (bi % 2 == 0) else stone_dk
        parts.append(gcw.add_prim("sphere", f"OnsenBoulder_{bi}", bmat, loc=(bx, by, bh * 0.65), rot_deg=(0, 0, bi * 27.0), scale=(0.76, 0.66, bh), segments=14, ring_count=10))
        if bi % 2 == 0:
            parts.append(gcw.add_prim("sphere", f"OnsenMoss_{bi}", moss, loc=(bx * 0.98, by * 0.98, bh * 1.18), scale=(0.48, 0.42, 0.14), segments=10, ring_count=6))

    # Scenic bamboo spring spout (Kakehi) pouring a glowing turquoise water stream into the pool from the back rocks!
    parts.extend([
        gcw.add_prim("cyl", "OnsenSpoutPost", bamboo, loc=(0.0, 2.75, 1.15), radius=0.14, depth=1.85, vertices=12),
        gcw.add_prim("cyl", "OnsenSpoutPipe", bamboo, loc=(0.0, 2.15, 1.55), rot_deg=(76, 0, 0), radius=0.11, depth=1.45, vertices=12),
        # Glowing water pour arc cascading down into the pool ripple!
        ch.build_loft_tube("OnsenWaterPour", foam, [
            Vector((0.0, 1.50, 1.38)),
            Vector((0.0, 1.56, 1.05)),
            Vector((0.0, 1.62, 0.72)),
            Vector((0.0, 1.65, 0.44)),
        ], [0.065, 0.058, 0.064, 0.088], n_seg=10),
        # Cozy Hinoki cedar wooden bath bench + wooden bucket (Oke) with brass hoops + folded white towel beside the entrance!
        gcw.add_prim("cube", "OnsenBenchTop", hinoki, loc=(2.45, -2.10, 0.52), rot_deg=(0, 0, 38), scale=(1.35, 0.54, 0.10)),
        gcw.add_prim("cube", "OnsenBenchLegL", hinoki, loc=(2.05, -2.40, 0.26), rot_deg=(0, 0, 38), scale=(0.14, 0.46, 0.46)),
        gcw.add_prim("cube", "OnsenBenchLegR", hinoki, loc=(2.85, -1.80, 0.26), rot_deg=(0, 0, 38), scale=(0.14, 0.46, 0.46)),
        gcw.add_prim("cyl", "OnsenPail", hinoki, loc=(2.25, -2.25, 0.72), radius=0.22, depth=0.30, vertices=16),
        gcw.add_prim("torus", "OnsenPailHoop", brass, loc=(2.25, -2.25, 0.76), major_radius=0.225, minor_radius=0.014, major_segments=18, minor_segments=6),
        gcw.add_prim("sphere", "OnsenBenchTowel", towel, loc=(2.74, -1.88, 0.64), rot_deg=(0, 0, 38), scale=(0.24, 0.18, 0.075), segments=14, ring_count=8),
    ])

    # 7 Sunny Golden Yuzu Citrus Fruits bobbing happily on the hot-spring mineral water!
    yuzu_spots = [
        (-1.25, -0.65), (-0.55, 0.85), (0.95, 0.55),
        (1.45, -0.45), (-0.25, -1.35), (0.65, -0.95), (-1.65, 0.45),
    ]
    for yi, (yx, yy) in enumerate(yuzu_spots):
        parts.append(gcw.add_prim("sphere", f"OnsenFloatYuzu_{yi}", yuzu, loc=(yx, yy, 0.48), scale=(0.145, 0.145, 0.125), segments=14, ring_count=10))
        parts.append(gcw.add_prim("sphere", f"OnsenFloatLeaf_{yi}", leaf, loc=(yx + 0.07, yy, 0.58), rot_deg=(12, -22, yi * 45), scale=(0.075, 0.036, 0.016), segments=10, ring_count=6))

    gcw.export_static_glb(parts, "ghibli_onsen_hot_spring.glb", "GhibliOnsenHotSpring_AO", 1024, 0.65, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_spirit_wolf_princess_female()
        build_howl_starlight_wizard_male()
        print("[ROUND38] Re-exported Round 38 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_calcifer_lantern_pack()
        print("[ROUND38] Re-exported Round 38 Calcifer pack cleanly!")
        return
    if "--props-only" not in sys.argv:
        build_spirit_wolf_princess_female()
        build_howl_starlight_wizard_male()
    build_calcifer_lantern_pack()
    build_chicken_calcifer_flame()
    build_ghibli_onsen_hot_spring()
    print("[ROUND38] Exported all 5 Howl, Spirit Wolf Princess, Calcifer & Yuzu Onsen Studio Ghibli models cleanly!")


if __name__ == "__main__":
    main()
