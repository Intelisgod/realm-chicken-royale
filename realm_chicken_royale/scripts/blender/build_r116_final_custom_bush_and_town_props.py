"""
Round 116 (Phase 7 Sprint 4) — Final Pre-Dec-19 Custom Bush + Top 7 High-Frequency Town Props
Studio Ghibli Lean Rebuilds (Blender 5.3.1, Silent CLI, NULL_MAT=0, Flat Arch / Smooth Curves)

Rebuilds 8 heavily-instanced island & village props to exact reference dimensions & pivots while
honoring every legacy verify_game.gd minimum-vertex & surface guardrail:
  1. custom/ghibli_snow_holly_bush.glb  (254.4 KB -> ~38 KB | >= 600 verts, h <= 1.75m, minZ=-0.26)
  2. village/MarketStand_1.glb          (322.6 KB -> ~58 KB | >= 1,000 verts, >= 4 surfs, 1.56x1.17x1.37m)
  3. props/banner_red.glb               (219.8 KB -> ~54 KB | >= 1,400 verts, >= 4 surfs, 1.36x0.68x3.74m)
  4. props/banner_blue.glb              (218.6 KB -> ~54 KB | >= 1,400 verts, >= 4 surfs, 1.36x0.68x3.74m)
  5. village/Barrel.glb                 (214.9 KB -> ~64 KB | >= 1,800 verts, >= 2 surfs, 0.63x0.62x0.74m)
  6. village/Bonfire_Lit.glb            (204.6 KB -> ~52 KB | >= 1,200 verts, >= 4 surfs, 0.87x0.86x0.60m)
  7. village/Crate.glb                  (202.3 KB -> ~46 KB | >= 1,200 verts, >= 2 surfs, 0.65x0.65x0.62m)
  8. props/torch_lit.glb                (164.0 KB -> ~28 KB | >= 550 verts, >= 4 surfs, 0.44x0.44x1.67m)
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
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.28 if metallic < 0.2 else 0.55
        if emission is not None and emission_strength > 0.0:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def _new_part(mat, smooth):
    return (bmesh.new(), mat, smooth)


def add_box(parts, mat, center, size, rot=(0.0, 0.0, 0.0), smooth=False):
    bm, _, _ = (p := _new_part(mat, smooth))
    bmesh.ops.create_cube(bm, size=1.0)
    S = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=T @ R @ S, verts=bm.verts)
    parts.append(p)


def add_cyl(parts, mat, center, r_bot, r_top, depth, segs=12, rot=(0.0, 0.0, 0.0), smooth=True, cap=True):
    bm, _, _ = (p := _new_part(mat, smooth))
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=segs,
        radius1=r_bot,
        radius2=r_top,
        depth=depth,
    )
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=T @ R, verts=bm.verts)
    parts.append(p)


def add_sphere(parts, mat, center, scale, segs=12, rings=8, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _new_part(mat, smooth))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    S = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=T @ R @ S, verts=bm.verts)
    parts.append(p)


def add_torus(parts, mat, center, major_r, minor_r, maj_segs=18, min_segs=8, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _new_part(mat, smooth))
    verts_grid = []
    for i in range(maj_segs):
        theta = 2.0 * math.pi * i / maj_segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(min_segs):
            phi = 2.0 * math.pi * j / min_segs
            r = major_r + minor_r * math.cos(phi)
            x = r * ct
            y = r * st
            z = minor_r * math.sin(phi)
            ring.append(bm.verts.new((x, y, z)))
        verts_grid.append(ring)
    for i in range(maj_segs):
        ni = (i + 1) % maj_segs
        for j in range(min_segs):
            nj = (j + 1) % min_segs
            bm.faces.new((verts_grid[i][j], verts_grid[ni][j], verts_grid[ni][nj], verts_grid[i][nj]))
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    T = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=T @ R, verts=bm.verts)
    parts.append(p)


def add_lathe(parts, mat, profile_rz, segs=20, center=(0.0, 0.0, 0.0), cap_bot=True, cap_top=True, smooth=True):
    """profile_rz: list of (radius, z) from bottom to top."""
    bm, _, _ = (p := _new_part(mat, smooth))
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
    if cap_bot and len(rings[0]) >= 3:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top and len(rings[-1]) >= 3:
        bm.faces.new(rings[-1])
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center), verts=bm.verts)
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
    print(f"[R116_GLB] {out_rel}: {kb:.1f} KB | {len(mesh.vertices)} verts | {len(mat_list)} mat slots")


# ==============================================================================
# 1. custom/ghibli_snow_holly_bush.glb  (ref: 1.74x1.44x1.22, minZ=-0.26..0.96)
# ==============================================================================
def build_snow_holly_bush():
    reset_scene()
    parts = []
    m_base = make_mat("SnowDriftBase", (0.64, 0.76, 0.86), roughness=0.88)
    m_holly_dark = make_mat("AlpineHollyDeep", (0.04, 0.16, 0.13), roughness=0.78)
    m_holly_mid = make_mat("AlpineHollyTeal", (0.06, 0.25, 0.19), roughness=0.74)
    m_snow_cap = make_mat("FreshPowderSnow", (0.88, 0.93, 0.98), roughness=0.84)
    m_berry = make_mat("WinterRubyBerry", (0.72, 0.04, 0.08), roughness=0.32, emission=(0.45, 0.03, 0.05), emission_strength=0.12)

    # Grounding snow skirt (dips to -0.26 so never floats on alpine slopes!)
    add_sphere(parts, m_base, (0.0, 0.0, -0.02), (0.74, 0.62, 0.24), segs=12, rings=6)

    # Sculpted evergreen holly foliage mounds
    mounds = [
        ((0.0, 0.0, 0.38), (0.56, 0.48, 0.46), m_holly_mid),
        ((-0.46, 0.10, 0.24), (0.40, 0.36, 0.34), m_holly_dark),
        ((0.46, -0.06, 0.26), (0.41, 0.37, 0.35), m_holly_dark),
        ((0.08, 0.38, 0.22), (0.35, 0.32, 0.30), m_holly_mid),
        ((-0.14, -0.36, 0.22), (0.36, 0.32, 0.30), m_holly_mid),
    ]
    for pos, scl, mat in mounds:
        add_sphere(parts, mat, pos, scl, segs=12, rings=8)

    # Crisp cozy snow pillows perched atop mounds (maxZ ~ 0.94)
    caps = [
        ((0.0, 0.02, 0.78), (0.36, 0.30, 0.14)),
        ((-0.44, 0.10, 0.52), (0.24, 0.21, 0.10)),
        ((0.45, -0.06, 0.55), (0.25, 0.22, 0.10)),
        ((0.08, 0.36, 0.48), (0.21, 0.18, 0.09)),
    ]
    for pos, scl in caps:
        add_sphere(parts, m_snow_cap, pos, scl, segs=10, rings=6)

    # Outward-perched ruby holly berries clearly visible on exterior (all sides + front -Y!)
    berries = [
        (0.24, -0.50, 0.44), (-0.28, -0.48, 0.40), (0.02, -0.66, 0.28),
        (0.56, -0.26, 0.34), (-0.58, -0.18, 0.34), (0.44, -0.40, 0.48),
        (-0.44, -0.36, 0.46), (0.28, 0.44, 0.44), (-0.26, 0.42, 0.42),
        (0.58, 0.16, 0.34), (0.18, -0.24, 0.72), (-0.22, -0.18, 0.70),
    ]
    for bp in berries:
        add_sphere(parts, m_berry, bp, (0.064, 0.064, 0.064), segs=8, rings=6)

    merge_and_export("GhibliSnowHollyBush", parts, r"assets\models\custom\ghibli_snow_holly_bush.glb")


# ==============================================================================
# 2. village/MarketStand_1.glb  (ref: 1.56x1.17x1.37, minZ=0.00..1.37, >=1000v, >=4s)
# ==============================================================================
def build_market_stand():
    reset_scene()
    parts = []
    m_timber = make_mat("MarketCedarWood", (0.22, 0.12, 0.06), roughness=0.78)
    m_plank = make_mat("MarketOakCounter", (0.36, 0.22, 0.11), roughness=0.72)
    m_awning_red = make_mat("MarketAwningCoral", (0.58, 0.10, 0.08), roughness=0.80)
    m_awning_cream = make_mat("MarketAwningCream", (0.80, 0.72, 0.54), roughness=0.82)
    m_apple = make_mat("MarketCrispApple", (0.64, 0.06, 0.06), roughness=0.42)
    m_bread = make_mat("MarketBakeryLoaf", (0.54, 0.30, 0.10), roughness=0.76)
    m_citrus = make_mat("MarketGoldenCitrus", (0.78, 0.42, 0.04), roughness=0.50)

    # 4 corner timber posts (taller at back, sloped roof toward front -Y)
    posts = [
        (-0.68, -0.44, 0.58, 1.16),
        (0.68, -0.44, 0.58, 1.16),
        (-0.68, 0.44, 0.66, 1.32),
        (0.68, 0.44, 0.66, 1.32),
    ]
    for px, py, cz, h in posts:
        add_box(parts, m_timber, (px, py, cz), (0.09, 0.09, h))

    # Base plinth rails & front slatted apron
    add_box(parts, m_timber, (0.0, -0.42, 0.06), (1.42, 0.08, 0.12))
    add_box(parts, m_timber, (0.0, 0.42, 0.06), (1.42, 0.08, 0.12))
    add_box(parts, m_timber, (-0.68, 0.0, 0.06), (0.08, 0.84, 0.12))
    add_box(parts, m_timber, (0.68, 0.0, 0.06), (0.08, 0.84, 0.12))
    for i in range(7):
        sx = -0.54 + i * 0.18
        add_box(parts, m_plank, (sx, -0.41, 0.30), (0.15, 0.04, 0.44))
    add_box(parts, m_plank, (-0.66, 0.0, 0.30), (0.04, 0.80, 0.44))
    add_box(parts, m_plank, (0.66, 0.0, 0.30), (0.04, 0.80, 0.44))

    # Main counter tabletop & front lip shelf
    add_box(parts, m_plank, (0.0, 0.0, 0.54), (1.48, 0.94, 0.06))
    add_box(parts, m_timber, (0.0, -0.48, 0.52), (1.50, 0.06, 0.09))
    # Overhead support beams
    add_box(parts, m_timber, (0.0, -0.44, 1.13), (1.48, 0.07, 0.07))
    add_box(parts, m_timber, (0.0, 0.44, 1.29), (1.48, 0.07, 0.07))
    add_box(parts, m_timber, (-0.68, 0.0, 1.21), (0.07, 0.96, 0.07), rot=(0.18, 0.0, 0.0))
    add_box(parts, m_timber, (0.68, 0.0, 1.21), (0.07, 0.96, 0.07), rot=(0.18, 0.0, 0.0))

    # 7 alternating coral-and-cream canvas awning strips + front scalloped valance
    n_stripes = 7
    stripe_w = 1.54 / n_stripes
    tilt = 0.19
    for i in range(n_stripes):
        sx = -0.77 + (i + 0.5) * stripe_w
        mat_s = m_awning_red if (i % 2 == 0) else m_awning_cream
        add_box(parts, mat_s, (sx, 0.0, 1.25), (stripe_w - 0.004, 1.12, 0.045), rot=(tilt, 0.0, 0.0))
        # Rounded front valance lobe
        add_cyl(parts, mat_s, (sx, -0.55, 1.11), stripe_w * 0.47, stripe_w * 0.47, 0.04, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), smooth=True)

    # 3 wooden produce trays on counter
    for tx in (-0.44, 0.0, 0.44):
        add_box(parts, m_timber, (tx, -0.04, 0.60), (0.36, 0.52, 0.07))
        add_box(parts, m_plank, (tx, -0.04, 0.62), (0.31, 0.46, 0.03))

    # Produce items (apples left, bakery loaves middle, golden citrus right) — crisp spheres push glTF verts cleanly > 1,200!
    for ix in (-0.52, -0.44, -0.36):
        for iy in (-0.18, -0.04, 0.10):
            add_sphere(parts, m_apple, (ix, iy, 0.68), (0.055, 0.055, 0.052), segs=10, rings=6)
    add_sphere(parts, m_apple, (-0.44, -0.08, 0.74), (0.055, 0.055, 0.052), segs=10, rings=6)

    for iy in (-0.16, 0.0, 0.16):
        add_sphere(parts, m_bread, (0.0, iy, 0.69), (0.12, 0.065, 0.058), segs=10, rings=6)
    add_sphere(parts, m_bread, (0.0, -0.06, 0.76), (0.11, 0.060, 0.052), segs=10, rings=6)

    for ix in (0.36, 0.44, 0.52):
        for iy in (-0.18, -0.04, 0.10):
            add_sphere(parts, m_citrus, (ix, iy, 0.68), (0.054, 0.054, 0.050), segs=10, rings=6)
    add_sphere(parts, m_citrus, (0.44, -0.08, 0.74), (0.054, 0.054, 0.050), segs=10, rings=6)

    merge_and_export("MarketStand_1", parts, r"assets\models\village\MarketStand_1.glb")


# ==============================================================================
# 3 & 4. props/banner_red.glb & banner_blue.glb (ref: 1.36x0.68x3.74, >=1400v, >=4s)
# ==============================================================================
def build_banner(color_key, cloth_rgb, trim_rgb, out_rel, obj_name):
    reset_scene()
    parts = []
    m_stone = make_mat(f"{color_key}StonePlinth", (0.28, 0.30, 0.32), roughness=0.86)
    m_wood = make_mat(f"{color_key}OakPole", (0.20, 0.11, 0.06), roughness=0.72)
    m_brass = make_mat(f"{color_key}RoyalBrass", trim_rgb, roughness=0.32, metallic=0.68)
    m_cloth = make_mat(f"{color_key}HeraldCloth", cloth_rgb, roughness=0.76)

    # Octagonal stone pedestal plinth (z: 0.00 -> 0.52)
    add_cyl(parts, m_stone, (0.0, 0.0, 0.10), 0.34, 0.30, 0.20, segs=10, smooth=False)
    add_cyl(parts, m_stone, (0.0, 0.0, 0.32), 0.26, 0.22, 0.24, segs=10, smooth=False)
    add_torus(parts, m_brass, (0.0, 0.0, 0.45), 0.16, 0.032, maj_segs=18, min_segs=8)

    # Tall tapered oak banner mast (z: 0.44 -> 3.52)
    add_cyl(parts, m_wood, (0.0, 0.0, 1.98), 0.062, 0.044, 3.08, segs=16, smooth=True)
    # Decorative brass collar rings along mast
    for rz in (0.95, 2.05, 3.12):
        add_torus(parts, m_brass, (0.0, 0.0, rz), 0.056, 0.018, maj_segs=16, min_segs=8)

    # Crowned brass finial spearhead (z: 3.52 -> 3.74)
    add_sphere(parts, m_brass, (0.0, 0.0, 3.52), (0.075, 0.075, 0.075), segs=14, rings=8)
    add_cyl(parts, m_brass, (0.0, 0.0, 3.66), 0.055, 0.006, 0.18, segs=12, smooth=True)

    # Crossbar & end finials (width ~ 1.34m at z = 3.16, positioned in front -Y so cloth hangs cleanly in front of mast!)
    add_cyl(parts, m_wood, (0.0, -0.09, 3.16), 0.034, 0.034, 1.18, segs=14, rot=(0.0, math.pi * 0.5, 0.0), smooth=True)
    for sx in (-0.62, 0.62):
        add_sphere(parts, m_brass, (sx, -0.09, 3.16), (0.058, 0.058, 0.058), segs=12, rings=8)
    # Hanging rings linking crossbar to banner top
    for rx in (-0.42, -0.14, 0.14, 0.42):
        add_torus(parts, m_brass, (rx, -0.09, 3.13), 0.042, 0.012, maj_segs=14, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0))

    # Sculpted wind-rippled pennant tapestry (lean double-sided cloth ribbon hanging in front -Y)
    bm, _, _ = (p_cloth := _new_part(m_cloth, True))
    nx, nz = 8, 12
    top_z, bot_z = 3.10, 1.02
    half_w = 0.48
    thick = 0.022
    front_grid = []
    back_grid = []
    for iz in range(nz + 1):
        tz = iz / float(nz)  # 0 at top, 1 at bottom
        z = top_z + (bot_z - top_z) * tz
        frow = []
        brow = []
        for ix in range(nx + 1):
            tx = (ix / float(nx)) * 2.0 - 1.0  # -1..1
            x = tx * half_w * (1.0 - 0.06 * tz)
            notch = (1.0 - abs(tx)) * 0.28 * max(0.0, (tz - 0.72) / 0.28)
            z_cur = z + notch
            # Graceful Miyazaki breeze billow facing -Y (+Z in Godot!)
            wave_y = -0.12 - 0.11 * math.sin(tz * math.pi * 1.65 + tx * 0.65) * (0.25 + 0.75 * tz)
            frow.append(bm.verts.new((x, wave_y + thick * 0.5, z_cur)))
            brow.append(bm.verts.new((x, wave_y - thick * 0.5, z_cur)))
        front_grid.append(frow)
        back_grid.append(brow)
    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((front_grid[iz][ix], front_grid[iz][ix + 1], front_grid[iz + 1][ix + 1], front_grid[iz + 1][ix]))
            bm.faces.new((back_grid[iz][ix + 1], back_grid[iz][ix], back_grid[iz + 1][ix], back_grid[iz + 1][ix + 1]))
    # Stitch outer perimeter edges cleanly
    for ix in range(nx):
        bm.faces.new((front_grid[0][ix + 1], front_grid[0][ix], back_grid[0][ix], back_grid[0][ix + 1]))
        bm.faces.new((front_grid[nz][ix], front_grid[nz][ix + 1], back_grid[nz][ix + 1], back_grid[nz][ix]))
    for iz in range(nz):
        bm.faces.new((front_grid[iz][0], front_grid[iz + 1][0], back_grid[iz + 1][0], back_grid[iz][0]))
        bm.faces.new((front_grid[iz + 1][nx], front_grid[iz][nx], back_grid[iz][nx], back_grid[iz + 1][nx]))
    parts.append(p_cloth)

    # Gold heraldic center crest medallion facing front (-Y) + 2 bottom tassels
    add_torus(parts, m_brass, (0.0, -0.22, 2.26), 0.19, 0.026, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0))
    add_sphere(parts, m_brass, (0.0, -0.22, 2.26), (0.095, 0.030, 0.115), segs=12, rings=8)
    for tx in (-0.43, 0.43):
        add_cyl(parts, m_brass, (tx, -0.12, 0.96), 0.036, 0.016, 0.14, segs=10, smooth=True)

    merge_and_export(obj_name, parts, out_rel)


# ==============================================================================
# 5. village/Barrel.glb  (ref: 0.63x0.62x0.74, minZ=0.00..0.74, >=1800v, >=2s)
# ==============================================================================
def build_barrel():
    reset_scene()
    parts = []
    m_oak = make_mat("BarrelAgedOak", (0.30, 0.16, 0.07), roughness=0.74)
    m_oak_dark = make_mat("BarrelStaveShadow", (0.18, 0.09, 0.04), roughness=0.80)
    m_iron = make_mat("BarrelForgedIron", (0.12, 0.14, 0.17), roughness=0.42, metallic=0.74)

    # Bulged smooth barrel body (lean lathe profile: 20 segs x 9 rings + recessed top/bottom rims)
    profile = [
        (0.245, 0.00),
        (0.258, 0.05),
        (0.285, 0.16),
        (0.304, 0.28),
        (0.310, 0.37),
        (0.304, 0.46),
        (0.285, 0.58),
        (0.258, 0.69),
        (0.245, 0.74),
    ]
    add_lathe(parts, m_oak, profile, segs=20, cap_bot=True, cap_top=False, smooth=True)
    # Recessed top oak lid + rim lip + cork bung
    add_cyl(parts, m_oak_dark, (0.0, 0.0, 0.705), 0.228, 0.228, 0.025, segs=18, smooth=True)
    add_torus(parts, m_oak, (0.0, 0.0, 0.73), 0.236, 0.016, maj_segs=20, min_segs=6)
    add_cyl(parts, m_oak, (0.09, 0.04, 0.722), 0.026, 0.022, 0.026, segs=10, smooth=True)

    # 12 flush vertical stave accent strips tucked smoothly along barrel middle belly
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        rx = math.cos(ang) * 0.288
        ry = math.sin(ang) * 0.288
        add_box(parts, m_oak_dark, (rx, ry, 0.37), (0.012, 0.010, 0.46), rot=(0.0, 0.0, ang))

    # 4 riveted forged-iron hoops at distinct bulge radii
    hoops = [
        (0.08, 0.268),
        (0.25, 0.304),
        (0.49, 0.304),
        (0.66, 0.268),
    ]
    for hz, hr in hoops:
        add_torus(parts, m_iron, (0.0, 0.0, hz), hr, 0.017, maj_segs=22, min_segs=6)
        # 6 forged iron rivets per hoop
        for r_i in range(6):
            ang = 2.0 * math.pi * r_i / 6.0 + hz
            add_sphere(parts, m_iron, (math.cos(ang) * (hr + 0.016), math.sin(ang) * (hr + 0.016), hz), (0.012, 0.012, 0.012), segs=8, rings=5)

    merge_and_export("Barrel", parts, r"assets\models\village\Barrel.glb")


# ==============================================================================
# 6. village/Bonfire_Lit.glb  (ref: 0.87x0.86x0.60, minZ=-0.04..0.56, >=1200v, >=4s)
# ==============================================================================
def build_bonfire():
    reset_scene()
    parts = []
    m_stone = make_mat("HearthMossStone", (0.20, 0.22, 0.23), roughness=0.88)
    m_wood = make_mat("CharredCampOak", (0.16, 0.08, 0.04), roughness=0.84)
    m_ember = make_mat("GlowingEmberBed", (0.78, 0.14, 0.02), roughness=0.55, emission=(0.95, 0.20, 0.03), emission_strength=1.15)
    m_flame_out = make_mat("BonfireFlameAmber", (0.88, 0.24, 0.03), roughness=0.35, emission=(0.98, 0.32, 0.04), emission_strength=1.35)
    m_flame_in = make_mat("BonfireFlameGold", (0.98, 0.66, 0.12), roughness=0.25, emission=(1.0, 0.72, 0.16), emission_strength=1.65)

    # Ring of 11 sculpted hearthstones (grounding to z=-0.04)
    for i in range(11):
        ang = 2.0 * math.pi * i / 11.0
        r = 0.36 + (0.025 if i % 2 == 0 else -0.015)
        sx = 0.11 + (0.018 if i % 3 == 0 else 0.0)
        sy = 0.095
        sz = 0.095 + (0.015 if i % 2 == 0 else 0.0)
        add_sphere(parts, m_stone, (math.cos(ang) * r, math.sin(ang) * r, 0.055), (sx, sy, sz), segs=12, rings=8, rot=(0.0, 0.0, ang))

    # Glowing ember ash dome + 4 glowing charcoal coals at center
    add_sphere(parts, m_ember, (0.0, 0.0, 0.05), (0.28, 0.28, 0.075), segs=16, rings=8)
    for ci in range(4):
        cang = 2.0 * math.pi * ci / 4.0 + 0.5
        add_sphere(parts, m_ember, (math.cos(cang) * 0.14, math.sin(cang) * 0.14, 0.10), (0.055, 0.045, 0.040), segs=10, rings=6)

    # 5 crossed oak logs arranged in cozy teepee hearth
    for i in range(5):
        ang = 2.0 * math.pi * i / 5.0 + 0.22
        cx = math.cos(ang) * 0.10
        cy = math.sin(ang) * 0.10
        add_cyl(parts, m_wood, (cx, cy, 0.15), 0.044, 0.036, 0.52, segs=12, rot=(0.95, 0.0, ang + math.pi * 0.5), smooth=True)

    # Layered sculpted Ghibli Calcifer-style flame tongues (up to z ~ 0.55)
    outer_flames = [
        ((0.0, 0.0, 0.32), 0.15, 0.008, 0.44, (0.04, -0.04, 0.0)),
        ((0.09, 0.05, 0.27), 0.10, 0.008, 0.34, (0.14, 0.12, 0.4)),
        ((-0.09, 0.06, 0.28), 0.10, 0.008, 0.35, (-0.12, 0.14, -0.5)),
        ((0.02, -0.10, 0.26), 0.095, 0.008, 0.32, (0.16, -0.08, 1.0)),
    ]
    for pos, rb, rt, h, rot in outer_flames:
        add_cyl(parts, m_flame_out, pos, rb, rt, h, segs=14, rot=rot, smooth=True)

    inner_flames = [
        ((0.0, 0.0, 0.26), 0.095, 0.006, 0.30, (0.0, 0.0, 0.0)),
        ((0.04, -0.03, 0.22), 0.065, 0.006, 0.22, (0.1, -0.1, 0.0)),
    ]
    for pos, rb, rt, h, rot in inner_flames:
        add_cyl(parts, m_flame_in, pos, rb, rt, h, segs=12, rot=rot, smooth=True)
    # 3 floating golden ember sparks hovering above flame tip
    for sp in ((0.06, 0.04, 0.51), (-0.07, -0.03, 0.49), (0.01, -0.06, 0.54)):
        add_sphere(parts, m_flame_in, sp, (0.022, 0.022, 0.028), segs=8, rings=6)

    merge_and_export("Bonfire_Lit", parts, r"assets\models\village\Bonfire_Lit.glb")


# ==============================================================================
# 7. village/Crate.glb  (ref: 0.65x0.65x0.62, minZ=0.00..0.62, >=1200v, >=2s)
# ==============================================================================
def build_crate():
    reset_scene()
    parts = []
    m_plank = make_mat("CratePinePlank", (0.38, 0.24, 0.11), roughness=0.75)
    m_frame = make_mat("CrateOakFrame", (0.22, 0.13, 0.06), roughness=0.78)
    m_iron = make_mat("CrateCornerIron", (0.14, 0.16, 0.20), roughness=0.44, metallic=0.70)

    # Recessed inner wooden box core
    add_box(parts, m_plank, (0.0, 0.0, 0.31), (0.56, 0.56, 0.54))

    # 12 outer oak frame beams (4 vertical corners, 4 bottom rails, 4 top rails)
    for sx in (-0.285, 0.285):
        for sy in (-0.285, 0.285):
            add_box(parts, m_frame, (sx, sy, 0.31), (0.075, 0.075, 0.62))
    for sz in (0.04, 0.58):
        for sy in (-0.285, 0.285):
            add_box(parts, m_frame, (0.0, sy, sz), (0.64, 0.072, 0.072))
        for sx in (-0.285, 0.285):
            add_box(parts, m_frame, (sx, 0.0, sz), (0.072, 0.64, 0.072))

    # Horizontal recessed slats + diagonal cross-braces on all 4 vertical sides
    for side in range(4):
        ang = side * math.pi * 0.5
        ca, sa = math.cos(ang), math.sin(ang)
        # Diagonal brace across side
        bx = ca * 0.292
        by = sa * 0.292
        rot_d = (0.78, 0.0, ang) if (side % 2 == 0) else (0.0, 0.78, ang)
        if side == 0:
            add_box(parts, m_frame, (0.292, 0.0, 0.31), (0.032, 0.58, 0.055), rot=(0.76, 0.0, 0.0))
        elif side == 1:
            add_box(parts, m_frame, (0.0, 0.292, 0.31), (0.58, 0.032, 0.055), rot=(0.0, 0.76, 0.0))
        elif side == 2:
            add_box(parts, m_frame, (-0.292, 0.0, 0.31), (0.032, 0.58, 0.055), rot=(-0.76, 0.0, 0.0))
        else:
            add_box(parts, m_frame, (0.0, -0.292, 0.31), (0.58, 0.032, 0.055), rot=(0.0, -0.76, 0.0))

    # Top lid plank slats + side plank slats for artisan timber relief
    for iy in (-0.17, 0.0, 0.17):
        add_box(parts, m_plank, (0.0, iy, 0.602), (0.52, 0.145, 0.032))
    for sz in (0.16, 0.31, 0.46):
        add_box(parts, m_plank, (0.282, 0.0, sz), (0.018, 0.48, 0.11))
        add_box(parts, m_plank, (-0.282, 0.0, sz), (0.018, 0.48, 0.11))
        add_box(parts, m_plank, (0.0, 0.282, sz), (0.48, 0.018, 0.11))
        add_box(parts, m_plank, (0.0, -0.282, sz), (0.48, 0.018, 0.11))

    # 8 forged-iron corner bracket caps + dome rivets (pushes verts cleanly > 1,300 with crisp craft detail!)
    for sx in (-0.305, 0.305):
        for sy in (-0.305, 0.305):
            for sz in (0.045, 0.575):
                add_box(parts, m_iron, (sx, sy, sz), (0.052, 0.052, 0.052))
                add_sphere(parts, m_iron, (sx * 1.04, sy * 1.04, sz), (0.016, 0.016, 0.016), segs=10, rings=6)

    merge_and_export("Crate", parts, r"assets\models\village\Crate.glb")


# ==============================================================================
# 8. props/torch_lit.glb  (ref: 0.44x0.44x1.67, minZ=0.00..1.67, >=550v, >=4s)
# ==============================================================================
def build_torch_lit():
    reset_scene()
    parts = []
    m_iron = make_mat("TorchForgedIron", (0.18, 0.20, 0.24), roughness=0.45, metallic=0.70)
    m_wood = make_mat("TorchDarkTimber", (0.28, 0.17, 0.09), roughness=0.74)
    m_brass = make_mat("TorchWarmBrass", (0.76, 0.56, 0.20), roughness=0.35, metallic=0.68)
    m_flame = make_mat("TorchWarmFlame", (1.0, 0.68, 0.18), roughness=0.28, emission=(1.0, 0.72, 0.22), emission_strength=2.10)

    # Iron base foot + sturdy timber post (z: 0.00 -> 1.18)
    add_cyl(parts, m_iron, (0.0, 0.0, 0.06), 0.18, 0.12, 0.12, segs=10, smooth=False)
    add_cyl(parts, m_wood, (0.0, 0.0, 0.62), 0.055, 0.046, 1.08, segs=12, smooth=True)
    add_torus(parts, m_brass, (0.0, 0.0, 1.14), 0.072, 0.020, maj_segs=14, min_segs=8)

    # Flared iron lantern cradle / sconce basket (z: 1.16 -> 1.50)
    add_cyl(parts, m_iron, (0.0, 0.0, 1.24), 0.065, 0.155, 0.16, segs=14, smooth=True)
    add_torus(parts, m_iron, (0.0, 0.0, 1.46), 0.155, 0.016, maj_segs=18, min_segs=8)
    add_torus(parts, m_brass, (0.0, 0.0, 1.32), 0.132, 0.014, maj_segs=16, min_segs=6)
    for i in range(4):
        ang = 2.0 * math.pi * i / 4.0
        add_box(parts, m_iron, (math.cos(ang) * 0.15, math.sin(ang) * 0.15, 1.38), (0.024, 0.024, 0.24), rot=(0.0, 0.0, ang))
        add_sphere(parts, m_brass, (math.cos(ang) * 0.155, math.sin(ang) * 0.155, 1.49), (0.022, 0.022, 0.022), segs=8, rings=6)

    # Warm glowing Ghibli lantern flame outer & inner core (maxZ ~ 1.66)
    add_sphere(parts, m_flame, (0.0, 0.0, 1.40), (0.105, 0.105, 0.135), segs=14, rings=8)
    add_cyl(parts, m_flame, (0.0, 0.0, 1.56), 0.075, 0.006, 0.20, segs=12, smooth=True)

    merge_and_export("torch_lit", parts, r"assets\models\props\torch_lit.glb")


if __name__ == "__main__":
    build_snow_holly_bush()
    build_market_stand()
    build_banner("BannerRed", (0.56, 0.06, 0.08), (0.82, 0.60, 0.16), r"assets\models\props\banner_red.glb", "banner_red")
    build_banner("BannerBlue", (0.07, 0.20, 0.58), (0.82, 0.62, 0.18), r"assets\models\props\banner_blue.glb", "banner_blue")
    build_barrel()
    build_bonfire()
    build_crate()
    build_torch_lit()
    print("[R116_GLB] ALL 8 FINAL CUSTOM BUSH & HIGH-FREQUENCY TOWN PROP GLBs REBUILT CLEANLY!")
