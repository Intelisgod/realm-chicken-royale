"""
Round 27 — 3x Major Expansion Patch Blender 5.3.1 OptiX Asset Builder (RTX 4080 SUPER)
Exports 8 high-craft stylized fantasy 3D models with 512x512 OptiX-baked Ambient Occlusion:
  1. boss_arcane_golem.glb          — Colossal Arcane Crystal Titan World Boss (animated BossCore, BossArmL/R, BossCrownRing)
  2. acc_wings_aurora_seraph.glb    — 9th Hero Back Accessory (Aurora Crystal Seraph Wings)
  3. acc_head_valkyrie_tiara_gold.glb — 9th Hero Headgear (Sovereign Sun-Valkyrie Winged Circlet)
  4. chicken_hat_captain_admiral.glb — 12th Royal Chicken Hat (Admiral Captain Bicorne Hat)
  5. chicken_hat_frost_wizard.glb   — 13th Royal Chicken Hat (Frost-Crystal Winter Wizard Hat)
  6. fantasy_market_stall.glb       — Medieval Fantasy Merchant Market Stall (crates, potions, awning, warm lantern)
  7. fantasy_clock_belltower.glb    — Grand Royal Clock & Bell Tower (animated ClockHand node)
  8. boss_arcane_altar.glb          — Ancient Titan Summoning Altar (octagonal dais + 4 glowing crystal obelisks)

Saves blender_source/round27_assets.blend and renders scratch/round27_assets_preview.png.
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
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\round27_assets_preview.png"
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
        up_ref = Vector((0.0, 1.0, 0.0)) if abs(tang.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        side = tang.cross(up_ref).normalized()
        up2 = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = 2.0 * math.pi * s / n_seg
            ring.append(p + side * (math.cos(a) * rad) + up2 * (math.sin(a) * rad * 0.85))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


def build_faceted_gem(name, mat, center, rx=0.1, ry=0.1, rz=0.15, sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    v_top = bm.verts.new((cx, cy, cz + rz))
    v_bot = bm.verts.new((cx, cy, cz - rz))
    mid = []
    for i in range(sides):
        a = (i / float(sides)) * math.tau
        mid.append(bm.verts.new((cx + math.cos(a) * rx, cy + math.sin(a) * ry, cz)))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((mid[i], mid[ni], v_top))
        bm.faces.new((mid[ni], mid[i], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_open_hemisphere(name, mat, center, rx, ry, rz, n_seg=22, n_rings=8):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    rings = []
    for r in range(n_rings):
        phi = (math.pi * 0.48) * (r / float(n_rings - 1))
        ring = []
        for s in range(n_seg):
            th = math.tau * s / n_seg
            x = cx + math.cos(th) * math.cos(phi) * rx
            y = cy + math.sin(th) * math.cos(phi) * ry
            z = cz + math.sin(phi) * rz
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    top_v = bm.verts.new((cx, cy, cz + rz))
    for r in range(n_rings - 1):
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((rings[r][s], rings[r][ns], rings[r + 1][ns], rings[r + 1][s]))
    for s in range(n_seg):
        ns = (s + 1) % n_seg
        bm.faces.new((rings[-1][s], rings[-1][ns], top_v))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def make_wing_lobe(name, mat, pts_xz, y_sweep=0.35, thickness=0.022):
    """Builds a sculpted double-sided crystal wing feather blade extending in +-X and +-Z."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    n = len(pts_xz)
    cx = sum(p[0] for p in pts_xz) / n
    cz = sum(p[1] for p in pts_xz) / n
    y_c = 0.08 + abs(cx) * y_sweep
    c_f = bm.verts.new((cx, y_c + thickness, cz))
    c_b = bm.verts.new((cx, y_c - thickness * 0.6, cz))
    rim_f, rim_b = [], []
    for px, pz in pts_xz:
        py = 0.08 + abs(px) * y_sweep
        rim_f.append(bm.verts.new((px, py + thickness * 0.35, pz)))
        rim_b.append(bm.verts.new((px, py - thickness * 0.35, pz)))
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((c_f, rim_f[i], rim_f[ni]))
        bm.faces.new((c_b, rim_b[ni], rim_b[i]))
        bm.faces.new((rim_f[i], rim_b[i], rim_b[ni], rim_f[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. COLOSSAL ARCANE CRYSTAL TITAN WORLD BOSS (boss_arcane_golem.glb)
#    Height ~4.5m, origin at ground Z=0, facing -Y (+Z in Godot).
#    Separated pivot nodes: BossBody, BossCore, BossArmL, BossArmR, BossCrownRing!
# ---------------------------------------------------------------------------
def build_boss_arcane_golem():
    obsidian = make_mat("Boss_ObsidianPlate", (0.20, 0.22, 0.34), roughness=0.34, metallic=0.62)
    slate = make_mat("Boss_RunicSlate", (0.34, 0.38, 0.52), roughness=0.44, metallic=0.36)
    gold = make_mat("Boss_RoyalGold", (1.0, 0.80, 0.22), roughness=0.20, metallic=0.94, coat=0.25)
    amethyst = make_mat("Boss_AmethystCore", (0.76, 0.28, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.74, 0.26, 1.0), emission_strength=4.6, coat=0.6)
    cyan_eye = make_mat("Boss_CyanRune", (0.24, 0.94, 1.0), roughness=0.08, metallic=0.12, emission_srgb=(0.24, 0.94, 1.0), emission_strength=4.8)

    body_parts = []
    # Heavy pillar legs & golden-rimmed armored greaves
    for sgn in (-1.0, 1.0):
        body_parts.append(add_prim("cyl", f"Boss_Thigh_{sgn}", slate, loc=(sgn * 0.52, 0.0, 1.15), vertices=10, radius=0.32, depth=0.95))
        body_parts.append(add_prim("cyl", f"Boss_Greave_{sgn}", obsidian, loc=(sgn * 0.56, -0.02, 0.45), vertices=10, radius=0.36, depth=0.88))
        body_parts.append(add_prim("cube", f"Boss_Foot_{sgn}", obsidian, loc=(sgn * 0.56, -0.14, 0.14), scale=(0.66, 0.92, 0.28)))
        body_parts.append(add_prim("torus", f"Boss_KneeGold_{sgn}", gold, loc=(sgn * 0.54, -0.02, 0.88), major_radius=0.36, minor_radius=0.055))

    # Pelvis belt & tapering hulking armored chest cuirass
    body_parts.append(add_prim("cyl", "Boss_Waist", obsidian, loc=(0.0, 0.0, 1.72), vertices=10, radius=0.72, depth=0.52))
    body_parts.append(add_prim("torus", "Boss_BeltGold", gold, loc=(0.0, 0.0, 1.84), major_radius=0.76, minor_radius=0.07))
    body_parts.append(add_prim("cyl", "Boss_Torso", obsidian, loc=(0.0, 0.02, 2.58), vertices=10, radius=1.08, depth=1.32, scale=(1.15, 0.82, 1.0)))
    body_parts.append(add_prim("torus", "Boss_ChestSocketRim", gold, loc=(0.0, -0.58, 2.65), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.50, minor_radius=0.07))
    # Jagged dorsal amethyst crystal spikes erupting from Titan's back (+Y)!
    for k, (px, pz, sc_h) in enumerate([(-0.48, 2.95, 0.85), (0.0, 3.20, 1.18), (0.48, 2.95, 0.85), (-0.26, 2.45, 0.65), (0.26, 2.45, 0.65)]):
        body_parts.append(build_faceted_gem(f"Boss_BackCrystal_{k}", amethyst, (px, 0.72, pz), rx=0.16, ry=0.16, rz=sc_h * 0.55, sides=6))

    # Massive horned Titan Helm + blazing cyan sentinel eyes facing -Y!
    body_parts.append(add_prim("cyl", "Boss_Neck", slate, loc=(0.0, 0.0, 3.35), vertices=10, radius=0.38, depth=0.35))
    body_parts.append(add_prim("cube", "Boss_Helm", obsidian, loc=(0.0, -0.04, 3.72), scale=(0.74, 0.78, 0.68)))
    body_parts.append(add_prim("cube", "Boss_HelmCrest", gold, loc=(0.0, -0.10, 4.10), scale=(0.24, 0.72, 0.14)))
    for sgn in (-1.0, 1.0):
        body_parts.append(build_faceted_gem(f"Boss_Eye_{sgn}", cyan_eye, (sgn * 0.18, -0.44, 3.76), rx=0.09, ry=0.04, rz=0.05, sides=6))
        body_parts.append(build_tapered_spike(
            f"Boss_Horn_{sgn}",
            gold,
            [(sgn * 0.34, -0.05, 3.85), (sgn * 0.68, 0.08, 4.22), (sgn * 0.84, 0.25, 4.58)],
            [0.10, 0.08, 0.015],
            n_seg=6,
        ))
        # Hulking golden-edged shoulder pauldrons
        body_parts.append(add_prim("sphere", f"Boss_Pauldron_{sgn}", obsidian, loc=(sgn * 1.32, 0.0, 3.16), scale=(0.48, 0.50, 0.44), segments=12, ring_count=8))
        body_parts.append(add_prim("torus", f"Boss_PauldronGold_{sgn}", gold, loc=(sgn * 1.32, 0.0, 3.16), rot=(0.0, math.radians(sgn * 35.0), 0.0), major_radius=0.48, minor_radius=0.065))

    boss_body = join_group(body_parts, "BossBody", (0.0, 0.0, 0.0))

    # Separate spinning blazing Arcane Crystal Heart inside chest socket!
    core_parts = [
        build_faceted_gem("Boss_CoreGem", amethyst, (0.0, -0.62, 2.65), rx=0.38, ry=0.32, rz=0.46, sides=8),
        build_faceted_gem("Boss_CoreInner", cyan_eye, (0.0, -0.68, 2.65), rx=0.18, ry=0.18, rz=0.28, sides=6),
    ]
    boss_core = join_group(core_parts, "BossCore", (0.0, -0.62, 2.65))

    # Separate articulated Giant Gauntlet Arms (pivoted at shoulders so they swing & slam!)
    arm_nodes = []
    for tag, sgn in (("BossArmL", -1.0), ("BossArmR", 1.0)):
        px = sgn * 1.56
        pz = 3.05
        aparts = []
        aparts.append(add_prim("cyl", f"{tag}_Upper", slate, loc=(px, 0.0, pz - 0.45), vertices=10, radius=0.22, depth=0.72))
        aparts.append(add_prim("cube", f"{tag}_Forearm", obsidian, loc=(px, -0.05, pz - 1.18), scale=(0.56, 0.58, 0.85)))
        aparts.append(add_prim("torus", f"{tag}_WristGold", gold, loc=(px, -0.05, pz - 0.82), major_radius=0.34, minor_radius=0.05))
        aparts.append(build_faceted_gem(f"{tag}_FistGem", cyan_eye, (px + sgn * 0.14, -0.34, pz - 1.25), rx=0.10, ry=0.06, rz=0.22, sides=6))
        aparts.append(add_prim("cube", f"{tag}_Knuckle", gold, loc=(px, -0.14, pz - 1.64), scale=(0.50, 0.52, 0.18)))
        arm_nodes.append(join_group(aparts, tag, (px, 0.0, pz)))

    # Floating orbiting Golden-Amethyst Titan Crown Halo overhead!
    halo_parts = [add_prim("torus", "Boss_CrownRingMesh", gold, loc=(0.0, 0.0, 4.48), major_radius=0.88, minor_radius=0.05)]
    for hi in range(6):
        ang = hi * math.tau / 6.0
        halo_parts.append(build_faceted_gem(f"Boss_HaloShard_{hi}", amethyst, (math.cos(ang) * 0.90, math.sin(ang) * 0.90, 4.53), rx=0.09, ry=0.09, rz=0.18, sides=6))
    boss_halo = join_group(halo_parts, "BossCrownRing", (0.0, 0.0, 4.48))

    return [boss_body, boss_core, arm_nodes[0], arm_nodes[1], boss_halo]


# ---------------------------------------------------------------------------
# 2. AURORA CRYSTAL SERAPH WINGS (9th Back Acc — acc_wings_aurora_seraph.glb)
#    Centered at (0,0,0), +Y is behind hero's back, +Z is up, material prefix Aurora_
# ---------------------------------------------------------------------------
def build_aurora_seraph_wings():
    gold = make_mat("Aurora_FiligreeGold", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.94, coat=0.25)
    crystal_cyan = make_mat("Aurora_CrystalCyan", (0.22, 0.94, 1.0), roughness=0.14, metallic=0.22, emission_srgb=(0.18, 0.90, 1.0), emission_strength=2.6, coat=0.55)
    crystal_vio = make_mat("Aurora_CrystalViolet", (0.68, 0.36, 1.0), roughness=0.16, metallic=0.22, emission_srgb=(0.64, 0.30, 1.0), emission_strength=2.2, coat=0.50)
    core_gem = make_mat("Aurora_HeartGem", (1.0, 0.88, 0.42), roughness=0.08, metallic=0.18, emission_srgb=(1.0, 0.84, 0.36), emission_strength=3.8)

    parts = []
    # Ornate golden spine mount + glowing aurora sun-crystal brooch between shoulder blades
    parts.append(add_prim("cyl", "Aurora_BackPlate", gold, loc=(0.0, 0.05, 0.0), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.09, depth=0.03))
    parts.append(build_faceted_gem("Aurora_CenterGem", core_gem, (0.0, 0.075, 0.0), rx=0.052, ry=0.024, rz=0.082, sides=6))

    for sgn in (-1.0, 1.0):
        # Sweeping golden upper & lower primary wing spars
        parts.append(build_tapered_spike(
            f"Aurora_MainSpar_{sgn}",
            gold,
            [(sgn * 0.06, 0.07, 0.02), (sgn * 0.34, 0.18, 0.28), (sgn * 0.72, 0.30, 0.56), (sgn * 1.06, 0.42, 0.74)],
            [0.024, 0.028, 0.020, 0.006],
            n_seg=6,
        ))
        parts.append(build_tapered_spike(
            f"Aurora_MidSpar_{sgn}",
            gold,
            [(sgn * 0.06, 0.07, -0.02), (sgn * 0.36, 0.19, 0.06), (sgn * 0.76, 0.32, 0.16)],
            [0.018, 0.018, 0.005],
            n_seg=6,
        ))
        # Multi-tiered radiant crystalline feather plumes fanning downward & outward
        upper_plumes = [
            ([(sgn * 0.24, 0.18), (sgn * 0.42, 0.58), (sgn * 0.60, 0.62), (sgn * 0.44, 0.20)], crystal_cyan),
            ([(sgn * 0.42, 0.24), (sgn * 0.66, 0.68), (sgn * 0.88, 0.72), (sgn * 0.64, 0.26)], crystal_vio),
            ([(sgn * 0.62, 0.26), (sgn * 0.90, 0.74), (sgn * 1.12, 0.78), (sgn * 0.84, 0.32)], crystal_cyan),
        ]
        lower_plumes = [
            ([(sgn * 0.16, 0.00), (sgn * 0.38, 0.18), (sgn * 0.46, -0.34), (sgn * 0.20, -0.26)], crystal_vio),
            ([(sgn * 0.38, 0.08), (sgn * 0.66, 0.22), (sgn * 0.78, -0.28), (sgn * 0.46, -0.22)], crystal_cyan),
            ([(sgn * 0.60, 0.12), (sgn * 0.88, 0.28), (sgn * 1.02, -0.14), (sgn * 0.72, -0.08)], crystal_vio),
        ]
        for pi, (p_xz, p_mat) in enumerate(upper_plumes + lower_plumes):
            parts.append(make_wing_lobe(f"Aurora_Plume_{sgn}_{pi}", p_mat, p_xz, y_sweep=0.34, thickness=0.016))
        parts.append(build_faceted_gem(f"Aurora_NodeGem_{sgn}", core_gem, (sgn * 0.34, 0.19, 0.26), rx=0.036, ry=0.022, rz=0.056, sides=6))

    return parts


# ---------------------------------------------------------------------------
# 3. SOVEREIGN SUN-VALKYRIE WINGED CIRCLET (9th Headgear — acc_head_valkyrie_tiara_gold.glb)
#    Origin at brow/crown (0,0,0), front brow = -Y (+Z Godot), material prefix Valk_
# ---------------------------------------------------------------------------
def build_hero_valkyrie_circlet():
    gold = make_mat("Valk_SovereignGold", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.95, coat=0.25)
    feather_white = make_mat("Valk_WingPearl", (0.96, 0.97, 1.0), roughness=0.24, metallic=0.14, coat=0.35)
    sapphire = make_mat("Valk_SapphireGem", (0.20, 0.84, 1.0), roughness=0.08, metallic=0.12, emission_srgb=(0.20, 0.86, 1.0), emission_strength=3.8)

    parts = []
    rx, ry = 0.132, 0.128
    arc_pts = [(math.sin(math.radians(-120 + 240 * (i / 24.0))) * rx, -math.cos(math.radians(-120 + 240 * (i / 24.0))) * ry, 0.008 + 0.018 * (max(0.0, math.cos(math.radians(-120 + 240 * (i / 24.0)))) ** 2)) for i in range(25)]
    parts.append(build_tapered_spike("Valk_BrowBand", gold, arc_pts, [0.011] * 25, n_seg=8))
    parts.append(build_faceted_gem("Valk_CenterBezel", gold, (0.0, -(ry + 0.010), 0.034), rx=0.026, ry=0.012, rz=0.038, sides=6))
    parts.append(build_faceted_gem("Valk_CenterGem", sapphire, (0.0, -(ry + 0.018), 0.034), rx=0.018, ry=0.012, rz=0.028, sides=6))
    parts.append(build_tapered_spike("Valk_CenterSpire", gold, [(0.0, -(ry + 0.006), 0.048), (0.0, -(ry - 0.002), 0.105)], [0.012, 0.003], n_seg=6))

    for sgn in (-1.0, 1.0):
        # Twin sweeping golden wing arcs + tiered ivory-gold valkyrie ear wings sweeping back!
        parts.append(build_tapered_spike(
            f"Valk_WingRibTop_{sgn}",
            gold,
            [(sgn * 0.128, -0.04, 0.014), (sgn * 0.175, 0.04, 0.075), (sgn * 0.215, 0.12, 0.145), (sgn * 0.228, 0.17, 0.185)],
            [0.012, 0.013, 0.010, 0.003],
            n_seg=6,
        ))
        for fi, (dy, dz, len_f) in enumerate([(0.02, 0.055, 0.095), (0.05, 0.028, 0.088), (0.07, 0.002, 0.075)]):
            parts.append(build_tapered_spike(
                f"Valk_Feather_{sgn}_{fi}",
                feather_white if fi != 1 else gold,
                [(sgn * 0.132, -0.02 + dy * 0.3, 0.012 + dz * 0.4), (sgn * (0.168 + len_f * 0.25), 0.05 + dy, 0.035 + dz), (sgn * (0.190 + len_f * 0.4), 0.09 + dy * 1.4, 0.055 + dz * 1.3)],
                [0.010, 0.016, 0.003],
                n_seg=6,
            ))
    return parts


# ---------------------------------------------------------------------------
# 4. ADMIRAL CAPTAIN HAT (12th Chicken Hat — chicken_hat_captain_admiral.glb)
#    Perched at chicken crown cz = 0.995, front brow = -Y (+Z Godot toward beak!)
# ---------------------------------------------------------------------------
def build_chicken_admiral_hat():
    navy = make_mat("Admiral_NavyCloth", (0.08, 0.16, 0.42), roughness=0.58, metallic=0.06)
    gold = make_mat("Admiral_RoyalGold", (1.0, 0.80, 0.20), roughness=0.20, metallic=0.94, coat=0.25)
    feather = make_mat("Admiral_PlumeCream", (0.98, 0.96, 0.92), roughness=0.45, metallic=0.02)
    crimson = make_mat("Admiral_CrimsonRibbon", (0.86, 0.16, 0.22), roughness=0.42, metallic=0.05)

    parts = []
    cz = 0.995
    parts.append(build_open_hemisphere("Admiral_Crown", navy, (0.0, 0.0, cz), rx=0.262, ry=0.245, rz=0.175))
    # Upturned wide sweeping Captain Bicorne Brim with golden braid edge!
    brim_rings = []
    for r_i, (sc_w, z_lip) in enumerate([(0.98, cz + 0.005), (1.16, cz + 0.095)]):
        ring = []
        for s in range(20):
            a = math.tau * s / 20.0
            rx_b = 0.39 * sc_w
            ry_b = 0.28 * sc_w
            x = math.cos(a) * rx_b
            y = math.sin(a) * ry_b
            lift = abs(math.sin(a)) * 0.085
            ring.append((x, y, z_lip + lift * (1.0 if r_i == 1 else 0.25)))
        brim_rings.append(ring)
    parts.append(build_loft_tube("Admiral_Brim", navy, brim_rings, closed_caps=True))
    gold_pts = [(math.cos(math.tau * s / 20.0) * 0.452, math.sin(math.tau * s / 20.0) * 0.325, cz + 0.098 + abs(math.sin(math.tau * s / 20.0)) * 0.085) for s in range(21)]
    parts.append(build_tapered_spike("Admiral_GoldTrim", gold, gold_pts, [0.015] * 21, n_seg=6))
    # Front golden nautical medallion + cockade rosette + billowing Captain feather facing -Y!
    parts.append(add_prim("cyl", "Admiral_FrontBadge", gold, loc=(0.0, -0.325, cz + 0.125), rot=(math.radians(78.0), 0.0, 0.0), vertices=14, radius=0.068, depth=0.028))
    parts.append(add_prim("cyl", "Admiral_Rosette", crimson, loc=(0.0, -0.340, cz + 0.125), rot=(math.radians(78.0), 0.0, 0.0), vertices=12, radius=0.044, depth=0.022))
    parts.append(build_tapered_spike(
        "Admiral_Plume",
        feather,
        [(0.18, -0.14, cz + 0.16), (0.32, 0.02, cz + 0.28), (0.42, 0.18, cz + 0.34), (0.48, 0.28, cz + 0.31)],
        [0.025, 0.042, 0.032, 0.008],
        n_seg=6,
    ))
    return parts


# ---------------------------------------------------------------------------
# 5. FROST-CRYSTAL WINTER WIZARD HAT (13th Chicken Hat — chicken_hat_frost_wizard.glb)
#    Perched at chicken crown cz = 0.995, front = -Y
# ---------------------------------------------------------------------------
def build_chicken_frost_wizard_hat():
    ice_cloth = make_mat("FrostWiz_GlacierVelvet", (0.18, 0.56, 0.94), roughness=0.52, metallic=0.08)
    fur_trim = make_mat("FrostWiz_SnowFur", (0.96, 0.98, 1.0), roughness=0.78, metallic=0.02)
    crystal = make_mat("FrostWiz_IceCrystal", (0.42, 0.96, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.32, 0.94, 1.0), emission_strength=3.8)
    silver = make_mat("FrostWiz_Silver", (0.86, 0.92, 0.98), roughness=0.20, metallic=0.90)

    parts = []
    cz = 0.995
    # Wide tilted winter wizard brim + fluffy snow-fur torus border
    parts.append(add_prim("cone", "FrostWiz_Brim", ice_cloth, loc=(0.0, 0.0, cz + 0.025), vertices=20, radius1=0.39, radius2=0.27, depth=0.055))
    parts.append(add_prim("torus", "FrostWiz_FurBrim", fur_trim, loc=(0.0, 0.0, cz + 0.015), major_radius=0.392, minor_radius=0.032))
    parts.append(add_prim("torus", "FrostWiz_SilverBand", silver, loc=(0.0, 0.0, cz + 0.055), major_radius=0.275, minor_radius=0.020))

    # Tall jaunty curving Frost Wizard spire cone bending gracefully toward +Y tail!
    cone_pts = [(0.0, 0.0, cz + 0.04), (0.0, 0.03, cz + 0.18), (0.02, 0.10, cz + 0.34), (0.05, 0.22, cz + 0.48)]
    parts.append(build_tapered_spike("FrostWiz_Spire", ice_cloth, cone_pts, [0.268, 0.195, 0.105, 0.014], n_seg=16))
    parts.append(add_prim("sphere", "FrostWiz_PomPom", fur_trim, loc=(0.05, 0.23, cz + 0.49), radius=0.058, segments=12, ring_count=8))
    # Glowing Frost Snowflake Crystal emblem mounted on front -Y brim!
    parts.append(build_faceted_gem("FrostWiz_FrontCrystal", crystal, (0.0, -0.285, cz + 0.105), rx=0.048, ry=0.024, rz=0.068, sides=6))
    return parts


# ---------------------------------------------------------------------------
# 6. MEDIEVAL FANTASY MERCHANT MARKET STALL (fantasy_market_stall.glb)
#    Grounded at Z=0, size ~3.8m x 2.4m x 3.2m, counter faces -Y (+Z Godot)
# ---------------------------------------------------------------------------
def build_fantasy_market_stall():
    oak = make_mat("Stall_WarmOak", (0.48, 0.28, 0.14), roughness=0.66, metallic=0.04)
    dark_wood = make_mat("Stall_DarkBeam", (0.28, 0.16, 0.08), roughness=0.72, metallic=0.05)
    crimson = make_mat("Stall_CanopyCrimson", (0.84, 0.16, 0.20), roughness=0.58, metallic=0.04)
    cream = make_mat("Stall_CanopyCream", (0.96, 0.92, 0.80), roughness=0.62, metallic=0.02)
    gold = make_mat("Stall_BrassGold", (0.96, 0.78, 0.24), roughness=0.24, metallic=0.88)
    potion_hp = make_mat("Stall_PotionRed", (0.98, 0.22, 0.28), roughness=0.10, emission_srgb=(0.98, 0.20, 0.26), emission_strength=3.0)
    potion_arm = make_mat("Stall_PotionCyan", (0.22, 0.86, 1.0), roughness=0.10, emission_srgb=(0.22, 0.88, 1.0), emission_strength=3.2)
    lantern_glow = make_mat("Stall_WarmLantern", (1.0, 0.82, 0.34), roughness=0.10, emission_srgb=(1.0, 0.76, 0.24), emission_strength=4.5)

    parts = []
    # Base floor platform + 4 sturdy corner oak posts + counter desk facing -Y
    parts.append(add_prim("cube", "Stall_Floor", dark_wood, loc=(0.0, 0.0, 0.06), scale=(3.60, 2.25, 0.12)))
    for px, py, ph in [(-1.62, -0.98, 2.35), (1.62, -0.98, 2.35), (-1.62, 0.98, 2.85), (1.62, 0.98, 2.85)]:
        parts.append(add_prim("cube", f"Stall_Post_{px}_{py}", dark_wood, loc=(px, py, ph * 0.5), scale=(0.18, 0.18, ph)))
    parts.append(add_prim("cube", "Stall_FrontCounterBody", oak, loc=(0.0, -0.78, 0.56), scale=(3.08, 0.52, 0.90)))
    parts.append(add_prim("cube", "Stall_FrontCounterTop", cream, loc=(0.0, -0.78, 1.04), scale=(3.28, 0.70, 0.09)))
    parts.append(add_prim("cube", "Stall_BackShelf", oak, loc=(0.0, 0.78, 1.15), scale=(3.02, 0.42, 0.10)))

    # Alternating crimson & cream striped sloped awning canopy
    for si in range(7):
        sx = -1.56 + si * 0.52
        amat = crimson if (si % 2 == 0) else cream
        parts.append(add_prim("cube", f"Stall_AwningStripe_{si}", amat, loc=(sx, 0.0, 2.66), rot=(math.radians(15.0), 0.0, 0.0), scale=(0.51, 2.52, 0.10)))
        parts.append(add_prim("cyl", f"Stall_Valance_{si}", amat, loc=(sx, -1.24, 2.28), rot=(0.0, math.radians(90.0), 0.0), vertices=10, radius=0.14, depth=0.50))

    # Merchandise display: glowing Red HP & Blue Armor Potions, Cargo Crates, Gold Scale & Lantern!
    for i, px in enumerate([-1.15, -0.95, -0.75]):
        parts.append(add_prim("sphere", f"Stall_PotRed_{i}", potion_hp, loc=(px, -0.78, 1.22), scale=(0.10, 0.10, 0.13), segments=10, ring_count=6))
        parts.append(add_prim("cyl", f"Stall_PotNeckR_{i}", gold, loc=(px, -0.78, 1.35), vertices=8, radius=0.04, depth=0.06))
    for i, px in enumerate([0.75, 0.95, 1.15]):
        parts.append(add_prim("sphere", f"Stall_PotBlue_{i}", potion_arm, loc=(px, -0.78, 1.22), scale=(0.10, 0.10, 0.13), segments=10, ring_count=6))
        parts.append(add_prim("cyl", f"Stall_PotNeckB_{i}", gold, loc=(px, -0.78, 1.35), vertices=8, radius=0.04, depth=0.06))
    parts.append(add_prim("cube", "Stall_SupplyCrate", oak, loc=(-0.15, -0.76, 1.24), rot=(0.0, 0.0, math.radians(14.0)), scale=(0.44, 0.36, 0.30)))
    parts.append(add_prim("cyl", "Stall_GoldGoblet1", gold, loc=(0.24, -0.78, 1.20), vertices=10, radius=0.09, depth=0.22))
    parts.append(add_prim("cyl", "Stall_BackBarrel", oak, loc=(1.10, 0.55, 0.45), vertices=12, radius=0.28, depth=0.72))
    # Hanging Warm Merchant Lantern on front right beam
    parts.append(add_prim("sphere", "Stall_Lantern", lantern_glow, loc=(1.62, -1.16, 2.02), radius=0.16, segments=10, ring_count=8))
    parts.append(add_prim("cone", "Stall_LanternCap", dark_wood, loc=(1.62, -1.16, 2.20), vertices=8, radius1=0.22, radius2=0.04, depth=0.14))
    return parts


# ---------------------------------------------------------------------------
# 7. GRAND ROYAL CLOCK & BELL TOWER (fantasy_clock_belltower.glb)
#    Height ~11.5m, grounded Z=0, separate rotating ClockHand node on front face (-Y)!
# ---------------------------------------------------------------------------
def build_clock_belltower():
    stone = make_mat("Clock_CutStone", (0.56, 0.54, 0.50), roughness=0.78, metallic=0.06)
    plaster = make_mat("Clock_CreamPlaster", (0.92, 0.88, 0.78), roughness=0.68, metallic=0.02)
    timber = make_mat("Clock_OakTimber", (0.38, 0.22, 0.11), roughness=0.66, metallic=0.05)
    roof_blue = make_mat("Clock_RoyalRoof", (0.14, 0.34, 0.72), roughness=0.38, metallic=0.18)
    gold = make_mat("Clock_RoyalGold", (0.98, 0.80, 0.22), roughness=0.18, metallic=0.94, coat=0.25)
    dial_glow = make_mat("Clock_DialGlow", (1.0, 0.92, 0.68), roughness=0.14, emission_srgb=(1.0, 0.88, 0.54), emission_strength=2.6)

    parts = []
    # Stone plinth & base keep shaft + corner buttresses
    parts.append(add_prim("cube", "Clock_Plinth", stone, loc=(0, 0, 0.45), scale=(3.85, 3.85, 0.90)))
    parts.append(add_prim("cube", "Clock_BaseShaft", stone, loc=(0, 0, 2.75), scale=(3.20, 3.20, 3.70)))
    parts.append(add_prim("cube", "Clock_Door", timber, loc=(0.0, -1.62, 1.55), scale=(1.15, 0.14, 1.85)))
    parts.append(add_prim("torus", "Clock_DoorArch", stone, loc=(0.0, -1.62, 2.38), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.58, minor_radius=0.10))

    # Timber-framed middle Clock Chamber with 4 glowing Clock Dials!
    parts.append(add_prim("cube", "Clock_MidChamber", plaster, loc=(0, 0, 6.20), scale=(2.95, 2.95, 3.20)))
    for px in (-1.45, 1.45):
        for py in (-1.45, 1.45):
            parts.append(add_prim("cube", f"Clock_CornerTimber_{px}_{py}", timber, loc=(px, py, 6.20), scale=(0.24, 0.24, 3.30)))
    parts.append(add_prim("cube", "Clock_MidBelt", timber, loc=(0, 0, 4.65), scale=(3.32, 3.32, 0.22)))
    parts.append(add_prim("cube", "Clock_TopBelt", timber, loc=(0, 0, 7.80), scale=(3.22, 3.22, 0.24)))

    # 4 Glowing Clock Faces on Front (-Y), Back (+Y), Left (-X), Right (+X)
    for tag, dloc, drot in [
        ("F", (0.0, -1.52, 6.45), (math.radians(90.0), 0.0, 0.0)),
        ("B", (0.0, 1.52, 6.45), (math.radians(90.0), 0.0, 0.0)),
        ("L", (-1.52, 0.0, 6.45), (math.radians(90.0), 0.0, math.radians(90.0))),
        ("R", (1.52, 0.0, 6.45), (math.radians(90.0), 0.0, math.radians(90.0))),
    ]:
        parts.append(add_prim("cyl", f"Clock_DialRim_{tag}", gold, loc=dloc, rot=drot, vertices=20, radius=0.92, depth=0.10))
        parts.append(add_prim("cyl", f"Clock_DialFace_{tag}", dial_glow, loc=dloc, rot=drot, vertices=20, radius=0.80, depth=0.14))
        for ti in range(4):
            ta = ti * math.pi * 0.5
            if tag in ("F", "B"):
                sy = -1.60 if tag == "F" else 1.60
                parts.append(add_prim("cube", f"Clock_Tick_{tag}_{ti}", timber, loc=(math.cos(ta) * 0.64, sy, 6.45 + math.sin(ta) * 0.64), scale=(0.08, 0.04, 0.08)))
            else:
                sx = -1.60 if tag == "L" else 1.60
                parts.append(add_prim("cube", f"Clock_Tick_{tag}_{ti}", timber, loc=(sx, math.cos(ta) * 0.64, 6.45 + math.sin(ta) * 0.64), scale=(0.04, 0.08, 0.08)))

    # Open Belfry Chamber (4 corner pillars + Hanging Golden Royal Bell) & Steep Blue Spire Roof!
    for px in (-1.05, 1.05):
        for py in (-1.05, 1.05):
            parts.append(add_prim("cube", f"Clock_BelfryPost_{px}_{py}", timber, loc=(px, py, 8.65), scale=(0.22, 0.22, 1.55)))
    parts.append(add_prim("cone", "Clock_Bell", gold, loc=(0.0, 0.0, 8.72), vertices=14, radius1=0.52, radius2=0.22, depth=0.68))
    parts.append(add_prim("cone", "Clock_SpireRoof", roof_blue, loc=(0.0, 0.0, 10.75), rot=(0.0, 0.0, math.radians(45.0)), vertices=4, radius1=2.35, radius2=0.05, depth=3.15))
    parts.append(add_prim("cyl", "Clock_FinialShaft", gold, loc=(0.0, 0.0, 12.45), vertices=8, radius=0.05, depth=0.60))
    parts.append(add_prim("sphere", "Clock_FinialOrb", gold, loc=(0.0, 0.0, 12.78), radius=0.14, segments=10, ring_count=6))

    tower_body = join_group(parts, "ClockTowerBody", (0.0, 0.0, 0.0))

    # Separate rotating Golden Clock Hand node anchored cleanly at front dial center (0, -1.61, 6.45)!
    hand_parts = [
        add_prim("cyl", "Clock_HandHub", timber, loc=(0.0, -1.61, 6.45), rot=(math.radians(90.0), 0.0, 0.0), vertices=10, radius=0.09, depth=0.08),
        add_prim("cube", "Clock_HandLong", timber, loc=(0.0, -1.65, 6.73), scale=(0.11, 0.05, 0.58)),
        add_prim("cube", "Clock_HandShort", gold, loc=(0.20, -1.66, 6.45), scale=(0.40, 0.05, 0.09)),
    ]
    clock_hand = join_group(hand_parts, "ClockHand", (0.0, -1.61, 6.45))

    return [tower_body, clock_hand]


# ---------------------------------------------------------------------------
# 8. ANCIENT TITAN SUMMONING ALTAR (boss_arcane_altar.glb)
#    Diameter ~9.5m, grounded Z=0, open center dais + 4 tall crystal obelisks!
# ---------------------------------------------------------------------------
def build_boss_arcane_altar():
    obsidian = make_mat("Altar_Obsidian", (0.14, 0.14, 0.22), roughness=0.62, metallic=0.32)
    gold = make_mat("Altar_RoyalGold", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.92, coat=0.22)
    crystal = make_mat("Altar_AmethystCrystal", (0.76, 0.28, 1.0), roughness=0.08, metallic=0.14, emission_srgb=(0.74, 0.24, 1.0), emission_strength=4.2)
    rune_cyan = make_mat("Altar_CyanRing", (0.24, 0.94, 1.0), roughness=0.10, emission_srgb=(0.24, 0.94, 1.0), emission_strength=3.6)

    parts = []
    # Two-stepped octagonal obsidian & gold dais leaving flat arena center for World Boss
    parts.append(add_prim("cyl", "Altar_StepBot", obsidian, loc=(0, 0, 0.16), vertices=8, radius=4.85, depth=0.32))
    parts.append(add_prim("cyl", "Altar_StepTop", obsidian, loc=(0, 0, 0.42), vertices=8, radius=3.95, depth=0.24))
    parts.append(add_prim("torus", "Altar_RuneInner", rune_cyan, loc=(0, 0, 0.55), major_radius=2.65, minor_radius=0.055))
    parts.append(add_prim("torus", "Altar_GoldOuter", gold, loc=(0, 0, 0.55), major_radius=3.88, minor_radius=0.065))

    # 4 Corner Crystal Pylon Obelisks framing the World Boss Titan Altar!
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        px = math.cos(ang) * 3.85
        py = math.sin(ang) * 3.85
        parts.append(add_prim("cyl", f"Altar_PylonBase_{k}", obsidian, loc=(px, py, 1.35), rot=(0.0, 0.0, ang), vertices=6, radius=0.52, depth=2.10))
        parts.append(add_prim("torus", f"Altar_PylonCollar_{k}", gold, loc=(px, py, 2.38), major_radius=0.50, minor_radius=0.06))
        parts.append(build_faceted_gem(f"Altar_PylonCrystal_{k}", crystal, (px, py, 3.05), rx=0.32, ry=0.32, rz=0.72, sides=6))

    return parts


def bake_and_export_objs(objs, glb_path, ao_name, res=512, join_all=True):
    if join_all and len(objs) > 1:
        export_list = [join_group(objs, ao_name, (0.0, 0.0, 0.0))]
    else:
        export_list = list(objs)

    for obj in export_list:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")

    gpu_utils.bake_ao_and_wire_gltf(export_list, img_name=ao_name, size=res, samples=16, multiply_into_albedo=False)

    root_parent = None
    if not join_all and len(export_list) > 1:
        root_parent = bpy.data.objects.new(ao_name + "_Root", None)
        link_obj(root_parent)
        for o in export_list:
            o.parent = root_parent

    bpy.ops.object.select_all(action="DESELECT")
    if root_parent is not None:
        root_parent.select_set(True)
    for o in export_list:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root_parent if root_parent is not None else export_list[0]
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
        export_yup=True,
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return export_list


def main():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    # Export all 8 Round 27 OptiX Assets cleanly into clean scenes per asset, then assemble lineup preview!
    specs = [
        (build_boss_arcane_golem, "boss_arcane_golem.glb", "BossArcaneGolem", False),
        (build_aurora_seraph_wings, "acc_wings_aurora_seraph.glb", "AuroraSeraphWings", True),
        (build_hero_valkyrie_circlet, "acc_head_valkyrie_tiara_gold.glb", "ValkyrieCirclet", True),
        (build_chicken_admiral_hat, "chicken_hat_captain_admiral.glb", "AdmiralChickenHat", True),
        (build_chicken_frost_wizard_hat, "chicken_hat_frost_wizard.glb", "FrostWizardHat", True),
        (build_fantasy_market_stall, "fantasy_market_stall.glb", "FantasyMarketStall", True),
        (build_clock_belltower, "fantasy_clock_belltower.glb", "FantasyClockTower", False),
        (build_boss_arcane_altar, "boss_arcane_altar.glb", "BossArcaneAltar", True),
    ]
    for fn, fname, ao_nm, j_all in specs:
        clear_scene()
        gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
        objs = fn()
        bake_and_export_objs(objs, os.path.join(OUT_MODELS, fname), ao_nm, res=512, join_all=j_all)

    # Studio Preview Render + .blend Archive of all 8 assets side-by-side!
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
    layout = [
        ("chicken_hat_captain_admiral.glb", (-8.5, 0.0, -1.8), 2.8, (0, 0, 0)),
        ("chicken_hat_frost_wizard.glb", (-6.2, 0.0, -1.8), 2.8, (0, 0, 0)),
        ("acc_head_valkyrie_tiara_gold.glb", (-4.2, 0.0, 1.5), 3.6, (0, 0, 0)),
        ("acc_wings_aurora_seraph.glb", (-2.0, 0.0, 1.6), 1.8, (0, 0, math.pi)),
        ("fantasy_market_stall.glb", (1.2, 0.0, 0.0), 0.72, (0, 0, math.radians(-18))),
        ("boss_arcane_golem.glb", (5.5, 0.0, 0.55), 0.92, (0, 0, math.radians(-12))),
        ("boss_arcane_altar.glb", (5.5, 0.0, 0.0), 0.62, (0, 0, 0)),
        ("fantasy_clock_belltower.glb", (10.2, 0.5, 0.0), 0.55, (0, 0, math.radians(-20))),
    ]
    for fn, loc, sc, rot in layout:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_MODELS, fn))
        roots = [o for o in bpy.context.selected_objects if o.parent is None]
        for r in roots:
            r.location = loc
            r.scale = (sc, sc, sc)
            r.rotation_euler = rot

    world = bpy.data.worlds.new("R27PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1.0)
        bg.inputs[1].default_value = 0.85

    for l_name, l_loc, l_rot, l_eng in [
        ("KeyLight", (-6.0, -14.0, 11.0), (math.radians(52), 0, math.radians(-20)), 750.0),
        ("FillLight", (10.0, -12.0, 8.0), (math.radians(60), 0, math.radians(35)), 380.0),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 7.0
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 32.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    cam.location = (0.8, -22.5, 5.2)
    direction = Vector((0.8, 0.0, 2.2)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam)
    bpy.context.scene.camera = cam
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)

    blend_path = os.path.join(BLEND_DIR, "round27_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"SAVED BLEND: {blend_path} ({os.path.getsize(blend_path)} bytes)")
    print(f"SAVED PREVIEW: {PREVIEW_OUT}")


if __name__ == "__main__":
    main()
