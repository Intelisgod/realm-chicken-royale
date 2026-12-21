"""
Round 35 Studio Ghibli Companion Cosmetics & Cloud Berets (Blender 5.3.1 OptiX)
Builds & exports 5 brand-new Studio Ghibli 3D accessories with 512x512 OptiX AO:
  1. acc_back_kiki_jiji_basket.glb  — Woven honey-wicker courier basket with cute black Ghibli kitten peeking out & bakery baguette
  2. acc_back_soot_lantern_pack.glb — Warm wooden Ghibli traveler lantern frame with 2 fuzzy Soot-Sprites holding pastel Konpeito star candies
  3. acc_head_cloud_halo_beret.glb  — Cozy cream artist beret with sky-blue trim, gold star pin & tiny floating Miyazaki cloud charm
  4. chicken_hat_soot_crown.glb     — Trio of adorable fuzzy Soot-Sprites perched on a mossy ring holding pastel star candies for Royal Chicken
  5. chicken_hat_cloud_beret.glb    — Miniature sky-cream artist beret with golden maple leaf & fluffy cloud pom-pom for Royal Chicken
"""

import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import build_cute_chibi_heroine as ch
import build_ghibli_cosmetics_weapons as gcw


def _add_soot_sprite(parts, prefix, loc, radius, m_soot, m_white, m_pupil, m_candy, candy_off=(0.0, 0.0, 0.085)):
    """Build an adorable fuzzy Ghibli Soot-Sprite with big expressive eyes and a pastel Konpeito star candy."""
    cx, cy, cz = loc
    parts.append(gcw.add_prim("sphere", f"{prefix}_Core", m_soot, loc=(cx, cy, cz), radius=radius, segments=16, ring_count=12))
    # Cute fuzzy charcoal puff-spikes all around silhouette
    for k in range(10):
        a = (k / 10.0) * math.tau
        el = -0.35 + 0.7 * ((k % 3) / 2.0)
        sx = cx + math.cos(a) * math.cos(el) * radius * 0.88
        sy = cy + math.sin(a) * math.cos(el) * radius * 0.88
        sz = cz + math.sin(el) * radius * 0.88
        parts.append(gcw.add_prim("sphere", f"{prefix}_Fuzz_{k}", m_soot, loc=(sx, sy, sz), radius=radius * 0.34, segments=8, ring_count=6))
    # Big charming white googly eyes facing forward (-Y in Blender -> +Z in Godot) or outward
    for sgn in (-1.0, 1.0):
        ex = cx + sgn * radius * 0.34
        ey = cy - radius * 0.86
        ez = cz + radius * 0.14
        parts.append(gcw.add_prim("sphere", f"{prefix}_EyeW_{sgn}", m_white, loc=(ex, ey, ez), scale=(radius * 0.28, radius * 0.14, radius * 0.30), segments=10, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"{prefix}_EyeP_{sgn}", m_pupil, loc=(ex, ey - radius * 0.10, ez), scale=(radius * 0.13, radius * 0.08, radius * 0.14), segments=8, ring_count=6))
    # Spiky pastel Konpeito star candy balanced nearby!
    if m_candy is not None:
        kx, ky, kz = cx + candy_off[0], cy + candy_off[1], cz + candy_off[2]
        kr = radius * 0.36
        parts.append(gcw.add_prim("sphere", f"{prefix}_CandyC", m_candy, loc=(kx, ky, kz), radius=kr, segments=10, ring_count=6))
        for si in range(6):
            sa = (si / 6.0) * math.tau
            parts.append(gcw.add_prim("sphere", f"{prefix}_CandySp_{si}", m_candy, loc=(kx + math.cos(sa) * kr * 0.9, ky + math.sin(sa) * kr * 0.9, kz + (0.012 if si % 2 == 0 else -0.012)), radius=kr * 0.42, segments=6, ring_count=4))


def build_kiki_jiji_basket():
    """1. acc_back_kiki_jiji_basket.glb — Cozy woven courier basket with black Ghibli kitten peeking out & baguette!"""
    gcw.clear_scene()
    wicker = gcw.gmat("Jiji_HoneyWicker", (0.76, 0.54, 0.28), roughness=0.78)
    wicker_dk = gcw.gmat("Jiji_DarkWicker", (0.56, 0.37, 0.18), roughness=0.80)
    cloth = gcw.gmat("Jiji_CreamCloth", (0.97, 0.94, 0.86), roughness=0.74)
    cat_blk = gcw.gmat("Jiji_CatFur", (0.12, 0.11, 0.15), roughness=0.58)
    ear_pink = gcw.gmat("Jiji_EarPink", (0.95, 0.62, 0.68), roughness=0.66)
    eye_w = gcw.gmat("Jiji_EyeWhite", (0.99, 0.99, 0.98), roughness=0.22)
    eye_p = gcw.gmat("Jiji_EyePupil", (0.06, 0.06, 0.09), roughness=0.14)
    ribbon = gcw.gmat("Jiji_RedBow", (0.86, 0.20, 0.24), roughness=0.54)
    bread = gcw.gmat("Jiji_Baguette", (0.86, 0.62, 0.28), roughness=0.72)
    brass = gcw.gmat("Jiji_Brass", (0.88, 0.70, 0.28), roughness=0.28, metallic=0.82)

    # Woven tapered wicker basket (inner cushion flush at Y_bl=0.0, extending into +Y_bl)
    basket_rings = []
    for rad_x, rad_y, z in [
        (0.145, 0.110, -0.21),
        (0.168, 0.128, -0.10),
        (0.190, 0.145, 0.04),
        (0.202, 0.155, 0.12),
    ]:
        basket_rings.append([Vector((math.cos(s * math.tau / 24.0) * rad_x, 0.155 + math.sin(s * math.tau / 24.0) * rad_y, z)) for s in range(24)])
    basket = gcw.build_loft_rings("JijiBasketBody", wicker, basket_rings, closed_caps=True)

    parts = [
        basket,
        # Contoured leather backplate pad flush at Y_bl=0.0
        gcw.add_prim("cube", "JijiBackPad", wicker_dk, loc=(0.0, 0.012, -0.04), scale=(0.22, 0.024, 0.24), bevel=0.010),
        # Braided dark wicker rim & horizontal weave bands
        gcw.add_prim("torus", "JijiRimTop", wicker_dk, loc=(0.0, 0.155, 0.125), scale=(1.0, 0.77, 1.0), major_radius=0.202, minor_radius=0.024, major_segments=24, minor_segments=10),
        gcw.add_prim("torus", "JijiBandMid", wicker_dk, loc=(0.0, 0.155, -0.04), scale=(1.0, 0.77, 1.0), major_radius=0.178, minor_radius=0.015, major_segments=24, minor_segments=8),
        # Soft draped cream picnic cloth tucked inside basket
        gcw.add_prim("sphere", "JijiClothCushion", cloth, loc=(0.0, 0.155, 0.115), scale=(0.182, 0.136, 0.055), segments=16, ring_count=10),
        # Warm golden bakery baguette sticking diagonally out of left side of basket!
        gcw.add_prim("sphere", "JijiBaguette", bread, loc=(-0.115, 0.160, 0.185), rot_deg=(8, -26, 10), scale=(0.052, 0.048, 0.145), segments=14, ring_count=10),
    ]
    gcw.add_shoulder_c_straps(parts, wicker_dk, brass, z_back=0.060, z_peak=0.145, z_front=0.115)

    # Adorable black Studio Ghibli kitten (Jiji!) peeking happily over the basket rim!
    kx, ky, kz = 0.045, 0.160, 0.215
    parts.extend([
        # Plump kitten torso tucked in basket + round kitten head + big tall pointy ears
        gcw.add_prim("sphere", "JijiBody", cat_blk, loc=(kx, ky, kz - 0.095), scale=(0.088, 0.082, 0.095), segments=16, ring_count=12),
        gcw.add_prim("sphere", "JijiHead", cat_blk, loc=(kx, ky, kz), scale=(0.092, 0.086, 0.084), segments=18, ring_count=14),
        # Cute little paws resting on the basket rim!
        gcw.add_prim("sphere", "JijiPawL", cat_blk, loc=(kx - 0.058, ky + 0.072, kz - 0.068), scale=(0.028, 0.032, 0.024), segments=10, ring_count=8),
        gcw.add_prim("sphere", "JijiPawR", cat_blk, loc=(kx + 0.058, ky + 0.072, kz - 0.068), scale=(0.028, 0.032, 0.024), segments=10, ring_count=8),
        # Crimson neck ribbon & bow!
        gcw.add_prim("torus", "JijiNeckRibbon", ribbon, loc=(kx, ky, kz - 0.070), major_radius=0.068, minor_radius=0.014, major_segments=18, minor_segments=8),
        gcw.add_prim("sphere", "JijiNeckBowL", ribbon, loc=(kx - 0.024, ky + 0.078, kz - 0.072), scale=(0.026, 0.016, 0.020), segments=10, ring_count=6),
        gcw.add_prim("sphere", "JijiNeckBowR", ribbon, loc=(kx + 0.024, ky + 0.078, kz - 0.072), scale=(0.026, 0.016, 0.020), segments=10, ring_count=6),
        # Curled black kitten tail rising playfully behind!
        ch.build_loft_tube("JijiTail", cat_blk, [
            Vector((kx + 0.06, ky + 0.06, kz - 0.12)),
            Vector((kx + 0.135, ky + 0.09, kz - 0.04)),
            Vector((kx + 0.150, ky + 0.07, kz + 0.07)),
            Vector((kx + 0.115, ky + 0.06, kz + 0.125)),
        ], [0.020, 0.018, 0.016, 0.014], n_seg=10),
    ])
    # Tall pointy kitten ears + big bright eyes facing backward (+Y so player sees Jiji's cute face from third-person camera!)
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("cone", f"JijiEar_{sgn}", cat_blk, loc=(kx + sgn * 0.056, ky, kz + 0.095), rot_deg=(0, sgn * 16, 0), radius1=0.036, radius2=0.006, depth=0.092, vertices=12))
        parts.append(gcw.add_prim("cone", f"JijiEarIn_{sgn}", ear_pink, loc=(kx + sgn * 0.056, ky + 0.012, kz + 0.090), rot_deg=(0, sgn * 16, 0), radius1=0.020, radius2=0.004, depth=0.065, vertices=10))
        # Expressive big round eyes visible on back (+Y) AND cute ears/silhouette from front
        ex = kx + sgn * 0.036
        ey = ky + 0.078
        ez = kz + 0.008
        parts.append(gcw.add_prim("sphere", f"JijiEyeW_{sgn}", eye_w, loc=(ex, ey, ez), scale=(0.024, 0.012, 0.028), segments=12, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"JijiEyeP_{sgn}", eye_p, loc=(ex, ey + 0.009, ez), scale=(0.012, 0.008, 0.016), segments=10, ring_count=6))
    parts.append(gcw.add_prim("sphere", "JijiNose", ear_pink, loc=(kx, ky + 0.086, kz - 0.014), radius=0.011, segments=10, ring_count=6))

    gcw.export_static_glb(parts, "acc_back_kiki_jiji_basket.glb", "AccKikiJijiBasket_AO", 512, 0.24, join_all=True)


def build_soot_lantern_pack():
    """2. acc_back_soot_lantern_pack.glb — Compact 1:1 (0.22W x 0.32H) belt-hook Soot-Sprite lantern pack (spine_01, Y_bl=0)."""
    gcw.clear_scene()
    wood = gcw.gmat("SootPack_Wood", (0.48, 0.30, 0.16), roughness=0.70)
    leather = gcw.gmat("SootPack_BeltLeather", (0.34, 0.19, 0.10), roughness=0.72)
    brass = gcw.gmat("SootPack_Brass", (0.88, 0.68, 0.26), roughness=0.28, metallic=0.82)
    glow = gcw.gmat("SootPack_LanternGlow", (1.0, 0.90, 0.56), roughness=0.20, emission_srgb=(1.0, 0.84, 0.42), emission_strength=2.6)
    soot = gcw.gmat("SootPack_SpriteFur", (0.10, 0.09, 0.12), roughness=0.82)
    white = gcw.gmat("SootPack_EyeWhite", (0.99, 0.99, 0.97), roughness=0.22)
    pupil = gcw.gmat("SootPack_EyePupil", (0.05, 0.05, 0.07), roughness=0.14)
    candy_p = gcw.gmat("SootPack_CandyPink", (1.0, 0.58, 0.74), roughness=0.34, emission_srgb=(1.0, 0.64, 0.78), emission_strength=0.9)
    candy_a = gcw.gmat("SootPack_CandyAqua", (0.44, 0.92, 0.98), roughness=0.34, emission_srgb=(0.46, 0.92, 1.0), emission_strength=0.9)

    parts = [
        # Wooden & leather belt-hook mount plate flush at Y_bl=0.0
        gcw.add_prim("cube", "SootBeltMountPlate", wood, loc=(0.0, 0.010, -0.01), scale=(0.140, 0.020, 0.185), bevel=0.006),
        gcw.build_loft_tube("SootBeltHook", leather, [(0.0, 0.008, 0.055), (0.0, -0.012, 0.032), (0.0, -0.012, -0.008), (0.0, 0.008, -0.024)], [0.016, 0.016, 0.016, 0.016], n_seg=8, aspect_y=0.45),
        gcw.add_prim("sphere", "SootBeltRivet", brass, loc=(0.0, -0.015, 0.012), radius=0.008, segments=8, ring_count=6),
        # Compact timber frame (W=0.22m, H=0.32m centered around Z_bl=0.0)
        gcw.add_prim("cyl", "SootFrameL", wood, loc=(-0.074, 0.036, -0.022), radius=0.013, depth=0.225, vertices=12),
        gcw.add_prim("cyl", "SootFrameR", wood, loc=(0.074, 0.036, -0.022), radius=0.013, depth=0.225, vertices=12),
        gcw.add_prim("cyl", "SootTopBar", wood, loc=(0.0, 0.036, 0.078), rot_deg=(0, 90, 0), radius=0.014, depth=0.195, vertices=12),
        gcw.add_prim("cyl", "SootBotBar", wood, loc=(0.0, 0.036, -0.122), rot_deg=(0, 90, 0), radius=0.013, depth=0.175, vertices=12),
        # Hanging brass hook & warm glowing paper tea-lantern
        gcw.add_prim("torus", "SootLanternHook", brass, loc=(0.0, 0.082, 0.062), rot_deg=(0, 90, 0), major_radius=0.022, minor_radius=0.006, major_segments=14, minor_segments=6),
        gcw.add_prim("cyl", "SootLanternTop", brass, loc=(0.0, 0.082, 0.024), radius=0.052, depth=0.016, vertices=16),
        gcw.add_prim("sphere", "SootLanternGlass", glow, loc=(0.0, 0.082, -0.032), scale=(0.050, 0.050, 0.060), segments=16, ring_count=12),
        gcw.add_prim("cyl", "SootLanternBot", brass, loc=(0.0, 0.082, -0.088), radius=0.048, depth=0.016, vertices=16),
        gcw.add_prim("torus", "SootLanternBand", brass, loc=(0.0, 0.082, -0.032), major_radius=0.052, minor_radius=0.007, major_segments=18, minor_segments=8),
    ]
    # Two playful Soot-Sprites perched cleanly atop the compact frame (X within +-0.11, Z_max~0.17)
    for sp_idx, (sx, sz, mc) in enumerate([(-0.068, 0.112, candy_p), (0.068, 0.112, candy_a)]):
        sy = 0.054
        rad = 0.038
        parts.append(gcw.add_prim("sphere", f"SootSpCore_{sp_idx}", soot, loc=(sx, sy, sz), radius=rad, segments=14, ring_count=10))
        for k in range(8):
            a = (k / 8.0) * math.tau
            parts.append(gcw.add_prim("sphere", f"SootSpFz_{sp_idx}_{k}", soot, loc=(sx + math.cos(a) * rad * 0.85, sy + math.sin(a) * rad * 0.85, sz + (0.012 if k % 2 == 0 else -0.012)), radius=rad * 0.34, segments=8, ring_count=6))
        for sgn in (-1.0, 1.0):
            parts.append(gcw.add_prim("sphere", f"SootSpEyeW_{sp_idx}_{sgn}", white, loc=(sx + sgn * 0.014, sy + 0.035, sz + 0.007), scale=(0.011, 0.006, 0.012), segments=10, ring_count=8))
            parts.append(gcw.add_prim("sphere", f"SootSpEyeP_{sp_idx}_{sgn}", pupil, loc=(sx + sgn * 0.014, sy + 0.039, sz + 0.007), scale=(0.005, 0.004, 0.006), segments=8, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"SootSpCandy_{sp_idx}", mc, loc=(sx, sy + 0.012, sz + 0.050), radius=0.018, segments=10, ring_count=8))

    gcw.export_static_glb(parts, "acc_back_soot_lantern_pack.glb", "AccSootLantern_AO", 512, 0.24, join_all=True)


def build_hero_cloud_beret():
    """3. acc_head_cloud_halo_beret.glb — Cozy cream Miyazaki artist beret with sky trim, gold star & tiny cloud puff!"""
    gcw.clear_scene()
    cream = gcw.gmat("CloudBeret_CreamWool", (0.98, 0.94, 0.84), roughness=0.78)
    sky = gcw.gmat("CloudBeret_SkyBand", (0.36, 0.68, 0.92), roughness=0.62)
    gold = gcw.gmat("CloudBeret_GoldStar", (0.96, 0.78, 0.26), roughness=0.26, metallic=0.84)
    cloud_w = gcw.gmat("CloudBeret_CloudPuff", (0.99, 0.99, 1.0), roughness=0.45, emission_srgb=(0.90, 0.96, 1.0), emission_strength=0.45)

    parts = [
        # Soft snug sky-cerulean beret headband (widened cleanly to clear crown hair)
        gcw.add_prim("torus", "HeroBeretBand", sky, loc=(0.0, 0.0, 0.018), rot_deg=(6, -12, 0), scale=(1.08, 0.98, 1.0), major_radius=0.165, minor_radius=0.025, major_segments=26, minor_segments=10),
        # Plump tilted painter's beret crown!
        gcw.add_prim("sphere", "HeroBeretCrown", cream, loc=(0.025, 0.008, 0.088), rot_deg=(6, -14, 0), scale=(0.248, 0.236, 0.098), segments=24, ring_count=14),
        # Cute little curved wool beret stem on top
        ch.build_loft_tube("HeroBeretStem", sky, [
            Vector((0.040, 0.008, 0.175)),
            Vector((0.055, 0.010, 0.215)),
            Vector((0.072, 0.012, 0.228)),
        ], [0.014, 0.011, 0.008], n_seg=8),
        # Golden star emblem pinned on front-left!
        gcw.add_prim("sphere", "HeroBeretStar", gold, loc=(-0.125, -0.178, 0.082), scale=(0.036, 0.018, 0.036), segments=10, ring_count=8),
        # Charming tiny floating cumulus cloud puff perched happily beside the beret!
        gcw.add_prim("sphere", "HeroCloudA", cloud_w, loc=(-0.155, -0.055, 0.205), radius=0.055, segments=14, ring_count=10),
        gcw.add_prim("sphere", "HeroCloudB", cloud_w, loc=(-0.112, -0.052, 0.222), radius=0.048, segments=14, ring_count=10),
        gcw.add_prim("sphere", "HeroCloudC", cloud_w, loc=(-0.195, -0.058, 0.194), radius=0.042, segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "acc_head_cloud_halo_beret.glb", "AccHeroCloudBeret_AO", 512, 0.22, join_all=True)


def build_chicken_soot_crown():
    """4. chicken_hat_soot_crown.glb — Trio of adorable fuzzy Soot-Sprites holding pastel star candies atop Royal Chicken!"""
    gcw.clear_scene()
    moss = gcw.gmat("ChickSoot_MossRing", (0.36, 0.66, 0.34), roughness=0.78)
    soot = gcw.gmat("ChickSoot_Fur", (0.10, 0.09, 0.12), roughness=0.84)
    white = gcw.gmat("ChickSoot_EyeW", (0.99, 0.99, 0.98), roughness=0.22)
    pupil = gcw.gmat("ChickSoot_EyeP", (0.05, 0.05, 0.08), roughness=0.14)
    c_pink = gcw.gmat("ChickSoot_PinkCandy", (1.0, 0.56, 0.74), roughness=0.32, emission_srgb=(1.0, 0.62, 0.78), emission_strength=0.95)
    c_gold = gcw.gmat("ChickSoot_GoldCandy", (1.0, 0.86, 0.30), roughness=0.30, emission_srgb=(1.0, 0.88, 0.36), emission_strength=0.95)
    c_mint = gcw.gmat("ChickSoot_MintCandy", (0.44, 0.94, 0.76), roughness=0.32, emission_srgb=(0.48, 0.96, 0.80), emission_strength=0.95)
    cz = 0.995

    parts = [
        # Cozy mossy woodland nest ring encircling chicken's crown
        gcw.add_prim("torus", "ChickSootMossBase", moss, loc=(0.0, 0.0, cz + 0.032), major_radius=0.235, minor_radius=0.044, major_segments=24, minor_segments=10),
    ]
    # Center leader Soot-Sprite + 2 smaller side Soot-Sprite buddies holding pastel Konpeito stars!
    _add_soot_sprite(parts, "ChickSootMid", (0.0, -0.025, cz + 0.165), 0.105, soot, white, pupil, c_gold, (0.0, -0.01, 0.135))
    _add_soot_sprite(parts, "ChickSootL", (-0.155, -0.045, cz + 0.110), 0.078, soot, white, pupil, c_pink, (-0.015, -0.01, 0.105))
    _add_soot_sprite(parts, "ChickSootR", (0.155, -0.045, cz + 0.110), 0.078, soot, white, pupil, c_mint, (0.015, -0.01, 0.105))

    gcw.export_static_glb(parts, "chicken_hat_soot_crown.glb", "ChickenHatSootCrown_AO", 512, 0.24, join_all=True)


def build_chicken_cloud_beret():
    """5. chicken_hat_cloud_beret.glb — Plump sky-cream miniature artist beret with maple leaf & cloud pom-pom for Royal Chicken!"""
    gcw.clear_scene()
    cream = gcw.gmat("ChickBeret_Cream", (0.98, 0.94, 0.85), roughness=0.76)
    sky = gcw.gmat("ChickBeret_Sky", (0.34, 0.68, 0.92), roughness=0.62)
    coral = gcw.gmat("ChickBeret_Maple", (0.92, 0.42, 0.26), roughness=0.58)
    cloud = gcw.gmat("ChickBeret_CloudPom", (1.0, 1.0, 1.0), roughness=0.45, emission_srgb=(0.92, 0.97, 1.0), emission_strength=0.4)
    cz = 0.990

    parts = [
        # Cozy sky-blue trim ring hugging the chicken's head cleanly
        gcw.add_prim("torus", "ChickCloudBand", sky, loc=(0.0, 0.0, cz + 0.032), rot_deg=(5, -10, 0), major_radius=0.248, minor_radius=0.036, major_segments=26, minor_segments=10),
        # Plump cream painter's beret dome (tall enough to tuck comb cleanly inside!)
        gcw.add_prim("sphere", "ChickCloudDome", cream, loc=(0.025, 0.005, cz + 0.145), rot_deg=(5, -12, 0), scale=(0.355, 0.340, 0.148), segments=24, ring_count=14),
        # Cute miniature cumulus cloud pom-pom on top!
        gcw.add_prim("sphere", "ChickPomA", cloud, loc=(0.042, 0.0, cz + 0.305), radius=0.056, segments=14, ring_count=10),
        gcw.add_prim("sphere", "ChickPomB", cloud, loc=(-0.012, -0.010, cz + 0.292), radius=0.044, segments=12, ring_count=8),
        gcw.add_prim("sphere", "ChickPomC", cloud, loc=(0.090, 0.006, cz + 0.290), radius=0.042, segments=12, ring_count=8),
        # Cheerful coral-gold autumn maple leaf pin on front!
        gcw.add_prim("sphere", "ChickMaplePin", coral, loc=(-0.155, -0.258, cz + 0.115), rot_deg=(-18, 22, 16), scale=(0.072, 0.024, 0.058), segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "chicken_hat_cloud_beret.glb", "ChickenHatCloudBeret_AO", 512, 0.24, join_all=True)


def main():
    build_kiki_jiji_basket()
    build_soot_lantern_pack()
    build_hero_cloud_beret()
    if "--accessories-only" not in sys.argv:
        build_chicken_soot_crown()
        build_chicken_cloud_beret()
    print("[ROUND35] Exported requested Studio Ghibli companion & cloud cosmetics cleanly!")


if __name__ == "__main__":
    main()
