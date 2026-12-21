"""
Round 29 — 3x Major Expansion Patch Blender 5.3.1 OptiX Asset Builder (RTX 4080 SUPER)
Exports 8 stylized fantasy 3D models with 512x512 OptiX-baked Ambient Occlusion:
  1. acc_wings_starlight_mantle.glb   — 11th Hero Back Accessory (Starlight Celestial Mantle & Wing-Ribbons)
  2. acc_head_sakura_tiara.glb        — 11th Hero Headgear (Sakura Blossom Rose-Gold Tiara)
  3. chicken_hat_kitsune_ears.glb     — 16th Royal Chicken Hat (Kitsune Spirit Fox Ears & Shrine Bells)
  4. chicken_hat_dragon_helm.glb      — 17th Royal Chicken Hat (Golden Dragon-Crest Knight Helm)
  5. victory_trophy_pedestal.glb      — 3D Victory Trophy Pedestal (animated TrophyHalo)
  6. fantasy_waterwheel_mill.glb      — Riverside Waterwheel Mill Landmark (animated WaterwheelBlade)
  7. fantasy_stone_arch_bridge.glb    — Ornate Stone Arch Bridge with Crystal Fairy Lanterns
  8. royal_bounty_board.glb           — Royal Bounty Contract Board (animated BountyCrest)

Saves blender_source/round29_assets.blend and renders scratch/round29_assets_preview.png.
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
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\round29_assets_preview.png"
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


def build_ribbon_sheet(name, mat, rows, thickness=0.018):
    """Build a thickened sculpted curved sheet/cloak from a grid of 3D rows."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    nr = len(rows)
    nc = len(rows[0])
    top_v = []
    bot_v = []
    for r in range(nr):
        tr = []
        br = []
        for c in range(nc):
            p = Vector(rows[r][c])
            tr.append(bm.verts.new(p + Vector((0.0, thickness * 0.5, 0.0))))
            br.append(bm.verts.new(p - Vector((0.0, thickness * 0.5, 0.0))))
        top_v.append(tr)
        bot_v.append(br)
    for r in range(nr - 1):
        for c in range(nc - 1):
            bm.faces.new((top_v[r][c], top_v[r][c + 1], top_v[r + 1][c + 1], top_v[r + 1][c]))
            bm.faces.new((bot_v[r][c], bot_v[r + 1][c], bot_v[r + 1][c + 1], bot_v[r][c + 1]))
    # Stitch outer rim edges
    for c in range(nc - 1):
        bm.faces.new((top_v[0][c], bot_v[0][c], bot_v[0][c + 1], top_v[0][c + 1]))
        bm.faces.new((top_v[-1][c], top_v[-1][c + 1], bot_v[-1][c + 1], bot_v[-1][c]))
    for r in range(nr - 1):
        bm.faces.new((top_v[r][0], top_v[r + 1][0], bot_v[r + 1][0], bot_v[r][0]))
        bm.faces.new((top_v[r][-1], bot_v[r][-1], bot_v[r + 1][-1], top_v[r + 1][-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. STARLIGHT CELESTIAL MANTLE (11th Back Acc — acc_wings_starlight_mantle.glb)
#    Centered at (0,0,0), +Y is behind hero's back, +Z is up. Prefix: StarMantle_
# ---------------------------------------------------------------------------
def build_starlight_mantle():
    velvet = make_mat("StarMantle_MidnightVelvet", (0.12, 0.14, 0.36), roughness=0.42, metallic=0.18, coat=0.20)
    astral = make_mat("StarMantle_AstralRibbon", (0.24, 0.72, 1.0), roughness=0.18, metallic=0.22, emission_srgb=(0.22, 0.78, 1.0), emission_strength=2.4, coat=0.40)
    gold = make_mat("StarMantle_StarGold", (1.0, 0.84, 0.28), roughness=0.18, metallic=0.92, coat=0.30)
    star_core = make_mat("StarMantle_CoreGlow", (0.94, 0.96, 1.0), roughness=0.08, metallic=0.15, emission_srgb=(0.76, 0.92, 1.0), emission_strength=4.5)

    parts = []
    # Ornate crescent moon clasp at upper spine
    parts.append(add_prim("torus", "StarMantle_MoonRing", gold, loc=(0.0, 0.065, 0.06), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.11, minor_radius=0.018))
    parts.append(build_faceted_gem("StarMantle_CenterStar", star_core, (0.0, 0.082, 0.06), rx=0.055, ry=0.024, rz=0.082, sides=6))

    # Sweeping sculpted twin-split celestial royal mantle draping gracefully down the back
    rows = []
    for r in range(7):
        t = r / 6.0
        z = 0.08 - t * 0.92
        y_base = 0.075 + t * 0.24 + math.sin(t * math.pi) * 0.05
        half_w = 0.22 + t * 0.38
        row = []
        for c in range(7):
            u = (c / 6.0) * 2.0 - 1.0
            x = u * half_w
            curve_y = y_base + (1.0 - u * u) * 0.045 + math.cos(u * math.pi * 2.0) * 0.025 * t
            scallop_z = z - (abs(u) * 0.08 * t) + ((1.0 - abs(u)) * 0.06 * t if r == 6 else 0.0)
            row.append((x, curve_y, scallop_z))
        rows.append(row)
    parts.append(build_ribbon_sheet("StarMantle_CloakBody", velvet, rows, thickness=0.022))

    # Golden stitched hem trim arcs & glowing star studs embedded down the mantle
    for sgn in (-1.0, 1.0):
        edge_pts = []
        for r in range(7):
            t = r / 6.0
            z = 0.08 - t * 0.92 - 0.08 * t
            y = 0.078 + t * 0.24 + math.sin(t * math.pi) * 0.05 + 0.022 * t
            x = sgn * (0.22 + t * 0.38)
            edge_pts.append((x, y, z))
        parts.append(build_tapered_spike(f"StarMantle_GoldTrim_{sgn}", gold, edge_pts, [0.014, 0.016, 0.015, 0.014, 0.013, 0.012, 0.010], n_seg=6))

        # Sweeping smooth 8-point celestial star-ribbons arcing out from shoulders like ethereal wings!
        up_pts = []
        up_rad = []
        mid_pts = []
        mid_rad = []
        for si in range(8):
            u = si / 7.0
            up_pts.append((sgn * (0.13 + u * 0.92), 0.08 + u * 0.26, 0.10 + math.sin(u * math.pi * 0.85) * 0.36))
            up_rad.append(0.018 + math.sin(u * math.pi) * 0.020)
            mid_pts.append((sgn * (0.15 + u * 0.78), 0.10 + u * 0.26, 0.01 + math.sin(u * math.pi * 0.72) * 0.16 - u * 0.14))
            mid_rad.append(0.013 + math.sin(u * math.pi) * 0.010)
        parts.append(build_tapered_spike(f"StarMantle_UpperRibbon_{sgn}", astral, up_pts, up_rad, n_seg=8))
        parts.append(build_tapered_spike(f"StarMantle_MidRibbon_{sgn}", gold, mid_pts, mid_rad, n_seg=8))
        # Floating starlight diamond orbs orbiting the celestial ribbons
        for oi, (ox, oy, oz, rad) in enumerate([(0.64, 0.24, 0.46, 0.045), (0.86, 0.32, 0.16, 0.036), (0.34, 0.22, -0.34, 0.032)]):
            parts.append(build_faceted_gem(f"StarMantle_Orb_{sgn}_{oi}", star_core, (sgn * ox, oy, oz), rx=rad * 0.7, ry=rad * 0.5, rz=rad * 1.2, sides=6))

    # Central glowing star constellation motif along the cloak center
    for ci, (cz, cy, rad) in enumerate([(-0.18, 0.18, 0.038), (-0.42, 0.24, 0.030), (-0.64, 0.30, 0.026)]):
        parts.append(build_faceted_gem(f"StarMantle_Const_{ci}", star_core, (0.0, cy, cz), rx=rad, ry=0.015, rz=rad * 1.25, sides=6))
    return parts


# ---------------------------------------------------------------------------
# 2. SAKURA BLOSSOM TIARA (11th Hero Headgear — acc_head_sakura_tiara.glb)
#    Centered at (0,0,0), brow front = -Y (+Z Godot), Prefix: SakuraTiara_
# ---------------------------------------------------------------------------
def _add_sakura_flower(parts, prefix, center, rot_euler, scale_r, petal_mat, center_mat):
    cx, cy, cz = center
    rx_e, ry_e, rz_e = rot_euler
    for pi in range(5):
        ang = math.tau * pi / 5.0
        px = cx + math.cos(ang) * scale_r * 0.72
        pz = cz + math.sin(ang) * scale_r * 0.72
        py = cy - 0.004
        parts.append(add_prim(
            "sphere",
            f"{prefix}_P{pi}",
            petal_mat,
            loc=(px, py, pz),
            rot=(rx_e, ry_e, rz_e + ang),
            scale=(scale_r * 0.62, scale_r * 0.28, scale_r * 0.52),
            segments=10,
            ring_count=6,
        ))
    parts.append(add_prim("sphere", f"{prefix}_Stamen", center_mat, loc=(cx, cy - scale_r * 0.22, cz), radius=scale_r * 0.30, segments=10, ring_count=6))


def build_sakura_tiara():
    rosegold = make_mat("SakuraTiara_RoseGold", (0.98, 0.74, 0.58), roughness=0.18, metallic=0.90, coat=0.28)
    petal_pink = make_mat("SakuraTiara_PetalPink", (1.0, 0.68, 0.84), roughness=0.26, metallic=0.05, emission_srgb=(1.0, 0.54, 0.78), emission_strength=1.45, coat=0.30)
    petal_light = make_mat("SakuraTiara_PetalPearl", (1.0, 0.88, 0.94), roughness=0.22, metallic=0.08, emission_srgb=(1.0, 0.78, 0.90), emission_strength=1.10)
    gold_stamen = make_mat("SakuraTiara_GoldCore", (1.0, 0.86, 0.28), roughness=0.15, metallic=0.50, emission_srgb=(1.0, 0.82, 0.24), emission_strength=2.8)
    leaf_jade = make_mat("SakuraTiara_JadeLeaf", (0.34, 0.84, 0.52), roughness=0.35, metallic=0.12)

    parts = []
    # Delicate double-arch rose-gold tiara band wrapping around the brow and temples
    band_pts = []
    for i in range(17):
        a = -math.pi * 0.58 + (math.pi * 1.16) * (i / 16.0)
        x = math.sin(a) * 0.140
        y = -math.cos(a) * 0.115 + 0.032
        z = 0.025 + math.cos(a) * 0.038
        band_pts.append((x, y, z))
    parts.append(build_tapered_spike("SakuraTiara_MainBand", rosegold, band_pts, [0.0095] * 17, n_seg=8))

    # Sweeping upper rose-gold filigree crest curve
    crest_pts = []
    for i in range(13):
        a = -math.pi * 0.36 + (math.pi * 0.72) * (i / 12.0)
        x = math.sin(a) * 0.115
        y = -math.cos(a) * 0.112 + 0.028
        z = 0.048 + math.cos(a * 1.6) * 0.046
        crest_pts.append((x, y, z))
    parts.append(build_tapered_spike("SakuraTiara_CrestArch", rosegold, crest_pts, [0.0075] * 13, n_seg=6))

    # 3 lush sculpted 5-petal Sakura blossoms along front crown + central crystal teardrop!
    _add_sakura_flower(parts, "SakuraTiara_CenterFlw", (0.0, -0.094, 0.088), (0.0, 0.0, 0.0), 0.036, petal_pink, gold_stamen)
    _add_sakura_flower(parts, "SakuraTiara_LeftFlw", (-0.068, -0.072, 0.066), (0.0, 0.0, math.radians(24.0)), 0.028, petal_light, gold_stamen)
    _add_sakura_flower(parts, "SakuraTiara_RightFlw", (0.068, -0.072, 0.066), (0.0, 0.0, math.radians(-24.0)), 0.028, petal_light, gold_stamen)

    parts.append(build_faceted_gem("SakuraTiara_CrownCrystal", petal_pink, (0.0, -0.096, 0.132), rx=0.015, ry=0.012, rz=0.026, sides=6))

    # Tiny jade blossom leaves & rose-gold dewdrop pearls framing the side temples
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"SakuraTiara_Leaf_{sgn}", leaf_jade, loc=(sgn * 0.105, -0.045, 0.056), rot=(0.0, math.radians(sgn * 30.0), math.radians(-sgn * 25.0)), scale=(0.028, 0.010, 0.014), segments=10, ring_count=6))
        parts.append(add_prim("sphere", f"SakuraTiara_Bud_{sgn}", petal_pink, loc=(sgn * 0.125, -0.020, 0.046), radius=0.013, segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 3. KITSUNE SPIRIT FOX EARS (16th Chicken Hat — chicken_hat_kitsune_ears.glb)
#    Perched at chicken crown cz = 0.995, front brow = -Y (+Z Godot)
# ---------------------------------------------------------------------------
def build_chicken_kitsune_ears():
    fur_white = make_mat("Kitsune_SnowFur", (0.98, 0.96, 0.94), roughness=0.52, metallic=0.02)
    crimson = make_mat("Kitsune_ShrineCrimson", (0.92, 0.16, 0.22), roughness=0.36, metallic=0.06)
    pink_fluff = make_mat("Kitsune_InnerPink", (1.0, 0.62, 0.72), roughness=0.45, metallic=0.02)
    gold = make_mat("Kitsune_BellGold", (1.0, 0.80, 0.22), roughness=0.20, metallic=0.88, coat=0.25)
    spirit_glow = make_mat("Kitsune_SpiritOrb", (1.0, 0.56, 0.22), roughness=0.10, metallic=0.12, emission_srgb=(1.0, 0.48, 0.16), emission_strength=3.4)

    parts = []
    cz = 0.995
    # Crimson Japanese braided shrine headband hugging chicken crown
    parts.append(add_prim("torus", "Kitsune_ShrineBand", crimson, loc=(0.0, 0.0, cz + 0.038), major_radius=0.265, minor_radius=0.036, major_segments=24, minor_segments=10))
    # Front forehead shrine ribbon bow + golden sacred bell!
    parts.append(add_prim("sphere", "Kitsune_CenterKnot", crimson, loc=(0.0, -0.275, cz + 0.045), scale=(0.065, 0.045, 0.055), segments=12, ring_count=8))
    parts.append(add_prim("sphere", "Kitsune_FrontBell", gold, loc=(0.0, -0.305, cz + 0.015), radius=0.042, segments=12, ring_count=8))
    parts.append(build_faceted_gem("Kitsune_SpiritGem", spirit_glow, (0.0, -0.285, cz + 0.095), rx=0.034, ry=0.022, rz=0.046, sides=6))

    for sgn in (-1.0, 1.0):
        # Ribbon wings
        parts.append(add_prim("cone", f"Kitsune_BowWing_{sgn}", crimson, loc=(sgn * 0.088, -0.265, cz + 0.045), rot=(0.0, math.radians(sgn * 82.0), math.radians(-sgn * 18.0)), scale=(1.0, 0.45, 1.0), vertices=10, radius1=0.052, radius2=0.016, depth=0.115))
        # Tall adorable snowy Kitsune fox ears with fiery crimson tips & soft pink inner fluff!
        parts.append(add_prim("cone", f"Kitsune_EarOuter_{sgn}", fur_white, loc=(sgn * 0.175, -0.015, cz + 0.245), rot=(math.radians(8.0), math.radians(sgn * 18.0), math.radians(sgn * 12.0)), scale=(1.0, 0.56, 1.35), vertices=14, radius1=0.115, radius2=0.014, depth=0.295))
        parts.append(add_prim("cone", f"Kitsune_EarTip_{sgn}", crimson, loc=(sgn * 0.228, -0.040, cz + 0.405), rot=(math.radians(8.0), math.radians(sgn * 18.0), math.radians(sgn * 12.0)), scale=(1.0, 0.56, 1.25), vertices=12, radius1=0.046, radius2=0.006, depth=0.115))
        parts.append(add_prim("cone", f"Kitsune_EarInner_{sgn}", pink_fluff, loc=(sgn * 0.170, -0.052, cz + 0.220), rot=(math.radians(8.0), math.radians(sgn * 18.0), math.radians(sgn * 12.0)), scale=(1.0, 0.38, 1.25), vertices=10, radius1=0.072, radius2=0.008, depth=0.220))
        # Side golden shrine tassels & mini bells
        parts.append(add_prim("sphere", f"Kitsune_SideBell_{sgn}", gold, loc=(sgn * 0.265, -0.085, cz + 0.032), radius=0.034, segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 4. GOLDEN DRAGON-CREST KNIGHT HELM (17th Chicken Hat — chicken_hat_dragon_helm.glb)
#    Perched at chicken crown cz = 0.995, front brow = -Y (+Z Godot)
# ---------------------------------------------------------------------------
def build_chicken_dragon_helm():
    gold = make_mat("DragHelm_RoyalGold", (1.0, 0.78, 0.22), roughness=0.20, metallic=0.92, coat=0.30)
    steel = make_mat("DragHelm_SilverSteel", (0.82, 0.86, 0.94), roughness=0.24, metallic=0.86)
    crimson = make_mat("DragHelm_PlumeCrimson", (0.90, 0.14, 0.20), roughness=0.40, metallic=0.08)
    ruby = make_mat("DragHelm_RubyGem", (1.0, 0.18, 0.26), roughness=0.08, metallic=0.15, emission_srgb=(1.0, 0.18, 0.22), emission_strength=3.6)

    parts = []
    cz = 0.995
    # Polished steel-and-gold knight dome helmet hugging the chicken's head
    parts.append(build_open_hemisphere("DragHelm_Dome", steel, (0.0, 0.0, cz + 0.008), rx=0.280, ry=0.270, rz=0.220))
    parts.append(add_prim("torus", "DragHelm_GoldRim", gold, loc=(0.0, 0.0, cz + 0.025), major_radius=0.278, minor_radius=0.030, major_segments=24, minor_segments=10))
    # Front V-shaped golden knight visor & glowing ruby dragon jewel!
    parts.append(add_prim("cube", "DragHelm_VisorBar", gold, loc=(0.0, -0.278, cz + 0.072), rot=(math.radians(16.0), 0.0, 0.0), scale=(0.30, 0.05, 0.095)))
    parts.append(build_faceted_gem("DragHelm_Ruby", ruby, (0.0, -0.305, cz + 0.105), rx=0.044, ry=0.024, rz=0.062, sides=6))

    # Sweeping crimson horsehair knight crest plume arching front-to-back over crown!
    plume_pts = [(0.0, -0.14, cz + 0.26), (0.0, 0.02, cz + 0.34), (0.0, 0.18, cz + 0.30), (0.0, 0.30, cz + 0.18)]
    parts.append(build_tapered_spike("DragHelm_Plume", crimson, plume_pts, [0.042, 0.064, 0.056, 0.022], n_seg=10))
    parts.append(add_prim("cube", "DragHelm_CrestRidge", gold, loc=(0.0, 0.02, cz + 0.24), scale=(0.048, 0.32, 0.055)))

    # Twin swept golden dragon wing-horns flanking the helmet temples!
    for sgn in (-1.0, 1.0):
        parts.append(build_tapered_spike(
            f"DragHelm_DragonHorn_{sgn}",
            gold,
            [(sgn * 0.24, -0.04, cz + 0.11), (sgn * 0.36, 0.04, cz + 0.22), (sgn * 0.40, 0.14, cz + 0.34)],
            [0.046, 0.032, 0.008],
            n_seg=8,
        ))
        parts.append(add_prim("sphere", f"DragHelm_CheekGuard_{sgn}", gold, loc=(sgn * 0.255, -0.11, cz + 0.025), scale=(0.045, 0.075, 0.072), segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 5. 3D VICTORY TROPHY PEDESTAL (victory_trophy_pedestal.glb)
#    Grounded at Z=0, separate rotating TrophyHalo at Z=1.92
# ---------------------------------------------------------------------------
def build_victory_trophy_pedestal():
    marble = make_mat("Trophy_Marble", (0.92, 0.93, 0.96), roughness=0.32, metallic=0.05, coat=0.25)
    royal_blue = make_mat("Trophy_VelvetBlue", (0.14, 0.34, 0.78), roughness=0.45, metallic=0.10)
    gold = make_mat("Trophy_Gold", (1.0, 0.80, 0.20), roughness=0.16, metallic=0.95, coat=0.35)
    star_glow = make_mat("Trophy_StarGlow", (1.0, 0.92, 0.44), roughness=0.08, metallic=0.20, emission_srgb=(1.0, 0.86, 0.28), emission_strength=4.2)
    cyan_gem = make_mat("Trophy_CyanGem", (0.28, 0.92, 1.0), roughness=0.10, metallic=0.15, emission_srgb=(0.24, 0.88, 1.0), emission_strength=3.5)

    base_parts = []
    # Stepped marble octagonal trophy pedestal with royal velvet cushion
    base_parts.append(add_prim("cyl", "Trophy_Step0", marble, loc=(0, 0, 0.12), vertices=8, radius=0.82, depth=0.24))
    base_parts.append(add_prim("cyl", "Trophy_Trim0", gold, loc=(0, 0, 0.25), vertices=8, radius=0.72, depth=0.05))
    base_parts.append(add_prim("cyl", "Trophy_Pillar", marble, loc=(0, 0, 0.62), vertices=8, radius=0.52, depth=0.72))
    base_parts.append(add_prim("cyl", "Trophy_Cap", marble, loc=(0, 0, 1.02), vertices=8, radius=0.64, depth=0.14))
    base_parts.append(add_prim("cyl", "Trophy_Cushion", royal_blue, loc=(0, 0, 1.12), vertices=16, radius=0.52, depth=0.10))
    base_parts.append(add_prim("torus", "Trophy_CushionRim", gold, loc=(0, 0, 1.12), major_radius=0.52, minor_radius=0.032))

    # Gleaming Golden Royal Chicken Chalice Cup sitting on cushion!
    base_parts.append(add_prim("cyl", "Trophy_CupFoot", gold, loc=(0, 0, 1.24), vertices=16, radius=0.26, depth=0.14))
    base_parts.append(add_prim("cyl", "Trophy_CupStem", gold, loc=(0, 0, 1.44), vertices=12, radius=0.10, depth=0.30))
    base_parts.append(add_prim("cone", "Trophy_CupBowl", gold, loc=(0, 0, 1.78), vertices=18, radius1=0.14, radius2=0.38, depth=0.44))
    base_parts.append(add_prim("torus", "Trophy_CupLip", gold, loc=(0, 0, 2.00), major_radius=0.38, minor_radius=0.035))
    # Winged trophy handles on ±X
    for sgn in (-1.0, 1.0):
        base_parts.append(build_tapered_spike(
            f"Trophy_Handle_{sgn}",
            gold,
            [(sgn * 0.28, 0.0, 1.66), (sgn * 0.56, 0.0, 1.82), (sgn * 0.52, 0.0, 2.04), (sgn * 0.36, 0.0, 1.98)],
            [0.032, 0.044, 0.036, 0.024],
            n_seg=8,
        ))
    # Glowing mini golden crown crystal hovering inside cup top
    base_parts.append(build_faceted_gem("Trophy_CrownGem", cyan_gem, (0.0, 0.0, 2.06), rx=0.15, ry=0.15, rz=0.22, sides=8))
    base_obj = join_group(base_parts, "TrophyPedestalBase", pivot=(0.0, 0.0, 0.0))

    # Animated spinning golden starlight halo ring orbiting the chalice!
    halo_parts = []
    hz = 1.92
    halo_parts.append(add_prim("torus", "Trophy_HaloRing", star_glow, loc=(0.0, 0.0, hz), major_radius=0.68, minor_radius=0.026, major_segments=28, minor_segments=10))
    for i in range(6):
        ang = math.tau * i / 6.0
        halo_parts.append(build_faceted_gem(f"Trophy_HaloStar_{i}", star_glow, (math.cos(ang) * 0.68, math.sin(ang) * 0.68, hz), rx=0.055, ry=0.055, rz=0.085, sides=6))
    halo_obj = join_group(halo_parts, "TrophyHalo", pivot=(0.0, 0.0, hz))
    return [base_obj, halo_obj]


# ---------------------------------------------------------------------------
# 6. FANTASY WATERWHEEL MILL (fantasy_waterwheel_mill.glb)
#    Grounded at Z=0, rotating WaterwheelBlade pivoted at (2.42, 0.0, 1.72)
# ---------------------------------------------------------------------------
def build_fantasy_waterwheel_mill():
    stone = make_mat("Mill_StoneWall", (0.58, 0.56, 0.54), roughness=0.80, metallic=0.04)
    plaster = make_mat("Mill_WarmPlaster", (0.92, 0.86, 0.74), roughness=0.72, metallic=0.02)
    timber = make_mat("Mill_DarkTimber", (0.36, 0.22, 0.12), roughness=0.76, metallic=0.04)
    roof_blue = make_mat("Mill_AzureRoof", (0.18, 0.38, 0.68), roughness=0.46, metallic=0.12)
    gold_trim = make_mat("Mill_GoldTrim", (0.96, 0.78, 0.26), roughness=0.24, metallic=0.85)
    win_glow = make_mat("Mill_WindowGlow", (1.0, 0.82, 0.38), roughness=0.14, metallic=0.08, emission_srgb=(1.0, 0.76, 0.30), emission_strength=3.4)
    water_foam = make_mat("Mill_WaterStream", (0.34, 0.86, 1.0), roughness=0.14, metallic=0.05, emission_srgb=(0.24, 0.78, 1.0), emission_strength=1.8)

    house_parts = []
    # Stone ground foundation + base story
    house_parts.append(add_prim("cube", "Mill_StoneBase", stone, loc=(0.0, 0.0, 1.05), scale=(4.1, 4.3, 2.1)))
    # Upper half-timbered fairytale story (slightly overhanging!)
    house_parts.append(add_prim("cube", "Mill_UpperStory", plaster, loc=(0.0, 0.0, 3.00), scale=(4.4, 4.6, 2.0)))
    # Corner timber beams & horizontal belt beam
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            house_parts.append(add_prim("cube", f"Mill_Post_{sx}_{sy}", timber, loc=(sx * 2.18, sy * 2.28, 3.00), scale=(0.24, 0.24, 2.05)))
    house_parts.append(add_prim("cube", "Mill_BeltBeam", timber, loc=(0.0, 0.0, 2.08), scale=(4.56, 4.76, 0.22)))
    house_parts.append(add_prim("cube", "Mill_EaveBeam", timber, loc=(0.0, 0.0, 4.02), scale=(4.62, 4.82, 0.22)))

    # Steep fairytale azure gabled roof (2 sloped roof planes + ridge finial)
    for sx in (-1.0, 1.0):
        house_parts.append(add_prim(
            "cube",
            f"Mill_RoofSlope_{sx}",
            roof_blue,
            loc=(sx * 1.38, 0.0, 5.10),
            rot=(0.0, math.radians(sx * 44.0), 0.0),
            scale=(3.65, 5.25, 0.24),
        ))
    # Gable triangle end-caps tucked cleanly flush beneath roof slopes
    for sy in (-1.0, 1.0):
        house_parts.append(add_prim("cone", f"Mill_Gable_{sy}", plaster, loc=(0.0, sy * 2.22, 4.92), rot=(0.0, 0.0, math.radians(45.0)), scale=(2.58, 0.22, 2.02), vertices=4, radius1=1.0, radius2=0.0, depth=1.0))
    house_parts.append(add_prim("cyl", "Mill_RoofRidge", gold_trim, loc=(0.0, 0.0, 6.32), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.14, depth=5.35))

    # Stone chimney on -X side
    house_parts.append(add_prim("cube", "Mill_Chimney", stone, loc=(-1.65, 1.15, 5.55), scale=(0.82, 0.82, 3.2)))
    house_parts.append(add_prim("cube", "Mill_ChimneyCap", timber, loc=(-1.65, 1.15, 7.22), scale=(1.02, 1.02, 0.22)))

    # Arched timber front door (-Y) & glowing warm windows on front/back/left
    house_parts.append(add_prim("cube", "Mill_Door", timber, loc=(0.0, -2.18, 0.95), scale=(1.15, 0.18, 1.82)))
    house_parts.append(add_prim("cube", "Mill_DoorCanopy", roof_blue, loc=(0.0, -2.55, 2.02), rot=(math.radians(22.0), 0.0, 0.0), scale=(1.70, 0.85, 0.14)))
    for wx, wy, wz, sc in [
        (-1.25, -2.33, 3.05, (0.72, 0.14, 0.88)),
        (1.25, -2.33, 3.05, (0.72, 0.14, 0.88)),
        (0.0, 2.33, 3.05, (0.95, 0.14, 0.92)),
        (-2.23, 0.0, 3.05, (0.14, 0.92, 0.92)),
    ]:
        house_parts.append(add_prim("cube", f"Mill_Win_{wx}_{wy}", win_glow, loc=(wx, wy, wz), scale=sc))

    # Timber aqueduct water-chute pouring a shimmering stream onto the top of the wheel!
    house_parts.append(add_prim("cube", "Mill_Chute", timber, loc=(2.42, -1.65, 3.45), rot=(math.radians(-10.0), 0.0, 0.0), scale=(0.68, 2.55, 0.22)))
    house_parts.append(add_prim("cube", "Mill_Stream", water_foam, loc=(2.42, -1.55, 3.55), rot=(math.radians(-10.0), 0.0, 0.0), scale=(0.48, 2.55, 0.10)))
    house_parts.append(add_prim("cyl", "Mill_Waterfall", water_foam, loc=(2.42, -0.35, 2.35), rot=(math.radians(14.0), 0.0, 0.0), vertices=10, radius=0.22, depth=2.25))
    house_parts.append(add_prim("cyl", "Mill_SplashPool", water_foam, loc=(2.42, 0.0, 0.08), vertices=16, radius=1.55, depth=0.14))
    # Wheel axle support bracket
    house_parts.append(add_prim("cyl", "Mill_AxleMount", gold_trim, loc=(2.25, 0.0, 1.72), rot=(0.0, math.radians(90.0), 0.0), vertices=12, radius=0.20, depth=0.90))
    house_obj = join_group(house_parts, "WatermillHouse", pivot=(0.0, 0.0, 0.0))

    # Separate rotating wooden waterwheel pivoted at (2.42, 0.0, 1.72) around X-axis!
    wheel_parts = []
    wx_p, wz_p = 2.42, 1.72
    for dx in (-0.28, 0.28):
        wheel_parts.append(add_prim("torus", f"Mill_Rim_{dx}", timber, loc=(wx_p + dx, 0.0, wz_p), rot=(0.0, math.radians(90.0), 0.0), major_radius=1.42, minor_radius=0.095, major_segments=24, minor_segments=8))
    wheel_parts.append(add_prim("cyl", "Mill_Hub", gold_trim, loc=(wx_p, 0.0, wz_p), rot=(0.0, math.radians(90.0), 0.0), vertices=12, radius=0.26, depth=0.82))
    # 8 wooden spokes + 12 paddle buckets!
    for si in range(8):
        ang = math.tau * si / 8.0
        wheel_parts.append(add_prim("cube", f"Mill_Spoke_{si}", timber, loc=(wx_p, 0.0, wz_p), rot=(ang, 0.0, 0.0), scale=(0.14, 2.82, 0.14)))
    for pi in range(12):
        ang = math.tau * pi / 12.0
        py = math.cos(ang) * 1.46
        pz = wz_p + math.sin(ang) * 1.46
        wheel_parts.append(add_prim("cube", f"Mill_Paddle_{pi}", timber, loc=(wx_p, py, pz), rot=(ang, 0.0, 0.0), scale=(0.76, 0.42, 0.09)))
    wheel_obj = join_group(wheel_parts, "WaterwheelBlade", pivot=(wx_p, 0.0, wz_p))
    return [house_obj, wheel_obj]


# ---------------------------------------------------------------------------
# 7. FANTASY STONE ARCH BRIDGE WITH CRYSTAL LANTERNS (fantasy_stone_arch_bridge.glb)
#    Walkable arch running along X (-4.6 to +4.6m), width Y = 3.4m, grounded Z=0
# ---------------------------------------------------------------------------
def build_fantasy_stone_arch_bridge():
    stone_light = make_mat("Bridge_WarmStone", (0.76, 0.74, 0.70), roughness=0.76, metallic=0.04)
    stone_dark = make_mat("Bridge_CobbleSlate", (0.48, 0.50, 0.54), roughness=0.80, metallic=0.05)
    gold = make_mat("Bridge_RoyalGold", (0.98, 0.80, 0.24), roughness=0.22, metallic=0.88)
    lantern_glow = make_mat("Bridge_FairyLantern", (0.38, 0.94, 1.0), roughness=0.10, metallic=0.12, emission_srgb=(0.30, 0.90, 1.0), emission_strength=4.0)

    parts = []
    # Smooth arched stone roadway deck (11 arched segments from x=-4.5 to +4.5)
    n_seg = 11
    for i in range(n_seg):
        u = (i / float(n_seg - 1)) * 2.0 - 1.0  # -1..+1
        x = u * 4.25
        arch_z = 0.20 + (1.0 - u * u) * 0.95
        slope_ang = math.atan2(-2.0 * u * 0.95, 4.25)
        parts.append(add_prim("cube", f"Bridge_Deck_{i}", stone_dark, loc=(x, 0.0, arch_z), rot=(0.0, -slope_ang, 0.0), scale=(1.02, 3.10, 0.34)))
        # Side sculpted masonry parapets along both edges
        for sy in (-1.0, 1.0):
            parts.append(add_prim("cube", f"Bridge_Wall_{i}_{sy}", stone_light, loc=(x, sy * 1.56, arch_z + 0.52), rot=(0.0, -slope_ang, 0.0), scale=(0.98, 0.26, 0.86)))
            parts.append(add_prim("cube", f"Bridge_Cap_{i}_{sy}", stone_light, loc=(x, sy * 1.56, arch_z + 0.98), rot=(0.0, -slope_ang, 0.0), scale=(1.02, 0.36, 0.12)))

    # Solid curved stone abutment buttresses descending into terrain at both ends
    for sx in (-1.0, 1.0):
        parts.append(add_prim("cube", f"Bridge_Abut_{sx}", stone_light, loc=(sx * 4.2, 0.0, -0.35), scale=(1.65, 3.55, 1.25)))
        # Flanking archway keystone pillars at the 4 corners with glowing Fairy Crystal Lanterns!
        for sy in (-1.0, 1.0):
            px = sx * 4.35
            py = sy * 1.62
            parts.append(add_prim("cube", f"Bridge_Pillar_{sx}_{sy}", stone_light, loc=(px, py, 0.92), scale=(0.56, 0.56, 1.75)))
            parts.append(add_prim("cube", f"Bridge_PillarCap_{sx}_{sy}", gold, loc=(px, py, 1.84), scale=(0.66, 0.66, 0.14)))
            parts.append(build_faceted_gem(f"Bridge_Lantern_{sx}_{sy}", lantern_glow, (px, py, 2.22), rx=0.18, ry=0.18, rz=0.28, sides=6))
            parts.append(add_prim("cone", f"Bridge_LanternRoof_{sx}_{sy}", gold, loc=(px, py, 2.55), vertices=6, radius1=0.28, radius2=0.02, depth=0.24))

    # Central golden keystone crest medallions on both outer arch faces
    for sy in (-1.0, 1.0):
        parts.append(build_faceted_gem(f"Bridge_Keystone_{sy}", gold, (0.0, sy * 1.72, 1.32), rx=0.24, ry=0.08, rz=0.30, sides=6))
    return parts


# ---------------------------------------------------------------------------
# 8. ROYAL BOUNTY CONTRACT BOARD (royal_bounty_board.glb)
#    Grounded at Z=0, animated spinning BountyCrest at Z=2.76
# ---------------------------------------------------------------------------
def build_royal_bounty_board():
    wood = make_mat("Bounty_Timber", (0.40, 0.24, 0.13), roughness=0.72, metallic=0.04)
    wood_dark = make_mat("Bounty_DarkWood", (0.24, 0.14, 0.08), roughness=0.78, metallic=0.04)
    roof_blue = make_mat("Bounty_RoyalRoof", (0.16, 0.36, 0.76), roughness=0.42, metallic=0.16)
    parchment = make_mat("Bounty_Parchment", (0.96, 0.90, 0.72), roughness=0.64, metallic=0.02)
    wax_red = make_mat("Bounty_WaxSeal", (0.88, 0.14, 0.18), roughness=0.28, metallic=0.08)
    gold = make_mat("Bounty_Gold", (1.0, 0.80, 0.20), roughness=0.18, metallic=0.92, coat=0.30)
    glow = make_mat("Bounty_QuestGlow", (1.0, 0.86, 0.26), roughness=0.10, metallic=0.20, emission_srgb=(1.0, 0.82, 0.22), emission_strength=4.2)

    board_parts = []
    # Stone plinth + twin stout timber posts
    board_parts.append(add_prim("cube", "Bounty_Plinth", wood_dark, loc=(0.0, 0.0, 0.12), scale=(2.35, 0.76, 0.24)))
    for sx in (-1.0, 1.0):
        board_parts.append(add_prim("cube", f"Bounty_Post_{sx}", wood_dark, loc=(sx * 0.96, 0.0, 1.24), scale=(0.18, 0.18, 2.28)))
    # Framed noticeboard backing
    board_parts.append(add_prim("cube", "Bounty_Backing", wood, loc=(0.0, 0.0, 1.48), scale=(1.86, 0.12, 1.22)))
    board_parts.append(add_prim("cube", "Bounty_GoldFrameTop", gold, loc=(0.0, 0.0, 2.10), scale=(2.02, 0.18, 0.09)))
    board_parts.append(add_prim("cube", "Bounty_GoldFrameBot", gold, loc=(0.0, 0.0, 0.86), scale=(2.02, 0.18, 0.09)))

    # Pitched royal-blue miniature shingle canopy protecting the bounty contracts
    for sy in (-1.0, 1.0):
        board_parts.append(add_prim("cube", f"Bounty_Canopy_{sy}", roof_blue, loc=(0.0, sy * 0.30, 2.34), rot=(math.radians(sy * 32.0), 0.0, 0.0), scale=(2.42, 0.74, 0.10)))
    board_parts.append(add_prim("cyl", "Bounty_Ridge", gold, loc=(0.0, 0.0, 2.52), rot=(0.0, math.radians(90.0), 0.0), vertices=8, radius=0.06, depth=2.48))

    # 3 pinned parchment Royal Contract scrolls on front & back with crimson wax seals!
    scroll_specs = [
        (-0.54, 1.56, 5.0, (0.44, 0.03, 0.56)),
        (0.02, 1.50, -3.0, (0.48, 0.03, 0.62)),
        (0.56, 1.54, 6.0, (0.42, 0.03, 0.52)),
    ]
    for side_y in (-0.075, 0.075):
        for idx, (px, pz, rz_deg, sc) in enumerate(scroll_specs):
            board_parts.append(add_prim("cube", f"Bounty_Scroll_{side_y}_{idx}", parchment, loc=(px, side_y, pz), rot=(0.0, math.radians(rz_deg), 0.0), scale=sc))
            board_parts.append(add_prim("sphere", f"Bounty_Seal_{side_y}_{idx}", wax_red, loc=(px, side_y + (0.022 if side_y > 0 else -0.022), pz - sc[2] * 0.30), radius=0.055, segments=10, ring_count=6))
    board_obj = join_group(board_parts, "RoyalBountyBoardBase", pivot=(0.0, 0.0, 0.0))

    # Floating rotating Golden Quest Exclamation/Star Emblem above roof (Z=2.92)!
    crest_parts = []
    cz = 2.92
    crest_parts.append(add_prim("torus", "Bounty_Halo", gold, loc=(0.0, 0.0, cz), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.28, minor_radius=0.032))
    crest_parts.append(build_faceted_gem("Bounty_StarCore", glow, (0.0, 0.0, cz), rx=0.14, ry=0.09, rz=0.22, sides=6))
    crest_obj = join_group(crest_parts, "BountyCrest", pivot=(0.0, 0.0, cz))
    return [board_obj, crest_obj]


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
        img_name=f"R29_{ao_name}_AO",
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
    print(f"[ROUND29] Exported {glb_name} ({os.path.getsize(out_path)} bytes)")
    return root_empty if root_empty is not None else export_objs[0]


def render_studio_preview():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    world = bpy.data.worlds.new("R29PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_linear((0.12, 0.15, 0.28)), 1.0)
        bg.inputs["Strength"].default_value = 0.72

    floor_mat = make_mat("PreviewFloor", (0.20, 0.24, 0.34), roughness=0.58, metallic=0.12)
    add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.15), scale=(28.0, 20.0, 0.30))

    placements = [
        ("acc_wings_starlight_mantle.glb", (-3.9, -1.5, 1.35), (0.0, 0.0, math.radians(162.0)), 1.22),
        ("acc_head_sakura_tiara.glb", (-1.5, -1.6, 0.85), (0.0, 0.0, math.radians(-16.0)), 4.60),
        ("chicken_hat_kitsune_ears.glb", (1.2, -1.6, -1.25), (0.0, 0.0, math.radians(16.0)), 2.20),
        ("chicken_hat_dragon_helm.glb", (3.8, -1.6, -1.25), (0.0, 0.0, math.radians(-18.0)), 2.20),
        ("victory_trophy_pedestal.glb", (-5.0, 2.5, 0.0), (0.0, 0.0, math.radians(20.0)), 0.92),
        ("royal_bounty_board.glb", (-1.7, 2.5, 0.0), (0.0, 0.0, math.radians(14.0)), 0.72),
        ("fantasy_stone_arch_bridge.glb", (1.8, 2.6, 0.12), (0.0, 0.0, math.radians(-18.0)), 0.34),
        ("fantasy_waterwheel_mill.glb", (5.5, 2.8, 0.0), (0.0, 0.0, math.radians(-52.0)), 0.36),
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
        ("FillLight", (-7.5, -5.0, 5.2), (math.radians(60), 0, math.radians(-50)), 540.0, (0.68, 0.84, 1.0)),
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
    cam_obj.location = Vector((0.3, -11.6, 4.5))
    cam_obj.rotation_euler = (Vector((0.3, 0.5, 1.25)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[ROUND29] Saved OptiX studio preview: {PREVIEW_OUT}")


def main():
    specs = [
        (build_starlight_mantle, "acc_wings_starlight_mantle.glb", "StarlightMantle", True, 512),
        (build_sakura_tiara, "acc_head_sakura_tiara.glb", "SakuraTiara", True, 512),
        (build_chicken_kitsune_ears, "chicken_hat_kitsune_ears.glb", "KitsuneEarsHat", True, 512),
        (build_chicken_dragon_helm, "chicken_hat_dragon_helm.glb", "DragonHelmHat", True, 512),
        (build_victory_trophy_pedestal, "victory_trophy_pedestal.glb", "VictoryTrophyPedestal", False, 512),
        (build_fantasy_waterwheel_mill, "fantasy_waterwheel_mill.glb", "WaterwheelMill", False, 512),
        (build_fantasy_stone_arch_bridge, "fantasy_stone_arch_bridge.glb", "StoneArchBridge", True, 512),
        (build_royal_bounty_board, "royal_bounty_board.glb", "RoyalBountyBoard", False, 512),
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
                o.location.x += (idx - 3.5) * 5.2
    blend_out = os.path.join(BLEND_DIR, "round29_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[ROUND29] Saved archive blend: {blend_out}")

    render_studio_preview()


if __name__ == "__main__":
    main()
