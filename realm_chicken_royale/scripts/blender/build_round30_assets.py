"""
Round 30 — 3x Major Expansion ("Fairy Grove, Ocean Gleam & Portable Sanctuary")
Blender 5.3.1 OptiX Asset Builder (RTX 4080 SUPER)
Exports 7 stylized fantasy 3D models with 512x512 OptiX-baked Ambient Occlusion:
  1. acc_wings_fairy_leaf.glb        — 12th Hero Back Accessory (Sylvan Fairy Leaf Wings)
  2. acc_head_crystal_diadem.glb     — 12th Hero Headgear (Royal Crystal Sea-Sapphire Diadem)
  3. chicken_hat_frog_hood.glb       — 18th Royal Chicken Hat (Cute Frog Prince Hood)
  4. chicken_hat_rose_beret.glb      — 19th Royal Chicken Hat (Crimson Velvet Rose Beret)
  5. portable_healing_campfire.glb   — Deployable Portable Sanctuary Campfire & Healing Kettle
  6. fountain_wishing_shrine.glb     — Royal Wishing Fountain Shrine (animated WishingLotus)
  7. sakura_gazebo_arch.glb          — Sakura Blossom Garden Arch with Glowing Lanterns

Saves blender_source/round30_assets.blend and renders scratch/round30_assets_preview.png.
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

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_MODELS = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BLEND_DIR = os.path.abspath(os.path.join(PROJ_ROOT, "..", "blender_source"))
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\round30_assets_preview.png"
os.makedirs(OUT_MODELS, exist_ok=True)
os.makedirs(BLEND_DIR, exist_ok=True)
os.makedirs(os.path.dirname(PREVIEW_OUT), exist_ok=True)


def srgb_to_linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_mat(name, base_srgb, roughness=0.45, metallic=0.05, emission_srgb=None, emission_strength=0.0, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    r, g, b = srgb_to_linear(base_srgb)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    if emission_srgb and emission_strength > 0.0:
        er, eg, eb = srgb_to_linear(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("vertices", 16),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 16),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 18),
            ring_count=kw.get("ring_count", 10),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 24),
            minor_segments=kw.get("minor_segments", 10),
            major_radius=kw.get("major_radius", 0.5),
            minor_radius=kw.get("minor_radius", 0.08),
            location=loc,
            rotation=rot,
        )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def join_group(parts, group_name, pivot=(0.0, 0.0, 0.0)):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = group_name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    piv = Vector(pivot)
    if piv.length_squared > 1e-8:
        for v in joined.data.vertices:
            v.co -= piv
        joined.data.update()
    joined.location = piv
    return joined


def build_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_r = len(bm_rings)
    n_s = len(bm_rings[0])
    for i in range(n_r - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    if closed_caps and n_r >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_tapered_spike(name, mat, pts, radii, n_seg=8):
    rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        side = tang.cross(up).normalized()
        nrm = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            ring.append(p + (side * math.cos(a) + nrm * math.sin(a)) * rad)
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


def build_faceted_gem(name, mat, center, rx=0.06, ry=0.04, rz=0.08, sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    top = bm.verts.new((cx, cy, cz + rz))
    bot = bm.verts.new((cx, cy, cz - rz))
    ring = []
    for i in range(sides):
        a = math.tau * i / sides
        ring.append(bm.verts.new((cx + math.cos(a) * rx, cy + math.sin(a) * ry, cz)))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], top))
        bm.faces.new((ring[ni], ring[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_open_hemisphere(name, mat, center, rx=0.25, ry=0.24, rz=0.17, n_ring=7, n_seg=18):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    rings = []
    for ri in range(n_ring):
        t = ri / float(n_ring)
        phi = t * (math.pi * 0.49)
        r_mult = math.cos(phi)
        z_cur = cz + math.sin(phi) * rz
        ring = []
        for si in range(n_seg):
            a = math.tau * si / n_seg
            ring.append(bm.verts.new((cx + math.cos(a) * rx * r_mult, cy + math.sin(a) * ry * r_mult, z_cur)))
        rings.append(ring)
    apex = bm.verts.new((cx, cy, cz + rz))
    for ri in range(n_ring - 1):
        for si in range(n_seg):
            ns = (si + 1) % n_seg
            bm.faces.new((rings[ri][si], rings[ri][ns], rings[ri + 1][ns], rings[ri + 1][si]))
    for si in range(n_seg):
        ns = (si + 1) % n_seg
        bm.faces.new((rings[-1][si], rings[-1][ns], apex))
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_leaf_wing_blade(name, mat, side_sgn, length=0.72, width=0.28, base=(0.0, 0.08, 0.0), pitch_deg=18.0, tilt_y=12.0, n_len=9):
    """Sculpted curved fairy leaf-wing blade arching back (+Y) and outward (side_sgn*X)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    pitch = math.radians(pitch_deg)
    ty = math.radians(tilt_y)
    bx, by, bz = base
    rows_top = []
    rows_bot = []
    nc = 5
    for i in range(n_len):
        t = i / float(n_len - 1)
        w_profile = math.sin(math.pow(t, 0.72) * math.pi) * width
        if i == 0:
            w_profile = max(w_profile, 0.025)
        elif i == n_len - 1:
            w_profile = 0.004
        spine_x = bx + side_sgn * (t * length * math.cos(ty))
        spine_y = by + (t * 0.24 + math.sin(t * math.pi) * 0.08)
        spine_z = bz + (t * length * math.sin(pitch) + math.sin(t * math.pi) * 0.08)
        thk = 0.011 * (1.0 - 0.55 * t)
        r_top = []
        r_bot = []
        for c in range(nc):
            u = (c / float(nc - 1)) * 2.0 - 1.0
            rib_arch = (1.0 - u * u) * 0.025
            px = spine_x
            py = spine_y + abs(u) * 0.022
            pz = spine_z + u * w_profile * 0.5 + rib_arch
            r_top.append(bm.verts.new((px, py - thk * 0.5, pz)))
            r_bot.append(bm.verts.new((px, py + thk * 0.5, pz)))
        rows_top.append(r_top)
        rows_bot.append(r_bot)
    for i in range(n_len - 1):
        for c in range(nc - 1):
            bm.faces.new((rows_top[i][c], rows_top[i][c + 1], rows_top[i + 1][c + 1], rows_top[i + 1][c]))
            bm.faces.new((rows_bot[i][c], rows_bot[i + 1][c], rows_bot[i + 1][c + 1], rows_bot[i][c + 1]))
    for i in range(n_len - 1):
        bm.faces.new((rows_top[i][0], rows_top[i + 1][0], rows_bot[i + 1][0], rows_bot[i][0]))
        bm.faces.new((rows_top[i][-1], rows_bot[i][-1], rows_bot[i + 1][-1], rows_top[i + 1][-1]))
    for c in range(nc - 1):
        bm.faces.new((rows_top[0][c], rows_bot[0][c], rows_bot[0][c + 1], rows_top[0][c + 1]))
        bm.faces.new((rows_top[-1][c], rows_top[-1][c + 1], rows_bot[-1][c + 1], rows_bot[-1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. SYLVAN FAIRY LEAF WINGS (12th Back Acc — acc_wings_fairy_leaf.glb)
# ---------------------------------------------------------------------------
def build_fairy_leaf_wings():
    emerald = make_mat("FairyLeaf_EmeraldBlade", (0.24, 0.88, 0.62), roughness=0.24, metallic=0.08, emission_srgb=(0.14, 0.72, 0.48), emission_strength=0.95, coat=0.45)
    mint_lower = make_mat("FairyLeaf_MintLower", (0.48, 0.96, 0.80), roughness=0.22, metallic=0.08, emission_srgb=(0.30, 0.86, 0.68), emission_strength=0.75, coat=0.40)
    gold_vein = make_mat("FairyLeaf_GoldVein", (1.0, 0.84, 0.30), roughness=0.18, metallic=0.92, coat=0.30)
    dew_pearl = make_mat("FairyLeaf_DewPearl", (1.0, 0.92, 0.96), roughness=0.10, metallic=0.10, emission_srgb=(0.86, 1.0, 0.92), emission_strength=2.6)
    blossom = make_mat("FairyLeaf_BlossomPink", (1.0, 0.66, 0.84), roughness=0.30, metallic=0.05, emission_srgb=(1.0, 0.56, 0.76), emission_strength=1.2)

    parts = []
    # Sculpted golden floral spine clasp + dew jewel
    parts.append(add_prim("sphere", "FairyLeaf_SpineBrooch", gold_vein, loc=(0.0, 0.085, 0.02), scale=(0.085, 0.036, 0.115), segments=14, ring_count=10))
    parts.append(build_faceted_gem("FairyLeaf_CoreDew", dew_pearl, (0.0, 0.112, 0.02), rx=0.042, ry=0.022, rz=0.064, sides=6))

    for sgn in (-1.0, 1.0):
        # Upper large gossamer fairy leaf blade
        parts.append(build_leaf_wing_blade(f"FairyLeaf_Up_{sgn}", emerald, sgn, length=0.82, width=0.34, base=(sgn * 0.06, 0.09, 0.06), pitch_deg=26.0, tilt_y=12.0))
        # Lower graceful fairy leaf winglet
        parts.append(build_leaf_wing_blade(f"FairyLeaf_Lo_{sgn}", mint_lower, sgn, length=0.58, width=0.25, base=(sgn * 0.06, 0.10, -0.04), pitch_deg=-22.0, tilt_y=15.0))
        # Sweeping golden leaf midrib stems & delicate blossom clusters at shoulder joints
        stem_up = [(sgn * 0.06, 0.08, 0.06), (sgn * 0.36, 0.21, 0.24), (sgn * 0.74, 0.29, 0.41)]
        parts.append(build_tapered_spike(f"FairyLeaf_StemUp_{sgn}", gold_vein, stem_up, [0.015, 0.012, 0.005], n_seg=8))
        stem_lo = [(sgn * 0.06, 0.09, -0.04), (sgn * 0.30, 0.21, -0.11), (sgn * 0.56, 0.27, -0.24)]
        parts.append(build_tapered_spike(f"FairyLeaf_StemLo_{sgn}", gold_vein, stem_lo, [0.013, 0.010, 0.004], n_seg=8))
        # Glowing morning-dew orbs & pink petal accents near wing tips
        parts.append(add_prim("sphere", f"FairyLeaf_TipDew_{sgn}", dew_pearl, loc=(sgn * 0.78, 0.31, 0.44), radius=0.026, segments=10, ring_count=6))
        parts.append(add_prim("sphere", f"FairyLeaf_ShoulderFlower_{sgn}", blossom, loc=(sgn * 0.13, 0.11, 0.09), scale=(0.045, 0.026, 0.045), segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 2. ROYAL CRYSTAL DIADEM (12th Hero Headgear — acc_head_crystal_diadem.glb)
# ---------------------------------------------------------------------------
def build_crystal_diadem():
    plat = make_mat("CrystalDiadem_Platinum", (0.90, 0.94, 0.99), roughness=0.14, metallic=0.95, coat=0.35)
    sapphire = make_mat("CrystalDiadem_Sapphire", (0.20, 0.82, 1.0), roughness=0.06, metallic=0.18, emission_srgb=(0.18, 0.80, 1.0), emission_strength=3.0)
    aqua_ice = make_mat("CrystalDiadem_AquaPrism", (0.64, 0.96, 1.0), roughness=0.08, metallic=0.12, emission_srgb=(0.48, 0.92, 1.0), emission_strength=2.0)

    parts = []
    band_pts = []
    for i in range(17):
        a = -math.pi * 0.56 + (math.pi * 1.12) * (i / 16.0)
        band_pts.append((math.sin(a) * 0.138, -math.cos(a) * 0.114 + 0.030, 0.024 + math.cos(a) * 0.036))
    parts.append(build_tapered_spike("CrystalDiadem_Band", plat, band_pts, [0.0095] * 17, n_seg=8))

    # Sweeping winged filigree brow arches
    for sgn in (-1.0, 1.0):
        wing_pts = [
            (sgn * 0.015, -0.094, 0.062),
            (sgn * 0.056, -0.080, 0.092),
            (sgn * 0.096, -0.056, 0.078),
            (sgn * 0.122, -0.024, 0.048),
        ]
        parts.append(build_tapered_spike(f"CrystalDiadem_Arch_{sgn}", plat, wing_pts, [0.0085, 0.0095, 0.008, 0.005], n_seg=8))

    # Radiant multi-prism sea-sapphire fan spire array along brow center!
    parts.append(build_faceted_gem("CrystalDiadem_CenterSpire", sapphire, (0.0, -0.096, 0.104), rx=0.020, ry=0.013, rz=0.044, sides=6))
    for sgn in (-1.0, 1.0):
        parts.append(build_faceted_gem(f"CrystalDiadem_MidSpire_{sgn}", aqua_ice, (sgn * 0.034, -0.090, 0.092), rx=0.014, ry=0.010, rz=0.030, sides=6))
        parts.append(build_faceted_gem(f"CrystalDiadem_SideSpire_{sgn}", sapphire, (sgn * 0.064, -0.074, 0.076), rx=0.011, ry=0.009, rz=0.022, sides=6))
        parts.append(add_prim("sphere", f"CrystalDiadem_Pearl_{sgn}", aqua_ice, loc=(sgn * 0.102, -0.042, 0.052), radius=0.011, segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 3. CUTE FROG PRINCE HOOD (18th Chicken Hat — chicken_hat_frog_hood.glb)
# ---------------------------------------------------------------------------
def build_chicken_frog_hood():
    frog_green = make_mat("FrogHood_PastelGreen", (0.36, 0.86, 0.44), roughness=0.44, metallic=0.04, coat=0.18)
    belly_cream = make_mat("FrogHood_CreamRim", (0.86, 0.96, 0.72), roughness=0.48, metallic=0.02)
    eye_white = make_mat("FrogHood_EyeWhite", (0.99, 0.99, 0.98), roughness=0.10, metallic=0.02)
    pupil_blk = make_mat("FrogHood_Pupil", (0.04, 0.04, 0.06), roughness=0.08, metallic=0.05)
    blush_pink = make_mat("FrogHood_Blush", (1.0, 0.56, 0.66), roughness=0.40, metallic=0.02, emission_srgb=(1.0, 0.46, 0.58), emission_strength=0.45)
    mini_gold = make_mat("FrogHood_PrinceCrown", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.92, coat=0.30)

    parts = []
    cz = 0.995
    # Plush rounded frog hood dome & cream stitched rim hugging chicken forehead
    parts.append(build_open_hemisphere("FrogHood_Dome", frog_green, (0.0, 0.0, cz + 0.008), rx=0.282, ry=0.272, rz=0.215))
    parts.append(add_prim("torus", "FrogHood_Rim", belly_cream, loc=(0.0, 0.0, cz + 0.022), major_radius=0.278, minor_radius=0.032, major_segments=24, minor_segments=10))

    # Twin giant adorable bulging frog eyes perched on brow + tiny golden prince crown between eyes!
    for sgn in (-1.0, 1.0):
        ex, ey, ez = sgn * 0.148, -0.145, cz + 0.215
        parts.append(add_prim("sphere", f"FrogHood_EyeSocket_{sgn}", frog_green, loc=(ex, ey, ez), radius=0.095, segments=16, ring_count=10))
        parts.append(add_prim("sphere", f"FrogHood_EyeBall_{sgn}", eye_white, loc=(ex, ey - 0.038, ez + 0.008), radius=0.068, segments=14, ring_count=10))
        parts.append(add_prim("sphere", f"FrogHood_Pupil_{sgn}", pupil_blk, loc=(ex, ey - 0.090, ez + 0.012), scale=(0.032, 0.018, 0.038), segments=12, ring_count=8))
        parts.append(add_prim("sphere", f"FrogHood_Sparkle_{sgn}", eye_white, loc=(ex + sgn * 0.014, ey - 0.104, ez + 0.026), radius=0.012, segments=8, ring_count=6))
        # Cute rosy frog hood cheeks on temples
        parts.append(add_prim("sphere", f"FrogHood_Blush_{sgn}", blush_pink, loc=(sgn * 0.235, -0.135, cz + 0.055), scale=(0.042, 0.028, 0.032), segments=10, ring_count=6))

    # Tiny shiny Frog Prince golden crown right between the bulging frog eyes
    parts.append(add_prim("cyl", "FrogHood_CrownBase", mini_gold, loc=(0.0, -0.125, cz + 0.228), vertices=12, radius=0.055, depth=0.040))
    for i in range(4):
        ca = math.tau * i / 4.0 + 0.4
        parts.append(add_prim("cone", f"FrogHood_CrownTip_{i}", mini_gold, loc=(math.cos(ca) * 0.044, -0.125 + math.sin(ca) * 0.044, cz + 0.264), vertices=8, radius1=0.016, radius2=0.004, depth=0.040))
    return parts


# ---------------------------------------------------------------------------
# 4. ROYAL ROSE VELVET BERET (19th Chicken Hat — chicken_hat_rose_beret.glb)
# ---------------------------------------------------------------------------
def build_chicken_rose_beret():
    velvet = make_mat("RoseBeret_CrimsonVelvet", (0.82, 0.14, 0.28), roughness=0.58, metallic=0.04)
    band_blk = make_mat("RoseBeret_SatinBand", (0.22, 0.08, 0.14), roughness=0.40, metallic=0.10)
    gold = make_mat("RoseBeret_StemGold", (1.0, 0.82, 0.26), roughness=0.20, metallic=0.90)
    rose_petal = make_mat("RoseBeret_RoseBloom", (1.0, 0.42, 0.58), roughness=0.28, metallic=0.04, emission_srgb=(1.0, 0.32, 0.48), emission_strength=0.65)
    leaf_jade = make_mat("RoseBeret_JadeLeaf", (0.24, 0.76, 0.42), roughness=0.38, metallic=0.06)

    parts = []
    cz = 0.995
    # Satin headband + jaunty tilted fluffy velvet artist beret
    parts.append(add_prim("torus", "RoseBeret_HeadBand", band_blk, loc=(0.0, 0.0, cz + 0.025), rot=(0.0, math.radians(-10.0), 0.0), major_radius=0.268, minor_radius=0.032, major_segments=24, minor_segments=10))
    parts.append(add_prim("sphere", "RoseBeret_PuffCrown", velvet, loc=(0.06, 0.02, cz + 0.145), rot=(0.0, math.radians(-12.0), 0.0), scale=(0.355, 0.340, 0.145), segments=22, ring_count=12))
    parts.append(add_prim("sphere", "RoseBeret_TipStem", gold, loc=(0.09, 0.03, cz + 0.285), radius=0.024, segments=10, ring_count=6))

    # Sculpted rose brooch pinned at left front temple with jade leaves
    rx, ry, rz = -0.225, -0.185, cz + 0.108
    parts.append(add_prim("sphere", "RoseBeret_BroochBase", gold, loc=(rx, ry, rz), radius=0.044, segments=10, ring_count=6))
    for i in range(5):
        a = math.tau * i / 5.0
        parts.append(add_prim("sphere", f"RoseBeret_Petal_{i}", rose_petal, loc=(rx + math.cos(a) * 0.034 - 0.012, ry - 0.020, rz + math.sin(a) * 0.034), scale=(0.034, 0.022, 0.034), segments=10, ring_count=6))
    parts.append(add_prim("sphere", "RoseBeret_RoseCore", velvet, loc=(rx - 0.014, ry - 0.028, rz), radius=0.024, segments=10, ring_count=6))
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"RoseBeret_Leaf_{sgn}", leaf_jade, loc=(rx + 0.01, ry - 0.008 + sgn * 0.035, rz - 0.022), rot=(0.0, math.radians(sgn * 32.0), 0.0), scale=(0.018, 0.038, 0.024), segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 5. PORTABLE SANCTUARY CAMPFIRE (portable_healing_campfire.glb)
#    Grounded at Z=0, radius ~0.85m
# ---------------------------------------------------------------------------
def build_portable_campfire():
    stone = make_mat("PortFire_Stone", (0.44, 0.46, 0.50), roughness=0.84, metallic=0.04)
    moss = make_mat("PortFire_MossWood", (0.28, 0.16, 0.10), roughness=0.82, metallic=0.02)
    flame_gold = make_mat("PortFire_AmberFlame", (1.0, 0.62, 0.14), roughness=0.20, metallic=0.05, emission_srgb=(1.0, 0.54, 0.10), emission_strength=3.6)
    flame_heal = make_mat("PortFire_HealEmerald", (0.36, 1.0, 0.72), roughness=0.14, metallic=0.05, emission_srgb=(0.28, 1.0, 0.64), emission_strength=3.2)
    copper = make_mat("PortFire_CopperKettle", (0.86, 0.50, 0.24), roughness=0.28, metallic=0.86)

    parts = []
    # Stone hearth ring of 10 mossy boulders
    for i in range(10):
        a = math.tau * i / 10.0
        parts.append(add_prim("sphere", f"PortFire_Stone_{i}", stone, loc=(math.cos(a) * 0.64, math.sin(a) * 0.64, 0.12), scale=(0.21, 0.17, 0.15), rot=(0.0, 0.0, a), segments=10, ring_count=6))
    parts.append(add_prim("cyl", "PortFire_AshBed", stone, loc=(0.0, 0.0, 0.04), vertices=14, radius=0.58, depth=0.08))

    # Crossed timber logs angled cleanly into the hearth
    for i in range(4):
        a = math.tau * i / 4.0 + 0.35
        parts.append(add_prim("cyl", f"PortFire_Log_{i}", moss, loc=(math.cos(a) * 0.22, math.sin(a) * 0.22, 0.16), rot=(math.radians(72.0), 0.0, a + math.pi * 0.5), vertices=10, radius=0.085, depth=0.88))

    # Layered healing amber + mint-emerald flames rising in center
    parts.append(add_prim("cone", "PortFire_FlameOuter", flame_gold, loc=(0.0, 0.0, 0.38), vertices=10, radius1=0.26, radius2=0.02, depth=0.56))
    parts.append(add_prim("cone", "PortFire_FlameCore", flame_heal, loc=(0.0, 0.0, 0.34), vertices=10, radius1=0.15, radius2=0.01, depth=0.46))

    # Rustic wooden 3-pole tripod + suspended simmering copper kettle pot
    for i in range(3):
        a = math.tau * i / 3.0 + 0.2
        px0, py0 = math.cos(a) * 0.74, math.sin(a) * 0.74
        pts = [(px0, py0, 0.04), (px0 * 0.5, py0 * 0.5, 0.64), (0.0, 0.0, 1.24)]
        parts.append(build_tapered_spike(f"PortFire_Tripod_{i}", moss, pts, [0.045, 0.038, 0.030], n_seg=8))
    parts.append(add_prim("sphere", "PortFire_Kettle", copper, loc=(0.0, 0.0, 0.76), scale=(0.24, 0.24, 0.19), segments=14, ring_count=10))
    parts.append(add_prim("torus", "PortFire_KettleRim", copper, loc=(0.0, 0.0, 0.88), major_radius=0.18, minor_radius=0.024))
    parts.append(add_prim("cyl", "PortFire_Chain", stone, loc=(0.0, 0.0, 1.06), vertices=8, radius=0.018, depth=0.38))
    return parts


# ---------------------------------------------------------------------------
# 6. ROYAL WISHING FOUNTAIN SHRINE (fountain_wishing_shrine.glb)
#    Base grounded at Z=0, animated WishingLotus at pivot (0, 0, 2.38)
# ---------------------------------------------------------------------------
def build_wishing_fountain_shrine():
    marble = make_mat("WishFountain_Marble", (0.94, 0.95, 0.98), roughness=0.30, metallic=0.04, coat=0.22)
    gold = make_mat("WishFountain_GoldTrim", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.92, coat=0.30)
    water = make_mat("WishFountain_Water", (0.20, 0.86, 0.98), roughness=0.08, metallic=0.15, emission_srgb=(0.14, 0.76, 0.96), emission_strength=1.45, coat=0.60)
    lotus_pink = make_mat("WishFountain_LotusPink", (1.0, 0.62, 0.84), roughness=0.20, metallic=0.10, emission_srgb=(1.0, 0.52, 0.78), emission_strength=2.2)

    base_parts = []
    # Stepped octagonal white marble shrine plinth + grand basin
    base_parts.append(add_prim("cyl", "WishF_Step0", marble, loc=(0, 0, 0.14), vertices=8, radius=2.35, depth=0.28))
    base_parts.append(add_prim("cyl", "WishF_Step1", marble, loc=(0, 0, 0.36), vertices=8, radius=1.95, depth=0.18))
    base_parts.append(add_prim("cyl", "WishF_BasinWall", marble, loc=(0, 0, 0.72), vertices=12, radius=1.75, depth=0.56))
    base_parts.append(add_prim("torus", "WishF_BasinGold", gold, loc=(0, 0, 1.00), major_radius=1.74, minor_radius=0.085, major_segments=24, minor_segments=10))
    base_parts.append(add_prim("cyl", "WishF_PoolWater", water, loc=(0, 0, 0.88), vertices=16, radius=1.60, depth=0.22))

    # Central sculpted marble column + second upper water bowl
    base_parts.append(add_prim("cyl", "WishF_MidPillar", marble, loc=(0, 0, 1.24), vertices=12, radius=0.46, depth=0.92))
    base_parts.append(add_prim("cone", "WishF_UpperBowl", marble, loc=(0, 0, 1.66), vertices=14, radius1=0.36, radius2=0.98, depth=0.40))
    base_parts.append(add_prim("torus", "WishF_UpperRim", gold, loc=(0, 0, 1.86), major_radius=0.98, minor_radius=0.055))
    base_parts.append(add_prim("cyl", "WishF_UpperWater", water, loc=(0, 0, 1.82), vertices=14, radius=0.88, depth=0.10))
    # 4 gracefully arched water jets spilling from upper bowl into pool
    for i in range(4):
        a = math.tau * i / 4.0 + 0.4
        pts = [
            (math.cos(a) * 0.90, math.sin(a) * 0.90, 1.84),
            (math.cos(a) * 1.24, math.sin(a) * 1.24, 1.56),
            (math.cos(a) * 1.32, math.sin(a) * 1.32, 0.94),
        ]
        base_parts.append(build_tapered_spike(f"WishF_WaterJet_{i}", water, pts, [0.065, 0.075, 0.085], n_seg=8))
    base_parts.append(add_prim("cyl", "WishF_TopSpire", gold, loc=(0, 0, 2.04), vertices=10, radius=0.22, depth=0.38))
    base_obj = join_group(base_parts, "WishingFountainBase", pivot=(0.0, 0.0, 0.0))

    # Animated glowing lotus crown hovering & rotating at Z = 2.48
    lotus_parts = []
    lz = 2.48
    lotus_parts.append(add_prim("torus", "WishF_LotusHalo", gold, loc=(0, 0, lz), major_radius=0.48, minor_radius=0.042))
    lotus_parts.append(build_faceted_gem("WishF_LotusCore", water, (0, 0, lz + 0.06), rx=0.18, ry=0.18, rz=0.28, sides=8))
    for i in range(6):
        a = math.tau * i / 6.0
        lotus_parts.append(add_prim("cone", f"WishF_LotusPetal_{i}", lotus_pink, loc=(math.cos(a) * 0.30, math.sin(a) * 0.30, lz - 0.04), rot=(math.radians(48.0), 0.0, a - math.pi * 0.5), vertices=8, radius1=0.14, radius2=0.02, depth=0.38))
    lotus_obj = join_group(lotus_parts, "WishingLotus", pivot=(0.0, 0.0, lz))
    return [base_obj, lotus_obj]


# ---------------------------------------------------------------------------
# 7. SAKURA BLOSSOM GARDEN ARCH (sakura_gazebo_arch.glb)
#    Grounded at Z=0, spacious central span X=[-2.1, +2.1], Z=0..3.6m
# ---------------------------------------------------------------------------
def build_sakura_garden_arch():
    lacquer = make_mat("SakArch_CrimsonWood", (0.76, 0.16, 0.18), roughness=0.34, metallic=0.06, coat=0.28)
    stone = make_mat("SakArch_StonePlinth", (0.56, 0.58, 0.62), roughness=0.76, metallic=0.04)
    gold = make_mat("SakArch_GoldTrim", (1.0, 0.80, 0.24), roughness=0.20, metallic=0.90)
    blossom = make_mat("SakArch_SakuraPink", (1.0, 0.72, 0.86), roughness=0.38, metallic=0.02, emission_srgb=(1.0, 0.58, 0.78), emission_strength=0.45)
    lantern = make_mat("SakArch_LanternGlow", (1.0, 0.86, 0.44), roughness=0.16, metallic=0.05, emission_srgb=(1.0, 0.80, 0.34), emission_strength=3.2)

    parts = []
    # Stone pillar bases & tall sculpted vermilion posts (walkable clear span > 3.8m)
    for sgn in (-1.0, 1.0):
        px = sgn * 2.25
        parts.append(add_prim("cyl", f"SakArch_Stone_{sgn}", stone, loc=(px, 0.0, 0.25), vertices=8, radius=0.48, depth=0.50))
        parts.append(add_prim("cyl", f"SakArch_Post_{sgn}", lacquer, loc=(px, 0.0, 1.95), vertices=14, radius=0.24, depth=3.10))
        parts.append(add_prim("torus", f"SakArch_Ring_{sgn}", gold, loc=(px, 0.0, 1.10), major_radius=0.26, minor_radius=0.045))
        # Glowing hanging paper lantern tucked softly along inner shoulder of each pillar
        parts.append(add_prim("cyl", f"SakArch_LanternCord_{sgn}", gold, loc=(px - sgn * 0.46, 0.0, 2.86), vertices=8, radius=0.022, depth=0.34))
        parts.append(add_prim("sphere", f"SakArch_LanternBody_{sgn}", lantern, loc=(px - sgn * 0.46, 0.0, 2.58), scale=(0.18, 0.18, 0.25), segments=12, ring_count=8))
        parts.append(add_prim("cyl", f"SakArch_LanternCap_{sgn}", lacquer, loc=(px - sgn * 0.46, 0.0, 2.81), vertices=10, radius=0.16, depth=0.06))

    # Sweeping curved Japanese shrine top beam (Kasagi) & lower tie-beam (Nuki)
    kasagi_pts = []
    kasagi_rad = []
    for i in range(13):
        t = (i / 12.0) * 2.0 - 1.0
        x = t * 3.15
        z = 3.65 + (t * t) * 0.42
        kasagi_pts.append((x, 0.0, z))
        kasagi_rad.append(0.22 - abs(t) * 0.04)
    parts.append(build_tapered_spike("SakArch_KasagiTop", lacquer, kasagi_pts, kasagi_rad, n_seg=8))
    parts.append(add_prim("cube", "SakArch_NukiTie", lacquer, loc=(0.0, 0.0, 3.12), scale=(5.2, 0.24, 0.24)))
    parts.append(add_prim("cube", "SakArch_CenterPlaque", gold, loc=(0.0, 0.0, 3.38), scale=(0.68, 0.30, 0.56)))

    # Sculpted fluffy clusters of Sakura blossoms draping gracefully over pillars & crossbeam!
    blossom_clusters = [
        (-2.55, 0.18, 3.85, 0.52), (-1.95, -0.22, 3.56, 0.48), (-1.15, 0.16, 3.44, 0.42),
        (1.15, -0.18, 3.44, 0.44), (1.95, 0.20, 3.58, 0.50), (2.55, -0.16, 3.86, 0.52),
        (0.0, 0.20, 3.84, 0.46), (-2.38, -0.26, 2.75, 0.34), (2.38, 0.26, 2.75, 0.34),
    ]
    for bi, (bx, by, bz, brad) in enumerate(blossom_clusters):
        parts.append(add_prim("sphere", f"SakArch_Bloom_{bi}", blossom, loc=(bx, by, bz), scale=(brad, brad * 0.78, brad * 0.68), segments=12, ring_count=8))
    return parts


def export_asset(parts, glb_name, ao_name, join_all=True, ao_size=512):
    out_path = os.path.join(OUT_MODELS, glb_name)
    if join_all:
        joined = join_group(parts, ao_name, pivot=(0.0, 0.0, 0.0))
        export_objs = [joined]
        root_empty = None
    else:
        export_objs = list(parts)
        root_empty = bpy.data.objects.new(ao_name + "_Root", None)
        link_obj(root_empty)
        for o in export_objs:
            o.parent = root_empty

    gpu_utils.bake_ao_and_wire_gltf(
        export_objs,
        img_name=f"R30_{ao_name}_AO",
        size=ao_size,
        samples=16,
        distance=0.55,
        multiply_into_albedo=False,
    )

    bpy.ops.object.select_all(action="DESELECT")
    if root_empty is not None:
        root_empty.select_set(True)
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root_empty if root_empty is not None else export_objs[0]

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
        export_yup=True,
    )
    print(f"[ROUND30] Exported {glb_name} ({os.path.getsize(out_path)} bytes)")


def render_studio_preview():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    world = bpy.data.worlds.new("R30PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_linear((0.12, 0.16, 0.28)), 1.0)
        bg.inputs["Strength"].default_value = 0.78

    floor_mat = make_mat("PreviewFloor", (0.20, 0.25, 0.34), roughness=0.58, metallic=0.10)
    add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.15), scale=(26.0, 18.0, 0.30))

    placements = [
        ("acc_wings_fairy_leaf.glb", (-4.2, -1.6, 1.05), (0.0, 0.0, math.radians(164.0)), 1.25),
        ("acc_head_crystal_diadem.glb", (-1.7, -1.6, 0.70), (0.0, 0.0, math.radians(-14.0)), 4.60),
        ("chicken_hat_frog_hood.glb", (1.2, -1.6, -1.15), (0.0, 0.0, math.radians(16.0)), 2.25),
        ("chicken_hat_rose_beret.glb", (3.8, -1.6, -1.15), (0.0, 0.0, math.radians(-18.0)), 2.25),
        ("portable_healing_campfire.glb", (-4.2, 2.4, 0.0), (0.0, 0.0, math.radians(22.0)), 1.25),
        ("fountain_wishing_shrine.glb", (0.0, 2.5, 0.0), (0.0, 0.0, math.radians(18.0)), 0.78),
        ("sakura_gazebo_arch.glb", (4.5, 2.6, 0.0), (0.0, 0.0, math.radians(-18.0)), 0.62),
    ]
    for glb_name, loc, rot, sc in placements:
        path = os.path.join(OUT_MODELS, glb_name)
        if not os.path.exists(path):
            continue
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"Wrap_{glb_name}", None)
        link_obj(wrap)
        for r in roots:
            r.parent = wrap
        wrap.location = loc
        wrap.rotation_euler = rot
        wrap.scale = (sc, sc, sc)

    for nm, loc, rot, energy, col in [
        ("KeyLight", (6.0, -9.5, 8.8), (math.radians(52), 0, math.radians(26)), 1450.0, (1.0, 0.96, 0.90)),
        ("FillLight", (-7.5, -5.0, 5.2), (math.radians(60), 0, math.radians(-50)), 540.0, (0.68, 0.86, 1.0)),
        ("RimLight", (0.0, 8.5, 7.4), (math.radians(55), 0, math.radians(180)), 760.0, (0.68, 0.90, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 4.5
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 36.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.2, -11.4, 4.4))
    cam_obj.rotation_euler = (Vector((0.2, 0.4, 1.22)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND30] Saved OptiX studio preview: {PREVIEW_OUT}")


def main():
    specs = [
        (build_fairy_leaf_wings, "acc_wings_fairy_leaf.glb", "FairyLeafWings", True, 512),
        (build_crystal_diadem, "acc_head_crystal_diadem.glb", "CrystalDiadem", True, 512),
        (build_chicken_frog_hood, "chicken_hat_frog_hood.glb", "FrogHoodHat", True, 512),
        (build_chicken_rose_beret, "chicken_hat_rose_beret.glb", "RoseBeretHat", True, 512),
        (build_portable_campfire, "portable_healing_campfire.glb", "PortableCampfire", True, 512),
        (build_wishing_fountain_shrine, "fountain_wishing_shrine.glb", "WishingFountainShrine", False, 512),
        (build_sakura_garden_arch, "sakura_gazebo_arch.glb", "SakuraGardenArch", True, 512),
    ]

    for builder_fn, glb_name, ao_name, join_all, ao_sz in specs:
        clear_scene()
        gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
        parts = builder_fn()
        export_asset(parts, glb_name, ao_name, join_all=join_all, ao_size=ao_sz)

    clear_scene()
    for idx, (_, glb_name, _, _, _) in enumerate(specs):
        p = os.path.join(OUT_MODELS, glb_name)
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        for o in bpy.context.scene.objects:
            if o not in before and o.parent is None:
                o.location.x += (idx - 3.0) * 5.0
    blend_out = os.path.join(BLEND_DIR, "round30_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[ROUND30] Saved archive blend: {blend_out}")

    render_studio_preview()


if __name__ == "__main__":
    main()
