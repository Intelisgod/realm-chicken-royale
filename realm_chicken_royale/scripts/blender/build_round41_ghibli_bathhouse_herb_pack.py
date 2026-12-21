# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 41 Studio Ghibli Bathhouse, Herb Conservatory & Spirit Enchantment Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/ChihiroBathhouse.glb       — Chihiro/Sen coral bathhouse tunic, white tasuki sash, striped obi, high ponytail & 21 HeroRig anims
  2. assets/models/heroes_male/HakuRiverGuardian.glb        — Haku snow-white haori, jade-teal hakama, violet obi, straight bob, river-orb crest & 21 HeroRig anims
  3. assets/models/custom/acc_back_totoro_umbrella_pack.glb — 21st Back Accessory! Rainy-day indigo bamboo umbrella, leaf-wrapped acorn satchel & glowing raindrop charm
  4. assets/models/custom/acc_head_haku_dragon_circlet.glb  — 21st Headgear! Celadon-jade river-dragon circlet with twin pearl mini-antlers, turquoise orb & spirit ribbons
  5. assets/models/custom/chicken_hat_noface_mask.glb       — 33rd Chicken Hat! Cozy midnight hood with miniature smiling No-Face ivory mask & glowing golden bathhouse token
  6. assets/models/custom/chicken_hat_origami_bird.glb      — 34th Chicken Hat! Jade ribbon headband crowned by a swirling trio of glowing white paper-spirit origami birds
  7. assets/models/custom/ghibli_herb_greenhouse.glb        — Witch's Botanical Herb Greenhouse landmark (arched cream timber, glowing mint glass cupola, herb pots & alembic)
  8. assets/models/custom/ghibli_scroll_shrine_desk.glb     — Lacquered Spirit Scroll Calligraphy Lectern with open glowing parchment scroll, brush rack & floating ofuda slips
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
    print(f"[ROUND41] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_chihiro_bathhouse_female():
    """1. heroes_female/ChihiroBathhouse.glb — Spirited Away Sen/Chihiro coral bathhouse worker kimono, white tasuki cord & ponytail."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Spirited Away Sen palette: coral-salmon tunic, crisp ivory tasuki/collar, warm wine-rose obi, chestnut ponytail, purple hair tie!
    roster._set_mat_color(mats["primary"], (0.90, 0.42, 0.46), roughness=0.66, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.91), roughness=0.70, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.76, 0.24, 0.34), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.50, 0.32, 0.20), roughness=0.60, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.36, 0.22, 0.14), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.28, 0.16, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.64, 0.42, 0.88), roughness=0.26, metallic=0.12)

    head_obj = ch.build_cute_head_and_face(mats)

    # Smooth chestnut bob base (generous back_drop=0.185 so back of head is 100% covered in 3rd-person view!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.185, scale_y=0.97)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"ChihiroCheekLock_{sgn}", mats["hair"],
            [
                (sgn * 0.200, -0.05, HEAD_Z + 0.04),
                (sgn * 0.215, -0.08, HEAD_Z - 0.10),
                (sgn * 0.188, -0.07, HEAD_Z - 0.19),
            ],
            [0.040, 0.042, 0.018], n_seg=10, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic jaunty high chestnut ponytail tied with glossy violet hair elastic! (HeroBraids)
    pony_parts = [
        ch.add_prim("torus", "ChihiroHairBand", mats["gem"], loc=(0.0, 0.215, HEAD_Z + 0.115), rot_deg=(68, 0, 0), major_radius=0.058, minor_radius=0.020, major_segments=16, minor_segments=8),
        ch.build_loft_tube(
            "ChihiroPonytailMain", mats["hair"],
            [
                (0.0, 0.215, HEAD_Z + 0.120),
                (0.0, 0.305, HEAD_Z + 0.135),
                (0.0, 0.365, HEAD_Z + 0.045),
                (0.0, 0.375, HEAD_Z - 0.110),
                (0.0, 0.345, HEAD_Z - 0.235),
            ],
            [0.052, 0.088, 0.095, 0.070, 0.024], n_seg=14, aspect_y=0.90,
        ),
        ch.build_loft_tube(
            "ChihiroPonytailFlick", mats["hair"],
            [
                (0.0, 0.320, HEAD_Z + 0.085),
                (0.058, 0.355, HEAD_Z - 0.025),
                (0.045, 0.350, HEAD_Z - 0.155),
            ],
            [0.042, 0.048, 0.018], n_seg=10, aspect_y=0.80,
        ),
    ]
    braids_obj = ch.join_parts(pony_parts, "HeroBraids")

    # Subtle glossy purple hair-tie ribbon band & gold charm ("HeroTiara" + "TiaraGem")
    tiara_obj = ch.add_prim("torus", "HeroTiara", mats["gem"], loc=(0.0, 0.220, HEAD_Z + 0.118), rot_deg=(68, 0, 0), major_radius=0.062, minor_radius=0.015, major_segments=16, minor_segments=8)
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, 0.255, HEAD_Z + 0.145), radius=0.022, segments=10, ring_count=6)

    # Coral bathhouse worker kimono tunic + overlapping crisp ivory neckline + crossed white tasuki cords + striped obi sash!
    t_mesh = [
        ch.build_lathe_shell("ChihiroNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("ChihiroKimono", mats["primary"], [
            (0.118, 1.095),
            (0.180, 1.035),
            (0.190, 0.920),
            (0.175, 0.815),
            (0.228, 0.690),
            (0.292, 0.545),
            (0.320, 0.435),
            (0.315, 0.410),
        ], n_seg=32, scale_y=0.90),
        # Overlapping ivory kimono Y-collar
        ch.build_loft_tube("ChihiroCollarL", mats["primary_light"], [
            (-0.105, -0.02, 1.095), (-0.065, -0.145, 1.045), (0.028, -0.178, 0.945),
        ], [0.028, 0.030, 0.024], n_seg=10),
        ch.build_loft_tube("ChihiroCollarR", mats["primary_light"], [
            (0.105, -0.02, 1.095), (0.065, -0.145, 1.045), (-0.012, -0.175, 0.970),
        ], [0.028, 0.030, 0.024], n_seg=10),
        # Crisp white crossed tasuki sleeve-tying shoulder sashes!
        ch.build_loft_tube("ChihiroTasukiA", mats["primary_light"], [
            (-0.148, -0.055, 1.055), (-0.045, -0.175, 0.945), (0.140, -0.105, 0.840),
        ], [0.022, 0.022, 0.020], n_seg=8),
        ch.build_loft_tube("ChihiroTasukiB", mats["primary_light"], [
            (0.148, -0.055, 1.055), (0.045, -0.175, 0.945), (-0.140, -0.105, 0.840),
        ], [0.022, 0.022, 0.020], n_seg=8),
        # Wide traditional crimson-and-ivory bathhouse obi waist wrap + front knot
        ch.build_lathe_shell("ChihiroObi", mats["cape"], [
            (0.186, 0.860), (0.194, 0.815), (0.192, 0.768),
        ], n_seg=28, scale_y=0.90),
        ch.add_prim("torus", "ChihiroObiCord", mats["primary_light"], loc=(0.0, 0.0, 0.815), scale=(1.0, 0.90, 1.0), major_radius=0.195, minor_radius=0.014, major_segments=26, minor_segments=8),
        ch.add_prim("torus", "ChihiroHemBand", mats["primary_light"], loc=(0.0, 0.0, 0.425), scale=(1.0, 0.90, 0.72), major_radius=0.318, minor_radius=0.020, major_segments=32, minor_segments=8),
        # Cute bathhouse gold wooden tag ("fuda") clipped to waist obi!
        ch.add_prim("cube", "ChihiroBathTag", mats["bronze"], loc=(0.145, -0.155, 0.765), rot_deg=(8, 0, -28), scale=(0.044, 0.014, 0.072)),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Soft back obi butterfly bow & trailing sash ribbons!
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=0.86, length=0.34, top_w=0.12, bot_w=0.16, y0=0.165, y1=0.245, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary_light", "skin", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "cape", "leather")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "ChihiroBathhouse.glb", "Ghibli_ChihiroBathhouse_AO")


def build_haku_river_guardian_male():
    """2. heroes_male/HakuRiverGuardian.glb — Haku snow-white haori robe, jade-teal hakama, violet sash & sleek straight Ghibli bob."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Iconic Haku River Guardian palette: crisp snow-white tunic, deep jade-teal hakama, violet-indigo sash, dark pine-teal straight bob!
    roster._set_mat_color(mats["primary"], (0.96, 0.98, 0.98), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.20, 0.68, 0.62), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["cape"], (0.44, 0.30, 0.68), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.22, 0.36, 0.38), roughness=0.62, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.12, 0.22, 0.22), roughness=0.44, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.10, 0.18, 0.18), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.28, 0.96, 0.88), roughness=0.14, metallic=0.12)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Iconic sleek straight Haku chin-length dark-teal bob with serene parted front bangs!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.22, scale_y=0.96)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"HakuBobSide_{sgn}", mats["hair"],
            [
                (sgn * 0.208, -0.04, HEAD_Z + 0.08),
                (sgn * 0.232, -0.05, HEAD_Z - 0.08),
                (sgn * 0.210, -0.04, HEAD_Z - 0.23),
            ],
            [0.056, 0.062, 0.026], n_seg=12, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Serene jade river-spirit brow ribbon & glowing aquamarine pearl ("HeroTiara" + "TiaraGem")
    tiara_obj = ch.build_loft_tube("HeroTiara", mats["primary_light"], [
        (math.sin(a) * 0.240, -math.cos(a) * 0.222, HEAD_Z + 0.135)
        for a in [math.radians(-110 + 220 * i / 16.0) for i in range(17)]
    ], [0.015] * 17, n_seg=8, aspect_y=0.55)
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.236, HEAD_Z + 0.140), scale=(0.026, 0.016, 0.032), segments=12, ring_count=8)

    # Snow-white flared river-spirit tunic, jade kimono under-collar, wide violet obi sash & flowing pleated teal hakama skirt!
    t_mesh = [
        ch.build_lathe_shell("HakuNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("HakuHaori", mats["primary"], [
            (0.122, 1.095),
            (0.188, 1.035),
            (0.198, 0.915),
            (0.186, 0.805),
            (0.226, 0.690),
            (0.258, 0.560),
        ], n_seg=30, scale_y=0.88),
        # Lower flared jade-teal hakama wrap hem
        ch.build_lathe_shell("HakuHakamaSkirt", mats["primary_light"], [
            (0.215, 0.725),
            (0.268, 0.575),
            (0.298, 0.430),
        ], n_seg=30, scale_y=0.88),
        # Jade-teal kimono inner collar crossing cleanly across chest
        ch.build_loft_tube("HakuCollarL", mats["primary_light"], [
            (-0.112, -0.02, 1.095), (-0.068, -0.150, 1.040), (0.032, -0.185, 0.930),
        ], [0.030, 0.032, 0.026], n_seg=10),
        ch.build_loft_tube("HakuCollarR", mats["primary_light"], [
            (0.112, -0.02, 1.095), (0.068, -0.150, 1.040), (-0.015, -0.182, 0.955),
        ], [0.030, 0.032, 0.026], n_seg=10),
        # Violet-indigo spirit obi sash + golden dragon-pearl clasp!
        ch.build_lathe_shell("HakuVioletObi", mats["cape"], [
            (0.192, 0.855), (0.204, 0.800), (0.208, 0.745),
        ], n_seg=28, scale_y=0.88),
        ch.add_prim("torus", "HakuObiGoldCord", mats["bronze"], loc=(0.0, 0.0, 0.795), scale=(1.0, 0.89, 1.0), major_radius=0.205, minor_radius=0.014, major_segments=26, minor_segments=8),
        ch.add_prim("sphere", "HakuRiverOrbClasp", mats["gem"], loc=(0.0, -0.196, 0.795), scale=(0.034, 0.020, 0.034), segments=14, ring_count=8),
        # Flowing violet obi ribbon tails contoured seamlessly down the hakama skirt!
        ch.build_contoured_cloth_panel(
            "HakuSashTailA", mats["cape"],
            [(0.208, 0.755), (0.222, 0.700), (0.262, 0.590), (0.284, 0.505)],
            ang_start_deg=-22.0, ang_end_deg=-8.0, scale_y=0.88,
            r_inner_pad=-0.003, thickness=0.014, n_arc=6,
        ),
        ch.build_contoured_cloth_panel(
            "HakuSashTailB", mats["cape"],
            [(0.208, 0.755), (0.222, 0.700), (0.258, 0.600), (0.276, 0.530)],
            ang_start_deg=6.0, ang_end_deg=18.0, scale_y=0.88,
            r_inner_pad=-0.003, thickness=0.014, n_arc=6,
        ),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.52, top_w=0.14, bot_w=0.22, y0=0.140, y1=0.260, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary_light", "primary", "leather")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HakuRiverGuardian.glb", "Ghibli_HakuRiverGuardian_AO")


def build_totoro_umbrella_pack():
    """3. acc_back_totoro_umbrella_pack.glb — 21st Back Accessory! Rainy-day indigo Totoro umbrella, leaf-wrapped acorn bento & glowing raindrop charm."""
    gcw.clear_scene()
    indigo = gcw.gmat("TotoroUmb_IndigoCloth", (0.16, 0.24, 0.42), roughness=0.62)
    bamboo = gcw.gmat("TotoroUmb_Bamboo", (0.76, 0.56, 0.26), roughness=0.58)
    leaf = gcw.gmat("TotoroUmb_LeafGreen", (0.28, 0.66, 0.34), roughness=0.62)
    twine = gcw.gmat("TotoroUmb_TwineCream", (0.94, 0.88, 0.72), roughness=0.78)
    acorn = gcw.gmat("TotoroUmb_AcornBrown", (0.48, 0.30, 0.16), roughness=0.64)
    drop = gcw.gmat("TotoroUmb_RaindropGlow", (0.52, 0.94, 1.0), roughness=0.12, emission_srgb=(0.44, 0.90, 1.0), emission_strength=2.2)

    parts = [
        # Cozy woven back harness hub flush at torso contact plane Y_bl=0.0
        gcw.add_prim("cube", "TotoroHarnessHub", acorn, loc=(0.0, 0.018, 0.0), scale=(0.15, 0.036, 0.12), bevel=0.010),
        # Diagonal rolled classic midnight-indigo rainy bus-stop umbrella flush against harness!
        ch.build_loft_tube("TotoroUmbrellaBody", indigo, [
            Vector((-0.31, 0.105, -0.30)),
            Vector((-0.13, 0.088, -0.12)),
            Vector((0.06, 0.078, 0.06)),
            Vector((0.24, 0.090, 0.24)),
        ], [0.017, 0.068, 0.074, 0.052], n_seg=14),
        # Golden bamboo umbrella shaft & iconic curved J-handle peeking over upper-right shoulder!
        ch.build_loft_tube("TotoroUmbrellaHandle", bamboo, [
            Vector((0.22, 0.090, 0.22)),
            Vector((0.35, 0.102, 0.34)),
            Vector((0.41, 0.115, 0.39)),
            Vector((0.45, 0.122, 0.35)),
            Vector((0.42, 0.122, 0.30)),
        ], [0.020, 0.020, 0.022, 0.022, 0.019], n_seg=10),
        # Ferrule metal tip at bottom-left + cream twine wrap bands!
        gcw.add_prim("cone", "TotoroUmbTip", bamboo, loc=(-0.35, 0.112, -0.34), rot_deg=(0, -135, 0), radius1=0.022, radius2=0.008, depth=0.11, vertices=10),
        gcw.add_prim("torus", "TotoroUmbTieA", twine, loc=(0.02, 0.082, 0.02), rot_deg=(0, 45, 0), major_radius=0.076, minor_radius=0.013, major_segments=16, minor_segments=8),
        gcw.add_prim("torus", "TotoroUmbTieB", leaf, loc=(-0.11, 0.092, -0.10), rot_deg=(0, 45, 0), major_radius=0.072, minor_radius=0.013, major_segments=16, minor_segments=8),
        # Cute lotus-leaf wrapped acorn bundle satchel nestled cleanly at lower center-right back (Y_min >= 0.0)!
        gcw.add_prim("sphere", "TotoroLeafBundle", leaf, loc=(0.13, 0.115, -0.11), scale=(0.125, 0.085, 0.115), segments=18, ring_count=12),
        gcw.add_prim("torus", "TotoroBundleTwineV", twine, loc=(0.13, 0.115, -0.11), rot_deg=(0, 90, 0), major_radius=0.118, minor_radius=0.013, major_segments=18, minor_segments=6),
        gcw.add_prim("torus", "TotoroBundleTwineH", twine, loc=(0.13, 0.115, -0.11), rot_deg=(90, 0, 0), major_radius=0.118, minor_radius=0.013, major_segments=18, minor_segments=6),
        gcw.add_prim("sphere", "TotoroAcornCharm", acorn, loc=(0.22, 0.135, -0.20), scale=(0.040, 0.040, 0.048), segments=12, ring_count=8),
        gcw.add_prim("sphere", "TotoroAcornCap", bamboo, loc=(0.22, 0.135, -0.165), scale=(0.045, 0.045, 0.022), segments=12, ring_count=8),
        # Luminous aqua raindrop spirit charm dangling from umbrella handle!
        gcw.add_prim("cyl", "TotoroDropCord", twine, loc=(0.42, 0.122, 0.24), radius=0.008, depth=0.10, vertices=8),
        gcw.add_prim("cone", "TotoroDropTop", drop, loc=(0.42, 0.122, 0.17), radius1=0.040, radius2=0.006, depth=0.070, vertices=14),
        gcw.add_prim("sphere", "TotoroDropBot", drop, loc=(0.42, 0.122, 0.138), radius=0.040, segments=14, ring_count=10),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.108, adjusted for pos_y=+0.015)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"TotoroCStrap_{sgn}", acorn, [
            (sgn * 0.108, 0.018, 0.055),
            (sgn * 0.108, -0.030, 0.088),
            (sgn * 0.108, -0.072, 0.068),
            (sgn * 0.108, -0.096, 0.042),
        ], [0.014, 0.014, 0.014, 0.012], n_seg=8, aspect_y=0.45))
    gcw.export_static_glb(parts, "acc_back_totoro_umbrella_pack.glb", "AccTotoroUmbrella_AO", 512, 0.26, join_all=True)


def build_haku_dragon_circlet():
    """4. acc_head_haku_dragon_circlet.glb — 21st Headgear! Celadon-jade river-dragon circlet with twin pearl mini-antlers & turquoise river orb."""
    gcw.clear_scene()
    jade = gcw.gmat("HakuCirc_Jade", (0.24, 0.78, 0.68), roughness=0.34, metallic=0.18)
    gold = gcw.gmat("HakuCirc_Gold", (0.96, 0.80, 0.30), roughness=0.26, metallic=0.84)
    pearl = gcw.gmat("HakuCirc_PearlAntler", (0.96, 0.98, 0.96), roughness=0.26, emission_srgb=(0.80, 0.98, 0.94), emission_strength=0.45)
    orb = gcw.gmat("HakuCirc_RiverOrb", (0.28, 0.96, 0.92), roughness=0.10, emission_srgb=(0.24, 0.94, 0.90), emission_strength=2.6)
    ribbon = gcw.gmat("HakuCirc_RibbonTeal", (0.22, 0.64, 0.72), roughness=0.52)

    parts = [
        # Graceful jade-and-gold sculpted crescent circlet hugging brow snugly at sc=0.90 F / 0.94 M
        ch.build_loft_tube("HakuCircBand", gold, [
            (math.sin(a) * 0.222, -math.cos(a) * 0.206, 0.036 + math.cos(a) * 0.022)
            for a in [math.radians(-130 + 260 * i / 20.0) for i in range(21)]
        ], [0.017] * 21, n_seg=10, aspect_y=0.65),
        # Center jade crescent medallion & glowing turquoise river-dragon pearl!
        gcw.add_prim("sphere", "HakuCircCrest", jade, loc=(0.0, -0.220, 0.088), scale=(0.064, 0.022, 0.068), segments=14, ring_count=10),
        gcw.add_prim("sphere", "HakuCircOrb", orb, loc=(0.0, -0.236, 0.090), scale=(0.036, 0.024, 0.044), segments=14, ring_count=10),
    ]
    # Twin graceful sweeping pearl-ivory mini dragon antlers + jade ear-frond feathers + trailing spirit ribbons!
    for sgn in (-1.0, 1.0):
        parts.extend([
            ch.build_loft_tube(f"HakuAntlerMain_{sgn}", pearl, [
                (sgn * 0.122, -0.158, 0.078),
                (sgn * 0.188, -0.130, 0.165),
                (sgn * 0.218, -0.065, 0.258),
                (sgn * 0.198, 0.010, 0.322),
            ], [0.024, 0.020, 0.016, 0.008], n_seg=10),
            ch.build_loft_tube(f"HakuAntlerTine_{sgn}", pearl, [
                (sgn * 0.188, -0.130, 0.165),
                (sgn * 0.244, -0.148, 0.212),
                (sgn * 0.262, -0.130, 0.250),
            ], [0.015, 0.011, 0.006], n_seg=8),
            gcw.add_prim("sphere", f"HakuJadePlume_{sgn}", jade, loc=(sgn * 0.205, -0.058, 0.068), rot_deg=(12, sgn * -24, sgn * 18), scale=(0.030, 0.072, 0.024), segments=10, ring_count=6),
            ch.build_loft_tube(f"HakuBackRibbon_{sgn}", ribbon, [
                (sgn * 0.150, 0.132, 0.032),
                (sgn * 0.188, 0.215, -0.060),
                (sgn * 0.160, 0.252, -0.172),
            ], [0.026, 0.032, 0.011], n_seg=8, aspect_y=0.35),
        ])
    gcw.export_static_glb(parts, "acc_head_haku_dragon_circlet.glb", "AccHakuDragonCirclet_AO", 512, 0.24, join_all=True)


def build_chicken_noface_mask():
    """5. chicken_hat_noface_mask.glb — 33rd Chicken Hat! Plush midnight cowl, cute miniature smiling No-Face mask & golden bathhouse token."""
    gcw.clear_scene()
    cowl = gcw.gmat("NoFaceHat_MidnightCowl", (0.14, 0.14, 0.20), roughness=0.72)
    mask_iv = gcw.gmat("NoFaceHat_MaskIvory", (0.98, 0.96, 0.93), roughness=0.36)
    violet = gcw.gmat("NoFaceHat_VioletStripe", (0.56, 0.36, 0.78), roughness=0.46)
    ink = gcw.gmat("NoFaceHat_InkDark", (0.08, 0.08, 0.12), roughness=0.22)
    gold = gcw.gmat("NoFaceHat_GoldToken", (1.0, 0.80, 0.24), roughness=0.22, metallic=0.82, emission_srgb=(1.0, 0.76, 0.20), emission_strength=0.95)
    cz = 0.990

    parts = [
        # Cozy midnight-charcoal velvet hood pillow sitting snugly over chicken comb
        gcw.add_prim("sphere", "NoFaceCowlDome", cowl, loc=(0.0, 0.015, cz + 0.135), scale=(0.305, 0.295, 0.165), segments=24, ring_count=14),
        gcw.add_prim("torus", "NoFaceCowlRim", violet, loc=(0.0, 0.015, cz + 0.052), major_radius=0.272, minor_radius=0.032, major_segments=26, minor_segments=10),
        # Cute miniature oval ivory No-Face spirit mask perched cheerfully facing forward (-Y)!
        gcw.add_prim("sphere", "NoFaceMaskPlate", mask_iv, loc=(0.0, -0.238, cz + 0.225), rot_deg=(-14, 0, 0), scale=(0.155, 0.055, 0.205), segments=22, ring_count=14),
        # Iconic twin lavender-violet vertical cheek marks above & below eyes
        gcw.add_prim("cube", "NoFaceMarkTL", violet, loc=(-0.068, -0.282, cz + 0.312), rot_deg=(-14, 0, 0), scale=(0.028, 0.016, 0.068)),
        gcw.add_prim("cube", "NoFaceMarkTR", violet, loc=(0.068, -0.282, cz + 0.312), rot_deg=(-14, 0, 0), scale=(0.028, 0.016, 0.068)),
        gcw.add_prim("cube", "NoFaceMarkBL", violet, loc=(-0.066, -0.292, cz + 0.178), rot_deg=(-14, 0, 0), scale=(0.026, 0.016, 0.064)),
        gcw.add_prim("cube", "NoFaceMarkBR", violet, loc=(0.066, -0.292, cz + 0.178), rot_deg=(-14, 0, 0), scale=(0.026, 0.016, 0.064)),
        # Gentle friendly dark eyes & cheerful soft smiling crescent!
        gcw.add_prim("sphere", "NoFaceEyeL", ink, loc=(-0.068, -0.294, cz + 0.246), scale=(0.024, 0.014, 0.014), segments=10, ring_count=6),
        gcw.add_prim("sphere", "NoFaceEyeR", ink, loc=(0.068, -0.294, cz + 0.246), scale=(0.024, 0.014, 0.014), segments=10, ring_count=6),
        gcw.add_prim("sphere", "NoFaceSmile", ink, loc=(0.0, -0.290, cz + 0.125), scale=(0.044, 0.014, 0.016), segments=10, ring_count=6),
        # Shimmering miniature golden bathhouse token held joyfully at the side!
        gcw.add_prim("cube", "NoFaceGoldToken", gold, loc=(0.245, -0.105, cz + 0.195), rot_deg=(0, 18, -24), scale=(0.078, 0.026, 0.125)),
        gcw.add_prim("sphere", "NoFaceGoldSpark", gold, loc=(0.245, -0.115, cz + 0.285), radius=0.028, segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "chicken_hat_noface_mask.glb", "ChickenHatNoFaceMask_AO", 512, 0.24, join_all=True)


def build_chicken_origami_bird():
    """6. chicken_hat_origami_bird.glb — 34th Chicken Hat! Jade spirit ribbon crowned by 3 swirling snow-white folded origami paper birds."""
    gcw.clear_scene()
    jade = gcw.gmat("OrigamiHat_JadeBand", (0.20, 0.74, 0.64), roughness=0.52)
    gold = gcw.gmat("OrigamiHat_GoldKnot", (0.96, 0.80, 0.28), roughness=0.28, metallic=0.80)
    paper = gcw.gmat("OrigamiHat_PaperWhite", (0.98, 0.99, 1.0), roughness=0.38, emission_srgb=(0.76, 0.96, 1.0), emission_strength=0.65)
    cz = 0.990

    parts = [
        # Cozy jade-silk twisted headband + front gold dragon-knot
        gcw.add_prim("sphere", "OrigamiCapBase", jade, loc=(0.0, 0.0, cz + 0.088), scale=(0.282, 0.275, 0.110), segments=22, ring_count=12),
        gcw.add_prim("torus", "OrigamiBandRim", gold, loc=(0.0, 0.0, cz + 0.055), major_radius=0.275, minor_radius=0.024, major_segments=26, minor_segments=8),
        gcw.add_prim("sphere", "OrigamiFrontKnot", gold, loc=(0.0, -0.268, cz + 0.088), scale=(0.052, 0.032, 0.044), segments=12, ring_count=8),
    ]
    # Trio of adorable folded Japanese paper-spirit origami birds (Shikigami) circling playfully overhead!
    bird_specs = [
        ((0.0, -0.02, cz + 0.34), (8, 0, 0), 1.08),
        ((-0.20, 0.08, cz + 0.25), (14, -18, 28), 0.84),
        ((0.20, 0.06, cz + 0.27), (12, 18, -26), 0.84),
    ]
    for bi, ((bx, by, bz), (rx, ry, rz), bsc) in enumerate(bird_specs):
        # Support shimmer thread anchoring smoothly to crown
        parts.append(gcw.add_prim("cyl", f"OrigamiStem_{bi}", gold, loc=(bx * 0.72, by * 0.72, (cz + 0.14 + bz) * 0.5), radius=0.008, depth=max(0.08, bz - (cz + 0.13)), vertices=8))
        # Crisp folded diamond paper torso + angled folded wings + pointed beak + split tail!
        parts.extend([
            gcw.add_prim("cone", f"OrigamiBodyF_{bi}", paper, loc=(bx, by - 0.065 * bsc, bz), rot_deg=(-90 + rx, ry, rz), radius1=0.052 * bsc, radius2=0.006 * bsc, depth=0.14 * bsc, vertices=4),
            gcw.add_prim("cone", f"OrigamiBodyB_{bi}", paper, loc=(bx, by + 0.065 * bsc, bz + 0.02 * bsc), rot_deg=(78 + rx, ry, rz), radius1=0.052 * bsc, radius2=0.008 * bsc, depth=0.15 * bsc, vertices=4),
            gcw.add_prim("cube", f"OrigamiWingL_{bi}", paper, loc=(bx - 0.095 * bsc, by, bz + 0.038 * bsc), rot_deg=(rx, -28 + ry, 14 + rz), scale=(0.155 * bsc, 0.105 * bsc, 0.014 * bsc)),
            gcw.add_prim("cube", f"OrigamiWingR_{bi}", paper, loc=(bx + 0.095 * bsc, by, bz + 0.038 * bsc), rot_deg=(rx, 28 + ry, -14 + rz), scale=(0.155 * bsc, 0.105 * bsc, 0.014 * bsc)),
        ])
    gcw.export_static_glb(parts, "chicken_hat_origami_bird.glb", "ChickenHatOrigamiBird_AO", 512, 0.24, join_all=True)


def build_herb_greenhouse():
    """7. ghibli_herb_greenhouse.glb — Witch's Botanical Herb Greenhouse landmark (creamy timber, glowing mint glass dome, herb pots & alembic!)."""
    gcw.clear_scene()
    stone = gcw.gmat("HerbGH_Stone", (0.58, 0.56, 0.50), roughness=0.86)
    brick = gcw.gmat("HerbGH_BrickWarm", (0.78, 0.56, 0.42), roughness=0.78)
    cream = gcw.gmat("HerbGH_CreamTimber", (0.95, 0.92, 0.84), roughness=0.66)
    sage = gcw.gmat("HerbGH_SageFrame", (0.28, 0.56, 0.44), roughness=0.62)
    glass = gcw.gmat("HerbGH_MintGlass", (0.34, 0.70, 0.64), roughness=0.20, metallic=0.08, emission_srgb=(0.28, 0.66, 0.58), emission_strength=0.12)
    copper = gcw.gmat("HerbGH_CopperGold", (0.88, 0.64, 0.28), roughness=0.30, metallic=0.78)
    terra = gcw.gmat("HerbGH_Terracotta", (0.76, 0.40, 0.26), roughness=0.76)
    foliage = gcw.gmat("HerbGH_HerbGreen", (0.28, 0.68, 0.34), roughness=0.62)
    lavender = gcw.gmat("HerbGH_Lavender", (0.72, 0.48, 0.94), roughness=0.46, emission_srgb=(0.68, 0.44, 0.92), emission_strength=0.55)
    chamomile = gcw.gmat("HerbGH_Chamomile", (1.0, 0.86, 0.34), roughness=0.42, emission_srgb=(1.0, 0.84, 0.28), emission_strength=0.65)
    elixir = gcw.gmat("HerbGH_ElixirGlow", (0.36, 0.98, 0.72), roughness=0.12, emission_srgb=(0.30, 0.98, 0.68), emission_strength=2.6)

    parts = [
        # Grounded stone garden terrace + cozy terracotta step entry facing -Y!
        gcw.add_prim("cube", "HerbGHFoundation", stone, loc=(0.0, 0.0, 0.20), scale=(6.2, 5.0, 0.40)),
        gcw.add_prim("cube", "HerbGHFrontStep", stone, loc=(0.0, -2.80, 0.14), scale=(2.3, 0.85, 0.28)),
        # Low warm stucco/brick perimeter conservatory garden walls (leaving wide front doorway open!)
        gcw.add_prim("cube", "HerbGHWallBack", brick, loc=(0.0, 2.25, 0.85), scale=(5.8, 0.28, 0.95)),
        gcw.add_prim("cube", "HerbGHWallL", brick, loc=(-2.82, 0.0, 0.85), scale=(0.28, 4.6, 0.95)),
        gcw.add_prim("cube", "HerbGHWallR", brick, loc=(2.82, 0.0, 0.85), scale=(0.28, 4.6, 0.95)),
        gcw.add_prim("cube", "HerbGHWallFL", brick, loc=(-1.98, -2.25, 0.85), scale=(1.95, 0.28, 0.95)),
        gcw.add_prim("cube", "HerbGHWallFR", brick, loc=(1.98, -2.25, 0.85), scale=(1.95, 0.28, 0.95)),
        # Glowing sunlit pale-mint conservatory glass panes (back + left + right + vaulted skylight dome!)
        gcw.add_prim("cube", "HerbGHGlassBack", glass, loc=(0.0, 2.24, 2.25), scale=(5.45, 0.12, 1.90)),
        gcw.add_prim("cube", "HerbGHGlassL", glass, loc=(-2.80, 0.0, 2.25), scale=(0.12, 4.35, 1.90)),
        gcw.add_prim("cube", "HerbGHGlassR", glass, loc=(2.80, 0.0, 2.25), scale=(0.12, 4.35, 1.90)),
        # Vaulted glass conservatory roof & storybook domed copper-rimmed cupola!
        gcw.add_prim("cyl", "HerbGHVaultGlass", glass, loc=(0.0, 0.0, 3.22), rot_deg=(0, 90, 0), radius=2.12, depth=5.60, vertices=18),
        gcw.add_prim("cyl", "HerbGHEaveL", sage, loc=(0.0, -2.18, 3.22), rot_deg=(0, 90, 0), radius=0.14, depth=6.0, vertices=12),
        gcw.add_prim("cyl", "HerbGHEaveR", sage, loc=(0.0, 2.18, 3.22), rot_deg=(0, 90, 0), radius=0.14, depth=6.0, vertices=12),
        # Central miniature Victorian/Ghibli glass cupola & golden weathervane finial at Z=5.35!
        gcw.add_prim("cyl", "HerbGHCupolaBase", cream, loc=(0.0, 0.0, 4.72), radius=0.92, depth=0.32, vertices=12),
        gcw.add_prim("sphere", "HerbGHCupolaDome", glass, loc=(0.0, 0.0, 5.05), scale=(0.86, 0.86, 0.56), segments=18, ring_count=10),
        gcw.add_prim("torus", "HerbGHCupolaRim", copper, loc=(0.0, 0.0, 4.86), major_radius=0.88, minor_radius=0.06, major_segments=20, minor_segments=8),
        gcw.add_prim("cone", "HerbGHFinial", copper, loc=(0.0, 0.0, 5.75), radius1=0.12, radius2=0.015, depth=0.55, vertices=12),
        # Arched timber entryway portico framing wide open front entrance (-Y) — upper 180-deg arch ONLY!
        gcw.add_prim("cyl", "HerbGHArchPostL", cream, loc=(-1.05, -2.26, 1.56), radius=0.13, depth=2.32, vertices=12),
        gcw.add_prim("cyl", "HerbGHArchPostR", cream, loc=(1.05, -2.26, 1.56), radius=0.13, depth=2.32, vertices=12),
        ch.build_loft_tube("HerbGHDoorArch", sage, [
            Vector((-math.cos(a) * 1.06, -2.26, 2.68 + math.sin(a) * 0.92))
            for a in [math.pi * i / 16.0 for i in range(17)]
        ], [0.115] * 17, n_seg=12),
        ch.build_loft_tube("HerbGHDoorArchTrim", copper, [
            Vector((-math.cos(a) * 1.15, -2.30, 2.68 + math.sin(a) * 1.00))
            for a in [math.pi * i / 16.0 for i in range(17)]
        ], [0.036] * 17, n_seg=10),
        # Cozy climbing botanical ivy garlands framing top of doorway arch!
        gcw.add_prim("sphere", "HerbGHIvyTopL", foliage, loc=(-0.78, -2.35, 3.32), scale=(0.34, 0.20, 0.24), segments=10, ring_count=6),
        gcw.add_prim("sphere", "HerbGHIvyTopC", foliage, loc=(0.0, -2.36, 3.64), scale=(0.44, 0.20, 0.22), segments=10, ring_count=6),
        gcw.add_prim("sphere", "HerbGHIvyTopR", foliage, loc=(0.78, -2.35, 3.32), scale=(0.34, 0.20, 0.24), segments=10, ring_count=6),
        gcw.add_prim("sphere", "HerbGHIvyBloomL", lavender, loc=(-0.55, -2.44, 3.46), radius=0.11, segments=8, ring_count=6),
        gcw.add_prim("sphere", "HerbGHIvyBloomR", chamomile, loc=(0.55, -2.44, 3.46), radius=0.11, segments=8, ring_count=6),
        # Sage-copper roof ridge beam & warm timber mullions for storybook contrast
        gcw.add_prim("cube", "HerbGHRidgeBeam", sage, loc=(0.0, 0.0, 5.28), scale=(5.85, 0.24, 0.22)),
        # Interior herbalist oak workbench + glowing bubbling botanical alembic flask!
        gcw.add_prim("cube", "HerbGHBenchTop", cream, loc=(0.0, 1.25, 1.22), scale=(2.35, 0.92, 0.14)),
        gcw.add_prim("cyl", "HerbGHBenchLegL", sage, loc=(-0.95, 1.25, 0.78), radius=0.09, depth=0.82, vertices=10),
        gcw.add_prim("cyl", "HerbGHBenchLegR", sage, loc=(0.95, 1.25, 0.78), radius=0.09, depth=0.82, vertices=10),
        gcw.add_prim("sphere", "HerbGHAlembicFlask", elixir, loc=(0.0, 1.25, 1.62), radius=0.28, segments=16, ring_count=10),
        gcw.add_prim("cyl", "HerbGHAlembicNeck", copper, loc=(0.0, 1.25, 1.98), radius=0.075, depth=0.34, vertices=12),
        gcw.add_prim("torus", "HerbGHAlembicStand", copper, loc=(0.0, 1.25, 1.40), major_radius=0.25, minor_radius=0.032, major_segments=16, minor_segments=8),
    ]

    # Cream timber ribs framing glass walls & arched vault roof
    for xi in (-2.78, -1.40, 0.0, 1.40, 2.78):
        parts.append(gcw.add_prim("torus", f"HerbGHRib_{xi}", cream, loc=(xi, 0.0, 3.22), rot_deg=(0, 90, 0), major_radius=2.16, minor_radius=0.075, major_segments=20, minor_segments=8))
    for px, py in [(-2.82, -2.25), (2.82, -2.25), (-2.82, 2.25), (2.82, 2.25), (-2.82, 0.0), (2.82, 0.0)]:
        parts.append(gcw.add_prim("cyl", f"HerbGHPost_{px}_{py}", cream, loc=(px, py, 1.82), radius=0.13, depth=2.84, vertices=10))

    # Lush terracotta botanical herb pots with blooming lavender & golden chamomile flanking entryway & interior!
    pot_specs = [
        (-1.62, -2.62, 0.56, lavender),
        (1.62, -2.62, 0.56, chamomile),
        (-2.15, 0.45, 0.62, chamomile),
        (2.15, 0.45, 0.62, lavender),
        (-2.15, -0.85, 0.62, lavender),
        (2.15, -0.85, 0.62, chamomile),
    ]
    for pi, (px, py, pz, fl_mat) in enumerate(pot_specs):
        parts.extend([
            gcw.add_prim("cone", f"HerbGHPot_{pi}", terra, loc=(px, py, pz), radius1=0.26, radius2=0.36, depth=0.48, vertices=14),
            gcw.add_prim("sphere", f"HerbGHBush_{pi}", foliage, loc=(px, py, pz + 0.36), scale=(0.44, 0.42, 0.34), segments=12, ring_count=8),
            gcw.add_prim("sphere", f"HerbGHBloomA_{pi}", fl_mat, loc=(px - 0.14, py - 0.10, pz + 0.62), radius=0.14, segments=10, ring_count=6),
            gcw.add_prim("sphere", f"HerbGHBloomB_{pi}", fl_mat, loc=(px + 0.14, py + 0.08, pz + 0.58), radius=0.13, segments=10, ring_count=6),
        ])
    # Hanging dried lavender & herb bundles swinging cleanly under the vaulted timber rafters!
    for hi, hx in enumerate((-1.45, -0.65, 0.65, 1.45)):
        parts.extend([
            gcw.add_prim("cyl", f"HerbGHHangCord_{hi}", copper, loc=(hx, -0.35, 3.65), radius=0.014, depth=0.55, vertices=6),
            gcw.add_prim("cone", f"HerbGHHangBundle_{hi}", lavender if hi % 2 == 0 else foliage, loc=(hx, -0.35, 3.22), rot_deg=(180, 0, 0), radius1=0.20, radius2=0.05, depth=0.52, vertices=10),
        ])

    gcw.export_static_glb(parts, "ghibli_herb_greenhouse.glb", "GhibliHerbGreenhouse_AO", 1024, 0.65, join_all=True)


def build_scroll_shrine_desk():
    """8. ghibli_scroll_shrine_desk.glb — Lacquered vermilion Spirit Scroll Calligraphy Desk with glowing unfurled scroll & floating ofuda!"""
    gcw.clear_scene()
    cedar = gcw.gmat("ScrollDesk_Cedar", (0.44, 0.24, 0.14), roughness=0.72)
    vermilion = gcw.gmat("ScrollDesk_Vermilion", (0.84, 0.22, 0.20), roughness=0.48)
    gold = gcw.gmat("ScrollDesk_Gold", (0.96, 0.78, 0.26), roughness=0.26, metallic=0.84)
    parchment = gcw.gmat("ScrollDesk_Parchment", (0.99, 0.94, 0.78), roughness=0.52, emission_srgb=(1.0, 0.90, 0.58), emission_strength=0.85)
    jade = gcw.gmat("ScrollDesk_Jade", (0.24, 0.78, 0.68), roughness=0.32)
    rune_glow = gcw.gmat("ScrollDesk_RuneGlow", (0.34, 0.96, 1.0), roughness=0.14, emission_srgb=(0.30, 0.94, 1.0), emission_strength=2.4)
    lantern = gcw.gmat("ScrollDesk_Lantern", (1.0, 0.84, 0.42), roughness=0.18, emission_srgb=(1.0, 0.78, 0.30), emission_strength=2.6)

    parts = [
        # Grounded stone-edged cedar shrine lectern base & twin upturned vermilion lacquer legs
        gcw.add_prim("cube", "ScrollDeskBase", cedar, loc=(0.0, 0.0, 0.10), scale=(1.55, 0.96, 0.20)),
        gcw.add_prim("cube", "ScrollDeskLegL", vermilion, loc=(-0.56, 0.0, 0.58), scale=(0.18, 0.62, 0.86)),
        gcw.add_prim("cube", "ScrollDeskLegR", vermilion, loc=(0.56, 0.0, 0.58), scale=(0.18, 0.62, 0.86)),
        gcw.add_prim("cube", "ScrollDeskBrace", cedar, loc=(0.0, 0.0, 0.45), scale=(1.05, 0.24, 0.14)),
        # Slanted lacquered calligraphy tabletop with brass corners
        gcw.add_prim("cube", "ScrollDeskTop", vermilion, loc=(0.0, 0.0, 1.04), rot_deg=(12, 0, 0), scale=(1.68, 0.98, 0.12)),
        gcw.add_prim("cyl", "ScrollDeskTrimF", gold, loc=(0.0, -0.48, 0.96), rot_deg=(0, 90, 0), radius=0.045, depth=1.70, vertices=10),
        # Unfurled glowing spirit enchantment scroll resting cleanly across tabletop!
        gcw.add_prim("cube", "ScrollParchmentSheet", parchment, loc=(0.0, -0.02, 1.12), rot_deg=(12, 0, 0), scale=(0.92, 0.62, 0.026)),
        gcw.add_prim("cyl", "ScrollRollerL", gold, loc=(-0.48, -0.02, 1.13), rot_deg=(102, 0, 0), radius=0.052, depth=0.72, vertices=12),
        gcw.add_prim("cyl", "ScrollRollerR", gold, loc=(0.48, -0.02, 1.13), rot_deg=(102, 0, 0), radius=0.052, depth=0.72, vertices=12),
        gcw.add_prim("sphere", "ScrollCenterSeal", rune_glow, loc=(0.0, -0.02, 1.16), scale=(0.14, 0.14, 0.032), segments=14, ring_count=8),
        # Jade inkstone & bamboo brush holder on right corner
        gcw.add_prim("cube", "ScrollInkstone", jade, loc=(0.64, 0.12, 1.16), rot_deg=(12, 0, 0), scale=(0.20, 0.24, 0.06)),
        gcw.add_prim("cyl", "ScrollBrush", cedar, loc=(0.64, 0.18, 1.32), rot_deg=(15, -20, 0), radius=0.018, depth=0.38, vertices=8),
        # Curved brass shrine lantern arm rising gracefully on left corner!
        ch.build_loft_tube("ScrollLanternArm", gold, [
            Vector((-0.66, 0.28, 1.10)),
            Vector((-0.72, 0.28, 1.68)),
            Vector((-0.52, 0.16, 1.90)),
        ], [0.032, 0.026, 0.020], n_seg=10),
        gcw.add_prim("sphere", "ScrollLanternGlobe", lantern, loc=(-0.50, 0.14, 1.66), scale=(0.14, 0.14, 0.17), segments=14, ring_count=10),
        gcw.add_prim("cyl", "ScrollLanternCap", vermilion, loc=(-0.50, 0.14, 1.82), radius=0.14, depth=0.05, vertices=12),
        # 3 hovering golden-parchment spirit ofuda talismans floating magically above the open scroll!
        gcw.add_prim("cube", "ScrollOfudaA", parchment, loc=(-0.22, 0.04, 1.56), rot_deg=(8, -14, 12), scale=(0.14, 0.018, 0.30)),
        gcw.add_prim("cube", "ScrollOfudaB", rune_glow, loc=(0.04, 0.08, 1.72), rot_deg=(-6, 10, -8), scale=(0.14, 0.018, 0.32)),
        gcw.add_prim("cube", "ScrollOfudaC", parchment, loc=(0.28, 0.02, 1.54), rot_deg=(10, 16, -14), scale=(0.14, 0.018, 0.28)),
    ]
    gcw.export_static_glb(parts, "ghibli_scroll_shrine_desk.glb", "GhibliScrollShrineDesk_AO", 512, 0.45, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_chihiro_bathhouse_female()
        build_haku_river_guardian_male()
        print("[ROUND41] Re-exported Round 41 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_totoro_umbrella_pack()
        build_haku_dragon_circlet()
        print("[ROUND41] Re-exported Round 41 hero accessories cleanly!")
        return
    build_chihiro_bathhouse_female()
    build_haku_river_guardian_male()
    build_totoro_umbrella_pack()
    build_haku_dragon_circlet()
    build_chicken_noface_mask()
    build_chicken_origami_bird()
    build_herb_greenhouse()
    build_scroll_shrine_desk()
    print("[ROUND41] Exported all 8 Round 41 Studio Ghibli Bathhouse, Herb Conservatory & Spirit Enchantment models cleanly!")


if __name__ == "__main__":
    main()
