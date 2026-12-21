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


# ==============================================================================
# STUDIO GHIBLI CALM PACKED PBR MATERIALS (ZERO CHECKERBOARD, ZERO BLOTCHES)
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
        t = h * 0.72
        return (
            c1[0] * (1.0 - t) + c2[0] * t,
            c1[1] * (1.0 - t) + c2[1] * t,
            c1[2] * (1.0 - t) + c2[2] * t,
        )
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.16)


def make_plaster_mat(name="M_WarmPlaster", tint=(0.91, 0.87, 0.78)):
    def pixel_fn(u, v):
        n1 = math.sin((u * 3.0 + math.cos(v * math.tau * 2.0) * 0.25) * math.tau)
        n2 = math.cos((v * 2.5 - u * 1.8) * math.tau)
        dv = (0.22 * n1 + 0.14 * n2) * 0.055
        return (
            max(0.0, min(1.0, tint[0] + dv)),
            max(0.0, min(1.0, tint[1] + dv * 0.96)),
            max(0.0, min(1.0, tint[2] + dv * 0.88)),
        )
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


def make_foliage_mat(name="M_GhibliFoliage", c1=(0.22, 0.52, 0.26), c2=(0.38, 0.68, 0.34)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.35) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_sakura_mat(name="M_SakuraBlossom"):
    return make_foliage_mat(name, (0.95, 0.62, 0.74), (0.99, 0.82, 0.88))


def make_boulder_mat(name="M_RiverBoulder", base=(0.44, 0.45, 0.43)):
    def pixel_fn(u, v):
        n = math.sin((u * 2.4 + math.cos(v * math.tau * 2.0) * 0.25) * math.tau) * 0.06
        return (max(0.0, min(1.0, base[0] + n)), max(0.0, min(1.0, base[1] + n)), max(0.0, min(1.0, base[2] + n * 0.92)))
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.80, metallic=0.0, spec=0.16)


def make_gold_mat(name="M_GhibliGold", col=(0.92, 0.72, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.26, metallic=0.84, spec=0.56)


def make_copper_mat(name="M_CopperTeal", col=(0.20, 0.52, 0.48)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.40, metallic=0.48, spec=0.42)


def make_lacquer_mat(name="M_VermilionLacquer", col=(0.74, 0.14, 0.15)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.30, metallic=0.04, spec=0.46)


def make_iron_mat(name="M_WroughtIron", col=(0.20, 0.22, 0.25)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.44, metallic=0.76, spec=0.44)


def make_glow_mat(name="M_Glow", base=(0.98, 0.78, 0.28), emit=(1.0, 0.82, 0.34), strength=0.48):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.06, spec=0.58)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


# ==============================================================================
# CLEAN PRIMITIVES & UNSTRETCHED RAW BOX-PROJECTED UV EXPORT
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


def add_tube_path(bm, pts, radii, segs=8, mat_idx=0, smooth=True):
    """Sweep a smooth multi-point circular tube along 3D polyline (ideal for antlers, curved arches & branches)."""
    rings = []
    n_pts = len(pts)
    for i, p in enumerate(pts):
        px, py, pz = p
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        if i == 0:
            tx, ty, tz = pts[1][0] - px, pts[1][1] - py, pts[1][2] - pz
        elif i == n_pts - 1:
            tx, ty, tz = px - pts[i - 1][0], py - pts[i - 1][1], pz - pts[i - 1][2]
        else:
            tx, ty, tz = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1], pts[i + 1][2] - pts[i - 1][2]
        tl = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-8
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        ref = (0.0, 1.0, 0.0) if abs(ty) < 0.85 else (1.0, 0.0, 0.0)
        bx = ty * ref[2] - tz * ref[1]
        by = tz * ref[0] - tx * ref[2]
        bz = tx * ref[1] - ty * ref[0]
        bl = math.sqrt(bx * bx + by * by + bz * bz) + 1e-8
        bx, by, bz = bx / bl, by / bl, bz / bl
        nx = by * tz - bz * ty
        ny = bz * tx - bx * tz
        nz = bx * ty - by * tx
        ring = []
        for s in range(segs):
            a = (s / float(segs)) * math.tau
            ca, sa = math.cos(a), math.sin(a)
            vx = px + r * (ca * bx + sa * nx)
            vy = py + r * (ca * by + sa * ny)
            vz = pz + r * (ca * bz + sa * nz)
            ring.append(bm.verts.new((vx, vy, vz)))
        rings.append(ring)
    for i in range(n_pts - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
            f.material_index = mat_idx
            f.smooth = smooth
    for cap in (list(reversed(rings[0])), rings[-1]):
        f = bm.faces.new(cap)
        f.material_index = mat_idx
        f.smooth = False


def add_gable_triangle(bm, x_center, y_center, z_base, half_y, height, thick_x=0.20, mat_idx=1):
    """Build an exact thin triangular gable end-wall prism along X (zero side overhang!)."""
    hx = thick_x * 0.5
    pts_l = [
        (x_center - hx, y_center - half_y, z_base),
        (x_center - hx, y_center + half_y, z_base),
        (x_center - hx, y_center, z_base + height),
    ]
    pts_r = [
        (x_center + hx, y_center - half_y, z_base),
        (x_center + hx, y_center + half_y, z_base),
        (x_center + hx, y_center, z_base + height),
    ]
    vl = [bm.verts.new(p) for p in pts_l]
    vr = [bm.verts.new(p) for p in pts_r]
    faces = [
        (vl[0], vl[2], vl[1]),
        (vr[0], vr[1], vr[2]),
        (vl[0], vl[1], vr[1], vr[0]),
        (vl[1], vl[2], vr[2], vr[1]),
        (vl[2], vl[0], vr[0], vr[2]),
    ]
    for fv in faces:
        f = bm.faces.new(fv)
        f.material_index = mat_idx
        f.smooth = False


def bmesh_to_obj(bm, name, mats, uv_scale=0.45, location=(0.0, 0.0, 0.0)):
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
    print(f"[R103_SPIRIT_COAST] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. harbor_wooden_pier.glb — Weathered Coastal Timber Pier Dock
#    Exact bounds: X[-1.75..1.75], Y[0.02..11.45] (Godot -Z), Z[-3.80..3.41]
#    Deck top = Z=0.04m matching collider box (3.45, 0.45, 11.5) @(0,-0.18,-5.75)!
# ==============================================================================
def build_harbor_wooden_pier():
    clear_scene()
    deck_wood = make_wood_mat("M_PierDeckPlank", (0.42, 0.28, 0.16), (0.56, 0.39, 0.23))
    piling_wood = make_wood_mat("M_PierPiling", (0.28, 0.20, 0.13), (0.38, 0.28, 0.18))
    rope_m = make_plaster_mat("M_HempRope", (0.76, 0.66, 0.46))
    gold_m = make_gold_mat("M_PierBrass")
    lantern_m = make_glow_mat("M_PierLanternGlow", (1.0, 0.78, 0.28), (1.0, 0.84, 0.36), strength=0.60)
    iron_m = make_iron_mat("M_PierIron")

    bm = bmesh.new()
    # Longitudinal timber stringers under the deck (Y=0.10..11.40m, Z=-0.24m)
    for sx in (-1.38, 0.0, 1.38):
        add_box(bm, (sx, 5.74, -0.22), (0.22, 11.30, 0.24), mat_idx=1, bevel_w=0.015)
    # 24 individual weathered wooden deck planks (Y=0.22..11.28, Z=-0.04..+0.05)
    for pi in range(24):
        py = 0.26 + pi * 0.476
        add_box(bm, (0.0, py, -0.02), (3.44, 0.42, 0.11), mat_idx=0, bevel_w=0.012)
    # 5 pairs of deep sea-pilings descending to Z=-3.78m + mooring cap bollards!
    for py in (0.75, 3.35, 5.95, 8.55, 11.05):
        for sx in (-1.52, 1.52):
            top_z = 0.96 if py in (0.75, 5.95, 11.05) else 0.72
            h = top_z - (-3.78)
            add_cyl(bm, (sx, py, -3.78 + h * 0.5), 0.19, 0.17, h, segs=10, mat_idx=1)
            add_torus(bm, (sx, py, top_z - 0.18), 0.20, 0.036, maj_segs=16, min_segs=6, mat_idx=2)
            add_cyl(bm, (sx, py, top_z + 0.02), 0.19, 0.14, 0.08, segs=10, mat_idx=3)
        # Underwater cross-bracing beams
        add_box(bm, (0.0, py, -0.58), (3.20, 0.16, 0.20), mat_idx=1, bevel_w=0.01)
    # Rope handrails connecting mid-posts on the right flank (open left side for boarding sailboat!)
    for py_s, py_e in [(0.75, 3.35), (3.35, 5.95), (5.95, 8.55), (8.55, 11.05)]:
        pts = [
            (1.52, py_s, 0.70),
            (1.52, (py_s + py_e) * 0.5, 0.50),
            (1.52, py_e, 0.70),
        ]
        add_tube_path(bm, pts, 0.035, segs=6, mat_idx=2)
    # Coiled mooring rope & iron cleat at pier head
    add_torus(bm, (1.10, 10.40, 0.08), 0.26, 0.055, maj_segs=18, min_segs=6, mat_idx=2)
    add_torus(bm, (1.10, 10.40, 0.14), 0.18, 0.048, maj_segs=16, min_segs=6, mat_idx=2)
    add_box(bm, (-1.18, 8.55, 0.10), (0.14, 0.52, 0.12), mat_idx=5, bevel_w=0.012)
    # Tall Harbor Beacon Lantern Post at pier end (-1.45, 10.95) curving over (-0.65, 10.95, 3.05) -> matches Godot pier_lgt!
    add_cyl(bm, (-1.42, 10.95, 1.62), 0.12, 0.09, 3.24, segs=10, mat_idx=1)
    add_box(bm, (-1.02, 10.95, 3.22), (0.98, 0.12, 0.12), mat_idx=1, bevel_w=0.01)
    add_cyl(bm, (-0.65, 10.95, 3.04), 0.03, 0.03, 0.28, segs=8, mat_idx=5)
    add_cyl(bm, (-0.65, 10.95, 2.78), 0.18, 0.16, 0.34, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm, (-0.65, 10.95, 3.00), 0.26, 0.04, 0.18, segs=6, mat_idx=3, smooth=False)

    bmesh_to_obj(bm, "HarborWoodenPier", [deck_wood, piling_wood, rope_m, gold_m, lantern_m, iron_m], uv_scale=0.35)
    export_scene_glb("harbor_wooden_pier.glb")


# ==============================================================================
# 2. sakura_gazebo_arch.glb — Studio Ghibli Sakura Blossom Pavilion Arch
#    Optimized from 59,794 verts (2.96 MB) -> ~2,600 verts (~220 KB, -95% bloat!)
#    Exact bounds: X[-3.15..3.15], Y[-0.65..0.65], Z[0.0..4.45]
# ==============================================================================
def build_sakura_gazebo_arch():
    clear_scene()
    stone_m = make_stone_mat("M_SakuraArchStone", (0.56, 0.55, 0.52), (0.72, 0.70, 0.65))
    lacquer_m = make_lacquer_mat("M_SakuraVermilion", (0.76, 0.16, 0.18))
    roof_m = make_copper_mat("M_SakuraTealRoof", (0.18, 0.46, 0.46))
    gold_m = make_gold_mat("M_SakuraGold")
    sakura_m = make_sakura_mat("M_SakuraPetalCloud")
    lantern_m = make_glow_mat("M_SakuraLantern", (1.0, 0.80, 0.36), (1.0, 0.84, 0.44), strength=0.52)

    bm = bmesh.new()
    # Twin carved stone column pedestals & vermilion columns (X = +-2.22m, center 4.0m wide open!)
    for sx in (-2.22, 2.22):
        add_box(bm, (sx, 0.0, 0.26), (0.86, 0.86, 0.52), mat_idx=0, bevel_w=0.04)
        add_cyl(bm, (sx, 0.0, 1.98), 0.22, 0.19, 3.04, segs=12, mat_idx=1)
        add_torus(bm, (sx, 0.0, 0.56), 0.26, 0.045, maj_segs=16, min_segs=6, mat_idx=3)
        add_torus(bm, (sx, 0.0, 3.38), 0.24, 0.045, maj_segs=16, min_segs=6, mat_idx=3)
        # Hanging lantern tucked neatly inside each pillar
        add_cyl(bm, (sx * 0.78, 0.0, 3.02), 0.025, 0.025, 0.34, segs=6, mat_idx=3)
        add_sphere(bm, (sx * 0.78, 0.0, 2.74), 0.19, u_segs=12, v_segs=8, scale=(0.88, 0.88, 1.25), mat_idx=5)
        add_torus(bm, (sx * 0.78, 0.0, 2.94), 0.12, 0.024, maj_segs=14, min_segs=6, mat_idx=3)
    # Curved lower crossbeam & sweeping upturned upper Torii-Gazebo lintel (X=-3.12..3.12, Z=3.35..4.35)
    add_box(bm, (0.0, 0.0, 3.42), (5.36, 0.32, 0.24), mat_idx=1, bevel_w=0.025)
    add_box(bm, (0.0, 0.0, 3.68), (0.68, 0.36, 0.44), mat_idx=3, bevel_w=0.02)
    # Gracefully sweeping curved teal roof canopy with upturned golden eaves
    roof_pts = []
    for i in range(9):
        t = (i / 8.0) * 2.0 - 1.0  # -1..1
        rx = t * 3.08
        rz = 3.92 + 0.34 * (t * t)
        roof_pts.append((rx, 0.0, rz))
    add_tube_path(bm, roof_pts, [0.22, 0.24, 0.26, 0.28, 0.30, 0.28, 0.26, 0.24, 0.22], segs=8, mat_idx=2)
    gold_pts = [(p[0], 0.0, p[2] + 0.22) for p in roof_pts]
    add_tube_path(bm, gold_pts, 0.075, segs=6, mat_idx=3)
    # Sculpted soft Studio Ghibli pink sakura blossom cloud puffs hugging both sides of the arch!
    clouds = [
        (-2.65, 0.22, 3.55, 0.48), (-2.15, -0.25, 3.85, 0.42), (-1.55, 0.18, 3.95, 0.38),
        (2.65, -0.22, 3.55, 0.48), (2.15, 0.25, 3.85, 0.42), (1.55, -0.18, 3.95, 0.38),
        (-2.52, -0.18, 2.85, 0.32), (2.52, 0.18, 2.85, 0.32),
    ]
    for cx, cy, cz, cr in clouds:
        add_sphere(bm, (cx, cy, cz), cr, u_segs=10, v_segs=8, scale=(1.18, 0.88, 0.78), mat_idx=4)

    bmesh_to_obj(bm, "SakuraGazeboArch", [stone_m, lacquer_m, roof_m, gold_m, sakura_m, lantern_m], uv_scale=0.45)
    export_scene_glb("sakura_gazebo_arch.glb")


# ==============================================================================
# 3. ghibli_seaside_bakery.glb — Kiki's Seaside Koriko Bakery (Gutiokipanja)
#    Exact bounds: X[-3.32..3.32], Y[-3.18..2.75], Z[0.0..6.21]
#    Brick chimney at (+2.15, +0.95) matches Godot BakeryChimneySmoke!
# ==============================================================================
def build_ghibli_seaside_bakery():
    clear_scene()
    stone_m = make_stone_mat("M_BakeryStone", (0.50, 0.49, 0.45), (0.66, 0.63, 0.56))
    plaster_m = make_plaster_mat("M_BakeryCream", (0.94, 0.90, 0.80))
    wood_m = make_wood_mat("M_BakeryTimber", (0.36, 0.22, 0.12), (0.48, 0.31, 0.18))
    roof_m = make_shingle_mat("M_BakeryTerracotta", (0.68, 0.29, 0.18), (0.82, 0.39, 0.22))
    awning_m = make_copper_mat("M_BakeryAwningTeal", (0.18, 0.50, 0.48))
    window_m = make_glow_mat("M_BakeryWindowWarm", (1.0, 0.82, 0.42), (1.0, 0.86, 0.48), strength=0.46)
    gold_m = make_gold_mat("M_BakeryBreadGold", (0.90, 0.66, 0.22))

    bm = bmesh.new()
    # Stone plinth foundation (z=0.0..0.72) & cream stucco cottage body (z=0.72..3.65)
    add_box(bm, (0.0, -0.15, 0.36), (6.24, 4.92, 0.72), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -0.15, 2.18), (5.92, 4.58, 2.94), mat_idx=1, bevel_w=0.04)
    # Half-timber corner posts & mid-fascia beams
    for sx in (-2.94, 0.0, 2.94):
        for sy in (-2.42, 2.12):
            add_box(bm, (sx, sy, 2.18), (0.24, 0.24, 2.98), mat_idx=2, bevel_w=0.015)
    add_box(bm, (0.0, -2.42, 3.56), (6.12, 0.24, 0.24), mat_idx=2, bevel_w=0.015)
    add_box(bm, (0.0, 2.12, 3.56), (6.12, 0.24, 0.24), mat_idx=2, bevel_w=0.015)
    # Pass 2: Steep Studio Ghibli terracotta pitched gable roof (z=3.55..5.95) + EXACT flush triangular end gables!
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, -0.15 + side * 1.44, 4.66), (6.52, 3.30, 0.20), rot=(side * -0.76, 0.0, 0.0), mat_idx=3, bevel_w=0.02)
    add_box(bm, (0.0, -0.15, 5.88), (6.58, 0.26, 0.22), mat_idx=6, bevel_w=0.02)
    for sx in (-2.86, 2.86):
        add_gable_triangle(bm, sx, -0.15, 3.60, 2.26, 2.22, thick_x=0.22, mat_idx=1)
    # Cozy front dormer window projecting from front roof (-Y) with cedar mullion cross
    add_box(bm, (-0.85, -1.65, 4.46), (1.36, 1.15, 1.15), mat_idx=1, bevel_w=0.02)
    add_box(bm, (-0.85, -2.24, 4.44), (0.86, 0.10, 0.78), mat_idx=5, bevel_w=0.01)
    add_box(bm, (-0.85, -2.30, 4.44), (0.07, 0.04, 0.80), mat_idx=2, bevel_w=0.005)
    add_box(bm, (-0.85, -2.30, 4.44), (0.88, 0.04, 0.07), mat_idx=2, bevel_w=0.005)
    for ds in (-1.0, 1.0):
        add_box(bm, (-0.85 + ds * 0.42, -1.65, 5.14), (0.98, 1.44, 0.12), rot=(0.0, ds * 0.56, 0.0), mat_idx=3, bevel_w=0.012)
    # Front arched bakery display window (-Y face) + cedar mullions + teal awning + oak door + golden loaves!
    add_box(bm, (-1.25, -2.44, 1.98), (2.15, 0.14, 1.42), mat_idx=5, bevel_w=0.015)
    for mx in (-1.92, -1.25, -0.58):
        add_box(bm, (mx, -2.52, 1.98), (0.07, 0.05, 1.44), mat_idx=2, bevel_w=0.005)
    add_box(bm, (-1.25, -2.52, 2.02), (2.18, 0.05, 0.07), mat_idx=2, bevel_w=0.005)
    add_box(bm, (-1.25, -2.46, 1.24), (2.34, 0.34, 0.14), mat_idx=2, bevel_w=0.015)
    add_box(bm, (-1.25, -2.76, 2.86), (2.52, 0.92, 0.12), rot=(0.38, 0.0, 0.0), mat_idx=4, bevel_w=0.015)
    for lx in (-1.85, -1.25, -0.65):
        add_sphere(bm, (lx, -2.56, 1.40), 0.18, u_segs=10, v_segs=8, scale=(1.25, 0.80, 0.75), mat_idx=6)
    # Oak door & stone doorstep on front right
    add_box(bm, (1.42, -2.44, 1.66), (1.26, 0.14, 2.08), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (1.02, -2.54, 1.62), 0.07, u_segs=8, v_segs=6, mat_idx=6)
    add_box(bm, (1.42, -2.68, 0.34), (1.56, 0.68, 0.44), mat_idx=0, bevel_w=0.03)
    # Wrought-iron hanging bakery wreath signboard projecting beside door
    add_box(bm, (2.42, -2.78, 2.84), (0.10, 0.82, 0.10), mat_idx=2, bevel_w=0.01)
    add_torus(bm, (2.42, -3.02, 2.40), 0.30, 0.065, maj_segs=18, min_segs=8, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=6)
    # Tall brick oven chimney rising cleanly above terracotta ridge at (+2.15, +0.95, z=3.2..6.50)!
    add_box(bm, (2.15, 0.95, 4.90), (0.94, 0.94, 3.20), mat_idx=0, bevel_w=0.03)
    add_box(bm, (2.15, 0.95, 6.46), (1.16, 1.16, 0.22), mat_idx=3, bevel_w=0.02)

    bmesh_to_obj(bm, "GhibliSeasideBakery_AO", [stone_m, plaster_m, wood_m, roof_m, awning_m, window_m, gold_m], uv_scale=0.34)
    export_scene_glb("ghibli_seaside_bakery.glb")


# ==============================================================================
# 4. ghibli_spirit_bathhouse_arch.glb — Spirited Away Grand Vermilion Gateway
#    Exact bounds: X[-4.89..4.89], Y[-1.59..1.48], Z[0.0..7.35]
#    Center 4.6m drive-through archway wide open; pillars at X=+-2.95m, lanterns +-4.05m!
# ==============================================================================
def build_ghibli_spirit_bathhouse_arch():
    clear_scene()
    stone_m = make_stone_mat("M_BathStone", (0.44, 0.44, 0.42), (0.58, 0.58, 0.54))
    lacquer_m = make_lacquer_mat("M_BathVermilion", (0.76, 0.14, 0.14))
    copper_m = make_copper_mat("M_BathCopperRoof", (0.16, 0.48, 0.42))
    gold_m = make_gold_mat("M_BathGold")
    wood_m = make_wood_mat("M_BathDarkWood", (0.24, 0.15, 0.10), (0.34, 0.22, 0.14))
    lantern_m = make_glow_mat("M_BathLanternGlow", (1.0, 0.78, 0.28), (1.0, 0.84, 0.38), strength=0.58)

    bm = bmesh.new()
    # Twin grand stone-footed crimson pillars (X=+-2.95m, Z=0..5.25m) + flanking support buttress posts
    for sx in (-2.95, 2.95):
        add_box(bm, (sx, 0.0, 0.42), (1.42, 1.42, 0.84), mat_idx=0, bevel_w=0.05)
        add_cyl(bm, (sx, 0.0, 2.96), 0.42, 0.36, 4.30, segs=14, mat_idx=1)
        add_torus(bm, (sx, 0.0, 0.90), 0.46, 0.068, maj_segs=20, min_segs=8, mat_idx=3)
        add_torus(bm, (sx, 0.0, 4.82), 0.42, 0.068, maj_segs=20, min_segs=8, mat_idx=3)
        for sy in (-0.98, 0.98):
            add_cyl(bm, (sx, sy, 1.45), 0.18, 0.16, 2.60, segs=10, mat_idx=4)
            add_box(bm, (sx, sy * 0.55, 2.55), (0.24, 1.05, 0.24), mat_idx=1, bevel_w=0.015)
        # Hanging Spirit Bathhouse Paper Lanterns under outer eaves (X=+-4.05, Z=3.65) matching OmniLight3Ds!
        lx = (sx / abs(sx)) * 4.05
        add_cyl(bm, (lx, 0.0, 4.42), 0.035, 0.035, 0.65, segs=8, mat_idx=3)
        add_sphere(bm, (lx, 0.0, 3.82), 0.36, u_segs=14, v_segs=10, scale=(0.88, 0.88, 1.32), mat_idx=5)
        add_torus(bm, (lx, 0.0, 4.18), 0.22, 0.035, maj_segs=16, min_segs=6, mat_idx=3)
        add_torus(bm, (lx, 0.0, 3.44), 0.20, 0.032, maj_segs=16, min_segs=6, mat_idx=3)
    # Ornate multi-beam crimson lintel & gilded Spirit Plaque (Z=4.35..5.35)
    add_box(bm, (0.0, 0.0, 4.62), (7.60, 0.56, 0.42), mat_idx=1, bevel_w=0.03)
    add_box(bm, (0.0, 0.0, 5.18), (8.60, 0.88, 0.48), mat_idx=1, bevel_w=0.03)
    add_box(bm, (0.0, 0.0, 4.90), (1.42, 0.72, 1.12), mat_idx=4, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 4.90), (1.16, 0.78, 0.84), mat_idx=3, bevel_w=0.015)
    # Grand Pagoda Tiered Emerald-Copper Roof with upturned golden gable corners (X=-4.86..4.86, Z=5.35..7.32)
    for side in (-1.0, 1.0):
        add_box(bm, (0.0, side * 0.66, 5.95), (9.45, 1.82, 0.22), rot=(side * -0.58, 0.0, 0.0), mat_idx=2, bevel_w=0.025)
    # Upper ridge beam + golden upturned phoenix horns at both ends!
    add_box(bm, (0.0, 0.0, 6.68), (9.52, 0.42, 0.34), mat_idx=3, bevel_w=0.03)
    for sx in (-4.68, 4.68):
        add_cyl(bm, (sx, 0.0, 7.04), 0.22, 0.04, 0.62, segs=8, rot=(0.0, -0.35 if sx < 0 else 0.35, 0.0), mat_idx=3, smooth=False)
    add_sphere(bm, (0.0, 0.0, 7.12), 0.24, u_segs=12, v_segs=8, mat_idx=3)

    bmesh_to_obj(bm, "GhibliSpiritBathhouseArch_AO", [stone_m, lacquer_m, copper_m, gold_m, wood_m, lantern_m], uv_scale=0.32)
    export_scene_glb("ghibli_spirit_bathhouse_arch.glb")


# ==============================================================================
# 5. ghibli_onsen_hot_spring.glb — Steaming Yuzu Mineral Onsen Hot Spring Pool
#    Exact bounds: X[-3.95..3.95], Y[-3.80..4.05], Z[-0.37..2.08]
# ==============================================================================
def build_ghibli_onsen_hot_spring():
    clear_scene()
    boulder_m = make_boulder_mat("M_OnsenRiverBoulder", (0.45, 0.46, 0.44))
    moss_m = make_foliage_mat("M_OnsenMoss", (0.22, 0.50, 0.25), (0.34, 0.64, 0.32))
    water_m = make_glow_mat("M_OnsenThermalWater", (0.14, 0.72, 0.78), (0.22, 0.84, 0.90), strength=0.38)
    wood_m = make_wood_mat("M_OnsenHinokiCedar", (0.58, 0.40, 0.22), (0.72, 0.52, 0.30))
    yuzu_m = make_glow_mat("M_OnsenYuzuFruit", (0.98, 0.76, 0.14), (1.0, 0.82, 0.20), strength=0.22)
    lantern_m = make_glow_mat("M_OnsenLanternGlow", (1.0, 0.80, 0.34), (1.0, 0.86, 0.44), strength=0.52)

    bm = bmesh.new()
    # Grounded stone hot-spring basin floor (-0.36..0.16) + luminous turquoise thermal mineral water disk (z=0.44m!)
    add_cyl(bm, (0.0, 0.0, -0.08), 3.72, 3.55, 0.56, segs=20, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.42), 3.18, 3.18, 0.16, segs=24, mat_idx=2)
    # Natural ring of 14 sculpted smooth river boulders framing the soaking pool + soft moss caps!
    for bi in range(14):
        th = (bi / 14.0) * math.tau
        rad = 3.22 + (0.24 if bi % 2 == 0 else -0.14)
        bx, by = math.cos(th) * rad, math.sin(th) * rad
        br = 0.66 + (0.16 if bi % 3 == 0 else 0.0)
        add_sphere(bm, (bx, by, 0.44), br, u_segs=10, v_segs=8, scale=(1.18, 0.96, 0.76), rot=(0.0, 0.0, th), mat_idx=0)
        if bi % 2 == 0:
            add_sphere(bm, (bx * 0.98, by * 0.98, 0.82), br * 0.58, u_segs=8, v_segs=6, scale=(1.15, 0.95, 0.45), mat_idx=1)
    # Hinoki cedar entrance boardwalk step on the front (-Y) + bamboo water spout trough on the back (+Y)!
    add_box(bm, (0.0, -3.28, 0.38), (2.10, 1.18, 0.22), mat_idx=3, bevel_w=0.02)
    add_box(bm, (0.0, 3.15, 0.95), (0.28, 0.28, 1.38), mat_idx=3, bevel_w=0.015)
    add_cyl(bm, (0.0, 2.75, 1.32), 0.11, 0.09, 1.18, segs=10, rot=(1.32, 0.0, 0.0), mat_idx=3)
    # Floating golden Yuzu citrus fruits bobbing in the warm turquoise mineral water!
    for yx, yy in [(-0.85, -0.45), (0.65, 0.55), (-0.25, 1.10), (1.25, -0.65), (-1.40, 0.62), (0.15, -1.05)]:
        add_sphere(bm, (yx, yy, 0.52), 0.14, u_segs=10, v_segs=8, scale=(1.05, 1.05, 0.90), mat_idx=4)
    # Traditional Japanese carved stone Toro garden lantern beside the pool (+2.85, +1.85, z=0..2.06)
    lx, ly = 2.82, 1.88
    add_cyl(bm, (lx, ly, 0.62), 0.32, 0.22, 1.05, segs=8, mat_idx=0, smooth=False)
    add_box(bm, (lx, ly, 1.38), (0.48, 0.48, 0.44), mat_idx=5, bevel_w=0.02)
    add_cyl(bm, (lx, ly, 1.78), 0.66, 0.08, 0.46, segs=6, mat_idx=0, smooth=False)
    add_sphere(bm, (lx, ly, 2.02), 0.10, u_segs=8, v_segs=6, mat_idx=0)

    bmesh_to_obj(bm, "GhibliOnsenHotSpring_AO", [boulder_m, moss_m, water_m, wood_m, yuzu_m, lantern_m], uv_scale=0.38)
    export_scene_glb("ghibli_onsen_hot_spring.glb")


# ==============================================================================
# 6. boss_forest_deer_spirit.glb — World Boss #2: Shishigami Forest Stag Spirit
#    Preserves ALL 5 EXACT animated child nodes & pivots:
#      BossStagBody @(0,0,0), BossCore @(0,-0.92,2.15),
#      BossArmL @(-1.15,-0.45,2.45), BossArmR @(1.15,-0.45,2.45), BossCrownRing @(0,-0.85,4.48)!
# ==============================================================================
def build_boss_forest_deer_spirit():
    clear_scene()
    # Pass 2: Warm Champagne-Fawn & Woodland Sage Ghibli Stag Coat (never blows out to flat white under morning sun!)
    ivory_m = make_plaster_mat("M_StagSpiritFawn", (0.68, 0.61, 0.49))
    moss_m = make_foliage_mat("M_StagSpiritMoss", (0.14, 0.46, 0.24), (0.28, 0.66, 0.34))
    antler_m = make_wood_mat("M_StagSacredAntler", (0.40, 0.26, 0.14), (0.58, 0.40, 0.20))
    gold_m = make_gold_mat("M_StagImperialGold", (0.94, 0.74, 0.20))
    emerald_m = make_glow_mat("M_StagEmeraldCore", (0.08, 0.78, 0.46), (0.18, 0.96, 0.58), strength=0.62)
    cyan_m = make_glow_mat("M_StagDewPrism", (0.08, 0.66, 0.92), (0.18, 0.84, 1.0), strength=0.58)
    mats = [ivory_m, moss_m, antler_m, gold_m, emerald_m, cyan_m]

    # 1) BossStagBody @(0, 0, 0): Noble Studio Ghibli Forest Stag Spirit (front = -Y -> Godot +Z!)
    bm = bmesh.new()
    # 4 graceful stag legs with smooth sculpted shoulder/haunch joints, gilded hooves & mossy fetlock cuffs
    for sx in (-0.48, 0.48):
        for sy in (-0.64, 0.72):
            add_cyl(bm, (sx, sy, 0.15), 0.15, 0.12, 0.30, segs=10, mat_idx=3)
            add_cyl(bm, (sx, sy, 0.78), 0.13, 0.16, 1.02, segs=10, mat_idx=0)
            add_torus(bm, (sx, sy, 0.36), 0.16, 0.042, maj_segs=14, min_segs=6, mat_idx=1)
            add_sphere(bm, (sx * 0.92, sy * 0.94, 1.32), 0.19, u_segs=10, v_segs=8, scale=(0.95, 1.05, 1.35), mat_idx=0)
            add_sphere(bm, (sx * 0.84, sy * 0.88, 1.72), 0.28, u_segs=12, v_segs=8, scale=(0.88, 1.15, 1.12), mat_idx=0)
    # Sculpted lithe stag torso + rich verdant mossy woodland mantle & golden royal collar
    add_sphere(bm, (0.0, 0.06, 1.98), 0.72, u_segs=16, v_segs=12, scale=(0.84, 1.62, 0.86), mat_idx=0)
    add_sphere(bm, (0.0, 0.14, 2.34), 0.64, u_segs=14, v_segs=10, scale=(0.94, 1.42, 0.62), mat_idx=1)
    add_torus(bm, (0.0, -0.58, 2.28), 0.58, 0.078, maj_segs=22, min_segs=8, rot=(0.45, 0.0, 0.0), mat_idx=3)
    # Arched stately neck & serene Forest Stag head facing -Y (z=2.35..3.52) with sculpted muzzle & dark antler-wood nose
    neck_pts = [(0.0, -0.54, 2.24), (0.0, -0.78, 2.78), (0.0, -0.92, 3.30)]
    add_tube_path(bm, neck_pts, [0.38, 0.30, 0.24], segs=12, mat_idx=0)
    add_sphere(bm, (0.0, -1.04, 3.36), 0.34, u_segs=14, v_segs=10, scale=(0.82, 1.28, 0.86), mat_idx=0)
    add_cyl(bm, (0.0, -1.42, 3.24), 0.16, 0.095, 0.42, segs=10, rot=(math.pi * 0.5 + 0.16, 0.0, 0.0), mat_idx=0)
    add_sphere(bm, (0.0, -1.62, 3.20), 0.075, u_segs=8, v_segs=6, mat_idx=2)
    # Twin glowing emerald spirit eyes, pointed stag ears & cyan forehead diadem!
    for sx in (-1.0, 1.0):
        add_sphere(bm, (sx * 0.20, -1.24, 3.40), 0.074, u_segs=10, v_segs=8, mat_idx=4)
        add_cyl(bm, (sx * 0.34, -0.92, 3.58), 0.09, 0.015, 0.36, segs=8, rot=(0.18, sx * 0.72, 0.0), mat_idx=0)
    add_sphere(bm, (0.0, -1.32, 3.48), 0.092, u_segs=10, v_segs=8, mat_idx=5)
    # Majestic branching Shishigami golden-wood antlers (z=3.55..4.56) dotted with luminous emerald blossoms!
    for sx in (-1.0, 1.0):
        main_beam = [
            (sx * 0.18, -0.98, 3.56),
            (sx * 0.52, -0.88, 3.92),
            (sx * 0.94, -0.76, 4.24),
            (sx * 1.18, -0.68, 4.52),
        ]
        add_tube_path(bm, main_beam, [0.068, 0.056, 0.042, 0.022], segs=8, mat_idx=2)
        tine_a = [(sx * 0.52, -0.88, 3.92), (sx * 0.48, -1.16, 4.30)]
        tine_b = [(sx * 0.82, -0.80, 4.14), (sx * 0.72, -0.52, 4.50)]
        add_tube_path(bm, tine_a, [0.044, 0.018], segs=6, mat_idx=3)
        add_tube_path(bm, tine_b, [0.040, 0.018], segs=6, mat_idx=3)
        for bx, by, bz, bm_i in [
            (sx * 0.94, -0.76, 4.28, 4),
            (sx * 1.18, -0.68, 4.54, 5),
            (sx * 0.48, -1.16, 4.32, 4),
            (sx * 0.72, -0.52, 4.52, 1),
        ]:
            add_sphere(bm, (bx, by, bz), 0.105, u_segs=8, v_segs=6, mat_idx=bm_i)
    # Plush mossy tail plume at rear (+Y)
    add_sphere(bm, (0.0, 1.30, 2.08), 0.24, u_segs=10, v_segs=8, scale=(0.85, 1.35, 1.10), mat_idx=1)
    bmesh_to_obj(bm, "BossStagBody", mats, uv_scale=0.50)

    # 2) BossCore @(0, -0.92, 2.15) — Luminous Forest Heart Weakpoint Crystal
    bm_c = bmesh.new()
    add_torus(bm_c, (0.0, 0.0, 0.0), 0.36, 0.052, maj_segs=22, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm_c, (0.0, -0.05, 0.18), 0.26, 0.02, 0.36, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm_c, (0.0, -0.05, -0.18), 0.02, 0.26, 0.36, segs=6, mat_idx=4, smooth=False)
    bmesh_to_obj(bm_c, "BossCore", mats, uv_scale=0.80, location=(0.0, -0.92, 2.15))

    # 3) BossArmL @(-1.15, -0.45, 2.45) & BossArmR @(1.15, -0.45, 2.45) — Levitating Verdant Spirit Wing-Totems
    for side_name, sx in [("BossArmL", -1.0), ("BossArmR", 1.0)]:
        bm_a = bmesh.new()
        add_sphere(bm_a, (0.0, 0.0, 0.0), 0.24, u_segs=12, v_segs=8, mat_idx=1)
        add_torus(bm_a, (0.0, 0.0, 0.0), 0.28, 0.040, maj_segs=18, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=3)
        add_cyl(bm_a, (sx * 0.04, 0.0, -0.46), 0.18, 0.04, 0.72, segs=6, mat_idx=4, smooth=False)
        add_cyl(bm_a, (sx * 0.04, 0.0, 0.42), 0.14, 0.02, 0.58, segs=6, mat_idx=5, smooth=False)
        bmesh_to_obj(bm_a, side_name, mats, uv_scale=0.70, location=(sx * 1.15, -0.45, 2.45))

    # 4) BossCrownRing @(0, -0.85, 4.48) — Floating Sacred Forest Dew Halo
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.72, 0.042, maj_segs=28, min_segs=8, mat_idx=3)
    for ci in range(6):
        th = (ci / 6.0) * math.tau
        add_cyl(bm_r, (math.cos(th) * 0.72, math.sin(th) * 0.72, 0.10), 0.075, 0.012, 0.24, segs=6, mat_idx=4 if ci % 2 == 0 else 5, smooth=False)
    bmesh_to_obj(bm_r, "BossCrownRing", mats, uv_scale=0.80, location=(0.0, -0.85, 4.48))

    export_scene_glb("boss_forest_deer_spirit.glb")


# ==============================================================================
# 7. ghibli_sakura_wind_chime_pavilion.glb — Sakura Furin Wind-Chime Pavilion
#    Exact bounds: X[-3.95..3.95], Y[-3.95..3.95], Z[0.0..5.64]
# ==============================================================================
def build_ghibli_sakura_wind_chime_pavilion():
    clear_scene()
    stone_m = make_stone_mat("M_PavStone", (0.54, 0.53, 0.50), (0.70, 0.68, 0.62))
    lacquer_m = make_lacquer_mat("M_PavVermilion", (0.74, 0.16, 0.18))
    roof_m = make_copper_mat("M_PavTealRoof", (0.18, 0.50, 0.48))
    gold_m = make_gold_mat("M_PavGold")
    sakura_m = make_sakura_mat("M_PavSakura")
    chime_m = make_glow_mat("M_PavGlassChime", (0.58, 0.90, 1.0), (0.70, 0.96, 1.0), strength=0.45)
    wood_m = make_wood_mat("M_PavBenchWood", (0.42, 0.27, 0.15), (0.56, 0.38, 0.22))

    bm = bmesh.new()
    # Octagonal stepped stone dais (z=0.0..0.44, r=3.55m) + low timber tea-bench inside
    add_cyl(bm, (0.0, 0.0, 0.20), 3.58, 3.38, 0.40, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.42), 2.75, 2.70, 0.08, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=6, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.46), 1.92, 0.042, maj_segs=28, min_segs=6, mat_idx=3)
    # 4 Vermilion Pavilion Pillars (r=2.42m, z=0.42..3.35) + delicate wooden railing panels
    for pi in range(4):
        th = pi * (math.pi * 0.5) + math.pi * 0.25
        px, py = math.cos(th) * 2.42, math.sin(th) * 2.42
        add_box(bm, (px, py, 0.58), (0.56, 0.56, 0.32), rot=(0.0, 0.0, th), mat_idx=0, bevel_w=0.03)
        add_cyl(bm, (px, py, 1.98), 0.17, 0.15, 2.66, segs=12, mat_idx=1)
        add_torus(bm, (px, py, 3.24), 0.19, 0.038, maj_segs=16, min_segs=6, mat_idx=3)
    # Sweeping 8-sided curved emerald-teal pagoda canopy (r=3.92m -> 0.42m, z=3.26..5.28) + golden lotus finial (5.62m)
    add_cyl(bm, (0.0, 0.0, 3.36), 3.12, 3.12, 0.22, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.88), 3.92, 2.38, 0.88, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_cyl(bm, (0.0, 0.0, 4.74), 2.42, 0.36, 0.94, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_torus(bm, (0.0, 0.0, 3.48), 3.88, 0.068, maj_segs=32, min_segs=6, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 5.42), 0.26, 0.04, 0.44, segs=10, mat_idx=3)
    add_sphere(bm, (0.0, 0.0, 5.58), 0.11, u_segs=10, v_segs=8, mat_idx=3)
    # 8 hanging glass Furin wind chimes & crimson wish-slips around the outer eaves + soft sakura clouds!
    for ci in range(8):
        th = (ci / 8.0) * math.tau + math.pi / 8.0
        cx, cy = math.cos(th) * 3.35, math.sin(th) * 3.35
        add_cyl(bm, (cx, cy, 3.16), 0.018, 0.018, 0.36, segs=6, mat_idx=3)
        add_sphere(bm, (cx, cy, 2.94), 0.14, u_segs=10, v_segs=8, mat_idx=5)
        add_box(bm, (cx, cy, 2.52), (0.08, 0.018, 0.46), rot=(0.0, 0.0, th), mat_idx=1, bevel_w=0.002)
        if ci % 2 == 0:
            add_sphere(bm, (cx * 1.06, cy * 1.06, 3.68), 0.48, u_segs=10, v_segs=8, scale=(1.15, 1.0, 0.65), mat_idx=4)

    bmesh_to_obj(bm, "GhibliWindChimePavilion_AO", [stone_m, lacquer_m, roof_m, gold_m, sakura_m, chime_m, wood_m], uv_scale=0.34)
    export_scene_glb("ghibli_sakura_wind_chime_pavilion.glb")


# ==============================================================================
# 8. ghibli_sky_airship_dock.glb — Coastal Sky-Skiff Airship Mooring Dock Tower
#    Exact bounds: X[-2.81..2.30], Y[-1.84..1.80], Z[-0.80..5.95]
# ==============================================================================
def build_ghibli_sky_airship_dock():
    clear_scene()
    stone_m = make_stone_mat("M_DockStone", (0.46, 0.46, 0.44), (0.62, 0.60, 0.56))
    wood_m = make_wood_mat("M_DockCedar", (0.38, 0.24, 0.14), (0.52, 0.35, 0.20))
    iron_m = make_iron_mat("M_DockIron", (0.22, 0.25, 0.28))
    gold_m = make_gold_mat("M_DockBrass")
    sock_red = make_lacquer_mat("M_DockWindsockRed", (0.82, 0.20, 0.18))
    sock_cream = make_plaster_mat("M_DockWindsockCream", (0.96, 0.92, 0.82))
    beacon_m = make_glow_mat("M_DockBeacon", (1.0, 0.76, 0.22), (1.0, 0.86, 0.34), strength=0.62)

    bm = bmesh.new()
    # Grounded carved stone cliff plinth (-0.80..+0.44) + heavy timber sky-dock deck (z=0.44..0.68)
    add_box(bm, (-0.18, 0.0, -0.18), (4.65, 3.38, 1.24), mat_idx=0, bevel_w=0.05)
    add_box(bm, (-0.18, 0.0, 0.56), (4.86, 3.56, 0.22), mat_idx=1, bevel_w=0.025)
    # Sturdy side timber safety railings + brass mooring cleats on boarding deck!
    for sy in (-1.62, 1.62):
        add_box(bm, (-0.18, sy, 1.38), (4.55, 0.12, 0.10), mat_idx=1, bevel_w=0.01)
        for sx in (-2.28, -0.78, 0.72, 1.98):
            add_box(bm, (sx, sy, 1.02), (0.14, 0.14, 0.84), mat_idx=1, bevel_w=0.012)
    # Iron-and-Brass Mooring Mast Tower on the rear-left corner (-1.45, 0.0, z=0.65..5.90)!
    add_cyl(bm, (-1.45, 0.0, 1.08), 0.62, 0.44, 0.88, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (-1.45, 0.0, 3.45), 0.22, 0.12, 4.10, segs=12, mat_idx=2)
    for rz in (2.25, 3.45, 4.65):
        add_torus(bm, (-1.45, 0.0, rz), 0.26, 0.048, maj_segs=16, min_segs=6, mat_idx=3)
    # Observation crow's-nest ring & glowing Laputa brass sky-beacon lantern at mast summit (z=5.55..5.92)
    add_torus(bm, (-1.45, 0.0, 4.92), 0.72, 0.068, maj_segs=22, min_segs=8, mat_idx=3)
    add_cyl(bm, (-1.45, 0.0, 5.56), 0.22, 0.18, 0.44, segs=8, mat_idx=6, smooth=False)
    add_cyl(bm, (-1.45, 0.0, 5.86), 0.30, 0.03, 0.22, segs=8, mat_idx=3, smooth=False)
    # Horizontal brass yardarm & striped crimson-cream Ghibli airport windsock streaming outward!
    add_box(bm, (-0.35, 0.0, 4.42), (2.25, 0.12, 0.12), mat_idx=3, bevel_w=0.012)
    for wi in range(4):
        wx = 0.65 + wi * 0.36
        wr1 = 0.24 - wi * 0.032
        wr2 = 0.208 - wi * 0.032
        add_cyl(bm, (wx, 0.0, 4.26 - wi * 0.04), wr1, wr2, 0.36, segs=12, rot=(0.0, math.pi * 0.5 + 0.10, 0.0), mat_idx=4 if wi % 2 == 0 else 5)
    # Brass cable winch drum + mooring bollard on front deck (+1.20, 0.0)
    add_cyl(bm, (1.15, -0.78, 1.06), 0.28, 0.28, 0.52, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_box(bm, (1.15, -1.10, 0.90), (0.16, 0.12, 0.56), mat_idx=2, bevel_w=0.01)
    add_box(bm, (1.15, -0.46, 0.90), (0.16, 0.12, 0.56), mat_idx=2, bevel_w=0.01)
    add_cyl(bm, (1.42, 0.72, 0.96), 0.16, 0.14, 0.56, segs=10, mat_idx=2)
    add_torus(bm, (1.42, 0.72, 1.20), 0.19, 0.042, maj_segs=14, min_segs=6, mat_idx=3)

    bmesh_to_obj(bm, "GhibliSkyAirshipDock_AO", [stone_m, wood_m, iron_m, gold_m, sock_red, sock_cream, beacon_m], uv_scale=0.34)
    export_scene_glb("ghibli_sky_airship_dock.glb")


def main():
    build_harbor_wooden_pier()
    build_sakura_gazebo_arch()
    build_ghibli_seaside_bakery()
    build_ghibli_spirit_bathhouse_arch()
    build_ghibli_onsen_hot_spring()
    build_boss_forest_deer_spirit()
    build_ghibli_sakura_wind_chime_pavilion()
    build_ghibli_sky_airship_dock()
    print("[R103_SPIRIT_COAST] ALL 8 STUDIO GHIBLI SPIRIT-COAST & FOREST STAG GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
