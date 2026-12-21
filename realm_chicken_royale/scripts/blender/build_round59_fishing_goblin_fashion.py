# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Round 59 Studio Ghibli Fishing Piers, Soot-Sprite Gold Carrier & Ponyo/Haku Fashion Builder
(Blender 5.3 OptiX)

Builds & exports ALL 8 NEW Studio Ghibli GLBs (NEVER touching any existing GLB or GD file):
  1. assets/models/custom/ghibli_fishing_pier_dock.glb     — Ghibli Cozy Fishing Pier (~3.8W x 2.8H x 5.2L, +Z water, deck y=0.32m, pilings y=-2.6m)
  2. assets/models/custom/ghibli_fishing_rod_bobber.glb    — Bamboo Ghibli Fishing Rod & Bobber (~1.65m +Z from grip (0,0,0))
  3. assets/models/custom/ghibli_gold_soot_goblin.glb      — Scurrying Soot-Sprite Gold Carrier (~1.35m tall, y=0.0, +Z)
  4. assets/models/custom/ghibli_ponyo_koi_fish.glb        — Luminous Ponyo Spirit Koi Fish (~0.90m long, centered at origin)
  5. assets/models/heroes_female/PonyoSailorDress.glb      — 25th Female Outfit (21 HeroRig anims, Hero_* mats)
  6. assets/models/heroes_male/HakuShrineKimono.glb        — 24th Male Outfit (21 HeroRig anims, Hero_* mats)
  7. assets/models/custom/chicken_outfit_koi_kigurumi.glb  — 14th Plush Chicken Costume (ChKoi_* mats, 0 comb poke-through)
  8. assets/models/custom/acc_head_ponyo_bubble_crown.glb  — 32nd Hero Headgear (BubbleCrown_* untinted mats, flush default socket)

Mandatory Silent Execution (ZERO GUI window!):
  blender.exe -b --factory-startup --python scripts/blender/build_round59_fishing_goblin_fashion.py

Optional flags:
  --only-world | --only-heroes | --only-acc | --only-chickens
  --preview-only | --no-preview | --audit-only

All preview renders are written strictly to %TEMP%/r59_previews/.
"""

import json
import math
import os
import random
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

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "r59_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

HEAD_Z = 1.385


# ===========================================================================
# Shared Material, Geometry & Export Helpers
# ===========================================================================
def _set_mat_emissive(mat, srgb, strength):
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Color" in bsdf.inputs:
        er, eg, eb = ch.srgb_to_lin(srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength


def _make_translucent_mat(
    name,
    base_srgb,
    alpha=0.58,
    roughness=0.14,
    coat=0.50,
    emission_srgb=None,
    emission_strength=0.0,
):
    """Create a glTF BLEND translucent material with baseColorTex=0 (survives Cycles & Godot Forward+)."""
    mat = gcw.gmat(
        name,
        base_srgb,
        roughness=roughness,
        metallic=0.0,
        spec=0.48,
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


def _apply_mods(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass


def _add_bevel_box(name, mat, x0, x1, y0, y1, z0, z1, bevel_w=0.014, rot_deg=(0, 0, 0)):
    """Axis-aligned (or rotated) beveled timber plank/beam spanning exact Blender [x0..x1, y0..y1, z0..z1]."""
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    sx, sy, sz = max(0.008, abs(x1 - x0)), max(0.008, abs(y1 - y0)), max(0.008, abs(z1 - z0))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz), rotation=tuple(math.radians(a) for a in rot_deg))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bw = min(bevel_w, sx * 0.16, sy * 0.16, sz * 0.16)
    if bw > 0.002:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bw
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(35.0)
        _apply_mods(obj)
    es = obj.modifiers.new("EdgeSplit", "EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(40.0)
    _apply_mods(obj)
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_strut(name, mat, p0, p1, radius=0.04, vertices=12):
    """Cylinder connecting exact 3D endpoints p0 -> p1."""
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v0 + v1) * 0.5
    q = diff.normalized().to_track_quat("Z", "Y")
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = q.to_euler()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_organic_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.14, subdivisions=2, flatten_bot=0.72):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0.0:
            v.co.z *= flatten_bot
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def _add_konpeito_star(parts, prefix, mat, loc, radius=0.055, rot_deg=(0, 0, 0)):
    """Sculpt an adorable iconic Studio Ghibli spiky sugar Konpeito star-candy!"""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    parts.append(gcw.add_prim("sphere", f"{prefix}_Core", mat, loc=ctr, radius=radius * 0.72, segments=12, ring_count=8))
    # 12 radial knobby sugar bumps (6 cardinal + 6 diagonal) for genuine Konpeito silhouette!
    dirs = [
        (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
        (0.7, 0.7, 0.4), (-0.7, 0.7, -0.4), (0.7, -0.7, -0.4), (-0.7, -0.7, 0.4),
    ]
    for di, d in enumerate(dirs):
        dv = (rmat @ Vector(d).normalized()) * (radius * 0.74)
        parts.append(gcw.add_prim(
            "sphere", f"{prefix}_Nub_{di}", mat,
            loc=ctr + dv, radius=radius * 0.40, segments=8, ring_count=6,
        ))


def _add_ribbon_fin(name, mat, spine_pts, width_vecs, thickness=0.012, n_v=5):
    """Build a gracefully curved translucent ribbon fin sheet from spine + edge sweep vectors, solidified."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_u = len(spine_pts)
    grid = []
    for iu in range(n_u):
        p0 = Vector(spine_pts[iu])
        wv = Vector(width_vecs[iu])
        row = []
        for iv in range(n_v + 1):
            v = iv / float(n_v)
            # Graceful gentle flutter ripple near outer trailing edge
            wave = math.sin(iu * 1.15 + v * 2.1) * 0.010 * (v * v)
            p = p0 + wv * v + Vector((wave, 0.0, 0.0))
            row.append(bm.verts.new(p))
        grid.append(row)
    for iu in range(n_u - 1):
        for iv in range(n_v):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    if thickness > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
        _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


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
    print(f"[ROUND59] Exported {out_folder}/{out_file} ({os.path.getsize(out_path)} bytes)")
    return out_path


# ===========================================================================
# 1. assets/models/custom/ghibli_fishing_pier_dock.glb
#    Ghibli Cozy Fishing Pier (~3.8W x 2.8H x 5.2L, facing +Z out over water)
#    Coordinate mapping: X_gd = +X_bl, Y_gd = +Z_bl, Z_gd = -Y_bl
#    Deck flat at y_gd=0.32m (Z_bl=0.32m), pilings down to y_gd=-2.60m (Z_bl=-2.60m)
# ===========================================================================
def build_ghibli_fishing_pier_dock():
    gcw.clear_scene()
    cedar_a = gcw.gmat("Pier_CedarWarm", (0.56, 0.36, 0.21), roughness=0.72)
    cedar_b = gcw.gmat("Pier_CedarDrift", (0.48, 0.32, 0.20), roughness=0.76)
    cedar_dk = gcw.gmat("Pier_CedarDark", (0.34, 0.22, 0.14), roughness=0.78)
    wet_wood = gcw.gmat("Pier_WetTimber", (0.20, 0.14, 0.10), roughness=0.58)
    moss = gcw.gmat("Pier_MossGreen", (0.28, 0.56, 0.24), roughness=0.82)
    moss_lt = gcw.gmat("Pier_MossSoft", (0.42, 0.68, 0.28), roughness=0.80)
    rope = gcw.gmat("Pier_HempRope", (0.76, 0.63, 0.41), roughness=0.84)
    bamboo = gcw.gmat("Pier_BambooHoney", (0.80, 0.62, 0.28), roughness=0.46, coat=0.14)
    bamboo_dk = gcw.gmat("Pier_BambooNode", (0.52, 0.38, 0.18), roughness=0.56)
    wicker = gcw.gmat("Pier_WickerReed", (0.74, 0.52, 0.27), roughness=0.74)
    wicker_dk = gcw.gmat("Pier_WickerBand", (0.54, 0.35, 0.18), roughness=0.76)
    iron = gcw.gmat("Pier_WroughtIron", (0.18, 0.19, 0.22), roughness=0.48, metallic=0.62)
    brass = gcw.gmat("Pier_WarmBrass", (0.90, 0.70, 0.24), roughness=0.28, metallic=0.70)
    lantern_red = gcw.gmat(
        "Pier_LanternRedPaper", (0.92, 0.11, 0.07), roughness=0.40,
        emission_srgb=(0.98, 0.18, 0.06), emission_strength=1.85,
    )
    lantern_core = gcw.gmat(
        "Pier_LanternWarmGlow", (1.0, 0.62, 0.16), roughness=0.28,
        emission_srgb=(1.0, 0.56, 0.14), emission_strength=2.35,
    )
    red_bob = gcw.gmat("Pier_BobberRed", (0.94, 0.14, 0.12), roughness=0.28, coat=0.28)
    cream_bob = gcw.gmat("Pier_BobberCream", (0.98, 0.94, 0.84), roughness=0.34, coat=0.20)
    fish_coral = gcw.gmat("Pier_BasketFishCoral", (0.98, 0.28, 0.12), roughness=0.32, coat=0.28)
    fish_silver = gcw.gmat("Pier_BasketFishSilver", (0.80, 0.88, 0.92), roughness=0.30, metallic=0.30, coat=0.25)
    jug_aqua = gcw.gmat("Pier_CeramicAqua", (0.28, 0.66, 0.68), roughness=0.28, coat=0.38)

    parts = []
    rng = random.Random(5901)

    # 1. 8 Deep Weathered Cedar Pilings extending down to Z_bl=-2.60m (Godot y=-2.60m)
    #    4 pairs at Y_bl = [+2.02, +0.62, -0.82, -2.26] (Godot Z = [-2.02, -0.62, +0.82, +2.26])
    piling_y = [2.02, 0.62, -0.82, -2.26]
    post_tops = {
        (-1, 0): 1.24, (1, 0): 1.24,  # Shore entrance posts
        (-1, 1): 1.16, (1, 1): 1.16,  # Mid-shore posts
        (-1, 2): 1.12, (1, 2): 1.12,  # Mid-water posts
        (-1, 3): 1.16, (1, 3): 1.32,  # Water-tip mooring posts (+right lantern base!)
    }

    for yi, py in enumerate(piling_y):
        for sgn, stag in [(-1, "L"), (1, "R")]:
            px = sgn * 1.54
            z_top = post_tops[(sgn, yi)]
            # Lower submerged wet piling shaft (Z_bl = -2.60 .. -0.05)
            parts.append(gcw.add_prim(
                "cone", f"PierPilingSub_{stag}_{yi}", wet_wood,
                loc=(px, py, -1.325), radius1=0.152, radius2=0.138, depth=2.55, vertices=14,
            ))
            # Upper weathered cedar post (Z_bl = -0.08 .. z_top)
            up_h = z_top - (-0.08)
            parts.append(gcw.add_prim(
                "cone", f"PierPostUp_{stag}_{yi}", cedar_dk if yi % 2 == 0 else cedar_b,
                loc=(px, py, -0.08 + up_h * 0.5), radius1=0.140, radius2=0.124, depth=up_h, vertices=14,
            ))
            # Iron post collar band & chamfered wooden cap (skip cap on right-front lantern post)
            if not (sgn == 1 and yi == 3):
                parts.append(gcw.add_prim(
                    "cyl", f"PierPostCap_{stag}_{yi}", cedar_a,
                    loc=(px, py, z_top + 0.024), radius=0.138, depth=0.048, vertices=14,
                ))
                parts.append(gcw.add_prim(
                    "torus", f"PierPostBand_{stag}_{yi}", iron,
                    loc=(px, py, z_top - 0.065), major_radius=0.130, minor_radius=0.012, major_segments=18, minor_segments=6,
                ))
            # Coiled hemp mooring rope around front & shore bollards
            if yi in (0, 3):
                for ri in range(3):
                    parts.append(gcw.add_prim(
                        "torus", f"PierPostRope_{stag}_{yi}_{ri}", rope,
                        loc=(px, py, 0.72 + ri * 0.044), major_radius=0.146, minor_radius=0.024, major_segments=20, minor_segments=8,
                    ))
            # Organic lush Ghibli moss tufts clinging to waterline & deck collar of pilings!
            for mi in range(3):
                ma = rng.uniform(0, math.tau)
                mz = rng.uniform(-0.22, 0.14) if mi < 2 else (z_top + 0.048 if not (sgn == 1 and yi == 3) else 0.36)
                mr = 0.145 if mi < 2 else 0.06
                parts.append(_add_organic_puff(
                    f"PierMoss_{stag}_{yi}_{mi}", moss if mi % 2 == 0 else moss_lt,
                    loc=(px + math.cos(ma) * mr, py + math.sin(ma) * mr, mz),
                    scale=(rng.uniform(0.085, 0.135), rng.uniform(0.085, 0.130), rng.uniform(0.055, 0.095)),
                    seed=100 + yi * 17 + mi + (0 if sgn < 0 else 50), wob=0.18,
                ))

        # Transverse under-deck cross-beam + submerged diagonal X-bracing between left & right pilings!
        parts.append(_add_bevel_box(f"PierCrossBeam_{yi}", cedar_dk, -1.72, 1.72, py - 0.085, py + 0.085, 0.08, 0.245, bevel_w=0.012))
        parts.append(_add_strut(f"PierXBraceA_{yi}", wet_wood, (-1.50, py, -1.25), (1.50, py, 0.14), radius=0.055, vertices=10))
        parts.append(_add_strut(f"PierXBraceB_{yi}", wet_wood, (1.50, py, -1.25), (-1.50, py, 0.14), radius=0.055, vertices=10))

    # 3 Heavy Longitudinal Under-Deck Timber Stringers (Y_bl = -2.54 .. +2.15)
    for sx in (-1.30, 0.0, 1.30):
        parts.append(_add_bevel_box(f"PierStringer_{sx:.1f}", cedar_dk, sx - 0.085, sx + 0.085, -2.54, 2.16, 0.12, 0.248, bevel_w=0.012))
    # Longitudinal side braces between pilings underneath
    for sgn, stag in [(-1, "L"), (1, "R")]:
        for yi in range(len(piling_y) - 1):
            parts.append(_add_strut(f"PierSideBrace_{stag}_{yi}", wet_wood, (sgn * 1.54, piling_y[yi], -0.82), (sgn * 1.54, piling_y[yi + 1], -0.05), radius=0.050, vertices=10))

    # 2. Flat Walkable Weathered Cedar Plank Deck (TOP SURFACE STRICTLY FLAT at Z_bl = 0.320m = Godot y=0.32m!)
    #    19 planks spanning Y_bl = +2.12 .. -2.58 (Z_gd = -2.12 .. +2.58), Width X = -1.62 .. +1.62 (3.24m walkable!)
    n_planks = 19
    y_start, y_end = 2.12, -2.58
    plank_pitch = (y_start - y_end) / float(n_planks)
    plank_mats = [cedar_a, cedar_b, cedar_a, cedar_dk]
    for pi in range(n_planks):
        yc = y_start - (pi + 0.5) * plank_pitch
        half_d = plank_pitch * 0.455  # crisp realistic plank spacing
        x_wob_l = rng.uniform(-0.035, 0.025)
        x_wob_r = rng.uniform(-0.025, 0.035)
        pmat = plank_mats[(pi + (pi // 5)) % len(plank_mats)]
        parts.append(_add_bevel_box(
            f"PierPlank_{pi}", pmat,
            -1.62 + x_wob_l, 1.62 + x_wob_r,
            yc - half_d, yc + half_d,
            0.245, 0.320, bevel_w=0.010,
        ))
        # Rustic iron plank nail studs near stringer lines
        for nx in (-1.30, 1.30):
            parts.append(gcw.add_prim("cyl", f"PierNail_{pi}_{nx:.1f}", iron, loc=(nx, yc, 0.322), radius=0.014, depth=0.008, vertices=6))

    # Low weathered side wheel-guard / curb timbers (X = ±1.56, Z_bl = 0.32..0.375) leaving center 2.95m completely flat & open!
    for sgn, stag in [(-1, "L"), (1, "R")]:
        parts.append(_add_bevel_box(f"PierCurb_{stag}", cedar_dk, sgn * 1.50 - 0.075, sgn * 1.50 + 0.075, -2.56, 2.14, 0.320, 0.375, bevel_w=0.010))
    # Front water-edge bumper timber trim flush with deck at Y_bl = -2.58
    parts.append(_add_bevel_box("PierFrontBumper", cedar_dk, -1.64, 1.64, -2.62, -2.54, 0.21, 0.318, bevel_w=0.012))

    # Gentle Shore Entry Approach Ramp (Y_bl = +2.12 .. +2.60, sloping smoothly from Z_bl=0.04 -> 0.32m!)
    for ri in range(3):
        t0 = ri / 3.0
        t1 = (ri + 1) / 3.0
        ry_hi = 2.12 + t0 * 0.48
        ry_lo = 2.12 + t1 * 0.48
        rz_top = 0.312 - (ri + 0.5) * 0.088
        parts.append(_add_bevel_box(
            f"PierShoreStep_{ri}", cedar_b if ri % 2 == 0 else cedar_a,
            -1.52, 1.52, ry_hi, ry_lo - 0.014,
            max(-0.25, rz_top - 0.14), rz_top, bevel_w=0.010,
        ))

    # 3. Sagging Braided Hemp Rope Side Railings (Shore Half Y_bl = +2.02 .. -0.82 so water tip stays wide open!)
    for sgn, stag in [(-1, "L"), (1, "R")]:
        for yi in range(2):  # segments (0->1) and (1->2)
            y0, y1 = piling_y[yi], piling_y[yi + 1]
            pts = []
            for k in range(9):
                t = k / 8.0
                sag = math.sin(t * math.pi) * 0.18
                pts.append((sgn * 1.54, y0 + (y1 - y0) * t, 0.96 - sag))
            parts.append(gcw.build_loft_tube(f"PierRailRope_{stag}_{yi}", rope, pts, [0.028] * len(pts), n_seg=10))

    # 4. Bamboo Fishing-Rod Rack on Left Shore-Side (X=-1.32, Y_bl=+0.95..+1.68, Z_bl=0.32..1.30)
    rx_base = -1.26
    for ryi, ry in enumerate([1.00, 1.64]):
        # Lashed bamboo A-frame uprights
        parts.append(_add_strut(f"PierRackLegF_{ryi}", bamboo, (rx_base + 0.14, ry, 0.32), (rx_base - 0.04, ry, 1.24), radius=0.026, vertices=10))
        parts.append(_add_strut(f"PierRackLegB_{ryi}", bamboo, (rx_base - 0.20, ry, 0.32), (rx_base - 0.04, ry, 1.24), radius=0.026, vertices=10))
        parts.append(gcw.add_prim("torus", f"PierRackTie_{ryi}", rope, loc=(rx_base - 0.04, ry, 1.18), rot_deg=(0, 90, 0), major_radius=0.036, minor_radius=0.012, major_segments=12, minor_segments=6))
    # Horizontal bamboo crossbars
    parts.append(_add_strut("PierRackBarTop", bamboo, (rx_base - 0.04, 0.90, 1.15), (rx_base - 0.04, 1.74, 1.15), radius=0.024, vertices=10))
    parts.append(_add_strut("PierRackBarLow", bamboo, (rx_base + 0.04, 0.94, 0.56), (rx_base + 0.04, 1.70, 0.56), radius=0.022, vertices=10))
    # 3 Honey-Bamboo Fishing Rods leaning neatly in the rack with tiny brass reels & hanging red-cream bobbers!
    for ki, ky in enumerate([1.12, 1.32, 1.52]):
        lean = -0.22 - ki * 0.04
        rod_pts = [
            (rx_base + 0.08, ky, 0.35),
            (rx_base - 0.02, ky, 0.92),
            (rx_base - 0.16, ky, 1.58),
            (rx_base - 0.34 + lean * 0.2, ky - 0.03, 2.08 - ki * 0.08),
        ]
        parts.append(gcw.build_loft_tube(f"PierRackRod_{ki}", bamboo, rod_pts, [0.022, 0.017, 0.013, 0.008], n_seg=8))
        # Tiny brass reel & hanging line + cute red-and-cream bobber!
        parts.append(gcw.add_prim("cyl", f"PierRackReel_{ki}", brass, loc=(rx_base + 0.05, ky, 0.62), rot_deg=(90, 0, 0), radius=0.038, depth=0.032, vertices=12))
        tip = Vector(rod_pts[-1])
        bob_p = tip + Vector((0.0, 0.0, -0.34 - (ki % 2) * 0.08))
        parts.append(_add_strut(f"PierRackLine_{ki}", cream_bob, tip, bob_p, radius=0.0045, vertices=6))
        parts.append(gcw.add_prim("sphere", f"PierRackBobTop_{ki}", red_bob, loc=bob_p + Vector((0, 0, 0.014)), scale=(0.032, 0.032, 0.028), segments=10, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"PierRackBobBot_{ki}", cream_bob, loc=bob_p + Vector((0, 0, -0.012)), scale=(0.031, 0.031, 0.028), segments=10, ring_count=8))

    # 5. Woven Wicker Fish Basket (Creel) & Wooden Bait Bucket on Left-Mid Deck (X=-1.24, Y_bl=-0.30..-0.78)
    bx, by = -1.24, -0.28
    # Plump woven wicker creel body (lathe profile from Z_bl=0.32..0.76)
    creel_rings = []
    creel_prof = [(0.19, 0.325), (0.25, 0.42), (0.265, 0.54), (0.235, 0.66), (0.185, 0.745)]
    for rr, rz in creel_prof:
        creel_rings.append([Vector((bx + math.cos(s * math.tau / 20.0) * rr, by + math.sin(s * math.tau / 20.0) * (rr * 0.88), rz)) for s in range(20)])
    parts.append(gcw.build_loft_rings("PierWickerCreel", wicker, creel_rings, closed_caps=True))
    # Braided horizontal wicker reed bands wrapping the basket
    for wz, wr in [(0.36, 0.215), (0.48, 0.262), (0.60, 0.252), (0.74, 0.190)]:
        parts.append(gcw.add_prim("torus", f"PierWickerBand_{wz:.2f}", wicker_dk, loc=(bx, by, wz), scale=(1.0, 0.88, 1.0), major_radius=wr, minor_radius=0.016, major_segments=22, minor_segments=6))
    # Propped wooden wicker lid resting ajar on the back rim
    parts.append(gcw.add_prim("cyl", "PierCreelLid", wicker_dk, loc=(bx - 0.08, by + 0.04, 0.805), rot_deg=(12, -26, 0), radius=0.195, depth=0.028, vertices=18))
    # Two cute fresh-caught fish tails peeking cheerfully out of the wicker basket!
    for fi, (fx, fy, fz, frot, fmat) in enumerate([
        (bx + 0.075, by - 0.045, 0.82, (16, 26, -18), fish_coral),
        (bx + 0.015, by + 0.065, 0.81, (-18, 18, 22), fish_silver),
    ]):
        parts.append(gcw.add_prim("cone", f"PierBasketFishBody_{fi}", fmat, loc=(fx, fy, fz), rot_deg=frot, radius1=0.068, radius2=0.024, depth=0.175, vertices=12))
        parts.append(gcw.add_prim("cone", f"PierBasketFishTailA_{fi}", fmat, loc=(fx + 0.045, fy - 0.012, fz + 0.105), rot_deg=(frot[0], frot[1] + 28, frot[2]), radius1=0.052, radius2=0.010, depth=0.105, vertices=8))
        parts.append(gcw.add_prim("cone", f"PierBasketFishTailB_{fi}", fmat, loc=(fx - 0.014, fy + 0.024, fz + 0.112), rot_deg=(frot[0], frot[1] - 24, frot[2]), radius1=0.046, radius2=0.010, depth=0.098, vertices=8))

    # Rustic wooden stave bait bucket beside wicker basket
    kx, ky = -1.25, -0.76
    parts.append(gcw.add_prim("cone", "PierBaitBucket", cedar_a, loc=(kx, ky, 0.475), radius1=0.125, radius2=0.158, depth=0.31, vertices=16))
    parts.append(gcw.add_prim("torus", "PierBucketRim1", iron, loc=(kx, ky, 0.39), major_radius=0.136, minor_radius=0.010, major_segments=18, minor_segments=6))
    parts.append(gcw.add_prim("torus", "PierBucketRim2", iron, loc=(kx, ky, 0.56), major_radius=0.153, minor_radius=0.010, major_segments=18, minor_segments=6))
    parts.append(gcw.build_loft_tube("PierBucketHandle", rope, [
        (kx, ky - 0.155, 0.62), (kx, ky - 0.08, 0.78), (kx, ky + 0.08, 0.78), (kx, ky + 0.155, 0.62),
    ], [0.012] * 4, n_seg=8))

    # 6. Cozy Right-Side Stool, Coiled Nautical Rope & Glazed Aqua Ceramic Tea Jug (X=+1.25, Y_bl=+0.45..+0.95)
    parts.append(gcw.add_prim("cyl", "PierStoolTop", cedar_a, loc=(1.22, 0.52, 0.69), radius=0.195, depth=0.055, vertices=18))
    for si in range(3):
        sa = si * math.tau / 3.0 + 0.3
        parts.append(_add_strut(f"PierStoolLeg_{si}", cedar_dk, (1.22 + math.cos(sa) * 0.155, 0.52 + math.sin(sa) * 0.155, 0.32), (1.22 + math.cos(sa) * 0.115, 0.52 + math.sin(sa) * 0.115, 0.67), radius=0.026, vertices=8))
    # Glazed aqua ceramic tea jug resting on stool
    parts.append(gcw.add_prim("sphere", "PierTeaJugBody", jug_aqua, loc=(1.24, 0.55, 0.82), scale=(0.082, 0.082, 0.095), segments=14, ring_count=10))
    parts.append(gcw.add_prim("cyl", "PierTeaJugNeck", jug_aqua, loc=(1.24, 0.55, 0.93), radius=0.028, depth=0.068, vertices=12))
    parts.append(gcw.add_prim("torus", "PierTeaJugLip", cream_bob, loc=(1.24, 0.55, 0.965), major_radius=0.032, minor_radius=0.010, major_segments=14, minor_segments=6))
    # Deck rope coil at front-right behind lantern post
    for ci in range(3):
        parts.append(gcw.add_prim("torus", f"PierDeckCoil_{ci}", rope, loc=(1.26, -1.55, 0.352 + ci * 0.042), major_radius=0.175 - ci * 0.022, minor_radius=0.028, major_segments=20, minor_segments=8))

    # 7. Signature Curved Cedar Lantern Post + Warm Glowing Red Studio Ghibli Paper Lantern!
    #    Rises gracefully from Right-Front piling (+1.54, -2.26) up to Z_bl=2.76m, arching inward to (+1.06, -2.32, 2.52)!
    post_curve = [
        (1.54, -2.26, 1.18),
        (1.57, -2.26, 1.72),
        (1.56, -2.27, 2.28),
        (1.44, -2.29, 2.66),
        (1.24, -2.31, 2.75),
        (1.04, -2.33, 2.60),
    ]
    parts.append(gcw.build_loft_tube("PierLanternArchPost", cedar_dk, post_curve, [0.115, 0.098, 0.086, 0.074, 0.064, 0.052], n_seg=14))
    # Decorative curved timber knee-brace + iron bracket collar + bamboo cap finial
    parts.append(_add_strut("PierLanternBrace", cedar_b, (1.54, -2.26, 2.02), (1.28, -2.30, 2.68), radius=0.036, vertices=10))
    parts.append(gcw.add_prim("torus", "PierLanternPostRingA", iron, loc=(1.55, -2.26, 1.32), major_radius=0.116, minor_radius=0.015, major_segments=16, minor_segments=6))
    parts.append(gcw.add_prim("torus", "PierLanternPostRingB", brass, loc=(1.04, -2.33, 2.60), rot_deg=(0, 58, 0), major_radius=0.056, minor_radius=0.014, major_segments=16, minor_segments=6))
    # Lush moss patch perched on top bend of the curved lantern post!
    parts.append(_add_organic_puff("PierLanternPostMoss", moss_lt, loc=(1.36, -2.28, 2.77), scale=(0.14, 0.11, 0.055), seed=598, wob=0.16))

    # Hanging wrought-iron lantern hook & Warm Glowing Red Studio Ghibli Paper Lantern (Chochin) at (+1.06, -2.33, 2.06)!
    lx, ly, lz = 1.06, -2.33, 2.06
    parts.extend([
        _add_strut("PierLanternChain", iron, (1.06, -2.33, 2.58), (lx, ly, lz + 0.30), radius=0.012, vertices=8),
        gcw.add_prim("torus", "PierLanternHook", iron, loc=(lx, ly, lz + 0.32), rot_deg=(90, 0, 0), major_radius=0.038, minor_radius=0.011, major_segments=14, minor_segments=6),
        # Lacquered cedar top cap & bottom rim
        gcw.add_prim("cyl", "PierLanternTopCap", cedar_dk, loc=(lx, ly, lz + 0.255), radius=0.135, depth=0.055, vertices=20),
        gcw.add_prim("torus", "PierLanternTopBrass", brass, loc=(lx, ly, lz + 0.285), major_radius=0.095, minor_radius=0.014, major_segments=18, minor_segments=6),
        gcw.add_prim("cyl", "PierLanternBotCap", cedar_dk, loc=(lx, ly, lz - 0.255), radius=0.125, depth=0.050, vertices=20),
        # Glowing red ribbed studio-ghibli paper lantern body + warm golden glowing mid-belly band!
        gcw.add_prim("sphere", "PierLanternBody", lantern_red, loc=(lx, ly, lz), scale=(0.228, 0.228, 0.265), segments=24, ring_count=16),
        gcw.add_prim("sphere", "PierLanternBellyGlow", lantern_core, loc=(lx, ly, lz - 0.01), scale=(0.232, 0.232, 0.112), segments=24, ring_count=12),
        # Golden silk lantern tassel dangling gracefully underneath
        _add_strut("PierLanternTasselCord", brass, (lx, ly, lz - 0.28), (lx, ly, lz - 0.38), radius=0.010, vertices=8),
        gcw.add_prim("sphere", "PierLanternTasselBead", brass, loc=(lx, ly, lz - 0.38), radius=0.026, segments=10, ring_count=8),
        gcw.add_prim("cone", "PierLanternTasselFringe", red_bob, loc=(lx, ly, lz - 0.48), radius1=0.038, radius2=0.016, depth=0.175, vertices=12),
    ])
    # Fine horizontal dark bamboo lantern ribs encircling the glowing red lantern!
    for rzi, rz_off in enumerate([-0.16, -0.08, 0.0, 0.08, 0.16]):
        r_rib = math.sqrt(max(0.01, 1.0 - (rz_off / 0.265) ** 2)) * 0.233
        parts.append(gcw.add_prim("torus", f"PierLanternRib_{rzi}", cedar_dk, loc=(lx, ly, lz + rz_off), major_radius=r_rib, minor_radius=0.008, major_segments=24, minor_segments=6))

    # Cute hanging carved wooden fish signboard beneath the lantern brace (X=+1.54, Y_bl=-2.26, Z_bl=1.74)!
    parts.extend([
        _add_strut("PierSignArm", cedar_b, (1.54, -2.26, 1.88), (1.84, -2.26, 1.88), radius=0.022, vertices=8),
        _add_bevel_box("PierSignBoard", cedar_a, 1.62, 1.84, -2.29, -2.23, 1.54, 1.80, bevel_w=0.010),
        gcw.add_prim("sphere", "PierSignFishEmblem", fish_coral, loc=(1.73, -2.296, 1.67), scale=(0.068, 0.014, 0.042), segments=12, ring_count=8),
        gcw.add_prim("cone", "PierSignFishTail", fish_coral, loc=(1.805, -2.296, 1.67), rot_deg=(0, 90, 0), radius1=0.034, radius2=0.008, depth=0.048, vertices=8),
    ])

    gcw.export_static_glb(parts, "ghibli_fishing_pier_dock.glb", "GhibliFishingPier_AO", 1024, 0.45, mul_ao=False, join_all=True)


# ===========================================================================
# 2. assets/models/custom/ghibli_fishing_rod_bobber.glb
#    Bamboo Ghibli Fishing Rod & Bobber (~1.65m extending forward +Z from grip (0,0,0))
#    Blender -Y -> Godot +Z, Blender +Z -> Godot +Y
# ===========================================================================
def build_ghibli_fishing_rod_bobber():
    gcw.clear_scene()
    bamboo = gcw.gmat("FishRod_BambooHoney", (0.86, 0.66, 0.26), roughness=0.40, coat=0.22)
    bamboo_node = gcw.gmat("FishRod_BambooNode", (0.54, 0.36, 0.14), roughness=0.52)
    cork = gcw.gmat("FishRod_CorkGrip", (0.68, 0.48, 0.28), roughness=0.78)
    leather = gcw.gmat("FishRod_LeatherWrap", (0.38, 0.19, 0.10), roughness=0.62)
    brass = gcw.gmat("FishRod_BrassReel", (0.94, 0.74, 0.24), roughness=0.22, metallic=0.72, coat=0.16)
    spool_line = gcw.gmat("FishRod_SilverLine", (0.92, 0.96, 0.98), roughness=0.26, coat=0.28)
    bob_red = gcw.gmat("FishRod_BobberRed", (0.94, 0.16, 0.14), roughness=0.24, coat=0.38)
    bob_cream = gcw.gmat("FishRod_BobberCream", (0.99, 0.95, 0.85), roughness=0.28, coat=0.32)

    parts = []

    # 1. Ergonomic Cork & Leather-Wrapped Grip centered cleanly at (0, 0, 0), butt cap at Y_bl=+0.14 (Z_gd=-0.14)
    parts.extend([
        gcw.add_prim("cyl", "RodGripCork", cork, loc=(0.0, 0.0, 0.0), rot_deg=(90, 0, 0), radius=0.022, depth=0.28, vertices=16),
        gcw.add_prim("sphere", "RodButtPommel", brass, loc=(0.0, 0.148, 0.0), scale=(0.026, 0.022, 0.026), segments=14, ring_count=10),
        gcw.add_prim("torus", "RodGripCollarF", brass, loc=(0.0, -0.140, 0.0), rot_deg=(90, 0, 0), major_radius=0.024, minor_radius=0.006, major_segments=18, minor_segments=8),
        gcw.add_prim("torus", "RodGripCollarB", brass, loc=(0.0, 0.125, 0.0), rot_deg=(90, 0, 0), major_radius=0.024, minor_radius=0.006, major_segments=18, minor_segments=8),
    ])
    # Crisscross dark-leather grip wrap rings
    for wi in range(6):
        wy = 0.095 - wi * 0.042
        parts.append(gcw.add_prim("torus", f"RodLeatherWrap_{wi}", leather, loc=(0.0, wy, 0.0), rot_deg=(82, 0, 0), major_radius=0.0225, minor_radius=0.0055, major_segments=16, minor_segments=6))

    # 2. Gracefully Curved Honey-Bamboo Rod Shaft extending forward +Z_gd (Blender -Y = -0.13 .. -1.62m!)
    rod_pts = [
        (0.0, -0.13, 0.000),
        (0.0, -0.36, 0.036),
        (0.0, -0.64, 0.108),
        (0.0, -0.94, 0.205),
        (0.0, -1.24, 0.292),
        (0.0, -1.46, 0.312),
        (0.0, -1.62, 0.268),
    ]
    rod_rads = [0.020, 0.0175, 0.0148, 0.0122, 0.0098, 0.0076, 0.0058]
    parts.append(gcw.build_loft_tube("RodBambooShaft", bamboo, rod_pts, rod_rads, n_seg=14))
    # Tiny brass tip-top eye ring at (0, -1.62, 0.268)
    parts.append(gcw.add_prim("torus", "RodTipEyelet", brass, loc=(0.0, -1.628, 0.262), rot_deg=(0, 90, 0), major_radius=0.011, minor_radius=0.0032, major_segments=14, minor_segments=6))

    # Authentic bamboo growth node rings + miniature brass line-guide eyelets under the rod!
    for ni in range(1, len(rod_pts) - 1):
        p = Vector(rod_pts[ni])
        p_prev = Vector(rod_pts[ni - 1])
        p_next = Vector(rod_pts[ni + 1])
        tang = (p_next - p_prev).normalized()
        q = tang.to_track_quat("Z", "Y").to_euler()
        r_n = rod_rads[ni]
        parts.append(gcw.add_prim("torus", f"RodBambooNode_{ni}", bamboo_node, loc=p, rot_deg=tuple(math.degrees(a) for a in q), major_radius=r_n * 1.12, minor_radius=0.0042, major_segments=16, minor_segments=6))
        # Brass wire line guide ring tucked neatly beneath shaft
        eye_loc = p + Vector((0.0, 0.0, -(r_n + 0.015)))
        parts.append(gcw.add_prim("torus", f"RodGuideEye_{ni}", brass, loc=eye_loc, rot_deg=(90, 0, 0), major_radius=0.012 - ni * 0.001, minor_radius=0.0028, major_segments=14, minor_segments=6))
        parts.append(_add_strut(f"RodGuideLeg_{ni}", brass, p, eye_loc + Vector((0, 0, 0.008)), radius=0.0026, vertices=6))

    # 3. Tiny Vintage Brass Fishing Reel mounted snugly under fore-grip (Y_bl=-0.18, Z_bl=-0.062)
    rx, ry, rz = 0.0, -0.185, -0.064
    parts.extend([
        _add_strut("RodReelFoot", brass, (0.0, ry, -0.012), (0.0, ry, rz + 0.032), radius=0.008, vertices=8),
        # Brass circular side plates & spooled ivory-silver fishing line drum
        gcw.add_prim("cyl", "RodReelPlateL", brass, loc=(-0.026, ry, rz), rot_deg=(0, 90, 0), radius=0.044, depth=0.010, vertices=20),
        gcw.add_prim("cyl", "RodReelPlateR", brass, loc=(0.026, ry, rz), rot_deg=(0, 90, 0), radius=0.044, depth=0.010, vertices=20),
        gcw.add_prim("cyl", "RodReelSpool", spool_line, loc=(0.0, ry, rz), rot_deg=(0, 90, 0), radius=0.034, depth=0.044, vertices=18),
        gcw.add_prim("torus", "RodReelRimL", brass, loc=(-0.028, ry, rz), rot_deg=(0, 90, 0), major_radius=0.044, minor_radius=0.005, major_segments=20, minor_segments=6),
        gcw.add_prim("torus", "RodReelRimR", brass, loc=(0.028, ry, rz), rot_deg=(0, 90, 0), major_radius=0.044, minor_radius=0.005, major_segments=20, minor_segments=6),
        # Cute little offset brass crank arm + dark leather/walnut crank knob on +X side!
        _add_strut("RodReelCrankArm", brass, (0.032, ry, rz), (0.042, ry - 0.022, rz + 0.030), radius=0.005, vertices=8),
        gcw.add_prim("cyl", "RodReelCrankKnob", leather, loc=(0.056, ry - 0.022, rz + 0.030), rot_deg=(0, 90, 0), radius=0.010, depth=0.028, vertices=12),
    ])

    # 4. Crisp Fishing Line running through guides & hanging gracefully down to Cute Red-and-Cream Wooden Bobber!
    line_pts = [
        (0.0, -0.185, -0.032),
        (0.0, -0.36, 0.006),
        (0.0, -0.64, 0.080),
        (0.0, -0.94, 0.178),
        (0.0, -1.24, 0.268),
        (0.0, -1.46, 0.290),
        (0.0, -1.628, 0.260),
        (0.0, -1.638, 0.040),
        (0.0, -1.644, -0.180),
        (0.0, -1.644, -0.340),
    ]
    parts.append(gcw.build_loft_tube("RodFishingLine", spool_line, line_pts, [0.0044] * len(line_pts), n_seg=6))

    # Cute Plump Red-and-Cream Wooden Bobber at (0.0, -1.644, -0.195) (Godot (0, -0.195, +1.644)!)
    bx, by, bz = 0.0, -1.644, -0.195
    parts.extend([
        # Upper red dome & lower cream dome meeting cleanly at brass equator ring!
        gcw.add_prim("sphere", "RodBobberTopRed", bob_red, loc=(bx, by, bz + 0.022), scale=(0.054, 0.054, 0.046), segments=20, ring_count=12),
        gcw.add_prim("sphere", "RodBobberBotCream", bob_cream, loc=(bx, by, bz - 0.019), scale=(0.053, 0.053, 0.046), segments=20, ring_count=12),
        gcw.add_prim("torus", "RodBobberBand", brass, loc=(bx, by, bz + 0.002), major_radius=0.0545, minor_radius=0.0070, major_segments=22, minor_segments=8),
        # Painted wooden bobber quill antenna protruding up & down + gleaming tiny golden sinker bead!
        gcw.add_prim("cyl", "RodBobberStemTop", bob_cream, loc=(bx, by, bz + 0.086), radius=0.008, depth=0.082, vertices=10),
        gcw.add_prim("sphere", "RodBobberTipDot", bob_red, loc=(bx, by, bz + 0.126), radius=0.014, segments=10, ring_count=8),
        gcw.add_prim("cyl", "RodBobberStemBot", bob_red, loc=(bx, by, bz - 0.080), radius=0.0075, depth=0.068, vertices=10),
        gcw.add_prim("sphere", "RodHookBead", brass, loc=(bx, by, bz - 0.158), radius=0.016, segments=10, ring_count=8),
    ])

    gcw.export_static_glb(parts, "ghibli_fishing_rod_bobber.glb", "GhibliFishingRod_AO", 512, 0.20, mul_ao=False, join_all=True)


# ===========================================================================
# 3. assets/models/custom/ghibli_gold_soot_goblin.glb
#    Scurrying Soot-Sprite Gold Carrier (Loot Goblin!)
#    ~1.35m tall, seated at y_gd=0.0 (Z_bl=0.0), facing +Z_gd (Blender -Y)
# ===========================================================================
def build_ghibli_gold_soot_goblin():
    gcw.clear_scene()
    soot_core = gcw.gmat("SootGoblin_VelvetSoot", (0.09, 0.09, 0.12), roughness=0.84, spec=0.22)
    soot_tip = gcw.gmat("SootGoblin_FuzzTip", (0.13, 0.12, 0.16), roughness=0.86, spec=0.20)
    eye_white = gcw.gmat("SootGoblin_EyeWhite", (0.99, 0.99, 0.98), roughness=0.14, coat=0.45)
    eye_pupil = gcw.gmat("SootGoblin_EyePupil", (0.04, 0.04, 0.06), roughness=0.08, coat=0.60)
    blush = gcw.gmat("SootGoblin_CheekBlush", (0.98, 0.50, 0.54), roughness=0.52)
    collar_red = gcw.gmat("SootGoblin_CollarRed", (0.86, 0.14, 0.14), roughness=0.48)
    brass_gold = gcw.gmat("SootGoblin_BellGold", (0.98, 0.78, 0.18), roughness=0.20, metallic=0.72, coat=0.22)
    coin_gold = gcw.gmat(
        "SootGoblin_CoinGold", (1.00, 0.76, 0.10), roughness=0.18, metallic=0.72, coat=0.28,
        emission_srgb=(1.0, 0.72, 0.10), emission_strength=0.16,
    )
    sack_burlap = gcw.gmat("SootGoblin_GoldSack", (0.76, 0.51, 0.18), roughness=0.78)
    sack_trim = gcw.gmat("SootGoblin_SackTrim", (0.54, 0.34, 0.12), roughness=0.76)
    strap_leather = gcw.gmat("SootGoblin_StrapLeather", (0.38, 0.19, 0.10), roughness=0.62)
    rope_cinch = gcw.gmat("SootGoblin_RopeCinch", (0.90, 0.76, 0.40), roughness=0.78)
    # Glowing pastel Konpeito star-candies!
    k_pink = gcw.gmat("SootGoblin_CandyPink", (1.00, 0.38, 0.64), roughness=0.24, coat=0.32, emission_srgb=(1.0, 0.40, 0.64), emission_strength=0.95)
    k_aqua = gcw.gmat("SootGoblin_CandyAqua", (0.24, 0.86, 1.00), roughness=0.24, coat=0.32, emission_srgb=(0.24, 0.86, 1.00), emission_strength=0.95)
    k_mint = gcw.gmat("SootGoblin_CandyMint", (0.30, 0.94, 0.56), roughness=0.24, coat=0.32, emission_srgb=(0.30, 0.92, 0.56), emission_strength=0.90)
    k_lemon = gcw.gmat("SootGoblin_CandyLemon", (1.00, 0.86, 0.18), roughness=0.24, coat=0.32, emission_srgb=(1.0, 0.84, 0.18), emission_strength=0.95)
    k_lav = gcw.gmat("SootGoblin_CandyLilac", (0.70, 0.44, 1.00), roughness=0.24, coat=0.32, emission_srgb=(0.68, 0.42, 1.00), emission_strength=0.90)

    parts = []
    rng = random.Random(5903)

    # 1. Stubby Running Soot-Sprite Legs (lively mid-scurry pose, lowest foot flush at Z_bl = 0.00!)
    # Left leg planted forward (-Y = Godot +Z), Right leg kicked jauntily back (+Y)!
    parts.extend([
        gcw.build_loft_tube("SootLegL", soot_core, [
            (-0.145, -0.02, 0.32), (-0.155, -0.08, 0.17), (-0.155, -0.11, 0.045),
        ], [0.064, 0.050, 0.046], n_seg=12),
        gcw.add_prim("sphere", "SootFootL", soot_core, loc=(-0.155, -0.145, 0.044), scale=(0.068, 0.095, 0.044), segments=14, ring_count=10),
        gcw.build_loft_tube("SootLegR", soot_core, [
            (0.145, -0.01, 0.32), (0.160, 0.06, 0.19), (0.165, 0.14, 0.095),
        ], [0.064, 0.050, 0.046], n_seg=12),
        gcw.add_prim("sphere", "SootFootR", soot_core, loc=(0.165, 0.165, 0.086), rot_deg=(-22, 0, 0), scale=(0.068, 0.095, 0.044), segments=14, ring_count=10),
    ])

    # 2. Chubby Fuzzy Soot-Black Spirit Body centered at (0.0, -0.05, 0.57)
    bc = Vector((0.0, -0.05, 0.57))
    parts.append(gcw.add_prim("sphere", "SootBodyCore", soot_core, loc=bc, scale=(0.385, 0.355, 0.370), segments=28, ring_count=18))

    # 58 Sculpted Iconic Susuwatari Fuzzy Soot Spikes/Tufts radiating smoothly around the sphere
    # (keeping front eye zone cleanly open so huge glossy eyes shine unobstructed!)
    n_tufts = 58
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for ti in range(n_tufts):
        z_u = 1.0 - (ti / float(n_tufts - 1)) * 1.88  # -0.88 .. +1.0
        r_xy = math.sqrt(max(0.0, 1.0 - z_u * z_u))
        theta = golden_angle * ti
        dx = math.cos(theta) * r_xy
        dy = math.sin(theta) * r_xy
        dz = z_u
        # Keep the front face oval (dy < -0.58 and -0.15 < dz < 0.58) clear for the huge glossy white eyes!
        if dy < -0.56 and (-0.22 < dz < 0.58) and abs(dx) < 0.72:
            continue
        # Keep back center modestly compact where the treasure sack sits flush
        if dy > 0.65 and (-0.10 < dz < 0.60) and abs(dx) < 0.55:
            continue
        dir_v = Vector((dx, dy, dz)).normalized()
        base_p = bc + Vector((dx * 0.34, dy * 0.31, dz * 0.325))
        t_len = rng.uniform(0.145, 0.205)
        t_rad = rng.uniform(0.058, 0.084)
        q = dir_v.to_track_quat("Z", "Y").to_euler()
        parts.append(gcw.add_prim(
            "cone", f"SootFuzzTuft_{ti}", soot_tip if ti % 3 == 0 else soot_core,
            loc=base_p + dir_v * (t_len * 0.38),
            rot_deg=tuple(math.degrees(a) for a in q),
            radius1=t_rad, radius2=0.012, depth=t_len, vertices=9,
        ))

    # Stubby Little Soot Arms clutching the leather treasure-sack shoulder straps!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"SootArm_{stag}", soot_core, [
            (sgn * 0.35, -0.06, 0.58),
            (sgn * 0.42, -0.18, 0.52),
            (sgn * 0.28, -0.29, 0.53),
        ], [0.058, 0.048, 0.042], n_seg=10))
        parts.append(gcw.add_prim("sphere", f"SootHand_{stag}", soot_tip, loc=(sgn * 0.26, -0.305, 0.535), radius=0.054, segments=12, ring_count=8))

    # 3. Huge Curious Glossy White Studio Ghibli Eyes (on front -Y face, immediately readable from 30m!)
    for sgn, stag, sc_e, tilt_z in [(-1.0, "L", 1.00, 8.0), (1.0, "R", 1.07, -6.0)]:
        ex = sgn * 0.142
        ey = -0.376
        ez = 0.642 + (0.008 if sgn > 0 else 0.0)
        parts.append(gcw.add_prim(
            "sphere", f"SootEyeWhite_{stag}", eye_white,
            loc=(ex, ey, ez), rot_deg=(0, 0, tilt_z),
            scale=(0.106 * sc_e, 0.052, 0.122 * sc_e), segments=22, ring_count=14,
        ))
        # Curious glossy jet-black pupils looking slightly forward & cheerfully toward viewer
        px = ex - sgn * 0.012
        py = ey - 0.044
        pz = ez + 0.006
        parts.append(gcw.add_prim(
            "sphere", f"SootEyePupil_{stag}", eye_pupil,
            loc=(px, py, pz), scale=(0.044 * sc_e, 0.024, 0.050 * sc_e), segments=16, ring_count=10,
        ))
        # Crisp bright specular catchlight star dots!
        parts.append(gcw.add_prim("sphere", f"SootEyeSparkA_{stag}", eye_white, loc=(px - 0.016, py - 0.020, pz + 0.020), radius=0.016, segments=10, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"SootEyeSparkB_{stag}", eye_white, loc=(px + 0.014, py - 0.019, pz - 0.016), radius=0.009, segments=8, ring_count=6))
        # Cute rosy pastel cheek blush puff tucked beneath each huge eye!
        parts.append(gcw.add_prim("sphere", f"SootBlush_{stag}", blush, loc=(sgn * 0.228, -0.338, 0.515), scale=(0.052, 0.024, 0.032), segments=12, ring_count=8))

    # 4. Festive Jingling Brass Bell Collar wrapped cleanly around lower chest/neck!
    parts.append(gcw.add_prim("torus", "SootBellCollar", collar_red, loc=(0.0, -0.05, 0.382), rot_deg=(8, 0, 0), scale=(1.02, 0.96, 1.0), major_radius=0.352, minor_radius=0.030, major_segments=28, minor_segments=10))
    # Prominent center gleaming golden shrine bell (suzudama!) hanging right in front!
    parts.extend([
        gcw.add_prim("torus", "SootMainBellLoop", brass_gold, loc=(0.0, -0.402, 0.365), rot_deg=(0, 90, 0), major_radius=0.028, minor_radius=0.009, major_segments=14, minor_segments=6),
        gcw.add_prim("sphere", "SootMainBellBody", brass_gold, loc=(0.0, -0.415, 0.285), radius=0.088, segments=20, ring_count=14),
        gcw.add_prim("torus", "SootMainBellBelt", brass_gold, loc=(0.0, -0.415, 0.285), major_radius=0.090, minor_radius=0.014, major_segments=22, minor_segments=8),
        gcw.add_prim("cube", "SootMainBellSlit", soot_core, loc=(0.0, -0.486, 0.252), scale=(0.072, 0.036, 0.018)),
        # Twin cute side jingle bells!
        gcw.add_prim("sphere", "SootSideBellL", brass_gold, loc=(-0.225, -0.340, 0.320), radius=0.044, segments=14, ring_count=10),
        gcw.add_prim("sphere", "SootSideBellR", brass_gold, loc=(0.225, -0.340, 0.320), radius=0.044, segments=14, ring_count=10),
    ])

    # 5. Overflowing Golden Treasure Sack Backpack (slung high on back +Y, peaking cleanly at Z_bl = 1.35m!)
    # Leather shoulder harness straps hugging the soot body & clipped with gleaming brass buckles!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"SootHarness_{stag}", strap_leather, [
            (sgn * 0.23, 0.20, 0.88),
            (sgn * 0.25, -0.08, 0.84),
            (sgn * 0.28, -0.28, 0.64),
            (sgn * 0.27, -0.26, 0.44),
            (sgn * 0.24, 0.14, 0.42),
        ], [0.032, 0.030, 0.030, 0.030, 0.032], n_seg=10, aspect_y=0.45))
        parts.append(gcw.add_prim("cube", f"SootStrapBuckle_{stag}", brass_gold, loc=(sgn * 0.285, -0.285, 0.565), rot_deg=(0, 0, sgn * -28), scale=(0.054, 0.026, 0.046), bevel=0.008))

    # Plump golden-ochre burlap treasure sack bulging generously behind the soot-sprite!
    sc = Vector((0.0, 0.34, 0.72))
    parts.extend([
        gcw.add_prim("sphere", "SootSackBulge", sack_burlap, loc=sc, scale=(0.415, 0.355, 0.405), segments=26, ring_count=16),
        gcw.add_prim("sphere", "SootSackLowerPouch", sack_burlap, loc=(0.0, 0.37, 0.54), scale=(0.385, 0.335, 0.255), segments=22, ring_count=12),
        # Authentic rustic burlap sack reinforced base band & leather belt cinch-tails draping down back (Pass 2: clean sack silhouette!)
        gcw.add_prim("torus", "SootSackBeltTrim", sack_trim, loc=(0.0, 0.35, 0.66), scale=(1.0, 0.88, 1.0), major_radius=0.412, minor_radius=0.018, major_segments=28, minor_segments=8),
        # Thick braided cinch rope collar & flared ruffled open sack mouth (Z_bl = 1.00 .. 1.13)!
        gcw.add_prim("torus", "SootSackCinch", rope_cinch, loc=(0.0, 0.31, 1.015), rot_deg=(-14, 0, 0), major_radius=0.285, minor_radius=0.036, major_segments=26, minor_segments=10),
        gcw.add_prim("cone", "SootSackCollarFlare", sack_burlap, loc=(0.0, 0.30, 1.095), rot_deg=(-14, 0, 0), radius1=0.280, radius2=0.355, depth=0.145, vertices=22),
        gcw.add_prim("torus", "SootSackMouthRim", sack_trim, loc=(0.0, 0.285, 1.162), rot_deg=(-14, 0, 0), major_radius=0.352, minor_radius=0.028, major_segments=26, minor_segments=8),
    ])
    # Braided cinch-rope knot & twin golden tassel tails hanging neatly down rear of treasure sack!
    parts.append(gcw.add_prim("sphere", "SootSackRopeKnot", rope_cinch, loc=(0.0, 0.605, 0.965), radius=0.044, segments=12, ring_count=8))
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"SootSackRopeTail_{stag}", rope_cinch, [
            (sgn * 0.020, 0.608, 0.955),
            (sgn * 0.075, 0.675, 0.840),
            (sgn * 0.095, 0.705, 0.720),
        ], [0.022, 0.020, 0.016], n_seg=8))
        parts.append(gcw.add_prim("sphere", f"SootSackRopeEnd_{stag}", brass_gold, loc=(sgn * 0.098, 0.710, 0.704), radius=0.026, segments=10, ring_count=6))

    # Overflowing Mound of Gleaming Gold Coins bursting from the open treasure sack (Z_bl = 1.12 .. 1.32)!
    parts.append(gcw.add_prim("sphere", "SootGoldMoundCore", coin_gold, loc=(0.0, 0.28, 1.16), scale=(0.32, 0.28, 0.14), segments=20, ring_count=10))
    coin_spots = [
        # (x, y, z, rx, ry, rz, rad)
        (0.00, 0.28, 1.29, 18, -12, 0, 0.072),
        (-0.14, 0.22, 1.25, 34, 22, 10, 0.068),
        (0.15, 0.25, 1.26, -24, -30, 12, 0.070),
        (-0.06, 0.14, 1.23, 52, 14, -18, 0.064),
        (0.08, 0.12, 1.22, 46, -24, 14, 0.065),
        (-0.24, 0.32, 1.20, 26, 48, 0, 0.066),
        (0.25, 0.33, 1.21, 22, -45, 0, 0.066),
        (0.00, 0.42, 1.22, -38, 8, 0, 0.068),
        (-0.14, 0.44, 1.19, -42, 26, 0, 0.062),
        (0.16, 0.44, 1.20, -35, -24, 0, 0.064),
        (-0.28, 0.18, 1.18, 56, 32, 0, 0.058),
        (0.27, 0.18, 1.18, 52, -34, 0, 0.058),
        (0.02, 0.26, 1.24, 8, 14, 0, 0.068),
        (-0.10, 0.34, 1.27, -14, 22, 0, 0.066),
        (0.11, 0.35, 1.27, -16, -18, 0, 0.066),
        # Spilling coins tumbling over the burlap rim!
        (-0.34, 0.28, 1.13, 68, 42, 0, 0.056),
        (0.35, 0.26, 1.12, 72, -38, 0, 0.056),
        (0.02, 0.56, 1.13, -72, 12, 0, 0.058),
    ]
    for ci, (cx, cy, cz, rx, ry, rz, cr) in enumerate(coin_spots):
        parts.append(gcw.add_prim("cyl", f"SootGoldCoin_{ci}", coin_gold, loc=(cx, cy, cz), rot_deg=(rx, ry, rz), radius=cr, depth=0.024, vertices=16))

    # 10 Glowing Pastel Konpeito Star-Candies bursting joyfully out of the treasure sack + 1 on the soot-sprite's head!
    konpeito_specs = [
        ((0.00, 0.26, 1.325), 0.062, k_pink, (12, 24, 8)),      # Apex star at ~1.35m!
        ((-0.18, 0.18, 1.295), 0.056, k_aqua, (-18, 12, 32)),
        ((0.18, 0.19, 1.300), 0.056, k_lemon, (22, -16, 14)),
        ((-0.26, 0.38, 1.250), 0.054, k_mint, (14, 34, -12)),
        ((0.25, 0.39, 1.255), 0.054, k_lav, (-24, -18, 26)),
        ((0.02, 0.48, 1.255), 0.052, k_pink, (32, 8, -22)),
        ((-0.09, 0.10, 1.255), 0.050, k_mint, (-10, 26, 18)),
        ((0.11, 0.10, 1.250), 0.050, k_aqua, (16, -28, -10)),
        ((-0.34, 0.24, 1.195), 0.048, k_lemon, (28, 40, 0)),
        ((0.34, 0.25, 1.195), 0.048, k_pink, (-28, -40, 0)),
        # Adorable glowing pink Konpeito star balanced right on top of the fuzzy soot-sprite's head!
        ((0.02, -0.06, 0.995), 0.056, k_pink, (14, -18, 22)),
    ]
    for ki, (kloc, krad, kmat, krot) in enumerate(konpeito_specs):
        _add_konpeito_star(parts, f"SootKonpeito_{ki}", kmat, kloc, radius=krad, rot_deg=krot)

    gcw.export_static_glb(parts, "ghibli_gold_soot_goblin.glb", "GhibliGoldSootGoblin_AO", 1024, 0.34, mul_ao=False, join_all=True)


# ===========================================================================
# 4. assets/models/custom/ghibli_ponyo_koi_fish.glb
#    Luminous Ponyo Spirit Koi Fish (~0.90m long, centered at origin, facing +Z_gd = -Y_bl)
# ===========================================================================
def build_ghibli_ponyo_koi_fish():
    gcw.clear_scene()
    coral_body = gcw.gmat(
        "SpiritKoi_CoralBody", (0.98, 0.22, 0.12), roughness=0.24, coat=0.46,
        emission_srgb=(0.98, 0.26, 0.12), emission_strength=0.14,
    )
    pearl_belly = gcw.gmat(
        "SpiritKoi_PearlBelly", (0.99, 0.96, 0.88), roughness=0.24, coat=0.45,
        emission_srgb=(1.0, 0.94, 0.82), emission_strength=0.12,
    )
    gold_spot = gcw.gmat(
        "SpiritKoi_GoldSpot", (1.00, 0.70, 0.12), roughness=0.20, metallic=0.18, coat=0.50,
        emission_srgb=(1.0, 0.72, 0.12), emission_strength=0.24,
    )
    fin_veil = _make_translucent_mat(
        "SpiritKoi_FinVeil", (1.00, 0.56, 0.30), alpha=0.64, roughness=0.12, coat=0.54,
        emission_srgb=(1.00, 0.64, 0.34), emission_strength=0.46,
    )
    fin_ray = gcw.gmat("SpiritKoi_GoldRay", (1.00, 0.82, 0.34), roughness=0.24, coat=0.38)
    eye_white = gcw.gmat("SpiritKoi_EyeWhite", (0.99, 0.99, 0.98), roughness=0.14, coat=0.50)
    eye_pupil = gcw.gmat("SpiritKoi_EyePupil", (0.06, 0.07, 0.11), roughness=0.08, coat=0.62)
    blush = gcw.gmat("SpiritKoi_BlushPink", (1.00, 0.56, 0.62), roughness=0.42)

    parts = []

    # 1. Custom Sculpted Multi-Material Plump Ponyo Koi Body (Y_bl = -0.35 nose .. +0.26 tail peduncle)
    mesh = bpy.data.meshes.new("SpiritKoiBody_Mesh")
    body_obj = bpy.data.objects.new("SpiritKoiBody", mesh)
    gcw.link_obj(body_obj)
    body_obj.data.materials.append(coral_body)   # 0: coral-vermilion dorsal/cheeks
    body_obj.data.materials.append(pearl_belly)  # 1: luminous pearl-cream belly & sides
    body_obj.data.materials.append(gold_spot)    # 2: golden-amber dorsal koi spots!
    bm = bmesh.new()

    n_rings = 28
    n_seg = 28
    y_nose, y_tail = -0.355, 0.255
    rings = []
    for ri in range(n_rings + 1):
        t = ri / float(n_rings)  # 0=nose (-0.355), 1=tail peduncle (+0.255)
        y = y_nose + t * (y_tail - y_nose)
        # Adorable plump chubby Ponyo goldfish/koi silhouette: full round cheeks & belly around t=0.30..0.46, slender peduncle!
        if t < 0.38:
            u = t / 0.38
            prof = math.sin(u * math.pi * 0.5) ** 0.72
        else:
            u = (t - 0.38) / 0.62
            prof = 0.20 + 0.80 * (math.cos(u * math.pi * 0.5) ** 1.18)
        rx = max(0.014, 0.155 * prof)
        rz = max(0.018, 0.175 * prof)
        # Subtle cheerful swimming S-curve in X and plump belly droop in Z!
        cx = math.sin(t * math.pi * 1.35) * 0.022 * t
        cz = 0.014 * math.sin(t * math.pi) - 0.018 * (1.0 - t) * prof
        row = []
        for si in range(n_seg):
            ang = (si / float(n_seg)) * math.tau
            vx = cx + math.cos(ang) * rx
            vz = cz + math.sin(ang) * rz
            # Slight fuller dorsal arch & chubby lower belly
            if math.sin(ang) < 0.0:
                vz *= 1.06
            row.append(bm.verts.new((vx, y, vz)))
        rings.append((t, row))

    for ri in range(n_rings):
        t0, r0 = rings[ri]
        t1, r1 = rings[ri + 1]
        tm = 0.5 * (t0 + t1)
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            f = bm.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
            f.smooth = True
            ang_m = ((si + 0.5) / float(n_seg)) * math.tau
            sz = math.sin(ang_m)
            # Clean ring-aligned Nishikigoi bands (ZERO stair-stepped quad edges!):
            # Silky pearl-cream lower belly strictly aligned to constant latitude sz < -0.18,
            # rich coral-vermilion head/back + clean pearl collar band & golden dorsal crown band!
            if sz < -0.18:
                f.material_index = 1
            elif 0.54 <= tm <= 0.68:
                f.material_index = 1
            elif 0.32 <= tm <= 0.50 and sz > 0.32:
                f.material_index = 2
            else:
                f.material_index = 0

    # Cap nose & tail peduncle cleanly
    f_nose = bm.faces.new(list(reversed(rings[0][1])))
    f_nose.smooth = True
    f_nose.material_index = 0
    f_tail = bm.faces.new(rings[-1][1])
    f_tail.smooth = True
    f_tail.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    gcw.set_smooth(body_obj)
    parts.append(body_obj)

    # 2. Cute Happy Eyes, Rosy Cheeks, Adorable Pouty Ponyo Fish Lips & Golden Koi Barbels!
    parts.extend([
        # Cute little pouty coral fish lips at nose (-Y)!
        gcw.add_prim("torus", "KoiLips", coral_body, loc=(0.0, -0.352, -0.024), rot_deg=(88, 0, 0), scale=(1.15, 0.80, 1.0), major_radius=0.032, minor_radius=0.015, major_segments=18, minor_segments=8),
    ])
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        # Plump shiny happy eyes on cheeks
        parts.append(gcw.add_prim("sphere", f"KoiEyeW_{stag}", eye_white, loc=(sgn * 0.118, -0.228, 0.046), scale=(0.036, 0.044, 0.048), segments=16, ring_count=12))
        parts.append(gcw.add_prim("sphere", f"KoiEyeP_{stag}", eye_pupil, loc=(sgn * 0.140, -0.240, 0.048), scale=(0.022, 0.028, 0.032), segments=14, ring_count=10))
        parts.append(gcw.add_prim("sphere", f"KoiEyeSpark_{stag}", eye_white, loc=(sgn * 0.152, -0.252, 0.062), radius=0.010, segments=8, ring_count=6))
        # Cute rosy blush cheek puff
        parts.append(gcw.add_prim("sphere", f"KoiBlush_{stag}", blush, loc=(sgn * 0.132, -0.205, -0.022), scale=(0.022, 0.032, 0.022), segments=10, ring_count=8))
        # Graceful sweeping golden koi whiskers (barbels)!
        parts.append(gcw.build_loft_tube(f"KoiBarbel_{stag}", gold_spot, [
            (sgn * 0.042, -0.338, -0.038),
            (sgn * 0.110, -0.320, -0.068),
            (sgn * 0.165, -0.265, -0.088),
            (sgn * 0.195, -0.200, -0.072),
        ], [0.010, 0.0085, 0.0065, 0.0035], n_seg=8))

    # 3. Flowing Translucent Fin Ribbons (Dorsal veil-crest, twin flowing pectoral fan-ribbons, pelvic finlets & lush double-lobe butterfly veil-tail!)
    # Dorsal translucent ribbon crest sweeping gracefully along back!
    dorsal_spine = [
        (0.00, -0.10, 0.155),
        (0.006, -0.01, 0.168),
        (0.010, 0.08, 0.145),
        (0.008, 0.16, 0.102),
        (0.004, 0.22, 0.062),
    ]
    dorsal_sweep = [
        (0.00, 0.08, 0.135),
        (0.012, 0.11, 0.175),
        (0.018, 0.13, 0.165),
        (0.014, 0.12, 0.125),
        (0.008, 0.10, 0.075),
    ]
    parts.append(_add_ribbon_fin("KoiDorsalVeil", fin_veil, dorsal_spine, dorsal_sweep, thickness=0.012, n_v=5))
    # Delicate golden dorsal leading spine ray
    parts.append(gcw.build_loft_tube("KoiDorsalRay", fin_ray, [
        (0.00, -0.10, 0.158), (0.005, -0.06, 0.235), (0.010, -0.01, 0.295),
    ], [0.011, 0.008, 0.004], n_seg=8))

    # Twin flowing pectoral & pelvic translucent veil-fin ribbons!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        pec_spine = [
            (sgn * 0.135, -0.15, -0.055),
            (sgn * 0.145, -0.09, -0.065),
            (sgn * 0.138, -0.03, -0.070),
            (sgn * 0.122, 0.03, -0.068),
        ]
        pec_sweep = [
            (sgn * 0.185, 0.10, -0.035),
            (sgn * 0.235, 0.16, -0.055),
            (sgn * 0.215, 0.19, -0.070),
            (sgn * 0.155, 0.18, -0.065),
        ]
        parts.append(_add_ribbon_fin(f"KoiPecFin_{stag}", fin_veil, pec_spine, pec_sweep, thickness=0.011, n_v=5))
        parts.append(gcw.build_loft_tube(f"KoiPecRay_{stag}", fin_ray, [
            (sgn * 0.135, -0.15, -0.055), (sgn * 0.235, -0.10, -0.072), (sgn * 0.320, -0.04, -0.090),
        ], [0.010, 0.007, 0.0035], n_seg=8))
        # Cute lower pelvic finlet
        pel_spine = [(sgn * 0.065, 0.06, -0.115), (sgn * 0.052, 0.13, -0.095), (sgn * 0.036, 0.19, -0.068)]
        pel_sweep = [(sgn * 0.065, 0.08, -0.075), (sgn * 0.072, 0.10, -0.082), (sgn * 0.048, 0.09, -0.060)]
        parts.append(_add_ribbon_fin(f"KoiPelvicFin_{stag}", fin_veil, pel_spine, pel_sweep, thickness=0.010, n_v=4))

    # Lush Flowing Double-Lobe Butterfly Veil-Tail Ribbons (reaching Y_bl = +0.55 -> total fish length ~0.90m!)
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        # Upper butterfly tail ribbon lobe
        tail_up_spine = [
            (0.00, 0.235, 0.038),
            (sgn * 0.025, 0.315, 0.088),
            (sgn * 0.065, 0.415, 0.145),
            (sgn * 0.095, 0.505, 0.175),
            (sgn * 0.110, 0.545, 0.148),
        ]
        tail_up_sweep = [
            (sgn * 0.010, 0.010, -0.036),
            (sgn * 0.040, 0.025, -0.078),
            (sgn * 0.065, 0.030, -0.120),
            (sgn * 0.075, 0.025, -0.138),
            (sgn * 0.055, 0.010, -0.105),
        ]
        parts.append(_add_ribbon_fin(f"KoiTailTop_{stag}", fin_veil, tail_up_spine, tail_up_sweep, thickness=0.012, n_v=5))
        # Lower butterfly tail ribbon lobe
        tail_lo_spine = [
            (0.00, 0.235, -0.032),
            (sgn * 0.028, 0.315, -0.078),
            (sgn * 0.068, 0.410, -0.132),
            (sgn * 0.095, 0.495, -0.158),
            (sgn * 0.105, 0.535, -0.130),
        ]
        tail_lo_sweep = [
            (sgn * 0.010, 0.010, 0.034),
            (sgn * 0.038, 0.022, 0.074),
            (sgn * 0.060, 0.028, 0.110),
            (sgn * 0.068, 0.022, 0.125),
            (sgn * 0.048, 0.010, 0.092),
        ]
        parts.append(_add_ribbon_fin(f"KoiTailBot_{stag}", fin_veil, tail_lo_spine, tail_lo_sweep, thickness=0.012, n_v=5))
        # Gleaming golden outer tail spine rays
        parts.append(gcw.build_loft_tube(f"KoiTailRayU_{stag}", fin_ray, tail_up_spine[:4], [0.012, 0.009, 0.006, 0.0035], n_seg=8))
        parts.append(gcw.build_loft_tube(f"KoiTailRayL_{stag}", fin_ray, tail_lo_spine[:4], [0.012, 0.009, 0.006, 0.0035], n_seg=8))

    gcw.export_static_glb(
        parts, "ghibli_ponyo_koi_fish.glb", "GhibliPonyoKoi_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("finveil", "eyewhite", "eyepupil"),
    )


# ===========================================================================
# 5. assets/models/heroes_female/PonyoSailorDress.glb — 25th Female Outfit
#    Coral-red & seafoam-cream Ghibli coastal sailor dress, white nautical
#    square collar w/ twin navy stripes, golden anchor ribbon tie, bubbly
#    scalloped wave hem, warm copper bob hair w/ tiny red sea-clip (21 anims!)
# ===========================================================================
def _build_ponyo_sailor_arms(mats):
    """Puffy seafoam-cream short sailor sleeves with coral cuff & twin navy stripes + dainty bare forearms & hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        u_dir = (E - S).normalized()
        cuff_dir = (W - E).normalized()

        # Crisp puffed seafoam-cream sailor shoulder sleeve
        arm_parts.append(ch.add_prim(
            "sphere", f"PonyoSailPuff_{side}", mats["primary_light"],
            loc=S + u_dir * 0.030 + Vector((0, 0, 0.008)),
            scale=(0.098, 0.092, 0.094), segments=16, ring_count=12,
        ))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(
            f"PonyoSailUpper_{side}", mats["primary_light"],
            pts_u, [0.084, 0.090, 0.082, 0.068, 0.056], n_seg=16,
        ))
        # Coral-red sailor sleeve cuff + twin crisp navy nautical stripes!
        arm_parts.append(ch.build_loft_tube(
            f"PonyoSailCuff_{side}", mats["primary"],
            [E - u_dir * 0.055, E - u_dir * 0.006], [0.066, 0.060], n_seg=16,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"PonyoSailCuffNavyA_{side}", mats["cape"],
            [E - u_dir * 0.044, E - u_dir * 0.034], [0.067, 0.066], n_seg=14,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"PonyoSailCuffNavyB_{side}", mats["cape"],
            [E - u_dir * 0.022, E - u_dir * 0.012], [0.064, 0.063], n_seg=14,
        ))
        # Bare warm forearms & cute chibi hands
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(
            f"PonyoSailForearm_{side}", mats["skin"],
            pts_l, [0.046, 0.044, 0.042, 0.040, 0.039], n_seg=14,
        ))
        # Cute little golden nautical rope wrist bangle
        arm_parts.append(ch.build_loft_tube(
            f"PonyoWristBand_{side}", mats["bronze"],
            [W - cuff_dir * 0.022, W - cuff_dir * 0.008], [0.043, 0.043], n_seg=12,
        ))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"PonyoHandPalm_{side}", hmat, loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"PonyoFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"PonyoFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"PonyoFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_ponyo_sailor_legs(mats):
    """White coastal sailor knee-socks with twin navy top stripes + cute coral-trimmed navy Mary-Jane deck shoes!"""
    leg_parts = []
    leg_parts.append(ch.add_prim("sphere", "PonyoBloomerHip", mats["primary_light"], loc=(0.0, 0.0, 0.58), scale=(0.185, 0.155, 0.115), segments=16, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        # Warm skin upper thigh peeking cleanly beneath flared wave hem
        leg_parts.append(ch.build_loft_tube(f"PonyoThigh_{side}", mats["skin"], [(lx, 0.0, 0.56), (lx, 0.0, 0.41)], [0.088, 0.078], n_seg=16))
        # Crisp seafoam-white sailor knee socks
        leg_parts.append(ch.build_loft_tube(f"PonyoSock_{side}", mats["primary_light"], [(lx, 0.0, 0.41), (lx, 0.0, 0.25), (lx, 0.0, 0.12)], [0.079, 0.072, 0.068], n_seg=16))
        # Twin crisp navy nautical sock top stripes!
        leg_parts.append(ch.add_prim("torus", f"PonyoSockStripeA_{side}", mats["cape"], loc=(lx, 0.0, 0.398), major_radius=0.079, minor_radius=0.010, major_segments=18, minor_segments=6))
        leg_parts.append(ch.add_prim("torus", f"PonyoSockStripeB_{side}", mats["cape"], loc=(lx, 0.0, 0.368), major_radius=0.077, minor_radius=0.010, major_segments=18, minor_segments=6))
        # Cute rounded coastal coral-red deck Mary-Jane shoes w/ white rubber soles & golden ankle-strap buckles!
        leg_parts.append(ch.add_prim("sphere", f"PonyoShoeHeel_{side}", mats["leather"], loc=(lx, 0.005, 0.074), scale=(0.076, 0.086, 0.064), segments=16, ring_count=10))
        leg_parts.append(ch.add_prim("sphere", f"PonyoShoeToe_{side}", mats["leather"], loc=(lx, -0.072, 0.066), scale=(0.078, 0.106, 0.060), segments=16, ring_count=10))
        leg_parts.append(ch.add_prim("cyl", f"PonyoSoleRear_{side}", mats["primary_light"], loc=(lx, 0.002, 0.020), radius=0.078, depth=0.040, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"PonyoSoleFront_{side}", mats["primary_light"], loc=(lx, -0.072, 0.020), radius=0.078, depth=0.040, vertices=18))
        # Mary-Jane strap + gleaming brass buckle
        leg_parts.append(ch.add_prim("torus", f"PonyoShoeStrap_{side}", mats["primary"], loc=(lx, -0.022, 0.118), rot_deg=(18, 0, 0), major_radius=0.070, minor_radius=0.011, major_segments=16, minor_segments=6))
        leg_parts.append(ch.add_prim("sphere", f"PonyoShoeBuckle_{side}", mats["bronze"], loc=(lx + sgn * 0.068, -0.024, 0.118), radius=0.014, segments=10, ring_count=6))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_ponyo_sailor_dress_female():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = ch.create_chibi_materials()
    # Vibrant Ponyo Coastal Sailor palette (100% standard Hero_* materials!)
    roster._set_mat_color(mats["primary"], (0.90, 0.16, 0.14), roughness=0.52, metallic=0.02)       # Vibrant Ponyo coral-vermilion sailor skirt & trims
    roster._set_mat_color(mats["primary_light"], (0.96, 0.99, 0.95), roughness=0.54, metallic=0.02) # Crisp seafoam-cream nautical blouse & collar
    roster._set_mat_color(mats["cape"], (0.08, 0.17, 0.42), roughness=0.50, metallic=0.02)          # Deep coastal navy sailor stripes & ribbon
    roster._set_mat_color(mats["hairband"], (0.92, 0.12, 0.14), roughness=0.34, metallic=0.02)      # Bright coral-crimson red sea-clip
    roster._set_mat_color(mats["leather"], (0.12, 0.22, 0.44), roughness=0.42, metallic=0.04)       # Glossy coastal navy Mary-Jane deck shoes
    roster._set_mat_color(mats["bronze"], (0.98, 0.76, 0.16), roughness=0.22, metallic=0.72)        # Gleaming golden nautical anchor & buttons
    roster._set_mat_color(mats["hair"], (0.74, 0.26, 0.10), roughness=0.38, metallic=0.03)          # Warm copper coastal bob hair
    roster._set_mat_color(mats["eyebrow"], (0.54, 0.18, 0.08), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.28, 0.94, 0.98), roughness=0.12, metallic=0.14)           # Luminous seafoam bubble pearl
    _set_mat_emissive(mats["gem"], (0.26, 0.92, 0.98), 1.15)

    head_obj = ch.build_cute_head_and_face(mats)

    # Silky Warm Copper Coastal Bob Hair (Pass 2: smooth cohesive Ghibli bob-curtain shell — ZERO separated tube grooves!
    # Crown strictly <= HEAD_Z+0.255 so BubbleCrown & ALL hats sit 100% FLUSH!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.185, scale_y=0.96)]
    hair_parts.extend(roster._build_bangs(mats, "parted", 11))
    # Smooth cohesive rounded copper bob back-curtain panel hugging lower back & sides smoothly!
    hair_parts.append(ch.build_contoured_cloth_panel(
        "PonyoSmoothBobShell", mats["hair"],
        [(0.242, HEAD_Z + 0.055), (0.266, HEAD_Z - 0.045), (0.260, HEAD_Z - 0.135), (0.224, HEAD_Z - 0.205)],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.95,
        r_inner_pad=-0.015, thickness=0.038, n_arc=26, hem_round_deg=6.0,
    ))
    # Soft cheek-framing front copper bob curtains curving gently inward around chin!
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"PonyoSailFrontLock_{sgn}", mats["hair"],
            [
                (sgn * 0.202, -0.050, HEAD_Z + 0.088),
                (sgn * 0.248, -0.052, HEAD_Z - 0.035),
                (sgn * 0.244, -0.048, HEAD_Z - 0.130),
                (sgn * 0.202, -0.048, HEAD_Z - 0.192),
            ],
            [0.046, 0.054, 0.050, 0.024], n_seg=12, aspect_y=0.72,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Prominent Cute Tiny Red Sea-Clip perched clearly on left temple ("HeroTiara" + "TiaraGem" — auto-hidden when Bubble Crown is equipped!)
    cx, cy, cz = -0.172, -0.214, HEAD_Z + 0.126
    t_parts = [
        # Sculpted crimson-red seashell hair-clip backing + gleaming golden hairpin clasp bar!
        ch.add_prim("sphere", "PonyoSeaClipShell", mats["hairband"], loc=(cx, cy, cz), rot=(math.radians(-10), math.radians(-16), math.radians(-38)), scale=(0.058, 0.022, 0.046), segments=16, ring_count=10),
        ch.add_prim("cube", "PonyoSeaClipBar", mats["bronze"], loc=(cx - 0.008, cy + 0.004, cz - 0.006), rot=(math.radians(-10), math.radians(-16), math.radians(-38)), scale=(0.094, 0.014, 0.016)),
    ]
    for ri in range(-2, 3):
        t_parts.append(ch.add_prim(
            "sphere", f"PonyoSeaClipRib_{ri}", mats["hairband"],
            loc=(cx + ri * 0.012, cy - 0.012, cz + 0.016 - abs(ri) * 0.005),
            rot=(math.radians(-10), math.radians(-16), math.radians(-38)),
            scale=(0.011, 0.011, 0.026), segments=8, ring_count=6,
        ))
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["primary_light"], loc=(cx + 0.004, cy - 0.018, cz - 0.008), radius=0.017, segments=12, ring_count=8)

    # Coral-Red & Seafoam-Cream Coastal Sailor Dress + White Nautical Square Collar w/ Twin Navy Stripes + Golden Anchor Tie + Bubbly Scalloped Wave Hem!
    t_mesh = [
        ch.build_lathe_shell("PonyoSailNeck", mats["skin"], [(0.068, 1.19), (0.064, 1.12), (0.084, 1.07)], n_seg=18),
        # Crisp seafoam-cream upper sailor blouse bodice (Z=0.80..1.09)
        ch.build_lathe_shell("PonyoSailBlouse", mats["primary_light"], [
            (0.118, 1.092),
            (0.184, 1.032),
            (0.194, 0.920),
            (0.182, 0.805),
        ], n_seg=32, scale_y=0.89),
        # Flared vibrant coral-red coastal sailor skirt (Z=0.40..0.82)
        ch.build_lathe_shell("PonyoSailSkirt", mats["primary"], [
            (0.184, 0.818),
            (0.242, 0.690),
            (0.312, 0.545),
            (0.354, 0.422),
            (0.344, 0.400),
        ], n_seg=36, scale_y=0.89),
        # Crisp seafoam-cream waistband with twin navy nautical stripes & brass sailor buttons!
        ch.build_lathe_shell("PonyoSailWaist", mats["primary_light"], [
            (0.192, 0.848), (0.195, 0.814), (0.196, 0.780),
        ], n_seg=30, scale_y=0.89),
        ch.add_prim("torus", "PonyoWaistNavyTop", mats["cape"], loc=(0.0, 0.0, 0.844), scale=(1.0, 0.89, 0.72), major_radius=0.194, minor_radius=0.010, major_segments=30, minor_segments=8),
        ch.add_prim("torus", "PonyoWaistNavyBot", mats["cape"], loc=(0.0, 0.0, 0.784), scale=(1.0, 0.89, 0.72), major_radius=0.198, minor_radius=0.010, major_segments=30, minor_segments=8),
        # Lower skirt twin navy nautical bands right above the scalloped wave hem!
        ch.add_prim("torus", "PonyoSkirtNavyHi", mats["cape"], loc=(0.0, 0.0, 0.486), scale=(1.0, 0.89, 0.74), major_radius=0.334, minor_radius=0.011, major_segments=34, minor_segments=8),
        ch.add_prim("torus", "PonyoSkirtNavyLo", mats["cape"], loc=(0.0, 0.0, 0.456), scale=(1.0, 0.89, 0.74), major_radius=0.346, minor_radius=0.011, major_segments=34, minor_segments=8),
    ]

    # Twin golden sailor dress buttons on front waistband!
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim("sphere", f"PonyoWaistBtn_{sgn}", mats["bronze"], loc=(sgn * 0.068, -0.176, 0.814), scale=(0.016, 0.010, 0.016), segments=10, ring_count=6))

    # Iconic White Nautical Square Sailor Collar (front V-lapels + wide square back flap!) with TWIN NAVY STRIPES!
    # 1) Front V-cut sailor collar lapels meeting cleanly at chest V (0, -0.188, 0.945)
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.build_loft_tube(f"PonyoCollarFront_{sgn}", mats["primary_light"], [
            (sgn * 0.135, 0.045, 1.078),
            (sgn * 0.145, -0.078, 1.062),
            (sgn * 0.098, -0.168, 1.008),
            (sgn * 0.016, -0.188, 0.942),
        ], [0.036, 0.038, 0.034, 0.022], n_seg=10, aspect_y=0.45))
        # Twin crisp navy stripes hugging the outer edge of each front V-lapel!
        for st_i, (r_off, z_off) in enumerate([(0.010, 0.008), (0.022, -0.004)]):
            t_mesh.append(ch.build_loft_tube(f"PonyoCollarFStripe_{sgn}_{st_i}", mats["cape"], [
                (sgn * (0.148 + r_off), 0.040, 1.076 + z_off),
                (sgn * (0.158 + r_off), -0.082, 1.058 + z_off),
                (sgn * (0.106 + r_off), -0.174, 1.002 + z_off),
                (sgn * (0.024 + r_off * 0.5), -0.194, 0.940 + z_off),
            ], [0.0075] * 4, n_seg=8, aspect_y=0.55))

    # 2) Crisp White Square Nautical Back Sailor Flap draping neatly across upper back (Z=0.90..1.08, Y=0.148..0.205)
    t_mesh.append(ch.build_contoured_cloth_panel(
        "PonyoSquareBackFlap", mats["primary_light"],
        [(0.168, 1.072), (0.188, 1.015), (0.198, 0.955), (0.196, 0.895)],
        ang_start_deg=134.0, ang_end_deg=226.0, scale_y=0.92,
        r_inner_pad=0.006, thickness=0.016, n_arc=14, hem_round_deg=2.0,
    ))
    # Twin Crisp Navy Stripes framing all 3 outer edges (Bottom + Left + Right) of the square nautical back collar!
    for st_i, inset in enumerate([0.008, 0.028]):
        z_bot = 0.898 + inset
        ang_l = 136.0 + inset * 140.0
        ang_r = 224.0 - inset * 140.0
        # Bottom horizontal navy stripe across square back collar
        b_pts = []
        for k in range(11):
            ad = ang_l + (ang_r - ang_l) * (k / 10.0)
            ar = math.radians(ad)
            b_pts.append((math.sin(ar) * 0.214, -math.cos(ar) * 0.214 * 0.92, z_bot))
        t_mesh.append(ch.build_loft_tube(f"PonyoBackStripeBot_{st_i}", mats["cape"], b_pts, [0.0075] * len(b_pts), n_seg=8))
        # Left & right vertical navy stripes along square back collar sides
        for side_ang, stag in [(ang_l, "L"), (ang_r, "R")]:
            ar = math.radians(side_ang)
            s_pts = [
                (math.sin(ar) * 0.188, -math.cos(ar) * 0.188 * 0.92, 1.062),
                (math.sin(ar) * 0.206, -math.cos(ar) * 0.206 * 0.92, 0.985),
                (math.sin(ar) * 0.214, -math.cos(ar) * 0.214 * 0.92, z_bot),
            ]
            t_mesh.append(ch.build_loft_tube(f"PonyoBackStripeSide_{stag}_{st_i}", mats["cape"], s_pts, [0.0075] * 3, n_seg=8))

    # 3) Golden Anchor Ribbon Tie pinned proudly at the V-neck center (0.0, -0.195, 0.946)!
    ax, ay, az = 0.0, -0.198, 0.946
    t_mesh.extend([
        # Crisp coral-red sailor bow + fluttering navy-tipped ribbon tails!
        ch.add_prim("sphere", "PonyoTieKnot", mats["primary"], loc=(ax, ay, az), scale=(0.032, 0.020, 0.028), segments=12, ring_count=8),
    ])
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim("sphere", f"PonyoTieWing_{sgn}", mats["primary"], loc=(ax + sgn * 0.052, ay + 0.004, az + 0.004), rot=(0, math.radians(-sgn * 14), math.radians(sgn * 14)), scale=(0.048, 0.018, 0.032), segments=12, ring_count=8))
        t_mesh.append(ch.build_loft_tube(f"PonyoTieTail_{sgn}", mats["cape"], [
            (ax + sgn * 0.018, ay - 0.004, az - 0.016),
            (ax + sgn * 0.038, ay - 0.010, az - 0.068),
            (ax + sgn * 0.048, ay - 0.010, az - 0.118),
        ], [0.017, 0.019, 0.011], n_seg=8, aspect_y=0.38))
    # Prominent Gleaming Sculpted GOLDEN ANCHOR pinned right over the ribbon knot!
    t_mesh.extend([
        ch.add_prim("torus", "PonyoAnchorRing", mats["bronze"], loc=(ax, ay - 0.018, az + 0.026), rot=(math.radians(90), 0, 0), major_radius=0.013, minor_radius=0.0045, major_segments=14, minor_segments=6),
        ch.add_prim("cyl", "PonyoAnchorShank", mats["bronze"], loc=(ax, ay - 0.018, az - 0.014), radius=0.006, depth=0.072, vertices=10),
        ch.add_prim("cyl", "PonyoAnchorStock", mats["bronze"], loc=(ax, ay - 0.018, az + 0.008), rot=(0, math.radians(90), 0), radius=0.0055, depth=0.044, vertices=10),
        ch.build_loft_tube("PonyoAnchorFlukes", mats["bronze"], [
            (-0.034, ay - 0.018, az - 0.030),
            (-0.022, ay - 0.018, az - 0.050),
            (0.000, ay - 0.018, az - 0.056),
            (0.022, ay - 0.018, az - 0.050),
            (0.034, ay - 0.018, az - 0.030),
        ], [0.009, 0.007, 0.008, 0.007, 0.009], n_seg=8),
        # Tiny glowing aqua sea-pearl gem at anchor center
        ch.add_prim("sphere", "PonyoAnchorPearl", mats["gem"], loc=(ax, ay - 0.025, az - 0.012), radius=0.010, segments=10, ring_count=6),
    ])

    # 4) Bubbly Scalloped Wave Hem ringing 360-deg around bottom of skirt (Z=0.39..0.43)!
    n_waves = 18
    for wi in range(n_waves):
        ang = (wi / float(n_waves)) * math.tau
        wx = math.cos(ang) * 0.354
        wy = math.sin(ang) * 0.354 * 0.89
        # Plump scalloped seafoam-cream wave-crest lobe
        t_mesh.append(ch.add_prim(
            "sphere", f"PonyoWaveScallop_{wi}", mats["primary_light"],
            loc=(wx, wy, 0.402), scale=(0.056, 0.048, 0.044), segments=12, ring_count=8,
        ))
        # Alternating luminous aqua sea-bubble pearls & golden droplets nestled on the wave crests!
        if wi % 2 == 0:
            t_mesh.append(ch.add_prim(
                "sphere", f"PonyoWaveBubble_{wi}", mats["gem"] if (wi % 4 == 0) else mats["bronze"],
                loc=(math.cos(ang) * 0.378, math.sin(ang) * 0.378 * 0.89, 0.418),
                radius=0.015, segments=10, ring_count=6,
            ))

    # Cute rear sailor waist bow tied cleanly on lower back (Z=0.80, safely BELOW square back collar Z>=0.895!)
    t_mesh.append(ch.add_prim("sphere", "PonyoBackBowKnot", mats["primary_light"], loc=(0.0, 0.190, 0.802), scale=(0.040, 0.028, 0.034), segments=12, ring_count=8))
    for sgn in (-1.0, 1.0):
        t_mesh.append(ch.add_prim("sphere", f"PonyoBackBowLoop_{sgn}", mats["primary_light"], loc=(sgn * 0.076, 0.204, 0.806), rot=(math.radians(-8), math.radians(-sgn * 14), math.radians(sgn * 12)), scale=(0.064, 0.028, 0.042), segments=12, ring_count=8))
        t_mesh.append(ch.build_loft_tube(f"PonyoBackBowTail_{sgn}", mats["primary_light"], [
            (sgn * 0.022, 0.200, 0.785), (sgn * 0.058, 0.236, 0.695), (sgn * 0.078, 0.268, 0.605),
        ], [0.024, 0.028, 0.016], n_seg=8, aspect_y=0.40))

    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Pass 2: Omit HeroCape so the crisp WHITE NAUTICAL SQUARE SAILOR BACK COLLAR w/ TWIN NAVY STRIPES shines 100% unobstructed!
    arms_obj = _build_ponyo_sailor_arms(mats)
    legs_obj = _build_ponyo_sailor_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": None, "cape_border": None, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_female", "PonyoSailorDress.glb", "Ghibli_PonyoSailorDress_AO")


# ===========================================================================
# 6. assets/models/heroes_male/HakuShrineKimono.glb — 24th Male Outfit
#    Crisp ivory & river-teal Studio Ghibli Spirit Shrine kimono tunic,
#    flowing pleated indigo-teal hakama trousers, jade dragon-scale obi sash,
#    brass cord clasp & sleek dark river-guardian bob hair (21 anims!)
# ===========================================================================
def _build_haku_kimono_arms(mats):
    """Graceful crisp ivory shrine kimono sleeves with river-teal inner cuffs & golden brocade trim + bare hands."""
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        u_dir = (E - S).normalized()
        cuff_dir = (W - E).normalized()

        # Structured ivory kimono shoulder & draped wide upper sleeve
        arm_parts.append(ch.add_prim("sphere", f"HakuShrShoulder_{side}", mats["primary"], loc=S, scale=(0.088, 0.082, 0.084), segments=14, ring_count=10))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(ch.build_loft_tube(f"HakuShrUpperSleeve_{side}", mats["primary"], pts_u, [0.082, 0.086, 0.084, 0.082, 0.078], n_seg=16))
        # Flared traditional kimono forearm drape ending cleanly at 3/4 cuff!
        mid_fore = E.lerp(W, 0.66)
        arm_parts.append(ch.build_loft_tube(
            f"HakuShrLowerSleeve_{side}", mats["primary"],
            [E, E.lerp(mid_fore, 0.5), mid_fore],
            [0.078, 0.082, 0.086], n_seg=16,
        ))
        # River-teal kimono sleeve lining cuff & gleaming golden brocade band!
        arm_parts.append(ch.build_loft_tube(
            f"HakuShrCuffTeal_{side}", mats["primary_light"],
            [mid_fore - cuff_dir * 0.018, mid_fore + cuff_dir * 0.016],
            [0.088, 0.082], n_seg=16,
        ))
        arm_parts.append(ch.build_loft_tube(
            f"HakuShrCuffGold_{side}", mats["bronze"],
            [mid_fore - cuff_dir * 0.024, mid_fore - cuff_dir * 0.012],
            [0.089, 0.090], n_seg=14,
        ))
        # Snug river-teal wrist under-guard + bare warm wrist & chibi hands
        arm_parts.append(ch.build_loft_tube(
            f"HakuShrWristSkin_{side}", mats["skin"],
            [mid_fore, mid_fore.lerp(W, 0.55), W],
            [0.045, 0.043, 0.041], n_seg=14,
        ))
        H_ctr = W + cuff_dir * 0.036
        hmat = mats["skin"]
        arm_parts.append(ch.add_prim("sphere", f"HakuHandPalm_{side}", hmat, loc=H_ctr, scale=(0.045, 0.039, 0.047), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(ch.build_loft_tube(f"HakuFIdx_{side}", hmat, [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(ch.build_loft_tube(f"HakuFMid_{side}", hmat, [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(ch.build_loft_tube(f"HakuFThb_{side}", hmat, [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    return ch.join_parts(arm_parts, "HeroArmsHands")


def _build_haku_hakama_legs(mats):
    """Flowing pleated wide indigo-teal hakama trousers over crisp ivory tabi socks & dark cedar-strap shrine zori sandals!"""
    leg_parts = []
    # Seamless indigo-teal hakama pelvis bridge
    leg_parts.append(ch.add_prim("sphere", "HakuHakamaHip", mats["cape"], loc=(0.0, 0.0, 0.62), scale=(0.205, 0.175, 0.115), segments=18, ring_count=10))
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.110
        # Wide flowing pleated indigo-teal hakama trouser leg (flaring gracefully down to ankle cuff Z=0.22!)
        leg_parts.append(ch.build_loft_tube(
            f"HakuHakamaLeg_{side}", mats["cape"],
            [(lx, 0.0, 0.66), (lx, 0.0, 0.48), (lx, 0.0, 0.32), (lx, 0.0, 0.22)],
            [0.118, 0.128, 0.122, 0.104], n_seg=18,
        ))
        # Sculpted vertical hakama knife-pleat ridges on front & back of each wide leg!
        for p_ang in (-26.0, 0.0, 26.0, 154.0, 180.0, 206.0):
            ar = math.radians(p_ang)
            leg_parts.append(ch.build_loft_tube(
                f"HakuHakamaPleat_{side}_{int(p_ang)}", mats["cape"],
                [
                    (lx + math.sin(ar) * 0.114, -math.cos(ar) * 0.114, 0.64),
                    (lx + math.sin(ar) * 0.128, -math.cos(ar) * 0.128, 0.44),
                    (lx + math.sin(ar) * 0.108, -math.cos(ar) * 0.108, 0.23),
                ],
                [0.016, 0.018, 0.015], n_seg=6,
            ))
        # Subtle river-teal silk piping around bottom hakama hem!
        leg_parts.append(ch.add_prim("torus", f"HakuHakamaHem_{side}", mats["primary_light"], loc=(lx, 0.0, 0.222), major_radius=0.104, minor_radius=0.012, major_segments=20, minor_segments=6))
        # Crisp ivory shrine tabi socks peeking cleanly above traditional zori sandals!
        leg_parts.append(ch.build_loft_tube(f"HakuTabiAnkle_{side}", mats["primary"], [(lx, 0.0, 0.225), (lx, -0.006, 0.095)], [0.072, 0.070], n_seg=16))
        leg_parts.append(ch.add_prim("sphere", f"HakuTabiFoot_{side}", mats["primary"], loc=(lx, -0.068, 0.072), scale=(0.072, 0.104, 0.056), segments=16, ring_count=10))
        # Dark lacquered shrine zori sandal sole + river-teal V-thong strap!
        leg_parts.append(ch.add_prim("cyl", f"HakuZoriRear_{side}", mats["leather"], loc=(lx, 0.002, 0.022), radius=0.078, depth=0.044, vertices=18))
        leg_parts.append(ch.add_prim("cyl", f"HakuZoriFront_{side}", mats["leather"], loc=(lx, -0.072, 0.022), radius=0.078, depth=0.044, vertices=18))
        leg_parts.append(ch.build_loft_tube(f"HakuZoriStrapL_{side}", mats["primary_light"], [(lx, -0.122, 0.082), (lx - 0.068, -0.036, 0.080)], [0.012, 0.012], n_seg=8))
        leg_parts.append(ch.build_loft_tube(f"HakuZoriStrapR_{side}", mats["primary_light"], [(lx, -0.122, 0.082), (lx + 0.068, -0.036, 0.080)], [0.012, 0.012], n_seg=8))
    return ch.join_parts(leg_parts, "HeroLegsBoots")


def build_haku_shrine_kimono_male():
    ch.clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = rboy.create_boy_materials()
    # Crisp Spirit Shrine Ivory + River-Teal + Pleated Indigo-Teal Hakama + Brass Clasp (100% standard Hero_* mats!)
    roster._set_mat_color(mats["primary"], (0.98, 0.97, 0.92), roughness=0.54, metallic=0.02)       # Crisp sacred shrine ivory kimono tunic
    roster._set_mat_color(mats["primary_light"], (0.12, 0.60, 0.56), roughness=0.44, metallic=0.05) # Luminous river-teal jade dragon-scale obi & collar
    roster._set_mat_color(mats["cape"], (0.07, 0.20, 0.38), roughness=0.52, metallic=0.03)          # Deep indigo-teal pleated hakama
    roster._set_mat_color(mats["leather"], (0.16, 0.20, 0.26), roughness=0.56, metallic=0.04)       # Lacquered river-slate zori sandals
    roster._set_mat_color(mats["bronze"], (0.96, 0.74, 0.18), roughness=0.20, metallic=0.72)        # Burnished shrine brass cord clasp & trim
    roster._set_mat_color(mats["hair"], (0.08, 0.16, 0.19), roughness=0.38, metallic=0.04)          # Sleek dark river-guardian pine-charcoal bob hair
    roster._set_mat_color(mats["eyebrow"], (0.07, 0.13, 0.15), roughness=0.44, metallic=0.02)
    roster._set_mat_color(mats["gem"], (0.20, 0.96, 0.86), roughness=0.12, metallic=0.14)           # Glowing spirit-river jade pearl
    _set_mat_emissive(mats["gem"], (0.18, 0.94, 0.84), 1.20)

    head_obj = rboy.build_chibi_boy_head_and_face(mats)

    # Silky Sleek Dark River-Guardian Bob Hair (Pass 2: smooth cohesive bob curtain shell — ZERO separated tube grooves!
    # Crown strictly <= HEAD_Z+0.255 so Bubble Crown & ALL hats sit 100% FLUSH!)
    hair_parts = [roster._build_base_hair_cap(mats, back_drop=0.205, scale_y=0.96)]
    hair_parts.extend(roster._build_bangs(mats, "swept", 11))
    hair_parts.append(ch.build_contoured_cloth_panel(
        "HakuSmoothBobShell", mats["hair"],
        [(0.242, HEAD_Z + 0.055), (0.254, HEAD_Z - 0.055), (0.244, HEAD_Z - 0.155), (0.214, HEAD_Z - 0.228)],
        ang_start_deg=86.0, ang_end_deg=274.0, scale_y=0.95,
        r_inner_pad=-0.015, thickness=0.036, n_arc=26, hem_round_deg=5.0,
    ))
    for sgn in (-1.0, 1.0):
        hair_parts.append(ch.build_loft_tube(
            f"HakuShrSideBlade_{sgn}", mats["hair"],
            [
                (sgn * 0.205, -0.045, HEAD_Z + 0.085),
                (sgn * 0.240, -0.052, HEAD_Z - 0.065),
                (sgn * 0.210, -0.050, HEAD_Z - 0.218),
            ],
            [0.048, 0.052, 0.020], n_seg=12, aspect_y=0.68,
        ))
    hair_obj = ch.join_parts(hair_parts, "HeroHair")

    # Serene brass-and-jade shrine brow circlet ("HeroTiara" + "TiaraGem" — auto-hidden when Bubble Crown is equipped!)
    t_parts = [
        ch.build_loft_tube("HakuShrBrowBand", mats["bronze"], [
            (math.sin(a) * 0.244, -math.cos(a) * 0.228, HEAD_Z + 0.138)
            for a in [math.radians(-108 + 216 * i / 16.0) for i in range(17)]
        ], [0.012] * 17, n_seg=8, aspect_y=0.55),
        ch.add_prim("sphere", "HakuShrBrowSetting", mats["bronze"], loc=(0.0, -0.234, HEAD_Z + 0.142), scale=(0.032, 0.014, 0.028), segments=12, ring_count=8),
    ]
    tiara_obj = ch.join_parts(t_parts, "HeroTiara")
    gem_obj = ch.add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, -0.244, HEAD_Z + 0.142), scale=(0.018, 0.012, 0.022), segments=12, ring_count=8)

    # Crisp Ivory & River-Teal Spirit Shrine Kimono Tunic + Jade Dragon-Scale Obi Sash + Brass Cord Clasp + Pleated Indigo-Teal Hakama Waist!
    t_mesh = [
        ch.build_lathe_shell("HakuShrNeck", mats["skin"], [(0.070, 1.19), (0.066, 1.12), (0.086, 1.07)], n_seg=18),
        # Crisp sacred ivory shrine kimono upper tunic (Z=0.78..1.095)
        ch.build_lathe_shell("HakuShrKimonoTop", mats["primary"], [
            (0.122, 1.095),
            (0.194, 1.032),
            (0.204, 0.915),
            (0.198, 0.805),
            (0.200, 0.770),
        ], n_seg=32, scale_y=0.89),
        # Layered River-Teal & Gold-Piped Traditional Y-Wrap Kimono Collar (Left-over-Right!)
        ch.build_loft_tube("HakuShrInnerTealL", mats["primary_light"], [
            (-0.114, -0.018, 1.094), (-0.070, -0.156, 1.038), (0.044, -0.190, 0.910), (0.088, -0.184, 0.835),
        ], [0.028, 0.032, 0.030, 0.024], n_seg=10, aspect_y=0.55),
        ch.build_loft_tube("HakuShrInnerTealR", mats["primary_light"], [
            (0.114, -0.018, 1.094), (0.070, -0.156, 1.038), (-0.012, -0.186, 0.945),
        ], [0.028, 0.032, 0.028], n_seg=10, aspect_y=0.55),
        # Crisp golden brocade kimono lapel trim accent along the overlapping edge!
        ch.build_loft_tube("HakuShrCollarGold", mats["bronze"], [
            (-0.095, -0.115, 1.064), (-0.025, -0.188, 0.985), (0.066, -0.194, 0.855),
        ], [0.010, 0.010, 0.009], n_seg=8),
        # Indigo-Teal Pleated Hakama Upper Waist Skirt & Apron Wrap (Z=0.51..0.755, blending seamlessly into pleated hakama legs!)
        ch.build_lathe_shell("HakuShrHakamaUpper", mats["cape"], [
            (0.210, 0.755),
            (0.240, 0.675),
            (0.276, 0.575),
            (0.288, 0.505),
        ], n_seg=34, scale_y=0.90),
        # Wide Jade Dragon-Scale Obi Sash wrapping waist cleanly (Z=0.735..0.855)!
        ch.build_lathe_shell("HakuShrObiBase", mats["primary_light"], [
            (0.204, 0.856),
            (0.214, 0.818),
            (0.218, 0.775),
            (0.214, 0.734),
        ], n_seg=32, scale_y=0.89),
        ch.add_prim("torus", "HakuShrObiRimTop", mats["bronze"], loc=(0.0, 0.0, 0.854), scale=(1.0, 0.89, 0.72), major_radius=0.206, minor_radius=0.009, major_segments=30, minor_segments=8),
        ch.add_prim("torus", "HakuShrObiRimBot", mats["bronze"], loc=(0.0, 0.0, 0.736), scale=(1.0, 0.89, 0.72), major_radius=0.215, minor_radius=0.009, major_segments=30, minor_segments=8),
        # Twisted Golden Brass Obijime Waist Cord encircling center of the jade dragon-scale obi!
        ch.add_prim("torus", "HakuShrBrassCord", mats["bronze"], loc=(0.0, 0.0, 0.796), scale=(1.0, 0.89, 0.88), major_radius=0.220, minor_radius=0.014, major_segments=32, minor_segments=8),
        # Ornate Sculpted Brass Cord Clasp (Obidome) with glowing spirit-jade dragon pearl centerpiece!
        ch.add_prim("cube", "HakuShrBrassClaspFrame", mats["bronze"], loc=(0.0, -0.205, 0.796), scale=(0.088, 0.024, 0.056)),
        ch.add_prim("torus", "HakuShrBrassClaspHalo", mats["bronze"], loc=(0.0, -0.214, 0.796), rot=(math.radians(90), 0, 0), major_radius=0.028, minor_radius=0.007, major_segments=18, minor_segments=8),
        ch.add_prim("sphere", "HakuShrClaspJadeOrb", mats["gem"], loc=(0.0, -0.218, 0.796), scale=(0.024, 0.014, 0.024), segments=14, ring_count=8),
        # Structured Ceremonial Rear Jade Obi Knot (Kaku-obi!) tucked neatly on lower back (Z=0.795)
        ch.add_prim("cube", "HakuShrObiBackBox", mats["primary_light"], loc=(0.0, 0.216, 0.796), rot=(math.radians(8), 0, 0), scale=(0.145, 0.056, 0.105)),
        ch.add_prim("cube", "HakuShrObiBackTie", mats["bronze"], loc=(0.0, 0.236, 0.796), rot=(math.radians(8), 0, 0), scale=(0.044, 0.032, 0.112)),
    ]

    # Sculpted Raised Jade Dragon-Scale Pattern Wrapping Front & Sides of the Obi Sash!
    for row_i, (rz_s, ang_off) in enumerate([(0.822, 0.0), (0.770, 11.0)]):
        for si in range(13):
            ad = -112.0 + si * 18.6 + ang_off
            if abs(ad) < 16.0:
                continue  # Keep center clear for brass cord clasp!
            ar = math.radians(ad)
            sr = 0.220
            sx = math.sin(ar) * sr
            sy = -math.cos(ar) * sr * 0.89
            t_mesh.append(ch.add_prim(
                "sphere", f"HakuObiScale_{row_i}_{si}", mats["bronze"] if (si + row_i) % 3 == 0 else mats["primary_light"],
                loc=(sx, sy, rz_s), rot=(0, math.radians(45), ar),
                scale=(0.020, 0.011, 0.020), segments=8, ring_count=6,
            ))

    # Crisp Sculpted Vertical Knife-Pleat Ridges cascading down front & back of the indigo-teal hakama waist!
    for p_deg in (-46.0, -24.0, -8.0, 8.0, 24.0, 46.0, 146.0, 168.0, 192.0, 214.0):
        ar = math.radians(p_deg)
        t_mesh.append(ch.build_loft_tube(
            f"HakuWaistPleat_{int(p_deg)}", mats["cape"],
            [
                (math.sin(ar) * 0.215, -math.cos(ar) * 0.215 * 0.90, 0.735),
                (math.sin(ar) * 0.252, -math.cos(ar) * 0.252 * 0.90, 0.635),
                (math.sin(ar) * 0.288, -math.cos(ar) * 0.288 * 0.90, 0.515),
            ],
            [0.014, 0.017, 0.018], n_seg=6,
        ))

    # Two graceful flowing golden-trimmed ivory/jade shrine sash streamers hanging from brass clasp!
    for sgn, ang_a, ang_b in [(-1.0, -22.0, -10.0), (1.0, 10.0, 22.0)]:
        t_mesh.append(ch.build_contoured_cloth_panel(
            f"HakuShrSashTail_{sgn}", mats["primary_light"],
            [(0.220, 0.745), (0.254, 0.655), (0.286, 0.555)],
            ang_start_deg=ang_a, ang_end_deg=ang_b, scale_y=0.90,
            r_inner_pad=0.002, thickness=0.012, n_arc=5,
        ))

    # Subtle river-teal shrine kimono collar wrapping cleanly around back neckline too!
    t_mesh.append(ch.add_prim("torus", "HakuShrBackNeckCollar", mats["primary_light"], loc=(0.0, 0.008, 1.088), scale=(1.0, 0.90, 0.78), major_radius=0.128, minor_radius=0.022, major_segments=26, minor_segments=10))
    torso_obj = ch.join_parts(t_mesh, "HeroTorso")
    # Pass 2: Omit boxy HeroCape so crisp sacred ivory kimono back & ceremonial jade obi knot shine cleanly!
    arms_obj = _build_haku_kimono_arms(mats)
    legs_obj = _build_haku_hakama_legs(mats)

    mesh_objs = {
        "head": head_obj, "hair": hair_obj, "braids": None,
        "tiara": tiara_obj, "gem": gem_obj, "torso": torso_obj,
        "cape": None, "cape_border": None, "arms": arms_obj, "legs": legs_obj,
    }
    _export_hero_outfit(mesh_objs, "heroes_male", "HakuShrineKimono.glb", "Ghibli_HakuShrineKimono_AO")


# ===========================================================================
# 7. assets/models/custom/chicken_outfit_koi_kigurumi.glb — 14th Plush Chicken Costume
#    Sunset Koi / Goldfish Kigurumi onesie in warm coral-orange & cream scalloped
#    belly scales, cute plush fish-cheek hood fins, fluttering dorsal & side finlets
#    & wide fan tail cuff (full crown cover so comb NEVER pokes through!)
# ===========================================================================
def _build_koi_kigurumi_shell(name, mat_coral, mat_cream, mat_crimson, z_min=0.245, z_max=1.105, dr_fn=None, segs=72, rings=48, solid_thick=0.022):
    """Multi-material Sunset Koi plush onesie shell with clean face, wing & rear tail openings (ZERO z-fighting!)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    obj.data.materials.append(mat_coral)    # 0: sunset coral-orange fleece
    obj.data.materials.append(mat_cream)    # 1: pearl-cream front belly
    obj.data.materials.append(mat_crimson)  # 2: vibrant koi calico spots!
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
        dx = abs(pt.x) / 0.165
        dz = abs(pt.z - 0.440) / 0.130
        return (dx * dx + dz * dz) - 1.0

    def koi_mat_index(_pt):
        # Pass 2: Pure uniform vibrant sunset coral-orange shell (ZERO pixelated quad stair-stepping!
        # Cream belly oval & organic crimson koi calico spots are sculpted as smooth contoured plush patches!)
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
            quads.append((ri, si, ri, sn, ri + 1, sn, ri + 1, si, koi_mat_index(center)))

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
        _apply_mods(obj)
        gcw.set_smooth(obj)
    return obj


def _add_scalloped_plush_fin(name, mat, spine_pts, sweep_vecs, thickness=0.016, n_v=6, scallop_freq=4.0, scallop_amp=0.10):
    """Build a lush, softly rounded & gently scalloped translucent koi fin (ZERO sharp polygonal trapezoid corners!)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_u = len(spine_pts)
    grid = []
    for iu in range(n_u):
        u = iu / float(max(1, n_u - 1))
        # Smooth rounded bell envelope tapering softly to zero at BOTH ends so corners are organically curved!
        env = math.sin(u * math.pi) ** 0.48
        scallop = 1.0 + scallop_amp * math.sin(u * math.pi * scallop_freq)
        p0 = Vector(spine_pts[iu])
        wv = Vector(sweep_vecs[iu]) * (env * scallop)
        row = []
        for iv in range(n_v + 1):
            v = iv / float(n_v)
            flutter = math.sin(u * math.pi * 2.5 + v * 2.0) * 0.012 * (v * v)
            p = p0 + wv * v + Vector((flutter, 0.0, 0.0))
            row.append(bm.verts.new(p))
        grid.append(row)
    for iu in range(n_u - 1):
        for iv in range(n_v):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    if thickness > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
        _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def _add_egg_calico_spot(name, mat, t_center, ang_center, rx_ang=0.34, rz_t=0.14, dr_pad=0.056):
    """Sculpt a silky-smooth contoured organic koi calico spot hugging chicken_royal egg surface (ZERO jagged quads!)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_seg = 24
    n_rings = 4
    c_pt = cfo.chicken_egg_pt(t_center, ang_center, dr=dr_pad + 0.008)
    v_ctr = bm.verts.new(c_pt)
    rings = []
    for ri in range(1, n_rings + 1):
        rf = ri / float(n_rings)
        ring = []
        for si in range(n_seg):
            a = (si / float(n_seg)) * math.tau
            wob = 1.0 + 0.14 * math.sin(a * 2.0 + 0.6) + 0.08 * math.cos(a * 3.0)
            t_cur = max(0.14, min(0.92, t_center + math.sin(a) * rz_t * rf * wob))
            ang_cur = ang_center + math.cos(a) * rx_ang * rf * wob
            dr_cur = dr_pad + 0.008 * math.cos(rf * math.pi * 0.5)
            ring.append(bm.verts.new(cfo.chicken_egg_pt(t_cur, ang_cur, dr=dr_cur)))
        rings.append(ring)
    for si in range(n_seg):
        sn = (si + 1) % n_seg
        bm.faces.new((v_ctr, rings[0][si], rings[0][sn]))
    for ri in range(n_rings - 1):
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            bm.faces.new((rings[ri][si], rings[ri + 1][si], rings[ri + 1][sn], rings[ri][sn]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.010
    sol.offset = -0.3
    _apply_mods(obj)
    gcw.set_smooth(obj)
    return obj


def build_chicken_koi_kigurumi():
    gcw.clear_scene()
    coral = gcw.gmat("ChKoi_CoralPlush", (0.96, 0.28, 0.08), roughness=0.72)
    cream = gcw.gmat("ChKoi_CreamBelly", (0.99, 0.96, 0.88), roughness=0.72)
    gold = gcw.gmat("ChKoi_GoldScale", (0.99, 0.70, 0.14), roughness=0.58, coat=0.18)
    crimson = gcw.gmat("ChKoi_CrimsonSpot", (0.84, 0.10, 0.08), roughness=0.72)
    fin_veil = _make_translucent_mat(
        "ChKoi_FinVeil", (1.00, 0.58, 0.26), alpha=0.68, roughness=0.14, coat=0.48,
        emission_srgb=(1.00, 0.62, 0.28), emission_strength=0.38,
    )
    eye_w = gcw.gmat("ChKoi_HoodEyeW", (0.99, 0.99, 0.98), roughness=0.20, coat=0.35)
    eye_p = gcw.gmat("ChKoi_HoodEyeP", (0.08, 0.09, 0.12), roughness=0.14, coat=0.48)
    blush = gcw.gmat("ChKoi_HoodBlush", (1.00, 0.50, 0.56), roughness=0.56)

    parts = []

    def dr_koi(v, _ang):
        return 0.038 + 0.022 * math.sin(v * math.pi)

    # 1. Smooth Sunset Coral-Orange Koi Kigurumi Plush Shell (snapped face oval + wing openings + rear tail window!)
    parts.append(_build_koi_kigurumi_shell(
        "KoiKigurumiOnesie", coral, cream, crimson,
        z_min=0.245, z_max=1.105, dr_fn=dr_koi, segs=72, rings=48, solid_thick=0.022,
    ))
    # Plush cream face collar, coral ribbed bottom hem & plush cream wing cuffs!
    parts.append(cfo.build_face_window_collar("KoiFaceRim", cream, radius=0.044, z_min=0.245, z_max=1.105, dr_fn=dr_koi))
    parts.append(cfo.build_body_ring_torus("KoiBottomHem", coral, z_center=0.256, rad_tube=0.036, dr=0.048, n_u=52))
    parts.extend(cfo.build_wing_cuffs("KoiWingCuff", cream, radius=0.044, dr_side=0.046))

    # Silky-Smooth Organic Contoured Crimson Koi Calico Spots hugging outer solidified onesie surface (dr=0.074, ZERO jagged edges!)
    parts.append(_add_egg_calico_spot("KoiCalicoSpotL", crimson, t_center=0.68, ang_center=math.radians(122), rx_ang=0.44, rz_t=0.14, dr_pad=0.073))
    parts.append(_add_egg_calico_spot("KoiCalicoSpotR", crimson, t_center=0.49, ang_center=math.radians(56), rx_ang=0.46, rz_t=0.14, dr_pad=0.076))
    parts.append(_add_egg_calico_spot("KoiCalicoSpotLow", gold, t_center=0.35, ang_center=math.radians(130), rx_ang=0.34, rz_t=0.10, dr_pad=0.072))

    # 2. Seamless Full-Coverage Plush Sunset Koi Hood Crown Dome (Pass 2: widened smoothly to eliminate neck crease,
    #    reaching Z_max=1.308m -> 100% ENCLOSES 3-lobe red comb at Z_max=1.248!)
    parts.append(gcw.add_prim("sphere", "KoiHoodCrownDome", coral, loc=(0.0, -0.015, 0.995), scale=(0.332, 0.322, 0.312), segments=36, ring_count=22))
    # Cute crimson calico forehead crown spot on hood
    parts.append(gcw.add_prim("sphere", "KoiHoodCrownSpot", crimson, loc=(0.0, -0.100, 1.268), scale=(0.118, 0.105, 0.042), segments=18, ring_count=10))

    # Adorable Chiikawa-style Plush Koi Hood Eyes & Rosy Cheeks perched cleanly on upper hood brow (Z~1.17, safely ABOVE face opening!)
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.add_prim("sphere", f"KoiHoodEyeW_{stag}", eye_w, loc=(sgn * 0.148, -0.246, 1.158), scale=(0.058, 0.036, 0.058), segments=16, ring_count=10))
        parts.append(gcw.add_prim("sphere", f"KoiHoodEyeP_{stag}", eye_p, loc=(sgn * 0.158, -0.272, 1.160), scale=(0.033, 0.022, 0.037), segments=14, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"KoiHoodEyeSpark_{stag}", eye_w, loc=(sgn * 0.150, -0.290, 1.172), radius=0.011, segments=8, ring_count=6))
        parts.append(gcw.add_prim("sphere", f"KoiHoodBlush_{stag}", blush, loc=(sgn * 0.212, -0.228, 1.112), scale=(0.040, 0.022, 0.025), segments=10, ring_count=8))

    # 3. Cute Plush Fish-Cheek Hood Fins sprouting cheerfully from BOTH sides of the koi hood!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.add_prim(
            "sphere", f"KoiCheekFinBase_{stag}", coral,
            loc=(sgn * 0.352, -0.022, 1.072), rot_deg=(8, sgn * -28, sgn * 18),
            scale=(0.120, 0.044, 0.080), segments=18, ring_count=12,
        ))
        parts.append(gcw.add_prim(
            "sphere", f"KoiCheekFinTip_{stag}", fin_veil,
            loc=(sgn * 0.448, 0.018, 1.100), rot_deg=(10, sgn * -24, sgn * 24),
            scale=(0.098, 0.022, 0.074), segments=16, ring_count=10,
        ))
        parts.append(gcw.add_prim(
            "torus", f"KoiCheekFinTrim_{stag}", gold,
            loc=(sgn * 0.332, -0.030, 1.070), rot_deg=(0, sgn * 72, sgn * 16),
            major_radius=0.070, minor_radius=0.014, major_segments=16, minor_segments=8,
        ))

    # 4. Smooth Pillowy Cream Belly Patch (ZERO jagged pixel edges!) + Cream & Sunset-Gold Scalloped Plush Belly Scales!
    parts.append(gcw.add_prim("sphere", "KoiCreamBellyPatch", cream, loc=(0.0, -0.432, 0.398), rot_deg=(-14, 0, 0), scale=(0.206, 0.052, 0.132), segments=26, ring_count=16))
    parts.append(gcw.add_prim("torus", "KoiBellyGoldRim", gold, loc=(0.0, -0.448, 0.398), rot_deg=(76, 0, 0), scale=(1.0, 0.64, 0.42), major_radius=0.198, minor_radius=0.013, major_segments=30, minor_segments=8))
    # 3 Crisp overlapping rows of sunset-gold & cream scalloped koi belly scales sitting proudly ON the cream belly oval!
    scale_rows = [
        (0.464, [-0.112, -0.037, 0.037, 0.112], gold, 0.088),
        (0.402, [-0.146, -0.073, 0.000, 0.073, 0.146], cream, 0.096),
        (0.340, [-0.110, -0.036, 0.036, 0.110], gold, 0.098),
    ]
    for r_idx, (sz, xs, smat, dr_s) in enumerate(scale_rows):
        t_s = (sz - 0.14) / 0.99
        for xi, sx in enumerate(xs):
            ang = -math.pi * 0.5 + math.atan2(sx, 0.44)
            sp = cfo.chicken_egg_pt(t_s, ang, dr=dr_s)
            parts.append(gcw.add_prim(
                "sphere", f"KoiBellyScale_{r_idx}_{xi}", smat,
                loc=sp, rot_deg=(-14, 0, math.degrees(ang + math.pi * 0.5)),
                scale=(0.044, 0.022, 0.038), segments=14, ring_count=8,
            ))
    # Adorable golden koi-whisker hood drawstrings tucked neatly under face chin collar with pearl tips!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        parts.append(gcw.build_loft_tube(f"KoiDrawWhisker_{stag}", gold, [
            (sgn * 0.105, -0.452, 0.558),
            (sgn * 0.142, -0.474, 0.526),
            (sgn * 0.165, -0.470, 0.494),
        ], [0.013, 0.012, 0.010], n_seg=8))
        parts.append(gcw.add_prim("sphere", f"KoiDrawPearl_{stag}", cream, loc=(sgn * 0.168, -0.468, 0.482), radius=0.022, segments=12, ring_count=8))

    # 5. Lush Smooth Scalloped Dorsal Finlet Crest sweeping gracefully along top & upper back spine of hood!
    dorsal_spine = []
    dorsal_sweep = []
    n_d = 11
    for di in range(n_d):
        u = di / float(n_d - 1)
        ang_d = math.radians(-18.0 + u * 102.0)  # sweeps smoothly from crown top down back spine!
        dy = 0.02 + math.sin(ang_d) * 0.375
        dz = 0.96 + math.cos(ang_d) * 0.345
        dorsal_spine.append((0.0, dy, dz))
        out_y = math.sin(ang_d) * 0.165 + 0.045
        out_z = math.cos(ang_d) * 0.145 + 0.025
        dorsal_sweep.append((0.0, out_y, out_z))
    parts.append(_add_scalloped_plush_fin("KoiHoodDorsalVeil", fin_veil, dorsal_spine, dorsal_sweep, thickness=0.020, n_v=6, scallop_freq=5.0, scallop_amp=0.10))
    for di in range(0, n_d, 2):
        parts.append(gcw.add_prim("sphere", f"KoiDorsalBase_{di}", coral if (di // 2) % 2 == 0 else gold, loc=dorsal_spine[di], scale=(0.032, 0.046, 0.042), segments=12, ring_count=8))

    # 6. Lush Rounded Fluttering Side Finlets tucked gracefully behind both plush wing cuffs!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        sf_spine, sf_sweep = [], []
        for si in range(9):
            u = si / 8.0
            a = math.radians(-50.0 + u * 100.0)
            sf_spine.append((sgn * 0.405, 0.135 + math.cos(a) * 0.015, 0.620 + math.sin(a) * 0.088))
            sf_sweep.append((sgn * 0.115, 0.165, math.sin(a) * 0.068))
        parts.append(_add_scalloped_plush_fin(f"KoiSideFinlet_{stag}", fin_veil, sf_spine, sf_sweep, thickness=0.015, n_v=5, scallop_freq=3.0, scallop_amp=0.10))
        parts.append(gcw.add_prim("sphere", f"KoiSideFinTrim_{stag}", gold, loc=(sgn * 0.410, 0.142, 0.620), scale=(0.026, 0.034, 0.082), segments=10, ring_count=8))

    # 7. Wide Scalloped Sunset Koi Fan Tail Cuff framing the chicken's rear tail opening cleanly!
    tail_cuff_pts = []
    for ti in range(20):
        ta = (ti / 20.0) * math.tau
        tail_cuff_pts.append(Vector((math.cos(ta) * 0.168, 0.388, 0.440 + math.sin(ta) * 0.134)))
    parts.append(gcw.build_loft_rings(
        "KoiTailCuff", coral,
        [
            [
                tail_cuff_pts[i] + Vector((
                    math.cos(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.032,
                    math.sin(s * math.tau / 10.0) * 0.034,
                    math.sin(i * math.tau / 20.0) * math.cos(s * math.tau / 10.0) * 0.032,
                ))
                for s in range(10)
            ]
            for i in range(20)
        ],
        closed_caps=False, cyclic_u=True,
    ))
    # Lush Organic Rounded Double-Lobed Koi Fan Tail Frills (Pass 2: dense 11-point smooth curved butterfly fan lobes, ZERO sharp boxes!)
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        tf_spine, tf_sweep = [], []
        for ti in range(11):
            u = ti / 10.0
            a = math.radians(-68.0 + u * 136.0)  # wraps smoothly around outer side of tail cuff!
            bx = sgn * (0.148 + math.cos(a) * 0.028)
            bz = 0.440 + math.sin(a) * 0.128
            tf_spine.append((bx, 0.402, bz))
            # Graceful butterfly double-lobe flare (full upper & lower rounded koi fan lobes with gentle waist indent at u=0.5!)
            lobe_scale = 0.86 + 0.24 * abs(math.cos(u * math.pi))
            tf_sweep.append((sgn * 0.215 * lobe_scale, 0.185 * lobe_scale, math.sin(a) * 0.135 * lobe_scale))
        parts.append(_add_scalloped_plush_fin(f"KoiTailFanLobe_{stag}", fin_veil, tf_spine, tf_sweep, thickness=0.018, n_v=6, scallop_freq=4.0, scallop_amp=0.10))
        # Soft curved golden silk leading accent rim along top & bottom fan arcs
        parts.append(gcw.build_loft_tube(f"KoiTailFanEdgeU_{stag}", gold, [
            (sgn * 0.155, 0.402, 0.542), (sgn * 0.235, 0.478, 0.595), (sgn * 0.295, 0.535, 0.605),
        ], [0.014, 0.011, 0.006], n_seg=8))
        parts.append(gcw.build_loft_tube(f"KoiTailFanEdgeL_{stag}", gold, [
            (sgn * 0.155, 0.402, 0.338), (sgn * 0.230, 0.474, 0.290), (sgn * 0.285, 0.528, 0.282),
        ], [0.014, 0.011, 0.006], n_seg=8))

    gcw.export_static_glb(
        parts, "chicken_outfit_koi_kigurumi.glb", "ChickenOutfitKoiKigurumi_AO", 512, 0.24,
        mul_ao=False, join_all=True, skip_mat_keywords=("finveil", "hoodeye"),
    )


# ===========================================================================
# 8. assets/models/custom/acc_head_ponyo_bubble_crown.glb — 32nd Hero Headgear
#    Luminous pearl-and-coral Sea-Bubble Tiara w/ iridescent pastel floating
#    bubble orbs & golden mini starfish centerpiece (BubbleCrown_* untinted mats!)
# ===========================================================================
def build_ponyo_bubble_crown():
    gcw.clear_scene()
    pearl = gcw.gmat("BubbleCrown_PearlBand", (0.99, 0.97, 0.94), roughness=0.16, coat=0.56)
    coral = gcw.gmat("BubbleCrown_CoralArch", (0.96, 0.22, 0.18), roughness=0.28, coat=0.34)
    gold = gcw.gmat("BubbleCrown_StarGold", (0.98, 0.76, 0.16), roughness=0.18, metallic=0.72, coat=0.26)
    sea_gem = gcw.gmat(
        "BubbleCrown_SeaGem", (0.20, 0.92, 1.00), roughness=0.10, coat=0.60,
        emission_srgb=(0.18, 0.88, 1.00), emission_strength=1.65,
    )
    bub_aqua = _make_translucent_mat(
        "BubbleCrown_BubbleAqua", (0.32, 0.88, 1.00), alpha=0.68, roughness=0.08, coat=0.70,
        emission_srgb=(0.30, 0.86, 1.00), emission_strength=0.68,
    )
    bub_pink = _make_translucent_mat(
        "BubbleCrown_BubblePink", (1.00, 0.52, 0.76), alpha=0.68, roughness=0.08, coat=0.70,
        emission_srgb=(1.00, 0.50, 0.74), emission_strength=0.64,
    )
    bub_mint = _make_translucent_mat(
        "BubbleCrown_BubbleMint", (0.38, 0.96, 0.80), alpha=0.68, roughness=0.08, coat=0.70,
        emission_srgb=(0.36, 0.94, 0.78), emission_strength=0.60,
    )

    # Pass 2 Millimeter Calibration to skin_applier.gd default head socket (head bone rest Z=1.125, crown apex Z=1.585):
    #   Female: rel_head(0, +0.008, +0.340), sc=0.96 -> band z_local=0.012 -> Z_rel=0.352 (Z_w=1.477, hair r=0.239x0.225)
    #   Male:   rel_head(0, +0.002, +0.360), sc=1.00 -> band z_local=0.012 -> Z_rel=0.372 (Z_w=1.497, hair r=0.226x0.214)
    #   With rx=0.242, ry=0.230 & gentle back dip, BOTH Female & Male seat 100% FLUSH on hairline w/ ZERO air gap!
    rx, ry = 0.242, 0.230
    z_band = 0.012
    parts = []

    # 1. Twisted Pearl-and-Coral Tiara Circlet Arch (+/- 124 deg hugging upper hairline 100% FLUSH!)
    arc_pts = []
    coral_pts = []
    wave_pts = []
    n_arc = 29
    for i in range(n_arc):
        u = (i / float(n_arc - 1)) * 2.0 - 1.0
        a = math.radians(u * 124.0)
        # Gentle tiara arch rising softly at front brow & hugging sides smoothly down into hairline!
        crest_lift = (max(0.0, math.cos(a)) ** 1.6) * 0.014 - (max(0.0, -math.cos(a)) * 0.012)
        bx = math.sin(a) * rx
        by = -math.cos(a) * ry
        bz = z_band + crest_lift
        arc_pts.append((bx, by, bz))
        coral_pts.append((math.sin(a) * (rx + 0.005), -math.cos(a) * (ry + 0.005), bz + 0.017))
        # Upper scalloped golden wave-crest arch across front +/- 74 deg
        if abs(u) <= 0.62:
            wu = u / 0.62
            h_wave = (1.0 - wu * wu) * 0.084 + 0.011 * math.cos(wu * math.pi * 4.0)
            wave_pts.append((math.sin(a) * (rx - 0.006), -math.cos(a) * (ry - 0.006), bz + 0.020 + h_wave))

    parts.append(gcw.build_loft_tube("BubbleCrownPearlBase", pearl, arc_pts, [0.013] * len(arc_pts), n_seg=10))
    parts.append(gcw.build_loft_tube("BubbleCrownCoralRib", coral, coral_pts, [0.010] * len(coral_pts), n_seg=10))
    parts.append(gcw.build_loft_tube("BubbleCrownGoldWave", gold, wave_pts, [0.0085] * len(wave_pts), n_seg=8))

    # Row of luminous sculpted pearls studded along the tiara circlet!
    for pi in range(13):
        u = (pi / 12.0) * 2.0 - 1.0
        a = math.radians(u * 102.0)
        crest_lift = (max(0.0, math.cos(a)) ** 1.6) * 0.020
        pr = 0.0175 if pi % 2 == 0 else 0.0135
        parts.append(gcw.add_prim(
            "sphere", f"BubbleCrownStudPearl_{pi}", pearl,
            loc=(math.sin(a) * (rx + 0.011), -math.cos(a) * (ry + 0.011), z_band + crest_lift + 0.010),
            radius=pr, segments=12, ring_count=8,
        ))

    # Flanking cute coral-pink scallop shells framing the golden starfish centerpiece!
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        sa = math.radians(sgn * 34.0)
        sx = math.sin(sa) * (rx + 0.006)
        sy = -math.cos(sa) * (ry + 0.006)
        sz = z_band + 0.068
        parts.append(gcw.add_prim("sphere", f"BubbleCrownShell_{stag}", coral, loc=(sx, sy, sz), rot_deg=(-14, 0, -sgn * 34), scale=(0.036, 0.015, 0.032), segments=14, ring_count=8))
        parts.append(gcw.add_prim("sphere", f"BubbleCrownShellPearl_{stag}", pearl, loc=(sx * 1.03, sy * 1.03, sz - 0.004), radius=0.013, segments=10, ring_count=6))

    # 2. Iconic Plump 5-Armed GOLDEN MINI STARFISH Centerpiece perched proudly at front tiara crest!
    st_c = Vector((0.0, -(ry + 0.006), z_band + 0.118))
    st_rot = Euler((math.radians(-12), 0.0, 0.0), "XYZ").to_matrix()
    parts.append(gcw.add_prim("sphere", "BubbleCrownStarCore", gold, loc=st_c, rot_deg=(-12, 0, 0), scale=(0.036, 0.020, 0.036), segments=16, ring_count=10))
    for ai in range(5):
        ang = math.pi * 0.5 + ai * math.tau / 5.0
        arm_dir = Vector((math.cos(ang), 0.0, math.sin(ang)))
        p0 = st_c + st_rot @ (arm_dir * 0.018)
        p1 = st_c + st_rot @ (arm_dir * 0.044 + Vector((0.0, -0.003, 0.0)))
        p2 = st_c + st_rot @ (arm_dir * 0.068 + Vector((0.0, 0.002, 0.0)))
        parts.append(gcw.build_loft_tube(f"BubbleCrownStarArm_{ai}", gold, [p0, p1, p2], [0.020, 0.014, 0.0065], n_seg=10))
        # Tiny pearl dot accent on each golden starfish arm
        parts.append(gcw.add_prim("sphere", f"BubbleCrownStarDot_{ai}", pearl, loc=st_c + st_rot @ (arm_dir * 0.038 + Vector((0.0, -0.014, 0.0))), radius=0.0065, segments=8, ring_count=6))
    # Luminous glowing sea-aqua jewel heart at center of the golden starfish!
    parts.append(gcw.add_prim("sphere", "BubbleCrownStarGem", sea_gem, loc=st_c + st_rot @ Vector((0.0, -0.019, 0.0)), scale=(0.018, 0.013, 0.018), segments=14, ring_count=8))

    # 3. Luminous Halo of 10 Iridescent Pastel Floating Bubble Orbs hovering playfully above & around the tiara!
    bubble_specs = [
        # (x, y, z, radius, mat)
        (-0.112, -0.185, z_band + 0.168, 0.036, bub_aqua),
        (0.112, -0.185, z_band + 0.168, 0.034, bub_pink),
        (-0.195, -0.120, z_band + 0.132, 0.030, bub_mint),
        (0.195, -0.120, z_band + 0.132, 0.032, bub_aqua),
        (-0.055, -0.175, z_band + 0.215, 0.024, bub_pink),
        (0.062, -0.172, z_band + 0.220, 0.026, bub_mint),
        (-0.248, -0.025, z_band + 0.098, 0.026, bub_pink),
        (0.248, -0.025, z_band + 0.098, 0.026, bub_aqua),
        (-0.158, -0.145, z_band + 0.222, 0.020, bub_aqua),
        (0.158, -0.145, z_band + 0.218, 0.020, bub_pink),
    ]
    for bi, (bx, by, bz, br, bmat) in enumerate(bubble_specs):
        parts.append(gcw.add_prim("sphere", f"BubbleCrownFloatOrb_{bi}", bmat, loc=(bx, by, bz), radius=br, segments=18, ring_count=12))
        # Tiny opaque pearl glint dot nested on the top-front highlight of each floating bubble!
        parts.append(gcw.add_prim("sphere", f"BubbleCrownFloatGlint_{bi}", pearl, loc=(bx - br * 0.28, by - br * 0.56, bz + br * 0.34), radius=br * 0.22, segments=8, ring_count=6))

    gcw.export_static_glb(
        parts, "acc_head_ponyo_bubble_crown.glb", "AccPonyoBubbleCrown_AO", 512, 0.20,
        mul_ao=False, join_all=True, skip_mat_keywords=("bubbleaqua", "bubblepink", "bubblemint", "seagem"),
    )


# ===========================================================================
# AUTOMATED GLTF BINARY JSON & GODOT Y-UP BOUNDS AUDIT
# ===========================================================================
def _compute_glb_bounds_godot(j):
    """Compute exact Godot Y-up bounding box from glTF POSITION accessor min/max (already exported Y-up!)."""
    accessors = j.get("accessors", [])
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    found = False
    for m in j.get("meshes", []):
        for p in m.get("primitives", []):
            pos_idx = p.get("attributes", {}).get("POSITION")
            if pos_idx is not None and pos_idx < len(accessors):
                acc = accessors[pos_idx]
                if "min" in acc and "max" in acc:
                    for k in range(3):
                        mn[k] = min(mn[k], acc["min"][k])
                        mx[k] = max(mx[k], acc["max"][k])
                    found = True
    if not found:
        return None
    return (
        [round(v, 3) for v in mn],
        [round(v, 3) for v in mx],
        [round(mx[k] - mn[k], 3) for k in range(3)],
    )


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
    bounds = _compute_glb_bounds_godot(j)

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
    bstr = f"size={bounds[2]} min={bounds[0]} max={bounds[1]}" if bounds else "bounds=N/A"
    print(
        f"[AUDIT] {os.path.basename(glb_path):34s} | {size_bytes:8d} B | "
        f"nullMat={null_mat_prims} bcTex={base_color_tex} occ={occ_tex}/{len(mats)} "
        f"anims={anims:2d} | {bstr} -> {status}"
    )
    return ok


def audit_all_exports():
    specs = [
        (os.path.join(CUSTOM_DIR, "ghibli_fishing_pier_dock.glb"), 0, "Pier_", False),
        (os.path.join(CUSTOM_DIR, "ghibli_fishing_rod_bobber.glb"), 0, "FishRod_", False),
        (os.path.join(CUSTOM_DIR, "ghibli_gold_soot_goblin.glb"), 0, "SootGoblin_", False),
        (os.path.join(CUSTOM_DIR, "ghibli_ponyo_koi_fish.glb"), 0, "SpiritKoi_", True),
        (os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "PonyoSailorDress.glb"), 21, "Hero_", False),
        (os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "HakuShrineKimono.glb"), 21, "Hero_", False),
        (os.path.join(CUSTOM_DIR, "chicken_outfit_koi_kigurumi.glb"), 0, "ChKoi_", True),
        (os.path.join(CUSTOM_DIR, "acc_head_ponyo_bubble_crown.glb"), 0, "BubbleCrown_", True),
    ]
    all_ok = True
    print("\n================ ROUND 59 GLTF JSON AUDIT ================")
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
# SILENT CYCLES VISUAL AUDIT CONTACT SHEETS (%TEMP%/r59_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.92, 0.96)):
    gcw.clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("R59AuditWorld")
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

    add_area("KeyLight", (-4.5, -8.5, 6.8), (52, 0, -24), 2600.0, 6.5, (1.0, 0.97, 0.92))
    add_area("FillLight", (5.5, -6.2, 4.8), (60, 0, 38), 1350.0, 7.0, (0.86, 0.93, 1.0))
    add_area("RimLight", (0.0, 7.5, 5.5), (122, 0, 180), 1450.0, 6.0, (1.0, 0.92, 0.80))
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


def render_sheet_1_world_props():
    """Sheet 1: World Props Sheet — Fishing Pier (Front-3/4 + Side-3/4 w/ water plane), Soot-Sprite Gold Carrier (Front-3/4 + Back-3/4), Bamboo Rod & Bobber + Ponyo Spirit Koi Fish!"""
    scene = _setup_studio_scene((0.86, 0.92, 0.96))
    water_mat = _make_translucent_mat("AuditWater", (0.18, 0.64, 0.78), alpha=0.55, roughness=0.10, coat=0.50)
    ped_mat = gcw.gmat("R59PropPed", (0.76, 0.82, 0.72), roughness=0.76)

    pier_glb = os.path.join(CUSTOM_DIR, "ghibli_fishing_pier_dock.glb")
    rod_glb = os.path.join(CUSTOM_DIR, "ghibli_fishing_rod_bobber.glb")
    goblin_glb = os.path.join(CUSTOM_DIR, "ghibli_gold_soot_goblin.glb")
    koi_glb = os.path.join(CUSTOM_DIR, "ghibli_ponyo_koi_fish.glb")

    # Top-Left: Fishing Pier Front-3/4 (showing water edge + curved red lantern + wicker basket + rod rack + pilings!)
    p1 = bpy.data.objects.new("PierSlot1", None)
    p1.location = (-3.4, 0.0, 2.35)
    p1.rotation_euler = (math.radians(14), 0.0, math.radians(-38))
    scene.collection.objects.link(p1)
    _import_glb_under_parent(pier_glb, p1, scale=0.68)
    gcw.add_prim("cube", "WaterPlane1", water_mat, loc=(-3.4, 0.0, 2.18), rot_deg=(14, 0, -38), scale=(3.6, 4.4, 0.04))

    # Top-Right: Fishing Pier Rear-Side-3/4 (showing shore entry ramp + rod rack + pilings down to y=-2.6m!)
    p2 = bpy.data.objects.new("PierSlot2", None)
    p2.location = (3.4, 0.0, 2.35)
    p2.rotation_euler = (math.radians(12), 0.0, math.radians(118))
    scene.collection.objects.link(p2)
    _import_glb_under_parent(pier_glb, p2, scale=0.68)
    gcw.add_prim("cube", "WaterPlane2", water_mat, loc=(3.4, 0.0, 2.18), rot_deg=(12, 0, 118), scale=(3.6, 4.4, 0.04))

    # Bottom-Left: Scurrying Soot-Sprite Gold Carrier PAIR (Front-3/4 + Back-3/4 showing sack coins & konpeito!)
    for gi, (gx, yaw) in enumerate([(-4.55, -24.0), (-2.05, 144.0)]):
        gslot = bpy.data.objects.new(f"GoblinSlot_{gi}", None)
        gslot.location = (gx, 0.0, -2.55)
        gslot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(gslot)
        _import_glb_under_parent(goblin_glb, gslot, scale=1.65)
        gcw.add_prim("cyl", f"GoblinPed_{gi}", ped_mat, loc=(gx, 0.0, -2.62), radius=1.05, depth=0.14, vertices=24)

    # Bottom-Right-Upper: Bamboo Ghibli Fishing Rod & Bobber (Pass 2: rotated +90 so rod & red-cream bobber extend cleanly RIGHT over open space!)
    rslot = bpy.data.objects.new("RodSlot", None)
    rslot.location = (1.05, 0.0, -0.78)
    rslot.rotation_euler = (0.0, 0.0, math.radians(90))  # Grip on left, curved tip & red-cream bobber clearly visible on right!
    scene.collection.objects.link(rslot)
    _import_glb_under_parent(rod_glb, rslot, scale=2.20)

    # Bottom-Right-Lower: Luminous Ponyo Spirit Koi Fish PAIR (Side-3/4 + Top-Front-3/4 showing veil fins & calico face!)
    for ki, (kx, kz, rot_k) in enumerate([(1.95, -2.35, (14, 0, -68)), (4.55, -2.35, (32, 0, -24))]):
        kslot = bpy.data.objects.new(f"KoiSlot_{ki}", None)
        kslot.location = (kx, 0.0, kz)
        kslot.rotation_euler = tuple(math.radians(a) for a in rot_k)
        scene.collection.objects.link(kslot)
        _import_glb_under_parent(koi_glb, kslot, scale=2.10)

    cam_d = bpy.data.cameras.new("WorldPropCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 13.8
    cam = bpy.data.objects.new("WorldPropCam", cam_d)
    cam.location = Vector((0.0, -18.0, 0.35))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.35)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1280
    out_png = os.path.join(PREVIEW_DIR, "sheet1_world_props.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND59] Rendered Sheet 1 -> {out_png}")


def render_sheet_2_fashion_and_crown():
    """Sheet 2: PonyoSailorDress & HakuShrineKimono (Front bare | 3/4 w/ PonyoBubbleCrown | Back-3/4 w/ PonyoBubbleCrown)."""
    scene = _setup_studio_scene((0.90, 0.93, 0.96))
    ped_mat = gcw.gmat("R59HeroPed", (0.76, 0.83, 0.74), roughness=0.76)

    ponyo_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "PonyoSailorDress.glb")
    haku_glb = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male", "HakuShrineKimono.glb")
    crown_glb = os.path.join(CUSTOM_DIR, "acc_head_ponyo_bubble_crown.glb")

    slots = [
        (-1.45, 0.95, 0.0, ponyo_glb, False, False),
        (0.00, 0.95, -28.0, ponyo_glb, False, True),
        (1.45, 0.95, 146.0, ponyo_glb, False, True),
        (-1.45, -1.05, 0.0, haku_glb, True, False),
        (0.00, -1.05, -28.0, haku_glb, True, True),
        (1.45, -1.05, 146.0, haku_glb, True, True),
    ]

    for idx, (gx, gz, yaw, h_glb, is_male, add_crown) in enumerate(slots):
        slot = bpy.data.objects.new(f"HeroSlot_{idx}", None)
        slot.location = (gx, 0.0, gz)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        if add_crown:
            _hide_nodes_by_substr(h_objs, ["HeroTiara", "TiaraGem"])
            # Exact Godot BoneAttachment3D("head") transform matching skin_applier.gd default head socket:
            # Female: rel_head pos=(0, 0.340, -0.008) -> bl(0, +0.008, +0.340), sc=0.96
            # Male:   rel_head pos=(0, 0.360, -0.002) -> bl(0, +0.002, +0.360), sc=1.00
            bpy.context.view_layer.update()
            arm = next((o for o in h_objs if o.type == "ARMATURE"), None)
            pb_head = arm.pose.bones.get("head") if arm else None
            rel_bl = Vector((0.0, 0.002, 0.360)) if is_male else Vector((0.0, 0.008, 0.340))
            b_sc = 1.00 if is_male else 0.96
            if pb_head is not None:
                # Exact armature Z-up head-bone delta (rest -> posed), matching Godot BoneAttachment3D("head") 100%!
                head_delta_slot = slot.matrix_world.inverted() @ arm.matrix_world @ pb_head.matrix @ pb_head.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ slot.matrix_world
                rest_bl = Vector((0.0, 0.002, 1.485)) if is_male else Vector((0.0, 0.008, 1.465))
                crown_loc = head_delta_slot @ rest_bl
                crown_rot_deg = tuple(math.degrees(a) for a in head_delta_slot.to_euler())
                _import_glb_under_parent(crown_glb, slot, loc=crown_loc, rot_deg=crown_rot_deg, scale=b_sc)
            else:
                b_loc = (0.0, 0.002, 1.485) if is_male else (0.0, 0.008, 1.465)
                _import_glb_under_parent(crown_glb, slot, loc=b_loc, scale=b_sc)
        gcw.add_prim("cyl", f"HeroPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.52, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("FashionCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 5.20
    cam = bpy.data.objects.new("FashionCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.88))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet2_fashion_and_crown.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND59] Rendered Sheet 2 -> {out_png}")


def render_sheet_3_koi_kigurumi_fit():
    """Sheet 3: chicken_outfit_koi_kigurumi overlaid on ACTUAL chicken_royal.glb (WITH 3-lobe red comb LEFT VISIBLE!) from Front, 3/4, Side-Back, and Back."""
    scene = _setup_studio_scene((0.88, 0.93, 0.92))
    ped_mat = gcw.gmat("R59ChPed", (0.76, 0.84, 0.70), roughness=0.74)

    chick_glb = os.path.join(CUSTOM_DIR, "chicken_royal.glb")
    koi_glb = os.path.join(CUSTOM_DIR, "chicken_outfit_koi_kigurumi.glb")

    slots = [
        (-0.95, 0.82, 0.0),
        (0.95, 0.82, -36.0),
        (-0.95, -0.92, 128.0),
        (0.95, -0.92, 180.0),
    ]

    for idx, (gx, gz, yaw) in enumerate(slots):
        slot = bpy.data.objects.new(f"KoiChSlot_{idx}", None)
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
        _import_glb_under_parent(koi_glb, slot)
        gcw.add_prim("cyl", f"ChPed_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.03), radius=0.56, depth=0.06, vertices=24)

    cam_d = bpy.data.cameras.new("KoiChCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 4.00
    cam = bpy.data.objects.new("KoiChCam", cam_d)
    cam.location = Vector((0.0, -7.0, 0.72))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.72)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 1400
    out_png = os.path.join(PREVIEW_DIR, "sheet3_koi_kigurumi_fit.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND59] Rendered Sheet 3 -> {out_png}")


def main():
    args = sys.argv
    only_flags = [a for a in args if a.startswith("--only-")]

    if "--audit-only" in args:
        ok = audit_all_exports()
        sys.exit(0 if ok else 1)

    if "--preview-only" not in args:
        if not only_flags or "--only-world" in only_flags:
            build_ghibli_fishing_pier_dock()
            build_ghibli_fishing_rod_bobber()
            build_ghibli_gold_soot_goblin()
            build_ghibli_ponyo_koi_fish()
        if not only_flags or "--only-heroes" in only_flags:
            build_ponyo_sailor_dress_female()
            build_haku_shrine_kimono_male()
        if not only_flags or "--only-chickens" in only_flags:
            build_chicken_koi_kigurumi()
        if not only_flags or "--only-acc" in only_flags:
            build_ponyo_bubble_crown()

    if "--no-preview" not in args:
        if not only_flags or "--only-world" in only_flags:
            render_sheet_1_world_props()
        if not only_flags or "--only-heroes" in only_flags or "--only-acc" in only_flags:
            render_sheet_2_fashion_and_crown()
        if not only_flags or "--only-chickens" in only_flags:
            render_sheet_3_koi_kigurumi_fit()

    ok = audit_all_exports()
    print(f"[ROUND59] COMPLETE! audit_all_exports={'PASS' if ok else 'FAIL'}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
