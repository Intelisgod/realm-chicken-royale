"""
Studio Ghibli Storybook Chicken, Injury Props, Chicken Hats, 8 Weapons & 25 Hero Cosmetics Builder
(Blender 5.3.1 OptiX)

Builds all 57 custom M1A assets under assets/models/custom/:
  - chicken_royal.glb (preserving Head/Body bones, Idle/Run/Jump clips, Chicken_BlueGrad + crown mats,
      UV1 equirectangular egg mapping matching SkinApplier._eval_chicken_egg_point_normal(), UV2 UV_AO)
  - 5 chicken_prop_*.glb (preserving DizzyOrbit subnode on dizzy_stars)
  - 18 chicken_hat_*.glb
  - 8 weapon_*.glb (4 standard + 4 mythic, grip origin (0,0,0), exact muzzle alignment)
  - 13 hero headgear acc_*.glb (preserving SkinApplier untinted prefixes)
  - 12 hero back accessories acc_*.glb (preserving SkinApplier untinted prefixes)

R4-safe: all intermediate textures and preview renders are written strictly to %TEMP%/rcr_blender_tmp/.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def gmat(name, base_srgb, roughness=0.62, metallic=0.0, spec=0.25, coat=0.0, emission_srgb=None, emission_strength=0.0, double_sided=False):
    return gpu_utils.make_ghibli_mat(
        name, base_srgb, roughness=roughness, metallic=metallic, spec=spec, coat=coat,
        emission_srgb=emission_srgb, emission_strength=emission_strength, double_sided=double_sided, reuse=False
    )


def add_prim(kind, name, mat, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=(1, 1, 1), **kw):
    rot = tuple(math.radians(a) for a in rot_deg)
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=kw.get("segments", 20), ring_count=kw.get("ring_count", 14), radius=kw.get("radius", 1.0), location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=kw.get("vertices", 18), radius=kw.get("radius", 0.5), depth=kw.get("depth", 1.0), location=loc, rotation=rot)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=kw.get("vertices", 16), radius1=kw.get("radius1", 0.5), radius2=kw.get("radius2", 0.0), depth=kw.get("depth", 1.0), location=loc, rotation=rot)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=kw.get("major_segments", 24), minor_segments=kw.get("minor_segments", 10), major_radius=kw.get("major_radius", 0.5), minor_radius=kw.get("minor_radius", 0.08), location=loc, rotation=rot)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if kind == "cube" and kw.get("bevel", 0.0) > 0.0:
        bv = obj.modifiers.new("Bevel", "BEVEL")
        bv.width = kw["bevel"]
        bv.segments = 2
        bpy.ops.object.modifier_apply(modifier=bv.name)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_loft_tube(name, mat, pts, radii, n_seg=12, aspect_y=1.0, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.90 else Vector((0, -1, 0))
        side = tang.cross(up).normalized()
        nrm = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            ring.append(bm.verts.new(p + side * (math.cos(a) * rad) + nrm * (math.sin(a) * rad * aspect_y)))
        bm_rings.append(ring)
    for i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    if closed_caps and len(bm_rings) >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_loft_rings(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    n_r = len(bm_rings)
    r_count = n_r if cyclic_u else (n_r - 1)
    for ri in range(r_count):
        r0 = bm_rings[ri]
        r1 = bm_rings[(ri + 1) % n_r]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and not cyclic_u and n_r >= 2:
        try:
            bm.faces.new(list(reversed(bm_rings[0])))
        except ValueError:
            pass
        try:
            bm.faces.new(bm_rings[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_gem(name, mat, loc, rx=0.04, ry=0.03, rz=0.06, rot_deg=(0, 0, 0), sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0, 0, rz))
    v_bot = bm.verts.new((0, 0, -rz * 0.8))
    ring = [bm.verts.new((math.cos(k * math.tau / sides) * rx, math.sin(k * math.tau / sides) * ry, 0.0)) for k in range(sides)]
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((ring[k], ring[kn], v_top))
        bm.faces.new((ring[kn], ring[k], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    return obj


def add_star(name, mat, loc, r_out=0.06, r_in=0.026, depth=0.022, rot_deg=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    fc = bm.verts.new((0, -depth * 0.5, 0))
    bc = bm.verts.new((0, depth * 0.5, 0))
    pts = []
    for i in range(10):
        a = math.pi * 0.5 + i * (math.tau / 10.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(bm.verts.new((math.cos(a) * r, 0.0, math.sin(a) * r)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((fc, pts[i], pts[ni]))
        bm.faces.new((bc, pts[ni], pts[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return obj


def join_parts(parts, name, pivot=(0.0, 0.0, 0.0)):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    piv = Vector(pivot)
    if piv.length_squared > 1e-8:
        for v in obj.data.vertices:
            v.co -= piv
        obj.data.update()
        obj.location = piv
    set_smooth(obj)
    return obj


def export_static_glb(objs, glb_name, ao_name, ao_size=512, dist=0.28, mul_ao=False, join_all=False, pivot=(0, 0, 0), skip_mat_keywords=None):
    if join_all:
        export_objs = [join_parts(objs, ao_name, pivot=pivot)]
    else:
        export_objs = list(objs)
    bake_kw = {"img_name": ao_name, "size": ao_size, "samples": 16, "ao_node_samples": 16, "distance": dist, "multiply_into_albedo": mul_ao}
    if skip_mat_keywords is not None:
        bake_kw["skip_mat_keywords"] = skip_mat_keywords
    gpu_utils.bake_ao_and_wire_gltf(export_objs, **bake_kw)
    bpy.ops.object.select_all(action="DESELECT")
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = export_objs[0]
    out_path = os.path.join(OUT_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_materials="EXPORT",
    )
    print(f"[GHIBLI_ASSETS] Exported {glb_name} ({os.path.getsize(out_path)} bytes)")
    return out_path


# ===========================================================================
# 1. ROYAL CHICKEN (chicken_royal.glb)
#    Exact egg UV1 matching SkinApplier._eval_chicken_egg_point_normal(),
#    UV2 = UV_AO, Head & Body bones, Idle/Run/Jump clips, Chicken_BlueGrad + crown
# ===========================================================================
def create_egg_body_mesh(name, mat):
    bm = bmesh.new()
    segs, rings = 36, 26
    verts_grid = []
    for r_idx in range(rings + 1):
        frac = r_idx / float(rings)
        phi = (frac - 0.5) * math.pi
        sin_p, cos_p = math.sin(phi), math.cos(phi)
        t = (sin_p + 1.0) * 0.5
        egg_taper = 1.06 - 0.20 * t - 0.12 * (t * t)
        rx = 0.415 * cos_p * egg_taper
        ry = 0.395 * cos_p * egg_taper
        z = 0.14 + t * 0.99
        y_shift = -0.025 * math.sin(t * math.pi)
        row = []
        for s_idx in range(segs + 1):
            ang = (s_idx / float(segs)) * math.tau
            x = math.cos(ang) * rx
            y = math.sin(ang) * ry + y_shift
            if math.sin(ang) < 0.0:
                y += math.sin(ang) * 0.035 * math.sin(t * math.pi)
            row.append(bm.verts.new((x, y, z)))
        verts_grid.append((t, row))

    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for r_idx in range(rings):
        t0, row0 = verts_grid[r_idx]
        t1, row1 = verts_grid[r_idx + 1]
        for s_idx in range(segs):
            u0 = s_idx / float(segs)
            u1 = (s_idx + 1) / float(segs)
            f = bm.faces.new((row0[s_idx], row0[s_idx + 1], row1[s_idx + 1], row1[s_idx]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(u0, t0), (u1, t0), (u1, t1), (u0, t1)]):
                loop[uv_layer].uv = uv
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    obj.data.materials.append(mat)
    return obj


def _create_rounded_beak_half(name, loc, scale_xyz, rot_deg, mat, is_upper=True):
    bm = bmesh.new()
    segs, rings = 24, 14
    grid = []
    for r in range(rings + 1):
        phi = (r / float(rings)) * (math.pi * 0.5)
        cp, sp = math.cos(phi), math.sin(phi)
        row = []
        for s in range(segs + 1):
            ang = (s / float(segs)) * math.tau
            x = math.cos(ang) * cp * scale_xyz[0]
            y = math.sin(ang) * cp * scale_xyz[1]
            z = (sp if is_upper else -sp) * scale_xyz[2]
            if y < 0.0:
                y *= 1.22
                z += (-0.014 if is_upper else 0.012) * (-y / max(0.01, scale_xyz[1]))
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for r in range(rings):
        for s in range(segs):
            verts = (grid[r][s], grid[r][s + 1], grid[r + 1][s + 1], grid[r + 1][s]) if is_upper else (grid[r + 1][s], grid[r + 1][s + 1], grid[r][s + 1], grid[r][s])
            try:
                f = bm.faces.new(verts)
                f.smooth = True
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.016
    sol.offset = -1.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return obj


def _create_wavy_flag(name, width, height, mat):
    bm = bmesh.new()
    nx, nz = 18, 12
    grid = []
    for iz in range(nz + 1):
        v = iz / float(nz)
        row = []
        for ix in range(nx + 1):
            u = ix / float(nx)
            x = u * width
            z = (v - 0.5) * height + math.sin(u * math.pi * 1.3) * 0.025 * u
            y = math.sin(u * math.pi * 2.2 + v * 1.4) * 0.042 * u
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for iz in range(nz):
        for ix in range(nx):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
            for loop, uv in zip(f.loops, [(ix / float(nx), iz / float(nz)), ((ix + 1) / float(nx), iz / float(nz)), ((ix + 1) / float(nx), (iz + 1) / float(nz)), (ix / float(nx), (iz + 1) / float(nz))]):
                loop[uv_layer].uv = uv
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    obj.data.materials.append(mat)
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.010
    sol.offset = 0.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return obj


def build_chicken_royal():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    def blue_grad_px(u, v):
        # Warm Ghibli storybook sky-azure plumage with soft gouache scallops & blush
        if v < 0.45:
            t = v / 0.45
            r, g, b = 0.14 + 0.12 * t, 0.34 + 0.26 * t, 0.66 + 0.24 * t
        else:
            t = (v - 0.45) / 0.55
            r, g, b = 0.26 + 0.24 * t, 0.60 + 0.24 * t, 0.90 + 0.08 * t
        scallop = 0.5 + 0.5 * math.sin(u * math.tau * 18.0 + (1.0 if int(v * 20.0) % 2 else 0.0) * math.pi) * math.sin(v * math.pi * 16.0)
        r = min(1.0, r * (0.95 + 0.08 * scallop))
        g = min(1.0, g * (0.96 + 0.08 * scallop))
        b = min(1.0, b * (0.98 + 0.04 * scallop))
        du_front = min(abs(u - 0.75), 1.0 - abs(u - 0.75))
        belly_d = (du_front / 0.145) ** 2 + ((v - 0.42) / 0.24) ** 2
        if belly_d < 1.8:
            bw = math.exp(-belly_d * 1.45) * 0.52
            r = r * (1.0 - bw) + 0.74 * bw
            g = g * (1.0 - bw) + 0.92 * bw
            b = b * (1.0 - bw) + 0.98 * bw
        for cu in (0.675, 0.825):
            du_c = min(abs(u - cu), 1.0 - abs(u - cu))
            cd = (du_c / 0.042) ** 2 + ((v - 0.65) / 0.055) ** 2
            if cd < 2.2:
                cw = math.exp(-cd * 1.35) * 0.48
                r = r * (1.0 - cw) + 0.98 * cw
                g = g * (1.0 - cw) + 0.54 * cw
                b = b * (1.0 - cw) + 0.58 * cw
        return (r, g, b)

    def flag_doodle_px(u, v):
        weave = 0.95 - 0.03 * abs(math.sin(u * 45.0) * math.cos(v * 45.0))
        r, g, b = weave, weave * 0.97, weave * 0.90
        ink = False
        dx, dy = (u - 0.50) / 0.20, (v - 0.46) / 0.26
        if 0.87 <= math.hypot(dx, dy) <= 1.03:
            ink = True
        for cx, cy, cr in [(0.45, 0.74, 0.045), (0.52, 0.75, 0.048), (0.58, 0.72, 0.040)]:
            if 0.025 <= math.hypot(u - cx, v - cy) <= cr:
                ink = True
        ex, ey = 0.42, 0.56
        if abs(u - ex) < 0.055 and abs(v - ey) < 0.055 and (abs((u - ex) - (v - ey)) < 0.015 or abs((u - ex) + (v - ey)) < 0.015):
            ink = True
        if 0.23 <= u <= 0.33 and (abs(v - (0.50 + (0.33 - u) * 0.25)) < 0.015 or abs(v - (0.48 - (0.33 - u) * 0.25)) < 0.015):
            ink = True
        if 0.82 <= math.hypot((u - 0.62) / 0.10, (v - 0.48) / 0.14) <= 1.05 and u > 0.58:
            ink = True
        if (abs(u - 0.45) < 0.014 or abs(u - 0.56) < 0.014) and 0.14 <= v <= 0.24:
            ink = True
        return (0.20, 0.16, 0.15) if ink else (r, g, b)

    m_blue_grad = gpu_utils.make_packed_image_mat("Chicken_BlueGrad", 256, 256, blue_grad_px, roughness=0.60, spec=0.20)
    m_blue_mid = gmat("Chicken_BlueMid", (0.24, 0.56, 0.88), roughness=0.60)
    m_blue_tip = gmat("Chicken_BlueLight", (0.48, 0.80, 0.96), roughness=0.58)
    m_comb = gmat("Chicken_CombMagenta", (0.82, 0.26, 0.36), roughness=0.52)
    m_eye_rim = gmat("Chicken_EyeRim", (0.16, 0.22, 0.36), roughness=0.38)
    m_sclera = gmat("Chicken_EyeWhite", (0.99, 0.97, 0.93), roughness=0.18, coat=0.45)
    m_iris = gmat("Chicken_EyeIris", (0.16, 0.44, 0.82), roughness=0.14, coat=0.55)
    m_pupil = gmat("Chicken_Pupil", (0.09, 0.07, 0.08), roughness=0.10, coat=0.65)
    m_sparkle = gmat("Chicken_EyeSparkle", (1.0, 0.99, 0.96), roughness=0.08, emission_srgb=(1.0, 0.99, 0.95), emission_strength=0.95)
    m_beak = gmat("Chicken_BeakGold", (0.96, 0.58, 0.16), roughness=0.44)
    m_mouth = gmat("Chicken_MouthDark", (0.24, 0.08, 0.08), roughness=0.68)
    m_tongue = gmat("Chicken_Tongue", (0.88, 0.38, 0.42), roughness=0.48)
    m_wattle = gmat("Chicken_Wattle", (0.86, 0.28, 0.34), roughness=0.50)
    m_crown_gold = gmat("Chicken_CrownGold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    m_crown_gem = gmat("Chicken_CrownGem", (0.34, 0.86, 0.96), roughness=0.16, metallic=0.06, emission_srgb=(0.28, 0.82, 0.96), emission_strength=1.4)
    m_wood = gmat("Flag_Wood", (0.42, 0.24, 0.14), roughness=0.74)
    m_flag = gpu_utils.make_packed_image_mat("Surrender_Flag", 256, 256, flag_doodle_px, roughness=0.76, double_sided=True)

    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    arm_obj = bpy.context.active_object
    arm_obj.name = "ChickenArmature"
    eb = arm_obj.data.edit_bones
    root = eb[0]
    root.name = "Root"
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.25)

    def add_bone(name, head, tail, parent):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        b.parent = parent
        return b

    b_body = add_bone("Body", (0, 0, 0.16), (0, -0.02, 0.95), root)
    add_bone("Head", (0, -0.02, 0.95), (0, -0.04, 1.22), b_body)
    add_bone("Wing_L", (-0.34, -0.03, 0.56), (-0.62, -0.03, 0.82), b_body)
    add_bone("Wing_R", (0.34, -0.03, 0.56), (0.62, -0.03, 0.82), b_body)
    add_bone("Tail", (0, 0.34, 0.34), (0, 0.56, 0.52), b_body)
    add_bone("Leg_L", (-0.17, -0.04, 0.22), (-0.17, -0.04, 0.02), root)
    add_bone("Leg_R", (0.17, -0.04, 0.22), (0.17, -0.04, 0.02), root)
    bpy.ops.object.mode_set(mode="OBJECT")

    def bind_bone(parts, bone_name, out_name):
        obj = join_parts(parts, out_name)
        vg = obj.vertex_groups.new(name=bone_name)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = arm_obj
        obj.parent = arm_obj
        return obj

    body_obj = create_egg_body_mesh("C_EggBody", m_blue_grad)
    beak_top = _create_rounded_beak_half("C_BeakTop", (0, -0.418, 0.755), (0.142, 0.136, 0.070), (-18, 0, 0), m_beak, is_upper=True)
    beak_bot = _create_rounded_beak_half("C_BeakBot", (0, -0.418, 0.705), (0.136, 0.138, 0.078), (18, 0, 0), m_beak, is_upper=False)

    face_parts = [
        body_obj, beak_top, beak_bot,
        add_prim("sphere", "C_MouthInner", m_mouth, loc=(0, -0.405, 0.730), scale=(0.110, 0.092, 0.070), segments=18, ring_count=12),
        add_prim("sphere", "C_TongueInner", m_tongue, loc=(0, -0.435, 0.692), scale=(0.058, 0.052, 0.022), segments=14, ring_count=10),
        # Bright, cute, cheerful wide-open symmetric Ghibli eyes (healthy base expression; bruise cues handled by shader/props)
        *[elem for sgn, tag in ((-1.0, "L"), (1.0, "R")) for elem in (
            add_prim("sphere", f"C_EyeBall_{tag}", m_sclera, loc=(sgn * 0.136, -0.322, 0.884), rot_deg=(0, 0, sgn * 14.0), scale=(0.074, 0.064, 0.076), segments=18, ring_count=14),
            add_prim("sphere", f"C_Iris_{tag}", m_iris, loc=(sgn * 0.139, -0.370, 0.882), rot_deg=(0, 0, sgn * 14.0), scale=(0.048, 0.024, 0.052), segments=16, ring_count=12),
            add_prim("sphere", f"C_Pupil_{tag}", m_pupil, loc=(sgn * 0.140, -0.386, 0.882), rot_deg=(0, 0, sgn * 14.0), scale=(0.029, 0.017, 0.032), segments=14, ring_count=10),
            add_prim("sphere", f"C_EyeCatch1_{tag}", m_sparkle, loc=(sgn * 0.126, -0.395, 0.900), scale=(0.016, 0.011, 0.017), segments=10, ring_count=8),
            add_prim("sphere", f"C_EyeCatch2_{tag}", m_sparkle, loc=(sgn * 0.152, -0.394, 0.868), scale=(0.009, 0.008, 0.009), segments=10, ring_count=8),
            build_loft_tube(f"C_EyeBrow_{tag}", m_eye_rim, [
                (sgn * 0.088, -0.348, 0.954),
                (sgn * 0.136, -0.342, 0.972),
                (sgn * 0.184, -0.312, 0.952),
            ], [0.009, 0.013, 0.008], n_seg=8),
        )],
        # Wattles & fluffy chest/head tufts
        add_prim("sphere", "C_Wattle_L", m_wattle, loc=(-0.062, -0.436, 0.606), scale=(0.040, 0.036, 0.054), segments=14, ring_count=10),
        add_prim("sphere", "C_Wattle_R", m_wattle, loc=(0.062, -0.436, 0.606), scale=(0.040, 0.036, 0.054), segments=14, ring_count=10),
        add_prim("sphere", "C_ChestTuftC", m_blue_tip, loc=(0.0, -0.412, 0.515), scale=(0.076, 0.052, 0.068), segments=14, ring_count=10),
        add_prim("sphere", "C_ChestTuftL", m_blue_tip, loc=(-0.084, -0.398, 0.530), scale=(0.058, 0.046, 0.054), segments=12, ring_count=10),
        add_prim("sphere", "C_ChestTuftR", m_blue_tip, loc=(0.084, -0.398, 0.530), scale=(0.058, 0.046, 0.054), segments=12, ring_count=10),
        # 3-lobe comb
        add_prim("sphere", "C_Comb1", m_comb, loc=(-0.015, -0.09, 1.135), scale=(0.056, 0.058, 0.078), segments=16, ring_count=12),
        add_prim("sphere", "C_Comb2", m_comb, loc=(-0.010, -0.02, 1.158), scale=(0.060, 0.066, 0.090), segments=16, ring_count=12),
        add_prim("sphere", "C_Comb3", m_comb, loc=(-0.015, 0.05, 1.125), scale=(0.052, 0.056, 0.072), segments=16, ring_count=12),
    ]

    # Jaunty mini royal crown (exact "crown" material keyword!)
    cr_c = Vector((0.115, -0.045, 1.115))
    cr_rot = Euler((math.radians(8.0), math.radians(24.0), math.radians(-10.0)), "XYZ").to_matrix()
    face_parts.append(add_prim("torus", "C_MiniCrownBand", m_crown_gold, loc=cr_c, rot_deg=(8.0, 24.0, -10.0), major_radius=0.082, minor_radius=0.016))
    for ci in range(5):
        cang = (ci / 5.0) * math.tau - math.pi * 0.5
        sp_pos = cr_c + cr_rot @ Vector((math.cos(cang) * 0.080, math.sin(cang) * 0.080, 0.048))
        face_parts.append(add_prim("cone", f"C_CrownSpire_{ci}", m_crown_gold, loc=sp_pos, rot_deg=(8.0, 24.0, -10.0), radius1=0.024, radius2=0.004, depth=0.078, vertices=8))
        tip_pos = cr_c + cr_rot @ Vector((math.cos(cang) * 0.080, math.sin(cang) * 0.080, 0.088))
        face_parts.append(add_prim("sphere", f"C_CrownPearl_{ci}", m_crown_gold, loc=tip_pos, radius=0.012, segments=10, ring_count=8))
    gem_pos = cr_c + cr_rot @ Vector((0.0, -0.092, 0.012))
    face_parts.append(add_prim("sphere", "C_CrownFrontGem", m_crown_gem, loc=gem_pos, scale=(0.020, 0.014, 0.024), segments=12, ring_count=10))
    body_joined = bind_bone(face_parts, "Body", "ChickenBodyMesh")

    pole_tilt = -8.0
    pole_center = Vector((-0.53, -0.15, 0.88))
    pole_rot = Matrix.Rotation(math.radians(pole_tilt), 3, "Y")
    along_pole = lambda dz: pole_center + pole_rot @ Vector((0.0, 0.0, dz))
    flag_cloth = _create_wavy_flag("C_SurrenderFlagCloth", 0.46, 0.35, m_flag)
    flag_cloth.location = along_pole(0.42)
    flag_cloth.rotation_euler = (0.0, math.radians(pole_tilt), math.radians(-5))

    wing_l = bind_bone([
        add_prim("sphere", "C_WingL_Palm", m_blue_mid, loc=(-0.43, -0.04, 0.68), scale=(0.11, 0.09, 0.17), segments=18, ring_count=14),
        add_prim("sphere", "C_WingL_F1", m_blue_tip, loc=(-0.52, -0.05, 0.85), scale=(0.058, 0.056, 0.14), segments=14, ring_count=10),
        add_prim("sphere", "C_WingL_F2", m_blue_tip, loc=(-0.57, -0.02, 0.78), scale=(0.058, 0.056, 0.13), segments=14, ring_count=10),
        add_prim("sphere", "C_WingL_F3", m_blue_mid, loc=(-0.59, 0.01, 0.70), scale=(0.054, 0.052, 0.11), segments=14, ring_count=10),
        add_prim("cyl", "C_FlagPole", m_wood, loc=pole_center, rot_deg=(0, pole_tilt, 0), radius=0.023, depth=1.32, vertices=12),
        add_prim("sphere", "C_FlagKnob", m_wood, loc=along_pole(0.67), radius=0.032, segments=12, ring_count=10),
        add_prim("cyl", "C_FlagRope1", m_comb, loc=along_pole(0.25), rot_deg=(0, pole_tilt, 0), radius=0.029, depth=0.034, vertices=12),
        add_prim("cyl", "C_FlagRope2", m_comb, loc=along_pole(0.58), rot_deg=(0, pole_tilt, 0), radius=0.029, depth=0.034, vertices=12),
        flag_cloth,
    ], "Wing_L", "ChickenWingLMesh")

    wing_r = bind_bone([
        add_prim("sphere", "C_WingR_Palm", m_blue_mid, loc=(0.42, -0.03, 0.66), scale=(0.11, 0.09, 0.16), segments=18, ring_count=14),
        add_prim("sphere", "C_WingR_F1", m_blue_tip, loc=(0.49, -0.04, 0.83), scale=(0.058, 0.056, 0.13), segments=14, ring_count=10),
        add_prim("sphere", "C_WingR_F2", m_blue_tip, loc=(0.55, -0.01, 0.76), scale=(0.058, 0.056, 0.12), segments=14, ring_count=10),
        add_prim("sphere", "C_WingR_F3", m_blue_mid, loc=(0.57, 0.02, 0.68), scale=(0.054, 0.052, 0.10), segments=14, ring_count=10),
    ], "Wing_R", "ChickenWingRMesh")

    tail_obj = bind_bone([
        add_prim("sphere", "C_Tail1", m_blue_mid, loc=(0.0, 0.42, 0.42), scale=(0.080, 0.145, 0.075), segments=14, ring_count=10),
        add_prim("sphere", "C_Tail2", m_blue_tip, loc=(-0.07, 0.40, 0.46), scale=(0.060, 0.125, 0.060), segments=12, ring_count=8),
        add_prim("sphere", "C_Tail3", m_blue_tip, loc=(0.07, 0.40, 0.46), scale=(0.060, 0.125, 0.060), segments=12, ring_count=8),
    ], "Tail", "ChickenTailMesh")

    leg_objs = []
    for side, sx, bname in [("L", -0.17, "Leg_L"), ("R", 0.17, "Leg_R")]:
        toe_yaw = 18.0 if sx < 0 else -18.0
        leg_objs.append(bind_bone([
            add_prim("cyl", f"C_StubLeg_{side}", m_beak, loc=(sx, -0.04, 0.11), radius=0.036, depth=0.16, vertices=12),
            add_prim("cone", f"C_ClawMid_{side}", m_beak, loc=(sx, -0.11, 0.028), rot_deg=(90, 0, toe_yaw), radius1=0.034, radius2=0.010, depth=0.13, vertices=10),
            add_prim("cone", f"C_ClawIn_{side}", m_beak, loc=(sx + (0.045 if sx < 0 else -0.045), -0.09, 0.028), rot_deg=(90, 0, (-34 if sx < 0 else 34) + toe_yaw), radius1=0.028, radius2=0.008, depth=0.11, vertices=10),
            add_prim("cone", f"C_ClawOut_{side}", m_beak, loc=(sx - (0.045 if sx < 0 else -0.045), -0.09, 0.028), rot_deg=(90, 0, (34 if sx < 0 else -34) + toe_yaw), radius1=0.028, radius2=0.008, depth=0.11, vertices=10),
            add_prim("cone", f"C_ClawBack_{side}", m_beak, loc=(sx, 0.03, 0.028), rot_deg=(-90, 0, toe_yaw), radius1=0.024, radius2=0.008, depth=0.07, vertices=8),
        ], bname, f"ChickenLeg{side}Mesh"))

    # Animations: Idle, Run, Jump
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
    arm_obj.animation_data_create()

    def make_action(name, fps_len, key_fn):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        for pb in arm_obj.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
        for frame in range(0, fps_len + 1, 2):
            key_fn(arm_obj.pose.bones, frame / float(fps_len), frame)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, act)
        strip.action_frame_end = fps_len
        arm_obj.animation_data.action = None

    def key_bones(pbones, frame, bone_rots, bone_locs=None):
        for bn, rot in bone_rots.items():
            pb = pbones[bn]
            pb.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if bone_locs:
            for bn, loc in bone_locs.items():
                pb = pbones[bn]
                pb.location = Vector(loc)
                pb.keyframe_insert(data_path="location", frame=frame)

    make_action("Idle", 36, lambda pb, t, f: key_bones(pb, f, {
        "Body": (math.sin(t * math.tau) * 4.0, 0, math.sin(t * math.tau * 2.0) * 4.5),
        "Wing_L": (0, math.sin(t * math.tau * 2.0) * 10.0, math.sin(t * math.tau) * 6.0),
        "Wing_R": (0, -math.sin(t * math.tau * 2.0) * 12.0, -math.sin(t * math.tau) * 6.0),
        "Tail": (-math.sin(t * math.tau) * 8.0, 0, 0),
    }, {"Body": (0, 0, abs(math.sin(t * math.tau)) * 0.025)}))

    make_action("Run", 24, lambda pb, t, f: key_bones(pb, f, {
        "Body": (16.0 + abs(math.sin(t * math.tau * 2.0)) * 5.0, math.sin(t * math.tau * 2.0) * 7.0, math.sin(t * math.tau * 2.0) * 10.0),
        "Wing_L": (0, math.sin(t * math.tau * 4.0) * 26.0, math.sin(t * math.tau * 2.0) * 8.0),
        "Wing_R": (0, -math.sin(t * math.tau * 4.0) * 32.0, -math.sin(t * math.tau * 2.0) * 8.0),
        "Leg_L": (math.sin(t * math.tau * 2.0) * 48.0, 0, 0),
        "Leg_R": (-math.sin(t * math.tau * 2.0) * 48.0, 0, 0),
        "Tail": (math.sin(t * math.tau * 4.0) * 14.0, math.sin(t * math.tau * 2.0) * 10.0, 0),
    }, {"Body": (0, 0, abs(math.sin(t * math.tau * 2.0)) * 0.065)}))

    make_action("Jump", 24, lambda pb, t, f: key_bones(pb, f, {
        "Body": (-12.0, 0, math.sin(t * math.tau * 4.0) * 7.0),
        "Wing_L": (0, 18.0 + math.sin(t * math.tau * 4.0) * 28.0, 0),
        "Wing_R": (0, -18.0 - math.sin(t * math.tau * 4.0) * 28.0, 0),
        "Leg_L": (-40.0 + math.sin(t * math.tau * 4.0) * 14.0, 0, 12.0),
        "Leg_R": (-32.0 - math.sin(t * math.tau * 4.0) * 14.0, 0, -12.0),
        "Tail": (-22.0, math.sin(t * math.tau * 4.0) * 12.0, 0),
    }))

    # Round 34: Joyful Ghibli Chicken Emote_Dance (rhythmic side-to-side waddle bounce, alternating wing flaps & tail wag!)
    make_action("Emote_Dance", 36, lambda pb, t, f: key_bones(pb, f, {
        "Body": (-6.0 + abs(math.sin(t * math.tau * 2.0)) * 8.0, math.sin(t * math.tau * 2.0) * 18.0, math.sin(t * math.tau * 2.0) * 16.0),
        "Wing_L": (math.sin(t * math.tau * 2.0) * 16.0, 26.0 + math.sin(t * math.tau * 4.0) * 24.0, math.sin(t * math.tau * 2.0) * 12.0),
        "Wing_R": (-math.sin(t * math.tau * 2.0) * 16.0, -26.0 + math.sin(t * math.tau * 4.0) * 24.0, -math.sin(t * math.tau * 2.0) * 12.0),
        "Leg_L": (max(0.0, math.sin(t * math.tau * 2.0)) * 34.0, 0, 8.0),
        "Leg_R": (max(0.0, -math.sin(t * math.tau * 2.0)) * 34.0, 0, -8.0),
        "Tail": (-16.0 + math.sin(t * math.tau * 4.0) * 18.0, math.sin(t * math.tau * 2.0) * 22.0, 0),
    }, {"Body": (math.sin(t * math.tau * 2.0) * 0.045, 0.0, abs(math.sin(t * math.tau * 2.0)) * 0.11)}))

    # Round 34: Joyful Ghibli Chicken Emote_HappySpin (excited celebratory 360° hop-twirl with wings flung wide!)
    make_action("Emote_HappySpin", 32, lambda pb, t, f: key_bones(pb, f, {
        "Body": (-14.0 * math.sin(t * math.pi), 0.0, t * 360.0),
        "Wing_L": (12.0 * math.sin(t * math.pi), 34.0 + math.sin(t * math.tau * 3.0) * 20.0, 10.0),
        "Wing_R": (12.0 * math.sin(t * math.pi), -34.0 - math.sin(t * math.tau * 3.0) * 20.0, -10.0),
        "Leg_L": (-36.0 * math.sin(t * math.pi), 0, 14.0 * math.sin(t * math.pi)),
        "Leg_R": (-36.0 * math.sin(t * math.pi), 0, -14.0 * math.sin(t * math.pi)),
        "Tail": (-26.0 * math.sin(t * math.pi), math.sin(t * math.tau * 4.0) * 18.0, 0),
    }, {"Body": (0.0, 0.0, math.sin(t * math.pi) * 0.24)}))

    bpy.ops.object.mode_set(mode="OBJECT")
    mesh_list = [body_joined, wing_l, wing_r, tail_obj] + leg_objs
    gpu_utils.bake_ao_and_wire_gltf(mesh_list, img_name="ChickenRoyal_AO", size=512, samples=16, distance=0.35, multiply_into_albedo=False)

    out_path = os.path.join(OUT_DIR, "chicken_royal.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format="GLB", export_animations=True, export_yup=True)
    print(f"[GHIBLI_ASSETS] Exported chicken_royal.glb ({os.path.getsize(out_path)} bytes)")


# ===========================================================================
# 2. 5 CHICKEN INJURY PROPS (chicken_prop_*.glb)
# ===========================================================================
def _curved_strip(name, mat, length=0.145, width=0.044, thickness=0.011, yaw_deg=0.0, z_lift=0.002, sphere_r=0.38, n_len=12, n_wid=5):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    yaw = math.radians(yaw_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    top_grid, bot_grid = [], []
    for il in range(n_len):
        u = (il / float(n_len - 1)) * 2.0 - 1.0
        end_r = math.sqrt(max(0.08, 1.0 - max(0.0, abs(u) - 0.58) / 0.42 * 0.92)) if abs(u) > 0.58 else 1.0
        lx = u * (length * 0.5)
        t_row, b_row = [], []
        for iw in range(n_wid):
            v = (iw / float(n_wid - 1)) * 2.0 - 1.0
            ly = v * (width * 0.5) * end_r
            px, py = lx * cy - ly * sy, lx * sy + ly * cy
            drop = sphere_r - math.sqrt(max(0.02, sphere_r * sphere_r - (px * px + py * py)))
            eb = (1.0 - 0.35 * v * v) * (0.65 + 0.35 * end_r)
            zb = z_lift - drop
            b_row.append(bm.verts.new((px, py, zb)))
            t_row.append(bm.verts.new((px, py, zb + thickness * eb)))
        top_grid.append(t_row)
        bot_grid.append(b_row)
    for il in range(n_len - 1):
        for iw in range(n_wid - 1):
            bm.faces.new((top_grid[il][iw], top_grid[il + 1][iw], top_grid[il + 1][iw + 1], top_grid[il][iw + 1]))
            bm.faces.new((bot_grid[il][iw], bot_grid[il][iw + 1], bot_grid[il + 1][iw + 1], bot_grid[il + 1][iw]))
    for il in range(n_len - 1):
        bm.faces.new((bot_grid[il][0], top_grid[il][0], top_grid[il + 1][0], bot_grid[il + 1][0]))
        bm.faces.new((top_grid[il][-1], bot_grid[il][-1], bot_grid[il + 1][-1], top_grid[il + 1][-1]))
    for iw in range(n_wid - 1):
        bm.faces.new((bot_grid[0][iw], bot_grid[0][iw + 1], top_grid[0][iw + 1], top_grid[0][iw]))
        bm.faces.new((top_grid[-1][iw], top_grid[-1][iw + 1], bot_grid[-1][iw + 1], bot_grid[-1][iw]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_chicken_injury_props():
    # 1. Cross Bandaid
    clear_scene()
    tan = gmat("Bruise_BandAidTan", (0.95, 0.80, 0.62), roughness=0.72)
    pad = gmat("Bruise_GauzeWhite", (0.98, 0.96, 0.91), roughness=0.80)
    dot = gmat("Bruise_BandAidDot", (0.80, 0.62, 0.44), roughness=0.72)
    parts = [
        _curved_strip("CrossA", tan, 0.142, 0.042, 0.009, 42.0, 0.002),
        _curved_strip("CrossB", tan, 0.142, 0.042, 0.010, -42.0, 0.008),
        _curved_strip("CrossPad", pad, 0.044, 0.036, 0.004, -42.0, 0.017, n_len=6, n_wid=4),
    ]
    for ang_deg, z_off in [(42.0, 0.010), (-42.0, 0.016)]:
        yaw = math.radians(ang_deg)
        for d in (-0.044, 0.044):
            for s in (-0.008, 0.008):
                px, py = d * math.cos(yaw) - s * math.sin(yaw), d * math.sin(yaw) + s * math.cos(yaw)
                drop = 0.38 - math.sqrt(max(0.02, 0.38 * 0.38 - (px * px + py * py)))
                parts.append(add_prim("sphere", f"Dot_{ang_deg}_{d}_{s}", dot, loc=(px, py, z_off - drop), radius=0.0038, segments=8, ring_count=6))
    export_static_glb(parts, "chicken_prop_cross_bandaid.glb", "CrossBandAid", 512, 0.25, join_all=True)

    # 2. Single Bandaid
    clear_scene()
    tan = gmat("Bruise_BandAidPeach", (0.96, 0.82, 0.64), roughness=0.70)
    pad = gmat("Bruise_GauzeWhite", (0.98, 0.96, 0.91), roughness=0.80)
    dot = gmat("Bruise_BandAidDot", (0.80, 0.62, 0.44), roughness=0.72)
    parts = [
        _curved_strip("SingleStrip", tan, 0.148, 0.046, 0.010, 0.0, 0.003),
        _curved_strip("SinglePad", pad, 0.046, 0.038, 0.0045, 0.0, 0.012, n_len=6, n_wid=4),
    ]
    for d in (-0.046, -0.036, 0.036, 0.046):
        for s in (-0.010, 0.0, 0.010):
            drop = 0.38 - math.sqrt(max(0.02, 0.38 * 0.38 - (d * d + s * s)))
            parts.append(add_prim("sphere", f"SDot_{d}_{s}", dot, loc=(d, s, 0.012 - drop), radius=0.0036, segments=8, ring_count=6))
    export_static_glb(parts, "chicken_prop_single_bandaid.glb", "SingleBandAid", 512, 0.25, join_all=True)

    # 3. Cartoon Bump
    clear_scene()
    bump_red = gmat("Bruise_SwollenRed", (0.95, 0.44, 0.48), roughness=0.36, coat=0.30)
    bump_ring = gmat("Bruise_SwollenPlum", (0.76, 0.36, 0.56), roughness=0.52)
    hi_shine = gmat("Bruise_BumpShine", (1.0, 0.88, 0.88), roughness=0.18, emission_srgb=(1.0, 0.72, 0.74), emission_strength=0.45)
    parts = [
        add_prim("sphere", "BumpCollar", bump_ring, loc=(0, 0, 0.002), scale=(0.070, 0.068, 0.028), segments=18, ring_count=12),
        add_prim("sphere", "BumpDome", bump_red, loc=(0, 0, 0.034), scale=(0.052, 0.050, 0.048), segments=20, ring_count=14),
        add_prim("sphere", "BumpHi", hi_shine, loc=(-0.018, -0.016, 0.072), scale=(0.016, 0.012, 0.009), segments=10, ring_count=8),
    ]
    export_static_glb(parts, "chicken_prop_cartoon_bump.glb", "CartoonBump", 512, 0.25, join_all=True)

    # 4. Gauze Patch
    clear_scene()
    gauze = gmat("Bruise_GauzeWhite", (0.98, 0.96, 0.91), roughness=0.80)
    tape = gmat("Bruise_BandAidTan", (0.95, 0.80, 0.62), roughness=0.70)
    tint = gmat("Bruise_TintPink", (0.94, 0.58, 0.64), roughness=0.72)
    parts = [
        _curved_strip("GauzeMain", gauze, 0.105, 0.095, 0.012, 0.0, 0.003, n_len=10, n_wid=9),
        _curved_strip("TapeTop", tape, 0.132, 0.026, 0.007, 18.0, 0.013, n_len=10, n_wid=4),
        _curved_strip("TapeBot", tape, 0.132, 0.026, 0.007, -16.0, 0.014, n_len=10, n_wid=4),
        add_prim("sphere", "GauzeDrop", tint, loc=(0, 0, 0.014), scale=(0.018, 0.015, 0.005), segments=10, ring_count=6),
    ]
    export_static_glb(parts, "chicken_prop_gauze_patch.glb", "GauzePatch", 512, 0.25, join_all=True)

    # 5. Dizzy Stars (PRESERVE DizzyOrbit node!)
    clear_scene()
    star_gold = gmat("Bruise_DizzyGold", (1.0, 0.86, 0.28), roughness=0.26, metallic=0.25, emission_srgb=(1.0, 0.80, 0.22), emission_strength=1.25)
    trail_glow = gmat("Bruise_DizzyTrail", (1.0, 0.84, 0.34), roughness=0.30, metallic=0.12, emission_srgb=(1.0, 0.82, 0.30), emission_strength=0.85)
    orb_r = 0.215
    parts = [add_prim("torus", "DizzyMotionRing", trail_glow, loc=(0, 0, 0), major_radius=orb_r, minor_radius=0.004, major_segments=32, minor_segments=8)]
    for i in range(4):
        ang = math.tau * i / 4.0 + 0.35
        sx, sy, sz = math.cos(ang) * orb_r, math.sin(ang) * orb_r, math.sin(ang * 2.0) * 0.028
        st = add_star(f"DizzyStar_{i}", star_gold, (sx, sy, sz), r_out=0.056 if i % 2 == 0 else 0.044, r_in=0.024, depth=0.022, rot_deg=(16.0, 0.0, math.degrees(ang + math.pi * 0.5)))
        parts.append(st)
        ang_b = ang - 0.38
        parts.append(add_prim("sphere", f"DizzyBead_{i}", trail_glow, loc=(math.cos(ang_b) * orb_r, math.sin(ang_b) * orb_r, sz * 0.5), radius=0.014, segments=10, ring_count=6))
    orbit_obj = join_parts(parts, "DizzyOrbit", pivot=(0, 0, 0))
    root_empty = bpy.data.objects.new("DizzyStars_Root", None)
    link_obj(root_empty)
    orbit_obj.parent = root_empty
    gpu_utils.bake_ao_and_wire_gltf([orbit_obj], img_name="ChickenBruise_DizzyStars_AO", size=512, samples=16, distance=0.25, multiply_into_albedo=False)
    bpy.ops.object.select_all(action="DESELECT")
    root_empty.select_set(True)
    orbit_obj.select_set(True)
    bpy.context.view_layer.objects.active = root_empty
    out_path = os.path.join(OUT_DIR, "chicken_prop_dizzy_stars.glb")
    bpy.ops.export_scene.gltf(filepath=out_path, export_format="GLB", use_selection=True, export_apply=False, export_materials="EXPORT", export_yup=True)
    print(f"[GHIBLI_ASSETS] Exported chicken_prop_dizzy_stars.glb ({os.path.getsize(out_path)} bytes)")


# ===========================================================================
# 3. ALL 18 CHICKEN HATS (chicken_hat_*.glb)
#    All calibrated around Chicken head dome (cz ~ 1.00..1.07, front = -Y)
# ===========================================================================
def _dome_cap(name, mat, cz=1.00, rx=0.26, ry=0.25, rz=0.20, n_seg=26, n_ring=10):
    rings = []
    for ir in range(n_ring):
        phi = (ir / float(n_ring - 1)) * (math.pi * 0.49)
        cp, sp = math.cos(phi), math.sin(phi)
        r_x, r_y = max(0.008, rx * cp), max(0.008, ry * cp)
        z = cz + sp * rz
        rings.append([Vector((math.cos(s * math.tau / n_seg) * r_x, math.sin(s * math.tau / n_seg) * r_y, z)) for s in range(n_seg)])
    return build_loft_rings(name, mat, rings, closed_caps=True)


def build_all_chicken_hats():
    # 1. Wizard Hat
    clear_scene()
    cloth = gmat("ChickHat_Primary_Wiz", (0.24, 0.32, 0.62), roughness=0.74)
    gold = gmat("ChickHat_Gold_Wiz", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.52)
    gem = gmat("ChickHat_Gem_Wiz", (0.98, 0.84, 0.32), roughness=0.20, emission_srgb=(0.98, 0.80, 0.26), emission_strength=1.2)
    cz, by = 1.07, -0.02
    n_seg = 28
    brim_rings = [[Vector((math.cos(s * math.tau / n_seg) * rad, by + math.sin(s * math.tau / n_seg) * rad * 0.96, cz + z_off + 0.02 * math.sin(s * math.tau * 2.0 / n_seg + 0.6) * (rad / 0.36))) for s in range(n_seg)] for rad, z_off in [(0.18, 0.015), (0.26, 0.005), (0.36, -0.018), (0.37, -0.026)]]
    brim = build_loft_rings("WizBrim", cloth, brim_rings, closed_caps=False)
    sol = brim.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.024; sol.offset = 0.0
    bpy.context.view_layer.objects.active = brim; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(brim)
    cone_rings = []
    tip = Vector((0, 0, 0))
    for i in range(14):
        t = i / 13.0
        rad = 0.215 * ((1.0 - t) ** 1.15) + 0.010
        cx, cy = -0.10 * t * t, by + 0.20 * (t ** 2.1)
        z = cz + 0.01 + t * 0.50 - 0.08 * (max(0.0, t - 0.65) ** 1.5)
        tip = Vector((cx, cy, z))
        cone_rings.append([Vector((cx + math.cos(s * math.tau / n_seg) * rad, cy + math.sin(s * math.tau / n_seg) * rad, z)) for s in range(n_seg)])
    parts = [
        brim,
        build_loft_rings("WizCone", cloth, cone_rings, closed_caps=True),
        add_prim("torus", "WizBand", gold, loc=(0, by, cz + 0.045), major_radius=0.222, minor_radius=0.018, major_segments=28, minor_segments=8),
        add_star("WizFrontStar", gem, (0.0, by - 0.225, cz + 0.08), r_out=0.068, r_in=0.028, depth=0.024),
        add_prim("sphere", "WizPom", gold, loc=tip + Vector((-0.01, 0.02, -0.02)), radius=0.046, segments=14, ring_count=10),
    ]
    export_static_glb(parts, "chicken_hat_wizard.glb", "ChickenHatWizard_AO", join_all=True)

    # 2. Knight Helm
    clear_scene()
    metal = gmat("ChickHat_Metal_Knight", (0.74, 0.78, 0.84), roughness=0.38, metallic=0.52)
    gold = gmat("ChickHat_Gold_Knight", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    cloth = gmat("ChickHat_Primary_Knight", (0.28, 0.52, 0.84), roughness=0.68)
    gem = gmat("ChickHat_Gem_Knight", (0.36, 0.86, 0.96), roughness=0.16, emission_srgb=(0.30, 0.80, 0.94), emission_strength=1.1)
    cz = 1.06
    parts = [
        _dome_cap("KnightDome", metal, cz, 0.24, 0.23, 0.24),
        add_prim("torus", "KnightRim", gold, loc=(0, -0.02, cz + 0.018), major_radius=0.242, minor_radius=0.022),
        add_gem("KnightGem", gem, (0, -0.252, cz + 0.048), rx=0.036, ry=0.022, rz=0.046),
        build_loft_tube("KnightPlume", cloth, [(0, -0.10, cz + 0.26), (0, 0.06, cz + 0.38), (0, 0.24, cz + 0.24)], [0.024, 0.056, 0.018], n_seg=10, aspect_y=1.4),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"KnightHorn_{sgn}", gold, [
            (sgn * 0.21, -0.02, cz + 0.10), (sgn * 0.31, -0.05, cz + 0.20), (sgn * 0.34, -0.03, cz + 0.34)
        ], [0.038, 0.026, 0.008], n_seg=10))
    export_static_glb(parts, "chicken_hat_knight.glb", "ChickenHatKnight_AO", join_all=True)

    # 3. Ninja Headband
    clear_scene()
    cloth = gmat("ChickHat_NinjaCloth", (0.22, 0.26, 0.42), roughness=0.72)
    steel = gmat("ChickHat_NinjaSteel", (0.72, 0.76, 0.82), roughness=0.38, metallic=0.50)
    gold = gmat("ChickHat_NinjaGold", (0.90, 0.72, 0.28), roughness=0.34, metallic=0.54)
    gem = gmat("ChickHat_NinjaGem", (0.42, 0.88, 0.94), roughness=0.18, emission_srgb=(0.32, 0.82, 0.92), emission_strength=1.0)
    cz = 0.98
    parts = [
        add_prim("torus", "NinjaBand", cloth, loc=(0, -0.01, cz), major_radius=0.276, minor_radius=0.042, major_segments=28, minor_segments=10),
        add_prim("cube", "NinjaPlate", steel, loc=(0, -0.290, cz + 0.005), scale=(0.175, 0.024, 0.088), bevel=0.010),
        add_gem("NinjaCrest", gem, (0, -0.305, cz + 0.005), rx=0.026, ry=0.014, rz=0.032),
        add_prim("sphere", "NinjaKnot", cloth, loc=(0, 0.285, cz), radius=0.048, segments=12, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"NinjaTail_{sgn}", cloth, [
            (sgn * 0.02, 0.29, cz), (sgn * 0.14, 0.44, cz - 0.04), (sgn * 0.22, 0.60, cz - 0.10)
        ], [0.028, 0.036, 0.014], n_seg=8, aspect_y=0.38))
        parts.append(add_prim("sphere", f"NinjaRivet_{sgn}", gold, loc=(sgn * 0.068, -0.300, cz + 0.005), radius=0.010, segments=8, ring_count=6))
    export_static_glb(parts, "chicken_hat_ninja.glb", "ChickenHatNinja_AO", join_all=True)

    # 4. Pirate Tricorne
    clear_scene()
    velvet = gmat("Pirate_NavyVelvet", (0.20, 0.25, 0.42), roughness=0.72)
    gold = gmat("Pirate_GoldTrim", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    plume = gmat("Pirate_CrimsonPlume", (0.84, 0.28, 0.34), roughness=0.66)
    gem = gmat("Pirate_CyanCrest", (0.38, 0.88, 0.94), roughness=0.18, emission_srgb=(0.30, 0.82, 0.92), emission_strength=1.0)
    cz = 1.02
    brim_r = []
    for ir, (rad, z_off) in enumerate([(0.24, 0.0), (0.38, 0.04), (0.43, 0.11)]):
        ring = []
        for s in range(30):
            a = s * math.tau / 30.0
            tri = 0.05 * math.cos(a * 3.0 + math.pi * 0.5) * (ir / 2.0)
            ring.append(Vector((math.cos(a) * rad, math.sin(a) * rad, cz + z_off + tri)))
        brim_r.append(ring)
    brim = build_loft_rings("PirateBrim", velvet, brim_r, closed_caps=False)
    sol = brim.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.022; sol.offset = 0.0
    bpy.context.view_layer.objects.active = brim; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(brim)
    parts = [
        brim,
        _dome_cap("PirateDome", velvet, cz + 0.02, 0.245, 0.245, 0.18),
        add_prim("torus", "PirateRim", gold, loc=(0, 0, cz + 0.11), major_radius=0.41, minor_radius=0.014, major_segments=30, minor_segments=8),
        add_prim("sphere", "PirateMedallion", gold, loc=(0, -0.255, cz + 0.12), scale=(0.056, 0.020, 0.056), segments=14, ring_count=10),
        add_gem("PirateGem", gem, (0, -0.270, cz + 0.12), rx=0.028, ry=0.014, rz=0.036),
        build_loft_tube("PiratePlume", plume, [(0.16, -0.05, cz + 0.16), (0.28, 0.08, cz + 0.26), (0.36, 0.26, cz + 0.20)], [0.028, 0.056, 0.018], n_seg=10, aspect_y=0.65),
    ]
    export_static_glb(parts, "chicken_hat_pirate.glb", "ChickenHatPirate_AO", join_all=True)

    # 5. Royal Chef Toque
    clear_scene()
    white = gmat("Chef_CrispWhite", (0.97, 0.94, 0.88), roughness=0.76)
    band = gmat("Chef_CrimsonBand", (0.84, 0.30, 0.34), roughness=0.68)
    gold = gmat("Chef_RoyalGold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.52)
    gem = gmat("Chef_StarGem", (0.98, 0.84, 0.36), roughness=0.20, emission_srgb=(0.98, 0.80, 0.30), emission_strength=0.9)
    cz = 0.99
    parts = [
        add_prim("cyl", "ChefBand", band, loc=(0, 0, cz + 0.045), radius=0.262, depth=0.085, vertices=26),
        add_prim("cyl", "ChefCollar", white, loc=(0, 0, cz + 0.145), radius=0.252, depth=0.14, vertices=26),
        add_prim("sphere", "ChefPuffTop", white, loc=(0, 0, cz + 0.275), scale=(0.315, 0.305, 0.145), segments=22, ring_count=12),
        add_star("ChefBadge", gold, (0, -0.265, cz + 0.048), r_out=0.048, r_in=0.022, depth=0.018),
        add_prim("sphere", "ChefGem", gem, loc=(0, -0.274, cz + 0.048), radius=0.018, segments=10, ring_count=6),
    ]
    for i in range(8):
        a = i * math.tau / 8.0
        parts.append(add_prim("sphere", f"ChefPleat_{i}", white, loc=(math.cos(a) * 0.22, math.sin(a) * 0.22, cz + 0.255), radius=0.115, segments=12, ring_count=8))
    export_static_glb(parts, "chicken_hat_chef.glb", "ChickenHatChef_AO", join_all=True)

    # 6. Sakura Flower Crown
    clear_scene()
    vine = gmat("Flower_VineGreen", (0.34, 0.62, 0.36), roughness=0.72)
    leaf = gmat("Flower_LeafBright", (0.46, 0.78, 0.44), roughness=0.66)
    sakura = gmat("Flower_SakuraPink", (0.98, 0.68, 0.78), roughness=0.58)
    cream = gmat("Flower_BlossomCream", (0.99, 0.94, 0.86), roughness=0.58)
    pollen = gmat("Flower_PollenGold", (0.96, 0.78, 0.28), roughness=0.45)
    dew = gmat("Flower_DewCrystal", (0.78, 0.96, 1.0), roughness=0.16, emission_srgb=(0.74, 0.94, 1.0), emission_strength=0.9)
    cz = 0.99
    parts = [add_prim("torus", "FlowerVine", vine, loc=(0, 0, cz + 0.03), major_radius=0.272, minor_radius=0.024, major_segments=28, minor_segments=10)]
    for i in range(8):
        a = i * math.tau / 8.0 - math.pi * 0.5
        fx, fy, fz = math.cos(a) * 0.282, math.sin(a) * 0.282, cz + 0.045 + 0.018 * math.sin(i * 1.7)
        pmat = sakura if i % 2 == 0 else cream
        for p in range(5):
            pa = a + p * math.tau / 5.0
            parts.append(add_prim("sphere", f"FlwPet_{i}_{p}", pmat, loc=(fx + math.cos(pa) * 0.032, fy + math.sin(pa) * 0.032, fz + 0.014), scale=(0.026, 0.026, 0.018), segments=10, ring_count=6))
        parts.append(add_prim("sphere", f"FlwCtr_{i}", pollen, loc=(fx, fy, fz + 0.022), radius=0.018, segments=10, ring_count=6))
        la = a + 0.35
        parts.append(add_prim("sphere", f"FlwLeaf_{i}", leaf, loc=(math.cos(la) * 0.292, math.sin(la) * 0.292, cz + 0.025), scale=(0.044, 0.022, 0.016), rot_deg=(0, 0, math.degrees(la)), segments=10, ring_count=6))
    parts.append(add_prim("sphere", "FlwDew", dew, loc=(0, -0.298, cz + 0.068), radius=0.016, segments=10, ring_count=6))
    export_static_glb(parts, "chicken_hat_flower_crown.glb", "ChickenHatFlower_AO", join_all=True)

    # 7. Cherub Angel Halo
    clear_scene()
    pearl = gmat("Angel_CherubPearl", (0.98, 0.95, 0.90), roughness=0.45)
    gold = gmat("Angel_GoldBand", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.52)
    halo = gmat("Angel_RadiantHalo", (1.0, 0.88, 0.44), roughness=0.20, emission_srgb=(1.0, 0.84, 0.34), emission_strength=1.5)
    sapphire = gmat("Angel_SkySapphire", (0.42, 0.86, 0.96), roughness=0.16, emission_srgb=(0.36, 0.84, 0.96), emission_strength=1.1)
    cz = 0.98
    parts = [
        add_prim("torus", "AngelBand", gold, loc=(0, 0, cz + 0.01), major_radius=0.258, minor_radius=0.018, major_segments=28, minor_segments=8),
        add_prim("torus", "AngelHalo", halo, loc=(0, 0.02, cz + 0.24), rot_deg=(8, 0, 0), major_radius=0.225, minor_radius=0.022, major_segments=32, minor_segments=10),
        add_gem("AngelGem", sapphire, (0, -0.268, cz + 0.025), rx=0.028, ry=0.016, rz=0.036),
    ]
    for sgn in (-1.0, 1.0):
        for k in range(3):
            parts.append(add_prim("sphere", f"AngelWing_{sgn}_{k}", pearl, loc=(sgn * (0.28 + k * 0.04), -0.02 + k * 0.03, cz + 0.06 + k * 0.035), rot_deg=(0, math.radians(-sgn * 25.0), 0), scale=(0.065 - k * 0.01, 0.024, 0.032), segments=10, ring_count=6))
    export_static_glb(parts, "chicken_hat_angel_halo.glb", "ChickenHatAngel_AO", join_all=True)

    # 8. Viking Helm
    clear_scene()
    steel = gmat("Viking_BrushedSteel", (0.62, 0.66, 0.72), roughness=0.44, metallic=0.48)
    gold = gmat("Viking_NordGold", (0.90, 0.72, 0.28), roughness=0.34, metallic=0.52)
    ivory = gmat("Viking_IvoryHorn", (0.96, 0.92, 0.82), roughness=0.50)
    fur = gmat("Viking_CrimsonPlume", (0.82, 0.30, 0.30), roughness=0.72)
    cz = 0.99
    parts = [
        _dome_cap("VikingDome", steel, cz, 0.272, 0.262, 0.215),
        add_prim("torus", "VikingRim", gold, loc=(0, 0, cz + 0.015), major_radius=0.274, minor_radius=0.024, major_segments=28, minor_segments=8),
        add_prim("cube", "VikingNose", gold, loc=(0, -0.278, cz + 0.004), scale=(0.040, 0.022, 0.056), bevel=0.008),
        build_loft_tube("VikingCrest", fur, [(0, -0.10, cz + 0.21), (0, 0.04, cz + 0.29), (0, 0.20, cz + 0.20)], [0.028, 0.048, 0.018], n_seg=10),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"VikingHorn_{sgn}", ivory, [
            (sgn * 0.24, 0.0, cz + 0.09), (sgn * 0.38, -0.02, cz + 0.16), (sgn * 0.44, -0.04, cz + 0.30)
        ], [0.052, 0.036, 0.010], n_seg=12))
    export_static_glb(parts, "chicken_hat_viking_helm.glb", "ChickenHatViking_AO", join_all=True)

    # 9. Pastel Bunny Ears
    clear_scene()
    ivory = gmat("Bunny_PlushIvory", (0.98, 0.95, 0.90), roughness=0.78)
    pink = gmat("Bunny_SakuraPink", (0.98, 0.68, 0.76), roughness=0.68)
    ribbon = gmat("Bunny_RoseRibbon", (0.90, 0.38, 0.52), roughness=0.64)
    gold = gmat("Bunny_StarGold", (0.94, 0.76, 0.30), roughness=0.34, metallic=0.50)
    cz = 0.98
    parts = [
        add_prim("torus", "BunnyBand", ribbon, loc=(0, 0, cz + 0.01), major_radius=0.258, minor_radius=0.024, major_segments=28, minor_segments=8),
        add_star("BunnyStar", gold, (0, -0.268, cz + 0.035), r_out=0.042, r_in=0.018, depth=0.018),
    ]
    for sgn in (-1.0, 1.0):
        flop = 0.0 if sgn < 0 else 0.06
        parts.append(add_prim("sphere", f"BunnyEar_{sgn}", ivory, loc=(sgn * 0.135, 0.02 + flop, cz + 0.24), rot_deg=(12 if sgn > 0 else -5, sgn * 14, 0), scale=(0.068, 0.042, 0.195), segments=16, ring_count=12))
        parts.append(add_prim("sphere", f"BunnyEarIn_{sgn}", pink, loc=(sgn * 0.135, -0.012 + flop, cz + 0.235), rot_deg=(12 if sgn > 0 else -5, sgn * 14, 0), scale=(0.040, 0.022, 0.145), segments=12, ring_count=8))
    export_static_glb(parts, "chicken_hat_bunny_ears.glb", "ChickenHatBunny_AO", join_all=True)

    # 10. Samurai Kabuto
    clear_scene()
    lacquer = gmat("Kabuto_CrimsonLacquer", (0.76, 0.20, 0.24), roughness=0.38, coat=0.30)
    iron = gmat("Kabuto_DarkIron", (0.28, 0.28, 0.34), roughness=0.46, metallic=0.48)
    gold = gmat("Kabuto_ShogunGold", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    ruby = gmat("Kabuto_RubyGem", (0.96, 0.28, 0.34), roughness=0.16, emission_srgb=(0.94, 0.26, 0.30), emission_strength=1.1)
    cz = 0.99
    parts = [
        _dome_cap("KabutoDome", iron, cz, 0.275, 0.265, 0.210),
        add_prim("torus", "KabutoVisorRim", gold, loc=(0, -0.02, cz + 0.01), major_radius=0.278, minor_radius=0.020, major_segments=28, minor_segments=8),
        add_gem("KabutoRuby", ruby, (0, -0.285, cz + 0.075), rx=0.028, ry=0.016, rz=0.036),
        add_prim("torus", "KabutoBackGuard", lacquer, loc=(0, 0.05, cz - 0.03), rot_deg=(-12, 0, 0), scale=(1.08, 1.02, 0.7), major_radius=0.285, minor_radius=0.035, major_segments=24, minor_segments=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"KabutoCrest_{sgn}", gold, [
            (0.0, -0.27, cz + 0.08), (sgn * 0.14, -0.24, cz + 0.20), (sgn * 0.22, -0.18, cz + 0.34)
        ], [0.022, 0.034, 0.008], n_seg=8, aspect_y=0.4))
    export_static_glb(parts, "chicken_hat_samurai_kabuto.glb", "ChickenHatKabuto_AO", join_all=True)

    # 11. Royal Admiral Hat (curved crescent-moon bicorne)
    clear_scene()
    navy = gmat("Admiral_NavyCloth", (0.20, 0.26, 0.44), roughness=0.72)
    gold = gmat("Admiral_RoyalGold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    crimson = gmat("Admiral_CrimsonRibbon", (0.82, 0.26, 0.32), roughness=0.64)
    cream = gmat("Admiral_PlumeCream", (0.98, 0.94, 0.86), roughness=0.72)
    cz = 1.02
    bic_rings = []
    for i in range(15):
        u = (i / 14.0) * 2.0 - 1.0
        bx = u * 0.44
        arch_z = cz + 0.06 + 0.16 * (1.0 - u * u * 0.65)
        w_y = 0.16 * math.sqrt(max(0.08, 1.0 - u * u * 0.85))
        bot_z = cz + 0.01 + 0.04 * (u * u)
        bic_rings.append([Vector((bx, -w_y, bot_z)), Vector((bx, -w_y * 0.45, arch_z)), Vector((bx, w_y * 0.45, arch_z)), Vector((bx, w_y, bot_z))])
    gold_rim_pts = [(u * 0.44, -0.072 * math.sqrt(max(0.08, 1.0 - u * u * 0.85)), cz + 0.06 + 0.16 * (1.0 - u * u * 0.65)) for u in [i / 14.0 * 2.0 - 1.0 for i in range(15)]]
    parts = [
        _dome_cap("AdmiralCrown", navy, cz, 0.255, 0.245, 0.195),
        build_loft_rings("AdmiralBicorn", navy, bic_rings, closed_caps=True),
        build_loft_tube("AdmiralGoldEdge", gold, gold_rim_pts, [0.012] * 15, n_seg=8),
        add_prim("sphere", "AdmiralCockade", crimson, loc=(0, -0.155, cz + 0.13), scale=(0.068, 0.024, 0.068), segments=14, ring_count=10),
        add_prim("sphere", "AdmiralButton", gold, loc=(0, -0.172, cz + 0.13), radius=0.024, segments=10, ring_count=8),
        build_loft_tube("AdmiralPlume", cream, [(0.12, 0.0, cz + 0.21), (0.26, 0.08, cz + 0.30), (0.38, 0.18, cz + 0.24)], [0.030, 0.056, 0.018], n_seg=10),
    ]
    export_static_glb(parts, "chicken_hat_captain_admiral.glb", "ChickenHatAdmiral_AO", join_all=True)

    # 12. Frost Wizard Hat
    clear_scene()
    velvet = gmat("FrostWiz_GlacierVelvet", (0.28, 0.56, 0.86), roughness=0.72)
    fur = gmat("FrostWiz_SnowFur", (0.96, 0.97, 0.99), roughness=0.82)
    silver = gmat("FrostWiz_Silver", (0.82, 0.88, 0.94), roughness=0.34, metallic=0.50)
    ice = gmat("FrostWiz_IceCrystal", (0.58, 0.92, 1.0), roughness=0.14, emission_srgb=(0.44, 0.88, 1.0), emission_strength=1.3)
    cz = 1.04
    parts = [
        add_prim("torus", "FrostFurBrim", fur, loc=(0, 0, cz), scale=(1.0, 1.0, 0.45), major_radius=0.33, minor_radius=0.068, major_segments=28, minor_segments=10),
        add_prim("cone", "FrostCone", velvet, loc=(-0.03, 0.04, cz + 0.24), rot_deg=(12, -10, 0), radius1=0.22, radius2=0.018, depth=0.48, vertices=24),
        add_prim("torus", "FrostSilverBand", silver, loc=(0, 0, cz + 0.05), major_radius=0.215, minor_radius=0.016, major_segments=24, minor_segments=8),
        add_gem("FrostStar", ice, (0, -0.228, cz + 0.075), rx=0.042, ry=0.020, rz=0.056),
        add_prim("sphere", "FrostPom", fur, loc=(-0.08, 0.10, cz + 0.48), radius=0.052, segments=14, ring_count=10),
    ]
    export_static_glb(parts, "chicken_hat_frost_wizard.glb", "ChickenHatFrostWiz_AO", join_all=True)

    # 13. Baby Dragon Plush Hood
    clear_scene()
    jade = gmat("DragHood_JadePlush", (0.38, 0.76, 0.52), roughness=0.78)
    cream = gmat("DragHood_HornCream", (0.96, 0.92, 0.80), roughness=0.64)
    gold = gmat("DragHood_GoldSpine", (0.94, 0.76, 0.30), roughness=0.45)
    amber = gmat("DragHood_AmberEye", (0.98, 0.80, 0.28), roughness=0.20)
    pupil = gmat("DragHood_Pupil", (0.14, 0.10, 0.10), roughness=0.14)
    blush = gmat("DragHood_Blush", (0.98, 0.58, 0.62), roughness=0.66)
    cz = 0.99
    parts = [
        _dome_cap("DragHoodDome", jade, cz, 0.280, 0.270, 0.215),
        add_prim("torus", "DragHoodRim", cream, loc=(0, 0, cz + 0.02), major_radius=0.276, minor_radius=0.032, major_segments=26, minor_segments=10),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("cone", f"DragHorn_{sgn}", cream, loc=(sgn * 0.14, -0.02, cz + 0.24), rot_deg=(-12, sgn * 22, 0), radius1=0.046, radius2=0.010, depth=0.14, vertices=12))
        parts.append(add_prim("sphere", f"DragEye_{sgn}", amber, loc=(sgn * 0.135, -0.205, cz + 0.135), radius=0.044, segments=14, ring_count=10))
        parts.append(add_prim("sphere", f"DragPupil_{sgn}", pupil, loc=(sgn * 0.138, -0.242, cz + 0.135), scale=(0.022, 0.012, 0.028), segments=10, ring_count=8))
        parts.append(add_prim("sphere", f"DragBlush_{sgn}", blush, loc=(sgn * 0.22, -0.15, cz + 0.06), scale=(0.038, 0.022, 0.026), segments=10, ring_count=6))
    for i in range(4):
        parts.append(add_prim("cone", f"DragSpine_{i}", gold, loc=(0, 0.04 + i * 0.075, cz + 0.22 - i * 0.035), rot_deg=(-35 - i * 18, 0, 0), radius1=0.034, radius2=0.008, depth=0.075, vertices=8))
    export_static_glb(parts, "chicken_hat_dragon_hood.glb", "ChickenHatDragHood_AO", join_all=True)

    # 14. Starlight Royal Beret
    clear_scene()
    indigo = gmat("Beret_StarIndigo", (0.24, 0.28, 0.56), roughness=0.74)
    cream = gmat("Beret_CreamBand", (0.96, 0.92, 0.82), roughness=0.68)
    rose = gmat("Beret_RoseRibbon", (0.90, 0.40, 0.52), roughness=0.64)
    gold = gmat("Beret_StarGold", (0.94, 0.78, 0.30), roughness=0.34, metallic=0.52)
    cyan = gmat("Beret_StarCyan", (0.48, 0.90, 0.98), roughness=0.18, emission_srgb=(0.40, 0.86, 0.98), emission_strength=1.1)
    cz = 0.99
    parts = [
        add_prim("torus", "StarBeretBand", cream, loc=(0, 0, cz + 0.025), rot_deg=(0, -10, 0), major_radius=0.268, minor_radius=0.032, major_segments=26, minor_segments=10),
        add_prim("sphere", "StarBeretPuff", indigo, loc=(0.06, 0.02, cz + 0.145), rot_deg=(0, -12, 0), scale=(0.355, 0.340, 0.145), segments=22, ring_count=12),
        add_prim("sphere", "StarBeretStem", rose, loc=(0.09, 0.03, cz + 0.285), radius=0.028, segments=10, ring_count=6),
        add_star("StarBeretPin", gold, (-0.21, -0.185, cz + 0.115), r_out=0.056, r_in=0.024, depth=0.020, rot_deg=(0, 0, 38)),
        add_prim("sphere", "StarBeretGem", cyan, loc=(-0.222, -0.195, cz + 0.115), radius=0.018, segments=10, ring_count=6),
    ]
    export_static_glb(parts, "chicken_hat_star_beret.glb", "ChickenHatStarBeret_AO", join_all=True)

    # 15. Kitsune Spirit Ears
    clear_scene()
    fur = gmat("Kitsune_SnowFur", (0.98, 0.96, 0.92), roughness=0.78)
    crimson = gmat("Kitsune_ShrineCrimson", (0.86, 0.26, 0.30), roughness=0.66)
    pink = gmat("Kitsune_InnerPink", (0.98, 0.68, 0.74), roughness=0.68)
    gold = gmat("Kitsune_BellGold", (0.94, 0.76, 0.28), roughness=0.34, metallic=0.52)
    orb = gmat("Kitsune_SpiritOrb", (0.48, 0.92, 1.0), roughness=0.16, emission_srgb=(0.40, 0.88, 1.0), emission_strength=1.2)
    cz = 0.98
    parts = [
        add_prim("torus", "KitsuneBand", crimson, loc=(0, 0, cz + 0.01), major_radius=0.258, minor_radius=0.024, major_segments=28, minor_segments=8),
        add_prim("sphere", "KitsuneBell", gold, loc=(0, -0.268, cz + 0.022), radius=0.028, segments=12, ring_count=8),
        add_prim("sphere", "KitsuneSpirit", orb, loc=(0, -0.24, cz + 0.16), radius=0.026, segments=10, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"KitEar_{sgn}", fur, loc=(sgn * 0.165, 0.0, cz + 0.21), rot_deg=(-8, sgn * 18, 0), scale=(0.088, 0.058, 0.165), segments=16, ring_count=12))
        parts.append(add_prim("sphere", f"KitEarTip_{sgn}", crimson, loc=(sgn * 0.195, -0.008, cz + 0.31), rot_deg=(-8, sgn * 18, 0), scale=(0.048, 0.038, 0.068), segments=14, ring_count=10))
        parts.append(add_prim("sphere", f"KitEarIn_{sgn}", pink, loc=(sgn * 0.162, -0.034, cz + 0.195), rot_deg=(-8, sgn * 18, 0), scale=(0.054, 0.026, 0.115), segments=12, ring_count=8))
    export_static_glb(parts, "chicken_hat_kitsune_ears.glb", "ChickenHatKitsune_AO", join_all=True)

    # 16. Dragon Knight Helm
    clear_scene()
    silver = gmat("DragHelm_SilverSteel", (0.76, 0.80, 0.86), roughness=0.38, metallic=0.52)
    gold = gmat("DragHelm_RoyalGold", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.56)
    crimson = gmat("DragHelm_PlumeCrimson", (0.84, 0.26, 0.32), roughness=0.66)
    ruby = gmat("DragHelm_RubyGem", (0.98, 0.30, 0.34), roughness=0.16, emission_srgb=(0.94, 0.28, 0.30), emission_strength=1.2)
    cz = 0.99
    parts = [
        _dome_cap("DragHelmDome", silver, cz, 0.270, 0.260, 0.215),
        add_prim("torus", "DragHelmRim", gold, loc=(0, 0, cz + 0.015), major_radius=0.272, minor_radius=0.022, major_segments=28, minor_segments=8),
        add_gem("DragHelmGem", ruby, (0, -0.282, cz + 0.075), rx=0.034, ry=0.018, rz=0.048),
        build_loft_tube("DragHelmPlume", crimson, [(0, -0.06, cz + 0.22), (0, 0.08, cz + 0.36), (0, 0.24, cz + 0.24)], [0.028, 0.062, 0.018], n_seg=10),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"DragHelmWing_{sgn}", gold, [
            (sgn * 0.23, -0.04, cz + 0.09), (sgn * 0.34, 0.02, cz + 0.20), (sgn * 0.39, 0.12, cz + 0.34)
        ], [0.036, 0.046, 0.012], n_seg=8, aspect_y=0.45))
    export_static_glb(parts, "chicken_hat_dragon_helm.glb", "ChickenHatDragHelm_AO", join_all=True)

    # 17. Frog Prince Hood
    clear_scene()
    green = gmat("FrogHood_PastelGreen", (0.44, 0.82, 0.48), roughness=0.72)
    cream = gmat("FrogHood_CreamRim", (0.90, 0.96, 0.78), roughness=0.74)
    ewhite = gmat("FrogHood_EyeWhite", (0.99, 0.98, 0.95), roughness=0.20, coat=0.35)
    epupil = gmat("FrogHood_Pupil", (0.12, 0.10, 0.10), roughness=0.14)
    blush = gmat("FrogHood_Blush", (0.98, 0.58, 0.64), roughness=0.66)
    gold = gmat("FrogHood_PrinceCrown", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    cz = 0.995
    parts = [
        _dome_cap("FrogDome", green, cz + 0.008, 0.282, 0.272, 0.215),
        add_prim("torus", "FrogRim", cream, loc=(0, 0, cz + 0.022), major_radius=0.278, minor_radius=0.032, major_segments=26, minor_segments=10),
        add_prim("cyl", "FrogCrownBase", gold, loc=(0, -0.125, cz + 0.228), radius=0.055, depth=0.040, vertices=12),
    ]
    for sgn in (-1.0, 1.0):
        ex, ey, ez = sgn * 0.148, -0.145, cz + 0.215
        parts.extend([
            add_prim("sphere", f"FrogSock_{sgn}", green, loc=(ex, ey, ez), radius=0.095, segments=16, ring_count=10),
            add_prim("sphere", f"FrogEye_{sgn}", ewhite, loc=(ex, ey - 0.038, ez + 0.008), radius=0.068, segments=14, ring_count=10),
            add_prim("sphere", f"FrogPup_{sgn}", epupil, loc=(ex, ey - 0.090, ez + 0.012), scale=(0.032, 0.018, 0.038), segments=12, ring_count=8),
            add_prim("sphere", f"FrogSpk_{sgn}", ewhite, loc=(ex + sgn * 0.014, ey - 0.104, ez + 0.026), radius=0.012, segments=8, ring_count=6),
            add_prim("sphere", f"FrogBlush_{sgn}", blush, loc=(sgn * 0.235, -0.135, cz + 0.055), scale=(0.042, 0.028, 0.032), segments=10, ring_count=6),
        ])
    for i in range(4):
        ca = math.tau * i / 4.0 + 0.4
        parts.append(add_prim("cone", f"FrogTip_{i}", gold, loc=(math.cos(ca) * 0.044, -0.125 + math.sin(ca) * 0.044, cz + 0.264), radius1=0.016, radius2=0.004, depth=0.040, vertices=8))
    export_static_glb(parts, "chicken_hat_frog_hood.glb", "ChickenHatFrog_AO", join_all=True)

    # 18. Rose Velvet Beret
    clear_scene()
    velvet = gmat("RoseBeret_CrimsonVelvet", (0.82, 0.22, 0.32), roughness=0.72)
    satin = gmat("RoseBeret_SatinBand", (0.28, 0.14, 0.18), roughness=0.52)
    gold = gmat("RoseBeret_StemGold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.52)
    rose = gmat("RoseBeret_RoseBloom", (0.98, 0.48, 0.60), roughness=0.56)
    leaf = gmat("RoseBeret_JadeLeaf", (0.34, 0.72, 0.44), roughness=0.62)
    cz = 0.995
    rx, ry, rz = -0.225, -0.185, cz + 0.108
    parts = [
        add_prim("torus", "RoseBand", satin, loc=(0, 0, cz + 0.025), rot_deg=(0, -10, 0), major_radius=0.268, minor_radius=0.032, major_segments=26, minor_segments=10),
        add_prim("sphere", "RoseBeretPuff", velvet, loc=(0.06, 0.02, cz + 0.145), rot_deg=(0, -12, 0), scale=(0.355, 0.340, 0.145), segments=22, ring_count=12),
        add_prim("sphere", "RoseBeretStem", gold, loc=(0.09, 0.03, cz + 0.285), radius=0.024, segments=10, ring_count=6),
        add_prim("sphere", "RoseBroochBase", gold, loc=(rx, ry, rz), radius=0.044, segments=10, ring_count=6),
        add_prim("sphere", "RoseCore", velvet, loc=(rx - 0.014, ry - 0.028, rz), radius=0.024, segments=10, ring_count=6),
    ]
    for i in range(5):
        a = math.tau * i / 5.0
        parts.append(add_prim("sphere", f"RosePet_{i}", rose, loc=(rx + math.cos(a) * 0.034 - 0.012, ry - 0.020, rz + math.sin(a) * 0.034), scale=(0.034, 0.022, 0.034), segments=10, ring_count=6))
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"RoseLeaf_{sgn}", leaf, loc=(rx + 0.01, ry - 0.008 + sgn * 0.035, rz - 0.022), rot_deg=(0, sgn * 32, 0), scale=(0.018, 0.038, 0.024), segments=10, ring_count=6))
    export_static_glb(parts, "chicken_hat_rose_beret.glb", "ChickenHatRoseBeret_AO", join_all=True)


# ===========================================================================
# 4. ALL 8 WEAPONS (weapon_*.glb) — Grip origin (0,0,0), exact muzzle alignment
# ===========================================================================
def _crescent_blade(name, side, mat):
    bm = bmesh.new()
    rows_n = 11
    grid = []
    profile_specs = [(-0.04, 0.022), (0.28, 0.024), (0.66, 0.015), (1.00, 0.003)]
    for ir in range(rows_n):
        v = ir / float(rows_n - 1)
        t = (v - 0.5) * 2.0
        in_z = 0.80 + t * 0.095
        out_z = 0.80 + t * 0.255 + (0.045 if abs(t) > 0.72 else 0.0)
        reach = 0.28 + 0.095 * (1.0 - t * t * 0.55) + (0.055 if abs(t) > 0.80 else 0.0)
        z_mid = (in_z * 0.45 + out_z * 0.55) + 0.015 * t
        sec = []
        for u, ht in profile_specs:
            px = side * (0.06 + u * reach)
            pz = in_z + (z_mid - in_z) * min(1.0, u * 1.4) if u < 0.5 else z_mid + (out_z - z_mid) * ((u - 0.5) * 2.0)
            sec.append((px, -ht, pz))
        for u, ht in reversed(profile_specs[1:-1]):
            px = side * (0.06 + u * reach)
            pz = in_z + (z_mid - in_z) * min(1.0, u * 1.4) if u < 0.5 else z_mid + (out_z - z_mid) * ((u - 0.5) * 2.0)
            sec.append((px, ht, pz))
        sec.append((side * 0.045, 0.022, in_z))
        grid.append([bm.verts.new(pt) for pt in sec])
    m = len(grid[0])
    for ir in range(rows_n - 1):
        for j in range(m):
            nj = (j + 1) % m
            f = bm.faces.new((grid[ir][j], grid[ir][nj], grid[ir + 1][nj], grid[ir + 1][j]))
            f.smooth = True
    bm.faces.new(list(reversed(grid[0]))).smooth = True
    bm.faces.new(grid[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    obj.data.materials.append(mat)
    return obj


def _curved_bow_limb(name, sign_z, mat):
    bm = bmesh.new()
    steps = 14
    rings = []
    for i in range(steps + 1):
        t = i / float(steps)
        z = sign_z * (0.10 + t * 0.58)
        y = 0.01 + 0.25 * math.pow(t, 1.35) - 0.065 * math.sin(t * math.pi * 1.15)
        if t > 0.78:
            y += (t - 0.78) * 0.30
        rx, ry = 0.024 * (1.0 - 0.58 * t), 0.030 * (1.0 - 0.52 * t)
        pts = [(0, y - ry, z), (rx * 0.78, y - ry * 0.65, z), (rx, y, z), (rx * 0.78, y + ry * 0.65, z), (0, y + ry, z), (-rx * 0.78, y + ry * 0.65, z), (-rx, y, z), (-rx * 0.78, y - ry * 0.65, z)]
        rings.append([bm.verts.new(p) for p in pts])
    m = len(rings[0])
    for i in range(steps):
        for j in range(m):
            nj = (j + 1) % m
            f = bm.faces.new((rings[i][j], rings[i][nj], rings[i + 1][nj], rings[i + 1][j]))
            f.smooth = True
    bm.faces.new(list(reversed(rings[0]))).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    obj.data.materials.append(mat)
    return obj


def build_all_weapons():
    # 1. weapon_axe.glb (carved cherrywood + satin iron + burnished brass + hearth rune)
    clear_scene()
    wood = gmat("Wood_Dark", (0.44, 0.22, 0.14), roughness=0.68)
    leather = gmat("Grip_Leather", (0.36, 0.20, 0.12), roughness=0.72)
    gold = gmat("Gold_Trim", (0.90, 0.72, 0.28), roughness=0.34, metallic=0.54)
    steel_dark = gmat("Steel_Dark", (0.34, 0.38, 0.44), roughness=0.44, metallic=0.52)
    steel = gmat("Steel_Blade", (0.76, 0.80, 0.86), roughness=0.30, metallic=0.60)
    rune = gmat("Axe_Rune", (0.98, 0.58, 0.22), roughness=0.20, emission_srgb=(0.98, 0.52, 0.18), emission_strength=1.8)
    parts = [
        add_prim("cyl", "AxeShaft", wood, loc=(0, 0, 0.38), radius=0.030, depth=1.18, vertices=14),
        add_prim("cyl", "AxeGrip", leather, loc=(0, 0, 0.08), radius=0.035, depth=0.28, vertices=14),
        add_prim("sphere", "AxePommel", gold, loc=(0, 0, -0.19), scale=(0.052, 0.052, 0.058), segments=14, ring_count=10),
        add_gem("AxePomGem", rune, (0, 0, -0.25), rx=0.028, ry=0.028, rz=0.046),
        add_prim("cube", "AxeHousing", steel_dark, loc=(0, 0, 0.80), scale=(0.14, 0.105, 0.22), bevel=0.018),
        add_prim("cube", "AxeBezel", gold, loc=(0, 0, 0.80), scale=(0.155, 0.072, 0.16), bevel=0.012),
        add_prim("cone", "AxeSpike", steel, loc=(0, 0, 1.03), radius1=0.048, radius2=0.008, depth=0.24, vertices=10),
        add_prim("cyl", "AxeSpikeCollar", gold, loc=(0, 0, 0.92), radius=0.054, depth=0.045, vertices=12),
        _crescent_blade("BladeL", -1.0, steel),
        _crescent_blade("BladeR", 1.0, steel),
        add_gem("AxeRuneFront", rune, (0, -0.056, 0.80), rx=0.052, ry=0.024, rz=0.068),
        add_gem("AxeRuneBack", rune, (0, 0.056, 0.80), rx=0.052, ry=0.024, rz=0.068),
    ]
    for cz in (-0.08, 0.22, 0.56, 0.68):
        parts.append(add_prim("torus", f"AxeCol_{cz:.2f}", gold, loc=(0, 0, cz), major_radius=0.035, minor_radius=0.009))
    for sx in (-1.0, 1.0):
        parts.append(add_prim("cube", f"AxeFilT_{sx}", gold, loc=(sx * 0.14, 0, 0.90), rot_deg=(0, sx * -22, 0), scale=(0.12, 0.052, 0.032), bevel=0.008))
        parts.append(add_prim("cube", f"AxeFilB_{sx}", gold, loc=(sx * 0.14, 0, 0.70), rot_deg=(0, sx * 22, 0), scale=(0.12, 0.052, 0.032), bevel=0.008))
    export_static_glb(parts, "weapon_axe.glb", "WeaponAxe_AO", 512, 0.22, mul_ao=False)

    # 2. weapon_staff.glb (gnarled storybook walnut + brass fern-scroll + Calcifer amber crystal)
    clear_scene()
    st_wood = gmat("Staff_Wood", (0.36, 0.22, 0.18), roughness=0.68)
    gold = gmat("Staff_Gold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    mana = gmat("Staff_Mana", (0.38, 0.88, 0.96), roughness=0.16, emission_srgb=(0.32, 0.84, 0.94), emission_strength=1.8)
    orb = gmat("Staff_Orb", (1.0, 0.62, 0.22), roughness=0.14, emission_srgb=(1.0, 0.54, 0.16), emission_strength=2.6)
    parts = [
        add_prim("cyl", "StaffPole", st_wood, loc=(0, 0, 0.40), radius=0.025, depth=1.24, vertices=14),
        add_prim("cyl", "StaffGrip", gold, loc=(0, 0, 0.08), radius=0.032, depth=0.26, vertices=14),
        add_prim("cone", "StaffBot", gold, loc=(0, 0, -0.26), rot_deg=(180, 0, 0), radius1=0.038, radius2=0.008, depth=0.14, vertices=10),
        add_gem("StaffBotGem", mana, (0, 0, -0.34), rx=0.022, ry=0.022, rz=0.036),
        add_prim("cone", "StaffFerrule", gold, loc=(0, 0, 1.04), radius1=0.028, radius2=0.068, depth=0.14, vertices=12),
        add_prim("torus", "StaffHalo", gold, loc=(0, 0, 1.24), rot_deg=(68, 20, 0), major_radius=0.145, minor_radius=0.013),
        add_gem("StaffCore", orb, (0, 0, 1.24), rx=0.082, ry=0.082, rz=0.125),
    ]
    for gz in (-0.04, 0.08, 0.20, 0.90):
        parts.append(add_prim("torus", f"StaffRing_{gz:.2f}", gold, loc=(0, 0, gz), major_radius=0.034, minor_radius=0.008))
    for i in range(4):
        rad = math.radians(45 + i * 90)
        parts.append(add_prim("cone", f"StaffProng_{i}", gold, loc=(math.cos(rad) * 0.095, math.sin(rad) * 0.095, 1.21), rot_deg=(math.sin(rad) * -22, math.cos(rad) * 22, 0), radius1=0.026, radius2=0.006, depth=0.26, vertices=8))
        parts.append(add_gem(f"StaffMana_{i}", mana, (math.cos(rad) * 0.072, math.sin(rad) * 0.072, 1.11), rx=0.018, ry=0.018, rz=0.042, rot_deg=(math.sin(rad) * -28, math.cos(rad) * 28, 0)))
    export_static_glb(parts, "weapon_staff.glb", "WeaponStaff_AO", 512, 0.22, mul_ao=False)

    # 3. weapon_sniper.glb (carved walnut stock + blued iron + brass scope + emerald vial)
    clear_scene()
    stock = gmat("Rifle_Stock", (0.44, 0.22, 0.14), roughness=0.66)
    body = gmat("Rifle_Body", (0.26, 0.28, 0.34), roughness=0.44, metallic=0.50)
    gold = gmat("Rifle_Gold", (0.90, 0.72, 0.28), roughness=0.34, metallic=0.54)
    steel = gmat("Rifle_Steel", (0.58, 0.64, 0.70), roughness=0.34, metallic=0.56)
    venom = gmat("Rifle_Venom", (0.36, 0.90, 0.56), roughness=0.18, emission_srgb=(0.30, 0.88, 0.50), emission_strength=2.0)
    parts = [
        add_prim("cube", "StockMain", stock, loc=(0, 0.25, 0.01), scale=(0.056, 0.34, 0.105), bevel=0.016),
        add_prim("cube", "CheekRiser", body, loc=(0, 0.23, 0.075), scale=(0.048, 0.16, 0.035), bevel=0.008),
        add_prim("cube", "Buttpad", gold, loc=(0, 0.425, 0.01), scale=(0.060, 0.028, 0.115), bevel=0.006),
        add_prim("cube", "PistolGrip", body, loc=(0, 0.01, -0.055), rot_deg=(20, 0, 0), scale=(0.044, 0.060, 0.13), bevel=0.010),
        add_prim("cube", "TriggerGuard", gold, loc=(0, -0.06, -0.040), scale=(0.022, 0.075, 0.035), bevel=0.005),
        add_prim("cube", "Receiver", body, loc=(0, -0.10, 0.045), scale=(0.072, 0.38, 0.105), bevel=0.014),
        add_prim("cube", "TopRail", gold, loc=(0, -0.12, 0.104), scale=(0.044, 0.34, 0.020), bevel=0.004),
        add_prim("cube", "Foregrip", stock, loc=(0, -0.32, 0.015), scale=(0.058, 0.16, 0.068), bevel=0.012),
        add_prim("cyl", "BarrelMain", steel, loc=(0, -0.60, 0.062), rot_deg=(90, 0, 0), radius=0.020, depth=0.66, vertices=16),
        add_prim("cyl", "BarrelShroud", body, loc=(0, -0.38, 0.062), rot_deg=(90, 0, 0), radius=0.028, depth=0.22, vertices=14),
        add_prim("cyl", "MuzzleCollar", gold, loc=(0, -0.88, 0.062), rot_deg=(90, 0, 0), radius=0.027, depth=0.04, vertices=14),
        add_prim("cube", "MuzzleBrake", gold, loc=(0, -0.945, 0.062), scale=(0.044, 0.085, 0.044), bevel=0.008),
        add_prim("cyl", "ScopeRingR", gold, loc=(0, -0.04, 0.132), rot_deg=(90, 0, 0), radius=0.022, depth=0.025, vertices=12),
        add_prim("cyl", "ScopeRingF", gold, loc=(0, -0.22, 0.132), rot_deg=(90, 0, 0), radius=0.022, depth=0.025, vertices=12),
        add_prim("cyl", "ScopeTube", body, loc=(0, -0.13, 0.150), rot_deg=(90, 0, 0), radius=0.025, depth=0.32, vertices=16),
        add_prim("cone", "ScopeBell", body, loc=(0, -0.315, 0.150), rot_deg=(90, 0, 0), radius1=0.036, radius2=0.025, depth=0.075, vertices=16),
        add_prim("cyl", "ScopeEye", gold, loc=(0, 0.04, 0.150), rot_deg=(90, 0, 0), radius=0.030, depth=0.055, vertices=16),
        add_prim("cyl", "ScopeLensF", venom, loc=(0, -0.352, 0.150), rot_deg=(90, 0, 0), radius=0.028, depth=0.015, vertices=14),
        add_prim("cyl", "ScopeLensR", venom, loc=(0, 0.068, 0.150), rot_deg=(90, 0, 0), radius=0.022, depth=0.012, vertices=14),
        add_prim("cyl", "VenomVial", venom, loc=(0.052, -0.12, 0.045), rot_deg=(90, 0, 0), radius=0.022, depth=0.18, vertices=14),
        add_prim("cyl", "VialCapF", gold, loc=(0.052, -0.215, 0.045), rot_deg=(90, 0, 0), radius=0.026, depth=0.024, vertices=12),
        add_prim("cyl", "VialCapR", gold, loc=(0.052, -0.025, 0.045), rot_deg=(90, 0, 0), radius=0.026, depth=0.024, vertices=12),
    ]
    export_static_glb(parts, "weapon_sniper.glb", "WeaponSniper_AO", 512, 0.22, mul_ao=False)

    # 4. weapon_bow.glb (yew recurve bow + brass guard + sky-spirit string + feathered arrow)
    clear_scene()
    bow_wood = gmat("Bow_Wood", (0.46, 0.26, 0.14), roughness=0.64)
    gold = gmat("Bow_Gold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    energy = gmat("Bow_Energy", (0.42, 0.90, 0.96), roughness=0.16, emission_srgb=(0.36, 0.88, 0.96), emission_strength=2.0)
    ashaft = gmat("Arrow_Shaft", (0.92, 0.90, 0.80), roughness=0.45, emission_srgb=(0.45, 0.84, 0.92), emission_strength=1.2)
    parts = [
        add_prim("cyl", "BowGrip", gold, loc=(0, 0, 0), radius=0.028, depth=0.22, vertices=14),
        add_prim("cube", "ArrowGuard", gold, loc=(0, -0.055, 0.02), scale=(0.038, 0.075, 0.15), bevel=0.010),
        add_prim("torus", "BowColT", gold, loc=(0, 0, 0.09), major_radius=0.032, minor_radius=0.008),
        add_prim("torus", "BowColB", gold, loc=(0, 0, -0.09), major_radius=0.032, minor_radius=0.008),
        _curved_bow_limb("LimbTop", 1.0, bow_wood),
        _curved_bow_limb("LimbBot", -1.0, bow_wood),
        add_prim("cone", "TipWingT", gold, loc=(0, 0.28, 0.67), rot_deg=(-48, 0, 0), radius1=0.024, radius2=0.005, depth=0.13, vertices=8),
        add_prim("cone", "TipWingB", gold, loc=(0, 0.28, -0.67), rot_deg=(48, 0, 0), radius1=0.024, radius2=0.005, depth=0.13, vertices=8),
        add_gem("TipGemT", energy, (0, 0.26, 0.685), rx=0.024, ry=0.024, rz=0.042, rot_deg=(20, 0, 0)),
        add_gem("TipGemB", energy, (0, 0.26, -0.685), rx=0.024, ry=0.024, rz=0.042, rot_deg=(-20, 0, 0)),
        add_prim("cyl", "BowString", energy, loc=(0, 0.26, 0), radius=0.006, depth=1.35, vertices=8),
        add_prim("cyl", "ArrowShaft", ashaft, loc=(0.026, -0.08, 0.015), rot_deg=(90, 0, 0), radius=0.009, depth=0.68, vertices=10),
        add_gem("ArrowHead", energy, (0.026, -0.45, 0.015), rx=0.024, ry=0.024, rz=0.055, rot_deg=(90, 0, 0), sides=4),
        add_prim("cube", "ArrowFletch", energy, loc=(0.026, 0.21, 0.015), scale=(0.042, 0.09, 0.006), bevel=0.001),
    ]
    export_static_glb(parts, "weapon_bow.glb", "WeaponBow_AO", 512, 0.22, mul_ao=False)

    # 5. weapon_mythic_axe.glb (Dragonlord Storybook Greataxe)
    clear_scene()
    slate = gmat("MythAxe_Obsidian", (0.24, 0.24, 0.32), roughness=0.40, metallic=0.52)
    gold = gmat("MythAxe_RoyalGold", (0.94, 0.76, 0.28), roughness=0.30, metallic=0.58)
    leather = gmat("MythAxe_Grip", (0.42, 0.18, 0.16), roughness=0.68)
    molten = gmat("MythAxe_MoltenGlow", (1.0, 0.56, 0.20), roughness=0.16, emission_srgb=(1.0, 0.48, 0.14), emission_strength=2.8)
    parts = [
        add_prim("cyl", "MAxeShaft", slate, loc=(0, 0, 0.42), radius=0.028, depth=1.42, vertices=14),
        add_prim("cyl", "MAxeGrip", leather, loc=(0, 0, 0.02), radius=0.034, depth=0.38, vertices=14),
        add_prim("cone", "MAxePom", gold, loc=(0, 0, -0.30), rot_deg=(180, 0, 0), radius1=0.052, radius2=0.015, depth=0.10, vertices=8),
        add_gem("MAxePomGem", molten, (0, 0, -0.36), rx=0.034, ry=0.034, rz=0.055),
        add_prim("torus", "MAxeCoreRing", gold, loc=(0, 0, 0.84), rot_deg=(90, 0, 0), major_radius=0.115, minor_radius=0.024),
        add_gem("MAxeCore", molten, (0, 0, 0.84), rx=0.065, ry=0.055, rz=0.095),
        add_prim("cone", "MAxePike", gold, loc=(0, 0, 1.15), radius1=0.058, radius2=0.008, depth=0.28, vertices=8),
    ]
    for gz in (-0.18, -0.06, 0.08, 0.22, 0.56):
        parts.append(add_prim("torus", f"MAxeRing_{gz:.2f}", gold, loc=(0, 0, gz), major_radius=0.038, minor_radius=0.011))
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        blade_rings = []
        edge_rings = []
        for k in range(12):
            t = k / 11.0
            xb = side * (0.09 + 0.36 * t)
            hh = 0.08 + 0.26 * (t ** 0.85)
            zc = 0.84 + 0.04 * math.sin(t * math.pi)
            ty = 0.038 * (1.0 - 0.72 * t) + 0.006
            blade_rings.append([Vector((xb, 0, zc + hh)), Vector((xb, ty, zc + hh * 0.45)), Vector((xb, ty, zc - hh * 0.45)), Vector((xb, 0, zc - hh)), Vector((xb, -ty, zc - hh * 0.45)), Vector((xb, -ty, zc + hh * 0.45))])
        parts.append(build_loft_rings(f"MAxeBlade_{tag}", slate, blade_rings))
        for k in range(11):
            ang = (k / 10.0 - 0.5) * math.pi * 0.92
            ex, ez = side * (0.42 + 0.085 * math.cos(ang)), 0.84 + 0.36 * math.sin(ang)
            r = 0.015 * math.cos(ang * 0.65) + 0.006
            edge_rings.append([Vector((ex + side * math.cos(s * math.tau / 6.0) * r, math.sin(s * math.tau / 6.0) * r * 0.65, ez)) for s in range(6)])
        parts.append(build_loft_rings(f"MAxeEdge_{tag}", molten, edge_rings))
        parts.append(add_prim("cone", f"MAxeHornT_{tag}", gold, loc=(side * 0.16, 0, 1.02), rot_deg=(0, side * 48, 0), radius1=0.032, radius2=0.008, depth=0.22, vertices=8))
        parts.append(add_prim("cone", f"MAxeHornB_{tag}", gold, loc=(side * 0.16, 0, 0.66), rot_deg=(0, side * 132, 0), radius1=0.030, radius2=0.008, depth=0.20, vertices=8))
    export_static_glb(parts, "weapon_mythic_axe.glb", "MythicAxe_AO", 512, 0.22, mul_ao=False)

    # 6. weapon_mythic_staff.glb (Astral Moonstaff — Laputa Sky Crystal & Crescent)
    clear_scene()
    pearl = gmat("MythStaff_Pearl", (0.94, 0.92, 0.86), roughness=0.46)
    gold = gmat("MythStaff_AstralGold", (0.94, 0.78, 0.28), roughness=0.30, metallic=0.58)
    sapphire = gmat("MythStaff_DeepBlue", (0.24, 0.44, 0.78), roughness=0.46, metallic=0.30)
    astral = gmat("MythStaff_StarGlow", (0.38, 0.90, 1.0), roughness=0.14, emission_srgb=(0.32, 0.88, 1.0), emission_strength=2.8)
    violet = gmat("MythStaff_VoidGlow", (0.76, 0.56, 0.98), roughness=0.16, emission_srgb=(0.72, 0.52, 0.96), emission_strength=2.4)
    cres_rings = []
    for k in range(17):
        t = k / 16.0
        ang = math.radians(-128.0) + t * math.radians(256.0)
        cx, cz = math.sin(ang) * 0.205, 1.22 - math.cos(ang) * 0.205
        rt = 0.028 * math.sin(max(0.08, t) * math.pi) + 0.007
        cres_rings.append([Vector((cx + math.cos(s * math.tau / 8.0) * rt * 0.85, math.sin(s * math.tau / 8.0) * rt, cz + math.cos(s * math.tau / 8.0) * rt * 0.4)) for s in range(8)])
    parts = [
        add_prim("cyl", "MStaffShaft", pearl, loc=(0, 0, 0.34), radius=0.024, depth=1.34, vertices=16),
        add_prim("cyl", "MStaffGrip", sapphire, loc=(0, 0, 0), radius=0.029, depth=0.34, vertices=16),
        add_gem("MStaffPom", violet, (0, 0, -0.36), rx=0.030, ry=0.030, rz=0.065),
        build_loft_rings("MStaffCres", gold, cres_rings),
        add_gem("MStaffCore", astral, (0, 0, 1.22), rx=0.068, ry=0.068, rz=0.115),
        add_prim("torus", "MStaffAstro1", gold, loc=(0, 0, 1.22), rot_deg=(65, 25, 0), major_radius=0.145, minor_radius=0.011),
        add_prim("torus", "MStaffAstro2", astral, loc=(0, 0, 1.22), rot_deg=(-60, -28, 0), major_radius=0.118, minor_radius=0.009),
    ]
    for gz in (-0.18, 0.18, 0.62, 0.96):
        parts.append(add_prim("torus", f"MStaffRing_{gz:.2f}", gold, loc=(0, 0, gz), major_radius=0.036, minor_radius=0.011))
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        parts.append(add_gem(f"MStaffShard_{i}", violet if i % 2 == 0 else astral, (math.cos(a) * 0.16, math.sin(a) * 0.05, 1.22 + math.sin(a) * 0.15), rx=0.018, ry=0.018, rz=0.038))
    export_static_glb(parts, "weapon_mythic_staff.glb", "MythicStaff_AO", 512, 0.22, mul_ao=False)

    # 7. weapon_mythic_sniper.glb (Voidstalker Magitek Rail-Rifle)
    clear_scene()
    obsidian = gmat("MythSnp_Obsidian", (0.22, 0.22, 0.34), roughness=0.40, metallic=0.52)
    gold = gmat("MythSnp_Gold", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.56)
    void_g = gmat("MythSnp_VoidGlow", (0.76, 0.54, 0.98), roughness=0.14, emission_srgb=(0.74, 0.48, 0.98), emission_strength=2.8)
    cyan_g = gmat("MythSnp_OpticGlow", (0.38, 0.90, 0.98), roughness=0.14, emission_srgb=(0.34, 0.88, 0.98), emission_strength=2.5)
    parts = [
        add_prim("cube", "MSnpRec", obsidian, loc=(0, -0.10, 0.04), scale=(0.072, 0.46, 0.110), bevel=0.016),
        add_prim("cube", "MSnpStock", obsidian, loc=(0, 0.24, 0.01), scale=(0.056, 0.36, 0.095), bevel=0.014),
        add_prim("cube", "MSnpStockG", gold, loc=(0, 0.41, 0.00), scale=(0.062, 0.045, 0.132), bevel=0.008),
        add_prim("cube", "MSnpGrip", obsidian, loc=(0, 0.04, -0.06), rot_deg=(22, 0, 0), scale=(0.046, 0.056, 0.130), bevel=0.010),
        add_prim("cube", "MSnpMag", gold, loc=(0, -0.14, -0.05), rot_deg=(-12, 0, 0), scale=(0.044, 0.064, 0.120), bevel=0.008),
        add_prim("cyl", "MSnpCore", void_g, loc=(0, -0.58, 0.044), rot_deg=(90, 0, 0), radius=0.016, depth=0.72, vertices=12),
        add_prim("cyl", "MSnpScope", obsidian, loc=(0, -0.10, 0.138), rot_deg=(90, 0, 0), radius=0.026, depth=0.28, vertices=14),
        add_prim("torus", "MSnpScopeRing", gold, loc=(0, -0.24, 0.138), rot_deg=(90, 0, 0), major_radius=0.030, minor_radius=0.008),
        add_prim("cyl", "MSnpScopeLens", cyan_g, loc=(0, -0.24, 0.138), rot_deg=(90, 0, 0), radius=0.022, depth=0.012, vertices=14),
        add_prim("cube", "MSnpMount1", gold, loc=(0, -0.04, 0.105), scale=(0.032, 0.032, 0.052), bevel=0.004),
        add_prim("cube", "MSnpMount2", gold, loc=(0, -0.17, 0.105), scale=(0.032, 0.032, 0.052), bevel=0.004),
    ]
    for rz in (0.072, 0.016):
        parts.append(add_prim("cube", f"MSnpRail_{rz:.3f}", obsidian, loc=(0, -0.62, rz), scale=(0.040, 0.76, 0.028), bevel=0.006))
        parts.append(add_prim("cube", f"MSnpRailG_{rz:.3f}", gold, loc=(0, -0.62, rz + (0.014 if rz > 0.04 else -0.014)), scale=(0.032, 0.72, 0.010), bevel=0.002))
    for side in (-1.0, 1.0):
        parts.append(add_prim("cone", f"MSnpFang_{side}", gold, loc=(side * 0.032, -0.98, 0.044), rot_deg=(-90, 0, 0), radius1=0.018, radius2=0.004, depth=0.16, vertices=8))
        parts.append(add_prim("cube", f"MSnpFin_{side}", gold, loc=(side * 0.046, -0.38, 0.044), rot_deg=(0, 0, side * 14), scale=(0.036, 0.28, 0.016), bevel=0.004))
    export_static_glb(parts, "weapon_mythic_sniper.glb", "MythicSniper_AO", 512, 0.22, mul_ao=False)

    # 8. weapon_mythic_bow.glb (Celestial Sylvan Phoenix Bow — centered at exact (0,0,0) hand grip!)
    clear_scene()
    gold = gmat("MythBow_Gold", (0.94, 0.78, 0.28), roughness=0.30, metallic=0.58)
    emerald = gmat("MythBow_Emerald", (0.28, 0.74, 0.50), roughness=0.46, metallic=0.25)
    ivory = gmat("MythBow_Ivory", (0.96, 0.92, 0.84), roughness=0.52)
    star = gmat("MythBow_StarGlow", (0.44, 0.96, 0.76), roughness=0.14, emission_srgb=(0.36, 0.94, 0.72), emission_strength=2.8)
    bow_rings = []
    for k in range(25):
        u = (k / 24.0 - 0.5) * 2.0
        z = u * 0.74
        y = 0.26 * (abs(u) ** 1.65) - 0.045 * math.sin(abs(u) * math.pi)
        rx = 0.024 * (1.0 - 0.55 * abs(u)) + 0.008
        ry = 0.036 * (1.0 - 0.55 * abs(u)) + 0.010
        bow_rings.append([Vector((math.cos(s * math.tau / 8.0) * rx, y + math.sin(s * math.tau / 8.0) * ry, z)) for s in range(8)])
    parts = [
        build_loft_rings("MBowLimbs", gold, bow_rings),
        add_prim("cyl", "MBowGrip", ivory, loc=(0, 0.0, 0), radius=0.026, depth=0.22, vertices=12),
        add_prim("cyl", "MBowString", star, loc=(0, 0.26, 0), radius=0.006, depth=1.48, vertices=8),
        add_prim("cyl", "MBowArrShaft", gold, loc=(0.024, -0.08, 0.015), rot_deg=(90, 0, 0), radius=0.008, depth=0.68, vertices=8),
        add_gem("MBowArrHead", star, (0.024, -0.45, 0.015), rx=0.022, ry=0.028, rz=0.068, rot_deg=(90, 0, 0), sides=4),
    ]
    for sz in (-1.0, 1.0):
        parts.append(add_prim("cone", f"MBowGuard_{sz}", emerald, loc=(0, -0.055, sz * 0.16), rot_deg=(sz * -35, 0, 0), radius1=0.040, radius2=0.008, depth=0.24, vertices=8))
        parts.append(add_gem(f"MBowTip_{sz}", star, (0, 0.27, sz * 0.75), rx=0.026, ry=0.032, rz=0.055))
    export_static_glb(parts, "weapon_mythic_bow.glb", "MythicBow_AO", 512, 0.22, mul_ao=False)


# ===========================================================================
# 5. ALL 13 HERO HEADGEAR (acc_*.glb) — Exact Chibi head attachment contract
# ===========================================================================
def _circlet_band(name, mat, rx=0.220, ry=0.206, z_base=0.008, arc_deg=128.0, tube_rad=0.010):
    pts = []
    for i in range(25):
        a = math.radians(-arc_deg + 2.0 * arc_deg * (i / 24.0))
        pts.append((math.sin(a) * rx, -math.cos(a) * ry, z_base + 0.004 * math.sin(abs(a)) - 0.004 * (max(0.0, math.cos(a)) ** 2)))
    return build_loft_tube(name, mat, pts, [tube_rad] * 25, n_seg=8, aspect_y=0.60)


def build_all_hero_headgear():
    # 1. acc_tiara_valkyrie.glb (legacy non-chibi rigs; skin-tinted via Acc_Gold / Acc_Gem)
    clear_scene()
    gold = gmat("Acc_Gold", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    gem = gmat("Acc_Gem", (0.36, 0.88, 0.96), roughness=0.14, emission_srgb=(0.30, 0.84, 0.96), emission_strength=1.8)
    parts = [
        add_prim("torus", "TiaraBand", gold, loc=(0, -0.01, 0.11), rot_deg=(8, 0, 0), major_radius=0.150, minor_radius=0.014),
        add_prim("cube", "TiaraCrest", gold, loc=(0, -0.155, 0.165), rot_deg=(-14, 0, 0), scale=(0.045, 0.018, 0.095), bevel=0.006),
        add_gem("TiaraGem", gem, (0, -0.166, 0.158), rx=0.026, ry=0.016, rz=0.040),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("cone", f"TW1_{sgn}", gold, loc=(sgn * 0.135, -0.05, 0.165), rot_deg=(-22, sgn * 38, -sgn * 18), radius1=0.030, radius2=0.006, depth=0.14, vertices=8))
        parts.append(add_prim("cone", f"TW2_{sgn}", gold, loc=(sgn * 0.150, 0.02, 0.145), rot_deg=(-32, sgn * 48, -sgn * 25), radius1=0.024, radius2=0.006, depth=0.12, vertices=8))
    export_static_glb(parts, "acc_tiara_valkyrie.glb", "AccTiaraValkyrie_AO", 512, 0.22)

    # 2. acc_crown_royal.glb (legacy non-chibi rigs; skin-tinted via Acc_Gold / Acc_Gem)
    clear_scene()
    gold = gmat("Acc_Gold", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    gem = gmat("Acc_Gem", (0.36, 0.88, 0.96), roughness=0.14, emission_srgb=(0.30, 0.84, 0.96), emission_strength=1.8)
    parts = [add_prim("torus", "CrownBand", gold, loc=(0, -0.01, 0.15), major_radius=0.152, minor_radius=0.018)]
    for i in range(6):
        a = i * math.tau / 6.0 - math.pi * 0.5
        px, py = math.cos(a) * 0.150, math.sin(a) * 0.150 - 0.01
        parts.append(add_prim("cone", f"CrownSpire_{i}", gold, loc=(px, py, 0.205), radius1=0.028, radius2=0.006, depth=0.095, vertices=8))
        parts.append(add_prim("sphere", f"CrownPearl_{i}", gold, loc=(px, py, 0.255), radius=0.012, segments=8, ring_count=6))
        parts.append(add_prim("sphere", f"CrownGem_{i}", gem, loc=(px * 1.06, py * 1.06, 0.155), scale=(0.014, 0.014, 0.018), segments=10, ring_count=8))
    export_static_glb(parts, "acc_crown_royal.glb", "AccCrownRoyal_AO", 512, 0.22)

    # 3. acc_head_elven_crown.glb (snug chibi crown ellipse at pos.y~0.378 above bangs)
    clear_scene()
    silver = gmat("ElvenSilver", (0.88, 0.92, 0.96), roughness=0.30, metallic=0.52)
    gold = gmat("ElvenGoldTrim", (0.92, 0.76, 0.30), roughness=0.32, metallic=0.54)
    gem = gmat("ElvenMoonGem", (0.40, 0.94, 0.88), roughness=0.14, emission_srgb=(0.34, 0.92, 0.86), emission_strength=2.0)
    parts = [
        _circlet_band("ElvenBand", silver, 0.220, 0.206, 0.008, 128.0, 0.011),
        _circlet_band("ElvenWire", gold, 0.224, 0.210, 0.025, 108.0, 0.008),
        add_gem("ElvenCGem", gem, (0, -0.218, 0.042), rx=0.024, ry=0.014, rz=0.042),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"ElvenWingU_{sgn}", silver, [(sgn * 0.122, -0.176, 0.028), (sgn * 0.222, -0.062, 0.098), (sgn * 0.278, 0.088, 0.192)], [0.014, 0.016, 0.005], n_seg=8, aspect_y=0.45))
        parts.append(build_loft_tube(f"ElvenWingL_{sgn}", gold, [(sgn * 0.158, -0.148, 0.016), (sgn * 0.246, 0.010, 0.064), (sgn * 0.274, 0.112, 0.116)], [0.010, 0.012, 0.004], n_seg=8, aspect_y=0.45))
    export_static_glb(parts, "acc_head_elven_crown.glb", "ElvenCrown_AO", 512, 0.22)

    # 4. acc_head_dragon_tiara.glb (snug chibi crown ellipse at pos.y~0.376)
    clear_scene()
    obs = gmat("DragonObsidian", (0.24, 0.22, 0.30), roughness=0.40, metallic=0.48)
    gold = gmat("DragonMoltenGold", (0.94, 0.74, 0.26), roughness=0.32, metallic=0.56)
    ruby = gmat("DragonRubyCore", (0.98, 0.34, 0.28), roughness=0.14, emission_srgb=(0.98, 0.30, 0.22), emission_strength=2.2)
    rx, ry = 0.220, 0.206
    parts = [
        add_prim("torus", "DragCrownBand", obs, loc=(0, 0, 0.014), scale=(1.0, ry / rx, 1.0), major_radius=rx, minor_radius=0.014, major_segments=32, minor_segments=10),
        add_prim("torus", "DragCrownRim", gold, loc=(0, 0, 0.030), scale=(1.0, ry / rx, 1.0), major_radius=rx + 0.003, minor_radius=0.008, major_segments=32, minor_segments=8),
        add_gem("DragRuby", ruby, (0, -(ry + 0.014), 0.036), rx=0.024, ry=0.014, rz=0.040),
    ]
    for i, (ang_d, h) in enumerate([(-58, 0.088), (-28, 0.125), (0, 0.168), (28, 0.125), (58, 0.088)]):
        a = math.radians(ang_d)
        parts.append(add_prim("cone", f"DragSpire_{i}", gold, loc=(math.sin(a) * (rx + 0.004), -math.cos(a) * (ry + 0.004), 0.030 + h * 0.45), rot_deg=(-12, math.sin(a) * 14, 0), radius1=0.024, radius2=0.005, depth=h, vertices=8))
    export_static_glb(parts, "acc_head_dragon_tiara.glb", "DragonCrown_AO", 512, 0.22)

    # 5. acc_head_witch_hat.glb (Chibi-sized Cozy Ghibli Star-Witch Hat: X_inner~0.242, brim X+-0.315)
    clear_scene()
    velvet = gmat("Witch_StarVelvet", (0.22, 0.20, 0.42), roughness=0.74)
    ribbon = gmat("Witch_AmethystRibbon", (0.62, 0.34, 0.76), roughness=0.66)
    gold = gmat("Witch_StarGold", (0.92, 0.76, 0.28), roughness=0.34, metallic=0.52)
    gem = gmat("Witch_StarGem", (0.98, 0.84, 0.36), roughness=0.16, emission_srgb=(0.98, 0.80, 0.30), emission_strength=1.4)
    brim_r = [
        [Vector((math.cos(s * math.tau / 32.0) * rx_b, math.sin(s * math.tau / 32.0) * ry_b, z_off + 0.012 * math.sin(s * math.tau * 2.0 / 32.0))) for s in range(32)]
        for rx_b, ry_b, z_off in [(0.242, 0.224, 0.026), (0.282, 0.268, 0.020), (0.320, 0.308, 0.012)]
    ]
    brim = build_loft_rings("WitchBrim", velvet, brim_r, closed_caps=False)
    sol = brim.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 0.0
    bpy.context.view_layer.objects.active = brim; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(brim)
    cone_r = [
        [Vector((-0.07 * (i / 11.0) ** 2 + math.cos(s * math.tau / 28.0) * (0.248 * (1.0 - i / 11.0) ** 1.12 + 0.010), 0.14 * (i / 11.0) ** 2 + math.sin(s * math.tau / 28.0) * (0.230 * (1.0 - i / 11.0) ** 1.12 + 0.010), 0.022 + (i / 11.0) * 0.345)) for s in range(28)]
        for i in range(12)
    ]
    parts = [
        brim,
        build_loft_rings("WitchCone", velvet, cone_r, closed_caps=True),
        add_prim("torus", "WitchRib", ribbon, loc=(0, 0, 0.052), scale=(1.0, 230.0 / 248.0, 1.0), major_radius=0.248, minor_radius=0.018, major_segments=32, minor_segments=10),
        add_star("WitchBuckle", gold, (0, -0.246, 0.074), r_out=0.044, r_in=0.020, depth=0.018),
        add_prim("sphere", "WitchTipGem", gem, loc=(-0.07, 0.14, 0.370), radius=0.026, segments=12, ring_count=8),
    ]
    export_static_glb(parts, "acc_head_witch_hat.glb", "WitchHat_AO", 512, 0.22)

    # 6. acc_head_celestial_helm.glb (snug chibi ellipse at pos.y~0.376, cheek plates outside hair)
    clear_scene()
    pearl = gmat("Celestial_PearlSteel", (0.90, 0.93, 0.96), roughness=0.34, metallic=0.46)
    azure = gmat("Celestial_RoyalAzure", (0.24, 0.50, 0.84), roughness=0.50)
    gold = gmat("Celestial_SunGold", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.54)
    gem = gmat("Celestial_HaloGem", (0.40, 0.90, 0.98), roughness=0.14, emission_srgb=(0.36, 0.88, 0.98), emission_strength=1.8)
    parts = [
        _circlet_band("CelestialBrow", gold, 0.220, 0.206, 0.008, 130.0, 0.011),
        add_gem("CelestialGem", gem, (0, -0.218, 0.042), rx=0.024, ry=0.014, rz=0.040),
        add_prim("torus", "CelestialHalo", gold, loc=(0, 0.06, 0.188), rot_deg=(24, 0, 0), major_radius=0.128, minor_radius=0.011, major_segments=28, minor_segments=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"CelWing_{sgn}", pearl, [(sgn * 0.204, -0.048, 0.018), (sgn * 0.268, 0.040, 0.118), (sgn * 0.298, 0.145, 0.222)], [0.020, 0.026, 0.008], n_seg=8, aspect_y=0.45))
        parts.append(add_prim("sphere", f"CelCheek_{sgn}", azure, loc=(sgn * 0.252, -0.022, -0.062), scale=(0.016, 0.036, 0.046), segments=10, ring_count=6))
    export_static_glb(parts, "acc_head_celestial_helm.glb", "CelestialHelm_AO", 512, 0.22)

    # 7. acc_head_ranger_hood.glb (full 360 crown dome + back/cheek skirt clearing ALL scalp hair Z_max=+0.265, Y_max=+0.235!)
    clear_scene()
    cloak = gmat("Ranger_ForestCloak", (0.24, 0.52, 0.36), roughness=0.76)
    leather = gmat("Ranger_LeatherTrim", (0.44, 0.26, 0.16), roughness=0.68)
    gold = gmat("Ranger_ElvenGold", (0.90, 0.72, 0.28), roughness=0.34, metallic=0.52)
    plume = gmat("Ranger_EmeraldPlume", (0.36, 0.78, 0.52), roughness=0.66)
    amber = gmat("Ranger_AmberGem", (0.98, 0.74, 0.26), roughness=0.16, emission_srgb=(0.96, 0.68, 0.20), emission_strength=1.4)
    # Full closed top dome (Z_bl = 0.012..0.240, Y_bl_front = -0.268, Y_bl_back = +0.276) so scalp hair NEVER pokes out!
    dome_r = []
    for ir in range(11):
        t = ir / 10.0
        ang = t * math.pi * 0.5
        arch_s = max(0.04, math.cos(ang) ** 0.78)
        rx = 0.274 * arch_s
        ry_f = 0.268 * arch_s
        ry_b = 0.276 * arch_s
        y_shift = 0.028 * (t ** 1.1)
        z = 0.012 + 0.228 * math.sin(ang)
        ring = []
        for s in range(32):
            a = s * math.tau / 32.0
            ca, sa = math.cos(a), math.sin(a)
            ry = ry_f if sa < 0.0 else ry_b
            ring.append(Vector((ca * rx, sa * ry + y_shift, z)))
        dome_r.append(ring)
    dome = build_loft_rings("RangerHoodDome", cloak, dome_r, closed_caps=True)
    # Open-face back/side cowl skirt wrapping ears & nape cleanly (Z_bl = -0.078..+0.032)
    cowl_r = []
    for ir in range(7):
        t = ir / 6.0
        a_max = math.radians(126.0)
        rx = 0.264 + 0.012 * t
        ry = 0.262 + 0.014 * t
        z = -0.078 + t * 0.110
        ring = []
        for s in range(25):
            a = -a_max + (2.0 * a_max) * (s / 24.0)
            ring.append(Vector((math.sin(a) * rx, math.cos(a) * ry + 0.008, z)))
        cowl_r.append(ring)
    cowl = build_loft_rings("RangerCowl", cloak, cowl_r, closed_caps=True)
    sol = cowl.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.016; sol.offset = 0.0
    bpy.context.view_layer.objects.active = cowl; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(cowl)
    parts = [
        dome,
        cowl,
        _circlet_band("RangerStrap", leather, 0.272, 0.268, 0.016, 128.0, 0.013),
        add_gem("RangerAmber", amber, (0, -0.278, 0.042), rx=0.022, ry=0.013, rz=0.030),
        build_loft_tube("RangerPlume", plume, [(0.215, -0.115, 0.125), (0.295, 0.025, 0.205), (0.325, 0.175, 0.245)], [0.016, 0.024, 0.008], n_seg=8, aspect_y=0.5),
        add_prim("sphere", "RangerPin", gold, loc=(0.215, -0.115, 0.125), radius=0.020, segments=10, ring_count=6),
    ]
    export_static_glb(parts, "acc_head_ranger_hood.glb", "RangerHood_AO", 512, 0.22)

    # 8. acc_head_frost_diadem.glb (snug chibi crown ellipse at pos.y~0.378)
    clear_scene()
    silver = gmat("Frost_GlacierSilver", (0.86, 0.92, 0.98), roughness=0.28, metallic=0.54)
    ice = gmat("Frost_CrystalIce", (0.58, 0.94, 1.0), roughness=0.14, emission_srgb=(0.46, 0.90, 1.0), emission_strength=1.8)
    sapphire = gmat("Frost_DeepSapphire", (0.28, 0.60, 0.94), roughness=0.16, emission_srgb=(0.24, 0.56, 0.94), emission_strength=1.4)
    rx, ry = 0.220, 0.206
    parts = [_circlet_band("FrostBand", silver, rx, ry, 0.008, 118.0, 0.010)]
    for ang_d, h, r, m in [(0.0, 0.098, 0.022, ice), (-17.0, 0.072, 0.016, sapphire), (17.0, 0.072, 0.016, sapphire), (-34.0, 0.052, 0.012, ice), (34.0, 0.052, 0.012, ice)]:
        a = math.radians(ang_d)
        parts.append(add_gem(f"FrostSpire_{ang_d}", m, (math.sin(a) * rx, -math.cos(a) * ry - 0.006, 0.030 + h * 0.45), rx=r, ry=r * 0.65, rz=h * 0.65))
    export_static_glb(parts, "acc_head_frost_diadem.glb", "FrostDiadem_AO", 512, 0.22)

    # 9. acc_head_phoenix_crown.glb (untinted phoenix_ prefix, snug chibi ellipse at pos.y~0.376)
    clear_scene()
    gold = gmat("Phoenix_SunGold", (0.96, 0.78, 0.28), roughness=0.30, metallic=0.56)
    plume = gmat("Phoenix_RubyPlume", (0.90, 0.30, 0.26), roughness=0.52)
    ember = gmat("Phoenix_EmberCore", (1.0, 0.58, 0.20), roughness=0.14, emission_srgb=(1.0, 0.50, 0.16), emission_strength=2.2)
    parts = [
        _circlet_band("PhoenixBand", gold, 0.220, 0.206, 0.008, 124.0, 0.011),
        add_gem("PhoenixCore", ember, (0, -0.218, 0.058), rx=0.026, ry=0.015, rz=0.048),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"PhxWing_{sgn}", plume, [(sgn * 0.100, -0.186, 0.026), (sgn * 0.220, -0.082, 0.112), (sgn * 0.278, 0.040, 0.198)], [0.016, 0.024, 0.006], n_seg=8, aspect_y=0.45))
        parts.append(build_loft_tube(f"PhxGold_{sgn}", gold, [(sgn * 0.136, -0.166, 0.016), (sgn * 0.238, -0.038, 0.076), (sgn * 0.278, 0.064, 0.132)], [0.011, 0.014, 0.004], n_seg=8, aspect_y=0.45))
    export_static_glb(parts, "acc_head_phoenix_crown.glb", "PhoenixCrown_AO", 512, 0.22)

    # 10. acc_head_valkyrie_tiara_gold.glb (untinted valk_ prefix, snug chibi ellipse at pos.y~0.378)
    clear_scene()
    gold = gmat("Valk_SovereignGold", (0.96, 0.78, 0.28), roughness=0.30, metallic=0.56)
    pearl = gmat("Valk_WingPearl", (0.98, 0.96, 0.90), roughness=0.42)
    gem = gmat("Valk_SapphireGem", (0.36, 0.86, 0.98), roughness=0.14, emission_srgb=(0.30, 0.82, 0.98), emission_strength=1.8)
    parts = [
        _circlet_band("ValkBand", gold, 0.220, 0.206, 0.008, 126.0, 0.011),
        add_gem("ValkCenterGem", gem, (0, -0.218, 0.042), rx=0.024, ry=0.015, rz=0.040),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"ValkWingU_{sgn}", pearl, [(sgn * 0.162, -0.128, 0.026), (sgn * 0.258, -0.012, 0.102), (sgn * 0.304, 0.122, 0.172)], [0.018, 0.024, 0.006], n_seg=8, aspect_y=0.4))
        parts.append(build_loft_tube(f"ValkWingL_{sgn}", gold, [(sgn * 0.176, -0.110, 0.014), (sgn * 0.258, 0.014, 0.062), (sgn * 0.294, 0.122, 0.108)], [0.012, 0.016, 0.005], n_seg=8, aspect_y=0.4))
    export_static_glb(parts, "acc_head_valkyrie_tiara_gold.glb", "ValkTiaraGold_AO", 512, 0.22)

    # 11. acc_head_royal_cat_ears.glb (untinted catear_ prefix; headband arch hugs hair crown Z_bl=+0.076 at pos.y~0.386!)
    clear_scene()
    velvet = gmat("CatEar_MidnightVelvet", (0.24, 0.22, 0.34), roughness=0.72)
    pink = gmat("CatEar_PastelPink", (0.98, 0.68, 0.78), roughness=0.66)
    rose_g = gmat("CatEar_RoseGold", (0.94, 0.72, 0.56), roughness=0.34, metallic=0.50)
    pearl = gmat("CatEar_PearlWhite", (0.98, 0.96, 0.92), roughness=0.42)
    gem = gmat("CatEar_StarSapphire", (0.42, 0.88, 0.98), roughness=0.14, emission_srgb=(0.36, 0.84, 0.98), emission_strength=1.5)
    arch_pts = []
    for i in range(21):
        a = math.radians(-80.0 + 160.0 * (i / 20.0))
        arch_pts.append((math.sin(a) * 0.214, -0.010, -0.016 + math.cos(a) * 0.094))
    parts = [
        build_loft_tube("CatEarBand", rose_g, arch_pts, [0.012] * 21, n_seg=10, aspect_y=0.60),
        add_gem("CatEarGem", gem, (0, -0.024, 0.082), rx=0.018, ry=0.012, rz=0.026),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("cone", f"CatEarOut_{sgn}", velvet, loc=(sgn * 0.118, -0.010, 0.122), rot_deg=(-6, sgn * 24, 0), radius1=0.056, radius2=0.010, depth=0.130, vertices=14))
        parts.append(add_prim("cone", f"CatEarIn_{sgn}", pink, loc=(sgn * 0.118, -0.033, 0.115), rot_deg=(-6, sgn * 24, 0), radius1=0.028, radius2=0.005, depth=0.080, vertices=12))
        parts.append(add_prim("sphere", f"CatEarBell_{sgn}", pearl, loc=(sgn * 0.210, -0.016, 0.008), radius=0.015, segments=10, ring_count=6))
    export_static_glb(parts, "acc_head_royal_cat_ears.glb", "RoyalCatEars_AO", 512, 0.22)

    # 12. acc_head_sakura_tiara.glb (untinted sakuratiara_ prefix, snug chibi ellipse at pos.y~0.382)
    clear_scene()
    rose_g = gmat("SakuraTiara_RoseGold", (0.94, 0.72, 0.56), roughness=0.34, metallic=0.52)
    petal = gmat("SakuraTiara_PetalPink", (0.98, 0.68, 0.78), roughness=0.58)
    pearl = gmat("SakuraTiara_PetalPearl", (0.99, 0.95, 0.92), roughness=0.44)
    jade = gmat("SakuraTiara_JadeLeaf", (0.36, 0.76, 0.50), roughness=0.60)
    core = gmat("SakuraTiara_GoldCore", (0.98, 0.82, 0.34), roughness=0.22, emission_srgb=(0.98, 0.76, 0.28), emission_strength=1.1)
    rx, ry = 0.218, 0.204
    parts = [_circlet_band("SakuraBand", rose_g, rx, ry, 0.008, 114.0, 0.010)]
    for ang_d, bz, sc in [(0.0, 0.050, 1.12), (-29.0, 0.032, 0.88), (29.0, 0.032, 0.88)]:
        a = math.radians(ang_d)
        bx = math.sin(a) * rx
        by = -math.cos(a) * ry
        for p in range(5):
            pa = p * math.tau / 5.0
            parts.append(add_prim("sphere", f"SakPet_{ang_d}_{p}", petal if p % 2 == 0 else pearl, loc=(bx + math.cos(pa) * 0.020 * sc, by - 0.014, bz + math.sin(pa) * 0.020 * sc), scale=(0.018 * sc, 0.011 * sc, 0.018 * sc), segments=8, ring_count=6))
        parts.append(add_prim("sphere", f"SakCore_{ang_d}", core, loc=(bx, by - 0.020, bz), radius=0.011 * sc, segments=8, ring_count=6))
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"SakLeaf_{sgn}", jade, loc=(sgn * 0.168, -0.136, 0.022), rot_deg=(0, sgn * 24, 0), scale=(0.026, 0.011, 0.013), segments=8, ring_count=6))
    export_static_glb(parts, "acc_head_sakura_tiara.glb", "SakuraTiara_AO", 512, 0.22)

    # 13. acc_head_crystal_diadem.glb (untinted crystaldiadem_ prefix, snug chibi ellipse + 512x512 AO preserved!)
    clear_scene()
    plat = gmat("CrystalDiadem_Platinum", (0.90, 0.94, 0.98), roughness=0.26, metallic=0.56)
    sapphire = gmat("CrystalDiadem_Sapphire", (0.32, 0.82, 0.98), roughness=0.14, emission_srgb=(0.28, 0.80, 0.98), emission_strength=1.8)
    aqua = gmat("CrystalDiadem_AquaPrism", (0.64, 0.94, 1.0), roughness=0.16, emission_srgb=(0.50, 0.90, 1.0), emission_strength=1.4)
    rx, ry = 0.220, 0.206
    parts = [
        _circlet_band("CrystalBand", plat, rx, ry, 0.008, 112.0, 0.010),
        add_gem("CrystalCenter", sapphire, (0, -0.210, 0.082), rx=0.022, ry=0.014, rz=0.048),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(build_loft_tube(f"CryArch_{sgn}", plat, [(sgn * 0.022, -0.206, 0.042), (sgn * 0.098, -0.184, 0.076), (sgn * 0.194, -0.096, 0.028)], [0.009, 0.010, 0.006], n_seg=8))
        parts.append(add_gem(f"CryMid_{sgn}", aqua, (sgn * 0.056, -0.200, 0.072), rx=0.015, ry=0.011, rz=0.032))
        parts.append(add_gem(f"CrySide_{sgn}", sapphire, (sgn * 0.110, -0.176, 0.056), rx=0.012, ry=0.010, rz=0.024))
        parts.append(add_prim("sphere", f"CryPearl_{sgn}", aqua, loc=(sgn * 0.170, -0.128, 0.032), radius=0.012, segments=8, ring_count=6))
    export_static_glb(
        parts, "acc_head_crystal_diadem.glb", "CrystalDiadem_AO", 512, 0.22,
        skip_mat_keywords=("skin", "eye", "lash", "brow", "lip", "gem", "orb", "rune", "venom", "energy", "mana", "molten", "arrow", "flag"),
    )


# ===========================================================================
# 6. ALL 12 HERO BACK ACCESSORIES (acc_*.glb)
# ===========================================================================
def _sculpted_feather(name, mat, length, width, thickness, arch, base_pos, rot_deg):
    rings = []
    for i in range(9):
        t = i / 8.0
        w = max(0.006, width * math.sin(max(0.06, t) ** 0.78 * math.pi))
        th = thickness * (1.0 - 0.65 * t)
        z = -t * length
        y = arch * t * t
        rings.append([
            Vector((0, y + th * 1.15, z)), Vector((w * 0.55, y + th * 0.45, z)), Vector((w, y, z)),
            Vector((0, y - th * 0.75, z)), Vector((-w, y, z)), Vector((-w * 0.55, y + th * 0.45, z)),
        ])
    obj = build_loft_rings(name, mat, rings, closed_caps=True)
    obj.location = Vector(base_pos)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return obj


def add_shoulder_c_straps(parts, strap_mat, buckle_mat=None, z_back=0.060, z_peak=0.145, z_front=0.115):
    """Standard open shoulder C-straps (X=+-0.108, w=0.024m, t=0.010m, Y_bl >= -0.095 — zero chest rings)."""
    for sgn in (-1.0, 1.0):
        x = sgn * 0.108
        pts = [
            (x, 0.022, z_back),
            (x, 0.002, z_back + (z_peak - z_back) * 0.68),
            (x, -0.032, z_peak),
            (x, -0.068, z_peak - (z_peak - z_front) * 0.45),
            (x, -0.095, z_front),
        ]
        parts.append(build_loft_tube(f"ShoulderCStrap_{sgn}", strap_mat, pts, [0.012] * len(pts), n_seg=8, aspect_y=0.42))
        if buckle_mat is not None:
            parts.append(add_prim("cube", f"ShoulderBuckle_{sgn}", buckle_mat, loc=(x, -0.082, z_front + 0.014), rot_deg=(35, 0, 0), scale=(0.028, 0.014, 0.022), bevel=0.003))


def build_all_back_accessories():
    # 1. acc_cape_royal.glb (legacy rig cape; skin-tinted via Acc_Cape / Acc_Gold)
    clear_scene()
    cape_m = gmat("Acc_Cape", (0.20, 0.42, 0.78), roughness=0.72)
    gold = gmat("Acc_Gold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.54)
    bm = bmesh.new()
    nx, nz = 12, 16
    grid = []
    for iz in range(nz + 1):
        t = iz / float(nz)
        z = 0.06 - t * 1.00
        hw = 0.17 + t * 0.19
        by = 0.11 + math.pow(t, 0.85) * 0.24
        grid.append([bm.verts.new(((ix / float(nx) * 2.0 - 1.0) * hw, by + math.cos((ix / float(nx) * 2.0 - 1.0) * math.pi * 2.5) * 0.022 * t - (1.0 - (ix / float(nx) * 2.0 - 1.0) ** 2) * 0.03 * (1.0 - t), z)) for ix in range(nx + 1)])
    for iz in range(nz):
        for ix in range(nx):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
    mesh = bpy.data.meshes.new("CapeMesh"); bm.to_mesh(mesh); bm.free()
    cape_obj = bpy.data.objects.new("RoyalCape", mesh); link_obj(cape_obj); cape_obj.data.materials.append(cape_m)
    sol = cape_obj.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.016; sol.offset = 0.0
    bpy.context.view_layer.objects.active = cape_obj; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(cape_obj)
    parts = [
        cape_obj,
        add_prim("sphere", "ClaspL", gold, loc=(-0.165, 0.085, 0.055), scale=(0.038, 0.024, 0.038), segments=14, ring_count=10),
        add_prim("sphere", "ClaspR", gold, loc=(0.165, 0.085, 0.055), scale=(0.038, 0.024, 0.038), segments=14, ring_count=10),
        add_prim("cube", "CollarTrim", gold, loc=(0, 0.11, 0.065), scale=(0.34, 0.028, 0.036), bevel=0.010),
    ]
    export_static_glb(parts, "acc_cape_royal.glb", "AccCapeRoyal_AO", 512, 0.30)

    # 2. acc_arcane_halo.glb (centered at (X=0, Z=0), inner face at Y_bl=0.0 so spin never wobbles!)
    clear_scene()
    gold = gmat("Acc_Gold_Trim_Halo", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    gem = gmat("Acc_Gem_Glow_Halo", (0.38, 0.88, 0.98), roughness=0.14, emission_srgb=(0.32, 0.86, 0.98), emission_strength=2.2)
    ry, rz = 0.026, 0.0
    parts = [
        add_prim("torus", "HaloOuter", gold, loc=(0, ry + 0.004, rz), rot_deg=(90, 0, 0), major_radius=0.45, minor_radius=0.024, major_segments=40, minor_segments=10),
        add_prim("torus", "HaloInner", gem, loc=(0, ry + 0.018, rz), rot_deg=(90, 0, 0), major_radius=0.32, minor_radius=0.014, major_segments=36, minor_segments=8),
        add_gem("HaloCenterG", gold, (0, ry, rz), rx=0.085, ry=0.026, rz=0.085),
        add_gem("HaloCenterGem", gem, (0, ry + 0.024, rz), rx=0.048, ry=0.022, rz=0.048),
    ]
    for k in range(8):
        a = k * math.tau / 8.0 + math.pi / 8.0
        parts.append(add_gem(f"HaloSpike_{k}", gold, (math.cos(a) * 0.50, ry + 0.004, rz + math.sin(a) * 0.50), rx=0.024, ry=0.016, rz=0.092 if k % 2 == 0 else 0.064, rot_deg=(0, -math.degrees(a - math.pi * 0.5), 0)))
    for k in range(6):
        a = k * math.tau / 6.0 + math.pi / 6.0
        rc = 0.61 if k % 2 == 0 else 0.56
        parts.append(add_gem(f"HaloCrys_{k}", gem, (math.cos(a) * rc, ry + 0.026, rz + math.sin(a) * rc), rx=0.042, ry=0.030, rz=0.125, rot_deg=(0, -math.degrees(a - math.pi * 0.5), 0)))
    export_static_glb(parts, "acc_arcane_halo.glb", "AccArcaneHalo_AO", 1024, 0.35)

    # 3. acc_wings_seraph.glb (clasp inner face flush at Y_bl=0.0, root swept back past F braids)
    clear_scene()
    feather = gmat("Acc_Wing_Primary", (0.94, 0.96, 0.99), roughness=0.52, coat=0.18)
    gold = gmat("Acc_Gold_Trim", (0.94, 0.76, 0.28), roughness=0.32, metallic=0.54)
    gem = gmat("Acc_Gem_Glow", (0.38, 0.88, 0.98), roughness=0.14, emission_srgb=(0.32, 0.86, 0.98), emission_strength=2.0)
    parts = [add_gem("WingsClasp", gold, (0, 0.038, 0.02), rx=0.072, ry=0.038, rz=0.105), add_gem("WingsGem", gem, (0, 0.062, 0.02), rx=0.042, ry=0.028, rz=0.068)]
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        arch_pts = [Vector((side * (0.055 + (i / 15.0) * 0.68 + 0.08 * math.sin((i / 15.0) * math.pi)), 0.042 + ((i / 15.0) ** 1.25) * 0.34 + 0.04 * math.sin((i / 15.0) * math.pi), 0.04 + math.sin((i / 15.0) * math.pi * 0.78) * 0.44 - ((i / 15.0) ** 2.2) * 0.14)) for i in range(16)]
        parts.append(build_loft_tube(f"WArch_{tag}", gold, arch_pts, [0.032 * (1.0 - 0.62 * (i / 15.0)) + 0.008 for i in range(16)], n_seg=8))
        for k in range(8):
            frac = k / 7.0
            base = arch_pts[min(15, 3 + int(frac * 12))]
            flen = 0.44 + 0.34 * math.sin(frac * math.pi * 0.75 + 0.35)
            parts.append(_sculpted_feather(f"WPrim_{tag}_{k}", gem if k >= 6 else feather, flen, 0.054 + 0.014 * (1.0 - frac * 0.4), 0.014, 0.07, base, (12.0 + frac * 14.0, side * -(12.0 + frac * 48.0), side * (16.0 + frac * 18.0))))
        for k in range(5):
            frac = k / 4.0
            base = arch_pts[min(14, 2 + int(frac * 10))] + Vector((0, 0.032, -0.02))
            parts.append(_sculpted_feather(f"WMid_{tag}_{k}", feather, 0.28 + 0.16 * math.sin(frac * math.pi * 0.8 + 0.2), 0.048, 0.013, 0.05, base, (16.0 + frac * 10.0, side * -(14.0 + frac * 38.0), side * (20.0 + frac * 14.0))))
    export_static_glb(parts, "acc_wings_seraph.glb", "AccWingsSeraph_AO", 1024, 0.35)

    # 4. acc_wings_dragon.glb (crest inner face flush at Y_bl=0.0, root swept back past F braids)
    clear_scene()
    wing_m = gmat("Acc_Wing_DragonMembrane", (0.74, 0.22, 0.28), roughness=0.52, coat=0.14)
    gold = gmat("Acc_Gold_Trim_Dragon", (0.94, 0.76, 0.26), roughness=0.32, metallic=0.54)
    gem = gmat("Acc_Gem_Glow_Dragon", (1.0, 0.54, 0.20), roughness=0.14, emission_srgb=(1.0, 0.48, 0.16), emission_strength=2.2)
    parts = [add_gem("DragCrest", gold, (0, 0.040, 0.02), rx=0.075, ry=0.040, rz=0.115), add_gem("DragGem", gem, (0, 0.070, 0.02), rx=0.044, ry=0.030, rz=0.072)]
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        p_sh, p_mid, p_apex, p_out, p_tip = Vector((side * 0.06, 0.05, 0.04)), Vector((side * 0.24, 0.13, 0.28)), Vector((side * 0.44, 0.21, 0.48)), Vector((side * 0.72, 0.29, 0.44)), Vector((side * 0.94, 0.41, 0.30))
        parts.append(build_loft_tube(f"DragArm_{tag}", gold, [p_sh, p_mid, p_apex, p_out, p_tip], [0.032, 0.026, 0.022, 0.016, 0.010], n_seg=8))
        parts.append(build_loft_tube(f"DragClaw_{tag}", gold, [p_apex, p_apex + Vector((side * 0.03, 0.01, 0.11)), p_apex + Vector((side * 0.07, -0.03, 0.18))], [0.022, 0.014, 0.005], n_seg=8))
        tips = [p_tip, Vector((side * 0.90, 0.43, -0.10)), Vector((side * 0.66, 0.37, -0.34)), Vector((side * 0.36, 0.27, -0.44))]
        for idx, tp in enumerate(tips[1:]):
            parts.append(build_loft_tube(f"DragRib_{tag}_{idx}", gold, [p_apex, p_apex.lerp(tp, 0.5) + Vector((0, 0.03, 0.02)), tp], [0.018, 0.012, 0.005], n_seg=8))
        for wi in range(3):
            ta, tb = tips[wi], tips[wi + 1]
            bm_w = bmesh.new()
            g_w = [[bm_w.verts.new(p_apex.lerp(ta, iu / 7.0).lerp(p_apex.lerp(tb, iu / 7.0), iv / 7.0) + ((p_apex - p_apex.lerp(ta, iu / 7.0).lerp(p_apex.lerp(tb, iu / 7.0), iv / 7.0)).normalized() if iu > 0 else Vector((0, 0, 1))) * (0.14 * ((iu / 7.0) ** 1.7) * math.sin((iv / 7.0) * math.pi)) + Vector((0, 0.035 * math.sin((iu / 7.0) * math.pi) * math.sin((iv / 7.0) * math.pi), 0))) for iv in range(8)] for iu in range(8)]
            for iu in range(7):
                for iv in range(7):
                    bm_w.faces.new((g_w[iu][iv], g_w[iu + 1][iv], g_w[iu + 1][iv + 1], g_w[iu][iv + 1]))
            bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
            mw = bpy.data.meshes.new(f"DragWeb_{tag}_{wi}_Mesh"); bm_w.to_mesh(mw); bm_w.free()
            ow = bpy.data.objects.new(f"DragWeb_{tag}_{wi}", mw); link_obj(ow); ow.data.materials.append(wing_m)
            sol = ow.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.014; sol.offset = 0.0
            bpy.context.view_layer.objects.active = ow; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(ow)
            parts.append(ow)
    export_static_glb(parts, "acc_wings_dragon.glb", "AccWingsDragon_AO", 1024, 0.35)

    # 5. acc_chicken_plush_pack.glb (untinted pack_ prefix; flush Y_bl=0 backplate + open shoulder C-straps!)
    clear_scene()
    leather = gmat("Pack_BrownLeather", (0.48, 0.28, 0.16), roughness=0.68)
    dark_l = gmat("Pack_DarkLeather", (0.30, 0.18, 0.10), roughness=0.72)
    gold = gmat("Pack_RoyalGold", (0.92, 0.74, 0.28), roughness=0.34, metallic=0.52)
    sky = gmat("Pack_ChickSkyBlue", (0.36, 0.74, 0.94), roughness=0.72)
    belly = gmat("Pack_ChickBelly", (0.80, 0.94, 0.98), roughness=0.76)
    comb = gmat("Pack_ChickComb", (0.86, 0.30, 0.38), roughness=0.66)
    beak = gmat("Pack_ChickBeak", (0.98, 0.62, 0.18), roughness=0.52)
    eye = gmat("Pack_ChickEye", (0.14, 0.10, 0.10), roughness=0.18, coat=0.4)
    spk = gmat("Pack_ChickSparkle", (1.0, 0.99, 0.96), roughness=0.10, emission_srgb=(1.0, 0.99, 0.96), emission_strength=0.9)
    parts = [
        add_prim("cube", "PackBase", leather, loc=(0, 0.080, -0.02), scale=(0.28, 0.16, 0.32), bevel=0.045),
        add_prim("sphere", "PlushChickBody", sky, loc=(0, 0.165, 0.04), scale=(0.172, 0.142, 0.200), segments=20, ring_count=14),
        add_prim("sphere", "PlushChickBelly", belly, loc=(0, 0.200, -0.02), scale=(0.122, 0.102, 0.122), segments=16, ring_count=10),
        add_prim("cone", "PlushChickBeak", beak, loc=(0, 0.315, 0.075), rot_deg=(-90, 0, 0), radius1=0.048, radius2=0.012, depth=0.085, vertices=12),
        add_prim("sphere", "PlushChickComb1", comb, loc=(0, 0.155, 0.250), scale=(0.032, 0.038, 0.050), segments=10, ring_count=8),
        add_prim("sphere", "PlushChickComb2", comb, loc=(0, 0.205, 0.235), scale=(0.028, 0.032, 0.042), segments=10, ring_count=8),
    ]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"PlushChickEye_{sgn}", eye, loc=(sgn * 0.072, 0.284, 0.122), radius=0.026, segments=12, ring_count=8))
        parts.append(add_prim("sphere", f"PlushChickSpk_{sgn}", spk, loc=(sgn * 0.078, 0.304, 0.132), radius=0.009, segments=8, ring_count=6))
        parts.append(add_prim("sphere", f"PlushChickWing_{sgn}", sky, loc=(sgn * 0.180, 0.145, 0.03), rot_deg=(0, sgn * 18, 0), scale=(0.052, 0.070, 0.102), segments=12, ring_count=8))
    add_shoulder_c_straps(parts, dark_l, gold, z_back=0.075, z_peak=0.148, z_front=0.118)
    export_static_glb(parts, "acc_chicken_plush_pack.glb", "AccChickenPack_AO", 512, 0.25, join_all=True)

    # 6. acc_dual_katana_pack.glb (untinted katana_ prefix; flush Y_bl=0 backplate + open shoulder C-straps!)
    clear_scene()
    saya = gmat("Katana_ObsidianSaya", (0.20, 0.20, 0.28), roughness=0.42, coat=0.20)
    gold = gmat("Katana_RoyalGold", (0.92, 0.74, 0.28), roughness=0.32, metallic=0.54)
    silk = gmat("Katana_SilkWrap", (0.78, 0.24, 0.32), roughness=0.72)
    harness = gmat("Katana_HarnessLeather", (0.38, 0.22, 0.14), roughness=0.70)
    rune = gmat("Katana_SapphireRune", (0.38, 0.88, 0.98), roughness=0.16, emission_srgb=(0.32, 0.84, 0.98), emission_strength=1.5)
    parts = [
        add_prim("cube", "KatanaMount", harness, loc=(0, 0.024, 0.02), scale=(0.23, 0.048, 0.22), bevel=0.015),
        add_gem("KatanaCrest", rune, (0, 0.056, 0.02), rx=0.032, ry=0.016, rz=0.044),
    ]
    for sgn in (-1.0, 1.0):
        ang = sgn * 36.0
        y_kat = 0.068 + sgn * 0.012
        parts.append(add_prim("cyl", f"Saya_{sgn}", saya, loc=(sgn * 0.02, y_kat, -0.04), rot_deg=(0, ang, 0), radius=0.022, depth=0.72, vertices=12))
        parts.append(add_prim("cyl", f"Tsuka_{sgn}", silk, loc=(sgn * 0.22, y_kat, 0.32), rot_deg=(0, ang, 0), radius=0.024, depth=0.22, vertices=12))
        parts.append(add_prim("cyl", f"Tsuba_{sgn}", gold, loc=(sgn * 0.15, y_kat, 0.20), rot_deg=(0, ang, 0), radius=0.045, depth=0.016, vertices=14))
        parts.append(add_prim("sphere", f"Kojiri_{sgn}", gold, loc=(-sgn * 0.20, y_kat, -0.34), radius=0.026, segments=10, ring_count=6))
    add_shoulder_c_straps(parts, harness, gold, z_back=0.065, z_peak=0.130, z_front=0.102)
    export_static_glb(parts, "acc_dual_katana_pack.glb", "AccDualKatana_AO", 512, 0.25, join_all=True)

    # 7. acc_shield_royal_crest.glb (0.22m W x 0.30m H Forearm Buckler for lowerarm_l!)
    #    Crest faces -Y_bl (+Z_godot), inner wrist pad flush at Y_bl=0.0, dorsal leather cuff in Y_bl[0..+0.045]
    clear_scene()
    cobalt = gmat("Aegis_RoyalCobalt", (0.22, 0.44, 0.78), roughness=0.46)
    steel = gmat("Aegis_SilverSteel", (0.82, 0.86, 0.90), roughness=0.32, metallic=0.56)
    gold = gmat("Aegis_SunGold", (0.94, 0.76, 0.28), roughness=0.28, metallic=0.60)
    leather = gmat("Aegis_BackStrap", (0.38, 0.20, 0.12), roughness=0.70)
    gem = gmat("Aegis_CoreSapphire", (0.38, 0.88, 0.98), roughness=0.14, emission_srgb=(0.32, 0.86, 0.98), emission_strength=1.8)
    kite_pts = [
        (0.0, 0.146), (0.092, 0.130), (0.106, 0.052), (0.084, -0.048),
        (0.046, -0.112), (0.0, -0.148), (-0.046, -0.112), (-0.084, -0.048),
        (-0.106, 0.052), (-0.092, 0.130),
    ]
    bm = bmesh.new()
    f_verts = [bm.verts.new((px, -0.024, pz)) for px, pz in kite_pts]
    b_verts = [bm.verts.new((px, -0.006, pz)) for px, pz in kite_pts]
    c_f = bm.verts.new((0.0, -0.032, 0.010))
    c_b = bm.verts.new((0.0, -0.006, 0.010))
    n_k = len(kite_pts)
    for i in range(n_k):
        ni = (i + 1) % n_k
        bm.faces.new((c_f, f_verts[i], f_verts[ni]))
        bm.faces.new((c_b, b_verts[ni], b_verts[i]))
        bm.faces.new((f_verts[ni], f_verts[i], b_verts[i], b_verts[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sm = bpy.data.meshes.new("BucklerBody_Mesh"); bm.to_mesh(sm); bm.free()
    sh_obj = bpy.data.objects.new("BucklerBody", sm); link_obj(sh_obj); sh_obj.data.materials.append(cobalt)
    set_smooth(sh_obj)
    rim_pts = [(px, -0.018, pz) for px, pz in kite_pts] + [(kite_pts[0][0], -0.018, kite_pts[0][1])]
    parts = [
        sh_obj,
        build_loft_tube("BucklerRim", gold, rim_pts, [0.011] * len(rim_pts), n_seg=8),
        add_prim("cube", "BucklerCrossV", gold, loc=(0, -0.027, 0.0), scale=(0.022, 0.010, 0.24), bevel=0.003),
        add_prim("cube", "BucklerCrossH", gold, loc=(0, -0.027, 0.032), scale=(0.175, 0.010, 0.022), bevel=0.003),
        add_prim("sphere", "BucklerBoss", steel, loc=(0, -0.030, 0.020), scale=(0.044, 0.014, 0.052), segments=14, ring_count=10),
        add_gem("BucklerGem", gem, (0, -0.038, 0.020), rx=0.024, ry=0.010, rz=0.034),
        # Inner wrist leather pad flush at Y_bl=0.0
        add_prim("cube", "BucklerWristPad", leather, loc=(0, 0.002, 0.0), scale=(0.115, 0.008, 0.175), bevel=0.003),
    ]
    for rx, rz in [(-0.072, 0.102), (0.072, 0.102), (-0.068, -0.045), (0.068, -0.045)]:
        parts.append(add_prim("sphere", f"BucklerRivet_{rx}_{rz}", steel, loc=(rx, -0.026, rz), radius=0.008, segments=8, ring_count=6))
    # Two compact dorsal forearm leather cuff straps (Y_bl in [0.0..+0.045], hugging r=0.048m forearm)
    for sz in (-0.055, 0.055):
        cuff_pts = [
            (-0.054, 0.002, sz),
            (-0.052, 0.026, sz),
            (-0.026, 0.042, sz),
            (0.0, 0.045, sz),
            (0.026, 0.042, sz),
            (0.052, 0.026, sz),
            (0.054, 0.002, sz),
        ]
        parts.append(build_loft_tube(f"BucklerArmCuff_{sz}", leather, cuff_pts, [0.008] * len(cuff_pts), n_seg=8, aspect_y=0.55))
        parts.append(add_prim("cube", f"BucklerCuffBuckle_{sz}", gold, loc=(0.054, 0.018, sz), scale=(0.008, 0.018, 0.018), bevel=0.002))
    export_static_glb(parts, "acc_shield_royal_crest.glb", "AccShield_AO", 512, 0.25, join_all=True)

    # 8. acc_wings_aurora_seraph.glb (untinted aurora_ prefix; clasp flush at Y_bl=0.0)
    clear_scene()
    cyan = gmat("Aurora_CrystalCyan", (0.48, 0.92, 0.98), roughness=0.22, emission_srgb=(0.36, 0.88, 0.96), emission_strength=1.1, coat=0.35)
    violet = gmat("Aurora_CrystalViolet", (0.76, 0.58, 0.96), roughness=0.22, emission_srgb=(0.68, 0.48, 0.94), emission_strength=1.0, coat=0.35)
    gold = gmat("Aurora_FiligreeGold", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.54)
    heart = gmat("Aurora_HeartGem", (0.98, 0.62, 0.82), roughness=0.14, emission_srgb=(0.98, 0.54, 0.78), emission_strength=1.8)
    parts = [add_gem("AurClasp", gold, (0, 0.036, 0.04), rx=0.075, ry=0.036, rz=0.105), add_gem("AurHeart", heart, (0, 0.064, 0.04), rx=0.044, ry=0.026, rz=0.062)]
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        arch = [Vector((side * (0.06 + (i / 11.0) * 0.76), 0.042 + ((i / 11.0) ** 1.2) * 0.34, 0.06 + math.sin((i / 11.0) * math.pi * 0.75) * 0.46)) for i in range(12)]
        parts.append(build_loft_tube(f"AurArch_{tag}", gold, arch, [0.028 * (1.0 - 0.5 * (i / 11.0)) + 0.008 for i in range(12)], n_seg=8))
        for k in range(8):
            frac = k / 7.0
            base = arch[min(11, 2 + int(frac * 9))]
            parts.append(_sculpted_feather(f"AurF_{tag}_{k}", cyan if k % 2 == 0 else violet, 0.48 + 0.34 * math.sin(frac * math.pi * 0.8 + 0.3), 0.056, 0.014, 0.06, base, (12 + frac * 14, side * -(14 + frac * 48), side * (16 + frac * 18))))
    export_static_glb(parts, "acc_wings_aurora_seraph.glb", "AccAuroraWings_AO", 1024, 0.35, join_all=True)

    # 9. acc_wings_butterfly_crystal.glb (spine flush at Y_bl=0.0)
    clear_scene()
    prism = gmat("Bfly_PrismCyan", (0.56, 0.92, 0.98), roughness=0.22, emission_srgb=(0.44, 0.88, 0.96), emission_strength=0.95, coat=0.40)
    sakura = gmat("Bfly_SakuraCrystal", (0.98, 0.68, 0.82), roughness=0.22, emission_srgb=(0.94, 0.58, 0.76), emission_strength=0.95, coat=0.40)
    amethyst = gmat("Bfly_AmethystGlow", (0.78, 0.60, 0.96), roughness=0.22, emission_srgb=(0.70, 0.52, 0.94), emission_strength=1.1)
    gold = gmat("Bfly_FiligreeGold", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.54)
    parts = [add_prim("sphere", "BflySpine", gold, loc=(0, 0.036, 0.02), scale=(0.065, 0.036, 0.145), segments=14, ring_count=10), add_gem("BflyCore", amethyst, (0, 0.064, 0.02), rx=0.038, ry=0.022, rz=0.062)]
    for sgn in (-1.0, 1.0):
        up_m = Matrix.Translation((sgn * 0.44, 0.176, 0.22)) @ Euler((math.radians(-12), math.radians(sgn * -24), math.radians(sgn * 18)), "XYZ").to_matrix().to_4x4()
        lo_m = Matrix.Translation((sgn * 0.36, 0.156, -0.20)) @ Euler((math.radians(10), math.radians(sgn * 28), math.radians(sgn * 16)), "XYZ").to_matrix().to_4x4()
        parts.append(add_prim("sphere", f"BflyUp_{sgn}", prism, loc=(sgn * 0.44, 0.176, 0.22), rot_deg=(-12, sgn * -24, sgn * 18), scale=(0.40, 0.018, 0.26), segments=18, ring_count=12))
        parts.append(add_prim("sphere", f"BflyLo_{sgn}", sakura, loc=(sgn * 0.36, 0.156, -0.20), rot_deg=(10, sgn * 28, sgn * 16), scale=(0.30, 0.018, 0.24), segments=16, ring_count=10))
        up_rim_pts = [up_m @ Vector((math.cos(i * math.tau / 24.0) * 0.40, 0.0, math.sin(i * math.tau / 24.0) * 0.26)) for i in range(25)]
        lo_rim_pts = [lo_m @ Vector((math.cos(i * math.tau / 20.0) * 0.30, 0.0, math.sin(i * math.tau / 20.0) * 0.24)) for i in range(21)]
        parts.append(build_loft_tube(f"BflyRimU_{sgn}", gold, up_rim_pts, [0.014] * 25, n_seg=8))
        parts.append(build_loft_tube(f"BflyRimL_{sgn}", gold, lo_rim_pts, [0.012] * 21, n_seg=8))
        parts.append(add_prim("sphere", f"BflyDot_{sgn}", amethyst, loc=(sgn * 0.62, 0.196, 0.28), radius=0.044, segments=12, ring_count=8))
    export_static_glb(parts, "acc_wings_butterfly_crystal.glb", "AccButterfly_AO", 1024, 0.35, join_all=True)

    # 10. acc_wings_celestial_phoenix.glb (untinted phoenix_ prefix; clasp flush at Y_bl=0.0)
    clear_scene()
    crimson = gmat("Phoenix_CrimsonFeather", (0.90, 0.32, 0.26), roughness=0.54)
    ember = gmat("Phoenix_SolarEmber", (1.0, 0.62, 0.22), roughness=0.30, emission_srgb=(0.98, 0.56, 0.18), emission_strength=1.4)
    gold = gmat("Phoenix_RoyalGold", (0.94, 0.78, 0.28), roughness=0.32, metallic=0.54)
    core = gmat("Phoenix_SunCore", (1.0, 0.82, 0.34), roughness=0.16, emission_srgb=(1.0, 0.74, 0.26), emission_strength=2.0)
    parts = [add_gem("PhxClasp", gold, (0, 0.038, 0.04), rx=0.08, ry=0.038, rz=0.115), add_gem("PhxCore", core, (0, 0.068, 0.04), rx=0.048, ry=0.026, rz=0.068)]
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        arch = [Vector((side * (0.06 + (i / 11.0) * 0.82), 0.042 + ((i / 11.0) ** 1.2) * 0.38, 0.06 + math.sin((i / 11.0) * math.pi * 0.78) * 0.50)) for i in range(12)]
        parts.append(build_loft_tube(f"PhxArch_{tag}", gold, arch, [0.030 * (1.0 - 0.5 * (i / 11.0)) + 0.008 for i in range(12)], n_seg=8))
        for k in range(9):
            frac = k / 8.0
            base = arch[min(11, 2 + int(frac * 9))]
            parts.append(_sculpted_feather(f"PhxF_{tag}_{k}", ember if k % 3 == 2 else crimson, 0.50 + 0.38 * math.sin(frac * math.pi * 0.78 + 0.3), 0.060, 0.015, 0.07, base, (14 + frac * 14, side * -(14 + frac * 50), side * (16 + frac * 18))))
    export_static_glb(parts, "acc_wings_celestial_phoenix.glb", "AccPhoenixWings_AO", 1024, 0.35, join_all=True)

    # 11. acc_wings_starlight_mantle.glb (untinted starmantle_ prefix; brooch flush at Y_bl=0.0, collar & halo seated cleanly at shoulder height Z_bl <= +0.16!)
    clear_scene()
    velvet = gmat("StarMantle_MidnightVelvet", (0.20, 0.22, 0.44), roughness=0.74)
    gold = gmat("StarMantle_StarGold", (0.94, 0.78, 0.30), roughness=0.34, metallic=0.52)
    ribbon = gmat("StarMantle_AstralRibbon", (0.56, 0.86, 0.98), roughness=0.38, emission_srgb=(0.44, 0.80, 0.98), emission_strength=0.9)
    core = gmat("StarMantle_CoreGlow", (1.0, 0.88, 0.46), roughness=0.18, emission_srgb=(1.0, 0.84, 0.38), emission_strength=1.8)
    bm = bmesh.new()
    nx, nz = 14, 14
    grid = [[bm.verts.new((
        (ix / float(nx) * 2.0 - 1.0) * (0.20 + (iz / float(nz)) * 0.66),
        0.028 + (iz / float(nz)) * 0.340 + 0.024 * (1.0 + math.cos((ix / float(nx) * 2.0 - 1.0) * math.pi * 2.0)) * (iz / float(nz)),
        0.04 - (iz / float(nz)) * 0.86 + 0.10 * math.sin(abs(ix / float(nx) * 2.0 - 1.0) * math.pi * 0.5)
    )) for ix in range(nx + 1)] for iz in range(nz + 1)]
    for iz in range(nz):
        for ix in range(nx):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
    mm = bpy.data.meshes.new("StarMantle_Mesh"); bm.to_mesh(mm); bm.free()
    m_obj = bpy.data.objects.new("StarMantle", mm); link_obj(m_obj); m_obj.data.materials.append(velvet)
    sol = m_obj.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.016; sol.offset = 0.0
    bpy.context.view_layer.objects.active = m_obj; bpy.ops.object.modifier_apply(modifier=sol.name); set_smooth(m_obj)
    parts = [
        m_obj,
        add_gem("StarMantleBrooch", gold, (0, 0.032, 0.025), rx=0.064, ry=0.032, rz=0.064),
        add_star("StarMantleCore", core, (0, 0.058, 0.025), r_out=0.040, r_in=0.018, depth=0.018),
        add_prim("torus", "StarMantleHalo", ribbon, loc=(0, 0.145, -0.045), rot_deg=(86, 0, 0), major_radius=0.185, minor_radius=0.011, major_segments=32, minor_segments=8),
    ]
    for sx, sz in [(-0.40, -0.32), (0.40, -0.32), (-0.56, -0.58), (0.56, -0.58), (0.0, -0.50)]:
        t_est = min(1.0, max(0.0, (0.04 - sz) / 0.86))
        u_est = max(-1.0, min(1.0, sx / (0.20 + t_est * 0.66)))
        y_surf = 0.028 + t_est * 0.340 + 0.024 * (1.0 + math.cos(u_est * math.pi * 2.0)) * t_est + 0.014
        parts.append(add_star(f"MantleStar_{sx}_{sz}", gold, (sx, y_surf, sz), r_out=0.046, r_in=0.021, depth=0.016))
    export_static_glb(parts, "acc_wings_starlight_mantle.glb", "AccStarMantle_AO", 1024, 0.35, join_all=True)

    # 12. acc_wings_fairy_leaf.glb (untinted fairyleaf_ prefix; brooch flush at Y_bl=0.0)
    clear_scene()
    emerald = gmat("FairyLeaf_EmeraldBlade", (0.36, 0.82, 0.56), roughness=0.44, emission_srgb=(0.24, 0.70, 0.46), emission_strength=0.65, coat=0.25)
    mint = gmat("FairyLeaf_MintLower", (0.56, 0.92, 0.74), roughness=0.44, emission_srgb=(0.38, 0.80, 0.62), emission_strength=0.55, coat=0.25)
    gold = gmat("FairyLeaf_GoldVein", (0.94, 0.78, 0.30), roughness=0.32, metallic=0.54)
    dew = gmat("FairyLeaf_DewPearl", (0.96, 0.98, 0.94), roughness=0.16, emission_srgb=(0.86, 0.98, 0.90), emission_strength=1.4)
    blossom = gmat("FairyLeaf_BlossomPink", (0.98, 0.68, 0.80), roughness=0.46, emission_srgb=(0.98, 0.58, 0.74), emission_strength=0.65)
    parts = [add_prim("sphere", "LeafBrooch", gold, loc=(0, 0.036, 0.02), scale=(0.085, 0.036, 0.115), segments=14, ring_count=10), add_gem("LeafDew", dew, (0, 0.064, 0.02), rx=0.042, ry=0.022, rz=0.064)]
    for sgn in (-1.0, 1.0):
        parts.append(add_prim("sphere", f"LeafUp_{sgn}", emerald, loc=(sgn * 0.44, 0.152, 0.24), rot_deg=(-14, sgn * -24, sgn * 16), scale=(0.40, 0.018, 0.18), segments=18, ring_count=10))
        parts.append(add_prim("sphere", f"LeafLo_{sgn}", mint, loc=(sgn * 0.34, 0.142, -0.14), rot_deg=(12, sgn * 22, sgn * 14), scale=(0.29, 0.016, 0.13), segments=16, ring_count=10))
        parts.append(build_loft_tube(f"LeafStemU_{sgn}", gold, [(sgn * 0.06, 0.042, 0.06), (sgn * 0.36, 0.152, 0.22), (sgn * 0.74, 0.232, 0.38)], [0.015, 0.012, 0.005], n_seg=8))
        parts.append(build_loft_tube(f"LeafStemL_{sgn}", gold, [(sgn * 0.06, 0.048, -0.04), (sgn * 0.30, 0.152, -0.11), (sgn * 0.56, 0.212, -0.22)], [0.013, 0.010, 0.004], n_seg=8))
        parts.append(add_prim("sphere", f"LeafTipDew_{sgn}", dew, loc=(sgn * 0.78, 0.252, 0.40), radius=0.026, segments=10, ring_count=6))
        parts.append(add_prim("sphere", f"LeafFlower_{sgn}", blossom, loc=(sgn * 0.13, 0.062, 0.09), scale=(0.045, 0.026, 0.045), segments=10, ring_count=6))
    export_static_glb(parts, "acc_wings_fairy_leaf.glb", "AccFairyLeaf_AO", 1024, 0.35, join_all=True)


# ===========================================================================
# 7. GROUP PREVIEW RENDERS (strictly inside %TEMP%/rcr_blender_tmp/)
# ===========================================================================
def render_preview_sheet(title, items, out_png, cam_dist=4.8, cols=6):
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=20)
    world = bpy.data.worlds.new(title + "_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*gpu_utils.srgb_to_lin((0.88, 0.91, 0.96)), 1.0)
        bg.inputs["Strength"].default_value = 0.85

    rows = math.ceil(len(items) / float(cols))
    for idx, (glb_name, rot_z, sc, z_off) in enumerate(items):
        p = os.path.join(OUT_DIR, glb_name)
        if not os.path.exists(p):
            continue
        r = idx // cols
        c = idx % cols
        px = (c - (cols - 1) * 0.5) * 1.45
        pz = ((rows - 1) * 0.5 - r) * 1.25 + z_off
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"Item_{idx}", None)
        link_obj(wrap)
        for rt in roots:
            rt.parent = wrap
        wrap.location = (px, 0.0, pz)
        wrap.rotation_euler = (0.0, 0.0, math.radians(rot_z))
        wrap.scale = (sc, sc, sc)

    for nm, loc, rot, energy, col in [
        ("KeyLight", (4.0, -7.0, 5.0), (math.radians(58), 0, math.radians(24)), 520.0, (1.0, 0.97, 0.92)),
        ("FillLight", (-5.0, -4.5, 3.0), (math.radians(65), 0, math.radians(-45)), 240.0, (0.85, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 4.5
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("SheetCam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("SheetCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -cam_dist, 0.0))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 0.0)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.resolution_x = 1600
    bpy.context.scene.render.resolution_y = 900
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_ASSETS] Saved preview sheet: {out_png}")


def main():
    chicken_only = "--chicken-only" in sys.argv
    headgear_only = "--headgear-only" in sys.argv
    back_only = "--back-only" in sys.argv
    acc_only = "--accessories-only" in sys.argv

    if headgear_only or back_only or acc_only:
        if headgear_only or acc_only:
            build_all_hero_headgear()
        if back_only or acc_only:
            build_all_back_accessories()
        print("[GHIBLI_ASSETS] Rebuilt requested hero accessories cleanly!")
        return

    build_chicken_royal()
    if not chicken_only:
        build_chicken_injury_props()
        build_all_chicken_hats()
        build_all_weapons()
        build_all_hero_headgear()
        build_all_back_accessories()

    # Render clean showcase preview sheets in %TEMP%/rcr_blender_tmp/
    render_preview_sheet("ChickenAndProps", [
        ("chicken_royal.glb", -25, 1.1, -0.65),
        ("chicken_prop_cross_bandaid.glb", -15, 2.2, 0.0),
        ("chicken_prop_single_bandaid.glb", -15, 2.2, 0.0),
        ("chicken_prop_cartoon_bump.glb", -15, 2.2, 0.0),
        ("chicken_prop_gauze_patch.glb", -15, 2.2, 0.0),
        ("chicken_prop_dizzy_stars.glb", 10, 1.3, 0.0),
    ], os.path.join(TMP_DIR, "sheet_chicken_props.png"), cam_dist=6.5, cols=3)

    if chicken_only:
        render_preview_sheet("ChickenFrontAnd3Q", [
            ("chicken_royal.glb", 0, 1.5, -0.90),
            ("chicken_royal.glb", -28, 1.5, -0.90),
            ("chicken_royal.glb", 28, 1.5, -0.90),
        ], os.path.join(TMP_DIR, "chicken_healthy_eyes_preview.png"), cam_dist=4.8, cols=3)
        print("[GHIBLI_ASSETS] Rebuilt chicken_royal.glb (--chicken-only)!")
        return

    render_preview_sheet("Weapons8", [
        ("weapon_axe.glb", 15, 0.85, -0.35),
        ("weapon_mythic_axe.glb", 15, 0.80, -0.35),
        ("weapon_staff.glb", 15, 0.72, -0.35),
        ("weapon_mythic_staff.glb", 15, 0.72, -0.35),
        ("weapon_sniper.glb", 75, 0.85, 0.0),
        ("weapon_mythic_sniper.glb", 75, 0.85, 0.0),
        ("weapon_bow.glb", 65, 0.72, 0.0),
        ("weapon_mythic_bow.glb", 65, 0.72, 0.0),
    ], os.path.join(TMP_DIR, "sheet_weapons.png"), cam_dist=6.8, cols=4)

    render_preview_sheet("ChickenHats18", [
        (fn, -20, 1.25, -1.35) for fn in [
            "chicken_hat_wizard.glb", "chicken_hat_knight.glb", "chicken_hat_ninja.glb",
            "chicken_hat_pirate.glb", "chicken_hat_chef.glb", "chicken_hat_flower_crown.glb",
            "chicken_hat_angel_halo.glb", "chicken_hat_viking_helm.glb", "chicken_hat_bunny_ears.glb",
            "chicken_hat_samurai_kabuto.glb", "chicken_hat_captain_admiral.glb", "chicken_hat_frost_wizard.glb",
            "chicken_hat_dragon_hood.glb", "chicken_hat_star_beret.glb", "chicken_hat_kitsune_ears.glb",
            "chicken_hat_dragon_helm.glb", "chicken_hat_frog_hood.glb", "chicken_hat_rose_beret.glb",
        ]
    ], os.path.join(TMP_DIR, "sheet_chicken_hats.png"), cam_dist=8.2, cols=6)

    render_preview_sheet("HeroHeadgear13", [
        (fn, -20, 2.2, -0.12) for fn in [
            "acc_tiara_valkyrie.glb", "acc_crown_royal.glb", "acc_head_elven_crown.glb",
            "acc_head_dragon_tiara.glb", "acc_head_witch_hat.glb", "acc_head_celestial_helm.glb",
            "acc_head_ranger_hood.glb", "acc_head_frost_diadem.glb", "acc_head_phoenix_crown.glb",
            "acc_head_valkyrie_tiara_gold.glb", "acc_head_royal_cat_ears.glb", "acc_head_sakura_tiara.glb",
            "acc_head_crystal_diadem.glb",
        ]
    ], os.path.join(TMP_DIR, "sheet_hero_headgear.png"), cam_dist=7.2, cols=5)

    render_preview_sheet("HeroBackAcc12", [
        (fn, 165, 0.72, 0.0) for fn in [
            "acc_cape_royal.glb", "acc_arcane_halo.glb", "acc_wings_seraph.glb",
            "acc_wings_dragon.glb", "acc_chicken_plush_pack.glb", "acc_dual_katana_pack.glb",
            "acc_shield_royal_crest.glb", "acc_wings_aurora_seraph.glb", "acc_wings_butterfly_crystal.glb",
            "acc_wings_celestial_phoenix.glb", "acc_wings_starlight_mantle.glb", "acc_wings_fairy_leaf.glb",
        ]
    ], os.path.join(TMP_DIR, "sheet_hero_back_acc.png"), cam_dist=7.5, cols=4)

    print("[GHIBLI_ASSETS] ALL 57 M1A CUSTOM ASSETS BUILT & PREVIEWED!")


if __name__ == "__main__":
    main()
