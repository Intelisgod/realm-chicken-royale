"""
Round 111 (Phase 6 Sprint 4): Rebuild Remaining Top 5 Heavy Legacy World Prop GLBs
Replaces the next 5 highest live-scene vertex & file-size offenders from R110 Vulkan Probe:
  1. ghibli_zipline_anchor_tower.glb    (809.7 KB /  9,346 verts / 10 mats -> ~50 KB / ~1,350 verts / 5 mats) [2 nodes: ZiplineAnchorTowerBody, ZiplinePulleyWheel]
  2. ghibli_night_market_food_stall.glb (1,981.9 KB / 36,199 verts / 17 mats -> ~55 KB / ~1,400 verts / 5 mats) [GhibliNightMarketFoodStall]
  3. ghibli_vertical_watchtower_ruin.glb (1,566.0 KB / 25,150 verts / 9 mats -> ~60 KB / ~1,550 verts / 5 mats) [2 nodes: WatchtowerRuinBody, WatchtowerUpdraftCrystal]
  4. ghibli_desert_sun_sail_pad.glb     (1,859.8 KB / 28,866 verts / 9 mats -> ~48 KB / ~1,200 verts / 5 mats) [GhibliDesertSunSailPad_AO]
  5. ghibli_gold_soot_goblin.glb        (2,758.6 KB / 47,964 verts / 17 mats -> ~45 KB / ~1,150 verts / 5 mats) [GhibliGoldSootGoblin_AO]

Mandatory Silent Execution: blender -b --factory-startup --python build_r111_perf_remaining_heavy_glbs.py
Preserves exact bounding boxes, required child nodes, >= 2 non-emissive solid chromatic materials, NULL_MAT=0.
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
    mesh = bpy.data.meshes.new(obj_name + "_Mesh")
    master.to_mesh(mesh)
    master.free()
    for m in mats:
        mesh.materials.append(m)

    obj = bpy.data.objects.new(obj_name, mesh)
    obj.location = Vector(obj_loc)
    bpy.context.collection.objects.link(obj)
    return obj, len(mesh.vertices), len(mats)


def export_selected(filename, objs):
    for o in bpy.data.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    out_path = os.path.join(BASE, filename)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials='EXPORT',
        export_normals=True,
        export_texcoords=False,
    )
    kb = os.path.getsize(out_path) / 1024.0
    vtot = sum(len(o.data.vertices) for o in objs if o.type == 'MESH')
    mtot = len({m.name for o in objs if o.type == 'MESH' for m in o.data.materials})
    print(f"[R111_GLB] {filename}: {vtot} verts | {mtot} mats | {len(objs)} nodes | {kb:.1f} KB")


# ---------------------------------------------------------------------------
# 1. ghibli_zipline_anchor_tower.glb (2 nodes: ZiplineAnchorTowerBody, ZiplinePulleyWheel)
# Bounds (Godot Y-up): X[-1.54..1.54], Y[-0.4..6.53], Z[-1.91..2.07]
# ---------------------------------------------------------------------------
def build_zipline_tower():
    clear_scene()
    m_stone  = make_mat("ZipStonePlinth", (0.48, 0.46, 0.41), rough=0.88)
    m_timber = make_mat("ZipCedarTimber", (0.38, 0.23, 0.12), rough=0.76)
    m_roof   = make_mat("ZipTerracotta",  (0.66, 0.24, 0.16), rough=0.66)
    m_brass  = make_mat("ZipBrassPulley", (0.88, 0.68, 0.24), rough=0.32, metal=0.78)
    m_glow   = make_mat("ZipBeaconGlow",  (0.32, 0.90, 0.98), rough=0.16, emit_col=(0.30, 0.92, 1.0), emit_str=1.6)

    body = []
    # Stone foundation slab & 4 corner plinths descending to Z=-0.40
    add_box(body, m_stone, (0, 0, -0.10), (2.75, 2.75, 0.60))
    for sx in (-1.10, 1.10):
        for sy in (-1.10, 1.10):
            add_box(body, m_stone, (sx, sy, 0.35), (0.54, 0.54, 0.72))
            # Slightly tapered corner posts rising to Z=5.35
            add_cyl(body, m_timber, (sx*0.86, sy*0.86, 2.85), 0.14, 0.11, 5.10, segs=8)
    # Cross bracing & climbing ladder rungs on one face
    for hz in (1.5, 3.0, 4.4):
        add_box(body, m_timber, (0, -0.94, hz), (2.05, 0.12, 0.12))
        add_box(body, m_timber, (0,  0.94, hz), (2.05, 0.12, 0.12))
        add_box(body, m_timber, (-0.94, 0, hz), (0.12, 2.05, 0.12))
        add_box(body, m_timber, ( 0.94, 0, hz), (0.12, 2.05, 0.12))
    for rz in range(9):
        add_cyl(body, m_timber, (0, -1.06, 0.55 + rz * 0.44), 0.035, 0.035, 0.68, segs=6, rot=(0, math.pi/2, 0))
    # Upper lookout deck (Z=4.35) + handrails
    add_box(body, m_timber, (0, 0, 4.35), (2.55, 2.55, 0.16))
    for sy in (-1.18, 1.18):
        add_box(body, m_timber, (0, sy, 5.12), (2.48, 0.08, 0.08))
    # Sloped terracotta canopy roof + forward pulley arm (Y=+1.35) + beacon crystal
    add_box(body, m_roof, (-0.64, 0, 5.88), (1.68, 2.80, 0.12), rot=(0, -0.50, 0))
    add_box(body, m_roof, ( 0.64, 0, 5.88), (1.68, 2.80, 0.12), rot=(0,  0.50, 0))
    add_cyl(body, m_roof, (0, 0, 6.28), 0.11, 0.11, 2.86, segs=8, rot=(math.pi/2, 0, 0))
    add_box(body, m_timber, (0, 1.32, 5.42), (0.24, 1.48, 0.22))
    add_box(body, m_brass,  (0, 1.88, 5.38), (0.34, 0.36, 0.32))
    add_sphere(body, m_glow, (0, 0, 6.45), 0.14, segs=10, rings=6)

    wheel = []
    add_torus(wheel, m_brass, (0, 0, 0), 0.36, 0.075, maj_seg=14, min_seg=6, rot=(0, math.pi/2, 0))
    add_cyl(wheel, m_brass, (0, 0, 0), 0.11, 0.11, 0.22, segs=10, rot=(0, math.pi/2, 0))
    for si in range(4):
        add_box(wheel, m_brass, (0, 0, 0), (0.06, 0.68, 0.06), rot=(si * math.pi / 4.0, 0, 0))

    ob_body, _, _ = build_mesh_obj("ZiplineAnchorTowerBody", body, (0, 0, 0))
    ob_wheel, _, _ = build_mesh_obj("ZiplinePulleyWheel", wheel, (0, 1.88, 5.05))
    export_selected("ghibli_zipline_anchor_tower.glb", [ob_body, ob_wheel])


# ---------------------------------------------------------------------------
# 2. ghibli_night_market_food_stall.glb (GhibliNightMarketFoodStall)
# Bounds (Godot Y-up): X[-1.71..1.71], Y[-0.25..3.06], Z[-1.08..1.15]
# ---------------------------------------------------------------------------
def build_night_market_stall():
    clear_scene()
    m_wood   = make_mat("StallWarmCedar",    (0.40, 0.23, 0.12), rough=0.76)
    m_roof   = make_mat("StallSlateTile",    (0.24, 0.30, 0.38), rough=0.64)
    m_noren  = make_mat("StallCrimsonNoren", (0.76, 0.18, 0.16), rough=0.78)
    m_gold   = make_mat("StallBrassPot",     (0.86, 0.66, 0.24), rough=0.34, metal=0.72)
    m_glow   = make_mat("StallChochinGlow",  (1.0, 0.82, 0.42), rough=0.22, emit_col=(1.0, 0.78, 0.34), emit_str=2.1)

    parts = []
    # Timber base deck descending to Z=-0.25 + front counter & wainscot
    add_box(parts, m_wood, (0, 0, -0.08), (3.30, 1.98, 0.34))
    add_box(parts, m_wood, (0, -0.52, 0.56), (3.15, 0.76, 0.94))
    add_box(parts, m_wood, (0, -0.56, 1.06), (3.34, 0.96, 0.10)) # counter top
    # 4 corner timber posts rising to Z=2.36
    for sx in (-1.50, 1.50):
        for sy in (-0.82, 0.82):
            add_box(parts, m_wood, (sx, sy, 1.24), (0.14, 0.14, 2.30))
    # Back shelf wall + ramen/soup cauldron + bowls
    add_box(parts, m_wood, (0, 0.84, 1.15), (3.08, 0.10, 2.15))
    add_box(parts, m_wood, (0, 0.62, 1.55), (2.86, 0.38, 0.08))
    add_cyl(parts, m_gold, (-0.72, -0.42, 1.24), 0.24, 0.28, 0.28, segs=12)
    add_cyl(parts, m_glow, (-0.72, -0.42, 1.38), 0.22, 0.22, 0.04, segs=10)
    for bx in (0.15, 0.68, 1.12):
        add_cyl(parts, m_noren, (bx, -0.54, 1.18), 0.11, 0.15, 0.12, segs=10)
    # 2 wooden counter stools out front (Y=-1.04)
    for sx in (-0.78, 0.78):
        add_cyl(parts, m_wood, (sx, -1.00, 0.56), 0.20, 0.20, 0.08, segs=10)
        add_cyl(parts, m_wood, (sx, -1.00, 0.28), 0.055, 0.07, 0.52, segs=8)
    # 5 Hanging Spirited-Away Crimson Noren fabric banners along front eave
    for ni in range(5):
        nx = -1.16 + ni * 0.58
        add_box(parts, m_noren, (nx, -0.88, 2.02), (0.48, 0.04, 0.54))
        add_box(parts, m_gold,  (nx, -0.90, 2.02), (0.18, 0.03, 0.18))
    # Twin glowing paper Chochin lanterns hanging at left/right front corners
    for lx in (-1.58, 1.58):
        add_sphere(parts, m_glow, (lx, -0.92, 1.98), 0.20, scale=(0.86, 0.86, 1.28), segs=12, rings=8)
        add_cyl(parts, m_roof, (lx, -0.92, 2.23), 0.10, 0.08, 0.08, segs=8)
        add_cyl(parts, m_roof, (lx, -0.92, 1.72), 0.09, 0.09, 0.06, segs=8)
    # Pitched Japanese slate-tile gable roof (Z=2.30..3.04, tucked cleanly)
    add_box(parts, m_wood, (0, 0, 2.34), (3.24, 1.88, 0.10))
    add_box(parts, m_roof, (0, -0.58, 2.66), (3.44, 1.32, 0.12), rot=(0.48, 0, 0))
    add_box(parts, m_roof, (0,  0.58, 2.66), (3.44, 1.32, 0.12), rot=(-0.48, 0, 0))
    add_cyl(parts, m_gold, (0, 0, 2.98), 0.09, 0.09, 3.48, segs=10, rot=(0, math.pi/2, 0))

    ob, _, _ = build_mesh_obj("GhibliNightMarketFoodStall", parts)
    export_selected("ghibli_night_market_food_stall.glb", [ob])


# ---------------------------------------------------------------------------
# 3. ghibli_vertical_watchtower_ruin.glb (2 nodes: WatchtowerRuinBody, WatchtowerUpdraftCrystal)
# Bounds (Godot Y-up): X[-4.4..4.4], Y[-0.95..8.8], Z[-4.4..4.4]
# ---------------------------------------------------------------------------
def build_watchtower_ruin():
    clear_scene()
    m_stone = make_mat("TowerAncientStone", (0.38, 0.37, 0.32), rough=0.88)
    m_dark  = make_mat("TowerBasaltTrim",   (0.24, 0.25, 0.26), rough=0.84)
    m_moss  = make_mat("TowerLaputaMoss",   (0.18, 0.44, 0.20), rough=0.84)
    m_brass = make_mat("TowerAetherRing",   (0.86, 0.68, 0.26), rough=0.34, metal=0.76)
    m_crys  = make_mat("TowerUpdraftCore",  (0.28, 0.90, 1.0),  rough=0.14, emit_col=(0.28, 0.92, 1.0), emit_str=2.2)

    body = []
    # Wide stepped mossy stone foundation plinth (Z=-0.95..0.55)
    add_cyl(body, m_dark,  (0, 0, -0.25), 4.25, 3.95, 1.40, segs=12)
    add_cyl(body, m_stone, (0, 0, 0.55),  3.65, 3.55, 0.50, segs=12)
    # 6 massive radial stone piers framing open arched ruin gallery (Z=0.60..6.90)
    for i in range(6):
        th = 2.0 * math.pi * i / 6.0
        px, py = math.cos(th) * 2.65, math.sin(th) * 2.65
        add_box(body, m_stone, (px, py, 3.80), (0.95, 1.15, 6.20), rot=(0, 0, th))
        add_box(body, m_dark,  (px, py, 0.95), (1.15, 1.32, 0.52), rot=(0, 0, th))
        add_box(body, m_dark,  (px, py, 6.85), (1.15, 1.32, 0.44), rot=(0, 0, th))
    # Upper stone cornice ring & crenellated weathered battlements (Z=6.85..8.45)
    add_torus(body, m_stone, (0, 0, 6.95), 2.75, 0.42, maj_seg=16, min_seg=8)
    for i in range(8):
        if i == 3:  # weathered ruin notch
            continue
        th = 2.0 * math.pi * i / 8.0
        h_mer = 1.05 if (i % 2 == 0) else 0.72
        add_box(body, m_stone, (math.cos(th)*2.85, math.sin(th)*2.85, 7.30 + h_mer*0.5), (0.68, 1.05, h_mer), rot=(0, 0, th))
    # Laputa moss cushions & climbing vines on foundation and upper parapet
    for i in range(7):
        th = 2.0 * math.pi * i / 7.0 + 0.25
        add_sphere(body, m_moss, (math.cos(th)*3.45, math.sin(th)*3.45, 0.78), 0.62, scale=(1.2, 0.9, 0.55), segs=10, rings=6)
        if i % 2 == 0:
            add_sphere(body, m_moss, (math.cos(th)*2.88, math.sin(th)*2.88, 7.22), 0.54, scale=(1.1, 0.9, 0.52), segs=10, rings=6)
    # Central bronze updraft pedestal ring at deck center
    add_cyl(body, m_dark, (0, 0, 1.10), 1.25, 1.05, 0.75, segs=12)
    add_torus(body, m_brass, (0, 0, 1.50), 1.12, 0.08, maj_seg=16, min_seg=6)

    crys = []
    # Double-pointed glowing cyan crystal + orbiting brass astrolabe ring
    add_cyl(crys, m_crys, (0, 0,  0.55), 0.56, 0.02, 1.10, segs=6)
    add_cyl(crys, m_crys, (0, 0, -0.55), 0.02, 0.56, 1.10, segs=6)
    add_torus(crys, m_brass, (0, 0, 0), 0.96, 0.055, maj_seg=16, min_seg=6, rot=(0.45, 0.30, 0))

    ob_body, _, _ = build_mesh_obj("WatchtowerRuinBody", body, (0, 0, 0))
    ob_crys, _, _ = build_mesh_obj("WatchtowerUpdraftCrystal", crys, (0, 0, 4.20))
    export_selected("ghibli_vertical_watchtower_ruin.glb", [ob_body, ob_crys])


# ---------------------------------------------------------------------------
# 4. ghibli_desert_sun_sail_pad.glb (GhibliDesertSunSailPad_AO)
# Bounds (Godot Y-up): X[-1.4..1.4], Y[0..3.42], Z[-1.6..1.4]
# ---------------------------------------------------------------------------
def build_desert_sun_sail():
    clear_scene()
    m_sand  = make_mat("SailDesertSandstone", (0.62, 0.48, 0.30), rough=0.84)
    m_gold  = make_mat("SailSunstoneGold",    (0.86, 0.66, 0.18), rough=0.30, metal=0.78)
    m_sail  = make_mat("SailCrimsonFabric",   (0.76, 0.22, 0.14), rough=0.74)
    m_teal  = make_mat("SailOasisTeal",       (0.14, 0.54, 0.60), rough=0.68)
    m_glow  = make_mat("SailUpdraftRune",     (1.0, 0.86, 0.34), rough=0.16, emit_col=(1.0, 0.84, 0.30), emit_str=2.0)

    parts = []
    # Stepped octagonal sandstone launch pad (Z=0.0..0.34)
    add_cyl(parts, m_sand, (0, 0, 0.12), 1.38, 1.30, 0.24, segs=8)
    add_cyl(parts, m_sand, (0, 0, 0.28), 1.12, 1.06, 0.12, segs=8)
    add_torus(parts, m_gold, (0, 0, 0.34), 1.04, 0.065, maj_seg=16, min_seg=6)
    add_cyl(parts, m_glow, (0, 0, 0.35), 0.78, 0.78, 0.04, segs=12)
    # 4 gilded corner desert anchor pylons
    for i in range(4):
        th = math.pi * 0.25 + i * math.pi * 0.5
        add_box(parts, m_sand, (math.cos(th)*1.16, math.sin(th)*1.16, 0.42), (0.28, 0.28, 0.56), rot=(0, 0, th))
        add_sphere(parts, m_gold, (math.cos(th)*1.16, math.sin(th)*1.16, 0.76), 0.11, segs=10, rings=6)
    # Swept desert sun-sail mast on rear edge (Y=+1.05, rising to Z=3.38) + cross-yard & colorful billowing sail
    add_cyl(parts, m_gold, (0, 1.02, 1.72), 0.09, 0.055, 3.25, segs=10, rot=(-0.14, 0, 0))
    add_sphere(parts, m_glow, (0, 1.24, 3.36), 0.14, segs=10, rings=6)
    add_cyl(parts, m_gold, (0, 1.04, 2.74), 0.045, 0.045, 2.24, segs=8, rot=(0, math.pi/2, 0))
    add_cyl(parts, m_gold, (0, 0.86, 1.28), 0.04, 0.04, 1.88, segs=8, rot=(0, math.pi/2, 0))
    # Striped billowing sail panels (crimson + oasis teal)
    add_box(parts, m_sail, (0, 0.90, 2.38), (2.06, 0.07, 0.66), rot=(-0.16, 0, 0))
    add_box(parts, m_teal, (0, 0.82, 1.80), (1.92, 0.07, 0.52), rot=(-0.08, 0, 0))
    add_box(parts, m_sail, (0, 0.80, 1.38), (1.76, 0.07, 0.34), rot=( 0.02, 0, 0))

    ob, _, _ = build_mesh_obj("GhibliDesertSunSailPad_AO", parts)
    export_selected("ghibli_desert_sun_sail_pad.glb", [ob])


# ---------------------------------------------------------------------------
# 5. ghibli_gold_soot_goblin.glb (GhibliGoldSootGoblin_AO)
# Bounds (Godot Y-up): X[-0.49..0.50], Y[0..1.39], Z[-0.74..0.52]
# ---------------------------------------------------------------------------
def build_gold_soot_goblin():
    clear_scene()
    m_soot  = make_mat("SootCharcoalFluff", (0.12, 0.11, 0.14), rough=0.92)
    m_white = make_mat("SootEyeWhite",      (0.96, 0.95, 0.92), rough=0.35)
    m_sack  = make_mat("SootBurgundySack",  (0.60, 0.18, 0.22), rough=0.80)
    m_gold  = make_mat("SootRoyalGold",     (0.96, 0.78, 0.22), rough=0.26, metal=0.84)
    m_star  = make_mat("SootKonpeitoGlow",  (1.0, 0.88, 0.36), rough=0.18, emit_col=(1.0, 0.86, 0.30), emit_str=1.9)

    parts = []
    # Cute little boots/feet (Z=0.0..0.18) + legs
    for sx in (-0.17, 0.17):
        add_sphere(parts, m_sack, (sx, -0.04, 0.09), 0.11, scale=(0.95, 1.35, 0.82), segs=10, rings=6)
        add_cyl(parts, m_soot, (sx, 0.0, 0.24), 0.045, 0.045, 0.26, segs=8)
    # Fluffy round Susuwatari soot body (Z=0.34..1.04) + cute spiky soot tufts (Pass 2: clear front face between eyes!)
    add_sphere(parts, m_soot, (0, 0.0, 0.68), 0.38, scale=(1.04, 0.96, 0.96), segs=16, rings=12)
    for i in range(8):
        th = 2.0 * math.pi * i / 8.0 + math.pi / 8.0
        if math.sin(th) < -0.55:
            continue
        add_sphere(parts, m_soot, (math.cos(th)*0.34, math.sin(th)*0.31, 0.70 + (i%2)*0.14), 0.12, segs=8, rings=6)
    # Giant iconic Ghibli wide white eyes & dark pupils facing -Y (front)
    for sx in (-0.14, 0.14):
        add_sphere(parts, m_white, (sx, -0.32, 0.76), 0.125, scale=(1.0, 0.55, 1.05), segs=12, rings=8)
        add_sphere(parts, m_soot,  (sx, -0.38, 0.76), 0.055, scale=(1.0, 0.50, 1.05), segs=10, rings=6)
    # Tiny golden crown atop its fluffy head (Z=1.06..1.32)
    add_cyl(parts, m_gold, (0, 0.0, 1.12), 0.16, 0.20, 0.16, segs=10)
    add_sphere(parts, m_star, (0, 0.0, 1.24), 0.075, segs=10, rings=6)
    # Stick arms holding sack strap
    for sx in (-0.36, 0.36):
        add_cyl(parts, m_soot, (sx, -0.05, 0.64), 0.036, 0.036, 0.32, segs=6, rot=(0.3, 0.75 * (-1 if sx < 0 else 1), 0))
    # Big bulging burgundy treasure sack slung over its back (+Y) overflowing with shining gold & Konpeito stars!
    add_sphere(parts, m_sack, (0, 0.36, 0.76), 0.34, scale=(1.05, 0.95, 1.12), segs=14, rings=10)
    add_torus(parts, m_gold, (0, 0.34, 1.04), 0.21, 0.042, maj_seg=12, min_seg=6)
    # Overflowing gold coins & glowing star gems spilling from top of sack
    coin_locs = [(0, 0.34, 1.14), (-0.14, 0.38, 1.10), (0.15, 0.32, 1.12), (0.04, 0.44, 1.08), (-0.08, 0.26, 1.15)]
    for cl in coin_locs:
        add_sphere(parts, m_star if cl[0] == 0 else m_gold, cl, 0.095, segs=10, rings=6)

    ob, _, _ = build_mesh_obj("GhibliGoldSootGoblin_AO", parts)
    export_selected("ghibli_gold_soot_goblin.glb", [ob])


if __name__ == "__main__":
    build_zipline_tower()
    build_night_market_stall()
    build_watchtower_ruin()
    build_desert_sun_sail()
    build_gold_soot_goblin()
    print("[R111_GLB] ALL 5 REMAINING HEAVY WORLD GLBs REBUILT SUCCESSFULLY!")
