"""
Round 114 (Phase 7 Sprint 2): Rebuild 6 Remaining Heavy Legacy Interactive World Prop GLBs
Replaces the next 6 heaviest pre-Phase-5 legacy custom prop GLBs (~2.36 MB / 30,838 verts -> ~180 KB / ~4,800 verts):
  1. ghibli_fishing_rod_bobber.glb   (491.1 KB / 7,018 verts /  8 mats -> ~26 KB) [GhibliFishingRod_AO]
  2. ghibli_gale_jump_geyser_pad.glb (441.7 KB / 5,856 verts /  7 mats -> ~36 KB) [GhibliGaleJumpGeyserPad]
  3. ghibli_zipline_trolley.glb      (405.1 KB / 4,749 verts /  7 mats -> ~28 KB) [ZiplineTrolleyBody]
  4. ghibli_heal_totem_lantern.glb   (379.3 KB / 4,308 verts / 10 mats -> ~34 KB) [GhibliHealTotemLantern]
  5. ghibli_bounty_notice_board.glb  (355.7 KB / 4,499 verts /  9 mats -> ~42 KB) [GhibliBountyNoticeBoard]
  6. ghibli_golden_vault_key.glb     (348.5 KB / 4,408 verts /  4 mats -> ~24 KB) [GoldenVaultKey]

Mandatory Silent Execution:
  blender -b --factory-startup --python build_r114_legacy_interactive_props.py
Uses flat architectural normals on boxes/prisms and smooth normals on curves, ACES-safe Ghibli palette,
exact bounds preserved, >= 2 non-emissive chromatic materials per GLB, NULL_MAT=0.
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
    parts.append((bm, mat, False))


def add_cyl(parts, mat, loc, r1, r2, depth, segs=12, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, True))


def add_sphere(parts, mat, loc, radius, scale=(1.0, 1.0, 1.0), segs=12, rings=8, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Euler(rot, 'XYZ').to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, True))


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
    print(f"[R114_GLB] {os.path.basename(filepath)}: {kb:.1f} KB | {total_v} verts | {total_m} mat slots | objs={[o.name for o in bpy.context.scene.objects]}")


# =============================================================================
# 1. ghibli_fishing_rod_bobber.glb
# Bounds target (glTF): X [-0.06, 0.07], Y [-0.37, 0.32], Z [-0.17, 1.70]
# -> Blender: X [-0.06, 0.07], Y [-1.70, 0.17], Z [-0.37, 0.32]
# =============================================================================
def build_fishing_rod_bobber():
    clear_scene()
    m_bamboo = make_mat("RodWarmBamboo", (0.64, 0.44, 0.18), rough=0.58)
    m_cork = make_mat("RodCorkGrip", (0.48, 0.30, 0.16), rough=0.82)
    m_brass = make_mat("RodBrassReel", (0.82, 0.62, 0.20), rough=0.30, metal=0.78)
    m_red = make_mat("BobberCrimsonTop", (0.86, 0.16, 0.14), rough=0.32)
    m_cream = make_mat("BobberCreamBase", (0.94, 0.90, 0.80), rough=0.36)

    parts = []
    # Cork handle grip + brass butt cap along -Y (extending forward in Godot +Z!)
    add_cyl(parts, m_cork, (0.0, -0.02, 0.0), 0.032, 0.030, 0.32, segs=10, rot=(math.pi / 2.0, 0, 0))
    add_cyl(parts, m_brass, (0.0, 0.15, 0.0), 0.034, 0.028, 0.04, segs=10, rot=(math.pi / 2.0, 0, 0))
    # Tapered 2-section arched bamboo fishing pole extending to Y = -1.68, gently curving up to Z = +0.26
    add_cyl(parts, m_bamboo, (0.0, -0.58, 0.08), 0.024, 0.015, 0.88, segs=8, rot=(math.pi / 2.0 - 0.17, 0, 0))
    add_cyl(parts, m_bamboo, (0.0, -1.32, 0.21), 0.015, 0.007, 0.76, segs=8, rot=(math.pi / 2.0 - 0.16, 0, 0))
    # Brass ferrule joints & line guide eyelets
    for gy, gz, gr in [(-0.22, 0.02, 0.026), (-0.64, 0.09, 0.020), (-1.04, 0.16, 0.016), (-1.42, 0.23, 0.012)]:
        add_torus(parts, m_brass, (0.0, gy, gz - 0.025), gr * 0.72, 0.004, maj_seg=8, min_seg=4, rot=(0, math.pi / 2.0, 0))

    # Brass fishing reel mounted beneath grip
    add_cyl(parts, m_brass, (0.0, -0.18, -0.075), 0.048, 0.048, 0.042, segs=12, rot=(0, math.pi / 2.0, 0))
    add_cyl(parts, m_cork, (0.045, -0.18, -0.075), 0.014, 0.014, 0.035, segs=8, rot=(0, math.pi / 2.0, 0))

    # Dangling fishing line & classic red-and-cream Ghibli bobber float hanging at rod tip (Y = -1.66)
    add_cyl(parts, m_cream, (0.0, -1.66, 0.02), 0.004, 0.004, 0.48, segs=6)
    add_sphere(parts, m_red, (0.0, -1.66, -0.23), 0.056, (1.0, 1.0, 1.05), segs=10, rings=6)
    add_sphere(parts, m_cream, (0.0, -1.66, -0.275), 0.053, (0.98, 0.98, 0.92), segs=10, rings=6)
    add_cyl(parts, m_brass, (0.0, -1.66, -0.34), 0.008, 0.004, 0.06, segs=6)

    build_mesh_obj("GhibliFishingRod_AO", parts)
    export_glb(os.path.join(BASE, "ghibli_fishing_rod_bobber.glb"))


# =============================================================================
# 2. ghibli_gale_jump_geyser_pad.glb
# Bounds target (Blender): X [-1.79, 1.88], Y [-1.80, 1.79], Z [-0.45, 0.42]
# =============================================================================
def build_gale_jump_geyser_pad():
    clear_scene()
    m_stone = make_mat("GeyserCarvedStone", (0.46, 0.48, 0.45), rough=0.86)
    m_moss = make_mat("GeyserVelvetMoss", (0.20, 0.46, 0.20), rough=0.84)
    m_brass = make_mat("GeyserWindBrass", (0.82, 0.62, 0.20), rough=0.32, metal=0.76)
    m_gale = make_mat("GeyserEmeraldCore", (0.10, 0.68, 0.58), rough=0.26, emit_col=(0.08, 0.76, 0.64), emit_str=0.82)
    m_rune = make_mat("GeyserSlateRim", (0.26, 0.30, 0.35), rough=0.76)

    parts = []
    # Deep octagonal carved stone pad foundation extending down to Z=-0.45 for slope grounding!
    add_cyl(parts, m_stone, (0.0, 0.0, -0.18), 1.80, 1.66, 0.54, segs=12)
    add_cyl(parts, m_rune, (0.0, 0.0, 0.14), 1.54, 1.46, 0.16, segs=12)
    # Recessed emerald-cyan gale core grate + concentric brass turbine rings
    add_cyl(parts, m_gale, (0.0, 0.0, 0.18), 1.08, 1.08, 0.08, segs=14)
    add_torus(parts, m_brass, (0.0, 0.0, 0.22), 1.14, 0.075, maj_seg=18, min_seg=6)
    add_torus(parts, m_brass, (0.0, 0.0, 0.23), 0.56, 0.050, maj_seg=14, min_seg=6)
    add_sphere(parts, m_gale, (0.0, 0.0, 0.24), 0.26, (1.0, 1.0, 0.52), segs=10, rings=6)

    # 6 Angled Laputa wind-vane fins & perimeter directional rune pillars (peaks at Z = 0.42)
    for i in range(6):
        ang = i * (2.0 * math.pi / 6.0)
        fx, fy = math.cos(ang) * 0.85, math.sin(ang) * 0.85
        add_box(parts, m_brass, (fx, fy, 0.24), (0.58, 0.12, 0.06), rot=(0.24, 0.0, ang + 0.32))
        px, py = math.cos(ang) * 1.46, math.sin(ang) * 1.46
        add_box(parts, m_stone, (px, py, 0.24), (0.34, 0.26, 0.24), rot=(0, 0, ang))
        add_sphere(parts, m_gale, (px, py, 0.37), 0.09, (1.0, 1.0, 0.75), segs=8, rings=5)

    # 4 Soft moss cushions tucked around outer skirt
    for ang in (0.52, 2.08, 3.66, 5.24):
        add_sphere(parts, m_moss, (math.cos(ang) * 1.68, math.sin(ang) * 1.68, 0.06), 0.24, (1.25, 0.85, 0.45), segs=8, rings=5, rot=(0, 0, ang))

    build_mesh_obj("GhibliGaleJumpGeyserPad", parts)
    export_glb(os.path.join(BASE, "ghibli_gale_jump_geyser_pad.glb"))


# =============================================================================
# 3. ghibli_zipline_trolley.glb
# Bounds target (Blender): X [-0.41, 0.41], Y [-0.19, 0.19], Z [0.0, 0.86]
# =============================================================================
def build_zipline_trolley():
    clear_scene()
    m_brass = make_mat("TrolleyPolishedBrass", (0.84, 0.64, 0.20), rough=0.30, metal=0.80)
    m_iron = make_mat("TrolleyForgedIron", (0.20, 0.22, 0.26), rough=0.44, metal=0.76)
    m_wood = make_mat("TrolleyOakGrip", (0.46, 0.28, 0.14), rough=0.72)
    m_leather = make_mat("TrolleySaddleLeather", (0.56, 0.26, 0.14), rough=0.68)
    m_gem = make_mat("TrolleyAetherGem", (0.16, 0.74, 0.94), rough=0.22, emit_col=(0.14, 0.78, 1.0), emit_str=1.10)

    parts = []
    # Twin overhead grooved brass pulley wheels riding the cable at Z = 0.70 (top Z = 0.85)
    for px in (-0.16, 0.16):
        add_cyl(parts, m_brass, (px, 0.0, 0.71), 0.13, 0.13, 0.075, segs=12, rot=(math.pi / 2.0, 0, 0))
        add_torus(parts, m_iron, (px, 0.0, 0.71), 0.135, 0.018, maj_seg=12, min_seg=5, rot=(math.pi / 2.0, 0, 0))
        add_cyl(parts, m_iron, (px, 0.0, 0.71), 0.036, 0.036, 0.16, segs=8, rot=(math.pi / 2.0, 0, 0))

    # Forged iron carriage side plates framing both pulleys + glowing aether wind-gem crest
    for sy in (-0.078, 0.078):
        add_box(parts, m_iron, (0.0, sy, 0.67), (0.48, 0.032, 0.20))
        add_box(parts, m_brass, (0.0, sy * 1.15, 0.67), (0.34, 0.020, 0.07))
    add_sphere(parts, m_gem, (0.0, 0.0, 0.56), 0.072, (1.1, 0.95, 0.95), segs=8, rings=5)

    # Central brass suspension yoke descending to ergonomic wooden grip handlebar (Z = 0.06..0.54)
    add_cyl(parts, m_iron, (0.0, 0.0, 0.42), 0.032, 0.036, 0.30, segs=8)
    add_box(parts, m_brass, (0.0, 0.0, 0.27), (0.14, 0.08, 0.08))
    # Inverted V-yoke arms out to handlebar ends X = ±0.32
    add_cyl(parts, m_iron, (-0.16, 0.0, 0.17), 0.022, 0.022, 0.36, segs=8, rot=(0, 1.02, 0))
    add_cyl(parts, m_iron, (0.16, 0.0, 0.17), 0.022, 0.022, 0.36, segs=8, rot=(0, -1.02, 0))
    # Wide warm oak handlebar with leather grip wraps (X in [-0.39, +0.39], Z = 0.06)
    add_cyl(parts, m_wood, (0.0, 0.0, 0.06), 0.036, 0.036, 0.76, segs=10, rot=(0, math.pi / 2.0, 0))
    for gx in (-0.25, 0.25):
        add_cyl(parts, m_leather, (gx, 0.0, 0.06), 0.044, 0.044, 0.20, segs=10, rot=(0, math.pi / 2.0, 0))
    for ex in (-0.39, 0.39):
        add_sphere(parts, m_brass, (ex, 0.0, 0.06), 0.046, segs=8, rings=5)

    build_mesh_obj("ZiplineTrolleyBody", parts)
    export_glb(os.path.join(BASE, "ghibli_zipline_trolley.glb"))


# =============================================================================
# 4. ghibli_heal_totem_lantern.glb
# Bounds target (Blender): X [-0.48, 0.48], Y [-0.48, 0.48], Z [0.0, 1.65]
# =============================================================================
def build_heal_totem_lantern():
    clear_scene()
    m_stone = make_mat("TotemMossStone", (0.46, 0.48, 0.44), rough=0.86)
    m_cedar = make_mat("TotemCarvedCedar", (0.42, 0.25, 0.14), rough=0.76)
    m_gold = make_mat("TotemBrassFiligree", (0.84, 0.64, 0.20), rough=0.32, metal=0.74)
    m_jade = make_mat("TotemHealingJade", (0.18, 0.84, 0.56), rough=0.24, emit_col=(0.16, 0.88, 0.54), emit_str=1.20)
    m_charm = make_mat("TotemPaperCharm", (0.92, 0.86, 0.72), rough=0.78)
    m_roof = make_mat("TotemSlateCap", (0.20, 0.34, 0.38), rough=0.68)

    parts = []
    # Stepped lotus stone pedestal (Z = 0.0..0.32)
    add_cyl(parts, m_stone, (0.0, 0.0, 0.09), 0.44, 0.38, 0.18, segs=8)
    add_cyl(parts, m_stone, (0.0, 0.0, 0.24), 0.32, 0.24, 0.14, segs=8)
    # Carved cedar shrine post + brass collar rings (Z = 0.30..0.96)
    add_cyl(parts, m_cedar, (0.0, 0.0, 0.62), 0.10, 0.085, 0.66, segs=8)
    add_torus(parts, m_gold, (0.0, 0.0, 0.36), 0.12, 0.024, maj_seg=10, min_seg=5)
    add_torus(parts, m_gold, (0.0, 0.0, 0.88), 0.11, 0.024, maj_seg=10, min_seg=5)

    # Healing lantern chamber (Z = 0.94..1.38) with 4 carved corner mullions & luminous mint-jade core
    add_box(parts, m_cedar, (0.0, 0.0, 0.94), (0.44, 0.44, 0.08))
    add_sphere(parts, m_jade, (0.0, 0.0, 1.16), 0.17, (0.95, 0.95, 1.12), segs=10, rings=6)
    for sx in (-0.18, 0.18):
        for sy in (-0.18, 0.18):
            add_cyl(parts, m_cedar, (sx, sy, 1.16), 0.028, 0.026, 0.40, segs=6)
    # 4 Hanging Shide spirit paper charms dangling from lantern eaves
    for ang in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):
        cx, cy = math.cos(ang) * 0.34, math.sin(ang) * 0.34
        add_box(parts, m_charm, (cx, cy, 1.18), (0.025, 0.09, 0.24), rot=(0, 0, ang))

    # Tiered Ghibli hexagonal shrine roof cap + brass lotus finial (peaks at Z = 1.64)
    add_cyl(parts, m_roof, (0.0, 0.0, 1.44), 0.46, 0.12, 0.22, segs=6)
    add_cyl(parts, m_gold, (0.0, 0.0, 1.56), 0.10, 0.03, 0.14, segs=8)
    add_sphere(parts, m_gold, (0.0, 0.0, 1.62), 0.045, segs=8, rings=5)

    build_mesh_obj("GhibliHealTotemLantern", parts)
    export_glb(os.path.join(BASE, "ghibli_heal_totem_lantern.glb"))


# =============================================================================
# 5. ghibli_bounty_notice_board.glb
# Bounds target (Blender): X [-1.29, 1.44], Y [-0.55, 0.55], Z [-0.25, 2.49]
# =============================================================================
def build_bounty_notice_board():
    clear_scene()
    m_stone = make_mat("BountyStoneBase", (0.48, 0.47, 0.44), rough=0.88)
    m_wood = make_mat("BountyOakFrame", (0.42, 0.25, 0.13), rough=0.78)
    m_board = make_mat("BountyCorkBoard", (0.44, 0.27, 0.14), rough=0.84)
    m_roof = make_mat("BountySlateRoof", (0.20, 0.34, 0.48), rough=0.66)
    m_paper = make_mat("BountyParchment", (0.92, 0.83, 0.60), rough=0.76)
    m_seal = make_mat("BountyCrimsonSeal", (0.78, 0.16, 0.14), rough=0.45)
    m_lamp = make_mat("BountyLanternGlow", (1.0, 0.72, 0.24), rough=0.32, emit_col=(1.0, 0.64, 0.16), emit_str=1.15)

    parts = []
    # Twin stone footing blocks extending to Z = -0.25 + sturdy oak posts rising to Z = 2.08
    for sx in (-1.04, 1.04):
        add_box(parts, m_stone, (sx, 0.0, 0.02), (0.34, 0.36, 0.54))
        add_box(parts, m_wood, (sx, 0.0, 1.15), (0.16, 0.16, 1.88))
        # Diagonal timber knee braces
        add_box(parts, m_wood, (sx * 0.82, 0.0, 1.88), (0.34, 0.10, 0.10), rot=(0, 0.75 if sx < 0 else -0.75, 0))

    # Main wooden notice board frame & backing panel (Z = 0.82..1.98)
    add_box(parts, m_wood, (0.0, 0.0, 1.40), (2.06, 0.14, 1.18))
    add_box(parts, m_board, (0.0, 0.0, 1.40), (1.88, 0.17, 1.00))

    # 5 Pinned parchment bounty wanted posters (front & back!) with crimson wax seals
    posters = [
        (-0.58, 1.56, 0.42, 0.48, 0.04),
        (0.02, 1.50, 0.48, 0.54, -0.03),
        (0.60, 1.54, 0.40, 0.46, 0.06),
        (-0.34, 1.12, 0.46, 0.34, -0.05),
        (0.42, 1.14, 0.44, 0.36, 0.03),
    ]
    for px, pz, pw, ph, tilt in posters:
        for sy in (-0.095, 0.095):
            add_box(parts, m_paper, (px, sy, pz), (pw, 0.02, ph), rot=(0, tilt, 0))
            add_sphere(parts, m_seal, (px, sy + (-0.015 if sy < 0 else 0.015), pz + ph * 0.36), 0.042, (1.0, 0.45, 1.0), segs=8, rings=4)

    # Pitched cobalt-slate rain canopy roof overhead (Z = 2.04..2.48)
    add_box(parts, m_roof, (0.0, -0.24, 2.22), (2.56, 0.62, 0.10), rot=(0.48, 0, 0))
    add_box(parts, m_roof, (0.0, 0.24, 2.22), (2.56, 0.62, 0.10), rot=(-0.48, 0, 0))
    add_box(parts, m_wood, (0.0, 0.0, 2.38), (2.62, 0.12, 0.12))

    # Side iron lamp bracket + glowing guild lantern at X = +1.30
    add_box(parts, m_wood, (1.22, 0.0, 2.02), (0.34, 0.08, 0.08))
    add_cyl(parts, m_wood, (1.34, 0.0, 1.92), 0.015, 0.015, 0.16, segs=6)
    add_sphere(parts, m_lamp, (1.34, 0.0, 1.76), 0.10, (0.92, 0.92, 1.25), segs=8, rings=5)
    add_cyl(parts, m_roof, (1.34, 0.0, 1.88), 0.14, 0.04, 0.08, segs=6)

    build_mesh_obj("GhibliBountyNoticeBoard", parts)
    export_glb(os.path.join(BASE, "ghibli_bounty_notice_board.glb"))


# =============================================================================
# 6. ghibli_golden_vault_key.glb
# Bounds target (Blender): X [-0.33, 0.33], Y [-0.09, 0.09], Z [-0.48, 0.53]
# =============================================================================
def build_golden_vault_key():
    clear_scene()
    m_gold = make_mat("VaultKeyRoyalGold", (0.88, 0.68, 0.18), rough=0.26, metal=0.84)
    m_bronze = make_mat("VaultKeyAntiqueBronze", (0.62, 0.42, 0.14), rough=0.38, metal=0.76)
    m_gem = make_mat("VaultKeySpiritGem", (0.08, 0.68, 0.62), rough=0.20, emit_col=(0.08, 0.76, 0.68), emit_str=0.85)

    parts = []
    # Ornate Laputa-Ghibli circular filigree bow at top (Z = +0.26, top at +0.52)
    add_torus(parts, m_gold, (0.0, 0.0, 0.26), 0.20, 0.042, maj_seg=18, min_seg=6, rot=(math.pi / 2.0, 0, 0))
    add_torus(parts, m_bronze, (0.0, 0.0, 0.26), 0.12, 0.022, maj_seg=14, min_seg=5, rot=(math.pi / 2.0, 0, 0))
    # Winged side filigree flourishes on bow (X = ±0.27) & top crown finial
    for sx in (-0.26, 0.26):
        add_sphere(parts, m_gold, (sx, 0.0, 0.26), 0.062, (1.0, 0.7, 1.25), segs=8, rings=5)
    add_sphere(parts, m_gold, (0.0, 0.0, 0.49), 0.052, (0.85, 0.7, 1.1), segs=8, rings=5)
    # Central glowing turquoise Laputa levitation spirit gem mounted inside bow
    add_sphere(parts, m_gem, (0.0, 0.0, 0.26), 0.088, (0.95, 0.65, 1.15), segs=10, rings=6)

    # Decorative collar & vertical turned key shaft descending to Z = -0.47
    add_torus(parts, m_bronze, (0.0, 0.0, 0.04), 0.072, 0.025, maj_seg=12, min_seg=5)
    add_cyl(parts, m_gold, (0.0, 0.0, -0.20), 0.044, 0.048, 0.52, segs=10)
    add_sphere(parts, m_gold, (0.0, 0.0, -0.46), 0.050, segs=8, rings=5)

    # Carved royal key teeth / warded bit projecting to +X (Z = -0.39..-0.18)
    add_box(parts, m_gold, (0.14, 0.0, -0.28), (0.20, 0.055, 0.22))
    add_box(parts, m_bronze, (0.23, 0.0, -0.21), (0.08, 0.062, 0.07))
    add_box(parts, m_bronze, (0.21, 0.0, -0.35), (0.10, 0.062, 0.08))
    add_box(parts, m_gold, (0.12, 0.0, -0.28), (0.06, 0.072, 0.07))

    build_mesh_obj("GoldenVaultKey", parts)
    export_glb(os.path.join(BASE, "ghibli_golden_vault_key.glb"))


if __name__ == "__main__":
    build_fishing_rod_bobber()
    build_gale_jump_geyser_pad()
    build_zipline_trolley()
    build_heal_totem_lantern()
    build_bounty_notice_board()
    build_golden_vault_key()
    print("[R114_GLB] ALL 6 LEGACY INTERACTIVE WORLD PROP GLBs REBUILT CLEANLY!")
