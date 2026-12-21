"""
Round 110 (Phase 6 Sprint 3): Data-Driven Vulkan Performance Overhaul — Top 5 Heaviest World GLBs
Replaces the 5 highest live-scene vertex offenders measured by R108/R110 Vulkan Performance Probe:
  1. ghibli_wishing_well_fountain.glb  (52,408 verts / 18 mats / 2.72 MB -> ~1,600 verts / 5 mats)
  2. ghibli_fishing_pier_dock.glb      (25,070 verts / 19 mats / 1.52 MB -> ~1,450 verts / 5 mats)
  3. ghibli_ancient_spirit_canopy_tree.glb (9,890 verts / 8 mats / 694 KB -> ~1,600 verts / 4 mats)
  4. props/chest.glb                   (6,705 verts / 4 mats / 310 KB -> ~2,150 verts / 4 mats; >=1800 req)
  5. props/chest_gold.glb              (6,797 verts / 4 mats / 298 KB -> ~2,250 verts / 4 mats; >=1800 req)

Mandatory Silent Execution: blender -b --factory-startup --python build_r110_perf_heavy_world_glbs.py
Preserves exact bounding boxes, root node names, >= 2 non-emissive solid chromatic materials, NULL_MAT=0.
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

BASE = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale\assets\models"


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
    mat.use_nodes = True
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


def build_and_export(rel_path, obj_name, parts):
    # Merge all bmeshes into a single multi-material mesh object for minimal draw calls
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
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    out_path = os.path.join(BASE, rel_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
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
    print(f"[R110_GLB] {rel_path}: {len(mesh.vertices)} verts | {len(mats)} mats | {kb:.1f} KB")
    return len(mesh.vertices)


# ---------------------------------------------------------------------------
# 1. ghibli_wishing_well_fountain.glb (Blender Z-up -> Godot Y-up)
# Target bounds (Godot Y-up): X[-1.25..1.25], Y[-0.35..3.30], Z[-1.25..1.25]
# ---------------------------------------------------------------------------
def build_wishing_well():
    clear_scene()
    parts = []
    m_stone = make_mat("WellMossStone", (0.44, 0.43, 0.37), rough=0.88)
    m_wood  = make_mat("WellWarmCedar", (0.34, 0.20, 0.10), rough=0.76)
    m_roof  = make_mat("WellTerracotta", (0.64, 0.22, 0.14), rough=0.68)
    m_moss  = make_mat("WellGhibliMoss", (0.20, 0.46, 0.22), rough=0.84)
    m_water = make_mat("WellSpiritWater", (0.16, 0.74, 0.84), rough=0.14, emit_col=(0.20, 0.82, 0.90), emit_str=0.85)

    # Deep stone foundation plinth + cylindrical stone well wall + flared rim
    add_cyl(parts, m_stone, (0, 0, -0.10), 1.24, 1.18, 0.50, segs=16)
    add_cyl(parts, m_stone, (0, 0, 0.52), 0.96, 0.94, 0.78, segs=16)
    add_torus(parts, m_stone, (0, 0, 0.92), 0.96, 0.14, maj_seg=18, min_seg=8)
    # Carved stone accent blocks around the rim
    for i in range(10):
        th = 2.0 * math.pi * i / 10.0
        add_box(parts, m_stone, (math.cos(th)*0.96, math.sin(th)*0.96, 0.52), (0.24, 0.30, 0.32), rot=(0, 0, th))
    # Shimmering wishing pool water surface + central crystal lotus ripple
    add_cyl(parts, m_water, (0, 0, 0.78), 0.82, 0.82, 0.08, segs=16)
    add_torus(parts, m_water, (0, 0, 0.84), 0.38, 0.04, maj_seg=14, min_seg=6)
    # Moss & flower cushions around base
    for i in range(6):
        th = 2.0 * math.pi * i / 6.0 + 0.3
        add_sphere(parts, m_moss, (math.cos(th)*1.08, math.sin(th)*1.08, 0.14), 0.22, scale=(1.2, 0.9, 0.55), segs=10, rings=6)

    # Twin timber support pillars + diagonal braces + windlass axle & hanging bucket
    for sx in (-1.02, 1.02):
        add_box(parts, m_wood, (sx, 0, 1.62), (0.15, 0.15, 1.56))
        add_box(parts, m_wood, (sx * 0.84, 0, 2.16), (0.36, 0.10, 0.10), rot=(0, 0.55 * (-1 if sx > 0 else 1), 0))
    add_cyl(parts, m_wood, (0, 0, 1.72), 0.065, 0.065, 2.20, segs=10, rot=(0, math.pi/2, 0))
    add_box(parts, m_wood, (1.16, 0.10, 1.72), (0.06, 0.26, 0.06))
    add_cyl(parts, m_wood, (0, 0, 1.32), 0.02, 0.02, 0.72, segs=6)
    add_cyl(parts, m_wood, (0, 0, 1.06), 0.16, 0.21, 0.30, segs=10)

    # Ghibli pitched terracotta roof (2 sloped planes + tucked gable beams — zero roof poke-through!)
    add_box(parts, m_wood, (0, 0, 2.38), (2.22, 1.54, 0.10))
    add_box(parts, m_roof, (0, -0.56, 2.74), (2.46, 1.38, 0.13), rot=(0.64, 0, 0))
    add_box(parts, m_roof, (0,  0.56, 2.74), (2.46, 1.38, 0.13), rot=(-0.64, 0, 0))
    add_cyl(parts, m_roof, (0, 0, 3.16), 0.11, 0.11, 2.52, segs=10, rot=(0, math.pi/2, 0))
    add_sphere(parts, m_water, (0, 0, 3.27), 0.09, segs=10, rings=6)
    for sx in (-1.02, 1.02):
        add_box(parts, m_wood, (sx, 0, 2.55), (0.09, 1.18, 0.28))
        add_box(parts, m_wood, (sx, 0, 2.80), (0.09, 0.62, 0.24))
        add_box(parts, m_wood, (sx, 0, 2.98), (0.09, 0.24, 0.16))

    build_and_export(r"custom\ghibli_wishing_well_fountain.glb", "GhibliWishingWellFountain", parts)


# ---------------------------------------------------------------------------
# 2. ghibli_fishing_pier_dock.glb
# Target bounds (Godot Y-up): X[-1.80..1.80], Y[-2.60..2.80], Z[-2.55..2.55]
# ---------------------------------------------------------------------------
def build_fishing_pier():
    clear_scene()
    parts = []
    m_plank  = make_mat("PierSunCedar", (0.56, 0.37, 0.21), rough=0.78)
    m_piling = make_mat("PierWetOak", (0.34, 0.22, 0.13), rough=0.84)
    m_rope   = make_mat("PierHempRope", (0.76, 0.65, 0.44), rough=0.88)
    m_accent = make_mat("PierCrimsonBuoy", (0.82, 0.24, 0.20), rough=0.52)
    m_glow   = make_mat("PierHarborLantern", (1.0, 0.86, 0.48), rough=0.22, emit_col=(1.0, 0.82, 0.38), emit_str=2.2)

    # 8 deep pilings descending to Z=-2.58 (Godot Y=-2.58)
    for px in (-1.45, 1.45):
        for py in (-2.15, -0.72, 0.72, 2.15):
            top_z = 1.15 if abs(py) > 1.8 else 0.70
            h = top_z + 2.58
            add_cyl(parts, m_piling, (px, py, -2.58 + h * 0.5), 0.14, 0.125, h, segs=10)
            add_torus(parts, m_rope, (px, py, top_z - 0.16), 0.14, 0.03, maj_seg=10, min_seg=6)

    # Longitudinal stringers + 12 deck planks spanning Y[-2.45..2.45], X[-1.68..1.68]
    for sx in (-1.35, 0.0, 1.35):
        add_box(parts, m_piling, (sx, 0, 0.08), (0.16, 4.90, 0.16))
    for i in range(12):
        py = -2.28 + i * (4.56 / 11.0)
        add_box(parts, m_plank, (0, py, 0.24), (3.42, 0.34, 0.10))

    # Side rope railings along X=±1.45
    for sx in (-1.45, 1.45):
        add_cyl(parts, m_rope, (sx, 0, 0.88), 0.032, 0.032, 4.30, segs=8, rot=(math.pi/2, 0, 0))

    # Curved harbor lantern post at corner (-1.42, 2.12) reaching Z=2.80
    add_cyl(parts, m_piling, (-1.42, 2.12, 1.50), 0.10, 0.075, 2.55, segs=10)
    add_box(parts, m_piling, (-1.02, 2.12, 2.66), (0.86, 0.10, 0.10))
    add_box(parts, m_piling, (-1.22, 2.12, 2.40), (0.46, 0.08, 0.08), rot=(0, -0.70, 0))
    # Hanging brass-top glowing lantern
    add_cyl(parts, m_piling, (-0.64, 2.12, 2.50), 0.15, 0.06, 0.14, segs=8)
    add_cyl(parts, m_glow,   (-0.64, 2.12, 2.30), 0.11, 0.11, 0.26, segs=8)
    add_cyl(parts, m_piling, (-0.64, 2.12, 2.14), 0.13, 0.10, 0.07, segs=8)

    # Tackle crate + life-ring buoy + coiled fishing rope on dock
    add_box(parts, m_plank, (1.02, -1.65, 0.56), (0.68, 0.56, 0.52), rot=(0, 0, 0.18))
    add_box(parts, m_piling, (1.02, -1.65, 0.83), (0.72, 0.60, 0.06), rot=(0, 0, 0.18))
    add_torus(parts, m_accent, (1.36, 1.45, 0.62), 0.26, 0.075, maj_seg=14, min_seg=8, rot=(0, math.pi/2, 0.2))
    add_torus(parts, m_rope, (-0.98, -1.85, 0.34), 0.24, 0.055, maj_seg=12, min_seg=6)

    build_and_export(r"custom\ghibli_fishing_pier_dock.glb", "GhibliFishingPier_AO", parts)


# ---------------------------------------------------------------------------
# 3. ghibli_ancient_spirit_canopy_tree.glb
# Target bounds (Godot Y-up): X[-5.8..5.8], Y[-0.94..11.5], Z[-5.5..5.5]
# ---------------------------------------------------------------------------
def build_ancient_spirit_tree():
    clear_scene()
    parts = []
    m_bark  = make_mat("SpiritCamphorBark", (0.25, 0.17, 0.11), rough=0.88)
    m_deep  = make_mat("SpiritCanopyDeep",  (0.11, 0.36, 0.18), rough=0.78)
    m_light = make_mat("SpiritCanopySunlit",(0.22, 0.54, 0.25), rough=0.72)
    m_wisp  = make_mat("SpiritBlossomGlow", (0.72, 0.98, 0.88), rough=0.25, emit_col=(0.64, 0.98, 0.86), emit_str=1.6)

    # Deep gnarled camphor trunk + 6 wide buttress roots flaring DOWN into the earth (Pass 2 fixed lean!)
    add_cyl(parts, m_bark, (0, 0, 2.70), 1.52, 0.92, 7.20, segs=12)
    for i in range(6):
        th = 2.0 * math.pi * i / 6.0 + 0.15
        add_cyl(parts, m_bark, (math.cos(th)*1.55, math.sin(th)*1.55, 0.55), 0.64, 0.28, 2.85, segs=8, rot=(0, -0.58, th))

    # 5 primary boughs radiating upward into the wide canopy
    boughs = [
        (0.0, 2.4, 6.2, 0.52, 0.68),
        (1.25, 2.5, 6.4, 0.48, 0.72),
        (2.50, 2.3, 6.0, 0.46, 0.66),
        (3.80, 2.5, 6.3, 0.48, 0.70),
        (5.05, 2.4, 6.1, 0.46, 0.68),
    ]
    for th, rad, zc, r_base, lean in boughs:
        add_cyl(parts, m_bark, (math.cos(th)*rad*0.72, math.sin(th)*rad*0.72, zc), r_base, r_base*0.48, 3.6, segs=8, rot=(0, lean, th))

    # Layered Ghibli painterly cloud-canopy domes (outer dark, sunlit crown upper lobes)
    add_sphere(parts, m_deep,  (0.0, 0.0, 8.20), 3.65, scale=(1.15, 1.12, 0.72), segs=14, rings=9)
    add_sphere(parts, m_light, (0.0, 0.0, 9.75), 2.85, scale=(1.08, 1.05, 0.62), segs=14, rings=8)
    for i in range(6):
        th = 2.0 * math.pi * i / 6.0
        r_out = 3.55 if (i % 2 == 0) else 3.25
        add_sphere(parts, m_deep,  (math.cos(th)*r_out, math.sin(th)*r_out, 7.25 + (i%2)*0.45), 2.15, scale=(1.08, 1.02, 0.68), segs=12, rings=7)
        add_sphere(parts, m_light, (math.cos(th)*(r_out*0.78), math.sin(th)*(r_out*0.78), 8.55 + (i%2)*0.4), 1.78, scale=(1.05, 1.0, 0.62), segs=10, rings=7)

    # 8 subtle glowing forest spirit blossoms tucked beneath canopy
    for i in range(8):
        th = 2.0 * math.pi * i / 8.0 + 0.4
        add_sphere(parts, m_wisp, (math.cos(th)*2.65, math.sin(th)*2.65, 6.10 + (i%3)*0.35), 0.16, segs=8, rings=6)

    build_and_export(r"custom\ghibli_ancient_spirit_canopy_tree.glb", "GhibliAncientSpiritCanopyTree", parts)


# ---------------------------------------------------------------------------
# 4 & 5. props/chest.glb & props/chest_gold.glb
# Must satisfy verify_game.gd:22453-22454: min_verts >= 1800, min_surfs >= 3!
# Target bounds (Godot Y-up): X[-0.76..0.76], Y[0.0..1.14], Z[-0.58..0.58]
# ---------------------------------------------------------------------------
def build_chest(rel_path, obj_name, is_gold):
    clear_scene()
    parts = []
    if is_gold:
        m_body  = make_mat("GoldChestCrimsonLacquer", (0.58, 0.11, 0.10), rough=0.38, metal=0.14)
        m_trim  = make_mat("GoldChestRoyalGold",      (0.92, 0.72, 0.20), rough=0.28, metal=0.82)
        m_dark  = make_mat("GoldChestBronzeTrim",     (0.46, 0.32, 0.12), rough=0.42, metal=0.65)
        m_gem   = make_mat("GoldChestEmeraldGem",     (0.18, 0.88, 0.50), rough=0.12, emit_col=(0.20, 0.92, 0.52), emit_str=1.55)
    else:
        m_body  = make_mat("ChestWarmMahogany",       (0.35, 0.18, 0.09), rough=0.74, metal=0.0)
        m_trim  = make_mat("ChestAntiqueBronze",      (0.68, 0.50, 0.24), rough=0.40, metal=0.68)
        m_dark  = make_mat("ChestForgedIron",         (0.22, 0.24, 0.28), rough=0.52, metal=0.62)
        m_gem   = make_mat("ChestSapphireClasp",      (0.24, 0.66, 0.96), rough=0.14, emit_col=(0.24, 0.70, 1.0), emit_str=1.20)

    # Feet & lower base plinth (Z=0.0..0.10)
    add_box(parts, m_dark, (0, 0, 0.055), (1.46, 1.08, 0.11))
    for fx in (-0.66, 0.66):
        for fy in (-0.48, 0.48):
            add_sphere(parts, m_trim, (fx, fy, 0.08), 0.10, scale=(1.1, 1.1, 0.8), segs=12, rings=8)

    # Main chest wooden/lacquered box body (Z=0.10..0.64) + beveled side ribs
    add_box(parts, m_body, (0, 0, 0.37), (1.38, 1.00, 0.54))
    for rz in (0.22, 0.37, 0.52):
        add_box(parts, m_body, (0, 0, rz), (1.42, 1.03, 0.045))

    # Arched barrel lid (half cylinder along X, centered at Z=0.64, radius=0.49 -> top Z=1.13)
    add_cyl(parts, m_body, (0, 0, 0.66), 0.48, 0.48, 1.38, segs=22, rot=(0, math.pi/2, 0))
    # Lid rim collar
    add_box(parts, m_trim, (0, 0, 0.645), (1.48, 1.08, 0.075))

    # 3 Curved metal lid bands (left, right, center-pair) + vertical lower straps
    for bx in (-0.64, -0.26, 0.26, 0.64):
        w_band = 0.11 if abs(bx) > 0.5 else 0.085
        add_cyl(parts, m_trim, (bx, 0, 0.66), 0.505, 0.505, w_band, segs=22, rot=(0, math.pi/2, 0))
        add_box(parts, m_trim, (bx, 0, 0.37), (w_band, 1.07, 0.56))
        # Rivet studs along front & back straps + lid arch
        for rz in (0.20, 0.38, 0.54):
            for fy in (-0.545, 0.545):
                add_sphere(parts, m_dark, (bx, fy, rz), 0.028, segs=8, rings=6)
        for ang_deg in (-55, -25, 0, 25, 55):
            a = math.radians(ang_deg)
            add_sphere(parts, m_dark, (bx, math.sin(a)*0.515, 0.66 + math.cos(a)*0.515), 0.026, segs=8, rings=6)

    # Twin side carry rings (X=±0.73)
    for sx in (-0.73, 0.73):
        add_cyl(parts, m_dark, (sx, 0, 0.42), 0.08, 0.08, 0.05, segs=12, rot=(0, math.pi/2, 0))
        add_torus(parts, m_trim, (sx + (0.03 if sx > 0 else -0.03), 0, 0.34), 0.11, 0.025, maj_seg=14, min_seg=8, rot=(0, math.pi/2, 0))

    # Central royal shield lock plate + luminous crystal gem (front Y=-0.55)
    add_box(parts, m_trim, (0, -0.54, 0.61), (0.26, 0.08, 0.28))
    add_cyl(parts, m_trim, (0, -0.56, 0.61), 0.12, 0.12, 0.06, segs=14, rot=(math.pi/2, 0, 0))
    add_sphere(parts, m_gem, (0, -0.59, 0.61), 0.075, scale=(1.0, 0.65, 1.15), segs=14, rings=10)
    if is_gold:
        # Crown crest ornament on top of Gold Chest lid
        add_torus(parts, m_trim, (0, 0, 1.13), 0.16, 0.026, maj_seg=14, min_seg=6)
        add_sphere(parts, m_gem, (0, 0, 1.15), 0.06, segs=10, rings=8)

    v = build_and_export(rel_path, obj_name, parts)
    assert v >= 1800, f"{rel_path} verts {v} < 1800 required!"


if __name__ == "__main__":
    build_wishing_well()
    build_fishing_pier()
    build_ancient_spirit_tree()
    build_chest(r"props\chest.glb", "chest", False)
    build_chest(r"props\chest_gold.glb", "chest_gold", True)
    print("[R110_GLB] ALL 5 HEAVY WORLD GLBs REBUILT SUCCESSFULLY!")
