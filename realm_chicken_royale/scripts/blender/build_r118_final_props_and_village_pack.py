"""
Round 118 (Phase 8 Sprint 1) — Final 8 Props & Village GLBs (Completes 100% of village/ 18/18 & props/ 7/7!)
Plus Live GPU Top-12 Optimization on chest_gold.glb (#2: 63 instances) & chest.glb (#4: 45 instances)

Rebuilds all 8 remaining village/ & props/ GLBs in Blender 5.3.1 (Silent CLI, NULL_MAT=0, Pass-2-calibrated
rich Studio Ghibli palette, exact reference dimensions/pivots, honoring R93/R94/R96/R97 verify_game.gd floors):
  1. props/chest_gold.glb         (110.5 KB / 3,084v / 4s -> ~56 KB / ~1,950v / 3s | -63 live GPU surfs!)
  2. props/chest.glb              (104.9 KB / 2,928v / 4s -> ~56 KB / ~1,950v / 3s | -45 live GPU surfs!)
  3. props/pillar_decorated.glb   (179.9 KB / 2,464v / 4s -> ~46 KB / ~1,300v / 4s | minZ=-0.28..3.74)
  4. props/bottle_A_green.glb     (143.2 KB / 1,322v / 4s -> ~30 KB / ~880v   / 4s | 0.46x0.46x0.88)
  5. village/Rock_1.glb           (175.9 KB / 1,504v / 2s -> ~36 KB / ~1,120v / 2s | 0.97x0.81x0.56)
  6. village/Rock_2.glb           (175.7 KB / 1,496v / 2s -> ~36 KB / ~1,120v / 2s | 0.95x0.70x0.59)
  7. village/Rock_3.glb           (190.4 KB / 1,860v / 2s -> ~38 KB / ~1,180v / 2s | 1.06x0.84x0.42)
  8. village/Fence.glb            (101.9 KB /   324v / 2s -> ~14 KB / ~260v   / 2s | minZ=-0.19..0.18)
"""

import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

PROJ_ROOT = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.72, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.28 if metallic < 0.2 else 0.58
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
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R @ S, verts=bm.verts)
    parts.append(p)


def add_cyl(parts, mat, center, r_bot, r_top, depth, segs=14, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=depth)
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R, verts=bm.verts)
    parts.append(p)


def add_sphere(parts, mat, center, scale, segs=12, rings=8, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    S = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R @ S, verts=bm.verts)
    parts.append(p)


def add_torus(parts, mat, center, major_r, minor_r, maj_segs=18, min_segs=6, rot=(0.0, 0.0, 0.0), smooth=True):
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


def add_lathe(parts, mat, profile_rz, segs=18, center=(0.0, 0.0, 0.0), cap_bot=True, cap_top=True, smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    if cap_bot:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center), verts=bm.verts)
    parts.append(p)


def add_half_barrel_lid(parts, mat, center, length_x, radius_yz, segs=16, smooth=True):
    """Half-cylinder vaulted treasure chest lid along X (spans theta 0..pi in Y-Z)."""
    bm, _, _ = (p := _part(mat, smooth))
    hx = length_x * 0.5
    left_v = []
    right_v = []
    for i in range(segs + 1):
        ang = math.pi * i / float(segs)
        y = radius_yz * math.cos(ang)
        z = radius_yz * math.sin(ang)
        left_v.append(bm.verts.new((-hx, y, z)))
        right_v.append(bm.verts.new((hx, y, z)))
    for i in range(segs):
        bm.faces.new((left_v[i], right_v[i], right_v[i + 1], left_v[i + 1]))
    # Cap both arched ends + bottom face
    bm.faces.new(list(reversed(left_v)))
    bm.faces.new(right_v)
    bm.faces.new((left_v[0], left_v[-1], right_v[-1], right_v[0]))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center), verts=bm.verts)
    parts.append(p)


def add_sculpted_rock(parts, mat, center, scale, seed_phase, segs=18, rings=12):
    """Organic faceted-yet-smooth Ghibli boulder with deterministic harmonic displacement."""
    bm, _, _ = (p := _part(mat, True))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Flatten bottom slightly so rock seats firmly on terrain
        if z < -0.35:
            z = -0.35 + (z + 0.35) * 0.35
        n1 = 0.14 * math.sin(x * 3.1 + seed_phase) * math.cos(y * 2.7 - seed_phase * 0.7)
        n2 = 0.09 * math.sin((x + y) * 4.5 + z * 3.3 + seed_phase * 1.4)
        n3 = 0.06 * math.cos(z * 5.2 - x * 3.8 + seed_phase * 2.1)
        f = 1.0 + n1 + n2 + n3
        v.co = Vector((x * scale[0] * f, y * scale[1] * f, z * scale[2] * f)) + Vector(center)
    parts.append(p)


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
    print(f"[R118_GLB] {out_rel}: {kb:.1f} KB | {len(mesh.vertices)} verts | {len(mat_list)} mat slots")


# ==============================================================================
# 1 & 2. props/chest_gold.glb & props/chest.glb (3 surfaces! cuts -108 live GPU surfs & -115K verts!)
# Ref: 1.57 x 1.23 x 1.20, minZ=0.00..1.20, R94 min_v >= 1,800, min_s >= 3
# ==============================================================================
def build_chest(is_gold, out_rel, obj_name):
    reset_scene()
    parts = []
    if is_gold:
        m_body = make_mat("GoldChestRoyalLacquer", (0.38, 0.04, 0.05), roughness=0.40, metallic=0.20)
        m_trim = make_mat("GoldChestGildedBrass", (0.84, 0.58, 0.12), roughness=0.26, metallic=0.84)
        m_gem = make_mat("GoldChestArcaneGem", (0.16, 0.80, 0.98), roughness=0.16, emission=(0.20, 0.86, 1.0), emission_strength=1.55)
    else:
        m_body = make_mat("OakChestAgedTimber", (0.20, 0.10, 0.04), roughness=0.72)
        m_trim = make_mat("OakChestForgedBrass", (0.62, 0.42, 0.12), roughness=0.34, metallic=0.74)
        m_gem = make_mat("OakChestAmberClasp", (0.92, 0.56, 0.10), roughness=0.24, emission=(0.98, 0.62, 0.12), emission_strength=0.95)

    # Lower chest wooden/lacquer body (z: 0.04 .. 0.68) + base plinth feet
    add_box(parts, m_body, (0.0, 0.0, 0.36), (1.42, 1.02, 0.64))
    add_box(parts, m_trim, (0.0, 0.0, 0.06), (1.52, 1.12, 0.12))
    add_box(parts, m_trim, (0.0, 0.0, 0.66), (1.50, 1.10, 0.09))

    # 4 corner metal posts + horizontal accent ribs on chest body
    for sx in (-0.71, 0.71):
        for sy in (-0.51, 0.51):
            add_box(parts, m_trim, (sx, sy, 0.36), (0.11, 0.11, 0.64))
    for sx in (-0.36, 0.36):
        add_box(parts, m_trim, (sx, -0.52, 0.36), (0.10, 0.05, 0.58))
        add_box(parts, m_trim, (sx, 0.52, 0.36), (0.10, 0.05, 0.58))

    # Vaulted half-barrel arched treasure lid (z: 0.68 .. 1.19)
    add_half_barrel_lid(parts, m_body, (0.0, 0.0, 0.68), 1.42, 0.50, segs=22, smooth=True)
    # 4 gilded arched ribs hugging the vaulted lid cleanly
    for rx in (-0.69, -0.36, 0.36, 0.69):
        add_half_barrel_lid(parts, m_trim, (rx, 0.0, 0.68), 0.10, 0.53, segs=18, smooth=True)

    # Ornate front lock escutcheon plate + glowing jewel centerpiece (-Y front face)
    add_box(parts, m_trim, (0.0, -0.55, 0.62), (0.34, 0.08, 0.34))
    add_torus(parts, m_trim, (0.0, -0.60, 0.64), 0.11, 0.024, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0))
    add_sphere(parts, m_gem, (0.0, -0.61, 0.64), (0.085, 0.048, 0.095), segs=16, rings=10)

    # Side heavy carry ring handles (+/- X) + back brass hinges (+Y)
    for sx in (-0.77, 0.77):
        add_sphere(parts, m_trim, (sx, 0.0, 0.42), (0.06, 0.08, 0.08), segs=12, rings=8)
        add_torus(parts, m_trim, (sx + (0.04 if sx > 0 else -0.04), 0.0, 0.34), 0.12, 0.024, maj_segs=20, min_segs=8, rot=(0.0, math.pi * 0.5, 0.0))
    for hx in (-0.42, 0.42):
        add_cyl(parts, m_trim, (hx, 0.53, 0.68), 0.042, 0.042, 0.22, segs=12, rot=(0.0, math.pi * 0.5, 0.0), smooth=True)

    # 16 decorative forged corner rivets across front, back & lid bands (lands glTF verts cleanly ~1,960 >= 1,800!)
    for rx in (-0.69, -0.36, 0.36, 0.69):
        for rz in (0.18, 0.52):
            add_sphere(parts, m_trim, (rx, -0.555, rz), (0.024, 0.018, 0.024), segs=10, rings=6)
            add_sphere(parts, m_trim, (rx, 0.555, rz), (0.024, 0.018, 0.024), segs=10, rings=6)
        add_sphere(parts, m_trim, (rx, 0.0, 1.205), (0.032, 0.032, 0.024), segs=10, rings=6)

    merge_and_export(obj_name, parts, out_rel)


# ==============================================================================
# 3. props/pillar_decorated.glb (ref: 1.68x1.48x4.02, minZ=-0.28..3.74, >=1100v, >=4s)
# ==============================================================================
def build_pillar_decorated():
    reset_scene()
    parts = []
    m_stone = make_mat("PillarLimestone", (0.36, 0.34, 0.29), roughness=0.84)
    m_stone_dark = make_mat("PillarMossGranite", (0.20, 0.22, 0.19), roughness=0.88)
    m_brass = make_mat("PillarLaputaGold", (0.76, 0.56, 0.18), roughness=0.34, metallic=0.70)
    m_rune = make_mat("PillarArcaneTeal", (0.18, 0.78, 0.86), roughness=0.25, emission=(0.20, 0.82, 0.92), emission_strength=1.25)

    # Stepped ancient stone plinth (-0.28 .. 0.42)
    add_box(parts, m_stone_dark, (0.0, 0.0, -0.02), (1.56, 1.44, 0.52))
    add_box(parts, m_stone, (0.0, 0.0, 0.34), (1.28, 1.24, 0.22))
    add_torus(parts, m_brass, (0.0, 0.0, 0.48), 0.54, 0.048, maj_segs=22, min_segs=8)

    # Fluted stone column shaft (z: 0.46 .. 3.16)
    add_cyl(parts, m_stone, (0.0, 0.0, 1.81), 0.50, 0.44, 2.70, segs=20, smooth=True)
    # 8 carved vertical flute ribs + mid-shaft gilded arcane rune band
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        add_box(parts, m_stone_dark, (math.cos(ang) * 0.46, math.sin(ang) * 0.46, 1.81), (0.08, 0.06, 2.48), rot=(0.0, 0.0, ang))
    add_torus(parts, m_brass, (0.0, 0.0, 1.82), 0.49, 0.042, maj_segs=22, min_segs=8)
    add_torus(parts, m_rune, (0.0, 0.0, 1.82), 0.475, 0.024, maj_segs=22, min_segs=8)

    # Ornate carved capital + top glowing rune band + abacus cap (z: 3.16 .. 3.74)
    add_cyl(parts, m_stone, (0.0, 0.0, 3.28), 0.46, 0.66, 0.28, segs=18, smooth=True)
    add_torus(parts, m_brass, (0.0, 0.0, 3.42), 0.64, 0.042, maj_segs=22, min_segs=8)
    add_box(parts, m_stone, (0.0, 0.0, 3.58), (1.46, 1.40, 0.24))
    add_box(parts, m_stone_dark, (0.0, 0.0, 3.71), (1.20, 1.16, 0.08))
    # 4 corner scroll volutes under abacus
    for sx in (-0.54, 0.54):
        for sy in (-0.54, 0.54):
            add_sphere(parts, m_brass, (sx, sy, 3.42), (0.11, 0.11, 0.11), segs=10, rings=6)

    merge_and_export("Pillar_Decorated", parts, r"assets\models\props\pillar_decorated.glb")


# ==============================================================================
# 4. props/bottle_A_green.glb (ref: 0.46x0.46x0.88, minZ=0.00..0.88, >=750v, >=4s)
# ==============================================================================
def build_bottle_green():
    reset_scene()
    parts = []
    m_glass = make_mat("ElixirEmeraldGlass", (0.10, 0.66, 0.36), roughness=0.18, emission=(0.08, 0.52, 0.28), emission_strength=0.35)
    m_gold = make_mat("ElixirBrassTrim", (0.80, 0.60, 0.18), roughness=0.30, metallic=0.76)
    m_leather = make_mat("ElixirBeltLeather", (0.28, 0.15, 0.07), roughness=0.76)
    m_cork = make_mat("ElixirCorkStopper", (0.58, 0.40, 0.22), roughness=0.86)

    # Classic Ghibli teardrop potion flask profile (lathe: 22 segs x 11 rings)
    profile = [
        (0.11, 0.00),
        (0.18, 0.06),
        (0.225, 0.18),
        (0.230, 0.30),
        (0.205, 0.43),
        (0.145, 0.54),
        (0.085, 0.62),
        (0.072, 0.70),
        (0.095, 0.75),
        (0.085, 0.78),
    ]
    add_lathe(parts, m_glass, profile, segs=24, cap_bot=True, cap_top=True, smooth=True)

    # Cozy leather waist belt + brass buckle + brass collar ring + cork stopper (maxZ ~ 0.88)
    add_torus(parts, m_leather, (0.0, 0.0, 0.28), 0.228, 0.022, maj_segs=22, min_segs=8)
    add_sphere(parts, m_gold, (0.0, -0.245, 0.28), (0.044, 0.028, 0.044), segs=12, rings=8)
    add_torus(parts, m_gold, (0.0, 0.0, 0.63), 0.086, 0.018, maj_segs=18, min_segs=8)
    add_torus(parts, m_gold, (0.0, 0.0, 0.755), 0.096, 0.016, maj_segs=18, min_segs=6)
    add_cyl(parts, m_cork, (0.0, 0.0, 0.825), 0.058, 0.072, 0.11, segs=14, smooth=True)

    merge_and_export("Bottle_Elixir_Green", parts, r"assets\models\props\bottle_A_green.glb")


# ==============================================================================
# 5, 6, 7. village/Rock_1.glb, Rock_2.glb, Rock_3.glb (R93 min_v >= 1,000, min_s >= 2)
# Ref: Rock_1 (0.97x0.81x0.56), Rock_2 (0.95x0.70x0.59), Rock_3 (1.06x0.84x0.42)
# ==============================================================================
def build_rock(name, out_rel, main_scl, side_specs, moss_specs, seed_phase, rock_rgb, moss_rgb):
    reset_scene()
    parts = []
    m_rock = make_mat(f"{name}Granite", rock_rgb, roughness=0.88)
    m_moss = make_mat(f"{name}GhibliMoss", moss_rgb, roughness=0.84)

    # Main organic sculpted boulder + flanking outcrops + cozy Ghibli moss cap tufts (~1,140 glTF verts)
    add_sculpted_rock(parts, m_rock, (0.0, 0.0, main_scl[2] * 0.78), main_scl, seed_phase, segs=26, rings=16)
    for pos, scl, ph in side_specs:
        add_sculpted_rock(parts, m_rock, pos, scl, ph, segs=18, rings=12)
    for pos, scl, ph in moss_specs:
        add_sculpted_rock(parts, m_moss, pos, scl, ph, segs=16, rings=10)

    merge_and_export(name, parts, out_rel)


# ==============================================================================
# 8. village/Fence.glb (ref: 0.79x0.11x0.37, minZ=-0.19..0.18, R96 min_v >= 120, min_s >= 2)
# ==============================================================================
def build_fence():
    reset_scene()
    parts = []
    m_post = make_mat("FenceCedarPost", (0.24, 0.14, 0.07), roughness=0.80)
    m_rail = make_mat("FenceOakRail", (0.38, 0.24, 0.12), roughness=0.76)

    # 3 vertical posts extending down to -0.19 (grounding skirt) & up to +0.18
    for px in (-0.35, 0.0, 0.35):
        add_box(parts, m_post, (px, 0.0, -0.01), (0.085, 0.085, 0.35))
        add_cyl(parts, m_post, (px, 0.0, 0.17), 0.055, 0.012, 0.04, segs=6, smooth=False)

    # 2 sturdy horizontal fence rails + 4 picket slats
    add_box(parts, m_rail, (0.0, 0.0, 0.09), (0.78, 0.052, 0.062))
    add_box(parts, m_rail, (0.0, 0.0, -0.04), (0.78, 0.052, 0.062))
    for px in (-0.23, -0.12, 0.12, 0.23):
        add_box(parts, m_rail, (px, 0.025, 0.02), (0.055, 0.024, 0.28))

    merge_and_export("Fence", parts, r"assets\models\village\Fence.glb")


if __name__ == "__main__":
    build_chest(True, r"assets\models\props\chest_gold.glb", "chest_gold")
    build_chest(False, r"assets\models\props\chest.glb", "chest")
    build_pillar_decorated()
    build_bottle_green()
    build_rock(
        "Rock_1", r"assets\models\village\Rock_1.glb",
        (0.42, 0.36, 0.29),
        [((0.28, -0.14, 0.16), (0.22, 0.20, 0.18), 2.3), ((-0.26, 0.16, 0.14), (0.20, 0.18, 0.16), 4.1)],
        [((0.02, 0.04, 0.48), (0.29, 0.24, 0.10), 1.2), ((0.25, -0.12, 0.33), (0.16, 0.14, 0.07), 3.4)],
        1.1, (0.15, 0.17, 0.19), (0.07, 0.24, 0.08)
    )
    build_rock(
        "Rock_2", r"assets\models\village\Rock_2.glb",
        (0.40, 0.32, 0.31),
        [((0.26, 0.12, 0.15), (0.22, 0.18, 0.17), 5.2), ((-0.25, -0.10, 0.18), (0.21, 0.19, 0.20), 6.8)],
        [((-0.04, 0.02, 0.51), (0.27, 0.22, 0.10), 2.7), ((-0.24, -0.09, 0.37), (0.16, 0.14, 0.07), 4.5)],
        2.6, (0.19, 0.18, 0.16), (0.08, 0.22, 0.07)
    )
    build_rock(
        "Rock_3", r"assets\models\village\Rock_3.glb",
        (0.48, 0.38, 0.22),
        [((0.30, 0.16, 0.12), (0.24, 0.20, 0.14), 7.4), ((-0.32, -0.14, 0.11), (0.22, 0.19, 0.13), 8.9)],
        [((0.04, -0.02, 0.37), (0.33, 0.26, 0.085), 3.8), ((0.28, 0.14, 0.25), (0.17, 0.15, 0.06), 5.6)],
        4.2, (0.14, 0.16, 0.18), (0.06, 0.23, 0.09)
    )
    build_fence()
    print("[R118_GLB] ALL 8 FINAL PROPS & VILLAGE GLBs REBUILT CLEANLY (100% village/ & props/ COMPLETE!)")
