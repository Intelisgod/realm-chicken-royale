"""
Round 37 Studio Ghibli Spirit Bathhouse & Onsen Pack (Blender 5.3.1 OptiX)
Builds & exports 5 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. acc_back_spirit_paper_wings.glb  — Haku Paper-Spirit Ribbon Pack (billowing aqua-white spirit ribbons & floating shikigami talismans)
  2. acc_head_bathhouse_mask.glb      — Kitsune-Spirit Festival Side Mask (jaunty painted porcelain fox mask on red braided cord with gold bell)
  3. chicken_hat_bathhouse_towel.glb  — Onsen Folded Towel & Sunny Yuzu Citrus (Spirited Away bathhouse duck spirit tribute!)
  4. chicken_hat_spirit_lantern.glb   — Mini Bathhouse Crimson Chochin Lantern Arch for Royal Chicken
  5. ghibli_spirit_bathhouse_arch.glb — Grand Walk-Through Spirit Bathhouse Crimson Lantern Arch landmark with flared tiled roof & glowing lanterns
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


def _add_chochin_lantern(parts, prefix, loc, scale_f, m_paper, m_cap, m_gold, m_tassel):
    """Build a ribbed warm glowing Japanese chochin paper lantern with brass caps and crimson tassel."""
    lx, ly, lz = loc
    s = scale_f
    # Hanging brass chain rod
    parts.append(gcw.add_prim("cyl", f"{prefix}_Chain", m_gold, loc=(lx, ly, lz + 0.42 * s), radius=0.024 * s, depth=0.38 * s, vertices=8))
    # Top & bottom lacquered caps with brass collar rings
    parts.append(gcw.add_prim("cyl", f"{prefix}_TopCap", m_cap, loc=(lx, ly, lz + 0.23 * s), radius=0.145 * s, depth=0.065 * s, vertices=16))
    parts.append(gcw.add_prim("cyl", f"{prefix}_BotCap", m_cap, loc=(lx, ly, lz - 0.23 * s), radius=0.135 * s, depth=0.065 * s, vertices=16))
    parts.append(gcw.add_prim("torus", f"{prefix}_TopRing", m_gold, loc=(lx, ly, lz + 0.20 * s), major_radius=0.150 * s, minor_radius=0.018 * s, major_segments=18, minor_segments=8))
    parts.append(gcw.add_prim("torus", f"{prefix}_BotRing", m_gold, loc=(lx, ly, lz - 0.20 * s), major_radius=0.140 * s, minor_radius=0.018 * s, major_segments=18, minor_segments=8))
    # Plump glowing paper body + decorative horizontal bamboo ribs
    parts.append(gcw.add_prim("sphere", f"{prefix}_Body", m_paper, loc=(lx, ly, lz), scale=(0.24 * s, 0.24 * s, 0.25 * s), segments=20, ring_count=12))
    for rz, rr in [(-0.11, 0.215), (0.0, 0.242), (0.11, 0.215)]:
        parts.append(gcw.add_prim("torus", f"{prefix}_Rib_{rz:.2f}", m_cap, loc=(lx, ly, lz + rz * s), major_radius=rr * s, minor_radius=0.011 * s, major_segments=20, minor_segments=6))
    # Crimson silk tassel swaying below
    parts.append(gcw.add_prim("cone", f"{prefix}_Tassel", m_tassel, loc=(lx, ly, lz - 0.37 * s), radius1=0.055 * s, radius2=0.016 * s, depth=0.22 * s, vertices=12))
    parts.append(gcw.add_prim("sphere", f"{prefix}_Bead", m_gold, loc=(lx, ly, lz - 0.27 * s), radius=0.032 * s, segments=10, ring_count=6))


def build_spirit_paper_wings():
    """1. acc_back_spirit_paper_wings.glb — Haku Paper-Spirit Ribbon Pack with floating shikigami talismans!"""
    gcw.clear_scene()
    jade = gcw.gmat("SpiritRib_Jade", (0.24, 0.78, 0.68), roughness=0.34, emission_srgb=(0.28, 0.88, 0.78), emission_strength=0.65)
    silk_w = gcw.gmat("SpiritRib_SilkCream", (0.97, 0.98, 0.96), roughness=0.48)
    silk_aqua = gcw.gmat("SpiritRib_AquaGlow", (0.48, 0.94, 0.92), roughness=0.32, emission_srgb=(0.45, 0.94, 0.92), emission_strength=0.85)
    paper = gcw.gmat("SpiritRib_Shikigami", (0.99, 0.97, 0.92), roughness=0.58, emission_srgb=(1.0, 0.98, 0.92), emission_strength=0.28)
    vermilion = gcw.gmat("SpiritRib_SealRed", (0.88, 0.22, 0.20), roughness=0.45)
    gold = gcw.gmat("SpiritRib_Gold", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.82)

    parts = [
        # Ornate jade-and-gold river spirit medallion flush at torso contact plane Y_bl=0.0 (+Y -> -Z in Godot)
        gcw.add_prim("cyl", "SpiritBroochBackPad", gold, loc=(0.0, 0.010, 0.0), rot_deg=(90, 0, 0), radius=0.092, depth=0.020, vertices=20),
        gcw.add_prim("torus", "SpiritBroochRing", gold, loc=(0.0, 0.022, 0.0), rot_deg=(90, 0, 0), major_radius=0.092, minor_radius=0.016, major_segments=22, minor_segments=10),
        gcw.add_prim("sphere", "SpiritBroochGem", jade, loc=(0.0, 0.032, 0.0), scale=(0.070, 0.026, 0.070), segments=16, ring_count=10),
        gcw.add_prim("sphere", "SpiritKnotL", vermilion, loc=(-0.092, 0.026, 0.0), radius=0.024, segments=10, ring_count=6),
        gcw.add_prim("sphere", "SpiritKnotR", vermilion, loc=(0.092, 0.026, 0.0), radius=0.024, segments=10, ring_count=6),
    ]

    # Pair of sweeping Haku celestial silk ribbons arcing gracefully outward & backward (Y_bl >= 0.04 clear of F braids!)
    for sgn in (-1.0, 1.0):
        tag = "L" if sgn < 0 else "R"
        parts.append(ch.build_loft_tube(f"SpiritUpperRibbon_{tag}", silk_w, [
            Vector((sgn * 0.08, 0.026, 0.01)),
            Vector((sgn * 0.24, 0.095, 0.16)),
            Vector((sgn * 0.42, 0.165, 0.23)),
            Vector((sgn * 0.54, 0.205, 0.11)),
            Vector((sgn * 0.48, 0.185, -0.07)),
            Vector((sgn * 0.36, 0.175, -0.21)),
        ], [0.028, 0.040, 0.044, 0.036, 0.024, 0.011], n_seg=10))
        # Inner glowing aqua spirit wind trail echoing the silk ribbon
        parts.append(ch.build_loft_tube(f"SpiritAquaTrail_{tag}", silk_aqua, [
            Vector((sgn * 0.07, 0.030, -0.02)),
            Vector((sgn * 0.20, 0.105, -0.08)),
            Vector((sgn * 0.34, 0.160, -0.19)),
            Vector((sgn * 0.30, 0.185, -0.34)),
        ], [0.020, 0.026, 0.022, 0.009], n_seg=8))

        # 4 Floating folded white Shikigami paper spirit birds/talismans per side!
        paper_spots = [
            (0.27, 0.12, 0.26, 14, -18),
            (0.45, 0.18, 0.30, -10, -28),
            (0.56, 0.21, 0.01, 18, -12),
            (0.35, 0.19, -0.24, -16, 14),
        ]
        for pi, (px, py, pz, rx, rz) in enumerate(paper_spots):
            # Crisp origami diamond paper spirit + vermilion seal stamp dot
            parts.append(gcw.add_prim("cube", f"Shikigami_{tag}_{pi}", paper, loc=(sgn * px, py, pz), rot_deg=(rx, sgn * 15, sgn * rz), scale=(0.074, 0.012, 0.100)))
            parts.append(gcw.add_prim("sphere", f"ShikiSeal_{tag}_{pi}", vermilion, loc=(sgn * px, py + 0.008, pz + 0.01), scale=(0.019, 0.008, 0.019), segments=10, ring_count=6))
            # Folded origami side wings on each paper spirit
            parts.append(gcw.add_prim("cube", f"ShikiWing_{tag}_{pi}", paper, loc=(sgn * px, py, pz + 0.015), rot_deg=(rx + 12, sgn * 15, sgn * (rz + 38)), scale=(0.110, 0.010, 0.038)))

    gcw.export_static_glb(parts, "acc_back_spirit_paper_wings.glb", "AccSpiritPaperWings_AO", 512, 0.24, join_all=True)


def build_hero_bathhouse_mask():
    """2. acc_head_bathhouse_mask.glb — Cute painted porcelain Kitsune-Spirit Festival Mask worn jauntily on side of head!"""
    gcw.clear_scene()
    porcelain = gcw.gmat("SpiritMask_Porcelain", (0.99, 0.96, 0.91), roughness=0.34)
    vermilion = gcw.gmat("SpiritMask_Vermilion", (0.86, 0.20, 0.18), roughness=0.46)
    ink = gcw.gmat("SpiritMask_Ink", (0.12, 0.11, 0.14), roughness=0.28)
    gold = gcw.gmat("SpiritMask_Gold", (0.96, 0.78, 0.26), roughness=0.26, metallic=0.84)
    cord = gcw.gmat("SpiritMask_RedCord", (0.82, 0.18, 0.20), roughness=0.62)

    parts = [
        # Braided crimson festival cord hugging the hero's upper crown cleanly on both F & M
        gcw.add_prim("torus", "MaskCordBand", cord, loc=(0.0, 0.0, -0.006), rot_deg=(4, -6, 0), scale=(1.0, 0.94, 1.0), major_radius=0.202, minor_radius=0.016, major_segments=28, minor_segments=10),
        # Golden bell & cute red tassel hanging neatly beside left temple!
        gcw.add_prim("sphere", "MaskSideBell", gold, loc=(-0.200, -0.032, -0.016), radius=0.024, segments=12, ring_count=8),
        gcw.add_prim("cone", "MaskSideTassel", vermilion, loc=(-0.204, -0.034, -0.076), radius1=0.020, radius2=0.007, depth=0.082, vertices=10),
    ]

    # Build cute Kitsune festival mask nestled jauntily on upper-right side temple resting against the cord!
    mx, my, mz = 0.148, -0.116, 0.068
    # Helper to place mask pieces cleanly in tilted frame
    def m_pt(lx, ly, lz):
        # Rotate around Z by +36 deg (so mask hugs front-right temple) and tilt back around X by -16 deg
        ang_z = math.radians(36.0)
        ang_x = math.radians(-16.0)
        y1 = ly * math.cos(ang_x) - lz * math.sin(ang_x)
        z1 = ly * math.sin(ang_x) + lz * math.cos(ang_x)
        x1 = lx
        x2 = x1 * math.cos(ang_z) - y1 * math.sin(ang_z)
        y2 = x1 * math.sin(ang_z) + y1 * math.cos(ang_z)
        return (mx + x2, my + y2, mz + z1)

    m_rot = (-16.0, 0.0, 36.0)
    parts.extend([
        # Sculpted porcelain oval fox face plate + cute tapered muzzle nose
        gcw.add_prim("sphere", "MaskFaceBase", porcelain, loc=m_pt(0.0, 0.0, 0.0), rot_deg=m_rot, scale=(0.098, 0.038, 0.104), segments=20, ring_count=14),
        gcw.add_prim("cone", "MaskMuzzle", porcelain, loc=m_pt(0.0, -0.038, -0.036), rot_deg=(74.0, 0.0, 36.0), radius1=0.036, radius2=0.010, depth=0.058, vertices=14),
        gcw.add_prim("sphere", "MaskNoseTip", ink, loc=m_pt(0.0, -0.066, -0.048), radius=0.011, segments=10, ring_count=6),
        # Pointed porcelain fox ears with painted vermilion inner triangles!
        gcw.add_prim("cone", "MaskEarL", porcelain, loc=m_pt(-0.062, 0.004, 0.102), rot_deg=(-16.0, -18.0, 36.0), radius1=0.036, radius2=0.005, depth=0.086, vertices=12),
        gcw.add_prim("cone", "MaskEarR", porcelain, loc=m_pt(0.062, 0.004, 0.102), rot_deg=(-16.0, 18.0, 36.0), radius1=0.036, radius2=0.005, depth=0.086, vertices=12),
        gcw.add_prim("cone", "MaskEarInL", vermilion, loc=m_pt(-0.062, -0.014, 0.098), rot_deg=(-16.0, -18.0, 36.0), radius1=0.020, radius2=0.004, depth=0.058, vertices=10),
        gcw.add_prim("cone", "MaskEarInR", vermilion, loc=m_pt(0.062, -0.014, 0.098), rot_deg=(-16.0, 18.0, 36.0), radius1=0.020, radius2=0.004, depth=0.058, vertices=10),
        # Painted vermilion forehead jewel diamond + joyful smiling fox eyes & rosy cheek dashes!
        gcw.add_prim("sphere", "MaskForeheadMark", vermilion, loc=m_pt(0.0, -0.036, 0.048), rot_deg=m_rot, scale=(0.019, 0.010, 0.024), segments=10, ring_count=6),
        gcw.add_prim("sphere", "MaskForeheadGold", gold, loc=m_pt(0.0, -0.042, 0.048), radius=0.010, segments=10, ring_count=6),
        gcw.add_prim("sphere", "MaskEyeL", ink, loc=m_pt(-0.038, -0.036, 0.010), rot_deg=(-16.0, 14.0, 36.0), scale=(0.022, 0.010, 0.010), segments=10, ring_count=6),
        gcw.add_prim("sphere", "MaskEyeR", ink, loc=m_pt(0.038, -0.036, 0.010), rot_deg=(-16.0, -14.0, 36.0), scale=(0.022, 0.010, 0.010), segments=10, ring_count=6),
        gcw.add_prim("sphere", "MaskCheekL", vermilion, loc=m_pt(-0.056, -0.031, -0.018), rot_deg=m_rot, scale=(0.022, 0.010, 0.011), segments=10, ring_count=6),
        gcw.add_prim("sphere", "MaskCheekR", vermilion, loc=m_pt(0.056, -0.031, -0.018), rot_deg=m_rot, scale=(0.022, 0.010, 0.011), segments=10, ring_count=6),
    ])

    gcw.export_static_glb(parts, "acc_head_bathhouse_mask.glb", "AccHeroBathhouseMask_AO", 512, 0.22, join_all=True)


def build_chicken_bathhouse_towel():
    """3. chicken_hat_bathhouse_towel.glb — Iconic Spirited Away Onsen Folded Towel & Sunny Golden Yuzu Citrus for Royal Chicken!"""
    gcw.clear_scene()
    towel = gcw.gmat("Onsen_CreamTowel", (0.98, 0.95, 0.87), roughness=0.84)
    towel_fold = gcw.gmat("Onsen_WarmFold", (0.93, 0.88, 0.78), roughness=0.86)
    stripe = gcw.gmat("Onsen_TealStripe", (0.22, 0.56, 0.62), roughness=0.76)
    yuzu = gcw.gmat("Onsen_YuzuFruit", (0.98, 0.72, 0.14), roughness=0.38)
    leaf = gcw.gmat("Onsen_YuzuLeaf", (0.24, 0.68, 0.28), roughness=0.58)
    stem = gcw.gmat("Onsen_Stem", (0.36, 0.24, 0.14), roughness=0.74)
    cz = 0.985

    parts = [
        # Thick plush folded cream bathhouse onsen towel resting squarely & snugly atop the chicken's head (tucks comb inside!)
        gcw.add_prim("sphere", "OnsenTowelBase", towel, loc=(0.0, 0.0, cz + 0.095), scale=(0.315, 0.275, 0.088), segments=22, ring_count=12),
        gcw.add_prim("sphere", "OnsenTowelUpperFold", towel_fold, loc=(0.0, -0.01, cz + 0.165), scale=(0.285, 0.245, 0.066), segments=22, ring_count=12),
        # Soft corner cloth drapes tucking warmly over sides
        gcw.add_prim("sphere", "OnsenDrapeL", towel, loc=(-0.255, 0.0, cz + 0.055), rot_deg=(0, 32, 0), scale=(0.082, 0.185, 0.052), segments=14, ring_count=8),
        gcw.add_prim("sphere", "OnsenDrapeR", towel, loc=(0.255, 0.0, cz + 0.055), rot_deg=(0, -32, 0), scale=(0.082, 0.185, 0.052), segments=14, ring_count=8),
        # Classic Japanese onsen embroidered teal stripes across front/back towel folds
        gcw.add_prim("cube", "OnsenStripeF", stripe, loc=(0.0, -0.220, cz + 0.165), scale=(0.32, 0.036, 0.030)),
        gcw.add_prim("cube", "OnsenStripeB", stripe, loc=(0.0, 0.205, cz + 0.165), scale=(0.32, 0.036, 0.030)),
        # Glossy plump sunny-gold Yuzu citrus fruit perched happily atop the folded towel!
        gcw.add_prim("sphere", "OnsenYuzuBody", yuzu, loc=(0.045, -0.020, cz + 0.295), scale=(0.105, 0.105, 0.095), segments=20, ring_count=14),
        gcw.add_prim("cyl", "OnsenYuzuStem", stem, loc=(0.045, -0.020, cz + 0.398), rot_deg=(0, 12, 0), radius=0.011, depth=0.045, vertices=8),
        # Two crisp emerald citrus leaves sprouting cheerfully from the Yuzu!
        gcw.add_prim("sphere", "OnsenYuzuLeafL", leaf, loc=(-0.018, -0.024, cz + 0.398), rot_deg=(12, -26, 18), scale=(0.068, 0.032, 0.014), segments=12, ring_count=8),
        gcw.add_prim("sphere", "OnsenYuzuLeafR", leaf, loc=(0.102, -0.015, cz + 0.392), rot_deg=(-8, 22, -24), scale=(0.056, 0.028, 0.013), segments=12, ring_count=8),
        # Cute little second mini rubber-yuzu bud tucked beside it!
        gcw.add_prim("sphere", "OnsenMiniYuzu", yuzu, loc=(-0.105, -0.045, cz + 0.255), scale=(0.062, 0.062, 0.056), segments=16, ring_count=10),
    ]
    gcw.export_static_glb(parts, "chicken_hat_bathhouse_towel.glb", "ChickenHatOnsenTowel_AO", 512, 0.24, join_all=True)


def build_chicken_spirit_lantern():
    """4. chicken_hat_spirit_lantern.glb — Miniature Bathhouse Crimson Lantern Arch Crown for Royal Chicken!"""
    gcw.clear_scene()
    vermilion = gcw.gmat("ChickLant_Vermilion", (0.84, 0.20, 0.16), roughness=0.52)
    cap_dk = gcw.gmat("ChickLant_CapDark", (0.16, 0.13, 0.12), roughness=0.44)
    gold = gcw.gmat("ChickLant_Gold", (0.95, 0.76, 0.26), roughness=0.26, metallic=0.84)
    paper = gcw.gmat("ChickLant_GlowPaper", (1.0, 0.74, 0.36), roughness=0.24, emission_srgb=(1.0, 0.68, 0.28), emission_strength=2.2)
    cushion = gcw.gmat("ChickLant_SilkCap", (0.20, 0.44, 0.42), roughness=0.68)
    tassel = gcw.gmat("ChickLant_Tassel", (0.88, 0.18, 0.18), roughness=0.58)
    cz = 0.990

    parts = [
        # Snug jade-silk base cushion dome tucking comb cleanly inside + gold trim ring
        gcw.add_prim("sphere", "ChickLantBaseCap", cushion, loc=(0.0, 0.0, cz + 0.095), scale=(0.285, 0.275, 0.135), segments=22, ring_count=12),
        gcw.add_prim("torus", "ChickLantGoldRim", gold, loc=(0.0, 0.0, cz + 0.032), major_radius=0.258, minor_radius=0.026, major_segments=26, minor_segments=10),
        # Cute miniature vermilion torii-style crossbeam rising cleanly above the dome!
        gcw.add_prim("cyl", "ChickToriiPostL", vermilion, loc=(-0.155, 0.0, cz + 0.225), radius=0.026, depth=0.26, vertices=12),
        gcw.add_prim("cyl", "ChickToriiPostR", vermilion, loc=(0.155, 0.0, cz + 0.225), radius=0.026, depth=0.26, vertices=12),
        gcw.add_prim("cube", "ChickToriiLower", vermilion, loc=(0.0, 0.0, cz + 0.285), scale=(0.40, 0.044, 0.038)),
        gcw.add_prim("cube", "ChickToriiTop", vermilion, loc=(0.0, 0.0, cz + 0.355), scale=(0.48, 0.068, 0.048)),
        gcw.add_prim("cube", "ChickToriiCap", cap_dk, loc=(0.0, 0.0, cz + 0.386), scale=(0.51, 0.078, 0.024)),
        # Upturned brass roof tips + central golden bathhouse emblem
        gcw.add_prim("sphere", "ChickToriiTipL", gold, loc=(-0.255, 0.0, cz + 0.392), radius=0.024, segments=10, ring_count=6),
        gcw.add_prim("sphere", "ChickToriiTipR", gold, loc=(0.255, 0.0, cz + 0.392), radius=0.024, segments=10, ring_count=6),
        gcw.add_prim("cube", "ChickToriiPlaque", gold, loc=(0.0, -0.026, cz + 0.320), scale=(0.088, 0.026, 0.075)),
    ]
    # Twin glowing miniature crimson-gold chochin lanterns hanging merrily from left & right ends!
    _add_chochin_lantern(parts, "ChickMiniLantL", (-0.235, -0.02, cz + 0.215), 0.34, paper, cap_dk, gold, tassel)
    _add_chochin_lantern(parts, "ChickMiniLantR", (0.235, -0.02, cz + 0.215), 0.34, paper, cap_dk, gold, tassel)

    gcw.export_static_glb(parts, "chicken_hat_spirit_lantern.glb", "ChickenHatSpiritLantern_AO", 512, 0.24, join_all=True)


def build_ghibli_spirit_bathhouse_arch():
    """5. ghibli_spirit_bathhouse_arch.glb — Grand Walk-Through Spirit Bathhouse Crimson Lantern Arch Landmark!"""
    gcw.clear_scene()
    vermilion = gcw.gmat("BathArch_Vermilion", (0.82, 0.20, 0.16), roughness=0.52)
    timber_dk = gcw.gmat("BathArch_DarkTimber", (0.24, 0.14, 0.10), roughness=0.68)
    roof_jade = gcw.gmat("BathArch_JadeTile", (0.20, 0.44, 0.40), roughness=0.58)
    stone = gcw.gmat("BathArch_MossStone", (0.52, 0.54, 0.48), roughness=0.86)
    moss = gcw.gmat("BathArch_SoftMoss", (0.34, 0.56, 0.30), roughness=0.82)
    gold = gcw.gmat("BathArch_BrassGold", (0.94, 0.74, 0.24), roughness=0.28, metallic=0.82)
    plaque_bg = gcw.gmat("BathArch_PlaqueWood", (0.16, 0.11, 0.09), roughness=0.55)
    paper_glow = gcw.gmat("BathArch_LanternGlow", (1.0, 0.76, 0.38), roughness=0.20, emission_srgb=(1.0, 0.70, 0.30), emission_strength=2.6)
    tassel = gcw.gmat("BathArch_RedTassel", (0.86, 0.18, 0.18), roughness=0.58)

    parts = []
    # Grand walk-through opening: 4.5m clear width between pillars, 3.9m clear height (mounted knights gallop cleanly underneath!)
    for sgn in (-1.0, 1.0):
        tag = "L" if sgn < 0 else "R"
        px = sgn * 2.55
        # Solid stepped carved stone plinth with cozy moss cushion & dark iron base collar
        parts.extend([
            gcw.add_prim("cube", f"BathPlinthBot_{tag}", stone, loc=(px, 0.0, 0.34), scale=(1.38, 1.38, 0.68)),
            gcw.add_prim("cyl", f"BathPlinthTop_{tag}", stone, loc=(px, 0.0, 0.78), radius=0.54, depth=0.30, vertices=16),
            gcw.add_prim("torus", f"BathMossBase_{tag}", moss, loc=(px, 0.0, 0.68), major_radius=0.56, minor_radius=0.07, major_segments=18, minor_segments=8),
            # Tall stout vermilion lacquered main column + brass bands + timber buttress braces
            gcw.add_prim("cyl", f"BathPillar_{tag}", vermilion, loc=(px, 0.0, 2.75), radius=0.33, depth=3.85, vertices=20),
            gcw.add_prim("torus", f"BathCollarLo_{tag}", gold, loc=(px, 0.0, 1.02), major_radius=0.35, minor_radius=0.045, major_segments=20, minor_segments=8),
            gcw.add_prim("torus", f"BathCollarHi_{tag}", gold, loc=(px, 0.0, 3.82), major_radius=0.35, minor_radius=0.045, major_segments=20, minor_segments=8),
            # Front & back angled wooden stability struts (traditional bathhouse gateway silhouette!)
            gcw.add_prim("cyl", f"BathStrutF_{tag}", timber_dk, loc=(px, -0.78, 1.42), rot_deg=(24, 0, 0), radius=0.14, depth=2.35, vertices=12),
            gcw.add_prim("cyl", f"BathStrutB_{tag}", timber_dk, loc=(px, 0.78, 1.42), rot_deg=(-24, 0, 0), radius=0.14, depth=2.35, vertices=12),
            gcw.add_prim("cube", f"BathStrutFootF_{tag}", stone, loc=(px, -1.16, 0.26), scale=(0.56, 0.56, 0.52)),
            gcw.add_prim("cube", f"BathStrutFootB_{tag}", stone, loc=(px, 1.16, 0.26), scale=(0.56, 0.56, 0.52)),
            # Curved timber lantern cantilever arm extending outward
            gcw.add_prim("cube", f"BathLantArm_{tag}", timber_dk, loc=(sgn * 3.18, 0.0, 4.18), scale=(1.12, 0.18, 0.18)),
            # Flanking traditional stone Toro garden lantern pedestals beside the gateway!
            gcw.add_prim("cube", f"ToroBase_{tag}", stone, loc=(sgn * 4.25, -0.95, 0.24), scale=(0.92, 0.92, 0.48)),
            gcw.add_prim("cyl", f"ToroPost_{tag}", stone, loc=(sgn * 4.25, -0.95, 0.86), radius=0.22, depth=0.88, vertices=12),
            gcw.add_prim("cube", f"ToroBox_{tag}", paper_glow, loc=(sgn * 4.25, -0.95, 1.46), scale=(0.46, 0.46, 0.44)),
            gcw.add_prim("cube", f"ToroFrameA_{tag}", stone, loc=(sgn * 4.25, -0.95, 1.24), scale=(0.68, 0.68, 0.12)),
            gcw.add_prim("cone", f"ToroRoof_{tag}", roof_jade, loc=(sgn * 4.25, -0.95, 1.90), radius1=0.64, radius2=0.08, depth=0.46, vertices=4),
            gcw.add_prim("sphere", f"ToroFinial_{tag}", gold, loc=(sgn * 4.25, -0.95, 2.18), radius=0.10, segments=10, ring_count=6),
        ])

    # Double vermilion crossbeams spanning the gateway + central ornate Bathhouse Sign Plaque (visible on BOTH front & back!)
    parts.extend([
        gcw.add_prim("cube", "BathLowerBeam", vermilion, loc=(0.0, 0.0, 4.02), scale=(6.90, 0.36, 0.34)),
        gcw.add_prim("cube", "BathUpperBeam", vermilion, loc=(0.0, 0.0, 4.74), scale=(7.40, 0.56, 0.42)),
        gcw.add_prim("cube", "BathBraceMid", timber_dk, loc=(0.0, 0.0, 4.38), scale=(0.36, 0.38, 0.52)),
        # Ornate gilded bathhouse sign plaque centered cleanly between beams
        gcw.add_prim("cube", "BathPlaqueFrame", gold, loc=(0.0, 0.0, 4.36), scale=(1.18, 0.46, 0.94)),
        gcw.add_prim("cube", "BathPlaqueFace", plaque_bg, loc=(0.0, 0.0, 4.36), scale=(0.96, 0.52, 0.76)),
        # Glowing golden crest ring + pearl embossed on BOTH front (-Y) and back (+Y) of plaque!
        gcw.add_prim("torus", "BathCrestRingF", gold, loc=(0.0, -0.28, 4.36), rot_deg=(90, 0, 0), major_radius=0.22, minor_radius=0.042, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "BathCrestDotF", paper_glow, loc=(0.0, -0.29, 4.36), radius=0.095, segments=12, ring_count=8),
        gcw.add_prim("torus", "BathCrestRingB", gold, loc=(0.0, 0.28, 4.36), rot_deg=(90, 0, 0), major_radius=0.22, minor_radius=0.042, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "BathCrestDotB", paper_glow, loc=(0.0, 0.29, 4.36), radius=0.095, segments=12, ring_count=8),
    ])

    # Sweeping curved Ghibli jade-tiled pavilion roof with solid sealed gables & golden ridge ornaments!
    ridge_z = 6.25
    eave_z = 4.92
    half_x = 4.15
    half_y = 1.48
    # Lofted flared Ghibli curved roof along X axis so roof slopes gracefully toward front (-Y) & back (+Y) with upturned ends!
    xs = [-half_x, -half_x * 0.72, -half_x * 0.35, 0.0, half_x * 0.35, half_x * 0.72, half_x]
    roof_rings = []
    for x in xs:
        u = abs(x) / half_x
        flare_z = 0.34 * (u ** 2.4)  # Iconic Studio Ghibli upturned temple roof eaves!
        # Closed roof cross-section polygon in YZ plane
        ring = [
            Vector((x, 0.0, ridge_z + flare_z)),
            Vector((x, -half_y * 0.55, (ridge_z + eave_z) * 0.5 - 0.08 + flare_z * 0.75)),
            Vector((x, -half_y, eave_z + flare_z * 0.65)),
            Vector((x, -half_y, eave_z - 0.16 + flare_z * 0.65)),
            Vector((x, 0.0, eave_z - 0.04 + flare_z * 0.30)),
            Vector((x, half_y, eave_z - 0.16 + flare_z * 0.65)),
            Vector((x, half_y, eave_z + flare_z * 0.65)),
            Vector((x, half_y * 0.55, (ridge_z + eave_z) * 0.5 - 0.08 + flare_z * 0.75)),
        ]
        roof_rings.append(ring)
    parts.append(gcw.build_loft_rings("BathhouseCurvedRoof", roof_jade, roof_rings, closed_caps=True))

    # Golden ornamental roof ridge beam & twin Spirited Away dolphin-gold end finials!
    parts.append(gcw.add_prim("cyl", "BathRidgeBeam", gold, loc=(0.0, 0.0, ridge_z + 0.16), rot_deg=(0, 90, 0), radius=0.14, depth=half_x * 1.95, vertices=14))
    for sgn in (-1.0, 1.0):
        tag = "L" if sgn < 0 else "R"
        parts.append(gcw.add_prim("sphere", f"BathFinialBall_{tag}", gold, loc=(sgn * (half_x + 0.06), 0.0, ridge_z + 0.52), radius=0.22, segments=14, ring_count=10))
        parts.append(gcw.add_prim("cone", f"BathFinialSpire_{tag}", gold, loc=(sgn * (half_x + 0.14), 0.0, ridge_z + 0.84), rot_deg=(0, sgn * 18, 0), radius1=0.14, radius2=0.025, depth=0.52, vertices=12))
    # Central golden roof pagoda jewel ornament
    parts.append(gcw.add_prim("sphere", "BathCenterJewel", gold, loc=(0.0, 0.0, ridge_z + 0.44), radius=0.24, segments=16, ring_count=12))
    parts.append(gcw.add_prim("cone", "BathCenterSpire", gold, loc=(0.0, 0.0, ridge_z + 0.82), radius1=0.12, radius2=0.02, depth=0.56, vertices=12))

    # Two grand warm glowing Crimson-Gold Chochin Paper Lanterns hanging outside the main pillars!
    _add_chochin_lantern(parts, "BathGrandLantL", (-3.55, 0.0, 3.22), 1.48, paper_glow, timber_dk, gold, tassel)
    _add_chochin_lantern(parts, "BathGrandLantR", (3.55, 0.0, 3.22), 1.48, paper_glow, timber_dk, gold, tassel)

    gcw.export_static_glb(parts, "ghibli_spirit_bathhouse_arch.glb", "GhibliSpiritBathhouseArch_AO", 1024, 0.65, join_all=True)


def main():
    if "--acc-only" in sys.argv:
        build_spirit_paper_wings()
        build_hero_bathhouse_mask()
        print("[ROUND37] Re-exported Round 37 hero accessories cleanly!")
        return
    build_spirit_paper_wings()
    build_hero_bathhouse_mask()
    build_chicken_bathhouse_towel()
    build_chicken_spirit_lantern()
    build_ghibli_spirit_bathhouse_arch()
    print("[ROUND37] Exported all 5 Spirit Bathhouse & Onsen Studio Ghibli models cleanly!")


if __name__ == "__main__":
    main()
