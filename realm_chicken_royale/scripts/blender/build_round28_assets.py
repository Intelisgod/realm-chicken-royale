"""
Round 28 — 3x Major Expansion Patch Blender 5.3.1 OptiX Asset Builder (RTX 4080 SUPER)
Exports 8 stylized fantasy 3D models with 512x512 OptiX-baked Ambient Occlusion:
  1. acc_wings_celestial_phoenix.glb — 10th Hero Back Accessory (Celestial Phoenix Flame Wings)
  2. acc_head_royal_cat_ears.glb     — 10th Hero Headgear (Royal Starlight Cat-Ears Headband)
  3. chicken_hat_dragon_hood.glb     — 14th Royal Chicken Hat (Baby Dragon Plush Hood)
  4. chicken_hat_star_beret.glb      — 15th Royal Chicken Hat (Starlight Royal Painter Beret)
  5. mount_wings_pegasus.glb         — Animated Feathered Pegasus Mount Wings (PegasusWingL / PegasusWingR)
  6. starfall_meteor_core.glb        — Starfall Meteor Shower Event Core (animated StarRing)
  7. cursed_golden_vault.glb         — Cursed Golden Vault Event Chest (animated VaultSeal)
  8. fantasy_observatory_gazebo.glb  — Royal Starlight Observatory Pavilion (animated AstrolabeRing)

Saves blender_source/round28_assets.blend and renders scratch/round28_assets_preview.png.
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
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\round28_assets_preview.png"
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


def build_feather_blade(name, mat, base_pt, tip_pt, width=0.14, thickness=0.022, bend_y=0.06):
    """Build a sculpted double-sided tapering fantasy feather blade from base_pt to tip_pt."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    p0 = Vector(base_pt)
    p1 = Vector(tip_pt)
    axis = p1 - p0
    length = axis.length
    fwd = axis.normalized()
    ref = Vector((0, 1, 0)) if abs(fwd.y) < 0.88 else Vector((0, 0, 1))
    side = fwd.cross(ref).normalized()
    nrm = side.cross(fwd).normalized()

    steps = [(0.0, 0.25), (0.28, 0.95), (0.62, 1.0), (0.85, 0.58), (1.0, 0.06)]
    rings = []
    for t, w_mul in steps:
        c = p0 + fwd * (length * t) + Vector((0, bend_y * math.sin(t * math.pi), 0))
        hw = width * 0.5 * w_mul
        ht = thickness * 0.5 * (1.0 - 0.55 * t)
        ring = [
            bm.verts.new(c + side * hw),
            bm.verts.new(c + nrm * ht),
            bm.verts.new(c - side * hw),
            bm.verts.new(c - nrm * ht),
        ]
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            nj = (j + 1) % 4
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. CELESTIAL PHOENIX FLAME WINGS (10th Back Acc — acc_wings_celestial_phoenix.glb)
#    Centered at (0,0,0), +Y is behind hero's back, +Z is up. Prefix: Phoenix_
# ---------------------------------------------------------------------------
def build_celestial_phoenix_wings():
    gold = make_mat("Phoenix_RoyalGold", (1.0, 0.80, 0.20), roughness=0.18, metallic=0.94, coat=0.30)
    crimson = make_mat("Phoenix_CrimsonFeather", (0.94, 0.22, 0.12), roughness=0.34, metallic=0.14, emission_srgb=(0.95, 0.22, 0.08), emission_strength=1.4, coat=0.35)
    ember = make_mat("Phoenix_SolarEmber", (1.0, 0.62, 0.12), roughness=0.16, metallic=0.22, emission_srgb=(1.0, 0.58, 0.10), emission_strength=3.0, coat=0.45)
    sun_core = make_mat("Phoenix_SunCore", (1.0, 0.94, 0.52), roughness=0.08, metallic=0.18, emission_srgb=(1.0, 0.88, 0.36), emission_strength=4.5)

    parts = []
    # Ornate Phoenix Crest Clasp on spine
    parts.append(add_prim("cyl", "Phoenix_Clasp", gold, loc=(0.0, 0.055, 0.0), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.095, depth=0.035))
    parts.append(build_faceted_gem("Phoenix_SunGem", sun_core, (0.0, 0.082, 0.0), rx=0.055, ry=0.025, rz=0.088, sides=6))

    for sgn in (-1.0, 1.0):
        # Sweeping gilded leading wing arch
        parts.append(build_tapered_spike(
            f"Phoenix_Arch_{sgn}",
            gold,
            [(sgn * 0.07, 0.07, 0.03), (sgn * 0.34, 0.16, 0.34), (sgn * 0.72, 0.28, 0.60), (sgn * 1.12, 0.40, 0.72)],
            [0.028, 0.032, 0.024, 0.008],
            n_seg=6,
        ))
        # Upper primary fiery phoenix pinions (5 sweeping flame feathers)
        upper_specs = [
            (0.24, 0.15, 0.24, 0.88, 0.40, 0.82, 0.16, ember),
            (0.36, 0.19, 0.32, 1.12, 0.46, 0.68, 0.17, sun_core),
            (0.46, 0.22, 0.34, 1.24, 0.50, 0.46, 0.16, ember),
            (0.50, 0.23, 0.26, 1.16, 0.48, 0.22, 0.15, crimson),
            (0.44, 0.22, 0.14, 1.00, 0.44, -0.02, 0.14, crimson),
        ]
        for idx, (bx, by, bz, tx, ty, tz, w, m) in enumerate(upper_specs):
            parts.append(build_feather_blade(
                f"Phoenix_UpperF_{sgn}_{idx}",
                m,
                (sgn * bx, by, bz),
                (sgn * tx, ty, tz),
                width=w,
                thickness=0.026,
                bend_y=0.06,
            ))
        # Lower cascading crimson-gold tail-plume feathers (4 layers)
        lower_specs = [
            (0.18, 0.12, 0.04, 0.78, 0.34, -0.22, 0.14, crimson),
            (0.16, 0.11, -0.04, 0.68, 0.30, -0.44, 0.13, ember),
            (0.14, 0.10, -0.10, 0.52, 0.26, -0.60, 0.12, crimson),
            (0.12, 0.09, -0.15, 0.34, 0.22, -0.68, 0.11, ember),
        ]
        for idx, (bx, by, bz, tx, ty, tz, w, m) in enumerate(lower_specs):
            parts.append(build_feather_blade(
                f"Phoenix_LowerF_{sgn}_{idx}",
                m,
                (sgn * bx, by, bz),
                (sgn * tx, ty, tz),
                width=w,
                thickness=0.024,
                bend_y=0.04,
            ))
    return parts


# ---------------------------------------------------------------------------
# 2. ROYAL STARLIGHT CAT-EARS HEADBAND (10th Hero Headgear — acc_head_royal_cat_ears.glb)
#    Headband centered at (0,0,0), brow front = -Y (+Z Godot), Prefix: CatEar_
# ---------------------------------------------------------------------------
def build_royal_cat_ears():
    gold = make_mat("CatEar_RoseGold", (0.98, 0.78, 0.42), roughness=0.20, metallic=0.90, coat=0.25)
    velvet = make_mat("CatEar_MidnightVelvet", (0.18, 0.16, 0.30), roughness=0.52, metallic=0.10)
    pink_inner = make_mat("CatEar_PastelPink", (1.0, 0.62, 0.80), roughness=0.30, metallic=0.05, emission_srgb=(1.0, 0.56, 0.76), emission_strength=1.2)
    star_gem = make_mat("CatEar_StarSapphire", (0.32, 0.94, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.28, 0.92, 1.0), emission_strength=4.2)
    pearl = make_mat("CatEar_PearlWhite", (0.98, 0.96, 0.94), roughness=0.22, metallic=0.18)

    parts = []
    # Delicate golden arch headband hugging the crown
    band_pts = []
    for i in range(15):
        a = -math.pi * 0.56 + (math.pi * 1.12) * (i / 14.0)
        x = math.sin(a) * 0.140
        z = math.cos(a) * 0.118 - 0.045
        y = -0.020 + abs(x) * 0.10
        band_pts.append((x, y, z))
    parts.append(build_tapered_spike("CatEar_Band", gold, band_pts, [0.011] * 15, n_seg=8))

    # Front starlight tiara gem brooch centered on brow
    parts.append(build_faceted_gem("CatEar_CenterStar", star_gem, (0.0, -0.032, 0.082), rx=0.022, ry=0.014, rz=0.028, sides=6))
    parts.append(add_prim("sphere", "CatEar_PearlL", pearl, loc=(-0.028, -0.028, 0.078), radius=0.009, segments=10, ring_count=6))
    parts.append(add_prim("sphere", "CatEar_PearlR", pearl, loc=(0.028, -0.028, 0.078), radius=0.009, segments=10, ring_count=6))

    # Cute plush sculpted triangular cat ears with glowing pink inner recess + golden star bell charms!
    for sgn in (-1.0, 1.0):
        ex = sgn * 0.088
        ez = 0.068
        # Outer dark velvet triangular ear cone (flattened front-to-back & angled jauntily outward)
        parts.append(add_prim(
            "cone",
            f"CatEar_Outer_{sgn}",
            velvet,
            loc=(ex, -0.014, ez + 0.055),
            rot=(math.radians(8.0), math.radians(sgn * 20.0), math.radians(sgn * 12.0)),
            scale=(1.0, 0.55, 1.15),
            vertices=12,
            radius1=0.054,
            radius2=0.006,
            depth=0.115,
        ))
        # Cute pastel-pink glowing inner ear patch facing front (-Y)
        parts.append(add_prim(
            "cone",
            f"CatEar_Inner_{sgn}",
            pink_inner,
            loc=(ex - sgn * 0.003, -0.028, ez + 0.048),
            rot=(math.radians(8.0), math.radians(sgn * 20.0), math.radians(sgn * 12.0)),
            scale=(1.0, 0.42, 1.05),
            vertices=10,
            radius1=0.036,
            radius2=0.004,
            depth=0.084,
        ))
        # Golden ear cuff ring & tiny dangling starlight bell on outer ear rim!
        parts.append(add_prim(
            "torus",
            f"CatEar_GoldCuff_{sgn}",
            gold,
            loc=(ex + sgn * 0.032, -0.014, ez + 0.036),
            rot=(math.radians(90.0), 0.0, math.radians(sgn * 25.0)),
            major_radius=0.018,
            minor_radius=0.004,
        ))
        parts.append(add_prim("sphere", f"CatEar_Bell_{sgn}", gold, loc=(ex + sgn * 0.042, -0.022, ez + 0.012), radius=0.014, segments=10, ring_count=6))
        parts.append(build_faceted_gem(f"CatEar_EarGem_{sgn}", star_gem, (ex + sgn * 0.042, -0.032, ez + 0.012), rx=0.008, ry=0.006, rz=0.009, sides=6))
    return parts


# ---------------------------------------------------------------------------
# 3. BABY DRAGON PLUSH HOOD (14th Chicken Hat — chicken_hat_dragon_hood.glb)
#    Perched at chicken crown cz = 0.995, front brow = -Y (+Z Godot toward beak!)
# ---------------------------------------------------------------------------
def build_chicken_dragon_hood():
    jade = make_mat("DragHood_JadePlush", (0.14, 0.76, 0.48), roughness=0.58, metallic=0.04)
    belly_cream = make_mat("DragHood_HornCream", (0.98, 0.92, 0.72), roughness=0.42, metallic=0.05)
    gold_spine = make_mat("DragHood_GoldSpine", (1.0, 0.76, 0.18), roughness=0.26, metallic=0.65)
    eye_amber = make_mat("DragHood_AmberEye", (1.0, 0.84, 0.16), roughness=0.10, metallic=0.08, emission_srgb=(1.0, 0.78, 0.12), emission_strength=2.2)
    pupil = make_mat("DragHood_Pupil", (0.06, 0.06, 0.08), roughness=0.15, metallic=0.1)
    cheek_pink = make_mat("DragHood_Blush", (1.0, 0.48, 0.62), roughness=0.50, metallic=0.02)

    parts = []
    cz = 0.995
    # Plush emerald dragon hood dome hugging chicken's crown
    parts.append(build_open_hemisphere("DragHood_Dome", jade, (0.0, 0.0, cz), rx=0.285, ry=0.275, rz=0.215))
    # Cute rounded dragon snout visor jutting slightly forward over brow (-Y)
    parts.append(add_prim("sphere", "DragHood_Snout", jade, loc=(0.0, -0.22, cz + 0.055), scale=(0.20, 0.14, 0.10), segments=14, ring_count=8))
    for sgn in (-1.0, 1.0):
        # Adorable cartoon dragon nostrils & glowing amber hood eyes on brow!
        parts.append(add_prim("sphere", f"DragHood_Nostril_{sgn}", pupil, loc=(sgn * 0.068, -0.345, cz + 0.072), radius=0.018, segments=8, ring_count=6))
        parts.append(add_prim("sphere", f"DragHood_EyeWhite_{sgn}", eye_amber, loc=(sgn * 0.115, -0.235, cz + 0.138), radius=0.055, segments=12, ring_count=8))
        parts.append(add_prim("sphere", f"DragHood_Pupil_{sgn}", pupil, loc=(sgn * 0.120, -0.282, cz + 0.142), scale=(0.65, 0.55, 1.0), radius=0.028, segments=10, ring_count=6))
        parts.append(add_prim("sphere", f"DragHood_Cheek_{sgn}", cheek_pink, loc=(sgn * 0.245, -0.105, cz + 0.045), scale=(0.045, 0.055, 0.032), segments=8, ring_count=6))
        # Curved baby dragon plush horns sweeping upward & back!
        parts.append(build_tapered_spike(
            f"DragHood_Horn_{sgn}",
            belly_cream,
            [(sgn * 0.14, 0.02, cz + 0.16), (sgn * 0.22, 0.08, cz + 0.27), (sgn * 0.25, 0.16, cz + 0.36)],
            [0.052, 0.038, 0.010],
            n_seg=10,
        ))
        # Cute little dragon ear fins beside horns
        parts.append(add_prim("cone", f"DragHood_Ear_{sgn}", jade, loc=(sgn * 0.255, 0.03, cz + 0.115), rot=(0.0, math.radians(sgn * 65.0), math.radians(-sgn * 15.0)), vertices=8, radius1=0.052, radius2=0.008, depth=0.11))

    # Row of 3 cute golden dorsal dragon spikes running down the center crest!
    for si, (py, pz, sz) in enumerate([(0.02, cz + 0.235, 0.085), (0.14, cz + 0.205, 0.078), (0.24, cz + 0.135, 0.068)]):
        parts.append(add_prim("cone", f"DragHood_Spine_{si}", gold_spine, loc=(0.0, py, pz), rot=(math.radians(-22.0 - si * 18.0), 0.0, 0.0), vertices=6, radius1=0.042, radius2=0.006, depth=sz))
    return parts


# ---------------------------------------------------------------------------
# 4. STARLIGHT ROYAL PAINTER BERET (15th Chicken Hat — chicken_hat_star_beret.glb)
#    Perched at chicken crown cz = 0.995, front = -Y
# ---------------------------------------------------------------------------
def build_chicken_star_beret():
    velvet = make_mat("Beret_StarIndigo", (0.36, 0.24, 0.78), roughness=0.58, metallic=0.06)
    band = make_mat("Beret_CreamBand", (0.96, 0.92, 0.86), roughness=0.50, metallic=0.04)
    gold = make_mat("Beret_StarGold", (1.0, 0.82, 0.24), roughness=0.18, metallic=0.92, emission_srgb=(1.0, 0.76, 0.18), emission_strength=1.4)
    ribbon = make_mat("Beret_RoseRibbon", (1.0, 0.44, 0.66), roughness=0.45, metallic=0.04)
    gem = make_mat("Beret_StarCyan", (0.32, 0.94, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.28, 0.92, 1.0), emission_strength=3.8)

    parts = []
    cz = 0.995
    # Snug cream beret headband ring
    parts.append(add_prim("torus", "Beret_RimBand", band, loc=(0.0, 0.0, cz + 0.02), major_radius=0.258, minor_radius=0.032))
    # Fluffy oversized jaunty tilted beret puff!
    parts.append(add_prim("sphere", "Beret_Puff", velvet, loc=(0.055, 0.025, cz + 0.125), rot=(math.radians(-8.0), math.radians(16.0), 0.0), scale=(0.365, 0.345, 0.148), segments=20, ring_count=10))
    # Cute beret top stem
    parts.append(build_tapered_spike("Beret_Stem", velvet, [(0.06, 0.03, cz + 0.255), (0.09, 0.04, cz + 0.325)], [0.024, 0.012], n_seg=8))
    # Sparkling 4-point Golden Star Brooch on front-left (-Y) with sapphire center!
    for rot_z in (0.0, math.radians(45.0)):
        parts.append(add_prim("cube", f"Beret_Star_{rot_z:.1f}", gold, loc=(-0.10, -0.285, cz + 0.115), rot=(math.radians(78.0), rot_z, math.radians(-18.0)), scale=(0.095, 0.095, 0.022)))
    parts.append(build_faceted_gem("Beret_StarGem", gem, (-0.10, -0.300, cz + 0.115), rx=0.028, ry=0.016, rz=0.028, sides=6))
    # Two cute fluttering rose-pink ribbons streaming off right-back rim!
    parts.append(build_feather_blade("Beret_Ribbon1", ribbon, (0.24, 0.10, cz + 0.05), (0.39, 0.26, cz - 0.04), width=0.075, thickness=0.014, bend_y=0.02))
    parts.append(build_feather_blade("Beret_Ribbon2", ribbon, (0.21, 0.14, cz + 0.04), (0.32, 0.34, cz - 0.07), width=0.062, thickness=0.014, bend_y=0.02))
    return parts


# ---------------------------------------------------------------------------
# 5. WINGED PEGASUS MOUNT ARMOR (mount_wings_pegasus.glb)
#    Built in Horse.glb root coordinates (horse faces -Y, saddle back Z~3.3, X~±0.56)
#    Separated pivot nodes: PegasusWingL & PegasusWingR for live wing-flap animation!
# ---------------------------------------------------------------------------
def build_mount_wings_pegasus():
    feather_white = make_mat("Mount_Cloth_Primary", (0.96, 0.97, 1.0), roughness=0.34, metallic=0.10, coat=0.25)
    gold = make_mat("Mount_Gold_Trim", (1.0, 0.80, 0.24), roughness=0.20, metallic=0.92, coat=0.25)
    armor = make_mat("Mount_Armor_Plate", (0.86, 0.90, 0.98), roughness=0.26, metallic=0.72, coat=0.25)
    gem = make_mat("Mount_Gem_Glow", (0.32, 0.94, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.28, 0.94, 1.0), emission_strength=3.6)

    wing_nodes = []
    for tag, sgn in (("PegasusWingL", -1.0), ("PegasusWingR", 1.0)):
        px = sgn * 0.56
        py = -0.32
        pz = 3.24
        wparts = []
        # Sculpted gilded shoulder wing-harness socket flush on saddlecloth flank
        wparts.append(add_prim("sphere", f"{tag}_Socket", armor, loc=(px, py, pz), scale=(0.18, 0.30, 0.24), segments=12, ring_count=8))
        wparts.append(build_faceted_gem(f"{tag}_SocketGem", gem, (px + sgn * 0.15, py, pz + 0.04), rx=0.06, ry=0.11, rz=0.12, sides=6))
        # Sweeping golden leading bone arch rising gracefully outward & backward (+Y)
        wparts.append(build_tapered_spike(
            f"{tag}_Arch",
            gold,
            [(px, py, pz + 0.08), (px + sgn * 0.68, py + 0.28, pz + 0.88), (px + sgn * 1.55, py + 0.72, pz + 1.56), (px + sgn * 2.38, py + 1.18, pz + 1.85)],
            [0.11, 0.10, 0.075, 0.025],
            n_seg=8,
        ))
        # Upper primary soaring Pegasus wing feathers (6 layered sculpted blades)
        primary_specs = [
            (0.38, 0.18, 0.50, 1.55, 1.10, 1.82, 0.44),
            (0.68, 0.32, 0.82, 2.25, 1.48, 1.72, 0.48),
            (0.95, 0.46, 1.02, 2.52, 1.72, 1.38, 0.46),
            (1.02, 0.54, 0.92, 2.38, 1.78, 0.94, 0.44),
            (0.88, 0.52, 0.66, 2.08, 1.66, 0.50, 0.42),
            (0.66, 0.44, 0.38, 1.68, 1.44, 0.12, 0.40),
        ]
        for idx, (bx, by, bz, tx, ty, tz, w) in enumerate(primary_specs):
            wparts.append(build_feather_blade(
                f"{tag}_PrimF_{idx}",
                feather_white,
                (px + sgn * bx, py + by, pz + bz),
                (px + sgn * tx, py + ty, pz + tz),
                width=w,
                thickness=0.095,
                bend_y=0.14,
            ))
        # Secondary inner plumage coverts (4 golden-tipped feathers)
        sec_specs = [
            (0.24, 0.14, 0.24, 1.24, 0.92, 0.98, 0.36),
            (0.30, 0.18, 0.14, 1.32, 1.04, 0.52, 0.34),
            (0.26, 0.20, 0.02, 1.16, 1.06, 0.08, 0.32),
            (0.20, 0.22, -0.08, 0.92, 0.98, -0.26, 0.30),
        ]
        for idx, (bx, by, bz, tx, ty, tz, w) in enumerate(sec_specs):
            wparts.append(build_feather_blade(
                f"{tag}_SecF_{idx}",
                gold if idx == 0 else feather_white,
                (px + sgn * bx, py + by, pz + bz),
                (px + sgn * tx, py + ty, pz + tz),
                width=w,
                thickness=0.082,
                bend_y=0.10,
            ))
        wing_nodes.append(join_group(wparts, tag, (px, py, pz)))
    return wing_nodes


# ---------------------------------------------------------------------------
# 6. STARFALL METEOR CORE (starfall_meteor_core.glb)
#    Dynamic Realm Event harvestable meteorite (~2.4m tall, grounded Z=0)
#    Separated nodes: MeteorRock + animated orbiting StarRing!
# ---------------------------------------------------------------------------
def build_starfall_meteor_core():
    rock = make_mat("Meteor_CosmicBasalt", (0.16, 0.17, 0.26), roughness=0.72, metallic=0.22)
    vein = make_mat("Meteor_StarlightCrystal", (0.24, 0.94, 1.0), roughness=0.08, metallic=0.16, emission_srgb=(0.22, 0.92, 1.0), emission_strength=4.6, coat=0.60)
    gold = make_mat("Meteor_CelestialGold", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.94, emission_srgb=(1.0, 0.72, 0.16), emission_strength=1.5)
    core_magma = make_mat("Meteor_SolarCore", (1.0, 0.62, 0.18), roughness=0.10, metallic=0.12, emission_srgb=(1.0, 0.56, 0.12), emission_strength=4.2)

    rock_parts = []
    # Scorched impact crater rim rocks around Z=0
    for i in range(8):
        a = i * math.tau / 8.0
        r_dist = 1.15 + (0.14 if i % 2 == 0 else -0.06)
        rock_parts.append(add_prim(
            "cube",
            f"Meteor_CraterRock_{i}",
            rock,
            loc=(math.cos(a) * r_dist, math.sin(a) * r_dist, 0.20),
            rot=(math.radians(22.0), math.radians(-18.0), a),
            scale=(0.55, 0.42, 0.36),
        ))
    # Central jagged meteorite boulder embedded at dramatic angle
    rock_parts.append(build_faceted_gem("Meteor_MainBoulder", rock, (0.0, 0.0, 1.12), rx=0.88, ry=0.82, rz=1.08, sides=7))
    rock_parts.append(build_faceted_gem("Meteor_SideShardL", rock, (-0.52, 0.26, 0.78), rx=0.45, ry=0.42, rz=0.58, sides=6))
    rock_parts.append(build_faceted_gem("Meteor_SideShardR", rock, (0.48, -0.28, 0.82), rx=0.42, ry=0.45, rz=0.55, sides=6))

    # Radiant cyan-gold starlight crystal spires erupting from meteorite fissures!
    for k, (px, py, pz, rx, rz_h) in enumerate([
        (0.0, 0.0, 2.02, 0.26, 0.72),
        (-0.42, -0.35, 1.56, 0.19, 0.52),
        (0.45, 0.32, 1.52, 0.18, 0.48),
        (0.28, -0.50, 1.18, 0.15, 0.40),
        (-0.36, 0.44, 1.24, 0.16, 0.42),
    ]):
        rock_parts.append(build_faceted_gem(f"Meteor_StarSpire_{k}", vein if k % 2 == 0 else core_magma, (px, py, pz), rx=rx, ry=rx, rz=rz_h, sides=6))

    meteor_rock = join_group(rock_parts, "MeteorRock", (0.0, 0.0, 0.0))

    # Orbiting tilted golden star-astrolabe ring around the meteorite core!
    ring_parts = [
        add_prim("torus", "Meteor_OrbitRing1", gold, loc=(0.0, 0.0, 1.48), rot=(math.radians(24.0), math.radians(-14.0), 0.0), major_radius=1.32, minor_radius=0.048),
    ]
    for si in range(4):
        a = si * math.tau / 4.0
        ring_parts.append(build_faceted_gem(f"Meteor_OrbitNode_{si}", vein, (math.cos(a) * 1.32, math.sin(a) * 1.32, 1.48), rx=0.10, ry=0.10, rz=0.16, sides=6))
    star_ring = join_group(ring_parts, "StarRing", (0.0, 0.0, 1.48))

    return [meteor_rock, star_ring]


# ---------------------------------------------------------------------------
# 7. CURSED ROYAL GOLDEN VAULT (cursed_golden_vault.glb)
#    Dynamic Realm Event high-tier vault (~2.8m tall, grounded Z=0)
#    Separated nodes: VaultBody + animated hovering VaultSeal!
# ---------------------------------------------------------------------------
def build_cursed_golden_vault():
    obsidian = make_mat("Vault_RoyalObsidian", (0.14, 0.12, 0.24), roughness=0.36, metallic=0.52)
    gold = make_mat("Vault_RoyalGold", (1.0, 0.80, 0.20), roughness=0.18, metallic=0.94, coat=0.30)
    amethyst = make_mat("Vault_CursedAmethyst", (0.78, 0.24, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.76, 0.22, 1.0), emission_strength=4.2)
    sun_gold = make_mat("Vault_TreasureGlow", (1.0, 0.88, 0.30), roughness=0.12, metallic=0.40, emission_srgb=(1.0, 0.82, 0.22), emission_strength=3.6)

    body_parts = []
    # Stepped circular royal obsidian & gold dais platform
    body_parts.append(add_prim("cyl", "Vault_PlinthLow", obsidian, loc=(0.0, 0.0, 0.14), vertices=12, radius=1.72, depth=0.28))
    body_parts.append(add_prim("cyl", "Vault_PlinthTop", obsidian, loc=(0.0, 0.0, 0.36), vertices=12, radius=1.42, depth=0.20))
    body_parts.append(add_prim("torus", "Vault_PlinthGold", gold, loc=(0.0, 0.0, 0.44), major_radius=1.44, minor_radius=0.055))

    # Grand vaulted treasure chest body & arched lid facing -Y (+Z Godot)
    body_parts.append(add_prim("cube", "Vault_ChestBase", obsidian, loc=(0.0, 0.0, 0.92), scale=(1.76, 1.18, 0.92)))
    body_parts.append(add_prim("cyl", "Vault_ChestLid", obsidian, loc=(0.0, 0.0, 1.38), rot=(0.0, math.radians(90.0), 0.0), vertices=14, radius=0.59, depth=1.76))
    # Heavy golden banding straps & corner armor caps
    for bx in (-0.82, -0.34, 0.34, 0.82):
        body_parts.append(add_prim("cube", f"Vault_BandB_{bx}", gold, loc=(bx, 0.0, 0.92), scale=(0.12, 1.24, 0.96)))
        body_parts.append(add_prim("cyl", f"Vault_BandL_{bx}", gold, loc=(bx, 0.0, 1.38), rot=(0.0, math.radians(90.0), 0.0), vertices=14, radius=0.62, depth=0.12))
    # Glowing golden treasure seam & giant front keyhole emblem facing -Y!
    body_parts.append(add_prim("cube", "Vault_GoldSeam", sun_gold, loc=(0.0, -0.60, 1.32), scale=(1.54, 0.06, 0.10)))
    body_parts.append(add_prim("cyl", "Vault_LockPlate", gold, loc=(0.0, -0.63, 1.28), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.24, depth=0.08))
    body_parts.append(build_faceted_gem("Vault_LockGem", amethyst, (0.0, -0.68, 1.28), rx=0.11, ry=0.05, rz=0.15, sides=6))

    # 4 corner amethyst crystal ward pylons guarding the vault
    for sx in (-1.18, 1.18):
        for sy in (-0.96, 0.96):
            body_parts.append(add_prim("cyl", f"Vault_Pylon_{sx}_{sy}", obsidian, loc=(sx, sy, 0.78), vertices=6, radius=0.16, depth=0.72))
            body_parts.append(build_faceted_gem(f"Vault_PylonGem_{sx}_{sy}", amethyst, (sx, sy, 1.28), rx=0.13, ry=0.13, rz=0.24, sides=6))

    vault_body = join_group(body_parts, "VaultBody", (0.0, 0.0, 0.0))

    # Floating rotating Cursed Crown Seal Ring hovering above the chest!
    seal_parts = [
        add_prim("torus", "Vault_SealRing", gold, loc=(0.0, 0.0, 2.38), major_radius=0.82, minor_radius=0.055),
        build_faceted_gem("Vault_SealCenter", amethyst, (0.0, 0.0, 2.52), rx=0.18, ry=0.18, rz=0.30, sides=6),
    ]
    for si in range(6):
        a = si * math.tau / 6.0
        seal_parts.append(build_faceted_gem(f"Vault_SealGem_{si}", sun_gold, (math.cos(a) * 0.82, math.sin(a) * 0.82, 2.40), rx=0.08, ry=0.08, rz=0.13, sides=6))
    vault_seal = join_group(seal_parts, "VaultSeal", (0.0, 0.0, 2.40))

    return [vault_body, vault_seal]


# ---------------------------------------------------------------------------
# 8. ROYAL STARLIGHT OBSERVATORY GAZEBO (fantasy_observatory_gazebo.glb)
#    Grand fantasy pavilion landmark (~7.2m tall, radius ~3.6m, grounded Z=0)
#    Separated nodes: GazeboStructure + animated rotating AstrolabeRing!
# ---------------------------------------------------------------------------
def build_observatory_gazebo():
    marble = make_mat("Obs_WhiteMarble", (0.94, 0.93, 0.90), roughness=0.42, metallic=0.08)
    slate = make_mat("Obs_RoyalSlate", (0.34, 0.38, 0.50), roughness=0.64, metallic=0.16)
    sapphire_dome = make_mat("Obs_SapphireDome", (0.14, 0.34, 0.78), roughness=0.22, metallic=0.45, coat=0.45)
    gold = make_mat("Obs_RoyalGold", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.94, coat=0.28)
    star_glow = make_mat("Obs_StarGlow", (0.32, 0.94, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.28, 0.92, 1.0), emission_strength=4.2)
    brazier = make_mat("Obs_WarmGlow", (1.0, 0.78, 0.28), roughness=0.10, emission_srgb=(1.0, 0.72, 0.20), emission_strength=4.0)

    parts = []
    # 2-tier circular white marble & slate terrace floor
    parts.append(add_prim("cyl", "Obs_StepLow", slate, loc=(0.0, 0.0, 0.16), vertices=12, radius=3.75, depth=0.32))
    parts.append(add_prim("cyl", "Obs_StepHigh", marble, loc=(0.0, 0.0, 0.42), vertices=12, radius=3.30, depth=0.24))
    parts.append(add_prim("torus", "Obs_FloorGoldRing", gold, loc=(0.0, 0.0, 0.54), major_radius=1.55, minor_radius=0.045))

    # 6 fluted marble columns with golden capitals & ornate eaves ring
    for i in range(6):
        a = i * math.tau / 6.0 + math.radians(30.0)
        cx, cy = math.cos(a) * 2.85, math.sin(a) * 2.85
        parts.append(add_prim("cyl", f"Obs_ColBase_{i}", slate, loc=(cx, cy, 0.72), vertices=10, radius=0.30, depth=0.38))
        parts.append(add_prim("cyl", f"Obs_ColShaft_{i}", marble, loc=(cx, cy, 2.38), vertices=12, radius=0.21, depth=3.05))
        parts.append(add_prim("cyl", f"Obs_ColCap_{i}", gold, loc=(cx, cy, 3.98), vertices=10, radius=0.32, depth=0.24))
        # Glowing lantern crystal mounted at top of alternating columns
        if i % 2 == 0:
            parts.append(add_prim("sphere", f"Obs_Brazier_{i}", brazier, loc=(cx * 0.90, cy * 0.90, 3.45), radius=0.16, segments=10, ring_count=8))

    # Upper marble cornice & grand ribbed sapphire observatory dome + golden star spire!
    parts.append(add_prim("cyl", "Obs_Cornice", marble, loc=(0.0, 0.0, 4.28), vertices=12, radius=3.26, depth=0.40))
    parts.append(add_prim("torus", "Obs_CorniceGold", gold, loc=(0.0, 0.0, 4.46), major_radius=3.22, minor_radius=0.09))
    parts.append(build_open_hemisphere("Obs_Dome", sapphire_dome, (0.0, 0.0, 4.48), rx=2.98, ry=2.98, rz=2.05, n_ring=8, n_seg=18))
    # 6 golden meridian ribs hugging the sapphire dome
    for i in range(6):
        a = i * math.tau / 6.0
        rib_pts = []
        for k in range(7):
            phi = (k / 6.0) * (math.pi * 0.49)
            r = math.cos(phi) * 3.04
            z = 4.48 + math.sin(phi) * 2.10
            rib_pts.append((math.cos(a) * r, math.sin(a) * r, z))
        parts.append(build_tapered_spike(f"Obs_DomeRib_{i}", gold, rib_pts, [0.065, 0.06, 0.055, 0.05, 0.045, 0.04, 0.035], n_seg=6))
    # Tall celestial star spire finial atop the dome
    parts.append(add_prim("cyl", "Obs_FinialBase", gold, loc=(0.0, 0.0, 6.62), vertices=10, radius=0.38, depth=0.28))
    parts.append(add_prim("cone", "Obs_Spire", gold, loc=(0.0, 0.0, 7.15), vertices=8, radius1=0.14, radius2=0.02, depth=0.92))
    parts.append(build_faceted_gem("Obs_SpireStar", star_glow, (0.0, 0.0, 7.72), rx=0.22, ry=0.22, rz=0.34, sides=6))

    # Central marble astrolabe pedestal inside gazebo
    parts.append(add_prim("cyl", "Obs_Pedestal", marble, loc=(0.0, 0.0, 1.05), vertices=10, radius=0.46, depth=1.05))
    parts.append(add_prim("torus", "Obs_PedestalGold", gold, loc=(0.0, 0.0, 1.56), major_radius=0.48, minor_radius=0.05))

    gazebo_body = join_group(parts, "GazeboStructure", (0.0, 0.0, 0.0))

    # Animated rotating golden Celestial Astrolabe Sphere centerpiece hovering above pedestal!
    astro_parts = [
        add_prim("torus", "Obs_AstroRing1", gold, loc=(0.0, 0.0, 2.38), rot=(math.radians(32.0), 0.0, 0.0), major_radius=0.72, minor_radius=0.042),
        add_prim("torus", "Obs_AstroRing2", gold, loc=(0.0, 0.0, 2.38), rot=(math.radians(-42.0), math.radians(65.0), 0.0), major_radius=0.56, minor_radius=0.036),
        build_faceted_gem("Obs_AstroCore", star_glow, (0.0, 0.0, 2.38), rx=0.22, ry=0.22, rz=0.28, sides=8),
    ]
    astrolabe_ring = join_group(astro_parts, "AstrolabeRing", (0.0, 0.0, 2.38))

    return [gazebo_body, astrolabe_ring]


def export_asset(parts, glb_name, ao_name, join_all=True, ao_size=512):
    out_path = os.path.join(OUT_MODELS, glb_name)
    if join_all:
        obj = join_group(parts, ao_name, (0.0, 0.0, 0.0))
        export_objs = [obj]
    else:
        export_objs = list(parts)

    for o in export_objs:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")

    gpu_utils.bake_ao_and_wire_gltf(export_objs, img_name=ao_name, size=ao_size, samples=16, multiply_into_albedo=False)

    root_empty = None
    if not join_all and len(export_objs) > 1:
        root_empty = bpy.data.objects.new(ao_name + "_Root", None)
        link_obj(root_empty)
        for o in export_objs:
            o.parent = root_empty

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
    print(f"[ROUND28] Exported {glb_name} ({os.path.getsize(out_path)} bytes)")
    return root_empty if root_empty is not None else export_objs[0]


def render_studio_preview(specs):
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    world = bpy.data.worlds.new("R28PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_linear((0.12, 0.16, 0.28)), 1.0)
        bg.inputs["Strength"].default_value = 0.72

    floor_mat = make_mat("PreviewFloor", (0.20, 0.24, 0.34), roughness=0.58, metallic=0.12)
    add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.15), scale=(26.0, 18.0, 0.30))

    # 2 clean studio rows of 4 assets
    placements = [
        ("acc_wings_celestial_phoenix.glb", (-4.8, -1.6, 1.15), (0.0, 0.0, math.radians(150.0)), 1.25),
        ("acc_head_royal_cat_ears.glb", (-1.8, -1.6, 0.90), (0.0, 0.0, math.radians(-16.0)), 4.20),
        ("chicken_hat_dragon_hood.glb", (1.2, -1.6, -1.25), (0.0, 0.0, math.radians(16.0)), 2.20),
        ("chicken_hat_star_beret.glb", (4.0, -1.6, -1.25), (0.0, 0.0, math.radians(-18.0)), 2.20),
        ("mount_wings_pegasus.glb", (-5.0, 2.4, -0.40), (0.0, 0.0, math.radians(24.0)), 0.42),
        ("starfall_meteor_core.glb", (-1.2, 2.4, 0.0), (0.0, 0.0, math.radians(18.0)), 0.72),
        ("cursed_golden_vault.glb", (2.2, 2.4, 0.0), (0.0, 0.0, math.radians(-18.0)), 0.72),
        ("fantasy_observatory_gazebo.glb", (5.8, 2.8, 0.0), (0.0, 0.0, math.radians(-15.0)), 0.36),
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
        ("FillLight", (-7.5, -5.0, 5.2), (math.radians(60), 0, math.radians(-50)), 520.0, (0.68, 0.84, 1.0)),
        ("RimLight", (0.0, 8.5, 7.4), (math.radians(55), 0, math.radians(180)), 760.0, (0.66, 0.86, 1.0)),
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
    cam_obj.location = Vector((0.3, -11.4, 4.4))
    cam_obj.rotation_euler = (Vector((0.3, 0.4, 1.25)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND28] Saved OptiX studio preview: {PREVIEW_OUT}")


def main():
    specs = [
        (build_celestial_phoenix_wings, "acc_wings_celestial_phoenix.glb", "CelestialPhoenixWings", True, 512),
        (build_royal_cat_ears, "acc_head_royal_cat_ears.glb", "RoyalCatEars", True, 512),
        (build_chicken_dragon_hood, "chicken_hat_dragon_hood.glb", "DragonHoodHat", True, 512),
        (build_chicken_star_beret, "chicken_hat_star_beret.glb", "StarBeretHat", True, 512),
        (build_mount_wings_pegasus, "mount_wings_pegasus.glb", "PegasusMountWings", False, 512),
        (build_starfall_meteor_core, "starfall_meteor_core.glb", "StarfallMeteorCore", False, 512),
        (build_cursed_golden_vault, "cursed_golden_vault.glb", "CursedGoldenVault", False, 512),
        (build_observatory_gazebo, "fantasy_observatory_gazebo.glb", "ObservatoryGazebo", False, 512),
    ]

    for builder_fn, glb_name, ao_name, join_all, ao_sz in specs:
        clear_scene()
        gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
        parts = builder_fn()
        export_asset(parts, glb_name, ao_name, join_all=join_all, ao_size=ao_sz)

    # Save master archive .blend with all 8 models side-by-side
    clear_scene()
    for idx, (_, glb_name, _, _, _) in enumerate(specs):
        p = os.path.join(OUT_MODELS, glb_name)
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        for o in bpy.context.scene.objects:
            if o not in before and o.parent is None:
                o.location.x += (idx - 3.5) * 4.5
    blend_out = os.path.join(BLEND_DIR, "round28_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[ROUND28] Saved archive blend: {blend_out}")

    render_studio_preview(specs)


if __name__ == "__main__":
    main()
