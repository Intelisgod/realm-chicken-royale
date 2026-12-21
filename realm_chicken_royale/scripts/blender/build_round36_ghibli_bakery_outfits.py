# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 36 Studio Ghibli Wind Princess, Forest Wanderer, Totoro Leaf Hats & Seaside Bakery (Blender 5.3.1 OptiX)
Builds & exports 5 brand-new Studio Ghibli 3D assets with baked OptiX AO:
  1. assets/models/heroes_female/WindPrincess.glb     — Nausicaa-inspired cerulean wind tunic, ivory collar & insignia, braided side hair & 21 HeroRig anims
  2. assets/models/heroes_male/ForestWanderer.glb     — Ashitaka/Totoro forest cloak-tunic, cream shoulder wrap, crimson-gold sash & 21 HeroRig anims
  3. assets/models/custom/acc_head_totoro_leaf_hood.glb — Cozy sage forest-spirit ears headband crowned with bright emerald Totoro lotus leaf & dewdrop
  4. assets/models/custom/chicken_hat_totoro_leaf.glb   — Iconic Miyazaki green lotus-leaf rain umbrella with water droplet & acorn for Royal Chicken
  5. assets/models/custom/ghibli_seaside_bakery.glb     — Kiki's Cozy Seaside Bakery cottage with sealed half-timber gables, striped awning, glowing bread window & chimney!
"""

import math
import os
import sys
import bpy
import bmesh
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
    print(f"[ROUND36] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_wind_princess_female():
    """1. heroes_female/WindPrincess.glb — Nausicaa-inspired cerulean wind tunic, ivory collar & crimson wind insignia."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Valley-of-the-Wind cerulean tunic, ivory wind collar & boots, auburn-copper hair, gold-crimson chest crest
    roster._set_mat_color(mats["primary"], (0.18, 0.44, 0.78), roughness=0.62, metallic=0.06)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.88), roughness=0.68, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.34, 0.24), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.50, 0.32, 0.18), roughness=0.56, metallic=0.05)
    roster._set_mat_color(mats["hair"], (0.68, 0.30, 0.18), roughness=0.48, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.56, 0.24, 0.14), roughness=0.46, metallic=0.02)

    head_obj = ch.build_cute_head_and_face(mats)

    # Soft windswept shoulder-length Princess bob with gentle outward flicks & twin gold wind earrings!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.165, scale_y=0.94)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 11))
    for bi in range(11):
        u = (bi / 10.0) * 2.0 - 1.0
        ang = u * math.radians(132.0)
        sx, cy = math.sin(ang), math.cos(ang)
        if cy < -0.45:
            continue
        hair_parts.append(ch.build_loft_tube(
            f"WindHair_{bi}", mats["hair"],
            [
                (sx * 0.230, cy * 0.220, HEAD_Z + 0.05),
                (sx * 0.252, cy * 0.240, HEAD_Z - 0.09),
                (sx * 0.275, cy * 0.255, HEAD_Z - 0.195),
            ],
            [0.040, 0.044, 0.018], n_seg=10, aspect_y=0.64,
        ))
    # Cute wind-pilot ivory & gold headband ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.build_loft_tube("WindPilotBand", mats["primary_light"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.226, HEAD_Z + 0.145)
            for a in [math.radians(-110 + 220 * i / 18.0) for i in range(19)]
        ], [0.018] * 19, n_seg=8, aspect_y=0.65),
        ch.add_prim("sphere", "WindCrestL", mats["bronze"], loc=(-0.052, -0.232, HEAD_Z + 0.155), rot=(0, 0, math.radians(-18)), scale=(0.044, 0.014, 0.022), segments=12, ring_count=8),
        ch.add_prim("sphere", "WindCrestR", mats["bronze"], loc=(0.052, -0.232, HEAD_Z + 0.155), rot=(0, 0, math.radians(18)), scale=(0.044, 0.014, 0.022), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.240, HEAD_Z + 0.155), radius=0.022, segments=12, ring_count=8)
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic flared cerulean wind-tunic with ivory high collar, golden wind-crest & utility belt!
    t_mesh = [
        ch.build_lathe_shell("WindNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("WindTunic", mats["primary"], [
            (0.118, 1.095),
            (0.175, 1.040),
            (0.186, 0.935),
            (0.170, 0.825),
            (0.208, 0.715),
            (0.268, 0.570),
            (0.305, 0.455),
            (0.312, 0.425),
        ], n_seg=32, scale_y=0.88),
        # Crisp ivory rolled pilot collar & hem trim
        ch.add_prim("torus", "WindCollar", mats["primary_light"], loc=(0.0, 0.0, 1.090), scale=(1.0, 0.92, 0.90), major_radius=0.128, minor_radius=0.032, major_segments=24, minor_segments=10),
        ch.add_prim("torus", "WindTunicHem", mats["primary_light"], loc=(0.0, 0.0, 0.432), scale=(1.0, 0.88, 1.0), major_radius=0.306, minor_radius=0.016, major_segments=28, minor_segments=10),
        # Signature Valley-of-the-Wind chest emblem (ivory + crimson/gold chevron)
        ch.add_prim("sphere", "WindChestPanel", mats["primary_light"], loc=(0.0, -0.158, 0.955), scale=(0.098, 0.022, 0.065), segments=14, ring_count=10),
        ch.add_prim("sphere", "WindChestCrest", mats["cape"], loc=(0.0, -0.174, 0.955), scale=(0.056, 0.014, 0.038), segments=12, ring_count=8),
        ch.add_prim("sphere", "WindChestGem", mats["bronze"], loc=(0.0, -0.184, 0.955), radius=0.018, segments=10, ring_count=8),
        # Warm leather pilot utility belt + brass buckle + twin field pouches
        ch.add_prim("torus", "WindBelt", mats["leather"], loc=(0.0, 0.0, 0.820), scale=(1.0, 0.88, 1.0), major_radius=0.178, minor_radius=0.024, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "WindBuckle", mats["bronze"], loc=(0.0, -0.174, 0.820), scale=(0.052, 0.022, 0.046)),
        ch.add_prim("cube", "WindPouchL", mats["leather"], loc=(-0.178, -0.02, 0.745), rot=(0, math.radians(-12), 0), scale=(0.058, 0.088, 0.098)),
        ch.add_prim("cube", "WindPouchR", mats["leather"], loc=(0.178, -0.02, 0.745), rot=(0, math.radians(12), 0), scale=(0.058, 0.088, 0.098)),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.07, length=0.48, top_w=0.13, bot_w=0.22, y0=0.135, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "leather", puff_shoulder=False, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary_light", "primary_light", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "WindPrincess.glb", "Ghibli_WindPrincess_AO")


def build_forest_wanderer_male():
    """2. heroes_male/ForestWanderer.glb — Ashitaka/Totoro forest cloak-tunic, cream shoulder mantle & crimson-gold sash."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Deep forest indigo-emerald traveler tunic, warm ivory woven mantle, crimson waist sash & dark espresso hair
    roster._set_mat_color(mats["primary"], (0.16, 0.36, 0.42), roughness=0.66, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.96, 0.92, 0.82), roughness=0.74, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.76, 0.24, 0.22), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.40, 0.26, 0.16), roughness=0.58, metallic=0.05)
    roster._set_mat_color(mats["hair"], (0.18, 0.16, 0.20), roughness=0.48, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.16, 0.14, 0.18), roughness=0.46, metallic=0.02)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, braids_obj, tiara_obj, gem_obj = roster._build_male_hair(mats, "swept")

    # Add cozy woven crimson-ivory forehead traveler tie ("HeroTiara" + "TiaraGem")
    tp = [
        ch.build_loft_tube("ForestTieBand", mats["primary_light"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.228, HEAD_Z + 0.152)
            for a in [math.radians(-165 + 330 * i / 20.0) for i in range(21)]
        ], [0.018] * 21, n_seg=8, aspect_y=0.60),
        ch.add_prim("sphere", "ForestTieKnot", mats["cape"], loc=(0.0, -0.236, HEAD_Z + 0.155), scale=(0.044, 0.018, 0.026), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(tp, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, -0.246, HEAD_Z + 0.155), radius=0.015, segments=10, ring_count=6)

    # Woodland tunic + draped woven ivory traveler shoulder poncho + layered crimson-gold waist sash!
    t_mesh = [
        ch.build_lathe_shell("ForNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("ForTunic", mats["primary"], [
            (0.125, 1.095),
            (0.190, 1.035),
            (0.198, 0.920),
            (0.186, 0.800),
            (0.210, 0.695),
            (0.232, 0.585),
            (0.238, 0.555),
        ], n_seg=30, scale_y=0.87),
        # Draped cream woven woodland shoulder mantle
        ch.build_lathe_shell("ForShoulderMantle", mats["primary_light"], [
            (0.128, 1.105),
            (0.225, 1.030),
            (0.245, 0.945),
            (0.232, 0.920),
        ], n_seg=28, scale_y=0.90),
        # Golden forest amulet medallion hanging on chest
        ch.add_prim("sphere", "ForAmulet", mats["bronze"], loc=(0.0, -0.214, 0.952), scale=(0.036, 0.014, 0.042), segments=12, ring_count=8),
        ch.add_prim("sphere", "ForAmuletGem", mats["gem"], loc=(0.0, -0.224, 0.952), radius=0.015, segments=10, ring_count=6),
        # Layered crimson cloth sash & golden braided cord around waist!
        ch.add_prim("torus", "ForSash", mats["cape"], loc=(0.0, 0.0, 0.785), scale=(1.0, 0.88, 1.0), major_radius=0.192, minor_radius=0.032, major_segments=26, minor_segments=10),
        ch.add_prim("torus", "ForGoldCord", mats["bronze"], loc=(0.0, 0.0, 0.785), scale=(1.0, 0.89, 1.0), major_radius=0.208, minor_radius=0.011, major_segments=26, minor_segments=8),
        ch.build_loft_tube("ForSashTailL", mats["cape"], [(-0.045, -0.185, 0.775), (-0.068, -0.205, 0.665), (-0.082, -0.210, 0.560)], [0.026, 0.030, 0.020], n_seg=8, aspect_y=0.40),
        ch.build_loft_tube("ForSashTailR", mats["cape"], [(0.045, -0.185, 0.775), (0.064, -0.205, 0.675), (0.075, -0.210, 0.585)], [0.026, 0.028, 0.018], n_seg=8, aspect_y=0.40),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.52, top_w=0.15, bot_w=0.26, y0=0.135, y1=0.265, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary_light", "cape", "leather", puff_shoulder=False, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary", "leather", "primary_light")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "ForestWanderer.glb", "Ghibli_ForestWanderer_AO")


def build_hero_totoro_leaf_hood():
    """3. acc_head_totoro_leaf_hood.glb — Cozy sage forest-spirit ears headband crowned with bright green Totoro lotus leaf!"""
    gcw.clear_scene()
    fur = gcw.gmat("TotoroHead_SageFur", (0.48, 0.52, 0.50), roughness=0.82)
    fur_in = gcw.gmat("TotoroHead_CreamBelly", (0.94, 0.90, 0.80), roughness=0.80)
    leaf = gcw.gmat("TotoroHead_LotusLeaf", (0.28, 0.72, 0.32), roughness=0.60)
    stem = gcw.gmat("TotoroHead_Stem", (0.22, 0.54, 0.24), roughness=0.68)
    dew = gcw.gmat("TotoroHead_DewDrop", (0.58, 0.94, 1.0), roughness=0.10, emission_srgb=(0.56, 0.94, 1.0), emission_strength=1.4)

    # Snug fluffy spirit headband + cute tall Totoro ears tilted cleanly outward & bright lotus umbrella leaf nestled between them!
    band_pts = [Vector((math.sin(a) * 0.186, -math.cos(a) * 0.172, 0.005 + math.cos(a) * 0.020)) for a in [math.radians(-115 + 230 * i / 18.0) for i in range(19)]]
    parts = [
        ch.build_loft_tube("TotoroHeadBand", fur, band_pts, [0.022] * 19, n_seg=10),
        # Cute tall pointed Totoro spirit ears angled neatly outward clear of the lotus leaf dome!
        gcw.add_prim("cone", "TotoroEarL", fur, loc=(-0.158, 0.012, 0.095), rot_deg=(4, -24, 0), radius1=0.044, radius2=0.010, depth=0.170, vertices=14),
        gcw.add_prim("cone", "TotoroEarR", fur, loc=(0.158, 0.012, 0.095), rot_deg=(4, 24, 0), radius1=0.044, radius2=0.010, depth=0.170, vertices=14),
        gcw.add_prim("cone", "TotoroEarInL", fur_in, loc=(-0.160, -0.008, 0.092), rot_deg=(4, -24, 0), radius1=0.024, radius2=0.006, depth=0.115, vertices=10),
        gcw.add_prim("cone", "TotoroEarInR", fur_in, loc=(0.160, -0.008, 0.092), rot_deg=(4, 24, 0), radius1=0.024, radius2=0.006, depth=0.115, vertices=10),
        # Curved green lotus-leaf cap sitting cleanly between the ears without intersecting them!
        gcw.add_prim("sphere", "TotoroLeafDome", leaf, loc=(0.0, -0.005, 0.082), rot_deg=(-8, 6, 0), scale=(0.152, 0.148, 0.056), segments=22, ring_count=12),
        ch.build_loft_tube("TotoroLeafStem", stem, [Vector((0.0, 0.005, 0.128)), Vector((0.022, 0.015, 0.205)), Vector((0.060, 0.005, 0.226))], [0.013, 0.010, 0.008], n_seg=8),
        # Shimmering morning dewdrop perched cleanly atop the leaf!
        gcw.add_prim("sphere", "TotoroDew", dew, loc=(-0.068, -0.065, 0.126), scale=(0.024, 0.024, 0.019), segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "acc_head_totoro_leaf_hood.glb", "AccTotoroLeafHood_AO", 512, 0.22, join_all=True)


def build_chicken_totoro_leaf():
    """4. chicken_hat_totoro_leaf.glb — Iconic green Totoro lotus-leaf rain umbrella with water droplet & acorn for Royal Chicken!"""
    gcw.clear_scene()
    leaf = gcw.gmat("ChickLeaf_Green", (0.26, 0.72, 0.30), roughness=0.58)
    vein = gcw.gmat("ChickLeaf_Vein", (0.48, 0.86, 0.42), roughness=0.62)
    stem = gcw.gmat("ChickLeaf_Stem", (0.20, 0.50, 0.22), roughness=0.70)
    dew = gcw.gmat("ChickLeaf_Dew", (0.62, 0.96, 1.0), roughness=0.10, emission_srgb=(0.56, 0.94, 1.0), emission_strength=1.5)
    acorn = gcw.gmat("ChickLeaf_Acorn", (0.62, 0.40, 0.20), roughness=0.68)
    acorn_cap = gcw.gmat("ChickLeaf_AcornCap", (0.38, 0.24, 0.13), roughness=0.78)
    cz = 0.995

    # Broad gently rippled umbrella lotus leaf dome covering chicken's crown cleanly!
    leaf_rings = []
    for i in range(10):
        t = i / 9.0
        ang = t * math.pi * 0.48
        r = max(0.015, 0.425 * math.cos(ang))
        z = cz + 0.030 + 0.225 * math.sin(ang)
        ring = []
        for s in range(28):
            a = s * math.tau / 28.0
            ripple = 0.020 * (1.0 - t) * math.sin(a * 6.0)
            ring.append(Vector((math.cos(a) * r, math.sin(a) * r, z + ripple)))
        leaf_rings.append(ring)
    dome = gcw.build_loft_rings("ChickTotoroLeafDome", leaf, leaf_rings, closed_caps=True)

    parts = [
        dome,
        # Curved lotus stem twisting playfully at top
        ch.build_loft_tube("ChickTotoroStem", stem, [
            Vector((0.0, 0.0, cz + 0.245)),
            Vector((0.035, 0.015, cz + 0.355)),
            Vector((0.105, 0.010, cz + 0.385)),
        ], [0.022, 0.016, 0.014], n_seg=10),
        # Glowing water droplet & cute golden woodland acorn resting on the leaf!
        gcw.add_prim("sphere", "ChickTotoroDew", dew, loc=(-0.165, -0.180, cz + 0.185), scale=(0.044, 0.044, 0.034), segments=14, ring_count=10),
        gcw.add_prim("sphere", "ChickAcornNut", acorn, loc=(0.155, -0.175, cz + 0.175), rot_deg=(12, -18, 0), scale=(0.046, 0.046, 0.060), segments=12, ring_count=8),
        gcw.add_prim("sphere", "ChickAcornCap", acorn_cap, loc=(0.165, -0.175, cz + 0.215), rot_deg=(12, -18, 0), scale=(0.052, 0.052, 0.030), segments=12, ring_count=8),
    ]
    # 6 bright green radial leaf veins along upper leaf dome
    for vi in range(6):
        va = vi * math.tau / 6.0
        parts.append(ch.build_loft_tube(f"ChickLeafVein_{vi}", vein, [
            Vector((0.0, 0.0, cz + 0.252)),
            Vector((math.cos(va) * 0.21, math.sin(va) * 0.21, cz + 0.195)),
            Vector((math.cos(va) * 0.37, math.sin(va) * 0.37, cz + 0.068)),
        ], [0.012, 0.010, 0.006], n_seg=6))

    gcw.export_static_glb(parts, "chicken_hat_totoro_leaf.glb", "ChickenHatTotoroLeaf_AO", 512, 0.24, join_all=True)


def _add_sealed_flared_roof_and_gables(parts, prefix, m_roof, m_wall, m_wood, cx, cy, z_eave, half_w, half_d, ridge_h):
    """Build a Studio Ghibli flared terracotta gable roof + 100% SEALED curved half-timber gable walls (zero gaps!)."""
    # Roof loft across 5 profile stations (eave L -> mid L -> ridge -> mid R -> eave R) along Y
    def prof_pts(y_val):
        over = 0.42
        return [
            Vector((cx - half_w - over, y_val, z_eave - 0.12)),
            Vector((cx - half_w * 0.54, y_val, z_eave + ridge_h * 0.46)),
            Vector((cx, y_val, z_eave + ridge_h)),
            Vector((cx + half_w * 0.54, y_val, z_eave + ridge_h * 0.46)),
            Vector((cx + half_w + over, y_val, z_eave - 0.12)),
        ]
    roof_mesh = bpy.data.meshes.new(prefix + "_RoofMesh")
    roof_obj = bpy.data.objects.new(prefix + "_Roof", roof_mesh)
    ch.link_obj(roof_obj)
    bm = bmesh.new()
    y_vals = [cy - half_d - 0.45, cy - half_d * 0.35, cy + half_d * 0.35, cy + half_d + 0.45]
    rows = [[bm.verts.new(p) for p in prof_pts(yv)] for yv in y_vals]
    for r in range(len(rows) - 1):
        for c in range(len(rows[r]) - 1):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.22)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(roof_mesh)
    bm.free()
    roof_obj.data.materials.append(m_roof)
    ch.set_smooth(roof_obj)
    parts.append(roof_obj)

    # Ridge beam cap
    parts.append(gcw.add_prim("cyl", f"{prefix}_Ridge", m_wood, loc=(cx, cy, z_eave + ridge_h + 0.12), rot_deg=(90, 0, 0), radius=0.14, depth=(half_d + 0.50) * 2.0, vertices=10))

    # SEALED curved front & back gable infill triangles + half-timber beams!
    for sgn, tag in ((-1.0, "Front"), (1.0, "Back")):
        gy = cy + sgn * (half_d - 0.04)
        g_mesh = bpy.data.meshes.new(f"{prefix}_Gable_{tag}_Mesh")
        g_obj = bpy.data.objects.new(f"{prefix}_Gable_{tag}", g_mesh)
        ch.link_obj(g_obj)
        gbm = bmesh.new()
        v_bl = gbm.verts.new((cx - half_w, gy, z_eave - 0.08))
        v_br = gbm.verts.new((cx + half_w, gy, z_eave - 0.08))
        v_ml = gbm.verts.new((cx - half_w * 0.54, gy, z_eave + ridge_h * 0.46))
        v_mr = gbm.verts.new((cx + half_w * 0.54, gy, z_eave + ridge_h * 0.46))
        v_top = gbm.verts.new((cx, gy, z_eave + ridge_h))
        gbm.faces.new((v_bl, v_br, v_mr, v_ml))
        gbm.faces.new((v_ml, v_mr, v_top))
        bmesh.ops.solidify(gbm, geom=list(gbm.faces), thickness=0.18)
        bmesh.ops.recalc_face_normals(gbm, faces=gbm.faces)
        gbm.to_mesh(g_mesh)
        gbm.free()
        g_obj.data.materials.append(m_wall)
        parts.append(g_obj)
        # Half-timber framing beams on the sealed gable!
        parts.append(gcw.add_prim("cube", f"{prefix}_GableTie_{tag}", m_wood, loc=(cx, gy + sgn * 0.08, z_eave + 0.02), scale=(half_w * 2.02, 0.16, 0.18)))
        parts.append(gcw.add_prim("cube", f"{prefix}_GableKing_{tag}", m_wood, loc=(cx, gy + sgn * 0.08, z_eave + ridge_h * 0.48), scale=(0.18, 0.16, ridge_h * 0.92)))


def build_ghibli_seaside_bakery():
    """5. ghibli_seaside_bakery.glb — Kiki's Cozy Seaside Bakery (sealed gables, striped awning, glowing pastry window & chimney!)."""
    gcw.clear_scene()
    stucco = gcw.gmat("Bakery_CreamStucco", (0.96, 0.91, 0.80), roughness=0.82)
    stone = gcw.gmat("Bakery_StoneBase", (0.58, 0.55, 0.50), roughness=0.86)
    timber = gcw.gmat("Bakery_WarmTimber", (0.42, 0.25, 0.14), roughness=0.72)
    roof_terra = gcw.gmat("Bakery_TerracottaRoof", (0.82, 0.34, 0.22), roughness=0.68)
    awn_red = gcw.gmat("Bakery_AwningRed", (0.84, 0.22, 0.22), roughness=0.66)
    awn_cream = gcw.gmat("Bakery_AwningCream", (0.98, 0.95, 0.86), roughness=0.68)
    win_glow = gcw.gmat("Bakery_WindowGlow", (1.0, 0.88, 0.52), roughness=0.18, emission_srgb=(1.0, 0.82, 0.40), emission_strength=2.2)
    bread = gcw.gmat("Bakery_GoldenBread", (0.88, 0.60, 0.24), roughness=0.66)
    brick = gcw.gmat("Bakery_BrickChimney", (0.70, 0.34, 0.24), roughness=0.82)
    brass = gcw.gmat("Bakery_Brass", (0.88, 0.68, 0.26), roughness=0.28, metallic=0.82)
    leaf_g = gcw.gmat("Bakery_BoxLeaf", (0.28, 0.64, 0.28), roughness=0.72)
    blossom = gcw.gmat("Bakery_BoxBlossom", (0.98, 0.56, 0.66), roughness=0.62)

    parts = [
        # Grounded cobblestone plinth + cozy two-story cream stucco cottage walls
        gcw.add_prim("cube", "BakeryFoundation", stone, loc=(0.0, 0.0, 0.26), scale=(6.2, 4.9, 0.52)),
        gcw.add_prim("cube", "BakeryWalls", stucco, loc=(0.0, 0.0, 2.05), scale=(5.8, 4.5, 3.10)),
        # Corner timber posts & horizontal half-timber mid-beam
        gcw.add_prim("cube", "BakeryPostFL", timber, loc=(-2.88, -2.24, 2.05), scale=(0.24, 0.24, 3.16)),
        gcw.add_prim("cube", "BakeryPostFR", timber, loc=(2.88, -2.24, 2.05), scale=(0.24, 0.24, 3.16)),
        gcw.add_prim("cube", "BakeryPostBL", timber, loc=(-2.88, 2.24, 2.05), scale=(0.24, 0.24, 3.16)),
        gcw.add_prim("cube", "BakeryPostBR", timber, loc=(2.88, 2.24, 2.05), scale=(0.24, 0.24, 3.16)),
        gcw.add_prim("cube", "BakeryMidBeamF", timber, loc=(0.0, -2.28, 2.48), scale=(5.96, 0.16, 0.18)),
        # Cozy arched wooden bakery door on right front (-Y face) with warm peek window
        gcw.add_prim("cube", "BakeryDoorFrame", timber, loc=(1.42, -2.26, 1.38), scale=(1.28, 0.24, 1.98)),
        gcw.add_prim("cube", "BakeryDoorPanel", brick, loc=(1.42, -2.33, 1.34), scale=(1.02, 0.14, 1.82)),
        gcw.add_prim("cube", "BakeryDoorWinGlow", win_glow, loc=(1.42, -2.41, 1.76), scale=(0.56, 0.06, 0.58)),
        gcw.add_prim("cube", "BakeryDoorMullV", timber, loc=(1.42, -2.44, 1.76), scale=(0.06, 0.04, 0.60)),
        gcw.add_prim("cube", "BakeryDoorMullH", timber, loc=(1.42, -2.44, 1.76), scale=(0.58, 0.04, 0.06)),
        gcw.add_prim("sphere", "BakeryDoorKnob", brass, loc=(1.05, -2.44, 1.24), radius=0.075, segments=10, ring_count=6),
        # Wide glowing pastry showcase window on left front with golden loaves & croissants displayed outside the warm pane!
        gcw.add_prim("cube", "BakeryShopWinFrame", timber, loc=(-1.05, -2.26, 1.52), scale=(2.45, 0.24, 1.38)),
        gcw.add_prim("cube", "BakeryShopWinGlow", win_glow, loc=(-1.05, -2.39, 1.52), scale=(2.18, 0.08, 1.12)),
        gcw.add_prim("cube", "BakeryShopMullL", timber, loc=(-1.42, -2.43, 1.52), scale=(0.07, 0.04, 1.14)),
        gcw.add_prim("cube", "BakeryShopMullR", timber, loc=(-0.68, -2.43, 1.52), scale=(0.07, 0.04, 1.14)),
        gcw.add_prim("cube", "BakeryWinSill", timber, loc=(-1.05, -2.48, 0.90), scale=(2.58, 0.46, 0.16)),
        # Golden artisan bread loaves & croissant displayed proudly on the sunlit window shelf!
        gcw.add_prim("sphere", "BakeryLoaf1", bread, loc=(-1.62, -2.54, 1.09), scale=(0.26, 0.16, 0.15), segments=12, ring_count=8),
        gcw.add_prim("sphere", "BakeryLoaf2", bread, loc=(-1.05, -2.54, 1.10), scale=(0.24, 0.17, 0.16), segments=12, ring_count=8),
        gcw.add_prim("torus", "BakeryWreathBread", bread, loc=(-0.45, -2.54, 1.13), rot_deg=(75, 0, 0), major_radius=0.17, minor_radius=0.065, major_segments=16, minor_segments=8),
        # Upper storybook glowing bedroom window on front gable with cross-mullions & blooming flower box!
        gcw.add_prim("cube", "BakeryUpWinFrame", timber, loc=(0.0, -2.28, 3.08), scale=(1.18, 0.20, 0.96)),
        gcw.add_prim("cube", "BakeryUpWinGlow", win_glow, loc=(0.0, -2.39, 3.08), scale=(0.94, 0.08, 0.74)),
        gcw.add_prim("cube", "BakeryUpMullV", timber, loc=(0.0, -2.43, 3.08), scale=(0.07, 0.04, 0.76)),
        gcw.add_prim("cube", "BakeryUpMullH", timber, loc=(0.0, -2.43, 3.08), scale=(0.96, 0.04, 0.07)),
        gcw.add_prim("cube", "BakeryFlowerBox", brick, loc=(0.0, -2.48, 2.58), scale=(1.16, 0.26, 0.20)),
        gcw.add_prim("sphere", "BakeryBushL", leaf_g, loc=(-0.34, -2.50, 2.74), scale=(0.24, 0.16, 0.14), segments=10, ring_count=6),
        gcw.add_prim("sphere", "BakeryBushC", leaf_g, loc=(0.0, -2.50, 2.76), scale=(0.28, 0.17, 0.15), segments=10, ring_count=6),
        gcw.add_prim("sphere", "BakeryBushR", leaf_g, loc=(0.34, -2.50, 2.74), scale=(0.24, 0.16, 0.14), segments=10, ring_count=6),
        gcw.add_prim("sphere", "BakeryBloomL", blossom, loc=(-0.26, -2.58, 2.80), radius=0.085, segments=10, ring_count=6),
        gcw.add_prim("sphere", "BakeryBloomC", blossom, loc=(0.04, -2.59, 2.83), radius=0.09, segments=10, ring_count=6),
        gcw.add_prim("sphere", "BakeryBloomR", blossom, loc=(0.30, -2.58, 2.79), radius=0.085, segments=10, ring_count=6),
        # Brick oven chimney rising warmly through the right roof slope!
        gcw.add_prim("cube", "BakeryChimney", brick, loc=(1.85, 0.85, 4.65), scale=(0.92, 0.92, 2.75)),
        gcw.add_prim("cube", "BakeryChimneyCap", stone, loc=(1.85, 0.85, 6.08), scale=(1.12, 1.12, 0.22)),
        # Hanging wooden bakery croissant sign swinging beside the front door!
        gcw.add_prim("cyl", "BakerySignArm", timber, loc=(2.55, -2.30, 2.55), rot_deg=(0, 90, 0), radius=0.055, depth=1.15, vertices=10),
        gcw.add_prim("cube", "BakerySignBoard", timber, loc=(2.78, -2.30, 2.12), scale=(0.85, 0.10, 0.56)),
        gcw.add_prim("torus", "BakerySignPretzel", bread, loc=(2.78, -2.37, 2.12), rot_deg=(90, 0, 0), major_radius=0.16, minor_radius=0.055, major_segments=16, minor_segments=8),
    ]
    # Iconic Studio Ghibli red-and-white striped bakery awning above the shop window!
    for si in range(7):
        ax = -2.10 + si * 0.35
        amat = awn_red if (si % 2 == 0) else awn_cream
        parts.append(gcw.add_prim("cube", f"BakeryAwning_{si}", amat, loc=(ax, -2.68, 2.26), rot_deg=(24, 0, 0), scale=(0.35, 0.96, 0.08)))
        parts.append(gcw.add_prim("sphere", f"BakeryScallop_{si}", amat, loc=(ax, -3.10, 2.02), scale=(0.175, 0.08, 0.12), segments=10, ring_count=6))

    # Sealed Studio Ghibli flared terracotta gable roof & half-timber gable walls!
    _add_sealed_flared_roof_and_gables(parts, "BakeryMain", roof_terra, stucco, timber, 0.0, 0.0, 3.60, 2.90, 2.25, 2.35)

    gcw.export_static_glb(parts, "ghibli_seaside_bakery.glb", "GhibliSeasideBakery_AO", 1024, 0.65, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_wind_princess_female()
        build_forest_wanderer_male()
        print("[ROUND36] Re-exported Round 36 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_hero_totoro_leaf_hood()
        print("[ROUND36] Re-exported Round 36 hero headgear cleanly!")
        return
    if "--props-only" not in sys.argv:
        build_wind_princess_female()
        build_forest_wanderer_male()
    build_hero_totoro_leaf_hood()
    build_chicken_totoro_leaf()
    build_ghibli_seaside_bakery()
    print("[ROUND36] Exported all 5 Round 36 Ghibli outfits, Totoro leaf hats & Seaside Bakery cleanly!")


if __name__ == "__main__":
    main()
