# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 47 Studio Ghibli Marnie Marsh-House & Jiro Paper-Plane Observatory Pack (Blender 5.3.1 OptiX)
Builds & exports 8 brand-new Studio Ghibli 3D models with OptiX GPU AO baking:
  1. assets/models/heroes_female/MarnieMarshDress.glb     — 20th Female Outfit MILESTONE!: Ivory-cream & seafoam Victorian marsh summer dress, sky-blue sash, golden blonde waves & 21 HeroRig anims (incl. AAA Bow!)
  2. assets/models/heroes_male/JiroSkyDesigner.glb        — 19th Male Outfit: Classic 1930s Ghibli aviation-designer cream linen suit, crisp white collar, navy tie, rolled wing blueprint at belt & 21 HeroRig anims
  3. assets/models/custom/acc_back_paper_plane_pack.glb   — 27th Back Accessory: Leather drafting satchel, glowing cyan aircraft blueprint scroll, brass slide-rule & twin poised ivory paper planes (paperpack_*)
  4. assets/models/custom/acc_head_marnie_ribbon_hat.glb  — 27th Hero Headgear: Woven golden straw summer sunhat w/ trailing sky-blue satin ribbon bows & white marsh daisies (marniehat_*)
  5. assets/models/custom/chicken_hat_origami_crane.glb   — 45th Chicken Hat: Crisp folded cream & sky-blue origami paper crane w/ golden star crest perched on chicken crown (cz=0.990)
  6. assets/models/custom/chicken_hat_blue_rowboat.glb    — 46th Chicken Hat: Miniature painted sky-blue wooden marsh rowboat w/ twin cedar oars & warm glowing bow lantern on aqua wave cushion (cz=0.990)
  7. assets/models/custom/ghibli_marsh_house_mansion.glb  — Landmark #1: When Marnie Was There Tidal Marsh-House Manor on timber pier stilts, slate-blue bmesh gable roof, glowing upstairs MarshBlueWindow & moored rowboat!
  8. assets/models/custom/ghibli_paper_plane_observatory.glb — Landmark #2: The Wind Rises Paper-Plane Wind Observatory w/ circular terrace, copper dome gazebo, spinning WindVaneSpinner & giant glowing paper-plane rail!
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
    print(f"[ROUND47] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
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


def build_marnie_marsh_dress_female():
    """1. heroes_female/MarnieMarshDress.glb — 20th Female Outfit MILESTONE!: Flowing ivory-cream & seafoam Victorian marsh dress, sky-blue sash, layered ruffle trim & golden blonde waves!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Marnie palette: warm seafoam-cream Victorian cotton dress, sky-blue satin waist ribbon, delicate ivory lace, warm tan ankle boots, luminous golden blonde waves & pearlescent blue gem!
    roster._set_mat_color(mats["primary"], (0.86, 0.94, 0.96), roughness=0.54, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.99, 0.96, 0.88), roughness=0.52, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.36, 0.72, 0.94), roughness=0.46, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.56, 0.36, 0.22), roughness=0.52, metallic=0.06)
    roster._set_mat_color(mats["hair"], (0.96, 0.80, 0.40), roughness=0.38, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.72, 0.56, 0.24), roughness=0.40, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.58, 0.92, 1.0), roughness=0.16, metallic=0.45)

    head_obj = ch.build_cute_head_and_face(mats)

    # Signature Marnie soft golden-blonde wavy hair + swept bangs + flowing cheek waves!
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.15, scale_y=1.02)]
    hair_parts.extend(roster._build_bangs(mats, "curved", 10))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"MarnieSideWave_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.050, HEAD_Z + 0.065),
                (sgn * 0.232, -0.045, HEAD_Z - 0.045),
                (sgn * 0.222, -0.032, HEAD_Z - 0.165),
                (sgn * 0.240, -0.020, HEAD_Z - 0.265),
            ],
            [0.058, 0.056, 0.052, 0.038], n_seg=12, aspect_y=0.78,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Twin dreamy golden back hair waves flowing softly past shoulders
    wave_parts = []
    for sgn in (-1.0, 1.0):
        wave_parts.append(ch.build_loft_tube(
            f"MarnieBackWave_{sgn}", mats["hair"],
            [
                (sgn * 0.105, 0.185, HEAD_Z + 0.015),
                (sgn * 0.125, 0.215, HEAD_Z - 0.115),
                (sgn * 0.110, 0.225, HEAD_Z - 0.245),
                (sgn * 0.135, 0.220, HEAD_Z - 0.355),
            ],
            [0.072, 0.084, 0.076, 0.042], n_seg=12, aspect_y=0.68,
        ))
    braids_obj = ch.join_parts(wave_parts, "HeroBraids")

    # Dainty sky-blue silk hairband & marsh-daisy pearl clip
    tiara_parts = [
        ch.add_prim("torus", "MarnieHairBand", mats["cape"], loc=(0.0, -0.02, HEAD_Z + 0.235), rot_deg=(12, 0, 0), major_radius=0.152, minor_radius=0.018, major_segments=26, minor_segments=8),
        ch.add_prim("sphere", "MarnieBandBowL", mats["cape"], loc=(-0.095, -0.115, HEAD_Z + 0.268), scale=(0.058, 0.028, 0.036), segments=12, ring_count=8),
        ch.add_prim("sphere", "MarnieBandBowR", mats["cape"], loc=(0.095, -0.115, HEAD_Z + 0.268), scale=(0.058, 0.028, 0.036), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(tiara_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.158, HEAD_Z + 0.262), radius=0.030, segments=12, ring_count=8)

    # Flowing ivory-and-seafoam Victorian Marsh Dress with ruffled collar, bib pleats, sky-blue sash & tiered skirt hem!
    t_mesh = [
        ch.build_lathe_shell("MarNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.082, 1.07)], n_seg=18),
        ch.build_lathe_shell("MarDress", mats["primary"], [
            (0.118, 1.095),
            (0.186, 1.030),
            (0.200, 0.915),
            (0.220, 0.805),
            (0.295, 0.650),
            (0.358, 0.505),
            (0.378, 0.415),
            (0.356, 0.390),
        ], n_seg=34, scale_y=0.92),
        # Ruffled ivory square Victorian yoke collar & scalloped chest lace trim
        ch.add_prim("torus", "MarLaceCollar", mats["primary_light"], loc=(0.0, 0.0, 1.072), scale=(1.04, 0.94, 0.68), major_radius=0.142, minor_radius=0.028, major_segments=26, minor_segments=10),
        ch.add_prim("cube", "MarFrontYoke", mats["primary_light"], loc=(0.0, -0.172, 0.960), scale=(0.140, 0.032, 0.165)),
        ch.add_prim("sphere", "MarCollarGem", mats["gem"], loc=(0.0, -0.194, 1.010), radius=0.024, segments=12, ring_count=8),
        # Sky-blue satin waist ribbon sash with front rosette!
        ch.add_prim("cyl", "MarBlueSash", mats["cape"], loc=(0.0, 0.0, 0.818), scale=(1.02, 0.93, 1.0), radius=0.226, depth=0.095, vertices=28),
        ch.add_prim("sphere", "MarSashBowL", mats["cape"], loc=(-0.062, -0.218, 0.818), scale=(0.058, 0.028, 0.042), segments=12, ring_count=8),
        ch.add_prim("sphere", "MarSashBowR", mats["cape"], loc=(0.062, -0.218, 0.818), scale=(0.058, 0.028, 0.042), segments=12, ring_count=8),
        # Double layered ivory + sky-blue summer dress hem trim
        ch.add_prim("torus", "MarHemIvory", mats["primary_light"], loc=(0.0, 0.0, 0.425), scale=(1.0, 0.92, 0.78), major_radius=0.370, minor_radius=0.026, major_segments=32, minor_segments=10),
        ch.add_prim("torus", "MarHemSky", mats["cape"], loc=(0.0, 0.0, 0.400), scale=(1.0, 0.92, 0.74), major_radius=0.362, minor_radius=0.018, major_segments=32, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.05, length=0.42, top_w=0.14, bot_w=0.24, y0=0.148, y1=0.252, with_border=True, fur_collar=False)
    arms_obj = roster._build_arms(mats, "primary", "primary", "primary_light", "skin", puff_shoulder=True, pauldron_key=None)
    legs_obj = roster._build_legs(mats, "primary_light", "cape", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": braids_obj,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "MarnieMarshDress.glb", "Ghibli_MarnieMarshDress_AO")


def build_jiro_sky_designer_male():
    """2. heroes_male/JiroSkyDesigner.glb — 19th Male Outfit: The Wind Rises Jiro 1930s cream linen drafting suit, white collared shirt, navy silk tie & rolled aviation blueprint scroll!"""
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Jiro Horikoshi palette: crisp warm cream-khaki 1930s aviation designer linen jacket, pure white shirt front, deep navy silk tie & slate trousers, espresso shoes, neat charcoal hair & drafting cyan gem!
    roster._set_mat_color(mats["primary"], (0.92, 0.87, 0.74), roughness=0.58, metallic=0.02)
    roster._set_mat_color(mats["primary_light"], (0.98, 0.98, 0.96), roughness=0.46, metallic=0.02)
    roster._set_mat_color(mats["cape"], (0.20, 0.30, 0.48), roughness=0.54, metallic=0.04)
    roster._set_mat_color(mats["leather"], (0.36, 0.22, 0.14), roughness=0.48, metallic=0.08)
    roster._set_mat_color(mats["hair"], (0.16, 0.16, 0.20), roughness=0.40, metallic=0.04)
    roster._set_mat_color(mats["eyebrow"], (0.15, 0.14, 0.18), roughness=0.42, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.34, 0.84, 1.0), roughness=0.18, metallic=0.42)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)
    hair_obj, tiara_obj, gem_obj = rboy.build_chibi_boy_hair_and_circlet(mats, hair_style="prince_crop")

    t_mesh = [
        ch.build_lathe_shell("JirNeck", mats["skin"], [(0.068, 1.19), (0.066, 1.12), (0.084, 1.07)], n_seg=18),
        ch.build_lathe_shell("JirSuit", mats["primary"], [
            (0.118, 1.095),
            (0.188, 1.030),
            (0.206, 0.915),
            (0.220, 0.785),
            (0.264, 0.635),
            (0.285, 0.520),
            (0.270, 0.500),
        ], n_seg=32, scale_y=0.90),
        # Crisp white dress-shirt V-plastron & notched cream lapels
        ch.add_prim("cube", "JirShirtFront", mats["primary_light"], loc=(0.0, -0.184, 0.925), scale=(0.120, 0.030, 0.24)),
        ch.add_prim("cube", "JirLapelL", mats["primary"], loc=(-0.084, -0.194, 0.950), rot_deg=(-8, 18, 0), scale=(0.056, 0.030, 0.22)),
        ch.add_prim("cube", "JirLapelR", mats["primary"], loc=(0.084, -0.194, 0.950), rot_deg=(-8, -18, 0), scale=(0.056, 0.030, 0.22)),
        # Deep navy silk neck-tie & glowing blueprint drafting clip!
        ch.add_prim("torus", "JirShirtCollar", mats["primary_light"], loc=(0.0, 0.0, 1.072), scale=(1.04, 0.94, 0.68), major_radius=0.136, minor_radius=0.025, major_segments=26, minor_segments=10),
        ch.add_prim("cone", "JirNavyTie", mats["cape"], loc=(0.0, -0.198, 0.960), rot_deg=(180, 0, 0), radius1=0.042, radius2=0.018, depth=0.195, vertices=12),
        ch.add_prim("sphere", "JirTiePin", mats["gem"], loc=(0.0, -0.214, 0.975), radius=0.018, segments=10, ring_count=6),
        # Brass jacket buttons & rolled glowing blueprint scroll tucked cleanly at belt!
        ch.add_prim("torus", "JirWaistBelt", mats["leather"], loc=(0.0, 0.0, 0.742), scale=(1.0, 0.90, 0.78), major_radius=0.228, minor_radius=0.024, major_segments=28, minor_segments=10),
        ch.add_prim("cube", "JirBuckle", mats["gem"], loc=(0.0, -0.214, 0.742), scale=(0.056, 0.024, 0.044)),
        ch.add_prim("cyl", "JirBlueprintRoll", mats["gem"], loc=(0.205, -0.055, 0.745), rot_deg=(65, 18, 0), radius=0.032, depth=0.22, vertices=12),
        ch.add_prim("torus", "JirSuitHem", mats["cape"], loc=(0.0, 0.0, 0.515), scale=(1.0, 0.90, 0.76), major_radius=0.278, minor_radius=0.022, major_segments=30, minor_segments=10),
    ]
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    cape_obj, cape_border_obj = roster._make_cape(mats, top_z=1.06, length=0.42, top_w=0.14, bot_w=0.24, y0=0.145, y1=0.245, with_border=True, fur_collar=False)
    arms_obj = rboy.build_chibi_boy_arms(mats, "primary", "primary_light", "skin")
    legs_obj = rboy.build_chibi_boy_trousers_and_boots(mats, "cape", "leather", "gem")

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": cape_obj, "cape_border": cape_border_obj, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "JiroSkyDesigner.glb", "Ghibli_JiroSkyDesigner_AO")


def build_paper_plane_pack():
    """3. acc_back_paper_plane_pack.glb — 27th Back Accessory: Aviation drafting leather satchel, glowing wing blueprint scroll & twin poised origami paper planes (paperpack_*)."""
    gcw.clear_scene()
    leather = gcw.gmat("paperpack_Leather", (0.56, 0.34, 0.18), roughness=0.56)
    brass = gcw.gmat("paperpack_Brass", (0.96, 0.78, 0.28), roughness=0.22, metallic=0.86)
    blueprint = gcw.gmat("paperpack_Blueprint", (0.28, 0.78, 1.0), roughness=0.20, emission_srgb=(0.24, 0.74, 1.0), emission_strength=1.9)
    paper = gcw.gmat("paperpack_PaperIvory", (0.99, 0.97, 0.91), roughness=0.40)
    wing_trim = gcw.gmat("paperpack_SkyTrim", (0.36, 0.78, 0.98), roughness=0.34)

    parts = [
        # Cozy leather aviation drafting satchel flush at torso contact plane Y_bl=0.0 (beveled!) + brass buckles
        gcw.add_prim("cube", "DraftSatchelBody", leather, loc=(0.0, 0.075, 0.0), scale=(0.28, 0.15, 0.28), bevel=0.040),
        gcw.add_prim("cube", "DraftSatchelFlap", leather, loc=(0.0, 0.112, 0.068), rot_deg=(12, 0, 0), scale=(0.30, 0.12, 0.17), bevel=0.026),
        gcw.add_prim("cube", "DraftBuckleL", brass, loc=(-0.085, 0.175, 0.02), scale=(0.040, 0.018, 0.064)),
        gcw.add_prim("cube", "DraftBuckleR", brass, loc=(0.085, 0.175, 0.02), scale=(0.040, 0.018, 0.064)),
        # Glowing cyan aviation blueprint roll strapped horizontally across top of satchel!
        gcw.add_prim("cyl", "DraftBlueprintTube", blueprint, loc=(0.0, 0.120, 0.180), rot_deg=(0, 90, 0), radius=0.052, depth=0.35, vertices=16),
        gcw.add_prim("torus", "DraftTubeRingL", brass, loc=(-0.13, 0.120, 0.180), rot_deg=(0, 90, 0), major_radius=0.054, minor_radius=0.011, major_segments=16, minor_segments=8),
        gcw.add_prim("torus", "DraftTubeRingR", brass, loc=(0.13, 0.120, 0.180), rot_deg=(0, 90, 0), major_radius=0.054, minor_radius=0.011, major_segments=16, minor_segments=8),
    ]
    # Standard Open Shoulder C-Straps (Y_bl >= -0.098, X=+-0.114 -> 0.100 at scale=0.88, adjusted for pos_y=-0.005)
    for sgn in (-1.0, 1.0):
        parts.append(ch.build_loft_tube(f"DraftCStrap_{sgn}", leather, [
            (sgn * 0.114, 0.020, 0.082),
            (sgn * 0.114, -0.030, 0.112),
            (sgn * 0.114, -0.072, 0.088),
            (sgn * 0.114, -0.096, 0.058),
        ], [0.015, 0.015, 0.015, 0.012], n_seg=8, aspect_y=0.45))
        parts.append(gcw.add_prim("sphere", f"DraftStrapStud_{sgn}", brass, loc=(sgn * 0.114, 0.024, 0.082), radius=0.016, segments=10, ring_count=6))
    # Twin crisp origami paper planes poised dynamically off left and right shoulders (Y_bl >= 0.06 clear of braids!)
    for sgn in (-1.0, 1.0):
        px = sgn * 0.23
        pz = 0.21
        parts.append(gcw.add_prim("cone", f"OrigamiPlaneWing_{sgn}", paper, loc=(px, 0.155, pz), rot_deg=(-22, sgn * 18, 0), radius1=0.128, radius2=0.011, depth=0.26, vertices=4))
        parts.append(gcw.add_prim("cube", f"OrigamiPlaneKeel_{sgn}", wing_trim, loc=(px, 0.145, pz), rot_deg=(-22, sgn * 18, 0), scale=(0.016, 0.068, 0.21)))
    gcw.export_static_glb(parts, "acc_back_paper_plane_pack.glb", "PaperPlanePack_AO", 512, 0.26, join_all=True)


def build_marnie_ribbon_hat():
    """4. acc_head_marnie_ribbon_hat.glb — 27th Hero Headgear: Woven golden straw summer sunhat w/ trailing sky-blue satin ribbon & white marsh daisies (marniehat_*)."""
    gcw.clear_scene()
    straw = gcw.gmat("marniehat_Straw", (0.94, 0.80, 0.46), roughness=0.62)
    straw_dk = gcw.gmat("marniehat_StrawWeave", (0.82, 0.66, 0.34), roughness=0.66)
    sky_rib = gcw.gmat("marniehat_SkyRibbon", (0.34, 0.74, 0.96), roughness=0.38)
    petal = gcw.gmat("marniehat_DaisyWhite", (0.99, 0.98, 0.95), roughness=0.36)
    daisy_core = gcw.gmat("marniehat_DaisyGold", (1.0, 0.82, 0.24), roughness=0.28, emission_srgb=(1.0, 0.80, 0.20), emission_strength=1.2)

    parts = [
        # Soft floppy summer straw sunhat brim + rounded crown seated cleanly onto chibi head!
        gcw.add_prim("cyl", "MarnieHatBrim", straw, loc=(0.0, 0.0, 0.050), radius=0.302, depth=0.024, vertices=30),
        gcw.add_prim("torus", "MarnieHatBrimEdge", straw_dk, loc=(0.0, 0.0, 0.050), major_radius=0.299, minor_radius=0.013, major_segments=30, minor_segments=8),
        gcw.add_prim("cyl", "MarnieHatCrown", straw, loc=(0.0, 0.0, 0.125), radius=0.165, depth=0.140, vertices=26),
        gcw.add_prim("sphere", "MarnieHatTop", straw, loc=(0.0, 0.0, 0.194), scale=(0.164, 0.164, 0.046), segments=20, ring_count=8),
        # Trailing sky-blue silk hatband & twin flowing ribbons down the back-left (clear of side bangs!)
        gcw.add_prim("cyl", "MarnieHatRibbon", sky_rib, loc=(0.0, 0.0, 0.086), radius=0.172, depth=0.050, vertices=26),
        gcw.add_prim("sphere", "MarnieHatBowL", sky_rib, loc=(-0.156, -0.066, 0.090), rot_deg=(0, 0, -24), scale=(0.046, 0.030, 0.034), segments=12, ring_count=8),
        gcw.add_prim("sphere", "MarnieHatBowR", sky_rib, loc=(-0.116, -0.124, 0.090), rot_deg=(0, 0, 24), scale=(0.046, 0.030, 0.034), segments=12, ring_count=8),
        gcw.add_prim("cube", "MarnieHatTail1", sky_rib, loc=(-0.135, 0.215, 0.008), rot_deg=(28, 12, -16), scale=(0.036, 0.155, 0.013)),
        # Cute marsh daisy cluster pinned above left brow!
        gcw.add_prim("sphere", "MarnieDaisyCenter", daisy_core, loc=(-0.138, -0.098, 0.110), radius=0.023, segments=10, ring_count=6),
    ]
    for di in range(5):
        ang = (di / 5.0) * math.tau
        dx = -0.138 + math.cos(ang) * 0.033
        dy = -0.098 + math.sin(ang) * 0.033
        parts.append(gcw.add_prim("sphere", f"MarnieDaisyPetal_{di}", petal, loc=(dx, dy, 0.108), scale=(0.019, 0.019, 0.011), segments=8, ring_count=6))
    gcw.export_static_glb(parts, "acc_head_marnie_ribbon_hat.glb", "MarnieRibbonHat_AO", 512, 0.24, join_all=True)


def build_chicken_origami_crane():
    """5. chicken_hat_origami_crane.glb — 45th Chicken Hat: Folded pastel-ivory & sky-blue origami paper crane w/ golden star charm perched cleanly at cz=0.990!"""
    gcw.clear_scene()
    paper = gcw.gmat("ChCrane_PaperWhite", (0.99, 0.97, 0.92), roughness=0.38)
    sky = gcw.gmat("ChCrane_SkyFold", (0.38, 0.78, 0.98), roughness=0.36)
    gold = gcw.gmat("ChCrane_StarGold", (1.0, 0.84, 0.28), roughness=0.20, metallic=0.82, emission_srgb=(1.0, 0.82, 0.26), emission_strength=1.5)
    cz = 0.990

    parts = [
        # Circular folded sky-blue origami base collar resting cleanly on chicken crown
        gcw.add_prim("torus", "CranePad", sky, loc=(0.0, 0.0, cz + 0.075), major_radius=0.220, minor_radius=0.044, major_segments=24, minor_segments=8),
        # Faceted origami crane pyramid body + gracefully swept twin folded paper wings!
        gcw.add_prim("cone", "CraneBody", paper, loc=(0.0, 0.0, cz + 0.195), rot_deg=(0, 0, 45), radius1=0.145, radius2=0.035, depth=0.18, vertices=4),
        gcw.add_prim("cube", "CraneWingL", paper, loc=(-0.185, 0.02, cz + 0.255), rot_deg=(0, -28, 0), scale=(0.24, 0.18, 0.022)),
        gcw.add_prim("cube", "CraneWingR", sky, loc=(0.185, 0.02, cz + 0.255), rot_deg=(0, 28, 0), scale=(0.24, 0.18, 0.022)),
        # Slanted folded crane neck + head facing forward (-Y) & upright folded tail behind (+Y)
        gcw.add_prim("cone", "CraneNeck", paper, loc=(0.0, -0.145, cz + 0.275), rot_deg=(-36, 0, 0), radius1=0.044, radius2=0.024, depth=0.21, vertices=4),
        gcw.add_prim("cone", "CraneBeak", sky, loc=(0.0, -0.238, cz + 0.335), rot_deg=(-112, 0, 0), radius1=0.026, radius2=0.004, depth=0.095, vertices=4),
        gcw.add_prim("cone", "CraneTail", sky, loc=(0.0, 0.155, cz + 0.270), rot_deg=(38, 0, 0), radius1=0.046, radius2=0.010, depth=0.20, vertices=4),
        # Tiny glowing golden origami star gem above wings
        gcw.add_prim("sphere", "CraneStar", gold, loc=(0.0, -0.02, cz + 0.305), radius=0.038, segments=12, ring_count=8),
    ]
    gcw.export_static_glb(parts, "chicken_hat_origami_crane.glb", "ChickenHatOrigamiCrane_AO", 512, 0.24, join_all=True)


def build_chicken_blue_rowboat():
    """6. chicken_hat_blue_rowboat.glb — 46th Chicken Hat: Miniature sky-blue painted wooden marsh rowboat w/ twin cedar oars & warm glowing lantern at cz=0.990!"""
    gcw.clear_scene()
    boat_blue = gcw.gmat("ChBoat_SkyHull", (0.30, 0.72, 0.94), roughness=0.44)
    wood_rim = gcw.gmat("ChBoat_CedarRim", (0.72, 0.46, 0.24), roughness=0.56)
    aqua_wave = gcw.gmat("ChBoat_WaveBase", (0.48, 0.92, 0.96), roughness=0.34)
    lantern = gcw.gmat("ChBoat_BowLantern", (1.0, 0.88, 0.38), roughness=0.14, emission_srgb=(1.0, 0.84, 0.28), emission_strength=2.6)
    cz = 0.990

    parts = [
        # Gentle rippling aqua marsh water cushion resting cleanly on chicken crown
        gcw.add_prim("cyl", "BoatWavePad", aqua_wave, loc=(0.0, 0.0, cz + 0.072), scale=(1.0, 1.18, 1.0), radius=0.235, depth=0.042, vertices=24),
        # Painted sky-blue rowboat hull + cedar gunwale trim + center bench seat
        gcw.add_prim("sphere", "BoatHullBody", boat_blue, loc=(0.0, 0.0, cz + 0.148), scale=(0.185, 0.310, 0.095), segments=20, ring_count=10),
        gcw.add_prim("torus", "BoatGunwaleRim", wood_rim, loc=(0.0, 0.0, cz + 0.188), scale=(0.64, 1.04, 0.80), major_radius=0.275, minor_radius=0.026, major_segments=26, minor_segments=8),
        gcw.add_prim("cube", "BoatBench", wood_rim, loc=(0.0, 0.02, cz + 0.195), scale=(0.24, 0.085, 0.026)),
        # Glowing brass bow lantern perched at the front prow (-Y)
        gcw.add_prim("cyl", "BoatLanternPost", wood_rim, loc=(0.0, -0.255, cz + 0.245), radius=0.015, depth=0.11, vertices=8),
        gcw.add_prim("sphere", "BoatLanternGlow", lantern, loc=(0.0, -0.255, cz + 0.305), radius=0.042, segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        # Compute collinear handle -> water-dip paddle vector so shaft & blade stay seamlessly fused
        p_in = Vector((sgn * 0.105, -0.015, cz + 0.232))
        p_out = Vector((sgn * 0.305, 0.055, cz + 0.118))
        u = (p_out - p_in).normalized()
        p_mid = (p_in + p_out) * 0.5
        rot_deg = tuple(math.degrees(a) for a in u.to_track_quat('Z', 'Y').to_euler('XYZ'))
        parts.append(gcw.add_prim("cyl", f"BoatOarShaft_{sgn}", wood_rim, loc=tuple(p_mid), rot_deg=rot_deg, radius=0.013, depth=(p_out - p_in).length + 0.035, vertices=10))
        parts.append(gcw.add_prim("cube", f"BoatOarBlade_{sgn}", wood_rim, loc=tuple(p_out + u * 0.042), rot_deg=rot_deg, scale=(0.018, 0.068, 0.102)))
        parts.append(gcw.add_prim("torus", f"BoatOarLock_{sgn}", boat_blue, loc=(sgn * 0.165, 0.015, cz + 0.198), major_radius=0.022, minor_radius=0.008, major_segments=12, minor_segments=6))
    gcw.export_static_glb(parts, "chicken_hat_blue_rowboat.glb", "ChickenHatBlueRowboat_AO", 512, 0.24, join_all=True)


def build_marsh_house_mansion():
    """7. ghibli_marsh_house_mansion.glb — When Marnie Was There Tidal Marsh-House Manor w/ timber pier stilts, cream clapboard walls, slate-blue bmesh gable roof, glowing upstairs MarshBlueWindow & moored rowboat!"""
    gcw.clear_scene()
    stilt_wood = gcw.gmat("Marsh_DarkTimber", (0.36, 0.23, 0.15), roughness=0.68)
    deck_oak = gcw.gmat("Marsh_VerandaOak", (0.64, 0.44, 0.26), roughness=0.62)
    wall_cream = gcw.gmat("Marsh_Clapboard", (0.97, 0.94, 0.86), roughness=0.64)
    slate_roof = gcw.gmat("Marsh_SlateBlue", (0.28, 0.44, 0.60), roughness=0.52)
    brick = gcw.gmat("Marsh_ChimneyBrick", (0.66, 0.34, 0.24), roughness=0.72)
    gold = gcw.gmat("Marsh_BrassGlow", (0.98, 0.80, 0.30), roughness=0.24, metallic=0.82)
    warm_win = gcw.gmat("Marsh_WarmWindow", (1.0, 0.88, 0.48), roughness=0.16, emission_srgb=(1.0, 0.82, 0.36), emission_strength=2.4)
    blue_win = gcw.gmat("Marsh_BlueWindowGlow", (0.48, 0.92, 1.0), roughness=0.14, emission_srgb=(0.44, 0.88, 1.0), emission_strength=3.2)
    rowboat = gcw.gmat("Marsh_RowboatBlue", (0.32, 0.74, 0.94), roughness=0.44)

    parts = [
        # Solid mossy stone & timber tidal pier deck (supports low-tide & shallow cove grounding!)
        gcw.add_prim("cube", "MarshPierDeck", deck_oak, loc=(0.0, 0.0, 0.55), scale=(6.80, 5.80, 0.42)),
        gcw.add_prim("cube", "MarshEntryWalkway", deck_oak, loc=(0.0, -3.55, 0.48), scale=(2.30, 1.85, 0.32)),
        # Ground floor clapboard manor + warm wraparound veranda roof & columns
        gcw.add_prim("cube", "MarshLowerHall", wall_cream, loc=(0.0, 0.15, 1.95), scale=(5.20, 4.10, 2.40)),
        gcw.add_prim("cube", "MarshVerandaAwning", slate_roof, loc=(0.0, -2.25, 2.82), rot_deg=(-18, 0, 0), scale=(5.80, 1.55, 0.20)),
        # Second story gable floor + exact closed bmesh gable prism under slate-blue pitched roof!
        gcw.add_prim("cube", "MarshUpperStory", wall_cream, loc=(0.0, 0.20, 4.05), scale=(4.95, 3.85, 1.95)),
        _make_gable_prism("MarshGablePrism", wall_cream, half_w=2.46, y0=-1.72, y1=2.12, z_base=5.00, z_peak=6.65),
        gcw.add_prim("cube", "MarshRoofL", slate_roof, loc=(-1.52, 0.20, 5.82), rot_deg=(0, -34, 0), scale=(3.60, 4.75, 0.24)),
        gcw.add_prim("cube", "MarshRoofR", slate_roof, loc=(1.52, 0.20, 5.82), rot_deg=(0, 34, 0), scale=(3.60, 4.75, 0.24)),
        gcw.add_prim("cube", "MarshRoofRidge", gold, loc=(0.0, 0.20, 6.76), scale=(0.30, 4.92, 0.24)),
        # Charming red-brick manor chimney
        gcw.add_prim("cube", "MarshChimney", brick, loc=(1.75, 1.10, 6.45), scale=(0.72, 0.72, 1.90)),
        # Double arched front oak door + warm glowing parlor bay windows
        gcw.add_prim("cube", "MarshFrontDoor", stilt_wood, loc=(0.0, -1.94, 1.65), scale=(1.28, 0.18, 1.92)),
        gcw.add_prim("cube", "MarshDoorGlow", warm_win, loc=(0.0, -2.04, 1.95), scale=(0.76, 0.08, 0.85)),
        gcw.add_prim("cube", "MarshWinL", warm_win, loc=(-1.65, -1.94, 1.85), scale=(1.15, 0.16, 1.15)),
        gcw.add_prim("cube", "MarshWinR", warm_win, loc=(1.65, -1.94, 1.85), scale=(1.15, 0.16, 1.15)),
        # Iconic upstairs Marnie Glowing BLUE Window centered in gable + balcony railing!
        gcw.add_prim("cube", "MarshBlueWinFrame", stilt_wood, loc=(0.0, -1.78, 4.35), scale=(1.58, 0.20, 1.65)),
        gcw.add_prim("cube", "MarshBlueWindow", blue_win, loc=(0.0, -1.89, 4.35), scale=(1.22, 0.14, 1.32)),
        gcw.add_prim("cube", "MarshUpperBalcony", deck_oak, loc=(0.0, -2.18, 3.38), scale=(2.35, 0.75, 0.20)),
        # Moored sky-blue marsh rowboat resting beside the front-right pier!
        gcw.add_prim("sphere", "MarshBoatHull", rowboat, loc=(3.85, -2.30, 0.22), rot_deg=(0, 0, -24), scale=(0.75, 1.75, 0.42), segments=18, ring_count=10),
        gcw.add_prim("torus", "MarshBoatRim", deck_oak, loc=(3.85, -2.30, 0.36), rot_deg=(0, 0, -24), scale=(0.56, 1.18, 0.85), major_radius=1.22, minor_radius=0.075, major_segments=24, minor_segments=8),
        gcw.add_prim("sphere", "MarshBoatLantern", warm_win, loc=(3.20, -3.55, 0.62), radius=0.16, segments=10, ring_count=6),
    ]
    # Vertical timber pier pilings extending deep below z=0 (-1.8m) + veranda posts!
    for px in (-2.75, -0.92, 0.92, 2.75):
        for py in (-2.45, 2.45):
            parts.append(gcw.add_prim("cyl", f"MarshPiling_{px}_{py}", stilt_wood, loc=(px, py, -0.65), radius=0.22, depth=2.35, vertices=10))
        parts.append(gcw.add_prim("cyl", f"MarshPorchPost_{px}", wall_cream, loc=(px, -2.55, 1.65), radius=0.14, depth=2.05, vertices=10))
    gcw.export_static_glb(parts, "ghibli_marsh_house_mansion.glb", "GhibliMarshHouseMansion_AO", 1024, 0.65, join_all=True)


def build_paper_plane_observatory():
    """8. ghibli_paper_plane_observatory.glb — The Wind Rises Paper-Plane Wind Observatory w/ circular terrace, copper dome gazebo, giant ivory paper-plane launch rail & spinning WindVaneSpinner!"""
    gcw.clear_scene()
    stone = gcw.gmat("PlaneObs_Stone", (0.92, 0.89, 0.80), roughness=0.72)
    cedar = gcw.gmat("PlaneObs_CedarWood", (0.44, 0.27, 0.16), roughness=0.60)
    copper = gcw.gmat("PlaneObs_VerdigrisCopper", (0.24, 0.58, 0.56), roughness=0.44, metallic=0.35)
    brass = gcw.gmat("PlaneObs_Brass", (0.98, 0.80, 0.28), roughness=0.20, metallic=0.86)
    paper_glow = gcw.gmat("PlaneObs_PlaneIvory", (0.99, 0.97, 0.90), roughness=0.28, emission_srgb=(0.76, 0.92, 1.0), emission_strength=1.1)
    lamp_glow = gcw.gmat("PlaneObs_LampGlow", (1.0, 0.88, 0.44), roughness=0.14, emission_srgb=(1.0, 0.84, 0.34), emission_strength=2.8)

    body_parts = [
        # Circular hilltop stone observation terrace + timber rim
        gcw.add_prim("cyl", "ObsTerraceLow", stone, loc=(0.0, 0.0, 0.35), radius=3.85, depth=0.72, vertices=24),
        gcw.add_prim("cyl", "ObsTerraceTop", stone, loc=(0.0, 0.0, 0.82), radius=3.10, depth=0.36, vertices=24),
        gcw.add_prim("torus", "ObsDeckRim", cedar, loc=(0.0, 0.0, 1.00), major_radius=3.02, minor_radius=0.12, major_segments=24, minor_segments=8),
        # Central wooden drafting table + glowing aviation blueprint table top
        gcw.add_prim("cyl", "ObsDraftPedestal", cedar, loc=(0.0, 0.35, 1.45), radius=0.46, depth=0.95, vertices=12),
        gcw.add_prim("cyl", "ObsDraftTable", stone, loc=(0.0, 0.35, 1.98), radius=1.05, depth=0.18, vertices=16),
        gcw.add_prim("cube", "ObsBlueprintPad", lamp_glow, loc=(0.0, 0.35, 2.09), scale=(1.15, 0.82, 0.06)),
        # Verdigris copper dome roof supported by 4 warm cedar gazebo pillars
        gcw.add_prim("cyl", "ObsRoofCollar", cedar, loc=(0.0, 0.20, 4.45), radius=2.35, depth=0.35, vertices=16),
        gcw.add_prim("sphere", "ObsCopperDome", copper, loc=(0.0, 0.20, 4.75), scale=(2.42, 2.42, 1.68), segments=24, ring_count=12),
        gcw.add_prim("cyl", "ObsSpireMast", brass, loc=(0.0, 0.20, 6.55), radius=0.14, depth=1.35, vertices=12),
        # Poised giant origami Paper-Plane model & glowing launch rail aiming proudly toward -Y (Godot +Z)!
        gcw.add_prim("cube", "ObsLaunchRail", brass, loc=(0.0, -1.85, 2.15), rot_deg=(-20, 0, 0), scale=(0.24, 3.20, 0.14)),
        gcw.add_prim("cyl", "ObsRailPost", cedar, loc=(0.0, -2.45, 1.35), radius=0.16, depth=1.35, vertices=10),
        gcw.add_prim("cone", "ObsGiantPaperPlane", paper_glow, loc=(0.0, -2.15, 2.55), rot_deg=(-20, 0, 0), radius1=1.18, radius2=0.04, depth=2.65, vertices=4),
        gcw.add_prim("cube", "ObsPlaneKeel", copper, loc=(0.0, -2.15, 2.40), rot_deg=(-20, 0, 0), scale=(0.09, 2.15, 0.38)),
    ]
    for ci in range(4):
        ang = (ci / 4.0) * math.tau + math.pi / 4.0
        px = math.cos(ang) * 2.05
        py = 0.20 + math.sin(ang) * 2.05
        body_parts.append(gcw.add_prim("cyl", f"ObsPillar_{ci}", cedar, loc=(px, py, 2.75), radius=0.19, depth=3.55, vertices=12))
        body_parts.append(gcw.add_prim("sphere", f"ObsLantern_{ci}", lamp_glow, loc=(px * 1.12, py * 1.12 - 0.05, 3.85), radius=0.18, segments=10, ring_count=6))

    # Separate pivoted WindVaneSpinner atop the copper dome spire (turns around Z in Blender -> Y in Godot!)
    vane_z = 7.15
    vane_parts = [
        gcw.add_prim("sphere", "WindVaneHub", brass, loc=(0.0, 0.20, vane_z), radius=0.22, segments=12, ring_count=8),
        gcw.add_prim("cube", "WindVaneBarA", brass, loc=(0.0, 0.20, vane_z), scale=(2.35, 0.10, 0.10)),
        gcw.add_prim("cube", "WindVaneBarB", brass, loc=(0.0, 0.20, vane_z), scale=(0.10, 2.35, 0.10)),
        gcw.add_prim("sphere", "WindCup1", lamp_glow, loc=(1.18, 0.20, vane_z), radius=0.22, segments=10, ring_count=6),
        gcw.add_prim("sphere", "WindCup2", lamp_glow, loc=(-1.18, 0.20, vane_z), radius=0.22, segments=10, ring_count=6),
        gcw.add_prim("sphere", "WindCup3", lamp_glow, loc=(0.0, 1.38, vane_z), radius=0.22, segments=10, ring_count=6),
        gcw.add_prim("sphere", "WindCup4", lamp_glow, loc=(0.0, -0.98, vane_z), radius=0.22, segments=10, ring_count=6),
    ]
    body_obj = gcw.join_parts(body_parts, "PaperPlaneObservatoryBody", pivot=(0.0, 0.0, 0.0))
    vane_obj = gcw.join_parts(vane_parts, "WindVaneSpinner", pivot=(0.0, 0.20, vane_z))
    gcw.export_static_glb([body_obj, vane_obj], "ghibli_paper_plane_observatory.glb", "GhibliPaperObservatory_AO", 1024, 0.65, join_all=False)


def main():
    if "--outfits-only" in sys.argv:
        build_marnie_marsh_dress_female()
        build_jiro_sky_designer_male()
        print("[ROUND47] Re-exported Round 47 hero outfits cleanly!")
        return
    if "--acc-only" in sys.argv:
        build_paper_plane_pack()
        build_marnie_ribbon_hat()
        print("[ROUND47] Re-exported Round 47 hero accessories cleanly!")
        return
    if "--rowboat-fix" in sys.argv:
        build_chicken_blue_rowboat()
        print("[ROUND47] PASS 2 CHICKEN ROWBOAT RE-EXPORTED CLEANLY!")
        return
    if "--props-only" in sys.argv:
        build_marsh_house_mansion()
        build_paper_plane_observatory()
        print("[ROUND47] PASS 2 LANDMARKS RE-EXPORTED CLEANLY!")
        return
    build_marnie_marsh_dress_female()
    build_jiro_sky_designer_male()
    build_paper_plane_pack()
    build_marnie_ribbon_hat()
    build_chicken_origami_crane()
    build_chicken_blue_rowboat()
    build_marsh_house_mansion()
    build_paper_plane_observatory()
    print("[ROUND47] ALL 8 STUDIO GHIBLI MARNIE MARSH-HOUSE & JIRO PAPER-PLANE ASSETS EXPORTED CLEANLY!")


if __name__ == "__main__":
    main()
