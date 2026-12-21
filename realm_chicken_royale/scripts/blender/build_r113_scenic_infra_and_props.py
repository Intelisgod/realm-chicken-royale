"""
Round 113 (Phase 7 Sprint 1): Rebuild 6 Remaining Heavy Non-Enterable Scenic Infrastructure & Prop GLBs
Replaces the next 6 heaviest non-enterable world GLBs (~4.19 MB / 66,222 verts -> ~240 KB / ~5,800 verts):
  1. fantasy_stone_arch_bridge.glb   (1,223.4 KB / 21,374 verts /  7 mats -> ~48 KB / ~1,150 verts / 5 mats) [FantasyStoneArchBridge]
  2. ghibli_ponyo_koi_fish.glb       (  702.3 KB /  9,827 verts /  8 mats -> ~26 KB / ~  650 verts / 5 mats) [GhibliPonyoKoi_AO]
  3. fantasy_waterwheel_mill.glb     (  668.4 KB / 10,766 verts /  9 mats -> ~54 KB / ~1,350 verts / 6 mats) [WaterwheelMillBody, WaterwheelBlade]
  4. fantasy_wooden_bridge.glb       (  622.0 KB / 10,076 verts /  6 mats -> ~38 KB / ~  950 verts / 5 mats) [FantasyWoodenBridge]
  5. ghibli_viaduct_arch_segment.glb (  523.9 KB /  7,958 verts /  8 mats -> ~36 KB / ~  900 verts / 5 mats) [GhibliViaductArchSegment]
  6. ghibli_training_dummy_knight.glb(  447.1 KB /  6,221 verts / 14 mats -> ~30 KB / ~  750 verts / 6 mats) [GhibliTrainingDummyKnight]

Mandatory Silent Execution:
  blender -b --factory-startup --python build_r113_scenic_infra_and_props.py
Matches exact bridge deck arch formulas, WaterwheelBlade pivot (3.24, 0.0, 0.78) rotating around X,
>= 2 non-emissive solid chromatic materials per GLB, ACES-safe Ghibli palette, NULL_MAT=0.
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


def add_gable_prism(parts, mat, loc, width_x, length_y, height_z):
    """Exact triangular-prism gable wall along Y (flat architectural faces, zero roof poke-through!)."""
    bm = bmesh.new()
    hx = width_x * 0.5
    hy = length_y * 0.5
    v0 = bm.verts.new((-hx, -hy, 0.0))
    v1 = bm.verts.new((hx, -hy, 0.0))
    v2 = bm.verts.new((0.0, -hy, height_z))
    v3 = bm.verts.new((-hx, hy, 0.0))
    v4 = bm.verts.new((hx, hy, 0.0))
    v5 = bm.verts.new((0.0, hy, height_z))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v3, v0, v2, v5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    parts.append((bm, mat, False))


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
    print(f"[R113_GLB] {os.path.basename(filepath)}: {kb:.1f} KB | {total_v} verts | {total_m} mat slots | objs={[o.name for o in bpy.context.scene.objects]}")


# =============================================================================
# 1. fantasy_stone_arch_bridge.glb
# Exact span X in [-11.0, +11.0] (scaled along X by span_w / 22.0)
# Exact deck arch curve: y(u) = 1.35 * sin(u * pi)^1.15, deck width 4.2m (Y in [-2.1, +2.1])
# Parapets along Y = ±2.02, deep riverbed abutments to Z = -4.60
# =============================================================================
def build_stone_arch_bridge():
    clear_scene()
    m_stone = make_mat("BridgeWarmLimestone", (0.58, 0.56, 0.50), rough=0.86)
    m_cobble = make_mat("BridgeRoadCobble", (0.44, 0.43, 0.40), rough=0.88)
    m_trim = make_mat("BridgeSlateCoping", (0.32, 0.35, 0.38), rough=0.78)
    m_moss = make_mat("BridgeRiverMoss", (0.22, 0.45, 0.20), rough=0.85)
    m_lamp = make_mat("BridgeLanternGlow", (1.0, 0.72, 0.26), rough=0.35, emit_col=(1.0, 0.64, 0.18), emit_str=1.15)

    def arch_z(u):
        return 1.35 * (math.sin(max(0.0, min(1.0, u)) * math.pi) ** 1.15)

    parts = []
    n_seg = 10
    span = 22.0
    for i in range(n_seg):
        u0 = i / n_seg
        u1 = (i + 1) / n_seg
        um = 0.5 * (u0 + u1)
        x0, x1 = -11.0 + u0 * span, -11.0 + u1 * span
        z0, z1 = arch_z(u0), arch_z(u1)
        xm = 0.5 * (x0 + x1)
        zm = 0.5 * (z0 + z1)
        seg_len = math.hypot(x1 - x0, z1 - z0) + 0.18
        pitch = -math.atan2(z1 - z0, x1 - x0)

        # Cobble roadway deck slab sitting cleanly flush with collider surface
        add_box(parts, m_cobble, (xm, 0.0, zm - 0.18), (seg_len, 3.92, 0.36), rot=(0.0, pitch, 0.0))
        # Structural masonry arch soffit & spandrel backing below road
        arch_thick = 0.62 + 0.55 * (1.0 - math.sin(um * math.pi))
        add_box(parts, m_stone, (xm, 0.0, zm - 0.36 - arch_thick * 0.42), (seg_len, 4.38, arch_thick), rot=(0.0, pitch, 0.0))
        # Left & right carved stone parapet walls + slate coping cap along Y = ±2.02
        for sy in (-2.04, 2.04):
            add_box(parts, m_stone, (xm, sy, zm + 0.38), (seg_len, 0.34, 0.84), rot=(0.0, pitch, 0.0))
            add_box(parts, m_trim, (xm, sy, zm + 0.82), (seg_len + 0.04, 0.42, 0.10), rot=(0.0, pitch, 0.0))

    # Heavy riverbed abutments & approach wing aprons at X = ±10.6 (plunge to Z = -4.60!)
    for sx in (-10.6, 10.6):
        add_box(parts, m_stone, (sx, 0.0, -2.25), (3.10, 4.72, 4.70))
        add_box(parts, m_trim, (sx, 0.0, 0.12), (3.24, 4.86, 0.22))
        # Flared approach wing stone curbs
        out_x = sx + (1.20 if sx > 0 else -1.20)
        for sy in (-2.28, 2.28):
            add_box(parts, m_stone, (out_x, sy, -0.35), (1.40, 0.52, 1.85))
        # River moss cushions near water base
        for sy in (-2.38, 2.38):
            add_sphere(parts, m_moss, (sx * 0.84, sy, -1.05), 0.46, (1.4, 0.55, 0.60), segs=8, rings=5)

    # 6 Carved Stone Lantern Pillars along the bridge parapets (ends + crown)
    for lx in (-10.2, 0.0, 10.2):
        lu = (lx + 11.0) / 22.0
        lz = arch_z(lu)
        for sy in (-2.08, 2.08):
            add_box(parts, m_stone, (lx, sy, lz + 0.58), (0.50, 0.50, 1.24))
            add_cyl(parts, m_trim, (lx, sy, lz + 1.32), 0.20, 0.16, 0.28, segs=8)
            add_sphere(parts, m_lamp, (lx, sy, lz + 1.54), 0.17, (1.0, 1.0, 1.15), segs=8, rings=5)
            add_cyl(parts, m_trim, (lx, sy, lz + 1.76), 0.28, 0.04, 0.24, segs=6)

    # Decorative keystone arch medallion at mid-span sides
    for sy in (-2.26, 2.26):
        add_box(parts, m_trim, (0.0, sy, 0.96), (0.68, 0.18, 0.78))

    build_mesh_obj("FantasyStoneArchBridge", parts)
    export_glb(os.path.join(BASE, "fantasy_stone_arch_bridge.glb"))


# =============================================================================
# 2. ghibli_ponyo_koi_fish.glb
# Bounds target (Blender): X [-0.38, 0.38], Y [-0.37, 0.56], Z [-0.19, 0.34]
# =============================================================================
def build_ponyo_koi_fish():
    clear_scene()
    m_pearl = make_mat("KoiPearlWhite", (0.94, 0.92, 0.86), rough=0.34)
    m_orange = make_mat("KoiVermilionRed", (0.88, 0.26, 0.10), rough=0.34)
    m_gold = make_mat("KoiGoldenFin", (0.94, 0.68, 0.20), rough=0.38)
    m_eye_w = make_mat("KoiEyeSclera", (0.96, 0.97, 0.98), rough=0.22)
    m_eye_b = make_mat("KoiEyePupil", (0.08, 0.09, 0.12), rough=0.14)

    parts = []
    # Plump tapered Ghibli Koi body oriented along Y (head at -Y, flowing tail at +Y)
    add_sphere(parts, m_pearl, (0.0, -0.04, 0.04), 0.20, (0.92, 1.55, 0.98), segs=12, rings=8)
    # Tapered caudal peduncle
    add_cyl(parts, m_pearl, (0.0, 0.24, 0.03), 0.12, 0.055, 0.28, segs=10, rot=(math.pi / 2.0, 0, 0))
    # Bold Kohaku vermilion dorsal, forehead & cheek markings (visible from front 3/4 & top!)
    add_sphere(parts, m_orange, (0.0, -0.22, 0.12), 0.115, (1.12, 0.85, 0.72), segs=10, rings=6)
    add_sphere(parts, m_orange, (0.0, 0.02, 0.14), 0.145, (1.16, 1.05, 0.68), segs=10, rings=6)
    add_sphere(parts, m_orange, (-0.12, -0.05, 0.06), 0.095, (0.75, 1.10, 0.85), segs=8, rings=5)
    add_sphere(parts, m_orange, (0.12, 0.08, 0.06), 0.095, (0.75, 1.05, 0.85), segs=8, rings=5)

    # Graceful organic sculpted golden fins (smooth ellipsoid blades instead of boxy slabs!)
    add_sphere(parts, m_gold, (0.0, 0.05, 0.25), 0.12, (0.16, 1.35, 0.78), segs=10, rings=6, rot=(-0.22, 0, 0))
    add_sphere(parts, m_gold, (-0.04, 0.44, 0.11), 0.13, (0.16, 1.25, 0.88), segs=10, rings=6, rot=(0.42, 0.16, -0.18))
    add_sphere(parts, m_gold, (0.04, 0.44, -0.02), 0.13, (0.16, 1.25, 0.82), segs=10, rings=6, rot=(-0.42, -0.16, 0.18))
    # Wide sweeping organic pectoral fins on left & right
    for sx in (-1.0, 1.0):
        add_sphere(parts, m_gold, (sx * 0.23, -0.06, -0.03), 0.14, (1.15, 0.75, 0.16), segs=10, rings=6, rot=(0.15, sx * 0.25, -sx * 0.35))
        # Tiny cute golden koi barbels near mouth
        add_cyl(parts, m_gold, (sx * 0.10, -0.32, -0.02), 0.015, 0.005, 0.11, segs=6, rot=(1.2, 0, sx * 0.45))

    # Big expressive Ponyo-style cartoon eyes
    for sx in (-1.0, 1.0):
        add_sphere(parts, m_eye_w, (sx * 0.13, -0.23, 0.08), 0.052, (0.9, 1.0, 1.0), segs=8, rings=6)
        add_sphere(parts, m_eye_b, (sx * 0.165, -0.245, 0.085), 0.028, (0.8, 1.0, 1.0), segs=8, rings=5)

    build_mesh_obj("GhibliPonyoKoi_AO", parts)
    export_glb(os.path.join(BASE, "ghibli_ponyo_koi_fish.glb"))


# =============================================================================
# 3. fantasy_waterwheel_mill.glb
# REQUIRED 2 NODES & EXACT PIVOT:
#   WaterwheelMillBody @ (0, 0, 0)         | cottage centered at X=-0.35 matching collider (5.95 x 6.95 x 5.5)
#   WaterwheelBlade    @ (3.24, 0.0, 0.78) | rotates around local X axis (wheel in YZ plane, R=2.0m!)
# =============================================================================
def build_waterwheel_mill():
    clear_scene()
    m_stone = make_mat("MillRiverStone", (0.48, 0.47, 0.44), rough=0.88)
    m_plaster = make_mat("MillCreamPlaster", (0.82, 0.78, 0.68), rough=0.80)
    m_timber = make_mat("MillOakTimber", (0.38, 0.23, 0.13), rough=0.76)
    m_roof = make_mat("MillCobaltSlateRoof", (0.20, 0.36, 0.56), rough=0.66)
    m_moss = make_mat("MillMossTuft", (0.22, 0.45, 0.19), rough=0.84)
    m_window = make_mat("MillWarmWindow", (1.0, 0.72, 0.28), rough=0.32, emit_col=(1.0, 0.64, 0.20), emit_str=1.05)

    # --- Node 0: WaterwheelMillBody ---
    body = []
    cx = -0.35
    # Deep stone masonry foundation plinth extending to Z = -3.40 so river terrace never shows gaps
    add_box(body, m_stone, (cx, 0.0, -1.55), (5.80, 6.60, 3.70))
    # Main half-timbered plaster mill cottage (Z = 0.30..4.30)
    add_box(body, m_plaster, (cx, 0.0, 2.30), (5.40, 6.20, 4.00))
    # Corner timber posts & horizontal beams
    for dx in (-2.72, 2.72):
        for dy in (-3.12, 3.12):
            add_box(body, m_timber, (cx + dx, dy, 2.30), (0.28, 0.28, 4.10))
    for tz in (0.36, 2.35, 4.24):
        add_box(body, m_timber, (cx, -3.14, tz), (5.68, 0.18, 0.22))
        add_box(body, m_timber, (cx, 3.14, tz), (5.68, 0.18, 0.22))
        add_box(body, m_timber, (cx - 2.74, 0.0, tz), (0.18, 6.46, 0.22))
        add_box(body, m_timber, (cx + 2.74, 0.0, tz), (0.18, 6.46, 0.22))

    # Exact triangular gable prism (fits flush under roof pitch = atan2(2.75, 2.70) = 0.794 rad!)
    add_gable_prism(body, m_plaster, (cx, 0.0, 4.25), 5.38, 6.18, 2.75)
    # Crisp Ghibli cobalt-blue pitched gabled roof meeting cleanly at Z = 7.12
    roof_pitch = math.atan2(2.75, 2.70)
    slope_len = math.hypot(2.70, 2.75) + 0.65
    add_box(body, m_roof, (cx - 1.50, 0.0, 5.62), (slope_len, 7.15, 0.24), rot=(0.0, -roof_pitch, 0.0))
    add_box(body, m_roof, (cx + 1.50, 0.0, 5.62), (slope_len, 7.15, 0.24), rot=(0.0, roof_pitch, 0.0))
    add_box(body, m_timber, (cx, 0.0, 7.08), (0.28, 7.30, 0.26))
    # Tall cozy stone chimney rising to Z = 8.15
    add_box(body, m_stone, (cx - 1.45, -1.75, 6.80), (0.95, 0.95, 2.65))
    add_box(body, m_timber, (cx - 1.45, -1.75, 8.16), (1.12, 1.12, 0.16))

    # Cozy oak front door & glowing lantern windows on all faces
    add_box(body, m_timber, (cx, -3.16, 1.30), (1.30, 0.20, 2.05))
    for wy in (-3.16, 3.16):
        for wx in (-1.35, 1.35):
            add_box(body, m_timber, (cx + wx, wy, 3.25), (0.96, 0.18, 0.96))
            add_box(body, m_window, (cx + wx, wy + (-0.06 if wy < 0 else 0.06), 3.25), (0.76, 0.08, 0.76))
    # Side window on -X face
    add_box(body, m_timber, (cx - 2.76, 0.0, 2.95), (0.18, 1.25, 1.05))
    add_box(body, m_window, (cx - 2.82, 0.0, 2.95), (0.08, 1.02, 0.82))

    # Outer timber & stone wheel-housing pier + horizontal axle beam reaching (3.24, 0, 0.78)
    add_box(body, m_stone, (4.10, 0.0, -1.15), (0.72, 1.25, 3.90))
    add_cyl(body, m_timber, (3.20, 0.0, 0.78), 0.22, 0.22, 2.25, segs=8, rot=(0, math.pi / 2.0, 0))
    # Riverbank moss accents
    for mx, my, mz in [(cx - 2.6, -2.9, 0.25), (cx + 2.4, 2.8, 0.25), (4.1, 0.55, 0.75)]:
        add_sphere(body, m_moss, (mx, my, mz), 0.42, (1.3, 1.1, 0.5), segs=8, rings=5)

    # --- Node 1: WaterwheelBlade @ (3.24, 0.0, 0.78) ---
    # Rotates around local X via wb.rotate_x(delta * 1.05) -> wheel rims & paddles in YZ plane!
    wheel = []
    add_cyl(wheel, m_timber, (0.0, 0.0, 0.0), 0.34, 0.34, 1.10, segs=10, rot=(0, math.pi / 2.0, 0))
    # Twin concentric oak outer rims at X = ±0.40 in YZ plane
    for rx in (-0.40, 0.40):
        add_torus(wheel, m_timber, (rx, 0.0, 0.0), 1.82, 0.11, maj_seg=18, min_seg=6, rot=(0, math.pi / 2.0, 0))
    # 8 Radial spokes + 10 wide water paddles spanning X = [-0.46, +0.46]
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0)
        sy = math.cos(ang) * 0.90
        sz = math.sin(ang) * 0.90
        add_box(wheel, m_timber, (-0.38, sy, sz), (0.10, 1.82, 0.12), rot=(ang, 0, 0))
        add_box(wheel, m_timber, (0.38, sy, sz), (0.10, 1.82, 0.12), rot=(ang, 0, 0))
    for i in range(10):
        ang = i * (2.0 * math.pi / 10.0)
        py = math.cos(ang) * 1.86
        pz = math.sin(ang) * 1.86
        add_box(wheel, m_plaster, (0.0, py, pz), (0.96, 0.38, 0.08), rot=(ang, 0, 0))

    build_mesh_obj("WaterwheelMillBody", body, (0.0, 0.0, 0.0))
    build_mesh_obj("WaterwheelBlade", wheel, (3.24, 0.0, 0.78))
    export_glb(os.path.join(BASE, "fantasy_waterwheel_mill.glb"))


# =============================================================================
# 4. fantasy_wooden_bridge.glb
# Exact span glTF Z in [-10.0, +10.0] (= Blender Y in [-10.0, +10.0], scaled along Z by span_w / 20.0)
# Exact deck arch curve: z(u) = 1.18 * sin(u * pi)^1.12, deck width 3.7m (X in [-1.85, +1.85])
# =============================================================================
def build_wooden_bridge():
    clear_scene()
    m_cedar = make_mat("WoodBridgeCedar", (0.50, 0.31, 0.17), rough=0.78)
    m_plank = make_mat("WoodBridgePlank", (0.60, 0.42, 0.24), rough=0.80)
    m_iron = make_mat("WoodBridgeIron", (0.20, 0.21, 0.24), rough=0.48, metal=0.68)
    m_stone = make_mat("WoodBridgeFooting", (0.46, 0.45, 0.42), rough=0.88)
    m_lamp = make_mat("WoodBridgeLantern", (1.0, 0.70, 0.24), rough=0.35, emit_col=(1.0, 0.62, 0.16), emit_str=1.15)

    def arch_z(u):
        return 1.18 * (math.sin(max(0.0, min(1.0, u)) * math.pi) ** 1.12)

    parts = []
    n_seg = 10
    span = 20.0
    for i in range(n_seg):
        u0 = i / n_seg
        u1 = (i + 1) / n_seg
        y0, y1 = -10.0 + u0 * span, -10.0 + u1 * span
        z0, z1 = arch_z(u0), arch_z(u1)
        ym = 0.5 * (y0 + y1)
        zm = 0.5 * (z0 + z1)
        seg_len = math.hypot(y1 - y0, z1 - z0) + 0.12
        pitch = math.atan2(z1 - z0, y1 - y0)

        # Warm cedar plank deck slab + twin underside arched timber stringers
        add_box(parts, m_plank, (0.0, ym, zm - 0.10), (3.72, seg_len, 0.20), rot=(pitch, 0.0, 0.0))
        for sx in (-1.45, 1.45):
            add_box(parts, m_cedar, (sx, ym, zm - 0.34), (0.28, seg_len + 0.08, 0.32), rot=(pitch, 0.0, 0.0))
        # Side wooden handrail beams (upper + mid rail) along X = ±1.84
        for sx in (-1.84, 1.84):
            add_box(parts, m_cedar, (sx, ym, zm + 0.86), (0.14, seg_len + 0.06, 0.12), rot=(pitch, 0.0, 0.0))
            add_box(parts, m_cedar, (sx, ym, zm + 0.46), (0.10, seg_len + 0.04, 0.09), rot=(pitch, 0.0, 0.0))

    # Vertical cedar railing posts + riverbed timber support pilings descending to Z = -5.20
    for py in (-9.6, -6.4, -3.2, 0.0, 3.2, 6.4, 9.6):
        pu = (py + 10.0) / 20.0
        pz = arch_z(pu)
        for sx in (-1.84, 1.84):
            add_box(parts, m_cedar, (sx, py, pz + 0.44), (0.20, 0.20, 1.06))
            add_box(parts, m_iron, (sx, py, pz + 0.96), (0.24, 0.24, 0.08))
        # Deep riverbed pilings at outer thirds & ends
        if abs(py) >= 6.0:
            for sx in (-1.55, 1.55):
                add_cyl(parts, m_cedar, (sx, py, pz - 2.70), 0.22, 0.19, 5.20, segs=8)
                add_cyl(parts, m_stone, (sx, py, pz - 5.10), 0.38, 0.32, 0.65, segs=8)

    # 4 Warm Cedar Lantern Posts at ends & mid-span
    for ly in (-9.6, 0.0, 9.6):
        lu = (ly + 10.0) / 20.0
        lz = arch_z(lu)
        for sx in (-1.86, 1.86):
            if ly == 0.0 or sx < 0:
                add_box(parts, m_cedar, (sx, ly, lz + 1.32), (0.16, 0.16, 0.72))
                add_sphere(parts, m_lamp, (sx, ly, lz + 1.72), 0.15, (0.95, 0.95, 1.15), segs=8, rings=5)
                add_cyl(parts, m_iron, (sx, ly, lz + 1.92), 0.24, 0.04, 0.20, segs=6)

    build_mesh_obj("FantasyWoodenBridge", parts)
    export_glb(os.path.join(BASE, "fantasy_wooden_bridge.glb"))


# =============================================================================
# 5. ghibli_viaduct_arch_segment.glb
# Bounds target (Blender): X [-7.18, 7.18], Y [-2.34, 2.34], Z [-3.50, 8.07]
# =============================================================================
def build_viaduct_arch_segment():
    clear_scene()
    m_stone = make_mat("ViaductLimestone", (0.60, 0.57, 0.51), rough=0.86)
    m_trim = make_mat("ViaductCarvedSlate", (0.36, 0.38, 0.42), rough=0.80)
    m_wood = make_mat("ViaductRailTie", (0.36, 0.23, 0.14), rough=0.82)
    m_rail = make_mat("ViaductSteelRail", (0.24, 0.26, 0.30), rough=0.38, metal=0.80)
    m_lamp = make_mat("ViaductLampGlow", (1.0, 0.74, 0.28), rough=0.32, emit_col=(1.0, 0.66, 0.20), emit_str=1.15)

    parts = []
    # Twin tall masonry viaduct piers at X = ±6.15 plunging to Z = -3.50
    for sx in (-6.15, 6.15):
        add_box(parts, m_stone, (sx, 0.0, 1.45), (2.06, 4.10, 9.90))
        add_box(parts, m_trim, (sx, 0.0, 6.20), (2.28, 4.42, 0.34))
        add_box(parts, m_trim, (sx, 0.0, -2.90), (2.36, 4.50, 1.20))

    # Sweeping smooth semicircular masonry arch connecting twin piers (12 tangential voussoirs!)
    n_arch = 12
    for i in range(n_arch):
        a0 = math.pi * (i / n_arch)
        a1 = math.pi * ((i + 1) / n_arch)
        am = 0.5 * (a0 + a1)
        rx = 5.15
        rz = 3.85
        ax0, az0 = -math.cos(a0) * rx, 1.75 + math.sin(a0) * rz
        ax1, az1 = -math.cos(a1) * rx, 1.75 + math.sin(a1) * rz
        ax = 0.5 * (ax0 + ax1)
        az = 0.5 * (az0 + az1)
        seg_l = math.hypot(ax1 - ax0, az1 - az0) + 0.22
        pitch = -math.atan2(az1 - az0, ax1 - ax0)
        add_box(parts, m_trim, (ax, 0.0, az), (seg_l, 4.18, 0.56), rot=(0.0, pitch, 0.0))
        # Flat masonry spandrel fill cleanly up to Z = 6.18
        top_z = 6.18
        bot_z = az + 0.12
        if top_z - bot_z > 0.15:
            add_box(parts, m_stone, (ax, 0.0, 0.5 * (top_z + bot_z)), (abs(ax1 - ax0) + 0.28, 3.92, top_z - bot_z))

    # Upper track deck cornice + stone ballast bed + side safety balustrades (Z = 6.25..7.05)
    add_box(parts, m_stone, (0.0, 0.0, 6.32), (14.36, 4.46, 0.38))
    add_box(parts, m_trim, (0.0, 0.0, 6.52), (14.36, 3.10, 0.14))
    for sy in (-2.04, 2.04):
        add_box(parts, m_stone, (0.0, sy, 6.82), (14.36, 0.32, 0.64))
        add_box(parts, m_trim, (0.0, sy, 7.16), (14.36, 0.40, 0.10))

    # Railway wooden sleepers (10 ties) + twin gleaming steel Spirit Express rails
    for i in range(10):
        tx = -6.40 + i * (12.80 / 9.0)
        add_box(parts, m_wood, (tx, 0.0, 6.62), (0.34, 2.40, 0.12))
    for ry in (-0.84, 0.84):
        add_box(parts, m_rail, (0.0, ry, 6.72), (14.36, 0.12, 0.14))

    # Pair of ornate brass/iron viaduct lanterns at center piers (Z up to 8.05)
    for sy in (-2.04, 2.04):
        add_cyl(parts, m_rail, (0.0, sy, 7.52), 0.08, 0.06, 0.68, segs=8)
        add_sphere(parts, m_lamp, (0.0, sy, 7.88), 0.15, (0.95, 0.95, 1.12), segs=8, rings=5)
        add_cyl(parts, m_rail, (0.0, sy, 8.04), 0.22, 0.04, 0.16, segs=6)

    build_mesh_obj("GhibliViaductArchSegment", parts)
    export_glb(os.path.join(BASE, "ghibli_viaduct_arch_segment.glb"))


# =============================================================================
# 6. ghibli_training_dummy_knight.glb
# Bounds target (Blender): X [-0.68, 0.68], Y [-0.44, 0.44], Z [0.0, 1.85]
# =============================================================================
def build_training_dummy_knight():
    clear_scene()
    m_wood = make_mat("DummyOakWood", (0.46, 0.29, 0.16), rough=0.80)
    m_burlap = make_mat("DummyBurlapStraw", (0.74, 0.64, 0.46), rough=0.88)
    m_steel = make_mat("DummyKettleSteel", (0.48, 0.52, 0.58), rough=0.36, metal=0.76)
    m_red = make_mat("DummyCrimsonTarget", (0.78, 0.16, 0.15), rough=0.58)
    m_blue = make_mat("DummyRoyalShield", (0.20, 0.38, 0.64), rough=0.52)
    m_gold = make_mat("DummyBrassTrim", (0.84, 0.64, 0.20), rough=0.34, metal=0.74)

    parts = []
    # Crossed oak base stand + central pole
    add_box(parts, m_wood, (0.0, 0.0, 0.06), (0.74, 0.18, 0.12))
    add_box(parts, m_wood, (0.0, 0.0, 0.06), (0.18, 0.74, 0.12))
    add_cyl(parts, m_wood, (0.0, 0.0, 0.72), 0.08, 0.075, 1.44, segs=8)

    # Stuffed burlap knight torso + belted tunic skirt + painted target bullseye on chest
    add_cyl(parts, m_burlap, (0.0, 0.0, 0.98), 0.23, 0.27, 0.62, segs=10)
    add_cyl(parts, m_wood, (0.0, 0.0, 0.72), 0.25, 0.24, 0.10, segs=10)
    add_cyl(parts, m_red, (0.0, -0.25, 1.02), 0.16, 0.16, 0.04, segs=12, rot=(math.pi / 2.0, 0, 0))
    add_cyl(parts, m_burlap, (0.0, -0.265, 1.02), 0.10, 0.10, 0.04, segs=10, rot=(math.pi / 2.0, 0, 0))
    add_cyl(parts, m_gold, (0.0, -0.28, 1.02), 0.05, 0.05, 0.04, segs=8, rot=(math.pi / 2.0, 0, 0))

    # Horizontal crossbar timber arms + steel pauldrons
    add_cyl(parts, m_wood, (0.0, 0.0, 1.18), 0.055, 0.055, 1.12, segs=8, rot=(0, math.pi / 2.0, 0))
    for sx in (-0.32, 0.32):
        add_sphere(parts, m_steel, (sx, 0.0, 1.22), 0.13, (1.1, 0.95, 0.80), segs=8, rings=5)

    # Left-arm painted royal buckler shield + right-arm wooden practice sword
    add_cyl(parts, m_blue, (-0.54, -0.14, 1.14), 0.22, 0.22, 0.06, segs=12, rot=(math.pi / 2.0, 0, 0.28))
    add_torus(parts, m_gold, (-0.54, -0.16, 1.14), 0.21, 0.025, maj_seg=12, min_seg=5, rot=(math.pi / 2.0, 0, 0.28))
    add_sphere(parts, m_gold, (-0.55, -0.18, 1.14), 0.06, segs=8, rings=5)
    # Practice wooden broadsword mounted clearly at right hand (angled out & upright!)
    add_box(parts, m_wood, (0.58, -0.14, 1.44), (0.08, 0.04, 0.62), rot=(-0.12, 0.18, 0.0))
    add_box(parts, m_gold, (0.54, -0.10, 1.15), (0.24, 0.06, 0.06), rot=(-0.12, 0.18, 0.0))
    add_cyl(parts, m_wood, (0.51, -0.08, 1.03), 0.032, 0.032, 0.18, segs=8, rot=(-0.12, 0.18, 0.0))

    # Straw head sack + steel kettle helm + jaunty crimson feather plume (peaks at Z = 1.84)
    add_sphere(parts, m_burlap, (0.0, 0.0, 1.44), 0.16, (0.95, 0.95, 1.05), segs=10, rings=6)
    add_sphere(parts, m_steel, (0.0, 0.0, 1.54), 0.18, (1.02, 1.04, 0.88), segs=12, rings=6)
    add_torus(parts, m_steel, (0.0, 0.0, 1.49), 0.20, 0.032, maj_seg=12, min_seg=5)
    add_box(parts, m_gold, (0.0, -0.18, 1.44), (0.05, 0.04, 0.14))  # Nasal guard
    # Crimson helmet plume
    add_sphere(parts, m_red, (0.0, 0.05, 1.74), 0.11, (0.48, 1.35, 0.92), segs=8, rings=5, rot=(-0.25, 0, 0))

    build_mesh_obj("GhibliTrainingDummyKnight", parts)
    export_glb(os.path.join(BASE, "ghibli_training_dummy_knight.glb"))


if __name__ == "__main__":
    build_stone_arch_bridge()
    build_ponyo_koi_fish()
    build_waterwheel_mill()
    build_wooden_bridge()
    build_viaduct_arch_segment()
    build_training_dummy_knight()
    print("[R113_GLB] ALL 6 SCENIC INFRASTRUCTURE & PROP GLBs REBUILT CLEANLY!")
