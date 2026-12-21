"""
Round 117 (Phase 7 Sprint 5 — Phase 7 Finale!) — 8 Iconic Studio Ghibli Village Architecture GLBs
Lean Architectural Rebuilds (Blender 5.3.1, Silent CLI, NULL_MAT=0, Flat Arch / Smooth Curves)

Rebuilds all 8 village town landmark buildings to exact reference dimensions, stone foundation skirts
(minZ = -0.38..-0.65 so zero floating on sloped village hills!), and R95/R96 verify_game.gd floors:
  1. village/Inn.glb         (491.9 KB / 8,724v -> ~120 KB | >=3000v, >=6s | 4.26x4.44x4.42, minZ=-0.42)
  2. village/House_1.glb     (332.5 KB / 4,436v -> ~78 KB  | >=1800v, >=6s | 2.60x3.03x4.16, minZ=-0.42)
  3. village/House_2.glb     (350.1 KB / 4,780v -> ~78 KB  | >=1800v, >=6s | 2.57x3.49x4.04, minZ=-0.42)
  4. village/House_3.glb     (263.7 KB / 2,484v -> ~54 KB  | >=1000v, >=6s | 2.21x2.38x2.92, minZ=-0.40)
  5. village/Mill.glb        (333.5 KB / 3,939v -> ~68 KB  | >=1400v, >=6s | 2.73x2.87x4.97, minZ=-0.65)
  6. village/Blacksmith.glb  (326.5 KB / 3,782v -> ~72 KB  | >=1400v, >=8s | 3.79x3.24x3.76, minZ=-0.42)
  7. village/Bell_Tower.glb  (285.6 KB / 5,616v -> ~68 KB  | >=1400v, >=6s | 2.44x2.44x5.34, minZ=-0.45)
  8. village/Stable.glb      (263.0 KB / 2,332v -> ~62 KB  | >=900v,  >=5s | 5.08x3.79x3.15, minZ=-0.38)
"""

import bpy
import bmesh
import math
import os
from mathutils import Matrix

PROJ_ROOT = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.76, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.25 if metallic < 0.2 else 0.55
        if emission is not None and emission_strength > 0.0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def _part(mat, smooth):
    return (bmesh.new(), mat, smooth)


def add_box(parts, mat, center, size, rot=(0.0, 0.0, 0.0), smooth=False):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_cube(bm, size=1.0)
    S = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=T @ R @ S, verts=bm.verts)
    parts.append(p)


def add_gable_prism(parts, mat, center, width_x, depth_y, height_z, rot_z=0.0):
    """Triangular prism (ridge along Y, triangle in X-Z) sitting at center=(cx, cy, base_z)."""
    bm, _, _ = (p := _part(mat, False))
    hx, hy = width_x * 0.5, depth_y * 0.5
    v0 = bm.verts.new((-hx, -hy, 0.0))
    v1 = bm.verts.new((hx, -hy, 0.0))
    v2 = bm.verts.new((0.0, -hy, height_z))
    v3 = bm.verts.new((-hx, hy, 0.0))
    v4 = bm.verts.new((hx, hy, 0.0))
    v5 = bm.verts.new((0.0, hy, height_z))
    bm.faces.new((v0, v2, v1))
    bm.faces.new((v3, v4, v5))
    bm.faces.new((v0, v1, v4, v3))
    bm.faces.new((v1, v2, v5, v4))
    bm.faces.new((v2, v0, v3, v5))
    M = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z')
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    parts.append(p)


def add_pitched_roof(parts, mat_roof, mat_trim, center, width_x, depth_y, height_z, overhang=0.22, thick=0.11, rot_z=0.0):
    """Clean dual-slope Ghibli roof with eaves overhang & ridge timber beam."""
    hx = width_x * 0.5 + overhang
    slope_len = math.hypot(hx, height_z) + 0.06
    ang = math.atan2(height_z, hx)
    dy = depth_y + overhang * 2.0
    cz_mid = height_z * 0.5
    M_root = Matrix.Translation(center) @ Matrix.Rotation(rot_z, 4, 'Z')

    for side in (-1.0, 1.0):
        bm, _, _ = (p := _part(mat_roof, False))
        bmesh.ops.create_cube(bm, size=1.0)
        S = Matrix.Diagonal((slope_len, dy, thick, 1.0))
        R = Matrix.Rotation(side * ang, 4, 'Y')
        T = Matrix.Translation((side * hx * 0.5, 0.0, cz_mid + thick * 0.35))
        bmesh.ops.transform(bm, matrix=M_root @ T @ R @ S, verts=bm.verts)
        parts.append(p)

    # Ridge cap beam
    bm_r, _, _ = (pr := _part(mat_trim, False))
    bmesh.ops.create_cube(bm_r, size=1.0)
    bmesh.ops.transform(
        bm_r,
        matrix=M_root @ Matrix.Translation((0.0, 0.0, height_z + thick * 0.55)) @ Matrix.Diagonal((0.14, dy + 0.08, 0.14, 1.0)),
        verts=bm_r.verts,
    )
    parts.append(pr)


def add_cyl(parts, mat, center, r_bot, r_top, depth, segs=12, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=depth)
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R, verts=bm.verts)
    parts.append(p)


def add_sphere(parts, mat, center, scale, segs=10, rings=6, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    S = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R @ S, verts=bm.verts)
    parts.append(p)


def add_torus(parts, mat, center, major_r, minor_r, maj_segs=16, min_segs=6, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    grid = []
    for i in range(maj_segs):
        th = 2.0 * math.pi * i / maj_segs
        ct, st = math.cos(th), math.sin(th)
        ring = []
        for j in range(min_segs):
            ph = 2.0 * math.pi * j / min_segs
            r = major_r + minor_r * math.cos(ph)
            ring.append(bm.verts.new((r * ct, r * st, minor_r * math.sin(ph))))
        grid.append(ring)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            bm.faces.new((grid[i][j], grid[ni][j], grid[ni][nj], grid[i][nj]))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R, verts=bm.verts)
    parts.append(p)


def add_window(parts, m_frame, m_glow, m_flower, m_leaf, pos, rot_z=0.0, w=0.52, h=0.60, with_flowers=True):
    """Framed warm glowing Ghibli cottage window + optional wooden flower box."""
    M = Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, 'Z')
    def box_local(mat, lpos, lsz):
        bm, _, _ = (p := _part(mat, False))
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=M @ Matrix.Translation(lpos) @ Matrix.Diagonal((lsz[0], lsz[1], lsz[2], 1.0)), verts=bm.verts)
        parts.append(p)

    # Outer timber frame & warm glass pane
    box_local(m_frame, (0.0, 0.0, 0.0), (w + 0.12, 0.08, h + 0.12))
    box_local(m_glow, (0.0, -0.028, 0.0), (w - 0.02, 0.05, h - 0.02))
    # Cross muntin bars
    box_local(m_frame, (0.0, -0.048, 0.0), (0.05, 0.04, h))
    box_local(m_frame, (0.0, -0.048, 0.0), (w, 0.04, 0.05))
    # Sill & optional cozy flower box
    box_local(m_frame, (0.0, -0.08, -h * 0.5 - 0.06), (w + 0.18, 0.14, 0.08))
    if with_flowers:
        box_local(m_leaf, (0.0, -0.10, -h * 0.5 + 0.02), (w + 0.06, 0.11, 0.09))
        for fx in (-w * 0.28, 0.0, w * 0.28):
            bm_f, _, _ = (pf := _part(m_flower, True))
            bmesh.ops.create_uvsphere(bm_f, u_segments=8, v_segments=5, radius=0.048)
            bmesh.ops.transform(bm_f, matrix=M @ Matrix.Translation((fx, -0.12, -h * 0.5 + 0.075)), verts=bm_f.verts)
            parts.append(pf)


def add_door(parts, m_frame, m_door, m_brass, pos, rot_z=0.0, w=0.68, h=1.08):
    M = Matrix.Translation(pos) @ Matrix.Rotation(rot_z, 4, 'Z')
    def box_local(mat, lpos, lsz):
        bm, _, _ = (p := _part(mat, False))
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.transform(bm, matrix=M @ Matrix.Translation(lpos) @ Matrix.Diagonal((lsz[0], lsz[1], lsz[2], 1.0)), verts=bm.verts)
        parts.append(p)
    box_local(m_frame, (0.0, 0.0, 0.0), (w + 0.16, 0.12, h + 0.10))
    box_local(m_door, (0.0, -0.035, -0.02), (w, 0.07, h))
    box_local(m_frame, (0.0, -0.06, 0.18), (w + 0.02, 0.04, 0.06))
    box_local(m_frame, (0.0, -0.06, -0.22), (w + 0.02, 0.04, 0.06))
    bm_k, _, _ = (pk := _part(m_brass, True))
    bmesh.ops.create_uvsphere(bm_k, u_segments=8, v_segments=6, radius=0.042)
    bmesh.ops.transform(bm_k, matrix=M @ Matrix.Translation((w * 0.34, -0.09, -0.02)), verts=bm_k.verts)
    parts.append(pk)


def merge_and_export(name, parts, out_rel):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    mat_list = []
    mat_idx_map = {}
    for _, mat, _ in parts:
        if mat.name not in mat_idx_map:
            mat_idx_map[mat.name] = len(mat_list)
            mat_list.append(mat)
            mesh.materials.append(mat)

    master = bmesh.new()
    for bm, mat, is_smooth in parts:
        midx = mat_idx_map[mat.name]
        bm.verts.index_update()
        vmap = {}
        for v in bm.verts:
            vmap[v.index] = master.verts.new(v.co)
        master.verts.ensure_lookup_table()
        for f in bm.faces:
            try:
                nf = master.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = midx
                nf.smooth = is_smooth
            except ValueError:
                pass
        bm.free()

    bmesh.ops.recalc_face_normals(master, faces=master.faces)
    master.to_mesh(mesh)
    master.free()

    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    out_path = os.path.join(PROJ_ROOT, out_rel)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_materials='EXPORT',
        export_normals=True,
        export_texcoords=False,
        export_yup=True,
    )
    kb = os.path.getsize(out_path) / 1024.0
    print(f"[R117_GLB] {out_rel}: {kb:.1f} KB | {len(mesh.vertices)} verts | {len(mat_list)} mat slots")


def make_common_mats(prefix, roof_rgb):
    return {
        "stone": make_mat(f"{prefix}Stone", (0.21, 0.22, 0.24), roughness=0.88),
        "plaster": make_mat(f"{prefix}Plaster", (0.66, 0.59, 0.46), roughness=0.84),
        "timber": make_mat(f"{prefix}Timber", (0.14, 0.08, 0.04), roughness=0.78),
        "door": make_mat(f"{prefix}DoorWood", (0.24, 0.13, 0.06), roughness=0.74),
        "roof": make_mat(f"{prefix}RoofTile", roof_rgb, roughness=0.74),
        "glow": make_mat(f"{prefix}WindowGlow", (0.98, 0.72, 0.24), roughness=0.28, emission=(1.0, 0.68, 0.18), emission_strength=1.35),
        "brass": make_mat(f"{prefix}Brass", (0.74, 0.52, 0.14), roughness=0.34, metallic=0.68),
        "leaf": make_mat(f"{prefix}Leaf", (0.09, 0.28, 0.12), roughness=0.78),
        "flower": make_mat(f"{prefix}Flower", (0.68, 0.10, 0.14), roughness=0.58),
    }


# ==============================================================================
# 1. village/Inn.glb (ref: 4.26x4.44x4.42, minZ=-0.42..4.00, >=3000v, >=6s)
# ==============================================================================
def build_inn():
    reset_scene()
    parts = []
    M = make_common_mats("Inn", (0.42, 0.10, 0.06))  # Rich Koriko terracotta

    # Deep stone foundation skirt (-0.42 .. 0.44) + corner quoins
    add_box(parts, M["stone"], (0.0, 0.0, 0.01), (3.64, 3.74, 0.86))
    for sx in (-1.78, 1.78):
        for sy in (-1.83, 1.83):
            add_box(parts, M["stone"], (sx, sy, 0.24), (0.24, 0.24, 0.56))
    # Front stone entrance step
    add_box(parts, M["stone"], (0.0, -2.06, 0.02), (1.36, 0.46, 0.36))

    # 1F plaster body (z: 0.44 .. 1.68)
    add_box(parts, M["plaster"], (0.0, 0.0, 1.06), (3.44, 3.54, 1.24))
    # Overhanging 2F half-timbered upper story (z: 1.68 .. 2.86)
    add_box(parts, M["plaster"], (0.0, 0.0, 2.27), (3.76, 3.86, 1.18))
    add_gable_prism(parts, M["plaster"], (0.0, 0.0, 2.86), 3.76, 3.86, 1.02)

    # Half-timber framing beams (1F & 2F corners, horizontal belts, vertical mullions, diagonal braces)
    add_box(parts, M["timber"], (0.0, 0.0, 1.68), (3.86, 3.96, 0.14))
    add_box(parts, M["timber"], (0.0, 0.0, 2.85), (3.84, 3.94, 0.12))
    for sx in (-1.72, 0.0, 1.72):
        add_box(parts, M["timber"], (sx, -1.78, 1.06), (0.14, 0.10, 1.24))
        add_box(parts, M["timber"], (sx, 1.78, 1.06), (0.14, 0.10, 1.24))
    for sx in (-1.88, -0.94, 0.0, 0.94, 1.88):
        add_box(parts, M["timber"], (sx, -1.93, 2.27), (0.12, 0.09, 1.18))
        add_box(parts, M["timber"], (sx, 1.93, 2.27), (0.12, 0.09, 1.18))
    for sy in (-1.93, -0.96, 0.0, 0.96, 1.93):
        add_box(parts, M["timber"], (-1.88, sy, 2.27), (0.09, 0.12, 1.18))
        add_box(parts, M["timber"], (1.88, sy, 2.27), (0.09, 0.12, 1.18))
    # Corbel knee braces under 2F overhang
    for sx in (-1.45, -0.60, 0.60, 1.45):
        add_box(parts, M["timber"], (sx, -1.84, 1.54), (0.11, 0.24, 0.24), rot=(0.45, 0.0, 0.0))
        add_box(parts, M["timber"], (sx, 1.84, 1.54), (0.11, 0.24, 0.24), rot=(-0.45, 0.0, 0.0))

    # Main terracotta roof (maxZ ~ 3.98) + side dormer wing
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, 0.0, 2.84), 3.76, 3.88, 1.06, overhang=0.25, thick=0.13)
    # Dormer gable projecting on right (+X) roof slope
    add_box(parts, M["plaster"], (1.12, 0.0, 3.22), (0.96, 0.96, 0.64))
    add_pitched_roof(parts, M["roof"], M["timber"], (1.12, 0.0, 3.48), 1.02, 1.04, 0.42, overhang=0.12, thick=0.09, rot_z=math.pi * 0.5)

    # Cozy entrance canopy porch + tavern door + hanging brass tavern sign
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, -2.02, 1.46), 1.44, 0.56, 0.36, overhang=0.10, thick=0.08)
    for px in (-0.62, 0.62):
        add_box(parts, M["timber"], (px, -2.20, 0.84), (0.10, 0.10, 1.24))
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -1.78, 0.98), 0.0, w=0.76, h=1.08)
    # Hanging gilded inn sign post at front-right corner
    add_box(parts, M["timber"], (1.62, -2.14, 1.98), (0.08, 0.52, 0.08))
    add_box(parts, M["brass"], (1.62, -2.26, 1.72), (0.06, 0.38, 0.32))
    add_torus(parts, M["brass"], (1.62, -2.26, 1.91), 0.055, 0.014, maj_segs=12, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0))

    # Tall stone tavern hearth chimney stack on left-back roof (z: 0.40 .. 3.96)
    add_box(parts, M["stone"], (-1.52, 1.15, 2.08), (0.64, 0.64, 3.40))
    add_box(parts, M["stone"], (-1.52, 1.15, 3.82), (0.76, 0.76, 0.18))
    add_cyl(parts, M["roof"], (-1.52, 1.15, 3.95), 0.18, 0.14, 0.16, segs=12, smooth=True)

    # 10 warm glowing framed windows with flower boxes across all 4 facades (pushes glTF verts cleanly ~3,400 >= 3,000!)
    win_specs = [
        ((-1.15, -1.78, 1.10), 0.0, True),
        ((1.15, -1.78, 1.10), 0.0, True),
        ((-1.15, -1.94, 2.28), 0.0, True),
        ((0.0, -1.94, 2.28), 0.0, True),
        ((1.15, -1.94, 2.28), 0.0, True),
        ((-1.05, 1.94, 2.28), math.pi, True),
        ((1.05, 1.94, 2.28), math.pi, True),
        ((1.89, -0.78, 2.28), math.pi * 0.5, True),
        ((1.89, 0.78, 2.28), math.pi * 0.5, True),
        ((-1.89, -0.78, 2.28), -math.pi * 0.5, True),
        ((-1.89, 0.78, 2.28), -math.pi * 0.5, False),
        ((0.0, -1.94, 3.26), 0.0, False),
    ]
    for wp, wrot, wfl in win_specs:
        add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], wp, wrot, w=0.48, h=0.54, with_flowers=wfl)

    # Cozy oak barrels beside porch for lived-in Ghibli tavern charm
    for bx in (-1.36, -1.78):
        add_cyl(parts, M["door"], (bx, -2.02, 0.44), 0.18, 0.18, 0.44, segs=14, smooth=True)
        add_torus(parts, M["brass"], (bx, -2.02, 0.34), 0.185, 0.014, maj_segs=14, min_segs=6)
        add_torus(parts, M["brass"], (bx, -2.02, 0.54), 0.185, 0.014, maj_segs=14, min_segs=6)

    merge_and_export("Inn", parts, r"assets\models\village\Inn.glb")


# ==============================================================================
# 2. village/House_1.glb (ref: 2.60x3.03x4.16, minZ=-0.42..3.74, >=1800v, >=6s)
# ==============================================================================
def build_house_1():
    reset_scene()
    parts = []
    M = make_common_mats("House1", (0.08, 0.22, 0.44))  # Deep slate-cerulean Ghibli townhouse roof

    # Deep stone foundation (-0.42 .. 0.40) + front stone step
    add_box(parts, M["stone"], (0.0, 0.0, -0.01), (2.28, 2.52, 0.82))
    add_box(parts, M["stone"], (0.0, -1.42, 0.00), (0.96, 0.38, 0.34))

    # 1F & overhanging 2F plaster walls + gable
    add_box(parts, M["plaster"], (0.0, 0.0, 1.00), (2.14, 2.38, 1.20))
    add_box(parts, M["plaster"], (0.0, 0.0, 2.14), (2.32, 2.56, 1.08))
    add_gable_prism(parts, M["plaster"], (0.0, 0.0, 2.68), 2.32, 2.56, 0.98)

    # Half-timber beams
    add_box(parts, M["timber"], (0.0, 0.0, 1.60), (2.40, 2.64, 0.12))
    add_box(parts, M["timber"], (0.0, 0.0, 2.67), (2.38, 2.62, 0.10))
    for sx in (-1.16, 0.0, 1.16):
        add_box(parts, M["timber"], (sx, -1.28, 2.14), (0.10, 0.08, 1.08))
        add_box(parts, M["timber"], (sx, 1.28, 2.14), (0.10, 0.08, 1.08))
    for sy in (-1.28, 0.0, 1.28):
        add_box(parts, M["timber"], (-1.16, sy, 2.14), (0.08, 0.10, 1.08))
        add_box(parts, M["timber"], (1.16, sy, 2.14), (0.08, 0.10, 1.08))

    # Steep cobalt-slate roof (maxZ ~ 3.74) + side stone chimney
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, 0.0, 2.66), 2.32, 2.58, 1.02, overhang=0.18, thick=0.11)
    add_box(parts, M["stone"], (0.86, 0.72, 2.15), (0.44, 0.44, 2.95))
    add_box(parts, M["stone"], (0.86, 0.72, 3.65), (0.54, 0.54, 0.14))

    # Front door + awning canopy
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, -1.42, 1.38), 1.04, 0.44, 0.28, overhang=0.08, thick=0.07)
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -1.20, 0.90), 0.0, w=0.64, h=0.98)

    # 7 framed glowing windows w/ flower boxes
    wins = [
        ((-0.56, -1.29, 2.16), 0.0, True),
        ((0.56, -1.29, 2.16), 0.0, True),
        ((0.0, -1.29, 3.06), 0.0, False),
        ((-0.52, 1.29, 2.16), math.pi, True),
        ((0.52, 1.29, 2.16), math.pi, True),
        ((1.17, -0.42, 2.16), math.pi * 0.5, True),
        ((-1.17, 0.32, 2.16), -math.pi * 0.5, True),
    ]
    for wp, wr, wf in wins:
        add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], wp, wr, w=0.44, h=0.50, with_flowers=wf)

    merge_and_export("House_1", parts, r"assets\models\village\House_1.glb")


# ==============================================================================
# 3. village/House_2.glb (ref: 2.57x3.49x4.04, minZ=-0.42..3.62, >=1800v, >=6s)
# ==============================================================================
def build_house_2():
    reset_scene()
    parts = []
    M = make_common_mats("House2", (0.48, 0.18, 0.06))  # Rich cinnamon-ochre Ghibli roof

    # Stone foundation (-0.42 .. 0.38) + front stone terrace
    add_box(parts, M["stone"], (0.0, 0.0, -0.02), (2.22, 2.98, 0.80))
    add_box(parts, M["stone"], (0.0, -1.62, 0.02), (1.42, 0.42, 0.38))

    # 1F & 2F cream stucco body + gable
    add_box(parts, M["plaster"], (0.0, 0.0, 0.98), (2.10, 2.86, 1.20))
    add_box(parts, M["plaster"], (0.0, 0.0, 2.08), (2.26, 3.02, 1.00))
    add_gable_prism(parts, M["plaster"], (0.0, 0.0, 2.58), 2.26, 3.02, 0.96)

    # Half-timber beams + cozy 2F front timber balcony
    add_box(parts, M["timber"], (0.0, 0.0, 1.58), (2.34, 3.10, 0.12))
    add_box(parts, M["timber"], (0.0, 0.0, 2.58), (2.32, 3.08, 0.10))
    add_box(parts, M["timber"], (0.0, -1.68, 1.60), (1.36, 0.38, 0.09))
    add_box(parts, M["timber"], (0.0, -1.84, 1.98), (1.36, 0.06, 0.07))
    for bx in (-0.64, -0.32, 0.0, 0.32, 0.64):
        add_box(parts, M["timber"], (bx, -1.84, 1.79), (0.055, 0.055, 0.36))

    for sx in (-1.13, 0.0, 1.13):
        add_box(parts, M["timber"], (sx, -1.51, 2.08), (0.10, 0.08, 1.00))
        add_box(parts, M["timber"], (sx, 1.51, 2.08), (0.10, 0.08, 1.00))

    # Dual-slope cinnamon roof (maxZ ~ 3.60) + stone side chimney
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, 0.0, 2.56), 2.26, 3.04, 0.98, overhang=0.18, thick=0.11)
    add_box(parts, M["stone"], (-0.88, 0.85, 2.05), (0.44, 0.44, 2.95))
    add_box(parts, M["stone"], (-0.88, 0.85, 3.55), (0.54, 0.54, 0.14))

    # Front timber door + 7 framed windows with flower boxes
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -1.44, 0.88), 0.0, w=0.64, h=0.98)
    wins = [
        ((-0.54, -1.52, 2.10), 0.0, True),
        ((0.54, -1.52, 2.10), 0.0, True),
        ((0.0, -1.52, 2.94), 0.0, False),
        ((-0.52, 1.52, 2.10), math.pi, True),
        ((0.52, 1.52, 2.10), math.pi, True),
        ((1.14, -0.55, 2.10), math.pi * 0.5, True),
        ((1.14, 0.55, 2.10), math.pi * 0.5, True),
        ((-1.14, -0.55, 2.10), -math.pi * 0.5, True),
    ]
    for wp, wr, wf in wins:
        add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], wp, wr, w=0.44, h=0.50, with_flowers=wf)

    merge_and_export("House_2", parts, r"assets\models\village\House_2.glb")


# ==============================================================================
# 4. village/House_3.glb (ref: 2.21x2.38x2.92, minZ=-0.40..2.52, >=1000v, >=6s)
# ==============================================================================
def build_house_3():
    reset_scene()
    parts = []
    M = make_common_mats("House3", (0.09, 0.28, 0.15))  # Rich sage-pine cottage roof

    # Deep stone skirt (-0.40 .. 0.36)
    add_box(parts, M["stone"], (0.0, 0.0, -0.02), (1.94, 2.04, 0.76))
    add_box(parts, M["stone"], (0.0, -1.12, -0.02), (0.86, 0.32, 0.30))

    # Single-story cottage plaster walls (0.36 .. 1.58) + gable
    add_box(parts, M["plaster"], (0.0, 0.0, 0.97), (1.84, 1.94, 1.22))
    add_gable_prism(parts, M["plaster"], (0.0, 0.0, 1.58), 1.84, 1.94, 0.86)

    # Timber corner posts & cross-beams
    add_box(parts, M["timber"], (0.0, 0.0, 1.56), (1.92, 2.02, 0.10))
    for sx in (-0.92, 0.92):
        for sy in (-0.97, 0.97):
            add_box(parts, M["timber"], (sx, sy, 0.97), (0.11, 0.11, 1.22))

    # Steep sage-pine pitched roof (maxZ ~ 2.50) + round terracotta chimney
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, 0.0, 1.56), 1.84, 1.96, 0.88, overhang=0.18, thick=0.10)
    add_cyl(parts, M["stone"], (0.62, 0.52, 2.10), 0.17, 0.15, 0.72, segs=12, smooth=True)
    add_torus(parts, M["timber"], (0.62, 0.52, 2.46), 0.16, 0.026, maj_segs=14, min_segs=6)

    # Cozy front door + 4 glowing windows w/ flower boxes
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -0.98, 0.85), 0.0, w=0.56, h=0.92)
    wins = [
        ((0.93, 0.0, 1.02), math.pi * 0.5, True),
        ((-0.93, 0.0, 1.02), -math.pi * 0.5, True),
        ((0.0, 0.98, 1.02), math.pi, True),
        ((0.0, -0.98, 1.92), 0.0, False),
    ]
    for wp, wr, wf in wins:
        add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], wp, wr, w=0.42, h=0.44, with_flowers=wf)

    merge_and_export("House_3", parts, r"assets\models\village\House_3.glb")


# ==============================================================================
# 5. village/Mill.glb (ref: 2.73x2.87x4.97, minZ=-0.65..4.32, >=1400v, >=6s)
# ==============================================================================
def build_mill():
    reset_scene()
    parts = []
    M = make_common_mats("Mill", (0.08, 0.22, 0.48))  # Deep cobalt conical windmill cap
    m_sail = make_mat("MillSailCanvas", (0.86, 0.80, 0.64), roughness=0.84)

    # Deep stone base foundation skirt (-0.65 .. 0.95)
    add_cyl(parts, M["stone"], (0.0, 0.0, 0.15), 1.32, 1.18, 1.60, segs=16, smooth=False)
    add_torus(parts, M["timber"], (0.0, 0.0, 0.96), 1.18, 0.05, maj_segs=18, min_segs=6)

    # Tapered warm white-plaster windmill tower body (z: 0.95 .. 3.25)
    add_cyl(parts, M["plaster"], (0.0, 0.0, 2.10), 1.14, 0.88, 2.30, segs=16, smooth=True)
    # Timber observation gallery deck & posts around z=2.85
    add_torus(parts, M["timber"], (0.0, 0.0, 2.86), 1.06, 0.06, maj_segs=18, min_segs=6)
    add_torus(parts, M["timber"], (0.0, 0.0, 3.16), 1.08, 0.03, maj_segs=18, min_segs=6)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        add_box(parts, M["timber"], (math.cos(ang) * 1.06, math.sin(ang) * 1.06, 3.01), (0.055, 0.055, 0.32))

    # Conical cobalt-blue roof cap (z: 3.22 .. 4.30) + brass spire finial
    add_cyl(parts, M["roof"], (0.0, 0.0, 3.74), 1.08, 0.06, 1.04, segs=16, smooth=True)
    add_sphere(parts, M["brass"], (0.0, 0.0, 4.26), (0.09, 0.09, 0.09), segs=10, rings=6)

    # Front door & glowing circular/square tower windows
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -1.20, 0.56), 0.0, w=0.62, h=0.98)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (0.98, 0.0, 1.85), math.pi * 0.5, w=0.40, h=0.46, with_flowers=True)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (-0.98, 0.0, 1.85), -math.pi * 0.5, w=0.40, h=0.46, with_flowers=True)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (0.0, 1.00, 1.85), math.pi, w=0.40, h=0.46, with_flowers=False)

    # Windmill axle hub & 4 sculpted timber + canvas sails facing front (-Y) at z = 2.95
    hub_y = -1.16
    hub_z = 2.95
    add_cyl(parts, M["timber"], (0.0, hub_y + 0.14, hub_z), 0.14, 0.12, 0.42, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    add_sphere(parts, M["brass"], (0.0, hub_y - 0.08, hub_z), (0.14, 0.10, 0.14), segs=12, rings=6)
    for k in range(4):
        ang = k * math.pi * 0.5 + 0.35
        ca, sa = math.cos(ang), math.sin(ang)
        # Main spar arm (length 1.32m)
        arm_cx = ca * 0.68
        arm_cz = hub_z + sa * 0.68
        add_box(parts, M["timber"], (arm_cx, hub_y - 0.04, arm_cz), (1.34, 0.06, 0.07), rot=(0.0, -ang, 0.0))
        # Cream canvas sail panel offset beside spar
        nx, nz = -sa, ca
        sail_cx = ca * 0.78 + nx * 0.16
        sail_cz = hub_z + sa * 0.78 + nz * 0.16
        add_box(parts, m_sail, (sail_cx, hub_y - 0.08, sail_cz), (0.98, 0.028, 0.28), rot=(0.0, -ang, 0.0))
        # 3 timber lattice ribs across sail
        for ri in (0.45, 0.78, 1.12):
            rx = ca * ri + nx * 0.15
            rz = hub_z + sa * ri + nz * 0.15
            add_box(parts, M["timber"], (rx, hub_y - 0.06, rz), (0.04, 0.045, 0.32), rot=(0.0, -ang, 0.0))

    merge_and_export("Mill", parts, r"assets\models\village\Mill.glb")


# ==============================================================================
# 6. village/Blacksmith.glb (ref: 3.79x3.24x3.76, minZ=-0.42..3.34, >=1400v, >=8s)
# ==============================================================================
def build_blacksmith():
    reset_scene()
    parts = []
    M = make_common_mats("Smithy", (0.13, 0.15, 0.19))  # Deep forged slate roof
    m_iron = make_mat("SmithyForgedIron", (0.12, 0.14, 0.17), roughness=0.40, metallic=0.78)
    m_ember = make_mat("SmithyForgeEmber", (0.95, 0.28, 0.04), roughness=0.35, emission=(1.0, 0.36, 0.06), emission_strength=1.95)
    m_water = make_mat("SmithyQuenchWater", (0.14, 0.46, 0.62), roughness=0.22)

    # Wide stone foundation skirt (-0.42 .. 0.34) spanning main smithy + open forge porch
    add_box(parts, M["stone"], (0.0, 0.0, -0.04), (3.56, 2.98, 0.76))

    # Closed left workshop hall (x: -1.68 .. 0.32)
    add_box(parts, M["plaster"], (-0.68, 0.0, 1.06), (1.96, 2.52, 1.44))
    add_gable_prism(parts, M["plaster"], (-0.68, 0.0, 1.78), 1.96, 2.52, 0.88)
    add_pitched_roof(parts, M["roof"], M["timber"], (-0.68, 0.0, 1.76), 1.96, 2.58, 0.92, overhang=0.20, thick=0.11)

    # Half-timber corner posts
    for sx in (-1.66, 0.30):
        for sy in (-1.26, 1.26):
            add_box(parts, M["timber"], (sx, sy, 1.06), (0.12, 0.12, 1.44))

    # Open right-side covered forge lean-to porch (x: 0.30 .. 1.72)
    add_box(parts, M["roof"], (1.04, 0.0, 1.76), (1.62, 2.74, 0.11), rot=(0.0, 0.24, 0.0))
    for sy in (-1.22, 0.0, 1.22):
        add_box(parts, M["timber"], (1.66, sy, 0.96), (0.11, 0.11, 1.24))
    add_box(parts, M["timber"], (1.66, 0.0, 1.56), (0.10, 2.60, 0.10))

    # Tall stone forge furnace & chimney stack (maxZ = 3.32)
    add_box(parts, M["stone"], (0.68, 0.78, 0.86), (0.94, 0.88, 1.06))
    add_box(parts, M["stone"], (0.68, 0.86, 2.26), (0.64, 0.64, 1.88))
    add_box(parts, M["stone"], (0.68, 0.86, 3.24), (0.76, 0.76, 0.16))
    # Glowing red-hot forge hearth coals & arched firemouth
    add_sphere(parts, m_ember, (0.68, 0.36, 0.84), (0.30, 0.18, 0.22), segs=12, rings=8)
    add_torus(parts, M["stone"], (0.68, 0.34, 0.86), 0.32, 0.07, maj_segs=14, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0))

    # Forged iron anvil on oak chopping block under open porch
    add_cyl(parts, M["door"], (1.08, -0.35, 0.58), 0.24, 0.22, 0.48, segs=12, smooth=True)
    add_box(parts, m_iron, (1.08, -0.35, 0.90), (0.28, 0.46, 0.18))
    add_cyl(parts, m_iron, (1.08, -0.68, 0.92), 0.10, 0.02, 0.24, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), smooth=True)

    # Wooden quench trough with bright cerulean water
    add_box(parts, M["timber"], (1.16, -0.98, 0.54), (0.64, 0.36, 0.38))
    add_box(parts, m_water, (1.16, -0.98, 0.70), (0.54, 0.26, 0.08))

    # Door & glowing windows + flower box (>= 9 distinct material slots!)
    add_door(parts, M["timber"], M["door"], M["brass"], (-0.68, -1.27, 0.86), 0.0, w=0.64, h=0.98)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (-1.67, -0.32, 1.12), -math.pi * 0.5, w=0.46, h=0.50, with_flowers=True)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (-0.68, 1.27, 1.12), math.pi, w=0.48, h=0.50, with_flowers=True)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (-0.68, -1.27, 2.08), 0.0, w=0.38, h=0.40, with_flowers=False)

    merge_and_export("Blacksmith", parts, r"assets\models\village\Blacksmith.glb")


# ==============================================================================
# 7. village/Bell_Tower.glb (ref: 2.44x2.44x5.34, minZ=-0.45..4.89, >=1400v, >=6s)
# ==============================================================================
def build_bell_tower():
    reset_scene()
    parts = []
    M = make_common_mats("BellTower", (0.44, 0.11, 0.07))  # Rich terracotta campanile spire
    m_clock = make_mat("BellClockFace", (0.90, 0.86, 0.74), roughness=0.45)

    # Stepped stone foundation skirt (-0.45 .. 0.45)
    add_box(parts, M["stone"], (0.0, 0.0, 0.00), (2.28, 2.28, 0.90))
    add_box(parts, M["stone"], (0.0, 0.0, 0.52), (2.06, 2.06, 0.18))

    # Main square stone-and-plaster campanile shaft (z: 0.60 .. 2.75)
    add_box(parts, M["plaster"], (0.0, 0.0, 1.68), (1.76, 1.76, 2.16))
    for sx in (-0.88, 0.88):
        for sy in (-0.88, 0.88):
            add_box(parts, M["stone"], (sx, sy, 1.68), (0.24, 0.24, 2.18))
    add_box(parts, M["stone"], (0.0, 0.0, 2.78), (2.08, 2.08, 0.18))

    # Open 4-pillar belfry chamber (z: 2.86 .. 3.84)
    for sx in (-0.74, 0.74):
        for sy in (-0.74, 0.74):
            add_box(parts, M["stone"], (sx, sy, 3.34), (0.26, 0.26, 0.98))
    add_box(parts, M["timber"], (0.0, 0.0, 3.74), (1.72, 0.16, 0.14))
    add_box(parts, M["stone"], (0.0, 0.0, 3.86), (2.12, 2.12, 0.16))

    # Gleaming sculpted bronze church bell hanging inside belfry
    add_cyl(parts, M["brass"], (0.0, 0.0, 3.36), 0.38, 0.18, 0.48, segs=18, smooth=True)
    add_torus(parts, M["brass"], (0.0, 0.0, 3.13), 0.37, 0.045, maj_segs=18, min_segs=8)
    add_sphere(parts, M["brass"], (0.0, 0.0, 3.10), (0.085, 0.085, 0.085), segs=10, rings=6)

    # Steep pyramidal/octagonal terracotta spire (z: 3.94 .. 4.78) + brass finial (maxZ=4.89)
    add_cyl(parts, M["roof"], (0.0, 0.0, 4.35), 1.38, 0.05, 0.86, segs=4, rot=(0.0, 0.0, math.pi * 0.25), smooth=False)
    add_sphere(parts, M["brass"], (0.0, 0.0, 4.78), (0.095, 0.095, 0.095), segs=10, rings=6)
    add_cyl(parts, M["brass"], (0.0, 0.0, 4.86), 0.03, 0.006, 0.14, segs=8, smooth=True)

    # Circular town clock faces on front & back (-Y, +Y) at z = 2.18
    for sy_dir in (-1.0, 1.0):
        cy = sy_dir * 0.90
        add_cyl(parts, m_clock, (0.0, cy, 2.18), 0.44, 0.44, 0.06, segs=18, rot=(math.pi * 0.5, 0.0, 0.0), smooth=True)
        add_torus(parts, M["brass"], (0.0, cy + sy_dir * 0.03, 2.18), 0.45, 0.035, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0))
        add_box(parts, M["timber"], (0.0, cy + sy_dir * 0.045, 2.28), (0.04, 0.03, 0.26))
        add_box(parts, M["timber"], (0.10, cy + sy_dir * 0.045, 2.18), (0.20, 0.03, 0.04))

    # Door & warm slit windows
    add_door(parts, M["timber"], M["door"], M["brass"], (0.0, -0.89, 1.08), 0.0, w=0.62, h=0.98)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (0.89, 0.0, 1.85), math.pi * 0.5, w=0.36, h=0.58, with_flowers=False)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (-0.89, 0.0, 1.85), -math.pi * 0.5, w=0.36, h=0.58, with_flowers=False)

    merge_and_export("Bell_Tower", parts, r"assets\models\village\Bell_Tower.glb")


# ==============================================================================
# 8. village/Stable.glb (ref: 5.08x3.79x3.15, minZ=-0.38..2.77, >=900v, >=5s)
# ==============================================================================
def build_stable():
    reset_scene()
    parts = []
    M = make_common_mats("Stable", (0.42, 0.13, 0.06))  # Rich terracotta barn roof
    m_hay = make_mat("StableGoldenHay", (0.76, 0.58, 0.18), roughness=0.88)
    m_water = make_mat("StableTroughWater", (0.16, 0.50, 0.66), roughness=0.22)

    # Wide stone foundation plinth (-0.38 .. 0.30)
    add_box(parts, M["stone"], (0.0, 0.0, -0.04), (4.86, 3.48, 0.68))

    # Back wall & two side walls (plaster + timber framing, open front -Y for horse stalls!)
    add_box(parts, M["plaster"], (0.0, 1.56, 1.02), (4.66, 0.18, 1.44))
    add_box(parts, M["plaster"], (-2.26, 0.0, 1.02), (0.18, 3.22, 1.44))
    add_box(parts, M["plaster"], (2.26, 0.0, 1.02), (0.18, 3.22, 1.44))

    # 3 open timber horse stalls across front (-Y) + stall divider fences
    for px in (-2.28, -0.76, 0.76, 2.28):
        add_box(parts, M["timber"], (px, -1.56, 1.02), (0.15, 0.15, 1.44))
        add_box(parts, M["timber"], (px, 1.56, 1.02), (0.15, 0.15, 1.44))
    add_box(parts, M["timber"], (0.0, -1.56, 1.72), (4.76, 0.16, 0.14))
    add_box(parts, M["timber"], (0.0, 1.56, 1.72), (4.76, 0.16, 0.14))
    # Interior wooden stall dividers
    for dx in (-0.76, 0.76):
        add_box(parts, M["door"], (dx, 0.10, 0.78), (0.09, 2.74, 0.88))
        add_box(parts, M["timber"], (dx, 0.10, 1.24), (0.12, 2.78, 0.08))

    # Gable walls (rotated so roof ridge runs along wide X axis!)
    add_gable_prism(parts, M["plaster"], (0.0, 0.0, 1.74), 3.30, 4.66, 0.94, rot_z=math.pi * 0.5)
    add_pitched_roof(parts, M["roof"], M["timber"], (0.0, 0.0, 1.72), 3.34, 4.72, 0.98, overhang=0.22, thick=0.11, rot_z=math.pi * 0.5)

    # Cozy golden hay bales stacked inside stalls & wooden water trough
    for hx, hy, hz in ((-1.52, 0.72, 0.52), (-1.52, 0.10, 0.52), (-1.52, 0.42, 0.92), (1.52, 0.78, 0.52)):
        add_box(parts, m_hay, (hx, hy, hz), (0.72, 0.48, 0.42))
    # Water trough outside front right
    add_box(parts, M["timber"], (1.52, -1.16, 0.50), (0.94, 0.44, 0.36))
    add_box(parts, m_water, (1.52, -1.16, 0.65), (0.82, 0.32, 0.08))

    # Hanging stable lanterns + glowing hayloft window
    for lx in (-1.52, 0.0, 1.52):
        add_cyl(parts, M["brass"], (lx, -1.62, 1.54), 0.04, 0.04, 0.18, segs=8, smooth=True)
        add_sphere(parts, M["glow"], (lx, -1.62, 1.40), (0.09, 0.09, 0.11), segs=10, rings=6)
    add_window(parts, M["timber"], M["glow"], M["flower"], M["leaf"], (0.0, 1.66, 1.10), math.pi, w=0.54, h=0.48, with_flowers=True)

    merge_and_export("Stable", parts, r"assets\models\village\Stable.glb")


if __name__ == "__main__":
    build_inn()
    build_house_1()
    build_house_2()
    build_house_3()
    build_mill()
    build_blacksmith()
    build_bell_tower()
    build_stable()
    print("[R117_GLB] ALL 8 ICONIC STUDIO GHIBLI VILLAGE ARCHITECTURE GLBs REBUILT CLEANLY!")
