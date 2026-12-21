"""
Round 33 — Studio Ghibli Storybook Cosmetics & Royal Chicken Hat Expansion (Blender 5.3.1 OptiX)

Builds 5 brand-new cozy Studio Ghibli cosmetic GLBs under assets/models/custom/:
  1. acc_head_meadow_straw_hat.glb  — Wide-brim sunlit Ghibli straw hat with crimson ribbon tails & meadow daisy
  2. acc_head_kiki_red_bow.glb      — Iconic puffy oversized Kiki-style crimson ribbon bow headband
  3. acc_back_ghibli_satchel.glb    — Traveler's honey-leather meadow rucksack with rolled picnic blanket & potion vial
  4. chicken_hat_mushroom_cap.glb   — Plump crimson forest toadstool cap with cream spots & forest leaf for Royal Chicken
  5. chicken_hat_straw_sunhat.glb   — Miniature woven straw sunhat with sky-blue ribbon & sunflower for Royal Chicken

R4-safe: all intermediate textures and preview renders are written strictly to %TEMP%/rcr_blender_tmp/.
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
import build_ghibli_cosmetics_weapons as gcw

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")
os.makedirs(OUT_DIR, exist_ok=True)


def build_meadow_straw_hat():
    """1. acc_head_meadow_straw_hat.glb — Sunlit Ghibli meadow straw hat (Sophie/Mei inspired!)."""
    gcw.clear_scene()
    straw = gcw.gmat("StrawHat_WovenGold", (0.94, 0.81, 0.48), roughness=0.76)
    straw_dark = gcw.gmat("StrawHat_BraidTrim", (0.82, 0.67, 0.36), roughness=0.78)
    ribbon = gcw.gmat("StrawHat_CrimsonRibbon", (0.84, 0.24, 0.28), roughness=0.62)
    petal = gcw.gmat("StrawHat_DaisyWhite", (0.99, 0.98, 0.94), roughness=0.50)
    center = gcw.gmat("StrawHat_DaisyGold", (0.98, 0.76, 0.22), roughness=0.45)
    leaf = gcw.gmat("StrawHat_MeadowLeaf", (0.34, 0.68, 0.36), roughness=0.68)

    # Gentle organic wavy wide sun-brim (snug chibi crown opening at Y_world=1.530)
    brim_rings = []
    for rx_b, ry_b, z_off, wave_a in [(0.172, 0.158, 0.036, 0.004), (0.265, 0.252, 0.024, 0.012), (0.355, 0.345, 0.008, 0.018)]:
        ring = []
        for s in range(32):
            a = s * math.tau / 32.0
            wz = z_off + wave_a * math.sin(a * 2.0 + 0.4) - 0.006 * math.cos(a)
            ring.append(Vector((math.cos(a) * rx_b, math.sin(a) * ry_b, wz)))
        brim_rings.append(ring)
    brim = gcw.build_loft_rings("StrawBrim", straw, brim_rings, closed_caps=False)
    sol = brim.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.015
    sol.offset = 0.0
    bpy.context.view_layer.objects.active = brim
    bpy.ops.object.modifier_apply(modifier=sol.name)
    gcw.set_smooth(brim)

    # Rounded straw crown dome fitting skull crown at Y_world=1.53..1.66
    crown_rings = []
    for i in range(10):
        t = i / 9.0
        ang = t * math.pi * 0.5
        rx_c = max(0.014, 0.180 * (math.cos(ang) ** 0.78))
        ry_c = max(0.014, 0.166 * (math.cos(ang) ** 0.78))
        z = 0.032 + 0.145 * math.sin(ang)
        crown_rings.append([Vector((math.cos(s * math.tau / 28.0) * rx_c, math.sin(s * math.tau / 28.0) * ry_c, z)) for s in range(28)])
    crown = gcw.build_loft_rings("StrawCrown", straw, crown_rings, closed_caps=True)

    parts = [
        brim,
        crown,
        gcw.add_prim("torus", "StrawBrimEdge", straw_dark, loc=(0, 0, 0.010), scale=(1.0, 345.0 / 355.0, 1.0), major_radius=0.352, minor_radius=0.011, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "StrawRibbonBand", ribbon, loc=(0, 0, 0.058), scale=(1.0, 166.0 / 180.0, 1.0), major_radius=0.181, minor_radius=0.017, major_segments=28, minor_segments=10),
        gcw.add_prim("sphere", "RibbonKnot", ribbon, loc=(0, 0.172, 0.056), scale=(0.034, 0.020, 0.026), segments=12, ring_count=8),
    ]
    # Twin trailing crimson ribbon tails streaming gracefully over the back brim (+Y)
    for sgn in (-1.0, 1.0):
        parts.append(gcw.build_loft_tube(
            f"RibbonTail_{sgn}", ribbon,
            [
                (sgn * 0.018, 0.174, 0.054),
                (sgn * 0.068, 0.265, 0.034),
                (sgn * 0.105, 0.355, -0.018),
                (sgn * 0.125, 0.405, -0.082),
            ],
            [0.015, 0.020, 0.018, 0.008], n_seg=8, aspect_y=0.32,
        ))
    # Cute meadow daisy & two green leaves tucked on the front-left ribbon!
    fx, fy, fz = 0.162, -0.102, 0.066
    parts.append(gcw.add_prim("sphere", "DaisyCenter", center, loc=(fx, fy, fz), radius=0.024, segments=12, ring_count=8))
    for k in range(7):
        pa = k * math.tau / 7.0
        parts.append(gcw.add_prim(
            "sphere", f"DaisyPetal_{k}", petal,
            loc=(fx + math.cos(pa) * 0.028, fy - 0.008, fz + math.sin(pa) * 0.028),
            scale=(0.018, 0.010, 0.018), segments=10, ring_count=6,
        ))
    for lx, ly, lz, rot_z in [(fx + 0.042, fy + 0.010, fz - 0.014, -28), (fx - 0.034, fy - 0.022, fz - 0.016, 40)]:
        parts.append(gcw.add_prim("sphere", f"DaisyLeaf_{rot_z}", leaf, loc=(lx, ly, lz), rot_deg=(0, 0, rot_z), scale=(0.042, 0.016, 0.014), segments=10, ring_count=6))

    gcw.export_static_glb(parts, "acc_head_meadow_straw_hat.glb", "AccMeadowStrawHat_AO", 512, 0.24, join_all=True)


def build_kiki_red_bow():
    """2. acc_head_kiki_red_bow.glb — Iconic oversized puffy Kiki crimson ribbon bow headband."""
    gcw.clear_scene()
    red = gcw.gmat("KikiBow_CrimsonVelvet", (0.86, 0.19, 0.24), roughness=0.64)
    red_hi = gcw.gmat("KikiBow_SoftBerry", (0.94, 0.30, 0.34), roughness=0.60)
    band = gcw.gmat("KikiBow_BandCrimson", (0.68, 0.14, 0.19), roughness=0.68)
    gold = gcw.gmat("KikiBow_ClaspGold", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.52)

    # Slender velvet headband hugging crown cleanly (X+-0.186 clearing hair cap at Y_world=1.535)
    band_pts = [
        (math.sin(u * 1.45) * 0.186, 0.005, 0.006 + math.cos(u * 1.45) * 0.095 - 0.062)
        for u in [i / 18.0 * 2.0 - 1.0 for i in range(19)]
    ]
    parts = [
        gcw.build_loft_tube("KikiHeadband", band, band_pts, [0.014] * len(band_pts), n_seg=10, aspect_y=0.55),
        gcw.add_prim("sphere", "KikiCenterKnot", red_hi, loc=(0.0, -0.010, 0.068), scale=(0.056, 0.044, 0.050), segments=16, ring_count=12),
        gcw.add_prim("sphere", "KikiCenterPin", gold, loc=(0.0, -0.052, 0.068), radius=0.016, segments=10, ring_count=8),
    ]
    # Iconic puffy oversized upright ribbon bow loops (soft pillow silhouette!)
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim(
            "sphere", f"KikiLoopMain_{sgn}", red,
            loc=(sgn * 0.150, 0.006, 0.135),
            rot_deg=(6.0, -sgn * 30.0, sgn * 8.0),
            scale=(0.145, 0.056, 0.095), segments=20, ring_count=14,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"KikiLoopFold_{sgn}", red_hi,
            loc=(sgn * 0.118, -0.020, 0.125),
            rot_deg=(6.0, -sgn * 26.0, sgn * 8.0),
            scale=(0.088, 0.032, 0.048), segments=14, ring_count=10,
        ))
        parts.append(gcw.build_loft_tube(
            f"KikiTail_{sgn}", red,
            [(sgn * 0.025, 0.020, 0.052), (sgn * 0.072, 0.050, -0.018), (sgn * 0.105, 0.072, -0.095)],
            [0.026, 0.036, 0.014], n_seg=8, aspect_y=0.36,
        ))

    gcw.export_static_glb(parts, "acc_head_kiki_red_bow.glb", "AccKikiRedBow_AO", 512, 0.22, join_all=True)


def build_ghibli_traveler_satchel():
    """3. acc_back_ghibli_satchel.glb — Compact 1:1 (0.24W x 0.27H x 0.16D) waist/hip adventurer satchel (spine_01, Y_bl=0)."""
    gcw.clear_scene()
    leather = gcw.gmat("Rucksack_HoneyLeather", (0.64, 0.38, 0.20), roughness=0.68)
    dark_l = gcw.gmat("Rucksack_DarkStrap", (0.36, 0.20, 0.11), roughness=0.72)
    blanket = gcw.gmat("Rucksack_SageBlanket", (0.40, 0.68, 0.46), roughness=0.80)
    stripe = gcw.gmat("Rucksack_CreamStripe", (0.95, 0.90, 0.78), roughness=0.78)
    brass = gcw.gmat("Rucksack_BrassBuckle", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    glass = gcw.gmat("Rucksack_PotionAqua", (0.36, 0.90, 0.88), roughness=0.16, coat=0.5, emission_srgb=(0.30, 0.86, 0.84), emission_strength=1.4)
    cork = gcw.gmat("Rucksack_Cork", (0.76, 0.58, 0.36), roughness=0.78)

    parts = [
        # Inner belt-pad flush at Y_bl=0.0, main compact rucksack extending backward into +Y_bl (0..0.16m)
        gcw.add_prim("cube", "PackBody", leather, loc=(0, 0.058, -0.022), scale=(0.195, 0.116, 0.205), bevel=0.032),
        # Curved top flap lid
        gcw.add_prim("cube", "PackFlap", leather, loc=(0, 0.076, 0.052), rot_deg=(12, 0, 0), scale=(0.200, 0.100, 0.075), bevel=0.022),
        # Cozy front pouch pocket
        gcw.add_prim("cube", "FrontPocket", leather, loc=(0, 0.120, -0.060), scale=(0.135, 0.044, 0.084), bevel=0.016),
        gcw.add_prim("cube", "PocketBuckle", brass, loc=(0, 0.144, -0.036), scale=(0.028, 0.012, 0.022), bevel=0.003),
        # Rolled sage-green meadow picnic bedroll strapped cleanly atop the satchel (Z_max~0.135)
        gcw.add_prim("cyl", "BedrollMain", blanket, loc=(0, 0.058, 0.100), rot_deg=(0, 90, 0), radius=0.036, depth=0.220, vertices=18),
        gcw.add_prim("torus", "BedrollBandL", dark_l, loc=(-0.062, 0.058, 0.100), rot_deg=(0, 90, 0), major_radius=0.038, minor_radius=0.008, major_segments=18, minor_segments=8),
        gcw.add_prim("torus", "BedrollBandR", dark_l, loc=(0.062, 0.058, 0.100), rot_deg=(0, 90, 0), major_radius=0.038, minor_radius=0.008, major_segments=18, minor_segments=8),
        gcw.add_prim("torus", "BedrollStripe", stripe, loc=(0.0, 0.058, 0.100), rot_deg=(0, 90, 0), major_radius=0.037, minor_radius=0.009, major_segments=18, minor_segments=8),
        # Glowing aqua healing potion flask tucked snugly on left side (X in [-0.12..+0.12])
        gcw.add_prim("sphere", "SidePotionFlask", glass, loc=(-0.104, 0.064, -0.038), scale=(0.026, 0.026, 0.032), segments=14, ring_count=10),
        gcw.add_prim("cyl", "SidePotionNeck", glass, loc=(-0.104, 0.064, 0.002), radius=0.011, depth=0.026, vertices=12),
        gcw.add_prim("cyl", "SidePotionCork", cork, loc=(-0.104, 0.064, 0.020), radius=0.012, depth=0.016, vertices=10),
        # Little brass compass charm tucked on right pocket
        gcw.add_prim("cyl", "CompassCharm", brass, loc=(0.102, 0.066, -0.042), rot_deg=(0, 90, 0), radius=0.022, depth=0.012, vertices=14),
        # Waist belt loop / keeper straps hugging belt at Y_bl in [-0.014..+0.014] (NO protruding upper stick straps!)
        gcw.add_prim("cube", "WaistBeltMount", dark_l, loc=(0, 0.006, 0.020), scale=(0.145, 0.012, 0.095), bevel=0.004),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("cube", f"FlapStrap_{sgn}", dark_l, loc=(sgn * 0.060, 0.114, 0.008), scale=(0.020, 0.014, 0.125), bevel=0.003))
        parts.append(gcw.add_prim("cube", f"FlapBuckle_{sgn}", brass, loc=(sgn * 0.060, 0.122, -0.022), scale=(0.028, 0.012, 0.022), bevel=0.003))
        parts.append(gcw.build_loft_tube(
            f"WaistBeltLoop_{sgn}", dark_l,
            [(sgn * 0.052, 0.006, 0.052), (sgn * 0.052, -0.012, 0.026), (sgn * 0.052, -0.012, -0.010), (sgn * 0.052, 0.006, -0.026)],
            [0.010, 0.010, 0.010, 0.010], n_seg=8, aspect_y=0.55,
        ))
        parts.append(gcw.add_prim("sphere", f"WaistLoopRivet_{sgn}", brass, loc=(sgn * 0.052, -0.014, 0.010), radius=0.007, segments=8, ring_count=6))

    gcw.export_static_glb(parts, "acc_back_ghibli_satchel.glb", "AccGhibliSatchel_AO", 512, 0.24, join_all=True)


def build_chicken_mushroom_cap():
    """4. chicken_hat_mushroom_cap.glb — Adorable crimson Ghibli toadstool mushroom hat for Royal Chicken."""
    gcw.clear_scene()
    cap_red = gcw.gmat("Mush_CrimsonCap", (0.86, 0.22, 0.22), roughness=0.62)
    spot = gcw.gmat("Mush_CreamSpot", (0.98, 0.94, 0.84), roughness=0.68)
    gill = gcw.gmat("Mush_GillCream", (0.94, 0.88, 0.74), roughness=0.76)
    leaf = gcw.gmat("Mush_ForestLeaf", (0.34, 0.68, 0.34), roughness=0.68)
    dew = gcw.gmat("Mush_DewDrop", (0.64, 0.94, 1.0), roughness=0.14, emission_srgb=(0.56, 0.92, 1.0), emission_strength=1.2)
    cz = 0.985

    # Plump storybook umbrella toadstool dome
    dome_rings = []
    for i in range(12):
        t = i / 11.0
        ang = t * math.pi * 0.5
        flare = 1.0 + 0.18 * math.sin(t * math.pi * 0.65)
        r = max(0.014, 0.365 * math.cos(ang) * flare)
        z = cz + 0.025 + 0.265 * math.sin(ang)
        dome_rings.append([Vector((math.cos(s * math.tau / 28.0) * r, math.sin(s * math.tau / 28.0) * r, z)) for s in range(28)])
    dome = gcw.build_loft_rings("MushroomDome", cap_red, dome_rings, closed_caps=True)

    parts = [
        dome,
        # Soft ribbed cream gill collar tucking snugly around chicken crown
        gcw.add_prim("cyl", "MushroomGills", gill, loc=(0, 0, cz + 0.028), radius=0.335, depth=0.052, vertices=24),
        gcw.add_prim("torus", "MushroomRim", cap_red, loc=(0, 0, cz + 0.032), major_radius=0.358, minor_radius=0.028, major_segments=28, minor_segments=10),
        # Cute forest leaf & glowing morning dewdrop atop the toadstool!
        gcw.add_prim("sphere", "MushLeaf", leaf, loc=(0.08, -0.04, cz + 0.305), rot_deg=(-12, 22, 18), scale=(0.085, 0.042, 0.018), segments=12, ring_count=8),
        gcw.add_prim("sphere", "MushDew", dew, loc=(0.095, -0.045, cz + 0.324), radius=0.018, segments=10, ring_count=6),
    ]
    # Iconic raised creamy toadstool spots computed directly on the exact outer dome surface!
    # (azimuth_deg, dome_t, spot_radius)
    spot_specs = [
        (-90.0, 0.36, 0.062),
        (-36.0, 0.32, 0.054),
        (-144.0, 0.34, 0.056),
        (28.0, 0.35, 0.054),
        (152.0, 0.33, 0.055),
        (90.0, 0.36, 0.058),
        (-115.0, 0.66, 0.050),
        (-45.0, 0.68, 0.048),
        (45.0, 0.65, 0.048),
        (135.0, 0.64, 0.046),
    ]
    for idx, (az_deg, st, sr) in enumerate(spot_specs):
        ang = st * math.pi * 0.5
        flare = 1.0 + 0.18 * math.sin(st * math.pi * 0.65)
        r_surf = 0.365 * math.cos(ang) * flare + 0.008
        z_surf = cz + 0.025 + 0.265 * math.sin(ang) + 0.006
        az = math.radians(az_deg)
        sx = math.cos(az) * r_surf
        sy = math.sin(az) * r_surf
        parts.append(gcw.add_prim("sphere", f"MushSpot_{idx}", spot, loc=(sx, sy, z_surf), radius=sr, segments=14, ring_count=10))

    gcw.export_static_glb(parts, "chicken_hat_mushroom_cap.glb", "ChickenHatMushroom_AO", 512, 0.24, join_all=True)


def build_chicken_straw_sunhat():
    """5. chicken_hat_straw_sunhat.glb — Miniature meadow straw sunhat with sky-blue ribbon & sunflower."""
    gcw.clear_scene()
    straw = gcw.gmat("ChickStraw_Woven", (0.95, 0.82, 0.48), roughness=0.76)
    ribbon = gcw.gmat("ChickStraw_SkyRibbon", (0.28, 0.64, 0.90), roughness=0.62)
    petal = gcw.gmat("ChickStraw_SunPetal", (1.0, 0.78, 0.18), roughness=0.52)
    seed = gcw.gmat("ChickStraw_SunSeed", (0.38, 0.22, 0.12), roughness=0.72)
    leaf = gcw.gmat("ChickStraw_Leaf", (0.34, 0.68, 0.36), roughness=0.68)
    cz = 0.985

    brim_r = []
    for rad, zo, wv in [(0.24, cz + 0.025, 0.005), (0.34, cz + 0.016, 0.014), (0.43, cz + 0.006, 0.020)]:
        brim_r.append([Vector((math.cos(s * math.tau / 28.0) * rad, math.sin(s * math.tau / 28.0) * rad, zo + wv * math.sin(s * math.tau * 2.0 / 28.0))) for s in range(28)])
    brim = gcw.build_loft_rings("ChickStrawBrim", straw, brim_r, closed_caps=False)
    sol = brim.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.018
    sol.offset = 0.0
    bpy.context.view_layer.objects.active = brim
    bpy.ops.object.modifier_apply(modifier=sol.name)
    gcw.set_smooth(brim)

    crown_r = []
    for i in range(9):
        t = i / 8.0
        a = t * math.pi * 0.5
        r = max(0.015, 0.252 * (math.cos(a) ** 0.76))
        z = cz + 0.020 + 0.185 * math.sin(a)
        crown_r.append([Vector((math.cos(s * math.tau / 24.0) * r, math.sin(s * math.tau / 24.0) * r, z)) for s in range(24)])

    parts = [
        brim,
        gcw.build_loft_rings("ChickStrawCrown", straw, crown_r, closed_caps=True),
        gcw.add_prim("torus", "ChickStrawRibbon", ribbon, loc=(0, 0, cz + 0.056), major_radius=0.254, minor_radius=0.024, major_segments=28, minor_segments=10),
    ]
    # Cheerful miniature sunflower tucked in front!
    fx, fy, fz = 0.14, -0.235, cz + 0.075
    parts.append(gcw.add_prim("sphere", "SunSeed", seed, loc=(fx, fy, fz), radius=0.036, segments=12, ring_count=8))
    for k in range(8):
        pa = k * math.tau / 8.0
        parts.append(gcw.add_prim("sphere", f"SunPetal_{k}", petal, loc=(fx + math.cos(pa) * 0.044, fy - 0.010, fz + math.sin(pa) * 0.044), scale=(0.022, 0.012, 0.022), segments=10, ring_count=6))
    parts.append(gcw.add_prim("sphere", "SunLeaf", leaf, loc=(fx - 0.056, fy - 0.008, fz - 0.020), rot_deg=(0, 0, 28), scale=(0.050, 0.018, 0.016), segments=10, ring_count=6))

    gcw.export_static_glb(parts, "chicken_hat_straw_sunhat.glb", "ChickenHatStrawSunhat_AO", 512, 0.24, join_all=True)


def main():
    build_meadow_straw_hat()
    build_kiki_red_bow()
    build_ghibli_traveler_satchel()
    if "--accessories-only" not in sys.argv:
        build_chicken_mushroom_cap()
        build_chicken_straw_sunhat()
    print("[ROUND33] Exported all requested Studio Ghibli cosmetics cleanly!")


if __name__ == "__main__":
    main()
