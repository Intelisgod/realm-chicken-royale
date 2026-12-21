# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Studio Ghibli Cute Chibi Humanoid Roster Builder (Blender 5.3.1 OptiX)
Rebuilds all 17 remaining humanoids onto the unified Cute Ghibli Chibi HeroRig:
  - 7 Female Outfits (assets/models/heroes_female/):
      Medieval.glb, Witch.glb, Formal.glb, Adventurer.glb, Punk.glb, Soldier.glb, SciFi.glb
  - 6 Male Outfits (assets/models/heroes_male/):
      KnightCharacter.glb, King.glb, Adventurer.glb, Punk.glb, Suit.glb, Swat.glb
  - 4 Legacy Characters (assets/models/characters/):
      Barbarian.glb, Knight.glb, Mage.glb, Rogue_Hooded.glb

All 17 models share:
  - Unified Cute Chibi Doll proportions matching RoyalHeroine.glb & RoyalHero.glb
  - Unified HeroRig skeleton (WeaponHold.R, WeaponHold.L, spine_03, head, uniform scale 1.0)
  - All 18 animations via rh.bake_humanoid_animations(arm_obj)
  - Exact Hero_* material names for seamless recoloring across all 16 GameConfig.SKINS
  - R4-safe: previews and temp files written strictly to %TEMP%/rcr_blender_tmp/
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

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")
HEAD_Z = 1.385


def _set_mat_color(mat, srgb, roughness=None, metallic=None):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        r, g, b = ch.srgb_to_lin(srgb)
        bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
        if roughness is not None:
            bsdf.inputs["Roughness"].default_value = roughness
        if metallic is not None:
            bsdf.inputs["Metallic"].default_value = metallic


def _make_cape(mats, top_z=1.06, length=0.52, top_w=0.14, bot_w=0.25, y0=0.135, y1=0.255, with_border=True, fur_collar=False):
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    ch.link_obj(cape_obj)
    bm = bmesh.new()
    rows = []
    for r in range(6):
        t = r / 5.0
        z = top_z - t * length
        y = y0 + t * (y1 - y0)
        hw = top_w + t * (bot_w - top_w)
        row = []
        for c in range(7):
            u = (c / 6.0) * 2.0 - 1.0
            row.append(bm.verts.new((u * hw, y + (1.0 - u * u) * 0.025, z)))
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

    border_obj = None
    if with_border:
        bpts = [
            (-top_w, y0 + 0.006, top_z - 0.005),
            (-bot_w, y1 + 0.006, top_z - length + 0.005),
            (-bot_w * 0.5, y1 + 0.018, top_z - length),
            (0.0, y1 + 0.024, top_z - length - 0.005),
            (bot_w * 0.5, y1 + 0.018, top_z - length),
            (bot_w, y1 + 0.006, top_z - length + 0.005),
            (top_w, y0 + 0.006, top_z - 0.005),
        ]
        mat_b = mats["primary_light"] if fur_collar else mats["bronze"]
        border_obj = ch.build_loft_tube("CapeBorder", mat_b, bpts, [0.014 if fur_collar else 0.008] * len(bpts), n_seg=8, aspect_y=0.75)
    return cape_obj, border_obj


def _build_base_hair_cap(mats, back_drop=0.145, scale_y=0.93):
    cap_profile = [
        (0.224, HEAD_Z - back_drop),
        (0.248, HEAD_Z - 0.085),
        (0.258, HEAD_Z - 0.010),
        (0.258, HEAD_Z + 0.072),
        (0.244, HEAD_Z + 0.145),
        (0.205, HEAD_Z + 0.205),
        (0.132, HEAD_Z + 0.242),
        (0.012, HEAD_Z + 0.255),
    ]
    cap = ch.build_lathe_shell("HairCapDome", mats["hair"], cap_profile, n_seg=34, scale_y=scale_y)
    for v in cap.data.vertices:
        if v.co.y < -0.025 and v.co.z < HEAD_Z + 0.082:
            blend = min(1.0, (-0.025 - v.co.y) / 0.16)
            v.co.y += (0.12 - v.co.y) * 0.65 * blend
            v.co.x *= (1.0 - 0.16 * blend)
    cap.data.update()
    return cap


def _build_bangs(mats, style="soft", n_bangs=11):
    parts = []
    for i in range(n_bangs):
        u = (i / float(n_bangs - 1)) * 2.0 - 1.0
        ang = u * math.radians(66.0)
        if style == "parted":
            sweep = (0.045 if u >= 0 else -0.045)
            drop_z = 0.032 + abs(u) * 0.012
        elif style == "spiky":
            sweep = 0.028 if i % 2 == 0 else -0.018
            drop_z = 0.024 + (0.028 if i % 2 == 0 else 0.0)
        elif style == "tidy":
            sweep = 0.010
            drop_z = 0.050 - abs(u) * 0.014
        else:
            sweep = 0.022 if style == "swept" else 0.0
            drop_z = 0.038 - abs(u) * 0.018 + (0.010 if i % 2 == 0 else 0.0)
        r_mid = 0.246
        pts = [
            (math.sin(ang) * 0.142, -math.cos(ang) * 0.132, HEAD_Z + 0.225),
            (math.sin(ang) * r_mid + sweep * 0.4, -math.cos(ang) * (r_mid * 0.90) - 0.011, HEAD_Z + 0.142),
            (math.sin(ang) * (r_mid + 0.006) + sweep, -math.cos(ang) * (r_mid * 0.89) - 0.013, HEAD_Z + drop_z),
        ]
        parts.append(ch.build_loft_tube(f"Bang_{i}", mats["hair"], pts, [0.026, 0.036, 0.012], n_seg=10, aspect_y=0.40))
    return parts


def _build_female_hair(mats, style="braid_crown"):
    hair_parts = [_build_base_hair_cap(mats)]
    braid_parts = []
    tiara_obj = None
    gem_obj = None

    if style == "braid_crown":
        hair_parts.extend(_build_bangs(mats, "tidy", 11))
        for sgn in (-1.0, 1.0):
            hair_parts.append(ch.build_loft_tube(f"SideCurl_{sgn}", mats["hair"], [
                (sgn * 0.20, -0.05, HEAD_Z + 0.14), (sgn * 0.242, -0.045, HEAD_Z + 0.02), (sgn * 0.21, -0.04, HEAD_Z - 0.10)
            ], [0.032, 0.036, 0.014], n_seg=10, aspect_y=0.55))
        # Braided halo crown around head
        for k in range(18):
            a = (k / 18.0) * math.tau
            hair_parts.append(ch.add_prim("sphere", f"HaloBraid_{k}", mats["hair"],
                loc=(math.cos(a) * 0.238, math.sin(a) * 0.220, HEAD_Z + 0.145),
                scale=(0.036, 0.034, 0.032), segments=10, ring_count=8))
        # Valkyrie winglet headband (HeroTiara + TiaraGem)
        tp = [ch.build_loft_tube("ValkBand", mats["bronze"], [
            (math.sin(u * 1.9) * 0.248, -math.cos(u * 1.9) * 0.228, HEAD_Z + 0.175)
            for u in [i / 14.0 * 2.0 - 1.0 for i in range(15)]
        ], [0.013] * 15, n_seg=8, aspect_y=0.5)]
        for sgn in (-1.0, 1.0):
            tp.append(ch.build_loft_tube(f"ValkWing_{sgn}", mats["primary_light"], [
                (sgn * 0.22, -0.05, HEAD_Z + 0.17), (sgn * 0.29, 0.02, HEAD_Z + 0.24), (sgn * 0.34, 0.10, HEAD_Z + 0.31)
            ], [0.024, 0.032, 0.008], n_seg=8, aspect_y=0.35))
        tiara_obj = ch.join_parts(tp, "HeroTiara")
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.238, HEAD_Z + 0.176), scale=(0.024, 0.014, 0.026), segments=10, ring_count=8)

    elif style == "wavy_bob":
        hair_parts.extend(_build_bangs(mats, "soft", 11))
        for k in range(12):
            u = (k / 11.0) * 2.0 - 1.0
            a = u * math.radians(125.0)
            pts = [
                (math.sin(a) * 0.22, math.cos(a) * 0.21, HEAD_Z + 0.04),
                (math.sin(a) * 0.27, math.cos(a) * 0.25, HEAD_Z - 0.09),
                (math.sin(a) * 0.24, math.cos(a) * 0.22, HEAD_Z - 0.19 - 0.02 * (k % 2)),
            ]
            hair_parts.append(ch.build_loft_tube(f"BobCurl_{k}", mats["hair"], pts, [0.042, 0.048, 0.022], n_seg=8, aspect_y=0.7))
        # Big Kiki-inspired ribbon bow ("HeroTiara" + "TiaraGem")
        bp = [ch.add_prim("sphere", "BowKnot", mats["hairband"], loc=(0.0, -0.03, HEAD_Z + 0.262), scale=(0.040, 0.032, 0.034), segments=10, ring_count=8)]
        for sgn in (-1.0, 1.0):
            bp.append(ch.add_prim("sphere", f"KikiBow_{sgn}", mats["hairband"],
                loc=(sgn * 0.105, -0.02, HEAD_Z + 0.285),
                rot=(0.0, math.radians(-sgn * 18.0), 0.0),
                scale=(0.092, 0.036, 0.062), segments=12, ring_count=8))
        tiara_obj = ch.join_parts(bp, "HeroTiara")
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, -0.056, HEAD_Z + 0.262), radius=0.018, segments=10, ring_count=6)

    elif style == "princess_updo":
        hair_parts.extend(_build_bangs(mats, "parted", 12))
        # High princess chignon bun + flowing side ringlets
        hair_parts.append(ch.add_prim("sphere", "PrincessBun", mats["hair"], loc=(0.0, 0.06, HEAD_Z + 0.285), scale=(0.115, 0.105, 0.095), segments=16, ring_count=12))
        hair_parts.append(ch.add_prim("torus", "BunPearlBand", mats["bronze"], loc=(0.0, 0.055, HEAD_Z + 0.235), major_radius=0.112, minor_radius=0.014, major_segments=20, minor_segments=8))
        for sgn in (-1.0, 1.0):
            for ri in range(4):
                hair_parts.append(ch.add_prim("sphere", f"Ringlet_{sgn}_{ri}", mats["hair"],
                    loc=(sgn * (0.21 - ri * 0.008), -0.055, HEAD_Z + 0.04 - ri * 0.065),
                    scale=(0.038, 0.034, 0.044), segments=10, ring_count=8))
        tp = [ch.build_loft_tube("PrincessTiaraBand", mats["bronze"], [
            (math.sin(u * 1.6) * 0.238, -math.cos(u * 1.6) * 0.218, HEAD_Z + 0.185)
            for u in [i / 14.0 * 2.0 - 1.0 for i in range(15)]
        ], [0.012] * 15, n_seg=8, aspect_y=0.5)]
        for dx, dz in [(-0.08, 0.03), (-0.04, 0.048), (0.0, 0.068), (0.04, 0.048), (0.08, 0.03)]:
            tp.append(ch.add_prim("cone", f"TiaraSpire_{dx}", mats["bronze"], loc=(dx, -0.222, HEAD_Z + 0.195 + dz * 0.5), vertices=8, radius1=0.016, radius2=0.004, depth=dz))
        tiara_obj = ch.join_parts(tp, "HeroTiara")
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.234, HEAD_Z + 0.215), scale=(0.022, 0.014, 0.028), segments=10, ring_count=8)

    elif style == "ponytail":
        hair_parts.extend(_build_bangs(mats, "swept", 11))
        for sgn in (-1.0, 1.0):
            hair_parts.append(ch.build_loft_tube(f"SideLock_{sgn}", mats["hair"], [
                (sgn * 0.20, -0.055, HEAD_Z + 0.14), (sgn * 0.244, -0.045, HEAD_Z + 0.02), (sgn * 0.205, -0.035, HEAD_Z - 0.10)
            ], [0.032, 0.035, 0.012], n_seg=10, aspect_y=0.55))
        # Bouncy ponytail ("braids")
        braid_parts.append(ch.add_prim("torus", "PonyTie", mats["hairband"], loc=(0.0, 0.225, HEAD_Z + 0.065), rot=(math.radians(55.0), 0.0, 0.0), major_radius=0.045, minor_radius=0.015, major_segments=16, minor_segments=8))
        for k in range(5):
            t = k / 4.0
            braid_parts.append(ch.add_prim("sphere", f"PonyPuff_{k}", mats["hair"],
                loc=(0.0, 0.265 + math.sin(t * 1.8) * 0.035, HEAD_Z + 0.035 - k * 0.062),
                scale=(0.068 * (1.0 - 0.35 * t), 0.064 * (1.0 - 0.35 * t), 0.058), segments=12, ring_count=8))
        # Forest bandana strip
        tiara_obj = ch.build_loft_tube("RangerBand", mats["hairband"], [
            (math.sin(u * 2.4) * 0.248, -math.cos(u * 2.4) * 0.228, HEAD_Z + 0.165)
            for u in [i / 18.0 * 2.0 - 1.0 for i in range(19)]
        ], [0.015] * 19, n_seg=8, aspect_y=0.45)
        tiara_obj.name = "HeroTiara"
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.14, -0.185, HEAD_Z + 0.168), scale=(0.022, 0.012, 0.016), segments=10, ring_count=6)

    elif style == "spiky_bob":
        hair_parts.extend(_build_bangs(mats, "spiky", 11))
        for k in range(10):
            u = (k / 9.0) * 2.0 - 1.0
            a = u * math.radians(120.0)
            pts = [
                (math.sin(a) * 0.22, math.cos(a) * 0.21, HEAD_Z + 0.02),
                (math.sin(a) * 0.285, math.cos(a) * 0.26, HEAD_Z - 0.07),
                (math.sin(a) * 0.315, math.cos(a) * 0.28, HEAD_Z - 0.13),
            ]
            hair_parts.append(ch.build_loft_tube(f"SpikyTip_{k}", mats["hair"], pts, [0.038, 0.034, 0.008], n_seg=8, aspect_y=0.55))
        # Hair clip ("HeroTiara" + "TiaraGem")
        tiara_obj = ch.add_prim("cube", "HeroTiara", mats["bronze"], loc=(-0.155, -0.178, HEAD_Z + 0.115), rot=(0.0, math.radians(-18.0), math.radians(-38.0)), scale=(0.075, 0.018, 0.020))
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(-0.160, -0.186, HEAD_Z + 0.118), radius=0.013, segments=8, ring_count=6)

    elif style == "twin_buns":
        hair_parts.extend(_build_bangs(mats, "tidy", 11))
        for sgn in (-1.0, 1.0):
            hair_parts.append(ch.add_prim("sphere", f"GuardBun_{sgn}", mats["hair"], loc=(sgn * 0.215, 0.055, HEAD_Z + 0.165), radius=0.088, segments=14, ring_count=10))
            hair_parts.append(ch.add_prim("torus", f"GuardBunTie_{sgn}", mats["hairband"], loc=(sgn * 0.195, 0.048, HEAD_Z + 0.150), rot=(0.0, math.radians(sgn * 45.0), 0.0), major_radius=0.072, minor_radius=0.014, major_segments=16, minor_segments=8))
        tiara_obj = ch.build_loft_tube("HeroTiara", mats["hairband"], [
            (math.sin(u * 1.9) * 0.246, -math.cos(u * 1.9) * 0.226, HEAD_Z + 0.165)
            for u in [i / 14.0 * 2.0 - 1.0 for i in range(15)]
        ], [0.014] * 15, n_seg=8, aspect_y=0.5)
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, -0.236, HEAD_Z + 0.168), scale=(0.024, 0.014, 0.024), segments=10, ring_count=8)

    elif style == "starlight_goggles":
        hair_parts.extend(_build_bangs(mats, "tidy", 11))
        for sgn in (-1.0, 1.0):
            hair_parts.append(ch.build_loft_tube(f"StarLock_{sgn}", mats["hair"], [
                (sgn * 0.20, -0.05, HEAD_Z + 0.14), (sgn * 0.245, -0.045, HEAD_Z - 0.02), (sgn * 0.215, -0.04, HEAD_Z - 0.14)
            ], [0.036, 0.038, 0.014], n_seg=10, aspect_y=0.55))
        # Laputa aviator-goggle headband ("HeroTiara" + "TiaraGem")
        gp = [ch.build_loft_tube("GoggleStrap", mats["leather"], [
            (math.sin(u * 2.3) * 0.248, -math.cos(u * 2.3) * 0.228, HEAD_Z + 0.165)
            for u in [i / 18.0 * 2.0 - 1.0 for i in range(19)]
        ], [0.016] * 19, n_seg=8, aspect_y=0.5)]
        gems = []
        for sgn in (-1.0, 1.0):
            gp.append(ch.add_prim("torus", f"GoggleRim_{sgn}", mats["bronze"], loc=(sgn * 0.075, -0.225, HEAD_Z + 0.172), rot=(math.radians(82.0), 0.0, math.radians(-sgn * 14.0)), major_radius=0.052, minor_radius=0.012, major_segments=18, minor_segments=8))
            gems.append(ch.add_prim("sphere", f"GoggleLens_{sgn}", mats["gem"], loc=(sgn * 0.075, -0.226, HEAD_Z + 0.172), scale=(0.044, 0.018, 0.044), segments=12, ring_count=8))
        tiara_obj = ch.join_parts(gp, "HeroTiara")
        gem_obj = ch.join_parts(gems, "TiaraGem")

    hair_obj = ch.join_parts(hair_parts, "HeroHair")
    braids_obj = ch.join_parts(braid_parts, "HeroBraids") if braid_parts else None
    if tiara_obj:
        bpy.ops.object.select_all(action="DESELECT")
        tiara_obj.select_set(True)
        bpy.context.view_layer.objects.active = tiara_obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if gem_obj:
        bpy.ops.object.select_all(action="DESELECT")
        gem_obj.select_set(True)
        bpy.context.view_layer.objects.active = gem_obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return hair_obj, braids_obj, tiara_obj, gem_obj


def _build_male_hair(mats, style="knight"):
    hair_parts = [_build_base_hair_cap(mats, back_drop=0.145, scale_y=0.94)]
    tiara_obj = None
    gem_obj = None

    bang_style = "spiky" if style in ("rogue", "barbarian") else ("tidy" if style in ("baron", "king") else "swept")
    hair_parts.extend(_build_bangs(mats, bang_style, 11))

    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(f"BoySide_{sgn}", mats["hair"], [
            (sgn * 0.20, -0.052, HEAD_Z + 0.14), (sgn * 0.242, -0.046, HEAD_Z + 0.04), (sgn * 0.195, -0.040, HEAD_Z - 0.10)
        ], [0.032, 0.035, 0.010], n_seg=10, aspect_y=0.55))

    for bi in range(9):
        u = (bi / 8.0) * 2.0 - 1.0
        ang = u * 1.12
        sx, cy = math.sin(ang), math.cos(ang)
        hair_parts.append(ch.build_loft_tube(f"BoyNape_{bi}", mats["hair"], [
            (sx * 0.155, 0.135 + cy * 0.060, HEAD_Z + 0.01),
            (sx * 0.180, 0.165 + cy * 0.075, HEAD_Z - 0.10),
            (sx * 0.155, 0.145 + cy * 0.065, HEAD_Z - 0.19 - 0.015 * (bi % 2)),
        ], [0.036, 0.040, 0.012], n_seg=8, aspect_y=0.55))

    if style == "king":
        # Grand Sovereign Crown ("HeroTiara" + "TiaraGem")
        cp = [ch.add_prim("torus", "KingCrownBand", mats["bronze"], loc=(0.0, -0.005, HEAD_Z + 0.210), major_radius=0.205, minor_radius=0.024, major_segments=24, minor_segments=10)]
        gp = []
        for i in range(6):
            a = (i / 6.0) * math.tau - math.pi * 0.5
            px, py = math.cos(a) * 0.202, math.sin(a) * 0.202 - 0.005
            cp.append(ch.add_prim("cone", f"KingSpire_{i}", mats["bronze"], loc=(px, py, HEAD_Z + 0.275), vertices=8, radius1=0.034, radius2=0.008, depth=0.105))
            cp.append(ch.add_prim("sphere", f"KingPearl_{i}", mats["bronze"], loc=(px, py, HEAD_Z + 0.332), radius=0.016, segments=10, ring_count=6))
            gp.append(ch.add_prim("sphere", f"KingGem_{i}", mats["gem"], loc=(px * 1.05, py * 1.05, HEAD_Z + 0.215), radius=0.016, segments=8, ring_count=6))
        tiara_obj = ch.join_parts(cp, "HeroTiara")
        gem_obj = ch.join_parts(gp, "TiaraGem")
    elif style == "goggles":
        gp = [ch.build_loft_tube("GoggleStrap", mats["leather"], [
            (math.sin(u * 2.3) * 0.248, -math.cos(u * 2.3) * 0.228, HEAD_Z + 0.165)
            for u in [i / 18.0 * 2.0 - 1.0 for i in range(19)]
        ], [0.016] * 19, n_seg=8, aspect_y=0.5)]
        gems = []
        for sgn in (-1.0, 1.0):
            gp.append(ch.add_prim("torus", f"GoggleRim_{sgn}", mats["bronze"], loc=(sgn * 0.075, -0.225, HEAD_Z + 0.172), rot=(math.radians(82.0), 0.0, math.radians(-sgn * 14.0)), major_radius=0.052, minor_radius=0.012, major_segments=18, minor_segments=8))
            gems.append(ch.add_prim("sphere", f"GoggleLens_{sgn}", mats["gem"], loc=(sgn * 0.075, -0.226, HEAD_Z + 0.172), scale=(0.044, 0.018, 0.044), segments=12, ring_count=8))
        tiara_obj = ch.join_parts(gp, "HeroTiara")
        gem_obj = ch.join_parts(gems, "TiaraGem")
    elif style == "barbarian":
        hp = [ch.build_loft_tube("HornBand", mats["leather"], [
            (math.sin(u * 2.1) * 0.248, -math.cos(u * 2.1) * 0.228, HEAD_Z + 0.160)
            for u in [i / 16.0 * 2.0 - 1.0 for i in range(17)]
        ], [0.016] * 17, n_seg=8, aspect_y=0.5)]
        for sgn in (-1.0, 1.0):
            hp.append(ch.build_loft_tube(f"CuteHorn_{sgn}", mats["primary_light"], [
                (sgn * 0.21, -0.02, HEAD_Z + 0.16), (sgn * 0.30, -0.05, HEAD_Z + 0.23), (sgn * 0.28, -0.08, HEAD_Z + 0.32)
            ], [0.036, 0.026, 0.008], n_seg=10))
        tiara_obj = ch.join_parts(hp, "HeroTiara")
        gem_obj = ch.add_prim("sphere", "TiaraGem", mats["bronze"], loc=(0.0, -0.232, HEAD_Z + 0.162), radius=0.020, segments=10, ring_count=6)
    elif style == "hood":
        # Cozy rounded Ghibli scout hood covering hair dome
        hood = ch.build_lathe_shell("ScoutHood", mats["cape"], [
            (0.245, HEAD_Z - 0.195),
            (0.282, HEAD_Z - 0.080),
            (0.295, HEAD_Z + 0.040),
            (0.278, HEAD_Z + 0.160),
            (0.225, HEAD_Z + 0.235),
            (0.125, HEAD_Z + 0.272),
            (0.015, HEAD_Z + 0.282),
        ], n_seg=32, scale_y=0.98)
        for v in hood.data.vertices:
            if v.co.y < -0.035 and v.co.z < HEAD_Z + 0.145:
                blend = min(1.0, (-0.035 - v.co.y) / 0.16)
                v.co.y += (0.14 - v.co.y) * 0.72 * blend
                v.co.x *= (1.0 - 0.18 * blend)
        hood.data.update()
        hair_parts.append(hood)
        rim_pts = [(math.sin(a) * 0.238, -math.cos(a) * 0.218 - 0.015, HEAD_Z + 0.045 + math.cos(a) * 0.195) for a in [math.radians(-115 + 230 * i / 18.0) for i in range(19)]]
        hair_parts.append(ch.build_loft_tube("HoodRim", mats["bronze"], rim_pts, [0.014] * 19, n_seg=8))

    hair_obj = ch.join_parts(hair_parts, "HeroHair")
    if tiara_obj:
        bpy.ops.object.select_all(action="DESELECT")
        tiara_obj.select_set(True)
        bpy.context.view_layer.objects.active = tiara_obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if gem_obj:
        bpy.ops.object.select_all(action="DESELECT")
        gem_obj.select_set(True)
        bpy.context.view_layer.objects.active = gem_obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return hair_obj, None, tiara_obj, gem_obj


def _build_arms(mats, upper_key="primary", lower_key="primary", cuff_key="primary_light", glove_key=None, puff_shoulder=False, pauldron_key=None):
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        if puff_shoulder:
            arm_parts.append(ch.add_prim("sphere", f"PuffSh_{side}", mats[upper_key], loc=S, scale=(0.085, 0.078, 0.078), segments=14, ring_count=10))
        if pauldron_key:
            arm_parts.append(ch.add_prim("sphere", f"ArmPauldron_{side}", mats[pauldron_key], loc=S + Vector((sgn * 0.015, 0.0, 0.015)), rot=(0.0, math.radians(-sgn * 16.0), 0.0), scale=(0.095, 0.088, 0.068), segments=14, ring_count=10))
            arm_parts.append(ch.add_prim("torus", f"ArmPauldronRim_{side}", mats["bronze"], loc=S + Vector((sgn * 0.015, 0.0, -0.002)), rot=(0.0, math.radians(-sgn * 16.0), 0.0), major_radius=0.090, minor_radius=0.010, major_segments=16, minor_segments=8))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"UpperArm_{side}", mats[upper_key], pts_u, [0.070, 0.064, 0.058, 0.054, 0.050], n_seg=14))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        lmat = mats[glove_key] if glove_key else mats[lower_key]
        arm_parts.append(ch.build_loft_tube(f"LowerArm_{side}", lmat, pts_l, [0.050, 0.048, 0.046, 0.044, 0.042], n_seg=14))
        cuff_dir = (W - E).normalized()
        arm_parts.append(ch.build_loft_tube(f"WristCuff_{side}", mats[cuff_key], [W - cuff_dir * 0.032, W - cuff_dir * 0.004], [0.050, 0.048], n_seg=14))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats[glove_key] if glove_key else mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"HandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"FIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"FMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"FThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_legs(mats, mode="boots_and_skin", trouser_key="primary_light", boot_key="leather", trim_key="bronze"):
    leg_parts = []
    if mode == "trousers":
        leg_parts.append(ch.add_prim("sphere", "HipBridge", mats[trouser_key], loc=(0.0, 0.0, 0.635), scale=(0.185, 0.145, 0.095), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        boot_h = 0.33 if mode != "short_shoes" else 0.18
        if mode == "trousers":
            leg_parts.append(ch.build_loft_tube(f"Leg_{side}", mats[trouser_key], [(lx, 0.0, 0.67), (lx, 0.0, 0.50), (lx, 0.0, 0.34)], [0.096, 0.086, 0.076], n_seg=16))
        else:
            leg_bot = max(0.14, boot_h - 0.04)
            leg_parts.append(ch.build_loft_tube(f"Leg_{side}", mats["skin"], [(lx, 0.0, 0.60), (lx, 0.0, (0.60 + leg_bot) * 0.5), (lx, 0.0, leg_bot)], [0.082, 0.070, 0.062], n_seg=16))
        leg_parts.append(ch.add_prim("torus", f"BootCuff_{side}", mats[trim_key if mode == "short_shoes" else "primary_light"], loc=(lx, 0.0, boot_h + 0.01), major_radius=0.074, minor_radius=0.016, major_segments=18, minor_segments=8))
        leg_parts.append(ch.build_loft_tube(f"BootShaft_{side}", mats[boot_key], [(lx, 0.0, boot_h), (lx, 0.0, 0.18), (lx, -0.006, 0.085)], [0.075, 0.072, 0.076], n_seg=18))
        leg_parts.append(ch.add_prim("sphere", f"BootToe_{side}", mats[boot_key], loc=(lx, -0.074, 0.068), scale=(0.076, 0.110, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"BootSoleR_{side}", mats[boot_key], loc=(lx, 0.0, 0.022), vertices=18, radius=0.078, depth=0.044))
        leg_parts.append(ch.add_prim("cyl", f"BootSoleF_{side}", mats[boot_key], loc=(lx, -0.074, 0.022), vertices=18, radius=0.076, depth=0.044))
        leg_parts.append(ch.add_prim("torus", f"BootTrim_{side}", mats[trim_key], loc=(lx, 0.0, boot_h - 0.02), major_radius=0.078, minor_radius=0.010, major_segments=18, minor_segments=8))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def _build_torso(mats, silhouette="skirt", belt_key="leather"):
    tp = [ch.add_prim("cyl", "Neck", mats["skin"], loc=(0.0, 0.0, 1.135), vertices=18, radius=0.078, depth=0.145)]
    if silhouette == "ballgown":
        profile = [
            (0.355, 0.255), (0.340, 0.340), (0.305, 0.450), (0.255, 0.580), (0.200, 0.710),
            (0.152, 0.805), (0.168, 0.890), (0.184, 0.970), (0.172, 1.045), (0.132, 1.090), (0.082, 1.100),
        ]
        tp.append(ch.build_lathe_shell("GownBody", mats["primary"], profile, n_seg=34, scale_y=0.88))
        for si in range(22):
            a = math.tau * si / 22.0
            tp.append(ch.add_prim("sphere", f"GownRuffle_{si}", mats["primary_light"], loc=(math.cos(a) * 0.350, math.sin(a) * 0.350 * 0.88, 0.260), radius=0.042, segments=10, ring_count=6))
        tp.append(ch.add_prim("torus", "GownWaistRibbon", mats["hairband"], loc=(0.0, 0.0, 0.805), scale=(1.0, 0.86, 1.0), major_radius=0.162, minor_radius=0.024, major_segments=28, minor_segments=10))
        tp.append(ch.add_prim("sphere", "GownChestGem", mats["gem"], loc=(0.0, -0.170, 0.995), scale=(0.024, 0.014, 0.028), segments=10, ring_count=8))

    elif silhouette == "witch_dress":
        profile = [
            (0.310, 0.380), (0.292, 0.460), (0.256, 0.560), (0.214, 0.670), (0.168, 0.770),
            (0.156, 0.820), (0.172, 0.900), (0.184, 0.975), (0.176, 1.045), (0.142, 1.090), (0.082, 1.100),
        ]
        tp.append(ch.build_lathe_shell("WitchDress", mats["primary"], profile, n_seg=32, scale_y=0.86))
        for ci in range(12):
            a = math.tau * ci / 12.0
            tp.append(ch.add_prim("sphere", f"PeterPan_{ci}", mats["primary_light"], loc=(math.cos(a) * 0.132, math.sin(a) * 0.114, 1.080), scale=(0.044, 0.040, 0.016), segments=10, ring_count=6))
        tp.append(ch.add_prim("torus", "WitchSash", mats["hairband"], loc=(0.0, 0.0, 0.800), scale=(1.0, 0.86, 1.0), major_radius=0.166, minor_radius=0.026, major_segments=28, minor_segments=10))
        tp.append(ch.add_prim("sphere", "WitchMoonCharm", mats["bronze"], loc=(0.0, -0.164, 0.785), radius=0.024, segments=10, ring_count=8))

    elif silhouette == "valkyrie_plate":
        profile = [
            (0.265, 0.480), (0.252, 0.550), (0.218, 0.660), (0.172, 0.780), (0.160, 0.825),
            (0.184, 0.915), (0.200, 0.985), (0.186, 1.050), (0.145, 1.092), (0.084, 1.100),
        ]
        tp.append(ch.build_lathe_shell("ValkTunic", mats["primary"], profile, n_seg=32, scale_y=0.85))
        tp.append(ch.add_prim("sphere", "ValkBreastplate", mats["primary_light"], loc=(0.0, -0.025, 0.960), scale=(0.185, 0.155, 0.125), segments=20, ring_count=12))
        tp.append(ch.add_prim("torus", "ValkBelt", mats["bronze"], loc=(0.0, 0.0, 0.805), scale=(1.0, 0.85, 1.0), major_radius=0.168, minor_radius=0.024, major_segments=28, minor_segments=10))
        tp.append(ch.add_prim("sphere", "ValkChestGem", mats["gem"], loc=(0.0, -0.182, 0.980), scale=(0.024, 0.014, 0.032), segments=10, ring_count=8))

    elif silhouette in ("ranger_tunic", "paladin_plate", "king_mantle", "guard_coat", "sky_suit", "baron_suit", "rogue_vest", "barbarian_fur", "wizard_robe"):
        bot_z = 0.390 if silhouette == "wizard_robe" else 0.565
        bot_r = 0.295 if silhouette == "wizard_robe" else (0.242 if silhouette in ("guard_coat", "king_mantle", "baron_suit") else 0.228)
        profile = [
            (bot_r, bot_z), (bot_r * 0.94, bot_z + 0.08), (0.202, 0.700), (0.170, 0.795),
            (0.186, 0.885), (0.200, 0.965), (0.188, 1.045), (0.148, 1.090), (0.086, 1.100),
        ]
        tp.append(ch.build_lathe_shell("CoatTunic", mats["primary"], profile, n_seg=32, scale_y=0.84))

        if silhouette == "paladin_plate":
            tp.append(ch.add_prim("sphere", "PaladinCuirass", mats["primary_light"], loc=(0.0, -0.022, 0.955), scale=(0.202, 0.162, 0.130), segments=20, ring_count=12))
            tp.append(ch.add_prim("cube", "PaladinCrossV", mats["bronze"], loc=(0.0, -0.182, 0.965), scale=(0.026, 0.016, 0.130)))
            tp.append(ch.add_prim("cube", "PaladinCrossH", mats["bronze"], loc=(0.0, -0.182, 0.985), scale=(0.105, 0.016, 0.024)))
        elif silhouette == "king_mantle":
            tp.append(ch.add_prim("torus", "KingErmineCollar", mats["primary_light"], loc=(0.0, 0.0, 1.065), scale=(1.05, 0.90, 1.0), major_radius=0.175, minor_radius=0.042, major_segments=24, minor_segments=10))
            tp.append(ch.add_prim("sphere", "KingBrooch", mats["bronze"], loc=(0.0, -0.185, 0.995), radius=0.036, segments=12, ring_count=8))
            tp.append(ch.add_prim("sphere", "KingGem", mats["gem"], loc=(0.0, -0.212, 0.995), radius=0.020, segments=10, ring_count=8))
        elif silhouette == "ranger_tunic":
            # Cozy knitted scarf + diagonal leather satchel strap
            tp.append(ch.add_prim("torus", "RangerScarf", mats["cape"], loc=(0.0, 0.0, 1.078), scale=(1.0, 0.88, 1.0), major_radius=0.128, minor_radius=0.036, major_segments=24, minor_segments=10))
            tp.append(ch.build_loft_tube("ScarfTail", mats["cape"], [(0.06, -0.12, 1.06), (0.09, -0.175, 0.96), (0.11, -0.185, 0.85)], [0.034, 0.030, 0.018], n_seg=8, aspect_y=0.5))
            tp.append(ch.build_loft_tube("SatchelStrap", mats["leather"], [(0.13, -0.12, 1.07), (0.0, -0.175, 0.93), (-0.17, -0.10, 0.78)], [0.020, 0.020, 0.020], n_seg=8, aspect_y=0.4))
            tp.append(ch.add_prim("sphere", "SatchelBag", mats["leather"], loc=(-0.185, 0.02, 0.740), scale=(0.052, 0.072, 0.072), segments=12, ring_count=8))
        elif silhouette == "baron_suit":
            tp.append(ch.add_prim("sphere", "BaronWaistcoat", mats["primary_light"], loc=(0.0, -0.045, 0.920), scale=(0.145, 0.145, 0.130), segments=16, ring_count=10))
            tp.append(ch.add_prim("cone", "BaronCravat", mats["primary_light"], loc=(0.0, -0.168, 1.020), rot=(math.radians(170.0), 0.0, 0.0), vertices=10, radius1=0.044, radius2=0.012, depth=0.110))
            tp.append(ch.add_prim("sphere", "BaronGemPin", mats["gem"], loc=(0.0, -0.178, 1.052), radius=0.016, segments=10, ring_count=8))
        elif silhouette == "sky_suit":
            tp.append(ch.add_prim("sphere", "LaputaArmorChest", mats["primary_light"], loc=(0.0, -0.025, 0.960), scale=(0.188, 0.156, 0.120), segments=18, ring_count=10))
            tp.append(ch.add_prim("torus", "LaputaCoreRing", mats["bronze"], loc=(0.0, -0.178, 0.975), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.036, minor_radius=0.009, major_segments=18, minor_segments=8))
            tp.append(ch.add_prim("sphere", "LaputaStoneCore", mats["gem"], loc=(0.0, -0.184, 0.975), scale=(0.026, 0.014, 0.032), segments=12, ring_count=8))
        elif silhouette == "barbarian_fur":
            tp.append(ch.add_prim("torus", "BarbFurMantle", mats["primary_light"], loc=(0.0, 0.0, 1.045), scale=(1.1, 0.92, 1.0), major_radius=0.182, minor_radius=0.046, major_segments=24, minor_segments=10))
        elif silhouette == "guard_coat":
            for bz in (0.99, 0.92, 0.85):
                for bx in (-0.045, 0.045):
                    tp.append(ch.add_prim("sphere", f"CoatBtn_{bx}_{bz}", mats["bronze"], loc=(bx, -0.172, bz), radius=0.013, segments=8, ring_count=6))
        elif silhouette == "rogue_vest":
            tp.append(ch.add_prim("torus", "RogueCowl", mats["cape"], loc=(0.0, 0.0, 1.068), scale=(1.05, 0.90, 1.0), major_radius=0.145, minor_radius=0.038, major_segments=24, minor_segments=10))

        tp.append(ch.add_prim("torus", "MainBelt", mats[belt_key], loc=(0.0, 0.0, 0.798), scale=(1.0, 0.85, 1.0), major_radius=0.172, minor_radius=0.025, major_segments=28, minor_segments=10))
        tp.append(ch.add_prim("cube", "BeltBuckle", mats["bronze"], loc=(0.0, -0.160, 0.798), scale=(0.060, 0.022, 0.052)))

    return ch.join_parts(tp, "HeroTorso")


ROSTER_SPECS = [
    # 7 Female Outfits
    {
        "out": ("heroes_female", "Medieval.glb"), "gender": "female", "hair": "braid_crown",
        "torso": "valkyrie_plate", "cape": (True, 1.06, 0.50, 0.14, 0.25, True, False),
        "arms": ("primary", "primary_light", "bronze", "primary_light", False, "primary_light"),
        "legs": ("boots_and_skin", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.20, 0.46, 0.82), "primary_light": (0.90, 0.91, 0.95), "hair": (0.94, 0.78, 0.36)},
    },
    {
        "out": ("heroes_female", "Witch.glb"), "gender": "female", "hair": "wavy_bob",
        "torso": "witch_dress", "cape": (True, 1.06, 0.42, 0.14, 0.24, True, False),
        "arms": ("primary", "primary", "primary_light", None, True, None),
        "legs": ("short_shoes", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.24, 0.22, 0.44), "cape": (0.46, 0.22, 0.52), "hairband": (0.86, 0.28, 0.34), "hair": (0.42, 0.25, 0.17)},
    },
    {
        "out": ("heroes_female", "Formal.glb"), "gender": "female", "hair": "princess_updo",
        "torso": "ballgown", "cape": (True, 1.06, 0.62, 0.12, 0.28, True, False),
        "arms": ("primary", "primary_light", "bronze", "primary_light", True, None),
        "legs": ("short_shoes", "primary_light", "primary_light", "bronze"),
        "colors": {"primary": (0.28, 0.52, 0.86), "primary_light": (0.98, 0.95, 0.90), "hair": (0.95, 0.80, 0.42)},
    },
    {
        "out": ("heroes_female", "Adventurer.glb"), "gender": "female", "hair": "ponytail",
        "torso": "ranger_tunic", "cape": (False,),
        "arms": ("primary", "primary_light", "leather", None, False, None),
        "legs": ("trousers", "leather", "leather", "bronze"),
        "colors": {"primary": (0.26, 0.58, 0.40), "cape": (0.82, 0.42, 0.28), "hair": (0.64, 0.36, 0.20)},
    },
    {
        "out": ("heroes_female", "Punk.glb"), "gender": "female", "hair": "spiky_bob",
        "torso": "rogue_vest", "cape": (True, 1.06, 0.44, 0.13, 0.21, True, False),
        "arms": ("primary", "leather", "bronze", "leather", False, None),
        "legs": ("boots_and_skin", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.34, 0.24, 0.48), "cape": (0.68, 0.24, 0.38), "hair": (0.24, 0.20, 0.34)},
    },
    {
        "out": ("heroes_female", "Soldier.glb"), "gender": "female", "hair": "twin_buns",
        "torso": "guard_coat", "cape": (False,),
        "arms": ("primary", "primary", "bronze", "leather", False, "bronze"),
        "legs": ("trousers", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.24, 0.44, 0.66), "primary_light": (0.94, 0.90, 0.82), "hair": (0.52, 0.32, 0.20)},
    },
    {
        "out": ("heroes_female", "SciFi.glb"), "gender": "female", "hair": "starlight_goggles",
        "torso": "sky_suit", "cape": (True, 1.06, 0.46, 0.13, 0.22, True, False),
        "arms": ("primary", "primary_light", "bronze", "primary_light", False, "primary_light"),
        "legs": ("trousers", "primary", "primary_light", "bronze"),
        "colors": {"primary": (0.24, 0.56, 0.84), "primary_light": (0.94, 0.95, 0.96), "hair": (0.76, 0.82, 0.96)},
    },
    # 6 Male Outfits
    {
        "out": ("heroes_male", "KnightCharacter.glb"), "gender": "male", "hair": "knight",
        "torso": "paladin_plate", "cape": (True, 1.06, 0.50, 0.14, 0.25, True, False),
        "arms": ("primary_light", "primary_light", "bronze", "primary_light", False, "primary_light"),
        "legs": ("trousers", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.22, 0.46, 0.78), "primary_light": (0.86, 0.88, 0.92), "hair": (0.48, 0.30, 0.18)},
    },
    {
        "out": ("heroes_male", "King.glb"), "gender": "male", "hair": "king",
        "torso": "king_mantle", "cape": (True, 1.06, 0.58, 0.16, 0.30, True, True),
        "arms": ("primary", "primary", "bronze", None, True, None),
        "legs": ("trousers", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.64, 0.18, 0.26), "cape": (0.58, 0.14, 0.22), "primary_light": (0.97, 0.95, 0.90), "hair": (0.84, 0.68, 0.34)},
    },
    {
        "out": ("heroes_male", "Adventurer.glb"), "gender": "male", "hair": "swept",
        "torso": "ranger_tunic", "cape": (False,),
        "arms": ("primary", "skin", "leather", None, False, None),
        "legs": ("trousers", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.26, 0.56, 0.38), "cape": (0.80, 0.40, 0.24), "hair": (0.54, 0.32, 0.18)},
    },
    {
        "out": ("heroes_male", "Punk.glb"), "gender": "male", "hair": "rogue",
        "torso": "rogue_vest", "cape": (True, 1.06, 0.46, 0.14, 0.22, True, False),
        "arms": ("primary_light", "leather", "bronze", "leather", False, None),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.26, 0.24, 0.42), "cape": (0.62, 0.22, 0.34), "hair": (0.24, 0.22, 0.30)},
    },
    {
        "out": ("heroes_male", "Suit.glb"), "gender": "male", "hair": "baron",
        "torso": "baron_suit", "cape": (False,),
        "arms": ("primary", "primary", "primary_light", None, False, None),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.22, 0.30, 0.52), "primary_light": (0.96, 0.93, 0.86), "hair": (0.44, 0.28, 0.18)},
    },
    {
        "out": ("heroes_male", "Swat.glb"), "gender": "male", "hair": "goggles",
        "torso": "sky_suit", "cape": (False,),
        "arms": ("primary", "primary", "leather", "leather", False, "bronze"),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.28, 0.46, 0.62), "primary_light": (0.88, 0.86, 0.80), "hair": (0.48, 0.32, 0.20)},
    },
    # 4 Legacy Characters
    {
        "out": ("characters", "Barbarian.glb"), "gender": "male", "hair": "barbarian",
        "torso": "barbarian_fur", "cape": (False,),
        "arms": ("primary_light", "skin", "leather", None, False, None),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.68, 0.34, 0.22), "primary_light": (0.92, 0.86, 0.76), "hair": (0.82, 0.52, 0.22)},
    },
    {
        "out": ("characters", "Knight.glb"), "gender": "male", "hair": "knight",
        "torso": "paladin_plate", "cape": (True, 1.06, 0.48, 0.14, 0.24, True, False),
        "arms": ("primary_light", "primary_light", "bronze", "primary_light", False, "primary_light"),
        "legs": ("trousers", "primary_light", "leather", "bronze"),
        "colors": {"primary": (0.26, 0.48, 0.76), "primary_light": (0.88, 0.89, 0.92), "hair": (0.48, 0.30, 0.18)},
    },
    {
        "out": ("characters", "Mage.glb"), "gender": "male", "hair": "swept",
        "torso": "wizard_robe", "cape": (True, 1.06, 0.56, 0.14, 0.26, True, False),
        "arms": ("primary", "primary", "bronze", None, True, None),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.34, 0.26, 0.64), "cape": (0.24, 0.42, 0.78), "hair": (0.86, 0.86, 0.92)},
    },
    {
        "out": ("characters", "Rogue_Hooded.glb"), "gender": "male", "hair": "hood",
        "torso": "rogue_vest", "cape": (True, 1.06, 0.54, 0.14, 0.26, True, False),
        "arms": ("primary", "leather", "bronze", "leather", False, None),
        "legs": ("trousers", "primary", "leather", "bronze"),
        "colors": {"primary": (0.24, 0.46, 0.36), "cape": (0.20, 0.38, 0.30), "hair": (0.36, 0.24, 0.16)},
    },
]


def build_roster_model(spec):
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials() if spec["gender"] == "female" else rboy.create_boy_materials()
    for mk, col in spec.get("colors", {}).items():
        if mk in mats:
            _set_mat_color(mats[mk], col)
        elif mk == "secondary":
            _set_mat_color(mats["leather"], col)

    head_obj = ch.build_cute_head_and_face(mats) if spec["gender"] == "female" else rboy.build_chibi_boy_head_and_face(mats)
    if spec["gender"] == "female":
        hair_obj, braids_obj, tiara_obj, gem_obj = _build_female_hair(mats, spec["hair"])
    else:
        hair_obj, braids_obj, tiara_obj, gem_obj = _build_male_hair(mats, spec["hair"])

    torso_obj = _build_torso(mats, spec["torso"])
    cape_obj, cape_border_obj = (None, None)
    if spec["cape"][0]:
        _, tz, ln, tw, bw, wb, fc = spec["cape"]
        cape_obj, cape_border_obj = _make_cape(mats, tz, ln, tw, bw, with_border=wb, fur_collar=fc)

    u_k, l_k, c_k, g_k, pf, pk = spec["arms"]
    arms_obj = _build_arms(mats, u_k, l_k, c_k, g_k, pf, pk)

    l_mode, tr_k, bt_k, tm_k = spec["legs"]
    legs_obj = _build_legs(mats, l_mode, tr_k, bt_k, tm_k)

    mesh_objs = {
        "head": head_obj,
        "hair": hair_obj,
        "braids": braids_obj,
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
    out_folder, out_file = spec["out"]
    stem = os.path.splitext(out_file)[0]
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in mesh_objs.values() if o is not None],
        img_name=f"Ghibli_{out_folder}_{stem}_AO",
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
    print(f"[GHIBLI_ROSTER] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def render_roster_group_preview(title, glb_paths, out_png):
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
    world = bpy.data.worlds.new("RosterWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*ch.srgb_to_lin((0.90, 0.93, 0.97)), 1.0)
        bg.inputs["Strength"].default_value = 0.88
    floor_mat = ch.make_mat("PreviewFloor", (0.84, 0.87, 0.91), roughness=0.60, metallic=0.02)
    ch.add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.10), scale=(24.0, 12.0, 0.20))

    n = len(glb_paths)
    spacing = 1.32
    start_x = -0.5 * (n - 1) * spacing
    for idx, gp in enumerate(glb_paths):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=gp)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"Char_{idx}", None)
        ch.link_obj(wrap)
        for r in roots:
            r.parent = wrap
        wrap.location = (start_x + idx * spacing, 0.0, 0.0)
        wrap.rotation_euler = (0.0, 0.0, math.radians(-14.0 if idx % 2 == 0 else 12.0))
        for o in imported:
            if o.type == "ARMATURE" and o.animation_data:
                for trk in o.animation_data.nla_tracks:
                    trk.mute = (trk.name != "Idle")
    bpy.context.scene.frame_set(4)

    for nm, loc, rot, energy, col in [
        ("KeyLight", (4.0, -7.0, 5.5), (math.radians(52), 0, math.radians(24)), 520.0, (1.0, 0.97, 0.92)),
        ("FillLight", (-5.0, -4.0, 3.8), (math.radians(60), 0, math.radians(-48)), 240.0, (0.85, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 4.5
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        ch.link_obj(lobj)

    cam_data = bpy.data.cameras.new("RosterCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("RosterCam", cam_data)
    ch.link_obj(cam_obj)
    dist = max(5.2, n * 1.15)
    cam_obj.location = Vector((0.0, -dist, 1.25))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 0.85)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.resolution_x = 1600
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_ROSTER] Saved {title} preview: {out_png}")


def main():
    only_filter = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_filter = sys.argv[idx + 1]

    built = []
    for spec in ROSTER_SPECS:
        tag = f"{spec['out'][0]}/{spec['out'][1]}"
        if only_filter and only_filter not in tag:
            continue
        p = build_roster_model(spec)
        built.append((spec["out"][0], p))

    if (not only_filter) and ("--no-preview" not in sys.argv):
        fem_paths = [os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "RoyalHeroine.glb")] + [p for f, p in built if f == "heroes_female"]
        male_paths = [os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "RoyalHero.glb")] + [p for f, p in built if f == "heroes_male"]
        char_paths = [p for f, p in built if f == "characters"]
        render_roster_group_preview("FemaleRoster", fem_paths, os.path.join(TMP_DIR, "roster_female_preview.png"))
        render_roster_group_preview("MaleRoster", male_paths, os.path.join(TMP_DIR, "roster_male_preview.png"))
        render_roster_group_preview("LegacyCharsRoster", char_paths, os.path.join(TMP_DIR, "roster_characters_preview.png"))


if __name__ == "__main__":
    main()
