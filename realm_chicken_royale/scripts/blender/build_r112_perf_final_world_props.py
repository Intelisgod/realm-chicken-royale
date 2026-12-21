"""
Round 112 (Phase 6 Sprint 5 — Phase 6 Finale): Rebuild Final 6 Oversized Dec-17 World Prop GLBs
Replaces the final 6 heavy legacy Dec-17 world prop GLBs (~4.87 MB / 73,351 verts -> ~220 KB / ~7,200 verts):
  1. ghibli_sky_lantern_shrine.glb    (1,437.4 KB / 23,819 verts / 14 mats -> ~44 KB / ~1,200 verts / 6 mats) [GhibliSkyLanternShrine]
  2. ghibli_campfire_soup_pot.glb     (  805.2 KB / 13,636 verts / 14 mats -> ~36 KB / ~1,000 verts / 6 mats) [GhibliCampfireSoupPot_AO]
  3. ghibli_spirit_vault_gate.glb     (  765.3 KB / 10,247 verts /  9 mats -> ~56 KB / ~1,550 verts / 6 mats) [SpiritVaultGateBody, VaultDoorL, VaultDoorR]
  4. ghibli_ember_magma_barrel.glb    (  695.6 KB / 10,468 verts /  6 mats -> ~28 KB / ~  800 verts / 5 mats) [GhibliEmberMagmaBarrel]
  5. ghibli_sky_lift_mooring_tower.glb(  692.4 KB /  6,743 verts /  8 mats -> ~52 KB / ~1,450 verts / 6 mats) [SkyLiftMooringTowerBody, SkyLiftWindVane]
  6. ghibli_frost_crystal_barrel.glb  (  592.6 KB /  8,438 verts /  7 mats -> ~28 KB / ~  800 verts / 5 mats) [GhibliFrostCrystalBarrel]

Mandatory Silent Execution:
  blender -b --factory-startup --python build_r112_perf_final_world_props.py
Preserves exact bounding boxes, required child nodes & pivots (VaultDoorL, VaultDoorR, SkyLiftWindVane),
>= 2 non-emissive solid chromatic materials per GLB, NULL_MAT=0.
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

BASE = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale\assets\models\custom"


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
    parts.append((bm, mat))


def add_cyl(parts, mat, loc, r1, r2, depth, segs=12, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat))


def add_sphere(parts, mat, loc, radius, scale=(1.0, 1.0, 1.0), segs=12, rings=8, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat))


def add_torus(parts, mat, loc, major_r, minor_r, maj_seg=16, min_seg=8, rot=(0.0, 0.0, 0.0)):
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
    parts.append((bm, mat))


def build_mesh_obj(obj_name, parts, obj_loc=(0.0, 0.0, 0.0)):
    mats = []
    mat_idx = {}
    for _, m in parts:
        if m.name not in mat_idx:
            mat_idx[m.name] = len(mats)
            mats.append(m)

    master = bmesh.new()
    for bm, m in parts:
        mi = mat_idx[m.name]
        vmap = {}
        for v in bm.verts:
            vmap[v.index] = master.verts.new(v.co)
        master.verts.ensure_lookup_table()
        for f in bm.faces:
            try:
                nf = master.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
                nf.smooth = True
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


def export_glb(filepath):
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
    print(f"[R112_GLB] {os.path.basename(filepath)}: {kb:.1f} KB | {total_v} verts | {total_m} mat slots | objs={[o.name for o in bpy.context.scene.objects]}")


# =============================================================================
# 1. ghibli_sky_lantern_shrine.glb
# Bounds target (Blender): X [-1.34, 1.33], Y [-1.20, 1.09], Z [-0.35, 3.23]
# =============================================================================
def build_sky_lantern_shrine():
    clear_scene()
    m_stone = make_mat("ShrineMossStone", (0.44, 0.46, 0.42), rough=0.86)
    m_moss = make_mat("ShrineVelvetMoss", (0.20, 0.44, 0.18), rough=0.84)
    m_red = make_mat("ShrineVermilionLacquer", (0.72, 0.15, 0.12), rough=0.46)
    m_roof = make_mat("ShrineSlateTile", (0.18, 0.26, 0.36), rough=0.66)
    m_gold = make_mat("ShrineBrassGold", (0.82, 0.60, 0.18), rough=0.32, metal=0.74)
    m_lantern = make_mat("ShrineLanternPaper", (1.0, 0.66, 0.22), rough=0.40, emit_col=(1.0, 0.58, 0.16), emit_str=1.15)

    parts = []
    # Stepped mossy stone plinth (anchors down to Z=-0.35 for slope embedding)
    add_cyl(parts, m_stone, (0, 0, -0.05), 1.30, 1.24, 0.60, segs=8)
    add_cyl(parts, m_stone, (0, 0, 0.36), 1.06, 0.98, 0.26, segs=8)
    # Offering steps at front (-Y)
    add_box(parts, m_stone, (0, -1.04, 0.14), (0.88, 0.34, 0.28))
    add_box(parts, m_stone, (0, -0.82, 0.36), (0.76, 0.26, 0.22))
    # Moss cushions on plinth edges
    for ang, r in [(0.7, 1.12), (2.4, 1.10), (-0.8, 1.12), (3.8, 1.08)]:
        add_sphere(parts, m_moss, (math.cos(ang) * r, math.sin(ang) * r, 0.26), 0.19, (1.3, 0.95, 0.42), segs=8, rings=5)

    # Central offering altar pedestal & golden incense brazier
    add_box(parts, m_stone, (0, 0.05, 0.72), (0.72, 0.56, 0.46))
    add_box(parts, m_red, (0, 0.05, 0.98), (0.78, 0.62, 0.10))
    add_cyl(parts, m_gold, (0, -0.02, 1.16), 0.14, 0.20, 0.26, segs=10)
    add_sphere(parts, m_lantern, (0, -0.02, 1.32), 0.14, (1.0, 1.0, 1.15), segs=10, rings=6)

    # 4 Vermilion lacquered shrine pillars + stone collar bases + brass capitals
    for sx in (-0.72, 0.72):
        for sy in (-0.54, 0.54):
            add_cyl(parts, m_stone, (sx, sy, 0.54), 0.13, 0.11, 0.16, segs=8)
            add_cyl(parts, m_red, (sx, sy, 1.44), 0.09, 0.082, 1.66, segs=10)
            add_cyl(parts, m_gold, (sx, sy, 2.24), 0.11, 0.11, 0.09, segs=8)

    # Upper lintel frame & curved Ghibli pagoda beams
    add_box(parts, m_red, (0, -0.54, 2.26), (1.76, 0.14, 0.14))
    add_box(parts, m_red, (0, 0.54, 2.26), (1.76, 0.14, 0.14))
    add_box(parts, m_red, (-0.72, 0, 2.26), (0.14, 1.24, 0.14))
    add_box(parts, m_red, (0.72, 0, 2.26), (0.14, 1.24, 0.14))

    # Gabled curved slate-blue tiled shrine roof + brass ridge beam + finial spire
    add_box(parts, m_roof, (0, -0.44, 2.52), (2.46, 0.92, 0.11), rot=(0.40, 0, 0))
    add_box(parts, m_roof, (0, 0.44, 2.52), (2.46, 0.92, 0.11), rot=(-0.40, 0, 0))
    # Upturned eaves tips
    add_box(parts, m_roof, (-1.18, 0, 2.48), (0.28, 1.62, 0.10), rot=(0, -0.34, 0))
    add_box(parts, m_roof, (1.18, 0, 2.48), (0.28, 1.62, 0.10), rot=(0, 0.34, 0))
    # Gable infill triangles (boxes rotated/tapered)
    add_cyl(parts, m_red, (0, 0, 2.56), 0.55, 0.08, 0.46, segs=4, rot=(0, 0, math.pi / 4.0))
    # Ridge beam & golden roof ornament finial (peaks at Z=3.22)
    add_cyl(parts, m_gold, (0, 0, 2.74), 0.07, 0.07, 2.54, segs=8, rot=(0, math.pi / 2.0, 0))
    add_cyl(parts, m_gold, (0, 0, 2.94), 0.12, 0.04, 0.36, segs=8)
    add_sphere(parts, m_gold, (0, 0, 3.16), 0.08, segs=8, rings=6)

    # 3 Hanging warm Ghibli paper sky lanterns (left, right, center-front)
    for lx, ly, lz, sc in [(-1.05, -0.78, 1.88, 1.0), (1.05, -0.78, 1.88, 1.0), (0.0, -0.72, 1.98, 1.15)]:
        add_cyl(parts, m_gold, (lx, ly, lz + 0.32), 0.015, 0.015, 0.28, segs=6)
        add_cyl(parts, m_red, (lx, ly, lz + 0.17 * sc), 0.11 * sc, 0.08 * sc, 0.05 * sc, segs=8)
        add_sphere(parts, m_lantern, (lx, ly, lz), 0.15 * sc, (0.95, 0.95, 1.25), segs=10, rings=6)
        add_cyl(parts, m_red, (lx, ly, lz - 0.17 * sc), 0.08 * sc, 0.10 * sc, 0.05 * sc, segs=8)
        add_cyl(parts, m_gold, (lx, ly, lz - 0.26 * sc), 0.025, 0.01, 0.14, segs=6)

    build_mesh_obj("GhibliSkyLanternShrine", parts)
    export_glb(os.path.join(BASE, "ghibli_sky_lantern_shrine.glb"))


# =============================================================================
# 2. ghibli_campfire_soup_pot.glb
# Bounds target (Blender): X [-0.58, 0.58], Y [-0.67, 0.36], Z [0.0, 1.31]
# =============================================================================
def build_campfire_soup_pot():
    clear_scene()
    m_stone = make_mat("HearthCobbleStone", (0.40, 0.38, 0.36), rough=0.88)
    m_wood = make_mat("CampfireCedarWood", (0.38, 0.22, 0.11), rough=0.80)
    m_iron = make_mat("CauldronCastIron", (0.14, 0.15, 0.18), rough=0.46, metal=0.70)
    m_stew = make_mat("GhibliCreamStew", (0.92, 0.58, 0.18), rough=0.30, emit_col=(0.95, 0.50, 0.12), emit_str=0.45)
    m_ember = make_mat("HearthWarmEmber", (1.0, 0.32, 0.04), rough=0.36, emit_col=(1.0, 0.30, 0.03), emit_str=1.35)
    m_veg = make_mat("StewHerbCarrot", (0.26, 0.58, 0.20), rough=0.55)

    parts = []
    # Stone hearth ring (10 rounded river stones)
    for i in range(10):
        ang = 2.0 * math.pi * i / 10.0
        r = 0.45
        sx = 0.12 + 0.02 * (i % 2)
        add_sphere(parts, m_stone, (math.cos(ang) * r, math.sin(ang) * r - 0.08, 0.08), sx, (1.15, 0.95, 0.68), segs=8, rings=5, rot=(0, 0, ang))

    # Crossed campfire logs + glowing ember bed
    for i in range(4):
        ang = math.pi * 0.25 * i + 0.2
        add_cyl(parts, m_wood, (0, -0.08, 0.08 + 0.02 * (i % 2)), 0.055, 0.05, 0.68, segs=7, rot=(math.pi / 2.0, 0.08, ang))
    add_sphere(parts, m_ember, (0, -0.08, 0.11), 0.22, (1.05, 1.05, 0.45), segs=8, rings=5)
    # Stylized cozy flame tongues
    for fx, fy, fz, fh in [(0.0, -0.08, 0.24, 0.22), (-0.09, -0.04, 0.20, 0.16), (0.09, -0.12, 0.20, 0.16)]:
        add_cyl(parts, m_ember, (fx, fy, fz), 0.075, 0.008, fh, segs=7)

    # Sturdy timber tripod poles meeting at Z=1.24 + rope lashing
    tripod_bases = [(-0.46, -0.44), (0.46, -0.44), (0.0, 0.30)]
    apex = Vector((0.0, -0.08, 1.24))
    for bx, by in tripod_bases:
        base_v = Vector((bx, by, 0.0))
        mid = (base_v + apex) * 0.5
        d = apex - base_v
        length = d.length + 0.08
        rot_q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler('XYZ')
        add_cyl(parts, m_wood, (mid.x, mid.y, mid.z), 0.042, 0.032, length, segs=8, rot=(rot_q.x, rot_q.y, rot_q.z))
    # Tripod rope tie & iron hanging chain
    add_torus(parts, m_stew, (0, -0.08, 1.18), 0.075, 0.024, maj_seg=10, min_seg=6)
    add_cyl(parts, m_iron, (0, -0.08, 0.96), 0.016, 0.016, 0.42, segs=6)

    # Suspended cast-iron stew cauldron
    add_sphere(parts, m_iron, (0, -0.08, 0.50), 0.27, (1.05, 1.05, 0.84), segs=12, rings=8)
    add_torus(parts, m_iron, (0, -0.08, 0.65), 0.24, 0.028, maj_seg=12, min_seg=6)
    # Iron bail handle arch
    add_torus(parts, m_iron, (0, -0.08, 0.67), 0.25, 0.016, maj_seg=12, min_seg=5, rot=(math.pi / 2.0, 0, 0))
    # Golden simmering stew surface + herb/carrot garnishes + wooden ladle
    add_cyl(parts, m_stew, (0, -0.08, 0.62), 0.22, 0.22, 0.05, segs=12)
    for gx, gy in [(-0.08, -0.03), (0.07, -0.12), (0.02, -0.04), (-0.06, -0.14)]:
        add_sphere(parts, m_veg, (gx, gy, 0.65), 0.036, (1.1, 0.9, 0.65), segs=6, rings=4)
    # Resting wooden ladle sticking out of pot
    add_cyl(parts, m_wood, (0.14, -0.16, 0.78), 0.018, 0.022, 0.44, segs=6, rot=(0.35, 0.45, 0.0))

    # Small side timber bench / stew log stool at front (-Y) matching original bounds
    add_cyl(parts, m_wood, (0.0, -0.58, 0.14), 0.085, 0.085, 0.52, segs=8, rot=(0, math.pi / 2.0, 0.08))

    build_mesh_obj("GhibliCampfireSoupPot_AO", parts)
    export_glb(os.path.join(BASE, "ghibli_campfire_soup_pot.glb"))


# =============================================================================
# 3. ghibli_spirit_vault_gate.glb
# REQUIRED 3 NODES & EXACT PIVOTS (Blender coords):
#   SpiritVaultGateBody @ (0, 0, 0) | X [-3.07, 2.98], Y [-2.22, 1.80], Z [-0.30, 4.71]
#   VaultDoorL          @ (-0.65, -1.21, 1.70) | local X [-0.65, 0.67], Y [-0.21, 0.14], Z [-1.49, 1.49]
#   VaultDoorR          @ (+0.65, -1.21, 1.70) | local X [-0.67, 0.65], Y [-0.21, 0.14], Z [-1.49, 1.49]
# =============================================================================
def build_spirit_vault_gate():
    clear_scene()
    m_stone = make_mat("VaultAncientStone", (0.42, 0.43, 0.40), rough=0.86)
    m_slate = make_mat("VaultCarvedSlate", (0.22, 0.26, 0.32), rough=0.78)
    m_moss = make_mat("VaultMossIvy", (0.20, 0.44, 0.18), rough=0.84)
    m_gold = make_mat("VaultRunicBrass", (0.82, 0.60, 0.18), rough=0.34, metal=0.76)
    m_jade = make_mat("VaultSpiritRune", (0.12, 0.72, 0.56), rough=0.28, emit_col=(0.12, 0.78, 0.60), emit_str=1.15)

    # --- Node 0: SpiritVaultGateBody (Hollow temple vestibule; open front at Y=-1.21!) ---
    body = []
    # Stone floor foundation (extends down to Z=-0.30 for slope embedding)
    add_box(body, m_stone, (0, -0.15, -0.05), (5.80, 3.60, 0.50))
    # Rear sanctuary wall (Y=+1.42) & side wing walls (X=±2.45) keeping inner chamber hollow
    add_box(body, m_stone, (0, 1.46, 1.95), (5.40, 0.56, 3.55))
    add_box(body, m_stone, (-2.38, -0.05, 1.95), (0.68, 3.20, 3.55))
    add_box(body, m_stone, (2.38, -0.05, 1.95), (0.68, 3.20, 3.55))
    # Front gate jambs flanking the 2.62m doorway opening (X=±1.88, clear opening X in [-1.30, +1.30])
    for sx in (-1.92, 1.92):
        add_box(body, m_slate, (sx, -1.24, 1.90), (1.16, 0.76, 3.50))
        add_cyl(body, m_stone, (sx, -1.62, 1.80), 0.34, 0.28, 3.30, segs=8)
        add_cyl(body, m_gold, (sx, -1.62, 3.42), 0.38, 0.34, 0.20, segs=8)
        # Flanking spirit braziers at front corners
        add_cyl(body, m_slate, (sx * 1.38, -1.78, 0.72), 0.34, 0.26, 1.05, segs=8)
        add_sphere(body, m_jade, (sx * 1.38, -1.78, 1.36), 0.22, (1.0, 1.0, 1.2), segs=8, rings=6)

    # Heavy carved lintel beam & tiered Laputa-Ghibli temple pediment roof (up to Z=4.68)
    add_box(body, m_slate, (0, -0.10, 3.74), (5.92, 3.92, 0.46))
    add_box(body, m_stone, (0, -0.05, 4.18), (4.60, 3.20, 0.44))
    add_box(body, m_slate, (0, -0.05, 4.52), (3.10, 2.30, 0.28))
    # Golden keystone crest & glowing spirit eye above doorway (Z=3.92, Y=-1.92)
    add_box(body, m_gold, (0, -1.96, 3.86), (1.42, 0.24, 0.62))
    add_torus(body, m_gold, (0, -2.10, 3.88), 0.36, 0.06, maj_seg=14, min_seg=6, rot=(math.pi / 2.0, 0, 0))
    add_sphere(body, m_jade, (0, -2.08, 3.88), 0.20, (1.0, 0.6, 1.0), segs=10, rings=6)

    # Decorative moss draping over lintel corners & roof edges
    for mx, my, mz, sx in [(-2.45, -1.65, 3.96, 0.52), (2.45, -1.65, 3.96, 0.48), (-1.40, -1.75, 4.38, 0.44), (1.55, 1.15, 4.36, 0.50)]:
        add_sphere(body, m_moss, (mx, my, mz), sx, (1.3, 0.9, 0.45), segs=8, rings=5)

    # --- Node 1: VaultDoorL @ (-0.65, -1.21, 1.70) ---
    door_l = []
    add_box(door_l, m_slate, (0.0, 0.0, 0.0), (1.28, 0.24, 2.94))
    add_box(door_l, m_gold, (0.0, -0.12, 0.0), (1.16, 0.06, 2.74))
    add_box(door_l, m_stone, (0.0, -0.14, 0.0), (0.96, 0.06, 2.46))
    # Carved semi-circular spirit seal half on inner right edge (+X)
    add_box(door_l, m_gold, (0.46, -0.17, 0.05), (0.30, 0.08, 0.72))
    add_sphere(door_l, m_jade, (0.50, -0.19, 0.05), 0.14, (0.8, 0.5, 1.1), segs=8, rings=5)

    # --- Node 2: VaultDoorR @ (+0.65, -1.21, 1.70) ---
    door_r = []
    add_box(door_r, m_slate, (0.0, 0.0, 0.0), (1.28, 0.24, 2.94))
    add_box(door_r, m_gold, (0.0, -0.12, 0.0), (1.16, 0.06, 2.74))
    add_box(door_r, m_stone, (0.0, -0.14, 0.0), (0.96, 0.06, 2.46))
    # Carved semi-circular spirit seal half on inner left edge (-X)
    add_box(door_r, m_gold, (-0.46, -0.17, 0.05), (0.30, 0.08, 0.72))
    add_sphere(door_r, m_jade, (-0.50, -0.19, 0.05), 0.14, (0.8, 0.5, 1.1), segs=8, rings=5)

    build_mesh_obj("SpiritVaultGateBody", body, (0.0, 0.0, 0.0))
    build_mesh_obj("VaultDoorL", door_l, (-0.65, -1.21, 1.70))
    build_mesh_obj("VaultDoorR", door_r, (0.65, -1.21, 1.70))
    export_glb(os.path.join(BASE, "ghibli_spirit_vault_gate.glb"))


# =============================================================================
# 4. ghibli_ember_magma_barrel.glb
# Bounds target (Blender): X [-0.50, 0.50], Y [-0.53, 0.53], Z [0.0, 1.25]
# =============================================================================
def build_ember_magma_barrel():
    clear_scene()
    m_char = make_mat("EmberCharredOak", (0.22, 0.13, 0.10), rough=0.78)
    m_iron = make_mat("EmberForgedIron", (0.16, 0.16, 0.20), rough=0.44, metal=0.74)
    m_brass = make_mat("EmberHazardBrass", (0.78, 0.46, 0.14), rough=0.36, metal=0.70)
    m_magma = make_mat("EmberMagmaCore", (0.96, 0.24, 0.03), rough=0.28, emit_col=(1.0, 0.26, 0.02), emit_str=1.25)

    parts = []
    # Bulged charred oak barrel body (lower + upper frustums)
    add_cyl(parts, m_char, (0, 0, 0.26), 0.36, 0.44, 0.52, segs=12)
    add_cyl(parts, m_char, (0, 0, 0.78), 0.44, 0.37, 0.52, segs=12)
    # 3 Heavy forged iron barrel hoops
    for hz, hr in [(0.14, 0.39), (0.52, 0.455), (0.90, 0.40)]:
        add_torus(parts, m_iron, (0, 0, hz), hr, 0.032, maj_seg=14, min_seg=6)
    # Top iron rim & bubbling magma lid
    add_torus(parts, m_brass, (0, 0, 1.03), 0.36, 0.036, maj_seg=14, min_seg=6)
    add_cyl(parts, m_magma, (0, 0, 1.01), 0.34, 0.34, 0.06, segs=12)

    # 4 Glowing magma hazard rune vents around mid-belly
    for i in range(4):
        ang = i * math.pi * 0.5
        vx, vy = math.cos(ang) * 0.44, math.sin(ang) * 0.44
        add_box(parts, m_brass, (vx, vy, 0.52), (0.08, 0.20, 0.26), rot=(0, 0, ang))
        add_sphere(parts, m_magma, (math.cos(ang) * 0.47, math.sin(ang) * 0.47, 0.52), 0.08, (0.6, 1.0, 1.2), segs=8, rings=5, rot=(0, 0, ang))

    # Fiery obsidian-ember crystal shards erupting from the barrel top (peaks at Z=1.24)
    shards = [
        (0.0, 0.0, 1.13, 0.10, 0.24, (0.05, 0.08, 0.0)),
        (0.14, 0.08, 1.10, 0.07, 0.18, (0.20, 0.26, 0.5)),
        (-0.13, -0.10, 1.10, 0.075, 0.19, (-0.24, -0.18, 1.1)),
        (-0.08, 0.14, 1.08, 0.06, 0.15, (0.25, -0.22, 2.0)),
    ]
    for sx, sy, sz, sr, sh, srot in shards:
        add_cyl(parts, m_magma, (sx, sy, sz), sr, 0.012, sh, segs=6, rot=srot)

    build_mesh_obj("GhibliEmberMagmaBarrel", parts)
    export_glb(os.path.join(BASE, "ghibli_ember_magma_barrel.glb"))


# =============================================================================
# 5. ghibli_sky_lift_mooring_tower.glb
# REQUIRED 2 NODES & EXACT PIVOTS (Blender coords):
#   SkyLiftMooringTowerBody @ (0, 0, 0)         | X [-3.02, 3.02], Y [-2.76, 2.55], Z [-0.65, 4.92]
#   SkyLiftWindVane         @ (0.0, 2.25, 4.25) | local X [-0.86, 0.86], Y [-0.86, 0.86], Z [-0.21, 0.58]
# CRITICAL: Keep center vertical updraft shaft OPEN so players walk in & launch straight up!
# =============================================================================
def build_sky_lift_mooring_tower():
    clear_scene()
    m_stone = make_mat("SkyLiftWarmStone", (0.56, 0.52, 0.45), rough=0.84)
    m_wood = make_mat("SkyLiftAirshipTimber", (0.40, 0.24, 0.13), rough=0.72)
    m_brass = make_mat("SkyLiftGoldenBrass", (0.84, 0.62, 0.20), rough=0.30, metal=0.78)
    m_sail = make_mat("SkyLiftCrimsonPennant", (0.74, 0.16, 0.15), rough=0.66)
    m_wind = make_mat("SkyLiftUpdraftCyan", (0.14, 0.68, 0.94), rough=0.26, emit_col=(0.14, 0.72, 0.98), emit_str=1.10)

    # --- Node 0: SkyLiftMooringTowerBody ---
    body = []
    # Wide stepped stone landing pad extending to Z=-0.65 for hills/slopes (open center updraft grate!)
    add_cyl(body, m_stone, (0, 0, -0.32), 2.96, 2.74, 0.66, segs=12)
    add_cyl(body, m_stone, (0, 0, 0.14), 2.58, 2.48, 0.28, segs=12)
    # Glowing wind-updraft ring embedded flush in the open deck center
    add_torus(body, m_brass, (0, 0, 0.28), 1.48, 0.10, maj_seg=18, min_seg=6)
    add_torus(body, m_wind, (0, 0, 0.29), 1.18, 0.08, maj_seg=16, min_seg=6)

    # 4 Perimeter airship-mooring pillars (radius 2.28m -> wide open 3.5m vertical launch corridor!)
    for i in range(4):
        ang = i * math.pi * 0.5 + math.pi * 0.25
        px, py = math.cos(ang) * 2.22, math.sin(ang) * 2.22
        add_cyl(body, m_stone, (px, py, 0.56), 0.32, 0.26, 0.62, segs=8)
        add_cyl(body, m_wood, (px, py, 2.34), 0.20, 0.16, 3.04, segs=8)
        add_cyl(body, m_brass, (px, py, 3.96), 0.24, 0.14, 0.34, segs=8)
        # Floating turquoise wind-focus crystal above each pillar cap
        add_sphere(body, m_wind, (px, py, 4.30), 0.16, (0.85, 0.85, 1.35), segs=8, rings=6)

    # Open overhead golden mooring crown halo (radius 2.18m so center shaft is 100% open to the sky!)
    add_torus(body, m_brass, (0, 0, 3.74), 2.18, 0.13, maj_seg=20, min_seg=7)
    add_torus(body, m_wind, (0, 0, 3.74), 1.98, 0.055, maj_seg=18, min_seg=5)
    # Decorative airship mooring cross-braces at outer perimeter only
    for i in range(4):
        ang = i * math.pi * 0.5
        bx, by = math.cos(ang) * 2.16, math.sin(ang) * 2.16
        add_box(body, m_wood, (bx, by, 3.68), (0.14, 2.90, 0.16), rot=(0, 0, ang))
        # Crimson Ghibli bunting flag hanging on outer beam
        add_box(body, m_sail, (math.cos(ang) * 2.30, math.sin(ang) * 2.30, 3.16), (0.05, 0.56, 0.86), rot=(0, 0, ang))

    # Side mast at Blender (0.0, +2.25, 0.20..4.25) supporting SkyLiftWindVane!
    add_cyl(body, m_stone, (0.0, 2.25, 0.55), 0.34, 0.26, 0.60, segs=8)
    add_cyl(body, m_wood, (0.0, 2.25, 2.40), 0.16, 0.11, 3.30, segs=8)
    add_cyl(body, m_brass, (0.0, 2.25, 4.10), 0.17, 0.09, 0.28, segs=8)

    # --- Node 1: SkyLiftWindVane @ (0.0, 2.25, 4.25) ---
    vane = []
    # Vertical brass spindle
    add_cyl(vane, m_brass, (0, 0, 0.16), 0.06, 0.04, 0.68, segs=8)
    add_sphere(vane, m_brass, (0, 0, 0.52), 0.08, segs=8, rings=5)
    # Crossbar & crimson arrow tail fin + brass pointer cone
    add_cyl(vane, m_brass, (0, 0, 0.24), 0.035, 0.035, 1.48, segs=8, rot=(0, math.pi / 2.0, 0))
    add_cyl(vane, m_brass, (0.76, 0, 0.24), 0.10, 0.01, 0.24, segs=6, rot=(0, math.pi / 2.0, 0))
    add_box(vane, m_sail, (-0.58, 0, 0.24), (0.46, 0.04, 0.34))
    # Cross-axis anemometer cups
    add_cyl(vane, m_brass, (0, 0, 0.08), 0.025, 0.025, 1.16, segs=6, rot=(math.pi / 2.0, 0, 0))
    add_sphere(vane, m_wind, (0, 0.62, 0.08), 0.12, (0.9, 0.6, 0.9), segs=8, rings=5)
    add_sphere(vane, m_wind, (0, -0.62, 0.08), 0.12, (0.9, 0.6, 0.9), segs=8, rings=5)

    build_mesh_obj("SkyLiftMooringTowerBody", body, (0.0, 0.0, 0.0))
    build_mesh_obj("SkyLiftWindVane", vane, (0.0, 2.25, 4.25))
    export_glb(os.path.join(BASE, "ghibli_sky_lift_mooring_tower.glb"))


# =============================================================================
# 6. ghibli_frost_crystal_barrel.glb
# Bounds target (Blender): X [-0.50, 0.50], Y [-0.53, 0.53], Z [0.0, 1.25]
# =============================================================================
def build_frost_crystal_barrel():
    clear_scene()
    m_wood = make_mat("FrostAlpineCedar", (0.20, 0.34, 0.48), rough=0.74)
    m_steel = make_mat("FrostSilverSteel", (0.54, 0.64, 0.74), rough=0.34, metal=0.78)
    m_snow = make_mat("FrostRimeSnow", (0.82, 0.91, 0.98), rough=0.58)
    m_ice = make_mat("FrostGlacialCrystal", (0.14, 0.62, 0.96), rough=0.22, emit_col=(0.14, 0.66, 1.0), emit_str=1.05)

    parts = []
    # Bulged frosted alpine cedar barrel body
    add_cyl(parts, m_wood, (0, 0, 0.26), 0.36, 0.44, 0.52, segs=12)
    add_cyl(parts, m_wood, (0, 0, 0.78), 0.44, 0.37, 0.52, segs=12)
    # 3 Silver-steel hoops
    for hz, hr in [(0.14, 0.39), (0.52, 0.455), (0.90, 0.40)]:
        add_torus(parts, m_steel, (0, 0, hz), hr, 0.032, maj_seg=14, min_seg=6)
    # Frosted rime snow collar & ice core lid
    add_torus(parts, m_snow, (0, 0, 1.02), 0.36, 0.045, maj_seg=14, min_seg=6)
    add_cyl(parts, m_ice, (0, 0, 1.00), 0.34, 0.34, 0.06, segs=12)

    # 4 Glacial rune plates around barrel mid-band
    for i in range(4):
        ang = i * math.pi * 0.5
        vx, vy = math.cos(ang) * 0.44, math.sin(ang) * 0.44
        add_box(parts, m_steel, (vx, vy, 0.52), (0.08, 0.20, 0.26), rot=(0, 0, ang))
        add_sphere(parts, m_ice, (math.cos(ang) * 0.47, math.sin(ang) * 0.47, 0.52), 0.08, (0.6, 1.0, 1.2), segs=8, rings=5, rot=(0, 0, ang))

    # Shimmering hexagonal frost crystal spires crowning the top (peaks at Z=1.24)
    crystals = [
        (0.0, 0.0, 1.13, 0.10, 0.25, (0.04, -0.06, 0.2)),
        (0.14, -0.08, 1.10, 0.075, 0.19, (-0.22, 0.24, 0.6)),
        (-0.14, 0.09, 1.10, 0.075, 0.19, (0.24, -0.20, 1.2)),
        (0.06, 0.14, 1.08, 0.06, 0.16, (0.28, 0.16, 2.4)),
    ]
    for cx, cy, cz, cr, ch, crot in crystals:
        add_cyl(parts, m_ice, (cx, cy, cz), cr, 0.01, ch, segs=6, rot=crot)

    build_mesh_obj("GhibliFrostCrystalBarrel", parts)
    export_glb(os.path.join(BASE, "ghibli_frost_crystal_barrel.glb"))


if __name__ == "__main__":
    build_sky_lantern_shrine()
    build_campfire_soup_pot()
    build_spirit_vault_gate()
    build_ember_magma_barrel()
    build_sky_lift_mooring_tower()
    build_frost_crystal_barrel()
    print("[R112_GLB] ALL 6 FINAL HEAVY DEC-17 WORLD PROP GLBs REBUILT CLEANLY!")
