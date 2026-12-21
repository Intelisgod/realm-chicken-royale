"""
Round 39 Studio Ghibli Laputa, Catbus Stop, Forest Spirit Stag & Ponyo/Acorn Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. ghibli_catbus_meadow_stop.glb      — Totoro-inspired rustic woodland bus stop shelter with mossy roof, bench, lantern & cat-paw signboard
  2. ghibli_laputa_guardian_shrine.glb — Ancient mossy Laputa stone dais, 3 cyan-rune obelisks, golden astrolabe ring & levitating Volucite crystal
  3. boss_forest_deer_spirit.glb       — Celestial Forest Spirit Stag World Boss #2 (separate BossStagBody, BossCore, BossCrownRing, BossArmL, BossArmR)
  4. acc_back_laputa_crystal_wings.glb — Brass clockwork spine & 6 sweeping glowing cyan Volucite crystal wing feathers per side
  5. acc_head_sky_captain_cap.glb      — Cozy cream-and-navy Miyazaki airship captain peaked cap with gold wings badge & crimson bow
  6. chicken_hat_ponyo_bubble.glb      — Seafoam wave ring & glowing aqua water bubble cradling adorable smiling red Ponyo goldfish!
  7. chicken_hat_acorn_beret.glb       — 30th Chicken Hat Milestone! Plump knitted walnut acorn cap with crosshatch brim & twin green oak leaves
  8. ghibli_floating_sky_lantern.glb   — Warm glowing octagonal honey-cream paper sky-lantern with bamboo ribs, brass burner & crimson streamers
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


def _add_octa_crystal(parts, prefix, mat, center, rx, ry, rz):
    """Build a crisp 8-sided Laputa Volucite sky crystal diamond."""
    cx, cy, cz = center
    parts.append(gcw.add_prim("cone", f"{prefix}_Top", mat, loc=(cx, cy, cz + rz * 0.5), radius1=rx, radius2=0.01, depth=rz, vertices=6))
    parts.append(gcw.add_prim("cone", f"{prefix}_Bot", mat, loc=(cx, cy, cz - rz * 0.5), rot_deg=(180, 0, 0), radius1=rx, radius2=0.01, depth=rz, vertices=6))


def _add_catbus_paw_badge(parts, prefix, loc, radius, mat_pad):
    """Build an adorable cat-paw emblem with main pad & 4 toe beans."""
    cx, cy, cz = loc
    parts.append(gcw.add_prim("sphere", f"{prefix}_Main", mat_pad, loc=(cx, cy, cz - radius * 0.16), scale=(radius * 0.62, radius * 0.25, radius * 0.52), segments=12, ring_count=8))
    for i, ang_d in enumerate((-52, -18, 18, 52)):
        a = math.radians(ang_d)
        tx = cx + math.sin(a) * radius * 0.72
        tz = cz + math.cos(a) * radius * 0.56
        parts.append(gcw.add_prim("sphere", f"{prefix}_Toe_{i}", mat_pad, loc=(tx, cy, tz), scale=(radius * 0.20, radius * 0.18, radius * 0.25), segments=10, ring_count=6))


def build_catbus_meadow_stop():
    """1. ghibli_catbus_meadow_stop.glb — Cozy woodland Catbus bus stop shelter, wooden bench, lantern & cat-paw signboard."""
    gcw.clear_scene()
    stone = gcw.gmat("CatStop_Cobble", (0.56, 0.54, 0.49), roughness=0.88)
    timber = gcw.gmat("CatStop_Timber", (0.42, 0.26, 0.15), roughness=0.76)
    timber_dk = gcw.gmat("CatStop_TimberDk", (0.28, 0.17, 0.10), roughness=0.80)
    roof = gcw.gmat("CatStop_RusticRoof", (0.76, 0.34, 0.22), roughness=0.68)
    moss = gcw.gmat("CatStop_Moss", (0.34, 0.62, 0.30), roughness=0.82)
    enamel_w = gcw.gmat("CatStop_SignCream", (0.98, 0.94, 0.84), roughness=0.44)
    vermilion = gcw.gmat("CatStop_SignRed", (0.86, 0.22, 0.20), roughness=0.52)
    gold = gcw.gmat("CatStop_GoldPaw", (0.96, 0.76, 0.24), roughness=0.30, metallic=0.80)
    lantern_glow = gcw.gmat("CatStop_LanternGlow", (1.0, 0.84, 0.42), roughness=0.18, emission_srgb=(1.0, 0.78, 0.34), emission_strength=2.4)
    crock = gcw.gmat("CatStop_UmbCrock", (0.32, 0.48, 0.62), roughness=0.54)
    umb_red = gcw.gmat("CatStop_Umbrella", (0.82, 0.24, 0.28), roughness=0.62)

    parts = [
        # Grounded cobblestone platform + cozy mossy trim
        gcw.add_prim("cube", "StopBase", stone, loc=(0.0, 0.0, 0.18), scale=(4.6, 2.7, 0.36)),
        # 4 rustic timber pillars & warm horizontal back wainscot rail
        gcw.add_prim("cyl", "StopPostFL", timber, loc=(-1.75, -0.78, 1.58), radius=0.12, depth=2.55, vertices=12),
        gcw.add_prim("cyl", "StopPostFR", timber, loc=(1.75, -0.78, 1.58), radius=0.12, depth=2.55, vertices=12),
        gcw.add_prim("cyl", "StopPostBL", timber, loc=(-1.75, 0.78, 1.58), radius=0.13, depth=2.65, vertices=12),
        gcw.add_prim("cyl", "StopPostBR", timber, loc=(1.75, 0.78, 1.58), radius=0.13, depth=2.65, vertices=12),
        gcw.add_prim("cube", "StopBackWall", timber_dk, loc=(0.0, 0.82, 1.15), scale=(3.60, 0.14, 1.65)),
        # Cozy rustic slatted wooden waiting bench facing forward (-Y)
        gcw.add_prim("cube", "StopBenchSeat", timber, loc=(-0.15, 0.35, 0.66), scale=(2.55, 0.62, 0.12)),
        gcw.add_prim("cube", "StopBenchBack", timber, loc=(-0.15, 0.64, 1.06), rot_deg=(-8, 0, 0), scale=(2.55, 0.10, 0.56)),
        gcw.add_prim("cube", "StopBenchLegL", timber_dk, loc=(-1.15, 0.35, 0.44), scale=(0.16, 0.52, 0.38)),
        gcw.add_prim("cube", "StopBenchLegR", timber_dk, loc=(0.85, 0.35, 0.44), scale=(0.16, 0.52, 0.38)),
        # Ceramic umbrella jar + crimson folded umbrella beside bench!
        gcw.add_prim("cyl", "StopUmbCrock", crock, loc=(1.42, 0.28, 0.62), radius=0.20, depth=0.56, vertices=16),
        gcw.add_prim("cyl", "StopUmbCanopy", umb_red, loc=(1.38, 0.26, 0.92), rot_deg=(8, 12, 0), radius=0.075, depth=0.58, vertices=10),
        gcw.add_prim("cyl", "StopUmbHandle", timber, loc=(1.32, 0.24, 1.24), rot_deg=(8, 12, 0), radius=0.018, depth=0.22, vertices=8),
        # Warm glowing kerosene lantern hanging under front eave!
        gcw.add_prim("cyl", "StopLantChain", timber_dk, loc=(-1.35, -0.78, 2.55), radius=0.018, depth=0.36, vertices=8),
        gcw.add_prim("cyl", "StopLantCap", timber_dk, loc=(-1.35, -0.78, 2.38), radius=0.14, depth=0.06, vertices=14),
        gcw.add_prim("sphere", "StopLantGlass", lantern_glow, loc=(-1.35, -0.78, 2.22), scale=(0.14, 0.14, 0.16), segments=14, ring_count=10),
        gcw.add_prim("cyl", "StopLantBase", timber_dk, loc=(-1.35, -0.78, 2.06), radius=0.13, depth=0.05, vertices=14),
        # Iconic enameled round Totoro/Catbus bus-stop sign standing proudly beside the shelter!
        gcw.add_prim("cyl", "StopSignFoot", stone, loc=(2.58, -0.45, 0.32), radius=0.38, depth=0.32, vertices=16),
        gcw.add_prim("cyl", "StopSignPole", timber_dk, loc=(2.58, -0.45, 1.55), radius=0.065, depth=2.35, vertices=12),
        gcw.add_prim("cyl", "StopSignRim", vermilion, loc=(2.58, -0.45, 2.65), rot_deg=(90, 0, 0), radius=0.46, depth=0.09, vertices=24),
        gcw.add_prim("cyl", "StopSignFace", enamel_w, loc=(2.58, -0.45, 2.65), rot_deg=(90, 0, 0), radius=0.38, depth=0.11, vertices=24),
        gcw.add_prim("cube", "StopSignBar", vermilion, loc=(2.58, -0.45, 2.65), scale=(0.74, 0.13, 0.12)),
    ]
    _add_catbus_paw_badge(parts, "StopSignPawF", (2.58, -0.525, 2.84), 0.16, gold)
    _add_catbus_paw_badge(parts, "StopSignPawB", (2.58, -0.375, 2.84), 0.16, gold)

    # Sealed flared Ghibli cottage gable roof along X with cozy mossy patches!
    rx, ry = 2.25, 1.35
    eave_z, ridge_z = 2.82, 3.88
    roof_rings = []
    for x in (-rx, -rx * 0.6, 0.0, rx * 0.6, rx):
        u = abs(x) / rx
        fl = 0.16 * (u ** 2.2)
        roof_rings.append([
            Vector((x, 0.0, ridge_z + fl)),
            Vector((x, -ry, eave_z + fl * 0.6)),
            Vector((x, -ry, eave_z - 0.14 + fl * 0.6)),
            Vector((x, 0.0, eave_z - 0.04)),
            Vector((x, ry, eave_z - 0.14 + fl * 0.6)),
            Vector((x, ry, eave_z + fl * 0.6)),
        ])
    parts.append(gcw.build_loft_rings("CatStopRoof", roof, roof_rings, closed_caps=True))
    parts.extend([
        gcw.add_prim("cyl", "CatStopRidgeBeam", timber_dk, loc=(0.0, 0.0, ridge_z + 0.12), rot_deg=(0, 90, 0), radius=0.10, depth=rx * 1.96, vertices=12),
        gcw.add_prim("sphere", "CatStopMossA", moss, loc=(-0.85, -0.45, 3.45), scale=(0.48, 0.36, 0.14), segments=10, ring_count=6),
        gcw.add_prim("sphere", "CatStopMossB", moss, loc=(1.10, 0.35, 3.38), scale=(0.44, 0.32, 0.12), segments=10, ring_count=6),
    ])

    gcw.export_static_glb(parts, "ghibli_catbus_meadow_stop.glb", "GhibliCatbusStop_AO", 1024, 0.65, join_all=True)


def build_laputa_guardian_shrine():
    """2. ghibli_laputa_guardian_shrine.glb — Ancient mossy Laputa stone altar with 3 cyan-rune obelisks & levitating Volucite crystal!"""
    gcw.clear_scene()
    stone = gcw.gmat("LaputaShrine_Stone", (0.50, 0.52, 0.54), roughness=0.86)
    stone_dk = gcw.gmat("LaputaShrine_Slate", (0.34, 0.37, 0.40), roughness=0.88)
    moss = gcw.gmat("LaputaShrine_Moss", (0.32, 0.64, 0.30), roughness=0.82)
    gold = gcw.gmat("LaputaShrine_Brass", (0.94, 0.74, 0.24), roughness=0.28, metallic=0.84)
    volucite = gcw.gmat("LaputaShrine_Volucite", (0.20, 0.88, 1.0), roughness=0.10, emission_srgb=(0.24, 0.90, 1.0), emission_strength=3.4)

    parts = [
        # Grounded two-tier carved circular mossy Laputa pedestal
        gcw.add_prim("cyl", "LaputaDaisLo", stone_dk, loc=(0.0, 0.0, 0.22), radius=3.35, depth=0.44, vertices=24),
        gcw.add_prim("cyl", "LaputaDaisHi", stone, loc=(0.0, 0.0, 0.54), radius=2.55, depth=0.28, vertices=20),
        gcw.add_prim("torus", "LaputaGoldInlay", gold, loc=(0.0, 0.0, 0.69), major_radius=1.85, minor_radius=0.055, major_segments=28, minor_segments=8),
        gcw.add_prim("torus", "LaputaCyanRuneRing", volucite, loc=(0.0, 0.0, 0.69), major_radius=1.18, minor_radius=0.045, major_segments=24, minor_segments=8),
        # Central ornate Laputa stone chalice cradling the levitating crystal
        gcw.add_prim("cyl", "LaputaPedestal", stone, loc=(0.0, 0.0, 1.15), radius=0.62, depth=1.05, vertices=12),
        gcw.add_prim("torus", "LaputaChaliceRim", gold, loc=(0.0, 0.0, 1.72), major_radius=0.72, minor_radius=0.08, major_segments=18, minor_segments=8),
        # Brass tilted astrolabe halo cradling the levitating cyan crystal!
        gcw.add_prim("torus", "LaputaAstroOuter", gold, loc=(0.0, 0.0, 2.75), rot_deg=(28, -18, 0), major_radius=1.08, minor_radius=0.055, major_segments=28, minor_segments=8),
        gcw.add_prim("torus", "LaputaAstroInner", gold, loc=(0.0, 0.0, 2.75), rot_deg=(-24, 34, 0), major_radius=0.84, minor_radius=0.042, major_segments=24, minor_segments=8),
    ]
    # Radiant levitating Volucite Aetherium Crystal!
    _add_octa_crystal(parts, "LaputaMainCrystal", volucite, (0.0, 0.0, 2.75), 0.44, 0.44, 0.78)

    # 3 Ancient mossy carved geometric monolith pillars leaning inward around the pedestal!
    for i in range(3):
        ang = math.radians(30 + i * 120)
        ox = math.cos(ang) * 2.25
        oy = math.sin(ang) * 2.25
        parts.extend([
            gcw.add_prim("cube", f"LaputaObelisk_{i}", stone, loc=(ox, oy, 2.05), rot_deg=(0, 0, math.degrees(ang)), scale=(0.56, 0.68, 2.90)),
            gcw.add_prim("cube", f"LaputaObCap_{i}", stone_dk, loc=(ox, oy, 3.60), rot_deg=(0, 0, math.degrees(ang)), scale=(0.68, 0.78, 0.24)),
            # Glowing Laputa robot emblem crystal rune stripe facing center!
            gcw.add_prim("cube", f"LaputaObRune_{i}", volucite, loc=(ox * 0.86, oy * 0.86, 2.25), rot_deg=(0, 0, math.degrees(ang)), scale=(0.08, 0.22, 1.15)),
            gcw.add_prim("sphere", f"LaputaMoss_{i}", moss, loc=(ox * 1.04, oy * 1.04, 3.74), scale=(0.38, 0.42, 0.16), segments=10, ring_count=6),
        ])

    gcw.export_static_glb(parts, "ghibli_laputa_guardian_shrine.glb", "GhibliLaputaShrine_AO", 1024, 0.65, join_all=True)


def build_boss_forest_deer_spirit():
    """3. boss_forest_deer_spirit.glb — Celestial Forest Spirit Stag World Boss #2 with live animated sub-nodes!"""
    gcw.clear_scene()
    coat = gcw.gmat("Stag_SpiritCream", (0.86, 0.92, 0.88), roughness=0.48)
    mane = gcw.gmat("Stag_SageMane", (0.34, 0.66, 0.56), roughness=0.56)
    hoof = gcw.gmat("Stag_GoldHoof", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.84)
    antler = gcw.gmat("Stag_AncientWood", (0.44, 0.28, 0.16), roughness=0.72)
    sakura = gcw.gmat("Stag_SakuraBloom", (1.0, 0.62, 0.78), roughness=0.45, emission_srgb=(1.0, 0.54, 0.74), emission_strength=1.4)
    spirit_aqua = gcw.gmat("Stag_SpiritAqua", (0.28, 0.96, 0.82), roughness=0.14, emission_srgb=(0.28, 0.96, 0.82), emission_strength=2.8)
    gold = gcw.gmat("Stag_CelestialGold", (0.98, 0.82, 0.30), roughness=0.22, metallic=0.88)

    # 1. Static grounded Forest Stag body, 4 slender legs, flowing mane, calm face & blooming sakura-wood antlers
    bparts = [
        # Lithe regal chest & hindquarters
        gcw.add_prim("sphere", "StagChest", coat, loc=(0.0, -0.35, 2.02), scale=(0.68, 0.84, 0.62), segments=20, ring_count=14),
        gcw.add_prim("sphere", "StagFlank", coat, loc=(0.0, 0.58, 1.94), scale=(0.60, 0.82, 0.56), segments=20, ring_count=14),
        gcw.add_prim("cyl", "StagTorsoBridge", coat, loc=(0.0, 0.12, 1.98), rot_deg=(92, 0, 0), radius=0.54, depth=1.10, vertices=18),
        # Graceful arched neck & sage flowing spirit-mane
        ch.build_loft_tube("StagNeck", coat, [
            Vector((0.0, -0.68, 2.08)),
            Vector((0.0, -0.82, 2.52)),
            Vector((0.0, -0.86, 2.98)),
        ], [0.34, 0.26, 0.22], n_seg=14),
        ch.build_loft_tube("StagNeckMane", mane, [
            Vector((0.0, -0.45, 2.38)),
            Vector((0.0, -0.62, 2.74)),
            Vector((0.0, -0.68, 3.08)),
        ], [0.30, 0.24, 0.14], n_seg=12),
        # Serene deer spirit head, muzzle, ears & glowing emerald spirit eyes (facing -Y -> +Z in Godot!)
        gcw.add_prim("sphere", "StagHeadCranium", coat, loc=(0.0, -0.94, 3.08), scale=(0.28, 0.32, 0.24), segments=18, ring_count=12),
        gcw.add_prim("cone", "StagMuzzle", coat, loc=(0.0, -1.26, 3.00), rot_deg=(80, 0, 0), radius1=0.17, radius2=0.075, depth=0.42, vertices=14),
        gcw.add_prim("sphere", "StagNose", mane, loc=(0.0, -1.46, 2.96), radius=0.055, segments=10, ring_count=6),
        gcw.add_prim("sphere", "StagForeheadCrest", gold, loc=(0.0, -1.10, 3.24), scale=(0.09, 0.04, 0.12), segments=10, ring_count=8),
        gcw.add_prim("sphere", "StagTail", mane, loc=(0.0, 1.38, 2.08), rot_deg=(-28, 0, 0), scale=(0.18, 0.26, 0.22), segments=12, ring_count=8),
    ]

    # Four graceful stag legs anchored cleanly on ground Z=0 + golden celestial hooves!
    leg_specs = [
        ("FL", -0.34, -0.62), ("FR", 0.34, -0.62),
        ("BL", -0.34, 0.72), ("BR", 0.34, 0.72),
    ]
    for ltag, lx, ly in leg_specs:
        bparts.extend([
            gcw.add_prim("cyl", f"StagThigh_{ltag}", coat, loc=(lx, ly, 1.32), radius=0.14, depth=0.98, vertices=12),
            gcw.add_prim("cyl", f"StagShin_{ltag}", coat, loc=(lx, ly, 0.48), radius=0.095, depth=0.86, vertices=12),
            gcw.add_prim("cyl", f"StagHoof_{ltag}", hoof, loc=(lx, ly, 0.08), radius=0.115, depth=0.16, vertices=12),
            gcw.add_prim("torus", f"StagFetlock_{ltag}", mane, loc=(lx, ly, 0.20), major_radius=0.11, minor_radius=0.032, major_segments=14, minor_segments=6),
        ])

    # Pair of glowing emerald eyes, pointed ears, AND majestic flowering sakura antlers!
    for sgn in (-1.0, 1.0):
        bparts.extend([
            gcw.add_prim("sphere", f"StagEye_{sgn}", spirit_aqua, loc=(sgn * 0.145, -1.16, 3.12), scale=(0.055, 0.035, 0.042), segments=10, ring_count=8),
            gcw.add_prim("cone", f"StagEar_{sgn}", coat, loc=(sgn * 0.25, -0.84, 3.22), rot_deg=(-12, sgn * 48, 0), radius1=0.09, radius2=0.015, depth=0.28, vertices=10),
            # Towering sacred wooden antlers fanning grandly outward!
            ch.build_loft_tube(f"StagAntlerMain_{sgn}", antler, [
                Vector((sgn * 0.12, -0.92, 3.26)),
                Vector((sgn * 0.42, -0.88, 3.68)),
                Vector((sgn * 0.82, -0.78, 4.02)),
                Vector((sgn * 1.02, -0.68, 4.30)),
            ], [0.065, 0.052, 0.036, 0.015], n_seg=8),
            ch.build_loft_tube(f"StagAntlerTineA_{sgn}", antler, [
                Vector((sgn * 0.42, -0.88, 3.68)),
                Vector((sgn * 0.34, -1.04, 4.08)),
                Vector((sgn * 0.26, -1.10, 4.32)),
            ], [0.042, 0.028, 0.012], n_seg=8),
            ch.build_loft_tube(f"StagAntlerTineB_{sgn}", antler, [
                Vector((sgn * 0.72, -0.80, 3.92)),
                Vector((sgn * 0.94, -0.95, 3.98)),
                Vector((sgn * 1.12, -1.02, 4.18)),
            ], [0.036, 0.024, 0.010], n_seg=8),
        ])
        # Glowing pink Ghibli sakura blossom clusters blooming along the antler tips!
        for bi, (bx, by, bz) in enumerate([
            (sgn * 0.28, -1.08, 4.34),
            (sgn * 0.62, -0.84, 3.92),
            (sgn * 1.02, -0.68, 4.32),
            (sgn * 1.12, -1.02, 4.20),
        ]):
            bparts.append(gcw.add_prim("sphere", f"StagSakura_{sgn}_{bi}", sakura, loc=(bx, by, bz), radius=0.115, segments=10, ring_count=8))
            bparts.append(gcw.add_prim("sphere", f"StagLeaf_{sgn}_{bi}", spirit_aqua, loc=(bx - sgn * 0.05, by, bz + 0.07), scale=(0.065, 0.035, 0.085), segments=8, ring_count=6))

    boss_body = gcw.join_parts(bparts, "BossStagBody", (0.0, 0.0, 0.0))

    # 2. Animated BossCore (spinning glowing Aqua Spirit Orb floating cleanly in front of chest)
    cparts = []
    _add_octa_crystal(cparts, "StagCoreOrb", spirit_aqua, (0.0, -0.92, 2.15), 0.24, 0.24, 0.38)
    cparts.append(gcw.add_prim("torus", "StagCoreHalo", gold, loc=(0.0, -0.92, 2.15), rot_deg=(72, 0, 0), major_radius=0.32, minor_radius=0.032, major_segments=18, minor_segments=6))
    boss_core = gcw.join_parts(cparts, "BossCore", (0.0, -0.92, 2.15))

    # 3. Animated BossCrownRing (floating celestial golden-sakura halo above the stag at Z=4.48)
    hparts = [gcw.add_prim("torus", "StagCrownGoldRing", gold, loc=(0.0, -0.85, 4.48), major_radius=0.72, minor_radius=0.045, major_segments=26, minor_segments=8)]
    for hi in range(6):
        ang = hi * math.tau / 6.0
        hparts.append(gcw.add_prim("sphere", f"StagHaloPetal_{hi}", sakura if hi % 2 == 0 else spirit_aqua, loc=(math.cos(ang) * 0.74, -0.85 + math.sin(ang) * 0.74, 4.50), radius=0.095, segments=10, ring_count=6))
    boss_crown = gcw.join_parts(hparts, "BossCrownRing", (0.0, -0.85, 4.48))

    # 4 & 5. Animated BossArmL / BossArmR (hovering crystal spirit wisps flanking the stag's shoulders)
    arm_objs = []
    for tag, sgn in (("BossArmL", -1.0), ("BossArmR", 1.0)):
        ax, ay, az = sgn * 1.15, -0.45, 2.45
        aparts = []
        _add_octa_crystal(aparts, f"{tag}_Wisp", spirit_aqua if sgn < 0 else sakura, (ax, ay, az), 0.20, 0.20, 0.36)
        aparts.append(gcw.add_prim("torus", f"{tag}_Ring", gold, loc=(ax, ay, az), rot_deg=(45, sgn * 28, 0), major_radius=0.28, minor_radius=0.028, major_segments=16, minor_segments=6))
        arm_objs.append(gcw.join_parts(aparts, tag, (ax, ay, az)))

    gcw.export_static_glb([boss_body, boss_core, boss_crown, arm_objs[0], arm_objs[1]], "boss_forest_deer_spirit.glb", "BossForestDeerSpirit_AO", 1024, 0.55, join_all=False)


def build_laputa_crystal_wings():
    """4. acc_back_laputa_crystal_wings.glb — Brass clockwork wing spine & 6 sweeping glowing cyan Volucite crystal feathers per side!"""
    gcw.clear_scene()
    brass = gcw.gmat("LaputaWing_Brass", (0.94, 0.74, 0.26), roughness=0.24, metallic=0.86)
    bronze = gcw.gmat("LaputaWing_Bronze", (0.58, 0.40, 0.20), roughness=0.38, metallic=0.72)
    cyan = gcw.gmat("LaputaWing_VoluciteCyan", (0.24, 0.88, 1.0), roughness=0.14, emission_srgb=(0.24, 0.90, 1.0), emission_strength=2.2)
    ice = gcw.gmat("LaputaWing_IceCrystal", (0.72, 0.96, 1.0), roughness=0.16, emission_srgb=(0.66, 0.94, 1.0), emission_strength=1.5)

    parts = [
        # Ornate Laputa clockwork crest flush at torso contact plane Y_bl=0.0 (+Y -> -Z in Godot)
        gcw.add_prim("cyl", "LapWingHub", brass, loc=(0.0, 0.018, 0.0), rot_deg=(90, 0, 0), radius=0.092, depth=0.036, vertices=16),
        gcw.add_prim("torus", "LapWingCogRim", bronze, loc=(0.0, 0.036, 0.0), rot_deg=(90, 0, 0), major_radius=0.098, minor_radius=0.015, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "LapWingCenterGem", cyan, loc=(0.0, 0.044, 0.0), scale=(0.052, 0.022, 0.064), segments=14, ring_count=8),
    ]

    for sgn in (-1.0, 1.0):
        tag = "L" if sgn < 0 else "R"
        parts.append(ch.build_loft_tube(f"LapWingSpar_{tag}", brass, [
            Vector((sgn * 0.08, 0.030, 0.02)),
            Vector((sgn * 0.24, 0.090, 0.17)),
            Vector((sgn * 0.44, 0.160, 0.26)),
            Vector((sgn * 0.58, 0.210, 0.20)),
        ], [0.022, 0.020, 0.016, 0.010], n_seg=8))
        # 6 Sweeping glowing cyan Volucite crystal wing feathers fanning gracefully backward (Y_bl >= 0.05 clear of braids!)
        feather_specs = [
            (0.22, 0.085, 0.10, 0.30, -24, cyan),
            (0.33, 0.125, 0.15, 0.34, -34, ice),
            (0.45, 0.165, 0.17, 0.35, -42, cyan),
            (0.55, 0.200, 0.12, 0.31, -52, ice),
            (0.42, 0.145, -0.06, 0.26, -30, cyan),
            (0.26, 0.095, -0.12, 0.22, -20, ice),
        ]
        for fi, (fx, fy, fz, flen, ang_z, fmat) in enumerate(feather_specs):
            parts.append(gcw.add_prim("sphere", f"LapFeather_{tag}_{fi}", fmat, loc=(sgn * fx, fy, fz), rot_deg=(12, sgn * ang_z, 0), scale=(0.045, 0.015, flen), segments=12, ring_count=8))
            parts.append(gcw.add_prim("sphere", f"LapFeatherCap_{tag}_{fi}", brass, loc=(sgn * (fx * 0.88), fy - 0.01, fz + flen * 0.42), radius=0.020, segments=8, ring_count=6))

    gcw.export_static_glb(parts, "acc_back_laputa_crystal_wings.glb", "AccLaputaWings_AO", 512, 0.24, join_all=True)


def build_sky_captain_cap():
    """5. acc_head_sky_captain_cap.glb — Cozy Miyazaki cream-and-navy airship captain peaked cap with gold anchor badge & scarf bow!"""
    gcw.clear_scene()
    cream = gcw.gmat("SkyCap_CreamCloth", (0.98, 0.95, 0.87), roughness=0.72)
    navy = gcw.gmat("SkyCap_NavyTrim", (0.14, 0.22, 0.42), roughness=0.52)
    gold = gcw.gmat("SkyCap_Gold", (0.96, 0.78, 0.26), roughness=0.24, metallic=0.86)
    crimson = gcw.gmat("SkyCap_ScarfRed", (0.86, 0.22, 0.24), roughness=0.58)

    parts = [
        # Snug navy lower hatband + braided gold officer cord hugging crown!
        gcw.add_prim("torus", "SkyCapBand", navy, loc=(0.0, 0.0, 0.016), rot_deg=(-6, 0, 0), major_radius=0.174, minor_radius=0.026, major_segments=28, minor_segments=10),
        gcw.add_prim("torus", "SkyCapGoldCord", gold, loc=(0.0, -0.01, 0.036), rot_deg=(-6, 0, 0), major_radius=0.178, minor_radius=0.011, major_segments=28, minor_segments=8),
        # Flared Miyazaki airship officer flat-crown top
        gcw.add_prim("cyl", "SkyCapMid", cream, loc=(0.0, 0.008, 0.076), rot_deg=(-6, 0, 0), radius=0.184, depth=0.092, vertices=24),
        gcw.add_prim("sphere", "SkyCapTopCrown", cream, loc=(0.0, 0.012, 0.115), rot_deg=(-6, 0, 0), scale=(0.238, 0.228, 0.064), segments=24, ring_count=12),
        # Glossy curved navy cap visor projecting cleanly forward (-Y) over brow!
        gcw.add_prim("sphere", "SkyCapVisor", navy, loc=(0.0, -0.155, 0.004), rot_deg=(12, 0, 0), scale=(0.156, 0.102, 0.021), segments=18, ring_count=10),
        gcw.add_prim("torus", "SkyCapVisorTrim", gold, loc=(0.0, -0.155, 0.006), rot_deg=(12, 0, 0), scale=(1.0, 0.66, 0.40), major_radius=0.152, minor_radius=0.010, major_segments=20, minor_segments=6),
        # Winged brass airship sky-anchor emblem front center!
        gcw.add_prim("sphere", "SkyCapBadgeGem", gold, loc=(0.0, -0.186, 0.084), scale=(0.036, 0.018, 0.040), segments=12, ring_count=8),
        gcw.add_prim("sphere", "SkyCapWingL", gold, loc=(-0.054, -0.176, 0.086), rot_deg=(0, 14, -20), scale=(0.042, 0.014, 0.020), segments=10, ring_count=6),
        gcw.add_prim("sphere", "SkyCapWingR", gold, loc=(0.054, -0.176, 0.086), rot_deg=(0, -14, 20), scale=(0.042, 0.014, 0.020), segments=10, ring_count=6),
        # Jaunty crimson ribbon bow on right side
        gcw.add_prim("sphere", "SkyCapBowL", crimson, loc=(0.180, -0.045, 0.034), rot_deg=(0, 12, 18), scale=(0.016, 0.036, 0.024), segments=10, ring_count=6),
        gcw.add_prim("sphere", "SkyCapBowR", crimson, loc=(0.180, 0.022, 0.034), rot_deg=(0, 12, -18), scale=(0.016, 0.036, 0.024), segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "acc_head_sky_captain_cap.glb", "AccSkyCaptainCap_AO", 512, 0.22, join_all=True)


def build_chicken_ponyo_bubble():
    """6. chicken_hat_ponyo_bubble.glb — Cozy aqua water bubble atop seafoam wave ring holding smiling Ponyo goldfish!"""
    gcw.clear_scene()
    foam = gcw.gmat("PonyoBub_Seafoam", (0.92, 0.98, 1.0), roughness=0.45, emission_srgb=(0.82, 0.96, 1.0), emission_strength=0.45)
    bubble = gcw.gmat("PonyoBub_AquaDome", (0.28, 0.84, 0.96), roughness=0.12, emission_srgb=(0.24, 0.78, 0.94), emission_strength=0.65)
    coral = gcw.gmat("PonyoBub_FishRed", (0.98, 0.34, 0.28), roughness=0.44)
    peach = gcw.gmat("PonyoBub_FacePeach", (1.0, 0.82, 0.72), roughness=0.58)
    white = gcw.gmat("PonyoBub_EyeW", (0.99, 0.99, 0.98), roughness=0.20)
    pupil = gcw.gmat("PonyoBub_EyeP", (0.06, 0.06, 0.10), roughness=0.14)
    cz = 0.990

    parts = [
        # Fluted seafoam-aqua base cushion tucking chicken comb cleanly inside + golden ocean pearls!
        gcw.add_prim("sphere", "PonyoBaseCap", bubble, loc=(0.0, 0.0, cz + 0.088), scale=(0.275, 0.268, 0.115), segments=22, ring_count=12),
        gcw.add_prim("torus", "PonyoFoamRing", foam, loc=(0.0, 0.0, cz + 0.038), major_radius=0.248, minor_radius=0.044, major_segments=24, minor_segments=10),
        # Radiant aqua crystal water-halo framing our adorable goldfish Ponyo!
        gcw.add_prim("torus", "PonyoWaterHalo", bubble, loc=(0.0, 0.0, cz + 0.255), rot_deg=(12, 0, 0), major_radius=0.215, minor_radius=0.036, major_segments=26, minor_segments=10),
        # Cute little bubbling water droplets orbiting the crest
        gcw.add_prim("sphere", "PonyoDropL", foam, loc=(-0.215, -0.04, cz + 0.275), radius=0.042, segments=12, ring_count=8),
        gcw.add_prim("sphere", "PonyoDropR", foam, loc=(0.215, -0.04, cz + 0.295), radius=0.036, segments=12, ring_count=8),
        # Plump smiling miniature coral-red Ponyo goldfish buddy facing forward (-Y in Blender -> +Z in Godot)!
        gcw.add_prim("sphere", "PonyoFishDress", coral, loc=(0.0, -0.01, cz + 0.235), scale=(0.128, 0.115, 0.118), segments=18, ring_count=12),
        gcw.add_prim("sphere", "PonyoFishHead", peach, loc=(0.0, -0.02, cz + 0.345), scale=(0.105, 0.095, 0.092), segments=18, ring_count=12),
        gcw.add_prim("sphere", "PonyoFishHair", coral, loc=(0.0, 0.01, cz + 0.378), scale=(0.115, 0.095, 0.072), segments=14, ring_count=10),
        # Playful frilly goldfish side fins & fanned back tail!
        gcw.add_prim("sphere", "PonyoFinL", coral, loc=(-0.132, 0.01, cz + 0.245), rot_deg=(0, 32, 0), scale=(0.055, 0.024, 0.042), segments=10, ring_count=6),
        gcw.add_prim("sphere", "PonyoFinR", coral, loc=(0.132, 0.01, cz + 0.245), rot_deg=(0, -32, 0), scale=(0.055, 0.024, 0.042), segments=10, ring_count=6),
        gcw.add_prim("cone", "PonyoTail", coral, loc=(0.0, 0.145, cz + 0.235), rot_deg=(90, 0, 0), radius1=0.095, radius2=0.025, depth=0.14, vertices=12),
        # Rosy Ponyo cheeks + big joyful eyes!
        gcw.add_prim("sphere", "PonyoCheekL", coral, loc=(-0.056, -0.100, cz + 0.332), scale=(0.024, 0.012, 0.016), segments=10, ring_count=6),
        gcw.add_prim("sphere", "PonyoCheekR", coral, loc=(0.056, -0.100, cz + 0.332), scale=(0.024, 0.012, 0.016), segments=10, ring_count=6),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("sphere", f"PonyoEyeW_{sgn}", white, loc=(sgn * 0.038, -0.106, cz + 0.354), scale=(0.024, 0.012, 0.026), segments=10, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"PonyoEyeP_{sgn}", pupil, loc=(sgn * 0.038, -0.114, cz + 0.354), scale=(0.012, 0.008, 0.013), segments=8, ring_count=6))

    gcw.export_static_glb(parts, "chicken_hat_ponyo_bubble.glb", "ChickenHatPonyoBubble_AO", 512, 0.24, join_all=True)


def build_chicken_acorn_beret():
    """7. chicken_hat_acorn_beret.glb — 30th Chicken Hat Milestone! Plump walnut acorn knit cap & fresh oak leaves."""
    gcw.clear_scene()
    cap_br = gcw.gmat("AcornHat_CupBrown", (0.54, 0.34, 0.18), roughness=0.80)
    brim = gcw.gmat("AcornHat_WarmKnit", (0.76, 0.56, 0.32), roughness=0.82)
    stem = gcw.gmat("AcornHat_StemWood", (0.36, 0.22, 0.12), roughness=0.76)
    leaf = gcw.gmat("AcornHat_OakLeaf", (0.28, 0.72, 0.32), roughness=0.58)
    gold = gcw.gmat("AcornHat_GoldBud", (0.96, 0.78, 0.26), roughness=0.28, metallic=0.82)
    cz = 0.990

    parts = [
        # Cozy textured golden-beige knit band + plump brown acorn cap dome cleanly covering comb!
        gcw.add_prim("torus", "AcornBand", brim, loc=(0.0, 0.0, cz + 0.038), major_radius=0.254, minor_radius=0.042, major_segments=26, minor_segments=10),
        gcw.add_prim("sphere", "AcornDome", cap_br, loc=(0.0, 0.0, cz + 0.145), scale=(0.340, 0.328, 0.168), segments=24, ring_count=14),
        gcw.add_prim("torus", "AcornMidRib", brim, loc=(0.0, 0.0, cz + 0.112), major_radius=0.312, minor_radius=0.022, major_segments=24, minor_segments=8),
        # Cute wooden acorn stem rising vertically with a gentle curve
        ch.build_loft_tube("AcornStem", stem, [
            Vector((0.0, 0.0, cz + 0.295)),
            Vector((0.022, -0.012, cz + 0.365)),
            Vector((0.056, -0.022, cz + 0.405)),
        ], [0.028, 0.022, 0.015], n_seg=8),
        # Twin crisp green oak leaves + golden star bud beside stem!
        gcw.add_prim("sphere", "AcornLeafL", leaf, loc=(-0.105, -0.025, cz + 0.335), rot_deg=(14, -28, 22), scale=(0.115, 0.052, 0.018), segments=12, ring_count=8),
        gcw.add_prim("sphere", "AcornLeafR", leaf, loc=(0.095, -0.015, cz + 0.325), rot_deg=(-10, 24, -26), scale=(0.098, 0.046, 0.016), segments=12, ring_count=8),
        gcw.add_prim("sphere", "AcornGoldBud", gold, loc=(-0.032, -0.185, cz + 0.245), radius=0.028, segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "chicken_hat_acorn_beret.glb", "ChickenHatAcornBeret_AO", 512, 0.24, join_all=True)


def build_floating_sky_lantern():
    """8. ghibli_floating_sky_lantern.glb — Warm glowing honey-cream paper sky-lantern for twilight & sunset meadows!"""
    gcw.clear_scene()
    paper = gcw.gmat("SkyLant_PaperGlow", (1.0, 0.84, 0.46), roughness=0.22, emission_srgb=(1.0, 0.78, 0.34), emission_strength=2.8)
    bamboo = gcw.gmat("SkyLant_Bamboo", (0.38, 0.22, 0.12), roughness=0.72)
    brass = gcw.gmat("SkyLant_BrassRing", (0.92, 0.74, 0.26), roughness=0.28, metallic=0.84)
    crimson = gcw.gmat("SkyLant_Streamer", (0.86, 0.22, 0.20), roughness=0.58)

    parts = [
        gcw.add_prim("cyl", "SkyLantCore", paper, loc=(0.0, 0.0, 0.55), radius=0.38, depth=0.82, vertices=8),
        gcw.add_prim("cyl", "SkyLantTopRoof", bamboo, loc=(0.0, 0.0, 0.98), radius=0.40, depth=0.06, vertices=8),
        gcw.add_prim("torus", "SkyLantMidRib", bamboo, loc=(0.0, 0.0, 0.55), major_radius=0.39, minor_radius=0.018, major_segments=12, minor_segments=6),
        gcw.add_prim("torus", "SkyLantBotRing", brass, loc=(0.0, 0.0, 0.14), major_radius=0.34, minor_radius=0.026, major_segments=12, minor_segments=8),
        gcw.add_prim("sphere", "SkyLantBurner", paper, loc=(0.0, 0.0, 0.18), radius=0.095, segments=10, ring_count=6),
        gcw.add_prim("cone", "SkyLantTassel", crimson, loc=(0.0, 0.0, -0.05), radius1=0.075, radius2=0.016, depth=0.32, vertices=10),
    ]
    gcw.export_static_glb(parts, "ghibli_floating_sky_lantern.glb", "GhibliSkyLantern_AO", 512, 0.26, join_all=True)


def main():
    if "--acc-only" in sys.argv:
        build_laputa_crystal_wings()
        build_sky_captain_cap()
        print("[ROUND39] Re-exported Round 39 hero accessories cleanly!")
        return
    build_catbus_meadow_stop()
    build_laputa_guardian_shrine()
    build_boss_forest_deer_spirit()
    build_laputa_crystal_wings()
    build_sky_captain_cap()
    build_chicken_ponyo_bubble()
    build_chicken_acorn_beret()
    build_floating_sky_lantern()
    print("[ROUND39] Exported all 8 Round 39 Laputa, Catbus, Forest Spirit Stag & Ponyo/Acorn Ghibli models cleanly!")


if __name__ == "__main__":
    main()
