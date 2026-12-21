# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 45 Studio Ghibli Arrietty Tiny-Garden & Whisper Clockwork Antique Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/ArriettyBorrower.glb    — 18th Female Outfit: Crimson Borrower tunic dress, warm cream sash, braided shoulder strap, auburn ponytail + iconic wooden clothespin clip & 21 HeroRig anims (incl. AAA Bow!)
  2. assets/models/heroes_male/ShoGardenScholar.glb      — 17th Male Outfit: Cozy sage-cream knit cardigan vest over ivory shirt, slate trousers, clover lapel charm & dark tousled bob + 21 HeroRig anims
  3. assets/models/custom/acc_back_borrower_pin_pack.glb — 25th Back Accessory MILESTONE!: Golden sewing-pin sword strapped across a woven leaf-and-spool rucksack with glowing sugar-cube charm (borrowpack_*)
  4. assets/models/custom/acc_head_arrietty_clip_bow.glb — 25th Hero Headgear MILESTONE!: Oversized carved cedar Borrower hair-clip accented with lush green clover leaves & warm amber bead (arriettyclip_*)
  5. assets/models/custom/chicken_hat_ladybug_cap.glb    — 41st Chicken Hat: Plump glossy crimson-and-ebony garden ladybug perched atop a fresh clover leaf
  6. assets/models/custom/chicken_hat_teacup_saucer.glb  — 42nd Chicken Hat: Painted porcelain Ghibli teacup & gold-rimmed saucer brimming with warm glowing chamomile tea
  7. assets/models/custom/ghibli_whisper_antique_shop.glb — Landmark #1: Whisper-of-the-Heart Cliffside Clockwork Antique Shop w/ exact bmesh gable, rotating brass AntiqueClockHand, glowing arched window & hanging sign!
  8. assets/models/custom/ghibli_sunflower_windmill.glb  — Landmark #2: Giant Sunlit Ghibli Sunflower Windmill Gazebo w/ rotating 12-petal golden SunflowerWheel, lush flower bed & timber balcony!
"""

import math
import os
import sys
import bmesh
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
    print(f"[ROUND45] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


def _make_gable_prism(name, mat, half_w, y0, y1, z_base, z_peak):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    v0 = bm.verts.new((-half_w, y0, z_base))
    v1 = bm.verts.new((half_w, y0, z_base))
    v2 = bm.verts.new((0.0, y0, z_peak))
    v3 = bm.verts.new((-half_w, y1, z_base))
    v4 = bm.verts.new((half_w, y1, z_base))
    v5 = bm.verts.new((0.0, y1, z_peak))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v2, v5, v3, v0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_arrietty_borrower_female():
    """1. heroes_female/ArriettyBorrower.glb — Arrietty crimson borrower tunic dress, cream waist sash, woven shoulder bag strap, auburn ponytail & signature oversized cedar clothespin clip!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Arrietty Secret-World palette: signature rich berry-crimson tunic, warm cream linen sash/collar, clover-leaf green satchel accent, warm mahogany-auburn hair & honey-cedar clip!
    roster._set_mat_color(mats["primary"], (0.86, 0.22, 0.28), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.97, 0.94, 0.85), roughness=0.62, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.28, 0.64, 0.34), roughness=0.56, metallic=0.02)
    roster._set_mat_color(mats["leather"], (0.50, 0.30, 0.16), roughness=0.58, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.48, 0.20, 0.12), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["eyebrow"], (0.38, 0.16, 0.10), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.98, 0.78, 0.28), roughness=0.22, metallic=0.35)

    head_obj = ch.build_cute_head_and_face(mats)

    # Full auburn borrower hairstyle with playful side wisps + high bouncy ponytail held by wooden clothespin!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.14, scale_y=1.02)]
    hair_parts.extend(roster._build_bangs(mats, "curved", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"ArriettyWisp_{sgn}", mats["hair"],
            [(sgn * 0.205, -0.04, HEAD_Z + 0.06), (sgn * 0.232, -0.04, HEAD_Z - 0.06), (sgn * 0.215, -0.03, HEAD_Z - 0.15)],
            [0.048, 0.044, 0.022], n_seg=10, aspect_y=0.80,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # High flowing auburn ponytail weighted smoothly to ponytail_01/02
    pony_parts = [
        ch.build_loft_tube(
            "ArriettyPonytail", mats["hair"],
            [
                (0.0, 0.195, HEAD_Z + 0.105),
                (0.0, 0.275, HEAD_Z + 0.060),
                (0.0, 0.315, HEAD_Z - 0.065),
                (0.0, 0.295, HEAD_Z - 0.195),
                (0.0, 0.260, HEAD_Z - 0.290),
            ],
            [0.068, 0.095, 0.105, 0.082, 0.034], n_seg=14, aspect_y=0.90,
        )
    ]
    braids_obj = ch.join_parts(pony_parts, "HeroBraids")

    # Iconic oversized carved cedar clothespin clip holding her ponytail!
    tiara_parts = [
        ch.add_prim("cube", "ArriettyClipProngL", mats["leather"], loc=(-0.036, 0.215, HEAD_Z + 0.145), rot_deg=(-22, 0, -14), scale=(0.042, 0.165, 0.052)),
        ch.add_prim("cube", "ArriettyClipProngR", mats["leather"], loc=(0.036, 0.215, HEAD_Z + 0.145), rot_deg=(-22, 0, 14), scale=(0.042, 0.165, 0.052)),
    ]
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_obj = ch.add_prim("cyl", "TiaraGem", mats["gem"], loc=(0.0, 0.205, HEAD_Z + 0.145), rot_deg=(0, 90, 0), radius=0.024, depth=0.115, vertices=14)

    # Cozy berry-crimson Borrower A-line tunic dress, cream cinched waist belt, diagonal satchel strap & clover pouch!
    t_mesh = [
        ch.build_lathe_shell("ArrNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("ArrDress", mats["primary"], [
            (0.116, 1.095),
            (0.184, 1.030),
            (0.198, 0.915),
            (0.218, 0.805),
            (0.285, 0.665),
            (0.342, 0.520),
            (0.358, 0.430),
            (0.342, 0.405),
        ], n_seg=34, scale_y=0.92),
        # Soft cream rounded boat-neck collar & double-wrap cream waist sash
        ch.add_prim("torus", "ArrCollar", mats["primary_light"], loc=(0.0, 0.0, 1.072), scale=(1.02, 0.94, 0.65), major_radius=0.135, minor_radius=0.026, major_segments=26, minor_segments=10),
        ch.add_prim("torus", "ArrWaistSash", mats["primary_light"], loc=(0.0, 0.0, 0.812), scale=(1.0, 0.92, 0.82), major_radius=0.222, minor_radius=0.028, major_segments=28, minor_segments=10),
        ch.add_prim("cube", "ArrBuckle", mats["gem"], loc=(0.0, -0.214, 0.812), scale=(0.058, 0.024, 0.048)),
        # Crossbody leather satchel strap contoured snugly around dress torso + clover-green foraging pouch!
        ch.build_loft_tube("ArrStrapFront", mats["leather"], [
            (0.115, -0.102, 1.060),
            (0.073, -0.165, 1.000),
            (-0.014, -0.187, 0.915),
            (-0.111, -0.177, 0.825),
            (-0.216, -0.124, 0.745),
        ], [0.016, 0.017, 0.017, 0.017, 0.016], n_seg=8, aspect_y=0.52),
        ch.add_prim("cube", "ArrForagePouch", mats["cape"], loc=(-0.215, -0.085, 0.725), rot_deg=(0, 0, -18), scale=(0.095, 0.115, 0.115)),
        ch.add_prim("sphere", "ArrPouchButton", mats["gem"], loc=(-0.258, -0.098, 0.745), radius=0.020, segments=10, ring_count=6),
        ch.add_prim("torus", "ArrHemTrim", mats["primary_light"], loc=(0.0, 0.0, 0.422), scale=(1.0, 0.92, 0.76), major_radius=0.348, minor_radius=0.024, major_segments=32, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.40, top_w=0.14, bot_w=0.24, y0=0.145, y1=0.250, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "stockings", "primary_light", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "ArriettyBorrower.glb", "Ghibli_ArriettyBorrower_AO")


def build_sho_garden_scholar_male():
    """2. heroes_male/ShoGardenScholar.glb — Cozy sage-mint garden knit cardigan over crisp cream shirt, slate trousers, clover pocket charm & warm dark tousled hair!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Sho Garden Scholar palette: tranquil pastel sage-teal knit sweater, warm ivory collar/cuffs, warm slate-navy trousers, chestnut leather shoes & dark-espresso hair!
    roster._set_mat_color(mats["primary"], (0.36, 0.64, 0.56), roughness=0.64, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.96, 0.94, 0.88), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.28, 0.36, 0.50), roughness=0.58, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.44, 0.28, 0.16), roughness=0.56, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.20, 0.16, 0.14), roughness=0.44, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.18, 0.14, 0.12), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.96, 0.78, 0.30), roughness=0.22, metallic=0.35)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, tiara_obj, gem_obj = rboy.build_chibi_boy_hair_and_circlet(mats, hair_style="prince_crop")

    t_mesh = [
        ch.build_lathe_shell("ShoNeck", mats["skin"], [(0.068, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        # Soft sage knit sweater-cardigan tunic
        ch.build_lathe_shell("ShoCardigan", mats["primary"], [
            (0.118, 1.095),
            (0.188, 1.030),
            (0.206, 0.915),
            (0.220, 0.790),
            (0.258, 0.645),
            (0.278, 0.535),
            (0.265, 0.515),
        ], n_seg=32, scale_y=0.90),
        # Crisp ivory shirt collar + V-neck sweater trim + 3 warm brass buttons!
        ch.add_prim("torus", "ShoShirtCollar", mats["primary_light"], loc=(0.0, 0.0, 1.072), scale=(1.04, 0.94, 0.70), major_radius=0.138, minor_radius=0.028, major_segments=26, minor_segments=10),
        ch.build_contoured_cloth_panel(
            "ShoCardiganPlacket", mats["primary_light"],
            [(0.180, 1.045), (0.194, 1.005), (0.206, 0.915), (0.220, 0.790), (0.232, 0.740)],
            ang_start_deg=-6.5, ang_end_deg=6.5, scale_y=0.90,
            r_inner_pad=-0.003, thickness=0.014, n_arc=4,
        ),
        ch.add_prim("sphere", "ShoBtn1", mats["gem"], loc=(0.0, -0.192, 0.965), radius=0.016, segments=10, ring_count=6),
        ch.add_prim("sphere", "ShoBtn2", mats["gem"], loc=(0.0, -0.202, 0.885), radius=0.016, segments=10, ring_count=6),
        ch.add_prim("sphere", "ShoBtn3", mats["gem"], loc=(0.0, -0.209, 0.805), radius=0.016, segments=10, ring_count=6),
        # Chestnut leather garden belt & tiny glowing clover-pocket notebook at chest!
        ch.add_prim("torus", "ShoBelt", mats["leather"], loc=(0.0, 0.0, 0.745), scale=(1.0, 0.90, 0.78), major_radius=0.226, minor_radius=0.026, major_segments=28, minor_segments=10),
        ch.add_prim("cube", "ShoBeltBuckle", mats["gem"], loc=(0.0, -0.214, 0.745), scale=(0.056, 0.024, 0.046)),
        ch.add_prim("cube", "ShoPocketBook", mats["cape"], loc=(0.095, -0.192, 0.935), rot_deg=(0, 0, -10), scale=(0.078, 0.024, 0.090)),
        ch.add_prim("sphere", "ShoCloverPin", mats["gem"], loc=(0.095, -0.208, 0.955), radius=0.018, segments=10, ring_count=6),
        ch.add_prim("torus", "ShoSweaterHem", mats["primary_light"], loc=(0.0, 0.0, 0.530), scale=(1.0, 0.90, 0.76), major_radius=0.272, minor_radius=0.024, major_segments=30, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.40, top_w=0.15, bot_w=0.24, y0=0.145, y1=0.245, with_border=True, fur_collar=False)
    arms_obj = rboy.build_chibi_boy_arms(mats, "primary", "primary_light", "skin")
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, "cape", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "ShoGardenScholar.glb", "Ghibli_ShoGardenScholar_AO")


def build_borrower_pin_pack():
    """3. acc_back_borrower_pin_pack.glb — 25th Back Accessory MILESTONE!: Golden Sewing-Pin Sword strapped diagonally across woven leaf rucksack & glowing sugar-cube charm (borrowpack_*)."""
    gcw.clear_scene()
    leaf = gcw.gmat("borrowpack_LeafGreen", (0.28, 0.72, 0.36), roughness=0.54)
    wicker = gcw.gmat("borrowpack_WovenTan", (0.76, 0.56, 0.32), roughness=0.66)
    spool = gcw.gmat("borrowpack_ThreadRed", (0.88, 0.24, 0.26), roughness=0.50)
    pin_gold = gcw.gmat("borrowpack_PinGold", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.88)
    pin_steel = gcw.gmat("borrowpack_PinSteel", (0.86, 0.90, 0.96), roughness=0.18, metallic=0.90)
    sugar = gcw.gmat("borrowpack_SugarGlow", (1.0, 0.98, 0.90), roughness=0.20, emission_srgb=(1.0, 0.94, 0.72), emission_strength=1.8)

    parts = [
        # Cute woven Borrower rucksack body flush at torso contact plane Y_bl=0.0 (beveled!) + overlapping clover-leaf flap
        gcw.add_prim("cube", "ArrPackBody", wicker, loc=(0.0, 0.075, 0.005), scale=(0.28, 0.15, 0.30), bevel=0.040),
        gcw.add_prim("sphere", "ArrPackLeafFlap", leaf, loc=(0.0, 0.115, 0.110), rot_deg=(18, 0, 0), scale=(0.17, 0.11, 0.10), segments=18, ring_count=10),
        # Cute red thread spool strapped to the left pocket + glowing sugar-cube charm on the right!
        gcw.add_prim("cyl", "ArrSpoolCore", spool, loc=(-0.17, 0.085, -0.035), rot_deg=(0, 90, 0), radius=0.052, depth=0.10, vertices=16),
        gcw.add_prim("cyl", "ArrSpoolRimL", wicker, loc=(-0.220, 0.085, -0.035), rot_deg=(0, 90, 0), radius=0.068, depth=0.017, vertices=16),
        gcw.add_prim("cyl", "ArrSpoolRimR", wicker, loc=(-0.120, 0.085, -0.035), rot_deg=(0, 90, 0), radius=0.068, depth=0.017, vertices=16),
        gcw.add_prim("cube", "ArrSugarCube", sugar, loc=(0.16, 0.105, -0.045), rot_deg=(12, 18, 22), scale=(0.088, 0.088, 0.088)),
        # Iconic diagonal Borrower Sewing-Pin Sword trimmed cleanly so tip Z_bl >= -0.22 (clear of skirt!)
        gcw.add_prim("cyl", "ArrPinBlade", pin_steel, loc=(0.0, 0.165, 0.045), rot_deg=(0, 42, 0), radius=0.019, depth=0.52, vertices=14),
        gcw.add_prim("cone", "ArrPinTip", pin_steel, loc=(-0.195, 0.165, -0.172), rot_deg=(0, 222, 0), radius1=0.019, radius2=0.002, depth=0.092, vertices=14),
        gcw.add_prim("sphere", "ArrPinHeadOrb", pin_gold, loc=(0.190, 0.165, 0.258), radius=0.056, segments=16, ring_count=10),
        gcw.add_prim("torus", "ArrPinCollar", spool, loc=(0.150, 0.165, 0.214), rot_deg=(0, 42, 0), major_radius=0.032, minor_radius=0.011, major_segments=16, minor_segments=8),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.118 -> 0.101 at scale=0.86, adjusted for pos_y=-0.005)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"ArrCStrap_{sgn}", wicker, [
            (sgn * 0.118, 0.020, 0.082),
            (sgn * 0.118, -0.030, 0.112),
            (sgn * 0.118, -0.072, 0.088),
            (sgn * 0.118, -0.096, 0.058),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"ArrStrapStud_{sgn}", pin_gold, loc=(sgn * 0.118, 0.024, 0.082), radius=0.016, segments=10, ring_count=6))
    gcw.export_static_glb(parts, "acc_back_borrower_pin_pack.glb", "BorrowerPinPack_AO", 512, 0.26, join_all=True)


def build_arrietty_clip_bow():
    """4. acc_head_arrietty_clip_bow.glb — 25th Hero Headgear MILESTONE!: Giant carved cedar Borrower hair-clip accented with clover blossoms & glowing honey-amber pearl (arriettyclip_*)."""
    gcw.clear_scene()
    cedar = gcw.gmat("arriettyclip_Cedar", (0.74, 0.44, 0.22), roughness=0.52)
    cedar_dk = gcw.gmat("arriettyclip_CedarDark", (0.52, 0.28, 0.14), roughness=0.58)
    spring_gold = gcw.gmat("arriettyclip_Brass", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.86)
    clover = gcw.gmat("arriettyclip_Clover", (0.28, 0.78, 0.40), roughness=0.46)
    blossom = gcw.gmat("arriettyclip_Blossom", (1.0, 0.94, 0.76), roughness=0.30, emission_srgb=(1.0, 0.88, 0.56), emission_strength=1.5)

    parts = [
        # Cozy woven headband base hugging chibi crown cleanly at sc=0.94 F / 0.98 M (clear of Male top hair!)
        gcw.add_prim("torus", "ArrClipBand", cedar_dk, loc=(0.0, 0.0, 0.022), scale=(1.02, 0.96, 0.85), major_radius=0.186, minor_radius=0.018, major_segments=26, minor_segments=10),
        # Oversized storybook cedar clothespin seated directly onto headband (ZERO floating gap!)
        gcw.add_prim("cube", "ArrPinArmTop", cedar, loc=(0.045, -0.015, 0.098), rot_deg=(0, -14, -18), scale=(0.23, 0.056, 0.040), bevel=0.008),
        gcw.add_prim("cube", "ArrPinArmBot", cedar, loc=(0.045, -0.015, 0.056), rot_deg=(0, 12, -18), scale=(0.23, 0.056, 0.038), bevel=0.008),
        gcw.add_prim("torus", "ArrPinSpring", spring_gold, loc=(0.038, -0.015, 0.077), rot_deg=(90, 0, -18), major_radius=0.036, minor_radius=0.011, major_segments=18, minor_segments=8),
        # Lush 4-leaf clover cluster & glowing chamomile blossom tucked directly onto the headband & clip!
        gcw.add_prim("sphere", "ArrClover1", clover, loc=(-0.095, -0.065, 0.052), scale=(0.050, 0.044, 0.018), segments=14, ring_count=8),
        gcw.add_prim("sphere", "ArrClover2", clover, loc=(-0.048, -0.095, 0.060), scale=(0.048, 0.042, 0.018), segments=14, ring_count=8),
        gcw.add_prim("sphere", "ArrClover3", clover, loc=(-0.115, -0.025, 0.062), scale=(0.046, 0.042, 0.018), segments=14, ring_count=8),
        gcw.add_prim("sphere", "ArrFlowerCenter", blossom, loc=(-0.085, -0.062, 0.075), radius=0.028, segments=14, ring_count=8),
    ]
    gcw.export_static_glb(parts, "acc_head_arrietty_clip_bow.glb", "ArriettyClipBow_AO", 512, 0.24, join_all=True)


def build_chicken_ladybug_cap():
    """5. chicken_hat_ladybug_cap.glb — 41st Chicken Hat: Plump glossy crimson-and-ebony garden ladybug perched atop a fresh emerald clover leaf!"""
    gcw.clear_scene()
    red = gcw.gmat("ChLady_RedShell", (0.94, 0.18, 0.20), roughness=0.22, metallic=0.08)
    black = gcw.gmat("ChLady_Ebony", (0.12, 0.12, 0.15), roughness=0.34)
    white = gcw.gmat("ChLady_EyeWhite", (0.98, 0.98, 0.98), roughness=0.24)
    leaf = gcw.gmat("ChLady_Clover", (0.28, 0.78, 0.36), roughness=0.48)
    cz = 0.990

    parts = [
        # Fresh green 3-leaf clover cushion resting snugly on chicken crown!
        gcw.add_prim("sphere", "LadyLeaf1", leaf, loc=(-0.115, -0.055, cz + 0.085), scale=(0.195, 0.175, 0.042), segments=16, ring_count=8),
        gcw.add_prim("sphere", "LadyLeaf2", leaf, loc=(0.115, -0.055, cz + 0.085), scale=(0.195, 0.175, 0.042), segments=16, ring_count=8),
        gcw.add_prim("sphere", "LadyLeaf3", leaf, loc=(0.0, 0.115, cz + 0.085), scale=(0.205, 0.175, 0.042), segments=16, ring_count=8),
        # Glossy dome crimson ladybug shell + center seam + 6 cute black spots facing -Y!
        gcw.add_prim("sphere", "LadyShell", red, loc=(0.0, 0.03, cz + 0.215), scale=(0.230, 0.265, 0.185), segments=22, ring_count=12),
        gcw.add_prim("cube", "LadySeam", black, loc=(0.0, 0.05, cz + 0.285), scale=(0.020, 0.44, 0.20)),
        gcw.add_prim("sphere", "LadyHead", black, loc=(0.0, -0.205, cz + 0.195), radius=0.118, segments=18, ring_count=10),
        gcw.add_prim("sphere", "LadyEyeL", white, loc=(-0.050, -0.305, cz + 0.228), radius=0.034, segments=12, ring_count=8),
        gcw.add_prim("sphere", "LadyEyeR", white, loc=(0.050, -0.305, cz + 0.228), radius=0.034, segments=12, ring_count=8),
        gcw.add_prim("sphere", "LadyPupL", black, loc=(-0.050, -0.332, cz + 0.230), radius=0.018, segments=10, ring_count=6),
        gcw.add_prim("sphere", "LadyPupR", black, loc=(0.050, -0.332, cz + 0.230), radius=0.018, segments=10, ring_count=6),
    ]
    for sx in (-1.0, 1.0):
        parts.append(gcw.add_prim("sphere", f"LadySpot1_{sx}", black, loc=(sx * 0.130, -0.05, cz + 0.335), radius=0.046, segments=10, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"LadySpot2_{sx}", black, loc=(sx * 0.172, 0.100, cz + 0.295), radius=0.044, segments=10, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"LadySpot3_{sx}", black, loc=(sx * 0.092, 0.210, cz + 0.295), radius=0.038, segments=10, ring_count=6))
        parts.append(gcw.add_prim("cyl", f"LadyAnt_{sx}", black, loc=(sx * 0.052, -0.285, cz + 0.315), rot_deg=(-38, sx * 22, 0), radius=0.011, depth=0.115, vertices=8))
        parts.append(gcw.add_prim("sphere", f"LadyAntTip_{sx}", black, loc=(sx * 0.078, -0.325, cz + 0.365), radius=0.022, segments=8, ring_count=6))
    gcw.export_static_glb(parts, "chicken_hat_ladybug_cap.glb", "ChickenHatLadybug_AO", 512, 0.24, join_all=True)


def build_chicken_teacup_saucer():
    """6. chicken_hat_teacup_saucer.glb — 42nd Chicken Hat: Painted porcelain Ghibli teacup & gold-rimmed saucer brimming with warm glowing chamomile tea!"""
    gcw.clear_scene()
    porcelain = gcw.gmat("ChTea_Porcelain", (0.98, 0.97, 0.94), roughness=0.22)
    sky_paint = gcw.gmat("ChTea_SkyFloral", (0.34, 0.72, 0.94), roughness=0.26)
    gold = gcw.gmat("ChTea_GoldRim", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.86)
    tea_glow = gcw.gmat("ChTea_Chamomile", (1.0, 0.78, 0.26), roughness=0.14, emission_srgb=(1.0, 0.74, 0.22), emission_strength=2.2)
    cz = 0.990

    parts = [
        # Porcelain saucer plate with dainty gold edge resting cleanly atop chicken crown!
        gcw.add_prim("cyl", "TeaSaucerBase", porcelain, loc=(0.0, 0.0, cz + 0.088), radius=0.315, depth=0.038, vertices=24),
        gcw.add_prim("torus", "TeaSaucerGoldRim", gold, loc=(0.0, 0.0, cz + 0.106), major_radius=0.312, minor_radius=0.016, major_segments=26, minor_segments=8),
        # Plump Ghibli teacup body, sky-blue painted floral band, golden upper rim & curved side handle!
        gcw.add_prim("cone", "TeaCupBody", porcelain, loc=(0.0, 0.0, cz + 0.255), radius1=0.165, radius2=0.235, depth=0.30, vertices=24),
        gcw.add_prim("torus", "TeaCupFloralBand", sky_paint, loc=(0.0, 0.0, cz + 0.280), major_radius=0.205, minor_radius=0.022, major_segments=24, minor_segments=8),
        gcw.add_prim("torus", "TeaCupGoldRim", gold, loc=(0.0, 0.0, cz + 0.405), major_radius=0.232, minor_radius=0.018, major_segments=24, minor_segments=8),
        gcw.add_prim("torus", "TeaCupHandle", porcelain, loc=(0.255, 0.0, cz + 0.265), rot_deg=(90, 0, 0), major_radius=0.095, minor_radius=0.022, major_segments=18, minor_segments=8),
        # Warm glowing honey-chamomile tea surface + floating tiny white chamomile flower & steam puffs!
        gcw.add_prim("cyl", "TeaLiquid", tea_glow, loc=(0.0, 0.0, cz + 0.378), radius=0.212, depth=0.024, vertices=22),
        gcw.add_prim("sphere", "TeaFlowerDot", porcelain, loc=(-0.050, -0.035, cz + 0.402), radius=0.034, segments=10, ring_count=6),
        gcw.add_prim("sphere", "TeaSteam1", porcelain, loc=(0.030, 0.0, cz + 0.495), radius=0.038, segments=10, ring_count=6),
        gcw.add_prim("sphere", "TeaSteam2", porcelain, loc=(-0.030, 0.025, cz + 0.575), radius=0.028, segments=10, ring_count=6),
    ]
    gcw.export_static_glb(parts, "chicken_hat_teacup_saucer.glb", "ChickenHatTeacup_AO", 512, 0.24, join_all=True)


def build_whisper_antique_shop():
    """7. ghibli_whisper_antique_shop.glb — Whisper of the Heart Clockwork Antique Shop w/ exact bmesh gable, glowing bay window, brass clock face & rotating AntiqueClockHand!"""
    gcw.clear_scene()
    stucco = gcw.gmat("Antq_WarmCream", (0.96, 0.91, 0.80), roughness=0.68)
    brick = gcw.gmat("Antq_WarmBrick", (0.64, 0.32, 0.22), roughness=0.72)
    roof = gcw.gmat("Antq_SlateTeal", (0.20, 0.42, 0.48), roughness=0.54)
    timber = gcw.gmat("Antq_WalnutWood", (0.36, 0.22, 0.14), roughness=0.64)
    brass = gcw.gmat("Antq_ClockBrass", (0.96, 0.78, 0.28), roughness=0.22, metallic=0.86)
    glow = gcw.gmat("Antq_WindowGlow", (1.0, 0.88, 0.48), roughness=0.14, emission_srgb=(1.0, 0.82, 0.36), emission_strength=2.6)
    clock_face = gcw.gmat("Antq_ClockFace", (0.99, 0.96, 0.86), roughness=0.24, emission_srgb=(1.0, 0.92, 0.64), emission_strength=1.4)

    shop_parts = [
        # Cozy stone-and-brick terrace plinth + steps facing -Y (Godot +Z)
        gcw.add_prim("cube", "AntqFoundation", brick, loc=(0.0, -0.35, 0.35), scale=(5.20, 4.80, 0.70)),
        gcw.add_prim("cube", "AntqStep1", timber, loc=(0.0, -3.05, 0.20), scale=(2.20, 0.75, 0.36)),
        # Two-story cozy European-Ghibli stucco shop cottage
        gcw.add_prim("cube", "AntqLowerBrick", brick, loc=(0.0, 0.0, 1.55), scale=(4.60, 3.60, 1.75)),
        gcw.add_prim("cube", "AntqUpperCream", stucco, loc=(0.0, 0.0, 3.25), scale=(4.50, 3.55, 1.75)),
        # Crisp exact bmesh gable prism flush under pitched slate-teal roof (ZERO overhang defects!)
        _make_gable_prism("AntqGablePrism", stucco, half_w=2.24, y0=-1.76, y1=1.76, z_base=4.08, z_peak=5.55),
        gcw.add_prim("cube", "AntqRoofL", roof, loc=(-1.38, 0.0, 4.82), rot_deg=(0, -33, 0), scale=(3.28, 4.30, 0.24)),
        gcw.add_prim("cube", "AntqRoofR", roof, loc=(1.38, 0.0, 4.82), rot_deg=(0, 33, 0), scale=(3.28, 4.30, 0.24)),
        gcw.add_prim("cube", "AntqRoofRidge", brass, loc=(0.0, 0.0, 5.66), scale=(0.32, 4.45, 0.24)),
        # Charming brick chimney with warm pot cap on right-back roof
        gcw.add_prim("cube", "AntqChimney", brick, loc=(1.45, 0.95, 5.45), scale=(0.68, 0.68, 1.65)),
        gcw.add_prim("cyl", "AntqChimneyPot", timber, loc=(1.45, 0.95, 6.40), radius=0.22, depth=0.36, vertices=12),
        # Warm glowing antique shop bay window + arched wooden door + awning
        gcw.add_prim("cube", "AntqDoor", timber, loc=(-1.10, -1.82, 1.48), scale=(1.12, 0.16, 1.85)),
        gcw.add_prim("cube", "AntqDoorPane", glow, loc=(-1.10, -1.91, 1.75), scale=(0.68, 0.08, 0.85)),
        gcw.add_prim("cube", "AntqBayWinGlow", glow, loc=(0.95, -1.86, 1.65), scale=(1.75, 0.24, 1.25)),
        gcw.add_prim("cube", "AntqBayFrameTop", timber, loc=(0.95, -1.90, 2.32), scale=(1.96, 0.34, 0.14)),
        gcw.add_prim("cube", "AntqBayFrameBot", timber, loc=(0.95, -1.90, 0.98), scale=(1.96, 0.34, 0.16)),
        # Baron Cat miniature figurine silhouette gleaming inside the bay window!
        gcw.add_prim("sphere", "AntqBaronHead", brass, loc=(0.95, -1.98, 1.68), radius=0.16, segments=12, ring_count=8),
        gcw.add_prim("cone", "AntqBaronHat", timber, loc=(0.95, -1.98, 1.88), radius1=0.20, radius2=0.14, depth=0.18, vertices=14),
        gcw.add_prim("cyl", "AntqBaronBody", brass, loc=(0.95, -1.98, 1.38), radius=0.14, depth=0.40, vertices=12),
        # Ornate hanging antique brass shop sign bracket on front-left corner
        gcw.add_prim("cube", "AntqSignArm", timber, loc=(-2.65, -1.65, 2.65), scale=(0.95, 0.12, 0.12)),
        gcw.add_prim("cube", "AntqSignBoard", brass, loc=(-2.85, -1.65, 2.25), scale=(0.65, 0.08, 0.48)),
        # Iconic Grand Brass Grandfather Clock Face mounted on the upper gable!
        gcw.add_prim("torus", "AntqClockRim", brass, loc=(0.0, -1.82, 4.18), rot_deg=(90, 0, 0), major_radius=0.72, minor_radius=0.10, major_segments=26, minor_segments=10),
        gcw.add_prim("cyl", "AntqClockDial", clock_face, loc=(0.0, -1.80, 4.18), rot_deg=(90, 0, 0), radius=0.68, depth=0.10, vertices=24),
        gcw.add_prim("sphere", "AntqClockHub", brass, loc=(0.0, -1.90, 4.18), radius=0.09, segments=12, ring_count=8),
    ]
    # Timber half-timber beams along upper facade for classic Ghibli charm
    for bx in (-2.20, -1.10, 1.10, 2.20):
        shop_parts.append(gcw.add_prim("cube", f"AntqTimberBeam_{bx}", timber, loc=(bx, -1.78, 3.25), scale=(0.16, 0.12, 1.78)))

    # Separate pivoted AntiqueClockHand so WorldBuilder._process() spins it live in Godot!
    hand_parts = [
        gcw.add_prim("cube", "AntqHandMin", timber, loc=(0.0, -1.91, 4.44), scale=(0.075, 0.045, 0.52)),
        gcw.add_prim("cube", "AntqHandHr", brass, loc=(0.18, -1.90, 4.18), scale=(0.36, 0.045, 0.075)),
    ]
    body_obj = gcw.join_parts(shop_parts, "WhisperAntiqueShopBody", pivot=(0.0, 0.0, 0.0))
    hand_obj = gcw.join_parts(hand_parts, "AntiqueClockHand", pivot=(0.0, -1.90, 4.18))
    gcw.export_static_glb([body_obj, hand_obj], "ghibli_whisper_antique_shop.glb", "GhibliWhisperAntiqueShop_AO", 1024, 0.62, join_all=False)


def build_sunflower_windmill():
    """8. ghibli_sunflower_windmill.glb — Giant Sunlit Studio Ghibli Sunflower Windmill Gazebo w/ separate rotating 12-petal golden SunflowerWheel!"""
    gcw.clear_scene()
    stone = gcw.gmat("SunMill_CreamStone", (0.94, 0.90, 0.80), roughness=0.70)
    timber = gcw.gmat("SunMill_WarmOak", (0.48, 0.28, 0.16), roughness=0.64)
    roof = gcw.gmat("SunMill_LeafRoof", (0.24, 0.56, 0.34), roughness=0.56)
    petal = gcw.gmat("SunMill_GoldPetal", (1.0, 0.80, 0.18), roughness=0.38)
    seed_core = gcw.gmat("SunMill_SeedBrown", (0.32, 0.18, 0.10), roughness=0.68)
    glow = gcw.gmat("SunMill_PollenGlow", (1.0, 0.90, 0.36), roughness=0.14, emission_srgb=(1.0, 0.86, 0.28), emission_strength=2.6)

    tower_parts = [
        # Circular sunny garden terrace plinth & mossy stone ring
        gcw.add_prim("cyl", "SunMillBase", stone, loc=(0.0, 0.0, 0.35), radius=3.45, depth=0.72, vertices=24),
        gcw.add_prim("torus", "SunMillTrim", timber, loc=(0.0, 0.0, 0.72), major_radius=3.30, minor_radius=0.14, major_segments=24, minor_segments=8),
        # Tapered storybook octagonal windmill tower + timber viewing balcony
        gcw.add_prim("cone", "SunMillTower", stone, loc=(0.0, 0.0, 3.15), radius1=2.25, radius2=1.48, depth=4.95, vertices=12),
        gcw.add_prim("torus", "SunMillBalcony", timber, loc=(0.0, 0.0, 2.75), major_radius=2.30, minor_radius=0.18, major_segments=16, minor_segments=8),
        # Leaf-green domed conical gazebo cap + glowing golden pollen spire!
        gcw.add_prim("cone", "SunMillRoof", roof, loc=(0.0, 0.0, 6.45), radius1=1.95, radius2=0.14, depth=1.95, vertices=14),
        gcw.add_prim("sphere", "SunMillFinial", glow, loc=(0.0, 0.0, 7.55), radius=0.28, segments=14, ring_count=10),
        # Cozy arched timber doorway & glowing circular garden window
        gcw.add_prim("cube", "SunMillDoor", timber, loc=(0.0, -2.12, 1.55), scale=(1.15, 0.26, 1.72)),
        gcw.add_prim("cube", "SunMillDoorGlow", glow, loc=(0.0, -2.26, 1.65), scale=(0.72, 0.08, 1.10)),
        # Wind-wheel axle housing protruding cleanly at front (-Y)
        gcw.add_prim("cyl", "SunMillAxle", timber, loc=(0.0, -1.62, 5.10), rot_deg=(90, 0, 0), radius=0.26, depth=0.85, vertices=14),
    ]
    # Lush miniature sunflower blooms ringing the stone garden plinth!
    for bi in range(8):
        ang = (bi / 8.0) * math.tau + 0.35
        bx = math.cos(ang) * 2.85
        by = math.sin(ang) * 2.85
        tower_parts.append(gcw.add_prim("cyl", f"SunFlowerStem_{bi}", roof, loc=(bx, by, 1.05), radius=0.075, depth=0.72, vertices=8))
        tower_parts.append(gcw.add_prim("sphere", f"SunFlowerHead_{bi}", petal, loc=(bx, by, 1.48), scale=(0.34, 0.34, 0.14), segments=14, ring_count=8))
        tower_parts.append(gcw.add_prim("sphere", f"SunFlowerCore_{bi}", seed_core, loc=(bx, by, 1.54), scale=(0.16, 0.16, 0.08), segments=10, ring_count=6))

    # Giant 12-Petal Golden Sunflower Wind-Wheel (separate pivoted node `SunflowerWheel` for live spin!)
    hub_y = -2.08
    hub_z = 5.10
    wheel_parts = [
        gcw.add_prim("cyl", "SunWheelCore", seed_core, loc=(0.0, hub_y, hub_z), rot_deg=(90, 0, 0), radius=0.68, depth=0.28, vertices=18),
        gcw.add_prim("torus", "SunWheelGoldRing", glow, loc=(0.0, hub_y - 0.06, hub_z), rot_deg=(90, 0, 0), major_radius=0.72, minor_radius=0.08, major_segments=22, minor_segments=8),
        gcw.add_prim("torus", "SunWheelOuterRim", timber, loc=(0.0, hub_y, hub_z), rot_deg=(90, 0, 0), major_radius=1.82, minor_radius=0.07, major_segments=28, minor_segments=8),
    ]
    for pi in range(12):
        ang = (pi / 12.0) * math.tau
        px = math.cos(ang) * 1.58
        pz = hub_z + math.sin(ang) * 1.58
        rot_y_deg = math.degrees(ang) - 90.0
        wheel_parts.append(gcw.add_prim(
            "sphere", f"SunWheelPetal_{pi}", petal,
            loc=(px, hub_y, pz), rot_deg=(0, -rot_y_deg, 0),
            scale=(0.36, 0.09, 0.96), segments=14, ring_count=8,
        ))
        sx = math.cos(ang) * 1.05
        sz = hub_z + math.sin(ang) * 1.05
        wheel_parts.append(gcw.add_prim(
            "cube", f"SunWheelSpoke_{pi}", timber,
            loc=(sx, hub_y + 0.06, sz), rot_deg=(0, -rot_y_deg, 0),
            scale=(0.09, 0.08, 1.35),
        ))

    tower_obj = gcw.join_parts(tower_parts, "SunflowerWindmillTower", pivot=(0.0, 0.0, 0.0))
    wheel_obj = gcw.join_parts(wheel_parts, "SunflowerWheel", pivot=(0.0, hub_y, hub_z))
    gcw.export_static_glb([tower_obj, wheel_obj], "ghibli_sunflower_windmill.glb", "GhibliSunflowerWindmill_AO", 1024, 0.65, join_all=False)


def main():
    if "--outfits-only" in sys.argv:
        build_arrietty_borrower_female()
        build_sho_garden_scholar_male()
        print("[ROUND45] Re-exported Round 45 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_borrower_pin_pack()
        build_arrietty_clip_bow()
        print("[ROUND45] Re-exported Round 45 hero accessories cleanly!")
        return
    if "--hats-only" in sys.argv:
        build_chicken_ladybug_cap()
        build_chicken_teacup_saucer()
        print("[ROUND45] CHICKEN HATS RE-EXPORTED CLEANLY!")
        return
    if "--props-only" in sys.argv:
        build_whisper_antique_shop()
        build_sunflower_windmill()
        print("[ROUND45] PASS 2 LANDMARKS RE-EXPORTED CLEANLY!")
        return
    build_arrietty_borrower_female()
    build_sho_garden_scholar_male()
    build_borrower_pin_pack()
    build_arrietty_clip_bow()
    build_chicken_ladybug_cap()
    build_chicken_teacup_saucer()
    build_whisper_antique_shop()
    build_sunflower_windmill()
    print("[ROUND45] ALL 8 STUDIO GHIBLI ARRIETTY & WHISPER CLOCKWORK ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
