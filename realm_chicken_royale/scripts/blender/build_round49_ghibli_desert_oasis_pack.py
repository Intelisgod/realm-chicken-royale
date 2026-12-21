# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 49 Studio Ghibli Golden Dunes & Mirage Oasis Pack (Blender 5.3.1 OptiX)
Builds & exports 9 brand-new Studio Ghibli desert & oasis biome 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/KushanaDesertNomad.glb    — 22nd Female Outfit: Warm ivory & terracotta desert wind-nomad silk dress, contoured turquoise-gold sash tabard, ruby brow circlet & dark-auburn braids (21 HeroRig anims)
  2. assets/models/heroes_male/ArrenOasisWanderer.glb      — 21st Male Outfit: Sunlit linen desert tunic, contoured lapis-and-gold open vest, crimson head-bandana wrap & brass compass belt (21 HeroRig anims)
  3. assets/models/custom/acc_back_desert_carpet_pack.glb  — 29th Back Acc: Rolled crimson-gold magic flying carpet w/ golden tassels, leather canteen & glowing oasis lantern (desertpack_*)
  4. assets/models/custom/acc_head_desert_veil_turban.glb  — 29th Hero Headgear: Layered ivory-and-teal royal desert silk turban w/ golden crescent, turquoise jewel & heron plume (desertturban_*)
  5. assets/models/custom/chicken_hat_desert_fez.glb       — 49th Chicken Hat: Velvety crimson-saffron sultan fez w/ gold trim, dangling silk tassel & glowing mini genie lamp (cz=0.990)
  6. assets/models/custom/chicken_hat_cactus_blossom.glb   — 50th CHICKEN HAT MILESTONE!: Smiling terracotta potted saguaro cactus w/ cheering mini arms & glowing sakura cactus blossom (cz=0.990)
  7. assets/models/custom/ghibli_oasis_date_palm.glb       — Desert Biome Tree: Gently arched segmented date palm w/ honey-date clusters & 9 sweeping emerald-jade palm fronds (~5.4m unit height)
  8. assets/models/custom/ghibli_desert_adobe_pavilion.glb — Desert Architecture: Sun-baked terracotta adobe bazaar pavilion w/ striped turquoise-cream awning, domed wind-catcher cupola & spice urns
  9. assets/models/custom/ghibli_mirage_oasis_shrine.glb   — Interactive Landmark #21: Emerald Mirage Oasis Shrine w/ turquoise spring basin, 4 sandstone arches, golden cupola & spinning MirageSunCrystal!
"""

import math
import os
import sys
import bmesh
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
    print(f"[ROUND49] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_kushana_desert_nomad_female():
    """1. heroes_female/KushanaDesertNomad.glb — 22nd Female Outfit: Warm sun-ivory & terracotta desert nomad silk dress, contoured turquoise-gold sash panel & ruby circlet."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Miyazaki desert oasis palette: rich sunset terracotta silk, sunlit sand-ivory trim, turquoise oasis sash, burnished desert gold, chestnut-auburn hair & luminous turquoise gem!
    roster._set_mat_color(mats["primary"], (0.86, 0.40, 0.24), roughness=0.52, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.93, 0.80), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.14, 0.68, 0.72), roughness=0.46, metallic=0.06)
    roster._set_mat_color(mats["leather"], (0.48, 0.28, 0.14), roughness=0.52, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.34, 0.18, 0.12), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.28, 0.14, 0.10), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.22, 0.92, 0.88), roughness=0.14, metallic=0.35)

    head_obj = ch.build_cute_head_and_face(mats)

    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.14, scale_y=1.01)]
    hair_parts.extend(roster._build_bangs(mats, "curved", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"KushSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.046, HEAD_Z + 0.058),
                (sgn * 0.224, -0.038, HEAD_Z - 0.055),
                (sgn * 0.206, -0.026, HEAD_Z - 0.160),
            ],
            [0.050, 0.046, 0.034], n_seg=12, aspect_y=0.78,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Twin braided nomad locks with turquoise silk hair-ties framing shoulders
    braid_parts = []
    for sgn in (-1.0, 1.0):
        for bi in range(6):
            t = bi / 5.0
            bx = sgn * (0.202 + t * 0.036)
            by = 0.075 + t * 0.032
            bz = HEAD_Z - 0.070 - t * 0.245
            braid_parts.append(ch.add_prim(
                "sphere", f"KushBraid_{sgn}_{bi}", mats["hair"],
                loc=(bx, by, bz), scale=(0.048 - t * 0.006, 0.044 - t * 0.005, 0.048),
                segments=12, ring_count=8,
            ))
        braid_parts.append(ch.add_prim(
            "torus", f"KushTie_{sgn}", mats["cape"],
            loc=(sgn * 0.236, 0.105, HEAD_Z - 0.300),
            major_radius=0.036, minor_radius=0.013, major_segments=14, minor_segments=8,
        ))
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Ornate desert princess golden forehead circlet + turquoise oasis teardrop gem ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.add_prim("torus", "KushCirclet", mats["bronze"], loc=(0.0, -0.008, HEAD_Z + 0.128), rot_deg=(10, 0, 0), scale=(1.02, 0.94, 0.85), major_radius=0.228, minor_radius=0.015, major_segments=28, minor_segments=8),
        ch.add_prim("sphere", "KushBrowSetting", mats["bronze"], loc=(0.0, -0.222, HEAD_Z + 0.095), scale=(0.042, 0.018, 0.048), segments=14, ring_count=8),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.235, HEAD_Z + 0.095), scale=(0.028, 0.016, 0.036), segments=12, ring_count=8)

    t_mesh = [
        ch.build_lathe_shell("KushNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("KushDress", mats["primary"], [
            (0.118, 1.095),
            (0.180, 1.032),
            (0.194, 0.920),
            (0.178, 0.815),
            (0.242, 0.680),
            (0.312, 0.525),
            (0.348, 0.415),
            (0.334, 0.390),
        ], n_seg=32, scale_y=0.90),
        # Contoured turquoise-and-gold woven oasis front tabard panel hugging skirt seamlessly!
        ch.build_contoured_cloth_panel(
            "KushOasisTabard", mats["cape"],
            [(0.180, 0.810), (0.242, 0.680), (0.312, 0.525), (0.336, 0.445)],
            ang_start_deg=-30.0, ang_end_deg=30.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.015, n_arc=12, hem_round_deg=9.0,
        ),
        # Sun-gold scalloped desert shawl collar & turquoise brooch clasp
        ch.add_prim("torus", "KushShawlCollar", mats["primary_light"], loc=(0.0, 0.0, 1.074), scale=(1.04, 0.92, 0.72), major_radius=0.140, minor_radius=0.030, major_segments=26, minor_segments=10),
        ch.add_prim("sphere", "KushNeckGem", mats["gem"], loc=(0.0, -0.156, 1.032), scale=(0.026, 0.016, 0.032), segments=12, ring_count=8),
        # Layered golden coin waist belt + caramel leather strap + sunlit ivory skirt hem
        ch.add_prim("torus", "KushWaistBelt", mats["leather"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.90, 0.84), major_radius=0.192, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("torus", "KushGoldChain", mats["bronze"], loc=(0.0, 0.0, 0.788), scale=(1.02, 0.91, 0.78), major_radius=0.200, minor_radius=0.012, major_segments=28, minor_segments=8),
        ch.add_prim("sphere", "KushBeltGem", mats["gem"], loc=(0.0, -0.190, 0.812), scale=(0.032, 0.018, 0.032), segments=12, ring_count=8),
        ch.add_prim("torus", "KushHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.405), scale=(1.0, 0.90, 0.76), major_radius=0.342, minor_radius=0.022, major_segments=32, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.46, top_w=0.15, bot_w=0.25, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary_light", "primary", "bronze", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "primary_light", "cape", "leather", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "KushanaDesertNomad.glb", "Ghibli_KushanaDesertNomad_AO")


def build_arren_oasis_wanderer_male():
    """2. heroes_male/ArrenOasisWanderer.glb — 21st Male Outfit: Sunlit linen desert tunic, contoured lapis-and-gold open vest, crimson brow wrap & compass belt."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Earthsea/Desert Oasis palette: deep sunlit lapis vest, crisp desert-cream linen tunic, sunset-crimson scarf wrap, chestnut leather boots, warm espresso hair & golden amber gem!
    roster._set_mat_color(mats["primary"], (0.16, 0.40, 0.68), roughness=0.54, metallic=0.05)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.94, 0.83), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.28, 0.22), roughness=0.52, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.44, 0.26, 0.14), roughness=0.54, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.24, 0.15, 0.11), roughness=0.44, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.20, 0.12, 0.09), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.0, 0.80, 0.26), roughness=0.16, metallic=0.50)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, _tiara_unused, _gem_unused = rboy.build_chibi_boy_hair_and_circlet(mats, hair_style="prince_crop", include_tiara=False)

    # Woven crimson desert traveler brow headband + brass sun-crest pin ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.add_prim("torus", "ArrenHeadWrap", mats["cape"], loc=(0.0, -0.005, HEAD_Z + 0.130), rot_deg=(8, 0, 0), scale=(1.02, 0.95, 0.86), major_radius=0.232, minor_radius=0.024, major_segments=28, minor_segments=10),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.242, HEAD_Z + 0.108), scale=(0.028, 0.016, 0.028), segments=12, ring_count=8)

    t_mesh = [
        ch.build_lathe_shell("ArrMNck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        # Sunlit cream desert linen tunic
        ch.build_lathe_shell("ArrenTunic", mats["primary_light"], [
            (0.120, 1.095),
            (0.190, 1.032),
            (0.204, 0.915),
            (0.214, 0.785),
            (0.264, 0.625),
            (0.288, 0.505),
            (0.274, 0.485),
        ], n_seg=32, scale_y=0.90),
        # Contoured lapis-blue desert nomad open vest hugging tunic seamlessly!
        ch.build_contoured_cloth_panel(
            "ArrenVest", mats["primary"],
            [(0.174, 1.055), (0.192, 1.020), (0.205, 0.915), (0.215, 0.785), (0.228, 0.735)],
            ang_start_deg=18.0, ang_end_deg=342.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.016, n_arc=26,
        ),
        # Warm sunset-crimson desert keffiyeh neck scarf + contoured trailing chest tail
        ch.add_prim("torus", "ArrenScarf", mats["cape"], loc=(0.0, 0.0, 1.076), scale=(1.05, 0.94, 0.78), major_radius=0.148, minor_radius=0.036, major_segments=26, minor_segments=10),
        ch.build_contoured_cloth_panel(
            "ArrenScarfTail", mats["cape"],
            [(0.184, 1.045), (0.196, 1.005), (0.206, 0.915), (0.213, 0.810)],
            ang_start_deg=-14.0, ang_end_deg=14.0, scale_y=0.90,
            r_inner_pad=0.002, thickness=0.020, n_arc=8, hem_round_deg=4.0,
        ),
        # Leather nomad sash belt + brass desert compass buckle + lapis hem border!
        ch.add_prim("torus", "ArrenBelt", mats["leather"], loc=(0.0, 0.0, 0.755), scale=(1.0, 0.90, 0.80), major_radius=0.226, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("sphere", "ArrenCompassBuckle", mats["gem"], loc=(0.0, -0.218, 0.755), scale=(0.040, 0.022, 0.040), segments=14, ring_count=8),
        ch.add_prim("cube", "ArrenPouchR", mats["leather"], loc=(0.205, -0.055, 0.745), scale=(0.068, 0.090, 0.088)),
        ch.add_prim("torus", "ArrenHemTrim", mats["primary"], loc=(0.0, 0.0, 0.502), scale=(1.0, 0.90, 0.78), major_radius=0.282, minor_radius=0.022, major_segments=30, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.45, top_w=0.15, bot_w=0.25, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = rboy.build_chibi_boy_arms(mats, "primary_light", "bronze", "skin")
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, "primary", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "ArrenOasisWanderer.glb", "Ghibli_ArrenOasisWanderer_AO")


def build_desert_carpet_pack():
    """3. acc_back_desert_carpet_pack.glb — 29th Back Acc: Rolled crimson-gold magic flying carpet, woven oasis canteen & glowing brass lantern (desertpack_*)."""
    gcw.clear_scene()
    crimson = gcw.gmat("desertpack_CarpetRed", (0.86, 0.22, 0.22), roughness=0.56)
    teal = gcw.gmat("desertpack_OasisTeal", (0.14, 0.68, 0.72), roughness=0.50)
    gold = gcw.gmat("desertpack_GoldThread", (0.98, 0.80, 0.26), roughness=0.22, metallic=0.86)
    leather = gcw.gmat("desertpack_Leather", (0.48, 0.28, 0.14), roughness=0.56)
    glow = gcw.gmat("desertpack_LanternGlow", (0.34, 0.96, 0.92), roughness=0.14, emission_srgb=(0.28, 0.94, 0.90), emission_strength=2.5)

    parts = [
        # Flush leather back harness pad at Y_bl=0.0 (beveled!)
        gcw.add_prim("cube", "DesPackBackPad", leather, loc=(0.0, 0.024, 0.015), scale=(0.24, 0.048, 0.26), bevel=0.014),
        # Horizontal rolled Magic Flying Carpet across upper back w/ gold bands & teal weave stripes!
        gcw.add_prim("cyl", "DesCarpetRoll", crimson, loc=(0.0, 0.110, 0.125), rot_deg=(0, 90, 0), radius=0.072, depth=0.46, vertices=20),
        gcw.add_prim("torus", "DesCarpetBandL", gold, loc=(-0.155, 0.110, 0.125), rot_deg=(0, 90, 0), major_radius=0.074, minor_radius=0.013, major_segments=18, minor_segments=8),
        gcw.add_prim("torus", "DesCarpetBandR", gold, loc=(0.155, 0.110, 0.125), rot_deg=(0, 90, 0), major_radius=0.074, minor_radius=0.013, major_segments=18, minor_segments=8),
        gcw.add_prim("torus", "DesCarpetCenter", teal, loc=(0.0, 0.110, 0.125), rot_deg=(0, 90, 0), major_radius=0.075, minor_radius=0.020, major_segments=18, minor_segments=8),
        # Dangling golden tassels from both carpet ends!
        gcw.add_prim("cone", "DesTasselL", gold, loc=(-0.235, 0.115, 0.035), rot_deg=(0, 0, 0), radius1=0.026, radius2=0.008, depth=0.085, vertices=10),
        gcw.add_prim("cone", "DesTasselR", gold, loc=(0.235, 0.115, 0.035), rot_deg=(0, 0, 0), radius1=0.026, radius2=0.008, depth=0.085, vertices=10),
        # Woven nomad rucksack pouch + round water canteen on left + glowing oasis brass lantern on right!
        gcw.add_prim("cube", "DesSatchel", teal, loc=(0.0, 0.092, -0.045), scale=(0.25, 0.125, 0.22), bevel=0.032),
        gcw.add_prim("sphere", "DesCanteen", leather, loc=(-0.165, 0.100, -0.060), scale=(0.068, 0.048, 0.072), segments=14, ring_count=10),
        gcw.add_prim("cyl", "DesCanteenNeck", gold, loc=(-0.165, 0.100, 0.015), radius=0.018, depth=0.036, vertices=10),
        gcw.add_prim("sphere", "DesLanternOrb", glow, loc=(0.168, 0.115, -0.065), scale=(0.056, 0.056, 0.072), segments=14, ring_count=10),
        gcw.add_prim("cone", "DesLanternCap", gold, loc=(0.168, 0.115, 0.010), radius1=0.058, radius2=0.012, depth=0.052, vertices=12),
        gcw.add_prim("cyl", "DesLanternBase", gold, loc=(0.168, 0.115, -0.135), radius=0.048, depth=0.022, vertices=12),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.108, flush clavicle wrap!)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"DesCStrap_{sgn}", leather, [
            (sgn * 0.108, 0.020, 0.080),
            (sgn * 0.108, -0.030, 0.108),
            (sgn * 0.108, -0.072, 0.084),
            (sgn * 0.108, -0.096, 0.054),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"DesStrapBuckle_{sgn}", gold, loc=(sgn * 0.108, 0.026, 0.082), radius=0.018, segments=10, ring_count=6))
    gcw.export_static_glb(parts, "acc_back_desert_carpet_pack.glb", "DesertCarpetPack_AO", 512, 0.26, join_all=True)


def build_desert_veil_turban():
    """4. acc_head_desert_veil_turban.glb — 29th Hero Headgear: Layered ivory-and-teal royal desert silk turban w/ gold crescent, glowing turquoise gem & heron plume (desertturban_*)."""
    gcw.clear_scene()
    silk_iv = gcw.gmat("desertturban_IvorySilk", (0.99, 0.95, 0.85), roughness=0.48)
    silk_tl = gcw.gmat("desertturban_OasisTeal", (0.14, 0.68, 0.72), roughness=0.44)
    gold = gcw.gmat("desertturban_RoyalGold", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.86)
    gem = gcw.gmat("desertturban_MirageGem", (0.28, 0.96, 0.92), roughness=0.12, metallic=0.25, emission_srgb=(0.24, 0.94, 0.90), emission_strength=2.2)

    parts = [
        # Layered sculpted turban dome + criss-cross wrapped silk folds (covers crown cleanly!)
        gcw.add_prim("sphere", "TurbanCoreDome", silk_tl, loc=(0.0, 0.0, 0.108), scale=(0.205, 0.202, 0.150), segments=24, ring_count=12),
        gcw.add_prim("torus", "TurbanWrapLow", silk_iv, loc=(0.0, 0.0, 0.044), scale=(1.04, 1.02, 1.08), major_radius=0.198, minor_radius=0.046, major_segments=28, minor_segments=10),
        gcw.add_prim("torus", "TurbanWrapDiagL", silk_iv, loc=(-0.015, 0.0, 0.088), rot_deg=(0, 22, 0), scale=(1.02, 1.00, 0.95), major_radius=0.186, minor_radius=0.042, major_segments=26, minor_segments=10),
        gcw.add_prim("torus", "TurbanWrapDiagR", silk_tl, loc=(0.015, 0.0, 0.095), rot_deg=(0, -22, 0), scale=(1.02, 1.00, 0.95), major_radius=0.184, minor_radius=0.040, major_segments=26, minor_segments=10),
        gcw.add_prim("torus", "TurbanGoldBand", gold, loc=(0.0, 0.0, 0.036), major_radius=0.205, minor_radius=0.014, major_segments=28, minor_segments=8),
        # Golden front brooch + crescent crest + glowing oasis sapphire gem facing -Y (front)!
        gcw.add_prim("sphere", "TurbanBroochBase", gold, loc=(0.0, -0.222, 0.102), scale=(0.052, 0.022, 0.062), segments=14, ring_count=10),
        gcw.add_prim("sphere", "TurbanBroochGem", gem, loc=(0.0, -0.238, 0.102), scale=(0.032, 0.020, 0.040), segments=14, ring_count=8),
        # Sweeping ivory-and-gold desert heron plume rising gracefully from brooch!
        ch.build_loft_tube("TurbanPlume", silk_iv, [
            (0.0, -0.220, 0.135),
            (0.018, -0.208, 0.225),
            (0.055, -0.165, 0.305),
            (0.095, -0.110, 0.345),
        ], [0.022, 0.042, 0.032, 0.010], n_seg=10, aspect_y=0.45),
    ]
    gcw.export_static_glb(parts, "acc_head_desert_veil_turban.glb", "DesertVeilTurban_AO", 512, 0.24, join_all=True)


def build_chicken_desert_fez():
    """5. chicken_hat_desert_fez.glb — 49th Chicken Hat: Velvety saffron-crimson sultan fez w/ gold rim, silk tassel & glowing mini genie lamp (cz=0.990)."""
    gcw.clear_scene()
    crimson = gcw.gmat("ChFez_CrimsonVelvet", (0.86, 0.18, 0.20), roughness=0.58)
    gold = gcw.gmat("ChFez_RoyalGold", (0.98, 0.80, 0.26), roughness=0.22, metallic=0.86)
    teal = gcw.gmat("ChFez_SilkTeal", (0.16, 0.76, 0.78), roughness=0.44)
    glow = gcw.gmat("ChFez_LampGlow", (0.38, 0.96, 1.0), roughness=0.14, emission_srgb=(0.30, 0.94, 1.0), emission_strength=2.6)
    cz = 0.990

    parts = [
        # Snug plush dome cap base & tapered crimson sultan fez crown covering chicken top cleanly
        gcw.add_prim("cyl", "FezBaseRim", gold, loc=(0.0, 0.0, cz + 0.078), radius=0.235, depth=0.046, vertices=26),
        gcw.add_prim("cone", "FezCrown", crimson, loc=(0.0, 0.0, cz + 0.215), radius1=0.228, radius2=0.172, depth=0.245, vertices=26),
        gcw.add_prim("torus", "FezGoldBand", gold, loc=(0.0, 0.0, cz + 0.125), major_radius=0.218, minor_radius=0.018, major_segments=26, minor_segments=8),
        gcw.add_prim("sphere", "FezTopButton", gold, loc=(0.0, 0.0, cz + 0.342), radius=0.032, segments=12, ring_count=8),
        # Draped teal-and-gold silk tassel cascading playfully down left side!
        ch.build_loft_tube("FezTasselCord", gold, [
            (0.0, 0.0, cz + 0.345),
            (-0.145, -0.04, cz + 0.335),
            (-0.225, -0.06, cz + 0.245),
            (-0.245, -0.06, cz + 0.145),
        ], [0.014, 0.014, 0.015, 0.018], n_seg=8),
        gcw.add_prim("cone", "FezTasselBell", teal, loc=(-0.248, -0.06, cz + 0.095), radius1=0.044, radius2=0.018, depth=0.095, vertices=12),
        # Tiny gleaming golden genie lamp perched cheerfully on front-right brim w/ glowing magic wisp!
        gcw.add_prim("sphere", "FezLampBody", gold, loc=(0.155, -0.165, cz + 0.135), scale=(0.088, 0.056, 0.048), segments=14, ring_count=8),
        gcw.add_prim("cone", "FezLampSpout", gold, loc=(0.245, -0.175, cz + 0.158), rot_deg=(0, 72, 0), radius1=0.024, radius2=0.008, depth=0.085, vertices=10),
        gcw.add_prim("sphere", "FezLampWisp", glow, loc=(0.275, -0.180, cz + 0.220), scale=(0.036, 0.036, 0.052), segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "chicken_hat_desert_fez.glb", "ChickenHatDesertFez_AO", 512, 0.24, join_all=True)


def build_chicken_cactus_blossom():
    """6. chicken_hat_cactus_blossom.glb — 50th CHICKEN HAT MILESTONE!: Smiling terracotta potted saguaro cactus w/ cheering mini arms & glowing sakura blossom (cz=0.990)."""
    gcw.clear_scene()
    terra = gcw.gmat("ChCact_Terracotta", (0.82, 0.42, 0.24), roughness=0.66)
    sand = gcw.gmat("ChCact_GoldenSand", (0.94, 0.78, 0.44), roughness=0.72)
    cactus = gcw.gmat("ChCact_PastelGreen", (0.28, 0.76, 0.42), roughness=0.52)
    blush = gcw.gmat("ChCact_CheekBlush", (0.98, 0.62, 0.68), roughness=0.46)
    ink = gcw.gmat("ChCact_EyeInk", (0.10, 0.10, 0.12), roughness=0.22)
    petal = gcw.gmat("ChCact_BlossomPink", (1.0, 0.56, 0.72), roughness=0.34)
    core = gcw.gmat("ChCact_SunGold", (1.0, 0.88, 0.32), roughness=0.18, emission_srgb=(1.0, 0.84, 0.24), emission_strength=2.2)
    cz = 0.990

    parts = [
        # Cozy terracotta garden pot filled with golden sand resting cleanly atop chicken crown!
        gcw.add_prim("cone", "CactPotBody", terra, loc=(0.0, 0.0, cz + 0.095), radius1=0.195, radius2=0.238, depth=0.105, vertices=24),
        gcw.add_prim("torus", "CactPotRim", terra, loc=(0.0, 0.0, cz + 0.145), major_radius=0.238, minor_radius=0.024, major_segments=24, minor_segments=8),
        gcw.add_prim("cyl", "CactSandBed", sand, loc=(0.0, 0.0, cz + 0.136), radius=0.220, depth=0.024, vertices=22),
        # Chubby pastel-emerald Ghibli saguaro cactus body + cheering twin raised arms (Pass 2 compacted for full Locker headroom!)
        gcw.add_prim("cyl", "CactStem", cactus, loc=(0.0, 0.0, cz + 0.232), radius=0.116, depth=0.165, vertices=18),
        gcw.add_prim("sphere", "CactCrown", cactus, loc=(0.0, 0.0, cz + 0.312), radius=0.116, segments=18, ring_count=10),
        # Cute left & right raised mini cactus arms
        ch.build_loft_tube("CactArmL", cactus, [
            (-0.100, 0.0, cz + 0.210), (-0.185, 0.0, cz + 0.220), (-0.198, 0.0, cz + 0.292),
        ], [0.043, 0.041, 0.035], n_seg=12),
        ch.build_loft_tube("CactArmR", cactus, [
            (0.100, 0.0, cz + 0.232), (0.185, 0.0, cz + 0.242), (0.198, 0.0, cz + 0.312),
        ], [0.043, 0.041, 0.035], n_seg=12),
        # Adorable smiling kawaii face facing -Y!
        gcw.add_prim("sphere", "CactEyeL", ink, loc=(-0.042, -0.110, cz + 0.262), radius=0.016, segments=10, ring_count=6),
        gcw.add_prim("sphere", "CactEyeR", ink, loc=(0.042, -0.110, cz + 0.262), radius=0.016, segments=10, ring_count=6),
        gcw.add_prim("sphere", "CactBlushL", blush, loc=(-0.068, -0.100, cz + 0.238), scale=(0.023, 0.010, 0.013), segments=10, ring_count=6),
        gcw.add_prim("sphere", "CactBlushR", blush, loc=(0.068, -0.100, cz + 0.238), scale=(0.023, 0.010, 0.013), segments=10, ring_count=6),
        # Radiant 6-petal sakura-pink cactus flower crowning the top!
        gcw.add_prim("sphere", "CactBloomCore", core, loc=(0.0, 0.0, cz + 0.422), radius=0.044, segments=14, ring_count=8),
    ]
    for pi in range(6):
        ang = (pi / 6.0) * math.tau
        px = math.cos(ang) * 0.072
        py = math.sin(ang) * 0.072
        parts.append(gcw.add_prim(
            "sphere", f"CactPetal_{pi}", petal,
            loc=(px, py, cz + 0.412), rot_deg=(0, 32, math.degrees(ang)),
            scale=(0.052, 0.042, 0.028), segments=12, ring_count=8,
        ))
    gcw.export_static_glb(parts, "chicken_hat_cactus_blossom.glb", "ChickenHatCactusBlossom_AO", 512, 0.24, join_all=True)


def build_oasis_date_palm():
    """7. ghibli_oasis_date_palm.glb — Studio Ghibli Gently Arched Oasis Date Palm Tree (~5.4m unit height) w/ segmented trunk, honey-date clusters & 9 lush fronds."""
    gcw.clear_scene()
    trunk_mat = gcw.gmat("OasisPalm_WarmBark", (0.58, 0.40, 0.24), roughness=0.78)
    ring_mat = gcw.gmat("OasisPalm_BarkRing", (0.44, 0.29, 0.17), roughness=0.82)
    frond_mat = gcw.gmat("OasisPalm_JadeFrond", (0.18, 0.58, 0.28), roughness=0.56)
    frond_lt = gcw.gmat("OasisPalm_SunFrond", (0.30, 0.72, 0.34), roughness=0.52)
    date_mat = gcw.gmat("OasisPalm_HoneyDate", (0.86, 0.52, 0.14), roughness=0.42)

    # Gently arched palm trunk rooted -0.40m below z=0 for zero hillside gap!
    trunk_pts = [
        Vector((0.0, 0.0, -0.40)),
        Vector((0.04, 0.02, 0.65)),
        Vector((0.18, 0.08, 1.90)),
        Vector((0.40, 0.16, 3.20)),
        Vector((0.62, 0.24, 4.45)),
        Vector((0.76, 0.30, 5.15)),
    ]
    trunk_r = [0.38, 0.32, 0.27, 0.23, 0.20, 0.22]
    parts = [
        ch.build_loft_tube("PalmTrunk", trunk_mat, trunk_pts, trunk_r, n_seg=12),
    ]
    # Textured bark rings along the curved trunk
    for ri in range(1, 5):
        p = trunk_pts[ri]
        parts.append(gcw.add_prim("torus", f"PalmRing_{ri}", ring_mat, loc=(p.x, p.y, p.z), major_radius=trunk_r[ri] * 1.03, minor_radius=0.036, major_segments=14, minor_segments=6))

    crown = Vector((0.76, 0.30, 5.18))
    parts.append(gcw.add_prim("sphere", "PalmCrownHeart", ring_mat, loc=(crown.x, crown.y, crown.z), radius=0.34, segments=12, ring_count=8))

    # 3 clusters of warm golden honey-dates hanging beneath the frond canopy!
    for di in range(3):
        ang = di * (math.tau / 3.0) + 0.4
        dx = crown.x + math.cos(ang) * 0.36
        dy = crown.y + math.sin(ang) * 0.36
        parts.append(gcw.add_prim("sphere", f"PalmDateCluster_{di}", date_mat, loc=(dx, dy, crown.z - 0.34), scale=(0.20, 0.20, 0.30), segments=10, ring_count=6))

    # 9 Sweeping Studio Ghibli curved palm fronds arching outward & drooping softly!
    for fi in range(9):
        ang = (fi / 9.0) * math.tau + (0.22 if fi % 2 == 0 else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        lift = 0.65 if (fi % 3 == 0) else 0.32
        reach = 2.45 if (fi % 2 == 0) else 2.05
        fmat = frond_lt if (fi % 2 == 0) else frond_mat
        f_pts = [
            crown + Vector((ca * 0.18, sa * 0.18, 0.08)),
            crown + Vector((ca * (reach * 0.36), sa * (reach * 0.36), lift + 0.32)),
            crown + Vector((ca * (reach * 0.72), sa * (reach * 0.72), lift + 0.05)),
            crown + Vector((ca * reach, sa * reach, lift - 0.72)),
        ]
        parts.append(ch.build_loft_tube(f"PalmFrond_{fi}", fmat, f_pts, [0.16, 0.42, 0.34, 0.07], n_seg=8, aspect_y=0.22))

    gcw.export_static_glb(parts, "ghibli_oasis_date_palm.glb", "GhibliOasisDatePalm_AO", 512, 0.38, join_all=True)


def build_desert_adobe_pavilion():
    """8. ghibli_desert_adobe_pavilion.glb — Sun-baked Terracotta Adobe Wind-Catcher Bazaar Pavilion w/ striped turquoise awning, domed cupola & spice urns."""
    gcw.clear_scene()
    sandstone = gcw.gmat("Adobe_Sandstone", (0.86, 0.70, 0.46), roughness=0.76)
    plaster = gcw.gmat("Adobe_WarmStucco", (0.95, 0.84, 0.64), roughness=0.68)
    terra = gcw.gmat("Adobe_Terracotta", (0.80, 0.38, 0.22), roughness=0.62)
    teal = gcw.gmat("Adobe_OasisTeal", (0.14, 0.64, 0.68), roughness=0.52)
    cedar = gcw.gmat("Adobe_CedarBeam", (0.42, 0.26, 0.14), roughness=0.66)
    gold = gcw.gmat("Adobe_BrassFinial", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.84)
    glow = gcw.gmat("Adobe_LanternGlow", (1.0, 0.84, 0.40), roughness=0.14, emission_srgb=(1.0, 0.78, 0.30), emission_strength=2.4)

    parts = [
        # Deeply grounded sandstone terrace plinth (-0.35..0.60m) + front entry steps (-Y)
        gcw.add_prim("cube", "AdobeBasePlinth", sandstone, loc=(0.0, 0.0, 0.12), scale=(5.40, 4.90, 0.96)),
        gcw.add_prim("cube", "AdobeFrontStep", sandstone, loc=(0.0, -2.75, 0.22), scale=(2.40, 0.85, 0.44)),
        # Main sun-baked adobe cubic house body + parapet battlements
        gcw.add_prim("cube", "AdobeMainWalls", plaster, loc=(0.0, 0.0, 1.98), scale=(4.55, 4.15, 2.78)),
        gcw.add_prim("cube", "AdobeRoofDeck", terra, loc=(0.0, 0.0, 3.44), scale=(4.85, 4.45, 0.24)),
        gcw.add_prim("cube", "AdobeParapetF", sandstone, loc=(0.0, -2.18, 3.74), scale=(4.75, 0.24, 0.42)),
        gcw.add_prim("cube", "AdobeParapetB", sandstone, loc=(0.0, 2.18, 3.74), scale=(4.75, 0.24, 0.42)),
        gcw.add_prim("cube", "AdobeParapetL", sandstone, loc=(-2.30, 0.0, 3.74), scale=(0.24, 4.25, 0.42)),
        gcw.add_prim("cube", "AdobeParapetR", sandstone, loc=(2.30, 0.0, 3.74), scale=(0.24, 4.25, 0.42)),
        # Signature Ghibli Oasis Domed Wind-Catcher Cupola + Golden Crescent Finial!
        gcw.add_prim("cyl", "AdobeCupolaDrum", plaster, loc=(0.0, 0.15, 4.08), radius=1.42, depth=0.88, vertices=16),
        gcw.add_prim("torus", "AdobeCupolaTrim", teal, loc=(0.0, 0.15, 4.48), major_radius=1.44, minor_radius=0.11, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "AdobeCupolaDome", teal, loc=(0.0, 0.15, 4.62), scale=(1.38, 1.38, 1.08), segments=20, ring_count=12),
        gcw.add_prim("cone", "AdobeSpire", gold, loc=(0.0, 0.15, 5.95), radius1=0.14, radius2=0.02, depth=0.68, vertices=10),
        gcw.add_prim("torus", "AdobeCrescent", gold, loc=(0.0, 0.15, 6.38), rot_deg=(90, 0, 0), major_radius=0.22, minor_radius=0.042, major_segments=18, minor_segments=8),
        # Front arched doorway + glowing warm lattice windows on front & sides
        gcw.add_prim("cube", "AdobeDoorFrame", cedar, loc=(0.0, -2.10, 1.56), scale=(1.32, 0.22, 1.92)),
        gcw.add_prim("cube", "AdobeDoorGlow", glow, loc=(0.0, -2.18, 1.60), scale=(0.88, 0.08, 1.48)),
        gcw.add_prim("cube", "AdobeWinFL", glow, loc=(-1.42, -2.10, 2.02), scale=(0.76, 0.14, 0.88)),
        gcw.add_prim("cube", "AdobeWinFR", glow, loc=(1.42, -2.10, 2.02), scale=(0.76, 0.14, 0.88)),
        gcw.add_prim("cube", "AdobeWinSL", glow, loc=(-2.30, 0.0, 2.02), scale=(0.14, 1.25, 0.88)),
        gcw.add_prim("cube", "AdobeWinSR", glow, loc=(2.30, 0.0, 2.02), scale=(0.14, 1.25, 0.88)),
        # Striped turquoise-and-cream bazaar sunshade awning projecting over front porch!
        gcw.add_prim("cyl", "AdobeAwningPostL", cedar, loc=(-1.45, -3.15, 1.62), radius=0.09, depth=2.15, vertices=10),
        gcw.add_prim("cyl", "AdobeAwningPostR", cedar, loc=(1.45, -3.15, 1.62), radius=0.09, depth=2.15, vertices=10),
    ]
    # Exposed cedar roof vigas (classic desert adobe beams) & colorful striped awning panels
    for vi in (-1.65, -0.82, 0.0, 0.82, 1.65):
        parts.append(gcw.add_prim("cyl", f"AdobeViga_{vi}", cedar, loc=(vi, -2.35, 3.22), rot_deg=(90, 0, 0), radius=0.085, depth=0.45, vertices=8))
    for si in range(5):
        sx = -1.28 + si * 0.64
        smat = teal if (si % 2 == 0) else plaster
        parts.append(gcw.add_prim("cube", f"AdobeAwningStripe_{si}", smat, loc=(sx, -2.72, 2.86), rot_deg=(-18, 0, 0), scale=(0.62, 1.25, 0.10)))
    # Painted terracotta spice urns flanking front entry steps!
    for ux, umat in [(-1.82, terra), (1.82, teal)]:
        parts.append(gcw.add_prim("sphere", f"AdobeUrnBody_{ux}", umat, loc=(ux, -2.58, 0.92), scale=(0.34, 0.34, 0.42), segments=14, ring_count=8))
        parts.append(gcw.add_prim("torus", f"AdobeUrnRim_{ux}", gold, loc=(ux, -2.58, 1.32), major_radius=0.20, minor_radius=0.045, major_segments=14, minor_segments=6))

    gcw.export_static_glb(parts, "ghibli_desert_adobe_pavilion.glb", "GhibliDesertAdobePavilion_AO", 1024, 0.58, join_all=True)


def build_mirage_oasis_shrine():
    """9. ghibli_mirage_oasis_shrine.glb — Interactive Landmark #21: Emerald Mirage Oasis Shrine w/ turquoise spring pool, 4 sandstone arches, golden cupola & spinning MirageSunCrystal!"""
    gcw.clear_scene()
    sandstone = gcw.gmat("OasisShrine_Sandstone", (0.90, 0.74, 0.48), roughness=0.72)
    terra = gcw.gmat("OasisShrine_Terracotta", (0.82, 0.38, 0.22), roughness=0.58)
    teal_tile = gcw.gmat("OasisShrine_MosaicTeal", (0.12, 0.66, 0.70), roughness=0.34)
    gold = gcw.gmat("OasisShrine_SunGold", (0.98, 0.80, 0.26), roughness=0.20, metallic=0.86)
    water = gcw.gmat("OasisShrine_SpringWater", (0.18, 0.88, 0.90), roughness=0.10, metallic=0.15, emission_srgb=(0.14, 0.84, 0.88), emission_strength=1.45)
    crystal = gcw.gmat("OasisShrine_SunCrystal", (1.0, 0.88, 0.34), roughness=0.08, metallic=0.30, emission_srgb=(1.0, 0.82, 0.24), emission_strength=3.1)
    flame = gcw.gmat("OasisShrine_BrazierFlame", (1.0, 0.62, 0.16), roughness=0.14, emission_srgb=(1.0, 0.56, 0.14), emission_strength=2.8)

    body_parts = [
        # Deeply grounded octagonal sandstone desert oasis dais & shimmering turquoise spring pool!
        gcw.add_prim("cyl", "OasisDaisLow", sandstone, loc=(0.0, 0.0, 0.22), radius=4.35, depth=1.10, vertices=8),
        gcw.add_prim("cyl", "OasisDaisTop", sandstone, loc=(0.0, 0.0, 0.88), radius=3.55, depth=0.45, vertices=8),
        gcw.add_prim("cyl", "OasisSpringWater", water, loc=(0.0, 0.0, 1.08), radius=2.38, depth=0.14, vertices=24),
        gcw.add_prim("torus", "OasisBasinRim", teal_tile, loc=(0.0, 0.0, 1.15), major_radius=2.45, minor_radius=0.20, major_segments=24, minor_segments=8),
        # Upper octagonal mosaic cornice ring + sunlit golden desert cupola & crescent spire!
        gcw.add_prim("torus", "OasisArchRing", sandstone, loc=(0.0, 0.0, 4.55), major_radius=2.72, minor_radius=0.34, major_segments=16, minor_segments=8),
        gcw.add_prim("torus", "OasisGoldCornice", gold, loc=(0.0, 0.0, 4.88), major_radius=2.76, minor_radius=0.14, major_segments=24, minor_segments=8),
        gcw.add_prim("sphere", "OasisOpenCupola", teal_tile, loc=(0.0, 0.0, 5.18), scale=(2.35, 2.35, 1.18), segments=20, ring_count=10),
        gcw.add_prim("cone", "OasisFinialSpire", gold, loc=(0.0, 0.0, 6.65), radius1=0.22, radius2=0.03, depth=0.88, vertices=12),
        gcw.add_prim("torus", "OasisCrescentTop", gold, loc=(0.0, 0.0, 7.25), rot_deg=(90, 0, 0), major_radius=0.32, minor_radius=0.06, major_segments=18, minor_segments=8),
    ]
    # 4 Carved Sandstone Pillars & 4 Glowing Golden Desert Braziers framing the pool!
    for ci in range(4):
        ang = (ci / 4.0) * math.tau + math.pi * 0.25
        px = math.cos(ang) * 2.68
        py = math.sin(ang) * 2.68
        body_parts.extend([
            gcw.add_prim("cyl", f"OasisPillar_{ci}", sandstone, loc=(px, py, 2.82), radius=0.30, depth=3.55, vertices=12),
            gcw.add_prim("torus", f"OasisPillarBand_{ci}", terra, loc=(px, py, 2.82), major_radius=0.34, minor_radius=0.08, major_segments=14, minor_segments=6),
            gcw.add_prim("cyl", f"OasisPillarCap_{ci}", gold, loc=(px, py, 4.46), radius=0.40, depth=0.22, vertices=12),
        ])
        bx = math.cos(ang) * 3.55
        by = math.sin(ang) * 3.55
        body_parts.extend([
            gcw.add_prim("cyl", f"OasisBrazierStand_{ci}", terra, loc=(bx, by, 1.25), radius=0.26, depth=0.82, vertices=10),
            gcw.add_prim("torus", f"OasisBrazierBowl_{ci}", gold, loc=(bx, by, 1.66), major_radius=0.30, minor_radius=0.07, major_segments=14, minor_segments=6),
            gcw.add_prim("sphere", f"OasisBrazierFlame_{ci}", flame, loc=(bx, by, 1.92), scale=(0.24, 0.24, 0.34), segments=10, ring_count=6),
        ])

    # Separate pivoted MirageSunCrystal hovering above the turquoise oasis pool (WorldBuilder._process() spins it live!)
    c_z = 2.88
    core_parts = [
        gcw.add_prim("cone", "MirageSunTop", crystal, loc=(0.0, 0.0, c_z + 0.52), rot_deg=(0, 0, 45), radius1=0.52, radius2=0.02, depth=1.04, vertices=8),
        gcw.add_prim("cone", "MirageSunBot", crystal, loc=(0.0, 0.0, c_z - 0.52), rot_deg=(180, 0, 45), radius1=0.52, radius2=0.02, depth=1.04, vertices=8),
        gcw.add_prim("torus", "MirageRingA", gold, loc=(0.0, 0.0, c_z), rot_deg=(65, 22, 0), major_radius=0.88, minor_radius=0.052, major_segments=26, minor_segments=8),
        gcw.add_prim("torus", "MirageRingB", water, loc=(0.0, 0.0, c_z), rot_deg=(-58, -28, 0), major_radius=1.02, minor_radius=0.040, major_segments=26, minor_segments=8),
    ]
    body_obj = gcw.join_parts(body_parts, "MirageOasisShrineBody", pivot=(0.0, 0.0, 0.0))
    core_obj = gcw.join_parts(core_parts, "MirageSunCrystal", pivot=(0.0, 0.0, c_z))
    gcw.export_static_glb([body_obj, core_obj], "ghibli_mirage_oasis_shrine.glb", "GhibliMirageOasisShrine_AO", 1024, 0.60, join_all=False)


def main():
    if "--cactus-only" in sys.argv:
        build_chicken_cactus_blossom()
        print("[ROUND49] Re-exported Pass 2 cactus blossom chicken hat cleanly!")
        return
    if "--outfits-only" in sys.argv:
        build_kushana_desert_nomad_female()
        build_arren_oasis_wanderer_male()
        print("[ROUND49] Re-exported Round 49 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_desert_carpet_pack()
        build_desert_veil_turban()
        print("[ROUND49] Re-exported Round 49 hero accessories cleanly!")
        return
    if "--props-only" in sys.argv:
        build_oasis_date_palm()
        build_desert_adobe_pavilion()
        build_mirage_oasis_shrine()
        print("[ROUND49] Re-exported Round 49 desert biome props cleanly!")
        return
    build_kushana_desert_nomad_female()
    build_arren_oasis_wanderer_male()
    build_desert_carpet_pack()
    build_desert_veil_turban()
    build_chicken_desert_fez()
    build_chicken_cactus_blossom()
    build_oasis_date_palm()
    build_desert_adobe_pavilion()
    build_mirage_oasis_shrine()
    print("[ROUND49] ALL 9 STUDIO GHIBLI GOLDEN DUNES & MIRAGE OASIS ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
