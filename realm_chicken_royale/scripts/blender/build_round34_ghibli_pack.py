# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 34 Studio Ghibli Hero Outfits & Sky-Aviator Accessories (Blender 5.3.1 OptiX)
Builds & exports 5 brand-new Studio Ghibli 3D assets with baked OptiX AO:
  1. assets/models/heroes_female/KikiCourier.glb   — Cozy Ghibli Witch Courier dress, Peter-Pan collar, soft curved bob & 21 HeroRig anims
  2. assets/models/heroes_male/SkyAviator.glb      — Cozy Ghibli Sky Aviator bomber jacket, cream sherpa collar, flowing flight scarf & 21 HeroRig anims
  3. assets/models/custom/acc_back_sky_glider_pack.glb  — Timber-frame cream canvas Wind-Glider Wings with aqua wind gems & ribbons
  4. assets/models/custom/acc_head_aviator_goggles.glb  — Stitched leather & gleaming brass Sky-Aviator Goggles for Hero forehead
  5. assets/models/custom/chicken_hat_aviator_cap.glb   — Miniature leather Aviator Cap with earflaps & tiny shiny goggles for Royal Chicken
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
    print(f"[ROUND34] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def build_kiki_courier_female():
    """1. heroes_female/KikiCourier.glb — Studio Ghibli Kiki's Cozy Witch Courier dress & rounded bob."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Kiki midnight-indigo dress, ivory collar, warm espresso hair, crimson ribbon shoes
    roster._set_mat_color(mats["primary"], (0.18, 0.22, 0.44), roughness=0.66, metallic=0.04)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.88), roughness=0.68, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.82, 0.20, 0.24), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.58, 0.20, 0.22), roughness=0.52, metallic=0.05)
    roster._set_mat_color(mats["hair"], (0.20, 0.14, 0.14), roughness=0.48, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.20, 0.14, 0.14), roughness=0.45, metallic=0.02)

    head_obj = ch.build_cute_head_and_face(mats)

    # Cozy Ghibli curved short bob hair framing the cheeks cleanly!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.165, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "tidy", 11))
    # Fluffy curved cheek-framing bob locks all around the sides & back
    for bi in range(13):
        u = (bi / 12.0) * 2.0 - 1.0
        ang = u * math.radians(135.0)
        sx, cy = math.sin(ang), math.cos(ang)
        # Skip front face opening (y < -0.10)
        if cy < -0.45:
            continue
        r0 = 0.232
        r1 = 0.258
        r2 = 0.214
        hair_parts.append(ch.build_loft_tube(
            f"KikiBob_{bi}", mats["hair"],
            [
                (sx * r0, cy * r0 * 0.94, HEAD_Z + 0.06),
                (sx * r1, cy * r1 * 0.94, HEAD_Z - 0.08),
                (sx * r2, cy * r2 * 0.92, HEAD_Z - 0.215),
            ],
            [0.040, 0.048, 0.018], n_seg=10, aspect_y=0.68,
        ))
    # Subtle removable crimson ribbon headband ("HeroTiara" + "TiaraGem" hides cleanly when equipping custom headgear!)
    t_parts = [
        ch.build_loft_tube("KikiHairBand", mats["cape"], [
            (math.sin(a) * 0.246, -math.cos(a) * 0.224 + 0.025, HEAD_Z + 0.095 + math.cos(a) * 0.155)
            for a in [math.radians(-78 + 156 * i / 16.0) for i in range(17)]
        ], [0.014] * 17, n_seg=8, aspect_y=0.65),
        ch.add_prim("sphere", "KikiMiniBowL", mats["cape"], loc=(-0.082, 0.012, HEAD_Z + 0.275), rot=(math.radians(8), math.radians(-22), math.radians(-14)), scale=(0.088, 0.036, 0.056), segments=14, ring_count=10),
        ch.add_prim("sphere", "KikiMiniBowR", mats["cape"], loc=(0.082, 0.012, HEAD_Z + 0.275), rot=(math.radians(8), math.radians(22), math.radians(14)), scale=(0.088, 0.036, 0.056), segments=14, ring_count=10),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["cape"], loc=(0.0, 0.004, HEAD_Z + 0.262), scale=(0.034, 0.032, 0.032), segments=12, ring_count=8)
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Cozy A-line witch courier dress with cream Peter-Pan collar, brass buckle sash & cute bow!
    t_mesh = [
        ch.build_lathe_shell("KikiNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("KikiDress", mats["primary"], [
            (0.118, 1.095),
            (0.172, 1.045),
            (0.184, 0.940),
            (0.168, 0.825),
            (0.205, 0.720),
            (0.270, 0.560),
            (0.328, 0.405),
            (0.336, 0.375),
        ], n_seg=32, scale_y=0.88),
        # Soft cream hem ruffle underneath skirt
        ch.add_prim("torus", "KikiHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.382), scale=(1.0, 0.88, 1.0), major_radius=0.330, minor_radius=0.018, major_segments=28, minor_segments=10),
        # Crisp cream Peter-Pan collar (2 rounded petals + neck ribbon)
        ch.add_prim("torus", "KikiCollarNeck", mats["primary_light"], loc=(0.0, 0.0, 1.088), scale=(1.0, 0.92, 0.72), major_radius=0.114, minor_radius=0.022, major_segments=22, minor_segments=10),
        ch.add_prim("sphere", "KikiCollarPetalL", mats["primary_light"], loc=(-0.068, -0.105, 1.062), rot=(math.radians(32), 0.0, math.radians(-22)), scale=(0.064, 0.044, 0.018), segments=14, ring_count=8),
        ch.add_prim("sphere", "KikiCollarPetalR", mats["primary_light"], loc=(0.068, -0.105, 1.062), rot=(math.radians(32), 0.0, math.radians(22)), scale=(0.064, 0.044, 0.018), segments=14, ring_count=8),
        # Crimson neck bow & golden bell charm
        ch.add_prim("sphere", "KikiNeckBowL", mats["cape"], loc=(-0.036, -0.132, 1.040), rot=(0, 0, math.radians(16)), scale=(0.036, 0.018, 0.022), segments=12, ring_count=8),
        ch.add_prim("sphere", "KikiNeckBowR", mats["cape"], loc=(0.036, -0.132, 1.040), rot=(0, 0, math.radians(-16)), scale=(0.036, 0.018, 0.022), segments=12, ring_count=8),
        ch.add_prim("sphere", "KikiNeckCharm", mats["bronze"], loc=(0.0, -0.144, 1.036), radius=0.017, segments=10, ring_count=8),
        # Cozy courier waist belt + brass buckle + mini delivery pouch
        ch.add_prim("torus", "KikiWaistBelt", mats["leather"], loc=(0.0, 0.0, 0.818), scale=(1.0, 0.88, 1.0), major_radius=0.174, minor_radius=0.022, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "KikiBeltBuckle", mats["bronze"], loc=(0.0, -0.168, 0.818), scale=(0.050, 0.022, 0.044)),
        ch.add_prim("cube", "KikiSidePouch", mats["leather"], loc=(0.175, -0.02, 0.725), rot=(0.0, math.radians(14), 0.0), scale=(0.065, 0.095, 0.115)),
        ch.add_prim("sphere", "KikiPouchClasp", mats["bronze"], loc=(0.206, -0.02, 0.728), radius=0.016, segments=10, ring_count=6),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")

    arms_obj = roster._build_arms(mats, "primary", "skin", "primary_light", None, puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "short_shoes", "primary_light", "leather", "primary_light")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": None, "cape_border": None, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "KikiCourier.glb", "Ghibli_KikiCourier_AO")


def build_sky_aviator_male():
    """2. heroes_male/SkyAviator.glb — Studio Ghibli Sky Aviator flight jacket & billowing cream scarf."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Warm Porco/Laputa chestnut-terracotta flight jacket, cream shearling & scarf, deep slate trousers
    roster._set_mat_color(mats["primary"], (0.58, 0.30, 0.18), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["primary_light"], (0.96, 0.92, 0.82), roughness=0.74, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.97, 0.94, 0.86), roughness=0.66, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.34, 0.22, 0.14), roughness=0.52, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.36, 0.22, 0.13), roughness=0.50, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.32, 0.19, 0.11), roughness=0.46, metallic=0.02)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, braids_obj, tiara_obj, gem_obj = roster._build_male_hair(mats, "goggles")

    # Cozy cropped Ghibli pilot bomber jacket with puffy cream shearling collar & billowing flight scarf!
    t_mesh = [
        ch.build_lathe_shell("AvNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("AvJacket", mats["primary"], [
            (0.125, 1.095),
            (0.194, 1.035),
            (0.204, 0.920),
            (0.196, 0.800),
            (0.182, 0.720),
            (0.174, 0.675),
        ], n_seg=30, scale_y=0.86),
        # Fluffy cream shearling pilot collar + scarf wrap around neck
        ch.add_prim("torus", "AvSherpaCollar", mats["primary_light"], loc=(0.0, 0.0, 1.088), scale=(1.0, 0.92, 0.92), major_radius=0.138, minor_radius=0.044, major_segments=24, minor_segments=12),
        # Center bomber zip & twin flight pockets with brass snaps
        ch.add_prim("cube", "AvZipPlacket", mats["leather"], loc=(0.0, -0.170, 0.885), scale=(0.032, 0.018, 0.34)),
        ch.add_prim("cube", "AvPocketL", mats["leather"], loc=(-0.092, -0.158, 0.815), rot=(0, 0, math.radians(-10)), scale=(0.072, 0.022, 0.076)),
        ch.add_prim("cube", "AvPocketR", mats["leather"], loc=(0.092, -0.158, 0.815), rot=(0, 0, math.radians(10)), scale=(0.072, 0.022, 0.076)),
        ch.add_prim("sphere", "AvBtnL", mats["bronze"], loc=(-0.092, -0.172, 0.835), radius=0.012, segments=10, ring_count=6),
        ch.add_prim("sphere", "AvBtnR", mats["bronze"], loc=(0.092, -0.172, 0.835), radius=0.012, segments=10, ring_count=6),
        # Brass pilot wings badge on chest!
        ch.add_prim("sphere", "AvWingBadge", mats["bronze"], loc=(0.088, -0.170, 0.965), scale=(0.048, 0.012, 0.022), segments=12, ring_count=8),
        ch.add_prim("sphere", "AvWingGem", mats["gem"], loc=(0.088, -0.178, 0.965), radius=0.012, segments=10, ring_count=6),
        # Ribbed cream bomber waist hem & pilot belt
        ch.add_prim("torus", "AvJacketHem", mats["primary_light"], loc=(0.0, 0.0, 0.700), scale=(1.0, 0.86, 1.0), major_radius=0.178, minor_radius=0.026, major_segments=24, minor_segments=10),
        ch.add_prim("torus", "AvPilotBelt", mats["leather"], loc=(0.0, 0.0, 0.752), scale=(1.0, 0.87, 1.0), major_radius=0.188, minor_radius=0.022, major_segments=24, minor_segments=10),
        ch.add_prim("cube", "AvBeltBuckle", mats["bronze"], loc=(0.0, -0.175, 0.752), scale=(0.056, 0.024, 0.046)),
        # Front trailing end of cream silk flight scarf
        ch.build_loft_tube("AvFrontScarf", mats["cape"], [
            (-0.048, -0.150, 1.065),
            (-0.068, -0.188, 0.965),
            (-0.082, -0.194, 0.845),
        ], [0.036, 0.042, 0.028], n_seg=10, aspect_y=0.38),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")

    # Flowing cream flight scarf streaming gently behind the shoulder (uses HeroCape so it hides nicely if wings/glider are equipped!)
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.07, length=0.44, top_w=0.075, bot_w=0.135, y0=0.135, y1=0.295, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "leather", puff_shoulder=False, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "trousers", "primary_light", "leather", "bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "SkyAviator.glb", "Ghibli_SkyAviator_AO")


def build_sky_glider_pack():
    """3. acc_back_sky_glider_pack.glb — Nausicaa/Laputa-inspired wooden-frame cream canvas Wind-Glider Wings!"""
    gcw.clear_scene()
    wood = gcw.gmat("Glider_WarmWood", (0.54, 0.34, 0.18), roughness=0.66)
    canvas = gcw.gmat("Glider_CreamCanvas", (0.97, 0.93, 0.82), roughness=0.72)
    brass = gcw.gmat("Glider_Brass", (0.86, 0.68, 0.28), roughness=0.30, metallic=0.82)
    gem = gcw.gmat("Glider_WindGem", (0.36, 0.90, 0.96), roughness=0.14, emission_srgb=(0.36, 0.92, 0.98), emission_strength=2.2)
    ribbon = gcw.gmat("Glider_SageRibbon", (0.38, 0.72, 0.46), roughness=0.64)

    parts = [
        # Central sculpted wooden kite-hub & wind-crystal core (inner face flush at Y_bl=0.0!)
        gcw.add_prim("cyl", "GliderHub", wood, loc=(0.0, 0.038, 0.04), rot_deg=(90, 0, 0), radius=0.095, depth=0.075, vertices=18),
        gcw.add_prim("torus", "GliderHubRim", brass, loc=(0.0, 0.073, 0.04), rot_deg=(90, 0, 0), major_radius=0.092, minor_radius=0.016, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "GliderWindCore", gem, loc=(0.0, 0.086, 0.04), scale=(0.056, 0.032, 0.056), segments=14, ring_count=10),
        # Cute small tail-fin rudder below hub
        gcw.add_prim("sphere", "GliderTailFin", canvas, loc=(0.0, 0.078, -0.14), rot_deg=(12, 0, 0), scale=(0.12, 0.018, 0.12), segments=14, ring_count=8),
        gcw.add_prim("cyl", "GliderTailSpar", wood, loc=(0.0, 0.068, -0.09), rot_deg=(12, 0, 0), radius=0.014, depth=0.22, vertices=10),
    ]

    # Symmetrical swept gull-wings (wooden leading spar + 3 wooden ribs + billowing cream canvas panels + trailing sage streamers)
    for sgn in (-1.0, 1.0):
        # Leading timber spar swept gracefully outward & up (root at Y_bl=0.048 clearing female braids)
        spar_pts = [
            Vector((sgn * 0.06, 0.048, 0.06)),
            Vector((sgn * 0.30, 0.118, 0.22)),
            Vector((sgn * 0.56, 0.198, 0.28)),
            Vector((sgn * 0.78, 0.258, 0.18)),
        ]
        parts.append(ch.build_loft_tube(f"GliderSpar_{sgn}", wood, spar_pts, [0.022, 0.020, 0.017, 0.012], n_seg=10))
        # Brass joint collar at shoulder hinge & mid-elbow
        parts.append(gcw.add_prim("sphere", f"GliderJointA_{sgn}", brass, loc=(sgn * 0.10, 0.063, 0.085), radius=0.028, segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"GliderJointB_{sgn}", brass, loc=(sgn * 0.38, 0.146, 0.242), radius=0.024, segments=10, ring_count=8))

        # Sculpted overlapping cream canvas sail panels (3 scalloped Ghibli glider segments per wing!)
        panels = [
            (sgn * 0.22, 0.108, 0.06, (8, -sgn * 14, sgn * 18), (0.16, 0.018, 0.16)),
            (sgn * 0.44, 0.168, 0.12, (10, -sgn * 20, sgn * 24), (0.18, 0.016, 0.15)),
            (sgn * 0.65, 0.228, 0.10, (12, -sgn * 26, sgn * 32), (0.15, 0.014, 0.11)),
        ]
        for pi, (px, py, pz, pr, ps) in enumerate(panels):
            parts.append(gcw.add_prim("sphere", f"GliderSail_{sgn}_{pi}", canvas, loc=(px, py, pz), rot_deg=pr, scale=ps, segments=16, ring_count=10))

        # Wooden cross-ribs & tiny brass tip wind-gem
        for ri, (rx0, ry0, rz0, rx1, ry1, rz1) in enumerate([
            (sgn * 0.28, 0.108, 0.21, sgn * 0.20, 0.108, -0.07),
            (sgn * 0.52, 0.188, 0.26, sgn * 0.42, 0.178, -0.01),
        ]):
            parts.append(ch.build_loft_tube(f"GliderRib_{sgn}_{ri}", wood, [Vector((rx0, ry0, rz0)), Vector((rx1, ry1, rz1))], [0.011, 0.008], n_seg=8))
        parts.append(gcw.add_prim("sphere", f"GliderTipGem_{sgn}", gem, loc=(sgn * 0.77, 0.258, 0.18), radius=0.022, segments=10, ring_count=8))

        # Fluttering sage ribbon tail from mid-wing!
        rib_pts = [
            Vector((sgn * 0.46, 0.178, 0.02)),
            Vector((sgn * 0.52, 0.238, -0.10)),
            Vector((sgn * 0.48, 0.278, -0.22)),
        ]
        parts.append(ch.build_loft_tube(f"GliderRibbon_{sgn}", ribbon, rib_pts, [0.016, 0.014, 0.006], n_seg=8))

    gcw.export_static_glb(parts, "acc_back_sky_glider_pack.glb", "AccSkyGlider_AO", 512, 0.26, join_all=True)


def build_hero_aviator_goggles():
    """4. acc_head_aviator_goggles.glb — Stitched leather strap & gleaming brass Sky-Aviator Goggles for Chibi Hero forehead."""
    gcw.clear_scene()
    leather = gcw.gmat("GoggleHead_Leather", (0.42, 0.24, 0.14), roughness=0.66)
    brass = gcw.gmat("GoggleHead_Brass", (0.88, 0.68, 0.26), roughness=0.26, metallic=0.86)
    lens = gcw.gmat("GoggleHead_SkyLens", (0.48, 0.90, 0.98), roughness=0.10, metallic=0.12, emission_srgb=(0.44, 0.88, 0.98), emission_strength=1.15)
    trim = gcw.gmat("GoggleHead_CreamPad", (0.95, 0.90, 0.78), roughness=0.72)

    # Snug leather strap encircling forehead & hugging back hair cleanly (centered at origin for HeadgearAttachment!)
    strap_pts = []
    for i in range(25):
        ang = (i / 24.0) * math.tau
        strap_pts.append(Vector((math.sin(ang) * 0.238, -math.cos(ang) * 0.222, 0.025)))
    parts = [
        ch.build_loft_tube("GoggleHeadStrap", leather, strap_pts, [0.019] * len(strap_pts), n_seg=10),
        # Center leather bridge connecting the two goggle cups
        gcw.add_prim("cube", "GoggleBridge", leather, loc=(0.0, -0.232, 0.032), scale=(0.056, 0.024, 0.032)),
        gcw.add_prim("sphere", "GoggleBridgeRivet", brass, loc=(0.0, -0.244, 0.032), radius=0.011, segments=10, ring_count=6),
    ]
    for sgn in (-1.0, 1.0):
        gx = sgn * 0.086
        gy = -0.224
        gz = 0.036
        yaw = -sgn * 18.0
        # Soft cream padding cushion + gleaming brass outer cylinder + convex glowing aqua glass lens
        parts.append(gcw.add_prim("torus", f"GogglePad_{sgn}", trim, loc=(gx, gy + 0.012, gz), rot_deg=(84.0, 0.0, yaw), major_radius=0.060, minor_radius=0.017, major_segments=22, minor_segments=10))
        parts.append(gcw.add_prim("torus", f"GoggleBrassRim_{sgn}", brass, loc=(gx, gy - 0.010, gz), rot_deg=(84.0, 0.0, yaw), major_radius=0.058, minor_radius=0.016, major_segments=24, minor_segments=10))
        parts.append(gcw.add_prim("sphere", f"GoggleLens_{sgn}", lens, loc=(gx, gy - 0.014, gz), rot_deg=(0.0, 0.0, yaw), scale=(0.050, 0.023, 0.050), segments=16, ring_count=10))
        # Side brass buckle on strap
        parts.append(gcw.add_prim("cube", f"GoggleBuckle_{sgn}", brass, loc=(sgn * 0.240, -0.012, 0.025), scale=(0.018, 0.040, 0.042)))

    gcw.export_static_glb(parts, "acc_head_aviator_goggles.glb", "AccAviatorGoggles_AO", 512, 0.22, join_all=True)


def build_chicken_aviator_cap():
    """5. chicken_hat_aviator_cap.glb — Adorable miniature leather Aviator Helmet with earflaps & shiny goggles for Royal Chicken!"""
    gcw.clear_scene()
    leather = gcw.gmat("ChickAv_Leather", (0.48, 0.28, 0.16), roughness=0.62)
    fur = gcw.gmat("ChickAv_Sherpa", (0.96, 0.91, 0.80), roughness=0.78)
    brass = gcw.gmat("ChickAv_Brass", (0.90, 0.72, 0.28), roughness=0.26, metallic=0.84)
    lens = gcw.gmat("ChickAv_Lens", (0.46, 0.90, 0.98), roughness=0.10, emission_srgb=(0.42, 0.88, 0.98), emission_strength=1.2)
    cz = 0.985

    # Snug rounded stitched leather pilot dome tall enough to tuck chicken comb cleanly inside!
    cap_rings = []
    for i in range(11):
        t = i / 10.0
        ang = t * math.pi * 0.5
        r = max(0.015, 0.272 * (math.cos(ang) ** 0.78))
        z = cz + 0.012 + 0.260 * math.sin(ang)
        cap_rings.append([Vector((math.cos(s * math.tau / 26.0) * r, math.sin(s * math.tau / 26.0) * r, z)) for s in range(26)])
    cap_dome = gcw.build_loft_rings("ChickAvDome", leather, cap_rings, closed_caps=True)

    parts = [
        cap_dome,
        # Fluffy cream shearling pilot rim
        gcw.add_prim("torus", "ChickAvSherpaRim", fur, loc=(0.0, 0.0, cz + 0.022), major_radius=0.268, minor_radius=0.032, major_segments=26, minor_segments=10),
        # Center leather ridge seam & tiny brass pilot finial across crown
        ch.build_loft_tube("ChickAvSeam", brass, [
            Vector((0.0, -0.258, cz + 0.075)),
            Vector((0.0, -0.145, cz + 0.240)),
            Vector((0.0, 0.0, cz + 0.278)),
            Vector((0.0, 0.150, cz + 0.235)),
            Vector((0.0, 0.258, cz + 0.068)),
        ], [0.014] * 5, n_seg=8),
    ]
    # Cute hanging aviator earflaps + shiny twin goggles perched on front!
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("sphere", f"ChickAvFlap_{sgn}", leather, loc=(sgn * 0.275, 0.010, cz - 0.038), rot_deg=(0, sgn * 14, 0), scale=(0.034, 0.072, 0.088), segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"ChickAvFlapFur_{sgn}", fur, loc=(sgn * 0.264, 0.010, cz - 0.098), scale=(0.036, 0.052, 0.032), segments=10, ring_count=6))
        gx = sgn * 0.086
        gy = -0.248
        gz = cz + 0.095
        yaw = -sgn * 20.0
        parts.append(gcw.add_prim("torus", f"ChickAvGoggleRim_{sgn}", brass, loc=(gx, gy, gz), rot_deg=(78.0, 0.0, yaw), major_radius=0.058, minor_radius=0.016, major_segments=20, minor_segments=10))
        parts.append(gcw.add_prim("sphere", f"ChickAvGoggleLens_{sgn}", lens, loc=(gx, gy - 0.008, gz), rot_deg=(0, 0, yaw), scale=(0.048, 0.022, 0.048), segments=14, ring_count=8))

    gcw.export_static_glb(parts, "chicken_hat_aviator_cap.glb", "ChickenHatAviator_AO", 512, 0.24, join_all=True)


def main():
    if "--outfits-only" in sys.argv:
        build_kiki_courier_female()
        build_sky_aviator_male()
        print("[ROUND34] Re-exported Round 34 hero outfits cleanly!")
        return
    if "--accessories-only" not in sys.argv and "--hero-accessories-only" not in sys.argv:
        build_kiki_courier_female()
        build_sky_aviator_male()
    build_sky_glider_pack()
    build_hero_aviator_goggles()
    if "--hero-accessories-only" not in sys.argv:
        build_chicken_aviator_cap()
    print("[ROUND34] Exported requested Studio Ghibli sky-aviator accessories cleanly!")


if __name__ == "__main__":
    main()
