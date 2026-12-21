# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 44 Studio Ghibli Ponyo Sea-Bubble & Coastal Boathouse Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/PonyoBubbleMage.glb       — 17th Female Outfit: Coral-red puffed Ponyo smock dress, crisp white bloomers & sailor collar, bubbly coral-orange bob & sea-pearl clip + 21 HeroRig anims
  2. assets/models/heroes_male/SosukeHarborCaptain.glb     — 16th Male Outfit: Sunlit harbor cream-yellow sailor jacket, navy shorts, sea-teal scarf, golden whistle charm & neat dark bob + 21 HeroRig anims
  3. assets/models/custom/acc_back_goldfish_bubble_pack.glb — 24th Back Accessory: Glowing translucent sea-bubble orb backpack with cute coral goldfish & floating turquoise pearl bubbles
  4. assets/models/custom/acc_head_harbor_sailor_cap.glb   — 24th Headgear: Crisp white-and-navy Ghibli harbor sailor cap with golden anchor badge, coral ribbon & trailing white streamers
  5. assets/models/custom/chicken_hat_hermit_crab.glb      — 39th Chicken Hat: Spiraled coral-pink conch shell with adorable peeking hermit crab & sea-pearl bubble
  6. assets/models/custom/chicken_hat_rubber_ducky.glb     — 40th Chicken Hat (40 HATS MILESTONE!): Sunny yellow harbor rubber ducky floating atop a frothy aquamarine wave crown
  7. assets/models/custom/ghibli_coastal_boathouse.glb     — Coastal Landmark: Cozy Miyazaki cliffside timber boathouse & sea pier with terracotta roof, hanging brass lantern & moored dinghy
  8. assets/models/custom/ghibli_tidal_treasure_chest.glb  — Tidal Drift Event Prop: Floating sea-drift treasure chest on coral buoy ring with golden seaweed straps & glowing sea-pearl core!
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
    print(f"[ROUND44] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_ponyo_bubble_mage_female():
    """1. heroes_female/PonyoBubbleMage.glb — Ponyo coral-red puffed sea-bubble dress, crisp white sailor collar & bloomers, bubbly coral-orange bob & aquamarine sea-pearl clip."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Ponyo coastal storybook palette: joyful coral-vermilion dress, crisp white seafoam collar/bloomers, aqua sea-ribbon sash, bright tangerine-coral hair & pearl gem!
    roster._set_mat_color(mats["primary"], (0.95, 0.30, 0.28), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.97, 0.94), roughness=0.60, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.24, 0.78, 0.88), roughness=0.46, metallic=0.06)
    roster._set_mat_color(mats["leather"], (0.76, 0.24, 0.22), roughness=0.52, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.86, 0.36, 0.16), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.64, 0.26, 0.12), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.36, 0.96, 1.0), roughness=0.12, metallic=0.18)

    head_obj = ch.build_cute_head_and_face(mats)

    # Adorable bouncy Ponyo coral-orange bob with playful upturned bubble tips!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.18, scale_y=1.02)]
    hair_parts.extend(roster._build_bangs(mats, "curved", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"PonyoBobFlip_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.03, HEAD_Z + 0.08),
                (sgn * 0.246, -0.02, HEAD_Z - 0.05),
                (sgn * 0.268, 0.01, HEAD_Z - 0.14),
                (sgn * 0.292, 0.02, HEAD_Z - 0.15),
            ],
            [0.058, 0.072, 0.062, 0.032], n_seg=12, aspect_y=0.84,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Cute sea-aqua bubble headband + glowing aquamarine pearl shell clip!
    tiara_obj = ch.build_loft_tube("HeroTiara", mats["cape"], [
        (math.sin(a) * 0.246, -math.cos(a) * 0.230, HEAD_Z + 0.132)
        for a in [math.radians(-122 + 244 * i / 18.0) for i in range(19)]
    ], [0.022] * 19, n_seg=10, aspect_y=0.65)
    gem_parts = [
        ch.add_prim("sphere", "PonyoPearlMid", mats["gem"], loc=(0.0, -0.242, HEAD_Z + 0.142), radius=0.044, segments=14, ring_count=8),
        ch.add_prim("sphere", "PonyoPearlL", mats["primary_light"], loc=(-0.058, -0.232, HEAD_Z + 0.136), radius=0.026, segments=10, ring_count=6),
        ch.add_prim("sphere", "PonyoPearlR", mats["primary_light"], loc=(0.058, -0.232, HEAD_Z + 0.136), radius=0.026, segments=10, ring_count=6),
    ]
    gem_obj = ch.join_parts(gem_parts, "TiaraGem")

    # Puffed coral-red Ponyo A-line sea-bubble dress, scalloped white lace collar, turquoise bow & scalloped bubble hem!
    t_mesh = [
        ch.build_lathe_shell("PonyoNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("PonyoDress", mats["primary"], [
            (0.118, 1.095),
            (0.186, 1.030),
            (0.205, 0.915),
            (0.230, 0.800),
            (0.292, 0.660),
            (0.352, 0.520),
            (0.368, 0.430),
            (0.350, 0.405),
        ], n_seg=34, scale_y=0.92),
        # Crisp white scalloped sailor collar & turquoise sea-bow at chest!
        ch.add_prim("torus", "PonyoWhiteCollar", mats["primary_light"], loc=(0.0, 0.0, 1.072), scale=(1.04, 0.96, 0.72), major_radius=0.145, minor_radius=0.032, major_segments=26, minor_segments=10),
        ch.add_prim("sphere", "PonyoBowKnot", mats["cape"], loc=(0.0, -0.175, 1.028), radius=0.034, segments=12, ring_count=8),
        ch.add_prim("sphere", "PonyoBowWingL", mats["cape"], loc=(-0.052, -0.172, 1.028), scale=(0.052, 0.022, 0.038), segments=12, ring_count=8),
        ch.add_prim("sphere", "PonyoBowWingR", mats["cape"], loc=(0.052, -0.172, 1.028), scale=(0.052, 0.022, 0.038), segments=12, ring_count=8),
        ch.add_prim("torus", "PonyoSeaHem", mats["primary_light"], loc=(0.0, 0.0, 0.422), scale=(1.0, 0.92, 0.78), major_radius=0.358, minor_radius=0.028, major_segments=32, minor_segments=10),
        # Floating bubble-pearl sash buttons along dress front
        ch.add_prim("sphere", "PonyoDot1", mats["primary_light"], loc=(0.0, -0.204, 0.905), radius=0.024, segments=10, ring_count=6),
        ch.add_prim("sphere", "PonyoDot2", mats["gem"], loc=(0.0, -0.232, 0.805), radius=0.026, segments=10, ring_count=6),
    ]
    # Cute white bubble pearls ringing dress hem!
    for bi in range(12):
        ang = (bi / 12.0) * math.tau
        t_mesh.append(ch.add_prim("sphere", f"PonyoHemPearl_{bi}", mats["cape"] if bi % 2 == 0 else mats["primary_light"], loc=(math.cos(ang) * 0.355, math.sin(ang) * 0.326, 0.422), radius=0.026, segments=8, ring_count=6))
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.42, top_w=0.14, bot_w=0.25, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "leather", "primary_light")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "PonyoBubbleMage.glb", "Ghibli_PonyoBubbleMage_AO")


def build_sosuke_harbor_captain_male():
    """2. heroes_male/SosukeHarborCaptain.glb — Sunlit harbor yellow-cream captain jacket, deep navy sailor collar & shorts, coral scarf & golden harbor whistle!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Sosuke / Miyazaki Harbor Captain palette: warm sunny butter-yellow coat, crisp coastal navy collar/boots, coral-red lanyard scarf, espresso-dark neat hair & gold whistle!
    roster._set_mat_color(mats["primary"], (0.96, 0.80, 0.28), roughness=0.60, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.16, 0.28, 0.54), roughness=0.56, metallic=0.06)
    roster._set_mat_color(mats["cape"], (0.90, 0.28, 0.24), roughness=0.50, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.18, 0.26, 0.44), roughness=0.54, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.18, 0.14, 0.12), roughness=0.44, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.16, 0.12, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.34, 0.90, 0.62), roughness=0.18, metallic=0.22)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Tidy Sosuke coastal bowl-bob hair with cute side ear-tucks (back_drop=0.20!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.20, scale_y=0.98)]
    hair_parts.extend(roster._build_bangs(mats, "straight", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"SosukeSide_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.05, HEAD_Z + 0.06),
                (sgn * 0.222, -0.05, HEAD_Z - 0.07),
                (sgn * 0.198, -0.04, HEAD_Z - 0.15),
            ],
            [0.045, 0.046, 0.022], n_seg=10, aspect_y=0.74,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Crisp navy captain headband + brass anchor badge on forehead!
    tiara_obj = ch.build_loft_tube("HeroTiara", mats["primary_light"], [
        (math.sin(a) * 0.242, -math.cos(a) * 0.226, HEAD_Z + 0.130)
        for a in [math.radians(-118 + 236 * i / 16.0) for i in range(17)]
    ], [0.022] * 17, n_seg=8, aspect_y=0.60)
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, -0.238, HEAD_Z + 0.134), scale=(0.046, 0.020, 0.036), segments=12, ring_count=8)

    # Sunny yellow harbor rain-jacket, crisp navy sailor flap collar, brass toggle buttons, navy belt & tiny green Sosuke bucket charm on hip!
    t_mesh = [
        ch.build_lathe_shell("SosukeNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("SosukeJacket", mats["primary"], [
            (0.124, 1.095),
            (0.192, 1.035),
            (0.202, 0.915),
            (0.196, 0.805),
            (0.238, 0.680),
            (0.278, 0.540),
            (0.292, 0.450),
        ], n_seg=32, scale_y=0.89),
        # Navy sailor shawl collar + coral neck-tie knot & golden harbor whistle!
        ch.add_prim("torus", "SosukeCollar", mats["primary_light"], loc=(0.0, 0.0, 1.078), scale=(1.04, 0.94, 0.82), major_radius=0.140, minor_radius=0.034, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "SosukeSailorFlapBack", mats["primary_light"], loc=(0.0, 0.155, 0.995), rot_deg=(12, 0, 0), scale=(0.245, 0.032, 0.150)),
        ch.add_prim("sphere", "SosukeTieKnot", mats["cape"], loc=(0.0, -0.172, 1.040), radius=0.036, segments=12, ring_count=8),
        ch.add_prim("cyl", "SosukeWhistle", mats["bronze"], loc=(0.032, -0.192, 0.960), rot_deg=(15, 0, -25), radius=0.018, depth=0.068, vertices=12),
        # Navy utility belt + tiny iconic green Sosuke bucket charm on left hip!
        ch.build_lathe_shell("SosukeBelt", mats["primary_light"], [
            (0.194, 0.846), (0.206, 0.805), (0.202, 0.764),
        ], n_seg=28, scale_y=0.89),
        ch.add_prim("cube", "SosukeBuckle", mats["bronze"], loc=(0.0, -0.200, 0.805), scale=(0.060, 0.024, 0.050)),
        ch.add_prim("cone", "SosukeMiniBucket", mats["gem"], loc=(-0.215, -0.04, 0.755), rot_deg=(0, 12, 0), radius1=0.042, radius2=0.056, depth=0.088, vertices=14),
        ch.add_prim("torus", "SosukeHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.456), scale=(1.0, 0.89, 0.74), major_radius=0.290, minor_radius=0.020, major_segments=28, minor_segments=8),
    ]
    for bi, bz in enumerate([0.960, 0.890, 0.700]):
        t_mesh.append(ch.add_prim("cube", f"SosukeToggle_{bi}", mats["bronze"], loc=(0.0, -0.198 - (0.022 if bi == 2 else 0.0), bz), scale=(0.072, 0.022, 0.022)))
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.46, top_w=0.14, bot_w=0.22, y0=0.145, y1=0.245, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary_light", "leather", "primary")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "SosukeHarborCaptain.glb", "Ghibli_SosukeHarborCaptain_AO")


def build_goldfish_bubble_pack():
    """3. acc_back_goldfish_bubble_pack.glb — 24th Back Accessory! Magical Ghibli Sea-Bubble Aquarium Pack w/ cute coral Ponyo goldfish & sparkling pearl bubbles."""
    gcw.clear_scene()
    coral = gcw.gmat("FishPack_CoralGoldfish", (0.98, 0.34, 0.28), roughness=0.34, emission_srgb=(0.98, 0.36, 0.24), emission_strength=0.45)
    aqua = gcw.gmat("FishPack_AquaBubble", (0.42, 0.92, 1.0), roughness=0.12, emission_srgb=(0.28, 0.88, 1.0), emission_strength=1.15)
    brass = gcw.gmat("FishPack_BrassRing", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.84)
    strap = gcw.gmat("FishPack_NavyStrap", (0.18, 0.34, 0.56), roughness=0.56)
    pearl = gcw.gmat("FishPack_PearlWhite", (0.98, 0.99, 1.0), roughness=0.16, emission_srgb=(0.90, 0.98, 1.0), emission_strength=0.85)
    eye_dark = gcw.gmat("FishPack_FishEye", (0.10, 0.12, 0.18), roughness=0.20)
    sea_green = gcw.gmat("FishPack_KelpLeaf", (0.24, 0.78, 0.54), roughness=0.46)

    parts = [
        # Cozy navy harbor backplate flush at torso contact plane Y_bl=0.0 (NO giant torus hoops!)
        gcw.add_prim("cube", "FishPackBackPad", strap, loc=(0.0, 0.018, 0.025), scale=(0.17, 0.036, 0.17), bevel=0.014),
        gcw.add_prim("torus", "FishPackBrassFrame", brass, loc=(0.0, 0.194, 0.025), rot_deg=(90, 0, 0), major_radius=0.180, minor_radius=0.018, major_segments=28, minor_segments=10),
        gcw.add_prim("torus", "FishPackBrassEquator", brass, loc=(0.0, 0.194, 0.025), major_radius=0.178, minor_radius=0.014, major_segments=26, minor_segments=8),
        # Central glowing aquamarine water-sphere cushion flush against backplate (Y_min >= 0.0)
        gcw.add_prim("sphere", "FishPackAquaCore", aqua, loc=(0.0, 0.194, 0.025), radius=0.166, segments=22, ring_count=12),
        # Adorable plump coral Ponyo goldfish swimming happily right on the outer crest of the water bubble (+Y = visible back!)
        gcw.add_prim("sphere", "FishPackFishBody", coral, loc=(0.0, 0.302, 0.045), scale=(0.118, 0.086, 0.082), segments=18, ring_count=10),
        gcw.add_prim("sphere", "FishPackFishBelly", pearl, loc=(0.0, 0.308, 0.006), scale=(0.084, 0.064, 0.038), segments=14, ring_count=8),
        gcw.add_prim("cone", "FishPackFishTailTop", coral, loc=(-0.142, 0.302, 0.078), rot_deg=(0, 72, 0), radius1=0.056, radius2=0.011, depth=0.115, vertices=12),
        gcw.add_prim("cone", "FishPackFishTailBot", coral, loc=(-0.142, 0.302, 0.012), rot_deg=(0, 108, 0), radius1=0.052, radius2=0.011, depth=0.110, vertices=12),
        gcw.add_prim("sphere", "FishPackFishEyeL", pearl, loc=(0.062, 0.352, 0.064), radius=0.026, segments=10, ring_count=6),
        gcw.add_prim("sphere", "FishPackFishPupilL", eye_dark, loc=(0.066, 0.372, 0.065), radius=0.014, segments=8, ring_count=6),
        gcw.add_prim("sphere", "FishPackFishEyeR", pearl, loc=(0.008, 0.366, 0.064), radius=0.026, segments=10, ring_count=6),
        gcw.add_prim("sphere", "FishPackFishPupilR", eye_dark, loc=(0.010, 0.386, 0.065), radius=0.014, segments=8, ring_count=6),
        # Cute sea-kelp ribbons & rising pearl bubbles orbiting the pack!
        gcw.add_prim("cube", "FishPackKelpL", sea_green, loc=(-0.195, 0.212, -0.055), rot_deg=(8, -18, 22), scale=(0.058, 0.022, 0.195)),
        gcw.add_prim("cube", "FishPackKelpR", sea_green, loc=(0.195, 0.212, -0.055), rot_deg=(8, 18, -22), scale=(0.058, 0.022, 0.195)),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.122 -> 0.100 at scale=0.82, adjusted for pos_y=+0.005)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"FishPackCStrap_{sgn}", strap, [
            (sgn * 0.122, 0.020, 0.072),
            (sgn * 0.122, -0.030, 0.105),
            (sgn * 0.122, -0.072, 0.082),
            (sgn * 0.122, -0.096, 0.052),
        ], [0.016, 0.016, 0.016, 0.013], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"FishPackStud_{sgn}", brass, loc=(sgn * 0.122, 0.024, 0.072), radius=0.018, segments=10, ring_count=6))
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("sphere", f"FishPackOrbBig_{sgn}", aqua, loc=(sgn * 0.275, 0.218, 0.138), radius=0.064, segments=16, ring_count=10),
            gcw.add_prim("sphere", f"FishPackOrbMid_{sgn}", pearl, loc=(sgn * 0.360, 0.236, 0.220), radius=0.044, segments=14, ring_count=8),
            gcw.add_prim("sphere", f"FishPackOrbLow_{sgn}", aqua, loc=(sgn * 0.245, 0.200, -0.098), radius=0.048, segments=14, ring_count=8),
        ])
    gcw.export_static_glb(parts, "acc_back_goldfish_bubble_pack.glb", "AccGoldfishBubblePack_AO", 512, 0.28, join_all=True)


def build_harbor_sailor_cap():
    """4. acc_head_harbor_sailor_cap.glb — 24th Headgear! Crisp white-and-navy Ghibli Harbor Sailor Cap w/ golden anchor emblem, coral ribbon & trailing streamers."""
    gcw.clear_scene()
    white = gcw.gmat("SailCap_CrispWhite", (0.98, 0.97, 0.93), roughness=0.52)
    navy = gcw.gmat("SailCap_HarborNavy", (0.14, 0.24, 0.48), roughness=0.50)
    coral = gcw.gmat("SailCap_CoralRibbon", (0.94, 0.30, 0.26), roughness=0.46)
    gold = gcw.gmat("SailCap_BrassAnchor", (0.96, 0.80, 0.30), roughness=0.24, metallic=0.86)
    gem = gcw.gmat("SailCap_AquaPearl", (0.36, 0.92, 1.0), roughness=0.14, emission_srgb=(0.30, 0.88, 1.0), emission_strength=1.15)

    # Calibrated snugly to Chibi HeadgearAttachment Z center (balanced proportions at sc=0.86 F / 0.90 M)
    parts = [
        # Classic cozy round sailor cap band & softly flared white crown dome!
        gcw.add_prim("cyl", "SailCapBand", navy, loc=(0.0, 0.008, 0.024), radius=0.228, depth=0.078, vertices=26),
        gcw.add_prim("torus", "SailCapCoralPiping", coral, loc=(0.0, 0.008, 0.064), major_radius=0.232, minor_radius=0.016, major_segments=26, minor_segments=8),
        gcw.add_prim("cone", "SailCapFlare", white, loc=(0.0, 0.008, 0.114), radius1=0.226, radius2=0.274, depth=0.105, vertices=26),
        gcw.add_prim("sphere", "SailCapCrown", white, loc=(0.0, 0.008, 0.164), scale=(0.272, 0.270, 0.052), segments=24, ring_count=10),
        gcw.add_prim("torus", "SailCapTopRim", navy, loc=(0.0, 0.008, 0.170), major_radius=0.268, minor_radius=0.014, major_segments=26, minor_segments=8),
        gcw.add_prim("sphere", "SailCapTopPom", coral, loc=(0.0, 0.008, 0.220), radius=0.032, segments=12, ring_count=8),
        # Gleaming golden anchor emblem & sea-pearl medallion facing -Y (front)!
        gcw.add_prim("sphere", "SailCapPearl", gem, loc=(0.0, -0.236, 0.040), scale=(0.038, 0.020, 0.038), segments=12, ring_count=8),
        gcw.add_prim("cube", "SailCapAnchorV", gold, loc=(0.0, -0.248, 0.040), scale=(0.016, 0.015, 0.082)),
        gcw.add_prim("cube", "SailCapAnchorH", gold, loc=(0.0, -0.248, 0.058), scale=(0.060, 0.015, 0.016)),
        gcw.add_prim("torus", "SailCapAnchorArc", gold, loc=(0.0, -0.244, 0.020), rot_deg=(90, 0, 0), major_radius=0.038, minor_radius=0.011, major_segments=16, minor_segments=8),
        # Cute pair of fluttering white-and-navy sailor ribbons trailing down back (+Y)!
        ch.build_loft_tube("SailCapStreamerL", navy, [
            Vector((-0.042, 0.224, 0.020)),
            Vector((-0.088, 0.300, -0.032)),
            Vector((-0.132, 0.345, -0.098)),
        ], [0.028, 0.034, 0.014], n_seg=10),
        ch.build_loft_tube("SailCapStreamerR", white, [
            Vector((0.042, 0.224, 0.020)),
            Vector((0.088, 0.296, -0.028)),
            Vector((0.128, 0.338, -0.092)),
        ], [0.028, 0.034, 0.014], n_seg=10),
    ]
    gcw.export_static_glb(parts, "acc_head_harbor_sailor_cap.glb", "AccHarborSailorCap_AO", 512, 0.24, join_all=True)


def build_chicken_hermit_crab():
    """5. chicken_hat_hermit_crab.glb — 39th Chicken Hat! Spiraled pastel-coral conch shell w/ adorable peeking hermit crab & sea-pearl bubble!"""
    gcw.clear_scene()
    shell_pink = gcw.gmat("ChCrab_ShellPink", (0.98, 0.72, 0.68), roughness=0.46)
    shell_cream = gcw.gmat("ChCrab_ShellCream", (0.99, 0.94, 0.86), roughness=0.48)
    crab_red = gcw.gmat("ChCrab_CrabCoral", (0.95, 0.32, 0.24), roughness=0.38)
    eye_white = gcw.gmat("ChCrab_EyeWhite", (0.99, 0.99, 1.0), roughness=0.18)
    eye_dark = gcw.gmat("ChCrab_EyePupil", (0.08, 0.10, 0.14), roughness=0.14)
    bubble = gcw.gmat("ChCrab_SeaBubble", (0.40, 0.94, 1.0), roughness=0.12, emission_srgb=(0.30, 0.90, 1.0), emission_strength=1.25)
    cz = 0.990

    parts = [
        # Nested spiraled conch shell curling up stylishly on the chick's crown!
        gcw.add_prim("sphere", "ChCrabShellBase", shell_pink, loc=(0.0, 0.04, cz + 0.175), scale=(0.285, 0.310, 0.215), segments=22, ring_count=12),
        gcw.add_prim("torus", "ChCrabShellRidge1", shell_cream, loc=(0.0, 0.06, cz + 0.245), rot_deg=(24, 0, 0), major_radius=0.205, minor_radius=0.056, major_segments=22, minor_segments=10),
        gcw.add_prim("torus", "ChCrabShellRidge2", shell_pink, loc=(0.0, 0.12, cz + 0.335), rot_deg=(32, 0, 0), major_radius=0.135, minor_radius=0.046, major_segments=18, minor_segments=10),
        gcw.add_prim("cone", "ChCrabShellTip", shell_cream, loc=(0.0, 0.19, cz + 0.420), rot_deg=(38, 0, 0), radius1=0.095, radius2=0.015, depth=0.155, vertices=16),
        # Cute peeking coral hermit crab face & two cheerful raised pincers facing -Y!
        gcw.add_prim("sphere", "ChCrabHead", crab_red, loc=(0.0, -0.205, cz + 0.145), scale=(0.145, 0.115, 0.105), segments=16, ring_count=10),
        gcw.add_prim("sphere", "ChCrabBubblePearl", bubble, loc=(0.215, -0.08, cz + 0.305), radius=0.066, segments=14, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("cyl", f"ChCrabEyeStalk_{sgn}", crab_red, loc=(sgn * 0.062, -0.265, cz + 0.228), rot_deg=(-18, sgn * 12, 0), radius=0.018, depth=0.075, vertices=10),
            gcw.add_prim("sphere", f"ChCrabEye_{sgn}", eye_white, loc=(sgn * 0.068, -0.285, cz + 0.268), radius=0.036, segments=12, ring_count=8),
            gcw.add_prim("sphere", f"ChCrabPupil_{sgn}", eye_dark, loc=(sgn * 0.068, -0.316, cz + 0.268), radius=0.018, segments=10, ring_count=6),
            gcw.add_prim("sphere", f"ChCrabClaw_{sgn}", crab_red, loc=(sgn * 0.185, -0.235, cz + 0.135), rot_deg=(0, 0, sgn * -22), scale=(0.078, 0.068, 0.056), segments=14, ring_count=8),
        ])
    gcw.export_static_glb(parts, "chicken_hat_hermit_crab.glb", "ChickenHatHermitCrab_AO", 512, 0.24, join_all=True)


def build_chicken_rubber_ducky():
    """6. chicken_hat_rubber_ducky.glb — 40th Chicken Hat (40 HATS MILESTONE!) Sunny yellow Ghibli bathhouse/harbor rubber ducky riding an aquamarine wave crown!"""
    gcw.clear_scene()
    yellow = gcw.gmat("ChDuck_SunnyYellow", (1.0, 0.84, 0.16), roughness=0.34)
    beak = gcw.gmat("ChDuck_OrangeBeak", (0.98, 0.46, 0.14), roughness=0.38)
    wave = gcw.gmat("ChDuck_AquaWave", (0.28, 0.84, 0.98), roughness=0.20, emission_srgb=(0.24, 0.80, 0.98), emission_strength=0.75)
    foam = gcw.gmat("ChDuck_FoamPearl", (0.98, 0.99, 1.0), roughness=0.24)
    eye_dark = gcw.gmat("ChDuck_EyeDark", (0.08, 0.10, 0.14), roughness=0.14)
    cz = 0.990

    parts = [
        # Sparkling aquamarine wave-ring cushion + frothy pearl bubbles!
        gcw.add_prim("torus", "ChDuckWaveRing", wave, loc=(0.0, 0.0, cz + 0.085), major_radius=0.275, minor_radius=0.062, major_segments=26, minor_segments=10),
        # Plump, joyful sunny-yellow rubber ducky perched cozily atop the wave ring facing -Y!
        gcw.add_prim("sphere", "ChDuckBody", yellow, loc=(0.0, 0.02, cz + 0.195), scale=(0.215, 0.245, 0.155), segments=20, ring_count=12),
        gcw.add_prim("cone", "ChDuckTail", yellow, loc=(0.0, 0.235, cz + 0.245), rot_deg=(48, 0, 0), radius1=0.082, radius2=0.018, depth=0.120, vertices=14),
        gcw.add_prim("sphere", "ChDuckHead", yellow, loc=(0.0, -0.105, cz + 0.365), radius=0.142, segments=20, ring_count=12),
        gcw.add_prim("sphere", "ChDuckHeadTuft", yellow, loc=(0.0, -0.095, cz + 0.515), scale=(0.036, 0.056, 0.048), segments=10, ring_count=6),
        gcw.add_prim("sphere", "ChDuckBeak", beak, loc=(0.0, -0.248, cz + 0.345), scale=(0.072, 0.062, 0.034), segments=14, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("sphere", f"ChDuckWing_{sgn}", yellow, loc=(sgn * 0.205, 0.02, cz + 0.205), rot_deg=(0, 0, sgn * 14), scale=(0.052, 0.135, 0.085), segments=14, ring_count=8),
            gcw.add_prim("sphere", f"ChDuckEye_{sgn}", eye_dark, loc=(sgn * 0.066, -0.218, cz + 0.398), radius=0.026, segments=10, ring_count=6),
            gcw.add_prim("sphere", f"ChDuckEyeShine_{sgn}", foam, loc=(sgn * 0.074, -0.240, cz + 0.408), radius=0.010, segments=8, ring_count=6),
        ])
    for fi in range(8):
        ang = (fi / 8.0) * math.tau
        parts.append(gcw.add_prim("sphere", f"ChDuckFoam_{fi}", foam, loc=(math.cos(ang) * 0.285, math.sin(ang) * 0.285, cz + 0.125), radius=0.042, segments=10, ring_count=6))
    gcw.export_static_glb(parts, "chicken_hat_rubber_ducky.glb", "ChickenHatRubberDucky_AO", 512, 0.24, join_all=True)


def _make_gable_prism(mat, half_w=2.18, y0=-1.54, y1=2.04, z_base=3.68, z_peak=5.06):
    import bmesh
    mesh = bpy.data.meshes.new("BoatHGablePrismMesh")
    obj = bpy.data.objects.new("BoatHGablePrism", mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    v0 = bm.verts.new((-half_w, y0, z_base))
    v1 = bm.verts.new((half_w, y0, z_base))
    v2 = bm.verts.new((0.0, y0, z_peak))
    v3 = bm.verts.new((-half_w, y1, z_base))
    v4 = bm.verts.new((half_w, y1, z_base))
    v5 = bm.verts.new((0.0, y1, z_peak))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v2, v5, v3, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_coastal_boathouse():
    """7. ghibli_coastal_boathouse.glb — Cozy Studio Ghibli cliffside timber Boathouse & wooden sea-pier w/ terracotta roof, turquoise shutters, moored rowboat & golden harbor bell!"""
    gcw.clear_scene()
    timber = gcw.gmat("BoatH_WarmTimber", (0.48, 0.31, 0.18), roughness=0.72)
    plank = gcw.gmat("BoatH_PierPlank", (0.62, 0.44, 0.26), roughness=0.76)
    plaster = gcw.gmat("BoatH_CreamPlaster", (0.97, 0.93, 0.84), roughness=0.68)
    roof = gcw.gmat("BoatH_TerracottaRoof", (0.82, 0.34, 0.24), roughness=0.58)
    teal = gcw.gmat("BoatH_SeaShutters", (0.20, 0.56, 0.58), roughness=0.52)
    brass = gcw.gmat("BoatH_BrassBell", (0.96, 0.78, 0.28), roughness=0.26, metallic=0.84)
    glow = gcw.gmat("BoatH_LanternGlow", (1.0, 0.90, 0.52), roughness=0.14, emission_srgb=(1.0, 0.84, 0.36), emission_strength=2.5)
    buoy = gcw.gmat("BoatH_CoralBuoy", (0.94, 0.28, 0.24), roughness=0.44)

    parts = [
        # Elevated timber pier deck + 6 sturdy wooden pilings extending down into coastal seabed!
        gcw.add_prim("cube", "BoatHPierDeck", plank, loc=(0.0, -1.65, 0.32), scale=(5.80, 6.20, 0.28)),
        gcw.add_prim("cube", "BoatHPierWalkway", plank, loc=(0.0, -5.20, 0.26), scale=(2.30, 2.20, 0.24)),
        # Cozy two-tone Miyazaki boathouse cottage sitting over pier!
        gcw.add_prim("cube", "BoatHLowerTimber", timber, loc=(0.0, 0.25, 1.35), scale=(4.60, 3.80, 1.85)),
        gcw.add_prim("cube", "BoatHUpperPlaster", plaster, loc=(0.0, 0.25, 2.95), scale=(4.40, 3.60, 1.55)),
        # Crisp gabled terracotta tile roof overhanging pier (two pitched slopes + ridge cap)
        gcw.add_prim("cube", "BoatHRoofSlopeL", roof, loc=(-1.35, 0.25, 4.35), rot_deg=(0, -32, 0), scale=(3.20, 4.45, 0.24)),
        gcw.add_prim("cube", "BoatHRoofSlopeR", roof, loc=(1.35, 0.25, 4.35), rot_deg=(0, 32, 0), scale=(3.20, 4.45, 0.24)),
        gcw.add_prim("cube", "BoatHRoofRidge", timber, loc=(0.0, 0.25, 5.18), scale=(0.38, 4.65, 0.26)),
        # Sealed clean triangular gable prism fitting exact roof slope under eaves (zero protrusion!)
        _make_gable_prism(plaster, half_w=2.18, y0=-1.54, y1=2.04, z_base=3.68, z_peak=5.06),
        # Warm glowing arched boat-bay door, turquoise shutters & upper porthole window!
        gcw.add_prim("cube", "BoatHDoorGlow", glow, loc=(0.0, -1.66, 1.38), scale=(1.85, 0.14, 1.95)),
        gcw.add_prim("cube", "BoatHDoorFrameL", teal, loc=(-1.04, -1.68, 1.38), scale=(0.24, 0.20, 2.05)),
        gcw.add_prim("cube", "BoatHDoorFrameR", teal, loc=(1.04, -1.68, 1.38), scale=(0.24, 0.20, 2.05)),
        gcw.add_prim("torus", "BoatHPortholeRim", brass, loc=(0.0, -1.56, 3.05), rot_deg=(90, 0, 0), major_radius=0.48, minor_radius=0.08, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "BoatHPortholeGlass", glow, loc=(0.0, -1.55, 3.05), scale=(0.42, 0.08, 0.42), segments=16, ring_count=8),
        # Charming bronze Harbor Bell Post & glowing pier lantern at pier front (-Y)!
        gcw.add_prim("cyl", "BoatHBellPost", timber, loc=(2.25, -4.35, 1.75), radius=0.14, depth=3.10, vertices=12),
        gcw.add_prim("cube", "BoatHBellArm", timber, loc=(1.78, -4.35, 3.12), scale=(1.05, 0.14, 0.14)),
        gcw.add_prim("cone", "BoatHHarborBell", brass, loc=(1.42, -4.35, 2.75), radius1=0.28, radius2=0.10, depth=0.42, vertices=18),
        gcw.add_prim("sphere", "BoatHLanternOrb", glow, loc=(2.25, -4.35, 3.55), radius=0.26, segments=14, ring_count=10),
        gcw.add_prim("cone", "BoatHLanternCap", teal, loc=(2.25, -4.35, 3.88), radius1=0.34, radius2=0.06, depth=0.24, vertices=12),
        # Cute coral life-preserver ring hanging on front wall + moored little wooden skiff on left side!
        gcw.add_prim("torus", "BoatHLifeRing", buoy, loc=(-1.62, -1.70, 1.75), rot_deg=(90, 0, 0), major_radius=0.34, minor_radius=0.09, major_segments=20, minor_segments=10),
        gcw.add_prim("sphere", "BoatHSkiffHull", teal, loc=(-3.55, -3.15, 0.12), rot_deg=(0, 0, 14), scale=(0.72, 1.65, 0.36), segments=18, ring_count=10),
        gcw.add_prim("cube", "BoatHSkiffBench", plank, loc=(-3.55, -3.15, 0.32), rot_deg=(0, 0, 14), scale=(1.15, 0.34, 0.08)),
    ]
    for px in (-2.55, 0.0, 2.55):
        for py in (-4.45, -1.65, 1.25):
            parts.append(gcw.add_prim("cyl", f"BoatHPiling_{px}_{py}", timber, loc=(px, py, -1.15), radius=0.19, depth=3.15, vertices=10))
    gcw.export_static_glb(parts, "ghibli_coastal_boathouse.glb", "GhibliCoastalBoathouse_AO", 1024, 0.65, join_all=True)


def build_tidal_treasure_chest():
    """8. ghibli_tidal_treasure_chest.glb — Floating Ghibli Sea-Drift Treasure Chest on a coral-white life buoy ring w/ glowing aquamarine sea-pearl & golden clasps!"""
    gcw.clear_scene()
    wood = gcw.gmat("TidalCh_OakWood", (0.50, 0.30, 0.16), roughness=0.62)
    gold = gcw.gmat("TidalCh_BrassGold", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.86)
    coral = gcw.gmat("TidalCh_CoralBuoy", (0.95, 0.32, 0.26), roughness=0.44)
    cream = gcw.gmat("TidalCh_BuoyStripe", (0.98, 0.96, 0.90), roughness=0.50)
    pearl = gcw.gmat("TidalCh_SeaPearlGlow", (0.36, 0.96, 1.0), roughness=0.10, emission_srgb=(0.28, 0.94, 1.0), emission_strength=3.0)
    kelp = gcw.gmat("TidalCh_Seaweed", (0.20, 0.72, 0.48), roughness=0.52)

    parts = [
        # Buoyant coral-and-cream coastal rescue ring floating cleanly on the tide!
        gcw.add_prim("torus", "TidalBuoyRing", coral, loc=(0.0, 0.0, 0.22), major_radius=0.92, minor_radius=0.22, major_segments=28, minor_segments=12),
        gcw.add_prim("cube", "TidalBuoyDeck", wood, loc=(0.0, 0.0, 0.26), scale=(1.22, 1.05, 0.14)),
        # Plump Ghibli storybook timber treasure chest with vaulted lid & gleaming golden corner bands!
        gcw.add_prim("cube", "TidalChestBase", wood, loc=(0.0, 0.0, 0.68), scale=(1.18, 0.78, 0.68)),
        gcw.add_prim("cyl", "TidalChestLid", wood, loc=(0.0, 0.0, 1.02), rot_deg=(0, 90, 0), scale=(0.42, 0.39, 1.0), radius=1.0, depth=1.20, vertices=20),
        # Golden trim straps & front sea-anchor lock clasp
        gcw.add_prim("cube", "TidalBandL", gold, loc=(-0.44, 0.0, 0.84), scale=(0.12, 0.84, 0.98)),
        gcw.add_prim("cube", "TidalBandR", gold, loc=(0.44, 0.0, 0.84), scale=(0.12, 0.84, 0.98)),
        gcw.add_prim("cube", "TidalRimMid", gold, loc=(0.0, 0.0, 1.00), scale=(1.24, 0.84, 0.10)),
        gcw.add_prim("cube", "TidalLockPlate", gold, loc=(0.0, -0.43, 0.94), scale=(0.26, 0.08, 0.28)),
        # Magical radiant aquamarine Sea-Pearl Orb hovering gently above the chest crown!
        gcw.add_prim("sphere", "TidalPearlOrb", pearl, loc=(0.0, 0.0, 1.68), radius=0.24, segments=18, ring_count=10),
        gcw.add_prim("torus", "TidalPearlHalo", gold, loc=(0.0, 0.0, 1.68), rot_deg=(65, 22, 0), major_radius=0.36, minor_radius=0.032, major_segments=22, minor_segments=8),
        # Decorative sea-kelp ribbons draped along buoy edge
        gcw.add_prim("cube", "TidalKelp1", kelp, loc=(-0.62, -0.52, 0.38), rot_deg=(12, 0, 38), scale=(0.42, 0.12, 0.06)),
        gcw.add_prim("cube", "TidalKelp2", kelp, loc=(0.58, 0.48, 0.38), rot_deg=(-12, 0, -34), scale=(0.44, 0.12, 0.06)),
    ]
    for si in range(4):
        ang = (si / 4.0) * math.tau + 0.4
        parts.append(gcw.add_prim("torus", f"TidalBuoyStripe_{si}", cream, loc=(math.cos(ang) * 0.92, math.sin(ang) * 0.92, 0.22), rot_deg=(0, 90, math.degrees(ang)), major_radius=0.23, minor_radius=0.045, major_segments=16, minor_segments=8))
    gcw.export_static_glb(parts, "ghibli_tidal_treasure_chest.glb", "GhibliTidalTreasureChest_AO", 512, 0.38, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_ponyo_bubble_mage_female()
        build_sosuke_harbor_captain_male()
        print("[ROUND44] Re-exported Round 44 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_goldfish_bubble_pack()
        build_harbor_sailor_cap()
        print("[ROUND44] Re-exported Round 44 hero accessories cleanly!")
        return
    if "--boathouse-only" in sys.argv:
        build_coastal_boathouse()
        print("[ROUND44] PASS 2 COASTAL BOATHOUSE RE-EXPORTED CLEANLY!")
        return
    build_ponyo_bubble_mage_female()
    build_sosuke_harbor_captain_male()
    build_goldfish_bubble_pack()
    build_harbor_sailor_cap()
    build_chicken_hermit_crab()
    build_chicken_rubber_ducky()
    build_coastal_boathouse()
    build_tidal_treasure_chest()
    print("[ROUND44] ALL 8 STUDIO GHIBLI PONYO SEA-BUBBLE & COASTAL BOATHOUSE ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
