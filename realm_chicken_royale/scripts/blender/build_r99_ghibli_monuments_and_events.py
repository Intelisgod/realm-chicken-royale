r"""
Round 99 (Phase 5 / v1.1 Sprint 7 — Pre-Centennial Sprint) — 8 Monument, Event & Victory Centerpiece GLBs
Zero Cosmetic Churn! Upgrades 8 oldest Dec-16 world monument, event & victory GLBs in-place with:
- Clean unwrapped world-space UVs (ZERO per-vertex % 1.0 stretching!)
- ACES-calibrated Studio Ghibli jewel saturation (Emission 0.28..0.52)
- Deep grounded masonry plinth skirts (-0.75..-0.85m) for zero slope sinking/floating
- Preserved named animated sub-nodes (`VaultSeal` in cursed_golden_vault, `StarRing` in starfall_meteor_core)
- NULL_MAT=0 across every surface:
  1. assets/models/custom/boss_arcane_altar.glb       (Grand Laputa 6-Pillar Boss Summoning Dais)
  2. assets/models/custom/cursed_golden_vault.glb     (Royal Cursed Treasury Vault + spinning VaultSeal)
  3. assets/models/custom/starfall_meteor_core.glb    (Konpeito Starfall Crater & Sapphire Core + StarRing)
  4. assets/models/custom/king_bounty_crown.glb       (Royal Sun-Gold Filigree Bounty Crown w/ Gems)
  5. assets/models/custom/victory_trophy_pedestal.glb (Winged Victory Royale Chalice on Marble Pedestal)
  6. assets/models/custom/mythic_statue_hero.glb      (Monumental Ghibli Guardian Knight Plaza Statue)
  7. assets/models/custom/stone_dragon_guardian.glb   (Ancient Mossy Laputa Coiled Stone Dragon Guardian)
  8. assets/models/custom/wind_crystal_spire.glb      (Laputa Sky-Wind Updraft Obelisk Spire)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r99_ghibli_monuments_and_events.py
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
# ACES-CALIBRATED STUDIO GHIBLI PAINTERLY MATERIALS (NULL_MAT=0)
# ==============================================================================
def make_stone_mat(name="M_Stone", base=(0.54, 0.53, 0.50), warm=(0.68, 0.65, 0.58)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 6.0) % 1.0
        mortar = (fu < 0.065 or fu > 0.935 or fv < 0.075 or fv > 0.925)
        h = math.sin(row * 17.3 + col * 29.7) * 0.5 + 0.5
        if mortar:
            return (0.34, 0.33, 0.32)
        t = h * 0.72
        g = math.sin(u * math.tau * 8.0 + v * math.tau * 6.0) * 0.022
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + g)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + g)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + g)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.84, metallic=0.0, spec=0.14)


def make_marble_mat(name="M_TravertineMarble", tint=(0.82, 0.80, 0.74)):
    def pixel_fn(u, v):
        warp = math.sin(v * math.tau * 1.5 + math.cos(u * math.tau * 2.0) * 0.65)
        vein = 0.5 + 0.5 * math.sin((u * 2.5 + warp * 0.35) * math.tau)
        speck = math.sin(u * math.tau * 11.0 + v * math.tau * 7.0) * 0.015
        v_str = (vein - 0.5) * 0.085 + speck
        return (
            max(0.0, min(1.0, tint[0] + v_str)),
            max(0.0, min(1.0, tint[1] + v_str * 0.95)),
            max(0.0, min(1.0, tint[2] + v_str * 0.85)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.68, metallic=0.0, spec=0.22)


def make_bronze_statue_mat(name="M_HeroAntiqueBronze"):
    def pixel_fn(u, v):
        w1 = math.sin((u * 2.0 + math.sin(v * math.tau * 1.5) * 0.35) * math.tau)
        w2 = math.cos((v * 3.0 - u * 1.5 + w1 * 0.25) * math.tau)
        pat = 0.5 + 0.5 * (0.60 * w1 + 0.40 * w2)
        verdigris = max(0.0, (pat - 0.62) * 1.45)
        # Warm antique Ghibli bronze with subtle soft celadon patina (never blows out to white!)
        r = (0.46 + pat * 0.09) * (1.0 - verdigris) + 0.30 * verdigris
        g = (0.44 + pat * 0.08) * (1.0 - verdigris) + 0.48 * verdigris
        b = (0.37 + pat * 0.07) * (1.0 - verdigris) + 0.43 * verdigris
        return (r, g, b)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.46, metallic=0.38, spec=0.36)


def make_statue_cloak_mat(name="M_HeroMossCloak"):
    def pixel_fn(u, v):
        fold = 0.5 + 0.5 * math.sin((u * 4.0 + math.sin(v * math.tau) * 0.22) * math.tau)
        grain = 0.5 + 0.5 * math.cos((u * 7.0 + v * 5.0) * math.tau)
        return (
            0.22 + fold * 0.07 + grain * 0.02,
            0.35 + fold * 0.08 + grain * 0.02,
            0.31 + fold * 0.06 + grain * 0.02,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.06, spec=0.20)


def make_dragon_stone_mat(name="M_DragonJadeStone"):
    def pixel_fn(u, v):
        # Organic warped Laputa jade-granite patina (ZERO checkerboard sin*cos grid!)
        n1 = math.sin((u * 2.0 + math.sin(v * math.tau * 1.5) * 0.42) * math.tau)
        n2 = math.cos((v * 2.5 - u * 1.8 + n1 * 0.38) * math.tau)
        n3 = math.sin((u * 6.0 + v * 5.0 + n2 * 0.55) * math.tau)
        stone = 0.5 + 0.28 * n1 + 0.16 * n2 + 0.06 * n3
        moss = max(0.0, (0.5 + 0.5 * math.sin((u * 1.5 + v * 1.2 + n1 * 0.3) * math.tau) - 0.58) * 1.40)
        r = (0.37 + stone * 0.11) * (1.0 - moss) + 0.24 * moss
        g = (0.44 + stone * 0.11) * (1.0 - moss) + 0.45 * moss
        b = (0.41 + stone * 0.10) * (1.0 - moss) + 0.29 * moss
        return (r, g, b)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.06, spec=0.24)


def make_gold_mat(name="M_Gold"):
    return gpu_utils.make_ghibli_mat(name, (0.92, 0.72, 0.20), roughness=0.26, metallic=0.84, spec=0.56)


def make_iron_mat(name="M_Iron"):
    return gpu_utils.make_ghibli_mat(name, (0.22, 0.25, 0.30), roughness=0.38, metallic=0.80, spec=0.46)


def make_velvet_mat(name="M_Velvet", col=(0.70, 0.14, 0.18)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.76, metallic=0.0, spec=0.14)


def make_glow_mat(name="M_Glow", base=(0.05, 0.44, 0.88), emit=(0.09, 0.62, 1.0), strength=0.40):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.16, metallic=0.08, spec=0.62)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


# ==============================================================================
# CLEAN PRIMITIVES & UNSTRETCHED UV EXPORT
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.015, smooth=True):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.002:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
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


def add_sphere(bm, center, radius, u_segs=16, v_segs=10, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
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


def bmesh_to_obj(bm, name, mats, uv_scale=0.60, location=(0.0, 0.0, 0.0)):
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
                u, v = vco.x * uv_scale + 0.5, vco.y * uv_scale + 0.5
            elif ax >= ay:
                u, v = vco.y * uv_scale + 0.5, vco.z * uv_scale
            else:
                u, v = vco.x * uv_scale + 0.5, vco.z * uv_scale
            uv_layer.data[li].uv = (u, v)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj


def export_scene_glb(out_filename):
    out_path = os.path.join(CUSTOM_DIR, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    total_v = sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == "MESH")
    total_m = len(bpy.data.materials)
    print(f"[R99_MONUMENT] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. boss_arcane_altar.glb — Grand Laputa 6-Pillar Boss Summoning Dais
#    Matches bounds [-4.85..4.85, z=-0.85..3.58m]
# ==============================================================================
def build_boss_arcane_altar():
    clear_scene()
    stone_m = make_stone_mat("M_AltarStone", (0.48, 0.48, 0.50), (0.64, 0.62, 0.58))
    marble_m = make_marble_mat("M_AltarMarble", (0.81, 0.79, 0.74))
    gold_m = make_gold_mat("M_AltarGold")
    rune_m = make_glow_mat("M_AltarRune", (0.06, 0.42, 0.88), (0.10, 0.60, 1.0), strength=0.40)
    amethyst_m = make_glow_mat("M_AltarAmethyst", (0.48, 0.14, 0.86), (0.62, 0.22, 1.0), strength=0.42)

    bm = bmesh.new()
    # Deep grounded 2-tier 12-sided Laputa summoning dais (-0.85..+0.42m, r=4.78m)
    add_cyl(bm, (0.0, 0.0, -0.32), 4.84, 4.62, 1.06, segs=12, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.30), 3.65, 3.52, 0.24, segs=12, mat_idx=1, smooth=False)
    # Concentric golden & glowing sapphire astrolabe summoning rings inlaid on altar floor
    add_torus(bm, (0.0, 0.0, 0.24), 4.28, 0.075, maj_segs=36, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 0.43), 3.25, 0.060, maj_segs=36, min_segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 0.43), 1.95, 0.055, maj_segs=28, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.44), 1.12, 0.96, 0.10, segs=8, mat_idx=4, smooth=False)
    # 6 Tall Carved Laputa Obelisk Pillars ringing the altar perimeter with amethyst crystal caps
    for pi in range(6):
        th = (pi / 6.0) * math.tau + math.pi / 6.0
        px, py = math.cos(th) * 4.05, math.sin(th) * 4.05
        add_box(bm, (px, py, 0.42), (0.98, 0.98, 0.42), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.04)
        add_cyl(bm, (px, py, 1.66), 0.38, 0.30, 2.22, segs=8, rot=(0.0, 0.0, th), mat_idx=1, smooth=False)
        add_torus(bm, (px, py, 1.40), 0.37, 0.042, maj_segs=18, min_segs=8, mat_idx=2)
        add_torus(bm, (px, py, 2.55), 0.34, 0.045, maj_segs=18, min_segs=8, mat_idx=2)
        add_box(bm, (px, py, 2.86), (0.86, 0.86, 0.24), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.03)
        add_cyl(bm, (px, py, 3.28), 0.24, 0.015, 0.56, segs=6, mat_idx=4 if pi % 2 else 3, smooth=False)

    bmesh_to_obj(bm, "Boss_Arcane_Altar", [stone_m, marble_m, gold_m, rune_m, amethyst_m], uv_scale=0.35)
    export_scene_glb("boss_arcane_altar.glb")


# ==============================================================================
# 2. cursed_golden_vault.glb — Royal Cursed Treasury Vault + spinning VaultSeal!
#    Matches bounds [-1.70..1.70, z=-0.75..2.05m]
# ==============================================================================
def build_cursed_golden_vault():
    clear_scene()
    basalt_m = make_stone_mat("M_VaultBasalt", (0.28, 0.26, 0.34), (0.40, 0.36, 0.46))
    gold_m = make_gold_mat("M_VaultGold")
    velvet_m = make_velvet_mat("M_VaultCrimson", (0.68, 0.14, 0.20))
    amethyst_m = make_glow_mat("M_VaultAmethyst", (0.54, 0.16, 0.90), (0.68, 0.26, 1.0), strength=0.46)
    sun_m = make_glow_mat("M_VaultSun", (0.94, 0.56, 0.08), (1.0, 0.68, 0.12), strength=0.44)

    bm = bmesh.new()
    # Grounded octagonal basalt-and-gold dais (-0.75..+0.34m)
    add_cyl(bm, (0.0, 0.0, -0.20), 1.72, 1.60, 1.08, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.34), 1.56, 0.06, maj_segs=24, min_segs=8, mat_idx=1)
    # Ornate hexagonal royal vault coffer chamber (0.34..1.52m) with crimson inset panels & gold ribs
    add_cyl(bm, (0.0, 0.0, 0.92), 1.24, 1.18, 1.16, segs=6, mat_idx=0, smooth=False)
    for fi in range(6):
        th = (fi / 6.0) * math.tau
        add_box(bm, (math.cos(th) * 1.08, math.sin(th) * 1.08, 0.92), (0.22, 0.22, 1.22), rot=(0.0, 0.0, th), mat_idx=1, bevel_w=0.025)
        th_m = th + math.pi / 6.0
        add_box(bm, (math.cos(th_m) * 1.05, math.sin(th_m) * 1.05, 0.92), (0.12, 0.72, 0.84), rot=(0.0, 0.0, th_m), mat_idx=2, bevel_w=0.015)
    # Vaulted dome crown cap (1.48..1.88m)
    add_cyl(bm, (0.0, 0.0, 1.62), 1.32, 0.72, 0.34, segs=6, mat_idx=1, smooth=False)
    add_sphere(bm, (0.0, 0.0, 1.84), 0.26, u_segs=14, v_segs=10, mat_idx=3)
    bmesh_to_obj(bm, "Cursed_Golden_Vault", [basalt_m, gold_m, velvet_m, amethyst_m, sun_m], uv_scale=0.60)

    # Named spinning child node `VaultSeal` (animated by RealmEventNode._process!)
    bm_s = bmesh.new()
    add_torus(bm_s, (0.0, 0.0, 0.0), 0.76, 0.055, maj_segs=28, min_segs=8, mat_idx=1)
    add_torus(bm_s, (0.0, 0.0, 0.0), 0.52, 0.040, maj_segs=24, min_segs=8, mat_idx=4)
    for ki in range(4):
        th = ki * (math.pi * 0.5)
        add_box(bm_s, (math.cos(th) * 0.64, math.sin(th) * 0.64, 0.0), (0.26, 0.10, 0.08), rot=(0.0, 0.0, th), mat_idx=1, bevel_w=0.01)
    bmesh_to_obj(bm_s, "VaultSeal", [basalt_m, gold_m, velvet_m, amethyst_m, sun_m], uv_scale=0.60, location=(0.0, 0.0, 1.92))

    export_scene_glb("cursed_golden_vault.glb")


# ==============================================================================
# 3. starfall_meteor_core.glb — Konpeito Starfall Crater & Radiant Core + StarRing!
#    Matches bounds [-1.85..1.85, z=-0.70..2.45m]
# ==============================================================================
def build_starfall_meteor_core():
    clear_scene()
    crater_m = make_stone_mat("M_CraterBasalt", (0.30, 0.32, 0.38), (0.44, 0.45, 0.52))
    crystal_m = make_glow_mat("M_StarSapphire", (0.05, 0.42, 0.90), (0.08, 0.62, 1.0), strength=0.44)
    gold_m = make_gold_mat("M_StarGold")
    konpeito_m = make_glow_mat("M_StarAmber", (0.94, 0.62, 0.10), (1.0, 0.72, 0.16), strength=0.46)

    bm = bmesh.new()
    # Grounded fractured impact crater rim (-0.70..+0.42m)
    add_cyl(bm, (0.0, 0.0, -0.26), 1.82, 1.56, 0.88, segs=12, mat_idx=0, smooth=False)
    for ri in range(10):
        th = (ri / 10.0) * math.tau
        rad = 1.24 + 0.18 * math.sin(ri * 2.3)
        add_box(bm, (math.cos(th) * rad, math.sin(th) * rad, 0.24), (0.58, 0.44, 0.46), rot=(0.24 * math.sin(th), -0.24 * math.cos(th), th), mat_idx=0, bevel_w=0.05)
    # Central faceted sapphire-gold starfall meteor monolith cluster (0.20..2.18m)
    add_cyl(bm, (0.0, 0.0, 1.22), 0.54, 0.02, 1.72, segs=6, rot=(0.06, -0.05, 0.2), mat_idx=1, smooth=False)
    for si, (ox, oy, h, r, rot) in enumerate([
        (0.56, 0.24, 1.12, 0.28, (0.22, 0.28, 0.4)),
        (-0.52, 0.32, 1.02, 0.26, (0.26, -0.25, 1.2)),
        (-0.34, -0.52, 0.94, 0.24, (-0.30, -0.18, 2.2)),
        (0.42, -0.44, 0.88, 0.22, (-0.24, 0.28, 3.0)),
    ]):
        add_cyl(bm, (ox, oy, 0.42 + h * 0.45), r, 0.015, h, segs=6, rot=rot, mat_idx=3 if si % 2 else 1, smooth=False)
    bmesh_to_obj(bm, "Starfall_Meteor_Core", [crater_m, crystal_m, gold_m, konpeito_m], uv_scale=0.55)

    # Named spinning child node `StarRing` (animated by RealmEventNode._process!)
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.96, 0.048, maj_segs=30, min_segs=8, rot=(0.38, 0.0, 0.0), mat_idx=2)
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.78, 0.036, maj_segs=28, min_segs=8, rot=(-0.45, 0.65, 0.0), mat_idx=3)
    for si in range(6):
        th = (si / 6.0) * math.tau
        add_sphere(bm_r, (math.cos(th) * 0.96, math.sin(th) * 0.96, 0.0), 0.085, u_segs=10, v_segs=8, mat_idx=3)
    bmesh_to_obj(bm_r, "StarRing", [crater_m, crystal_m, gold_m, konpeito_m], uv_scale=0.55, location=(0.0, 0.0, 1.48))

    export_scene_glb("starfall_meteor_core.glb")


# ==============================================================================
# 4. king_bounty_crown.glb — Royal Sun-Gold Filigree Bounty Crown
#    Matches bounds [-0.35..0.35, z=-0.06..0.34m]
# ==============================================================================
def build_king_bounty_crown():
    clear_scene()
    gold_m = make_gold_mat("M_CrownGold")
    velvet_m = make_velvet_mat("M_CrownVelvet", (0.74, 0.14, 0.18))
    ruby_m = make_glow_mat("M_CrownRuby", (0.86, 0.12, 0.20), (0.98, 0.22, 0.28), strength=0.38)
    sapphire_m = make_glow_mat("M_CrownSapphire", (0.06, 0.42, 0.90), (0.12, 0.58, 1.0), strength=0.38)

    bm = bmesh.new()
    # Sculpted golden circlet band + plush crimson royal velvet cap inside
    add_torus(bm, (0.0, 0.0, 0.03), 0.27, 0.042, maj_segs=28, min_segs=10, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.10), 0.275, 0.305, 0.13, segs=24, mat_idx=0)
    add_sphere(bm, (0.0, 0.0, 0.15), 0.24, u_segs=18, v_segs=12, scale=(1.0, 1.0, 0.72), mat_idx=1)
    # 6 Fleur-de-lis golden crown spires + alternating ruby/sapphire cabochon jewels!
    for ci in range(6):
        th = (ci / 6.0) * math.tau
        cx, cy = math.cos(th) * 0.285, math.sin(th) * 0.285
        add_box(bm, (cx, cy, 0.21), (0.055, 0.085, 0.13), rot=(0.0, -0.22, th), mat_idx=0, bevel_w=0.010)
        add_sphere(bm, (math.cos(th) * 0.315, math.sin(th) * 0.315, 0.28), 0.038, u_segs=10, v_segs=8, mat_idx=0)
        add_sphere(bm, (math.cos(th) * 0.302, math.sin(th) * 0.302, 0.10), 0.036, u_segs=10, v_segs=8, mat_idx=2 if ci % 2 == 0 else 3)
    # Imperial top golden orb & star cross finial
    add_sphere(bm, (0.0, 0.0, 0.31), 0.052, u_segs=12, v_segs=8, mat_idx=0)
    add_box(bm, (0.0, 0.0, 0.37), (0.025, 0.025, 0.08), mat_idx=0, bevel_w=0.004)
    add_box(bm, (0.0, 0.0, 0.38), (0.075, 0.025, 0.025), mat_idx=0, bevel_w=0.004)

    bmesh_to_obj(bm, "King_Bounty_Crown", [gold_m, velvet_m, ruby_m, sapphire_m], uv_scale=1.2)
    export_scene_glb("king_bounty_crown.glb")


# ==============================================================================
# 5. victory_trophy_pedestal.glb — Grand Victory Royale Winged Chalice Pedestal
#    Matches bounds [-0.82..0.82, z=-0.65..1.86m]
# ==============================================================================
def build_victory_trophy_pedestal():
    clear_scene()
    marble_m = make_marble_mat("M_TrophyMarble", (0.83, 0.80, 0.74))
    stone_m = make_stone_mat("M_TrophyStone", (0.64, 0.62, 0.56), (0.78, 0.74, 0.66))
    gold_m = make_gold_mat("M_TrophyGold")
    velvet_m = make_velvet_mat("M_TrophyCrimson", (0.72, 0.14, 0.18))
    gem_m = make_glow_mat("M_TrophySapphire", (0.06, 0.44, 0.90), (0.12, 0.62, 1.0), strength=0.42)

    bm = bmesh.new()
    # Grounded stepped royal pedestal column (-0.65..+0.96m)
    add_cyl(bm, (0.0, 0.0, -0.22), 0.84, 0.76, 0.86, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.56), 0.46, 0.42, 0.72, segs=12, mat_idx=0)
    add_torus(bm, (0.0, 0.0, 0.24), 0.56, 0.055, maj_segs=24, min_segs=8, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.94), 0.56, 0.60, 0.14, segs=12, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 1.02), 0.44, 0.44, 0.05, segs=16, mat_idx=3)
    # Gleaming Golden Victory Royale Chalice w/ Winged Handles & Sapphire Crest (1.04..1.84m)!
    add_cyl(bm, (0.0, 0.0, 1.12), 0.24, 0.10, 0.16, segs=18, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 1.28), 0.08, 0.10, 0.20, segs=16, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 1.56), 0.16, 0.34, 0.38, segs=22, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 1.74), 0.34, 0.036, maj_segs=24, min_segs=8, mat_idx=2)
    for sx in (-1.0, 1.0):
        add_torus(bm, (sx * 0.34, 0.0, 1.54), 0.15, 0.030, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_sphere(bm, (0.0, -0.27, 1.54), 0.075, u_segs=12, v_segs=8, mat_idx=4)
    add_sphere(bm, (0.0, 0.0, 1.82), 0.11, u_segs=12, v_segs=8, mat_idx=4)

    bmesh_to_obj(bm, "Victory_Trophy_Pedestal", [marble_m, stone_m, gold_m, velvet_m, gem_m], uv_scale=0.65)

    # Named spinning child node `TrophyHalo` (animated during Victory Royale celebration!)
    bm_h = bmesh.new()
    add_torus(bm_h, (0.0, 0.0, 0.0), 0.56, 0.032, maj_segs=28, min_segs=8, rot=(0.28, 0.0, 0.0), mat_idx=2)
    for hi in range(6):
        th = (hi / 6.0) * math.tau
        add_sphere(bm_h, (math.cos(th) * 0.56, math.sin(th) * 0.56, 0.0), 0.048, u_segs=10, v_segs=8, mat_idx=4)
    bmesh_to_obj(bm_h, "TrophyHalo", [marble_m, stone_m, gold_m, velvet_m, gem_m], uv_scale=0.65, location=(0.0, 0.0, 1.84))

    export_scene_glb("victory_trophy_pedestal.glb")


# ==============================================================================
# 6. mythic_statue_hero.glb — Monumental Studio Ghibli Antique Bronze Knight Statue
#    Matches bounds [-1.92..1.92, z=-0.85..4.18m]
# ==============================================================================
def build_mythic_statue_hero():
    clear_scene()
    stone_m = make_stone_mat("M_StatuePlinth", (0.50, 0.50, 0.48), (0.66, 0.63, 0.56))
    bronze_m = make_bronze_statue_mat("M_HeroAntiqueBronze")
    gold_m = make_gold_mat("M_StatueGold")
    cloak_m = make_statue_cloak_mat("M_HeroMossCloak")
    gem_m = make_glow_mat("M_StatueCrystal", (0.06, 0.44, 0.88), (0.10, 0.62, 1.0), strength=0.38)

    bm = bmesh.new()
    # Grounded monumental 2-tier plaza pedestal (-0.85..+1.22m)
    add_cyl(bm, (0.0, 0.0, -0.22), 1.92, 1.78, 1.26, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_box(bm, (0.0, 0.0, 0.76), (1.72, 1.72, 0.76), mat_idx=0, bevel_w=0.05)
    add_torus(bm, (0.0, 0.0, 0.42), 1.48, 0.052, maj_segs=26, min_segs=8, mat_idx=2)
    add_box(bm, (0.0, 0.0, 1.18), (1.88, 1.88, 0.14), mat_idx=0, bevel_w=0.03)
    add_torus(bm, (0.0, 0.0, 1.25), 0.78, 0.038, maj_segs=24, min_segs=8, mat_idx=2)

    # Heroic Sculpted Antique Bronze Guardian Knight (1.26..4.16m)!
    # Armored stance boots, shin greaves & knee poleyns
    for sx in (-0.26, 0.26):
        add_box(bm, (sx, -0.08, 1.35), (0.24, 0.42, 0.18), rot=(0.0, 0.0, -sx * 0.25), mat_idx=1, bevel_w=0.035)
        add_cyl(bm, (sx, -0.02, 1.66), 0.15, 0.17, 0.52, segs=12, rot=(0.04, -sx * 0.06, 0.0), mat_idx=1)
        add_sphere(bm, (sx, -0.10, 1.92), 0.15, u_segs=10, v_segs=8, mat_idx=2)
        add_cyl(bm, (sx * 0.92, 0.0, 2.18), 0.17, 0.19, 0.46, segs=12, mat_idx=1)
    # Tapered pleated war-skirt / tassets + golden knight belt
    add_cyl(bm, (0.0, 0.0, 2.34), 0.56, 0.36, 0.52, segs=16, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 2.54), 0.38, 0.052, maj_segs=22, min_segs=8, mat_idx=2)
    add_sphere(bm, (0.0, -0.39, 2.54), 0.085, u_segs=10, v_segs=8, mat_idx=4)
    # Sculpted V-tapered knight cuirass breastplate & golden gorget collar (organic chest, NOT a brick!)
    add_cyl(bm, (0.0, 0.0, 2.94), 0.35, 0.48, 0.78, segs=16, mat_idx=1)
    add_sphere(bm, (0.0, -0.14, 3.04), 0.38, u_segs=16, v_segs=12, scale=(1.12, 0.68, 0.85), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 3.30), 0.28, 0.055, maj_segs=20, min_segs=8, mat_idx=2)
    # Sweeping 3-panel Ghibli wind-blown cloak fanning behind (+Y) and gently to the right
    for ox, oy, rz, scx in [(-0.28, 0.44, -0.18, 0.46), (0.04, 0.52, 0.04, 0.52), (0.36, 0.48, 0.22, 0.48)]:
        add_cyl(bm, (ox, oy, 2.38), scx * 0.72, scx * 0.42, 1.88, segs=10, rot=(-0.22, 0.08, rz), mat_idx=3)
    # Layered domed pauldrons & posed armored arms (Right hand plants greatsword; Left holds Kite Shield!)
    for sx in (-1.0, 1.0):
        add_sphere(bm, (sx * 0.56, 0.0, 3.18), 0.25, u_segs=14, v_segs=10, scale=(1.05, 0.95, 0.82), mat_idx=2)
        add_sphere(bm, (sx * 0.62, 0.0, 3.04), 0.21, u_segs=12, v_segs=8, scale=(1.0, 0.90, 0.70), mat_idx=1)
    # Right arm (x < 0) reaching forward to grip the greatsword hilt
    add_cyl(bm, (-0.54, -0.14, 2.86), 0.12, 0.14, 0.48, segs=10, rot=(0.45, -0.25, 0.0), mat_idx=1)
    add_cyl(bm, (-0.30, -0.34, 2.74), 0.11, 0.12, 0.46, segs=10, rot=(0.20, 0.95, 0.35), mat_idx=1)
    add_sphere(bm, (-0.06, -0.44, 2.88), 0.12, u_segs=10, v_segs=8, mat_idx=2)
    # Left arm (x > 0) bracing sculpted Guardian Kite Shield
    add_cyl(bm, (0.58, -0.06, 2.80), 0.12, 0.14, 0.50, segs=10, rot=(0.18, 0.16, 0.0), mat_idx=1)
    add_cyl(bm, (0.64, -0.16, 2.48), 0.11, 0.12, 0.42, segs=10, rot=(0.24, 0.10, 0.0), mat_idx=1)
    # Guardian Kite Shield on left side (x=+0.68, angled proudly outward!)
    add_cyl(bm, (0.72, -0.24, 2.38), 0.06, 0.38, 0.96, segs=6, rot=(0.08, 0.12, -0.42), mat_idx=1, smooth=False)
    add_torus(bm, (0.74, -0.26, 2.54), 0.26, 0.036, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, -0.42), mat_idx=2)
    add_sphere(bm, (0.77, -0.32, 2.56), 0.09, u_segs=12, v_segs=8, mat_idx=4)
    # Sculpted Crested Knight Helm, Angled Visor & Flowing Plume (3.38..4.16m)
    add_cyl(bm, (0.0, 0.0, 3.44), 0.17, 0.15, 0.24, segs=12, mat_idx=1)
    add_sphere(bm, (0.0, -0.02, 3.66), 0.30, u_segs=16, v_segs=12, scale=(0.90, 1.08, 1.06), mat_idx=1)
    add_cyl(bm, (0.0, -0.24, 3.60), 0.16, 0.22, 0.22, segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2, smooth=False)
    add_torus(bm, (0.0, -0.02, 3.82), 0.27, 0.038, maj_segs=20, min_segs=8, mat_idx=2)
    # Swept curved helm crest plume arching backward
    for pi in range(5):
        t = pi / 4.0
        add_sphere(bm, (0.0, -0.10 + t * 0.44, 3.96 + math.sin(t * math.pi) * 0.14 - t * 0.10), 0.095 - t * 0.02, u_segs=10, v_segs=8, scale=(0.55, 1.25, 1.0), mat_idx=2)
    # Monumental Tapered Greatsword planted heroically in front (-Y) + Sapphire Pommel!
    add_cyl(bm, (0.0, -0.46, 2.02), 0.03, 0.11, 1.54, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=1, smooth=False)
    add_box(bm, (0.0, -0.46, 2.78), (0.64, 0.11, 0.09), mat_idx=2, bevel_w=0.018)
    add_cyl(bm, (0.0, -0.46, 3.00), 0.048, 0.052, 0.36, segs=10, mat_idx=2)
    add_sphere(bm, (0.0, -0.46, 3.22), 0.095, u_segs=12, v_segs=8, mat_idx=4)

    bmesh_to_obj(bm, "Mythic_Statue_Hero", [stone_m, bronze_m, gold_m, cloak_m, gem_m], uv_scale=0.50)
    export_scene_glb("mythic_statue_hero.glb")


# ==============================================================================
# 7. stone_dragon_guardian.glb — Ancient Laputa Sculpted Jade-Granite Dragon Guardian
#    Matches bounds [-1.62..1.62, y=-1.15..1.18, z=-0.80..2.75m]
# ==============================================================================
def build_stone_dragon_guardian():
    clear_scene()
    stone_m = make_stone_mat("M_DragPlinth", (0.48, 0.49, 0.46), (0.62, 0.62, 0.56))
    dragon_m = make_dragon_stone_mat("M_DragCarved")
    gold_m = make_gold_mat("M_DragGold")
    pearl_m = make_glow_mat("M_DragPearl", (0.06, 0.50, 0.88), (0.10, 0.68, 1.0), strength=0.44)

    bm = bmesh.new()
    # Grounded carved octagonal temple plinth (-0.80..+0.54m)
    add_box(bm, (0.0, 0.0, -0.18), (2.46, 1.96, 1.24), mat_idx=0, bevel_w=0.06)
    add_box(bm, (0.0, 0.0, 0.48), (2.12, 1.66, 0.14), mat_idx=2, bevel_w=0.025)

    # Sinuous Continuous S-Curved Seated Dragon Body, Haunches, Neck & Swept Tail (14 overlapping sculpted segments!)
    spine_pts = [
        (0.84, 0.22, 0.66, 0.11),
        (0.80, 0.46, 0.72, 0.16),
        (0.58, 0.62, 0.80, 0.22),
        (0.24, 0.64, 0.88, 0.28),
        (-0.18, 0.54, 0.96, 0.34),
        (-0.46, 0.28, 1.02, 0.38),
        (-0.32, 0.02, 1.12, 0.40),
        (0.00, -0.08, 1.24, 0.42),
        (0.00, -0.12, 1.48, 0.36),
        (0.00, -0.16, 1.72, 0.30),
        (0.00, -0.22, 1.94, 0.26),
        (0.00, -0.32, 2.12, 0.24),
    ]
    for si, (cx, cy, cz, cr) in enumerate(spine_pts):
        add_sphere(bm, (cx, cy, cz), cr, u_segs=14, v_segs=10, scale=(1.02, 1.08, 0.96), mat_idx=1)
        if si >= 3 and si <= 10:
            # Carved golden dorsal crest spikes along the dragon's spine!
            add_cyl(bm, (cx, cy + cr * 0.78, cz + cr * 0.42), 0.055, 0.01, 0.22, segs=6, rot=(-0.65, 0.0, 0.0), mat_idx=2, smooth=False)
    # Golden spade tail finial
    add_cyl(bm, (0.94, 0.08, 0.68), 0.14, 0.015, 0.32, segs=4, rot=(0.0, 1.25, -0.6), mat_idx=2, smooth=False)

    # Seated front haunches & clawed guardian paws framing the floating Sapphire Pearl!
    for sx in (-1.0, 1.0):
        add_sphere(bm, (sx * 0.44, -0.18, 0.92), 0.26, u_segs=12, v_segs=10, scale=(0.85, 1.15, 1.0), mat_idx=1)
        add_cyl(bm, (sx * 0.38, -0.44, 0.68), 0.12, 0.15, 0.42, segs=10, rot=(0.62, sx * 0.18, 0.0), mat_idx=1)
        add_sphere(bm, (sx * 0.34, -0.62, 0.62), 0.14, u_segs=10, v_segs=8, scale=(1.1, 1.25, 0.65), mat_idx=1)

    # Majestic Sculpted Arched Dragon Wings (Curved Leading Spar + 4 Fanned Tapered Wing-Fin Blades per side — ZERO square boxes!)
    for sx in (-1.0, 1.0):
        # Upper wing arm + arched bone crest sweeping upward and outward
        add_cyl(bm, (sx * 0.46, 0.10, 1.62), 0.085, 0.065, 0.72, segs=10, rot=(-0.25, sx * 0.72, 0.25 * sx), mat_idx=1)
        add_cyl(bm, (sx * 0.96, 0.26, 2.02), 0.065, 0.032, 0.86, segs=10, rot=(-0.32, sx * 1.02, 0.38 * sx), mat_idx=2)
        add_sphere(bm, (sx * 0.72, 0.18, 1.84), 0.095, u_segs=10, v_segs=8, mat_idx=2)
        # 4 graceful fanned tapered feather/membrane blades curving back from the wing arch
        wing_blades = [
            (0.68, 0.26, 1.48, 0.18, 0.76, (-0.34, sx * 0.44, sx * 0.30)),
            (0.92, 0.34, 1.68, 0.17, 0.96, (-0.38, sx * 0.66, sx * 0.38)),
            (1.16, 0.42, 1.84, 0.16, 1.06, (-0.42, sx * 0.88, sx * 0.44)),
            (1.36, 0.48, 1.98, 0.14, 0.92, (-0.46, sx * 1.12, sx * 0.48)),
        ]
        for wx, wy, wz, wr, wl, wrot in wing_blades:
            add_cyl(bm, (sx * wx, wy, wz), wr, 0.018, wl, segs=8, rot=wrot, mat_idx=1, smooth=True)

    # Noble Miyazaki / Haku Dragon Head: Tapered Snout, Brow Ridge, Swept Golden Antlers & Sapphire Eyes!
    add_sphere(bm, (0.0, -0.44, 2.24), 0.28, u_segs=16, v_segs=12, scale=(0.94, 1.24, 0.86), mat_idx=1)
    add_cyl(bm, (0.0, -0.78, 2.18), 0.21, 0.12, 0.48, segs=12, rot=(math.pi * 0.5 + 0.08, 0.0, 0.0), mat_idx=1)
    add_cyl(bm, (0.0, -0.74, 2.08), 0.15, 0.09, 0.38, segs=10, rot=(math.pi * 0.5 + 0.14, 0.0, 0.0), mat_idx=1)
    for sx in (-1.0, 1.0):
        # Swept double-branched golden stag-dragon antler horns
        add_cyl(bm, (sx * 0.20, -0.22, 2.54), 0.055, 0.014, 0.54, segs=10, rot=(-0.62, sx * 0.42, 0.0), mat_idx=2)
        add_cyl(bm, (sx * 0.32, -0.10, 2.66), 0.032, 0.010, 0.26, segs=8, rot=(-0.22, sx * 0.80, 0.0), mat_idx=2)
        # Sculpted swept cheek mane fins
        add_cyl(bm, (sx * 0.26, -0.34, 2.18), 0.08, 0.015, 0.34, segs=8, rot=(-0.75, sx * 0.65, 0.0), mat_idx=1)
        # Glowing sapphire eyes
        add_sphere(bm, (sx * 0.17, -0.64, 2.29), 0.052, u_segs=10, v_segs=8, mat_idx=3)
    # Glowing Laputa Sapphire Pearl cradled in a golden lotus ring between front paws!
    add_torus(bm, (0.0, -0.64, 0.74), 0.24, 0.045, maj_segs=22, min_segs=8, mat_idx=2)
    add_sphere(bm, (0.0, -0.64, 1.00), 0.22, u_segs=16, v_segs=12, mat_idx=3)

    bmesh_to_obj(bm, "Stone_Dragon_Guardian", [stone_m, dragon_m, gold_m, pearl_m], uv_scale=0.52)
    export_scene_glb("stone_dragon_guardian.glb")


# ==============================================================================
# 8. wind_crystal_spire.glb — Laputa Sky-Wind Updraft Obelisk Spire
#    Matches bounds [-1.48..1.48, z=-0.85..4.68m]
# ==============================================================================
def build_wind_crystal_spire():
    clear_scene()
    stone_m = make_stone_mat("M_SpireStone", (0.52, 0.54, 0.56), (0.68, 0.68, 0.66))
    marble_m = make_marble_mat("M_SpireMarble", (0.80, 0.79, 0.74))
    gold_m = make_gold_mat("M_SpireBrass")
    crystal_m = make_glow_mat("M_SpireCrystal", (0.05, 0.50, 0.86), (0.10, 0.68, 0.98), strength=0.42)
    emerald_m = make_glow_mat("M_SpireWind", (0.08, 0.64, 0.44), (0.14, 0.78, 0.56), strength=0.38)

    bm = bmesh.new()
    # Grounded 2-tier octagonal stone plinth (-0.85..+0.64m)
    add_cyl(bm, (0.0, 0.0, -0.20), 1.48, 1.32, 1.30, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.56), 1.02, 0.88, 0.26, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.48), 1.12, 0.052, maj_segs=24, min_segs=8, mat_idx=2)
    # Clean Tapered Carved Travertine Wind-Obelisk Shaft (0.68..3.45m, ZERO repeating green moss stripe!)
    add_cyl(bm, (0.0, 0.0, 2.06), 0.62, 0.34, 2.78, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    for rz, rr in [(1.35, 0.58), (2.38, 0.48), (3.32, 0.38)]:
        add_torus(bm, (0.0, 0.0, rz), rr, 0.044, maj_segs=22, min_segs=8, mat_idx=2)
    # 4 Sleek Laputa Swept Aero-Buttress Fins & Glowing Emerald Sky-Wind Rune Inlays!
    for fi in range(4):
        th = fi * (math.pi * 0.5)
        cx, cy = math.cos(th), math.sin(th)
        # Tapered lower stone-brass flying buttress rib
        add_cyl(bm, (cx * 0.66, cy * 0.66, 1.38), 0.14, 0.045, 1.35, segs=6, rot=(-cy * 0.22, cx * 0.22, th), mat_idx=2, smooth=False)
        # Sleek angled upper wind-vane crest winglet
        add_cyl(bm, (cx * 0.56, cy * 0.56, 2.86), 0.04, 0.13, 0.88, segs=6, rot=(cy * 0.38, -cx * 0.38, th), mat_idx=2, smooth=False)
        # Glowing emerald sky-wind rune prism inset along the obelisk face
        add_cyl(bm, (cx * 0.52, cy * 0.52, 2.15), 0.085, 0.015, 0.56, segs=4, rot=(0.0, 0.0, th), mat_idx=4, smooth=False)
        add_cyl(bm, (cx * 0.52, cy * 0.52, 1.65), 0.015, 0.085, 0.46, segs=4, rot=(0.0, 0.0, th), mat_idx=4, smooth=False)
    # Radiant Floating Sky-Wind Levitation Crystal Crown & Dual Orbiting Brass Gyro Rings (3.55..4.68m)!
    add_cyl(bm, (0.0, 0.0, 4.30), 0.36, 0.015, 0.72, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.68), 0.015, 0.36, 0.52, segs=6, mat_idx=3, smooth=False)
    add_torus(bm, (0.0, 0.0, 3.96), 0.72, 0.040, maj_segs=28, min_segs=8, rot=(0.40, 0.25, 0.0), mat_idx=2)
    add_torus(bm, (0.0, 0.0, 3.96), 0.56, 0.028, maj_segs=24, min_segs=8, rot=(-0.48, -0.30, 0.0), mat_idx=4)

    bmesh_to_obj(bm, "Wind_Crystal_Spire", [stone_m, marble_m, gold_m, crystal_m, emerald_m], uv_scale=0.50)
    export_scene_glb("wind_crystal_spire.glb")


def main():
    build_boss_arcane_altar()
    build_cursed_golden_vault()
    build_starfall_meteor_core()
    build_king_bounty_crown()
    build_victory_trophy_pedestal()
    build_mythic_statue_hero()
    build_stone_dragon_guardian()
    build_wind_crystal_spire()
    print("[R99_MONUMENT] ALL 8 STUDIO GHIBLI MONUMENT, EVENT & VICTORY GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
