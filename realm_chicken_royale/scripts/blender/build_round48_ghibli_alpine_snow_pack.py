# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 48 Studio Ghibli Northern Snowy Alpine Pack (Blender 5.3.1 OptiX)
Builds & exports 9 brand-new Studio Ghibli winter & alpine biome 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/NausicaaWinterCloak.glb   — 21st Female Outfit: Frost-cerulean alpine wind-cloak, cream shearling fur collar, crimson belt sash & twin braids (21 HeroRig anims)
  2. assets/models/heroes_male/HowlAlpineCoat.glb          — 20th Male Outfit MILESTONE!: Twilight-indigo wool winter overcoat, plush cream fur trim, ice-blue scarf & winter boots (21 HeroRig anims)
  3. assets/models/custom/acc_back_alpine_ski_pack.glb     — 28th Back Acc: Leather alpine expedition pack w/ crossed wooden skis, rolled blanket & glowing storm-lantern (alpski_*)
  4. assets/models/custom/acc_head_frost_ushanka_crown.glb — 28th Hero Headgear: Cream shearling alpine ushanka winter hat w/ earflaps & glowing crystal snowflake brooch (frosthat_*)
  5. assets/models/custom/chicken_hat_snowman_tophat.glb   — 47th Chicken Hat: Miniature sculpted snowman chick w/ carrot nose, red scarf & charcoal felt top hat (cz=0.990)
  6. assets/models/custom/chicken_hat_alpine_knit_beanie.glb — 48th Chicken Hat: Chunky ice-blue & cream pom-pom knit beanie w/ miniature wooden alpine ski goggles (cz=0.990)
  7. assets/models/custom/ghibli_alpine_snow_pine.glb      — Alpine Biome Tree: 4-tier sculpted Ghibli spruce tree w/ thick layered snow caps & deeply rooted cedar trunk (~4.9m unit height)
  8. assets/models/custom/ghibli_alpine_snow_chalet.glb    — Alpine Architecture: Steep-roofed Ghibli Alpine timber chalet w/ thick snowdrift roof, glowing amber windows & firewood porch
  9. assets/models/custom/ghibli_frost_crystal_shrine.glb  — Interactive Landmark: Frozen Crystal Shrine w/ geothermal ice pool, snow-topped stone Torii archway & spinning FrostCrystalCore!
"""

import math
import os
import sys
import bmesh
import bpy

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
    print(f"[ROUND48] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def _make_gable_prism(name, mat, half_w, y0, y1, z_base, z_peak):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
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


def build_nausicaa_winter_cloak_female():
    """1. heroes_female/NausicaaWinterCloak.glb — 21st Female Outfit: Frost-cerulean alpine travel cloak, plush cream shearling fur collar, crimson sash & twin chestnut braids."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Palette: Luminous alpine cerulean wool coat, cream shearling fur trim, crimson belt sash, warm dark walnut boots, chestnut braids & glowing ice-crystal clasp!
    roster._set_mat_color(mats["primary"], (0.24, 0.56, 0.86), roughness=0.56, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.91), roughness=0.68, metallic=0.0)
    roster._set_mat_color(mats["cape"], (0.82, 0.22, 0.24), roughness=0.48, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.40, 0.24, 0.14), roughness=0.54, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.48, 0.26, 0.14), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.36, 0.18, 0.10), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.46, 0.94, 1.0), roughness=0.14, metallic=0.42)

    head_obj = ch.build_cute_head_and_face(mats)

    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.14, scale_y=1.02)]
    hair_parts.extend(roster._build_bangs(mats, "curved", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"NauSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.048, HEAD_Z + 0.060),
                (sgn * 0.224, -0.042, HEAD_Z - 0.055),
                (sgn * 0.208, -0.030, HEAD_Z - 0.165),
            ],
            [0.052, 0.048, 0.036], n_seg=12, aspect_y=0.78,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    braid_parts = []
    for sgn in (-1.0, 1.0):
        braid_parts.append(ch.build_loft_tube(
            f"NauWinterBraid_{sgn}", mats["hair"],
            [
                (sgn * 0.112, 0.182, HEAD_Z + 0.015),
                (sgn * 0.130, 0.212, HEAD_Z - 0.110),
                (sgn * 0.115, 0.222, HEAD_Z - 0.235),
                (sgn * 0.128, 0.215, HEAD_Z - 0.340),
            ],
            [0.064, 0.070, 0.062, 0.034], n_seg=12, aspect_y=0.72,
        ))
        braid_parts.append(ch.add_prim("sphere", f"NauBraidTie_{sgn}", mats["cape"], loc=(sgn * 0.126, 0.216, HEAD_Z - 0.295), radius=0.036, segments=10, ring_count=6))
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    tiara_parts = [
        ch.add_prim("torus", "NauFurHeadband", mats["primary_light"], loc=(0.0, -0.02, HEAD_Z + 0.232), rot_deg=(12, 0, 0), major_radius=0.156, minor_radius=0.024, major_segments=26, minor_segments=8),
    ]
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.162, HEAD_Z + 0.258), radius=0.032, segments=12, ring_count=8)

    t_mesh = [
        ch.build_lathe_shell("NauNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("NauWinterCoat", mats["primary"], [
            (0.122, 1.095),
            (0.194, 1.030),
            (0.208, 0.915),
            (0.228, 0.805),
            (0.305, 0.650),
            (0.365, 0.505),
            (0.382, 0.410),
            (0.358, 0.385),
        ], n_seg=34, scale_y=0.92),
        # Plush cream shearling winter collar + down-front placket + crimson sash!
        ch.add_prim("torus", "NauShearlingCollar", mats["primary_light"], loc=(0.0, 0.0, 1.074), scale=(1.06, 0.96, 0.74), major_radius=0.152, minor_radius=0.044, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "NauFrontFurPlacket", mats["primary_light"], loc=(0.0, -0.186, 0.895), scale=(0.072, 0.030, 0.34)),
        ch.add_prim("sphere", "NauCloakClasp", mats["gem"], loc=(0.0, -0.206, 1.028), radius=0.028, segments=12, ring_count=8),
        ch.add_prim("cyl", "NauCrimsonSash", mats["cape"], loc=(0.0, 0.0, 0.818), scale=(1.02, 0.93, 1.0), radius=0.230, depth=0.092, vertices=28),
        ch.add_prim("cube", "NauSashTailL", mats["cape"], loc=(-0.068, -0.218, 0.715), rot_deg=(-8, 12, 0), scale=(0.054, 0.026, 0.16)),
        ch.add_prim("cube", "NauSashTailR", mats["cape"], loc=(0.068, -0.218, 0.725), rot_deg=(-8, -10, 0), scale=(0.050, 0.026, 0.14)),
        # Thick snow-fur lower hem cuff around cloak skirt!
        ch.add_prim("torus", "NauFurHem", mats["primary_light"], loc=(0.0, 0.0, 0.412), scale=(1.0, 0.92, 0.84), major_radius=0.376, minor_radius=0.036, major_segments=32, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.48, top_w=0.16, bot_w=0.28, y0=0.148, y1=0.258, with_border=True, fur_collar=True)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "primary_light", "cape", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "NausicaaWinterCloak.glb", "Ghibli_NausicaaWinterCloak_AO")


def build_howl_alpine_coat_male():
    """2. heroes_male/HowlAlpineCoat.glb — 20th Male Outfit MILESTONE!: Twilight-indigo alpine winter overcoat, cream shearling collar, frost-sky knit scarf & brass toggle buttons."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Howl Winter palette: rich twilight indigo alpine coat, cozy cream fur trim, ice-cyan knit scarf, espresso winter boots, slate-indigo tousled hair & luminous ice gem!
    roster._set_mat_color(mats["primary"], (0.20, 0.28, 0.48), roughness=0.58, metallic=0.03)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.90), roughness=0.66, metallic=0.0)
    roster._set_mat_color(mats["cape"], (0.36, 0.78, 0.96), roughness=0.46, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.38, 0.23, 0.14), roughness=0.50, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.18, 0.22, 0.34), roughness=0.38, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.16, 0.19, 0.28), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.50, 0.95, 1.0), roughness=0.14, metallic=0.44)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, tiara_obj, gem_obj = rboy.build_chibi_boy_hair_and_circlet(mats, hair_style="prince_crop")

    t_mesh = [
        ch.build_lathe_shell("HwlNeck", mats["skin"], [(0.068, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("HwlAlpineCoat", mats["primary"], [
            (0.122, 1.095),
            (0.194, 1.030),
            (0.210, 0.915),
            (0.224, 0.785),
            (0.278, 0.625),
            (0.305, 0.495),
            (0.288, 0.475),
        ], n_seg=32, scale_y=0.90),
        # Cozy ice-blue knit muffler wrapped cleanly around collar + contoured trailing scarf front tail!
        ch.add_prim("torus", "HwlKnitScarf", mats["cape"], loc=(0.0, 0.0, 1.076), scale=(1.06, 0.96, 0.78), major_radius=0.154, minor_radius=0.046, major_segments=26, minor_segments=10),
        ch.build_contoured_cloth_panel(
            "HwlScarfTail", mats["cape"],
            [(0.182, 1.045), (0.197, 1.015), (0.211, 0.915), (0.223, 0.790)],
            ang_start_deg=6.0, ang_end_deg=28.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.024, n_arc=8, hem_round_deg=3.0,
        ),
        # Cream shearling lapel cuffs & coat lower fur hem + twin brass toggle clasps!
        ch.add_prim("torus", "HwlFurHem", mats["primary_light"], loc=(0.0, 0.0, 0.495), scale=(1.0, 0.90, 0.80), major_radius=0.296, minor_radius=0.032, major_segments=30, minor_segments=10),
        ch.add_prim("torus", "HwlBelt", mats["leather"], loc=(0.0, 0.0, 0.752), scale=(1.0, 0.90, 0.78), major_radius=0.232, minor_radius=0.025, major_segments=28, minor_segments=10),
        ch.add_prim("sphere", "HwlChestClasp", mats["gem"], loc=(-0.03, -0.192, 0.975), radius=0.022, segments=10, ring_count=6),
        ch.add_prim("cube", "HwlToggle1", mats["primary_light"], loc=(-0.025, -0.196, 0.865), scale=(0.072, 0.020, 0.024)),
        ch.add_prim("cube", "HwlToggle2", mats["primary_light"], loc=(-0.025, -0.242, 0.655), scale=(0.072, 0.020, 0.024)),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.45, top_w=0.16, bot_w=0.26, y0=0.145, y1=0.250, with_border=True, fur_collar=True)
    arms_obj = rboy.build_chibi_boy_arms(mats, "primary", "primary_light", "skin")
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, "primary_light", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HowlAlpineCoat.glb", "Ghibli_HowlAlpineCoat_AO")


def build_alpine_ski_pack():
    """3. acc_back_alpine_ski_pack.glb — 28th Back Acc: Expedition leather pack w/ crossed wooden skis, wool bedroll & glowing winter storm-lantern."""
    gcw.clear_scene()
    leather = gcw.gmat("alpski_Leather", (0.50, 0.30, 0.16), roughness=0.56)
    ski_cedar = gcw.gmat("alpski_CedarSki", (0.76, 0.44, 0.22), roughness=0.44)
    cream_wool = gcw.gmat("alpski_CreamRoll", (0.97, 0.94, 0.86), roughness=0.66)
    ice_trim = gcw.gmat("alpski_IceBlue", (0.34, 0.78, 0.96), roughness=0.38)
    lantern = gcw.gmat("alpski_LanternGlow", (1.0, 0.86, 0.36), roughness=0.16, emission_srgb=(1.0, 0.80, 0.28), emission_strength=2.5)

    parts = [
        # Expedition pack flush at torso contact plane Y_bl=0.0 (beveled!)
        gcw.add_prim("cube", "SkiPackBody", leather, loc=(0.0, 0.072, 0.0), scale=(0.26, 0.144, 0.30), bevel=0.040),
        gcw.add_prim("cube", "SkiPackFlap", ice_trim, loc=(0.0, 0.110, 0.085), rot_deg=(12, 0, 0), scale=(0.27, 0.11, 0.13), bevel=0.024),
        # Cozy cream winter blanket roll strapped horizontally across top!
        gcw.add_prim("cyl", "SkiBedroll", cream_wool, loc=(0.0, 0.100, 0.185), rot_deg=(0, 90, 0), radius=0.064, depth=0.32, vertices=16),
        # Crossed vintage cedar skis behind the pack with upturned ski tips (clear of head/crown!)
        gcw.add_prim("cube", "SkiBoardL", ski_cedar, loc=(0.0, 0.160, 0.015), rot_deg=(0, 22, 0), scale=(0.068, 0.022, 0.66)),
        gcw.add_prim("cube", "SkiTipL", ice_trim, loc=(-0.132, 0.132, 0.325), rot_deg=(-22, 22, 0), scale=(0.066, 0.022, 0.105)),
        gcw.add_prim("cube", "SkiBoardR", ski_cedar, loc=(0.0, 0.184, 0.015), rot_deg=(0, -22, 0), scale=(0.068, 0.022, 0.66)),
        gcw.add_prim("cube", "SkiTipR", ice_trim, loc=(0.132, 0.156, 0.325), rot_deg=(-22, -22, 0), scale=(0.066, 0.022, 0.105)),
        # Warm glowing mountain storm lantern dangling from bottom-right clasp!
        gcw.add_prim("sphere", "SkiStormLantern", lantern, loc=(0.135, 0.168, -0.125), radius=0.052, segments=12, ring_count=8),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.114 -> 0.100 at scale=0.88)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"SkiCStrap_{sgn}", leather, [
            (sgn * 0.114, 0.020, 0.075),
            (sgn * 0.114, -0.030, 0.105),
            (sgn * 0.114, -0.072, 0.082),
            (sgn * 0.114, -0.096, 0.052),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
    gcw.export_static_glb(parts, "acc_back_alpine_ski_pack.glb", "AlpineSkiPack_AO", 512, 0.26, join_all=True)


def build_frost_ushanka_crown():
    """4. acc_head_frost_ushanka_crown.glb — 28th Hero Headgear: Plush cream shearling winter ushanka hat w/ cerulean crown & glowing snowflake gem."""
    gcw.clear_scene()
    wool = gcw.gmat("frosthat_AlpineBlue", (0.24, 0.56, 0.86), roughness=0.58)
    fur = gcw.gmat("frosthat_CreamFur", (0.99, 0.97, 0.93), roughness=0.72)
    gem = gcw.gmat("frosthat_SnowGem", (0.50, 0.95, 1.0), roughness=0.14, metallic=0.35, emission_srgb=(0.44, 0.92, 1.0), emission_strength=2.2)

    parts = [
        # Cozy ice-blue wool dome crown + fluffy shearling brow cuff seated snugly on crown (zero hair poke-through!)
        gcw.add_prim("sphere", "FrostCrownDome", wool, loc=(0.0, 0.0, 0.094), scale=(0.196, 0.194, 0.135), segments=24, ring_count=12),
        gcw.add_prim("torus", "FrostFurRim", fur, loc=(0.0, 0.0, 0.034), scale=(1.02, 1.02, 1.05), major_radius=0.200, minor_radius=0.042, major_segments=26, minor_segments=10),
        gcw.add_prim("cube", "FrostBrowFlap", fur, loc=(0.0, -0.184, 0.078), scale=(0.182, 0.060, 0.095), bevel=0.018),
        gcw.add_prim("sphere", "FrostEarFlapL", fur, loc=(-0.214, -0.022, -0.036), scale=(0.054, 0.090, 0.114), segments=14, ring_count=8),
        gcw.add_prim("sphere", "FrostEarFlapR", fur, loc=(0.214, -0.022, -0.036), scale=(0.054, 0.090, 0.114), segments=14, ring_count=8),
        # Glowing crystal snowflake emblem centered on brow fur flap
        gcw.add_prim("sphere", "FrostBroochCore", gem, loc=(0.0, -0.216, 0.080), radius=0.026, segments=12, ring_count=8),
        gcw.add_prim("cube", "FrostFlakeBar1", gem, loc=(0.0, -0.218, 0.080), scale=(0.072, 0.014, 0.014)),
        gcw.add_prim("cube", "FrostFlakeBar2", gem, loc=(0.0, -0.218, 0.080), rot_deg=(0, 60, 0), scale=(0.072, 0.014, 0.014)),
        gcw.add_prim("cube", "FrostFlakeBar3", gem, loc=(0.0, -0.218, 0.080), rot_deg=(0, -60, 0), scale=(0.072, 0.014, 0.014)),
    ]
    gcw.export_static_glb(parts, "acc_head_frost_ushanka_crown.glb", "FrostUshankaCrown_AO", 512, 0.24, join_all=True)


def build_chicken_snowman_tophat():
    """5. chicken_hat_snowman_tophat.glb — 47th Chicken Hat: Adorable mini snowman w/ carrot nose, red scarf & charcoal top hat perched at cz=0.990!"""
    gcw.clear_scene()
    snow = gcw.gmat("ChSnow_FreshWhite", (0.97, 0.98, 1.0), roughness=0.44)
    ice_pad = gcw.gmat("ChSnow_IcePad", (0.56, 0.92, 1.0), roughness=0.28)
    scarf_red = gcw.gmat("ChSnow_RedScarf", (0.90, 0.22, 0.22), roughness=0.50)
    carrot = gcw.gmat("ChSnow_Carrot", (1.0, 0.52, 0.12), roughness=0.38)
    coal = gcw.gmat("ChSnow_Coal", (0.12, 0.13, 0.16), roughness=0.45)
    gold = gcw.gmat("ChSnow_GoldBand", (1.0, 0.84, 0.26), roughness=0.20, metallic=0.84)
    cz = 0.990

    parts = [
        gcw.add_prim("cyl", "SnowBasePad", ice_pad, loc=(0.0, 0.0, cz + 0.068), radius=0.225, depth=0.044, vertices=24),
        gcw.add_prim("sphere", "SnowBodySphere", snow, loc=(0.0, 0.0, cz + 0.155), scale=(0.145, 0.145, 0.125), segments=18, ring_count=10),
        gcw.add_prim("torus", "SnowRedScarf", scarf_red, loc=(0.0, 0.0, cz + 0.238), major_radius=0.110, minor_radius=0.026, major_segments=20, minor_segments=8),
        gcw.add_prim("cube", "SnowScarfTail", scarf_red, loc=(0.075, -0.095, cz + 0.185), rot_deg=(-14, -18, 0), scale=(0.045, 0.020, 0.105)),
        gcw.add_prim("sphere", "SnowHeadSphere", snow, loc=(0.0, 0.0, cz + 0.305), radius=0.105, segments=18, ring_count=10),
        gcw.add_prim("cone", "SnowCarrotNose", carrot, loc=(0.0, -0.138, cz + 0.305), rot_deg=(90, 0, 0), radius1=0.022, radius2=0.004, depth=0.088, vertices=10),
        gcw.add_prim("sphere", "SnowEyeL", coal, loc=(-0.036, -0.098, cz + 0.332), radius=0.013, segments=8, ring_count=6),
        gcw.add_prim("sphere", "SnowEyeR", coal, loc=(0.036, -0.098, cz + 0.332), radius=0.013, segments=8, ring_count=6),
        # Dapper mini charcoal top hat + gold hatband perched cleanly on snowman head!
        gcw.add_prim("cyl", "SnowTopHatBrim", coal, loc=(0.0, 0.0, cz + 0.398), radius=0.118, depth=0.016, vertices=20),
        gcw.add_prim("cyl", "SnowTopHatBand", gold, loc=(0.0, 0.0, cz + 0.418), radius=0.082, depth=0.022, vertices=18),
        gcw.add_prim("cyl", "SnowTopHatCrown", coal, loc=(0.0, 0.0, cz + 0.462), radius=0.078, depth=0.078, vertices=18),
    ]
    gcw.export_static_glb(parts, "chicken_hat_snowman_tophat.glb", "ChickenHatSnowmanTophat_AO", 512, 0.24, join_all=True)


def build_chicken_alpine_knit_beanie():
    """6. chicken_hat_alpine_knit_beanie.glb — 48th Chicken Hat: Chunky ice-blue knit pom-pom beanie w/ miniature brass ski goggles at cz=0.990!"""
    gcw.clear_scene()
    ice_knit = gcw.gmat("ChBeanie_IceKnit", (0.36, 0.78, 0.98), roughness=0.68)
    cream = gcw.gmat("ChBeanie_CreamRib", (0.99, 0.96, 0.90), roughness=0.72)
    red_strap = gcw.gmat("ChBeanie_StrapRed", (0.88, 0.24, 0.24), roughness=0.52)
    brass = gcw.gmat("ChBeanie_GoggleBrass", (0.96, 0.78, 0.28), roughness=0.22, metallic=0.84)
    lens = gcw.gmat("ChBeanie_GoggleLens", (0.36, 0.94, 1.0), roughness=0.12, metallic=0.45, emission_srgb=(0.30, 0.88, 1.0), emission_strength=1.5)
    cz = 0.990

    parts = [
        gcw.add_prim("torus", "BeanieCreamCuff", cream, loc=(0.0, 0.0, cz + 0.092), major_radius=0.225, minor_radius=0.054, major_segments=26, minor_segments=10),
        gcw.add_prim("sphere", "BeanieDome", ice_knit, loc=(0.0, 0.0, cz + 0.165), scale=(0.222, 0.222, 0.185), segments=24, ring_count=12),
        gcw.add_prim("torus", "BeanieStripe", cream, loc=(0.0, 0.0, cz + 0.215), major_radius=0.182, minor_radius=0.022, major_segments=24, minor_segments=8),
        # Oversized fluffy cream wool pom-pom perched on top
        gcw.add_prim("sphere", "BeaniePomPom", cream, loc=(0.0, 0.0, cz + 0.365), radius=0.072, segments=16, ring_count=10),
        # Miniature red-strapped alpine ski goggles resting snugly on brow cuff!
        gcw.add_prim("torus", "BeanieGoggleStrap", red_strap, loc=(0.0, 0.0, cz + 0.145), major_radius=0.228, minor_radius=0.016, major_segments=24, minor_segments=8),
        gcw.add_prim("cyl", "BeanieFrameL", brass, loc=(-0.068, -0.224, cz + 0.152), rot_deg=(84, 0, -10), radius=0.048, depth=0.032, vertices=16),
        gcw.add_prim("cyl", "BeanieFrameR", brass, loc=(0.068, -0.224, cz + 0.152), rot_deg=(84, 0, 10), radius=0.048, depth=0.032, vertices=16),
        gcw.add_prim("sphere", "BeanieLensL", lens, loc=(-0.068, -0.238, cz + 0.152), scale=(0.038, 0.018, 0.036), segments=12, ring_count=8),
        gcw.add_prim("sphere", "BeanieLensR", lens, loc=(0.068, -0.238, cz + 0.152), scale=(0.038, 0.018, 0.036), segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "chicken_hat_alpine_knit_beanie.glb", "ChickenHatAlpineKnitBeanie_AO", 512, 0.24, join_all=True)


def build_alpine_snow_pine():
    """7. ghibli_alpine_snow_pine.glb — Layered Ghibli Alpine Spruce/Pine Tree (~4.9m unit height) w/ thick sculpted snow blankets & rooted cedar trunk."""
    gcw.clear_scene()
    trunk_mat = gcw.gmat("AlpPine_CedarTrunk", (0.40, 0.24, 0.14), roughness=0.78)
    pine_mat = gcw.gmat("AlpPine_SpruceNeedles", (0.10, 0.34, 0.22), roughness=0.66)
    snow_mat = gcw.gmat("AlpPine_FreshSnow", (0.96, 0.98, 1.0), roughness=0.46)

    parts = [
        # Tapered cedar trunk rooted cleanly below z=0 (-0.30m) so slanted hillside placement has zero gap
        gcw.add_prim("cone", "AlpPineTrunk", trunk_mat, loc=(0.0, 0.0, 1.55), radius1=0.42, radius2=0.14, depth=3.70, vertices=12),
    ]
    # 4 tiered pine bough cones + thick seamless snow cap cones seated right onto each branch layer
    tiers = [
        (1.65, 1.62, 1.48),
        (2.55, 1.32, 1.30),
        (3.40, 1.00, 1.10),
        (4.18, 0.68, 0.92),
    ]
    for idx, (tz, r_base, h_cone) in enumerate(tiers):
        parts.append(gcw.add_prim("cone", f"AlpPineBough_{idx}", pine_mat, loc=(0.0, 0.0, tz), radius1=r_base, radius2=r_base * 0.12, depth=h_cone, vertices=14))
        # Rounded overlapping snow layer resting directly on upper slope + eaves of each pine tier!
        parts.append(gcw.add_prim("cone", f"AlpPineSnowCap_{idx}", snow_mat, loc=(0.0, 0.0, tz + h_cone * 0.16), radius1=r_base * 0.94, radius2=r_base * 0.10, depth=h_cone * 0.78, vertices=14))
        for si in range(6):
            ang = (si / 6.0) * math.tau + idx * 0.45
            sr = r_base * 0.76
            parts.append(gcw.add_prim("sphere", f"AlpPineSnowClump_{idx}_{si}", snow_mat, loc=(math.cos(ang) * sr, math.sin(ang) * sr, tz - h_cone * 0.18), radius=0.18 * (1.0 - idx * 0.12), segments=8, ring_count=6))

    parts.append(gcw.add_prim("sphere", "AlpPineSnowCrown", snow_mat, loc=(0.0, 0.0, 4.78), radius=0.22, segments=10, ring_count=8))
    gcw.export_static_glb(parts, "ghibli_alpine_snow_pine.glb", "GhibliAlpineSnowPine_AO", 512, 0.35, join_all=True)


def build_alpine_snow_chalet():
    """8. ghibli_alpine_snow_chalet.glb — Cozy Ghibli Alpine Winter Chalet w/ cobblestone base, timber walls, steep snow-laden gable roof, stone chimney & glowing amber windows."""
    gcw.clear_scene()
    stone = gcw.gmat("Chalet_AlpineStone", (0.56, 0.60, 0.68), roughness=0.80)
    timber = gcw.gmat("Chalet_WarmTimber", (0.42, 0.26, 0.15), roughness=0.66)
    plaster = gcw.gmat("Chalet_CreamWall", (0.96, 0.93, 0.86), roughness=0.64)
    roof_slate = gcw.gmat("Chalet_SlateRoof", (0.20, 0.30, 0.46), roughness=0.52)
    snow = gcw.gmat("Chalet_ThickSnow", (0.96, 0.98, 1.0), roughness=0.45)
    warm_win = gcw.gmat("Chalet_HearthGlow", (1.0, 0.86, 0.42), roughness=0.16, emission_srgb=(1.0, 0.80, 0.30), emission_strength=2.4)

    parts = [
        # Deeply grounded cobblestone base plinth (z = -0.35..0.60m)
        gcw.add_prim("cube", "ChaletBasePlinth", stone, loc=(0.0, 0.0, 0.12), scale=(5.30, 4.90, 0.96)),
        # Ground & loft stories w/ timber framing + closed bmesh gable prism!
        gcw.add_prim("cube", "ChaletMainWalls", plaster, loc=(0.0, 0.0, 1.72), scale=(4.65, 4.25, 2.30)),
        gcw.add_prim("cube", "ChaletCornerBeamFL", timber, loc=(-2.26, -2.06, 1.72), scale=(0.28, 0.28, 2.36)),
        gcw.add_prim("cube", "ChaletCornerBeamFR", timber, loc=(2.26, -2.06, 1.72), scale=(0.28, 0.28, 2.36)),
        gcw.add_prim("cube", "ChaletCornerBeamBL", timber, loc=(-2.26, 2.06, 1.72), scale=(0.28, 0.28, 2.36)),
        gcw.add_prim("cube", "ChaletCornerBeamBR", timber, loc=(2.26, 2.06, 1.72), scale=(0.28, 0.28, 2.36)),
        _make_gable_prism("ChaletGablePrism", plaster, half_w=2.34, y0=-2.12, y1=2.12, z_base=2.86, z_peak=5.40),
        # Steep alpine slate pitched roof + sculpted thick white winter snow blankets & ridge beam!
        gcw.add_prim("cube", "ChaletRoofL", roof_slate, loc=(-1.46, 0.0, 4.12), rot_deg=(0, -48, 0), scale=(3.60, 4.95, 0.24)),
        gcw.add_prim("cube", "ChaletRoofR", roof_slate, loc=(1.46, 0.0, 4.12), rot_deg=(0, 48, 0), scale=(3.60, 4.95, 0.24)),
        gcw.add_prim("cube", "ChaletSnowRoofL", snow, loc=(-1.48, 0.0, 4.30), rot_deg=(0, -48, 0), scale=(3.52, 4.88, 0.26)),
        gcw.add_prim("cube", "ChaletSnowRoofR", snow, loc=(1.48, 0.0, 4.30), rot_deg=(0, 48, 0), scale=(3.52, 4.88, 0.26)),
        gcw.add_prim("cyl", "ChaletSnowRidge", snow, loc=(0.0, 0.0, 5.56), rot_deg=(90, 0, 0), radius=0.28, depth=4.88, vertices=12),
        # Cozy stone fireplace chimney + thick snow cap
        gcw.add_prim("cube", "ChaletChimney", stone, loc=(1.45, 0.85, 4.85), scale=(0.76, 0.76, 2.25)),
        gcw.add_prim("sphere", "ChaletChimneySnow", snow, loc=(1.45, 0.85, 6.02), scale=(0.52, 0.52, 0.24), segments=12, ring_count=6),
        # Front oak doorway, snow porch hood & warm hearth glow windows!
        gcw.add_prim("cube", "ChaletFrontDoor", timber, loc=(0.0, -2.14, 1.48), scale=(1.12, 0.16, 1.80)),
        gcw.add_prim("cube", "ChaletPorchRoof", snow, loc=(0.0, -2.55, 2.55), rot_deg=(-18, 0, 0), scale=(1.90, 0.98, 0.22)),
        gcw.add_prim("cube", "ChaletWinFL", warm_win, loc=(-1.42, -2.14, 1.65), scale=(0.82, 0.14, 0.88)),
        gcw.add_prim("cube", "ChaletWinFR", warm_win, loc=(1.42, -2.14, 1.65), scale=(0.82, 0.14, 0.88)),
        gcw.add_prim("cube", "ChaletLoftWin", warm_win, loc=(0.0, -2.13, 3.68), scale=(0.94, 0.14, 0.92)),
        gcw.add_prim("cube", "ChaletWinSideL", warm_win, loc=(-2.34, 0.0, 1.68), scale=(0.14, 1.15, 0.88)),
        gcw.add_prim("cube", "ChaletWinSideR", warm_win, loc=(2.34, 0.0, 1.68), scale=(0.14, 1.15, 0.88)),
        # Stacked firewood pile tucked cleanly beside porch
        gcw.add_prim("cyl", "ChaletLog1", timber, loc=(-1.55, -2.36, 0.72), rot_deg=(0, 90, 0), radius=0.14, depth=0.90, vertices=10),
        gcw.add_prim("cyl", "ChaletLog2", timber, loc=(-1.55, -2.36, 0.96), rot_deg=(0, 90, 0), radius=0.14, depth=0.88, vertices=10),
    ]
    gcw.export_static_glb(parts, "ghibli_alpine_snow_chalet.glb", "GhibliAlpineSnowChalet_AO", 1024, 0.55, join_all=True)


def build_frost_crystal_shrine():
    """9. ghibli_frost_crystal_shrine.glb — Round 48 Interactive Landmark: Snow-capped alpine stone Torii archway over steaming turquoise ice pool & spinning FrostCrystalCore."""
    gcw.clear_scene()
    stone = gcw.gmat("FrostShrine_Stone", (0.72, 0.78, 0.86), roughness=0.72)
    torii_slate = gcw.gmat("FrostShrine_Slate", (0.20, 0.34, 0.52), roughness=0.48)
    snow = gcw.gmat("FrostShrine_Snow", (0.96, 0.98, 1.0), roughness=0.44)
    ice_pool = gcw.gmat("FrostShrine_IcePool", (0.28, 0.88, 0.98), roughness=0.12, metallic=0.18, emission_srgb=(0.24, 0.84, 1.0), emission_strength=1.45)
    crystal = gcw.gmat("FrostShrine_CrystalGlow", (0.52, 0.95, 1.0), roughness=0.08, metallic=0.25, emission_srgb=(0.45, 0.92, 1.0), emission_strength=3.0)
    gold = gcw.gmat("FrostShrine_Brass", (0.98, 0.82, 0.34), roughness=0.20, metallic=0.84)

    body_parts = [
        # Deeply grounded octagonal winter stone dais & turquoise geothermal pool
        gcw.add_prim("cyl", "FrostDaisLow", stone, loc=(0.0, 0.0, 0.25), radius=4.15, depth=0.95, vertices=8),
        gcw.add_prim("cyl", "FrostDaisTop", stone, loc=(0.0, 0.0, 0.85), radius=3.30, depth=0.45, vertices=8),
        gcw.add_prim("cyl", "FrostBasinWater", ice_pool, loc=(0.0, 0.0, 1.04), radius=2.15, depth=0.14, vertices=24),
        gcw.add_prim("torus", "FrostBasinRim", snow, loc=(0.0, 0.0, 1.12), major_radius=2.24, minor_radius=0.22, major_segments=24, minor_segments=8),
        # Twin snow-draped alpine stone Torii pillars + curved slate kasagi top beam!
        gcw.add_prim("cyl", "FrostPillarL", stone, loc=(-2.35, 0.0, 3.35), radius=0.34, depth=4.90, vertices=14),
        gcw.add_prim("cyl", "FrostPillarR", stone, loc=(2.35, 0.0, 3.35), radius=0.34, depth=4.90, vertices=14),
        gcw.add_prim("cube", "FrostBeamLow", torii_slate, loc=(0.0, 0.0, 4.75), scale=(5.40, 0.48, 0.36)),
        gcw.add_prim("cube", "FrostBeamTop", torii_slate, loc=(0.0, 0.0, 5.75), scale=(6.60, 0.72, 0.44)),
        gcw.add_prim("cube", "FrostBeamSnowTop", snow, loc=(0.0, 0.0, 6.06), scale=(6.45, 0.66, 0.28)),
        # Flanking snow-capped stone lanterns
        gcw.add_prim("cyl", "FrostLanternPostL", stone, loc=(-3.10, -2.10, 1.55), radius=0.24, depth=1.65, vertices=8),
        gcw.add_prim("sphere", "FrostLanternGlowL", crystal, loc=(-3.10, -2.10, 2.55), radius=0.30, segments=12, ring_count=8),
        gcw.add_prim("cone", "FrostLanternCapL", snow, loc=(-3.10, -2.10, 2.95), radius1=0.48, radius2=0.06, depth=0.38, vertices=8),
        gcw.add_prim("cyl", "FrostLanternPostR", stone, loc=(3.10, -2.10, 1.55), radius=0.24, depth=1.65, vertices=8),
        gcw.add_prim("sphere", "FrostLanternGlowR", crystal, loc=(3.10, -2.10, 2.55), radius=0.30, segments=12, ring_count=8),
        gcw.add_prim("cone", "FrostLanternCapR", snow, loc=(3.10, -2.10, 2.95), radius1=0.48, radius2=0.06, depth=0.38, vertices=8),
    ]

    # Pivoted floating Crystal Core centered in archway (world_builder spins it!)
    c_z = 2.95
    core_parts = [
        gcw.add_prim("cone", "FrostCrystalTop", crystal, loc=(0.0, 0.0, c_z + 0.56), rot_deg=(0, 0, 45), radius1=0.56, radius2=0.02, depth=1.12, vertices=6),
        gcw.add_prim("cone", "FrostCrystalBot", crystal, loc=(0.0, 0.0, c_z - 0.56), rot_deg=(180, 0, 45), radius1=0.56, radius2=0.02, depth=1.12, vertices=6),
        gcw.add_prim("torus", "FrostCrystalHalo", gold, loc=(0.0, 0.0, c_z), rot_deg=(68, 18, 0), major_radius=0.86, minor_radius=0.048, major_segments=24, minor_segments=8),
    ]
    body_obj = gcw.join_parts(body_parts, "FrostCrystalShrineBody", pivot=(0.0, 0.0, 0.0))
    core_obj = gcw.join_parts(core_parts, "FrostCrystalCore", pivot=(0.0, 0.0, c_z))
    gcw.export_static_glb([body_obj, core_obj], "ghibli_frost_crystal_shrine.glb", "GhibliFrostCrystalShrine_AO", 1024, 0.60, join_all=False)


def main():
    if "--outfits-only" in sys.argv:
        build_nausicaa_winter_cloak_female()
        build_howl_alpine_coat_male()
        print("[ROUND48] Re-exported Round 48 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_alpine_ski_pack()
        build_frost_ushanka_crown()
        print("[ROUND48] Re-exported Round 48 hero accessories cleanly!")
        return
    build_nausicaa_winter_cloak_female()
    build_howl_alpine_coat_male()
    build_alpine_ski_pack()
    build_frost_ushanka_crown()
    build_chicken_snowman_tophat()
    build_chicken_alpine_knit_beanie()
    build_alpine_snow_pine()
    build_alpine_snow_chalet()
    build_frost_crystal_shrine()
    print("[ROUND48] ALL 9 STUDIO GHIBLI NORTHERN SNOWY ALPINE ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
