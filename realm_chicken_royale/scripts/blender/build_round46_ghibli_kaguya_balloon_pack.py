# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 46 Studio Ghibli Kaguya Bamboo Moon-Shrine & Baron Starlight Balloon Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/KaguyaMoonPrincess.glb — 19th Female Outfit: Layered ivory-celadon junihitoe kimono robe, sakura collar, crimson obi w/ golden crescent brooch, ebony hime-cut hair & 21 HeroRig anims (incl. AAA Bow!)
  2. assets/models/heroes_male/BaronCatGentleman.glb    — 18th Male Outfit: Cream tailored Baron tailcoat suit, sage waistcoat, crimson cravat w/ emerald jewel pin, brass buttons & 21 HeroRig anims
  3. assets/models/custom/acc_back_moon_cloud_ribbon.glb — 26th Back Accessory: Floating golden crescent moon halo framed by painted Ghibli ivory silk clouds & twin celestial ribbons (mooncloud_*)
  4. assets/models/custom/acc_head_baron_tophat.glb      — 26th Hero Headgear: Dapper Baron Gentleman Top Hat w/ crimson satin ribbon, brass pocket-watch buckle & emerald feather (baronhat_*)
  5. assets/models/custom/chicken_hat_moon_bunny.glb     — 43rd Chicken Hat: Fluffy white Moon-Rabbit plush ears headband w/ blush inner ears, golden crescent charm & mini mochi mallet (cz=0.990)
  6. assets/models/custom/chicken_hat_lotus_lantern.glb  — 44th Chicken Hat: Glowing blush-pink 10-petal Ghibli Lotus Blossom Lantern perched on an emerald lily-pad brim (cz=0.990)
  7. assets/models/custom/ghibli_bamboo_moon_shrine.glb  — Landmark #1: Enchanted Bamboo Moon-Shrine Pavilion w/ exact bmesh roof gable, vermilion pillars, 10 jade bamboo stalks & floating MoonAltarOrb!
  8. assets/models/custom/ghibli_starlight_balloon.glb   — Dynamic Event Prop #2: Whimsical Ghibli Starlight Hot-Air Balloon w/ scalloped indigo-cream-gold envelope, wicker gondola, brass lanterns & flickering BalloonBurnerFlame!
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
    print(f"[ROUND46] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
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


def build_kaguya_moon_princess_female():
    """1. heroes_female/KaguyaMoonPrincess.glb — Princess Kaguya pastel-celadon & ivory layered junihitoe kimono, sakura collar, crimson obi w/ golden crescent brooch & glossy ebony hime-cut hair!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Princess Kaguya bamboo-moon palette: luminous pastel celadon-jade kimono, warm moon-ivory silk inner layers, sakura-crimson obi/cape, lacquered chestnut sandals, glossy midnight-ebony hime hair & moon-gold!
    roster._set_mat_color(mats["primary"], (0.64, 0.88, 0.78), roughness=0.52, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.90), roughness=0.50, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.92, 0.34, 0.44), roughness=0.50, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.44, 0.22, 0.14), roughness=0.46, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.14, 0.13, 0.17), roughness=0.34, metallic=0.06)
    roster._set_mat_color(mats["eyebrow"], (0.14, 0.13, 0.17), roughness=0.40, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.0, 0.84, 0.32), roughness=0.18, metallic=0.55)

    head_obj = ch.build_cute_head_and_face(mats)

    # Classic Princess Kaguya glossy ebony hime-cut hair: sleek dome, straight bangs & twin cheek-framing hime locks!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.16, scale_y=1.03)]
    hair_parts.extend(roster._build_bangs(mats, "straight", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"KaguyaHimeLock_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.055, HEAD_Z + 0.055),
                (sgn * 0.222, -0.052, HEAD_Z - 0.065),
                (sgn * 0.214, -0.045, HEAD_Z - 0.185),
                (sgn * 0.200, -0.038, HEAD_Z - 0.255),
            ],
            [0.052, 0.050, 0.044, 0.032], n_seg=12, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Long silky royal hair cascade flowing gracefully behind shoulders (weighted to ponytail_01/02)
    flow_parts = [
        ch.build_loft_tube(
            "KaguyaLongHairC", mats["hair"],
            [
                (0.0, 0.180, HEAD_Z + 0.020),
                (0.0, 0.215, HEAD_Z - 0.120),
                (0.0, 0.230, HEAD_Z - 0.275),
                (0.0, 0.245, HEAD_Z - 0.420),
            ],
            [0.140, 0.155, 0.145, 0.095], n_seg=14, aspect_y=0.44,
        )
    ]
    braids_obj = ch.join_parts(flow_parts, "HeroBraids")

    # Golden lunar-crescent kanzashi hair ornament & glowing moon-pearl blossom on crown!
    tiara_parts = [
        ch.add_prim("torus", "KaguyaCrescentBand", mats["gem"], loc=(0.0, -0.02, HEAD_Z + 0.238), rot_deg=(12, 0, 0), major_radius=0.148, minor_radius=0.015, major_segments=26, minor_segments=8),
        ch.add_prim("torus", "KaguyaMoonCrest", mats["gem"], loc=(0.0, -0.158, HEAD_Z + 0.278), rot_deg=(78, 0, 0), scale=(1.0, 1.0, 0.85), major_radius=0.058, minor_radius=0.014, major_segments=20, minor_segments=8),
        ch.add_prim("cyl", "KaguyaKanzashiPinL", mats["gem"], loc=(-0.155, 0.03, HEAD_Z + 0.195), rot_deg=(0, 38, -22), radius=0.011, depth=0.19, vertices=10),
        ch.add_prim("cyl", "KaguyaKanzashiPinR", mats["gem"], loc=(0.155, 0.03, HEAD_Z + 0.195), rot_deg=(0, -38, 22), radius=0.011, depth=0.19, vertices=10),
        ch.add_prim("sphere", "KaguyaSakuraPinL", mats["cape"], loc=(-0.195, 0.03, HEAD_Z + 0.245), radius=0.036, segments=12, ring_count=8),
        ch.add_prim("sphere", "KaguyaSakuraPinR", mats["cape"], loc=(0.195, 0.03, HEAD_Z + 0.245), radius=0.036, segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["primary_light"], loc=(0.0, -0.165, HEAD_Z + 0.278), radius=0.032, segments=14, ring_count=8)

    # Layered Junihitoe kimono silhouette: ivory under-collar, celadon silk kimono robe, wide sakura-crimson obi & golden crescent clasp!
    t_mesh = [
        ch.build_lathe_shell("KagNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("KagKimono", mats["primary"], [
            (0.118, 1.095),
            (0.188, 1.030),
            (0.205, 0.910),
            (0.228, 0.800),
            (0.295, 0.655),
            (0.355, 0.505),
            (0.372, 0.415),
            (0.352, 0.390),
        ], n_seg=34, scale_y=0.92),
        # Crossed V-shape ivory silk kimono collars contoured seamlessly along chest!
        ch.build_loft_tube("KagCollarL", mats["primary_light"], [
            (-0.105, -0.025, 1.080), (-0.068, -0.158, 1.022), (0.028, -0.194, 0.905),
        ], [0.026, 0.028, 0.022], n_seg=10),
        ch.build_loft_tube("KagCollarR", mats["primary_light"], [
            (0.105, -0.025, 1.080), (0.068, -0.158, 1.022), (-0.014, -0.192, 0.930),
        ], [0.026, 0.028, 0.022], n_seg=10),
        ch.add_prim("torus", "KagNeckRim", mats["cape"], loc=(0.0, 0.0, 1.076), scale=(1.02, 0.94, 0.65), major_radius=0.132, minor_radius=0.022, major_segments=26, minor_segments=10),
        # Wide festive sakura-crimson obi sash + golden obijime cord + crescent moon clasp!
        ch.add_prim("cyl", "KagObiBand", mats["cape"], loc=(0.0, 0.0, 0.818), scale=(1.02, 0.94, 1.0), radius=0.232, depth=0.135, vertices=30),
        ch.add_prim("torus", "KagObiGoldCord", mats["gem"], loc=(0.0, 0.0, 0.818), scale=(1.02, 0.94, 0.88), major_radius=0.238, minor_radius=0.017, major_segments=28, minor_segments=8),
        ch.add_prim("sphere", "KagObiBrooch", mats["gem"], loc=(0.0, -0.232, 0.818), scale=(0.055, 0.025, 0.055), segments=14, ring_count=8),
        # Layered ivory & sakura double hem border at bottom of kimono skirt!
        ch.add_prim("torus", "KagHemIvory", mats["primary_light"], loc=(0.0, 0.0, 0.422), scale=(1.0, 0.92, 0.78), major_radius=0.365, minor_radius=0.026, major_segments=32, minor_segments=10),
        ch.add_prim("torus", "KagHemSakura", mats["cape"], loc=(0.0, 0.0, 0.398), scale=(1.0, 0.92, 0.75), major_radius=0.358, minor_radius=0.020, major_segments=32, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Graceful royal silk haori cape & sakura border
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.05, length=0.48, top_w=0.16, bot_w=0.28, y0=0.155, y1=0.275, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "primary_light", "cape", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "KaguyaMoonPrincess.glb", "Ghibli_KaguyaMoonPrincess_AO")


def build_baron_cat_gentleman_male():
    """2. heroes_male/BaronCatGentleman.glb — Baron Humbert von Gikkingen tailored cream suit, sage-emerald waistcoat, crimson silk cravat w/ emerald pin & golden-auburn hair!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Baron Cat Gentleman palette: tailored warm cream-ivory jacket, sage-emerald vest, crimson silk cravat, warm mahogany dress boots, golden-auburn hair & emerald-gold gem pin!
    roster._set_mat_color(mats["primary"], (0.96, 0.93, 0.84), roughness=0.52, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.24, 0.56, 0.42), roughness=0.54, metallic=0.04)
    roster._set_mat_color(mats["cape"], (0.78, 0.20, 0.22), roughness=0.46, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.34, 0.20, 0.12), roughness=0.46, metallic=0.10)
    roster._set_mat_color(mats["hair"], (0.68, 0.42, 0.18), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.54, 0.32, 0.14), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.20, 0.86, 0.56), roughness=0.16, metallic=0.45)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, tiara_obj, gem_obj = rboy.build_chibi_boy_hair_and_circlet(mats, hair_style="prince_crop")

    t_mesh = [
        ch.build_lathe_shell("BarNeck", mats["skin"], [(0.068, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        # Tailored cream Baron frock-coat torso
        ch.build_lathe_shell("BarCoat", mats["primary"], [
            (0.118, 1.095),
            (0.190, 1.030),
            (0.208, 0.915),
            (0.222, 0.785),
            (0.268, 0.630),
            (0.290, 0.515),
            (0.276, 0.495),
        ], n_seg=32, scale_y=0.90),
        # Sage-emerald waistcoat front panel + contoured notched coat lapels!
        ch.build_contoured_cloth_panel(
            "BarWaistcoat", mats["primary_light"],
            [(0.185, 1.035), (0.208, 0.915), (0.222, 0.785), (0.230, 0.740)],
            ang_start_deg=-22.0, ang_end_deg=22.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.015, n_arc=10,
        ),
        ch.build_loft_tube("BarLapelL", mats["primary"], [
            (-0.108, -0.045, 1.065), (-0.095, -0.178, 0.985), (-0.068, -0.204, 0.860),
        ], [0.024, 0.028, 0.020], n_seg=10),
        ch.build_loft_tube("BarLapelR", mats["primary"], [
            (0.108, -0.045, 1.065), (0.095, -0.178, 0.985), (0.068, -0.204, 0.860),
        ], [0.024, 0.028, 0.020], n_seg=10),
        # Crisp crimson silk cravat tie + glowing Baron emerald cravat jewel!
        ch.add_prim("torus", "BarCravatCollar", mats["cape"], loc=(0.0, 0.0, 1.070), scale=(1.04, 0.94, 0.68), major_radius=0.136, minor_radius=0.026, major_segments=26, minor_segments=10),
        ch.add_prim("cone", "BarCravatKnot", mats["cape"], loc=(0.0, -0.194, 0.990), rot_deg=(180, 0, 0), radius1=0.046, radius2=0.020, depth=0.130, vertices=12),
        ch.add_prim("sphere", "BarEmeraldPin", mats["gem"], loc=(0.0, -0.214, 1.008), radius=0.022, segments=12, ring_count=8),
        # Double-breasted brass-emerald waistcoat buttons & gentleman pocket chain!
        ch.add_prim("sphere", "BarBtnL1", mats["gem"], loc=(-0.036, -0.200, 0.895), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "BarBtnR1", mats["gem"], loc=(0.036, -0.200, 0.895), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "BarBtnL2", mats["gem"], loc=(-0.036, -0.208, 0.825), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("sphere", "BarBtnR2", mats["gem"], loc=(0.036, -0.208, 0.825), radius=0.015, segments=10, ring_count=6),
        ch.add_prim("torus", "BarWaistSash", mats["leather"], loc=(0.0, 0.0, 0.740), scale=(1.0, 0.90, 0.78), major_radius=0.230, minor_radius=0.024, major_segments=28, minor_segments=10),
        ch.add_prim("torus", "BarCoatHem", mats["primary_light"], loc=(0.0, 0.0, 0.512), scale=(1.0, 0.90, 0.76), major_radius=0.282, minor_radius=0.022, major_segments=30, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.46, top_w=0.15, bot_w=0.25, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = rboy.build_chibi_boy_arms(mats, "primary", "primary_light", "skin")
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, "primary_light", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "BaronCatGentleman.glb", "Ghibli_BaronCatGentleman_AO")


def build_moon_cloud_ribbon():
    """3. acc_back_moon_cloud_ribbon.glb — 26th Back Accessory: Luminous Golden Crescent Moon Halo cradled by painted Ghibli ivory silk clouds & twin celestial ribbons (mooncloud_*)."""
    gcw.clear_scene()
    moon_gold = gcw.gmat("mooncloud_MoonGold", (1.0, 0.86, 0.34), roughness=0.18, metallic=0.72, emission_srgb=(1.0, 0.84, 0.28), emission_strength=2.2)
    cloud = gcw.gmat("mooncloud_IvoryCloud", (0.99, 0.97, 0.92), roughness=0.46)
    ribbon = gcw.gmat("mooncloud_CeladonSilk", (0.58, 0.92, 0.82), roughness=0.34, emission_srgb=(0.48, 0.90, 0.80), emission_strength=0.9)
    sakura = gcw.gmat("mooncloud_SakuraPearl", (0.98, 0.56, 0.68), roughness=0.24, emission_srgb=(1.0, 0.60, 0.72), emission_strength=1.5)

    parts = [
        # Graceful crescent moon halo centered symmetrically at (X_bl=0, Z_bl=0) for wobble-free spin, with cloud mount pad flush at Y_bl=0.0!
        gcw.add_prim("torus", "MoonHaloRing", moon_gold, loc=(0.0, 0.085, 0.0), rot_deg=(90, 0, 0), major_radius=0.27, minor_radius=0.030, major_segments=32, minor_segments=10),
        # Sculpted glowing golden orbs & top sakura star centered symmetrically around (0, *, 0)
        gcw.add_prim("sphere", "MoonOrbL", moon_gold, loc=(-0.19, 0.092, 0.19), radius=0.052, segments=14, ring_count=8),
        gcw.add_prim("sphere", "MoonOrbR", moon_gold, loc=(0.19, 0.092, 0.19), radius=0.052, segments=14, ring_count=8),
        gcw.add_prim("sphere", "MoonTopStar", sakura, loc=(0.0, 0.090, 0.27), radius=0.046, segments=14, ring_count=8),
        # Painted puffy Ghibli ivory cumulus cloud bank cradling the base of the moon halo (inner pad flush at Y_bl=0.0!)
        gcw.add_prim("sphere", "MoonCloudC", cloud, loc=(0.0, 0.060, -0.21), scale=(0.22, 0.060, 0.11), segments=18, ring_count=10),
        gcw.add_prim("sphere", "MoonCloudL1", cloud, loc=(-0.20, 0.072, -0.17), scale=(0.15, 0.065, 0.095), segments=16, ring_count=10),
        gcw.add_prim("sphere", "MoonCloudR1", cloud, loc=(0.20, 0.072, -0.17), scale=(0.15, 0.065, 0.095), segments=16, ring_count=10),
        gcw.add_prim("sphere", "MoonCloudL2", cloud, loc=(-0.31, 0.088, -0.09), scale=(0.11, 0.065, 0.080), segments=14, ring_count=8),
        gcw.add_prim("sphere", "MoonCloudR2", cloud, loc=(0.31, 0.088, -0.09), scale=(0.11, 0.065, 0.080), segments=14, ring_count=8),
    ]
    # Twin flowing celadon hagoromo celestial silk ribbons curving gently outward + sakura pearl tassels!
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("torus", f"MoonSilkArc_{sgn}", ribbon, loc=(sgn * 0.24, 0.082, 0.0), rot_deg=(78, sgn * 24, 0), scale=(0.75, 1.0, 1.10), major_radius=0.19, minor_radius=0.022, major_segments=22, minor_segments=8))
        parts.append(gcw.add_prim("sphere", f"MoonTassel_{sgn}", sakura, loc=(sgn * 0.35, 0.105, -0.23), radius=0.040, segments=12, ring_count=8))
        parts.append(gcw.add_prim("cyl", f"MoonTasselCord_{sgn}", moon_gold, loc=(sgn * 0.31, 0.098, -0.16), rot_deg=(0, sgn * 18, 0), radius=0.010, depth=0.15, vertices=8))
    gcw.export_static_glb(parts, "acc_back_moon_cloud_ribbon.glb", "MoonCloudRibbon_AO", 512, 0.28, join_all=True)


def build_baron_tophat():
    """4. acc_head_baron_tophat.glb — 26th Hero Headgear: Dapper Baron Gentleman Top Hat w/ crimson satin hatband, brass pocket-watch buckle & curved emerald plume (baronhat_*)."""
    gcw.clear_scene()
    cream_felt = gcw.gmat("baronhat_CreamFelt", (0.95, 0.91, 0.80), roughness=0.58)
    charcoal = gcw.gmat("baronhat_CharcoalTrim", (0.20, 0.22, 0.26), roughness=0.52)
    crimson = gcw.gmat("baronhat_CrimsonBand", (0.86, 0.20, 0.24), roughness=0.40)
    brass = gcw.gmat("baronhat_BrassBuckle", (0.98, 0.80, 0.28), roughness=0.20, metallic=0.88)
    emerald = gcw.gmat("baronhat_EmeraldPlume", (0.18, 0.82, 0.54), roughness=0.28, emission_srgb=(0.16, 0.78, 0.50), emission_strength=1.1)

    parts = [
        # Gently sculpted curled gentleman brim seated cleanly atop chibi head!
        gcw.add_prim("cyl", "BaronHatBrim", cream_felt, loc=(0.0, 0.0, 0.055), radius=0.245, depth=0.028, vertices=28),
        gcw.add_prim("torus", "BaronHatBrimEdge", charcoal, loc=(0.0, 0.0, 0.062), major_radius=0.242, minor_radius=0.015, major_segments=28, minor_segments=8),
        # Flared top-hat crown + flat upper cap
        gcw.add_prim("cone", "BaronHatCrown", cream_felt, loc=(0.0, 0.0, 0.215), radius1=0.156, radius2=0.182, depth=0.30, vertices=26),
        gcw.add_prim("torus", "BaronHatTopRim", charcoal, loc=(0.0, 0.0, 0.362), major_radius=0.178, minor_radius=0.014, major_segments=26, minor_segments=8),
        # Rich crimson satin ribbon around lower crown + gleaming brass buckle facing -Y (front)!
        gcw.add_prim("cyl", "BaronHatBand", crimson, loc=(0.0, 0.0, 0.112), radius=0.166, depth=0.072, vertices=26),
        gcw.add_prim("cube", "BaronHatBuckle", brass, loc=(0.0, -0.168, 0.112), scale=(0.076, 0.022, 0.064)),
        gcw.add_prim("sphere", "BaronHatGem", emerald, loc=(0.0, -0.180, 0.112), radius=0.024, segments=12, ring_count=8),
        # Sweeping dapper emerald plume tucked on right side of hatband!
        gcw.add_prim("sphere", "BaronPlume1", emerald, loc=(0.168, -0.035, 0.225), rot_deg=(0, 26, -12), scale=(0.038, 0.068, 0.145), segments=14, ring_count=8),
        gcw.add_prim("sphere", "BaronPlume2", brass, loc=(0.202, -0.015, 0.320), rot_deg=(0, 38, -10), scale=(0.028, 0.048, 0.095), segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "acc_head_baron_tophat.glb", "BaronTopHat_AO", 512, 0.24, join_all=True)


def build_chicken_moon_bunny():
    """5. chicken_hat_moon_bunny.glb — 43rd Chicken Hat: Fluffy Snow-White Moon-Rabbit plush ears headband w/ blush inner ears, golden crescent charm & mini mochi mallet (cz=0.990)!"""
    gcw.clear_scene()
    fur = gcw.gmat("ChBunny_WhiteFur", (0.99, 0.98, 0.96), roughness=0.58)
    blush = gcw.gmat("ChBunny_BlushPink", (0.98, 0.64, 0.72), roughness=0.46)
    gold = gcw.gmat("ChBunny_MoonGold", (1.0, 0.84, 0.28), roughness=0.20, metallic=0.80, emission_srgb=(1.0, 0.82, 0.24), emission_strength=1.5)
    wood = gcw.gmat("ChBunny_MochiWood", (0.76, 0.54, 0.30), roughness=0.56)
    cz = 0.990

    parts = [
        # Cozy plush snow-white headband cushioned snugly on chicken crown
        gcw.add_prim("torus", "BunnyBand", fur, loc=(0.0, 0.0, cz + 0.068), scale=(1.04, 0.98, 0.78), major_radius=0.225, minor_radius=0.048, major_segments=26, minor_segments=10),
        # Golden crescent moon charm centered on front (-Y)!
        gcw.add_prim("torus", "BunnyMoonGem", gold, loc=(0.0, -0.225, cz + 0.112), rot_deg=(82, 0, 0), major_radius=0.058, minor_radius=0.019, major_segments=18, minor_segments=8),
        # Left tall upright plush bunny ear + pink inner ear (fits cleanly inside Locker portrait!)
        gcw.add_prim("sphere", "BunnyEarL", fur, loc=(-0.132, -0.02, cz + 0.295), rot_deg=(0, -12, 0), scale=(0.084, 0.060, 0.205), segments=18, ring_count=10),
        gcw.add_prim("sphere", "BunnyInnerL", blush, loc=(-0.132, -0.058, cz + 0.288), rot_deg=(0, -12, 0), scale=(0.050, 0.032, 0.150), segments=14, ring_count=8),
        # Right cute bent-tip plush bunny ear + pink inner ear!
        gcw.add_prim("sphere", "BunnyEarRBase", fur, loc=(0.128, -0.02, cz + 0.245), rot_deg=(0, 16, 0), scale=(0.084, 0.060, 0.150), segments=18, ring_count=10),
        gcw.add_prim("sphere", "BunnyEarRTip", fur, loc=(0.208, -0.042, cz + 0.328), rot_deg=(12, 62, 0), scale=(0.074, 0.056, 0.125), segments=16, ring_count=8),
        gcw.add_prim("sphere", "BunnyInnerR", blush, loc=(0.128, -0.056, cz + 0.238), rot_deg=(0, 16, 0), scale=(0.048, 0.032, 0.110), segments=14, ring_count=8),
        # Cute miniature moon-rabbit mochi mallet tucked jauntily on left side!
        gcw.add_prim("cyl", "BunnyMalletStick", wood, loc=(-0.245, -0.04, cz + 0.132), rot_deg=(16, -42, 0), radius=0.020, depth=0.19, vertices=10),
        gcw.add_prim("cyl", "BunnyMalletHead", wood, loc=(-0.305, -0.06, cz + 0.185), rot_deg=(90, 0, -42), radius=0.048, depth=0.128, vertices=12),
    ]
    gcw.export_static_glb(parts, "chicken_hat_moon_bunny.glb", "ChickenHatMoonBunny_AO", 512, 0.24, join_all=True)


def build_chicken_lotus_lantern():
    """6. chicken_hat_lotus_lantern.glb — 44th Chicken Hat: Glowing Blush-Pink 10-Petal Ghibli Lotus Blossom Lantern perched on an emerald lily-pad brim (cz=0.990)!"""
    gcw.clear_scene()
    pad = gcw.gmat("ChLotus_LilyPad", (0.24, 0.72, 0.38), roughness=0.46)
    petal_out = gcw.gmat("ChLotus_SakuraPink", (0.98, 0.58, 0.72), roughness=0.34)
    petal_in = gcw.gmat("ChLotus_BlushWhite", (1.0, 0.84, 0.90), roughness=0.30)
    core_glow = gcw.gmat("ChLotus_CandleGlow", (1.0, 0.88, 0.36), roughness=0.14, emission_srgb=(1.0, 0.84, 0.28), emission_strength=2.8)
    gold = gcw.gmat("ChLotus_GoldStamen", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.82)
    cz = 0.990

    parts = [
        # Fresh emerald lily-pad brim cradling the lotus blossom cleanly at cz=0.990
        gcw.add_prim("cyl", "LotusPadBase", pad, loc=(0.0, 0.0, cz + 0.088), radius=0.330, depth=0.036, vertices=24),
        gcw.add_prim("torus", "LotusPadRim", pad, loc=(0.0, 0.0, cz + 0.105), major_radius=0.320, minor_radius=0.018, major_segments=24, minor_segments=8),
        # Glowing golden-honey candle lantern orb nestled in the center!
        gcw.add_prim("sphere", "LotusCandleOrb", core_glow, loc=(0.0, 0.0, cz + 0.255), radius=0.135, segments=18, ring_count=10),
        gcw.add_prim("torus", "LotusGoldRing", gold, loc=(0.0, 0.0, cz + 0.165), major_radius=0.145, minor_radius=0.022, major_segments=20, minor_segments=8),
    ]
    # Outer ring of 6 wide sakura lotus petals + inner ring of 4 upright blush petals!
    for i in range(6):
        ang = (i / 6.0) * math.tau
        px = math.cos(ang) * 0.215
        py = math.sin(ang) * 0.215
        parts.append(gcw.add_prim(
            "sphere", f"LotusOuterPetal_{i}", petal_out,
            loc=(px, py, cz + 0.215), rot_deg=(0, 38, math.degrees(ang)),
            scale=(0.085, 0.125, 0.175), segments=14, ring_count=8,
        ))
    for i in range(4):
        ang = (i / 4.0) * math.tau + 0.45
        px = math.cos(ang) * 0.148
        py = math.sin(ang) * 0.148
        parts.append(gcw.add_prim(
            "sphere", f"LotusInnerPetal_{i}", petal_in,
            loc=(px, py, cz + 0.275), rot_deg=(0, 22, math.degrees(ang)),
            scale=(0.068, 0.105, 0.165), segments=14, ring_count=8,
        ))
    gcw.export_static_glb(parts, "chicken_hat_lotus_lantern.glb", "ChickenHatLotusLantern_AO", 512, 0.24, join_all=True)


def build_bamboo_moon_shrine():
    """7. ghibli_bamboo_moon_shrine.glb — Princess Kaguya Bamboo Moon-Shrine Pavilion w/ mossy stone plinth, vermilion pillars, exact bmesh gable roof, 10 emerald bamboo stalks & floating MoonAltarOrb!"""
    gcw.clear_scene()
    stone = gcw.gmat("MoonShrine_MossStone", (0.78, 0.80, 0.74), roughness=0.76)
    vermilion = gcw.gmat("MoonShrine_Vermilion", (0.86, 0.24, 0.20), roughness=0.46)
    cedar = gcw.gmat("MoonShrine_DarkCedar", (0.28, 0.18, 0.14), roughness=0.58)
    roof_tile = gcw.gmat("MoonShrine_CeladonRoof", (0.20, 0.48, 0.44), roughness=0.48)
    bamboo = gcw.gmat("MoonShrine_JadeBamboo", (0.24, 0.68, 0.36), roughness=0.44)
    bamboo_leaf = gcw.gmat("MoonShrine_BambooLeaf", (0.34, 0.78, 0.42), roughness=0.52)
    gold = gcw.gmat("MoonShrine_MoonGold", (1.0, 0.84, 0.30), roughness=0.20, metallic=0.84)
    moon_glow = gcw.gmat("MoonShrine_MoonGlow", (1.0, 0.95, 0.74), roughness=0.12, emission_srgb=(1.0, 0.92, 0.56), emission_strength=3.0)
    lantern_glow = gcw.gmat("MoonShrine_PaperGlow", (1.0, 0.86, 0.46), roughness=0.18, emission_srgb=(1.0, 0.82, 0.36), emission_strength=2.4)

    shrine_parts = [
        # Two-tiered mossy granite temple platform + stone entrance steps facing -Y (Godot +Z)
        gcw.add_prim("cyl", "ShrinePlinthLow", stone, loc=(0.0, 0.0, 0.35), radius=4.35, depth=0.72, vertices=20),
        gcw.add_prim("cyl", "ShrinePlinthTop", stone, loc=(0.0, 0.0, 0.86), radius=3.55, depth=0.42, vertices=20),
        gcw.add_prim("cube", "ShrineStep1", stone, loc=(0.0, -3.95, 0.28), scale=(2.30, 1.05, 0.52)),
        gcw.add_prim("cube", "ShrineStep2", stone, loc=(0.0, -3.45, 0.66), scale=(2.10, 0.78, 0.42)),
        # Central carved lotus offering pedestal
        gcw.add_prim("cyl", "ShrineAltarBase", stone, loc=(0.0, 0.0, 1.48), radius=0.82, depth=0.88, vertices=16),
        gcw.add_prim("torus", "ShrineAltarGoldRim", gold, loc=(0.0, 0.0, 1.92), major_radius=0.84, minor_radius=0.075, major_segments=22, minor_segments=8),
        # Upper cedar beam frame & exact bmesh gable roof with upturned golden ridge!
        gcw.add_prim("cube", "ShrineHeaderFrame", cedar, loc=(0.0, 0.0, 4.32), scale=(4.35, 3.85, 0.34)),
        _make_gable_prism("ShrineGablePrism", cedar, half_w=2.16, y0=-1.86, y1=1.86, z_base=4.44, z_peak=5.95),
        gcw.add_prim("cube", "ShrineRoofL", roof_tile, loc=(-1.42, 0.0, 5.20), rot_deg=(0, -33, 0), scale=(3.48, 4.68, 0.24)),
        gcw.add_prim("cube", "ShrineRoofR", roof_tile, loc=(1.42, 0.0, 5.20), rot_deg=(0, 33, 0), scale=(3.48, 4.68, 0.24)),
        gcw.add_prim("cube", "ShrineRoofRidge", gold, loc=(0.0, 0.0, 6.08), scale=(0.34, 4.92, 0.28)),
        gcw.add_prim("sphere", "ShrineRidgeFinialF", gold, loc=(0.0, -2.52, 6.26), radius=0.26, segments=14, ring_count=8),
        gcw.add_prim("sphere", "ShrineRidgeFinialB", gold, loc=(0.0, 2.52, 6.26), radius=0.26, segments=14, ring_count=8),
        # Golden crescent moon crest mounted at the front shrine gable!
        gcw.add_prim("torus", "ShrineFrontMoon", gold, loc=(0.0, -2.02, 5.18), rot_deg=(90, 0, 0), major_radius=0.58, minor_radius=0.095, major_segments=24, minor_segments=8),
    ]
    # 4 Vermilion Temple Pillars + 2 Flanking Glowing Stone Lanterns (Toro)!
    for px in (-1.92, 1.92):
        for py in (-1.65, 1.65):
            shrine_parts.append(gcw.add_prim("cyl", f"ShrinePillar_{px}_{py}", vermilion, loc=(px, py, 2.68), radius=0.21, depth=3.35, vertices=14))
            shrine_parts.append(gcw.add_prim("cyl", f"ShrinePillarBase_{px}_{py}", cedar, loc=(px, py, 1.15), radius=0.28, depth=0.32, vertices=14))
        # Glowing stone garden lanterns flanking the front entrance steps
        shrine_parts.append(gcw.add_prim("cyl", f"ShrineLanternPost_{px}", stone, loc=(px * 1.48, -3.20, 1.30), radius=0.20, depth=1.50, vertices=10))
        shrine_parts.append(gcw.add_prim("cube", f"ShrineLanternCore_{px}", lantern_glow, loc=(px * 1.48, -3.20, 2.25), scale=(0.48, 0.48, 0.56)))
        shrine_parts.append(gcw.add_prim("cone", f"ShrineLanternCap_{px}", stone, loc=(px * 1.48, -3.20, 2.75), radius1=0.52, radius2=0.08, depth=0.45, vertices=6))

    # Enchanted Princess Kaguya Bamboo Grove: 10 lush segmented jade bamboo stalks w/ airy angled frond clusters!
    bamboo_angles = [0.22, 0.52, 0.85, 1.18, 1.52, 1.88, 2.22, 2.55, 2.86, 3.12]
    for bi, ang in enumerate(bamboo_angles):
        rad = 4.55 + (bi % 2) * 0.65
        bx = math.cos(ang) * rad
        by = math.sin(ang) * rad
        bh = 5.4 + (bi % 3) * 1.25
        lean_x = math.cos(ang) * 4.5
        lean_y = math.sin(ang) * 4.5
        shrine_parts.append(gcw.add_prim("cyl", f"BambooStalk_{bi}", bamboo, loc=(bx, by, bh * 0.5), rot_deg=(lean_y, -lean_x, 0), radius=0.140, depth=bh, vertices=10))
        # Bamboo segment nodes
        for seg_z in (1.4, 2.8, 4.2):
            if seg_z < bh - 0.5:
                shrine_parts.append(gcw.add_prim("torus", f"BambooNode_{bi}_{seg_z}", gold, loc=(bx, by, seg_z), major_radius=0.150, minor_radius=0.024, major_segments=12, minor_segments=6))
        # Graceful outward-spraying Ghibli bamboo leaf fronds (slender angled leaf blades instead of flat discs!)
        for li in range(3):
            lang = ang + (li - 1) * 0.92 + (bi % 2) * 0.35
            lz = bh - 0.15 - li * 0.62
            lx = bx + math.cos(lang) * 0.55
            ly = by + math.sin(lang) * 0.55
            shrine_parts.append(gcw.add_prim(
                "sphere", f"BambooFrond_{bi}_{li}", bamboo_leaf,
                loc=(lx, ly, lz), rot_deg=(18.0, 26.0, math.degrees(lang)),
                scale=(0.88, 0.24, 0.14), segments=10, ring_count=6,
            ))

    # Separate pivoted MoonAltarOrb hovering above the altar so WorldBuilder._process() bobs & rotates it live!
    orb_z = 2.88
    orb_parts = [
        gcw.add_prim("sphere", "MoonOrbCore", moon_glow, loc=(0.0, 0.0, orb_z), radius=0.46, segments=20, ring_count=12),
        gcw.add_prim("torus", "MoonOrbRingA", gold, loc=(0.0, 0.0, orb_z), rot_deg=(32, 18, 0), major_radius=0.72, minor_radius=0.055, major_segments=26, minor_segments=8),
        gcw.add_prim("torus", "MoonOrbRingB", gold, loc=(0.0, 0.0, orb_z), rot_deg=(-38, -24, 0), major_radius=0.86, minor_radius=0.040, major_segments=26, minor_segments=8),
    ]
    shrine_obj = gcw.join_parts(shrine_parts, "BambooMoonShrineBody", pivot=(0.0, 0.0, 0.0))
    orb_obj = gcw.join_parts(orb_parts, "MoonAltarOrb", pivot=(0.0, 0.0, orb_z))
    gcw.export_static_glb([shrine_obj, orb_obj], "ghibli_bamboo_moon_shrine.glb", "GhibliBambooMoonShrine_AO", 1024, 0.65, join_all=False)


def build_starlight_balloon():
    """8. ghibli_starlight_balloon.glb — Whimsical Ghibli Starlight Hot-Air Balloon w/ scalloped indigo-cream-gold envelope, wicker gondola, brass lanterns & flickering BalloonBurnerFlame!"""
    gcw.clear_scene()
    indigo = gcw.gmat("Balloon_StarIndigo", (0.18, 0.28, 0.56), roughness=0.48)
    cream = gcw.gmat("Balloon_WarmCream", (0.98, 0.94, 0.84), roughness=0.52)
    crimson = gcw.gmat("Balloon_SunsetRed", (0.86, 0.26, 0.24), roughness=0.48)
    gold = gcw.gmat("Balloon_StarGold", (0.98, 0.80, 0.26), roughness=0.22, metallic=0.84)
    wicker = gcw.gmat("Balloon_WickerBasket", (0.64, 0.42, 0.22), roughness=0.70)
    rope = gcw.gmat("Balloon_RigRope", (0.46, 0.34, 0.20), roughness=0.72)
    flame = gcw.gmat("Balloon_BurnerGlow", (1.0, 0.72, 0.20), roughness=0.12, emission_srgb=(1.0, 0.66, 0.16), emission_strength=3.6)
    star_glow = gcw.gmat("Balloon_StarGlow", (1.0, 0.94, 0.54), roughness=0.14, emission_srgb=(1.0, 0.90, 0.44), emission_strength=2.6)

    # Origin z=0 is the bottom of the wicker gondola basket (total height ~8.8m!)
    hull_parts = [
        # Woven wicker gondola basket + brass corner rails + stacked starlight parcels inside!
        gcw.add_prim("cube", "BalloonBasketFloor", wicker, loc=(0.0, 0.0, 0.65), scale=(1.75, 1.75, 1.25)),
        gcw.add_prim("torus", "BalloonBasketRim", gold, loc=(0.0, 0.0, 1.32), scale=(1.0, 1.0, 0.65), major_radius=1.18, minor_radius=0.09, major_segments=16, minor_segments=8),
        gcw.add_prim("cube", "BalloonCargoBox1", crimson, loc=(-0.38, 0.24, 1.15), rot_deg=(0, 0, 18), scale=(0.62, 0.58, 0.55)),
        gcw.add_prim("cube", "BalloonCargoBox2", indigo, loc=(0.38, -0.22, 1.18), rot_deg=(0, 0, -14), scale=(0.58, 0.58, 0.60)),
        gcw.add_prim("sphere", "BalloonCargoStar", star_glow, loc=(0.38, -0.22, 1.54), radius=0.14, segments=10, ring_count=6),
        # Brass burner frame ring directly above basket
        gcw.add_prim("torus", "BalloonBurnerRing", gold, loc=(0.0, 0.0, 2.38), major_radius=0.58, minor_radius=0.075, major_segments=18, minor_segments=8),
        # Plump Ghibli Hot-Air Balloon Envelope: tapered lower skirt + lush round upper dome + golden crown finial!
        gcw.add_prim("cone", "BalloonLowerSkirt", cream, loc=(0.0, 0.0, 3.85), radius1=1.08, radius2=2.65, depth=2.45, vertices=24),
        gcw.add_prim("sphere", "BalloonUpperDome", indigo, loc=(0.0, 0.0, 5.85), scale=(2.82, 2.82, 2.68), segments=28, ring_count=16),
        gcw.add_prim("torus", "BalloonEquatorBand", crimson, loc=(0.0, 0.0, 5.65), major_radius=2.84, minor_radius=0.22, major_segments=32, minor_segments=10),
        gcw.add_prim("torus", "BalloonGoldTrimLow", gold, loc=(0.0, 0.0, 4.90), major_radius=2.64, minor_radius=0.11, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "BalloonGoldTrimHigh", gold, loc=(0.0, 0.0, 6.50), major_radius=2.72, minor_radius=0.11, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "BalloonThroatRing", gold, loc=(0.0, 0.0, 2.68), major_radius=1.10, minor_radius=0.095, major_segments=24, minor_segments=8),
        gcw.add_prim("cone", "BalloonCrownCap", gold, loc=(0.0, 0.0, 8.65), radius1=0.52, radius2=0.06, depth=0.62, vertices=14),
        gcw.add_prim("sphere", "BalloonCrownStar", star_glow, loc=(0.0, 0.0, 9.05), radius=0.22, segments=12, ring_count=8),
    ]
    # 8 Smoothly blended alternating cream & crimson scalloped gores + 8 glowing gold stars around equator!
    for ri in range(8):
        ang = (ri / 8.0) * math.tau
        rib_mat = cream if (ri % 2 == 0) else crimson
        rx = math.cos(ang) * 2.02
        ry = math.sin(ang) * 2.02
        hull_parts.append(gcw.add_prim(
            "sphere", f"BalloonRib_{ri}", rib_mat,
            loc=(rx, ry, 5.82), rot_deg=(0, 0, math.degrees(ang)),
            scale=(0.88, 0.98, 2.52), segments=16, ring_count=12,
        ))
        sx = math.cos(ang + math.pi / 8.0) * 2.90
        sy = math.sin(ang + math.pi / 8.0) * 2.90
        hull_parts.append(gcw.add_prim("sphere", f"BalloonStarMedallion_{ri}", star_glow, loc=(sx, sy, 5.65), radius=0.22, segments=12, ring_count=8))

    # 4 Taut rope rigging cables + 4 glowing brass hanging gondola lanterns + 4 crimson pennants!
    for ci in range(4):
        ang = (ci / 4.0) * math.tau + math.pi / 4.0
        bx = math.cos(ang) * 0.96
        by = math.sin(ang) * 0.96
        hull_parts.append(gcw.add_prim("cyl", f"BalloonRope_{ci}", rope, loc=(bx, by, 2.02), radius=0.048, depth=1.52, vertices=8))
        lx = math.cos(ang) * 1.28
        ly = math.sin(ang) * 1.28
        hull_parts.append(gcw.add_prim("sphere", f"BalloonLantern_{ci}", star_glow, loc=(lx, ly, 1.38), radius=0.17, segments=12, ring_count=8))
        px = math.cos(ang) * 2.86
        py = math.sin(ang) * 2.86
        hull_parts.append(gcw.add_prim("cone", f"BalloonPennant_{ci}", crimson, loc=(px, py, 4.45), rot_deg=(180, 0, math.degrees(ang)), radius1=0.22, radius2=0.02, depth=0.88, vertices=6))

    # Separate pivoted BalloonBurnerFlame inside the brass throat so WorldBuilder._process() pulses it live!
    flame_z = 2.85
    flame_parts = [
        gcw.add_prim("cone", "BalloonFlameOuter", flame, loc=(0.0, 0.0, flame_z), radius1=0.38, radius2=0.06, depth=0.92, vertices=14),
        gcw.add_prim("sphere", "BalloonFlameCore", star_glow, loc=(0.0, 0.0, flame_z - 0.12), radius=0.30, segments=14, ring_count=8),
    ]
    hull_obj = gcw.join_parts(hull_parts, "StarlightBalloonBody", pivot=(0.0, 0.0, 0.0))
    flame_obj = gcw.join_parts(flame_parts, "BalloonBurnerFlame", pivot=(0.0, 0.0, flame_z))
    gcw.export_static_glb([hull_obj, flame_obj], "ghibli_starlight_balloon.glb", "GhibliStarlightBalloon_AO", 1024, 0.65, join_all=False)


def main():
    if "--outfits-only" in sys.argv:
        build_kaguya_moon_princess_female()
        build_baron_cat_gentleman_male()
        print("[ROUND46] Re-exported Round 46 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_moon_cloud_ribbon()
        build_baron_tophat()
        print("[ROUND46] Re-exported Round 46 hero accessories cleanly!")
        return
    if "--polish-chars" in sys.argv:
        build_kaguya_moon_princess_female()
        build_baron_cat_gentleman_male()
        build_chicken_moon_bunny()
        print("[ROUND46] POLISHED CHARS & MOON BUNNY RE-EXPORTED CLEANLY!")
        return
    if "--props-only" in sys.argv:
        build_bamboo_moon_shrine()
        build_starlight_balloon()
        print("[ROUND46] LANDMARK & SKY BALLOON RE-EXPORTED CLEANLY!")
        return
    build_kaguya_moon_princess_female()
    build_baron_cat_gentleman_male()
    build_moon_cloud_ribbon()
    build_baron_tophat()
    build_chicken_moon_bunny()
    build_chicken_lotus_lantern()
    build_bamboo_moon_shrine()
    build_starlight_balloon()
    print("[ROUND46] ALL 8 STUDIO GHIBLI KAGUYA MOON-SHRINE & STARLIGHT BALLOON ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
