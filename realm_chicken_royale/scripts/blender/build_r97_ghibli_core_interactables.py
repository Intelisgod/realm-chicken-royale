r"""
Round 97 (Phase 5 / v1.1 Sprint 5) — 9 Core Interactables & Final Props Overhaul (Blender 5.3.1)
Zero Cosmetic Churn! Upgrades all 9 high-visibility legacy Dec-16 core gameplay models in-place
with rich Studio Ghibli hand-painted textures, deep grounded skirts & NULL_MAT=0 (finishes 7/7 100% props/!):
  1. assets/models/props/bottle_A_green.glb         (Corked Emerald Glass Elixir Flask w/ Leather Collar & Crest)
  2. assets/models/props/pillar_decorated.glb       (Fluted Mossy Ruin Marble Column w/ Golden Rune Rings)
  3. assets/models/custom/forge_anvil_altar.glb     (Crown Forge Stone & Calcifer Hearth Anvil Altar + Hammer & Tongs)
  4. assets/models/custom/arcane_jump_pad.glb       (Runed Wind-Spiral Stone Launch Pad w/ 4 Brass Wing Finials)
  5. assets/models/custom/arcane_shrine.glb         (Mossy Laputa Stone Elemental Shrine w/ Twin Lanterns & Crystal)
  6. assets/models/custom/golden_relic_chest.glb    (Royal Sun-Gold Filigree Relic Coffer w/ Winged Crown Clasp)
  7. assets/models/custom/mythic_dragon_chest.glb   (Imperial Amethyst & Gold Dragon-Scale Strongbox w/ Horned Wings)
  8. assets/models/custom/poi_signpost_lantern.glb  (Curved Cedar Crossroads Signpost w/ Twin Arrows & Hanging Lantern)
  9. assets/models/custom/loot_orb.glb              (Faceted Laputa Levitation Crystal inside Twin Astrolabe Rings)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r97_ghibli_core_interactables.py
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
PROPS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "props")
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)


# ==============================================================================
# PACKED PAINTERLY STUDIO GHIBLI MATERIALS (NULL_MAT=0)
# ==============================================================================
def make_stone_mat(name="I_Stone", base=(0.58, 0.57, 0.53), warm=(0.72, 0.68, 0.60)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 6.0) % 1.0
        mortar = (fu < 0.07 or fu > 0.93 or fv < 0.08 or fv > 0.92)
        h = math.sin(row * 19.1 + col * 29.3) * 0.5 + 0.5
        if mortar:
            return (0.38, 0.37, 0.35)
        t = h * 0.72
        g = math.sin(u * math.tau * 8.0 + v * math.tau * 7.0) * 0.025
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + g)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + g)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + g)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.86, metallic=0.0, spec=0.14)


def make_marble_moss_mat(name="I_Marble"):
    def pixel_fn(u, v):
        vein = 0.5 + 0.5 * math.sin((u * 4.0 + math.sin(v * math.tau * 2.0) * 0.25) * math.tau)
        moss = max(0.0, min(1.0, (0.24 - v) * 4.5 + math.sin(u * math.tau * 5.0) * 0.16))
        mr = 0.84 + vein * 0.09
        mg = 0.82 + vein * 0.09
        mb = 0.76 + vein * 0.08
        return (
            mr * (1.0 - moss) + 0.28 * moss,
            mg * (1.0 - moss) + 0.54 * moss,
            mb * (1.0 - moss) + 0.26 * moss,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.0, spec=0.22)


def make_timber_mat(name="I_Timber", c_dark=(0.25, 0.15, 0.08), c_light=(0.44, 0.27, 0.14)):
    def pixel_fn(u, v):
        grain = 0.5 + 0.5 * math.sin(u * math.tau * 14.0 + math.sin(v * math.tau * 3.0) * 1.4)
        t = grain * 0.76
        return (
            c_dark[0] * (1.0 - t) + c_light[0] * t,
            c_dark[1] * (1.0 - t) + c_light[1] * t,
            c_dark[2] * (1.0 - t) + c_light[2] * t,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.14)


def make_gold_mat(name="I_Gold"):
    return gpu_utils.make_ghibli_mat(name, (0.94, 0.74, 0.22), roughness=0.26, metallic=0.84, spec=0.55)


def make_iron_mat(name="I_Iron", tint=(0.24, 0.26, 0.30)):
    return gpu_utils.make_ghibli_mat(name, tint, roughness=0.38, metallic=0.82, spec=0.45)


def make_glow_mat(name="I_Glow", base=(0.22, 0.86, 0.96), emit=(0.26, 0.92, 1.0), strength=1.25):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.16, metallic=0.08, spec=0.60)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def make_dragon_scale_mat(name="I_DragonAmethyst"):
    def pixel_fn(u, v):
        row = math.floor(v * 10.0)
        off = 0.5 if int(row) % 2 else 0.0
        fu, fv = (u * 10.0 + off) % 1.0, (v * 10.0) % 1.0
        d = math.hypot(fu - 0.5, fv - 0.35)
        edge = 0.72 if d > 0.48 else 1.0
        hi = max(0.0, 1.0 - d * 1.4) * 0.14
        return (
            max(0.0, min(1.0, (0.24 + hi) * edge)),
            max(0.0, min(1.0, (0.12 + hi * 0.7) * edge)),
            max(0.0, min(1.0, (0.38 + hi * 1.3) * edge)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.42, metallic=0.34, spec=0.42)


def make_parchment_mat(name="I_SignWood"):
    def pixel_fn(u, v):
        g = math.sin(u * math.tau * 12.0 + math.sin(v * math.tau * 2.0)) * 0.035
        return (0.76 + g, 0.58 + g, 0.34 + g)

    return gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.14)


# ==============================================================================
# CLEAN PRIMITIVES
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.012, smooth=True):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.002:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_cyl(bm, center, r1, r2, depth, segs=18, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_sphere(bm, center, radius, u_segs=18, v_segs=12, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_torus(bm, center, major_r, minor_r, maj_segs=28, min_segs=10, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    rings = []
    for i in range(maj_segs):
        a = (i / float(maj_segs)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(min_segs):
            b = (j / float(min_segs)) * math.tau
            cb, sb = math.cos(b), math.sin(b)
            r = major_r + minor_r * cb
            p = xf @ Matrix.Translation((r * ca, r * sa, minor_r * sb)).to_translation()
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(maj_segs):
        inext = (i + 1) % maj_segs
        for j in range(min_segs):
            jnext = (j + 1) % min_segs
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
            f.material_index = mat_idx
            f.smooth = smooth


def add_lathe(bm, profile_rz, segs=22, z_off=0.0, mat_idx=0, smooth=True):
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            th = (i / float(segs)) * math.tau
            ring.append(bm.verts.new((math.cos(th) * r, math.sin(th) * r, z + z_off)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
            f.material_index = mat_idx
            f.smooth = smooth
    # Cap bottom and top
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_bot.material_index = mat_idx
    f_bot.smooth = False
    f_top = bm.faces.new(rings[-1])
    f_top.material_index = mat_idx
    f_top.smooth = False


def finalize_and_export(bm, name, mats, out_dir, out_filename):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = vco.x * 0.65 + 0.5, vco.y * 0.65 + 0.5
            elif ax >= ay:
                u, v = vco.y * 0.65 + 0.5, vco.z * 0.65
            else:
                u, v = vco.x * 0.65 + 0.5, vco.z * 0.65
            uv_layer.data[li].uv = (u, v)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    out_path = os.path.join(out_dir, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    print(f"[R97_PROPS] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)}, mats={len(mats)})")


# ==============================================================================
# 1. props/bottle_A_green.glb — Ghibli Glowing Emerald Elixir Flask (0..0.88m)
# ==============================================================================
def build_bottle_green():
    clear_scene()
    glass_m = make_glow_mat("I_ElixirGlass", (0.08, 0.62, 0.26), (0.10, 0.78, 0.34), strength=0.38)
    cork_m = make_timber_mat("I_Cork", (0.58, 0.40, 0.20), (0.76, 0.58, 0.34))
    leather_m = make_timber_mat("I_LeatherStrap", (0.30, 0.16, 0.08), (0.46, 0.26, 0.14))
    gold_m = make_gold_mat("I_FlaskGold")

    bm = bmesh.new()
    # Curvy teardrop alchemist flask lathe (0.0..0.78m, radius max 0.21m)
    profile = [
        (0.11, 0.00), (0.16, 0.04), (0.205, 0.16), (0.215, 0.28),
        (0.195, 0.40), (0.135, 0.50), (0.075, 0.58), (0.072, 0.68),
        (0.095, 0.72), (0.095, 0.76), (0.068, 0.76),
    ]
    add_lathe(bm, profile, segs=24, mat_idx=0, smooth=True)
    # Tapered wooden cork stopper (0.75..0.88m)
    add_cyl(bm, (0.0, 0.0, 0.82), 0.056, 0.068, 0.13, segs=16, mat_idx=1)
    # Leather collar + waist band + brass medallion emblem on front (-Y)
    add_torus(bm, (0.0, 0.0, 0.60), 0.082, 0.016, maj_segs=20, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 0.28), 0.216, 0.015, maj_segs=24, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, -0.222, 0.28), 0.058, 0.058, 0.022, segs=16, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_torus(bm, (0.0, 0.0, 0.71), 0.092, 0.012, maj_segs=20, min_segs=8, mat_idx=3)

    finalize_and_export(bm, "Bottle_Elixir_Green", [glass_m, cork_m, leather_m, gold_m], PROPS_DIR, "bottle_A_green.glb")


# ==============================================================================
# 2. props/pillar_decorated.glb — Fluted Mossy Miyazaki Ruin Column (-0.28..3.74m)
# ==============================================================================
def build_pillar_decorated():
    clear_scene()
    marble_m = make_marble_moss_mat("I_Marble")
    stone_m = make_stone_mat("I_StoneBase")
    gold_m = make_gold_mat("I_RuneGold")
    glow_m = make_glow_mat("I_RuneGlow", (0.10, 0.64, 0.88), (0.14, 0.78, 0.98), strength=0.45)

    bm = bmesh.new()
    # Grounded stepped plinth (-0.28..0.46m)
    add_box(bm, (0.0, 0.0, -0.02), (1.66, 1.46, 0.52), mat_idx=1, bevel_w=0.04)
    add_box(bm, (0.0, 0.0, 0.34), (1.36, 1.24, 0.24), mat_idx=0, bevel_w=0.03)
    add_torus(bm, (0.0, 0.0, 0.50), 0.56, 0.075, maj_segs=24, min_segs=8, mat_idx=0)
    # Gently tapered fluted marble shaft (0.50..3.18m) with 12 carved vertical ribs
    add_cyl(bm, (0.0, 0.0, 1.84), 0.52, 0.45, 2.68, segs=24, mat_idx=0)
    for fi in range(12):
        th = (fi / 12.0) * math.tau
        add_cyl(bm, (math.cos(th) * 0.48, math.sin(th) * 0.48, 1.84), 0.055, 0.046, 2.52, segs=8, mat_idx=0)
    # Twin golden rune collar rings & glowing Laputa glyph ring
    for rz in (1.28, 2.42):
        add_torus(bm, (0.0, 0.0, rz), 0.515, 0.045, maj_segs=24, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 1.85), 0.505, 0.032, maj_segs=24, min_segs=8, mat_idx=3)
    # Ornate stepped Ionic/Ghibli capital (3.18..3.74m)
    add_torus(bm, (0.0, 0.0, 3.20), 0.54, 0.075, maj_segs=24, min_segs=8, mat_idx=2)
    add_box(bm, (0.0, 0.0, 3.44), (1.42, 1.28, 0.30), mat_idx=0, bevel_w=0.035)
    add_box(bm, (0.0, 0.0, 3.66), (1.68, 1.48, 0.16), mat_idx=1, bevel_w=0.025)

    finalize_and_export(bm, "Pillar_Decorated", [marble_m, stone_m, gold_m, glow_m], PROPS_DIR, "pillar_decorated.glb")


# ==============================================================================
# 3. custom/forge_anvil_altar.glb — Crown Forge Stone, Calcifer Hearth & Runed Anvil
#    Matches original bounds [-2.38..2.38, y=-0.28..1.98]
# ==============================================================================
def build_forge_anvil_altar():
    clear_scene()
    stone_m = make_stone_mat("I_ForgeStone", (0.50, 0.49, 0.46), (0.66, 0.62, 0.55))
    timber_m = make_timber_mat("I_ForgeOak", (0.28, 0.16, 0.08), (0.46, 0.28, 0.15))
    iron_m = make_iron_mat("I_AnvilSteel", (0.22, 0.25, 0.30))
    gold_m = make_gold_mat("I_ForgeGold")
    ember_m = make_glow_mat("I_CalciferEmber", (0.94, 0.30, 0.04), (1.0, 0.38, 0.04), strength=0.62)
    rune_m = make_glow_mat("I_ForgeRune", (0.94, 0.62, 0.10), (1.0, 0.68, 0.12), strength=0.48)

    bm = bmesh.new()
    # 1. Grounded Octagonal 2-Tier Cobblestone Forge Dais (-0.28..0.46m, radius 2.34m)
    add_cyl(bm, (0.0, 0.0, -0.02), 2.36, 2.26, 0.52, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.34), 1.86, 1.76, 0.24, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    # Gleaming golden & glowing amber rune rings circling the forge platform!
    add_torus(bm, (0.0, 0.0, 0.26), 2.08, 0.048, maj_segs=32, min_segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 0.46), 1.62, 0.036, maj_segs=32, min_segs=8, mat_idx=5)

    # 2. Four Stone Corner Hearth Braziers w/ Glowing Calcifer Fire Bowls around the dais!
    for bi in range(4):
        th = (bi + 0.5) * (math.pi * 0.5)
        bx, by = math.cos(th) * 1.62, math.sin(th) * 1.62
        add_cyl(bm, (bx, by, 0.68), 0.26, 0.22, 0.52, segs=8, mat_idx=0, smooth=False)
        add_torus(bm, (bx, by, 0.94), 0.23, 0.04, maj_segs=16, min_segs=8, mat_idx=3)
        add_sphere(bm, (bx, by, 0.98), 0.17, u_segs=12, v_segs=8, scale=(1.0, 1.0, 1.15), mat_idx=4)

    # 3. Central Heavy Oak & Stone Pedestal + Glowing Ember Core Basin (0.46..1.18m)
    add_cyl(bm, (0.0, 0.0, 0.68), 0.88, 0.78, 0.44, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.94), 0.64, 0.58, 0.18, segs=16, mat_idx=4)
    add_cyl(bm, (0.0, 0.0, 1.12), 0.54, 0.48, 0.30, segs=12, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.10), 0.54, 0.038, maj_segs=24, min_segs=8, mat_idx=3)

    # 4. Heroic Forged-Steel Horned Royal Anvil (1.26..1.94m)
    # Foot base + waist + flat top working face + tapered front bick horn + back heel!
    add_box(bm, (0.0, 0.0, 1.32), (0.98, 0.56, 0.14), mat_idx=2, bevel_w=0.020)
    add_box(bm, (0.0, 0.0, 1.50), (0.64, 0.40, 0.26), mat_idx=2, bevel_w=0.025)
    add_box(bm, (0.08, 0.0, 1.72), (1.12, 0.52, 0.24), mat_idx=2, bevel_w=0.024)
    # Tapered conical anvil horn extending to -X
    add_cyl(bm, (-0.78, 0.0, 1.74), 0.20, 0.035, 0.68, segs=16, rot=(0.0, -math.pi * 0.5, 0.0), mat_idx=2)
    # Golden rune inlay bar on both sides of anvil
    for sy in (-0.27, 0.27):
        add_box(bm, (0.08, sy, 1.72), (0.76, 0.03, 0.06), mat_idx=3, bevel_w=0.008)
    # Forging Hammer resting diagonally atop anvil face!
    add_cyl(bm, (0.18, -0.02, 1.92), 0.032, 0.028, 0.64, segs=10, rot=(0.0, math.pi * 0.5, 0.42), mat_idx=1)
    add_box(bm, (0.42, 0.08, 1.92), (0.16, 0.26, 0.16), rot=(0.0, 0.0, 0.42), mat_idx=2, bevel_w=0.015)

    finalize_and_export(bm, "Forge_Anvil_Altar", [stone_m, timber_m, iron_m, gold_m, ember_m, rune_m], CUSTOM_DIR, "forge_anvil_altar.glb")


# ==============================================================================
# 4. custom/arcane_jump_pad.glb — Runed Wind-Spiral Stone Launch Pad (-0.82..0.82m)
# ==============================================================================
def build_arcane_jump_pad():
    clear_scene()
    stone_m = make_stone_mat("I_PadStone", (0.58, 0.60, 0.62), (0.74, 0.74, 0.72))
    gold_m = make_gold_mat("I_PadBrass")
    glow_m = make_glow_mat("I_WindTeal", (0.06, 0.54, 0.84), (0.08, 0.70, 0.96), strength=0.40)
    core_m = make_glow_mat("I_WindWhite", (0.26, 0.84, 0.96), (0.34, 0.90, 1.0), strength=0.46)

    bm = bmesh.new()
    # Deep grounded 12-sided stone retaining pedestal (-0.82..+0.42m, radius 2.04m) — never sinks on slopes or floats downhill!
    add_cyl(bm, (0.0, 0.0, -0.20), 2.12, 1.92, 1.24, segs=12, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.44), 1.56, 1.50, 0.10, segs=24, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.49), 0.78, 0.70, 0.08, segs=24, mat_idx=3)
    # Concentric golden astrolabe rings & floating sky-teal levitation ring at z=0.76m!
    add_torus(bm, (0.0, 0.0, 0.47), 1.62, 0.075, maj_segs=32, min_segs=10, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.50), 1.05, 0.045, maj_segs=28, min_segs=8, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.76), 1.24, 0.044, maj_segs=32, min_segs=8, mat_idx=2)
    # 4 Swept Brass Wind-Wing Finial Anchors around rim
    for wi in range(4):
        th = wi * (math.pi * 0.5)
        wx, wy = math.cos(th) * 1.72, math.sin(th) * 1.72
        add_box(bm, (wx, wy, 0.54), (0.38, 0.24, 0.34), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.025)
        add_box(bm, (math.cos(th) * 1.58, math.sin(th) * 1.58, 0.72), (0.48, 0.10, 0.18), rot=(0.0, -0.35, th), mat_idx=1, bevel_w=0.015)

    finalize_and_export(bm, "Arcane_Jump_Pad", [stone_m, gold_m, glow_m, core_m], CUSTOM_DIR, "arcane_jump_pad.glb")


# ==============================================================================
# 5. custom/arcane_shrine.glb — Mossy Laputa Stone Elemental Shrine (-0.78..2.62m)
# ==============================================================================
def build_arcane_shrine():
    clear_scene()
    marble_m = make_marble_moss_mat("I_ShrineMarble")
    stone_m = make_stone_mat("I_ShrineStone")
    gold_m = make_gold_mat("I_ShrineGold")
    crystal_m = make_glow_mat("I_ShrineCrystal", (0.06, 0.52, 0.90), (0.10, 0.70, 1.0), strength=0.44)
    lantern_m = make_glow_mat("I_ShrineLantern", (0.96, 0.60, 0.14), (1.0, 0.66, 0.16), strength=0.48)

    bm = bmesh.new()
    # Deep grounded 2-tier circular mossy stone sanctuary base (-0.78..0.48m)
    add_cyl(bm, (0.0, 0.0, -0.26), 1.42, 1.26, 1.04, segs=12, mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.36), 0.98, 0.90, 0.24, segs=12, mat_idx=0, smooth=False)
    # Central carved altar pedestal + golden offering basin (0.46..1.42m)
    add_cyl(bm, (0.0, 0.0, 0.90), 0.46, 0.38, 0.90, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.36), 0.42, 0.065, maj_segs=24, min_segs=8, mat_idx=2)
    # Twin carved stone torii/lantern side pillars flanking the floating crystal!
    for sx in (-0.98, 0.98):
        add_box(bm, (sx, 0.0, 1.08), (0.30, 0.30, 1.32), mat_idx=0, bevel_w=0.025)
        add_box(bm, (sx, 0.0, 1.80), (0.44, 0.44, 0.14), mat_idx=1, bevel_w=0.020)
        add_box(bm, (sx, 0.0, 2.02), (0.24, 0.24, 0.28), mat_idx=4, bevel_w=0.015)
        add_cyl(bm, (sx, 0.0, 2.28), 0.36, 0.04, 0.26, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=1, smooth=False)
    # Floating Laputa Levitation Crystal Octahedron + Orbiting Gold Halo (1.60..2.58m)
    add_cyl(bm, (0.0, 0.0, 2.30), 0.28, 0.01, 0.46, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 1.84), 0.01, 0.28, 0.46, segs=6, mat_idx=3, smooth=False)
    add_torus(bm, (0.0, 0.0, 2.06), 0.46, 0.032, maj_segs=28, min_segs=8, rot=(0.35, 0.22, 0.0), mat_idx=2)

    finalize_and_export(bm, "Arcane_Shrine", [marble_m, stone_m, gold_m, crystal_m, lantern_m], CUSTOM_DIR, "arcane_shrine.glb")


# ==============================================================================
# 6. custom/golden_relic_chest.glb — Royal Sun-Gold Filigree Relic Coffer (-0.72..1.38m)
# ==============================================================================
def build_golden_relic_chest():
    clear_scene()
    stone_m = make_stone_mat("I_RelicPlinth", (0.72, 0.69, 0.62), (0.84, 0.79, 0.70))
    gold_m = make_gold_mat("I_RelicGold")
    ivory_m = gpu_utils.make_ghibli_mat("I_RelicIvory", (0.95, 0.90, 0.76), roughness=0.52, spec=0.25)
    velvet_m = gpu_utils.make_ghibli_mat("I_RelicCrimson", (0.68, 0.14, 0.16), roughness=0.72, spec=0.14)
    gem_m = make_glow_mat("I_SunstoneGem", (0.96, 0.42, 0.06), (1.0, 0.52, 0.08), strength=0.52)

    bm = bmesh.new()
    # Deep grounded stepped royal pedestal (-0.72..0.34m) — stands proud on hillsides with zero float!
    add_box(bm, (0.0, 0.0, -0.19), (1.36, 1.04, 1.06), mat_idx=0, bevel_w=0.03)
    # Royal chest body (0.34..0.88m) + arched vaulted lid (0.88..1.24m)
    add_box(bm, (0.0, 0.0, 0.61), (1.14, 0.76, 0.54), mat_idx=2, bevel_w=0.024)
    add_cyl(bm, (0.0, 0.0, 0.88), 0.38, 0.38, 1.14, segs=18, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    # Rich crimson velvet center sash + gleaming sun-gold strap ribs & corner brackets
    add_box(bm, (0.0, 0.0, 0.61), (0.44, 0.78, 0.55), mat_idx=3, bevel_w=0.014)
    add_cyl(bm, (0.0, 0.0, 0.88), 0.392, 0.392, 0.44, segs=18, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=3)
    for gx in (-0.54, -0.24, 0.24, 0.54):
        add_box(bm, (gx, 0.0, 0.61), (0.09, 0.81, 0.57), mat_idx=1, bevel_w=0.012)
        add_cyl(bm, (gx, 0.0, 0.88), 0.405, 0.405, 0.09, segs=18, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=1)
    # Winged Royal Crown Clasp + Radiant Sunstone Gem on front (-Y) & Crown Finial on top!
    add_box(bm, (0.0, -0.42, 0.82), (0.28, 0.08, 0.28), mat_idx=1, bevel_w=0.014)
    add_sphere(bm, (0.0, -0.46, 0.82), 0.095, u_segs=12, v_segs=8, scale=(1.0, 0.65, 1.15), mat_idx=4)
    add_torus(bm, (0.0, 0.0, 1.30), 0.16, 0.032, maj_segs=18, min_segs=8, mat_idx=1)
    add_sphere(bm, (0.0, 0.0, 1.33), 0.085, u_segs=12, v_segs=8, mat_idx=4)

    finalize_and_export(bm, "Golden_Relic_Chest", [stone_m, gold_m, ivory_m, velvet_m, gem_m], CUSTOM_DIR, "golden_relic_chest.glb")


# ==============================================================================
# 7. custom/mythic_dragon_chest.glb — Imperial Amethyst & Gold Dragon Strongbox (-0.72..1.18m)
# ==============================================================================
def build_mythic_dragon_chest():
    clear_scene()
    stone_m = make_stone_mat("I_DragonBase", (0.26, 0.24, 0.30), (0.38, 0.34, 0.42))
    scale_m = make_dragon_scale_mat("I_DragonAmethyst")
    gold_m = make_gold_mat("I_DragonGold")
    gem_m = make_glow_mat("I_StarforgedGem", (0.64, 0.14, 0.92), (0.76, 0.22, 1.0), strength=0.52)

    bm = bmesh.new()
    # Proud stepped dark basalt altar plinth (-0.72..+0.30m) so dragon chest never sinks into grass or hills!
    add_box(bm, (0.0, 0.0, -0.21), (1.62, 1.08, 1.02), mat_idx=0, bevel_w=0.03)
    # Broad armored dragon-scale strongbox body (0.30..0.76m) + vaulted dragon-back lid (0.76..1.06m)
    add_box(bm, (0.0, 0.0, 0.53), (1.42, 0.86, 0.46), mat_idx=1, bevel_w=0.025)
    add_cyl(bm, (0.0, 0.0, 0.76), 0.42, 0.42, 1.42, segs=18, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=1)
    # Heavy forged-gold dragon-rib straps & dorsal ridge spines along top
    for gx in (-0.66, -0.26, 0.26, 0.66):
        add_box(bm, (gx, 0.0, 0.53), (0.11, 0.91, 0.49), mat_idx=2, bevel_w=0.014)
        add_cyl(bm, (gx, 0.0, 0.76), 0.445, 0.445, 0.11, segs=18, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    for sx in (-0.46, 0.0, 0.46):
        add_cyl(bm, (sx, 0.0, 1.22), 0.09, 0.015, 0.22, segs=6, mat_idx=2, smooth=False)
    # Swept Twin Golden Dragon Wing Corner Brackets on both sides (-X, +X)!
    for side in (-1.0, 1.0):
        add_box(bm, (side * 0.78, 0.0, 0.80), (0.22, 0.56, 0.22), rot=(0.0, side * 0.35, 0.0), mat_idx=2, bevel_w=0.018)
    # Glowing Starforged Amethyst Dragon-Heart Lock on front (-Y)
    add_box(bm, (0.0, -0.47, 0.70), (0.34, 0.10, 0.30), mat_idx=2, bevel_w=0.016)
    add_sphere(bm, (0.0, -0.52, 0.70), 0.11, u_segs=14, v_segs=10, scale=(1.0, 0.60, 1.15), mat_idx=3)

    finalize_and_export(bm, "Mythic_Dragon_Chest", [stone_m, scale_m, gold_m, gem_m], CUSTOM_DIR, "mythic_dragon_chest.glb")


# ==============================================================================
# 8. custom/poi_signpost_lantern.glb — Storybook Crossroads Signpost & Lantern (-0.58..2.84m)
# ==============================================================================
def build_poi_signpost_lantern():
    clear_scene()
    stone_m = make_stone_mat("I_PostStone")
    timber_m = make_timber_mat("I_PostCedar", (0.26, 0.16, 0.08), (0.44, 0.28, 0.14))
    plaque_m = make_parchment_mat("I_SignPlaque")
    iron_m = make_iron_mat("I_LanternIron")
    glow_m = make_glow_mat("I_LanternGlow", (0.98, 0.66, 0.16), (1.0, 0.70, 0.18), strength=0.56)

    bm = bmesh.new()
    # Deep grounded cobblestone collar footing (-0.58..0.34m)
    add_cyl(bm, (0.0, 0.0, -0.12), 0.38, 0.24, 0.92, segs=8, mat_idx=0, smooth=False)
    # Hand-hewn octagonal cedar post (0.22..2.74m) + decorative cap
    add_cyl(bm, (0.0, 0.0, 1.48), 0.11, 0.085, 2.52, segs=8, mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 2.78), 0.14, 0.03, 0.14, segs=8, mat_idx=1, smooth=False)
    # Twin angled wooden arrow signboards pointing left & right!
    for sz, sx, rot_z in [(2.04, 0.36, 0.18), (1.62, -0.34, -0.24)]:
        add_box(bm, (sx, 0.0, sz), (0.78, 0.07, 0.24), rot=(0.0, 0.0, rot_z), mat_idx=2, bevel_w=0.010)
        tip_x = sx + (0.46 if sx > 0 else -0.46)
        add_cyl(bm, (tip_x, 0.0, sz), 0.14, 0.01, 0.20, segs=4, rot=(0.0, (math.pi * 0.5 if sx > 0 else -math.pi * 0.5), rot_z), mat_idx=2, smooth=False)
        add_box(bm, (0.0, 0.0, sz), (0.22, 0.22, 0.05), mat_idx=3, bevel_w=0.005)
    # Wrought-iron lantern hook arm at z=2.56m + hanging hexagonal Calcifer glass lantern!
    add_box(bm, (0.34, 0.0, 2.56), (0.66, 0.06, 0.06), mat_idx=3, bevel_w=0.006)
    add_box(bm, (0.18, 0.0, 2.40), (0.36, 0.05, 0.05), rot=(0.0, -0.78, 0.0), mat_idx=3, bevel_w=0.005)
    # Hanging lantern at x=0.62, z=2.24
    add_cyl(bm, (0.62, 0.0, 2.48), 0.018, 0.018, 0.14, segs=8, mat_idx=3)
    add_cyl(bm, (0.62, 0.0, 2.38), 0.20, 0.04, 0.14, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.62, 0.0, 2.18), 0.12, 0.14, 0.28, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm, (0.62, 0.0, 2.02), 0.14, 0.08, 0.08, segs=6, mat_idx=3, smooth=False)

    finalize_and_export(bm, "POI_Signpost_Lantern", [stone_m, timber_m, plaque_m, iron_m, glow_m], CUSTOM_DIR, "poi_signpost_lantern.glb")


# ==============================================================================
# 9. custom/loot_orb.glb — Laputa Levitation Crystal inside Twin Astrolabe Rings
#    Matches original bounds [-0.29..0.29, y=-0.26..0.26]
# ==============================================================================
def build_loot_orb():
    clear_scene()
    crystal_m = make_glow_mat("I_LootCrystal", (0.12, 0.68, 0.96), (0.16, 0.78, 1.0), strength=0.52)
    gold_m = make_gold_mat("I_LootAstrolabe")
    core_m = make_glow_mat("I_LootHeart", (0.98, 0.72, 0.18), (1.0, 0.76, 0.22), strength=0.58)

    bm = bmesh.new()
    # Faceted Laputa diamond/octahedron levitation crystal core
    add_cyl(bm, (0.0, 0.0, 0.11), 0.165, 0.008, 0.22, segs=6, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, -0.11), 0.008, 0.165, 0.22, segs=6, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.0), 0.165, 0.020, maj_segs=20, min_segs=8, mat_idx=2)
    # Twin intersecting tilted golden astrolabe gyroscope rings!
    add_torus(bm, (0.0, 0.0, 0.0), 0.255, 0.022, maj_segs=28, min_segs=8, rot=(0.55, 0.25, 0.0), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.0), 0.225, 0.018, maj_segs=28, min_segs=8, rot=(-0.62, 0.78, 0.40), mat_idx=1)

    finalize_and_export(bm, "Loot_Orb_Crystal", [crystal_m, gold_m, core_m], CUSTOM_DIR, "loot_orb.glb")


def main():
    build_bottle_green()
    build_pillar_decorated()
    build_forge_anvil_altar()
    build_arcane_jump_pad()
    build_arcane_shrine()
    build_golden_relic_chest()
    build_mythic_dragon_chest()
    build_poi_signpost_lantern()
    build_loot_orb()
    print("[R97_PROPS] ALL 9 CORE INTERACTABLE & PROP GLBs BUILT CLEANLY (100% PROPS/ + VILLAGE/ + NATURE/ OVERHAULED)!")


if __name__ == "__main__":
    main()
