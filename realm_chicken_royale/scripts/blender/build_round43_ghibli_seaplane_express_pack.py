# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 43 Studio Ghibli Adriatic Sea-Pilot & Spirit Express Train Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/FioSeaMechanic.glb       — 16th Female Outfit: Fio Piccolo cream aviation coveralls, crimson neckerchief, tool belt & bouncy auburn curls + 21 HeroRig anims
  2. assets/models/heroes_male/PorcoAcePilot.glb          — 15th Male Outfit: Adriatic Ace beige belted trench coat, fluttering crimson scarf, brass buttons & dark pilot cap + 21 HeroRig anims
  3. assets/models/custom/acc_back_seaplane_prop_pack.glb — 23rd Back Accessory: Miniature crimson Adriatic biplane glider wings backpack w/ twin brass propellers & sky-blue wind ribbons
  4. assets/models/custom/acc_head_adriatic_flight_cap.glb — 23rd Headgear: Vintage chestnut leather aviator cap with plush shearling earflaps, amber brass goggles & tiny red scarf tail
  5. assets/models/custom/chicken_hat_seaplane_goggles.glb — 37th Chicken Hat: Crimson-and-cream seaplane pilot cap with brass top-propeller, turquoise goggles & white aviator scarf
  6. assets/models/custom/chicken_hat_spirit_conductor.glb — 38th Chicken Hat: Midnight-indigo Spirit Express train conductor cap with gold braid, winged-wheel badge & glowing lantern charm
  7. assets/models/custom/ghibli_spirit_express_train.glb — Moving World Event Train: Spirited-Away coastal crimson-and-cream Spirit Express electric-steam railcar w/ glowing arched windows & brass pantograph
  8. assets/models/custom/ghibli_adriatic_seaplane.glb    — Coastal Landmark: Iconic crimson-red Adriatic biplane seaplane on white-striped pontoons w/ rotatable SeaplanePropeller node!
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
    print(f"[ROUND43] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_fio_sea_mechanic_female():
    """1. heroes_female/FioSeaMechanic.glb — Sunny Mediterranean cream mechanic coveralls, crimson scarf, teal tool-belt & bouncy auburn curls."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Fio Piccolo sunny Adriatic workshop palette: warm cream-sand coveralls, sea-teal utility belt/pockets, bright crimson neckerchief, chestnut-auburn curls, sky-blue goggle lenses!
    roster._set_mat_color(mats["primary"], (0.95, 0.89, 0.74), roughness=0.66, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.20, 0.56, 0.64), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["cape"], (0.88, 0.22, 0.20), roughness=0.52, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.48, 0.28, 0.16), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.58, 0.24, 0.14), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.42, 0.18, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.36, 0.88, 0.98), roughness=0.14, metallic=0.16)

    head_obj = ch.build_cute_head_and_face(mats)

    # Bouncy shoulder-length chestnut mechanic bob with playful side flip curls!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.20, scale_y=0.98)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"FioCurl_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.04, HEAD_Z + 0.08),
                (sgn * 0.238, -0.04, HEAD_Z - 0.06),
                (sgn * 0.258, 0.00, HEAD_Z - 0.18),
                (sgn * 0.278, 0.02, HEAD_Z - 0.22),
            ],
            [0.056, 0.068, 0.060, 0.028], n_seg=12, aspect_y=0.80,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Cute perched brass aviation goggles resting atop Fio's bangs (HeroTiara + TiaraGem)!
    tiara_parts = [
        ch.build_loft_tube("FioGoggleStrap", mats["leather"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.228, HEAD_Z + 0.132)
            for a in [math.radians(-125 + 250 * i / 18.0) for i in range(19)]
        ], [0.018] * 19, n_seg=8, aspect_y=0.60),
    ]
    for sgn in (-1.0, 1.0):
        tiara_parts.append(ch.add_prim("torus", f"FioGoggleRim_{sgn}", mats["bronze"], loc=(sgn * 0.072, -0.232, HEAD_Z + 0.138), rot_deg=(72, sgn * -14, 0), major_radius=0.050, minor_radius=0.014, major_segments=16, minor_segments=8))
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_parts = [
        ch.add_prim("sphere", "FioLensL", mats["gem"], loc=(-0.072, -0.236, HEAD_Z + 0.138), rot_deg=(-18, 14, 0), scale=(0.040, 0.016, 0.040), segments=12, ring_count=8),
        ch.add_prim("sphere", "FioLensR", mats["gem"], loc=(0.072, -0.236, HEAD_Z + 0.138), rot_deg=(-18, -14, 0), scale=(0.040, 0.016, 0.040), segments=12, ring_count=8),
    ]
    gem_obj = ch.join_parts(gem_parts, "TiaraGem")

    # Cream workshop coveralls + sea-teal bib apron pocket, crimson neckerchief bow, leather wrench belt & brass buckle!
    t_mesh = [
        ch.build_lathe_shell("FioNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("FioCoverall", mats["primary"], [
            (0.118, 1.095),
            (0.184, 1.035),
            (0.194, 0.920),
            (0.178, 0.810),
            (0.234, 0.685),
            (0.296, 0.545),
            (0.320, 0.435),
            (0.314, 0.410),
        ], n_seg=32, scale_y=0.90),
        # Crimson pilot neckerchief collar & cute chest bow knot
        ch.add_prim("torus", "FioScarfRing", mats["cape"], loc=(0.0, 0.0, 1.084), scale=(1.0, 0.94, 0.78), major_radius=0.128, minor_radius=0.026, major_segments=24, minor_segments=10),
        ch.add_prim("sphere", "FioScarfKnot", mats["cape"], loc=(0.0, -0.150, 1.055), scale=(0.046, 0.036, 0.042), segments=12, ring_count=8),
        ch.add_prim("cube", "FioScarfTailL", mats["cape"], loc=(-0.036, -0.172, 0.990), rot_deg=(-12, 0, -18), scale=(0.042, 0.018, 0.098)),
        ch.add_prim("cube", "FioScarfTailR", mats["cape"], loc=(0.038, -0.174, 0.995), rot_deg=(-12, 0, 20), scale=(0.042, 0.018, 0.092)),
        # Sea-teal chest apron patch & brass overalls suspender buttons
        ch.add_prim("cube", "FioPocketBib", mats["primary_light"], loc=(0.0, -0.180, 0.915), rot_deg=(4, 0, 0), scale=(0.155, 0.024, 0.110)),
        ch.add_prim("sphere", "FioBtnL", mats["bronze"], loc=(-0.092, -0.174, 0.995), radius=0.020, segments=10, ring_count=6),
        ch.add_prim("sphere", "FioBtnR", mats["bronze"], loc=(0.092, -0.174, 0.995), radius=0.020, segments=10, ring_count=6),
        # Leather mechanic tool belt with brass buckle & sea-teal side pouches
        ch.build_lathe_shell("FioBelt", mats["leather"], [
            (0.184, 0.848), (0.194, 0.810), (0.192, 0.772),
        ], n_seg=28, scale_y=0.90),
        ch.add_prim("cube", "FioBeltBuckle", mats["bronze"], loc=(0.0, -0.188, 0.810), scale=(0.060, 0.024, 0.048)),
        ch.add_prim("cube", "FioToolPouchL", mats["primary_light"], loc=(-0.194, -0.045, 0.775), rot_deg=(0, 8, 16), scale=(0.052, 0.078, 0.088)),
        ch.add_prim("cube", "FioToolPouchR", mats["leather"], loc=(0.194, -0.045, 0.775), rot_deg=(0, -8, -16), scale=(0.052, 0.078, 0.088)),
        ch.add_prim("torus", "FioHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.422), scale=(1.0, 0.90, 0.74), major_radius=0.316, minor_radius=0.020, major_segments=32, minor_segments=8),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.40, top_w=0.14, bot_w=0.22, y0=0.145, y1=0.245, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "leather", "primary")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "FioSeaMechanic.glb", "Ghibli_FioSeaMechanic_AO")


def build_porco_ace_pilot_male():
    """2. heroes_male/PorcoAcePilot.glb — Iconic Adriatic Ace beige trench coat, fluttering crimson scarf, brass buttons & vintage flight cap."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Porco Rosso / Mediterranean Aviator palette: warm khaki-beige trench coat, ivory shirt & pilot gloves, bold crimson seaplane scarf, rich espresso leather boots & dark hair!
    roster._set_mat_color(mats["primary"], (0.86, 0.78, 0.62), roughness=0.64, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.96, 0.92), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.16, 0.16), roughness=0.48, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.34, 0.20, 0.12), roughness=0.56, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.24, 0.15, 0.10), roughness=0.46, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.20, 0.12, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.98, 0.78, 0.28), roughness=0.16, metallic=0.28)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Full slicked-back chestnut pilot hair with neat side temple tufts (back_drop=0.20!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.20, scale_y=0.97)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 9))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"PorcoSide_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.05, HEAD_Z + 0.06),
                (sgn * 0.222, -0.05, HEAD_Z - 0.08),
                (sgn * 0.195, -0.04, HEAD_Z - 0.17),
            ],
            [0.044, 0.046, 0.020], n_seg=10, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Classic pilot brow strap + golden winged-ace pin on crown
    tiara_obj = ch.build_loft_tube("HeroTiara", mats["leather"], [
        (math.sin(a) * 0.242, -math.cos(a) * 0.224, HEAD_Z + 0.130)
        for a in [math.radians(-118 + 236 * i / 16.0) for i in range(17)]
    ], [0.020] * 17, n_seg=8, aspect_y=0.58)
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.238, HEAD_Z + 0.134), scale=(0.044, 0.018, 0.026), segments=12, ring_count=8)

    # Double-breasted belted beige aviator trench coat, wide crimson silk scarf, brass buttons & lapel collar!
    t_mesh = [
        ch.build_lathe_shell("PorcoNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("PorcoTrench", mats["primary"], [
            (0.124, 1.095),
            (0.192, 1.035),
            (0.202, 0.915),
            (0.190, 0.805),
            (0.238, 0.680),
            (0.282, 0.535),
            (0.300, 0.435),
        ], n_seg=32, scale_y=0.89),
        # Wide crimson silk aviator scarf coiled warmly at collar!
        ch.add_prim("torus", "PorcoScarfCollar", mats["cape"], loc=(0.0, 0.0, 1.080), scale=(1.0, 0.94, 0.85), major_radius=0.138, minor_radius=0.034, major_segments=26, minor_segments=10),
        # Ivory double-breasted lapels + 6 gleaming brass coat buttons
        ch.build_loft_tube("PorcoLapelL", mats["primary_light"], [
            (-0.112, -0.06, 1.075), (-0.084, -0.170, 0.990), (-0.048, -0.194, 0.885),
        ], [0.028, 0.034, 0.026], n_seg=10),
        ch.build_loft_tube("PorcoLapelR", mats["primary_light"], [
            (0.112, -0.06, 1.075), (0.084, -0.170, 0.990), (0.048, -0.194, 0.885),
        ], [0.028, 0.034, 0.026], n_seg=10),
        # Trench belt + brass buckle + epaulette shoulder straps
        ch.build_lathe_shell("PorcoBelt", mats["leather"], [
            (0.192, 0.850), (0.204, 0.805), (0.202, 0.760),
        ], n_seg=28, scale_y=0.89),
        ch.add_prim("cube", "PorcoBuckle", mats["bronze"], loc=(0.0, -0.198, 0.805), scale=(0.062, 0.024, 0.052)),
        ch.add_prim("torus", "PorcoCoatHem", mats["leather"], loc=(0.0, 0.0, 0.440), scale=(1.0, 0.89, 0.72), major_radius=0.298, minor_radius=0.016, major_segments=28, minor_segments=8),
    ]
    for bi, bz in enumerate([0.965, 0.895, 0.700]):
        for sgn in (-1.0, 1.0):
            t_mesh.append(ch.add_prim("sphere", f"PorcoBtn_{bi}_{sgn}", mats["bronze"], loc=(sgn * 0.056, -0.194 - (0.025 if bi == 2 else 0.0), bz), radius=0.018, segments=10, ring_count=6))
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.56, top_w=0.14, bot_w=0.22, y0=0.140, y1=0.265, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "primary_light", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "leather", "primary", "leather")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "PorcoAcePilot.glb", "Ghibli_PorcoAcePilot_AO")


def build_seaplane_prop_pack():
    """3. acc_back_seaplane_prop_pack.glb — 23rd Back Accessory! Miniature crimson Adriatic seaplane wings pack w/ twin brass propellers & sky streamers."""
    gcw.clear_scene()
    crimson = gcw.gmat("SeaPack_CrimsonWing", (0.86, 0.18, 0.18), roughness=0.40, metallic=0.10)
    cream = gcw.gmat("SeaPack_CreamStripe", (0.98, 0.95, 0.88), roughness=0.48)
    leather = gcw.gmat("SeaPack_LeatherHub", (0.48, 0.28, 0.16), roughness=0.62)
    brass = gcw.gmat("SeaPack_BrassProp", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.84)
    sky = gcw.gmat("SeaPack_SkyRibbon", (0.36, 0.86, 1.0), roughness=0.34, emission_srgb=(0.30, 0.82, 1.0), emission_strength=0.95)
    emerald = gcw.gmat("SeaPack_GreenRoundel", (0.20, 0.68, 0.36), roughness=0.44)

    parts = [
        # Contoured leather aviation backplate flush at torso contact plane Y_bl=0.0 (NO giant torus hoops!)
        gcw.add_prim("cube", "SeaPackHub", leather, loc=(0.0, 0.038, 0.00), scale=(0.19, 0.076, 0.22), bevel=0.020),
        # Central crimson seaplane top engine cowling & brass exhaust spinner flush behind hub
        gcw.add_prim("cyl", "SeaPackEngine", crimson, loc=(0.0, 0.122, 0.110), rot_deg=(90, 0, 0), radius=0.068, depth=0.16, vertices=16),
        gcw.add_prim("sphere", "SeaPackSpinner", brass, loc=(0.0, 0.204, 0.110), radius=0.042, segments=12, ring_count=8),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.114 -> 0.100 at scale=0.88, adjusted for pos_y=+0.010)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"SeaPackCStrap_{sgn}", leather, [
            (sgn * 0.114, 0.020, 0.065),
            (sgn * 0.114, -0.030, 0.095),
            (sgn * 0.114, -0.072, 0.072),
            (sgn * 0.114, -0.096, 0.045),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"SeaPackStud_{sgn}", brass, loc=(sgn * 0.114, 0.024, 0.065), radius=0.018, segments=10, ring_count=6))

    # Sweeping crimson biplane glider wings compact within X[-0.42..0.42] (<=0.86m wingspan) & flush against backplate!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("cube", f"SeaWingUpper_{sgn}", crimson, loc=(sgn * 0.22, 0.115, 0.095), rot_deg=(4, sgn * -10, sgn * -8), scale=(0.34, 0.13, 0.028)),
            gcw.add_prim("cube", f"SeaWingLower_{sgn}", crimson, loc=(sgn * 0.19, 0.112, -0.050), rot_deg=(4, sgn * -8, sgn * -6), scale=(0.28, 0.11, 0.026)),
            gcw.add_prim("cube", f"SeaWingTip_{sgn}", cream, loc=(sgn * 0.39, 0.124, 0.122), rot_deg=(4, sgn * -10, sgn * -8), scale=(0.06, 0.132, 0.030)),
            gcw.add_prim("cyl", f"SeaWingStrut_{sgn}", brass, loc=(sgn * 0.26, 0.115, 0.024), radius=0.013, depth=0.16, vertices=8),
            # Iconic Adriatic roundel emblem on upper wing
            gcw.add_prim("cyl", f"SeaRoundelOut_{sgn}", emerald, loc=(sgn * 0.29, 0.128, 0.110), rot_deg=(90, 0, 0), radius=0.040, depth=0.012, vertices=16),
            gcw.add_prim("cyl", f"SeaRoundelIn_{sgn}", cream, loc=(sgn * 0.29, 0.132, 0.110), rot_deg=(90, 0, 0), radius=0.024, depth=0.012, vertices=14),
            # Twin mini brass wing propellers!
            gcw.add_prim("sphere", f"SeaPropHub_{sgn}", brass, loc=(sgn * 0.165, 0.178, 0.024), radius=0.025, segments=10, ring_count=6),
            gcw.add_prim("cube", f"SeaPropBladeA_{sgn}", brass, loc=(sgn * 0.165, 0.186, 0.024), rot_deg=(0, 35, 0), scale=(0.135, 0.012, 0.024)),
            gcw.add_prim("cube", f"SeaPropBladeB_{sgn}", brass, loc=(sgn * 0.165, 0.186, 0.024), rot_deg=(0, -55, 0), scale=(0.135, 0.012, 0.024)),
            # Glowing sky-blue Mediterranean wind streamer ribbons trailing from wingtips (X <= 0.425)!
            ch.build_loft_tube(f"SeaWindRibbon_{sgn}", sky, [
                Vector((sgn * 0.39, 0.13, 0.12)),
                Vector((sgn * 0.41, 0.20, -0.01)),
                Vector((sgn * 0.37, 0.24, -0.15)),
                Vector((sgn * 0.33, 0.21, -0.27)),
            ], [0.022, 0.028, 0.024, 0.010], n_seg=8),
        ])
    gcw.export_static_glb(parts, "acc_back_seaplane_prop_pack.glb", "AccSeaplanePropPack_AO", 512, 0.28, join_all=True)


def build_adriatic_flight_cap():
    """4. acc_head_adriatic_flight_cap.glb — 23rd Headgear! Cozy vintage leather aviator helmet cap, cream shearling trim & glowing amber brass goggles."""
    gcw.clear_scene()
    leather = gcw.gmat("FlightCap_BrownLeather", (0.44, 0.24, 0.14), roughness=0.58)
    shearling = gcw.gmat("FlightCap_CreamFleece", (0.97, 0.94, 0.86), roughness=0.84)
    brass = gcw.gmat("FlightCap_BrassRim", (0.95, 0.76, 0.28), roughness=0.26, metallic=0.84)
    amber_lens = gcw.gmat("FlightCap_AmberGlass", (1.0, 0.78, 0.32), roughness=0.14, emission_srgb=(1.0, 0.74, 0.24), emission_strength=1.25)
    scarf = gcw.gmat("FlightCap_RedScarf", (0.88, 0.18, 0.18), roughness=0.48)

    # Calibrated to exact chibi HeadgearAttachment Z center (snug fit at sc=0.92 F / 0.96 M)
    parts = [
        # Cozy rounded vintage chestnut-leather aviator helmet dome hugging upper crown snugly!
        gcw.add_prim("sphere", "FlightCapDome", leather, loc=(0.0, 0.008, 0.048), scale=(0.236, 0.232, 0.145), segments=22, ring_count=12),
        # Soft cream shearling fleece brow cuff & rear rim
        gcw.add_prim("torus", "FlightCapFleeceRim", shearling, loc=(0.0, 0.005, -0.004), rot_deg=(4, 0, 0), scale=(1.0, 0.98, 0.85), major_radius=0.232, minor_radius=0.032, major_segments=26, minor_segments=10),
        # Center leather seam ridge + cute mini crimson ribbon tail fluttering behind cap!
        gcw.add_prim("cube", "FlightCapTopSeam", brass, loc=(0.0, 0.008, 0.192), scale=(0.024, 0.220, 0.016)),
        ch.build_loft_tube("FlightCapRedTail", scarf, [
            Vector((0.0, 0.224, 0.008)),
            Vector((0.055, 0.300, -0.030)),
            Vector((0.100, 0.352, -0.088)),
        ], [0.032, 0.040, 0.016], n_seg=10),
    ]
    # Twin cozy leather earflaps tucked snugly along cheeks & glowing amber brass aviation goggles perched neatly above forehead!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("sphere", f"FlightCapEarFlap_{sgn}", leather, loc=(sgn * 0.232, -0.018, -0.062), rot_deg=(0, sgn * -8, 0), scale=(0.042, 0.088, 0.108), segments=14, ring_count=8),
            gcw.add_prim("sphere", f"FlightCapEarFleece_{sgn}", shearling, loc=(sgn * 0.224, -0.018, -0.136), scale=(0.043, 0.070, 0.044), segments=12, ring_count=8),
            gcw.add_prim("torus", f"FlightGoggleRim_{sgn}", brass, loc=(sgn * 0.080, -0.220, 0.048), rot_deg=(76, sgn * -16, 0), major_radius=0.054, minor_radius=0.015, major_segments=18, minor_segments=8),
            gcw.add_prim("sphere", f"FlightGoggleLens_{sgn}", amber_lens, loc=(sgn * 0.080, -0.226, 0.048), rot_deg=(-14, sgn * -16, 0), scale=(0.042, 0.016, 0.042), segments=12, ring_count=8),
        ])
    parts.append(gcw.add_prim("cube", "FlightGoggleBridge", brass, loc=(0.0, -0.230, 0.052), scale=(0.054, 0.018, 0.020)))
    gcw.export_static_glb(parts, "acc_head_adriatic_flight_cap.glb", "AccAdriaticFlightCap_AO", 512, 0.24, join_all=True)


def build_chicken_seaplane_goggles():
    """5. chicken_hat_seaplane_goggles.glb — 37th Chicken Hat! Crimson Adriatic seaplane pilot cap w/ top brass propeller & turquoise goggles."""
    gcw.clear_scene()
    crimson = gcw.gmat("ChSea_CrimsonCap", (0.86, 0.18, 0.18), roughness=0.44)
    cream = gcw.gmat("ChSea_CreamTrim", (0.98, 0.95, 0.88), roughness=0.62)
    brass = gcw.gmat("ChSea_BrassProp", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.84)
    lens = gcw.gmat("ChSea_TurquoiseLens", (0.36, 0.90, 0.98), roughness=0.14, emission_srgb=(0.30, 0.86, 1.0), emission_strength=1.2)
    cz = 0.990

    parts = [
        # Cozy red aviator dome helmet sitting snugly on chicken crown
        gcw.add_prim("sphere", "ChSeaDome", crimson, loc=(0.0, 0.0, cz + 0.145), scale=(0.305, 0.295, 0.175), segments=24, ring_count=12),
        gcw.add_prim("torus", "ChSeaCreamRim", cream, loc=(0.0, 0.0, cz + 0.068), major_radius=0.296, minor_radius=0.036, major_segments=26, minor_segments=10),
        # Playful top brass airplane propeller spinner perched right atop the cap!
        gcw.add_prim("cyl", "ChSeaPropPost", brass, loc=(0.0, 0.0, cz + 0.345), radius=0.026, depth=0.075, vertices=12),
        gcw.add_prim("sphere", "ChSeaPropCap", crimson, loc=(0.0, 0.0, cz + 0.395), radius=0.044, segments=12, ring_count=8),
        gcw.add_prim("cube", "ChSeaPropBladeA", brass, loc=(0.0, 0.0, cz + 0.388), rot_deg=(0, 0, 22), scale=(0.44, 0.056, 0.018)),
        gcw.add_prim("cube", "ChSeaPropBladeB", brass, loc=(0.0, 0.0, cz + 0.388), rot_deg=(0, 0, 112), scale=(0.44, 0.056, 0.018)),
        # Cute fluttering white pilot scarf tail off the back!
        ch.build_loft_tube("ChSeaScarfTail", cream, [
            Vector((0.0, 0.28, cz + 0.08)),
            Vector((0.12, 0.40, cz + 0.06)),
            Vector((0.20, 0.48, cz + 0.00)),
        ], [0.046, 0.058, 0.024], n_seg=10),
    ]
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("torus", f"ChSeaGogRim_{sgn}", brass, loc=(sgn * 0.115, -0.275, cz + 0.142), rot_deg=(78, sgn * -18, 0), major_radius=0.074, minor_radius=0.020, major_segments=18, minor_segments=8),
            gcw.add_prim("sphere", f"ChSeaGogLens_{sgn}", lens, loc=(sgn * 0.115, -0.282, cz + 0.142), rot_deg=(-12, sgn * -18, 0), scale=(0.060, 0.024, 0.060), segments=12, ring_count=8),
        ])
    gcw.export_static_glb(parts, "chicken_hat_seaplane_goggles.glb", "ChickenHatSeaplaneGoggles_AO", 512, 0.24, join_all=True)


def build_chicken_spirit_conductor():
    """6. chicken_hat_spirit_conductor.glb — 38th Chicken Hat! Midnight-indigo Spirit Express conductor cap w/ gold braid & glowing lantern charm."""
    gcw.clear_scene()
    navy = gcw.gmat("ChCond_IndigoCap", (0.14, 0.19, 0.34), roughness=0.52)
    crimson = gcw.gmat("ChCond_VelvetBand", (0.82, 0.20, 0.22), roughness=0.46)
    gold = gcw.gmat("ChCond_GoldBraid", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.84)
    visor = gcw.gmat("ChCond_PatentVisor", (0.08, 0.09, 0.12), roughness=0.18, metallic=0.14)
    glow = gcw.gmat("ChCond_LanternGlow", (1.0, 0.90, 0.46), roughness=0.14, emission_srgb=(1.0, 0.84, 0.34), emission_strength=2.2)
    cz = 0.990

    parts = [
        # Crisp Spirit Express conductor cap base, velvet crimson band & flared flat-top crown!
        gcw.add_prim("cyl", "ChCondBand", crimson, loc=(0.0, 0.0, cz + 0.115), radius=0.285, depth=0.115, vertices=24),
        gcw.add_prim("cone", "ChCondCrown", navy, loc=(0.0, 0.0, cz + 0.255), radius1=0.285, radius2=0.365, depth=0.175, vertices=24),
        gcw.add_prim("cyl", "ChCondTopDisc", navy, loc=(0.0, 0.0, cz + 0.348), radius=0.362, depth=0.036, vertices=24),
        gcw.add_prim("torus", "ChCondGoldTop", gold, loc=(0.0, 0.0, cz + 0.355), major_radius=0.360, minor_radius=0.018, major_segments=26, minor_segments=8),
        gcw.add_prim("torus", "ChCondGoldCord", gold, loc=(0.0, 0.0, cz + 0.085), major_radius=0.292, minor_radius=0.022, major_segments=26, minor_segments=8),
        # Glossy curved front conductor visor facing -Y
        gcw.add_prim("sphere", "ChCondVisor", visor, loc=(0.0, -0.255, cz + 0.068), rot_deg=(12, 0, 0), scale=(0.255, 0.175, 0.026), segments=18, ring_count=10),
        # Golden winged-wheel Spirit Express badge on front crown!
        gcw.add_prim("sphere", "ChCondEmblemCore", gold, loc=(0.0, -0.325, cz + 0.235), scale=(0.066, 0.030, 0.066), segments=14, ring_count=8),
        gcw.add_prim("cube", "ChCondEmblemWingL", gold, loc=(-0.105, -0.312, cz + 0.242), rot_deg=(0, 14, -18), scale=(0.115, 0.018, 0.036)),
        gcw.add_prim("cube", "ChCondEmblemWingR", gold, loc=(0.105, -0.312, cz + 0.242), rot_deg=(0, -14, 18), scale=(0.115, 0.018, 0.036)),
        # Glowing miniature golden conductor lantern dangling gently from right brim!
        gcw.add_prim("sphere", "ChCondMiniLantern", glow, loc=(0.315, -0.04, cz + 0.165), scale=(0.056, 0.056, 0.072), segments=14, ring_count=8),
        gcw.add_prim("cyl", "ChCondLanternCap", gold, loc=(0.315, -0.04, cz + 0.238), radius=0.052, depth=0.028, vertices=12),
    ]
    gcw.export_static_glb(parts, "chicken_hat_spirit_conductor.glb", "ChickenHatSpiritConductor_AO", 512, 0.24, join_all=True)


def build_spirit_express_train():
    """7. ghibli_spirit_express_train.glb — Spirited-Away coastal crimson-and-cream Spirit Express railcar w/ glowing arched windows, warm headlamp & brass pantograph!"""
    gcw.clear_scene()
    crimson = gcw.gmat("Train_CrimsonBody", (0.78, 0.18, 0.20), roughness=0.42, metallic=0.10)
    cream = gcw.gmat("Train_CreamUpper", (0.97, 0.93, 0.82), roughness=0.56)
    roof_slate = gcw.gmat("Train_RoofTeal", (0.24, 0.48, 0.44), roughness=0.54, metallic=0.14)
    timber = gcw.gmat("Train_DarkChassis", (0.22, 0.16, 0.14), roughness=0.66, metallic=0.22)
    brass = gcw.gmat("Train_BrassGold", (0.95, 0.78, 0.28), roughness=0.26, metallic=0.84)
    win_glow = gcw.gmat("Train_WindowGlow", (1.0, 0.90, 0.52), roughness=0.16, emission_srgb=(1.0, 0.82, 0.34), emission_strength=2.2)
    lamp_glow = gcw.gmat("Train_HeadlampGlow", (1.0, 0.96, 0.78), roughness=0.12, emission_srgb=(1.0, 0.92, 0.62), emission_strength=3.0)

    parts = [
        # Heavy dark iron undercarriage chassis & twin rounded wooden cowcatcher/bumper rails (front = -Y!)
        gcw.add_prim("cube", "TrainChassis", timber, loc=(0.0, 0.0, 0.56), scale=(2.35, 6.85, 0.42)),
        gcw.add_prim("cube", "TrainFrontBumper", brass, loc=(0.0, -3.52, 0.52), scale=(2.25, 0.24, 0.24)),
        gcw.add_prim("cube", "TrainRearBumper", brass, loc=(0.0, 3.52, 0.52), scale=(2.25, 0.24, 0.24)),
        # Iconic two-tone Ghibli railcar body: rich crimson lower hull + warm cream upper cabin!
        gcw.add_prim("cube", "TrainLowerHull", crimson, loc=(0.0, 0.0, 1.32), scale=(2.48, 6.60, 1.14)),
        gcw.add_prim("cube", "TrainUpperCabin", cream, loc=(0.0, 0.0, 2.38), scale=(2.42, 6.48, 1.04)),
        gcw.add_prim("cube", "TrainBrassStripe", brass, loc=(0.0, 0.0, 1.88), scale=(2.54, 6.66, 0.12)),
        # Soft vaulted Miyazaki clerestory arched roof in coastal sage-teal + brass eaves!
        gcw.add_prim("cyl", "TrainRoofVault", roof_slate, loc=(0.0, 0.0, 2.94), rot_deg=(90, 0, 0), scale=(1.26, 0.42, 1.0), radius=1.02, depth=6.78, vertices=24),
        gcw.add_prim("cube", "TrainRoofClerestory", cream, loc=(0.0, 0.0, 3.44), scale=(1.20, 4.85, 0.34)),
        gcw.add_prim("cube", "TrainRoofCapTop", roof_slate, loc=(0.0, 0.0, 3.64), scale=(1.34, 5.05, 0.12)),
        # Classic Miyazaki brass roof pantograph diamond & gleaming conductor bell!
        gcw.add_prim("cube", "TrainPantoBase", brass, loc=(0.0, -1.65, 3.76), scale=(0.82, 0.66, 0.12)),
        gcw.add_prim("cube", "TrainPantoArmA", brass, loc=(0.0, -1.42, 4.18), rot_deg=(-26, 0, 0), scale=(0.10, 0.96, 0.08)),
        gcw.add_prim("cube", "TrainPantoArmB", brass, loc=(0.0, -1.88, 4.18), rot_deg=(26, 0, 0), scale=(0.10, 0.96, 0.08)),
        gcw.add_prim("cube", "TrainPantoTopBar", brass, loc=(0.0, -1.65, 4.56), scale=(1.35, 0.12, 0.08)),
        gcw.add_prim("cone", "TrainRoofBell", brass, loc=(0.0, 1.85, 3.88), radius1=0.22, radius2=0.08, depth=0.34, vertices=16),
        # Glowing front & rear twin arched driver windows + bright warm brass headlamp!
        gcw.add_prim("cube", "TrainFrontWinL", win_glow, loc=(-0.58, -3.26, 2.38), scale=(0.68, 0.12, 0.72)),
        gcw.add_prim("cube", "TrainFrontWinR", win_glow, loc=(0.58, -3.26, 2.38), scale=(0.68, 0.12, 0.72)),
        gcw.add_prim("cyl", "TrainHeadlampHousing", brass, loc=(0.0, -3.32, 3.16), rot_deg=(90, 0, 0), radius=0.26, depth=0.28, vertices=18),
        gcw.add_prim("sphere", "TrainHeadlampOrb", lamp_glow, loc=(0.0, -3.46, 3.16), radius=0.21, segments=14, ring_count=10),
        gcw.add_prim("cube", "TrainRearWin", win_glow, loc=(0.0, 3.26, 2.38), scale=(1.25, 0.12, 0.72)),
        gcw.add_prim("sphere", "TrainRearLantern", win_glow, loc=(0.0, 3.44, 1.82), radius=0.18, segments=12, ring_count=8),
    ]
    # 5 warm glowing passenger windows along BOTH left & right sides + 4 spoked iron wheel bogies!
    for wi in range(-2, 3):
        wy = wi * 1.15
        for sgn in (-1.0, 1.0):
            parts.append(gcw.add_prim("cube", f"TrainSideWin_{sgn}_{wi}", win_glow, loc=(sgn * 1.23, wy, 2.38), scale=(0.10, 0.78, 0.72)))
            parts.append(gcw.add_prim("cube", f"TrainWinFrame_{sgn}_{wi}", brass, loc=(sgn * 1.25, wy, 2.00), scale=(0.08, 0.86, 0.08)))
    for wy in (-2.35, -1.35, 1.35, 2.35):
        for sgn in (-1.0, 1.0):
            parts.append(gcw.add_prim("cyl", f"TrainWheel_{sgn}_{wy}", timber, loc=(sgn * 1.12, wy, 0.34), rot_deg=(0, 90, 0), radius=0.34, depth=0.16, vertices=18))
            parts.append(gcw.add_prim("cyl", f"TrainWheelHub_{sgn}_{wy}", brass, loc=(sgn * 1.18, wy, 0.34), rot_deg=(0, 90, 0), radius=0.14, depth=0.14, vertices=12))

    gcw.export_static_glb(parts, "ghibli_spirit_express_train.glb", "GhibliSpiritExpressTrain_AO", 1024, 0.65, join_all=True)


def build_adriatic_seaplane():
    """8. ghibli_adriatic_seaplane.glb — Iconic crimson-red Studio Ghibli Adriatic biplane seaplane on twin pontoons w/ rotatable SeaplanePropeller!"""
    gcw.clear_scene()
    crimson = gcw.gmat("Plane_AdriaticRed", (0.88, 0.16, 0.16), roughness=0.36, metallic=0.12)
    cream = gcw.gmat("Plane_IvoryTrim", (0.98, 0.95, 0.88), roughness=0.46)
    emerald = gcw.gmat("Plane_GreenStripe", (0.18, 0.66, 0.34), roughness=0.44)
    wood = gcw.gmat("Plane_PropWood", (0.56, 0.32, 0.16), roughness=0.48)
    brass = gcw.gmat("Plane_BrassStrut", (0.95, 0.78, 0.30), roughness=0.24, metallic=0.84)
    glass = gcw.gmat("Plane_CockpitGlass", (0.52, 0.90, 1.0), roughness=0.14, emission_srgb=(0.36, 0.82, 0.98), emission_strength=0.65)
    dark = gcw.gmat("Plane_CockpitDark", (0.16, 0.12, 0.12), roughness=0.72)

    body_parts = [
        # Sleek crimson flying-boat hull fuselage (nose facing -Y!)
        ch.build_loft_tube("PlaneFuselage", crimson, [
            Vector((0.0, -2.55, 0.88)),
            Vector((0.0, -1.60, 0.92)),
            Vector((0.0, -0.35, 0.96)),
            Vector((0.0, 1.05, 0.94)),
            Vector((0.0, 2.35, 1.04)),
            Vector((0.0, 3.05, 1.12)),
        ], [0.22, 0.56, 0.64, 0.54, 0.32, 0.12], n_seg=22, aspect_y=0.92),
        # White-and-green belly hull waterline keel
        gcw.add_prim("sphere", "PlaneHullBelly", cream, loc=(0.0, -0.45, 0.44), scale=(0.56, 1.95, 0.24), segments=20, ring_count=10),
        # Open cozy cockpit rim & turquoise windscreen
        gcw.add_prim("sphere", "PlaneCockpitHole", dark, loc=(0.0, -0.35, 1.38), scale=(0.42, 0.58, 0.22), segments=16, ring_count=8),
        gcw.add_prim("cube", "PlaneWindscreen", glass, loc=(0.0, -0.82, 1.62), rot_deg=(-36, 0, 0), scale=(0.68, 0.08, 0.34)),
        # Iconic Porco high-mounted crimson parasol main wing + engine nacelle perched cleanly above fuselage!
        gcw.add_prim("cube", "PlaneMainWing", crimson, loc=(0.0, -0.42, 2.32), scale=(6.80, 1.24, 0.16)),
        gcw.add_prim("cube", "PlaneWingTipL", cream, loc=(-3.20, -0.42, 2.32), scale=(0.55, 1.26, 0.17)),
        gcw.add_prim("cube", "PlaneWingTipR", cream, loc=(3.20, -0.42, 2.32), scale=(0.55, 1.26, 0.17)),
        gcw.add_prim("cube", "PlaneWingGreenL", emerald, loc=(-2.72, -0.42, 2.32), scale=(0.42, 1.26, 0.17)),
        gcw.add_prim("cube", "PlaneWingGreenR", emerald, loc=(2.72, -0.42, 2.32), scale=(0.42, 1.26, 0.17)),
        # Elevated upper engine nacelle housing & brass cooling radiator
        gcw.add_prim("cyl", "PlaneEnginePod", crimson, loc=(0.0, -0.68, 2.74), rot_deg=(90, 0, 0), radius=0.38, depth=1.55, vertices=18),
        gcw.add_prim("cyl", "PlaneEngineRadiator", brass, loc=(0.0, -1.42, 2.74), rot_deg=(90, 0, 0), radius=0.32, depth=0.14, vertices=16),
        # Graceful tail stabilizer & vertical rudder with cream-emerald-red Adriatic flag stripes!
        gcw.add_prim("cube", "PlaneTailHoriz", crimson, loc=(0.0, 2.68, 1.38), scale=(2.30, 0.72, 0.10)),
        gcw.add_prim("cube", "PlaneTailFinBase", emerald, loc=(0.0, 2.52, 1.88), scale=(0.12, 0.42, 1.05)),
        gcw.add_prim("cube", "PlaneTailFinMid", cream, loc=(0.0, 2.86, 1.88), scale=(0.12, 0.34, 1.05)),
        gcw.add_prim("cube", "PlaneTailFinTip", crimson, loc=(0.0, 3.16, 1.84), scale=(0.12, 0.32, 0.96)),
    ]
    # Twin wing struts & buoyant twin crimson-and-cream underwing pontoons floating neatly at Z=0.22!
    for sgn in (-1.0, 1.0):
        body_parts.extend([
            gcw.add_prim("cyl", f"PlaneCenterStrut_{sgn}", brass, loc=(sgn * 0.42, -0.42, 1.78), rot_deg=(0, sgn * -14, 0), radius=0.045, depth=1.12, vertices=10),
            gcw.add_prim("cyl", f"PlaneOuterStrut_{sgn}", brass, loc=(sgn * 1.95, -0.42, 1.26), rot_deg=(0, sgn * 8, 0), radius=0.042, depth=2.10, vertices=10),
            gcw.add_prim("sphere", f"PlanePontoonTop_{sgn}", crimson, loc=(sgn * 1.98, -0.42, 0.28), scale=(0.28, 1.26, 0.22), segments=18, ring_count=10),
            gcw.add_prim("sphere", f"PlanePontoonBot_{sgn}", cream, loc=(sgn * 1.98, -0.42, 0.16), scale=(0.27, 1.22, 0.12), segments=16, ring_count=8),
        ])

    body_mesh = ch.join_parts(body_parts, "SeaplaneBody")

    # Separate rotatable Propeller mesh centered right at the nose of the upper engine pod (0.0, -1.56, 2.74)!
    prop_pivot = Vector((0.0, -1.56, 2.74))
    prop_parts = [
        gcw.add_prim("sphere", "PropHub", brass, loc=(0.0, 0.0, 0.0), scale=(0.16, 0.22, 0.16), segments=14, ring_count=8),
        gcw.add_prim("cube", "PropBladeV", wood, loc=(0.0, -0.04, 0.0), scale=(0.16, 0.05, 1.68)),
        gcw.add_prim("cube", "PropBladeH", wood, loc=(0.0, -0.04, 0.0), scale=(1.68, 0.05, 0.16)),
    ]
    prop_mesh = ch.join_parts(prop_parts, "SeaplanePropeller")
    prop_mesh.location = prop_pivot

    root_empty = bpy.data.objects.new("AdriaticSeaplane_Root", None)
    root_empty.empty_display_type = "PLAIN_AXES"
    bpy.context.scene.collection.objects.link(root_empty)
    body_mesh.parent = root_empty
    prop_mesh.parent = root_empty

    gpu_utils.bake_ao_and_wire_gltf(
        [body_mesh, prop_mesh],
        img_name="GhibliAdriaticSeaplane_AO",
        size=1024,
        samples=16,
        distance=0.55,
        multiply_into_albedo=False,
    )
    out_path = os.path.join(PROJ_ROOT, "assets", "models", "custom", "ghibli_adriatic_seaplane.glb")
    bpy.ops.object.select_all(action="DESELECT")
    root_empty.select_set(True)
    body_mesh.select_set(True)
    prop_mesh.select_set(True)
    bpy.context.view_layer.objects.active = root_empty
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"[ROUND43] Exported custom/ghibli_adriatic_seaplane.glb ({os.path.getsize(out_path)} bytes)")


def main():
    if "--outfits-only" in sys.argv:
        build_fio_sea_mechanic_female()
        build_porco_ace_pilot_male()
        print("[ROUND43] Re-exported Round 43 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_seaplane_prop_pack()
        build_adriatic_flight_cap()
        print("[ROUND43] Re-exported Round 43 hero accessories cleanly!")
        return
    build_fio_sea_mechanic_female()
    build_porco_ace_pilot_male()
    build_seaplane_prop_pack()
    build_adriatic_flight_cap()
    build_chicken_seaplane_goggles()
    build_chicken_spirit_conductor()
    build_spirit_express_train()
    build_adriatic_seaplane()
    print("[ROUND43] ALL 8 STUDIO GHIBLI ADRIATIC SEA-PILOT & SPIRIT EXPRESS ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
