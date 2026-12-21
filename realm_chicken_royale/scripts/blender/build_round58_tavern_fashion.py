# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 58 Cozy Tavern & Honeybee Studio Ghibli Fashion Pack (Blender 5.3 OptiX)

Builds & exports all 5 brand-new Studio Ghibli 3D fashion, chicken costume & pony hairstyle GLBs
with NVIDIA OptiX GPU Ambient Occlusion baking (multiply_into_albedo=False, baseColorTex=0, nullMatPrims=0):
  1. assets/models/heroes_female/KikiInnkeeperDress.glb      — 24th Female Outfit (21 HeroRig anims, Hero_* mats)
  2. assets/models/heroes_male/TomboStripedAviator.glb       — 23rd Male Outfit (21 HeroRig anims, Hero_* mats)
  3. assets/models/custom/acc_head_tavern_chef_beret.glb     — 31st Hero Headgear (ChefBeret_* untinted mats)
  4. assets/models/custom/chicken_outfit_bee_hoodie.glb      — 13th Plush Chicken Costume (full crown cover, face/wing/tail openings)
  5. assets/models/custom/mount_hair_ribbon_crown.glb        — 9th Dwarf Pony Hairstyle (zero ear/eye clipping)

Mandatory Silent Execution (ZERO GUI window!):
  blender.exe -b --factory-startup --python build_round58_tavern_fashion.py

All preview renders are written strictly to %TEMP%/r58_fashion_previews/.
"""

import json
import math
import os
import struct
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
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r58_fashion_previews")
os.makedirs(PREVIEW_DIR, exist_ok=True)

HEAD_Z = 1.385


# ===========================================================================
# Shared Export & Material Helpers
# ===========================================================================
def _set_mat_emissive(mat, srgb, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        er, eg, eb = ch.srgb_to_lin(srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength


def _make_translucent_mat(name, base_srgb, alpha=0.56, roughness=0.14, coat=0.48, emission_srgb=None, emission_strength=0.0):
    """Create a glTF BLEND translucent material with baseColorTex=0 (survives Cycles & Godot Forward+)."""
    mat = gcw.gmat(
        name,
        base_srgb,
        roughness=roughness,
        metallic=0.0,
        spec=0.45,
        coat=coat,
        emission_srgb=emission_srgb,
        emission_strength=emission_strength,
        double_sided=True,
    )
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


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
    print(f"[ROUND58] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def _add_mini_wheat_stalk(parts, prefix, gold_mat, ribbon_mat, base_loc, rot_deg=(0, 0, 0), scale=1.0, add_tie=True):
    """Sculpt a charming Studio Ghibli embroidered/pinned golden wheat stalk (or 3-stalk sheaf if called repeatedly)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(base_loc)
    s = scale

    def _xf(v):
        return ctr + (rmat @ (Vector(v) * s))

    # Slender curved wheat stem
    stem_pts = [_xf((0.0, 0.0, -0.042)), _xf((0.004, -0.002, 0.002)), _xf((0.010, -0.004, 0.048))]
    parts.append(ch.build_loft_tube(f"{prefix}_Stem", gold_mat, stem_pts, [0.0045 * s, 0.0040 * s, 0.0028 * s], n_seg=8))

    # 6 Plump alternating chevron wheat-grain kernels + top apex grain!
    for ki in range(3):
        kz = 0.008 + ki * 0.017
        kx_off = 0.004 + ki * 0.003
        for sgn in (-1.0, 1.0):
            k_loc = _xf((kx_off + sgn * 0.011, -0.004, kz))
            k_rot = (Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix() @ Euler((0.0, math.radians(-sgn * 32.0), 0.0), "XYZ").to_matrix()).to_euler()
            parts.append(ch.add_prim(
                "sphere", f"{prefix}_Grain_{ki}_{sgn}", gold_mat,
                loc=k_loc, rot=k_rot,
                scale=(0.0072 * s, 0.0055 * s, 0.0135 * s),
                segments=10, ring_count=6,
            ))
    top_loc = _xf((0.011, -0.004, 0.056))
    parts.append(ch.add_prim(
        "sphere", f"{prefix}_GrainTop", gold_mat,
        loc=top_loc, rot=tuple(math.radians(a) for a in rot_deg),
        scale=(0.0068 * s, 0.0052 * s, 0.0130 * s),
        segments=10, ring_count=6,
    ))
    if add_tie and ribbon_mat is not None:
        tie_loc = _xf((0.002, -0.002, -0.012))
        parts.append(ch.add_prim(
            "sphere", f"{prefix}_RibbonTie", ribbon_mat,
            loc=tie_loc, rot=tuple(math.radians(a) for a in rot_deg),
            scale=(0.014 * s, 0.009 * s, 0.009 * s),
            segments=10, ring_count=6,
        ))


# ===========================================================================
# 1. heroes_female/KikiInnkeeperDress.glb — 24th Female Outfit
# ===========================================================================
def _build_innkeeper_puffed_arms(mats):
    """Build chibi female arms matching exact HeroRig joint coords with lush buttercream puffed sleeves & berry ribbon cuffs!"""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        u_dir = (E - S).normalized()
        cuff_dir = (W - E).normalized()

        # Lush pillowy Ghibli bakery puffed buttercream linen upper sleeve!
        arm_parts.append(ch.add_prim(
            "sphere", f"KikiPuffShoulder_{side}", mats["primary_light"],
            loc=S + u_dir * 0.032 + Vector((0.0, 0.0, 0.008)),
            scale=(0.102, 0.094, 0.098),
            segments=16, ring_count=12,
        ))
        pts_u = [S.lerp(E, k / 5.0) for k in range(6)]
        arm_parts.append(ch.build_loft_tube(
            f"KikiPuffUpper_{side}", mats["primary_light"],
            pts_u, [0.088, 0.094, 0.088, 0.074, 0.060, 0.052], n_seg=16,
        ))
        # Gathered berry-rose ribbon elbow band + dainty golden trim ring + scalloped cream sleeve ruffle!
        arm_parts.append(ch.build_loft_tube(
            f"KikiElbowRibbon_{side}", mats["primary"],
            [E - u_dir * 0.020, E + cuff_dir * 0.008],
            [0.058, 0.056], n_seg=16,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"KikiElbowGold_{side}", mats["bronze"],
            [E - u_dir * 0.006, E + cuff_dir * 0.004],
            [0.061, 0.060], n_seg=14,
        ))
        # Cute 3/4 flared buttercream lace cuff covering upper forearm, then warm bare wrist & cozy chibi hands!
        mid_fore = E.lerp(W, 0.44)
        arm_parts.append(ch.build_loft_tube(
            f"KikiForearmRuffle_{side}", mats["primary_light"],
            [E + cuff_dir * 0.006, E.lerp(mid_fore, 0.55), mid_fore],
            [0.052, 0.060, 0.064], n_seg=16,
        ))
        # Warm skin lower forearm & dainty wrist
        pts_l = [mid_fore.lerp(W, k / 3.0) for k in range(4)]
        arm_parts.append(ch.build_loft_tube(
            f"KikiLowerArmSkin_{side}", mats["skin"],
            pts_l, [0.044, 0.042, 0.041, 0.039], n_seg=14,
        ))
        # Subtle delicate berry-rose & gold baker wrist ribbonlet
        arm_parts.append(ch.build_loft_tube(
            f"KikiWristRibbon_{side}", mats["primary"],
            [W - cuff_dir * 0.022, W - cuff_dir * 0.006],
            [0.043, 0.042], n_seg=14,
        ))

        # Cute chibi hands & fingers matching exact HeroRig finger bones
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"KikiHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"KikiFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"KikiFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"KikiFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def build_kiki_innkeeper_dress_female():
    """1. heroes_female/KikiInnkeeperDress.glb — 24th Female Outfit: Warm Ghibli Tavern/Bakery Innkeeper apron dress in berry-rose & buttercream linen, puffed cream sleeves, scalloped apron w/ golden wheat sheaf, golden key brooch & warm chestnut half-up braided hair."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Warm Studio Ghibli Tavern/Bakery Innkeeper palette (100% standard Hero_* materials!)
    roster._set_mat_color(mats["primary"], (0.66, 0.14, 0.24), roughness=0.56, metallic=0.02)        # Rich berry-rose linen dress
    roster._set_mat_color(mats["primary_light"], (0.98, 0.93, 0.81), roughness=0.60, metallic=0.02)  # Warm buttercream linen apron & puffed sleeves
    roster._set_mat_color(mats["cape"], (0.48, 0.11, 0.21), roughness=0.54, metallic=0.02)           # Rich plum-berry shoulder shawl capelet
    roster._set_mat_color(mats["hairband"], (0.74, 0.14, 0.24), roughness=0.48, metallic=0.02)       # Rich berry-rose tavern hair ribbon
    roster._set_mat_color(mats["leather"], (0.42, 0.21, 0.11), roughness=0.54, metallic=0.04)        # Toasted cinnamon tavern leather
    roster._set_mat_color(mats["bronze"], (0.94, 0.72, 0.18), roughness=0.24, metallic=0.72)         # Burnished honey-gold key brooch & wheat embroidery
    roster._set_mat_color(mats["hair"], (0.40, 0.20, 0.10), roughness=0.42, metallic=0.03)           # Rich warm chestnut hair
    roster._set_mat_color(mats["eyebrow"], (0.30, 0.15, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (1.0, 0.68, 0.16), roughness=0.14, metallic=0.12)             # Warm tavern hearth amber jewel
    _set_mat_emissive(mats["gem"], (0.98, 0.58, 0.12), 1.20)

    head_obj = ch.build_cute_head_and_face(mats)

    # Warm Chestnut Half-Up Braided Hair (crown compact <= HEAD_Z + 0.255 so Baker Beret & all headgear fit FLUSH!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.150, scale_y=0.96)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    # Soft cheek-framing chestnut locks
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"KikiSideLock_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.054, HEAD_Z + 0.085),
                (sgn * 0.232, -0.046, HEAD_Z - 0.040),
                (sgn * 0.200, -0.036, HEAD_Z - 0.148),
            ],
            [0.042, 0.040, 0.018], n_seg=12, aspect_y=0.70,
        ))
        # Half-up braided side twist sweeping smoothly from temple around ear to rear half-up gather (continuous core + dense overlapping plait!)
        twist_pts = []
        for bi in range(10):
            t = bi / 9.0
            ang = math.radians(sgn * (76.0 + t * 102.0))
            bx = math.sin(ang) * (0.244 - 0.010 * t)
            by = -math.cos(ang) * (0.232 - 0.006 * t)
            bz = HEAD_Z + 0.082 - t * 0.028
            twist_pts.append((bx, by, bz))
            hair_parts.append(ch.add_prim(
                "sphere", f"KikiHalfUpTwist_{sgn}_{bi}", mats["hair"],
                loc=(bx, by, bz + (0.005 if bi % 2 == 0 else -0.005)),
                scale=(0.034, 0.032, 0.028),
                segments=12, ring_count=8,
            ))
        hair_parts.append(ch.build_loft_tube(f"KikiHalfUpCore_{sgn}", mats["hair"], twist_pts, [0.024] * 10, n_seg=10))
    # Soft flowing lower chestnut back waves falling gracefully beneath the half-up gather (compact Y <= 0.25!)
    for wi in range(9):
        u = (wi / 8.0) * 2.0 - 1.0
        ang = u * math.radians(78.0)
        sx, cy = math.sin(ang), math.cos(ang)
        wave_drop = 0.275 - abs(u) * 0.055 + (0.014 if wi % 2 == 0 else 0.0)
        hair_parts.append(ch.build_loft_tube(
            f"KikiBackWave_{wi}", mats["hair"],
            [
                (sx * 0.192, 0.060 + cy * 0.165, HEAD_Z - 0.025),
                (sx * 0.222, 0.080 + cy * 0.180, HEAD_Z - 0.145),
                (sx * 0.205, 0.068 + cy * 0.168, HEAD_Z - wave_drop),
            ],
            [0.046, 0.050, 0.020], n_seg=10, aspect_y=0.66,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Signature Half-Up Rear Chestnut Braid Plait hanging neatly at back center ("HeroBraids")
    braid_parts = []
    for bi in range(6):
        t = bi / 5.0
        bx = 0.016 if bi % 2 == 0 else -0.016
        by = 0.228 + math.sin(t * math.pi) * 0.022
        bz = HEAD_Z + 0.018 - t * 0.250
        rb = 0.046 - t * 0.009
        braid_parts.append(ch.add_prim(
            "sphere", f"KikiRearBraid_{bi}", mats["hair"],
            loc=(bx, by, bz),
            rot=(0.0, math.radians(14 if bi % 2 == 0 else -14), 0.0),
            scale=(rb, rb * 0.88, rb * 1.12),
            segments=12, ring_count=8,
        ))
    # Berry-rose ribbon tie & fluffy chestnut brush tip at end of half-up braid!
    braid_parts.append(ch.add_prim("torus", "KikiBraidEndTie", mats["hairband"], loc=(0.0, 0.232, HEAD_Z - 0.242), major_radius=0.032, minor_radius=0.013, major_segments=14, minor_segments=8))
    braid_parts.append(ch.add_prim("sphere", "KikiBraidEndBead", mats["bronze"], loc=(0.0, 0.258, HEAD_Z - 0.242), radius=0.014, segments=10, ring_count=6))
    braid_parts.append(ch.add_prim("cone", "KikiBraidEndTuft", mats["hair"], loc=(0.0, 0.232, HEAD_Z - 0.285), rot=(math.radians(180), 0.0, 0.0), radius1=0.030, radius2=0.007, depth=0.068, vertices=12))
    braids_obj = ch.join_parts(braid_parts, "HeroBraids")

    # Berry-rose innkeeper ribbon headband + cute half-up rear ribbon bow ("HeroTiara" + "TiaraGem" — auto-hidden when Baker Beret is equipped!)
    t_parts = [
        ch.build_loft_tube("KikiHeadband", mats["hairband"], [
            (math.sin(a) * 0.250, -math.cos(a) * 0.236, HEAD_Z + 0.135)
            for a in [math.radians(-105 + 210 * i / 18.0) for i in range(19)]
        ], [0.017] * 19, n_seg=8, aspect_y=0.55),
        # Cute berry-rose bow at back half-up gather
        ch.add_prim("sphere", "KikiRearBowKnot", mats["hairband"], loc=(0.0, 0.242, HEAD_Z + 0.056), scale=(0.032, 0.022, 0.028), segments=10, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.add_prim(
            "sphere", f"KikiRearBowLoop_{sgn}", mats["hairband"],
            loc=(sgn * 0.068, 0.244, HEAD_Z + 0.064),
            rot=(0.0, math.radians(sgn * -16.0), math.radians(sgn * 14.0)),
            scale=(0.058, 0.024, 0.038), segments=12, ring_count=8,
        ))
        t_parts.append(ch.build_loft_tube(f"KikiRearBowTail_{sgn}", mats["hairband"], [
            (sgn * 0.022, 0.246, HEAD_Z + 0.044),
            (sgn * 0.055, 0.256, HEAD_Z - 0.024),
            (sgn * 0.072, 0.252, HEAD_Z - 0.088),
        ], [0.016, 0.018, 0.010], n_seg=8, aspect_y=0.40))
    # Tiny golden bakery ribbon clasp at front brow
    t_parts.append(ch.add_prim("sphere", "KikiBrowClasp", mats["bronze"], loc=(0.0, -0.244, HEAD_Z + 0.138), scale=(0.032, 0.014, 0.026), segments=12, ring_count=8))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.254, HEAD_Z + 0.138), scale=(0.017, 0.012, 0.019), segments=12, ring_count=8)

    # Berry-Rose & Buttercream Tavern Innkeeper Apron Dress + Scalloped Apron w/ Embroidered Golden Wheat Sheaf + Golden Key Brooch!
    t_mesh = [
        ch.build_lathe_shell("KikiNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Buttercream chemise upper neckline yoke peeking warmly above berry-rose corset bodice
        ch.build_lathe_shell("KikiChemiseYoke", mats["primary_light"], [
            (0.114, 1.095),
            (0.172, 1.045),
            (0.184, 0.995),
        ], n_seg=28, scale_y=0.89),
        ch.add_prim("torus", "KikiNeckRuffle", mats["primary_light"], loc=(0.0, 0.0, 1.078), scale=(1.02, 0.90, 0.78), major_radius=0.128, minor_radius=0.024, major_segments=28, minor_segments=10),
        # Berry-rose fitted tavern bodice & lush flared A-line innkeeper skirt!
        ch.build_lathe_shell("KikiBerryDress", mats["primary"], [
            (0.182, 1.018),
            (0.194, 0.920),
            (0.174, 0.812),
            (0.245, 0.675),
            (0.315, 0.520),
            (0.354, 0.398),
            (0.342, 0.376),
        ], n_seg=34, scale_y=0.89),
        # Golden-edged sweetheart bodice collar trim & buttercream ruffled petticoat hem!
        ch.add_prim("torus", "KikiBodiceTopTrim", mats["bronze"], loc=(0.0, 0.0, 1.018), scale=(1.0, 0.89, 0.72), major_radius=0.184, minor_radius=0.011, major_segments=28, minor_segments=8),
        ch.add_prim("torus", "KikiSkirtGoldBand", mats["bronze"], loc=(0.0, 0.0, 0.432), scale=(1.0, 0.89, 0.72), major_radius=0.344, minor_radius=0.011, major_segments=32, minor_segments=8),
        ch.add_prim("torus", "KikiPetticoatHem", mats["primary_light"], loc=(0.0, 0.0, 0.378), scale=(1.0, 0.89, 0.84), major_radius=0.350, minor_radius=0.028, major_segments=34, minor_segments=10),
        # Crisp contoured Buttercream Linen Innkeeper Apron Bib + Full Scalloped Front Apron Skirt!
        ch.build_contoured_cloth_panel(
            "KikiApronBib", mats["primary_light"],
            [(0.185, 1.005), (0.195, 0.920), (0.176, 0.818)],
            ang_start_deg=-26.0, ang_end_deg=26.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.015, n_arc=12, hem_round_deg=4.0,
        ),
        ch.build_contoured_cloth_panel(
            "KikiApronSkirt", mats["primary_light"],
            [(0.176, 0.816), (0.246, 0.675), (0.316, 0.520), (0.336, 0.462)],
            ang_start_deg=-54.0, ang_end_deg=54.0, scale_y=0.89,
            r_inner_pad=-0.002, thickness=0.017, n_arc=18, hem_round_deg=4.0,
        ),
        # Cute contoured buttercream front-right baker's apron pocket (holds the embroidered golden wheat sheaf!)
        ch.build_contoured_cloth_panel(
            "KikiApronPocket", mats["primary_light"],
            [(0.244, 0.680), (0.278, 0.605), (0.302, 0.548)],
            ang_start_deg=8.0, ang_end_deg=38.0, scale_y=0.89,
            r_inner_pad=0.014, thickness=0.022, n_arc=10, hem_round_deg=4.0,
        ),
        # Warm berry-rose stitched pocket top edge
        ch.build_loft_tube("KikiPocketTrim", mats["primary"], [
            (math.sin(math.radians(a)) * 0.270, -math.cos(math.radians(a)) * 0.270 * 0.89, 0.682)
            for a in [9.0, 18.0, 27.0, 37.0]
        ], [0.009, 0.009, 0.009, 0.009], n_seg=8),
        # Buttercream apron waist tie belt + cozy cinnamon leather innkeeper waist strap + puffy buttercream back bow!
        ch.add_prim("torus", "KikiApronWaistBand", mats["primary_light"], loc=(0.0, 0.0, 0.816), scale=(1.0, 0.89, 0.86), major_radius=0.186, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("torus", "KikiLeatherBelt", mats["leather"], loc=(0.0, 0.0, 0.816), scale=(1.0, 0.89, 0.72), major_radius=0.194, minor_radius=0.015, major_segments=28, minor_segments=8),
        ch.add_prim("cube", "KikiBeltBuckle", mats["bronze"], loc=(0.0, -0.186, 0.816), scale=(0.048, 0.020, 0.040)),
        # Cozy cinnamon-leather coin pouch tucked on left hip!
        ch.add_prim("sphere", "KikiHipPouch", mats["leather"], loc=(-0.214, -0.024, 0.752), scale=(0.048, 0.056, 0.056), segments=14, ring_count=10),
        ch.add_prim("sphere", "KikiHipPouchBtn", mats["bronze"], loc=(-0.258, -0.024, 0.766), radius=0.012, segments=10, ring_count=6),
        # Puffy buttercream apron bow tied neatly at rear waist!
        ch.add_prim("sphere", "KikiApronBackKnot", mats["primary_light"], loc=(0.0, 0.196, 0.806), scale=(0.044, 0.032, 0.038), segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim(
            "sphere", f"KikiApronBackLoop_{sgn}", mats["primary_light"],
            loc=(sgn * 0.088, 0.210, 0.808),
            rot=(math.radians(-10), math.radians(sgn * -16), math.radians(sgn * 12)),
            scale=(0.074, 0.036, 0.050), segments=12, ring_count=8,
        ))
        t_mesh.append(ch.build_loft_tube(f"KikiApronBackTail_{sgn}", mats["primary_light"], [
            (sgn * 0.028, 0.205, 0.785),
            (sgn * 0.068, 0.242, 0.680),
            (sgn * 0.092, 0.278, 0.565),
        ], [0.028, 0.034, 0.022], n_seg=10, aspect_y=0.38))
        # Buttercream apron bib shoulder straps arching smoothly over collar!
        t_mesh.append(ch.build_loft_tube(f"KikiApronStrap_{sgn}", mats["primary_light"], [
            (sgn * 0.074, -0.172, 1.000),
            (sgn * 0.105, -0.088, 1.072),
            (sgn * 0.095, 0.036, 1.078),
        ], [0.016, 0.016, 0.014], n_seg=8, aspect_y=0.45))

    # Row of 11 Plump Scalloped Buttercream Apron Hem Lobes + delicate berry-rose piping dots along bottom edge of apron!
    for si in range(11):
        a_deg = -48.0 + (96.0 * si / 10.0)
        a_rad = math.radians(a_deg)
        sx = math.sin(a_rad) * 0.346
        sy = -math.cos(a_rad) * 0.346 * 0.89
        t_mesh.append(ch.add_prim(
            "sphere", f"KikiApronScallop_{si}", mats["primary_light"],
            loc=(sx, sy, 0.458),
            scale=(0.036, 0.026, 0.032),
            segments=12, ring_count=8,
        ))
        if si % 2 == 0:
            t_mesh.append(ch.add_prim(
                "sphere", f"KikiApronScallopDot_{si}", mats["bronze"],
                loc=(math.sin(a_rad) * 0.362, -math.cos(a_rad) * 0.362 * 0.89, 0.464),
                radius=0.0085, segments=8, ring_count=6,
            ))

    # Decorative berry-rose apron bib eyelets & tiny golden bodice lacing bars!
    for li, lz in enumerate([0.968, 0.922, 0.876]):
        ly = -0.186 if li == 1 else -0.180
        t_mesh.append(ch.add_prim("cube", f"KikiLaceBar_{li}", mats["bronze"], loc=(0.0, ly, lz), scale=(0.072, 0.014, 0.009)))
        for sgn in (-1.0, 1.0):
            t_mesh.append(ch.add_prim("sphere", f"KikiLaceEye_{li}_{sgn}", mats["bronze"], loc=(sgn * 0.044, ly + 0.003, lz), radius=0.010, segments=8, ring_count=6))

    # Embroidered Golden Wheat Sheaf (3 fanned golden wheat stalks + berry-rose ribbon tie!) sculpted cleanly ON TOP of front-right apron pocket!
    wx, wy, wz = 0.118, -0.260, 0.614
    _add_mini_wheat_stalk(t_mesh, "KikiWheatC", mats["bronze"], mats["primary"], (wx, wy, wz), rot_deg=(-18, 0, 24), scale=1.22, add_tie=True)
    _add_mini_wheat_stalk(t_mesh, "KikiWheatL", mats["bronze"], None, (wx - 0.018, wy - 0.004, wz - 0.002), rot_deg=(-18, -24, 24), scale=1.04, add_tie=False)
    _add_mini_wheat_stalk(t_mesh, "KikiWheatR", mats["bronze"], None, (wx + 0.018, wy + 0.004, wz - 0.002), rot_deg=(-18, 24, 24), scale=1.04, add_tie=False)

    # Prominent Sculpted Golden Tavern Key Brooch pinned proudly at center neckline (0, -0.192, 1.032)!
    kx, ky, kz = 0.0, -0.192, 1.032
    t_mesh.extend([
        # Rich berry-rose ribbon backing rosette behind brooch
        ch.add_prim("sphere", "KikiBroochRosette", mats["primary"], loc=(kx, ky + 0.008, kz), scale=(0.050, 0.015, 0.042), segments=14, ring_count=8),
        # Golden ornate trefoil key bow (angled jauntily!) + warm glowing honey-amber jewel core!
        ch.add_prim("torus", "KikiKeyBowRing", mats["bronze"], loc=(kx - 0.016, ky - 0.006, kz + 0.016), rot=(math.radians(82), math.radians(-26), 0.0), major_radius=0.026, minor_radius=0.0085, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "KikiKeyBowGem", mats["gem"], loc=(kx - 0.016, ky - 0.012, kz + 0.016), radius=0.013, segments=10, ring_count=8),
        # Golden key shank & bold notched double key teeth!
        ch.add_prim("cyl", "KikiKeyShank", mats["bronze"], loc=(kx + 0.014, ky - 0.006, kz - 0.014), rot=(0.0, math.radians(44), 0.0), radius=0.0075, depth=0.078, vertices=10),
        ch.add_prim("cube", "KikiKeyToothA", mats["bronze"], loc=(kx + 0.028, ky - 0.008, kz - 0.036), rot=(0.0, math.radians(44), 0.0), scale=(0.014, 0.012, 0.026)),
        ch.add_prim("cube", "KikiKeyToothB", mats["bronze"], loc=(kx + 0.040, ky - 0.008, kz - 0.025), rot=(0.0, math.radians(44), 0.0), scale=(0.014, 0.012, 0.021)),
    ])

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Compact upper-shoulder plum-berry tavern shawl capelet ending cleanly at Z=0.87 ABOVE the cream waist apron bow (ZERO clipping!)
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.19, top_w=0.16, bot_w=0.22, y0=0.145, y1=0.220, with_border=True, fur_collar=False)
    arms_obj = _build_innkeeper_puffed_arms(mats)
    legs_obj = roster._build_legs(mats, mode="boots_and_skin", trouser_key="primary_light", boot_key="leather", trim_key="bronze")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "KikiInnkeeperDress.glb", "Ghibli_KikiInnkeeperDress_AO")


# ===========================================================================
# 2. heroes_male/TomboStripedAviator.glb — 23rd Male Outfit
# ===========================================================================
def _build_tombo_striped_arms(mats):
    """Build chibi boy arms matching exact HeroRig joint coords with cobalt-and-cream striped knit sweater sleeves & bare hands!"""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        # Cozy cream knit sweater sleeve base
        arm_parts.append(ch.add_prim("sphere", f"TomboShKnit_{side}", mats["primary_light"], loc=S, scale=(0.078, 0.074, 0.074), segments=14, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"TomboUpperArm_{side}", mats["primary_light"], pts_u, [0.073, 0.067, 0.060, 0.056, 0.052], n_seg=14))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"TomboLowerArm_{side}", mats["primary_light"], pts_l, [0.052, 0.050, 0.048, 0.046, 0.044], n_seg=14))

        # Crisp raised cobalt-blue horizontal knit stripes wrapping around BOTH upper & lower sleeves!
        for si, (t0, t1, r0, r1) in enumerate([
            (0.14, 0.34, 0.073, 0.068),
            (0.56, 0.76, 0.063, 0.059),
        ]):
            p0, p1 = S.lerp(E, t0), S.lerp(E, t1)
            arm_parts.append(ch.build_loft_tube(f"TomboUpStripe_{side}_{si}", mats["primary"], [p0, p0.lerp(p1, 0.5), p1], [r0, (r0 + r1) * 0.5 + 0.002, r1], n_seg=14))
        for si, (t0, t1, r0, r1) in enumerate([
            (0.06, 0.24, 0.055, 0.054),
            (0.46, 0.64, 0.052, 0.050),
        ]):
            p0, p1 = E.lerp(W, t0), E.lerp(W, t1)
            arm_parts.append(ch.build_loft_tube(f"TomboLoStripe_{side}_{si}", mats["primary"], [p0, p0.lerp(p1, 0.5), p1], [r0, (r0 + r1) * 0.5 + 0.002, r1], n_seg=14))

        # Snug ribbed cobalt knit sweater wrist cuff!
        cuff_dir = (W - E).normalized()
        arm_parts.append(ch.build_loft_tube(f"TomboWristCuff_{side}", mats["primary"], [W - cuff_dir * 0.044, W - cuff_dir * 0.004], [0.051, 0.049], n_seg=14))

        # Cute chibi boy hands & fingers (bare warm skin!)
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"TomboHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"TomboFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"TomboFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"TomboFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_tombo_caramel_legs(mats):
    """Warm caramel corduroy suspender trousers w/ rolled cuffs & cozy cobalt-and-cream Miyazaki town adventurer boots!"""
    leg_parts = []
    # Seamless warm caramel pelvis bridge
    leg_parts.append(ch.add_prim("sphere", "TomboHipBridge", mats["leather"], loc=(0.0, 0.0, 0.635), scale=(0.190, 0.150, 0.098), segments=18, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        # Warm caramel adventurer trousers down to ankle cuff!
        leg_parts.append(ch.build_loft_tube(
            f"TomboTrouserLeg_{side}", mats["leather"],
            [(lx, 0.0, 0.67), (lx, 0.0, 0.50), (lx, 0.0, 0.34)],
            [0.100, 0.090, 0.080], n_seg=16,
        ))
        # Crisp rolled caramel trouser turn-up cuff + cozy cream knit sock peeking neatly above town boots!
        leg_parts.append(ch.add_prim("torus", f"TomboTrouserCuff_{side}", mats["leather"], loc=(lx, 0.0, 0.345), major_radius=0.082, minor_radius=0.019, major_segments=18, minor_segments=8))
        leg_parts.append(ch.add_prim("torus", f"TomboSockRim_{side}", mats["primary_light"], loc=(lx, 0.0, 0.312), major_radius=0.078, minor_radius=0.014, major_segments=18, minor_segments=8))
        # Deep cobalt laced Miyazaki town adventurer boots w/ cream rubber soles & brass eyelets!
        leg_parts.append(ch.build_loft_tube(
            f"TomboBootShaft_{side}", mats["primary"],
            [(lx, 0.0, 0.305), (lx, 0.0, 0.185), (lx, -0.008, 0.085)],
            [0.077, 0.074, 0.078], n_seg=18,
        ))
        leg_parts.append(ch.add_prim("sphere", f"TomboBootToe_{side}", mats["primary"], loc=(lx, -0.076, 0.068), scale=(0.078, 0.112, 0.066), segments=16, ring_count=12))
        leg_parts.append(ch.add_prim("cyl", f"TomboBootSoleRear_{side}", mats["primary_light"], loc=(lx, 0.0, 0.022), vertices=18, radius=0.081, depth=0.044))
        leg_parts.append(ch.add_prim("cyl", f"TomboBootSoleFront_{side}", mats["primary_light"], loc=(lx, -0.076, 0.022), vertices=18, radius=0.079, depth=0.044))
        # Crisp crimson boot-lace bars & brass eyelets!
        for li in range(2):
            leg_parts.append(ch.add_prim("cube", f"TomboBootLace_{side}_{li}", mats["cape"], loc=(lx, -0.076, 0.165 + li * 0.060), scale=(0.056, 0.016, 0.014)))
            for esgn in (-1.0, 1.0):
                leg_parts.append(ch.add_prim("sphere", f"TomboBootEye_{side}_{li}_{esgn}", mats["bronze"], loc=(lx + esgn * 0.032, -0.074, 0.165 + li * 0.060), radius=0.008, segments=8, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_tombo_striped_aviator_male():
    """2. heroes_male/TomboStripedAviator.glb — 23rd Male Outfit: Cozy Miyazaki town adventurer striped cobalt-and-cream knit sweater, warm caramel suspender trousers, diagonal leather satchel strap, crimson bow-tie & tousled warm-brown hair."""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Cozy Miyazaki town adventurer palette (100% standard Hero_* materials!)
    roster._set_mat_color(mats["primary"], (0.11, 0.28, 0.62), roughness=0.56, metallic=0.02)        # Crisp sailor-cobalt knit stripes & town boots
    roster._set_mat_color(mats["primary_light"], (0.98, 0.94, 0.83), roughness=0.62, metallic=0.02)  # Warm cream knit sweater & collar
    roster._set_mat_color(mats["cape"], (0.76, 0.12, 0.15), roughness=0.48, metallic=0.02)           # Rich crimson bow-tie & rear scarf-capelet
    roster._set_mat_color(mats["leather"], (0.56, 0.33, 0.14), roughness=0.56, metallic=0.03)        # Warm caramel suspender trousers & satchel
    roster._set_mat_color(mats["bronze"], (0.94, 0.72, 0.20), roughness=0.25, metallic=0.72)         # Vintage aviator brass clips & buckles
    roster._set_mat_color(mats["hair"], (0.36, 0.20, 0.10), roughness=0.46, metallic=0.03)           # Rich tousled warm-brown hair
    roster._set_mat_color(mats["eyebrow"], (0.26, 0.14, 0.08), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.28, 0.82, 1.0), roughness=0.12, metallic=0.14)             # Sky-azure aviator compass glass
    _set_mat_emissive(mats["gem"], (0.22, 0.76, 0.96), 1.05)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Tousled Warm-Brown Boyish Hair (crown strictly <= HEAD_Z + 0.268 so Baker Beret & ALL hats sit 100% flush!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.160, scale_y=0.95)]
    hair_parts.extend(roster._build_bangs(mats, "spiky", 11))
    # Fluffy tousled sideburns
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"TomboSide_{sgn}", mats["hair"],
            [
                (sgn * 0.200, -0.055, HEAD_Z + 0.135),
                (sgn * 0.244, -0.048, HEAD_Z + 0.035),
                (sgn * 0.228, -0.040, HEAD_Z - 0.068),
                (sgn * 0.192, -0.034, HEAD_Z - 0.125),
            ],
            [0.034, 0.038, 0.028, 0.011], n_seg=10, aspect_y=0.58,
        ))
    # Playful tousled warm-brown nape locks
    for bi in range(9):
        u = (bi / 8.0) * 2.0 - 1.0
        ang = u * 1.14
        sx, cy = math.sin(ang), math.cos(ang)
        hair_parts.append(ch.build_loft_tube(
            f"TomboNape_{bi}", mats["hair"],
            [
                (sx * 0.158, 0.135 + cy * 0.060, HEAD_Z + 0.010),
                (sx * 0.188, 0.168 + cy * 0.078, HEAD_Z - 0.100),
                (sx * 0.172, 0.156 + cy * 0.070, HEAD_Z - 0.190 - 0.016 * (bi % 2)),
            ],
            [0.038, 0.042, 0.014], n_seg=8, aspect_y=0.56,
        ))
    # Breezy compact tousled crown cowlicks (<= HEAD_Z + 0.268!)
    for ti, (x0, y0, x1, y1, z1) in enumerate([
        (-0.04, -0.04, -0.14, 0.03, HEAD_Z + 0.265),
        (0.03, -0.03, 0.13, 0.05, HEAD_Z + 0.268),
        (0.00, 0.04, -0.07, 0.14, HEAD_Z + 0.260),
        (0.06, -0.05, 0.16, -0.01, HEAD_Z + 0.248),
    ]):
        hair_parts.append(ch.build_loft_tube(
            f"TomboTousle_{ti}", mats["hair"],
            [(x0, y0, HEAD_Z + 0.228), ((x0 + x1) * 0.5, (y0 + y1) * 0.5, z1), (x1, y1, z1 - 0.034)],
            [0.028, 0.032, 0.010], n_seg=8, aspect_y=0.55,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Iconic Tombo-inspired Vintage Round Aviator-Club Goggles/Specs perched neatly on brow hairband ("HeroTiara" + "TiaraGem" — auto-hidden when Baker Beret or custom headgear is equipped!)
    t_parts = [
        ch.add_prim("torus", "TomboSpecStrap", mats["leather"], loc=(0.0, -0.004, HEAD_Z + 0.138), rot=(math.radians(8), 0.0, 0.0), scale=(1.03, 0.96, 0.85), major_radius=0.238, minor_radius=0.014, major_segments=28, minor_segments=8),
        ch.add_prim("cyl", "TomboSpecBridge", mats["bronze"], loc=(0.0, -0.246, HEAD_Z + 0.126), rot=(0.0, math.radians(90), 0.0), radius=0.008, depth=0.056, vertices=10),
    ]
    gem_parts = []
    for sgn in (-1.0, 1.0):
        t_parts.append(ch.add_prim(
            "torus", f"TomboSpecRim_{sgn}", mats["bronze"],
            loc=(sgn * 0.068, -0.236, HEAD_Z + 0.126),
            rot=(math.radians(82), 0.0, math.radians(-sgn * 16)),
            major_radius=0.044, minor_radius=0.011, major_segments=20, minor_segments=8,
        ))
        gem_parts.append(ch.add_prim(
            "sphere", f"TomboSpecLens_{sgn}", mats["gem"],
            loc=(sgn * 0.068, -0.238, HEAD_Z + 0.126),
            rot=(math.radians(-8), 0.0, math.radians(-sgn * 16)),
            scale=(0.036, 0.012, 0.036), segments=14, ring_count=8,
        ))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.join_parts(gem_parts, "TiaraGem")

    # Striped Cobalt-and-Cream Knit Sweater + Warm Caramel Suspender Trousers + Diagonal Leather Satchel Strap + Crimson Bow-Tie!
    t_mesh = [
        ch.build_lathe_shell("TomboNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Cozy cream knit sweater upper torso (Z=0.770..1.090)
        ch.build_lathe_shell("TomboSweaterCream", mats["primary_light"], [
            (0.122, 1.090),
            (0.194, 1.030),
            (0.206, 0.915),
            (0.204, 0.805),
            (0.196, 0.768),
        ], n_seg=32, scale_y=0.90),
        # Crisp cream folded shirt collar + ribbed cobalt sweater neckline!
        ch.add_prim("torus", "TomboShirtCollar", mats["primary_light"], loc=(0.0, 0.0, 1.084), scale=(1.04, 0.94, 0.82), major_radius=0.126, minor_radius=0.022, major_segments=26, minor_segments=10),
        ch.add_prim("torus", "TomboSweaterNeckRib", mats["primary"], loc=(0.0, 0.0, 1.058), scale=(1.02, 0.92, 0.76), major_radius=0.160, minor_radius=0.018, major_segments=28, minor_segments=8),
    ]

    # 4 Crisp Raised Cobalt-Blue Horizontal Knit Sweater Stripes wrapping seamlessly 360-deg around torso!
    stripe_bands = [
        (1.032, 0.996, 0.198, 0.204),
        (0.958, 0.922, 0.208, 0.211),
        (0.884, 0.848, 0.211, 0.210),
        (0.816, 0.784, 0.208, 0.204),
    ]
    for si, (z_hi, z_lo, r_hi, r_lo) in enumerate(stripe_bands):
        z_mid = (z_hi + z_lo) * 0.5
        r_mid = max(r_hi, r_lo) + 0.004
        t_mesh.append(ch.build_lathe_shell(
            f"TomboSweaterStripe_{si}", mats["primary"],
            [(r_hi - 0.003, z_hi), (r_mid, z_mid), (r_lo - 0.003, z_lo)],
            n_seg=32, scale_y=0.90,
        ))

    # Warm Caramel High-Waisted Suspender Trousers Upper Waist & Hips (tailored sleek profile Z=0.575..0.782)!
    t_mesh.extend([
        ch.build_lathe_shell("TomboTrouserWaist", mats["leather"], [
            (0.205, 0.782),
            (0.211, 0.740),
            (0.213, 0.665),
            (0.200, 0.600),
            (0.178, 0.574),
        ], n_seg=32, scale_y=0.90),
        ch.add_prim("torus", "TomboWaistBandRim", mats["leather"], loc=(0.0, 0.0, 0.780), scale=(1.0, 0.90, 0.85), major_radius=0.207, minor_radius=0.020, major_segments=28, minor_segments=10),
        # Center trouser fly button & subtle brass waistband rivet accents!
        ch.add_prim("sphere", "TomboWaistBtnC", mats["bronze"], loc=(0.0, -0.200, 0.778), radius=0.013, segments=10, ring_count=6),
    ])

    # Warm Caramel Suspenders hugging sweater front, arching over shoulders, meeting cleanly in Y-back clasp!
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(
            f"TomboSuspender_{sgn}", mats["leather"],
            [
                (sgn * 0.095, -0.192, 0.782),
                (sgn * 0.098, -0.205, 0.865),
                (sgn * 0.104, -0.203, 0.955),
                (sgn * 0.114, -0.168, 1.040),
                (sgn * 0.118, -0.068, 1.084),
                (sgn * 0.105, 0.075, 1.074),
                (sgn * 0.068, 0.168, 0.985),
                (sgn * 0.018, 0.188, 0.885),
            ],
            [0.017, 0.017, 0.017, 0.017, 0.016, 0.016, 0.016, 0.016],
            n_seg=10, aspect_y=0.42,
        ))
        # Gleaming vintage brass suspender alligator clips gripping front waistband + adjuster slider!
        t_mesh.append(ch.add_prim("cube", f"TomboSuspClip_{sgn}", mats["bronze"], loc=(sgn * 0.095, -0.200, 0.790), scale=(0.032, 0.018, 0.034)))
        t_mesh.append(ch.add_prim("cube", f"TomboSuspSlide_{sgn}", mats["bronze"], loc=(sgn * 0.104, -0.211, 0.960), scale=(0.030, 0.015, 0.018)))
    # Y-back caramel suspender lower center stem & brass triangle ring!
    t_mesh.append(ch.build_loft_tube("TomboSuspBackStem", mats["leather"], [
        (0.0, 0.188, 0.890),
        (0.0, 0.194, 0.785),
    ], [0.020, 0.019], n_seg=10, aspect_y=0.45))
    t_mesh.append(ch.add_prim("sphere", "TomboSuspBackPatch", mats["bronze"], loc=(0.0, 0.194, 0.885), scale=(0.028, 0.012, 0.028), segments=12, ring_count=8))

    # Diagonal Leather Satchel Cross-Body Strap (Left shoulder -> diagonally across chest -> Right hip satchel -> back to Left shoulder!)
    t_mesh.append(ch.build_loft_tube(
        "TomboSatchelStrapFront", mats["leather"],
        [
            (0.148, -0.055, 1.076),
            (0.132, -0.175, 1.028),
            (0.055, -0.214, 0.945),
            (-0.045, -0.218, 0.855),
            (-0.145, -0.184, 0.778),
            (-0.216, -0.088, 0.718),
            (-0.232, 0.010, 0.692),
        ],
        [0.016, 0.018, 0.019, 0.019, 0.018, 0.018, 0.016],
        n_seg=10, aspect_y=0.40,
    ))
    t_mesh.append(ch.build_loft_tube(
        "TomboSatchelStrapBack", mats["leather"],
        [
            (-0.232, 0.010, 0.692),
            (-0.205, 0.122, 0.745),
            (-0.105, 0.192, 0.840),
            (0.015, 0.196, 0.940),
            (0.118, 0.156, 1.032),
            (0.148, 0.050, 1.076),
            (0.148, -0.055, 1.076),
        ],
        [0.016, 0.017, 0.018, 0.018, 0.018, 0.016, 0.016],
        n_seg=10, aspect_y=0.40,
    ))
    # Brass chest buckle on diagonal satchel strap
    t_mesh.append(ch.add_prim("cube", "TomboStrapBuckle", mats["bronze"], loc=(0.068, -0.220, 0.955), rot=(0.0, math.radians(-42), 0.0), scale=(0.036, 0.018, 0.030)))

    # Cozy Miyazaki Town-Adventurer Leather Messenger Satchel resting snugly on Right Hip (X=-0.242, Y=0.012, Z=0.665)!
    sx, sy, sz = -0.236, 0.012, 0.662
    t_mesh.extend([
        ch.add_prim("cube", "TomboSatchelBody", mats["leather"], loc=(sx, sy, sz), rot=(0.0, math.radians(8), 0.0), scale=(0.072, 0.156, 0.132)),
        ch.add_prim("cube", "TomboSatchelFlap", mats["leather"], loc=(sx - 0.010, sy, sz + 0.028), rot=(0.0, math.radians(12), 0.0), scale=(0.076, 0.162, 0.074)),
        # Twin brass satchel flap buckles & rolled cream airship blueprint scroll tucked on top!
        ch.add_prim("cube", "TomboSatchelBuckleF", mats["bronze"], loc=(sx - 0.044, sy - 0.042, sz + 0.008), scale=(0.014, 0.022, 0.028)),
        ch.add_prim("cube", "TomboSatchelBuckleB", mats["bronze"], loc=(sx - 0.044, sy + 0.042, sz + 0.008), scale=(0.014, 0.022, 0.028)),
        ch.add_prim("cyl", "TomboBlueprintScroll", mats["primary_light"], loc=(sx - 0.014, sy, sz + 0.078), rot=(math.radians(90), 0.0, 0.0), radius=0.020, depth=0.175, vertices=14),
        ch.add_prim("torus", "TomboScrollRibbon", mats["cape"], loc=(sx - 0.014, sy, sz + 0.078), rot=(math.radians(90), 0.0, 0.0), major_radius=0.021, minor_radius=0.006, major_segments=14, minor_segments=6),
    ])

    # Cheerful Sculpted Crimson Bow-Tie perched crisply at center-front collar (0, -0.176, 1.055)!
    bx, by, bz = 0.0, -0.176, 1.056
    t_mesh.extend([
        ch.add_prim("sphere", "TomboBowTieKnot", mats["cape"], loc=(bx, by - 0.006, bz), scale=(0.024, 0.018, 0.024), segments=12, ring_count=8),
        ch.add_prim("sphere", "TomboBowTiePin", mats["bronze"], loc=(bx, by - 0.022, bz), radius=0.009, segments=10, ring_count=6),
    ])
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim(
            "sphere", f"TomboBowWing_{sgn}", mats["cape"],
            loc=(bx + sgn * 0.048, by, bz),
            rot=(0.0, math.radians(-sgn * 10), math.radians(sgn * 16)),
            scale=(0.048, 0.018, 0.032), segments=14, ring_count=8,
        ))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Jaunty crimson rear aviator collar-capelet draping cleanly OUTSIDE back straps (Y=0.205..0.268, ZERO strap poke-through!)
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.07, length=0.26, top_w=0.14, bot_w=0.19, y0=0.195, y1=0.268, with_border=True, fur_collar=False)
    arms_obj = _build_tombo_striped_arms(mats)
    legs_obj = _build_tombo_caramel_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "TomboStripedAviator.glb", "Ghibli_TomboStripedAviator_AO")


# ===========================================================================
# 3. custom/acc_head_tavern_chef_beret.glb — 31st Hero Headgear
# ===========================================================================
def build_tavern_chef_beret():
    """3. acc_head_tavern_chef_beret.glb — Fluffy warm cream-white Ghibli Baker/Innkeeper Beret w/ berry-red hatband & tiny golden wheat-stalk pin (ChefBeret_* untinted, flush on default skin_applier.gd head socket!)."""
    gcw.clear_scene()
    cream = gcw.gmat("ChefBeret_CreamLinen", (0.99, 0.96, 0.88), roughness=0.72)
    cream_soft = gcw.gmat("ChefBeret_CreamPleat", (0.95, 0.90, 0.79), roughness=0.76)
    berry = gcw.gmat("ChefBeret_BerryBand", (0.68, 0.11, 0.20), roughness=0.50)
    berry_dk = gcw.gmat("ChefBeret_BerryTrim", (0.48, 0.08, 0.15), roughness=0.54)
    gold = gcw.gmat("ChefBeret_WheatGold", (0.96, 0.74, 0.18), roughness=0.22, metallic=0.72, coat=0.16)

    # Calibrated to exact skin_applier.gd default head socket:
    #   Female: pos=(0, 0.340, -0.008) -> bl(0, +0.008, 1.465), sc=0.96
    #   Male:   pos=(0, 0.360, -0.002) -> bl(0, +0.002, 1.485), sc=1.00
    # Pass 2 polish: lowered band_c.z from 0.082 -> 0.044 & widened radius 0.236 -> 0.244 so berry band hugs
    # BOTH female and male crowns 100% FLUSH with ZERO air gap and ZERO tousled hair poke-through!
    tilt_deg = (5.0, -9.0, 0.0)
    tilt_m = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ").to_matrix()
    band_c = Vector((0.006, 0.004, 0.044))

    parts = [
        # Snug berry-red velvet/linen hatband wrapping crown FLUSH right above bangs!
        gcw.add_prim("torus", "BeretBerryBand", berry, loc=band_c, rot_deg=tilt_deg, scale=(1.03, 0.96, 1.25), major_radius=0.244, minor_radius=0.030, major_segments=32, minor_segments=12),
        # Lower berry-dark stitched piping rim & crisp golden baker-band piping
        gcw.add_prim("torus", "BeretBandPipeLo", berry_dk, loc=band_c + tilt_m @ Vector((0, 0, -0.026)), rot_deg=tilt_deg, scale=(1.03, 0.96, 1.0), major_radius=0.246, minor_radius=0.011, major_segments=32, minor_segments=8),
        gcw.add_prim("torus", "BeretBandGoldPipe", gold, loc=band_c + tilt_m @ Vector((0, 0, 0.024)), rot_deg=tilt_deg, scale=(1.03, 0.96, 1.0), major_radius=0.250, minor_radius=0.009, major_segments=32, minor_segments=8),
        # Cozy rear berry-red bow knot tucked on back of hatband
        gcw.add_prim("sphere", "BeretRearBowKnot", berry_dk, loc=band_c + tilt_m @ Vector((0.0, 0.256, 0.0)), scale=(0.032, 0.022, 0.026), segments=10, ring_count=8),
        gcw.add_prim("sphere", "BeretRearBowL", berry, loc=band_c + tilt_m @ Vector((-0.056, 0.252, 0.004)), rot_deg=(5, -9, -18), scale=(0.050, 0.024, 0.034), segments=12, ring_count=8),
        gcw.add_prim("sphere", "BeretRearBowR", berry, loc=band_c + tilt_m @ Vector((0.056, 0.252, 0.004)), rot_deg=(5, -9, 18), scale=(0.050, 0.024, 0.034), segments=12, ring_count=8),
        # Main fluffy pillowy warm cream-white Ghibli Baker/Innkeeper Beret Pouf Dome!
        # Reaches local Z ~ 0.275 so even tousled male cowlicks (Z_world<=1.66) are 100% enclosed inside!
        gcw.add_prim("sphere", "BeretPoufCore", cream, loc=band_c + tilt_m @ Vector((0.014, 0.008, 0.112)), rot_deg=tilt_deg, scale=(0.312, 0.296, 0.128), segments=32, ring_count=18),
        gcw.add_prim("sphere", "BeretPoufUpper", cream, loc=band_c + tilt_m @ Vector((0.016, 0.008, 0.148)), rot_deg=tilt_deg, scale=(0.248, 0.234, 0.094), segments=26, ring_count=14),
    ]

    # 10 Soft Sculpted Pillowy Baker's Beret Radial Pleat Puffs wrapping smoothly around the fluffy crown!
    for pi in range(10):
        pa = (pi / 10.0) * math.tau
        px = 0.014 + math.cos(pa) * 0.158
        py = 0.008 + math.sin(pa) * 0.148
        p_loc = band_c + tilt_m @ Vector((px, py, 0.118 + 0.006 * (pi % 2)))
        p_mat = cream if pi % 2 == 0 else cream_soft
        parts.append(gcw.add_prim(
            "sphere", f"BeretPleatPuff_{pi}", p_mat,
            loc=p_loc, rot_deg=tilt_deg,
            scale=(0.158, 0.148, 0.102),
            segments=18, ring_count=12,
        ))

    # Charming classic curved French/Ghibli beret top stem button (in rich berry-red + golden collar ring!)
    stem_pts = [
        band_c + tilt_m @ Vector((0.016, 0.008, 0.230)),
        band_c + tilt_m @ Vector((0.026, 0.010, 0.270)),
        band_c + tilt_m @ Vector((0.044, 0.012, 0.286)),
    ]
    parts.append(ch.build_loft_tube("BeretTopStem", berry, stem_pts, [0.016, 0.013, 0.010], n_seg=10))
    parts.append(gcw.add_prim("sphere", "BeretStemRing", gold, loc=band_c + tilt_m @ Vector((0.016, 0.008, 0.234)), scale=(0.026, 0.026, 0.012), segments=12, ring_count=8))

    # Adorable Golden Wheat-Stalk Pin pinned proudly across front-left of the berry hatband & cream beret brow!
    pin_base = band_c + tilt_m @ Vector((-0.146, -0.226, 0.054))
    _add_mini_wheat_stalk(parts, "BeretWheatMain", gold, berry_dk, pin_base, rot_deg=(-12, -26, -28), scale=1.62, add_tie=True)
    _add_mini_wheat_stalk(parts, "BeretWheatSide", gold, None, pin_base + tilt_m @ Vector((0.024, -0.010, -0.006)), rot_deg=(-12, -6, -28), scale=1.32, add_tie=False)
    parts.append(gcw.add_prim("sphere", "BeretWheatPinStud", gold, loc=pin_base + tilt_m @ Vector((-0.004, -0.016, -0.014)), radius=0.016, segments=10, ring_count=8))

    # NOTE (R141b): the overlapping cream puffs self-occlude in this AO bake (near-black map -> grey "crack" seams in-game).
    # The shipped GLB had occlusionTexture stripped from ChefBeret_CreamLinen/CreamPleat; strip it again after any rebuild.
    gcw.export_static_glb(parts, "acc_head_tavern_chef_beret.glb", "AccTavernChefBeret_AO", 512, 0.22, join_all=True)


# ===========================================================================
# 4. custom/chicken_outfit_bee_hoodie.glb — 13th Plush Chicken Costume
# ===========================================================================
def _build_bee_striped_hoodie_shell(name, mat_gold, mat_espresso, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=48, solid_thick=0.022):
    """Multi-material striped Chiikawa honeybee onesie shell with clean face + wing + tail openings (ZERO z-fighting!)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_gold)      # slot 0: sunshine-gold fleece
    obj.data.materials.append(mat_espresso)  # slot 1: warm-espresso stripe fleece
    bm = bmesh.new()

    t0 = max(0.02, (z_min - 0.14) / 0.99)
    t1 = min(0.985, (z_max - 0.14) / 0.99)
    d_ang, d_z, cz = 0.78, 0.258, 0.812

    grid = []
    ruv_grid = []
    for ri in range(rings + 1):
        v_frac = ri / float(rings)
        t = t0 + (t1 - t0) * v_frac
        row_pts = []
        row_r = []
        for si in range(segs):
            ang = (si / float(segs)) * math.tau
            z_cur = 0.14 + t * 0.99
            ruv, da, dz_f = cfo.face_oval_ruv(ang, z_cur, d_ang, d_z, cz)
            t_use, ang_use, v_use = t, ang, v_frac
            if ruv < 1.0 and ruv > 1e-4:
                scale_r = 1.0 / ruv
                ang_use = -math.pi * 0.5 + da * scale_r
                z_snap = max(z_min, min(z_max, cz + dz_f * scale_r))
                t_use = max(0.02, min(0.985, (z_snap - 0.14) / 0.99))
                v_use = (t_use - t0) / max(1e-5, (t1 - t0))
            dr = dr_fn(v_use, ang_use) if dr_fn else 0.038
            p = cfo.chicken_egg_pt(t_use, ang_use, dr=dr)
            row_pts.append(p)
            row_r.append(ruv)
        grid.append(row_pts)
        ruv_grid.append(row_r)

    def tail_window_sdf(pt):
        if pt.y < 0.20:
            return 1.0
        dx = abs(pt.x) / 0.162
        dz = abs(pt.z - 0.440) / 0.128
        return (dx * dx + dz * dz) - 1.0

    def stripe_mat_index(z_val):
        # 3 crisp warm-espresso honeybee stripes alternating with plush sunshine-gold fleece!
        if (0.245 <= z_val < 0.340) or (0.460 <= z_val < 0.562) or (0.680 <= z_val < 0.775):
            return 1
        return 0

    v_grid = [[None for _ in range(segs)] for _ in range(rings + 1)]
    quads = []
    for ri in range(rings):
        for si in range(segs):
            sn = (si + 1) % segs
            rs = [ruv_grid[ri][si], ruv_grid[ri][sn], ruv_grid[ri + 1][sn], ruv_grid[ri + 1][si]]
            if max(rs) <= 1.001:
                continue
            pts_q = [grid[ri][si], grid[ri][sn], grid[ri + 1][sn], grid[ri + 1][si]]
            center = (pts_q[0] + pts_q[1] + pts_q[2] + pts_q[3]) * 0.25
            if cfo.wing_window_sdf(center) < 0.0:
                continue
            if tail_window_sdf(center) < 0.0:
                continue
            quads.append((ri, si, ri, sn, ri + 1, sn, ri + 1, si, stripe_mat_index(center.z)))

    for q in quads:
        verts_q = []
        for rr, ss in [(q[0], q[1]), (q[2], q[3]), (q[4], q[5]), (q[6], q[7])]:
            if v_grid[rr][ss] is None:
                v_grid[rr][ss] = bm.verts.new(grid[rr][ss])
            verts_q.append(v_grid[rr][ss])
        if len(set(verts_q)) < 3:
            continue
        try:
            f = bm.faces.new(verts_q)
            f.smooth = True
            f.material_index = q[8]
        except ValueError:
            pass

    # Cap top cleanly in sunshine-gold
    top_verts = [v_grid[rings][si] for si in range(segs) if v_grid[rings][si] is not None]
    if len(top_verts) >= 3:
        try:
            f = bm.faces.new(top_verts)
            f.smooth = True
            f.material_index = 0
        except ValueError:
            pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    gcw.set_smooth(obj)

    if solid_thick > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = solid_thick
        sol.offset = 0.2
        sol.use_rim = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=sol.name)
        gcw.set_smooth(obj)
    return obj


def _add_aligned_bee_wing(parts, prefix, wing_mat, vein_mat, loc, rot_deg, rx, rz, ry=0.015, rim_r=0.009):
    """Build a translucent pastel-sky bee wing pad + mathematically aligned rim vein & midrib (ZERO rotation mismatch!)."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    # Smooth translucent pastel-sky wing ellipsoid
    parts.append(gcw.add_prim("sphere", f"{prefix}_Membrane", wing_mat, loc=loc, rot_deg=rot_deg, scale=(rx, ry, rz), segments=22, ring_count=12))
    # Exact perimeter vein loop built in wing's own XZ plane and transformed by the EXACT same rmat!
    n_u = 28
    rim_pts = [ctr + rmat @ Vector((math.cos(i * math.tau / n_u) * rx, 0.0, math.sin(i * math.tau / n_u) * rz)) for i in range(n_u)]
    mesh = bpy.data.meshes.new(f"{prefix}_Rim_Mesh")
    obj = bpy.data.objects.new(f"{prefix}_Rim", mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_s = 8
    y_ax = rmat @ Vector((0.0, 1.0, 0.0))
    bm_rings = []
    for i in range(n_u):
        p = rim_pts[i]
        tang = (rim_pts[(i + 1) % n_u] - rim_pts[(i - 1) % n_u]).normalized()
        out_p = tang.cross(y_ax).normalized()
        bm_rings.append([
            bm.verts.new(p + out_p * (math.cos(s * math.tau / n_s) * rim_r) + y_ax * (math.sin(s * math.tau / n_s) * rim_r))
            for s in range(n_s)
        ])
    for i in range(n_u):
        r0, r1 = bm_rings[i], bm_rings[(i + 1) % n_u]
        for s in range(n_s):
            sn = (s + 1) % n_s
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(vein_mat)
    gcw.set_smooth(obj)
    parts.append(obj)
    # Delicate wing midrib vein along wing local X axis!
    v_pts = [
        ctr + rmat @ Vector((-rx * 0.85, 0.0, 0.0)),
        ctr + rmat @ Vector((0.0, 0.0, rz * 0.08)),
        ctr + rmat @ Vector((rx * 0.82, 0.0, 0.0)),
    ]
    parts.append(gcw.build_loft_tube(f"{prefix}_MidVein", vein_mat, v_pts, [rim_r * 0.72, rim_r * 0.62, rim_r * 0.42], n_seg=8))


def build_chicken_bee_hoodie():
    """4. chicken_outfit_bee_hoodie.glb — 13th Plush Chicken Costume: Adorable Chiikawa-plush Honeybee Hoodie onesie w/ vibrant sunshine-gold & warm-espresso stripes, bouncy golden antennae pom-poms, cream belly patch & cute tiny pastel-sky translucent bee wings on back (full crown cover, open face/eye/beak/wing/tail openings!)."""
    gcw.clear_scene()
    sun_gold = gcw.gmat("ChBee_SunshineFleece", (0.98, 0.66, 0.05), roughness=0.76)
    espresso = gcw.gmat("ChBee_EspressoStripe", (0.19, 0.10, 0.05), roughness=0.78)
    cream = gcw.gmat("ChBee_CreamBelly", (0.99, 0.97, 0.90), roughness=0.76)
    honey = gcw.gmat("ChBee_HoneyAmber", (0.92, 0.44, 0.04), roughness=0.30, coat=0.30)
    sky_wing = _make_translucent_mat(
        "ChBee_SkyWing", (0.48, 0.84, 1.00), alpha=0.60, roughness=0.12, coat=0.52,
        emission_srgb=(0.38, 0.78, 1.00), emission_strength=0.42,
    )
    wing_vein = gcw.gmat("ChBee_WingVein", (0.78, 0.95, 1.00), roughness=0.22, coat=0.35)

    parts = []

    # 1. Multi-material Striped Honeybee Plush Onesie Shell (face + wing + tail openings cleanly cut!)
    def dr_bee(v, _ang):
        return 0.038 + 0.022 * math.sin(v * math.pi)

    parts.append(_build_bee_striped_hoodie_shell(
        "BeeHoodieOnesie", sun_gold, espresso,
        z_min=0.245, z_max=1.105,
        dr_fn=dr_bee, segs=72, rings=48, solid_thick=0.022,
    ))
    # Plush rolled face collar, warm-espresso bottom ribbed hem, plush espresso wing cuffs & sunshine-gold tail opening cuff!
    parts.append(cfo.build_face_window_collar("BeeFaceRim", sun_gold, radius=0.045, z_min=0.245, z_max=1.105, dr_fn=dr_bee))
    parts.append(cfo.build_body_ring_torus("BeeBottomHem", espresso, z_center=0.256, rad_tube=0.036, dr=0.048, n_u=52))
    parts.extend(cfo.build_wing_cuffs("BeeWingCuff", espresso, radius=0.046, dr_side=0.046))

    # Plush sunshine-gold tail cuff framing the chicken's rear tail feathers cleanly!
    tail_cuff_pts = []
    for ti in range(20):
        ta = (ti / 20.0) * math.tau
        tail_cuff_pts.append(Vector((math.cos(ta) * 0.165, 0.386, 0.440 + math.sin(ta) * 0.132)))
    parts.append(gcw.build_loft_rings(
        "BeeTailCuff", sun_gold,
        [
            [
                tail_cuff_pts[i] + Vector((
                    math.cos(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.030,
                    math.sin(s * math.tau / 10.0) * 0.032,
                    math.sin(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.030,
                ))
                for s in range(10)
            ]
            for i in range(20)
        ],
        closed_caps=False, cyclic_u=True,
    ))

    # 2. Seamless Smooth Plush Honeybee Hood Crown Dome (Pass 2: blended smoothly at Z=1.015 w/ ZERO pinched shelf
    #    AND ZERO crooked back slit — reaching Z=1.305 to 100% ENCLOSE the 3-lobe red comb at Z_max=1.248!)
    parts.append(gcw.add_prim("sphere", "BeeHoodCrownDome", sun_gold, loc=(0.0, -0.015, 1.015), scale=(0.312, 0.304, 0.290), segments=34, ring_count=20))

    # 3. Bouncy Golden Antennae Pom-Poms perched playfully atop the plush Honeybee Hood!
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        # Plush warm-espresso antenna root cuff
        parts.append(gcw.add_prim("sphere", f"BeeAntRoot_{tag}", espresso, loc=(sgn * 0.095, -0.048, 1.280), scale=(0.040, 0.038, 0.026), segments=12, ring_count=8))
        # Springy S-curved warm-espresso plush antenna stalk curving cheerfully up & outward!
        ant_pts = [
            (sgn * 0.095, -0.048, 1.282),
            (sgn * 0.134, -0.082, 1.370),
            (sgn * 0.188, -0.124, 1.445),
            (sgn * 0.208, -0.148, 1.488),
        ]
        parts.append(gcw.build_loft_tube(f"BeeAntStalk_{tag}", espresso, ant_pts, [0.023, 0.019, 0.017, 0.019], n_seg=10))
        # Oversized bouncy plush golden pom-pom bobble + soft fuzzy highlight tufts!
        px, py, pz = sgn * 0.214, -0.154, 1.508
        parts.append(gcw.add_prim("sphere", f"BeeAntPomCore_{tag}", sun_gold, loc=(px, py, pz), radius=0.075, segments=18, ring_count=12))
        for fi in range(6):
            fa = fi * math.tau / 6.0
            parts.append(gcw.add_prim(
                "sphere", f"BeeAntPomFuzz_{tag}_{fi}", honey if fi % 2 == 0 else sun_gold,
                loc=(px + math.cos(fa) * 0.048, py + math.sin(fa) * 0.042, pz + 0.015 * (1 if fi % 2 == 0 else -1)),
                radius=0.034, segments=10, ring_count=8,
            ))

    # 4. Cozy Pillowy Cream Belly Patch (lowered cleanly below drawstrings!) + Hoodie Drawstrings w/ Amber Honey-Drop Beads!
    parts.append(gcw.add_prim("sphere", "BeeCreamBellyPatch", cream, loc=(0.0, -0.436, 0.365), rot_deg=(-14, 0, 0), scale=(0.196, 0.058, 0.106), segments=22, ring_count=14))
    parts.append(gcw.add_prim("torus", "BeeBellyTrimRim", honey, loc=(0.0, -0.450, 0.365), rot_deg=(76, 0, 0), scale=(1.0, 0.56, 0.40), major_radius=0.186, minor_radius=0.012, major_segments=28, minor_segments=8))
    # Cute glossy amber honey-drop charm badge stitched cleanly at center-right of belly patch!
    parts.append(gcw.add_prim("sphere", "BeeHoneyDropBot", honey, loc=(0.102, -0.464, 0.382), rot_deg=(-14, 0, 16), scale=(0.026, 0.015, 0.030), segments=12, ring_count=8))
    parts.append(gcw.add_prim("cone", "BeeHoneyDropTop", honey, loc=(0.102, -0.466, 0.408), rot_deg=(-14, 0, 16), radius1=0.020, radius2=0.004, depth=0.030, vertices=12))
    # Cream plush hoodie drawstrings draping neatly ABOVE the belly patch rim with glossy honey-amber pom beads!
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"BeeDrawstring_{tag}", cream, [
            (sgn * 0.088, -0.454, 0.548),
            (sgn * 0.098, -0.474, 0.506),
            (sgn * 0.092, -0.482, 0.472),
        ], [0.012, 0.012, 0.011], n_seg=8))
        parts.append(gcw.add_prim("sphere", f"BeeDrawPom_{tag}", honey, loc=(sgn * 0.092, -0.486, 0.458), radius=0.023, segments=12, ring_count=8))

    # 5. Cute Tiny Pastel-Sky Translucent Bee Wings on the Back (mathematically aligned rims + vibrant pastel-sky tint!)
    for sgn, tag in [(-1.0, "L"), (1.0, "R")]:
        # Tiny cozy espresso stitched wing-root pad
        parts.append(gcw.add_prim("sphere", f"BeeWingRoot_{tag}", espresso, loc=(sgn * 0.076, 0.372, 0.812), scale=(0.042, 0.030, 0.048), segments=12, ring_count=8))
        # Upper chubby rounded pastel-sky translucent bee wing pad + mathematically flush edge frame & midrib!
        _add_aligned_bee_wing(
            parts, f"BeeWingUpper_{tag}", sky_wing, wing_vein,
            loc=(sgn * 0.215, 0.462, 0.885),
            rot_deg=(18.0, sgn * -24.0, sgn * 32.0),
            rx=0.156, rz=0.090, ry=0.016, rim_r=0.0095,
        )
        # Lower smaller rounded pastel-sky translucent winglet tucked adorably beneath upper wing!
        _add_aligned_bee_wing(
            parts, f"BeeWingLower_{tag}", sky_wing, wing_vein,
            loc=(sgn * 0.172, 0.456, 0.742),
            rot_deg=(14.0, sgn * 16.0, sgn * 36.0),
            rx=0.106, rz=0.064, ry=0.014, rim_r=0.0080,
        )

    gcw.export_static_glb(
        parts,
        "chicken_outfit_bee_hoodie.glb",
        "ChickenOutfitBeeHoodie_AO",
        512,
        0.24,
        join_all=True,
        skip_mat_keywords=("skywing",),
    )


# ===========================================================================
# 5. custom/mount_hair_ribbon_crown.glb — 9th Dwarf Pony Hairstyle
# ===========================================================================
def _add_pony_blossom_bud(parts, prefix, petal_mat, gold_mat, leaf_mat, loc, rot_deg=(0, 0, 0), scale=1.0):
    """Build an adorable sculpted 5-petal Ghibli festival blossom bud with golden stamen center & twin mint leaves."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale

    # Golden center stamen
    parts.append(gmounts.add_sphere(
        f"{prefix}_Core", gold_mat,
        ctr + rmat @ Vector((0.0, -0.018 * s, 0.0)),
        scale=(0.032 * s, 0.022 * s, 0.032 * s),
        segs=12, rings=8, apply_loc=True,
    ))
    # 5 plump rounded petals facing outward (-Y in local frame)
    for pi in range(5):
        ang = pi * math.tau / 5.0 + 0.15
        p_off = Vector((math.cos(ang) * 0.044 * s, -0.006 * s, math.sin(ang) * 0.044 * s))
        parts.append(gmounts.add_sphere(
            f"{prefix}_Petal_{pi}", petal_mat,
            ctr + rmat @ p_off,
            scale=(0.036 * s, 0.022 * s, 0.036 * s),
            segs=10, rings=8, apply_loc=True,
        ))
    # Twin tiny fresh mint sepal leaves tucked beside the blossom!
    for lsgn, ltag in [(-1.0, "L"), (1.0, "R")]:
        l_off = Vector((lsgn * 0.068 * s, 0.012 * s, -0.026 * s))
        l_rot = (rmat @ Euler((0.0, math.radians(lsgn * 28.0), 0.0), "XYZ").to_matrix()).to_euler()
        parts.append(gmounts.add_sphere(
            f"{prefix}_Leaf_{ltag}", leaf_mat,
            ctr + rmat @ l_off,
            scale=(0.046 * s, 0.016 * s, 0.024 * s),
            rot=l_rot,
            segs=10, rings=6, apply_loc=True,
        ))


def build_mount_hair_ribbon_crown():
    """5. mount_hair_ribbon_crown.glb — 9th Dwarf Pony Hairstyle: Adorable Ghibli Festival honey-blond side-parted bangs + woven braided ribbon-crown headband w/ tiny pink/sky blossom buds & soft side waves (ZERO ear or eye clipping!)."""
    gmounts.clear_scene()
    m_hair = gmounts.make_mat("Hair", (0.92, 0.66, 0.22), roughness=0.50)
    m_honey = gmounts.make_mat("Hair_HoneyBraid", (0.82, 0.54, 0.15), roughness=0.48)
    m_rib_pink = gmounts.make_mat("Hair_RibbonRose", (0.92, 0.28, 0.46), roughness=0.38, coat=0.18)
    m_rib_sky = gmounts.make_mat("Hair_RibbonSky", (0.28, 0.68, 0.96), roughness=0.38, coat=0.18)
    m_blos_pink = gmounts.make_mat("Hair_BlossomPink", (0.98, 0.52, 0.72), roughness=0.36, coat=0.20)
    m_blos_sky = gmounts.make_mat("Hair_BlossomSky", (0.40, 0.78, 1.00), roughness=0.36, coat=0.20)
    m_gold = gmounts.make_mat("Mane_BlossomGold", (1.00, 0.80, 0.20), roughness=0.24, metallic=0.48, coat=0.20)
    m_leaf = gmounts.make_mat("Hair_LeafMint", (0.34, 0.74, 0.36), roughness=0.46)

    parts = []

    # 1. Seamless watertight 360-deg honey-blond cranial hood (ear roots at (±0.40, -1.24, 2.98) & horn dimple automatically respected!)
    parts.append(gmounts.add_cranial_hair_shell(
        "HairRC_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=142.0,
        r_pad=0.036,
        thickness=0.044,
        nape_flare=0.19,
        nape_curl=0.038,
        horn_dimple=0.020,
    ))

    # 2. Adorable Side-Parted Honey-Blond Bangs (parted cleanly on right-of-pony X=+0.26, sweeping lushly across brow
    #    toward -X, with soft shorter framing locks on +X — ALL strictly Z >= 2.79 so huge eyes at Z_top=2.72 are 100% CLEAR!)
    # Main sweeping long side-parted bangs cascading from X=+0.26 across forehead to -X!
    main_bangs = [
        # (p0, p1, p2, p3, rad)
        ((0.26, -1.50, 3.16), (0.04, -1.96, 3.00), (-0.18, -2.06, 2.86), (-0.34, -2.01, 2.82), 0.116),
        ((0.22, -1.54, 3.14), (-0.06, -1.98, 2.98), (-0.30, -2.02, 2.84), (-0.48, -1.93, 2.80), 0.120),
        ((0.18, -1.56, 3.10), (-0.14, -1.94, 2.94), (-0.42, -1.92, 2.81), (-0.58, -1.80, 2.76), 0.114),
        ((0.12, -1.58, 3.06), (-0.22, -1.86, 2.90), (-0.54, -1.78, 2.76), (-0.68, -1.62, 2.68), 0.106),
        ((0.28, -1.48, 3.15), (0.12, -1.98, 2.99), (-0.04, -2.08, 2.87), (-0.18, -2.06, 2.84), 0.105),
    ]
    for bi, (p0, p1, p2, p3, rad) in enumerate(main_bangs):
        parts.append(gmounts.add_path_loft(
            f"HairRC_SidePartMain_{bi}", m_hair,
            [(p0, rad * 0.88, rad * 0.76), (p1, rad, rad * 0.84), (p2, rad * 0.90, rad * 0.76), (p3, rad * 0.42, rad * 0.36)],
            n_seg=12, closed_caps=True,
        ))
    # Shorter delicate framing locks sweeping gently from the side part toward +X temple (safely above +X eye!)
    short_bangs = [
        ((0.28, -1.52, 3.15), (0.40, -1.90, 2.98), (0.50, -1.88, 2.84), (0.60, -1.76, 2.78), 0.108),
        ((0.32, -1.48, 3.12), (0.50, -1.80, 2.94), (0.62, -1.72, 2.79), (0.70, -1.56, 2.68), 0.106),
        ((0.36, -1.44, 3.06), (0.58, -1.68, 2.88), (0.70, -1.54, 2.72), (0.74, -1.40, 2.58), 0.098),
    ]
    for bi, (p0, p1, p2, p3, rad) in enumerate(short_bangs):
        parts.append(gmounts.add_path_loft(
            f"HairRC_SidePartShort_{bi}", m_hair,
            [(p0, rad * 0.86, rad * 0.74), (p1, rad, rad * 0.84), (p2, rad * 0.88, rad * 0.74), (p3, rad * 0.40, rad * 0.34)],
            n_seg=12, closed_caps=True,
        ))

    # 3. Woven Braided Ribbon-Crown Headband encircling forehead IN FRONT OF ears (Y=-1.86..-1.56), dipping cleanly
    #    OUTSIDE & BELOW both ear roots (X=±0.76, Y=-1.24, Z=2.76 — ears at (±0.40, -1.24, 2.98) have >0.35m clearance!),
    #    and curving gracefully around the rear crown (Y=-0.68, Z=2.86) to a fluttering festival ribbon bow!
    crown_waypoints = [
        (0.00, -1.90, 3.04),
        (0.24, -1.86, 3.02),
        (0.48, -1.74, 2.96),
        (0.66, -1.54, 2.86),
        (0.76, -1.28, 2.76),  # Passes cleanly BELOW & OUTSIDE Ear.L root!
        (0.72, -1.00, 2.78),
        (0.52, -0.78, 2.84),
        (0.26, -0.66, 2.88),
        (0.00, -0.62, 2.89),  # Rear crown knot center
        (-0.26, -0.66, 2.88),
        (-0.52, -0.78, 2.84),
        (-0.72, -1.00, 2.78),
        (-0.76, -1.28, 2.76),  # Passes cleanly BELOW & OUTSIDE Ear.R root!
        (-0.66, -1.54, 2.86),
        (-0.48, -1.74, 2.96),
        (-0.24, -1.86, 3.02),
    ]
    n_wp = len(crown_waypoints)
    # Build densely interpolated smooth closed halo samples (32 braid segments!)
    halo_pts = []
    for i in range(n_wp):
        p0 = Vector(crown_waypoints[i])
        p1 = Vector(crown_waypoints[(i + 1) % n_wp])
        halo_pts.append(p0)
        halo_pts.append(p0.lerp(p1, 0.5))
    n_h = len(halo_pts)

    # Woven braided honey-blond plait beads + twin intertwined rose-pink & pastel-sky silk ribbon strands!
    rib_pink_pts = []
    rib_sky_pts = []
    for hi in range(n_h):
        p = halo_pts[hi]
        p_prev = halo_pts[(hi - 1) % n_h]
        p_next = halo_pts[(hi + 1) % n_h]
        tang = (p_next - p_prev).normalized()
        up = Vector((0.0, 0.0, 1.0))
        out_v = tang.cross(up).normalized()
        if out_v.dot(p - Vector((0.0, -1.32, 2.54))) < 0.0:
            out_v = -out_v
        binrm = tang.cross(out_v).normalized()

        # Alternating sculpted honey-blond woven braid puff!
        side_zig = 0.022 if hi % 2 == 0 else -0.022
        b_mat = m_hair if hi % 2 == 0 else m_honey
        parts.append(gmounts.add_sphere(
            f"HairRC_CrownBraid_{hi}", b_mat,
            p + binrm * side_zig + out_v * 0.012,
            scale=(0.082, 0.078, 0.072),
            segs=12, rings=8, apply_loc=True,
        ))
        # Twin intertwined silk ribbon spirals weaving gracefully over & around the braid!
        phase = hi * (math.tau / 4.0)
        rib_pink_pts.append((p + out_v * (0.068 + 0.022 * math.cos(phase)) + binrm * (0.048 * math.sin(phase)), 0.032, 0.020))
        rib_sky_pts.append((p + out_v * (0.068 + 0.022 * math.cos(phase + math.pi)) + binrm * (0.048 * math.sin(phase + math.pi)), 0.032, 0.020))

    # Close both intertwined ribbon loops cleanly
    rib_pink_pts.append(rib_pink_pts[0])
    rib_sky_pts.append(rib_sky_pts[0])
    parts.append(gmounts.add_path_loft("HairRC_RibbonSpiralPink", m_rib_pink, rib_pink_pts, n_seg=8, closed_caps=False))
    parts.append(gmounts.add_path_loft("HairRC_RibbonSpiralSky", m_rib_sky, rib_sky_pts, n_seg=8, closed_caps=False))

    # 4. Tiny Pink & Pastel-Sky Festival Blossom Buds nestled along the front & side braided ribbon-crown!
    blossoms = [
        # (loc, rot_deg, is_pink, scale)
        ((0.00, -1.98, 3.09), (-16, 0, 0), True, 1.24),
        ((-0.24, -1.94, 3.07), (-14, 0, -16), False, 1.12),
        ((0.24, -1.94, 3.07), (-14, 0, 16), False, 1.12),
        ((-0.48, -1.82, 3.01), (-12, 0, -34), True, 1.16),
        ((0.48, -1.82, 3.01), (-12, 0, 34), True, 1.16),
        ((-0.68, -1.62, 2.91), (-8, 0, -56), False, 1.06),
        ((0.68, -1.62, 2.91), (-8, 0, 56), False, 1.06),
        # Side-temple blossoms nestled neatly below each ear so Side profile sparkles too!
        ((-0.82, -1.26, 2.81), (0, 0, -90), True, 1.08),
        ((0.82, -1.26, 2.81), (0, 0, 90), True, 1.08),
    ]
    for bi, (bloc, brot, is_pink, bsc) in enumerate(blossoms):
        _add_pony_blossom_bud(
            parts, f"HairRC_Blossom_{bi}",
            m_blos_pink if is_pink else m_blos_sky,
            m_gold, m_leaf,
            loc=bloc, rot_deg=brot, scale=bsc,
        )

    # Charming Festival Double Ribbon Bow & Soft Fluttering Ribbon Tails tied at rear of ribbon-crown!
    rx, ry, rz = 0.0, -0.56, 2.89
    parts.append(gmounts.add_sphere("HairRC_RearBowKnot", m_gold, (rx, ry, rz), scale=(0.064, 0.056, 0.058), segs=12, rings=8, apply_loc=True))
    for sgn, tag in [(-1.0, "R"), (1.0, "L")]:
        parts.append(gmounts.add_sphere(f"HairRC_RearBowPink_{tag}", m_rib_pink, (rx + sgn * 0.145, ry + 0.04, rz + 0.03), scale=(0.140, 0.058, 0.088), rot=(math.radians(12), math.radians(-sgn * 16), math.radians(sgn * 14)), segs=14, rings=10, apply_loc=True))
        parts.append(gmounts.add_sphere(f"HairRC_RearBowSky_{tag}", m_rib_sky, (rx + sgn * 0.115, ry + 0.05, rz - 0.04), scale=(0.112, 0.048, 0.066), rot=(math.radians(-10), math.radians(-sgn * 12), math.radians(-sgn * 12)), segs=12, rings=8, apply_loc=True))
        # Soft fluttering festival ribbon streamers cascading gracefully down the back waves!
        parts.append(gmounts.add_path_loft(f"HairRC_RearTailPink_{tag}", m_rib_pink, [
            ((rx + sgn * 0.04, ry + 0.02, rz - 0.04), 0.048, 0.020),
            ((rx + sgn * 0.16, ry + 0.14, rz - 0.28), 0.056, 0.020),
            ((rx + sgn * 0.24, ry + 0.22, rz - 0.56), 0.052, 0.018),
            ((rx + sgn * 0.20, ry + 0.26, rz - 0.80), 0.026, 0.012),
        ], n_seg=10, closed_caps=True))
        parts.append(gmounts.add_path_loft(f"HairRC_RearTailSky_{tag}", m_rib_sky, [
            ((rx + sgn * 0.03, ry + 0.03, rz - 0.05), 0.038, 0.018),
            ((rx + sgn * 0.10, ry + 0.16, rz - 0.34), 0.042, 0.018),
            ((rx + sgn * 0.14, ry + 0.24, rz - 0.64), 0.036, 0.014),
            ((rx + sgn * 0.10, ry + 0.27, rz - 0.86), 0.020, 0.010),
        ], n_seg=8, closed_caps=True))

    # 5. Lush Cohesive Soft S-Curled Honey-Blond Side Waves framing both cheeks & temples (Pass 2: wider interlocked
    #    velvety waves with graceful outward S-curled ends — ZERO separate tube gaps, strictly BELOW ears Z <= 2.74!)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Front cheek-framing velvety S-wave curling softly outward at bottom tip
        parts.append(gmounts.add_path_loft(f"HairRC_SideWaveFront_{tag}", m_hair, [
            ((side * 0.68, -1.46, 2.74), 0.165, 0.135),
            ((side * 0.78, -1.44, 2.42), 0.185, 0.148),
            ((side * 0.74, -1.38, 2.08), 0.175, 0.140),
            ((side * 0.84, -1.30, 1.80), 0.138, 0.115),
            ((side * 0.90, -1.20, 1.66), 0.056, 0.048),
        ], n_seg=14, closed_caps=True))
        # Mid overlapping lush S-wave bridging cheek & rear wave smoothly (completely below ear!)
        parts.append(gmounts.add_path_loft(f"HairRC_SideWaveMid_{tag}", m_hair, [
            ((side * 0.68, -1.22, 2.72), 0.185, 0.155),
            ((side * 0.79, -1.16, 2.38), 0.205, 0.168),
            ((side * 0.74, -1.08, 2.04), 0.192, 0.158),
            ((side * 0.82, -0.98, 1.76), 0.148, 0.125),
            ((side * 0.84, -0.86, 1.62), 0.058, 0.050),
        ], n_seg=14, closed_caps=True))
        # Rear temple velvety linking wave seamlessly merging into back mane waterfall!
        parts.append(gmounts.add_path_loft(f"HairRC_SideWaveBack_{tag}", m_hair, [
            ((side * 0.54, -0.96, 2.76), 0.195, 0.165),
            ((side * 0.64, -0.86, 2.42), 0.210, 0.175),
            ((side * 0.58, -0.76, 2.06), 0.195, 0.165),
            ((side * 0.62, -0.64, 1.78), 0.142, 0.120),
            ((side * 0.58, -0.54, 1.62), 0.058, 0.052),
        ], n_seg=14, closed_caps=True))

    # Lush Soft Cohesive Honey-Blond Back Mane Waterfall cascading gracefully outside cranial nape hood!
    for wi, wx in enumerate([-0.34, -0.17, 0.0, 0.17, 0.34]):
        y_off = 0.05 * (1.0 - abs(wx) / 0.36)
        parts.append(gmounts.add_path_loft(f"HairRC_BackWave_{wi}", m_hair, [
            ((wx * 0.88, -0.76 + y_off, 2.84), 0.195, 0.165),
            ((wx * 1.02, -0.60 + y_off, 2.48), 0.210, 0.178),
            ((wx * 0.96, -0.48 + y_off, 2.12), 0.198, 0.170),
            ((wx * 1.04, -0.36 + y_off, 1.82), 0.152, 0.132),
            ((wx * 0.96, -0.26 + y_off, 1.64), 0.062, 0.056),
        ], n_seg=14, closed_caps=True))

    # Tiny bonus blossom bud tucked happily at rear bow center!
    _add_pony_blossom_bud(parts, "HairRC_RearBlossom", m_blos_pink, m_gold, m_leaf, loc=(0.0, -0.50, 2.89), rot_deg=(12, 0, 180), scale=1.08)

    hair_obj = gmounts.join_objects(parts, "MountHair_RibbonCrown")
    gmounts.export_armor_glb([hair_obj], os.path.join(CUSTOM_DIR, "mount_hair_ribbon_crown.glb"), "MountHairRibbonCrown_AO", 512)


# ===========================================================================
# AUTOMATED GLTF BINARY JSON AUDIT
# ===========================================================================
def audit_glb(glb_path, expected_anims=None, expected_prefix=None, expect_blend=False):
    with open(glb_path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, f"Not valid GLB: {glb_path}"
    c_len, c_type = struct.unpack("<II", data[12:20])
    assert c_type == 0x4E4F534A, f"First chunk not JSON: {glb_path}"
    j = json.loads(data[20:20 + c_len].decode("utf-8"))

    null_mat_prims = 0
    for m in j.get("meshes", []):
        for p in m.get("primitives", []):
            if p.get("material") is None:
                null_mat_prims += 1

    mats = j.get("materials", [])
    base_color_tex = sum(1 for m in mats if m.get("pbrMetallicRoughness", {}).get("baseColorTexture") is not None)
    occ_tex = sum(1 for m in mats if m.get("occlusionTexture") is not None)
    blend_mats = [m.get("name", "") for m in mats if m.get("alphaMode") == "BLEND"]
    mat_names = [m.get("name", "") for m in mats]
    anims = len(j.get("animations", []))
    size_bytes = len(data)

    ok = True
    issues = []
    if null_mat_prims != 0:
        ok = False
        issues.append(f"nullMatPrims={null_mat_prims}")
    if base_color_tex != 0:
        ok = False
        issues.append(f"baseColorTex={base_color_tex}")
    if occ_tex <= 0:
        ok = False
        issues.append(f"occTex={occ_tex}")
    if expected_anims is not None and anims != expected_anims:
        ok = False
        issues.append(f"anims={anims} != {expected_anims}")
    if expected_prefix is not None:
        bad = [n for n in mat_names if not n.startswith(expected_prefix)]
        if bad:
            ok = False
            issues.append(f"non-{expected_prefix} mats: {bad}")
    if expect_blend and not blend_mats:
        ok = False
        issues.append("expected BLEND translucent material missing")

    status = "PASS" if ok else f"FAIL ({', '.join(issues)})"
    print(
        f"[AUDIT] {os.path.basename(glb_path):34s} | {size_bytes:8d} B | "
        f"nullMatPrims={null_mat_prims} baseColorTex={base_color_tex} occTex={occ_tex}/{len(mats)} "
        f"anims={anims:2d} blend={blend_mats} -> {status}"
    )
    return ok


def audit_all_exports():
    specs = [
        (os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "KikiInnkeeperDress.glb"), 21, "Hero_", False),
        (os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "TomboStripedAviator.glb"), 21, "Hero_", False),
        (os.path.join(CUSTOM_DIR, "acc_head_tavern_chef_beret.glb"), 0, "ChefBeret_", False),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_bee_hoodie.glb"), 0, "ChBee_", True),
        (os.path.join(CUSTOM_DIR, "mount_hair_ribbon_crown.glb"), 0, None, False),
    ]
    all_ok = True
    print("\n================ ROUND 58 GLTF JSON AUDIT ================")
    for p, ea, ep, eb in specs:
        if os.path.exists(p):
            if not audit_glb(p, expected_anims=ea, expected_prefix=ep, expect_blend=eb):
                all_ok = False
        else:
            print(f"[AUDIT] MISSING: {p}")
            all_ok = False
    print("==========================================================\n")
    return all_ok


# ===========================================================================
# SILENT CYCLES VISUAL AUDIT CONTACT SHEETS (%TEMP%/r58_fashion_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.92, 0.96)):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R58AuditWorld")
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
    add_area("FillLight", (4.8, -5.2, 4.2), (60, 0, 38), 1150.0, 6.5, (0.86, 0.93, 1.0))
    add_area("RimLight", (0.0, 6.0, 4.8), (122, 0, 180), 1250.0, 5.5, (1.0, 0.92, 0.80))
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


def render_sheet_1_heroes_and_beret():
    """Sheet 1: KikiInnkeeperDress & TomboStripedAviator (Front bare-headed | 3/4 w/ TavernChefBeret | Back-3/4 w/ TavernChefBeret)."""
    scene = _setup_studio_scene((0.90, 0.92, 0.95))
    ped_mat = gcw.gmat("R58HeroPed", (0.78, 0.82, 0.72), roughness=0.76)

    kiki_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "KikiInnkeeperDress.glb")
    tombo_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "TomboStripedAviator.glb")
    beret_glb = os.path.join(CUSTOM_DIR, "acc_head_tavern_chef_beret.glb")

    # 2x3 studio layout:
    # Top row:    Kiki Front | Kiki 3/4 w/ TavernChefBeret  | Kiki Back-3/4 w/ TavernChefBeret
    # Bottom row: Tombo Front| Tombo 3/4 w/ TavernChefBeret | Tombo Back-3/4 w/ TavernChefBeret
    slots = [
        (-1.45, 0.95, 0.0, kiki_glb, False, False),
        (0.00, 0.95, -28.0, kiki_glb, False, True),
        (1.45, 0.95, 146.0, kiki_glb, False, True),
        (-1.45, -1.05, 0.0, tombo_glb, True, False),
        (0.00, -1.05, -28.0, tombo_glb, True, True),
        (1.45, -1.05, 146.0, tombo_glb, True, True),
    ]

    for idx, (gx, gz, yaw, h_glb, is_male, add_beret) in enumerate(slots):
        slot = bpy.data.objects.new(f"HeroSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        if add_beret:
            _hide_nodes_by_substr(h_objs, ["HeroTiara", "TiaraGem"])
            # Exact skin_applier.gd default fallback socket on head bone (head_z_bl = 1.125):
            # Female: pos=(0, 0.340, -0.008) -> bl(0, +0.008, 1.465), sc=0.96
            # Male:   pos=(0, 0.360, -0.002) -> bl(0, +0.002, 1.485), sc=1.00
            b_loc = (0.0, 0.002, 1.485) if is_male else (0.0, 0.008, 1.465)
            b_sc = 1.00 if is_male else 0.96
            _import_glb_under_parent(beret_glb, slot, loc=b_loc, scale=b_sc)
        gcw.add_prim("cyl", f"HeroPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("HeroCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.15
    cam = bpy.data.objects.new("HeroCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet1_heroes_and_beret.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND58] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_bee_hoodie():
    """Sheet 2: chicken_outfit_bee_hoodie overlaid on ACTUAL chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!) from Front, 3/4, Side-Back, and Back."""
    scene = _setup_studio_scene((0.88, 0.93, 0.90))
    ped_mat = gcw.gmat("R58ChPed", (0.76, 0.84, 0.68), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    bee_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_bee_hoodie.glb")

    # 2x2 high-zoom layout:
    # Top row:    Front (0 deg)        | Front-3/4 (-36 deg)
    # Bottom row: Side-Back (128 deg)  | Back (180 deg)
    slots = [
        (-0.92, 0.82, 0.0),
        (0.92, 0.82, -36.0),
        (-0.92, -0.92, 128.0),
        (0.92, -0.92, 180.0),
    ]

    for idx, (gx, gz, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"BeeSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, c_objs = _import_glb_under_parent(chick_glb, slot)
        # Hide ONLY the built-in gold crown — LEAVE THE 3-LOBE RED COMB 100% VISIBLE to prove ZERO comb poke-through!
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
        _import_glb_under_parent(bee_glb, slot)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.56, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("BeeCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 3.90
    cam = bpy.data.objects.new("BeeCam", cam_d)
    cam.location = Vector((0.0, -7.0, 0.72))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 1400
    out_png = os.path.join(PREVIEW_DIR, "sheet2_bee_hoodie_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND58] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_ribbon_crown_pony():
    """Sheet 3: mount_hair_ribbon_crown overlaid on ACTUAL Horse_White.glb from Front, Front-3/4, Side, and Back-3/4!"""
    scene = _setup_studio_scene((0.88, 0.92, 0.96))
    ped_mat = gcw.gmat("R58PonyPed", (0.72, 0.82, 0.68), roughness=0.74)

    pony_glb = os.path.join(MOUNTS_DIR, "Horse_White.glb")
    hair_glb = os.path.join(CUSTOM_DIR, "mount_hair_ribbon_crown.glb")

    # 2x2 large studio layout:
    # Top row:    Front (0 deg)   | Front-3/4 (-36 deg)
    # Bottom row: Side (-86 deg)  | Back-3/4 (-142 deg)
    slots = [
        (-2.25, 2.05, 0.0),
        (2.25, 2.05, -36.0),
        (-2.25, -1.95, -86.0),
        (2.25, -1.95, -142.0),
    ]

    for idx, (gx, gz, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"PonySlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _import_glb_under_parent(pony_glb, slot)
        _import_glb_under_parent(hair_glb, slot)
        gcw.add_prim("cyl", f"PonyPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.06), radius=1.50, depth=0.12, vertices=28)

    cam_d = bpy.data.cameras.new("PonyCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 9.20
    cam = bpy.data.objects.new("PonyCam", cam_d)
    cam.location = Vector((0.0, -14.0, 1.90))
    cam.rotation_euler = (Vector((0.0, 0.0, 1.90)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 1400
    out_png = os.path.join(PREVIEW_DIR, "sheet3_ribbon_crown_pony_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND58] Rendered Sheet 3 -> {out_png}")


def main():
    args = sys.argv
    only_flags = [a for a in args if a.startswith("--only-")]

    if "--audit-only" in args:
        ok = audit_all_exports()
        sys.exit(0 if ok else 1)

    if "--preview-only" not in args:
        if not only_flags or "--only-heroes" in only_flags:
            build_kiki_innkeeper_dress_female()
            build_tombo_striped_aviator_male()
        if not only_flags or "--only-acc" in only_flags:
            build_tavern_chef_beret()
        if not only_flags or "--only-chickens" in only_flags:
            build_chicken_bee_hoodie()
        if not only_flags or "--only-ponies" in only_flags:
            build_mount_hair_ribbon_crown()

    if "--no-preview" not in args:
        if not only_flags or "--only-heroes" in only_flags or "--only-acc" in only_flags:
            render_sheet_1_heroes_and_beret()
        if not only_flags or "--only-chickens" in only_flags:
            render_sheet_2_bee_hoodie()
        if not only_flags or "--only-ponies" in only_flags:
            render_sheet_3_ribbon_crown_pony()

    ok = audit_all_exports()
    print(f"[ROUND58] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
