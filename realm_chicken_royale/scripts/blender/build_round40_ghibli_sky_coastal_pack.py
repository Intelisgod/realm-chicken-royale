# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 40 Studio Ghibli Coastal & Sky Adventure Mega-Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/SophieHatmaker.glb         — Sophie meadow sage-green dress, cream apron, chestnut back braid, ribbon band & 21 HeroRig anims
  2. assets/models/heroes_male/PazuSkyEngineer.glb          — Pazu sky-engineer cream rolled-sleeve shirt, ochre vest, brass pouch belt, scarf & 21 HeroRig anims
  3. assets/models/custom/acc_back_kiki_broom_pack.glb      — 20th Back Accessory Milestone! Diagonal birch witch broom, red bow, glowing brass lantern & tiny cat charm
  4. assets/models/custom/acc_head_sunflower_bonnet.glb     — 20th Headgear Milestone! Woven wide-brim straw hat with crimson silk ribbon & blooming golden sunflowers
  5. assets/models/custom/chicken_hat_porco_goggles.glb     — Porco brass twin aviator goggles strapped atop Royal Chicken with fluttering crimson pilot scarf!
  6. assets/models/custom/chicken_hat_kodama_sprout.glb     — Smiling glowing ivory Kodama forest spirit perched on mossy sprout cushion atop Royal Chicken!
  7. assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb — Curved cedar wind-chime shrine gazebo with glass Furin chimes, pink Tanzaku strips & tea lantern
  8. assets/models/custom/ghibli_sky_airship_dock.glb       — Cozy wooden coastal mooring pier with tethered pastel-mint & cream mini sky-skiff balloon & bunting!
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
    print(f"[ROUND40] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_sophie_hatmaker_female():
    """1. heroes_female/SophieHatmaker.glb — Sophie-inspired sage-green hatmaker dress, linen apron, back braid & red ribbon."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Sophie meadow palette: sage-moss storybook dress, cream linen apron, crimson hat ribbon, warm chestnut braid!
    roster._set_mat_color(mats["primary"], (0.30, 0.56, 0.44), roughness=0.66, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.88), roughness=0.72, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.82, 0.24, 0.28), roughness=0.56, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.48, 0.30, 0.18), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["hair"], (0.44, 0.26, 0.16), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.36, 0.20, 0.12), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.98, 0.80, 0.26), roughness=0.22, metallic=0.35)

    head_obj = ch.build_cute_head_and_face(mats)

    # Soft center-parted chestnut Ghibli bob framing cheeks + long braided ponytail trailing neatly down the back!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.145, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"SophieSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.06, HEAD_Z + 0.04),
                (sgn * 0.225, -0.09, HEAD_Z - 0.11),
                (sgn * 0.195, -0.08, HEAD_Z - 0.22),
            ],
            [0.044, 0.046, 0.020], n_seg=10, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic single thick woven back braid tied with crimson ribbon bow! (HeroBraids skinned to Head/Neck cleanly)
    braid_parts = []
    for bi in range(7):
        t = bi / 6.0
        bz = HEAD_Z - 0.12 - t * 0.44
        by = 0.225 + t * 0.065
        r_b = 0.064 * (1.0 - t * 0.36)
        side_off = 0.018 if (bi % 2 == 0) else -0.018
        braid_parts.append(ch.add_prim(
            "sphere", f"SophieBraidSeg_{bi}", mats["hair"],
            loc=(side_off, by, bz), scale=(r_b, r_b * 0.86, r_b * 1.15), segments=12, ring_count=8
        ))
    # Crimson ribbon tie & fluffy tip tassel at bottom of Sophie's braid!
    braid_parts.extend([
        ch.add_prim("torus", "SophieBraidTie", mats["cape"], loc=(0.0, 0.285, HEAD_Z - 0.545), rot_deg=(80, 0, 0), major_radius=0.042, minor_radius=0.012, major_segments=14, minor_segments=6),
        ch.add_prim("sphere", "SophieBraidBowL", mats["cape"], loc=(-0.036, 0.298, HEAD_Z - 0.545), rot_deg=(0, 18, 22), scale=(0.032, 0.014, 0.022), segments=10, ring_count=6),
        ch.add_prim("sphere", "SophieBraidBowR", mats["cape"], loc=(0.036, 0.298, HEAD_Z - 0.545), rot_deg=(0, -18, -22), scale=(0.032, 0.014, 0.022), segments=10, ring_count=6),
        ch.add_prim("cone", "SophieBraidTip", mats["hair"], loc=(0.0, 0.292, HEAD_Z - 0.605), rot_deg=(175, 0, 0), radius1=0.032, radius2=0.008, depth=0.088, vertices=10),
    ])
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Dainty crimson silk ribbon headband + golden sunflower brooch ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("SophieBand", mats["cape"], [
            (math.sin(a) * 0.242, -math.cos(a) * 0.224, HEAD_Z + 0.145)
            for a in [math.radians(-115 + 230 * i / 18.0) for i in range(19)]
        ], [0.018] * 19, n_seg=8, aspect_y=0.58),
        ch.add_prim("sphere", "SophieHeadBowL", mats["cape"], loc=(-0.155, -0.145, HEAD_Z + 0.175), rot_deg=(0, -24, 30), scale=(0.045, 0.020, 0.028), segments=10, ring_count=6),
        ch.add_prim("sphere", "SophieHeadBowR", mats["cape"], loc=(-0.095, -0.195, HEAD_Z + 0.175), rot_deg=(0, 16, 15), scale=(0.045, 0.020, 0.028), segments=10, ring_count=6),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(-0.125, -0.176, HEAD_Z + 0.175), radius=0.020, segments=12, ring_count=8)

    # Sage-green storybook hatmaker dress, crisp scalloped cream Peter-Pan collar, linen pinafore apron & brass pocket watch!
    t_mesh = [
        ch.build_lathe_shell("SophieNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("SophieDress", mats["primary"], [
            (0.118, 1.095),
            (0.176, 1.035),
            (0.184, 0.925),
            (0.168, 0.820),
            (0.225, 0.695),
            (0.295, 0.545),
            (0.335, 0.415),
            (0.342, 0.390),
        ], n_seg=32, scale_y=0.90),
        # Dainty cream Peter-Pan scalloped collar & crimson bow tie at neckline
        ch.add_prim("torus", "SophieCollar", mats["primary_light"], loc=(0.0, -0.012, 1.072), scale=(1.0, 0.92, 0.65), major_radius=0.132, minor_radius=0.026, major_segments=24, minor_segments=10),
        ch.add_prim("sphere", "SophieNeckBowL", mats["cape"], loc=(-0.042, -0.150, 1.040), rot_deg=(0, 18, -14), scale=(0.038, 0.016, 0.024), segments=10, ring_count=6),
        ch.add_prim("sphere", "SophieNeckBowR", mats["cape"], loc=(0.042, -0.150, 1.040), rot_deg=(0, -18, 14), scale=(0.038, 0.016, 0.024), segments=10, ring_count=6),
        ch.add_prim("sphere", "SophieBrooch", mats["gem"], loc=(0.0, -0.158, 1.040), radius=0.018, segments=10, ring_count=6),
        # Cozy cream linen front apron contoured snugly along the flared skirt curve & hem lace trim!
        ch.build_contoured_cloth_panel(
            "SophieApronSkirt", mats["primary_light"],
            [
                (0.170, 0.815),
                (0.226, 0.695),
                (0.296, 0.545),
                (0.326, 0.445),
            ],
            ang_start_deg=-44.0, ang_end_deg=44.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.015, n_arc=16, hem_round_deg=11.0,
        ),
        ch.add_prim("torus", "SophieHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.400), scale=(1.0, 0.90, 0.70), major_radius=0.338, minor_radius=0.018, major_segments=32, minor_segments=8),
        # Caramel leather waist sash & golden hatmaker pocket brooch
        ch.add_prim("torus", "SophieWaistBelt", mats["leather"], loc=(0.0, 0.0, 0.818), scale=(1.0, 0.89, 1.0), major_radius=0.180, minor_radius=0.024, major_segments=26, minor_segments=10),
        ch.add_prim("sphere", "SophieBeltBuckle", mats["gem"], loc=(0.0, -0.172, 0.818), scale=(0.030, 0.016, 0.028), segments=12, ring_count=8),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.46, top_w=0.15, bot_w=0.22, y0=0.140, y1=0.250, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary_light", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "leather", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "SophieHatmaker.glb", "Ghibli_SophieHatmaker_AO")


def build_pazu_sky_engineer_male():
    """2. heroes_male/PazuSkyEngineer.glb — Laputa-inspired sky-engineer ochre vest, cream rolled shirt, brass belt & scarf."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Laputa Pazu sunny-sky palette: warm golden-ochre canvas vest, crisp cream mechanic shirt, cobalt trousers, terracotta scarf!
    roster._set_mat_color(mats["primary"], (0.86, 0.62, 0.22), roughness=0.68, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.88), roughness=0.72, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.24, 0.44, 0.76), roughness=0.66, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.42, 0.26, 0.14), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.26, 0.16, 0.11), roughness=0.48, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.22, 0.13, 0.09), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.24, 0.88, 1.0), roughness=0.14, metallic=0.16)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Energetic tousled Ghibli boy hair tufts (classic Miyazaki adventure hero silhouette!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.125, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for ti, (tx, ty, tz, rx, ry, rz) in enumerate([
        (-0.14, -0.15, HEAD_Z + 0.22, 18, -28, 12),
        (0.02, -0.13, HEAD_Z + 0.24, 14, 12, -8),
        (0.16, -0.11, HEAD_Z + 0.21, 16, 32, -16),
        (-0.08, 0.16, HEAD_Z + 0.20, -24, -18, 10),
        (0.11, 0.15, HEAD_Z + 0.19, -22, 22, -12),
    ]):
        hair_parts.append(ch.add_prim(
            "cone", f"PazuHairTuft_{ti}", mats["hair"],
            loc=(tx, ty, tz), rot=(math.radians(rx), math.radians(ry), math.radians(rz)),
            radius1=0.056, radius2=0.012, depth=0.115, vertices=10
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Brass airship-mechanic brow goggles resting comfortably on forehead! ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("PazuGoggleStrap", mats["leather"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.226, HEAD_Z + 0.148)
            for a in [math.radians(-165 + 330 * i / 20.0) for i in range(21)]
        ], [0.020] * 21, n_seg=8, aspect_y=0.58),
        ch.add_prim("torus", "PazuGoggleRimL", mats["bronze"], loc=(-0.086, -0.225, HEAD_Z + 0.148), rot_deg=(84, 0, 14), major_radius=0.052, minor_radius=0.014, major_segments=18, minor_segments=8),
        ch.add_prim("torus", "PazuGoggleRimR", mats["bronze"], loc=(0.086, -0.225, HEAD_Z + 0.148), rot_deg=(84, 0, -14), major_radius=0.052, minor_radius=0.014, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "PazuGoggleGlassL", mats["gem"], loc=(-0.086, -0.232, HEAD_Z + 0.148), scale=(0.044, 0.016, 0.044), segments=12, ring_count=8),
        ch.add_prim("sphere", "PazuGoggleGlassR", mats["gem"], loc=(0.086, -0.232, HEAD_Z + 0.148), scale=(0.044, 0.016, 0.044), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("cube", "TiaraGem", mats["bronze"], loc=(0.0, -0.235, HEAD_Z + 0.148), scale=(0.052, 0.018, 0.020))

    # Crisp cream sky-mechanic shirt + warm golden-ochre buttoned utility vest + cobalt aviator neckerchief + brass tool pouches!
    t_mesh = [
        ch.build_lathe_shell("PazuNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("PazuShirt", mats["primary_light"], [
            (0.120, 1.095),
            (0.186, 1.035),
            (0.194, 0.920),
            (0.180, 0.800),
            (0.196, 0.690),
            (0.202, 0.600),
        ], n_seg=28, scale_y=0.87),
        # Tailored golden-ochre sky-engineer open canvas vest contoured seamlessly around torso!
        ch.build_contoured_cloth_panel(
            "PazuVest", mats["primary"],
            [
                (0.170, 1.055),
                (0.187, 1.020),
                (0.195, 0.920),
                (0.181, 0.800),
                (0.193, 0.720),
            ],
            ang_start_deg=16.0, ang_end_deg=344.0, scale_y=0.87,
            r_inner_pad=-0.003, thickness=0.016, n_arc=26,
        ),
        # Brass vest buttons & glowing Laputa Volucite sky-stone charm nestled flush on vest lapel!
        ch.add_prim("sphere", "PazuBtn1", mats["bronze"], loc=(-0.074, -0.172, 0.965), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "PazuBtn2", mats["bronze"], loc=(-0.074, -0.172, 0.895), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "PazuBtn3", mats["bronze"], loc=(-0.070, -0.166, 0.825), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "PazuVoluciteCharm", mats["gem"], loc=(0.095, -0.164, 0.955), scale=(0.022, 0.014, 0.032), segments=12, ring_count=8),
        # Cobalt-blue aviator neckerchief knotted cleanly at collar
        ch.add_prim("torus", "PazuScarf", mats["cape"], loc=(0.0, -0.012, 1.072), scale=(1.0, 0.92, 0.82), major_radius=0.130, minor_radius=0.028, major_segments=22, minor_segments=10),
        ch.add_prim("cone", "PazuScarfTail", mats["cape"], loc=(0.0, -0.176, 0.990), rot=(math.radians(172), math.radians(-8), 0), radius1=0.048, radius2=0.014, depth=0.135, vertices=10),
        # Leather mechanic belt + brass buckle + side utility pouches!
        ch.add_prim("torus", "PazuBelt", mats["leather"], loc=(0.0, 0.0, 0.775), scale=(1.0, 0.88, 1.0), major_radius=0.196, minor_radius=0.024, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "PazuBuckle", mats["bronze"], loc=(0.0, -0.190, 0.775), scale=(0.050, 0.022, 0.044)),
        ch.add_prim("cube", "PazuPouchL", mats["leather"], loc=(-0.182, -0.055, 0.765), scale=(0.065, 0.088, 0.082)),
        ch.add_prim("cube", "PazuPouchR", mats["leather"], loc=(0.182, -0.055, 0.765), scale=(0.065, 0.088, 0.082)),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Short jaunty cobalt sky-scarf tail fluttering cleanly behind shoulders!
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.08, length=0.38, top_w=0.12, bot_w=0.17, y0=0.135, y1=0.225, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary_light", "skin", "leather", "leather", puff_shoulder=False, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "cape", "leather", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "PazuSkyEngineer.glb", "Ghibli_PazuSkyEngineer_AO")


def build_kiki_broom_pack():
    """3. acc_back_kiki_broom_pack.glb — 20th Back Accessory Milestone! Diagonal Kiki birch broom, crimson bow & glowing brass lantern."""
    gcw.clear_scene()
    wood = gcw.gmat("KikiBroom_BirchWood", (0.56, 0.36, 0.20), roughness=0.72)
    straw = gcw.gmat("KikiBroom_StrawBristle", (0.86, 0.70, 0.36), roughness=0.82)
    crimson = gcw.gmat("KikiBroom_RedRibbon", (0.88, 0.20, 0.24), roughness=0.52)
    brass = gcw.gmat("KikiBroom_Brass", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.84)
    glow = gcw.gmat("KikiBroom_LanternGlow", (1.0, 0.86, 0.42), roughness=0.16, emission_srgb=(1.0, 0.80, 0.32), emission_strength=2.6)
    cat_blk = gcw.gmat("KikiBroom_CatCharm", (0.12, 0.12, 0.16), roughness=0.55)

    # Diagonal broom running cleanly across hero back (+Y -> -Z in Godot) with flush backplate Y_bl=0.0 & shoulder C-straps!
    parts = [
        # Flush leather/crimson back harness hub at Y_bl=0.0
        gcw.add_prim("cube", "KikiStrapHub", crimson, loc=(0.0, 0.018, 0.0), scale=(0.14, 0.036, 0.12), bevel=0.010),
        gcw.add_prim("sphere", "KikiStrapGold", brass, loc=(0.0, 0.040, 0.0), radius=0.028, segments=12, ring_count=8),
        # Hand-carved slightly organic curved birch broomstick diagonal across upper back (flush behind hub)
        ch.build_loft_tube("KikiBroomShaft", wood, [
            Vector((-0.31, 0.105, -0.29)),
            Vector((-0.13, 0.080, -0.11)),
            Vector((0.06, 0.068, 0.06)),
            Vector((0.25, 0.082, 0.25)),
            Vector((0.40, 0.112, 0.39)),
        ], [0.026, 0.023, 0.022, 0.021, 0.019], n_seg=10),
        # Lush golden tied broom twigs fanning at bottom-left (-0.39, 0.12, -0.37) clear of skirt!
        gcw.add_prim("cone", "KikiBroomHeadCore", straw, loc=(-0.39, 0.120, -0.37), rot_deg=(0, -135, 0), radius1=0.135, radius2=0.030, depth=0.35, vertices=18),
        gcw.add_prim("torus", "KikiBroomBindA", crimson, loc=(-0.29, 0.105, -0.27), rot_deg=(0, 45, 0), major_radius=0.046, minor_radius=0.014, major_segments=16, minor_segments=8),
        gcw.add_prim("torus", "KikiBroomBindB", brass, loc=(-0.34, 0.112, -0.32), rot_deg=(0, 45, 0), major_radius=0.074, minor_radius=0.012, major_segments=16, minor_segments=8),
        # Iconic big crimson Kiki bow perched near the broom binding!
        gcw.add_prim("sphere", "KikiBowL", crimson, loc=(-0.24, 0.145, -0.20), rot_deg=(0, 22, -20), scale=(0.070, 0.028, 0.048), segments=12, ring_count=8),
        gcw.add_prim("sphere", "KikiBowR", crimson, loc=(-0.16, 0.145, -0.28), rot_deg=(0, -28, 24), scale=(0.070, 0.028, 0.048), segments=12, ring_count=8),
        # Warm glowing miniature delivery lantern hanging cleanly off upper-right tip (+0.40, 0.115, +0.38)!
        gcw.add_prim("cyl", "KikiLantHook", brass, loc=(0.40, 0.115, 0.30), radius=0.010, depth=0.13, vertices=8),
        gcw.add_prim("cyl", "KikiLantCap", brass, loc=(0.40, 0.115, 0.23), radius=0.068, depth=0.030, vertices=14),
        gcw.add_prim("sphere", "KikiLantGlass", glow, loc=(0.40, 0.115, 0.155), scale=(0.064, 0.064, 0.078), segments=14, ring_count=10),
        gcw.add_prim("cyl", "KikiLantBase", brass, loc=(0.40, 0.115, 0.08), radius=0.058, depth=0.026, vertices=14),
        # Adorable tiny black-kitten charm sitting perched on the upper shaft!
        gcw.add_prim("sphere", "KikiCatBody", cat_blk, loc=(0.22, 0.095, 0.27), scale=(0.042, 0.038, 0.052), segments=12, ring_count=8),
        gcw.add_prim("sphere", "KikiCatHead", cat_blk, loc=(0.22, 0.095, 0.335), radius=0.036, segments=12, ring_count=8),
        gcw.add_prim("cone", "KikiCatEarL", cat_blk, loc=(0.196, 0.095, 0.378), radius1=0.014, radius2=0.003, depth=0.033, vertices=8),
        gcw.add_prim("cone", "KikiCatEarR", cat_blk, loc=(0.244, 0.095, 0.378), radius1=0.014, radius2=0.003, depth=0.033, vertices=8),
        gcw.add_prim("torus", "KikiCatCollar", crimson, loc=(0.22, 0.095, 0.302), major_radius=0.032, minor_radius=0.008, major_segments=12, minor_segments=6),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.108, adjusted for pos_y=+0.015)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"KikiCStrap_{sgn}", crimson, [
            (sgn * 0.108, 0.018, 0.055),
            (sgn * 0.108, -0.030, 0.088),
            (sgn * 0.108, -0.072, 0.068),
            (sgn * 0.108, -0.096, 0.042),
        ], [0.014, 0.014, 0.014, 0.012], n_seg=8, aspect_y=0.45))
    gcw.export_static_glb(parts, "acc_back_kiki_broom_pack.glb", "AccKikiBroom_AO", 512, 0.26, join_all=True)


def build_sunflower_bonnet():
    """4. acc_head_sunflower_bonnet.glb — 20th Headgear Milestone! Sophie wide-brim woven straw hat with crimson silk ribbon & sunflowers."""
    gcw.clear_scene()
    straw = gcw.gmat("SunBonnet_Straw", (0.94, 0.80, 0.44), roughness=0.78)
    straw_dk = gcw.gmat("SunBonnet_StrawWeave", (0.80, 0.64, 0.30), roughness=0.82)
    crimson = gcw.gmat("SunBonnet_CrimsonRibbon", (0.84, 0.20, 0.24), roughness=0.52)
    petal = gcw.gmat("SunBonnet_SunflowerGold", (1.0, 0.82, 0.18), roughness=0.40, emission_srgb=(1.0, 0.78, 0.14), emission_strength=0.45)
    seed = gcw.gmat("SunBonnet_SeedBrown", (0.34, 0.20, 0.10), roughness=0.84)
    leaf = gcw.gmat("SunBonnet_LeafGreen", (0.32, 0.72, 0.34), roughness=0.58)

    parts = [
        # Graceful wide sunlit meadow straw brim + woven crown dome seated snugly on crown
        gcw.add_prim("cyl", "SunBonBrim", straw, loc=(0.0, 0.005, 0.020), rot_deg=(-4, 0, 0), radius=0.325, depth=0.022, vertices=32),
        gcw.add_prim("torus", "SunBonBrimEdge", straw_dk, loc=(0.0, 0.005, 0.016), rot_deg=(-4, 0, 0), major_radius=0.322, minor_radius=0.013, major_segments=32, minor_segments=8),
        gcw.add_prim("cyl", "SunBonCrown", straw, loc=(0.0, 0.005, 0.088), rot_deg=(-4, 0, 0), radius=0.182, depth=0.128, vertices=24),
        gcw.add_prim("sphere", "SunBonTop", straw, loc=(0.0, 0.005, 0.150), rot_deg=(-4, 0, 0), scale=(0.184, 0.180, 0.046), segments=22, ring_count=10),
        # Crimson silk hatband & twin trailing ribbons behind crown (+Y)!
        gcw.add_prim("torus", "SunBonRibbon", crimson, loc=(0.0, 0.005, 0.050), rot_deg=(-4, 0, 0), major_radius=0.186, minor_radius=0.022, major_segments=28, minor_segments=10),
        gcw.add_prim("cube", "SunBonTailL", crimson, loc=(-0.065, 0.228, 0.015), rot_deg=(24, 0, -14), scale=(0.042, 0.012, 0.16)),
        gcw.add_prim("cube", "SunBonTailR", crimson, loc=(0.065, 0.228, 0.008), rot_deg=(26, 0, 14), scale=(0.042, 0.012, 0.18)),
    ]
    # 2 Cheerful blooming golden sunflowers + green meadow leaves perched cleanly ABOVE the brim (-Y forward)!
    for fi, (fx, fy, fz, fsc, ryaw) in enumerate([
        (-0.145, -0.145, 0.088, 0.94, -34),
        (-0.045, -0.194, 0.078, 0.74, -10),
    ]):
        parts.append(gcw.add_prim("sphere", f"SunFlowerCore_{fi}", seed, loc=(fx, fy, fz), scale=(0.032 * fsc, 0.022 * fsc, 0.032 * fsc), segments=12, ring_count=8))
        for pi in range(8):
            pa = pi * math.tau / 8.0
            px = fx + math.cos(pa) * 0.042 * fsc * math.cos(math.radians(ryaw))
            py = fy - 0.012 + math.cos(pa) * 0.042 * fsc * math.sin(math.radians(ryaw))
            pz = fz + math.sin(pa) * 0.042 * fsc
            parts.append(gcw.add_prim("sphere", f"SunFlowerPet_{fi}_{pi}", petal, loc=(px, py, pz), scale=(0.020 * fsc, 0.012 * fsc, 0.024 * fsc), segments=8, ring_count=6))
    parts.extend([
        gcw.add_prim("sphere", "SunLeafA", leaf, loc=(-0.205, -0.092, 0.056), rot_deg=(12, -26, 20), scale=(0.054, 0.025, 0.014), segments=10, ring_count=6),
        gcw.add_prim("sphere", "SunLeafB", leaf, loc=(0.030, -0.200, 0.054), rot_deg=(10, 22, -18), scale=(0.050, 0.023, 0.014), segments=10, ring_count=6),
    ])
    gcw.export_static_glb(parts, "acc_head_sunflower_bonnet.glb", "AccSunflowerBonnet_AO", 512, 0.22, join_all=True)


def build_chicken_porco_goggles():
    """5. chicken_hat_porco_goggles.glb — Porco Rosso style cozy leather aviator cap, brass goggles & fluttering crimson scarf atop Royal Chicken!"""
    gcw.clear_scene()
    leather = gcw.gmat("PorcoHat_Leather", (0.48, 0.28, 0.16), roughness=0.62)
    fleece = gcw.gmat("PorcoHat_CreamFleece", (0.98, 0.94, 0.84), roughness=0.80)
    brass = gcw.gmat("PorcoHat_Brass", (0.94, 0.76, 0.26), roughness=0.24, metallic=0.86)
    glass = gcw.gmat("PorcoHat_SkyLens", (0.36, 0.86, 1.0), roughness=0.10, emission_srgb=(0.30, 0.82, 1.0), emission_strength=0.65)
    scarf = gcw.gmat("PorcoHat_CrimsonScarf", (0.90, 0.22, 0.22), roughness=0.54)
    cz = 0.990

    parts = [
        # Snug warm leather aviator helmet cap with soft cream fleece trim tucking comb cleanly
        gcw.add_prim("sphere", "PorcoCapDome", leather, loc=(0.0, 0.0, cz + 0.135), scale=(0.305, 0.295, 0.165), segments=24, ring_count=14),
        gcw.add_prim("torus", "PorcoCapFleece", fleece, loc=(0.0, 0.0, cz + 0.045), major_radius=0.268, minor_radius=0.044, major_segments=26, minor_segments=10),
        # Twin large adorable brass aviator goggles perched on forehead (-Y forward)!
        gcw.add_prim("torus", "PorcoGogRimL", brass, loc=(-0.105, -0.242, cz + 0.145), rot_deg=(84, 0, 16), major_radius=0.088, minor_radius=0.022, major_segments=20, minor_segments=8),
        gcw.add_prim("torus", "PorcoGogRimR", brass, loc=(0.105, -0.242, cz + 0.145), rot_deg=(84, 0, -16), major_radius=0.088, minor_radius=0.022, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "PorcoGogLensL", glass, loc=(-0.105, -0.252, cz + 0.145), scale=(0.074, 0.024, 0.074), segments=14, ring_count=8),
        gcw.add_prim("sphere", "PorcoGogLensR", glass, loc=(0.105, -0.252, cz + 0.145), scale=(0.074, 0.024, 0.074), segments=14, ring_count=8),
        gcw.add_prim("cube", "PorcoGogBridge", leather, loc=(0.0, -0.262, cz + 0.145), scale=(0.068, 0.026, 0.032)),
        # Iconic crimson silk pilot scarf band + lively wind-swept scarf tails streaming backward (+Y)!
        gcw.add_prim("torus", "PorcoScarfBand", scarf, loc=(0.0, 0.015, cz + 0.145), major_radius=0.285, minor_radius=0.024, major_segments=24, minor_segments=8),
        ch.build_loft_tube("PorcoScarfTailA", scarf, [
            Vector((0.06, 0.27, cz + 0.14)),
            Vector((0.12, 0.44, cz + 0.19)),
            Vector((0.18, 0.60, cz + 0.14)),
        ], [0.052, 0.064, 0.024], n_seg=8, aspect_y=0.35),
        ch.build_loft_tube("PorcoScarfTailB", scarf, [
            Vector((-0.05, 0.27, cz + 0.12)),
            Vector((-0.11, 0.42, cz + 0.09)),
            Vector((-0.15, 0.56, cz + 0.12)),
        ], [0.044, 0.052, 0.020], n_seg=8, aspect_y=0.35),
    ]
    gcw.export_static_glb(parts, "chicken_hat_porco_goggles.glb", "ChickenHatPorcoGoggles_AO", 512, 0.24, join_all=True)


def build_chicken_kodama_sprout():
    """6. chicken_hat_kodama_sprout.glb — Adorable glowing ivory Kodama forest spirit perched on mossy sprout pillow atop Royal Chicken!"""
    gcw.clear_scene()
    moss = gcw.gmat("KodamaHat_Moss", (0.34, 0.72, 0.34), roughness=0.78)
    moss_lt = gcw.gmat("KodamaHat_SproutLeaf", (0.52, 0.90, 0.40), roughness=0.58)
    ivory = gcw.gmat("KodamaHat_SpiritIvory", (0.94, 0.99, 0.95), roughness=0.28, emission_srgb=(0.76, 0.98, 0.88), emission_strength=0.95)
    dark = gcw.gmat("KodamaHat_FaceDot", (0.06, 0.10, 0.08), roughness=0.20)
    cz = 0.990

    parts = [
        # Plump mossy woodland pillow & sprouting clover leaves tucking comb cleanly
        gcw.add_prim("sphere", "KodamaMossBase", moss, loc=(0.0, 0.0, cz + 0.088), scale=(0.295, 0.285, 0.115), segments=22, ring_count=12),
        gcw.add_prim("sphere", "KodamaLeafL", moss_lt, loc=(-0.225, -0.05, cz + 0.155), rot_deg=(12, -26, 22), scale=(0.115, 0.055, 0.022), segments=12, ring_count=8),
        gcw.add_prim("sphere", "KodamaLeafR", moss_lt, loc=(0.220, -0.04, cz + 0.165), rot_deg=(-8, 24, -24), scale=(0.105, 0.050, 0.020), segments=12, ring_count=8),
        # Cute plump sitting Kodama tree-spirit body with dangling legs
        gcw.add_prim("sphere", "KodamaBody", ivory, loc=(0.0, 0.0, cz + 0.245), scale=(0.115, 0.105, 0.118), segments=18, ring_count=12),
        gcw.add_prim("sphere", "KodamaLegL", ivory, loc=(-0.062, -0.088, cz + 0.175), scale=(0.042, 0.065, 0.036), segments=10, ring_count=6),
        gcw.add_prim("sphere", "KodamaLegR", ivory, loc=(0.062, -0.088, cz + 0.175), scale=(0.042, 0.065, 0.036), segments=10, ring_count=6),
        gcw.add_prim("sphere", "KodamaArmL", ivory, loc=(-0.118, -0.025, cz + 0.245), rot_deg=(0, -30, 0), scale=(0.032, 0.032, 0.062), segments=10, ring_count=6),
        gcw.add_prim("sphere", "KodamaArmR", ivory, loc=(0.118, -0.025, cz + 0.245), rot_deg=(0, 30, 0), scale=(0.032, 0.032, 0.062), segments=10, ring_count=6),
        # Playfully tilted oversized bobbing Kodama head facing forward (-Y) with iconic 3 cute dark ovals!
        gcw.add_prim("sphere", "KodamaHead", ivory, loc=(0.015, -0.010, cz + 0.425), rot_deg=(0, 14, 0), scale=(0.155, 0.132, 0.145), segments=20, ring_count=14),
        gcw.add_prim("sphere", "KodamaEyeL", dark, loc=(-0.042, -0.136, cz + 0.448), scale=(0.026, 0.014, 0.030), segments=10, ring_count=6),
        gcw.add_prim("sphere", "KodamaEyeR", dark, loc=(0.065, -0.132, cz + 0.422), scale=(0.022, 0.014, 0.024), segments=10, ring_count=6),
        gcw.add_prim("sphere", "KodamaMouth", dark, loc=(0.015, -0.138, cz + 0.378), scale=(0.024, 0.014, 0.026), segments=10, ring_count=6),
        # Tiny glowing sprout perched on Kodama's crown!
        gcw.add_prim("cyl", "KodamaSproutStem", moss_lt, loc=(0.040, -0.010, cz + 0.575), rot_deg=(0, 14, 0), radius=0.010, depth=0.068, vertices=8),
        gcw.add_prim("sphere", "KodamaSproutLeaf", moss_lt, loc=(0.078, -0.012, cz + 0.610), rot_deg=(0, -18, 0), scale=(0.048, 0.026, 0.014), segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "chicken_hat_kodama_sprout.glb", "ChickenHatKodamaSprout_AO", 512, 0.24, join_all=True)


def build_sakura_wind_chime_pavilion():
    """7. ghibli_sakura_wind_chime_pavilion.glb — Curved cedar wind-chime gazebo with glowing glass Furin chimes & pink Tanzaku strips!"""
    gcw.clear_scene()
    stone = gcw.gmat("WindPav_Stone", (0.58, 0.56, 0.51), roughness=0.86)
    cedar = gcw.gmat("WindPav_Cedar", (0.48, 0.28, 0.16), roughness=0.74)
    cedar_dk = gcw.gmat("WindPav_CedarDk", (0.30, 0.18, 0.10), roughness=0.78)
    roof_teal = gcw.gmat("WindPav_RoofTeal", (0.26, 0.52, 0.46), roughness=0.66)
    sakura = gcw.gmat("WindPav_SakuraPink", (1.0, 0.64, 0.78), roughness=0.45, emission_srgb=(1.0, 0.58, 0.76), emission_strength=0.65)
    gold = gcw.gmat("WindPav_Brass", (0.96, 0.78, 0.28), roughness=0.28, metallic=0.84)
    glass = gcw.gmat("WindPav_FurinGlass", (0.56, 0.94, 1.0), roughness=0.12, emission_srgb=(0.48, 0.92, 1.0), emission_strength=1.8)
    lantern = gcw.gmat("WindPav_LanternGlow", (1.0, 0.86, 0.46), roughness=0.18, emission_srgb=(1.0, 0.78, 0.34), emission_strength=2.6)

    parts = [
        # Grounded octagonal mossy stone dais with warm wooden deck inlay
        gcw.add_prim("cyl", "WindPavBase", stone, loc=(0.0, 0.0, 0.24), radius=3.45, depth=0.48, vertices=8),
        gcw.add_prim("cyl", "WindPavDeck", cedar, loc=(0.0, 0.0, 0.52), radius=2.95, depth=0.14, vertices=8),
        # Central wooden tea table with glowing tea lantern!
        gcw.add_prim("cyl", "WindPavTableTop", cedar_dk, loc=(0.0, 0.0, 1.02), radius=0.68, depth=0.10, vertices=16),
        gcw.add_prim("cyl", "WindPavTableLeg", cedar_dk, loc=(0.0, 0.0, 0.78), radius=0.20, depth=0.42, vertices=12),
        gcw.add_prim("sphere", "WindPavTeaLantern", lantern, loc=(0.0, 0.0, 1.24), scale=(0.20, 0.20, 0.22), segments=16, ring_count=10),
        gcw.add_prim("torus", "WindPavLanternRing", gold, loc=(0.0, 0.0, 1.38), major_radius=0.16, minor_radius=0.022, major_segments=16, minor_segments=8),
        # Layered graceful Japanese flared pagoda gazebo roof with golden finial!
        gcw.add_prim("cone", "WindPavRoofLo", roof_teal, loc=(0.0, 0.0, 3.85), radius1=3.95, radius2=1.35, depth=1.35, vertices=8),
        gcw.add_prim("cone", "WindPavRoofHi", roof_teal, loc=(0.0, 0.0, 4.78), radius1=1.80, radius2=0.26, depth=0.92, vertices=8),
        gcw.add_prim("sphere", "WindPavFinial", gold, loc=(0.0, 0.0, 5.42), radius=0.22, segments=14, ring_count=10),
        gcw.add_prim("torus", "WindPavEaveRing", cedar_dk, loc=(0.0, 0.0, 3.22), major_radius=3.55, minor_radius=0.11, major_segments=8, minor_segments=8),
    ]

    # 4 Corner cedar pillars (leaving wide walkable open pavilion!) + 8 dangling crystal Furin wind chimes with pink sakura Tanzaku paper strips!
    for i in range(4):
        ang = math.radians(45 + i * 90)
        px, py = math.cos(ang) * 2.45, math.sin(ang) * 2.45
        parts.extend([
            gcw.add_prim("cyl", f"WindPavPost_{i}", cedar, loc=(px, py, 1.92), radius=0.15, depth=2.76, vertices=12),
            gcw.add_prim("cyl", f"WindPavPostBase_{i}", stone, loc=(px, py, 0.68), radius=0.22, depth=0.26, vertices=12),
            gcw.add_prim("torus", f"WindPavPostGold_{i}", gold, loc=(px, py, 3.12), major_radius=0.17, minor_radius=0.032, major_segments=14, minor_segments=6),
        ])
    for ci in range(8):
        ang = math.radians(ci * 45 + 22.5)
        fx, fy = math.cos(ang) * 3.28, math.sin(ang) * 3.28
        parts.extend([
            gcw.add_prim("cyl", f"FurinCord_{ci}", gold, loc=(fx, fy, 3.04), radius=0.012, depth=0.36, vertices=6),
            gcw.add_prim("sphere", f"FurinBell_{ci}", glass, loc=(fx, fy, 2.82), scale=(0.13, 0.13, 0.14), segments=14, ring_count=10),
            gcw.add_prim("cube", f"FurinStrip_{ci}", sakura, loc=(fx, fy, 2.40), rot_deg=(0, 8, math.degrees(ang)), scale=(0.03, 0.14, 0.56)),
        ])
    # Drifting sakura blossom clusters nestled along the eaves!
    for si in range(6):
        ang = math.radians(si * 60 + 10)
        parts.append(gcw.add_prim("sphere", f"WindPavBlossom_{si}", sakura, loc=(math.cos(ang) * 2.95, math.sin(ang) * 2.95, 3.55), scale=(0.45, 0.42, 0.24), segments=10, ring_count=6))

    gcw.export_static_glb(parts, "ghibli_sakura_wind_chime_pavilion.glb", "GhibliWindChimePavilion_AO", 1024, 0.65, join_all=True)


def build_sky_airship_dock():
    """8. ghibli_sky_airship_dock.glb — Coastal wooden mooring deck with a cute tethered pastel-mint & cream mini airship skiff bobbing overhead!"""
    gcw.clear_scene()
    timber = gcw.gmat("AirDock_Timber", (0.48, 0.30, 0.17), roughness=0.76)
    timber_dk = gcw.gmat("AirDock_TimberDk", (0.30, 0.18, 0.11), roughness=0.80)
    hull_mint = gcw.gmat("AirDock_BalloonMint", (0.46, 0.86, 0.78), roughness=0.52)
    hull_cream = gcw.gmat("AirDock_BalloonCream", (0.98, 0.94, 0.84), roughness=0.56)
    crimson = gcw.gmat("AirDock_FlagRed", (0.88, 0.24, 0.26), roughness=0.54)
    gold = gcw.gmat("AirDock_Brass", (0.94, 0.74, 0.24), roughness=0.28, metallic=0.84)
    lantern = gcw.gmat("AirDock_LanternGlow", (1.0, 0.86, 0.42), roughness=0.18, emission_srgb=(1.0, 0.80, 0.34), emission_strength=2.6)

    parts = [
        # Sturdy wooden sky-pier platform + mooring bollards + tall beacon mast
        gcw.add_prim("cube", "AirDockDeck", timber, loc=(0.0, 0.0, 0.42), scale=(4.6, 3.6, 0.32)),
        gcw.add_prim("cyl", "AirDockPilingFL", timber_dk, loc=(-2.0, -1.5, 0.0), radius=0.18, depth=1.6, vertices=10),
        gcw.add_prim("cyl", "AirDockPilingFR", timber_dk, loc=(2.0, -1.5, 0.0), radius=0.18, depth=1.6, vertices=10),
        gcw.add_prim("cyl", "AirDockPilingBL", timber_dk, loc=(-2.0, 1.5, 0.0), radius=0.18, depth=1.6, vertices=10),
        gcw.add_prim("cyl", "AirDockPilingBR", timber_dk, loc=(2.0, 1.5, 0.0), radius=0.18, depth=1.6, vertices=10),
        # Tall brass-capped mooring tower mast on the right side
        gcw.add_prim("cyl", "AirDockMast", timber_dk, loc=(1.85, 0.0, 2.35), radius=0.15, depth=3.95, vertices=12),
        gcw.add_prim("sphere", "AirDockMastLamp", lantern, loc=(1.85, 0.0, 4.48), radius=0.26, segments=14, ring_count=10),
        gcw.add_prim("torus", "AirDockMastRing", gold, loc=(1.85, 0.0, 4.22), major_radius=0.30, minor_radius=0.04, major_segments=16, minor_segments=8),
        # Cute tethered mini Ghibli sky-skiff dirigible floating serenely above the pier at Z=4.45!
        gcw.add_prim("sphere", "AirSkiffEnvelope", hull_mint, loc=(-0.25, 0.0, 4.55), scale=(2.35, 1.25, 1.28), segments=28, ring_count=16),
        gcw.add_prim("torus", "AirSkiffBandCenter", hull_cream, loc=(-0.25, 0.0, 4.55), rot_deg=(0, 90, 0), major_radius=1.28, minor_radius=0.12, major_segments=24, minor_segments=10),
        gcw.add_prim("torus", "AirSkiffBandTrim", crimson, loc=(0.55, 0.0, 4.55), rot_deg=(0, 90, 0), major_radius=1.18, minor_radius=0.07, major_segments=24, minor_segments=8),
        gcw.add_prim("torus", "AirSkiffBandTrim2", crimson, loc=(-1.05, 0.0, 4.55), rot_deg=(0, 90, 0), major_radius=1.18, minor_radius=0.07, major_segments=24, minor_segments=8),
        # Tail stabilizer fins + brass nose cone!
        gcw.add_prim("cone", "AirSkiffNose", gold, loc=(2.05, 0.0, 4.55), rot_deg=(0, 90, 0), radius1=0.36, radius2=0.06, depth=0.45, vertices=14),
        gcw.add_prim("cube", "AirSkiffFinTop", crimson, loc=(-2.25, 0.0, 5.25), rot_deg=(0, -18, 0), scale=(0.95, 0.08, 0.72)),
        gcw.add_prim("cube", "AirSkiffFinL", hull_cream, loc=(-2.25, -0.88, 4.55), rot_deg=(0, 0, 12), scale=(0.90, 0.65, 0.08)),
        gcw.add_prim("cube", "AirSkiffFinR", hull_cream, loc=(-2.25, 0.88, 4.55), rot_deg=(0, 0, -12), scale=(0.90, 0.65, 0.08)),
        # Cozy wooden boat gondola slung beneath the balloon with glowing porthole + brass tail propeller!
        gcw.add_prim("sphere", "AirSkiffGondola", timber, loc=(-0.25, 0.0, 2.72), scale=(1.18, 0.56, 0.42), segments=18, ring_count=10),
        gcw.add_prim("sphere", "AirSkiffPortholeL", lantern, loc=(-0.25, -0.54, 2.75), radius=0.14, segments=12, ring_count=8),
        gcw.add_prim("sphere", "AirSkiffPortholeR", lantern, loc=(-0.25, 0.54, 2.75), radius=0.14, segments=12, ring_count=8),
        gcw.add_prim("cyl", "AirSkiffRopeFL", timber_dk, loc=(0.45, -0.35, 3.45), radius=0.025, depth=1.15, vertices=8),
        gcw.add_prim("cyl", "AirSkiffRopeFR", timber_dk, loc=(0.45, 0.35, 3.45), radius=0.025, depth=1.15, vertices=8),
        gcw.add_prim("cyl", "AirSkiffRopeBL", timber_dk, loc=(-0.95, -0.35, 3.45), radius=0.025, depth=1.15, vertices=8),
        gcw.add_prim("cyl", "AirSkiffRopeBR", timber_dk, loc=(-0.95, 0.35, 3.45), radius=0.025, depth=1.15, vertices=8),
        # Twin crossed brass propeller blades at back of gondola!
        gcw.add_prim("cube", "AirSkiffPropV", gold, loc=(-1.48, 0.0, 2.76), scale=(0.06, 0.14, 0.92)),
        gcw.add_prim("cube", "AirSkiffPropH", gold, loc=(-1.48, 0.0, 2.76), scale=(0.06, 0.92, 0.14)),
        # Mooring tether cable linking mast to airship nose
        gcw.add_prim("cyl", "AirDockTether", gold, loc=(1.85, 0.0, 4.35), rot_deg=(0, 22, 0), radius=0.032, depth=0.65, vertices=8),
    ]
    # Cheerful festive bunting flags along the front wooden rail!
    for fi in range(5):
        fx = -1.6 + fi * 0.80
        fmat = crimson if (fi % 2 == 0) else hull_cream
        parts.append(gcw.add_prim("cone", f"AirDockFlag_{fi}", fmat, loc=(fx, -1.62, 1.15), rot_deg=(180, 0, 0), radius1=0.22, radius2=0.02, depth=0.38, vertices=4))
    parts.append(gcw.add_prim("cyl", "AirDockRailF", timber_dk, loc=(0.0, -1.62, 1.38), rot_deg=(0, 90, 0), radius=0.055, depth=4.10, vertices=10))

    gcw.export_static_glb(parts, "ghibli_sky_airship_dock.glb", "GhibliSkyAirshipDock_AO", 1024, 0.65, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_sophie_hatmaker_female()
        build_pazu_sky_engineer_male()
        print("[ROUND40] Re-exported Round 40 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_kiki_broom_pack()
        build_sunflower_bonnet()
        print("[ROUND40] Re-exported Round 40 hero accessories cleanly!")
        return
    build_sophie_hatmaker_female()
    build_pazu_sky_engineer_male()
    build_kiki_broom_pack()
    build_sunflower_bonnet()
    build_chicken_porco_goggles()
    build_chicken_kodama_sprout()
    build_sakura_wind_chime_pavilion()
    build_sky_airship_dock()
    print("[ROUND40] Exported all 8 Round 40 Studio Ghibli Coastal & Sky Adventure models cleanly!")


if __name__ == "__main__":
    main()
