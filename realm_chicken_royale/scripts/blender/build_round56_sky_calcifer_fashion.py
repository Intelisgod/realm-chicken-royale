# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 56 Studio Ghibli Sky-Captain & Calcifer Hearth Fashion Pack (Blender 5.3.1 OptiX)

Builds & exports all 8 brand-new Studio Ghibli 3D fashion, chicken costume & pony hairstyle GLBs
with NVIDIA OptiX GPU Ambient Occlusion baking (multiply_into_albedo=False, baseColorTex=0, nullMatPrims=0):
  1. assets/models/heroes_female/SheetaSkyCaptain.glb        — 23rd Female Outfit (21 HeroRig anims)
  2. assets/models/heroes_male/CalciferForgeSmith.glb        — 22nd Male Outfit (21 HeroRig anims)
  3. assets/models/custom/acc_head_calcifer_ember_crown.glb  — 30th Hero Headgear (Calcifer_* untinted)
  4. assets/models/custom/acc_back_airship_propeller_pack.glb— 30th Hero Back Acc (Pack_* untinted, flush spine_03)
  5. assets/models/custom/chicken_outfit_sky_pilot.glb       — 10th Plush Chicken Costume (full crown cover, open face)
  6. assets/models/custom/chicken_outfit_calcifer_hoodie.glb — 11th Plush Chicken Costume (full crown cover, open face)
  7. assets/models/custom/mount_hair_calcifer_tuft.glb       — 7th Dwarf Pony Hairstyle (ears/eyes/horn clear)
  8. assets/models/custom/mount_hair_sky_braids.glb          — 8th Dwarf Pony Hairstyle (ears/eyes/horn clear)

R4-safe: ALL preview renders are written ONLY to %TEMP%/r56_previews/.
NEVER opens a visible GUI — always invoke via:
  blender.exe -b --factory-startup --python build_round56_sky_calcifer_fashion.py
"""

import math
import os
import sys
import tempfile
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils
import build_royal_heroine as rh
import build_cute_chibi_heroine as ch
import build_royal_hero as rboy
import build_ghibli_chibi_roster as roster
import build_ghibli_cosmetics_weapons as gcw
import build_chicken_festive_outfits as cfo
import build_ghibli_mounts as gmounts

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
MOUNTS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "mounts")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r56_previews")
os.makedirs(PREVIEW_DIR, exist_ok=True)

HEAD_Z = 1.385


# ===========================================================================
# Shared Export Helpers
# ===========================================================================
def _set_mat_emissive(mat, srgb, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        er, eg, eb = ch.srgb_to_lin(srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength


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
    print(f"[ROUND56] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


# ===========================================================================
# 1. heroes_female/SheetaSkyCaptain.glb — 23rd Female Outfit
# ===========================================================================
def _build_aviator_cuff_arms(mats):
    """Build chibi female arms matching roster._build_arms joint coords with bold flared aviator cuffs."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        # Puffed royal cobalt sky-captain upper sleeve + brass shoulder epaulette ridge
        arm_parts.append(ch.add_prim("sphere", f"SkyPuffSh_{side}", mats["primary"], loc=S, scale=(0.088, 0.082, 0.082), segments=14, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"SkyUpperArm_{side}", mats["primary"], pts_u, [0.072, 0.066, 0.059, 0.055, 0.052], n_seg=14))
        # Cream tailored forearm sleeve with crisp brass elbow-band
        cuff_dir = (W - E).normalized()
        arm_parts.append(ch.build_loft_tube(f"SkyElbowTrim_{side}", mats["bronze"], [E - cuff_dir * 0.012, E + cuff_dir * 0.010], [0.056, 0.054], n_seg=14))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"SkyLowerArm_{side}", mats["primary_light"], pts_l, [0.050, 0.049, 0.048, 0.046, 0.044], n_seg=14))
        # Bold flared cognac-leather & brass aviator gauntlets/cuffs!
        arm_parts.append(ch.build_loft_tube(
            f"SkyAviatorCuff_{side}", mats["leather"],
            [W - cuff_dir * 0.072, W - cuff_dir * 0.040, W - cuff_dir * 0.005],
            [0.062, 0.055, 0.050], n_seg=14,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"SkyAviatorCuffTrim_{side}", mats["bronze"],
            [W - cuff_dir * 0.075, W - cuff_dir * 0.060],
            [0.065, 0.063], n_seg=14,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"SkyAviatorWristTrim_{side}", mats["bronze"],
            [W - cuff_dir * 0.016, W - cuff_dir * 0.002],
            [0.052, 0.050], n_seg=14,
        ))
        # Cute chibi hands & fingers matching exact HeroRig finger bones
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"SkyHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"SkyFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"SkyFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"SkyFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def build_sheeta_sky_captain_female():
    """1. heroes_female/SheetaSkyCaptain.glb — Laputa Royal Sky-Captain cream & cobalt brass-buttoned jacket dress, crimson-gold capelet, sky-crystal choker & golden-chestnut twin braids."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Laputa Royal Sky-Captain palette: deep cobalt officer blue, sunlit cloud-cream jacket lapels & petticoat, crimson-gold shoulder capelet, cognac aviator leather, golden-chestnut hair, glowing Volucite sky-crystal!
    roster._set_mat_color(mats["primary"], (0.16, 0.34, 0.68), roughness=0.48, metallic=0.06)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.95, 0.85), roughness=0.56, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.20, 0.22), roughness=0.48, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.44, 0.24, 0.13), roughness=0.50, metallic=0.06)
    roster._set_mat_color(mats["bronze"], (0.96, 0.78, 0.26), roughness=0.24, metallic=0.82)
    roster._set_mat_color(mats["hair"], (0.58, 0.34, 0.16), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.44, 0.25, 0.12), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.24, 0.90, 1.0), roughness=0.12, metallic=0.18)
    _set_mat_emissive(mats["gem"], (0.20, 0.88, 1.0), 1.65)

    head_obj = ch.build_cute_head_and_face(mats)

    # Flowing warm golden-chestnut hair cap + parted Ghibli bangs + cheek-framing locks
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.145, scale_y=0.98)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"SheetaSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.204, -0.052, HEAD_Z + 0.080),
                (sgn * 0.232, -0.046, HEAD_Z - 0.045),
                (sgn * 0.204, -0.036, HEAD_Z - 0.155),
            ],
            [0.044, 0.042, 0.022], n_seg=12, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Signature flowing golden-chestnut twin braids (tucked slightly forward along front/side shoulders so back packs & propellers have 100% clearance!)
    braid_parts = []
    for sgn in (-1.0, 1.0):
        # Upper ribbon bow & brass pin anchoring each twin braid behind ear
        braid_parts.append(ch.add_prim(
            "torus", f"SheetaTopTie_{sgn}", mats["cape"],
            loc=(sgn * 0.205, 0.028, HEAD_Z - 0.055),
            rot=(math.radians(24), math.radians(sgn * -20), 0.0),
            major_radius=0.040, minor_radius=0.014, major_segments=14, minor_segments=8,
        ))
        for bi in range(7):
            t = bi / 6.0
            bx = sgn * (0.205 + math.sin(t * math.pi * 0.85) * 0.042)
            by = 0.026 + t * 0.014 + (0.010 if bi % 2 == 0 else -0.010)
            bz = HEAD_Z - 0.080 - t * 0.295
            r_b = 0.048 - t * 0.010
            braid_parts.append(ch.add_prim(
                "sphere", f"SheetaBraid_{sgn}_{bi}", mats["hair"],
                loc=(bx, by, bz),
                rot=(0.0, math.radians(sgn * (14 if bi % 2 == 0 else -14)), 0.0),
                scale=(r_b, r_b * 0.90, r_b * 1.12),
                segments=12, ring_count=8,
            ))
        # Crimson-and-gold braid tip bow + soft brush tail
        tx, ty, tz = sgn * 0.228, 0.040, HEAD_Z - 0.375
        braid_parts.append(ch.add_prim("torus", f"SheetaEndTie_{sgn}", mats["cape"], loc=(tx, ty, tz), major_radius=0.032, minor_radius=0.013, major_segments=14, minor_segments=8))
        braid_parts.append(ch.add_prim("sphere", f"SheetaEndBead_{sgn}", mats["bronze"], loc=(tx, ty - 0.028, tz), radius=0.014, segments=10, ring_count=6))
        braid_parts.append(ch.add_prim("cone", f"SheetaEndTuft_{sgn}", mats["hair"], loc=(tx, ty, tz - 0.042), rot=(math.radians(180), 0.0, 0.0), radius1=0.030, radius2=0.008, depth=0.068, vertices=12))
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Delicate royal crimson-and-brass Laputa sky-captain brow ribbon + winged brass crest ("HeroTiara" + "TiaraGem")
    # Sits proudly outside HairCapDome (rx=0.252, ry=0.242, arc +-104 deg so zero poke-through at rear!)
    t_parts = [
        ch.build_loft_tube("SheetaRibbonBand", mats["cape"], [
            (math.sin(a) * 0.252, -math.cos(a) * 0.240, HEAD_Z + 0.142)
            for a in [math.radians(-104 + 208 * i / 18.0) for i in range(19)]
        ], [0.016] * 19, n_seg=8, aspect_y=0.55),
        ch.add_prim("sphere", "SheetaCrestFrame", mats["bronze"], loc=(0.0, -0.246, HEAD_Z + 0.146), scale=(0.042, 0.016, 0.036), segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.build_loft_tube(f"SheetaBrowWing_{sgn}", mats["bronze"], [
            (sgn * 0.034, -0.242, HEAD_Z + 0.146),
            (sgn * 0.088, -0.222, HEAD_Z + 0.168),
            (sgn * 0.132, -0.184, HEAD_Z + 0.188),
        ], [0.012, 0.016, 0.006], n_seg=8, aspect_y=0.45))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.256, HEAD_Z + 0.146), scale=(0.024, 0.015, 0.028), segments=12, ring_count=8)

    # Cream & Cobalt Brass-Buttoned Sky-Captain Jacket Dress + Crimson-Gold Shoulder Capelet + Luminous Sky-Crystal Choker!
    t_mesh = [
        ch.build_lathe_shell("SheetaNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        # Cobalt tailored sky-captain coat-dress body with crisp A-line pleated flare
        ch.build_lathe_shell("SheetaJacketDress", mats["primary"], [
            (0.116, 1.095),
            (0.182, 1.032),
            (0.192, 0.920),
            (0.174, 0.812),
            (0.238, 0.680),
            (0.308, 0.525),
            (0.344, 0.420),
            (0.332, 0.398),
        ], n_seg=32, scale_y=0.89),
        # Contoured sunlit-cream double-breasted officer jacket front panel hugging bodice cleanly!
        ch.build_contoured_cloth_panel(
            "SheetaCreamPlastron", mats["primary_light"],
            [(0.176, 1.045), (0.184, 1.020), (0.193, 0.920), (0.176, 0.815)],
            ang_start_deg=-34.0, ang_end_deg=34.0, scale_y=0.89,
            r_inner_pad=-0.003, thickness=0.015, n_arc=12, hem_round_deg=4.0,
        ),
        # Contoured cream center pleated skirt panel echoing the officer jacket lines!
        ch.build_contoured_cloth_panel(
            "SheetaCreamSkirtInset", mats["primary_light"],
            [(0.176, 0.808), (0.239, 0.680), (0.309, 0.525), (0.338, 0.430)],
            ang_start_deg=-24.0, ang_end_deg=24.0, scale_y=0.89,
            r_inner_pad=-0.003, thickness=0.014, n_arc=10, hem_round_deg=5.0,
        ),
        # Crimson-gold royal officer shoulder capelet wrapping upper torso & shoulders!
        ch.build_contoured_cloth_panel(
            "SheetaShoulderCapelet", mats["cape"],
            [(0.124, 1.088), (0.190, 1.032), (0.205, 0.960)],
            ang_start_deg=28.0, ang_end_deg=332.0, scale_y=0.90,
            r_inner_pad=-0.002, thickness=0.018, n_arc=24, hem_round_deg=4.0,
        ),
        # Burnished gold trim edging ONLY the open crimson shoulder capelet (ang 30..330 deg — never cuts across white button plastron!)
        ch.build_loft_tube("SheetaCapeletGoldRim", mats["bronze"], [
            (math.sin(math.radians(a)) * 0.218, -math.cos(math.radians(a)) * 0.218 * 0.90, 0.962)
            for a in [30.0 + 300.0 * i / 24.0 for i in range(25)]
        ], [0.011] * 25, n_seg=8, aspect_y=0.75),
        ch.add_prim("torus", "SheetaCollarBand", mats["primary"], loc=(0.0, 0.0, 1.084), scale=(1.0, 0.91, 0.85), major_radius=0.118, minor_radius=0.022, major_segments=26, minor_segments=10),
        # Luminous Laputa Sky-Crystal Choker + prominent faceted glowing Volucite teardrop amulet!
        ch.add_prim("torus", "SheetaChokerCord", mats["bronze"], loc=(0.0, -0.006, 1.096), scale=(1.0, 0.92, 0.80), major_radius=0.102, minor_radius=0.011, major_segments=24, minor_segments=8),
        ch.add_prim("sphere", "SheetaAmuletBezel", mats["bronze"], loc=(0.0, -0.162, 1.052), scale=(0.040, 0.022, 0.048), segments=14, ring_count=8),
        ch.add_prim("cone", "SheetaSkyCrystalTop", mats["gem"], loc=(0.0, -0.178, 1.066), radius1=0.028, radius2=0.005, depth=0.032, vertices=6),
        ch.add_prim("cone", "SheetaSkyCrystalBot", mats["gem"], loc=(0.0, -0.178, 1.034), rot=(math.radians(180), 0.0, 0.0), radius1=0.028, radius2=0.005, depth=0.038, vertices=6),
        # Cognac aviator waist belt + brass sky-anchor buckle + cream ruffled hem & brass skirt trim!
        ch.add_prim("torus", "SheetaWaistBelt", mats["leather"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.89, 0.86), major_radius=0.188, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("cube", "SheetaBeltBuckle", mats["bronze"], loc=(0.0, -0.186, 0.812), scale=(0.062, 0.024, 0.052)),
        ch.add_prim("sphere", "SheetaBeltGem", mats["gem"], loc=(0.0, -0.198, 0.812), radius=0.015, segments=10, ring_count=8),
        ch.add_prim("torus", "SheetaSkirtGoldBand", mats["bronze"], loc=(0.0, 0.0, 0.448), scale=(1.0, 0.89, 0.72), major_radius=0.336, minor_radius=0.012, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "SheetaCreamHem", mats["primary_light"], loc=(0.0, 0.0, 0.402), scale=(1.0, 0.89, 0.80), major_radius=0.340, minor_radius=0.026, major_segments=32, minor_segments=10),
    ]
    # 6 Double-breasted gleaming brass officer jacket buttons + twin golden epaulettes!
    for bi, bz in enumerate([0.992, 0.930, 0.868]):
        by_b = -0.178 if bi == 0 else (-0.188 if bi == 1 else -0.178)
        for sgn in (-1.0, 1.0):
            t_mesh.append(ch.add_prim("sphere", f"SheetaBtn_{bi}_{sgn}", mats["bronze"], loc=(sgn * 0.056, by_b, bz), scale=(0.016, 0.012, 0.016), segments=10, ring_count=6))
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim("cube", f"SheetaEpaulette_{sgn}", mats["bronze"], loc=(sgn * 0.175, 0.0, 1.066), rot=(0.0, math.radians(-sgn * 18), 0.0), scale=(0.088, 0.052, 0.018)))
        t_mesh.append(ch.add_prim("sphere", f"SheetaEpFringe_{sgn}", mats["bronze"], loc=(sgn * 0.214, 0.0, 1.050), scale=(0.022, 0.036, 0.026), segments=10, ring_count=6))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Jaunty crimson-gold rear capelet panel (auto-hidden when back accessory is equipped!)
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.40, top_w=0.16, bot_w=0.26, y0=0.145, y1=0.255, with_border=True, fur_collar=False)
    arms_obj = _build_aviator_cuff_arms(mats)
    legs_obj = roster._build_legs(mats, mode="boots_and_skin", trouser_key="primary_light", boot_key="leather", trim_key="bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "SheetaSkyCaptain.glb", "Ghibli_SheetaSkyCaptain_AO")


# ===========================================================================
# 2. heroes_male/CalciferForgeSmith.glb — 22nd Male Outfit
# ===========================================================================
def build_calcifer_forge_smith_male():
    """2. heroes_male/CalciferForgeSmith.glb — Calcifer Caldera Hearth-Smith charcoal & ember-crimson tunic, contoured leather blacksmith apron, glowing hearth-crystal buckle, brass shoulder pauldron & tousled warm-auburn hair."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Calcifer Caldera Hearth-Smith palette: forge charcoal-slate tunic, ember-crimson trim & cape, warm blacksmith chestnut leather apron, hammered forge brass pauldron, tousled warm-auburn hair & glowing hearth-crystal!
    roster._set_mat_color(mats["primary"], (0.18, 0.19, 0.24), roughness=0.56, metallic=0.08)
    roster._set_mat_color(mats["primary_light"], (0.94, 0.88, 0.78), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.86, 0.24, 0.14), roughness=0.48, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.50, 0.26, 0.13), roughness=0.50, metallic=0.06)
    roster._set_mat_color(mats["bronze"], (0.94, 0.70, 0.24), roughness=0.26, metallic=0.80)
    roster._set_mat_color(mats["hair"], (0.64, 0.24, 0.12), roughness=0.42, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.48, 0.18, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.0, 0.58, 0.14), roughness=0.12, metallic=0.18)
    _set_mat_emissive(mats["gem"], (1.0, 0.50, 0.12), 2.15)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Tousled warm-auburn forge-smith hair: full cap, spiky tousled bangs, shaggy cheek sideburns, nape tufts & playful swept crown locks!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.165, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "spiky", 11))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"SmithSide_{sgn}", mats["hair"],
            [
                (sgn * 0.200, -0.055, HEAD_Z + 0.135),
                (sgn * 0.246, -0.050, HEAD_Z + 0.040),
                (sgn * 0.232, -0.042, HEAD_Z - 0.065),
                (sgn * 0.194, -0.036, HEAD_Z - 0.130),
            ],
            [0.034, 0.038, 0.030, 0.011], n_seg=10, aspect_y=0.58,
        ))
    for bi in range(9):
        u = (bi / 8.0) * 2.0 - 1.0
        ang = u * 1.14
        sx, cy = math.sin(ang), math.cos(ang)
        hair_parts.append(ch.build_loft_tube(
            f"SmithNape_{bi}", mats["hair"],
            [
                (sx * 0.158, 0.135 + cy * 0.060, HEAD_Z + 0.010),
                (sx * 0.188, 0.168 + cy * 0.078, HEAD_Z - 0.105),
                (sx * 0.172, 0.158 + cy * 0.072, HEAD_Z - 0.200 - 0.018 * (bi % 2)),
            ],
            [0.038, 0.042, 0.013], n_seg=8, aspect_y=0.56,
        ))
    # Playful tousled auburn flame-lick crown tufts (compact <= HEAD_Z + 0.28 so custom headgear fits cleanly!)
    for ti, (x0, y0, x1, y1, z1) in enumerate([
        (-0.04, -0.04, -0.14, 0.04, HEAD_Z + 0.272),
        (0.02, -0.02, 0.12, 0.06, HEAD_Z + 0.278),
        (0.00, 0.04, -0.06, 0.14, HEAD_Z + 0.268),
        (0.06, -0.06, 0.17, -0.01, HEAD_Z + 0.252),
    ]):
        hair_parts.append(ch.build_loft_tube(
            f"SmithTousle_{ti}", mats["hair"],
            [(x0, y0, HEAD_Z + 0.232), ((x0 + x1) * 0.5, (y0 + y1) * 0.5, z1), (x1, y1, z1 - 0.036)],
            [0.030, 0.034, 0.010], n_seg=8, aspect_y=0.55,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Ember-crimson smith brow bandana + glowing mini hearth-ember clasp ("HeroTiara" + "TiaraGem")
    t_parts = [
        ch.add_prim("torus", "SmithHeadband", mats["cape"], loc=(0.0, -0.004, HEAD_Z + 0.132), rot=(math.radians(8), 0.0, 0.0), scale=(1.02, 0.96, 0.85), major_radius=0.236, minor_radius=0.022, major_segments=28, minor_segments=10),
        ch.add_prim("sphere", "SmithBandBezel", mats["bronze"], loc=(0.0, -0.242, HEAD_Z + 0.106), scale=(0.038, 0.018, 0.034), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.252, HEAD_Z + 0.106), scale=(0.024, 0.016, 0.024), segments=12, ring_count=8)

    # Charcoal & Ember-Crimson Tunic + Contoured Warm-Leather Blacksmith Apron + Glowing Hearth-Crystal Buckle + Brass Shoulder Pauldron!
    t_mesh = [
        ch.build_lathe_shell("SmithNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        # Charcoal hearth-smith tunic
        ch.build_lathe_shell("SmithCharcoalTunic", mats["primary"], [
            (0.122, 1.095),
            (0.194, 1.032),
            (0.206, 0.915),
            (0.214, 0.785),
            (0.262, 0.630),
            (0.288, 0.500),
            (0.274, 0.480),
        ], n_seg=32, scale_y=0.90),
        # Ember-crimson collar wrap & ember-crimson hem border!
        ch.add_prim("torus", "SmithEmberCollar", mats["cape"], loc=(0.0, 0.0, 1.076), scale=(1.05, 0.94, 0.80), major_radius=0.148, minor_radius=0.034, major_segments=26, minor_segments=10),
        ch.add_prim("torus", "SmithEmberHem", mats["cape"], loc=(0.0, 0.0, 0.500), scale=(1.0, 0.90, 0.78), major_radius=0.284, minor_radius=0.022, major_segments=30, minor_segments=10),
        # Contoured warm-leather Blacksmith Apron Bib + Lower Apron Skirt hugging tunic seamlessly!
        ch.build_contoured_cloth_panel(
            "SmithApronBib", mats["leather"],
            [(0.192, 1.028), (0.207, 0.915), (0.215, 0.790)],
            ang_start_deg=-30.0, ang_end_deg=30.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.017, n_arc=12, hem_round_deg=3.0,
        ),
        ch.build_contoured_cloth_panel(
            "SmithApronSkirt", mats["leather"],
            [(0.215, 0.785), (0.263, 0.630), (0.286, 0.515)],
            ang_start_deg=-48.0, ang_end_deg=48.0, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.018, n_arc=16, hem_round_deg=7.0,
        ),
        # Stitched leather front apron tool pocket + apron harness neck straps + brass studs
        ch.build_contoured_cloth_panel(
            "SmithApronPocket", mats["primary"],
            [(0.244, 0.688), (0.268, 0.618), (0.278, 0.580)],
            ang_start_deg=-22.0, ang_end_deg=22.0, scale_y=0.90,
            r_inner_pad=0.010, thickness=0.026, n_arc=10, hem_round_deg=4.0,
        ),
        # Heavy leather belt + gleaming brass buckle frame + GLOWING CALCIFER HEARTH-CRYSTAL BELT BUCKLE!
        ch.add_prim("torus", "SmithBelt", mats["leather"], loc=(0.0, 0.0, 0.780), scale=(1.0, 0.90, 0.82), major_radius=0.226, minor_radius=0.028, major_segments=28, minor_segments=10),
        ch.add_prim("cube", "SmithBuckleFrame", mats["bronze"], loc=(0.0, -0.214, 0.780), scale=(0.088, 0.028, 0.072)),
        ch.add_prim("cone", "SmithHearthGemTop", mats["gem"], loc=(0.0, -0.232, 0.796), radius1=0.028, radius2=0.005, depth=0.032, vertices=6),
        ch.add_prim("cone", "SmithHearthGemBot", mats["gem"], loc=(0.0, -0.232, 0.764), rot=(math.radians(180), 0.0, 0.0), radius1=0.028, radius2=0.005, depth=0.032, vertices=6),
        # Blacksmith side hip pouch & mini brass forge-hammer tucked on belt!
        ch.add_prim("cube", "SmithToolPouch", mats["leather"], loc=(-0.212, -0.040, 0.748), scale=(0.068, 0.095, 0.092)),
        ch.add_prim("sphere", "SmithPouchRivet", mats["bronze"], loc=(-0.246, -0.040, 0.765), radius=0.014, segments=8, ring_count=6),
        ch.add_prim("cyl", "SmithMiniHammerShaft", mats["leather"], loc=(0.215, -0.055, 0.710), rot=(math.radians(14), math.radians(-12), 0.0), radius=0.014, depth=0.165, vertices=10),
        ch.add_prim("cube", "SmithMiniHammerHead", mats["bronze"], loc=(0.228, -0.072, 0.790), rot=(math.radians(14), math.radians(-12), 0.0), scale=(0.042, 0.078, 0.040)),
        # Bold Hammered Brass Shoulder Pauldron (layered plate on left shoulder + crimson accent & brass rivets!)
        ch.add_prim("sphere", "SmithPauldronUpperL", mats["bronze"], loc=(0.212, 0.0, 1.045), rot=(0.0, math.radians(-18), 0.0), scale=(0.104, 0.098, 0.072), segments=16, ring_count=10),
        ch.add_prim("torus", "SmithPauldronRimL", mats["cape"], loc=(0.215, 0.0, 1.022), rot=(0.0, math.radians(-18), 0.0), major_radius=0.098, minor_radius=0.013, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "SmithPauldronLowerL", mats["bronze"], loc=(0.236, 0.0, 0.992), rot=(0.0, math.radians(-28), 0.0), scale=(0.088, 0.084, 0.048), segments=14, ring_count=8),
        ch.add_prim("sphere", "SmithPauldronEmberL", mats["gem"], loc=(0.242, -0.058, 1.048), radius=0.020, segments=10, ring_count=8),
        # Complementary forged leather & brass strap guard on right shoulder
        ch.add_prim("sphere", "SmithShoulderGuardR", mats["leather"], loc=(-0.208, 0.0, 1.036), rot=(0.0, math.radians(16), 0.0), scale=(0.088, 0.084, 0.058), segments=14, ring_count=8),
        ch.add_prim("torus", "SmithShoulderTrimR", mats["bronze"], loc=(-0.210, 0.0, 1.018), rot=(0.0, math.radians(16), 0.0), major_radius=0.084, minor_radius=0.011, major_segments=16, minor_segments=8),
    ]
    # Leather apron neck-harness straps + gleaming brass corner rivets!
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(
            f"SmithApronStrap_{sgn}", mats["leather"],
            [(sgn * 0.096, -0.168, 1.018), (sgn * 0.115, -0.095, 1.078), (sgn * 0.105, 0.030, 1.088)],
            [0.015, 0.015, 0.013], n_seg=8, aspect_y=0.45,
        ))
        t_mesh.append(ch.add_prim("sphere", f"SmithBibRivet_{sgn}", mats["bronze"], loc=(sgn * 0.092, -0.184, 1.012), radius=0.014, segments=10, ring_count=6))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.46, top_w=0.16, bot_w=0.25, y0=0.148, y1=0.258, with_border=True, fur_collar=False)
    arms_obj = rboy.build_chibi_boy_arms(mats, sleeve_mat_key="primary_light", cuff_mat_key="bronze", has_gloves=True)
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, trouser_key="primary", boot_key="leather", trim_key="bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "CalciferForgeSmith.glb", "Ghibli_CalciferForgeSmith_AO")


# ===========================================================================
# 3. custom/acc_head_calcifer_ember_crown.glb — 30th Hero Headgear
# ===========================================================================
def build_calcifer_ember_crown():
    """3. acc_head_calcifer_ember_crown.glb — Obsidian-gold Calcifer Hearth Circlet Crown w/ adorable dancing layered ember-flame centerpiece & twin ruby star gems (Calcifer_* untinted!)."""
    gcw.clear_scene()
    obsidian = gcw.gmat("Calcifer_ObsidianBand", (0.14, 0.13, 0.18), roughness=0.30, metallic=0.52)
    gold = gcw.gmat("Calcifer_HearthGold", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.84)
    flame_core = gcw.gmat("Calcifer_FlameCore", (1.0, 0.90, 0.34), roughness=0.14, emission_srgb=(1.0, 0.86, 0.26), emission_strength=2.2)
    flame_mid = gcw.gmat("Calcifer_FlameMid", (1.0, 0.50, 0.12), roughness=0.18, emission_srgb=(1.0, 0.44, 0.10), emission_strength=2.0)
    flame_tip = gcw.gmat("Calcifer_FlameTip", (0.94, 0.20, 0.12), roughness=0.22, emission_srgb=(0.92, 0.18, 0.10), emission_strength=1.6)
    ruby = gcw.gmat("Calcifer_RubyStar", (0.98, 0.16, 0.24), roughness=0.12, metallic=0.18, emission_srgb=(0.96, 0.14, 0.22), emission_strength=2.0)
    eye_w = gcw.gmat("Calcifer_EyeWhite", (0.99, 0.99, 0.97), roughness=0.16)
    eye_p = gcw.gmat("Calcifer_EyePupil", (0.08, 0.06, 0.08), roughness=0.12)

    # Calibrated to exact chibi head socket (sits FLUSH on BOTH female fallback pos.y=0.340 AND male pos.y=0.360 with ZERO floating gap!)
    z_band = 0.018
    rx, ry = 0.236, 0.222

    parts = [
        # Forged volcanic obsidian hearth circlet base + gleaming twin gold filigree rims
        gcw.add_prim("torus", "CalcCrownObsidian", obsidian, loc=(0.0, 0.0, z_band), scale=(1.0, ry / rx, 1.0), major_radius=rx, minor_radius=0.018, major_segments=32, minor_segments=10),
        gcw.add_prim("torus", "CalcCrownGoldTop", gold, loc=(0.0, 0.0, z_band + 0.018), scale=(1.0, ry / rx, 1.0), major_radius=rx + 0.002, minor_radius=0.009, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "CalcCrownGoldBot", gold, loc=(0.0, 0.0, z_band - 0.016), scale=(1.0, ry / rx, 1.0), major_radius=rx + 0.002, minor_radius=0.008, major_segments=32, minor_segments=8),
        # Ornate sculpted golden hearth-cradle dish at front brow cradling the dancing Calcifer flame!
        gcw.add_prim("sphere", "CalcCradleBase", gold, loc=(0.0, -(ry + 0.008), z_band + 0.022), scale=(0.072, 0.030, 0.036), segments=16, ring_count=10),
        gcw.add_prim("torus", "CalcCradleRim", obsidian, loc=(0.0, -(ry + 0.008), z_band + 0.032), rot_deg=(-8, 0, 0), major_radius=0.056, minor_radius=0.012, major_segments=18, minor_segments=8),
    ]

    # Sculpted obsidian-and-gold swept hearth-crown spires around the circlet
    for i, (ang_d, h_spire, r_base) in enumerate([(-64, 0.088, 0.020), (-34, 0.122, 0.024), (34, 0.122, 0.024), (64, 0.088, 0.020), (-102, 0.064, 0.016), (102, 0.064, 0.016)]):
        a = math.radians(ang_d)
        px = math.sin(a) * (rx + 0.004)
        py = -math.cos(a) * (ry + 0.004)
        parts.append(gcw.add_prim(
            "cone", f"CalcObsSpire_{i}", obsidian,
            loc=(px, py, z_band + 0.014 + h_spire * 0.44),
            rot_deg=(-12 * math.cos(a), math.sin(a) * 18, 0),
            radius1=r_base, radius2=0.005, depth=h_spire, vertices=8,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"CalcSpireTip_{i}", gold,
            loc=(px * 1.02, py * 1.02, z_band + 0.014 + h_spire * 0.88),
            radius=0.012, segments=10, ring_count=6,
        ))

    # Sweeping gold filigree side arches linking the front cradle to the twin ruby star gems!
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(
            f"CalcGoldArch_{sgn}", gold,
            [
                (sgn * 0.055, -(ry + 0.006), z_band + 0.048),
                (sgn * 0.126, -(ry * 0.86), z_band + 0.098),
                (sgn * 0.210, -(ry * 0.44), z_band + 0.060),
                (sgn * 0.232, 0.010, z_band + 0.026),
            ],
            [0.012, 0.014, 0.011, 0.008], n_seg=8,
        ))
        # Twin glowing Ruby Star Gems nestled cleanly at ±34°!
        a_star = math.radians(sgn * 34.0)
        sx = math.sin(a_star) * (rx + 0.014)
        sy = -math.cos(a_star) * (ry + 0.014)
        sz = z_band + 0.072
        parts.append(gcw.add_star(
            f"CalcRubyStar_{sgn}", ruby, (sx, sy, sz),
            r_out=0.036, r_in=0.016, depth=0.020,
            rot_deg=(-10, 0, -sgn * 34.0),
        ))
        parts.append(gcw.add_prim("sphere", f"CalcStarBezel_{sgn}", gold, loc=(sx * 0.96, sy * 0.96, sz), radius=0.022, segments=10, ring_count=6))

    # Adorable dancing layered Calcifer ember-flame centerpiece at front crown!
    fx, fy, fz = 0.0, -(ry + 0.008), z_band + 0.088
    parts.extend([
        # Radiant golden-yellow ember core belly
        gcw.add_prim("sphere", "CalcFlameCoreBelly", flame_core, loc=(fx, fy, fz), scale=(0.058, 0.042, 0.062), segments=18, ring_count=12),
        # Layered dancing orange mid-flame tongues
        ch.build_loft_tube("CalcFlameMainTongue", flame_mid, [
            (fx, fy, fz + 0.020),
            (fx + 0.012, fy + 0.004, fz + 0.085),
            (fx - 0.010, fy + 0.010, fz + 0.145),
            (fx + 0.008, fy + 0.016, fz + 0.188),
        ], [0.052, 0.042, 0.024, 0.006], n_seg=12, aspect_y=0.72),
        ch.build_loft_tube("CalcFlameSideL", flame_tip, [
            (fx - 0.036, fy + 0.004, fz + 0.005),
            (fx - 0.066, fy + 0.008, fz + 0.064),
            (fx - 0.078, fy + 0.014, fz + 0.118),
        ], [0.032, 0.026, 0.006], n_seg=10, aspect_y=0.72),
        ch.build_loft_tube("CalcFlameSideR", flame_tip, [
            (fx + 0.036, fy + 0.004, fz + 0.005),
            (fx + 0.066, fy + 0.008, fz + 0.068),
            (fx + 0.080, fy + 0.014, fz + 0.124),
        ], [0.032, 0.026, 0.006], n_seg=10, aspect_y=0.72),
        ch.build_loft_tube("CalcFlameCrestTip", flame_tip, [
            (fx - 0.016, fy + 0.012, fz + 0.055),
            (fx - 0.028, fy + 0.018, fz + 0.112),
            (fx - 0.012, fy + 0.022, fz + 0.162),
        ], [0.028, 0.022, 0.005], n_seg=10, aspect_y=0.72),
        # Cute little flame embers floating just beside the main dance!
        gcw.add_prim("sphere", "CalcSparkL", flame_core, loc=(fx - 0.095, fy + 0.012, fz + 0.145), radius=0.012, segments=10, ring_count=6),
        gcw.add_prim("sphere", "CalcSparkR", flame_core, loc=(fx + 0.098, fy + 0.012, fz + 0.152), radius=0.010, segments=10, ring_count=6),
        # Adorable miniature expressive Calcifer eyes & grin facing forward (-Y)!
        gcw.add_prim("sphere", "CalcFaceEyeWL", eye_w, loc=(fx - 0.022, fy - 0.038, fz + 0.012), scale=(0.018, 0.010, 0.021), segments=12, ring_count=8),
        gcw.add_prim("sphere", "CalcFaceEyeWR", eye_w, loc=(fx + 0.022, fy - 0.038, fz + 0.012), scale=(0.018, 0.010, 0.021), segments=12, ring_count=8),
        gcw.add_prim("sphere", "CalcFaceEyePL", eye_p, loc=(fx - 0.022, fy - 0.045, fz + 0.012), scale=(0.008, 0.006, 0.009), segments=10, ring_count=6),
        gcw.add_prim("sphere", "CalcFaceEyePR", eye_p, loc=(fx + 0.022, fy - 0.045, fz + 0.012), scale=(0.008, 0.006, 0.009), segments=10, ring_count=6),
        gcw.add_prim("sphere", "CalcFaceSmile", flame_tip, loc=(fx, fy - 0.041, fz - 0.018), scale=(0.020, 0.009, 0.011), segments=10, ring_count=6),
    ])

    gcw.export_static_glb(parts, "acc_head_calcifer_ember_crown.glb", "CalciferEmberCrown_AO", 512, 0.22, join_all=True)


# ===========================================================================
# 4. custom/acc_back_airship_propeller_pack.glb — 30th Hero Back Accessory
# ===========================================================================
def build_airship_propeller_pack():
    """4. acc_back_airship_propeller_pack.glb — Twin Brass Ghibli Airship Clockwork Propeller Pack w/ cream canvas rudder fins, stitched leather backplate/straps flush against spine_03 (ZERO gap!) & twin brass propellers (Pack_* untinted!)."""
    gcw.clear_scene()
    leather = gcw.gmat("Pack_AirshipLeather", (0.46, 0.25, 0.14), roughness=0.56)
    dark_l = gcw.gmat("Pack_AirshipDarkLeather", (0.28, 0.16, 0.09), roughness=0.60)
    brass = gcw.gmat("Pack_AirshipBrass", (0.96, 0.76, 0.26), roughness=0.22, metallic=0.84)
    copper = gcw.gmat("Pack_AirshipCopper", (0.84, 0.44, 0.22), roughness=0.28, metallic=0.76)
    canvas = gcw.gmat("Pack_AirshipCanvas", (0.98, 0.94, 0.84), roughness=0.64)
    cobalt = gcw.gmat("Pack_AirshipCobalt", (0.16, 0.38, 0.74), roughness=0.48)
    sky_core = gcw.gmat("Pack_AirshipSkyCore", (0.26, 0.92, 1.0), roughness=0.12, emission_srgb=(0.24, 0.90, 1.0), emission_strength=2.2)

    parts = [
        # Stitched leather backplate extending slightly forward to Y_bl=-0.010 so it seats 100% FLUSH against spine_03 with ZERO floating gap!
        gcw.add_prim("cube", "AirPackBackplate", leather, loc=(0.0, 0.022, 0.005), scale=(0.24, 0.064, 0.27), bevel=0.018),
        gcw.add_prim("cube", "AirPackStrapCrossA", dark_l, loc=(0.0, 0.056, 0.005), rot_deg=(0, 38, 0), scale=(0.24, 0.014, 0.032), bevel=0.004),
        gcw.add_prim("cube", "AirPackStrapCrossB", dark_l, loc=(0.0, 0.056, 0.005), rot_deg=(0, -38, 0), scale=(0.24, 0.014, 0.032), bevel=0.004),
        # Central vertical hammered copper & brass clockwork airship boiler tank!
        gcw.add_prim("cyl", "AirPackBoiler", copper, loc=(0.0, 0.118, 0.010), radius=0.082, depth=0.245, vertices=22),
        gcw.add_prim("sphere", "AirPackBoilerTop", brass, loc=(0.0, 0.118, 0.132), scale=(0.082, 0.082, 0.048), segments=18, ring_count=10),
        gcw.add_prim("sphere", "AirPackBoilerBot", brass, loc=(0.0, 0.118, -0.112), scale=(0.082, 0.082, 0.042), segments=18, ring_count=10),
        gcw.add_prim("torus", "AirPackBoilerBandHi", brass, loc=(0.0, 0.118, 0.086), major_radius=0.085, minor_radius=0.012, major_segments=22, minor_segments=8),
        gcw.add_prim("torus", "AirPackBoilerBandLo", brass, loc=(0.0, 0.118, -0.064), major_radius=0.085, minor_radius=0.012, major_segments=22, minor_segments=8),
        # Glowing cyan Laputa Volucite sky-pressure gauge & brass clockwork cogwheel on rear face!
        gcw.add_prim("torus", "AirPackGaugeRim", brass, loc=(0.0, 0.200, 0.012), rot_deg=(90, 0, 0), major_radius=0.052, minor_radius=0.012, major_segments=20, minor_segments=8),
        gcw.add_prim("sphere", "AirPackGaugeCore", sky_core, loc=(0.0, 0.202, 0.012), scale=(0.042, 0.018, 0.042), segments=14, ring_count=10),
        # Top brass airship valve wheel + twin angled exhaust stacks
        gcw.add_prim("cyl", "AirPackValveStem", brass, loc=(0.0, 0.118, 0.190), radius=0.016, depth=0.042, vertices=12),
        gcw.add_prim("torus", "AirPackValveWheel", brass, loc=(0.0, 0.118, 0.210), major_radius=0.042, minor_radius=0.008, major_segments=16, minor_segments=6),
        # Upper stabilizer crossbar linking left & right propeller nacelles (swept cleanly back to Y=0.140 clear of twin braids!)
        gcw.add_prim("cyl", "AirPackMainSpar", brass, loc=(0.0, 0.140, 0.072), rot_deg=(0, 90, 0), radius=0.018, depth=0.46, vertices=14),
        gcw.add_prim("cyl", "AirPackLowerSpar", dark_l, loc=(0.0, 0.118, -0.042), rot_deg=(0, 90, 0), radius=0.014, depth=0.34, vertices=12),
    ]

    # Decorative interlocking brass clockwork gear teeth around central gauge!
    for gi in range(8):
        ang = gi * math.tau / 8.0
        parts.append(gcw.add_prim(
            "cube", f"AirPackCogTooth_{gi}", brass,
            loc=(math.cos(ang) * 0.064, 0.198, 0.012 + math.sin(ang) * 0.064),
            rot_deg=(0, -math.degrees(ang), 0),
            scale=(0.018, 0.012, 0.014),
        ))

    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.108 -> hugs female & male clavicles cleanly!)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(
            f"AirPackCStrap_{sgn}", dark_l,
            [
                (sgn * 0.108, 0.018, 0.072),
                (sgn * 0.108, -0.032, 0.102),
                (sgn * 0.108, -0.074, 0.080),
                (sgn * 0.108, -0.098, 0.050),
            ],
            [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45,
        ))
        parts.append(gcw.add_prim("cube", f"AirPackStrapBuckle_{sgn}", brass, loc=(sgn * 0.108, -0.084, 0.064), rot_deg=(35, 0, 0), scale=(0.028, 0.014, 0.022), bevel=0.003))
        parts.append(gcw.add_prim("sphere", f"AirPackCornerRivetHi_{sgn}", brass, loc=(sgn * 0.098, 0.056, 0.108), radius=0.012, segments=8, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"AirPackCornerRivetLo_{sgn}", brass, loc=(sgn * 0.098, 0.056, -0.098), radius=0.012, segments=8, ring_count=6))

        # Twin Brass Clockwork Propeller Nacelles (X = ±0.238, Y = 0.158, Z = 0.072 — 100% clear of female twin braids!) + Twin 4-Blade Brass Propellers!
        nx, ny, nz = sgn * 0.238, 0.158, 0.072
        parts.extend([
            gcw.add_prim("cyl", f"AirNacelleBody_{sgn}", copper, loc=(nx, ny, nz), rot_deg=(90, 0, 0), radius=0.050, depth=0.145, vertices=18),
            gcw.add_prim("torus", f"AirNacelleRimF_{sgn}", brass, loc=(nx, ny - 0.055, nz), rot_deg=(90, 0, 0), major_radius=0.052, minor_radius=0.010, major_segments=18, minor_segments=8),
            gcw.add_prim("torus", f"AirNacelleRimB_{sgn}", brass, loc=(nx, ny + 0.055, nz), rot_deg=(90, 0, 0), major_radius=0.052, minor_radius=0.010, major_segments=18, minor_segments=8),
            gcw.add_prim("cone", f"AirNacelleFrontCap_{sgn}", brass, loc=(nx, ny - 0.088, nz), rot_deg=(90, 0, 0), radius1=0.048, radius2=0.014, depth=0.044, vertices=16),
            # Rear brass propeller spinner hub
            gcw.add_prim("cone", f"AirPropSpinner_{sgn}", brass, loc=(nx, ny + 0.100, nz), rot_deg=(-90, 0, 0), radius1=0.036, radius2=0.008, depth=0.062, vertices=16),
            # Curved copper steam pipe connecting boiler to nacelle
            ch.build_loft_tube(f"AirSteamPipe_{sgn}", copper, [
                (sgn * 0.068, 0.118, 0.120),
                (sgn * 0.145, 0.125, 0.142),
                (sgn * 0.210, 0.132, 0.115),
            ], [0.012, 0.012, 0.011], n_seg=8),
        ])
        # 4 Sculpted Pitch-Twisted Brass Propeller Blades per nacelle (total span |X| <= 0.39m — crisp & zero head clip!)
        for bi in range(4):
            bang = bi * 90.0 + (22.5 if sgn > 0 else -22.5)
            rad_a = math.radians(bang)
            bx = nx + math.cos(rad_a) * 0.082
            bz = nz + math.sin(rad_a) * 0.082
            parts.append(gcw.add_prim(
                "sphere", f"AirPropBlade_{sgn}_{bi}", brass,
                loc=(bx, ny + 0.096, bz),
                rot_deg=(18, -bang, 12),
                scale=(0.072, 0.010, 0.022),
                segments=12, ring_count=8,
            ))

        # Cream Canvas Airship Rudder Fins (angled gracefully outward & down from lower boiler with cobalt trim stripes & brass ribs!)
        parts.extend([
            # Main lower cream canvas rudder fin
            gcw.add_prim(
                "cube", f"AirRudderCanvas_{sgn}", canvas,
                loc=(sgn * 0.162, 0.156, -0.096),
                rot_deg=(8, sgn * 22, sgn * -16),
                scale=(0.175, 0.018, 0.145),
                bevel=0.006,
            ),
            # Royal cobalt airship stripe across rudder fin
            gcw.add_prim(
                "cube", f"AirRudderCobalt_{sgn}", cobalt,
                loc=(sgn * 0.178, 0.158, -0.110),
                rot_deg=(8, sgn * 22, sgn * -16),
                scale=(0.178, 0.022, 0.034),
                bevel=0.004,
            ),
            # Brass leading-edge fin strut + decorative brass tailpin
            ch.build_loft_tube(f"AirRudderRib_{sgn}", brass, [
                (sgn * 0.075, 0.132, -0.036),
                (sgn * 0.242, 0.172, -0.058),
                (sgn * 0.232, 0.180, -0.162),
            ], [0.011, 0.010, 0.008], n_seg=8),
            # Upper mini cream tail-finlet peeking cleanly above each nacelle!
            gcw.add_prim(
                "cube", f"AirUpperFin_{sgn}", canvas,
                loc=(nx, ny + 0.010, nz + 0.078),
                rot_deg=(-12, 0, 0),
                scale=(0.016, 0.095, 0.068),
                bevel=0.005,
            ),
            gcw.add_prim(
                "cube", f"AirUpperFinTrim_{sgn}", cobalt,
                loc=(nx, ny + 0.018, nz + 0.104),
                rot_deg=(-12, 0, 0),
                scale=(0.020, 0.090, 0.016),
                bevel=0.003,
            ),
        ])

    gcw.export_static_glb(parts, "acc_back_airship_propeller_pack.glb", "AccAirshipPropellerPack_AO", 512, 0.28, join_all=True)


# ===========================================================================
# 5. custom/chicken_outfit_sky_pilot.glb — 10th Plush Chicken Costume
# ===========================================================================
def build_chicken_sky_pilot():
    """5. chicken_outfit_sky_pilot.glb — Chiikawa-plush Sky-Airship Captain chestnut bomber jacket, cream fleece collar, billowing crimson-gold aviator scarf & snug plush pilot cap w/ brass-lens goggles (full crown cover, open face window!)."""
    gcw.clear_scene()
    leather = gcw.gmat("ChPilot_ChestnutLeather", (0.48, 0.26, 0.14), roughness=0.54)
    leather_dk = gcw.gmat("ChPilot_DarkLeather", (0.30, 0.16, 0.09), roughness=0.60)
    fleece = gcw.gmat("ChPilot_CreamFleece", (0.98, 0.95, 0.87), roughness=0.78)
    scarf_red = gcw.gmat("ChPilot_CrimsonScarf", (0.88, 0.18, 0.18), roughness=0.54)
    gold = gcw.gmat("ChPilot_AviatorBrass", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.84)
    lens = gcw.gmat("ChPilot_GoggleLens", (0.34, 0.90, 1.0), roughness=0.10, metallic=0.25, emission_srgb=(0.28, 0.86, 1.0), emission_strength=1.25)

    parts = []

    # 1. Warm Chestnut Leather Bomber Jacket wrapping lower torso (Z=0.255..0.555, cleanly above feet & cleanly below beak/wattles!)
    def dr_bomber(v, _ang):
        return 0.036 + 0.024 * math.sin(v * math.pi)

    parts.append(cfo.build_egg_garment_shell(
        "PilotBomberJacket", leather,
        z_min=0.255, z_max=0.555,
        dr_fn=dr_bomber, use_face_cutout=False, use_wing_cutouts=False,
        segs=60, rings=22, solid_thick=0.020,
    ))
    # Ribbed dark-leather bomber waist hem + fluffy cream shearling fleece collar!
    parts.append(cfo.build_body_ring_torus("PilotBomberHem", leather_dk, z_center=0.266, rad_tube=0.036, dr=0.050, n_u=52))
    parts.append(cfo.build_body_ring_torus("PilotFleeceCollar", fleece, z_center=0.552, rad_tube=0.040, dr=0.044, n_u=52, z_wave=0.008, freq=12))
    # Front brass bomber zipper placket + twin leather flap pockets + gleaming winged brass captain badge!
    parts.append(gcw.add_prim("cube", "PilotZipperStrip", leather_dk, loc=(0.0, -0.460, 0.405), rot_deg=(-12, 0, 0), scale=(0.044, 0.026, 0.26), bevel=0.008))
    parts.append(gcw.add_prim("cube", "PilotZipperBrass", gold, loc=(0.0, -0.474, 0.405), rot_deg=(-12, 0, 0), scale=(0.016, 0.014, 0.25), bevel=0.003))
    for sgn in (-1.0, 1.0):
        parts.append(gcw.add_prim("cube", f"PilotPocket_{sgn}", leather_dk, loc=(sgn * 0.165, -0.418, 0.355), rot_deg=(-10, 0, sgn * 22), scale=(0.105, 0.032, 0.088), bevel=0.010))
        parts.append(gcw.add_prim("sphere", f"PilotPocketBtn_{sgn}", gold, loc=(sgn * 0.172, -0.436, 0.382), radius=0.014, segments=10, ring_count=6))
    # Miniature golden winged sky-captain emblem on right chest!
    parts.append(gcw.add_prim("sphere", "PilotBadgeCore", gold, loc=(0.152, -0.436, 0.465), scale=(0.028, 0.016, 0.028), segments=12, ring_count=8))
    parts.append(gcw.add_prim("sphere", "PilotBadgeWingL", gold, loc=(0.108, -0.444, 0.468), rot_deg=(0, 0, 14), scale=(0.042, 0.012, 0.018), segments=10, ring_count=6))
    parts.append(gcw.add_prim("sphere", "PilotBadgeWingR", gold, loc=(0.194, -0.422, 0.468), rot_deg=(0, 0, 32), scale=(0.042, 0.012, 0.018), segments=10, ring_count=6))

    # 2. Billowing Crimson-Gold Aviator Scarf wrapped snugly below fleece collar & fluttering dynamically (clear of flag pole!)
    parts.append(cfo.build_body_ring_torus("PilotScarfLoop", scarf_red, z_center=0.514, rad_tube=0.038, dr=0.056, n_u=48))
    parts.append(gcw.add_prim("sphere", "PilotScarfKnot", scarf_red, loc=(-0.155, -0.448, 0.502), scale=(0.064, 0.050, 0.054), segments=14, ring_count=10))
    # Graceful sweeping front-left scarf drape & breezy trailing ribbon on right-back flank (zero flag pole overlap!)
    parts.append(gcw.build_loft_tube("PilotScarfTailFront", scarf_red, [
        (-0.160, -0.448, 0.495),
        (-0.220, -0.442, 0.410),
        (-0.265, -0.410, 0.325),
        (-0.305, -0.365, 0.275),
    ], [0.048, 0.056, 0.060, 0.046], n_seg=12, aspect_y=0.38))
    parts.append(gcw.build_loft_tube("PilotScarfGoldBarF", gold, [
        (-0.268, -0.408, 0.322),
        (-0.292, -0.382, 0.292),
    ], [0.063, 0.056], n_seg=12, aspect_y=0.40))
    parts.append(gcw.build_loft_tube("PilotScarfTailBack", scarf_red, [
        (0.180, -0.395, 0.512),
        (0.355, -0.255, 0.475),
        (0.455, -0.050, 0.415),
        (0.475, 0.160, 0.355),
    ], [0.044, 0.054, 0.058, 0.042], n_seg=12, aspect_y=0.36))
    parts.append(gcw.build_loft_tube("PilotScarfGoldBarB", gold, [
        (0.464, 0.060, 0.385),
        (0.472, 0.125, 0.366),
    ], [0.056, 0.048], n_seg=12, aspect_y=0.38))

    # 3. Snug Plush Aviator Pilot Cap covering ENTIRE crown (Z=1.00..1.28 — comb at Z_max=1.248 can NEVER poke through!)
    #    Positioned cleanly above eyebrows (Z_brow_max=0.972) so eyes & beak window is 100% open and crystal clear!
    parts.extend([
        # Full plush leather dome completely swallowing crown & 3-lobe comb!
        gcw.add_prim("sphere", "PilotCapDome", leather, loc=(0.0, -0.015, 1.075), scale=(0.305, 0.295, 0.205), segments=28, ring_count=16),
        # Center stitched leather ridge seam + gold aviator button on apex
        gcw.add_prim("torus", "PilotCapSeamRidge", leather_dk, loc=(0.0, -0.015, 1.075), rot_deg=(0, 90, 0), scale=(0.68, 0.99, 1.02), major_radius=0.302, minor_radius=0.016, major_segments=28, minor_segments=8),
        gcw.add_prim("sphere", "PilotCapTopBtn", gold, loc=(0.0, -0.015, 1.282), radius=0.028, segments=12, ring_count=8),
        # Plush rolled cream fleece brow cuff rim sitting cleanly ABOVE eyes & brows (Z=1.020)!
        gcw.add_prim("torus", "PilotCapFleeceRim", fleece, loc=(0.0, -0.015, 1.018), rot_deg=(4, 0, 0), scale=(1.02, 0.98, 0.88), major_radius=0.282, minor_radius=0.046, major_segments=28, minor_segments=12),
        # Goggle leather head-strap wrapping snugly around cap!
        gcw.add_prim("torus", "PilotGoggleStrap", leather_dk, loc=(0.0, -0.015, 1.095), rot_deg=(6, 0, 0), scale=(1.02, 0.99, 0.85), major_radius=0.298, minor_radius=0.020, major_segments=28, minor_segments=8),
        # Brass goggle center bridge
        gcw.add_prim("cyl", "PilotGoggleBridge", gold, loc=(0.0, -0.322, 1.115), rot_deg=(0, 90, 0), radius=0.014, depth=0.088, vertices=10),
    ])

    # Plush aviator earflaps hugging side temples (safely behind eyes X=±0.312, Y=0.005, Z=0.90..1.02!) & Brass-Lens Goggles on forehead!
    for sgn in (-1.0, 1.0):
        parts.extend([
            gcw.add_prim("sphere", f"PilotEarFlap_{sgn}", leather, loc=(sgn * 0.320, 0.015, 0.930), rot_deg=(0, sgn * -14, 0), scale=(0.056, 0.112, 0.125), segments=14, ring_count=10),
            gcw.add_prim("sphere", f"PilotEarFlapFluff_{sgn}", fleece, loc=(sgn * 0.325, 0.015, 0.840), rot_deg=(0, sgn * -10, 0), scale=(0.058, 0.095, 0.054), segments=12, ring_count=8),
            gcw.add_prim("sphere", f"PilotEarFlapBuckle_{sgn}", gold, loc=(sgn * 0.365, -0.015, 0.915), radius=0.018, segments=10, ring_count=6),
            # Chunky glowing brass-lens aviator goggles perched proudly on forehead!
            gcw.add_prim("torus", f"PilotGoggleRim_{sgn}", gold, loc=(sgn * 0.098, -0.304, 1.115), rot_deg=(78, 0, sgn * -18), major_radius=0.068, minor_radius=0.020, major_segments=22, minor_segments=10),
            gcw.add_prim("sphere", f"PilotGoggleLens_{sgn}", lens, loc=(sgn * 0.098, -0.314, 1.115), rot_deg=(-12, 0, sgn * -18), scale=(0.056, 0.024, 0.056), segments=16, ring_count=10),
        ])

    gcw.export_static_glb(parts, "chicken_outfit_sky_pilot.glb", "ChickenOutfitSkyPilot_AO", 512, 0.24, join_all=True)


# ===========================================================================
# 6. custom/chicken_outfit_calcifer_hoodie.glb — 11th Plush Chicken Costume
# ===========================================================================
def build_chicken_calcifer_hoodie():
    """6. chicken_outfit_calcifer_hoodie.glb — Cozy plush Calcifer Flame-Spirit fleece onesie hoodie w/ warm scarlet/amber scalloped flame hood crest, cream belly pocket & mini soot-sprite charm on lapel (full crown cover, open face window!)."""
    gcw.clear_scene()
    fleece_red = gcw.gmat("ChCalcHood_ScarletFleece", (0.88, 0.22, 0.16), roughness=0.76)
    fleece_amb = gcw.gmat("ChCalcHood_AmberFleece", (0.98, 0.56, 0.16), roughness=0.72)
    flame_gold = gcw.gmat("ChCalcHood_FlameGold", (1.0, 0.84, 0.24), roughness=0.38, emission_srgb=(1.0, 0.78, 0.18), emission_strength=0.65)
    cream = gcw.gmat("ChCalcHood_CreamPocket", (0.99, 0.95, 0.86), roughness=0.76)
    soot_blk = gcw.gmat("ChCalcHood_SootBlack", (0.10, 0.10, 0.13), roughness=0.82)
    eye_w = gcw.gmat("ChCalcHood_SootEyeW", (0.99, 0.99, 0.98), roughness=0.22)
    star_pink = gcw.gmat("ChCalcHood_KonpeitoPink", (1.0, 0.60, 0.78), roughness=0.34, emission_srgb=(1.0, 0.54, 0.74), emission_strength=0.45)

    parts = []

    # 1. Full-body cozy scarlet fleece onesie shell with snapped oval face cutout & clean wing openings!
    def dr_hoodie(v, _ang):
        return 0.038 + 0.024 * math.sin(v * math.pi)

    parts.append(cfo.build_egg_garment_shell(
        "CalcHoodieOnesie", fleece_red,
        z_min=0.245, z_max=1.105,
        dr_fn=dr_hoodie, flare_fn=None,
        use_face_cutout=True, use_wing_cutouts=True,
        segs=72, rings=44, solid_thick=0.022, rim_caps=True,
    ))
    # Plush amber sleeve cuffs around wing sockets (thickened cleanly to 0.046 so zero shell seam shows!) + ribbed amber bottom hem + plump rolled amber hood rim!
    parts.extend(cfo.build_wing_cuffs("CalcHoodieWingCuff", fleece_amb, radius=0.046, dr_side=0.044))
    parts.append(cfo.build_body_ring_torus("CalcHoodieBotHem", fleece_amb, z_center=0.256, rad_tube=0.036, dr=0.046, n_u=52))
    parts.append(cfo.build_face_window_collar("CalcHoodieFaceRim", fleece_amb, radius=0.044, z_min=0.245, z_max=1.105, dr_fn=dr_hoodie))

    # 2. Smoothly tapered teardrop plush hood crown seamlessly blending out of the onesie (ZERO mushroom-pinch seam AND completely encloses 3-lobe comb at Z_max=1.248!)
    parts.append(gcw.add_prim("cone", "CalcHoodCrownTaper", fleece_red, loc=(0.0, -0.014, 1.155), radius1=0.282, radius2=0.125, depth=0.255, vertices=28))
    parts.append(gcw.add_prim("sphere", "CalcHoodCrownRound", fleece_red, loc=(0.0, -0.014, 1.265), scale=(0.135, 0.132, 0.085), segments=22, ring_count=12))

    # 3. Warm Scarlet / Amber / Sunset-Gold Scalloped Flame Hood Crest rising playfully atop the smooth hood!
    # Center tall licking flame crest
    parts.append(gcw.build_loft_tube("CalcHoodFlameMain", fleece_amb, [
        (0.0, -0.022, 1.265),
        (0.010, -0.004, 1.380),
        (-0.012, 0.024, 1.468),
        (0.006, 0.046, 1.515),
    ], [0.105, 0.080, 0.042, 0.012], n_seg=14, aspect_y=0.78))
    # Glowing golden inner flame crest highlight
    parts.append(gcw.build_loft_tube("CalcHoodFlameGold", flame_gold, [
        (0.0, -0.052, 1.275),
        (0.006, -0.035, 1.365),
        (-0.004, -0.010, 1.440),
    ], [0.062, 0.046, 0.012], n_seg=12, aspect_y=0.72))
    # Side scalloped flame-ear hood tufts (blending cleanly off the tapered hood flanks!)
    for sgn in (-1.0, 1.0):
        parts.append(gcw.build_loft_tube(f"CalcHoodFlameSide_{sgn}", fleece_red, [
            (sgn * 0.115, -0.018, 1.195),
            (sgn * 0.195, 0.006, 1.298),
            (sgn * 0.228, 0.032, 1.380),
        ], [0.078, 0.056, 0.014], n_seg=12, aspect_y=0.78))
        parts.append(gcw.build_loft_tube(f"CalcHoodFlameTip_{sgn}", flame_gold, [
            (sgn * 0.158, -0.024, 1.245),
            (sgn * 0.208, -0.004, 1.325),
            (sgn * 0.224, 0.016, 1.375),
        ], [0.044, 0.028, 0.010], n_seg=10, aspect_y=0.74))
    # Cute scalloped back-hood flame ridges cascading down upper back spine
    for bi, (by, bz, br, bmat) in enumerate([
        (0.145, 1.215, 0.072, fleece_amb),
        (0.242, 1.105, 0.064, fleece_red),
        (0.320, 0.985, 0.056, fleece_amb),
    ]):
        parts.append(gcw.add_prim("cone", f"CalcHoodBackRidge_{bi}", bmat, loc=(0.0, by, bz), rot_deg=(-42 - bi * 10, 0, 0), radius1=br, radius2=0.012, depth=0.145, vertices=12))

    # 4. Cozy Cream Kangaroo Belly Pocket + Golden Hoodie Drawstrings w/ Glowing Ember Pom-Poms!
    parts.append(gcw.add_prim("sphere", "CalcHoodBellyPocket", cream, loc=(0.0, -0.448, 0.375), rot_deg=(-12, 0, 0), scale=(0.185, 0.055, 0.102), segments=18, ring_count=12))
    parts.append(gcw.add_prim("torus", "CalcHoodPocketTrim", fleece_amb, loc=(0.0, -0.460, 0.375), rot_deg=(78, 0, 0), scale=(1.0, 0.56, 0.45), major_radius=0.176, minor_radius=0.014, major_segments=24, minor_segments=8))
    for sgn in (-1.0, 1.0):
        parts.append(gcw.build_loft_tube(f"CalcHoodString_{sgn}", cream, [
            (sgn * 0.078, -0.458, 0.545),
            (sgn * 0.085, -0.478, 0.490),
            (sgn * 0.074, -0.486, 0.445),
        ], [0.011, 0.011, 0.010], n_seg=8))
        parts.append(gcw.add_prim("sphere", f"CalcHoodPom_{sgn}", flame_gold, loc=(sgn * 0.074, -0.490, 0.432), radius=0.024, segments=12, ring_count=8))

    # 5. Adorable Mini Soot-Sprite (Susuwatari) Charm pinned proudly on left chest lapel holding a pastel-pink konpeito star!
    sx, sy, sz = -0.236, -0.408, 0.515
    parts.extend([
        gcw.add_prim("sphere", "CalcSootBody", soot_blk, loc=(sx, sy, sz), radius=0.066, segments=16, ring_count=10),
        gcw.add_prim("sphere", "CalcSootEyeWL", eye_w, loc=(sx - 0.026, sy - 0.056, sz + 0.014), radius=0.020, segments=10, ring_count=8),
        gcw.add_prim("sphere", "CalcSootEyeWR", eye_w, loc=(sx + 0.016, sy - 0.061, sz + 0.014), radius=0.020, segments=10, ring_count=8),
        gcw.add_prim("sphere", "CalcSootEyePL", soot_blk, loc=(sx - 0.028, sy - 0.072, sz + 0.014), radius=0.009, segments=8, ring_count=6),
        gcw.add_prim("sphere", "CalcSootEyePR", soot_blk, loc=(sx + 0.018, sy - 0.077, sz + 0.014), radius=0.009, segments=8, ring_count=6),
        cfo.add_five_star("CalcSootKonpeito", star_pink, loc=(sx - 0.044, sy - 0.048, sz - 0.048), r_out=0.036, r_in=0.017, thick=0.020, rot_deg=(-12, 0, 22)),
    ])
    # Tiny fuzzy soot spikes around the charm silhouette
    for spi in range(6):
        sa = spi * math.tau / 6.0
        parts.append(gcw.add_prim("sphere", f"CalcSootFuzz_{spi}", soot_blk, loc=(sx + math.cos(sa) * 0.056, sy, sz + math.sin(sa) * 0.056), radius=0.026, segments=8, ring_count=6))

    gcw.export_static_glb(parts, "chicken_outfit_calcifer_hoodie.glb", "ChickenOutfitCalciferHoodie_AO", 512, 0.24, join_all=True)


# ===========================================================================
# 7. custom/mount_hair_calcifer_tuft.glb — 7th Dwarf Pony Hairstyle
# ===========================================================================
def build_mount_hair_calcifer_tuft():
    """7. mount_hair_calcifer_tuft.glb — Playful warm ember-red & sunset-gold layered scalloped flame-tuft bangs + fluffy spiky pony mane crest w/ brass hearth clip (ears & eyes 100% clear!)."""
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.82, 0.20, 0.11), roughness=0.52)
    m_gold_tip = gmounts.make_mat("Mane_SunsetGold", (1.0, 0.72, 0.16), roughness=0.36, emission_srgb=(1.0, 0.64, 0.12), emission_strength=0.40)
    m_brass = gmounts.make_mat("Mane_HearthGold", (0.96, 0.76, 0.24), roughness=0.22, metallic=0.72, coat=0.16)
    m_ember_gem = gmounts.make_mat("Calcifer_EmberGem", (1.0, 0.36, 0.08), roughness=0.12, emission_srgb=(1.0, 0.34, 0.06), emission_strength=2.2)

    parts = []

    # 1. Seamless watertight 360-deg cranial hood (ear roots & unicorn horn dimple respected automatically!)
    parts.append(gmounts.add_cranial_hair_shell(
        "HairCT_SkullCap",
        m_hair,
        theta_front_deg=52.0,
        theta_side_deg=104.0,
        theta_back_deg=140.0,
        r_pad=0.042,
        thickness=0.048,
        nape_flare=0.19,
        nape_curl=0.032,
        horn_dimple=0.022,
    ))

    # 2. Playful Layered Scalloped Flame-Tuft Bangs hovering safely above eyes (Z >= 2.80, eyes top at 2.72!)
    #    Sweeping organic S-curved flame locks w/ sleek golden swept tip ribbons (NO spiky vertical nubs!)
    bang_tufts = [
        # (p0, p1, p2, p3, rad, sweep_x)
        ((0.08, -1.48, 3.18), (0.20, -1.88, 3.05), (0.32, -2.02, 2.87), (0.42, -1.94, 2.82), 0.122, 0.10),
        ((-0.08, -1.48, 3.18), (-0.20, -1.88, 3.05), (-0.32, -2.02, 2.87), (-0.42, -1.94, 2.82), 0.122, -0.10),
        ((0.03, -1.56, 3.12), (0.08, -1.96, 2.98), (0.14, -2.06, 2.85), (0.22, -2.01, 2.81), 0.112, 0.08),
        ((-0.04, -1.56, 3.12), (-0.10, -1.96, 2.97), (-0.16, -2.06, 2.85), (-0.24, -2.00, 2.81), 0.112, -0.08),
        ((0.26, -1.44, 3.08), (0.46, -1.78, 2.95), (0.58, -1.86, 2.81), (0.66, -1.74, 2.76), 0.114, 0.08),
        ((-0.26, -1.44, 3.08), (-0.46, -1.78, 2.95), (-0.58, -1.86, 2.81), (-0.66, -1.74, 2.76), 0.114, -0.08),
    ]
    for bi, (p0, p1, p2, p3, rad, swx) in enumerate(bang_tufts):
        parts.append(gmounts.add_path_loft(
            f"HairCT_BangBase_{bi}", m_hair,
            [(p0, rad * 0.90, rad * 0.78), (p1, rad, rad * 0.85), (p2, rad * 0.84, rad * 0.72), (p3, rad * 0.34, rad * 0.30)],
            n_seg=12, closed_caps=True,
        ))
        # Sunset-gold layered flame-tip curl hugging the scalloped bang sweep organically!
        parts.append(gmounts.add_path_loft(
            f"HairCT_BangGoldWave_{bi}", m_gold_tip,
            [
                ((p1[0], p1[1] - 0.025, p1[2] - 0.020), rad * 0.68, rad * 0.54),
                ((p2[0] + swx * 0.35, p2[1] - 0.032, p2[2] - 0.010), rad * 0.64, rad * 0.50),
                ((p3[0] + swx * 0.65, p3[1] - 0.015, p3[2] + 0.030), rad * 0.24, rad * 0.20),
            ],
            n_seg=10, closed_caps=True,
        ))

    # 3. Fluffy Spiky Flame Pony Mane Crest strictly along center midline (|X| <= 0.23 near ears so Ear1.L/R at X=±0.40 are 100% CLEAR!)
    parts.append(gmounts.add_path_loft("HairCT_CrestCore", m_hair, [
        ((0.0, -1.24, 3.16), 0.17, 0.16),
        ((0.0, -0.94, 3.00), 0.20, 0.22),
        ((0.0, -0.70, 2.66), 0.21, 0.23),
        ((0.0, -0.58, 2.26), 0.20, 0.21),
        ((0.0, -0.54, 1.80), 0.14, 0.15),
    ], n_seg=16, closed_caps=True))

    # 7 Bold Spiky Swept Flame Crest Spikes down crown & back neck (with alternating sunset-gold flame ridges!)
    crest_spikes = [
        ((0.0, -1.24, 3.18), (0.0, -1.14, 3.48), (0.0, -0.94, 3.66), 0.162),
        ((0.0, -1.04, 3.06), (0.0, -0.84, 3.34), (0.0, -0.58, 3.48), 0.175),
        ((0.0, -0.86, 2.86), (0.0, -0.60, 3.08), (0.0, -0.34, 3.16), 0.175),
        ((0.0, -0.72, 2.64), (0.0, -0.46, 2.80), (0.0, -0.22, 2.82), 0.170),
        ((0.0, -0.62, 2.38), (0.0, -0.36, 2.48), (0.0, -0.16, 2.46), 0.162),
        ((0.0, -0.56, 2.12), (0.0, -0.32, 2.18), (0.0, -0.18, 2.10), 0.148),
        ((0.0, -0.52, 1.88), (0.0, -0.32, 1.86), (0.0, -0.20, 1.76), 0.125),
    ]
    for si, (s0, s1, s2, sr) in enumerate(crest_spikes):
        parts.append(gmounts.add_path_loft(
            f"HairCT_CrestSpike_{si}", m_hair,
            [(s0, sr, sr * 1.08), (s1, sr * 0.80, sr * 0.86), (s2, sr * 0.22, sr * 0.24)],
            n_seg=14, closed_caps=True,
        ))
        g0 = (s0[0], s0[1] - 0.04, s0[2] + 0.05)
        g1 = (s1[0], s1[1] - 0.03, s1[2] + 0.06)
        g2 = (s2[0], s2[1] + 0.02, s2[2] + 0.05)
        parts.append(gmounts.add_path_loft(
            f"HairCT_CrestGold_{si}", m_gold_tip,
            [(g0, sr * 0.66, sr * 0.68), (g1, sr * 0.52, sr * 0.54), (g2, sr * 0.16, sr * 0.16)],
            n_seg=10, closed_caps=True,
        ))

    # Fluffy wispy cheek-and-neck flame tufts framing lower temples (completely below ears Z <= 2.75!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        parts.append(gmounts.add_path_loft(f"HairCT_CheekWisp_{tag}", m_hair, [
            ((side * 0.66, -1.36, 2.74), 0.120, 0.098),
            ((side * 0.78, -1.26, 2.44), 0.132, 0.110),
            ((side * 0.72, -1.16, 2.12), 0.052, 0.046),
        ], n_seg=12, closed_caps=True))
        parts.append(gmounts.add_path_loft(f"HairCT_NeckWisp_{tag}", m_gold_tip, [
            ((side * 0.26, -0.78, 2.66), 0.115, 0.098),
            ((side * 0.44, -0.66, 2.34), 0.120, 0.100),
            ((side * 0.42, -0.58, 2.00), 0.044, 0.040),
        ], n_seg=10, closed_caps=True))

    # 4. Prominent Ornate Brass Hearth Clip w/ glowing crimson-ember jewel perched cleanly on left temple forelock!
    cx, cy, cz = 0.46, -1.89, 2.98
    parts.extend([
        gmounts.add_sphere("HairCT_ClipBase", m_brass, (cx, cy, cz), scale=(0.135, 0.052, 0.088), rot=(math.radians(-16), math.radians(-30), 0), segs=16, rings=10, apply_loc=True),
        gmounts.add_sphere("HairCT_ClipGem", m_ember_gem, (cx + 0.024, cy - 0.044, cz), scale=(0.068, 0.036, 0.054), rot=(math.radians(-16), math.radians(-30), 0), segs=14, rings=10, apply_loc=True),
        gmounts.add_star_pin("HairCT_ClipStar", m_brass, (cx + 0.028, cy - 0.065, cz + 0.052), radius=0.060, thickness=0.026, rot=(math.radians(-16), math.radians(-30), 0)),
    ])

    hair_obj = gmounts.join_objects(parts, "MountHair_CalciferTuft")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_calcifer_tuft.glb"), "MountHairCalciferTuft_AO", 512)


# ===========================================================================
# 8. custom/mount_hair_sky_braids.glb — 8th Dwarf Pony Hairstyle
# ===========================================================================
def _add_mini_brass_anchor(parts, prefix, mat, loc, rot_deg=(0, 0, 0), scale=1.0):
    """Build a crisp miniature sculpted brass sky-captain anchor hairpin."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale
    # Anchor vertical shank, top crossbar, top ring & curved fluke arms
    pts_shank = [ctr + rmat @ Vector((0, 0, 0.068 * s)), ctr + rmat @ Vector((0, 0, -0.068 * s))]
    parts.append(gmounts.add_path_loft(f"{prefix}_Shank", mat, [(pts_shank[0], 0.015 * s, 0.014 * s), (pts_shank[1], 0.016 * s, 0.014 * s)], n_seg=8, closed_caps=True))
    pts_bar = [ctr + rmat @ Vector((-0.048 * s, 0, 0.034 * s)), ctr + rmat @ Vector((0.048 * s, 0, 0.034 * s))]
    parts.append(gmounts.add_path_loft(f"{prefix}_Cross", mat, [(pts_bar[0], 0.012 * s, 0.012 * s), (pts_bar[1], 0.012 * s, 0.012 * s)], n_seg=8, closed_caps=True))
    pts_fluke = [
        ctr + rmat @ Vector((-0.072 * s, 0, -0.018 * s)),
        ctr + rmat @ Vector((-0.044 * s, 0, -0.058 * s)),
        ctr + rmat @ Vector((0.0, 0, -0.072 * s)),
        ctr + rmat @ Vector((0.044 * s, 0, -0.058 * s)),
        ctr + rmat @ Vector((0.072 * s, 0, -0.018 * s)),
    ]
    parts.append(gmounts.add_path_loft(f"{prefix}_Fluke", mat, [(p, 0.015 * s, 0.013 * s) for p in pts_fluke], n_seg=8, closed_caps=True))
    parts.append(gmounts.add_sphere(f"{prefix}_Ring", mat, ctr + rmat @ Vector((0, 0, 0.084 * s)), scale=(0.024 * s, 0.016 * s, 0.024 * s), segs=10, rings=8, apply_loc=True))


def build_mount_hair_sky_braids():
    """8. mount_hair_sky_braids.glb — Sky-Captain double-braided pony mane in warm honey-chestnut w/ fluttering cobalt-and-gold wind ribbons & tiny brass anchor hairpins (ears & eyes 100% clear!)."""
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.64, 0.40, 0.22), roughness=0.58)
    m_ribbon = gmounts.make_mat("Hair_Ribbon", (0.16, 0.42, 0.86), roughness=0.44, coat=0.14)
    m_gold = gmounts.make_mat("Mane_AnchorGold", (0.98, 0.80, 0.28), roughness=0.24, metallic=0.68, coat=0.16)
    m_pearl = gmounts.make_mat("Hair_Pearl", (0.98, 0.96, 0.90), roughness=0.22, coat=0.40)

    parts = []

    # 1. Seamless watertight 360-deg cranial hood w/ clean ear root clearance & unicorn horn dimple!
    parts.append(gmounts.add_cranial_hair_shell(
        "HairSB_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=142.0,
        r_pad=0.036,
        thickness=0.044,
        nape_flare=0.19,
        nape_curl=0.036,
        horn_dimple=0.020,
        center_part_notch_deg=6.0,
    ))

    # 2. Smooth Center-Parted Sky-Captain Curtain Bangs curving proudly above eyes (Z >= 2.80!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for bi, (x_end, y_mid, y_end, z_end, rad) in enumerate([
            (0.24, -2.01, -1.96, 2.83, 0.114),
            (0.42, -1.94, -1.87, 2.80, 0.118),
            (0.58, -1.80, -1.72, 2.74, 0.112),
            (0.70, -1.62, -1.54, 2.66, 0.102),
        ]):
            parts.append(gmounts.add_path_loft(f"HairSB_Curtain_{tag}_{bi}", m_hair, [
                ((side * (0.06 + bi * 0.05), -1.52 + bi * 0.05, 3.16 - bi * 0.02), 0.100, 0.084),
                ((side * (x_end * 0.65), y_mid, 3.01 - bi * 0.02), rad, rad * 0.84),
                ((side * x_end, y_end, z_end), rad * 0.92, rad * 0.78),
                ((side * (x_end + 0.05), y_end + 0.10, z_end - 0.10), 0.044, 0.038),
            ], n_seg=12, closed_caps=True))

        # 3. Double-Braided Side Pony Plaits sweeping gracefully below & outside each ear (X=±0.72..0.82, Z=2.76..1.58 — 100% clear of ears!)
        braid_puffs = [
            ((side * 0.72, -1.24, 2.72), (0.155, 0.150, 0.175), (10, side * 18, side * 12)),
            ((side * 0.79, -1.20, 2.48), (0.160, 0.155, 0.180), (12, side * 14, side * -12)),
            ((side * 0.82, -1.16, 2.22), (0.155, 0.150, 0.175), (10, side * 10, side * 12)),
            ((side * 0.81, -1.12, 1.96), (0.145, 0.140, 0.165), (8, side * 6, side * -12)),
            ((side * 0.77, -1.08, 1.72), (0.128, 0.125, 0.145), (6, side * -6, side * 10)),
        ]
        for pi, (loc, sc, rdeg) in enumerate(braid_puffs):
            parts.append(gmounts.add_sphere(f"HairSB_BraidPuff_{tag}_{pi}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=16, rings=10, apply_loc=True))
        # Tapered fluffy brush tip at bottom of each braid
        parts.append(gmounts.add_path_loft(f"HairSB_BraidBrush_{tag}", m_hair, [
            ((side * 0.77, -1.08, 1.66), 0.095, 0.090),
            ((side * 0.75, -1.06, 1.50), 0.036, 0.036),
        ], n_seg=12, closed_caps=True))

        # Gleaming gold braid ties clasping each plait segment!
        for bti, (bloc, brot) in enumerate([
            ((side * 0.76, -1.22, 2.60), (10, side * 16, 0)),
            ((side * 0.81, -1.18, 2.35), (10, side * 12, 0)),
            ((side * 0.81, -1.14, 2.09), (8, side * 8, 0)),
            ((side * 0.79, -1.10, 1.84), (6, side * 0, 0)),
        ]):
            parts.append(gmounts.add_cylinder(f"HairSB_GoldBand_{tag}_{bti}", m_gold, bloc, radius=0.132 - bti * 0.008, depth=0.044, rot=tuple(math.radians(a) for a in brot), verts=18, apply_loc=True))

        # 4. Crisp Cobalt-and-Gold Wind Ribbon Bow & Fluttering Streamers at top of each side braid (below ear base!)
        bx, by, bz = side * 0.69, -1.24, 2.82
        parts.append(gmounts.add_sphere(f"HairSB_BowKnot_{tag}", m_pearl, (bx, by, bz), scale=(0.056, 0.052, 0.052), segs=12, rings=8, apply_loc=True))
        parts.append(gmounts.add_sphere(f"HairSB_BowLoopF_{tag}", m_ribbon, (bx + side * 0.04, by - 0.11, bz + 0.03), scale=(0.052, 0.115, 0.075), rot=(math.radians(16), side * math.radians(22), 0), segs=14, rings=10, apply_loc=True))
        parts.append(gmounts.add_sphere(f"HairSB_BowLoopB_{tag}", m_ribbon, (bx + side * 0.04, by + 0.11, bz + 0.03), scale=(0.052, 0.115, 0.075), rot=(math.radians(-16), side * math.radians(22), 0), segs=14, rings=10, apply_loc=True))
        # Fluttering cobalt & gold twin wind-streamers trailing joyfully back in airship breeze!
        parts.append(gmounts.add_path_loft(f"HairSB_WindRibbonA_{tag}", m_ribbon, [
            ((bx + side * 0.04, by + 0.04, bz - 0.02), 0.052, 0.022),
            ((bx + side * 0.22, by + 0.28, bz - 0.12), 0.062, 0.022),
            ((bx + side * 0.32, by + 0.56, bz - 0.24), 0.056, 0.018),
            ((bx + side * 0.28, by + 0.78, bz - 0.32), 0.028, 0.014),
        ], n_seg=10, closed_caps=True))
        parts.append(gmounts.add_path_loft(f"HairSB_WindRibbonGold_{tag}", m_gold, [
            ((bx + side * 0.03, by - 0.02, bz - 0.04), 0.034, 0.016),
            ((bx + side * 0.18, by + 0.20, bz - 0.22), 0.038, 0.016),
            ((bx + side * 0.26, by + 0.44, bz - 0.38), 0.032, 0.014),
            ((bx + side * 0.22, by + 0.62, bz - 0.48), 0.018, 0.010),
        ], n_seg=8, closed_caps=True))

        # 5. Crisp Sculpted Brass Anchor Hairpins standing proudly ON TOP of both front-temple bangs!
        _add_mini_brass_anchor(
            parts, f"HairSB_AnchorPin_{tag}", m_gold,
            loc=(side * 0.36, -2.01, 2.96),
            rot_deg=(-18, side * -26, side * 16),
            scale=1.28,
        )

    # Lush sculpted double-plaited back-neck braid spine standing PROUDLY outside cranial nape hood!
    parts.append(gmounts.add_path_loft("HairSB_BackCrestCore", m_hair, [
        ((0.0, -0.82, 2.94), 0.20, 0.18),
        ((0.0, -0.64, 2.58), 0.22, 0.20),
        ((0.0, -0.52, 2.18), 0.20, 0.19),
        ((0.0, -0.46, 1.78), 0.15, 0.15),
    ], n_seg=14, closed_caps=True))
    for bi, (bx_o, by_o, bz_o) in enumerate([
        (-0.10, -0.68, 2.78), (0.10, -0.66, 2.64),
        (-0.11, -0.58, 2.48), (0.11, -0.56, 2.32),
        (-0.09, -0.50, 2.16), (0.09, -0.48, 2.00),
        (0.00, -0.44, 1.82),
    ]):
        parts.append(gmounts.add_sphere(f"HairSB_BackPlait_{bi}", m_hair, (bx_o, by_o, bz_o), scale=(0.165, 0.155, 0.175), segs=14, rings=10, apply_loc=True))
    # Rear cobalt ribbon tie + gleaming gold bow + mini brass anchor charm on back braid!
    parts.append(gmounts.add_cylinder("HairSB_BackRibbonBand", m_ribbon, (0.0, -0.46, 1.92), radius=0.145, depth=0.056, rot=(math.radians(14), 0, 0), verts=18, apply_loc=True))
    parts.append(gmounts.add_cylinder("HairSB_BackGoldBand", m_gold, (0.0, -0.52, 2.24), radius=0.155, depth=0.044, rot=(math.radians(14), 0, 0), verts=18, apply_loc=True))
    _add_mini_brass_anchor(parts, "HairSB_AnchorBack", m_gold, loc=(0.0, -0.36, 2.50), rot_deg=(16, 0, 180), scale=1.35)

    hair_obj = gmounts.join_objects(parts, "MountHair_SkyBraids")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_sky_braids.glb"), "MountHairSkyBraids_AO", 512)


# ===========================================================================
# SILENT CYCLES VISUAL AUDIT CONTACT SHEETS (%TEMP%/r56_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.86, 0.91, 0.95)):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R56AuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 1.15

    def add_area(name, loc, rot_deg, energy, size=5.0, col=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)

    add_area("KeyLight", (-3.5, -6.8, 5.8), (52, 0, -24), 2200.0, 6.0, (1.0, 0.97, 0.92))
    add_area("FillLight", (4.8, -5.2, 4.2), (60, 0, 38), 1100.0, 6.5, (0.86, 0.93, 1.0))
    add_area("RimLight", (0.0, 6.0, 4.8), (122, 0, 180), 1200.0, 5.5, (1.0, 0.92, 0.80))
    return scene


def _import_glb_under_parent(glb_path, parent_obj, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    holder = bpy.data.objects.new("Holder_" + os.path.basename(glb_path), None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = parent_obj
    holder.location = Vector(loc)
    holder.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    holder.scale = (scale, scale, scale)
    for r in roots:
        r.parent = holder
    return holder, added


def _hide_nodes_by_substr(objs, substrs):
    for o in objs:
        if any(s in o.name for s in substrs):
            o.hide_render = True
            o.hide_viewport = True


def render_sheet_1_heroes_and_accessories():
    """Sheet 1: SheetaSkyCaptain (front + 3/4 + back w/ PropellerPack) & CalciferForgeSmith (front + 3/4 w/ EmberCrown + back w/ PropellerPack)."""
    scene = _setup_studio_scene((0.88, 0.92, 0.96))
    ped_mat = gcw.gmat("R56Ped", (0.76, 0.82, 0.72), roughness=0.76)

    sheeta_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "SheetaSkyCaptain.glb")
    smith_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "CalciferForgeSmith.glb")
    crown_glb = os.path.join(CUSTOM_DIR, "acc_head_calcifer_ember_crown.glb")
    pack_glb = os.path.join(CUSTOM_DIR, "acc_back_airship_propeller_pack.glb")

    # 2x3 studio layout:
    # Top row (Z=0.0):    Sheeta Front | Sheeta 3/4 w/ Crown | Sheeta Back-3/4 w/ Airship Pack
    # Bottom row (Z=-2.0): Smith Front | Smith 3/4 w/ Crown  | Smith Back-3/4 w/ Airship Pack (side-back check!)
    slots = [
        # (gx, gz, yaw_deg, hero_glb, is_male, add_crown, add_pack)
        (-1.45, 0.95, 0.0, sheeta_glb, False, False, False),
        (0.00, 0.95, -28.0, sheeta_glb, False, True, False),
        (1.45, 0.95, 148.0, sheeta_glb, False, False, True),
        (-1.45, -1.05, 0.0, smith_glb, True, False, False),
        (0.00, -1.05, -28.0, smith_glb, True, True, False),
        (1.45, -1.05, 118.0, smith_glb, True, True, True),  # side-rear angle specifically audits ZERO floating gap on back pack!
    ]

    for idx, (gx, gz, yaw, h_glb, is_male, add_crown, add_pack) in enumerate(slots):
        slot = bpy.data.objects.new(f"HeroSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        if add_crown:
            _hide_nodes_by_substr(h_objs, ["HeroTiara", "TiaraGem"])
            # Exact skin_applier.gd fallback socket on head bone (head_z_bl = 1.125)
            # Female: pos=(0, 0.340, -0.008) -> bl(0, +0.008, 1.465), sc=0.96
            # Male:   pos=(0, 0.360, -0.002) -> bl(0, +0.002, 1.485), sc=1.00
            c_loc = (0.0, 0.002, 1.485) if is_male else (0.0, 0.008, 1.465)
            c_sc = 1.00 if is_male else 0.96
            _import_glb_under_parent(crown_glb, slot, loc=c_loc, scale=c_sc)
        if add_pack:
            _hide_nodes_by_substr(h_objs, ["HeroCape", "CapeBorder"])
            # Exact skin_applier.gd fallback socket on spine_03 (z_bl = 0.98)
            # Female: f_pos=(0, 0.010, -0.155) -> bl(0, +0.155, 0.990), sc=0.90
            # Male:   m_pos=(0, 0.010, -0.168) -> bl(0, +0.168, 0.990), sc=0.96
            p_loc = (0.0, 0.168, 0.990) if is_male else (0.0, 0.155, 0.990)
            p_sc = 0.96 if is_male else 0.90
            _import_glb_under_parent(pack_glb, slot, loc=p_loc, scale=p_sc)
        gcw.add_prim("cyl", f"HeroPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("HeroCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.10
    cam = bpy.data.objects.new("HeroCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet1_heroes_crown_pack.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND56] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_chicken_costumes():
    """Sheet 2: Sky Pilot & Calcifer Hoodie overlaid on ACTUAL chicken_royal.glb (WITH comb visible to prove ZERO comb poke-through!) from Front, 3/4, and Back-Side."""
    scene = _setup_studio_scene((0.88, 0.93, 0.90))
    ped_mat = gcw.gmat("R56ChPed", (0.74, 0.82, 0.68), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    pilot_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_sky_pilot.glb")
    hoodie_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_calcifer_hoodie.glb")

    # 2x3 layout:
    # Top row:    Sky Pilot Front | Sky Pilot 3/4 | Sky Pilot Side-Back
    # Bottom row: Calcifer Hoodie Front | Calcifer Hoodie 3/4 | Calcifer Hoodie Side-Back
    slots = [
        (-1.40, 0.85, 0.0, pilot_glb),
        (0.00, 0.85, -34.0, pilot_glb),
        (1.40, 0.85, 132.0, pilot_glb),
        (-1.40, -0.90, 0.0, hoodie_glb),
        (0.00, -0.90, -34.0, hoodie_glb),
        (1.40, -0.90, 132.0, hoodie_glb),
    ]

    for idx, (gx, gz, yaw, outfit_glb) in enumerate(slots):
        slot = bpy.data.objects.new(f"ChickSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot)
        # Hide ONLY the built-in mini royal crown (leave the 3-lobe red comb VISIBLE on purpose to verify ZERO comb poke-through!)
        for ob in c_objs:
            if ob.type == "MESH" and ob.data:
                has_crown = any(m and "crown" in m.name.lower() for m in ob.data.materials)
                if has_crown:
                    bpy.ops.object.select_all(action="DESELECT")
                    ob.select_set(True)
                    bpy.context.view_layer.objects.active = ob
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.select_all(action="DESELECT")
                    bpy.ops.object.mode_set(mode="OBJECT")
                    for p in ob.data.polygons:
                        m = ob.data.materials[p.material_index] if p.material_index < len(ob.data.materials) else None
                        if m and "crown" in m.name.lower():
                            p.select = True
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.delete(type="FACE")
                    bpy.ops.object.mode_set(mode="OBJECT")
        _import_glb_under_parent(outfit_glb, slot)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.54, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("ChickCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 4.35
    cam = bpy.data.objects.new("ChickCam", cam_d)
    cam.location = Vector((0.0, -7.2, 0.68))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.68)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1150
    out_png = os.path.join(PREVIEW_DIR, "sheet2_chicken_costumes_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND56] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_pony_hairstyles():
    """Sheet 3: Calcifer Flame Tuft & Sky Captain Braids overlaid on ACTUAL Horse_White.glb from Front, 3/4, Side, and Back!"""
    scene = _setup_studio_scene((0.86, 0.91, 0.96))
    ped_mat = gcw.gmat("R56PonyPed", (0.70, 0.80, 0.66), roughness=0.74)

    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    tuft_glb = os.path.join(CUSTOM_DIR, "mount_hair_calcifer_tuft.glb")
    braids_glb = os.path.join(CUSTOM_DIR, "mount_hair_sky_braids.glb")

    # 2x3 layout:
    # Top row:    Calcifer Tuft Front | Calcifer Tuft 3/4 | Calcifer Tuft Side-Back
    # Bottom row: Sky Braids Front    | Sky Braids 3/4    | Sky Braids Side-Back
    slots = [
        (-3.60, 2.05, 0.0, tuft_glb),
        (0.00, 2.05, -38.0, tuft_glb),
        (3.60, 2.05, -125.0, tuft_glb),
        (-3.60, -1.95, 0.0, braids_glb),
        (0.00, -1.95, -38.0, braids_glb),
        (3.60, -1.95, -125.0, braids_glb),
    ]

    for idx, (gx, gz, yaw, hair_glb) in enumerate(slots):
        slot = bpy.data.objects.new(f"PonySlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(pony_glb, slot)
        _import_glb_under_parent(hair_glb, slot)
        gcw.add_prim("cyl", f"PonyPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.06), radius=1.45, depth=0.12, vertices=28)

    cam_d = bpy.data.cameras.new("PonyCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 11.4
    cam = bpy.data.objects.new("PonyCam", cam_d)
    cam.location = Vector((0.0, -14.0, 1.85))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.85)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1150
    out_png = os.path.join(PREVIEW_DIR, "sheet3_pony_hairstyles_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND56] Rendered Sheet 3 -> {out_png}")


def main():
    args = sys.argv
    if "--preview-only" not in args:
        only_flags = [a for a in args if a.startswith("--only-")]
        if not only_flags or "--only-heroes" in only_flags:
            build_sheeta_sky_captain_female()
            build_calcifer_forge_smith_male()
        if not only_flags or "--only-acc" in only_flags:
            build_calcifer_ember_crown()
            build_airship_propeller_pack()
        if not only_flags or "--only-chickens" in only_flags:
            build_chicken_sky_pilot()
            build_chicken_calcifer_hoodie()
        if not only_flags or "--only-ponies" in only_flags:
            build_mount_hair_calcifer_tuft()
            build_mount_hair_sky_braids()

    if "--no-preview" not in args:
        only_flags = [a for a in args if a.startswith("--only-")]
        if not only_flags or "--only-heroes" in only_flags or "--only-acc" in only_flags:
            render_sheet_1_heroes_and_accessories()
        if not only_flags or "--only-chickens" in only_flags:
            render_sheet_2_chicken_costumes()
        if not only_flags or "--only-ponies" in only_flags:
            render_sheet_3_pony_hairstyles()

    print("[ROUND56] COMPLETE!")


if __name__ == "__main__":
    main()
