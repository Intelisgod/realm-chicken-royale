# R143 NOTE: after exporting, run: python r143_cape_ao_unbake.py <the exported GLB>  (lifts the cape shadow baked into the back AO)
"""
Cute Studio Ghibli Chibi Royal Hero Boy Builder (Blender 5.3.1 OptiX)
Matches RoyalHeroine.glb's exact unified Cute Chibi HeroRig scale & proportions (~1.48-1.60m):
  - Plump soft-cheeked chibi boy face with expressive glossy storybook eyes, friendly brows & cheerful smile
  - Windswept Ghibli prince hair (layered front sweeps, ear-framing locks, fluffy nape hair)
  - Tailored royal prince tunic + layered waistcoat/tabard, scalloped shoulder pauldrons, chest sapphire medallion,
    belted trousers with side pouch, royal cape ("HeroCape" + "CapeBorder"), and cuffed adventure boots
  - Removable Royal Prince Circlet ("HeroTiara" + "TiaraGem")
  - Unified HeroRig skeleton + all 18 animations via rh.bake_humanoid_animations(arm_obj)
  - Exact Hero_* material names for seamless recoloring across all 16 GameConfig.SKINS
  - R4-safe: intermediate .blend and preview PNG written strictly to %TEMP%/rcr_blender_tmp/

Exports:
  - realm_chicken_royale/assets/models/heroes_male/RoyalHero.glb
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
import hair_flow_shell as hfs

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
GLB_OUT = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "RoyalHero.glb")
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")
BLEND_OUT = os.path.join(TMP_DIR, "royal_hero.blend")
PREVIEW_OUT = os.path.join(TMP_DIR, "royal_hero_preview.png")
os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)


def create_boy_materials():
    """Create warm Studio Ghibli painterly materials for RoyalHero Boy matching SkinApplier Hero_* rules."""
    mats = ch.create_chibi_materials()
    # Warm chestnut-amber prince hair & boyish deep navy-azure tunic tones by default
    r, g, b = ch.srgb_to_lin((0.46, 0.28, 0.16))
    mats["hair"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (r, g, b, 1.0)
    r2, g2, b2 = ch.srgb_to_lin((0.42, 0.24, 0.13))
    mats["eyebrow"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (r2, g2, b2, 1.0)
    r3, g3, b3 = ch.srgb_to_lin((0.16, 0.42, 0.78))
    mats["primary"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (r3, g3, b3, 1.0)
    return mats


def build_chibi_boy_head_and_face(mats):
    head_z = 1.385
    parts = []

    profile = []
    n_rings = 22
    for i in range(n_rings + 1):
        t = i / float(n_rings)
        phi = -math.pi * 0.5 + t * math.pi
        z = head_z + math.sin(phi) * 0.214
        base_r = math.cos(phi) * 0.238
        cheek_boost = 1.0 + 0.065 * math.exp(-((t - 0.36) / 0.17) ** 2)
        r = max(0.004, base_r * cheek_boost)
        profile.append((r, z))
    parts.append(ch.build_lathe_shell("BoyHeadBase", mats["skin"], profile, n_seg=32, scale_y=0.91, flatten_front_y=0.04))

    for sgn in (-1.0, 1.0):
        parts.append(ch.add_prim("sphere", f"BoyEar_{sgn}", mats["skin"], loc=(sgn * 0.226, 0.018, head_z - 0.018), scale=(0.032, 0.025, 0.044), segments=14, ring_count=10))

    # Cute button nose
    parts.append(ch.add_prim("sphere", "BoyNose", mats["skin"], loc=(0.0, -0.213, head_z - 0.036), scale=(0.021, 0.017, 0.015), segments=14, ring_count=10))

    # Subtle warm Ghibli boy cheek blush
    for sgn in (-1.0, 1.0):
        parts.append(ch.add_prim(
            "sphere", f"BoyBlush_{sgn}", mats["blush"],
            loc=(sgn * 0.123, -0.175, head_z - 0.054),
            rot=(0.0, 0.0, math.radians(-sgn * 14.0)),
            scale=(0.042, 0.009, 0.022),
            segments=12, ring_count=8,
        ))

    # Expressive glossy Ghibli eyes (two-tone warm iris, twin sparkles, boyish upper lash line & friendly brows)
    for sgn in (-1.0, 1.0):
        ex = sgn * 0.086
        ey = -0.192
        ez = head_z - 0.012
        parts.append(ch.add_prim(
            "sphere", f"BoyEye_{sgn}", mats["eyes"],
            loc=(ex, ey, ez),
            rot=(0.0, 0.0, math.radians(-sgn * 10.0)),
            scale=(0.036, 0.016, 0.040),
            segments=16, ring_count=12,
        ))
        parts.append(ch.add_prim(
            "sphere", f"BoyEyeIris_{sgn}", mats["eye_iris"],
            loc=(ex, ey - 0.004, ez - 0.011),
            rot=(0.0, 0.0, math.radians(-sgn * 10.0)),
            scale=(0.025, 0.013, 0.022),
            segments=14, ring_count=10,
        ))
        parts.append(ch.add_prim(
            "sphere", f"BoyEyeSparkleA_{sgn}", mats["eye_sparkle"],
            loc=(ex - sgn * 0.010, ey - 0.015, ez + 0.014),
            scale=(0.0115, 0.0055, 0.0125),
            segments=10, ring_count=8,
        ))
        parts.append(ch.add_prim(
            "sphere", f"BoyEyeSparkleB_{sgn}", mats["eye_sparkle"],
            loc=(ex + sgn * 0.012, ey - 0.014, ez - 0.011),
            scale=(0.006, 0.0045, 0.006),
            segments=8, ring_count=6,
        ))
        lash_pts = [
            (ex - sgn * 0.034, ey - 0.005, ez + 0.022),
            (ex - sgn * 0.004, ey - 0.015, ez + 0.037),
            (ex + sgn * 0.030, ey - 0.009, ez + 0.032),
        ]
        parts.append(ch.build_loft_tube(f"BoyLash_{sgn}", mats["eyelash"], lash_pts, [0.0050, 0.0085, 0.0052], n_seg=8))

        brow_pts = [
            (ex - sgn * 0.031, ey - 0.002, ez + 0.064),
            (ex + sgn * 0.002, ey - 0.005, ez + 0.072),
            (ex + sgn * 0.033, ey + 0.003, ez + 0.066),
        ]
        parts.append(ch.build_loft_tube(f"BoyBrow_{sgn}", mats["eyebrow"], brow_pts, [0.0055, 0.0068, 0.0040], n_seg=8))

    # Cheerful confident Ghibli smile
    mz = head_z - 0.100
    my = -0.201
    smile_pts = [
        (-0.034, my + 0.006, mz + 0.009),
        (-0.014, my - 0.003, mz - 0.002),
        (0.000, my - 0.005, mz - 0.004),
        (0.014, my - 0.003, mz - 0.002),
        (0.034, my + 0.006, mz + 0.009),
    ]
    parts.append(ch.build_loft_tube("BoySmileLine", mats["mouth_dark"], smile_pts, [0.0035, 0.0060, 0.0065, 0.0060, 0.0035], n_seg=8))
    return ch.join_parts(parts, "HeroHeadFace")


def _legacy_boy_hair_parts(mats, head_z, hair_style):
    """Pre-R143 tube hair, still used by the outfit packs (hair_style="prince_crop") until they migrate."""
    hair_parts = []
    cap_profile = [
        (0.222, head_z - 0.145),
        (0.246, head_z - 0.085),
        (0.256, head_z - 0.010),
        (0.256, head_z + 0.072),
        (0.242, head_z + 0.145),
        (0.204, head_z + 0.205),
        (0.130, head_z + 0.242),
        (0.012, head_z + 0.255),
    ]
    hair_cap = ch.build_lathe_shell("BoyHairCap", mats["hair"], cap_profile, n_seg=34, scale_y=0.94)
    for v in hair_cap.data.vertices:
        if v.co.y < -0.025 and v.co.z < head_z + 0.082:
            blend = min(1.0, (-0.025 - v.co.y) / 0.16)
            v.co.y += (0.12 - v.co.y) * 0.65 * blend
            v.co.x *= (1.0 - 0.16 * blend)
    hair_cap.data.update()
    hair_parts.append(hair_cap)

    # Windswept Ghibli prince bangs (like Howl / Ashitaka)
    n_bangs = 11
    for i in range(n_bangs):
        u = (i / float(n_bangs - 1)) * 2.0 - 1.0
        ang = u * math.radians(66.0)
        sweep = 0.030 if hair_style == "prince" else (-0.020 if i % 2 == 0 else 0.020)
        drop_z = 0.036 - abs(u) * 0.022 + (0.014 if (i % 2 == 0) else 0.0)
        r_mid = 0.245
        x0 = math.sin(ang) * 0.140
        y0 = -math.cos(ang) * 0.130
        z0 = head_z + 0.225
        x1 = math.sin(ang) * r_mid + sweep * 0.4
        y1 = -math.cos(ang) * (r_mid * 0.90) - 0.012
        z1 = head_z + 0.140
        x2 = math.sin(ang) * (r_mid + 0.008) + sweep
        y2 = -math.cos(ang) * (r_mid * 0.89) - 0.014
        z2 = head_z + drop_z
        hair_parts.append(ch.build_loft_tube(
            f"BoyBang_{i}", mats["hair"],
            [(x0, y0, z0), (x1, y1, z1), (x2, y2, z2)],
            [0.026, 0.036, 0.010],
            n_seg=10, aspect_y=0.40,
        ))

    # Fluffy ear-framing sideburns & layered nape tufts
    for sgn in (-1.0, 1.0):
        pts_side = [
            (sgn * 0.200, -0.055, head_z + 0.145),
            (sgn * 0.244, -0.050, head_z + 0.050),
            (sgn * 0.228, -0.045, head_z - 0.055),
            (sgn * 0.188, -0.040, head_z - 0.115),
        ]
        hair_parts.append(ch.build_loft_tube(f"BoySideLock_{sgn}", mats["hair"], pts_side, [0.032, 0.036, 0.028, 0.010], n_seg=10, aspect_y=0.55))

    for bi in range(9):
        u = (bi / 8.0) * 2.0 - 1.0
        ang = u * 1.12
        sx, cy = math.sin(ang), math.cos(ang)
        nape_pts = [
            (sx * 0.155, 0.135 + cy * 0.060, head_z + 0.010),
            (sx * 0.180, 0.165 + cy * 0.075, head_z - 0.105),
            (sx * 0.155, 0.145 + cy * 0.065, head_z - 0.195 - 0.015 * (bi % 2)),
        ]
        hair_parts.append(ch.build_loft_tube(f"BoyNape_{bi}", mats["hair"], nape_pts, [0.036, 0.040, 0.012], n_seg=8, aspect_y=0.55))

    # Gentle top volume crest tufts
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"BoyTopSweep_{sgn}", mats["hair"],
            [(0.0, -0.04, head_z + 0.240), (sgn * 0.08, 0.04, head_z + 0.258), (sgn * 0.16, 0.12, head_z + 0.200)],
            [0.030, 0.036, 0.014],
            n_seg=8, aspect_y=0.55,
        ))

    return hair_parts


def build_chibi_boy_hair_and_circlet(mats, hair_style="prince", include_tiara=True):
    head_z = 1.385
    hair_parts = []

    if hair_style == "prince":
        # R143 shared hair kit: one seamless shell with big side-swept bangs, short sideburns and a
        # rounded back tucked in at the nape (replaces cap + 11 bang tubes + 9 nape tubes).
        hair_parts.append(hfs.build_male_short_hair("HairShortShell", mats["hair"], cz=head_z + 0.025))
    else:
        hair_parts.extend(_legacy_boy_hair_parts(mats, head_z, hair_style))

    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    tiara_obj = None
    gem_obj = None
    if include_tiara:
        # Burnished-brass Prince Circlet ("HeroTiara" + "TiaraGem") sitting cleanly on forehead
        circ_parts = []
        bz = head_z + 0.175
        band_pts = []
        for i in range(19):
            u = (i / 18.0) * 2.0 - 1.0
            a = u * math.radians(115.0)
            band_pts.append((math.sin(a) * 0.242, -math.cos(a) * 0.222, bz + 0.015 * (1.0 - abs(u))))
        circ_parts.append(ch.build_loft_tube("CircletBand", mats["bronze"], band_pts, [0.014] * 19, n_seg=8, aspect_y=0.55))
        for sgn in (-1.0, 1.0):
            circ_parts.append(ch.build_loft_tube(
                f"CircletWing_{sgn}", mats["bronze"],
                [(sgn * 0.06, -0.220, bz + 0.015), (sgn * 0.16, -0.175, bz + 0.030), (sgn * 0.235, -0.065, bz + 0.052)],
                [0.012, 0.016, 0.006], n_seg=8, aspect_y=0.45,
            ))
        tiara_obj = ch.join_parts(circ_parts, "HeroTiara")
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.232, bz + 0.016), scale=(0.022, 0.013, 0.028), segments=12, ring_count=8)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    return hair_obj, tiara_obj, gem_obj


def build_chibi_boy_arms(mats, sleeve_mat_key="primary", cuff_mat_key="bronze", has_gloves=False):
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"BoyUpperArm_{side}", mats[sleeve_mat_key], pts_u, [0.072, 0.066, 0.059, 0.055, 0.051], n_seg=14))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"BoyLowerArm_{side}", mats["leather" if has_gloves else sleeve_mat_key], pts_l, [0.052, 0.050, 0.048, 0.046, 0.044], n_seg=14))
        cuff_dir = (W - E).normalized()
        arm_parts.append(ch.build_loft_tube(f"BoyWristCuff_{side}", mats[cuff_mat_key], [W - cuff_dir * 0.036, W - cuff_dir * 0.004], [0.051, 0.049], n_seg=14))
        H_ctr = W + cuff_dir * 0.036
        hand_mat = mats["leather"] if has_gloves else mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"BoyHandPalm_{side}", hand_mat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"BoyFingerIdx_{side}", hand_mat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"BoyFingerMid_{side}", hand_mat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"BoyFingerThumb_{side}", hand_mat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def build_chibi_boy_trousers_and_boots(mats, trouser_key="primary_light", boot_key="leather", trim_key="bronze"):
    leg_parts = []
    # Pelvis crotch connector for seamless trousers
    leg_parts.append(ch.add_prim("sphere", "TrouserHipBridge", mats[trouser_key], loc=(0.0, 0.0, 0.635), scale=(0.185, 0.145, 0.095), segments=18, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        leg_parts.append(ch.build_loft_tube(
            f"BoyTrouserLeg_{side}", mats[trouser_key],
            [(lx, 0.0, 0.67), (lx, 0.0, 0.52), (lx, 0.0, 0.36)],
            [0.098, 0.088, 0.078], n_seg=16,
        ))
        leg_parts.append(ch.add_prim("torus", f"BoyBootCuff_{side}", mats[boot_key], loc=(lx, 0.0, 0.355), major_radius=0.078, minor_radius=0.022, major_segments=18, minor_segments=8))
        leg_parts.append(ch.add_prim("torus", f"BoyBootTrim_{side}", mats[trim_key], loc=(lx, 0.0, 0.325), major_radius=0.080, minor_radius=0.010, major_segments=18, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(
            f"BoyBootShaft_{side}", mats[boot_key],
            [(lx, 0.0, 0.340), (lx, 0.0, 0.200), (lx, -0.008, 0.085)],
            [0.078, 0.074, 0.078], n_seg=18,
        ))
        leg_parts.append(ch.add_prim("sphere", f"BoyBootToe_{side}", mats[boot_key], loc=(lx, -0.076, 0.068), scale=(0.078, 0.112, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"BoyBootSoleRear_{side}", mats[boot_key], loc=(lx, 0.0, 0.022), vertices=18, radius=0.080, depth=0.044))
        leg_parts.append(ch.add_prim("cyl", f"BoyBootSoleFront_{side}", mats[boot_key], loc=(lx, -0.076, 0.022), vertices=18, radius=0.078, depth=0.044))
        for li in range(2):
            leg_parts.append(ch.add_prim("cube", f"BoyBootStrap_{side}_{li}", mats[trim_key], loc=(lx, -0.075, 0.175 + li * 0.065), scale=(0.064, 0.018, 0.016)))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_royal_prince_body_and_cape(mats):
    torso_parts = []
    torso_parts.append(ch.add_prim("cyl", "BoyNeck", mats["skin"], loc=(0.0, 0.0, 1.135), vertices=18, radius=0.078, depth=0.145))

    # Tailored royal prince tunic + layered flared knight skirt/tabard (Z=0.56..1.10)
    tunic_profile = [
        (0.240, 0.565),
        (0.228, 0.625),
        (0.202, 0.710),
        (0.168, 0.795),
        (0.184, 0.885),
        (0.198, 0.965),
        (0.188, 1.045),
        (0.148, 1.090),
        (0.086, 1.100),
    ]
    torso_parts.append(ch.build_lathe_shell("PrinceTunic", mats["primary"], tunic_profile, n_seg=32, scale_y=0.84))

    # Front royal breastplate/tabard inlay + brass collar + sapphire chest clasp
    tabard_pts = [(0.0, -0.155, 0.785), (0.0, -0.175, 0.675), (0.0, -0.196, 0.575)]
    for dx in (-0.048, 0.048):
        p_stripe = [(px + dx, py - 0.008, pz) for px, py, pz in tabard_pts]
        torso_parts.append(ch.build_loft_tube(f"TabardTrim_{dx}", mats["bronze"], p_stripe, [0.010, 0.011, 0.012], n_seg=8, aspect_y=0.45))
    torso_parts.append(ch.build_loft_tube("TabardFront", mats["primary_light"], tabard_pts, [0.056, 0.064, 0.070], n_seg=10, aspect_y=0.22))

    # High storybook princely collar + shoulder pauldrons
    torso_parts.append(ch.add_prim("torus", "PrinceCollar", mats["primary_light"], loc=(0.0, 0.0, 1.092), scale=(1.0, 0.86, 1.0), major_radius=0.118, minor_radius=0.024, major_segments=24, minor_segments=10))
    torso_parts.append(ch.add_prim("torus", "PrinceCollarRim", mats["bronze"], loc=(0.0, 0.0, 1.072), scale=(1.0, 0.86, 1.0), major_radius=0.132, minor_radius=0.010, major_segments=24, minor_segments=8))
    torso_parts.append(ch.add_prim("sphere", "PrinceChestBrooch", mats["bronze"], loc=(0.0, -0.176, 0.995), scale=(0.032, 0.018, 0.036), segments=12, ring_count=8))
    torso_parts.append(ch.add_prim("sphere", "PrinceChestGem", mats["gem"], loc=(0.0, -0.186, 0.995), scale=(0.020, 0.012, 0.024), segments=12, ring_count=8))

    for sgn in (-1.0, 1.0):
        torso_parts.append(ch.add_prim("sphere", f"PrincePauldron_{sgn}", mats["primary_light"], loc=(sgn * 0.205, 0.0, 1.032), rot=(0.0, math.radians(-sgn * 14.0), 0.0), scale=(0.090, 0.084, 0.065), segments=16, ring_count=10))
        torso_parts.append(ch.add_prim("torus", f"PrincePauldronTrim_{sgn}", mats["bronze"], loc=(sgn * 0.205, 0.0, 1.015), rot=(0.0, math.radians(-sgn * 14.0), 0.0), major_radius=0.086, minor_radius=0.010, major_segments=18, minor_segments=8))

    # Leather belt + brass buckle + side adventurer pouch
    torso_parts.append(ch.add_prim("torus", "PrinceBelt", mats["leather"], loc=(0.0, 0.0, 0.798), scale=(1.0, 0.85, 1.0), major_radius=0.172, minor_radius=0.025, major_segments=28, minor_segments=10))
    torso_parts.append(ch.add_prim("cube", "PrinceBeltBuckle", mats["bronze"], loc=(0.0, -0.160, 0.798), scale=(0.064, 0.024, 0.056)))
    torso_parts.append(ch.add_prim("sphere", "PrinceBeltGem", mats["gem"], loc=(0.0, -0.172, 0.798), radius=0.014, segments=10, ring_count=8))
    torso_parts.append(ch.add_prim("sphere", "PrinceHipPouch", mats["leather"], loc=(-0.185, 0.020, 0.750), scale=(0.044, 0.064, 0.068), segments=12, ring_count=8))
    torso_parts.append(ch.add_prim("sphere", "PrincePouchClasp", mats["bronze"], loc=(-0.220, 0.015, 0.765), radius=0.014, segments=8, ring_count=6))

    torso_obj = ch.join_parts(torso_parts, "HeroTorso")

    # Flowing Royal Prince Cape ("HeroCape" + "CapeBorder")
    import bmesh
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    rows = []
    for r in range(6):
        t = r / 5.0
        z = 1.06 - t * 0.54
        y = 0.140 + t * 0.125
        hw = 0.145 + t * 0.130
        row = []
        for c in range(7):
            u = (c / 6.0) * 2.0 - 1.0
            row.append(bm.verts.new((u * hw, y + (1.0 - u * u) * 0.024, z)))
        rows.append(row)
    for r in range(5):
        for c in range(6):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.014)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cape_mesh)
    bm.free()
    cape_obj.data.materials.append(mats["cape"])
    ch.set_smooth(cape_obj)

    border_pts = [
        (-0.145, 0.144, 1.055),
        (-0.272, 0.264, 0.525),
        (-0.130, 0.282, 0.515),
        (0.0, 0.288, 0.510),
        (0.130, 0.282, 0.515),
        (0.272, 0.264, 0.525),
        (0.145, 0.144, 1.055),
    ]
    cape_border_obj = ch.build_loft_tube("CapeBorder", mats["bronze"], border_pts, [0.0085] * len(border_pts), n_seg=8, aspect_y=0.7)
    return torso_obj, cape_obj, cape_border_obj


def main():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = create_boy_materials()
    head_obj = build_chibi_boy_head_and_face(mats)
    hair_obj, tiara_obj, gem_obj = build_chibi_boy_hair_and_circlet(mats, hair_style="prince", include_tiara=True)
    torso_obj, cape_obj, cape_border_obj = build_royal_prince_body_and_cape(mats)
    arms_obj = build_chibi_boy_arms(mats, sleeve_mat_key="primary", cuff_mat_key="bronze", has_gloves=False)
    legs_obj = build_chibi_boy_trousers_and_boots(mats, trouser_key="primary_light", boot_key="leather", trim_key="bronze")

    mesh_objs = {
        "head": head_obj,
        "hair": hair_obj,
        "tiara": tiara_obj,
        "gem": gem_obj,
        "torso": torso_obj,
        "cape": cape_obj,
        "cape_border": cape_border_obj,
        "arms": arms_obj,
        "legs": legs_obj,
    }

    arm_obj = ch.build_chibi_armature(mesh_objs)
    rh.bake_humanoid_animations(arm_obj)

    bpy.context.scene.frame_set(0)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in mesh_objs.values() if o is not None],
        img_name="GhibliChibiRoyalHero_AO",
        size=1024,
        samples=16,
        distance=0.28,
        multiply_into_albedo=False,
    )

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_materials="EXPORT",
    )
    print(f"[GHIBLI_HERO_BOY] Exported {GLB_OUT} ({os.path.getsize(GLB_OUT)} bytes)")
    if "--no-preview" in sys.argv:
        return

    # Render turnaround preview in %TEMP%
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=28)
    world = bpy.data.worlds.new("HeroBoyPreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*ch.srgb_to_lin((0.92, 0.94, 0.98)), 1.0)
        bg.inputs["Strength"].default_value = 0.85
    floor_mat = ch.make_mat("PreviewFloor", (0.86, 0.88, 0.93), roughness=0.58, metallic=0.02)
    ch.add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.10), scale=(16.0, 12.0, 0.20))
    for idx, (px, rot_deg) in enumerate([(-1.35, 12.0), (0.0, -32.0), (1.35, 168.0)]):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=GLB_OUT)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"View_{idx}", None)
        ch.link_obj(wrap)
        for r in roots:
            r.parent = wrap
        wrap.location = (px, 0.0, 0.0)
        wrap.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        for o in imported:
            if o.type == "ARMATURE" and o.animation_data:
                for trk in o.animation_data.nla_tracks:
                    trk.mute = (trk.name != "Idle")
    bpy.context.scene.frame_set(4)
    for nm, loc, rot, energy, col in [
        ("KeyLight", (3.5, -5.5, 4.8), (math.radians(52), 0, math.radians(28)), 420.0, (1.0, 0.97, 0.93)),
        ("FillLight", (-4.5, -3.2, 3.2), (math.radians(60), 0, math.radians(-52)), 210.0, (0.85, 0.92, 1.0)),
        ("RimLight", (0.0, 4.8, 3.8), (math.radians(55), 0, math.radians(180)), 260.0, (0.95, 0.97, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 3.2
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        ch.link_obj(lobj)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    ch.link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -5.1, 1.10))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_HERO_BOY] Saved OptiX preview: {PREVIEW_OUT}")


if __name__ == "__main__":
    main()
