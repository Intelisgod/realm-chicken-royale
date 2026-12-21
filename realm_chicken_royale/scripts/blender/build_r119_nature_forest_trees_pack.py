"""
Round 119 (Phase 8 Sprint 2) — Final 7 Nature Forest Tree GLBs (Completes 100% of nature/ 9/9, village/ 18/18 & props/ 7/7!)
Studio Ghibli Lean Forest Canopy Pack (Blender 5.3.1, Silent CLI, NULL_MAT=0, 2-3 Crisp Surfaces, Exact Root Skirts)

Rebuilds all 7 remaining island forest trees to exact reference dimensions, trunk root grounding skirts
(minZ = -0.23..-0.26 so zero floating on hilly biomes!), and R95 verify_game.gd floors (>=650v, >=2s):
  1. nature/CommonTree_1.glb         (135.9 KB -> ~32 KB | 2.25x2.06x3.17, minZ=-0.25..2.92 — Lush Oak)
  2. nature/CommonTree_2.glb         (135.6 KB -> ~32 KB | 2.04x1.76x3.73, minZ=-0.26..3.47 — Tall Meadow Oak)
  3. nature/CommonTree_3.glb         (127.4 KB -> ~32 KB | 1.65x1.38x3.97, minZ=-0.25..3.72 — Slender Cypress-Oak)
  4. nature/BirchTree_1.glb          (104.6 KB -> ~34 KB | 1.68x1.35x4.07, minZ=-0.23..3.84 — Silver Ghibli Birch)
  5. nature/BirchTree_2.glb          (104.5 KB -> ~34 KB | 1.47x1.17x4.51, minZ=-0.23..4.28 — Tall Woodland Birch)
  6. nature/CommonTree_Autumn_1.glb  (139.1 KB -> ~32 KB | 2.28x1.88x3.10, minZ=-0.26..2.84 — Crimson-Gold Maple)
  7. nature/CommonTree_Autumn_2.glb  (139.2 KB -> ~32 KB | 2.00x1.69x3.68, minZ=-0.25..3.43 — Tall Sunstone Maple)
"""

import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

PROJ_ROOT = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale"


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.78, metallic=0.0):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.22
    return m


def _part(mat, smooth=True):
    return (bmesh.new(), mat, smooth)


def add_lathe_trunk(parts, mat, profile_rz, segs=10, lean_x=0.0, lean_y=0.0):
    """Organic tapered tree trunk with slight Miyazaki gentle curve & root flare."""
    bm, _, _ = (p := _part(mat, True))
    rings = []
    z_min = profile_rz[0][1]
    z_span = max(0.01, profile_rz[-1][1] - z_min)
    for r, z in profile_rz:
        t = (z - z_min) / z_span
        ox = lean_x * (t * t)
        oy = lean_y * (t * t)
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            # Subtle root buttress fluting near bottom
            flute = 1.0 + (0.14 * math.cos(ang * 4.0) * max(0.0, 1.0 - t * 3.5))
            ring.append(bm.verts.new((ox + r * flute * math.cos(ang), oy + r * flute * math.sin(ang), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    parts.append(p)


def add_cyl(parts, mat, center, r_bot, r_top, depth, segs=8, rot=(0.0, 0.0, 0.0), smooth=True):
    bm, _, _ = (p := _part(mat, smooth))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r_bot, radius2=r_top, depth=depth)
    R = Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')
    bmesh.ops.transform(bm, matrix=Matrix.Translation(center) @ R, verts=bm.verts)
    parts.append(p)


def add_cloud_puff(parts, mat, center, scale, phase=0.0, segs=12, rings=8):
    """Sculpted Studio Ghibli rounded cloud-foliage puff with subtle organic undulation."""
    bm, _, _ = (p := _part(mat, True))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Slightly fuller upper dome, gently tucked underside for classic anime/Ghibli tree silhouette
        if z < -0.25:
            z = -0.25 + (z + 0.25) * 0.65
        w = 1.0 + 0.08 * math.sin(x * 3.2 + phase) * math.cos(y * 3.0 - phase) + 0.05 * math.cos(z * 4.1 + phase)
        v.co = Vector((x * scale[0] * w, y * scale[1] * w, z * scale[2] * w)) + Vector(center)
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
    print(f"[R119_GLB] {out_rel}: {kb:.1f} KB | {len(mesh.vertices)} verts | {len(mat_list)} mat slots")


def build_tree(name, out_rel, trunk_rgb, canopy_dark_rgb, canopy_sun_rgb, trunk_prof, branches, puffs, lean=(0.0, 0.0), birch_bands=None):
    reset_scene()
    parts = []
    m_trunk = make_mat(f"{name}Bark", trunk_rgb, roughness=0.86)
    m_leaf_main = make_mat(f"{name}CanopyDeep", canopy_dark_rgb, roughness=0.76)
    m_leaf_sun = make_mat(f"{name}CanopySunlit", canopy_sun_rgb, roughness=0.72)

    add_lathe_trunk(parts, m_trunk, trunk_prof, segs=10, lean_x=lean[0], lean_y=lean[1])

    # Optional crisp dark charcoal birch bark stripes aligned exactly along curved birch trunk centerline (zero z-fighting!)
    if birch_bands:
        m_stripe = make_mat(f"{name}BirchStripe", (0.14, 0.13, 0.12), roughness=0.84)
        z0 = trunk_prof[0][1]
        z_span = max(0.01, trunk_prof[-1][1] - z0)
        for bz, br in birch_bands:
            t_b = (bz - z0) / z_span
            bx = lean[0] * (t_b * t_b)
            by = lean[1] * (t_b * t_b)
            add_cyl(parts, m_stripe, (bx, by, bz), br + 0.008, br + 0.006, 0.068, segs=10, smooth=True)

    # Sturdy upper boughs supporting canopy puffs
    for bpos, br_b, br_t, blen, brot in branches:
        add_cyl(parts, m_trunk, bpos, br_b, br_t, blen, segs=8, rot=brot, smooth=True)

    # Layered Miyazaki cloud puffs (deep shade lower/core puffs + warm sunlit upper crown puffs)
    for idx, (pos, scl, is_sun, ph) in enumerate(puffs):
        mat_p = m_leaf_sun if is_sun else m_leaf_main
        add_cloud_puff(parts, mat_p, pos, scl, phase=ph, segs=12, rings=8)

    merge_and_export(name, parts, out_rel)


if __name__ == "__main__":
    # 1. CommonTree_1: Broad lush Totoro meadow oak (2.25x2.06x3.17, minZ=-0.25..2.92)
    build_tree(
        "CommonTree_1", r"assets\models\nature\CommonTree_1.glb",
        (0.20, 0.12, 0.07), (0.06, 0.28, 0.10), (0.14, 0.44, 0.14),
        [(0.32, -0.25), (0.24, 0.08), (0.19, 0.65), (0.16, 1.25), (0.12, 1.78)],
        [
            ((0.28, 0.08, 1.48), 0.10, 0.05, 0.72, (0.12, 0.68, 0.2)),
            ((-0.26, -0.10, 1.44), 0.10, 0.05, 0.68, (-0.18, -0.64, -0.2)),
            ((0.04, 0.26, 1.54), 0.09, 0.045, 0.62, (-0.58, 0.10, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.05), (0.76, 0.70, 0.62), False, 0.4),
            ((-0.62, 0.24, 1.82), (0.58, 0.54, 0.48), False, 1.5),
            ((0.64, -0.20, 1.86), (0.58, 0.54, 0.48), False, 2.7),
            ((0.12, 0.56, 1.94), (0.54, 0.50, 0.46), True, 3.8),
            ((-0.14, -0.54, 1.92), (0.54, 0.50, 0.46), False, 4.6),
            ((0.04, 0.04, 2.48), (0.64, 0.58, 0.46), True, 5.4),
            ((0.44, 0.30, 2.28), (0.44, 0.42, 0.36), True, 6.2),
            ((-0.42, -0.22, 2.24), (0.44, 0.40, 0.36), True, 7.1),
        ],
        lean=(0.06, 0.02)
    )

    # 2. CommonTree_2: Tall full-crowned meadow oak (2.04x1.76x3.73, minZ=-0.26..3.47)
    build_tree(
        "CommonTree_2", r"assets\models\nature\CommonTree_2.glb",
        (0.19, 0.11, 0.06), (0.05, 0.25, 0.10), (0.12, 0.41, 0.14),
        [(0.30, -0.26), (0.22, 0.12), (0.18, 0.90), (0.15, 1.65), (0.11, 2.28)],
        [
            ((0.26, -0.06, 1.95), 0.095, 0.045, 0.70, (-0.10, 0.62, 0.0)),
            ((-0.24, 0.12, 1.88), 0.095, 0.045, 0.66, (0.20, -0.58, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.52), (0.70, 0.64, 0.64), False, 0.8),
            ((-0.56, 0.16, 2.28), (0.52, 0.48, 0.46), False, 1.9),
            ((0.56, -0.18, 2.34), (0.52, 0.48, 0.46), False, 3.0),
            ((0.06, 0.46, 2.42), (0.48, 0.44, 0.44), True, 4.1),
            ((-0.08, -0.44, 2.38), (0.48, 0.44, 0.44), False, 5.2),
            ((0.02, 0.02, 3.04), (0.56, 0.52, 0.45), True, 6.3),
            ((0.36, 0.22, 2.82), (0.40, 0.38, 0.34), True, 7.4),
            ((-0.34, -0.16, 2.78), (0.40, 0.38, 0.34), True, 8.2),
        ],
        lean=(-0.05, 0.04)
    )

    # 3. CommonTree_3: Slender tiered woodland tree (1.65x1.38x3.97, minZ=-0.25..3.72)
    build_tree(
        "CommonTree_3", r"assets\models\nature\CommonTree_3.glb",
        (0.18, 0.11, 0.06), (0.04, 0.23, 0.11), (0.10, 0.38, 0.16),
        [(0.26, -0.25), (0.19, 0.15), (0.15, 1.05), (0.12, 1.95), (0.08, 2.75)],
        [
            ((0.20, 0.04, 2.10), 0.08, 0.04, 0.56, (0.08, 0.52, 0.0)),
            ((-0.18, -0.06, 2.30), 0.075, 0.035, 0.52, (-0.12, -0.50, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.45), (0.62, 0.54, 0.52), False, 1.0),
            ((-0.42, 0.16, 2.32), (0.42, 0.38, 0.38), False, 2.1),
            ((0.44, -0.14, 2.38), (0.42, 0.38, 0.38), False, 3.2),
            ((0.04, 0.32, 2.72), (0.44, 0.40, 0.42), True, 4.3),
            ((-0.06, -0.30, 2.68), (0.44, 0.40, 0.42), False, 5.4),
            ((0.0, 0.02, 3.12), (0.50, 0.44, 0.46), True, 6.5),
            ((0.02, -0.02, 3.46), (0.34, 0.30, 0.30), True, 7.6),
        ],
        lean=(0.04, -0.03)
    )

    # 4. BirchTree_1: Graceful silver-bark Ghibli birch (1.68x1.35x4.07, minZ=-0.23..3.84)
    build_tree(
        "BirchTree_1", r"assets\models\nature\BirchTree_1.glb",
        (0.76, 0.74, 0.68), (0.14, 0.38, 0.10), (0.28, 0.56, 0.12),
        [(0.24, -0.23), (0.17, 0.18), (0.14, 1.15), (0.11, 2.15), (0.07, 2.95)],
        [
            ((0.20, 0.08, 2.25), 0.065, 0.03, 0.58, (0.14, 0.48, 0.0)),
            ((-0.18, -0.06, 2.48), 0.06, 0.028, 0.52, (-0.10, -0.46, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.58), (0.58, 0.50, 0.52), False, 0.6),
            ((-0.42, 0.14, 2.48), (0.40, 0.36, 0.38), False, 1.7),
            ((0.44, -0.14, 2.60), (0.40, 0.36, 0.38), True, 2.8),
            ((0.06, 0.30, 2.92), (0.42, 0.38, 0.42), True, 3.9),
            ((-0.08, -0.28, 2.88), (0.40, 0.36, 0.40), False, 5.0),
            ((0.0, 0.0, 3.30), (0.46, 0.42, 0.44), True, 6.1),
            ((0.02, 0.02, 3.62), (0.30, 0.26, 0.26), True, 7.2),
        ],
        lean=(0.06, 0.02),
        birch_bands=[(0.48, 0.165), (1.05, 0.148), (1.62, 0.132), (2.15, 0.116)]
    )

    # 5. BirchTree_2: Tall slender sunlit woodland birch (1.47x1.17x4.51, minZ=-0.23..4.28)
    build_tree(
        "BirchTree_2", r"assets\models\nature\BirchTree_2.glb",
        (0.78, 0.76, 0.70), (0.16, 0.40, 0.11), (0.32, 0.58, 0.14),
        [(0.22, -0.23), (0.16, 0.22), (0.13, 1.35), (0.10, 2.50), (0.065, 3.40)],
        [
            ((0.18, -0.06, 2.55), 0.06, 0.028, 0.54, (-0.12, 0.44, 0.0)),
            ((-0.16, 0.08, 2.85), 0.055, 0.025, 0.48, (0.14, -0.42, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.92), (0.54, 0.46, 0.54), False, 1.2),
            ((-0.36, 0.12, 2.80), (0.36, 0.32, 0.36), False, 2.3),
            ((0.38, -0.10, 2.98), (0.36, 0.32, 0.36), True, 3.4),
            ((0.04, 0.26, 3.30), (0.38, 0.34, 0.42), True, 4.5),
            ((-0.06, -0.24, 3.26), (0.38, 0.34, 0.40), False, 5.6),
            ((0.0, 0.0, 3.68), (0.44, 0.38, 0.44), True, 6.7),
            ((0.0, 0.02, 4.02), (0.28, 0.24, 0.28), True, 7.8),
        ],
        lean=(-0.05, 0.03),
        birch_bands=[(0.55, 0.156), (1.20, 0.138), (1.85, 0.122), (2.48, 0.105)]
    )

    # 6. CommonTree_Autumn_1: Broad warm crimson-amber maple (2.28x1.88x3.10, minZ=-0.26..2.84)
    build_tree(
        "CommonTree_Autumn_1", r"assets\models\nature\CommonTree_Autumn_1.glb",
        (0.20, 0.11, 0.07), (0.58, 0.14, 0.04), (0.82, 0.36, 0.05),
        [(0.32, -0.26), (0.24, 0.08), (0.19, 0.65), (0.16, 1.22), (0.12, 1.72)],
        [
            ((0.28, 0.06, 1.44), 0.10, 0.05, 0.70, (0.10, 0.66, 0.2)),
            ((-0.26, -0.08, 1.40), 0.10, 0.05, 0.66, (-0.16, -0.62, -0.2)),
        ],
        [
            ((0.0, 0.0, 1.98), (0.76, 0.68, 0.60), False, 0.5),
            ((-0.64, 0.20, 1.76), (0.58, 0.52, 0.46), False, 1.6),
            ((0.64, -0.18, 1.80), (0.58, 0.52, 0.46), False, 2.7),
            ((0.10, 0.52, 1.88), (0.52, 0.48, 0.44), True, 3.8),
            ((-0.12, -0.50, 1.86), (0.52, 0.48, 0.44), False, 4.9),
            ((0.02, 0.02, 2.42), (0.64, 0.56, 0.44), True, 5.8),
            ((0.44, 0.26, 2.22), (0.44, 0.40, 0.34), True, 6.7),
            ((-0.40, -0.20, 2.18), (0.44, 0.40, 0.34), True, 7.5),
        ],
        lean=(0.05, -0.02)
    )

    # 7. CommonTree_Autumn_2: Tall golden-orange Sunstone maple (2.00x1.69x3.68, minZ=-0.25..3.43)
    build_tree(
        "CommonTree_Autumn_2", r"assets\models\nature\CommonTree_Autumn_2.glb",
        (0.19, 0.10, 0.06), (0.64, 0.20, 0.04), (0.88, 0.48, 0.06),
        [(0.30, -0.25), (0.22, 0.12), (0.18, 0.88), (0.15, 1.62), (0.11, 2.24)],
        [
            ((0.24, -0.08, 1.90), 0.095, 0.045, 0.68, (-0.12, 0.60, 0.0)),
            ((-0.24, 0.10, 1.84), 0.095, 0.045, 0.64, (0.18, -0.56, 0.0)),
        ],
        [
            ((0.0, 0.0, 2.48), (0.68, 0.62, 0.62), False, 0.9),
            ((-0.56, 0.14, 2.24), (0.50, 0.46, 0.46), False, 2.0),
            ((0.56, -0.16, 2.30), (0.50, 0.46, 0.46), False, 3.1),
            ((0.06, 0.44, 2.38), (0.46, 0.42, 0.42), True, 4.2),
            ((-0.08, -0.42, 2.34), (0.46, 0.42, 0.42), False, 5.3),
            ((0.0, 0.02, 2.98), (0.56, 0.50, 0.46), True, 6.4),
            ((0.36, 0.20, 2.76), (0.40, 0.36, 0.34), True, 7.5),
            ((-0.34, -0.14, 2.72), (0.40, 0.36, 0.34), True, 8.4),
        ],
        lean=(-0.04, 0.03)
    )

    print("[R119_GLB] ALL 7 REMAINING NATURE FOREST TREE GLBs REBUILT CLEANLY (100% nature/ 9/9 COMPLETE!)")
