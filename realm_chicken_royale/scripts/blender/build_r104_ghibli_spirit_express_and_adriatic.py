import bpy
import bmesh
import math
import os
import sys
from mathutils import Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for col in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for item in list(col):
            col.remove(item)


# ==============================================================================
# STUDIO GHIBLI PAINTERLY PACKED PBR MATERIALS (CALM, ZERO CHECKERBOARD)
# ==============================================================================
def make_stone_mat(name="M_GhibliStone", c1=(0.48, 0.49, 0.46), c2=(0.62, 0.61, 0.56)):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 4.0 + off)
        fu, fv = (u * 4.0 + off) % 1.0, (v * 6.0) % 1.0
        if fu < 0.045 or fu > 0.955 or fv < 0.06 or fv > 0.94:
            return (c1[0] * 0.58, c1[1] * 0.58, c1[2] * 0.58)
        h = math.sin(row * 17.3 + col * 31.7) * 0.5 + 0.5
        t = h * 0.70
        return (c1[0] * (1.0 - t) + c2[0] * t, c1[1] * (1.0 - t) + c2[1] * t, c1[2] * (1.0 - t) + c2[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.16)


def make_plaster_mat(name="M_WarmPlaster", tint=(0.90, 0.85, 0.74)):
    def pixel_fn(u, v):
        n1 = math.sin((u * 3.0 + math.cos(v * math.tau * 2.0) * 0.24) * math.tau)
        n2 = math.cos((v * 2.5 - u * 1.8) * math.tau)
        dv = (0.20 * n1 + 0.14 * n2) * 0.052
        return (max(0.0, min(1.0, tint[0] + dv)), max(0.0, min(1.0, tint[1] + dv * 0.95)), max(0.0, min(1.0, tint[2] + dv * 0.88)))
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_wood_mat(name="M_GhibliWood", base=(0.36, 0.23, 0.13), grain=(0.50, 0.34, 0.20)):
    def pixel_fn(u, v):
        plank = math.floor(v * 6.0)
        fv = (v * 6.0) % 1.0
        if fv < 0.055 or fv > 0.945:
            return (base[0] * 0.54, base[1] * 0.54, base[2] * 0.54)
        w = 0.5 + 0.5 * math.sin((u * 2.0 + math.sin(v * math.tau * 5.0) * 0.16 + plank * 0.37) * math.tau)
        t = w * 0.68
        return (base[0] * (1.0 - t) + grain[0] * t, base[1] * (1.0 - t) + grain[1] * t, base[2] * (1.0 - t) + grain[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.18)


def make_shingle_mat(name="M_GhibliRoof", c1=(0.64, 0.28, 0.18), c2=(0.78, 0.38, 0.23)):
    def pixel_fn(u, v):
        row = math.floor(v * 8.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 8.0 + off)
        fu, fv = (u * 8.0 + off) % 1.0, (v * 8.0) % 1.0
        if fv < 0.08 or fu < 0.05:
            return (c1[0] * 0.56, c1[1] * 0.56, c1[2] * 0.56)
        h = math.sin(row * 14.3 + col * 23.7) * 0.5 + 0.5
        t = h * 0.74
        return (c1[0] * (1.0 - t) + c2[0] * t, c1[1] * (1.0 - t) + c2[1] * t, c1[2] * (1.0 - t) + c2[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.0, spec=0.18)


def make_foliage_mat(name="M_HerbFoliage", c1=(0.20, 0.52, 0.26), c2=(0.38, 0.70, 0.34)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.35) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_gold_mat(name="M_GhibliBrass", col=(0.92, 0.72, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.25, metallic=0.84, spec=0.58)


def make_copper_mat(name="M_CopperPatina", col=(0.18, 0.50, 0.46)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.38, metallic=0.48, spec=0.44)


def make_lacquer_mat(name="M_CrimsonPaint", col=(0.76, 0.14, 0.15)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.26, metallic=0.10, spec=0.52)


def make_iron_mat(name="M_CastIron", col=(0.20, 0.22, 0.25)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.42, metallic=0.78, spec=0.46)


def make_glass_mat(name="M_ConservatoryGlass", col=(0.56, 0.86, 0.90)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.12, metallic=0.12, spec=0.78)


def make_glow_mat(name="M_WarmGlow", base=(1.0, 0.80, 0.34), emit=(1.0, 0.84, 0.42), strength=0.52):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.06, spec=0.56)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


# ==============================================================================
# CLEAN PRIMITIVES & UNSTRETCHED RAW UV EXPORT
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.015, smooth=True):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.002:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=1, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_cyl(bm, center, r1, r2, depth, segs=16, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_sphere(bm, center, radius, u_segs=14, v_segs=10, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_torus(bm, center, major_r, minor_r, maj_segs=26, min_segs=8, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    rings = []
    for i in range(maj_segs):
        a = (i / float(maj_segs)) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(min_segs):
            b = (j / float(min_segs)) * math.tau
            cb, sb = math.cos(b), math.sin(b)
            r = major_r + minor_r * cb
            p = xf @ Matrix.Translation((r * ca, r * sa, minor_r * sb)).to_translation()
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(maj_segs):
        inext = (i + 1) % maj_segs
        for j in range(min_segs):
            jnext = (j + 1) % min_segs
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
            f.material_index = mat_idx
            f.smooth = smooth


def add_gable_triangle_x(bm, x_center, y_center, z_base, half_y, height, thick_x=0.20, mat_idx=1):
    """Exact flush triangular gable wall along X (zero side overhang!)."""
    hx = thick_x * 0.5
    vl = [bm.verts.new(p) for p in [
        (x_center - hx, y_center - half_y, z_base),
        (x_center - hx, y_center + half_y, z_base),
        (x_center - hx, y_center, z_base + height),
    ]]
    vr = [bm.verts.new(p) for p in [
        (x_center + hx, y_center - half_y, z_base),
        (x_center + hx, y_center + half_y, z_base),
        (x_center + hx, y_center, z_base + height),
    ]]
    for fv in [(vl[0], vl[2], vl[1]), (vr[0], vr[1], vr[2]), (vl[0], vl[1], vr[1], vr[0]), (vl[1], vl[2], vr[2], vr[1]), (vl[2], vl[0], vr[0], vr[2])]:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        f.smooth = False


def add_gable_triangle_y(bm, x_center, y_center, z_base, half_x, height, thick_y=0.20, mat_idx=1):
    """Exact flush triangular gable wall along Y (front/back gable, zero overhang!)."""
    hy = thick_y * 0.5
    vf = [bm.verts.new(p) for p in [
        (x_center - half_x, y_center - hy, z_base),
        (x_center + half_x, y_center - hy, z_base),
        (x_center, y_center - hy, z_base + height),
    ]]
    vb = [bm.verts.new(p) for p in [
        (x_center - half_x, y_center + hy, z_base),
        (x_center + half_x, y_center + hy, z_base),
        (x_center, y_center + hy, z_base + height),
    ]]
    for fv in [(vf[0], vf[1], vf[2]), (vb[0], vb[2], vb[1]), (vf[0], vb[0], vb[1], vf[1]), (vf[1], vb[1], vb[2], vf[2]), (vf[2], vb[2], vb[0], vf[0])]:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        f.smooth = False


def bmesh_to_obj(bm, name, mats, uv_scale=0.42, location=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = vco.x * uv_scale + 0.5, vco.y * uv_scale + 0.5
            elif ax >= ay:
                u, v = vco.y * uv_scale + 0.5, vco.z * uv_scale
            else:
                u, v = vco.x * uv_scale + 0.5, vco.z * uv_scale
            uv_layer.data[li].uv = (u, v)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj


def export_scene_glb(out_filename):
    out_path = os.path.join(CUSTOM_DIR, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    total_v = sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == "MESH")
    total_m = len(bpy.data.materials)
    print(f"[R104_SPIRIT_EXPRESS] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. ghibli_herb_greenhouse.glb — Kiki/Arrietty Botanical Glass Herb Conservatory
#    Exact bounds: X[-3.10..3.10], Y[-3.22..2.50], Z[0.0..6.03] (cut from 8,068 -> ~1,650 verts!)
# ==============================================================================
def build_ghibli_herb_greenhouse():
    clear_scene()
    stone_m = make_stone_mat("M_GhStone", (0.52, 0.52, 0.48), (0.68, 0.66, 0.60))
    wood_m = make_wood_mat("M_GhCedarFrame", (0.34, 0.24, 0.14), (0.46, 0.34, 0.20))
    glass_m = make_glass_mat("M_GhSkyGlass", (0.58, 0.88, 0.90))
    copper_m = make_copper_mat("M_GhCopperTrim", (0.18, 0.50, 0.46))
    herb_m = make_foliage_mat("M_GhHerbs", (0.20, 0.56, 0.28), (0.38, 0.74, 0.36))
    blossom_m = make_foliage_mat("M_GhFlowers", (0.94, 0.56, 0.68), (1.0, 0.78, 0.82))
    gold_m = make_gold_mat("M_GhBrassCrest")

    bm = bmesh.new()
    # Carved botanical dwarf stone wall base (z=0.0..1.05) + raised front terrace step
    add_box(bm, (0.0, -0.35, 0.52), (5.92, 5.24, 1.04), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -3.02, 0.22), (2.20, 0.58, 0.44), mat_idx=0, bevel_w=0.03)
    # Conservatory glass enclosure walls (z=1.05..3.52) with crisp cedar vertical & horizontal mullions (Pass 2!)
    add_box(bm, (0.0, -0.35, 2.28), (5.58, 4.92, 2.46), mat_idx=2, bevel_w=0.02)
    for sx in (-2.82, -1.86, -0.94, 0.0, 0.94, 1.86, 2.82):
        for sy in (-2.84, 2.14):
            add_box(bm, (sx, sy, 2.28), (0.12, 0.14, 2.54), mat_idx=1, bevel_w=0.008)
    for hz in (1.72, 2.58):
        add_box(bm, (0.0, -2.84, hz), (5.72, 0.14, 0.10), mat_idx=1, bevel_w=0.008)
        add_box(bm, (0.0, 2.14, hz), (5.72, 0.14, 0.10), mat_idx=1, bevel_w=0.008)
    for sy in (-1.20, 0.50):
        for sx in (-2.82, 2.82):
            add_box(bm, (sx, sy, 2.28), (0.14, 0.14, 2.54), mat_idx=1, bevel_w=0.008)
    add_box(bm, (0.0, -2.84, 3.52), (5.86, 0.22, 0.20), mat_idx=3, bevel_w=0.015)
    add_box(bm, (0.0, 2.14, 3.52), (5.86, 0.22, 0.20), mat_idx=3, bevel_w=0.015)
    # Pitched glass conservatory gable roof (z=3.52..5.68) with copper rafters, front gable mullions & gilded finial ridge!
    for side in (-1.0, 1.0):
        add_box(bm, (side * 1.50, -0.35, 4.54), (3.44, 5.36, 0.14), rot=(0.0, side * 0.68, 0.0), mat_idx=2, bevel_w=0.015)
        for ry in (-2.65, -0.95, 0.75, 2.05):
            add_box(bm, (side * 1.50, ry, 4.62), (3.48, 0.14, 0.14), rot=(0.0, side * 0.68, 0.0), mat_idx=3, bevel_w=0.01)
    for gy in (-2.80, 2.10):
        add_gable_triangle_y(bm, 0.0, gy, 3.52, 2.80, 2.16, thick_y=0.14, mat_idx=2)
    # Crisp Pass 2 radial/vertical cedar glazing bars on front glass gable (-2.86)
    add_box(bm, (0.0, -2.88, 4.56), (0.12, 0.08, 2.08), mat_idx=1, bevel_w=0.006)
    for gx, gh in [(-1.25, 1.15), (1.25, 1.15)]:
        add_box(bm, (gx, -2.88, 3.52 + gh * 0.5), (0.10, 0.08, gh), mat_idx=1, bevel_w=0.006)
    add_box(bm, (0.0, -2.88, 4.46), (2.96, 0.08, 0.10), mat_idx=1, bevel_w=0.006)
    add_torus(bm, (0.0, -2.88, 4.78), 0.42, 0.045, maj_segs=20, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    add_box(bm, (0.0, -0.35, 5.66), (0.22, 5.52, 0.22), mat_idx=6, bevel_w=0.015)
    for fy in (-2.85, 0.0, 2.15):
        add_cyl(bm, (0.0, fy, 5.90), 0.12, 0.02, 0.34, segs=8, mat_idx=6)
    # Front greenhouse arched wooden entry door + copper porch hood (-Y)
    add_box(bm, (0.0, -2.88, 1.98), (1.42, 0.16, 2.12), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, -3.02, 3.16), (1.84, 0.62, 0.12), rot=(0.30, 0.0, 0.0), mat_idx=3, bevel_w=0.012)
    # Lush herb planters & blooming flower boxes flanking front & sides of the conservatory!
    for sx in (-1.85, 1.85):
        add_box(bm, (sx, -3.02, 0.72), (1.52, 0.48, 0.42), mat_idx=1, bevel_w=0.015)
        for hi in (-0.45, 0.0, 0.45):
            add_sphere(bm, (sx + hi, -3.02, 1.08), 0.28, u_segs=8, v_segs=6, scale=(1.1, 0.9, 0.85), mat_idx=4)
        add_sphere(bm, (sx, -3.04, 1.24), 0.16, u_segs=8, v_segs=6, mat_idx=5)

    bmesh_to_obj(bm, "GhibliHerbGreenhouse_AO", [stone_m, wood_m, glass_m, copper_m, herb_m, blossom_m, gold_m], uv_scale=0.35)
    export_scene_glb("ghibli_herb_greenhouse.glb")


# ==============================================================================
# 2. ghibli_clockwork_train_station.glb — Spirit Express Clockwork Station
#    Exact bounds: X[-3.47..3.47], Y[-4.20..2.86], Z[0.0..7.18]
# ==============================================================================
def build_ghibli_clockwork_train_station():
    clear_scene()
    stone_m = make_stone_mat("M_StnStone", (0.48, 0.48, 0.45), (0.64, 0.62, 0.56))
    plaster_m = make_plaster_mat("M_StnCream", (0.93, 0.88, 0.78))
    wood_m = make_wood_mat("M_StnCedar", (0.34, 0.22, 0.13), (0.48, 0.31, 0.18))
    roof_m = make_shingle_mat("M_StnTerracotta", (0.66, 0.26, 0.18), (0.80, 0.36, 0.22))
    copper_m = make_copper_mat("M_StnCanopyTeal", (0.18, 0.48, 0.46))
    gold_m = make_gold_mat("M_StnBrass")
    window_m = make_glow_mat("M_StnTicketGlow", (1.0, 0.82, 0.38), (1.0, 0.86, 0.46), strength=0.50)

    bm = bmesh.new()
    # Elevated stone train boarding platform quay (Y=-4.15..2.82, Z=0..0.76)
    add_box(bm, (0.0, -0.68, 0.38), (6.88, 6.96, 0.76), mat_idx=0, bevel_w=0.05)
    # Station ticket hall building (Y=-1.35..2.65, Z=0.76..3.95)
    add_box(bm, (0.0, 0.65, 2.34), (6.30, 3.92, 3.18), mat_idx=1, bevel_w=0.04)
    for sx in (-3.12, 0.0, 3.12):
        for sy in (-1.30, 2.60):
            add_box(bm, (sx, sy, 2.34), (0.24, 0.24, 3.22), mat_idx=2, bevel_w=0.015)
    # Glowing arched ticket windows & central entrance on platform face (-Y)
    for wx in (-1.85, 1.85):
        add_box(bm, (wx, -1.34, 2.28), (1.42, 0.14, 1.38), mat_idx=6, bevel_w=0.015)
        add_box(bm, (wx, -1.42, 2.28), (0.08, 0.05, 1.40), mat_idx=2, bevel_w=0.005)
        add_box(bm, (wx, -1.42, 2.28), (1.44, 0.05, 0.08), mat_idx=2, bevel_w=0.005)
    add_box(bm, (0.0, -1.34, 1.86), (1.48, 0.16, 2.18), mat_idx=2, bevel_w=0.02)
    # Pitched station terracotta roof (z=3.92..5.95) + EXACT flush triangular end gables!
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, 0.65 + side * 1.18, 4.92), (6.84, 2.86, 0.20), rot=(side * -0.72, 0.0, 0.0), mat_idx=3, bevel_w=0.02)
    add_box(bm, (0.0, 0.65, 5.90), (6.90, 0.28, 0.22), mat_idx=5, bevel_w=0.02)
    for sx in (-3.10, 3.10):
        add_gable_triangle_x(bm, sx, 0.65, 3.92, 1.96, 1.98, thick_x=0.22, mat_idx=1)
    # Grand Clockwork Turret Gable crowning center platform (z=4.2..7.16) + glowing brass station clockface!
    add_box(bm, (0.0, -0.82, 5.32), (1.92, 1.44, 2.22), mat_idx=1, bevel_w=0.03)
    add_cyl(bm, (0.0, -0.82, 6.76), 1.38, 0.06, 0.80, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=4, smooth=False)
    add_sphere(bm, (0.0, -0.82, 7.12), 0.12, u_segs=8, v_segs=6, mat_idx=5)
    add_cyl(bm, (0.0, -1.56, 5.42), 0.68, 0.68, 0.12, segs=22, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    add_torus(bm, (0.0, -1.58, 5.42), 0.68, 0.068, maj_segs=24, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
    add_box(bm, (0.0, -1.64, 5.62), (0.08, 0.05, 0.42), mat_idx=2, bevel_w=0.005)
    add_box(bm, (0.20, -1.64, 5.42), (0.38, 0.05, 0.08), mat_idx=2, bevel_w=0.005)
    # Cantilevered copper boarding canopy sheltering platform (-Y = -1.35..-4.05) + twin brass lamps!
    add_box(bm, (0.0, -2.72, 3.48), (6.72, 2.84, 0.16), rot=(0.14, 0.0, 0.0), mat_idx=4, bevel_w=0.02)
    for sx in (-2.85, 2.85):
        add_cyl(bm, (sx, -3.72, 2.04), 0.14, 0.11, 2.58, segs=10, mat_idx=2)
        add_sphere(bm, (sx, -3.72, 3.04), 0.22, u_segs=10, v_segs=8, mat_idx=6)

    bmesh_to_obj(bm, "GhibliClockworkTrainStation_AO", [stone_m, plaster_m, wood_m, roof_m, copper_m, gold_m, window_m], uv_scale=0.32)
    export_scene_glb("ghibli_clockwork_train_station.glb")


# ==============================================================================
# 3. ghibli_spirit_bridge_shrine.glb — Vermilion Spirit River Bridge Gate
#    Exact bounds: X[-2.28..2.28], Y[-1.40..1.40], Z[0.0..3.96]
# ==============================================================================
def build_ghibli_spirit_bridge_shrine():
    clear_scene()
    stone_m = make_stone_mat("M_BrStone", (0.48, 0.48, 0.46), (0.64, 0.62, 0.56))
    lacquer_m = make_lacquer_mat("M_BrVermilion", (0.76, 0.14, 0.15))
    copper_m = make_copper_mat("M_BrRoofTeal", (0.18, 0.50, 0.46))
    gold_m = make_gold_mat("M_BrGold")
    lantern_m = make_glow_mat("M_BrLantern", (1.0, 0.80, 0.32), (1.0, 0.86, 0.42), strength=0.56)

    bm = bmesh.new()
    for sx in (-1.48, 1.48):
        add_box(bm, (sx, 0.0, 0.24), (0.76, 0.88, 0.48), mat_idx=0, bevel_w=0.04)
        add_cyl(bm, (sx, 0.0, 1.78), 0.20, 0.17, 2.66, segs=12, mat_idx=1)
        add_torus(bm, (sx, 0.0, 0.52), 0.23, 0.04, maj_segs=16, min_segs=6, mat_idx=3)
        add_torus(bm, (sx, 0.0, 2.98), 0.21, 0.04, maj_segs=16, min_segs=6, mat_idx=3)
        # Hanging saffron shrine lanterns flanking the bridge lane
        lx = sx * 1.28
        add_cyl(bm, (lx, 0.0, 2.86), 0.025, 0.025, 0.42, segs=6, mat_idx=3)
        add_sphere(bm, (lx, 0.0, 2.48), 0.22, u_segs=12, v_segs=8, scale=(0.88, 0.88, 1.25), mat_idx=4)
    add_box(bm, (0.0, 0.0, 2.96), (3.88, 0.34, 0.24), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 3.16), (0.68, 0.38, 0.48), mat_idx=3, bevel_w=0.015)
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, side * 0.46, 3.44), (4.48, 1.18, 0.16), rot=(side * -0.48, 0.0, 0.0), mat_idx=2, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 3.76), (4.54, 0.24, 0.20), mat_idx=3, bevel_w=0.02)
    for sx in (-2.16, 2.16):
        add_cyl(bm, (sx, 0.0, 3.92), 0.12, 0.02, 0.32, segs=6, rot=(0.0, -0.30 if sx < 0 else 0.30, 0.0), mat_idx=3, smooth=False)

    bmesh_to_obj(bm, "GhibliSpiritBridgeShrine_AO", [stone_m, lacquer_m, copper_m, gold_m, lantern_m], uv_scale=0.45)
    export_scene_glb("ghibli_spirit_bridge_shrine.glb")


# ==============================================================================
# 4. ghibli_spirit_express_train.glb — Spirited Away Sea-Railway Steam Coach
#    Exact bounds: X[-1.29..1.29], Y[-3.67..3.64], Z[0.01..4.60]
# ==============================================================================
def build_ghibli_spirit_express_train():
    clear_scene()
    crimson_m = make_lacquer_mat("M_TrainCrimson", (0.72, 0.13, 0.14))
    cream_m = make_plaster_mat("M_TrainCream", (0.94, 0.89, 0.78))
    iron_m = make_iron_mat("M_TrainIron", (0.20, 0.22, 0.25))
    roof_m = make_copper_mat("M_TrainRoofTeal", (0.16, 0.42, 0.42))
    gold_m = make_gold_mat("M_TrainBrass")
    glow_m = make_glow_mat("M_TrainWindowGlow", (1.0, 0.82, 0.36), (1.0, 0.88, 0.48), strength=0.60)

    bm = bmesh.new()
    # Heavy cast-iron chassis frame (z=0.42..0.82) + 4 pairs of brass-rimmed locomotive wheels (z=0.02..0.72)!
    add_box(bm, (0.0, 0.0, 0.64), (2.28, 6.86, 0.42), mat_idx=2, bevel_w=0.03)
    for wy in (-2.45, -1.05, 1.05, 2.45):
        add_cyl(bm, (0.0, wy, 0.38), 0.08, 0.08, 2.38, segs=8, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
        for sx in (-1.14, 1.14):
            add_cyl(bm, (sx, wy, 0.38), 0.36, 0.36, 0.16, segs=16, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
            add_torus(bm, (sx, wy, 0.38), 0.34, 0.042, maj_segs=18, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=4)
    # Iconic crimson lower coach body + warm cream upper window band + brass beltline trim!
    add_box(bm, (0.0, 0.0, 1.46), (2.46, 6.72, 1.24), mat_idx=0, bevel_w=0.06)
    add_box(bm, (0.0, 0.0, 2.54), (2.42, 6.64, 0.96), mat_idx=1, bevel_w=0.05)
    add_box(bm, (0.0, 0.0, 2.04), (2.54, 6.78, 0.12), mat_idx=4, bevel_w=0.015)
    # 4 warm glowing arched passenger windows per flank (X=+-1.23) + front/rear conductor windows!
    for wy in (-2.25, -0.75, 0.75, 2.25):
        for sx in (-1.22, 1.22):
            add_box(bm, (sx, wy, 2.52), (0.08, 0.96, 0.68), mat_idx=5, bevel_w=0.01)
            add_box(bm, (sx * 1.02, wy, 2.52), (0.04, 0.06, 0.70), mat_idx=4, bevel_w=0.004)
    for ey in (-3.34, 3.34):
        add_box(bm, (0.0, ey, 2.52), (1.38, 0.08, 0.64), mat_idx=5, bevel_w=0.01)
    # Pass 2: Sleek Low-Arched Spirited Away Clerestory Roof (replaces bulky circular drum!) + tall brass steam stack!
    add_box(bm, (0.0, 0.0, 3.10), (2.60, 7.06, 0.24), mat_idx=3, bevel_w=0.06)
    add_box(bm, (0.0, 0.0, 3.30), (2.22, 6.72, 0.22), mat_idx=3, bevel_w=0.06)
    add_box(bm, (0.0, 0.0, 3.48), (1.36, 5.86, 0.24), mat_idx=3, bevel_w=0.04)
    add_box(bm, (0.0, 0.0, 3.00), (2.66, 7.12, 0.08), mat_idx=4, bevel_w=0.015)
    # Front cowcatcher grille (-Y) & glowing brass Spirit Headlamp
    add_cyl(bm, (0.0, -3.48, 0.56), 0.95, 0.28, 0.52, segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4, smooth=False)
    add_cyl(bm, (0.0, -3.44, 1.56), 0.34, 0.28, 0.34, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    add_sphere(bm, (0.0, -3.60, 1.56), 0.26, u_segs=12, v_segs=8, mat_idx=5)
    # Tall brass-crowned steam locomotive funnel & gleaming brass steam dome rising cleanly above sleek roof!
    add_cyl(bm, (0.0, -2.45, 4.02), 0.22, 0.30, 1.12, segs=14, mat_idx=2)
    add_torus(bm, (0.0, -2.45, 4.54), 0.30, 0.062, maj_segs=18, min_segs=8, mat_idx=4)
    add_sphere(bm, (0.0, -1.05, 3.74), 0.36, u_segs=12, v_segs=8, scale=(1.0, 1.0, 0.92), mat_idx=4)
    add_cyl(bm, (0.0, 1.45, 3.74), 0.16, 0.22, 0.42, segs=12, mat_idx=4)

    bmesh_to_obj(bm, "GhibliSpiritExpressTrain_AO", [crimson_m, cream_m, iron_m, roof_m, gold_m, glow_m], uv_scale=0.36)
    export_scene_glb("ghibli_spirit_express_train.glb")


# ==============================================================================
# 5. ghibli_adriatic_seaplane.glb — Porco Rosso Crimson Adriatic Savoia Seaplane
#    Preserves EXACT child nodes: SeaplaneBody @(0,0,0) & SeaplanePropeller @(0.0, -1.56, 2.74)!
#    Exact bounds: X[-3.48..3.48], Y[-2.56..3.32], Z[0.04..3.58]
# ==============================================================================
def build_ghibli_adriatic_seaplane():
    clear_scene()
    crimson_m = make_lacquer_mat("M_SavoiaCrimson", (0.80, 0.14, 0.14))
    cream_m = make_plaster_mat("M_SavoiaCream", (0.95, 0.91, 0.80))
    emerald_m = make_copper_mat("M_SavoiaEmerald", (0.14, 0.56, 0.34))
    wood_m = make_wood_mat("M_SavoiaPropWood", (0.44, 0.26, 0.13), (0.60, 0.38, 0.20))
    gold_m = make_gold_mat("M_SavoiaBrass")
    glass_m = make_glass_mat("M_SavoiaWindscreen", (0.64, 0.90, 0.98))
    mats = [crimson_m, cream_m, emerald_m, wood_m, gold_m, glass_m]

    # 1) SeaplaneBody @(0, 0, 0)
    bm = bmesh.new()
    # Boat-hulled crimson flying-boat fuselage (-Y nose = -2.52 -> +Y tail = +3.24)
    add_sphere(bm, (0.0, 0.15, 0.72), 0.78, u_segs=18, v_segs=12, scale=(0.86, 3.45, 0.84), mat_idx=0)
    add_box(bm, (0.0, -0.65, 0.26), (1.06, 2.55, 0.38), mat_idx=1, bevel_w=0.06)
    # Open pilot cockpit collar + warm glass windscreen
    add_torus(bm, (0.0, -0.35, 1.32), 0.44, 0.085, maj_segs=20, min_segs=8, mat_idx=3)
    add_box(bm, (0.0, -0.82, 1.54), (0.62, 0.10, 0.36), rot=(-0.48, 0.0, 0.0), mat_idx=5, bevel_w=0.015)
    # Sweeping crimson parasol upper wing (X=-3.46..3.46, Z=2.24) with cream/emerald Adriatic wingtip stripes!
    add_box(bm, (0.0, -0.25, 2.22), (6.92, 1.38, 0.16), mat_idx=0, bevel_w=0.05)
    for sx in (-2.75, 2.75):
        add_box(bm, (sx, -0.25, 2.24), (0.52, 1.42, 0.18), mat_idx=1, bevel_w=0.02)
        add_box(bm, (sx * 1.15, -0.25, 2.24), (0.36, 1.42, 0.18), mat_idx=2, bevel_w=0.02)
    # Brass V-struts linking hull to parasol wing & twin outrigger water pontoons!
    for sx in (-1.0, 1.0):
        add_cyl(bm, (sx * 0.62, -0.45, 1.68), 0.045, 0.045, 1.28, segs=8, rot=(0.0, sx * -0.28, 0.0), mat_idx=4)
        add_cyl(bm, (sx * 0.62, 0.05, 1.68), 0.045, 0.045, 1.28, segs=8, rot=(0.0, sx * -0.28, 0.0), mat_idx=4)
        # Under-wing stabilizer pontoons (X=+-2.18, Z=0.06..0.52)
        add_sphere(bm, (sx * 2.18, -0.32, 0.30), 0.28, u_segs=12, v_segs=8, scale=(0.82, 2.95, 0.80), mat_idx=0)
        add_box(bm, (sx * 2.18, -0.32, 0.18), (0.36, 1.22, 0.12), mat_idx=1, bevel_w=0.02)
        add_cyl(bm, (sx * 2.18, -0.52, 1.30), 0.042, 0.042, 1.88, segs=8, mat_idx=4)
        add_cyl(bm, (sx * 2.18, -0.08, 1.30), 0.042, 0.042, 1.88, segs=8, mat_idx=4)
    # Elevated Savoia engine nacelle perched above wing (Y=-1.45..+0.42, Z=2.74) feeding SeaplanePropeller!
    add_sphere(bm, (0.0, -0.55, 2.74), 0.36, u_segs=14, v_segs=10, scale=(0.86, 2.65, 0.86), mat_idx=0)
    add_cyl(bm, (0.0, -1.42, 2.74), 0.26, 0.22, 0.24, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    add_cyl(bm, (-0.36, -0.35, 2.48), 0.045, 0.045, 0.56, segs=8, rot=(0.0, 0.45, 0.0), mat_idx=4)
    add_cyl(bm, (0.36, -0.35, 2.48), 0.045, 0.045, 0.56, segs=8, rot=(0.0, -0.45, 0.0), mat_idx=4)
    # Tailplane stabilizer & Italian-tri-color Savoia vertical tailfin (+Y = +2.85)
    add_box(bm, (0.0, 2.86, 1.24), (2.36, 0.68, 0.12), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 2.76, 1.98), (0.14, 0.96, 1.44), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 3.06, 1.98), (0.16, 0.26, 1.34), mat_idx=1, bevel_w=0.015)
    add_box(bm, (0.0, 3.24, 1.98), (0.16, 0.22, 1.28), mat_idx=2, bevel_w=0.015)
    bmesh_to_obj(bm, "SeaplaneBody", mats, uv_scale=0.45)

    # 2) Named spinning child `SeaplanePropeller` at EXACT pivot (0.0, -1.56, 2.74) -> Godot (0, 2.74, +1.56)!
    bm_p = bmesh.new()
    add_sphere(bm_p, (0.0, -0.06, 0.0), 0.16, u_segs=12, v_segs=8, scale=(1.0, 1.35, 1.0), mat_idx=4)
    add_box(bm_p, (0.0, 0.0, 0.0), (0.18, 0.05, 1.62), mat_idx=3, bevel_w=0.02)
    add_box(bm_p, (0.0, 0.0, 0.0), (1.62, 0.05, 0.18), mat_idx=3, bevel_w=0.02)
    bmesh_to_obj(bm_p, "SeaplanePropeller", mats, uv_scale=0.80, location=(0.0, -1.56, 2.74))

    export_scene_glb("ghibli_adriatic_seaplane.glb")


# ==============================================================================
# 6. ghibli_tidal_treasure_chest.glb — Sea-Pearl & Coral Tidal Treasure Coffer
#    Exact bounds: X[-1.14..1.14], Y[-1.14..1.14], Z[-0.06..2.04]
# ==============================================================================
def build_ghibli_tidal_treasure_chest():
    clear_scene()
    stone_m = make_stone_mat("M_TidalStone", (0.42, 0.48, 0.48), (0.58, 0.64, 0.60))
    wood_m = make_wood_mat("M_TidalTeak", (0.34, 0.20, 0.11), (0.48, 0.30, 0.17))
    gold_m = make_gold_mat("M_TidalGold")
    pearl_m = make_glow_mat("M_TidalAquaPearl", (0.12, 0.84, 0.96), (0.28, 0.96, 1.0), strength=0.64)
    coral_m = make_lacquer_mat("M_TidalCoral", (0.90, 0.36, 0.32))

    bm = bmesh.new()
    # Sea-stone tidal pedestal plinth (-0.06..0.38) w/ coral tufts
    add_cyl(bm, (0.0, 0.0, 0.16), 1.12, 0.98, 0.44, segs=10, mat_idx=0, smooth=False)
    for cx, cy in [(-0.88, -0.35), (0.86, 0.42), (-0.42, 0.85)]:
        add_sphere(bm, (cx, cy, 0.38), 0.18, u_segs=8, v_segs=6, scale=(1.0, 1.0, 1.35), mat_idx=4)
    # Teak-and-Gold Royal Treasure Chest (z=0.38..1.48) with vaulted lid & brass banding
    add_box(bm, (0.0, 0.0, 0.78), (1.58, 1.06, 0.78), mat_idx=1, bevel_w=0.04)
    add_cyl(bm, (0.0, 0.0, 1.18), 0.54, 0.54, 1.56, segs=14, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=1)
    for bx in (-0.64, 0.0, 0.64):
        add_box(bm, (bx, 0.0, 0.78), (0.14, 1.12, 0.82), mat_idx=2, bevel_w=0.015)
        add_cyl(bm, (bx, 0.0, 1.18), 0.57, 0.57, 0.14, segs=14, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    # Glowing Aquamarine Sea-Pearl Clasp & Floating Tidal Star Crystal (z=1.68..2.04)!
    add_box(bm, (0.0, -0.56, 1.08), (0.34, 0.12, 0.38), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (0.0, -0.62, 1.08), 0.14, u_segs=12, v_segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 1.82), 0.34, 0.036, maj_segs=22, min_segs=6, rot=(0.35, 0.0, 0.0), mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 1.92), 0.16, 0.02, 0.24, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 1.72), 0.02, 0.16, 0.24, segs=6, mat_idx=3, smooth=False)

    bmesh_to_obj(bm, "GhibliTidalTreasureChest_AO", [stone_m, wood_m, gold_m, pearl_m, coral_m], uv_scale=0.65)
    export_scene_glb("ghibli_tidal_treasure_chest.glb")


# ==============================================================================
# 7. ghibli_coastal_boathouse.glb — Ponyo / Adriatic Timber Coastal Boathouse
#    Exact bounds: X[-4.35..2.90], Y[-6.30..2.57], Z[-2.73..5.31]
# ==============================================================================
def build_ghibli_coastal_boathouse():
    clear_scene()
    wood_m = make_wood_mat("M_BhTimber", (0.38, 0.25, 0.14), (0.52, 0.36, 0.20))
    plaster_m = make_plaster_mat("M_BhStucco", (0.93, 0.89, 0.79))
    roof_m = make_shingle_mat("M_BhTerracotta", (0.64, 0.28, 0.18), (0.78, 0.38, 0.22))
    copper_m = make_copper_mat("M_BhTrimTeal", (0.18, 0.50, 0.48))
    gold_m = make_gold_mat("M_BhBrass")
    lantern_m = make_glow_mat("M_BhLanternGlow", (1.0, 0.82, 0.36), (1.0, 0.88, 0.46), strength=0.54)
    red_m = make_lacquer_mat("M_BhLifeRingRed", (0.82, 0.18, 0.18))

    bm = bmesh.new()
    # Deep coastal pilings descending to Z=-2.70m + wide timber boathouse deck & seaward slip pier (Y=-6.15..+2.50)
    add_box(bm, (-0.35, -1.80, -0.06), (5.85, 8.40, 0.26), mat_idx=0, bevel_w=0.025)
    for sx in (-3.05, -0.35, 2.35):
        for sy in (-5.75, -3.05, -0.35, 2.20):
            add_cyl(bm, (sx, sy, -1.42), 0.20, 0.18, 2.62, segs=10, mat_idx=0)
    # Cozy Adriatic stucco boathouse cottage sitting on rear deck (Y=-1.60..+2.38, Z=0.06..3.15)
    add_box(bm, (-0.35, 0.40, 1.58), (4.86, 3.86, 3.04), mat_idx=1, bevel_w=0.04)
    for sx in (-2.74, 2.04):
        for sy in (-1.50, 2.30):
            add_box(bm, (sx, sy, 1.58), (0.22, 0.22, 3.08), mat_idx=0, bevel_w=0.015)
    # Pitched terracotta roof (z=3.08..5.26) + EXACT flush triangular gables along X!
    for side in (-1.0, 1.0):
        add_box(bm, (-0.35, 0.40 + side * 1.14, 4.14), (5.42, 2.84, 0.18), rot=(side * -0.74, 0.0, 0.0), mat_idx=2, bevel_w=0.02)
    add_box(bm, (-0.35, 0.40, 5.18), (5.48, 0.24, 0.20), mat_idx=4, bevel_w=0.02)
    for sx in (-2.74, 2.04):
        add_gable_triangle_x(bm, sx, 0.40, 3.08, 1.94, 2.08, thick_x=0.20, mat_idx=1)
    # Wide arched wooden boathouse doorway (-Y), glowing loft porthole, hanging pier lantern & red life-ring!
    add_box(bm, (-0.35, -1.54, 1.32), (2.28, 0.16, 2.32), mat_idx=3, bevel_w=0.02)
    add_cyl(bm, (-0.35, -1.56, 3.88), 0.44, 0.44, 0.14, segs=16, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
    add_torus(bm, (-0.35, -1.58, 3.88), 0.44, 0.055, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    add_torus(bm, (1.42, -1.58, 1.68), 0.34, 0.095, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    # Seaward pier mooring bollards & tall timber boat-slip lantern at (-2.75, -5.55)
    for sx in (-2.75, 2.05):
        add_cyl(bm, (sx, -5.55, 0.58), 0.16, 0.14, 1.05, segs=10, mat_idx=0)
        add_cyl(bm, (sx, -5.55, 1.12), 0.18, 0.12, 0.08, segs=10, mat_idx=4)
    add_cyl(bm, (-2.75, -5.55, 1.85), 0.10, 0.08, 2.85, segs=10, mat_idx=0)
    add_sphere(bm, (-2.75, -5.55, 3.32), 0.24, u_segs=10, v_segs=8, mat_idx=5)

    bmesh_to_obj(bm, "GhibliCoastalBoathouse_AO", [wood_m, plaster_m, roof_m, copper_m, gold_m, lantern_m, red_m], uv_scale=0.34)
    export_scene_glb("ghibli_coastal_boathouse.glb")


# ==============================================================================
# 8. ghibli_whisper_antique_shop.glb — Whisper of the Heart (Chikyu-ya) Antique Shop
#    Preserves EXACT child nodes: WhisperAntiqueShopBody @(0,0,0) & AntiqueClockHand @(0.0, -1.90, 4.18)!
#    Exact bounds: X[-3.17..2.82], Y[-3.42..2.22], Z[0.0..6.58]
# ==============================================================================
def build_ghibli_whisper_antique_shop():
    clear_scene()
    stone_m = make_stone_mat("M_AntStone", (0.50, 0.49, 0.46), (0.65, 0.63, 0.58))
    plaster_m = make_plaster_mat("M_AntOchreCream", (0.92, 0.85, 0.72))
    wood_m = make_wood_mat("M_AntWalnut", (0.34, 0.21, 0.12), (0.48, 0.30, 0.18))
    roof_m = make_shingle_mat("M_AntSlateTile", (0.36, 0.42, 0.48), (0.48, 0.54, 0.60))
    sage_m = make_copper_mat("M_AntSageTrim", (0.24, 0.48, 0.38))
    gold_m = make_gold_mat("M_AntBaronGold")
    glow_m = make_glow_mat("M_AntWarmWindow", (1.0, 0.84, 0.44), (1.0, 0.88, 0.52), strength=0.52)
    mats = [stone_m, plaster_m, wood_m, roof_m, sage_m, gold_m, glow_m]

    # 1) WhisperAntiqueShopBody @(0, 0, 0)
    bm = bmesh.new()
    # Grounded hillside stone shop plinth (z=0.0..0.78) + cozy entry steps (-Y)
    add_box(bm, (-0.15, -0.25, 0.38), (5.58, 4.24, 0.76), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -2.56, 0.24), (2.15, 0.68, 0.48), mat_idx=0, bevel_w=0.03)
    # Pass 2: 2-Story Stepped Chikyu-ya Stucco Shopfront: Ground floor Y[-2.06..1.56], Upper floor stepped back to Y[-1.70..1.56]
    # so the Gilded Baron Clockface (-1.82) & rotating AntiqueClockHand (-1.90) shine 100% proudly unobstructed on the front facade!
    add_box(bm, (-0.15, -0.25, 1.88), (5.26, 3.62, 2.24), mat_idx=1, bevel_w=0.04)
    add_box(bm, (-0.15, -0.06, 3.72), (5.22, 3.24, 1.48), mat_idx=1, bevel_w=0.04)
    add_box(bm, (-0.15, -1.94, 3.04), (5.44, 0.56, 0.16), mat_idx=2, bevel_w=0.02)
    for sx in (-2.75, 2.45):
        add_box(bm, (sx, -2.04, 1.88), (0.24, 0.24, 2.28), mat_idx=2, bevel_w=0.015)
        add_box(bm, (sx, -1.68, 3.72), (0.24, 0.24, 1.52), mat_idx=2, bevel_w=0.015)
        add_box(bm, (sx, 1.54, 2.58), (0.24, 0.24, 3.68), mat_idx=2, bevel_w=0.015)
    # First-floor shop bay window + sage shutters + arched wooden shop door + copper porch canopy (-Y)
    add_box(bm, (-1.35, -2.08, 1.84), (1.68, 0.24, 1.28), mat_idx=6, bevel_w=0.015)
    add_box(bm, (-1.35, -2.22, 1.84), (0.07, 0.05, 1.30), mat_idx=2, bevel_w=0.005)
    add_box(bm, (-1.35, -2.22, 1.84), (1.70, 0.05, 0.07), mat_idx=2, bevel_w=0.005)
    for shx in (-2.34, -0.36):
        add_box(bm, (shx, -2.10, 1.84), (0.34, 0.12, 1.28), mat_idx=4, bevel_w=0.01)
    add_box(bm, (1.05, -2.08, 1.72), (1.18, 0.16, 1.94), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (0.68, -2.18, 1.68), 0.07, u_segs=8, v_segs=6, mat_idx=5)
    add_box(bm, (1.05, -2.38, 2.82), (1.58, 0.72, 0.12), rot=(0.32, 0.0, 0.0), mat_idx=4, bevel_w=0.015)
    # Second-floor flanking attic windows with sage shutters beside the grand Baron Clock!
    for uwx in (-1.75, 1.65):
        add_box(bm, (uwx, -1.70, 3.82), (0.76, 0.14, 0.84), mat_idx=6, bevel_w=0.012)
        add_box(bm, (uwx, -1.78, 3.82), (0.06, 0.04, 0.86), mat_idx=2, bevel_w=0.004)
        add_box(bm, (uwx, -1.78, 3.82), (0.78, 0.04, 0.06), mat_idx=2, bevel_w=0.004)
        add_box(bm, (uwx - 0.48, -1.72, 3.82), (0.20, 0.10, 0.84), mat_idx=4, bevel_w=0.008)
        add_box(bm, (uwx + 0.48, -1.72, 3.82), (0.20, 0.10, 0.84), mat_idx=4, bevel_w=0.008)
    # Steep Chikyu-ya slate gable roof (z=4.38..6.48) + EXACT flush triangular end gables + tall chimney!
    for side in (-1.0, 1.0):
        add_box(bm, (-0.15, -0.06 + side * 1.04, 5.40), (5.84, 2.58, 0.18), rot=(side * -0.78, 0.0, 0.0), mat_idx=3, bevel_w=0.02)
    add_box(bm, (-0.15, -0.06, 6.38), (5.90, 0.24, 0.20), mat_idx=5, bevel_w=0.02)
    for sx in (-2.74, 2.44):
        add_gable_triangle_x(bm, sx, -0.06, 4.38, 1.64, 1.98, thick_x=0.22, mat_idx=1)
    add_box(bm, (-1.92, 0.72, 5.45), (0.82, 0.82, 2.22), mat_idx=0, bevel_w=0.03)
    # Prominent Gilded Baron Clockwork Dial projecting cleanly at Y=-1.80 directly behind AntiqueClockHand @(0.0, -1.90, 4.18)!
    add_box(bm, (0.0, -1.52, 4.22), (1.72, 0.56, 1.62), mat_idx=1, bevel_w=0.03)
    add_cyl(bm, (0.0, -1.80, 4.18), 0.72, 0.72, 0.12, segs=24, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    add_torus(bm, (0.0, -1.84, 4.18), 0.72, 0.075, maj_segs=26, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=5)
    for ds in (-1.0, 1.0):
        add_box(bm, (ds * 0.56, -1.52, 5.18), (1.28, 1.02, 0.14), rot=(0.0, ds * 0.58, 0.0), mat_idx=3, bevel_w=0.015)
    bmesh_to_obj(bm, "WhisperAntiqueShopBody", mats, uv_scale=0.35)

    # 2) Named rotating child `AntiqueClockHand` at EXACT pivot (0.0, -1.90, 4.18) -> Godot (0, 4.18, +1.90)!
    bm_h = bmesh.new()
    add_sphere(bm_h, (0.0, -0.02, 0.0), 0.09, u_segs=10, v_segs=8, mat_idx=5)
    add_box(bm_h, (0.0, -0.04, 0.24), (0.08, 0.05, 0.48), mat_idx=2, bevel_w=0.008)
    add_box(bm_h, (0.16, -0.04, 0.0), (0.34, 0.05, 0.08), mat_idx=5, bevel_w=0.008)
    bmesh_to_obj(bm_h, "AntiqueClockHand", mats, uv_scale=0.80, location=(0.0, -1.90, 4.18))

    export_scene_glb("ghibli_whisper_antique_shop.glb")


def main():
    build_ghibli_herb_greenhouse()
    build_ghibli_clockwork_train_station()
    build_ghibli_spirit_bridge_shrine()
    build_ghibli_spirit_express_train()
    build_ghibli_adriatic_seaplane()
    build_ghibli_tidal_treasure_chest()
    build_ghibli_coastal_boathouse()
    build_ghibli_whisper_antique_shop()
    print("[R104_SPIRIT_EXPRESS] ALL 8 STUDIO GHIBLI SPIRIT EXPRESS & ADRIATIC GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
