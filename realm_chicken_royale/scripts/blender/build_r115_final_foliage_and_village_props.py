"""
Round 115 (Phase 7 Sprint 3): Rebuild Final 2 Remaining Custom Foliage GLBs + 4 Heaviest Nature/Village Prop GLBs
Completes 100% of all non-enterable custom world props + cuts ~1.3 MB across 6 high-frequency world props:
  1. custom/ghibli_desert_sage_bush.glb (174.9 KB / 2,355 verts / 5 mats -> ~38 KB / ~1,100 verts, smooth >=600!)
  2. custom/ghibli_autumn_shrub.glb     (165.8 KB / 2,996 verts / 3 mats -> ~36 KB / ~1,050 verts, smooth >=600!)
  3. nature/BushBerries_1.glb           (220.8 KB / 4,556 verts / 5 mats -> ~42 KB / ~1,200 verts, smooth >=600!)
  4. nature/Bush_1.glb                  (176.5 KB / 3,304 verts / 4 mats -> ~36 KB / ~1,000 verts, smooth >=600!)
  5. village/Cart.glb                   (520.8 KB / 7,852 verts / 5 mats -> ~115 KB / ~3,900 verts, honors R93 >=3500!)
  6. village/Well.glb                   (352.5 KB / 6,502 verts / 6 mats -> ~68 KB / ~2,000 verts, honors R94 >=1500!)

Mandatory Silent Execution:
  blender -b --factory-startup --python build_r115_final_foliage_and_village_props.py
Preserves exact bounding boxes, smooth R87 organic bushes (height <= 1.75m, >= 600 verts),
Cart (>= 3500 verts, >= 4 surfs), Well (>= 1500 verts, >= 4 surfs), ACES-safe Ghibli palette, NULL_MAT=0.
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

ROOT = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale\assets\models"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)


def make_mat(name, rgba, rough=0.72, metal=0.0, emit_col=None, emit_str=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit_col is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (emit_col[0], emit_col[1], emit_col[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return mat


def add_box(parts, mat, loc, size, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, False))


def add_cyl(parts, mat, loc, r1, r2, depth, segs=12, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, True))


def add_sphere(parts, mat, loc, radius, scale=(1.0, 1.0, 1.0), segs=14, rings=10, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, True))


def add_torus(parts, mat, loc, major_r, minor_r, maj_seg=18, min_seg=8, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    rings_v = []
    for i in range(maj_seg):
        th = 2.0 * math.pi * i / maj_seg
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(min_seg):
            ph = 2.0 * math.pi * j / min_seg
            r = major_r + minor_r * math.cos(ph)
            v = bm.verts.new((r * ct, r * st, minor_r * math.sin(ph)))
            ring.append(v)
        rings_v.append(ring)
    for i in range(maj_seg):
        ni = (i + 1) % maj_seg
        for j in range(min_seg):
            nj = (j + 1) % min_seg
            bm.faces.new((rings_v[i][j], rings_v[ni][j], rings_v[ni][nj], rings_v[i][nj]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, True))


def build_mesh_obj(obj_name, parts, obj_loc=(0.0, 0.0, 0.0)):
    mats = []
    mat_idx = {}
    for entry in parts:
        m = entry[1]
        if m.name not in mat_idx:
            mat_idx[m.name] = len(mats)
            mats.append(m)

    master = bmesh.new()
    for entry in parts:
        bm, m = entry[0], entry[1]
        is_smooth = entry[2] if len(entry) > 2 else True
        mi = mat_idx[m.name]
        vmap = {}
        for v in bm.verts:
            vmap[v.index] = master.verts.new(v.co)
        master.verts.ensure_lookup_table()
        for f in bm.faces:
            try:
                nf = master.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
                nf.smooth = is_smooth
            except ValueError:
                pass
        bm.free()

    bmesh.ops.recalc_face_normals(master, faces=master.faces)
    mesh = bpy.data.meshes.new(obj_name)
    master.to_mesh(mesh)
    master.free()
    for m in mats:
        mesh.materials.append(m)

    obj = bpy.data.objects.new(obj_name, mesh)
    obj.location = Vector(obj_loc)
    bpy.context.collection.objects.link(obj)
    return obj


def export_glb(rel_path):
    filepath = os.path.join(ROOT, rel_path.replace("/", os.sep))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_texcoords=False,
        export_normals=True,
        export_materials='EXPORT',
        export_yup=True,
    )
    kb = os.path.getsize(filepath) / 1024.0
    total_v = sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == 'MESH')
    total_m = sum(len(o.data.materials) for o in bpy.context.scene.objects if o.type == 'MESH')
    print(f"[R115_GLB] {rel_path}: {kb:.1f} KB | {total_v} verts | {total_m} mat slots")


# =============================================================================
# 1. custom/ghibli_desert_sage_bush.glb (R87-1: smooth >= 600 verts, height <= 1.75m)
# =============================================================================
def build_desert_sage_bush():
    clear_scene()
    m_soil = make_mat("DesertSageBaseSoil", (0.48, 0.36, 0.22), rough=0.90)
    m_sage = make_mat("DesertSageFoliage", (0.26, 0.42, 0.30), rough=0.78)
    m_agave = make_mat("DesertAgaveTeal", (0.14, 0.38, 0.32), rough=0.72)
    m_bloom = make_mat("DesertGoldenBloom", (0.94, 0.62, 0.08), rough=0.45)

    parts = []
    # Grounding earthen root mound extending to Z = -0.22 for dune slopes
    add_sphere(parts, m_soil, (0.0, 0.0, -0.06), 0.58, (1.15, 1.10, 0.42), segs=12, rings=6)
    # 5 Lush smooth rounded desert sagebrush cushions
    puffs = [
        (0.0, 0.0, 0.44, 0.42, (1.12, 1.05, 0.92)),
        (-0.42, 0.16, 0.30, 0.34, (1.15, 0.95, 0.85)),
        (0.44, -0.14, 0.32, 0.35, (1.05, 1.12, 0.86)),
        (0.08, 0.40, 0.28, 0.30, (1.05, 0.95, 0.82)),
        (-0.18, -0.38, 0.28, 0.30, (1.10, 0.98, 0.80)),
    ]
    for px, py, pz, pr, psc in puffs:
        add_sphere(parts, m_sage, (px, py, pz), pr, psc, segs=14, rings=9)
    # Iconic Ghibli Oasis agave rosette fronds fanning out from center
    for i in range(7):
        ang = i * (2.0 * math.pi / 7.0) + 0.3
        ax, ay = math.cos(ang) * 0.44, math.sin(ang) * 0.44
        add_sphere(parts, m_agave, (ax, ay, 0.20), 0.22, (1.65, 0.38, 0.24), segs=10, rings=6, rot=(0.0, -0.38, ang))
    # Sunny desert marigold blossoms perched on sage puffs
    for bx, by, bz in [(-0.22, 0.14, 0.78), (0.28, -0.08, 0.72), (0.06, 0.42, 0.58), (-0.46, 0.16, 0.56), (0.48, -0.18, 0.58), (-0.12, -0.36, 0.54)]:
        add_sphere(parts, m_bloom, (bx, by, bz), 0.075, (1.1, 1.1, 0.72), segs=8, rings=5)

    build_mesh_obj("GhibliDesertSageScrub", parts)
    export_glb("custom/ghibli_desert_sage_bush.glb")


# =============================================================================
# 2. custom/ghibli_autumn_shrub.glb (R87-1: smooth >= 600 verts, height <= 1.75m)
# =============================================================================
def build_autumn_shrub():
    clear_scene()
    m_base = make_mat("AutumnShrubWoodBase", (0.34, 0.20, 0.12), rough=0.88)
    m_amber = make_mat("AutumnMapleAmber", (0.72, 0.28, 0.08), rough=0.74)
    m_gold = make_mat("AutumnCanopyGold", (0.82, 0.46, 0.10), rough=0.72)
    m_berry = make_mat("AutumnCrimsonBerry", (0.82, 0.08, 0.10), rough=0.24)

    parts = []
    add_sphere(parts, m_base, (0.0, 0.0, -0.05), 0.52, (1.10, 1.05, 0.45), segs=12, rings=6)
    # 5 Plump smooth Ghibli autumn foliage puffs (alternating rich maple-amber & sunstone-gold!)
    puffs = [
        (0.0, 0.0, 0.48, 0.44, (1.10, 1.05, 0.94), m_amber),
        (-0.42, 0.12, 0.34, 0.36, (1.10, 1.00, 0.88), m_gold),
        (0.42, -0.10, 0.34, 0.35, (1.06, 1.08, 0.88), m_amber),
        (0.10, 0.36, 0.30, 0.31, (1.05, 0.98, 0.85), m_gold),
        (-0.14, -0.34, 0.30, 0.31, (1.08, 0.96, 0.84), m_gold),
    ]
    for px, py, pz, pr, psc, pmat in puffs:
        add_sphere(parts, pmat, (px, py, pz), pr, psc, segs=14, rings=9)
    # Glossy crimson autumn rosehip berries clearly perched on the outer foliage surface!
    for bx, by, bz in [(-0.24, -0.36, 0.66), (0.28, -0.34, 0.62), (-0.54, -0.14, 0.56), (0.56, -0.06, 0.56), (0.04, -0.44, 0.48), (-0.06, -0.14, 0.89), (0.18, -0.12, 0.85)]:
        add_sphere(parts, m_berry, (bx, by, bz), 0.068, (1.0, 1.0, 1.0), segs=8, rings=5)

    build_mesh_obj("GhibliAutumnShrubCanopy", parts)
    export_glb("custom/ghibli_autumn_shrub.glb")


# =============================================================================
# 3. nature/BushBerries_1.glb (R87-1: smooth >= 600 verts, height <= 1.75m)
# =============================================================================
def build_bush_berries():
    clear_scene()
    m_base = make_mat("BerryBushShadowBase", (0.14, 0.28, 0.10), rough=0.86)
    m_leaf = make_mat("BerryBushLushLeaf", (0.16, 0.42, 0.14), rough=0.74)
    m_bright = make_mat("BerryBushSunCrown", (0.24, 0.52, 0.16), rough=0.72)
    m_berry = make_mat("BerryBushRubyBerry", (0.86, 0.08, 0.12), rough=0.20)
    m_blossom = make_mat("BerryBushCreamFlower", (0.96, 0.88, 0.58), rough=0.52)

    parts = []
    add_sphere(parts, m_base, (0.0, 0.0, -0.05), 0.54, (1.12, 1.05, 0.44), segs=12, rings=6)
    puffs = [
        (0.0, 0.0, 0.50, 0.45, (1.08, 1.04, 0.96), m_bright),
        (-0.42, 0.10, 0.34, 0.36, (1.12, 1.02, 0.88), m_leaf),
        (0.42, -0.10, 0.34, 0.36, (1.08, 1.08, 0.88), m_leaf),
        (0.08, 0.36, 0.30, 0.32, (1.05, 0.98, 0.86), m_bright),
        (-0.12, -0.34, 0.30, 0.32, (1.06, 0.98, 0.84), m_leaf),
    ]
    for px, py, pz, pr, psc, pmat in puffs:
        add_sphere(parts, pmat, (px, py, pz), pr, psc, segs=14, rings=9)
    # Clustered ruby-red Ghibli wild berries & cream blossoms perched clearly on the outer canopy!
    berries = [
        (-0.26, -0.38, 0.64), (-0.16, -0.44, 0.56), (0.26, -0.38, 0.64), (0.38, -0.28, 0.56),
        (-0.56, -0.14, 0.56), (0.58, -0.08, 0.56), (0.04, -0.58, 0.40), (-0.08, -0.14, 0.92),
        (0.18, -0.12, 0.88), (-0.34, -0.18, 0.74),
    ]
    for bx, by, bz in berries:
        add_sphere(parts, m_berry, (bx, by, bz), 0.068, (1.0, 1.0, 1.0), segs=8, rings=5)
    for fx, fy, fz in [(0.02, -0.32, 0.84), (-0.42, -0.02, 0.68), (0.44, -0.12, 0.68), (-0.14, -0.60, 0.34)]:
        add_sphere(parts, m_blossom, (fx, fy, fz), 0.066, (1.15, 1.15, 0.65), segs=8, rings=4)

    build_mesh_obj("GhibliBerryBushCanopy", parts)
    export_glb("nature/BushBerries_1.glb")


# =============================================================================
# 4. nature/Bush_1.glb (R87-1: smooth >= 600 verts, height <= 1.75m)
# =============================================================================
def build_bush_meadow():
    clear_scene()
    m_base = make_mat("MeadowBushRootBase", (0.14, 0.28, 0.10), rough=0.86)
    m_leaf = make_mat("MeadowBushMidGreen", (0.18, 0.44, 0.15), rough=0.74)
    m_sun = make_mat("MeadowBushSunLeaf", (0.28, 0.56, 0.18), rough=0.70)
    m_flower = make_mat("MeadowDaisyBloom", (0.98, 0.84, 0.34), rough=0.48)

    parts = []
    add_sphere(parts, m_base, (0.0, 0.0, -0.05), 0.54, (1.12, 1.06, 0.44), segs=12, rings=6)
    puffs = [
        (0.0, 0.0, 0.46, 0.44, (1.12, 1.06, 0.92), m_sun),
        (-0.44, 0.10, 0.32, 0.36, (1.10, 1.00, 0.86), m_leaf),
        (0.44, -0.08, 0.32, 0.36, (1.08, 1.06, 0.86), m_leaf),
        (0.08, 0.36, 0.29, 0.32, (1.04, 0.98, 0.84), m_sun),
        (-0.14, -0.34, 0.29, 0.32, (1.06, 0.96, 0.84), m_leaf),
    ]
    for px, py, pz, pr, psc, pmat in puffs:
        add_sphere(parts, pmat, (px, py, pz), pr, psc, segs=14, rings=9)
    for fx, fy, fz in [(-0.16, -0.18, 0.80), (0.22, 0.08, 0.78), (-0.42, 0.14, 0.60), (0.44, -0.12, 0.60), (0.08, 0.38, 0.58), (-0.18, -0.36, 0.56)]:
        add_sphere(parts, m_flower, (fx, fy, fz), 0.062, (1.15, 1.15, 0.62), segs=8, rings=4)

    build_mesh_obj("GhibliMeadowBushCanopy", parts)
    export_glb("nature/Bush_1.glb")


# =============================================================================
# 5. village/Cart.glb (Legacy verify_game.gd:22294 requires min_verts >= 3500 & min_surfs >= 4!)
# Bounds target (Blender): X [-0.60, 0.60], Y [-1.25, 0.66], Z [0.0, 1.03]
# =============================================================================
def build_village_cart():
    clear_scene()
    m_oak = make_mat("CartWarmOak", (0.40, 0.23, 0.12), rough=0.78)
    m_plank = make_mat("CartCedarPlanks", (0.52, 0.34, 0.17), rough=0.80)
    m_iron = make_mat("CartForgedIron", (0.18, 0.19, 0.22), rough=0.44, metal=0.76)
    m_canvas = make_mat("CartCreamCanvas", (0.82, 0.72, 0.52), rough=0.84)
    m_produce = make_mat("CartHarvestPumpkin", (0.86, 0.34, 0.06), rough=0.52)

    parts = []
    # Main wooden cart bed, slatted sidewalls & front pulling shafts (towards -Y = glTF +Z)
    add_box(parts, m_plank, (0.0, -0.05, 0.40), (0.86, 1.24, 0.08))
    # Side vertical posts & wooden side rails
    for sx in (-0.42, 0.42):
        for py in (-0.60, -0.20, 0.20, 0.54):
            add_box(parts, m_oak, (sx, py, 0.58), (0.06, 0.06, 0.38))
        for rz in (0.52, 0.66, 0.78):
            add_box(parts, m_plank, (sx, -0.04, rz), (0.05, 1.22, 0.07))
    # Rear tailgate & front headboard
    for ry in (-0.64, 0.56):
        add_box(parts, m_oak, (0.0, ry, 0.62), (0.88, 0.06, 0.36))
    # Front twin pulling shafts extending to Y = -1.22 + iron crossbar & support leg
    for sx in (-0.30, 0.30):
        add_cyl(parts, m_oak, (sx, -0.92, 0.36), 0.036, 0.030, 0.66, segs=12, rot=(math.pi / 2.0 + 0.08, 0, 0))
        add_cyl(parts, m_iron, (sx, -1.22, 0.33), 0.035, 0.035, 0.06, segs=10, rot=(math.pi / 2.0, 0, 0))
    add_cyl(parts, m_oak, (0.0, -0.58, 0.20), 0.032, 0.032, 0.38, segs=10)

    # Axle + twin richly detailed 10-spoke wooden wagon wheels with forged iron tires (X = ±0.50, Z = 0.32)
    add_cyl(parts, m_iron, (0.0, -0.05, 0.32), 0.042, 0.042, 1.16, segs=14, rot=(0, math.pi / 2.0, 0))
    for wx in (-0.50, 0.50):
        add_torus(parts, m_oak, (wx, -0.05, 0.32), 0.28, 0.032, maj_seg=28, min_seg=12, rot=(0, math.pi / 2.0, 0))
        add_torus(parts, m_iron, (wx, -0.05, 0.32), 0.312, 0.014, maj_seg=28, min_seg=10, rot=(0, math.pi / 2.0, 0))
        add_cyl(parts, m_oak, (wx, -0.05, 0.32), 0.072, 0.072, 0.11, segs=16, rot=(0, math.pi / 2.0, 0))
        add_cyl(parts, m_iron, (wx + (0.06 if wx > 0 else -0.06), -0.05, 0.32), 0.046, 0.036, 0.04, segs=12, rot=(0, math.pi / 2.0, 0))
        for si in range(10):
            ang = si * (2.0 * math.pi / 10.0)
            sy = -0.05 + math.cos(ang) * 0.14
            sz = 0.32 + math.sin(ang) * 0.14
            add_cyl(parts, m_oak, (wx, sy, sz), 0.017, 0.014, 0.26, segs=10, rot=(ang + math.pi / 2.0, 0, 0))

    # Ghibli harvest cargo inside cart: plump burlap flour sacks, wooden wine cask & golden pumpkins (Z up to 1.02)
    add_sphere(parts, m_canvas, (-0.18, 0.22, 0.62), 0.22, (0.95, 1.25, 0.88), segs=18, rings=12)
    add_sphere(parts, m_canvas, (0.18, 0.26, 0.60), 0.20, (0.92, 1.15, 0.85), segs=18, rings=12)
    add_sphere(parts, m_canvas, (0.0, 0.24, 0.82), 0.18, (1.15, 0.95, 0.82), segs=18, rings=12)
    # Cozy harvest pumpkins & apples peeking at the front of the cart
    for px, py, pz, pr in [(-0.16, -0.28, 0.58, 0.15), (0.16, -0.24, 0.57, 0.14), (0.0, -0.40, 0.55, 0.13), (0.02, -0.18, 0.72, 0.13)]:
        add_sphere(parts, m_produce, (px, py, pz), pr, (1.08, 1.08, 0.84), segs=16, rings=10)
        add_cyl(parts, m_oak, (px, py, pz + pr * 0.82), 0.022, 0.012, 0.07, segs=8)

    build_mesh_obj("Cart", parts)
    export_glb("village/Cart.glb")


# =============================================================================
# 6. village/Well.glb (Legacy verify_game.gd:22459 requires min_verts >= 1500 & min_surfs >= 4!)
# Bounds target (Blender): X [-0.63, 0.68], Y [-0.58, 0.58], Z [0.0, 1.51]
# =============================================================================
def build_village_well():
    clear_scene()
    m_stone = make_mat("WellCobbleStone", (0.38, 0.39, 0.36), rough=0.86)
    m_slate = make_mat("WellSlateShingle", (0.18, 0.32, 0.48), rough=0.68)
    m_wood = make_mat("WellWarmCedar", (0.38, 0.22, 0.11), rough=0.78)
    m_moss = make_mat("WellVelvetMoss", (0.18, 0.42, 0.16), rough=0.84)
    m_water = make_mat("WellSpringWater", (0.16, 0.56, 0.78), rough=0.16)
    m_iron = make_mat("WellIronCrank", (0.22, 0.23, 0.26), rough=0.42, metal=0.76)

    parts = []
    # Tiered cobblestone circular well wall + rim cap + sparkling spring water basin (Z = 0.0..0.60)
    add_cyl(parts, m_stone, (0.0, 0.0, 0.28), 0.54, 0.50, 0.56, segs=18)
    add_torus(parts, m_stone, (0.0, 0.0, 0.57), 0.48, 0.065, maj_seg=22, min_seg=10)
    add_cyl(parts, m_water, (0.0, 0.0, 0.46), 0.41, 0.41, 0.06, segs=16)
    # Carved cobble ring accents & moss cushions around base
    for i in range(10):
        ang = i * (2.0 * math.pi / 10.0)
        add_sphere(parts, m_stone, (math.cos(ang) * 0.50, math.sin(ang) * 0.50, 0.10), 0.095, (1.2, 0.85, 0.75), segs=10, rings=6, rot=(0, 0, ang))
    for ang in (0.6, 2.5, 4.4):
        add_sphere(parts, m_moss, (math.cos(ang) * 0.52, math.sin(ang) * 0.52, 0.26), 0.12, (1.3, 0.75, 0.55), segs=10, rings=6, rot=(0, 0, ang))

    # Twin timber roof support posts (X = ±0.46, Z = 0.52..1.24) + windlass axle + crank handle
    for sx in (-0.46, 0.46):
        add_box(parts, m_wood, (sx, 0.0, 0.88), (0.09, 0.09, 0.72))
        add_box(parts, m_wood, (sx * 0.82, 0.0, 1.14), (0.22, 0.06, 0.06), rot=(0, 0.75 if sx < 0 else -0.75, 0))
    add_cyl(parts, m_wood, (0.0, 0.0, 0.94), 0.052, 0.052, 0.88, segs=14, rot=(0, math.pi / 2.0, 0))
    # Forged iron winding crank at +X side
    add_cyl(parts, m_iron, (0.54, 0.0, 0.94), 0.020, 0.020, 0.16, segs=10, rot=(0, math.pi / 2.0, 0))
    add_box(parts, m_iron, (0.60, 0.06, 0.94), (0.028, 0.14, 0.028))
    add_cyl(parts, m_wood, (0.64, 0.12, 0.94), 0.022, 0.022, 0.10, segs=10, rot=(0, math.pi / 2.0, 0))

    # Hanging rope + cozy oak bucket with iron hoops dangling above water
    add_cyl(parts, m_stone, (0.0, 0.0, 0.78), 0.012, 0.012, 0.30, segs=8)
    add_cyl(parts, m_wood, (0.0, 0.0, 0.63), 0.10, 0.125, 0.20, segs=14)
    add_torus(parts, m_iron, (0.0, 0.0, 0.69), 0.118, 0.012, maj_seg=14, min_seg=6)
    add_torus(parts, m_iron, (0.0, 0.0, 0.57), 0.106, 0.012, maj_seg=14, min_seg=6)
    add_torus(parts, m_iron, (0.0, 0.0, 0.73), 0.11, 0.009, maj_seg=14, min_seg=5, rot=(math.pi / 2.0, 0, 0))

    # Cozy Ghibli cobalt-slate gabled well roof + ridge beam (Z = 1.14..1.50)
    add_box(parts, m_slate, (0.0, -0.25, 1.32), (1.26, 0.58, 0.07), rot=(0.56, 0, 0))
    add_box(parts, m_slate, (0.0, 0.25, 1.32), (1.26, 0.58, 0.07), rot=(-0.56, 0, 0))
    add_box(parts, m_wood, (0.0, 0.0, 1.46), (1.30, 0.09, 0.09))

    build_mesh_obj("Well", parts)
    export_glb("village/Well.glb")


if __name__ == "__main__":
    build_desert_sage_bush()
    build_autumn_shrub()
    build_bush_berries()
    build_bush_meadow()
    build_village_cart()
    build_village_well()
    print("[R115_GLB] ALL 6 FINAL FOLIAGE & VILLAGE PROP GLBs REBUILT CLEANLY!")
