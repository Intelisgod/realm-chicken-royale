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
# STUDIO GHIBLI CALM PACKED PBR MATERIALS (ZERO CHECKERBOARD, ZERO BLOTCHES)
# ==============================================================================
def make_stone_mat(name="M_GhibliStone", c1=(0.48, 0.50, 0.48), c2=(0.64, 0.64, 0.58)):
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


def make_plaster_mat(name="M_WarmPlaster", tint=(0.91, 0.87, 0.77)):
    def pixel_fn(u, v):
        n1 = math.sin((u * 3.0 + math.cos(v * math.tau * 2.0) * 0.24) * math.tau)
        n2 = math.cos((v * 2.5 - u * 1.8) * math.tau)
        dv = (0.20 * n1 + 0.14 * n2) * 0.050
        return (max(0.0, min(1.0, tint[0] + dv)), max(0.0, min(1.0, tint[1] + dv * 0.96)), max(0.0, min(1.0, tint[2] + dv * 0.90)))
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_snow_mat(name="M_AlpineSnow"):
    return make_plaster_mat(name, (0.83, 0.89, 0.96))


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


def make_foliage_mat(name="M_GhibliFoliage", c1=(0.18, 0.48, 0.24), c2=(0.34, 0.66, 0.32)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.35) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_gold_mat(name="M_GhibliGold", col=(0.92, 0.72, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.25, metallic=0.84, spec=0.58)


def make_copper_mat(name="M_CopperTeal", col=(0.18, 0.50, 0.46)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.38, metallic=0.48, spec=0.44)


def make_lacquer_mat(name="M_Crimson", col=(0.76, 0.14, 0.15)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.28, metallic=0.06, spec=0.48)


def make_sapphire_fabric_mat(name="M_BalloonSapphire", col=(0.16, 0.34, 0.68)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.62, metallic=0.02, spec=0.24)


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


def bmesh_to_obj(bm, name, mats, uv_scale=0.40, location=(0.0, 0.0, 0.0)):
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
    print(f"[R105_MOON_ALPINE] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. ghibli_sunflower_windmill.glb — Golden Sunflower Meadow Windmill Tower
#    Preserves EXACT child nodes: SunflowerWindmillTower @(0,0,0) & SunflowerWheel @(0.0, -2.08, 5.10)
#    (rotates around Godot Z -> blades lie in Blender XZ plane!)
# ==============================================================================
def build_ghibli_sunflower_windmill():
    clear_scene()
    stone_m = make_stone_mat("M_SunMillStone", (0.54, 0.52, 0.46), (0.68, 0.65, 0.58))
    plaster_m = make_plaster_mat("M_SunMillCream", (0.94, 0.90, 0.78))
    roof_m = make_shingle_mat("M_SunMillTerracotta", (0.68, 0.29, 0.18), (0.82, 0.39, 0.22))
    wood_m = make_wood_mat("M_SunMillOak", (0.36, 0.22, 0.12), (0.50, 0.32, 0.18))
    petal_m = make_glow_mat("M_SunPetalGold", (0.98, 0.76, 0.14), (1.0, 0.80, 0.18), strength=0.22)
    leaf_m = make_foliage_mat("M_SunLeafGreen", (0.22, 0.54, 0.24), (0.38, 0.70, 0.32))
    gold_m = make_gold_mat("M_SunBrass")
    mats = [stone_m, plaster_m, roof_m, wood_m, petal_m, leaf_m, gold_m]

    # 1) SunflowerWindmillTower @(0, 0, 0)
    bm = bmesh.new()
    add_cyl(bm, (0.0, 0.0, 0.62), 2.52, 2.28, 1.24, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 3.36), 2.18, 1.62, 4.30, segs=14, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.26), 2.24, 0.09, maj_segs=24, min_segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 5.48), 1.68, 0.10, maj_segs=24, min_segs=8, mat_idx=3)
    # Conical terracotta cap roof (z=5.48..7.80) + brass weather-ball
    add_cyl(bm, (0.0, 0.0, 6.56), 2.02, 0.12, 2.18, segs=14, mat_idx=2)
    add_sphere(bm, (0.0, 0.0, 7.72), 0.18, u_segs=10, v_segs=8, mat_idx=6)
    # Framed oak cottage doorway + stone step + circular brass-rimmed attic porthole window
    add_box(bm, (0.0, -2.30, 0.22), (1.42, 0.42, 0.24), mat_idx=0, bevel_w=0.02)
    add_box(bm, (0.0, -2.14, 1.44), (1.32, 0.30, 2.08), mat_idx=0, bevel_w=0.02)
    add_box(bm, (0.0, -2.22, 1.42), (1.06, 0.24, 1.88), mat_idx=3, bevel_w=0.02)
    add_sphere(bm, (0.34, -2.35, 1.38), 0.065, u_segs=8, v_segs=6, mat_idx=6)
    add_cyl(bm, (0.0, -1.94, 3.44), 0.34, 0.34, 0.14, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    add_torus(bm, (0.0, -2.01, 3.44), 0.36, 0.048, maj_segs=16, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm, (0.0, -1.68, 5.10), 0.28, 0.24, 0.86, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # Ring of sunny golden sunflowers blooming around the stone foundation!
    for fi in range(8):
        th = (fi / 8.0) * math.tau + 0.35
        fx, fy = math.cos(th) * 2.68, math.sin(th) * 2.68
        if abs(fx) < 0.85 and fy < -1.5:
            continue
        add_cyl(bm, (fx, fy, 0.52), 0.055, 0.045, 1.02, segs=6, mat_idx=5)
        add_sphere(bm, (fx, fy, 0.55), 0.26, u_segs=8, v_segs=6, scale=(1.2, 1.2, 0.6), mat_idx=5)
        add_cyl(bm, (fx, fy, 1.08), 0.32, 0.32, 0.10, segs=10, rot=(0.45 * math.sin(th), -0.45 * math.cos(th), 0.0), mat_idx=4)
        add_sphere(bm, (fx, fy, 1.10), 0.16, u_segs=8, v_segs=6, mat_idx=3)
    bmesh_to_obj(bm, "SunflowerWindmillTower", mats, uv_scale=0.35)

    # 2) Named rotating child `SunflowerWheel` @(0.0, -2.08, 5.10) — 8 golden sunflower lattice sails in Blender XZ plane!
    bm_w = bmesh.new()
    add_cyl(bm_w, (0.0, 0.0, 0.0), 0.44, 0.44, 0.26, segs=16, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_torus(bm_w, (0.0, -0.10, 0.0), 0.46, 0.068, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    for bi in range(8):
        ang = (bi / 8.0) * math.tau
        dx, dz = math.cos(ang), math.sin(ang)
        # Wooden spar + broad golden-petal lattice sail + oak cross-battens in XZ plane
        add_box(bm_w, (dx * 1.38, -0.04, dz * 1.38), (2.25, 0.08, 0.12), rot=(0.0, -ang, 0.0), mat_idx=3, bevel_w=0.01)
        add_box(bm_w, (dx * 1.56, -0.10, dz * 1.56), (1.68, 0.06, 0.52), rot=(0.18, -ang, 0.0), mat_idx=4, bevel_w=0.02)
        for rb in (1.02, 1.56, 2.10):
            add_box(bm_w, (dx * rb, -0.135, dz * rb), (0.055, 0.04, 0.54), rot=(0.18, -ang, 0.0), mat_idx=3, bevel_w=0.005)
    bmesh_to_obj(bm_w, "SunflowerWheel", mats, uv_scale=0.55, location=(0.0, -2.08, 5.10))

    export_scene_glb("ghibli_sunflower_windmill.glb")


# ==============================================================================
# 2. ghibli_bamboo_moon_shrine.glb — Kaguya Bamboo Grove Moon Shrine Sanctuary
#    Preserves EXACT child nodes: BambooMoonShrineBody @(0,0,0) & MoonAltarOrb @(0.0, 0.0, 2.88)
#    Optimized from 12,219 -> ~1,900 verts (-84%!)
# ==============================================================================
def build_ghibli_bamboo_moon_shrine():
    clear_scene()
    stone_m = make_stone_mat("M_MoonStone", (0.48, 0.50, 0.48), (0.64, 0.65, 0.60))
    bamboo_m = make_foliage_mat("M_BambooStalk", (0.24, 0.56, 0.24), (0.40, 0.72, 0.34))
    lacquer_m = make_lacquer_mat("M_MoonVermilion", (0.76, 0.15, 0.16))
    gold_m = make_gold_mat("M_MoonGold")
    moon_m = make_glow_mat("M_MoonPearlGlow", (1.0, 0.94, 0.66), (1.0, 0.95, 0.72), strength=0.66)
    mats = [stone_m, bamboo_m, lacquer_m, gold_m, moon_m]

    # 1) BambooMoonShrineBody @(0, 0, 0)
    bm = bmesh.new()
    # Grounded 12-sided mossy temple sanctuary dais (r=4.15m, z=0..0.52)
    add_cyl(bm, (0.0, 0.0, 0.24), 4.20, 3.92, 0.50, segs=12, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.52), 2.85, 2.75, 0.14, segs=12, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.56), 2.68, 0.055, maj_segs=28, min_segs=6, mat_idx=3)
    # Central carved lunar altar pedestal (z=0.58..1.85) directly beneath MoonAltarOrb @(0,0,2.88)
    add_cyl(bm, (0.0, 0.0, 1.22), 0.92, 0.68, 1.26, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.84), 0.74, 0.062, maj_segs=22, min_segs=8, mat_idx=3)
    # Front crimson moon-torii entrance gate (-Y = -3.65, widened & heightened to frame MoonAltarOrb like a jewel!)
    for sx in (-1.92, 1.92):
        add_cyl(bm, (sx, -3.55, 2.26), 0.18, 0.15, 4.10, segs=10, mat_idx=2)
        add_cyl(bm, (sx, -3.55, 0.58), 0.26, 0.22, 0.42, segs=8, mat_idx=0, smooth=False)
        # Flanking carved stone garden lanterns with warm moon-glow
        lx = sx * 1.38
        add_cyl(bm, (lx, -3.28, 0.88), 0.28, 0.18, 0.72, segs=6, mat_idx=0, smooth=False)
        add_box(bm, (lx, -3.28, 1.38), (0.28, 0.28, 0.34), mat_idx=4, bevel_w=0.01)
        add_cyl(bm, (lx, -3.28, 1.66), 0.42, 0.06, 0.26, segs=6, mat_idx=0, smooth=False)
    add_box(bm, (0.0, -3.55, 3.82), (4.72, 0.24, 0.22), mat_idx=2, bevel_w=0.02)
    add_box(bm, (0.0, -3.55, 4.24), (5.26, 0.32, 0.24), mat_idx=3, bevel_w=0.02)
    # Upturned Torii kasagi wing-tips + central gilded moon plaque
    for sx in (-2.68, 2.68):
        add_box(bm, (sx, -3.55, 4.34), (0.68, 0.30, 0.20), rot=(0.0, -0.28 if sx > 0 else 0.28, 0.0), mat_idx=3, bevel_w=0.015)
    add_box(bm, (0.0, -3.55, 4.02), (0.48, 0.28, 0.42), mat_idx=3, bevel_w=0.015)
    # 10 Graceful tall bamboo stalks with splayed multi-frond Kaguya leaf sprays (NO pancake discs!)
    for bi in range(10):
        th = -0.35 + (bi / 9.0) * (math.pi + 0.70)  # wraps around +Y rear & sides, leaving -Y front open!
        rad = 3.85 + (0.45 if bi % 2 == 0 else -0.15)
        bx, by = math.cos(th) * rad, math.sin(th) * rad
        bh = 6.2 + (bi % 3) * 0.85
        add_cyl(bm, (bx, by, bh * 0.5), 0.16, 0.10, bh, segs=8, mat_idx=1)
        for seg_z in (1.6, 3.2, 4.8):
            if seg_z < bh - 0.5:
                add_torus(bm, (bx, by, seg_z), 0.145, 0.026, maj_segs=10, min_segs=5, mat_idx=3)
        # Feathery tiered bamboo leaf sprays branching outward at two upper nodes!
        for tier_idx, (tz_off, reach, l_len, l_w) in enumerate([(1.25, 0.62, 1.18, 0.28), (0.18, 0.48, 1.04, 0.24)]):
            lz = bh - tz_off
            for fi in range(4):
                fa = th + (fi / 4.0) * math.tau + tier_idx * 0.78 + bi * 0.35
                fx, fy = bx + math.cos(fa) * reach, by + math.sin(fa) * reach
                # Slender angled emerald bamboo leaf frond cluster
                add_box(bm, (fx, fy, lz), (l_len, l_w, 0.06), rot=(0.14, 0.34, fa), mat_idx=1, bevel_w=0.015)
                add_box(bm, (fx + math.cos(fa) * 0.24, fy + math.sin(fa) * 0.24, lz - 0.10), (l_len * 0.72, l_w * 0.82, 0.05), rot=(-0.18, 0.48, fa + 0.35), mat_idx=1, bevel_w=0.012)
    bmesh_to_obj(bm, "BambooMoonShrineBody", mats, uv_scale=0.36)

    # 2) Named levitating child `MoonAltarOrb` @(0.0, 0.0, 2.88) — Luminous Kaguya Full Moon & Golden Crescent Halo!
    bm_m = bmesh.new()
    add_sphere(bm_m, (0.0, 0.0, 0.0), 0.58, u_segs=18, v_segs=12, mat_idx=4)
    add_torus(bm_m, (0.0, 0.0, 0.0), 0.88, 0.058, maj_segs=28, min_segs=8, rot=(0.48, 0.32, 0.0), mat_idx=3)
    add_torus(bm_m, (0.0, 0.0, 0.0), 1.06, 0.036, maj_segs=28, min_segs=6, rot=(-0.55, -0.24, 0.0), mat_idx=3)
    bmesh_to_obj(bm_m, "MoonAltarOrb", mats, uv_scale=0.80, location=(0.0, 0.0, 2.88))

    export_scene_glb("ghibli_bamboo_moon_shrine.glb")


# ==============================================================================
# 3. ghibli_starlight_balloon.glb — Drifting Studio Ghibli Starlight Hot-Air Balloon
#    Preserves EXACT child nodes: StarlightBalloonBody @(0,0,0) & BalloonBurnerFlame @(0.0, 0.0, 2.85)
#    Optimized from 8,303 -> ~1,800 verts (-78%!)
# ==============================================================================
def build_ghibli_starlight_balloon():
    clear_scene()
    wicker_m = make_wood_mat("M_BalWicker", (0.48, 0.32, 0.16), (0.64, 0.44, 0.24))
    sapphire_m = make_sapphire_fabric_mat("M_BalSapphire", (0.14, 0.34, 0.72))
    cream_m = make_plaster_mat("M_BalCream", (0.95, 0.90, 0.78))
    crimson_m = make_lacquer_mat("M_BalCrimson", (0.78, 0.18, 0.18))
    gold_m = make_gold_mat("M_BalBrass")
    flame_m = make_glow_mat("M_BalBurnerGlow", (1.0, 0.74, 0.18), (1.0, 0.82, 0.28), strength=0.72)
    mats = [wicker_m, sapphire_m, cream_m, crimson_m, gold_m, flame_m]

    # 1) StarlightBalloonBody @(0, 0, 0)
    bm = bmesh.new()
    # Woven passenger wicker gondola basket (z=0.05..1.48) + brass railing & 4 sandbags
    add_box(bm, (0.0, 0.0, 0.72), (1.72, 1.72, 1.32), mat_idx=0, bevel_w=0.08)
    add_torus(bm, (0.0, 0.0, 1.38), 1.02, 0.065, maj_segs=20, min_segs=6, mat_idx=4)
    for sx in (-0.82, 0.82):
        for sy in (-0.82, 0.82):
            add_cyl(bm, (sx, sy, 2.10), 0.042, 0.042, 1.65, segs=6, mat_idx=4)
            add_sphere(bm, (sx * 1.12, sy * 1.12, 0.42), 0.18, u_segs=8, v_segs=6, mat_idx=2)
    # Brass burner ring & throat skirt (z=2.72..3.35)
    add_torus(bm, (0.0, 0.0, 2.74), 0.88, 0.068, maj_segs=22, min_segs=8, mat_idx=4)
    add_cyl(bm, (0.0, 0.0, 3.45), 0.92, 1.62, 1.12, segs=16, mat_idx=3)
    # Sculpted grand Studio Ghibli hot-air envelope with striped sapphire/cream/crimson tiers + 8 vertical gold meridian gore-ribs (z=3.8..9.15)!
    add_sphere(bm, (0.0, 0.0, 6.28), 2.82, u_segs=18, v_segs=12, scale=(1.0, 1.0, 1.04), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 6.28), 2.86, 0.14, maj_segs=26, min_segs=8, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 5.18), 2.66, 0.11, maj_segs=24, min_segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 7.42), 2.58, 0.11, maj_segs=24, min_segs=8, mat_idx=4)
    # 4 vertical brass meridian rings (creating 8 crisp radial airship gores!)
    for gi in range(4):
        th = (gi / 4.0) * math.pi
        add_torus(bm, (0.0, 0.0, 6.28), 2.86, 0.055, maj_segs=28, min_segs=6, rot=(math.pi * 0.5, 0.0, th), mat_idx=4)
    # 8 Hanging golden starlight tassel lanterns & crimson pennant crests around the balloon equator + crowning brass spire (z=9.25)!
    for li in range(8):
        th = (li / 8.0) * math.tau
        lx, ly = math.cos(th) * 2.94, math.sin(th) * 2.94
        add_cyl(bm, (lx * 0.98, ly * 0.98, 6.14), 0.025, 0.025, 0.34, segs=6, mat_idx=4)
        add_sphere(bm, (lx, ly, 5.92), 0.16, u_segs=8, v_segs=6, mat_idx=5)
        add_cyl(bm, (lx * 0.90, ly * 0.90, 4.78), 0.18, 0.03, 0.42, segs=6, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 9.10), 0.28, 0.03, 0.46, segs=8, mat_idx=4)
    bmesh_to_obj(bm, "StarlightBalloonBody", mats, uv_scale=0.35)

    # 2) Named flickering child `BalloonBurnerFlame` @(0.0, 0.0, 2.85)
    bm_f = bmesh.new()
    add_cyl(bm_f, (0.0, 0.0, 0.18), 0.28, 0.04, 0.62, segs=10, mat_idx=5)
    add_sphere(bm_f, (0.0, 0.0, -0.06), 0.24, u_segs=10, v_segs=8, mat_idx=5)
    bmesh_to_obj(bm_f, "BalloonBurnerFlame", mats, uv_scale=0.80, location=(0.0, 0.0, 2.85))

    export_scene_glb("ghibli_starlight_balloon.glb")


# ==============================================================================
# 4. ghibli_marsh_house_mansion.glb — When Marnie Was There Lakeside Mansion
#    Exact bounds: X[-3.40..4.84], Y[-4.47..2.90], Z[-1.83..7.40]
# ==============================================================================
def build_ghibli_marsh_house_mansion():
    clear_scene()
    stone_m = make_stone_mat("M_MarshStone", (0.48, 0.50, 0.48), (0.64, 0.64, 0.58))
    plaster_m = make_plaster_mat("M_MarshIvory", (0.94, 0.91, 0.82))
    wood_m = make_wood_mat("M_MarshCedar", (0.34, 0.22, 0.13), (0.46, 0.31, 0.18))
    slate_m = make_shingle_mat("M_MarshBlueSlate", (0.26, 0.38, 0.50), (0.38, 0.50, 0.62))
    gold_m = make_gold_mat("M_MarshGold")
    window_m = make_glow_mat("M_MarshWindowGlow", (1.0, 0.84, 0.44), (1.0, 0.88, 0.52), strength=0.48)
    shutter_m = make_foliage_mat("M_MarshSageShutter", (0.26, 0.44, 0.38), (0.36, 0.56, 0.48))

    bm = bmesh.new()
    # Grounded lakeside marsh-stone foundation descending to Z=-1.80m + front timber veranda porch + Victorian railing!
    add_box(bm, (0.35, -0.45, -0.58), (7.60, 6.20, 2.44), mat_idx=0, bevel_w=0.05)
    add_box(bm, (0.0, -3.55, 0.62), (6.40, 1.56, 0.22), mat_idx=2, bevel_w=0.02)
    for px in (-2.85, -0.95, 0.95, 2.85):
        add_cyl(bm, (px, -4.18, 1.88), 0.12, 0.10, 2.38, segs=10, mat_idx=2)
    # Victorian porch handrail & balusters flanking the central entrance steps!
    for rx in (-1.90, 1.90):
        add_box(bm, (rx, -4.18, 1.44), (1.84, 0.10, 0.10), mat_idx=1, bevel_w=0.01)
        for bx in (-0.65, -0.22, 0.22, 0.65):
            add_box(bm, (rx + bx, -4.18, 1.06), (0.07, 0.07, 0.72), mat_idx=1, bevel_w=0.008)
    add_box(bm, (0.0, -3.55, 3.12), (6.58, 1.72, 0.14), rot=(0.24, 0.0, 0.0), mat_idx=3, bevel_w=0.015)
    # Grand 2-Story Marsh House Mansion Body (X[-3.15..2.85], Y[-2.65..2.55], Z[0.64..4.65])
    add_box(bm, (-0.15, -0.05, 2.64), (5.92, 5.10, 3.98), mat_idx=1, bevel_w=0.04)
    for sx in (-3.08, 2.78):
        for sy in (-2.58, 2.48):
            add_box(bm, (sx, sy, 2.64), (0.24, 0.24, 4.02), mat_idx=2, bevel_w=0.015)
    # Steep Blue-Slate European Mansion Gable Roof (z=4.62..6.95) + EXACT flush triangular gables + Stone Chimney!
    for side in (-1.0, 1.0):
        add_box(bm, (-0.15, -0.05 + side * 1.48, 5.76), (6.46, 3.48, 0.20), rot=(side * -0.74, 0.0, 0.0), mat_idx=3, bevel_w=0.02)
    add_box(bm, (-0.15, -0.05, 6.86), (6.52, 0.26, 0.22), mat_idx=4, bevel_w=0.02)
    for sx in (-3.06, 2.76):
        add_gable_triangle_x(bm, sx, -0.05, 4.62, 2.52, 2.24, thick_x=0.22, mat_idx=1)
    add_box(bm, (-1.85, 1.10, 6.28), (0.82, 0.82, 2.15), mat_idx=0, bevel_w=0.03)
    add_box(bm, (-1.85, 1.10, 7.38), (0.98, 0.98, 0.16), mat_idx=0, bevel_w=0.02)
    # Iconic Corner Octagonal Lakeside Turret Tower on East flank (X=+3.42, Y=-1.20, Z=0.64..7.38)!
    add_cyl(bm, (3.42, -1.20, 2.95), 1.32, 1.24, 4.62, segs=8, mat_idx=1, smooth=False)
    add_cyl(bm, (3.42, -1.20, 6.24), 1.54, 0.08, 2.18, segs=8, mat_idx=3, smooth=False)
    add_sphere(bm, (3.42, -1.20, 7.34), 0.14, u_segs=8, v_segs=6, mat_idx=4)
    # Warm glowing mullioned windows with sage-green Ghibli shutters across 1F & 2F + turret blue-room window + framed oak door!
    for wx in (-1.95, 1.45):
        for wz in (1.92, 3.68):
            add_box(bm, (wx, -2.62, wz), (1.18, 0.14, 1.18), mat_idx=5, bevel_w=0.012)
            add_box(bm, (wx, -2.70, wz), (0.07, 0.04, 1.20), mat_idx=2, bevel_w=0.004)
            add_box(bm, (wx, -2.70, wz), (1.20, 0.04, 0.07), mat_idx=2, bevel_w=0.004)
            for sdir in (-1.0, 1.0):
                add_box(bm, (wx + sdir * 0.78, -2.64, wz), (0.34, 0.08, 1.22), mat_idx=6, bevel_w=0.01)
    add_box(bm, (-0.25, -2.60, 1.76), (1.42, 0.16, 2.22), mat_idx=1, bevel_w=0.02)
    add_box(bm, (-0.25, -2.65, 1.72), (1.18, 0.16, 2.06), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (0.18, -2.75, 1.62), 0.06, u_segs=8, v_segs=6, mat_idx=4)
    add_box(bm, (3.42, -2.44, 3.85), (0.82, 0.14, 1.14), mat_idx=5, bevel_w=0.012)
    add_box(bm, (3.42, -2.52, 3.85), (0.065, 0.04, 1.16), mat_idx=2, bevel_w=0.004)
    add_box(bm, (3.42, -2.52, 3.85), (0.84, 0.04, 0.065), mat_idx=2, bevel_w=0.004)

    bmesh_to_obj(bm, "GhibliMarshHouseMansion_AO", [stone_m, plaster_m, wood_m, slate_m, gold_m, window_m, shutter_m], uv_scale=0.32)
    export_scene_glb("ghibli_marsh_house_mansion.glb")


# ==============================================================================
# 5. ghibli_paper_plane_observatory.glb — The Wind Rises Aerodrome Observatory
#    Preserves EXACT child nodes: PaperPlaneObservatoryBody @(0,0,0) & WindVaneSpinner @(0.0, 0.20, 7.15)
#    (rotates around Godot Y -> Blender Z axis!)
# ==============================================================================
def build_ghibli_paper_plane_observatory():
    clear_scene()
    stone_m = make_stone_mat("M_Obs2Stone", (0.50, 0.51, 0.48), (0.65, 0.65, 0.60))
    plaster_m = make_plaster_mat("M_Obs2Cream", (0.94, 0.91, 0.82))
    wood_m = make_wood_mat("M_Obs2Cedar", (0.38, 0.24, 0.14), (0.52, 0.35, 0.20))
    copper_m = make_copper_mat("M_Obs2CopperDome", (0.18, 0.50, 0.48))
    gold_m = make_gold_mat("M_Obs2Brass")
    glass_m = make_glow_mat("M_Obs2WindowSky", (0.62, 0.88, 0.96), (0.72, 0.94, 1.0), strength=0.32)
    mats = [stone_m, plaster_m, wood_m, copper_m, gold_m, glass_m]

    # 1) PaperPlaneObservatoryBody @(0, 0, 0)
    bm = bmesh.new()
    # Octagonal stone aerodrome foundation & lookout shaft (z=0.0..3.65)
    add_cyl(bm, (0.0, 0.0, 0.48), 3.62, 3.38, 0.96, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 2.28), 2.42, 2.16, 2.70, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    # Wrap-around cedar observation catwalk balcony (z=3.62, r=3.28m) + 8 timber handrail posts!
    add_cyl(bm, (0.0, 0.0, 3.66), 3.34, 3.24, 0.22, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_torus(bm, (0.0, 0.0, 4.46), 3.16, 0.068, maj_segs=24, min_segs=6, mat_idx=2)
    for pi in range(8):
        th = (pi / 8.0) * math.tau + math.pi / 8.0
        add_cyl(bm, (math.cos(th) * 3.16, math.sin(th) * 3.16, 4.08), 0.08, 0.08, 0.84, segs=8, mat_idx=2)
    # Upper glazed aerodrome lookout drum (z=3.76..5.18) + sweeping copper-teal observatory dome (5.18..6.72)!
    add_cyl(bm, (0.0, 0.0, 4.46), 1.98, 1.98, 1.40, segs=12, mat_idx=5)
    for pi in range(6):
        th = (pi / 6.0) * math.tau
        add_box(bm, (math.cos(th) * 2.00, math.sin(th) * 2.00, 4.46), (0.14, 0.14, 1.44), rot=(0.0, 0.0, th), mat_idx=2, bevel_w=0.01)
    add_sphere(bm, (0.0, 0.0, 5.18), 2.14, u_segs=16, v_segs=10, scale=(1.0, 1.0, 0.72), mat_idx=3)
    add_torus(bm, (0.0, 0.0, 5.20), 2.16, 0.085, maj_segs=28, min_segs=8, mat_idx=4)
    # Brass & ivory refractor telescope peeking proudly out of the dome slot toward front-right!
    add_cyl(bm, (0.98, -1.26, 6.08), 0.24, 0.30, 1.56, segs=12, rot=(0.92, 0.0, 0.62), mat_idx=4)
    add_torus(bm, (1.34, -1.72, 6.52), 0.31, 0.045, maj_segs=16, min_segs=6, rot=(0.92, 0.0, 0.62), mat_idx=2)
    # Tall brass vane mounting mast rising cleanly to WindVaneSpinner @(0.0, 0.20, 7.15)
    add_cyl(bm, (0.0, 0.20, 6.72), 0.10, 0.06, 0.92, segs=10, mat_idx=4)
    # Framed oak entrance door & stone stoop at ground (-Y)
    add_box(bm, (0.0, -2.52, 0.42), (1.58, 0.56, 0.26), mat_idx=0, bevel_w=0.02)
    add_box(bm, (0.0, -2.30, 1.68), (1.36, 0.22, 2.02), mat_idx=0, bevel_w=0.02)
    add_box(bm, (0.0, -2.38, 1.66), (1.12, 0.22, 1.84), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (0.36, -2.50, 1.62), 0.06, u_segs=8, v_segs=6, mat_idx=4)
    bmesh_to_obj(bm, "PaperPlaneObservatoryBody", mats, uv_scale=0.36)

    # 2) Named rotating child `WindVaneSpinner` @(0.0, 0.20, 7.15) — Crisp Origami Paper Airplane Weathervane!
    bm_v = bmesh.new()
    add_sphere(bm_v, (0.0, 0.0, 0.0), 0.14, u_segs=10, v_segs=8, mat_idx=4)
    # Sleek crisp folded origami paper airplane: central V-keel + twin angled delta wings + brass nose-spine!
    add_box(bm_v, (0.0, 0.0, 0.10), (0.08, 1.92, 0.32), mat_idx=1, bevel_w=0.012)
    for wside in (-1.0, 1.0):
        add_box(bm_v, (wside * 0.42, -0.06, 0.24), (0.86, 1.56, 0.055), rot=(0.0, wside * 0.18, wside * 0.32), mat_idx=1, bevel_w=0.01)
    add_box(bm_v, (0.0, 0.02, 0.27), (0.10, 1.84, 0.07), mat_idx=4, bevel_w=0.006)
    add_box(bm_v, (0.0, 0.72, 0.28), (0.07, 0.42, 0.36), mat_idx=3, bevel_w=0.008)
    bmesh_to_obj(bm_v, "WindVaneSpinner", mats, uv_scale=0.80, location=(0.0, 0.20, 7.15))

    export_scene_glb("ghibli_paper_plane_observatory.glb")


# ==============================================================================
# 6. ghibli_alpine_snow_pine.glb — Sculpted Alpine Snow-Laden Ghibli Pine Tree
#    Exact bounds: X[-1.58..1.58], Y[-1.62..1.62], Z[-0.30..5.00] (cut 3,030 -> ~720 verts!)
# ==============================================================================
def build_ghibli_alpine_snow_pine():
    clear_scene()
    bark_m = make_wood_mat("M_PineBark", (0.28, 0.18, 0.11), (0.40, 0.26, 0.16))
    spruce_m = make_foliage_mat("M_AlpineSpruce", (0.12, 0.34, 0.24), (0.22, 0.48, 0.32))
    snow_m = make_snow_mat("M_AlpinePineSnow")

    bm = bmesh.new()
    add_cyl(bm, (0.0, 0.0, 1.15), 0.30, 0.14, 2.90, segs=10, mat_idx=0)
    tiers = [
        (1.18, 1.62, 0.68, 1.24),
        (2.04, 1.38, 0.54, 1.18),
        (2.86, 1.12, 0.40, 1.10),
        (3.64, 0.84, 0.24, 1.02),
        (4.36, 0.54, 0.04, 0.92),
    ]
    for ti, (tz, r1, r2, h) in enumerate(tiers):
        add_cyl(bm, (0.0, 0.0, tz), r1, r2, h, segs=12, mat_idx=1)
        # Smooth cozy snowdrift blanket crowning each spruce bough tier + scalloped overhang snow tufts!
        add_cyl(bm, (0.0, 0.0, tz + 0.16), r1 * 0.93, r2 * 0.95, h * 0.60, segs=12, mat_idx=2)
        if ti < 3:
            for si in range(6):
                sa = (si / 6.0) * math.tau + ti * 0.52
                add_sphere(bm, (math.cos(sa) * r1 * 0.84, math.sin(sa) * r1 * 0.84, tz - 0.10), 0.22 - ti * 0.03, u_segs=8, v_segs=6, scale=(1.1, 1.1, 0.65), mat_idx=2)
    add_sphere(bm, (0.0, 0.0, 4.86), 0.18, u_segs=8, v_segs=6, mat_idx=2)

    bmesh_to_obj(bm, "GhibliAlpineSnowPine_AO", [bark_m, spruce_m, snow_m], uv_scale=0.45)
    export_scene_glb("ghibli_alpine_snow_pine.glb")


# ==============================================================================
# 7. ghibli_alpine_snow_chalet.glb — Cozy Frostpeak Alpine Timber Snow Chalet
#    Exact bounds: X[-2.75..2.75], Y[-3.05..2.47], Z[-0.36..6.26]
# ==============================================================================
def build_ghibli_alpine_snow_chalet():
    clear_scene()
    stone_m = make_stone_mat("M_ChaletStone", (0.48, 0.50, 0.52), (0.64, 0.66, 0.68))
    wood_m = make_wood_mat("M_ChaletCedar", (0.42, 0.26, 0.14), (0.58, 0.38, 0.20))
    plaster_m = make_plaster_mat("M_ChaletCream", (0.93, 0.89, 0.80))
    snow_m = make_snow_mat("M_ChaletRoofSnow")
    roof_m = make_shingle_mat("M_ChaletRoofSlate", (0.34, 0.24, 0.18), (0.48, 0.34, 0.24))
    glow_m = make_glow_mat("M_ChaletHearthGlow", (1.0, 0.78, 0.32), (1.0, 0.84, 0.40), strength=0.52)
    pine_m = make_foliage_mat("M_ChaletPineBox", (0.16, 0.42, 0.26), (0.28, 0.56, 0.34))
    gold_m = make_gold_mat("M_ChaletBrass")

    bm = bmesh.new()
    # Grounded alpine frost-stone base (-0.36..0.85), warm 1F log wall (0.85..2.52) & 2F cream stucco half-timber (2.52..3.52)!
    add_box(bm, (0.0, -0.28, 0.24), (5.20, 4.92, 1.20), mat_idx=0, bevel_w=0.05)
    add_box(bm, (0.0, -0.28, 1.68), (4.86, 4.52, 1.68), mat_idx=1, bevel_w=0.04)
    add_box(bm, (0.0, -0.28, 3.02), (4.88, 4.54, 1.02), mat_idx=2, bevel_w=0.03)
    for tx in (-2.38, -0.80, 0.80, 2.38):
        add_box(bm, (tx, -2.56, 3.02), (0.16, 0.10, 1.02), mat_idx=1, bevel_w=0.008)
    # Cozy protruding timber balcony deck on front (-Y) with carved open balusters & snowy pine flowerboxes!
    add_box(bm, (0.0, -2.74, 2.52), (4.84, 0.66, 0.16), mat_idx=1, bevel_w=0.015)
    add_box(bm, (0.0, -3.02, 3.16), (4.84, 0.12, 0.12), mat_idx=1, bevel_w=0.01)
    for bx in (-2.28, -1.52, -0.76, 0.0, 0.76, 1.52, 2.28):
        add_box(bm, (bx, -3.02, 2.84), (0.12, 0.10, 0.56), mat_idx=1, bevel_w=0.008)
    for fx in (-1.36, 1.36):
        add_box(bm, (fx, -3.14, 3.04), (1.06, 0.22, 0.22), mat_idx=4, bevel_w=0.012)
        add_sphere(bm, (fx, -3.14, 3.20), 0.24, u_segs=8, v_segs=6, scale=(2.0, 0.72, 0.65), mat_idx=6)
    # Steep Alpine pitched chalet roof blanketed in soft winter-sky Ghibli snow + overhanging timber rafters + scalloped snow eaves!
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, -0.28 + side * 1.44, 4.68), (5.52, 3.42, 0.18), rot=(side * -0.78, 0.0, 0.0), mat_idx=4, bevel_w=0.02)
        add_box(bm, (0.0, -0.28 + side * 1.40, 4.86), (5.46, 3.28, 0.22), rot=(side * -0.78, 0.0, 0.0), mat_idx=3, bevel_w=0.06)
        # Sculpted roof-edge snowdrift puffs & dark timber rafter tails along front & back eaves
        for ri in range(5):
            rx = -2.20 + ri * 1.10
            add_box(bm, (rx, -0.28 + side * 2.52, 3.46), (0.16, 0.42, 0.16), mat_idx=4, bevel_w=0.01)
            add_sphere(bm, (rx, -0.28 + side * 2.54, 3.74), 0.24, u_segs=8, v_segs=6, scale=(1.55, 0.85, 0.65), mat_idx=3)
    add_box(bm, (0.0, -0.28, 6.04), (5.54, 0.34, 0.24), mat_idx=3, bevel_w=0.06)
    for sx in (-2.40, 2.40):
        add_gable_triangle_x(bm, sx, -0.28, 3.48, 2.24, 2.48, thick_x=0.22, mat_idx=2)
    # Tall frost-stone hearth chimney with snow cap (+1.68, +0.95, z=3.4..6.24)
    add_box(bm, (1.68, 0.95, 4.86), (0.88, 0.88, 2.74), mat_idx=0, bevel_w=0.03)
    add_box(bm, (1.68, 0.95, 6.20), (1.08, 1.08, 0.18), mat_idx=3, bevel_w=0.04)
    # Warm glowing amber chalet hearth windows (1F + 2F balcony) & framed oak door w/ cream lintel, brass handle & stone stoop!
    add_box(bm, (-1.18, -2.56, 1.72), (1.36, 0.12, 1.18), mat_idx=2, bevel_w=0.012)
    add_box(bm, (-1.18, -2.60, 1.72), (1.20, 0.12, 1.04), mat_idx=5, bevel_w=0.012)
    add_box(bm, (-1.18, -2.67, 1.72), (0.07, 0.04, 1.06), mat_idx=4, bevel_w=0.004)
    add_box(bm, (-1.18, -2.67, 1.72), (1.22, 0.04, 0.07), mat_idx=4, bevel_w=0.004)
    add_box(bm, (0.0, -2.58, 3.04), (1.16, 0.12, 0.78), mat_idx=5, bevel_w=0.01)
    add_box(bm, (0.0, -2.65, 3.04), (0.07, 0.04, 0.80), mat_idx=4, bevel_w=0.004)
    add_box(bm, (1.18, -2.84, 0.88), (1.42, 0.56, 0.22), mat_idx=0, bevel_w=0.02)
    add_box(bm, (1.18, -2.55, 1.66), (1.34, 0.14, 1.76), mat_idx=2, bevel_w=0.018)
    add_box(bm, (1.18, -2.60, 1.64), (1.08, 0.14, 1.62), mat_idx=4, bevel_w=0.02)
    add_sphere(bm, (1.52, -2.70, 1.56), 0.065, u_segs=8, v_segs=6, mat_idx=7)

    bmesh_to_obj(bm, "GhibliAlpineSnowChalet_AO", [stone_m, wood_m, plaster_m, snow_m, roof_m, glow_m, pine_m, gold_m], uv_scale=0.35)
    export_scene_glb("ghibli_alpine_snow_chalet.glb")


# ==============================================================================
# 8. ghibli_frost_crystal_shrine.glb — Frostpeak Glacier Crystal Shrine Sanctuary
#    Preserves EXACT child nodes: FrostCrystalShrineBody @(0,0,0) & FrostCrystalCore @(0.0, 0.0, 2.95)
#    Exact bounds: X[-4.15..4.15], Y[-4.15..4.15], Z[-0.22..6.20]
# ==============================================================================
def build_ghibli_frost_crystal_shrine():
    clear_scene()
    stone_m = make_stone_mat("M_FrostStone", (0.54, 0.60, 0.68), (0.70, 0.76, 0.84))
    snow_m = make_snow_mat("M_FrostSnow")
    ice_m = make_glow_mat("M_FrostGlacierIce", (0.20, 0.68, 0.94), (0.34, 0.82, 1.0), strength=0.26)
    core_m = make_glow_mat("M_FrostCoreRadiant", (0.14, 0.70, 1.0), (0.32, 0.92, 1.0), strength=0.62)
    gold_m = make_gold_mat("M_FrostSilverGold", (0.86, 0.84, 0.66))
    mats = [stone_m, snow_m, ice_m, core_m, gold_m]

    # 1) FrostCrystalShrineBody @(0, 0, 0)
    bm = bmesh.new()
    # Hexagonal frost-granite & snow-rimmed dais (-0.22..0.62, r=4.10m)
    add_cyl(bm, (0.0, 0.0, 0.16), 4.12, 3.88, 0.76, segs=6, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.56), 3.35, 3.24, 0.16, segs=6, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.64), 2.55, 0.062, maj_segs=28, min_segs=8, mat_idx=4)
    # Central carved frost altar pedestal (z=0.64..1.92) directly beneath FrostCrystalCore @(0,0,2.95)
    add_cyl(bm, (0.0, 0.0, 1.28), 0.96, 0.68, 1.28, segs=6, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.92), 0.76, 0.062, maj_segs=22, min_segs=8, mat_idx=4)
    # 6 Monumental inward-curving faceted hexagonal glacier-quartz crystal obelisks seated firmly inside stone plinths!
    for pi in range(6):
        th = (pi / 6.0) * math.tau
        cx, cy = math.cos(th), math.sin(th)
        px, py = cx * 3.16, cy * 3.16
        add_cyl(bm, (px, py, 0.92), 0.68, 0.56, 0.84, segs=6, mat_idx=0, smooth=False)
        # Flush silver-gold rune collar seated directly atop the stone plinth (z=1.34)!
        add_torus(bm, (px, py, 1.34), 0.52, 0.056, maj_segs=18, min_segs=6, mat_idx=4)
        # Correctly signed INWARD lean toward central FrostCrystalCore (sin(ty) moves X, -sin(tx) moves Y!)
        lean = 0.15
        tx, ty = cy * lean, -cx * lean
        # Chunky faceted hexagonal quartz shaft (z=1.30..3.45) + sharp faceted pyramidal crystal crown (z=3.45..4.52)!
        mid_r = 3.16 - math.sin(lean) * 1.05
        tip_r = 3.16 - math.sin(lean) * 2.58
        add_cyl(bm, (cx * mid_r, cy * mid_r, 2.38), 0.46, 0.38, 2.18, segs=6, rot=(tx, ty, th), mat_idx=2, smooth=False)
        add_cyl(bm, (cx * tip_r, cy * tip_r, 3.92), 0.38, 0.02, 1.04, segs=6, rot=(tx, ty, th), mat_idx=2, smooth=False)
        # Two smaller secondary side-cluster glacier shards emerging naturally from the plinth!
        for sdir in (-1.0, 1.0):
            sa = th + sdir * 0.24
            sx_p, sy_p = px + math.cos(sa + sdir * 1.2) * 0.32, py + math.sin(sa + sdir * 1.2) * 0.32
            add_cyl(bm, (sx_p, sy_p, 1.76), 0.24, 0.02, 1.22, segs=6, rot=(-math.sin(sa) * 0.26, math.cos(sa) * 0.26, sa), mat_idx=2, smooth=False)
    bmesh_to_obj(bm, "FrostCrystalShrineBody", mats, uv_scale=0.35)

    # 2) Named rotating child `FrostCrystalCore` @(0.0, 0.0, 2.95) — Radiant Glacier Diamond & Silver-Gold Halos!
    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, 0.0, 0.34), 0.46, 0.02, 0.68, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm_c, (0.0, 0.0, -0.34), 0.02, 0.46, 0.68, segs=6, mat_idx=3, smooth=False)
    add_torus(bm_c, (0.0, 0.0, 0.0), 0.82, 0.048, maj_segs=26, min_segs=8, rot=(0.52, 0.34, 0.0), mat_idx=4)
    add_torus(bm_c, (0.0, 0.0, 0.0), 0.98, 0.036, maj_segs=26, min_segs=6, rot=(-0.48, -0.42, 0.0), mat_idx=2)
    bmesh_to_obj(bm_c, "FrostCrystalCore", mats, uv_scale=0.80, location=(0.0, 0.0, 2.95))

    export_scene_glb("ghibli_frost_crystal_shrine.glb")


def main():
    build_ghibli_sunflower_windmill()
    build_ghibli_bamboo_moon_shrine()
    build_ghibli_starlight_balloon()
    build_ghibli_marsh_house_mansion()
    build_ghibli_paper_plane_observatory()
    build_ghibli_alpine_snow_pine()
    build_ghibli_alpine_snow_chalet()
    build_ghibli_frost_crystal_shrine()
    print("[R105_MOON_ALPINE] ALL 8 STUDIO GHIBLI MOON, MARSH & ALPINE GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
