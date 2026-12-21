"""
Studio Ghibli Storybook Chibi Dwarf Shetland Pony, Unicorn & Pegasus Mounts + Tack Builder (Blender 5.3.1 OptiX)

Rebuilt to exact chibi dwarf pony proportions matching user reference media_1797411467977_1110a73b.jpg:
  - Super-short stubby plump legs (~25% exposed below low chonky pot-belly) + cloud fetlocks + flat hooves
  - Deep pot-bellied barrel + ultra-short cuddly neck + HUGE round chibi head (~1:1 with barrel)
  - Thick pillowy dome mushroom-bob bangs with crisp straight cut above big sparkling anime eyes
  - Long fluffy cheek curtains + 4-puff golden-banded side braid + back-neck braid w/ stars + S-curl tail
  - Refitted zero-clip tack/armor for Horse.glb, Horse_White.glb & 6 mount GLBs

All intermediate .blend files and preview renders are written ONLY to tempfile.gettempdir().
"""

import math
import os
import sys
import tempfile
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MOUNTS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "mounts")
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
TMP_DIR = os.path.join(tempfile.gettempdir(), "rcr_ghibli_mounts")
os.makedirs(MOUNTS_DIR, exist_ok=True)
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)


def srgb_to_lin(col):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in col)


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


def apply_modifiers(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as e:
            print(f"[WARN] modifier_apply {mod.name} on {obj.name}: {e}")


def make_mat(name, base_srgb, roughness=0.62, metallic=0.04, emission_srgb=None, emission_strength=0.0, coat=0.0):
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    if emission_srgb and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (*elin, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    for r_i in range(len(bm_rings) - 1):
        r0 = bm_rings[r_i]
        r1 = bm_rings[r_i + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and len(bm_rings) >= 2:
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


def add_path_loft(name, mat, path_specs, n_seg=22, closed_caps=True):
    """
    Build a smooth, non-collapsing 3D tube strictly perpendicular to curve tangents.
    Each entry in path_specs is either:
      (center_xyz, rx, r_perp) or (center_xyz, rx, r_perp, squash_bottom)
    """
    pts = [Vector(s[0]) for s in path_specs]
    n = len(pts)
    rings = []
    for i in range(n):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()
        if tangent.length_squared < 1e-6:
            tangent = Vector((0.0, 0.0, 1.0))

        hint_x = Vector((1.0, 0.0, 0.0)) if abs(tangent.x) < 0.90 else Vector((0.0, 1.0, 0.0))
        b_dir = tangent.cross(hint_x)
        if b_dir.length_squared < 1e-6:
            b_dir = tangent.cross(Vector((0.0, 0.0, 1.0)))
        b_dir.normalize()
        u_dir = b_dir.cross(tangent).normalized()

        rx = float(path_specs[i][1])
        r_perp = float(path_specs[i][2])
        sq = float(path_specs[i][3]) if len(path_specs[i]) > 3 else 0.0

        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            vx = math.sin(a) * rx
            vy = math.cos(a) * r_perp
            if vy < 0.0 and sq > 0.0:
                vy *= (1.0 - sq * 0.25)
            ring.append(pts[i] + u_dir * vx + b_dir * vy)
        rings.append(ring)
    return add_loft_tube(name, mat, rings, closed_caps=closed_caps)


def add_grid_surface(name, mat, u_steps, v_steps, eval_fn):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    grid = []
    for iu in range(u_steps + 1):
        u = iu / float(u_steps)
        row = []
        for iv in range(v_steps + 1):
            v = iv / float(v_steps)
            row.append(bm.verts.new(eval_fn(u, v)))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    for iu in range(u_steps):
        for iv in range(v_steps):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_sphere(name, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0), segs=20, rings=12, apply_loc=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=apply_loc, rotation=apply_loc, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_cylinder(name, mat, loc, radius=0.2, depth=0.3, rot=(0, 0, 0), verts=22, apply_loc=False):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=apply_loc, rotation=apply_loc, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_rounded_gem(name, mat, center, rx=0.11, ry=0.14, rz=0.06, rot_euler=(0, 0, 0), apply_loc=True):
    return add_sphere(name, mat, center, scale=(rx, ry, rz), rot=rot_euler, segs=18, rings=12, apply_loc=apply_loc)


def add_diamond_gem(name, mat, center, rx=0.055, ry=0.115, rz=0.145, side_sign=1.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    rim_in = 0.20
    outer_pts = [(0.0, ry, 0.0), (0.0, 0.0, rz), (0.0, -ry, 0.0), (0.0, 0.0, -rz)]
    v_in = [bm.verts.new((cx, cy + py, cz + pz)) for _, py, pz in outer_pts]
    v_out = [bm.verts.new((cx + side_sign * rx * 0.45, cy + py * 0.72, cz + pz * 0.72)) for _, py, pz in outer_pts]
    v_apex = bm.verts.new((cx + side_sign * rx, cy, cz))
    v_back = bm.verts.new((cx - side_sign * rx * rim_in, cy, cz))
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v_in[i], v_in[ni], v_out[ni], v_out[i]))
        bm.faces.new((v_out[i], v_out[ni], v_apex))
        bm.faces.new((v_in[ni], v_in[i], v_back))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_star_pin(name, mat, loc, radius=0.072, thickness=0.026, rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    rmat = Euler(rot, "XYZ").to_matrix()
    center = Vector(loc)
    inner_r = radius * 0.46
    ring_f = []
    ring_b = []
    for i in range(10):
        ang = (i / 10.0) * math.tau + math.pi * 0.5
        r = radius if (i % 2 == 0) else inner_r
        px = math.cos(ang) * r
        pz = math.sin(ang) * r
        ring_f.append(bm.verts.new(center + rmat @ Vector((px, -thickness * 0.25, pz))))
        ring_b.append(bm.verts.new(center + rmat @ Vector((px, thickness * 0.25, pz))))
    apex_f = bm.verts.new(center + rmat @ Vector((0.0, -thickness * 0.75, 0.0)))
    apex_b = bm.verts.new(center + rmat @ Vector((0.0, thickness * 0.75, 0.0)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((ring_f[i], ring_f[ni], apex_f))
        bm.faces.new((ring_b[ni], ring_b[i], apex_b))
        bm.faces.new((ring_b[i], ring_b[ni], ring_f[ni], ring_f[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def join_objects(objs, name):
    valid = [o for o in objs if o is not None and o.type == "MESH"]
    if not valid:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = name
    set_smooth(res)
    return res


# ---------------------------------------------------------------------------
# 1. SUPER-CHIBI DWARF SHETLAND PONY RIG + MESH + ANIMATIONS
# ---------------------------------------------------------------------------
# Exact proportions from media_1797411467977_1110a73b.jpg:
#   - ~25% exposed short stubby legs below a low pot-belly (Z ~ 0.78)
#   - Ultra-short neck connecting directly into a HUGE round chibi head
#   - Velvety dome mushroom bangs + long fluffy cheek curtains + 4-puff golden-banded side braid
HORSE_BONES = [
    ("Body", None, (0.0, 0.0, 0.50), (0.0, 0.0, 0.72)),
    ("Back", "Body", (0.0, 0.94, 1.66), (0.0, 0.62, 1.62)),
    ("Torso", "Back", (0.0, 0.50, 1.58), (0.0, 0.12, 1.54)),
    ("Torso2", "Torso", (0.0, 0.00, 1.52), (0.0, -0.38, 1.52)),
    ("Torso3", "Torso2", (0.0, -0.50, 1.54), (0.0, -0.78, 1.64)),
    ("Neck1", "Torso3", (0.0, -0.80, 1.66), (0.0, -0.98, 1.94)),
    ("Neck2", "Neck1", (0.0, -0.98, 1.94), (0.0, -1.14, 2.22)),
    ("Neck3", "Neck2", (0.0, -1.14, 2.22), (0.0, -1.28, 2.48)),
    ("Head", "Neck3", (0.0, -1.28, 2.48), (0.0, -1.96, 2.30)),
    ("Ear1.L", "Head", (0.40, -1.24, 2.98), (0.44, -1.25, 3.14)),
    ("Ear2.L", "Ear1.L", (0.44, -1.25, 3.14), (0.47, -1.26, 3.29)),
    ("Ear3.L", "Ear2.L", (0.47, -1.26, 3.29), (0.49, -1.27, 3.43)),
    ("Ear4.L", "Ear3.L", (0.49, -1.27, 3.43), (0.51, -1.28, 3.56)),
    ("Ear1.R", "Head", (-0.40, -1.24, 2.98), (-0.44, -1.25, 3.14)),
    ("Ear2.R", "Ear1.R", (-0.44, -1.25, 3.14), (-0.47, -1.26, 3.29)),
    ("Ear3.R", "Ear2.R", (-0.47, -1.26, 3.29), (-0.49, -1.27, 3.43)),
    ("Ear4.R", "Ear3.R", (-0.49, -1.27, 3.43), (-0.51, -1.28, 3.56)),
    ("FrontShoulder.L", "Torso2", (0.24, -0.68, 1.24), (0.46, -0.68, 1.24)),
    ("FrontUpperLeg.L", "FrontShoulder.L", (0.46, -0.68, 1.24), (0.46, -0.70, 0.66)),
    ("FrontLowerLeg.L", "FrontUpperLeg.L", (0.46, -0.70, 0.66), (0.46, -0.70, 0.10)),
    ("FrontShoulder.R", "Torso2", (-0.24, -0.68, 1.24), (-0.46, -0.68, 1.24)),
    ("FrontUpperLeg.R", "FrontShoulder.R", (-0.46, -0.68, 1.24), (-0.46, -0.70, 0.66)),
    ("FrontLowerLeg.R", "FrontUpperLeg.R", (-0.46, -0.70, 0.66), (-0.46, -0.70, 0.10)),
    ("BackShoulder.L", "Back", (0.16, 0.76, 1.46), (0.48, 0.76, 1.46)),
    ("BackLeg.L", "BackShoulder.L", (0.48, 0.76, 1.46), (0.48, 0.70, 1.00)),
    ("BackUpperLeg.L", "BackLeg.L", (0.48, 0.70, 1.00), (0.48, 0.86, 0.62)),
    ("BackLowerLeg.L", "BackUpperLeg.L", (0.48, 0.86, 0.62), (0.48, 0.84, 0.10)),
    ("BackShoulder.R", "Back", (-0.16, 0.76, 1.46), (-0.48, 0.76, 1.46)),
    ("BackLeg.R", "BackShoulder.R", (-0.48, 0.76, 1.46), (-0.48, 0.70, 1.00)),
    ("BackUpperLeg.R", "BackLeg.R", (-0.48, 0.70, 1.00), (-0.48, 0.86, 0.62)),
    ("BackLowerLeg.R", "BackUpperLeg.R", (-0.48, 0.86, 0.62), (-0.48, 0.84, 0.10)),
    ("Tail1", "Back", (0.0, 1.12, 1.74), (0.0, 1.40, 1.82)),
    ("Tail2", "Tail1", (0.0, 1.40, 1.82), (0.0, 1.64, 1.56)),
    ("Tail3", "Tail2", (0.0, 1.64, 1.56), (0.0, 1.70, 1.22)),
    ("Tail4", "Tail3", (0.0, 1.70, 1.22), (0.0, 1.80, 0.94)),
    ("Tail5", "Tail4", (0.0, 1.80, 0.94), (0.0, 1.94, 0.88)),
    ("Tail6", "Tail5", (0.0, 1.94, 0.88), (0.0, 2.06, 0.92)),
    ("Tail7", "Tail6", (0.0, 2.06, 0.92), (0.0, 2.14, 0.98)),
]


def build_horse_armature():
    arm_data = bpy.data.armatures.new("AnimalArmatureData")
    arm_obj = bpy.data.objects.new("AnimalArmature", arm_data)
    link_obj(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    ebones = arm_data.edit_bones
    created = {}
    for bname, parent_name, head, tail in HORSE_BONES:
        eb = ebones.new(bname)
        eb.head = Vector(head)
        eb.tail = Vector(tail)
        if (eb.tail - eb.head).length < 0.01:
            eb.tail = eb.head + Vector((0, 0, 0.1))
        # Align roll so local +X is strictly world +X (sagittal pitch axis) for all non-horizontal bones!
        bdir = (eb.tail - eb.head).normalized()
        if abs(bdir.x) < 0.85:
            # Desired local +Z = bdir x (+1, 0, 0) so local +X = (+1, 0, 0) cleanly!
            want_z = Vector((1.0, 0.0, 0.0)).cross(bdir)
            if want_z.length_squared > 1e-6:
                eb.align_roll(want_z.normalized())
        if parent_name and parent_name in created:
            eb.parent = created[parent_name]
        eb.use_connect = False
        created[bname] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def _assign_part_weight(obj, bone_name):
    vg = obj.vertex_groups.get(bone_name) or obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")


def _assign_segment_weights(obj, segments):
    for bname, _, _, _ in segments:
        if obj.vertex_groups.get(bname) is None:
            obj.vertex_groups.new(name=bname)

    for v in obj.data.vertices:
        p = v.co
        weights = {}
        total = 0.0
        for bname, p0, p1, bias in segments:
            a = Vector(p0)
            b = Vector(p1)
            ab = b - a
            len2 = ab.length_squared
            t = 0.0 if len2 < 1e-6 else max(0.0, min(1.0, (p - a).dot(ab) / len2))
            proj = a + ab * t
            d = (p - proj).length / max(0.05, bias)
            w = math.exp(-(d * d) * 3.8)
            if w > 0.005:
                weights[bname] = weights.get(bname, 0.0) + w
                total += w
        if total < 1e-5:
            best_b = segments[0][0]
            best_d = 1e9
            for bname, p0, p1, _ in segments:
                d = (p - (Vector(p0) + Vector(p1)) * 0.5).length
                if d < best_d:
                    best_d = d
                    best_b = bname
            weights = {best_b: 1.0}
            total = 1.0
        for bname, w in weights.items():
            obj.vertex_groups[bname].add([v.index], w / total, "REPLACE")


# Barrel + ultra-short cuddly neck spine shared between mesh builder and smooth shrinkwrap fit proxy
PONY_BODY_SPECS = [
    ((0.0, 1.18, 1.56), 0.20, 0.22, 0.0),
    ((0.0, 1.04, 1.54), 0.60, 0.62, 0.08),
    ((0.0, 0.74, 1.52), 0.79, 0.74, 0.10),
    ((0.0, 0.32, 1.50), 0.82, 0.74, 0.12),
    ((0.0, -0.08, 1.50), 0.80, 0.72, 0.12),
    ((0.0, -0.46, 1.52), 0.79, 0.71, 0.10),
    ((0.0, -0.74, 1.56), 0.75, 0.68, 0.10),
    ((0.0, -0.94, 1.78), 0.62, 0.60, 0.06),
    ((0.0, -1.10, 2.08), 0.54, 0.54, 0.02),
    ((0.0, -1.24, 2.38), 0.46, 0.48, 0.0),
    ((0.0, -1.32, 2.52), 0.38, 0.40, 0.0),
]


def build_ghibli_horse_mesh(is_white=False):
    """
    Build an irresistibly plump, big-headed Studio Ghibli Dwarf Shetland Pony
    matching media_1797411467977_1110a73b.jpg!
    """
    if is_white:
        m_main = make_mat("Main", (0.96, 0.94, 0.92), roughness=0.62)
        m_dark = make_mat("Main_Dark", (0.91, 0.88, 0.87), roughness=0.64)
        m_light = make_mat("Main_Light", (0.99, 0.98, 0.97), roughness=0.72)
        m_muzzle = make_mat("Muzzle_Pink", (0.98, 0.81, 0.83), roughness=0.58)
        m_blush = make_mat("Blush_Pink", (0.97, 0.56, 0.68), roughness=0.60)
        m_hair = make_mat("Hair", (0.94, 0.89, 0.80), roughness=0.64)
        m_hooves = make_mat("Hooves", (0.64, 0.58, 0.52), roughness=0.42, metallic=0.06)
    else:
        m_main = make_mat("Main", (0.68, 0.38, 0.22), roughness=0.62)
        m_dark = make_mat("Main_Dark", (0.58, 0.31, 0.17), roughness=0.66)
        m_light = make_mat("Main_Light", (0.93, 0.86, 0.74), roughness=0.72)
        m_muzzle = make_mat("Muzzle_Pink", (0.92, 0.72, 0.58), roughness=0.58)
        m_blush = make_mat("Blush_Pink", (0.94, 0.52, 0.48), roughness=0.60)
        m_hair = make_mat("Hair", (0.28, 0.17, 0.12), roughness=0.66)
        m_hooves = make_mat("Hooves", (0.34, 0.26, 0.22), roughness=0.42, metallic=0.06)

    m_eye_w = make_mat("Eye_White", (0.99, 0.99, 0.99), roughness=0.16, coat=0.55)
    m_eye_b = make_mat("Eye_Black", (0.10, 0.08, 0.12), roughness=0.12, coat=0.70)
    m_star = make_mat("Mane_StarGold", (0.98, 0.84, 0.34), roughness=0.30, metallic=0.45, coat=0.14)

    parts = []

    # 1. Deep, Plump Low Pot-Bellied Barrel -> Ultra-Short Thick Cuddly Neck -> Huge Chibi Head
    # Belly bottom hangs cleanly at Z ~ 0.78 (exposing only ~25% stubby legs); saddle back at Z ~ 2.22!
    body_obj = add_path_loft("Horse_BodyCore", m_main, PONY_BODY_SPECS, n_seg=26, closed_caps=True)
    _assign_segment_weights(
        body_obj,
        [
            ("Back", (0.0, 1.14, 1.66), (0.0, 0.62, 1.62), 0.80),
            ("Torso", (0.0, 0.58, 1.60), (0.0, 0.12, 1.54), 0.80),
            ("Torso2", (0.0, 0.08, 1.52), (0.0, -0.44, 1.52), 0.80),
            ("Torso3", (0.0, -0.48, 1.54), (0.0, -0.82, 1.66), 0.74),
            ("Neck1", (0.0, -0.80, 1.66), (0.0, -0.98, 1.94), 0.62),
            ("Neck2", (0.0, -0.98, 1.94), (0.0, -1.14, 2.22), 0.56),
            ("Neck3", (0.0, -1.14, 2.22), (0.0, -1.28, 2.48), 0.52),
            ("Head", (0.0, -1.28, 2.48), (0.0, -1.62, 2.54), 0.66),
        ],
    )
    parts.append(body_obj)

    # 2. HUGE Adorable Round Chibi Head (~1:1 with Barrel!), Lush Rosy Muzzle, Nostrils & Smile!
    cranium = add_sphere("Horse_Cranium", m_main, (0.0, -1.32, 2.54), scale=(0.72, 0.72, 0.65), rot=(math.radians(8), 0, 0), segs=26, rings=18)
    _assign_part_weight(cranium, "Head")
    parts.append(cranium)

    muzzle = add_sphere("Horse_Muzzle", m_muzzle, (0.0, -1.94, 2.26), scale=(0.45, 0.37, 0.30), rot=(math.radians(10), 0, 0), segs=24, rings=16)
    _assign_part_weight(muzzle, "Head")
    parts.append(muzzle)

    chin = add_sphere("Horse_Chin", m_muzzle, (0.0, -1.86, 2.04), scale=(0.33, 0.24, 0.14), segs=18, rings=10)
    _assign_part_weight(chin, "Head")
    parts.append(chin)

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        nos = add_sphere(f"Horse_Nostril_{tag}", m_eye_b, (side * 0.165, -2.27, 2.32), scale=(0.040, 0.026, 0.048), rot=(math.radians(14), side * math.radians(-16), 0), segs=10, rings=8)
        _assign_part_weight(nos, "Head")
        parts.append(nos)

    smile_rings = []
    for k in range(11):
        t = (k / 10.0 - 0.5) * 2.0
        sx = t * 0.245
        sy = -2.276 + (t * t) * 0.018
        sz = 2.115 + (t * t) * 0.105
        r = 0.019 - 0.005 * abs(t)
        smile_rings.append([Vector((sx, sy + math.cos(a) * r, sz + math.sin(a) * r)) for a in [s / 8.0 * math.tau for s in range(8)]])
    smile = add_loft_tube("Horse_Smile", m_eye_b, smile_rings, closed_caps=True)
    _assign_part_weight(smile, "Head")
    parts.append(smile)

    # 3. Huge Sparkling Anime Eyes, Curved Sweeping Lashes & Oval Blush Cheeks
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        eye_c = Vector((side * 0.43, -1.86, 2.56))
        erot = (math.radians(8), 0, side * math.radians(-26))
        eye_w = add_sphere(f"Horse_EyeW_{tag}", m_eye_w, eye_c, scale=(0.135, 0.095, 0.162), rot=erot, segs=18, rings=12)
        _assign_part_weight(eye_w, "Head")
        parts.append(eye_w)

        eye_iris = add_sphere(f"Horse_EyeIris_{tag}", m_eye_b, eye_c + Vector((side * 0.026, -0.056, 0.0)), scale=(0.102, 0.072, 0.130), rot=erot, segs=18, rings=12)
        _assign_part_weight(eye_iris, "Head")
        parts.append(eye_iris)

        catch_hi = add_sphere(f"Horse_EyeCatchHi_{tag}", m_eye_w, eye_c + Vector((side * 0.020, -0.114, 0.048)), scale=(0.036, 0.024, 0.038), segs=10, rings=8)
        _assign_part_weight(catch_hi, "Head")
        parts.append(catch_hi)

        catch_lo = add_sphere(f"Horse_EyeCatchLo_{tag}", m_eye_w, eye_c + Vector((side * 0.058, -0.106, -0.040)), scale=(0.019, 0.015, 0.020), segs=8, rings=6)
        _assign_part_weight(catch_lo, "Head")
        parts.append(catch_lo)

        for li, (dx, dy, dz, rx_l, ry_l) in enumerate([
            (0.115, -0.026, 0.110, -32, 22),
            (0.135, -0.006, 0.062, -18, 28),
        ]):
            lash = add_sphere(f"Horse_Lash_{tag}_{li}", m_eye_b, eye_c + Vector((side * dx, dy, dz)), scale=(0.065, 0.024, 0.021), rot=(math.radians(rx_l), side * math.radians(ry_l), 0), segs=8, rings=6)
            _assign_part_weight(lash, "Head")
            parts.append(lash)

        blush = add_sphere(f"Horse_Blush_{tag}", m_blush, (side * 0.54, -1.76, 2.32), scale=(0.105, 0.125, 0.082), rot=(0, 0, side * math.radians(-22)), segs=14, rings=10)
        _assign_part_weight(blush, "Head")
        parts.append(blush)

    # 4. Perky Sculpted Chibi Pony Ears + Pink Inner Ear Cups
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        ear_specs = [
            ((side * 0.40, -1.24, 2.98), 0.138, 0.112),
            ((side * 0.44, -1.25, 3.16), 0.130, 0.100),
            ((side * 0.48, -1.26, 3.36), 0.095, 0.072),
            ((side * 0.51, -1.28, 3.56), 0.036, 0.032),
        ]
        ear = add_path_loft(f"Horse_Ear_{tag}", m_main, ear_specs, n_seg=14, closed_caps=True)
        _assign_segment_weights(
            ear,
            [
                (f"Ear1.{tag}", (side * 0.40, -1.24, 2.98), (side * 0.44, -1.25, 3.14), 0.18),
                (f"Ear2.{tag}", (side * 0.44, -1.25, 3.14), (side * 0.47, -1.26, 3.29), 0.16),
                (f"Ear3.{tag}", (side * 0.47, -1.26, 3.29), (side * 0.49, -1.27, 3.43), 0.14),
                (f"Ear4.{tag}", (side * 0.49, -1.27, 3.43), (side * 0.51, -1.28, 3.56), 0.14),
            ],
        )
        parts.append(ear)

        ear_in = add_sphere(f"Horse_EarInner_{tag}", m_blush, (side * 0.45, -1.32, 3.24), scale=(0.074, 0.034, 0.165), rot=(math.radians(6), side * math.radians(-12), 0), segs=12, rings=8)
        _assign_segment_weights(
            ear_in,
            [
                (f"Ear1.{tag}", (side * 0.40, -1.24, 2.98), (side * 0.44, -1.25, 3.14), 0.18),
                (f"Ear2.{tag}", (side * 0.44, -1.25, 3.14), (side * 0.47, -1.26, 3.29), 0.18),
                (f"Ear3.{tag}", (side * 0.47, -1.26, 3.29), (side * 0.49, -1.27, 3.43), 0.18),
            ],
        )
        parts.append(ear_in)

    # 5. Clean bald pony crown (modular hairstyles are exported separately as mount_hair_*.glb so players can swap styles or go bald!)
    # Keep lush 3-Lock Upturned S-Curl Dwarf Pony Tail directly on the base pony body!
    tail_segments = [
        ("Tail1", (0.0, 1.12, 1.74), (0.0, 1.40, 1.82), 0.28),
        ("Tail2", (0.0, 1.40, 1.82), (0.0, 1.64, 1.56), 0.30),
        ("Tail3", (0.0, 1.64, 1.56), (0.0, 1.70, 1.22), 0.32),
        ("Tail4", (0.0, 1.70, 1.22), (0.0, 1.80, 0.94), 0.30),
        ("Tail5", (0.0, 1.80, 0.94), (0.0, 1.94, 0.88), 0.28),
        ("Tail6", (0.0, 1.94, 0.88), (0.0, 2.06, 0.92), 0.26),
        ("Tail7", (0.0, 2.06, 0.92), (0.0, 2.14, 0.98), 0.24),
    ]
    tail_specs = [
        ((0.0, 1.12, 1.74), 0.14, 0.14),
        ((0.0, 1.40, 1.82), 0.23, 0.23),
        ((0.0, 1.66, 1.58), 0.30, 0.28),
        ((0.0, 1.72, 1.26), 0.30, 0.27),
        ((0.0, 1.80, 0.98), 0.24, 0.22),
        ((0.0, 1.96, 0.88), 0.16, 0.15),
        ((0.0, 2.10, 0.92), 0.095, 0.09),
        ((0.0, 2.18, 0.99), 0.025, 0.025),
    ]
    tail_obj = add_path_loft("Horse_TailMain", m_hair, tail_specs, n_seg=20, closed_caps=True)
    _assign_segment_weights(tail_obj, tail_segments)
    parts.append(tail_obj)

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        lock_specs = [
            ((side * 0.04, 1.38, 1.80), 0.13, 0.13),
            ((side * 0.16, 1.64, 1.54), 0.17, 0.17),
            ((side * 0.17, 1.72, 1.24), 0.17, 0.16),
            ((side * 0.12, 1.82, 0.98), 0.12, 0.11),
            ((side * 0.06, 1.96, 0.90), 0.04, 0.04),
        ]
        lock_obj = add_path_loft(f"Horse_TailLock_{tag}", m_hair, lock_specs, n_seg=14, closed_caps=True)
        _assign_segment_weights(lock_obj, tail_segments)
        parts.append(lock_obj)

    # 6. SUPER-SHORT Stubby Plump Pony Legs (~25% exposed!), Fluffy Cloud Fetlocks & Flat Hooves (Z=0.0)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        fx = side * 0.46
        fy = -0.68

        f_leg_specs = [
            ((fx * 0.55, fy + 0.04, 1.54), 0.26, 0.30),
            ((fx * 0.82, fy + 0.03, 1.26), 0.31, 0.34),
            ((fx * 0.98, fy + 0.01, 0.98), 0.27, 0.29),
            ((fx, fy - 0.01, 0.70), 0.24, 0.25),
            ((fx, fy - 0.02, 0.48), 0.225, 0.235),
            ((fx, fy - 0.02, 0.24), 0.225, 0.235),
        ]
        f_leg = add_path_loft(f"Horse_FrontLeg_{tag}", m_main, f_leg_specs, n_seg=18, closed_caps=True)
        _assign_segment_weights(
            f_leg,
            [
                ("Torso2", (fx * 0.45, fy, 1.56), (fx * 0.85, fy, 1.28), 0.38),
                (f"FrontUpperLeg.{tag}", (fx, fy, 1.24), (fx, fy - 0.02, 0.68), 0.36),
                (f"FrontLowerLeg.{tag}", (fx, fy - 0.02, 0.64), (fx, fy - 0.02, 0.08), 0.34),
            ],
        )
        parts.append(f_leg)

        for pi in range(8):
            pa = pi * math.tau / 8.0
            px = fx + math.cos(pa) * 0.165
            py = (fy - 0.02) + math.sin(pa) * 0.175
            pz = 0.29 + (0.025 if pi % 2 == 0 else -0.015)
            puff = add_sphere(f"Horse_FrontCloudFet_{tag}_{pi}", m_light, (px, py, pz), scale=(0.160, 0.160, 0.140), segs=12, rings=8)
            _assign_part_weight(puff, f"FrontLowerLeg.{tag}")
            parts.append(puff)

        f_hoof_specs = [
            ((fx, fy - 0.02, 0.22), 0.225, 0.235),
            ((fx, fy - 0.03, 0.10), 0.250, 0.260),
            ((fx, fy - 0.03, 0.00), 0.245, 0.255),
        ]
        f_hoof = add_path_loft(f"Horse_FrontHoof_{tag}", m_hooves, f_hoof_specs, n_seg=20, closed_caps=True)
        _assign_part_weight(f_hoof, f"FrontLowerLeg.{tag}")
        parts.append(f_hoof)

        bx = side * 0.48
        b_leg_specs = [
            ((bx * 0.44, 0.78, 1.60), 0.27, 0.32),
            ((bx * 0.76, 0.76, 1.38), 0.32, 0.36),
            ((bx * 0.98, 0.72, 1.10), 0.29, 0.31),
            ((bx, 0.70, 0.92), 0.255, 0.270),
            ((bx, 0.80, 0.70), 0.235, 0.250),
            ((bx, 0.86, 0.50), 0.225, 0.235),
            ((bx, 0.84, 0.24), 0.225, 0.235),
        ]
        b_leg = add_path_loft(f"Horse_BackLeg_{tag}", m_main, b_leg_specs, n_seg=18, closed_caps=True)
        _assign_segment_weights(
            b_leg,
            [
                ("Back", (bx * 0.45, 0.76, 1.62), (bx * 0.84, 0.76, 1.40), 0.38),
                (f"BackLeg.{tag}", (bx, 0.76, 1.44), (bx, 0.70, 1.00), 0.38),
                (f"BackUpperLeg.{tag}", (bx, 0.70, 0.98), (bx, 0.86, 0.62), 0.36),
                (f"BackLowerLeg.{tag}", (bx, 0.86, 0.60), (bx, 0.84, 0.08), 0.34),
            ],
        )
        parts.append(b_leg)

        for pi in range(8):
            pa = pi * math.tau / 8.0
            px = bx + math.cos(pa) * 0.165
            py = 0.84 + math.sin(pa) * 0.175
            pz = 0.29 + (0.025 if pi % 2 == 0 else -0.015)
            puff = add_sphere(f"Horse_BackCloudFet_{tag}_{pi}", m_light, (px, py, pz), scale=(0.160, 0.160, 0.140), segs=12, rings=8)
            _assign_part_weight(puff, f"BackLowerLeg.{tag}")
            parts.append(puff)

        b_hoof_specs = [
            ((bx, 0.84, 0.22), 0.225, 0.235),
            ((bx, 0.84, 0.10), 0.250, 0.260),
            ((bx, 0.84, 0.00), 0.245, 0.255),
        ]
        b_hoof = add_path_loft(f"Horse_BackHoof_{tag}", m_hooves, b_hoof_specs, n_seg=20, closed_caps=True)
        _assign_part_weight(b_hoof, f"BackLowerLeg.{tag}")
        parts.append(b_hoof)

    horse_mesh = join_objects(parts, "Horse")
    return horse_mesh


def bake_horse_animations(arm_obj):
    """
    Bake 5 silky-smooth, full-keyframe equestrian Studio Ghibli pony clips onto AnimalArmature
    with proper Blender 5.3 ActionSlot + NLA strip binding so EVERY leg bone exports full motion!
      - AnimalArmature|Idle        (48f): gentle breathing, ear flicks, sweet curious head sway & wagging tail
      - AnimalArmature|Walk        (32f): authentic 4-beat lateral walk (BL->FL->BR->FR), clear crisp stubby-leg lift & plant
      - AnimalArmature|Trot        (22f): bouncy 2-beat diagonal trot (FL+BR / FR+BL), lively springy hop & brisk stride
      - AnimalArmature|Gallop      (16f): dynamic 3-beat rotary gallop, big front reach, strong hind drive & rocking spine
      - AnimalArmature|Gallop_Jump (24f): joyful tucked mid-air leap!
    Bone axis convention (enforced via align_roll so local +X == world +X):
      - Negative X rot (-deg) swings a downward leg FORWARD (-Y toward head)
      - Positive X rot (+deg) swings a downward leg BACKWARD (+Y toward tail) / bends front knee back
    """
    bpy.context.scene.render.fps = 24
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()

    def set_bone_rot(pb_name, frame, deg_xyz):
        pb = arm_obj.pose.bones.get(pb_name)
        if pb is None:
            return
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = Euler(tuple(math.radians(a) for a in deg_xyz), "XYZ")
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    def set_bone_loc(pb_name, frame, loc_xyz):
        pb = arm_obj.pose.bones.get(pb_name)
        if pb is None:
            return
        pb.location = Vector(loc_xyz)
        pb.keyframe_insert(data_path="location", frame=frame)

    def reset_all_pose():
        for pb in arm_obj.pose.bones:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0.0, 0.0, 0.0)
            pb.location = (0.0, 0.0, 0.0)

    def make_clip(clip_name, frame_end, fn):
        act = bpy.data.actions.new(clip_name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        # Blender 5.3 Slotted Action API: explicitly create & bind the OBJECT slot before keying!
        slot = None
        if hasattr(act, "slots"):
            slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
            if hasattr(arm_obj.animation_data, "action_slot"):
                arm_obj.animation_data.action_slot = slot
        # Key every frame (1-frame step) for silky-smooth looping leg trajectories!
        for f in range(0, frame_end + 1):
            t = f / float(frame_end)
            reset_all_pose()
            fn(t, f)
        # Smooth bezier easing on Blender 5.3 channelbags (with fallback to legacy fcurves)
        fcurves_list = []
        if hasattr(act, "layers") and slot is not None:
            for lay in act.layers:
                for st in lay.strips:
                    if hasattr(st, "channelbag"):
                        cb = st.channelbag(slot)
                        if cb is not None:
                            fcurves_list.extend(cb.fcurves)
        elif hasattr(act, "fcurves"):
            fcurves_list.extend(act.fcurves)
        for fc in fcurves_list:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = clip_name
        strip = track.strips.new(clip_name, 0, act)
        strip.action_frame_start = 0
        strip.action_frame_end = frame_end
        if slot is not None and hasattr(strip, "action_slot"):
            strip.action_slot = slot
        arm_obj.animation_data.action = None
        slot_lbl = getattr(slot, "name_display", getattr(slot, "identifier", "legacy")) if slot else "legacy"
        print(f"[GHIBLI_MOUNTS] Baked clip {clip_name}: frames=0..{frame_end}, fcurves={len(fcurves_list)}, slot={slot_lbl}")

    def _swing_weight(phase_rad):
        """Smooth [0..1] lift envelope peaking cleanly during leg forward-swing recovery phase."""
        return max(0.0, math.sin(phase_rad)) ** 1.35

    def anim_idle(t, f):
        ang = t * math.tau
        set_bone_loc("Body", f, (0.0, math.sin(ang) * 0.022, 0.0))
        set_bone_rot("Torso2", f, (math.sin(ang) * 1.4, 0.0, 0.0))
        set_bone_rot("Neck2", f, (math.sin(ang - 0.5) * 2.4, math.sin(ang * 0.5) * 1.6, 0.0))
        set_bone_rot("Head", f, (math.sin(ang - 0.8) * 3.0, math.cos(ang * 0.5) * 2.2, math.sin(ang * 0.5) * 1.6))
        set_bone_rot("Ear1.L", f, (math.sin(ang * 2.0) * 5.5, 0.0, -math.sin(ang) * 3.0))
        set_bone_rot("Ear1.R", f, (math.cos(ang * 2.0) * 5.5, 0.0, math.cos(ang) * 3.0))
        set_bone_rot("Tail1", f, (math.sin(ang) * 3.5, math.sin(ang * 2.0) * 7.5, 0.0))
        set_bone_rot("Tail3", f, (math.sin(ang - 0.6) * 4.5, math.sin(ang * 2.0 - 0.5) * 9.0, 0.0))

    def anim_walk(t, f):
        # Authentic 4-beat lateral pony walk (BL -> FL -> BR -> FR) with unmistakable cute stubby-leg lifting & planting!
        ang = t * math.tau
        set_bone_loc("Body", f, (0.0, abs(math.sin(ang * 2.0)) * 0.048, 0.0))
        set_bone_rot("Back", f, (math.sin(ang * 2.0) * 2.4, 0.0, math.sin(ang) * 2.6))
        set_bone_rot("Torso", f, (math.sin(ang * 2.0 - 0.4) * 2.2, 0.0, -math.sin(ang) * 2.4))
        set_bone_rot("Torso2", f, (math.sin(ang * 2.0 - 0.8) * 2.0, 0.0, math.sin(ang) * 2.0))
        set_bone_rot("Neck2", f, (math.sin(ang * 2.0 - 0.5) * 4.2, 0.0, 0.0))
        set_bone_rot("Head", f, (-math.sin(ang * 2.0 - 0.9) * 4.8, math.sin(ang) * 1.8, 0.0))
        set_bone_rot("Ear1.L", f, (math.sin(ang * 2.0) * 4.5, 0.0, 0.0))
        set_bone_rot("Ear1.R", f, (math.sin(ang * 2.0 + 0.5) * 4.5, 0.0, 0.0))
        # 4-beat phases: FL=0.25, FR=0.75, BL=0.0, BR=0.50
        for side, ph_f, ph_b in [("L", 0.25 * math.tau, 0.0), ("R", 0.75 * math.tau, 0.50 * math.tau)]:
            # Front leg: -cos swings forward at mid-stance->reach, +sin lifts knee cleanly backward (+X) during swing!
            pf = ang + ph_f
            f_swing = -math.cos(pf)            # -1 (forward reach) -> +1 (back push)
            f_lift = _swing_weight(pf)         # peaks while swinging forward!
            set_bone_rot(f"FrontUpperLeg.{side}", f, (f_swing * 34.0 - f_lift * 14.0, 0.0, 0.0))
            set_bone_rot(f"FrontLowerLeg.{side}", f, (f_lift * 54.0, 0.0, 0.0))

            # Hind leg: -cos reaches forward under belly, hock curls forward (-X) during lift and extends backward on drive!
            pb = ang + ph_b
            b_swing = -math.cos(pb)
            b_lift = _swing_weight(pb)
            set_bone_rot(f"BackLeg.{side}", f, (b_swing * 26.0 - b_lift * 8.0, 0.0, 0.0))
            set_bone_rot(f"BackUpperLeg.{side}", f, (b_lift * 26.0 - max(0.0, b_swing) * 9.0, 0.0, 0.0))
            set_bone_rot(f"BackLowerLeg.{side}", f, (-b_lift * 34.0 + max(0.0, b_swing) * 12.0, 0.0, 0.0))
        set_bone_rot("Tail1", f, (8.0 + math.sin(ang * 2.0) * 5.0, math.sin(ang) * 9.0, 0.0))
        set_bone_rot("Tail3", f, (5.0 + math.sin(ang * 2.0 - 0.6) * 6.0, math.sin(ang - 0.5) * 11.0, 0.0))

    def anim_trot(t, f):
        # Bouncy 2-beat diagonal trot (FL+BR paired vs FR+BL paired) — lively medium-speed chibi jog!
        ang = t * math.tau
        hop = abs(math.sin(ang))
        set_bone_loc("Body", f, (0.0, hop * 0.085, 0.0))
        set_bone_rot("Back", f, (math.sin(ang * 2.0) * 3.8, 0.0, math.sin(ang) * 3.2))
        set_bone_rot("Torso2", f, (math.sin(ang * 2.0 - 0.4) * 3.4, 0.0, -math.sin(ang) * 2.5))
        set_bone_rot("Neck1", f, (-math.sin(ang * 2.0 - 0.4) * 4.5 + 2.0, 0.0, 0.0))
        set_bone_rot("Head", f, (math.sin(ang * 2.0 - 0.8) * 5.2, 0.0, math.sin(ang) * 1.5))
        set_bone_rot("Ear1.L", f, (math.sin(ang * 2.0) * 7.0, 0.0, 0.0))
        set_bone_rot("Ear1.R", f, (math.sin(ang * 2.0) * 7.0, 0.0, 0.0))
        # Diagonal pairs: FL=0 & BR=0; FR=pi & BL=pi
        for side, ph_f, ph_b in [("L", 0.0, math.pi), ("R", math.pi, 0.0)]:
            pf = ang + ph_f
            f_swing = -math.cos(pf)
            f_lift = _swing_weight(pf)
            set_bone_rot(f"FrontUpperLeg.{side}", f, (f_swing * 42.0 - f_lift * 14.0, 0.0, 0.0))
            set_bone_rot(f"FrontLowerLeg.{side}", f, (f_lift * 60.0, 0.0, 0.0))

            pb = ang + ph_b
            b_swing = -math.cos(pb)
            b_lift = _swing_weight(pb)
            set_bone_rot(f"BackLeg.{side}", f, (b_swing * 34.0 - b_lift * 10.0, 0.0, 0.0))
            set_bone_rot(f"BackUpperLeg.{side}", f, (b_lift * 32.0 - max(0.0, b_swing) * 11.0, 0.0, 0.0))
            set_bone_rot(f"BackLowerLeg.{side}", f, (-b_lift * 40.0 + max(0.0, b_swing) * 14.0, 0.0, 0.0))
        set_bone_rot("Tail1", f, (13.0 + math.sin(ang * 2.0) * 7.5, math.sin(ang) * 7.0, 0.0))
        set_bone_rot("Tail3", f, (7.0 + math.sin(ang * 2.0 - 0.7) * 9.0, math.sin(ang - 0.5) * 9.0, 0.0))

    def anim_gallop(t, f):
        # Energetic 3-beat chibi rotary gallop with expressive rocking spine & full front/hind leg reach!
        ang = t * math.tau
        set_bone_loc("Body", f, (0.0, math.sin(ang) * 0.115 + 0.045, 0.0))
        set_bone_rot("Back", f, (math.sin(ang) * 8.5, 0.0, 0.0))
        set_bone_rot("Torso", f, (math.sin(ang - 0.25) * 6.5, 0.0, 0.0))
        set_bone_rot("Torso2", f, (math.sin(ang - 0.5) * 5.8, 0.0, 0.0))
        set_bone_rot("Neck1", f, (-math.sin(ang - 0.45) * 6.8 + 4.0, 0.0, 0.0))
        set_bone_rot("Head", f, (math.sin(ang - 0.85) * 7.2, 0.0, 0.0))
        set_bone_rot("Ear1.L", f, (8.0 + math.sin(ang) * 7.0, 0.0, 0.0))
        set_bone_rot("Ear1.R", f, (8.0 + math.sin(ang + 0.3) * 7.0, 0.0, 0.0))
        # Asymmetric lead phases: BL=0.0, BR=0.22, FL=0.52, FR=0.74
        for side, ph_f, ph_b in [("L", 0.52 * math.tau, 0.0), ("R", 0.74 * math.tau, 0.22 * math.tau)]:
            pf = ang + ph_f
            f_swing = -math.cos(pf)
            f_lift = _swing_weight(pf)
            set_bone_rot(f"FrontUpperLeg.{side}", f, (f_swing * 46.0 - f_lift * 15.0, 0.0, 0.0))
            set_bone_rot(f"FrontLowerLeg.{side}", f, (f_lift * 62.0, 0.0, 0.0))

            pb = ang + ph_b
            b_swing = -math.cos(pb)
            b_lift = _swing_weight(pb)
            set_bone_rot(f"BackLeg.{side}", f, (b_swing * 36.0 - b_lift * 10.0, 0.0, 0.0))
            set_bone_rot(f"BackUpperLeg.{side}", f, (b_lift * 34.0 - max(0.0, b_swing) * 11.0, 0.0, 0.0))
            set_bone_rot(f"BackLowerLeg.{side}", f, (-b_lift * 42.0 + max(0.0, b_swing) * 15.0, 0.0, 0.0))
        set_bone_rot("Tail1", f, (22.0 + math.sin(ang) * 10.0, 0.0, 0.0))
        set_bone_rot("Tail3", f, (12.0 + math.sin(ang - 0.8) * 12.0, 0.0, 0.0))

    def anim_jump(t, f):
        ang = t * math.tau
        lift = math.sin(t * math.pi)
        set_bone_loc("Body", f, (0.0, lift * 0.20, 0.0))
        set_bone_rot("Back", f, (-9.0 + lift * 15.0, 0.0, 0.0))
        set_bone_rot("Neck2", f, (-6.0 * lift, 0.0, 0.0))
        set_bone_rot("Head", f, (6.0 * lift, 0.0, 0.0))
        for side in ("L", "R"):
            set_bone_rot(f"FrontUpperLeg.{side}", f, (-44.0 - 14.0 * lift, 0.0, 0.0))
            set_bone_rot(f"FrontLowerLeg.{side}", f, (62.0 + 12.0 * lift, 0.0, 0.0))
            set_bone_rot(f"BackLeg.{side}", f, (34.0 + 12.0 * lift, 0.0, 0.0))
            set_bone_rot(f"BackUpperLeg.{side}", f, (-14.0, 0.0, 0.0))
            set_bone_rot(f"BackLowerLeg.{side}", f, (22.0, 0.0, 0.0))
        set_bone_rot("Tail1", f, (24.0 + math.sin(ang) * 6.0, 0.0, 0.0))

    make_clip("AnimalArmature|Idle", 48, anim_idle)
    make_clip("AnimalArmature|Walk", 32, anim_walk)
    make_clip("AnimalArmature|Trot", 22, anim_trot)
    make_clip("AnimalArmature|Gallop", 16, anim_gallop)
    make_clip("AnimalArmature|Gallop_Jump", 24, anim_jump)
    reset_all_pose()
    bpy.ops.object.mode_set(mode="OBJECT")


def build_and_export_horse(is_white, out_path):
    clear_scene()
    arm = build_horse_armature()
    mesh_obj = build_ghibli_horse_mesh(is_white=is_white)
    mesh_obj.parent = arm
    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm

    gpu_utils.bake_ao_and_wire_gltf(
        [mesh_obj],
        img_name="HorseWhite_AO" if is_white else "HorseChestnut_AO",
        size=1024,
        samples=16,
        ao_node_samples=16,
        distance=0.22,
        multiply_into_albedo=False,
        skip_mat_keywords=("eye", "blush", "muzzle"),
    )

    bake_horse_animations(arm)

    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_animations=True,
        export_nla_strips=True,
        export_materials="EXPORT",
    )
    print(f"[GHIBLI_MOUNTS] Exported {out_path} ({os.path.getsize(out_path)} bytes)")
    return arm, mesh_obj


# ---------------------------------------------------------------------------
# 2. COZY STORYBOOK MOUNT TACK & ARMOR (6 GLBs refitted to Super-Chibi Dwarf Pony)
# ---------------------------------------------------------------------------
def shrinkwrap_and_solidify(obj, target_mesh, offset=0.05, thickness=0.055, bevel_w=0.014, smooth_iters=4):
    sw = obj.modifiers.new(name="Shrinkwrap", type="SHRINKWRAP")
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.wrap_mode = "OUTSIDE_SURFACE"
    sw.target = target_mesh
    sw.offset = offset
    apply_modifiers(obj)

    if smooth_iters > 0:
        sm = obj.modifiers.new(name="Smooth", type="SMOOTH")
        sm.factor = 0.55
        sm.iterations = smooth_iters
        apply_modifiers(obj)

    sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sol.use_even_offset = False
    apply_modifiers(obj)

    if bevel_w > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(38.0)
        apply_modifiers(obj)
    set_smooth(obj)


def build_saddle_set(horse_fit, mats):
    objs = []

    def cloth_fn(u, v):
        y = -0.50 + u * 1.00
        ang = (v - 0.5) * math.pi * 1.02
        rx = 0.80 + 0.03 * (u ** 1.3)
        rz = 0.72 + 0.04 * math.sin(u * math.pi)
        zc = 1.54 + 0.04 * (u ** 1.3)
        return (math.sin(ang) * rx, y, zc + math.cos(ang) * rz)

    cloth = add_grid_surface("SaddleCloth_Primary", mats["cloth"], 20, 26, cloth_fn)
    shrinkwrap_and_solidify(cloth, horse_fit, offset=0.056, thickness=0.044, bevel_w=0.014)
    objs.append(cloth)

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"

        def hem_fn(u, v, s=side):
            y = -0.51 + u * 1.02
            ang = s * (0.40 + v * 0.11) * math.pi * 1.02
            rx = 0.83 + 0.03 * (u ** 1.3)
            rz = 0.74 + 0.04 * math.sin(u * math.pi)
            zc = 1.54 + 0.04 * (u ** 1.3)
            return (math.sin(ang) * rx, y, zc + math.cos(ang) * rz)

        hem = add_grid_surface(f"SaddleCloth_GoldHem_{tag}", mats["gold"], 18, 4, hem_fn)
        shrinkwrap_and_solidify(hem, horse_fit, offset=0.102, thickness=0.032, bevel_w=0.008)
        objs.append(hem)

        for ep_tag, yb_off in [("Front", -0.50), ("Back", 0.50)]:
            def edge_fn(u, v, s=side, y0=yb_off):
                y = y0 + (u - 0.5) * 0.055
                ang = s * (0.14 + v * 0.37) * math.pi * 1.02
                return (math.sin(ang) * 0.83, y, 1.56 + math.cos(ang) * 0.74)

            piping = add_grid_surface(f"SaddleCloth_{ep_tag}Pipe_{tag}", mats["gold"], 4, 14, edge_fn)
            shrinkwrap_and_solidify(piping, horse_fit, offset=0.100, thickness=0.026, bevel_w=0.006)
            objs.append(piping)

        cx, cy, cz = side * 0.88, 0.24, 1.34
        objs.append(add_diamond_gem(f"FlankCrest_Gold_{tag}", mats["gold"], (cx, cy, cz), 0.042, 0.100, 0.125, side_sign=side))
        objs.append(add_diamond_gem(f"FlankCrest_Gem_{tag}", mats["gem"], (cx + side * 0.024, cy, cz), 0.035, 0.072, 0.092, side_sign=side))

    def seat_fn(u, v):
        y = -0.42 + u * 0.84
        ang = (v - 0.5) * math.pi * 0.72
        center_mask = math.cos((v - 0.5) * math.pi)
        pommel_lift = 0.20 * ((1.0 - min(1.0, u * 3.0)) ** 1.6) * max(0.0, center_mask)
        cantle_lift = 0.23 * (max(0.0, (u - 0.58) / 0.42) ** 1.5) * max(0.0, center_mask)
        return (math.sin(ang) * 0.81, y, 1.58 + math.cos(ang) * 0.68 + pommel_lift + cantle_lift)

    seat = add_grid_surface("WarSaddle_Leather", mats["leather"], 16, 18, seat_fn)
    sol = seat.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.078
    sol.offset = 1.0
    apply_modifiers(seat)
    bev = seat.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.018
    bev.segments = 2
    apply_modifiers(seat)
    set_smooth(seat)
    objs.append(seat)

    girth_rings = []
    for g_i in range(28):
        ang = (g_i / 28.0) * math.tau
        gx = math.sin(ang) * 0.825
        gz = 1.50 + math.cos(ang) * 0.76
        nx, nz = math.sin(ang), math.cos(ang)
        girth_rings.append([Vector((gx + nx * 0.022 * math.sin(a), -0.08 + 0.060 * math.cos(a), gz + nz * 0.022 * math.sin(a))) for a in [s / 8.0 * math.tau for s in range(8)]])
    girth_rings.append(girth_rings[0])
    objs.append(add_loft_tube("WarSaddle_GirthStrap", mats["leather"], girth_rings, closed_caps=False))

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        strap_rings = []
        for k in range(8):
            frac = k / 7.0
            sx = side * (0.83 + 0.025 * math.sin(frac * math.pi * 0.6))
            sy = -0.06 - frac * 0.02
            sz = 1.88 - frac * 0.96
            strap_rings.append([
                Vector((sx - 0.018, sy - 0.038, sz)),
                Vector((sx + 0.018, sy - 0.038, sz)),
                Vector((sx + 0.018, sy + 0.038, sz)),
                Vector((sx - 0.018, sy + 0.038, sz)),
            ])
        objs.append(add_loft_tube(f"StirrupStrap_{tag}", mats["leather"], strap_rings))

        stir_rings = []
        bx, by, bz = side * 0.85, -0.08, 0.84
        pts = [(0.0, 0.115), (0.072, 0.08), (0.10, -0.02), (0.09, -0.095), (0.0, -0.105), (-0.09, -0.095), (-0.10, -0.02), (-0.072, 0.08), (0.0, 0.115)]
        for py_off, pz_off in pts:
            stir_rings.append([Vector((bx + math.cos(a) * 0.020, by + py_off + math.sin(a) * 0.013, bz + pz_off + math.sin(a) * 0.020)) for a in [s / 8.0 * math.tau for s in range(8)]])
        objs.append(add_loft_tube(f"StirrupIron_{tag}", mats["gold"], stir_rings, closed_caps=False))

    return objs


def build_peytral_set(horse_fit, mats):
    """Silk-smooth diagonal royal chest collar + zero-clip evaluated outer pearl gem."""
    objs = []

    def chest_fn(u, v):
        t_side = abs(v - 0.5) * 2.0
        ang = (v - 0.5) * math.pi * 0.72
        shoulder_lift = 0.24 * (t_side ** 1.35)
        dip = 0.11 * (math.cos(ang) ** 1.4) * u
        width_taper = 1.0 - 0.24 * (t_side ** 2.2)
        z = 1.92 + shoulder_lift - u * 0.30 * width_taper - dip
        y_sweep = -0.78 + (t_side ** 1.35) * 0.26
        rx = 0.76 + 0.06 * u
        ry = 0.66 + 0.08 * u
        return (math.sin(ang) * rx, y_sweep - math.cos(ang) * ry, z)

    plate = add_grid_surface("Peytral_ArmorPlate", mats["armor"], 16, 30, chest_fn)
    shrinkwrap_and_solidify(plate, horse_fit, offset=0.042, thickness=0.044, bevel_w=0.012, smooth_iters=5)
    objs.append(plate)

    for tag, ub in [("TopTrim", (0.0, 0.16)), ("BotTrim", (0.84, 1.0))]:
        def trim_fn(u, v, u_b=ub):
            uu = u_b[0] + u * (u_b[1] - u_b[0])
            t_side = abs(v - 0.5) * 2.0
            ang = (v - 0.5) * math.pi * 0.72
            shoulder_lift = 0.24 * (t_side ** 1.35)
            dip = 0.11 * (math.cos(ang) ** 1.4) * uu
            width_taper = 1.0 - 0.24 * (t_side ** 2.2)
            z = 1.92 + shoulder_lift - uu * 0.30 * width_taper - dip
            y_sweep = -0.78 + (t_side ** 1.35) * 0.26
            rx = 0.77 + 0.06 * uu
            ry = 0.67 + 0.08 * uu
            return (math.sin(ang) * rx, y_sweep - math.cos(ang) * ry, z)

        trim = add_grid_surface(f"Peytral_Gold{tag}", mats["gold"], 4, 30, trim_fn)
        shrinkwrap_and_solidify(trim, horse_fit, offset=0.068, thickness=0.028, bevel_w=0.008, smooth_iters=5)
        objs.append(trim)

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eval_plate = plate.evaluated_get(deps)
    me = eval_plate.to_mesh()
    best_y = -1.42
    best_z = 1.72
    try:
        candidates = [v.co for v in me.vertices if abs(v.co.x) < 0.14 and 1.35 < v.co.z < 2.05]
        if candidates:
            front_v = min(candidates, key=lambda c: c.y)
            best_y = front_v.y
            near_front = [c for c in candidates if c.y <= front_v.y + 0.025]
            best_z = sum(c.z for c in near_front) / float(len(near_front))
    finally:
        eval_plate.to_mesh_clear()

    gem_tilt = math.radians(-18)
    objs.append(add_rounded_gem("Peytral_CenterGold", mats["gold"], (0.0, best_y - 0.014, best_z), 0.165, 0.068, 0.205, rot_euler=(gem_tilt, 0, 0)))
    objs.append(add_rounded_gem("Peytral_CenterGem", mats["gem"], (0.0, best_y - 0.055, best_z), 0.115, 0.060, 0.155, rot_euler=(gem_tilt, 0, 0)))
    return objs


def build_chamfron_set(horse_fit, mats):
    """Dainty royal brow tiara tucked cleanly behind the tall unicorn horn on top of dome bangs."""
    objs = []
    crown_specs = []
    for k in range(11):
        t = (k / 10.0 - 0.5) * 2.0
        bx = t * 0.24
        by = -1.42 + abs(t) * 0.09
        bz = 3.28 - (t * t) * 0.06
        r = 0.024 - 0.006 * abs(t)
        crown_specs.append(((bx, by, bz), r, r))
    objs.append(add_path_loft("Chamfron_GoldBrowCrown", mats["gold"], crown_specs, n_seg=10, closed_caps=True))
    objs.append(add_rounded_gem("Chamfron_CrownGem", mats["gem"], (0.0, -1.44, 3.30), 0.052, 0.040, 0.064, rot_euler=(math.radians(-16), 0, 0)))
    return objs


def build_crupper_banner_set(horse_fit, mats):
    """Compact twin gold-trimmed swallowtail pennants rising neatly behind saddle."""
    objs = []

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        p_specs = [
            ((side * 0.26, 0.44, 1.98), 0.032, 0.032),
            ((side * 0.30, 0.52, 2.50), 0.028, 0.028),
            ((side * 0.34, 0.58, 2.98), 0.022, 0.022),
        ]
        objs.append(add_path_loft(f"BannerPole_{tag}", mats["gold"], p_specs, n_seg=10, closed_caps=True))

        finial_specs = [
            ((side * 0.34, 0.58, 2.97), 0.024, 0.024),
            ((side * 0.35, 0.59, 3.04), 0.052, 0.052),
            ((side * 0.355, 0.60, 3.13), 0.032, 0.032),
            ((side * 0.36, 0.61, 3.22), 0.006, 0.006),
        ]
        objs.append(add_path_loft(f"BannerFinial_{tag}", mats["gold"], finial_specs, n_seg=12, closed_caps=True))

        def pen_pt(u, v, sgn=side):
            bx = sgn * (0.34 + u * 0.055 + 0.030 * math.sin(u * math.pi))
            by = 0.57 + u * 0.70 + 0.04 * math.sin(u * math.pi * 1.3)
            v_notch = (1.0 - abs(v - 0.5) * 2.0) * 0.15 * max(0.0, (u - 0.70) / 0.30)
            by -= v_notch
            bz = 2.90 - v * 0.56 + math.sin(u * math.pi * 1.4) * 0.030
            return (bx, by, bz)

        pen = add_grid_surface(f"BannerPennant_{tag}", mats["cloth"], 14, 12, pen_pt)
        sol = pen.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol.thickness = 0.020
        apply_modifiers(pen)
        set_smooth(pen)
        objs.append(pen)

        for btag, v_range in [("Top", (0.0, 0.13)), ("Bot", (0.87, 1.0))]:
            trim = add_grid_surface(
                f"BannerPennant_{btag}Gold_{tag}",
                mats["gold"],
                14,
                3,
                lambda u, vv, vr=v_range, fn=pen_pt: fn(u, vr[0] + vv * (vr[1] - vr[0])),
            )
            tsol = trim.modifiers.new(name="Solidify", type="SOLIDIFY")
            tsol.thickness = 0.028
            apply_modifiers(trim)
            set_smooth(trim)
            objs.append(trim)

    return objs


def build_unicorn_horn_set(horse_fit, mats):
    """Tall graceful pearlescent fluted spiral unicorn horn rising cleanly out of dome bangs."""
    objs = []
    base_rings = []
    for k in range(17):
        a = (k / 16.0) * math.tau
        cx = math.cos(a) * 0.105
        cy = -1.66 - math.sin(a) * 0.032
        cz = 3.16 + math.sin(a) * 0.088
        base_rings.append([Vector((cx + math.cos(a) * math.cos(u) * 0.017, cy - math.sin(u) * 0.017, cz + math.sin(a) * math.cos(u) * 0.017)) for u in [s / 8.0 * math.tau for s in range(8)]])
    objs.append(add_loft_tube("Unicorn_BaseGold", mats["gold"], base_rings, closed_caps=False))

    horn_rings = []
    steps = 24
    for i in range(steps + 1):
        t = i / float(steps)
        cy = -1.66 - t * 0.20
        cz = 3.16 + t * 1.19
        rad = 0.130 * ((1.0 - t) ** 0.72) + 0.012
        ring = []
        for s in range(14):
            a = (s / 14.0) * math.tau + t * math.tau * 3.5
            flute = 1.0 + 0.12 * math.sin(s * 3.0)
            rx = rad * flute * math.cos(a)
            ry_p = rad * flute * math.sin(a)
            ring.append(Vector((rx, cy + ry_p * 0.94, cz + ry_p * 0.20)))
        horn_rings.append(ring)
    objs.append(add_loft_tube("Unicorn_SpiralHorn", mats["gem"], horn_rings, closed_caps=True))
    return objs


def build_pegasus_wings_set(mats):
    """
    Soft, rounded plush Ghibli Pegasus dove wings fitted neatly to chibi pony shoulders:
      PegasusMountWings_Root (EMPTY at 0,0,0)
        ├── PegasusWingL (MESH at (-0.76, -0.10, 1.92))
        └── PegasusWingR (MESH at ( 0.76, -0.10, 1.92))
    """
    root = bpy.data.objects.new("PegasusMountWings_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    link_obj(root)

    wing_objs = []
    for side in (-1.0, 1.0):
        tag = "L" if side < 0 else "R"
        pivot = Vector((side * 0.76, -0.10, 1.92))
        sub_parts = []

        clasp = add_sphere(f"_clasp_{tag}", mats["gold"], (0, 0, 0), scale=(0.13, 0.20, 0.13), segs=14, rings=10, apply_loc=True)
        sub_parts.append(clasp)
        gem = add_rounded_gem(f"_gem_{tag}", mats["gem"], (side * 0.075, -0.035, 0.035), 0.065, 0.088, 0.065, apply_loc=True)
        sub_parts.append(gem)

        def wingfan_fn(u, v, sgn=side):
            arch_z = math.sin(u * math.pi * 0.72) * 0.98 + u * 0.14
            fan_drop = (0.64 + 0.34 * math.sin(u * math.pi * 0.88)) * (1.0 - 0.18 * (u ** 3.0))
            scallop = (abs(math.sin(u * math.pi * 8.0)) ** 0.45) * 0.16 * (v ** 1.6)
            drop = v * fan_drop + scallop
            lx = sgn * (0.10 + u * 1.56 + (1.0 - v) * 0.04)
            ly = 0.04 + (u ** 1.15) * 0.46 + drop * 0.58
            lz = arch_z - drop * 0.52
            return (lx, ly, lz)

        wingfan = add_grid_surface(f"_wingfan_{tag}", mats["cloth"], 32, 12, wingfan_fn)
        sol = wingfan.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = 0.052
        sol.offset = 0.0
        apply_modifiers(wingfan)
        bev = wingfan.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.015
        bev.segments = 2
        apply_modifiers(wingfan)
        set_smooth(wingfan)
        sub_parts.append(wingfan)

        arm_specs = []
        for k in range(12):
            t = k / 11.0
            lx = side * (0.06 + t * 1.58)
            ly = 0.04 + (t ** 1.15) * 0.46
            lz = math.sin(t * math.pi * 0.72) * 1.00 + t * 0.14
            r = 0.068 * (1.0 - t * 0.55)
            arm_specs.append(((lx, ly, lz), r, r))
        sub_parts.append(add_path_loft(f"_arm_{tag}", mats["gold"], arm_specs, n_seg=10, closed_caps=True))

        for ci in range(8):
            frac = ci / 7.0
            cx0 = side * (0.16 + frac * 1.26)
            cy0 = 0.10 + (frac ** 1.12) * 0.38
            cz0 = math.sin(frac * math.pi * 0.72) * 0.96 + frac * 0.12 - 0.03
            clen = 0.40 + 0.15 * math.sin(frac * math.pi * 0.88)
            c_specs = []
            for k in range(5):
                u = k / 4.0
                fx = cx0 + side * (u * 0.14)
                fy = cy0 + u * clen * 0.72
                fz = cz0 - u * clen * 0.42
                w = 0.138 * math.sin(max(0.25, 1.0 - u * 0.55) * math.pi * 0.55)
                th = 0.040 * (1.0 - u * 0.55)
                c_specs.append(((fx, fy, fz), w, th))
            sub_parts.append(add_path_loft(f"_cfeather_{tag}_{ci}", mats["cloth"], c_specs, n_seg=14, closed_caps=True))

        wing = join_objects(sub_parts, f"PegasusWing{tag}")
        wing.location = pivot
        wing.parent = root
        wing_objs.append(wing)

    return root, wing_objs


def export_armor_glb(objs, out_path, ao_name, ao_size=512, root_obj=None):
    mesh_objs = [o for o in objs if o.type == "MESH"]
    gpu_utils.bake_ao_and_wire_gltf(
        mesh_objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.45,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    if root_obj is not None:
        root_obj.select_set(True)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root_obj or objs[0]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=(root_obj is None),
        export_materials="EXPORT",
    )
    print(f"[GHIBLI_MOUNTS] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


# ---------------------------------------------------------------------------
# 3. MODULAR STUDIO GHIBLI DWARF PONY HAIRSTYLES (6 GLBs + Bald/None option!)
# ---------------------------------------------------------------------------
def _make_hair_mats():
    return {
        "hair": make_mat("Hair", (0.94, 0.89, 0.80), roughness=0.62),
        "accent": make_mat("Hair_Accent", (0.95, 0.44, 0.62), roughness=0.46, coat=0.14),
        "gold": make_mat("Mane_StarGold", (0.98, 0.84, 0.34), roughness=0.28, metallic=0.48, coat=0.16),
        "pearl": make_mat("Hair_Pearl", (0.99, 0.97, 0.94), roughness=0.20, coat=0.45),
    }


def add_cranial_hair_shell(
    name,
    mat,
    theta_front_deg=56.0,
    theta_side_deg=106.0,
    theta_back_deg=140.0,
    r_pad=0.048,
    thickness=0.056,
    nape_flare=0.18,
    nape_curl=0.036,
    horn_dimple=0.024,
    center_part_notch_deg=0.0,
    u_steps=16,
    v_steps=36,
):
    """Build a closed, watertight 360-degree Studio Ghibli cranial hair hood strictly outside Horse_Cranium and upper Neck."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()

    cranium_center = Vector((0.0, -1.32, 2.54))
    rot_m = Euler((math.radians(8.0), 0.0, 0.0), "XYZ").to_matrix()

    def _eval_shell_pt(u, a, is_outer):
        sa = math.sin(a)
        ca = math.cos(a)
        if ca >= 0.0:
            th_max_deg = theta_side_deg + (theta_front_deg - theta_side_deg) * (ca ** 1.35)
            if center_part_notch_deg > 0.0 and ca > 0.78:
                th_max_deg -= center_part_notch_deg * (((ca - 0.78) / 0.22) ** 1.5)
        else:
            th_max_deg = theta_side_deg + (theta_back_deg - theta_side_deg) * ((-ca) ** 1.15)

        theta = u * math.radians(th_max_deg)
        st = math.sin(theta)
        ct = math.cos(theta)
        ux = st * sa
        uy = -st * ca
        uz = ct

        p_base = cranium_center + (rot_m @ Vector((0.72 * ux, 0.72 * uy, 0.65 * uz)))

        # Keep ear roots cleanly exposed above hairline without burying inner ear cups
        d_ear = min(
            math.hypot(p_base.x - 0.41, p_base.y + 1.24),
            math.hypot(p_base.x + 0.41, p_base.y + 1.24),
        )
        ear_atten = 1.0
        if uz > 0.45 and d_ear < 0.22:
            ear_atten = 0.42 + 0.58 * (d_ear / 0.22)

        # Keep Unicorn horn gold base ring (0, -1.66, 3.16) cleanly seated on crown without ugly forehead gaps
        horn_atten = 1.0
        if horn_dimple > 0.0 and uy < -0.10:
            d_horn = math.hypot(p_base.x, p_base.y + 1.66)
            if d_horn < 0.16:
                horn_atten = max(0.35, 1.0 - (horn_dimple / max(thickness, 0.01)) * (1.0 - d_horn / 0.16))

        if is_outer:
            rim_t = 1.0 if u < 0.90 else (0.58 + 0.42 * math.cos(((u - 0.90) / 0.10) * math.pi * 0.5))
            pad = r_pad + thickness * ear_atten * horn_atten * rim_t
        else:
            pad = r_pad * (0.78 + 0.22 * ear_atten)

        p = cranium_center + (rot_m @ Vector(((0.72 + pad) * ux, (0.72 + pad) * uy, (0.65 + pad) * uz)))

        # Flare nape cleanly outside upper Neck2/Neck3 (which reach back to Y=-0.56 around Z=2.08)
        if uy > 0.12 and u > 0.36:
            t_nape = ((u - 0.36) / 0.64) ** 1.25
            p.y += nape_flare * uy * t_nape
        if is_outer and nape_curl > 0.0 and u > 0.78 and uy > -0.15:
            t_curl = (u - 0.78) / 0.22
            curl_dir = Vector((ux, max(0.0, uy), 0.0))
            if curl_dir.length_squared > 1e-6:
                curl_dir.normalize()
                p += curl_dir * (nape_curl * math.sin(t_curl * math.pi * 0.5))
        return p

    o_top = bm.verts.new(_eval_shell_pt(0.0, 0.0, True))
    i_top = bm.verts.new(_eval_shell_pt(0.0, 0.0, False))

    o_rings = []
    i_rings = []
    for iu in range(1, u_steps + 1):
        u = iu / float(u_steps)
        o_row = []
        i_row = []
        for iv in range(v_steps):
            a = (iv / float(v_steps)) * math.tau
            o_row.append(bm.verts.new(_eval_shell_pt(u, a, True)))
            i_row.append(bm.verts.new(_eval_shell_pt(u, a, False)))
        o_rings.append(o_row)
        i_rings.append(i_row)

    bm.verts.ensure_lookup_table()
    for iv in range(v_steps):
        iv_n = (iv + 1) % v_steps
        bm.faces.new((o_top, o_rings[0][iv], o_rings[0][iv_n]))
        bm.faces.new((i_top, i_rings[0][iv_n], i_rings[0][iv]))

    for r in range(u_steps - 1):
        for iv in range(v_steps):
            iv_n = (iv + 1) % v_steps
            bm.faces.new((o_rings[r][iv], o_rings[r + 1][iv], o_rings[r + 1][iv_n], o_rings[r][iv_n]))
            bm.faces.new((i_rings[r][iv_n], i_rings[r + 1][iv_n], i_rings[r + 1][iv], i_rings[r][iv]))

    for iv in range(v_steps):
        iv_n = (iv + 1) % v_steps
        bm.faces.new((o_rings[-1][iv], i_rings[-1][iv], i_rings[-1][iv_n], o_rings[-1][iv_n]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_hair_mushroom_braid(hm):
    """1. mount_hair_mushroom_braid.glb — Signature dome mushroom-bob bangs, cheek curtains, 4-puff golden side braid & back braid w/ 3 stars!"""
    m_hair = hm["hair"]
    m_star = hm["gold"]
    parts = []

    # Seamless 360-deg cranial hood covering top, temples & full back skull/nape so ZERO cranium clips behind back braid
    parts.append(add_cranial_hair_shell(
        "HairMB_SkullCap",
        m_hair,
        theta_front_deg=56.0,
        theta_side_deg=108.0,
        theta_back_deg=142.0,
        r_pad=0.048,
        thickness=0.056,
        nape_flare=0.19,
        nape_curl=0.032,
        horn_dimple=0.0,
    ))

    # Plush continuous petal-scalloped mushroom bangs dome hovering cleanly above eyes (Z=2.78)
    def bangs_apron_fn(u, v):
        ang = (v - 0.5) * 2.0 * math.radians(70.0)
        z = 3.26 - u * 0.48 - (u * u * 0.012) * math.cos(v * math.pi * 10.0)
        petal = 1.0 + 0.020 * math.sin(u * math.pi * 0.9) * math.cos(v * math.pi * 10.0)
        rx = (0.18 + math.sin(u * math.pi * 0.56) * 0.56) * petal
        ry = (0.18 + math.sin(u * math.pi * 0.56) * 0.57) * petal
        x = math.sin(ang) * rx
        y = -1.34 - math.cos(ang) * ry
        return (x, y, z)

    bangs_apron = add_grid_surface("HairMB_BangsApron", m_hair, 14, 28, bangs_apron_fn)
    bsol = bangs_apron.modifiers.new("Solidify", "SOLIDIFY")
    bsol.thickness = 0.095
    bsol.offset = 1.0
    bsol.use_even_offset = True
    apply_modifiers(bangs_apron)
    bbev = bangs_apron.modifiers.new("Bevel", "BEVEL")
    bbev.width = 0.016
    bbev.segments = 2
    apply_modifiers(bangs_apron)
    parts.append(bangs_apron)

    for bi in range(9):
        frac = bi / 8.0 - 0.5
        ang = frac * 2.0 * math.radians(56.0)
        s_x, c_y = math.sin(ang), math.cos(ang)
        z_bot = 2.775 + (0.006 if bi % 2 == 0 else -0.005)
        lock_specs = [
            ((s_x * 0.52, -1.34 - c_y * 0.52, 2.94), 0.080, 0.068),
            ((s_x * 0.69, -1.35 - c_y * 0.70, 2.85), 0.110, 0.088),
            ((s_x * 0.71, -1.36 - c_y * 0.72, z_bot + 0.03), 0.105, 0.085),
            ((s_x * 0.69, -1.36 - c_y * 0.70, z_bot), 0.060, 0.052),
        ]
        parts.append(add_path_loft(f"HairMB_Fringe_{bi}", m_hair, lock_specs, n_seg=12, closed_caps=True))

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for k, y_off in enumerate([-0.14, 0.06, 0.25, 0.42]):
            x_top = 0.54 if k < 3 else 0.40
            x_mid = 0.77 if k < 3 else 0.62
            sb_specs = [
                ((side * x_top, -1.32 + y_off * 0.85, 3.02), 0.145, 0.125),
                ((side * (x_top + 0.18), -1.30 + y_off, 2.72), 0.185, 0.150),
                ((side * x_mid, -1.26 + y_off * 1.05, 2.34), 0.195, 0.155),
                ((side * (x_mid - 0.03), -1.22 + y_off * 1.10, 1.98 - k * 0.04), 0.145, 0.120),
                ((side * (x_mid - 0.10), -1.18 + y_off * 1.10, 1.84 - k * 0.04), 0.052, 0.046),
            ]
            parts.append(add_path_loft(f"HairMB_Bob_{tag}_{k}", m_hair, sb_specs, n_seg=14, closed_caps=True))

    for sbi, (loc, sc, rdeg) in enumerate([
        ((-0.74, -1.24, 2.50), (0.145, 0.145, 0.165), (12, -16, 14)),
        ((-0.78, -1.20, 2.24), (0.150, 0.150, 0.170), (14, -14, 12)),
        ((-0.80, -1.17, 1.96), (0.145, 0.145, 0.165), (12, -12, 10)),
        ((-0.78, -1.14, 1.70), (0.125, 0.125, 0.140), (10, -10, 8)),
    ]):
        parts.append(add_sphere(f"HairMB_SideBraid_{sbi}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=16, rings=10, apply_loc=True))

    for bti, (bloc, brot) in enumerate([
        ((-0.76, -1.22, 2.37), (14, 12, 0)),
        ((-0.79, -1.185, 2.09), (12, 10, 0)),
        ((-0.79, -1.155, 1.82), (10, 8, 0)),
    ]):
        parts.append(add_cylinder(f"HairMB_BraidBand_{bti}", m_star, bloc, radius=0.128, depth=0.052, rot=tuple(math.radians(a) for a in brot), verts=18, apply_loc=True))

    parts.append(add_path_loft("HairMB_Crest", m_hair, [
        ((0.00, -1.04, 2.94), 0.18, 0.17),
        ((-0.02, -0.96, 2.64), 0.20, 0.20),
        ((-0.04, -0.84, 2.30), 0.19, 0.19),
        ((-0.06, -0.72, 1.98), 0.16, 0.17),
        ((-0.07, -0.66, 1.76), 0.12, 0.13),
    ], n_seg=16, closed_caps=True))

    for bi, (loc, sc, rdeg) in enumerate([
        ((-0.07, -0.92, 2.78), (0.155, 0.145, 0.165), (14, -18, 22)),
        ((0.06, -0.88, 2.64), (0.155, 0.145, 0.165), (14, 18, -22)),
        ((-0.10, -0.82, 2.48), (0.160, 0.150, 0.165), (16, -22, 24)),
        ((0.04, -0.78, 2.34), (0.160, 0.150, 0.165), (16, 18, -22)),
        ((-0.12, -0.74, 2.18), (0.155, 0.145, 0.160), (14, -20, 20)),
        ((-0.02, -0.70, 2.04), (0.145, 0.140, 0.155), (12, 16, -18)),
        ((-0.10, -0.68, 1.88), (0.130, 0.130, 0.140), (10, -16, 14)),
    ]):
        parts.append(add_sphere(f"HairMB_BackBraid_{bi}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=16, rings=10, apply_loc=True))

    for si_idx, (sloc, srdeg) in enumerate([
        ((0.18, -0.84, 2.70), (10, -20, 74)),
        ((0.16, -0.72, 2.34), (10, -20, 70)),
        ((-0.24, -0.82, 2.52), (10, 20, -68)),
    ]):
        parts.append(add_star_pin(f"HairMB_Star_{si_idx}", m_star, sloc, radius=0.088, thickness=0.036, rot=tuple(math.radians(a) for a in srdeg)))

    return [join_objects(parts, "MountHair_MushroomBraid")]


def build_hair_royal_crest(hm):
    """2. mount_hair_royal_crest.glb — Classic cute Shetland fluffy arched crest mane + lush layered swept forelock curls!"""
    m_hair = hm["hair"]
    m_gold = hm["gold"]
    parts = []

    # Plump layered S-curve Shetland forelock fanning cleanly around horn socket above eyes!
    forelock_curves = [
        [((0.00, -1.38, 3.20), 0.135, 0.115), ((0.12, -1.78, 3.10), 0.175, 0.140), ((0.25, -1.96, 2.89), 0.145, 0.115), ((0.31, -1.90, 2.75), 0.042, 0.040)],
        [((-0.02, -1.40, 3.18), 0.130, 0.110), ((-0.15, -1.80, 3.07), 0.165, 0.135), ((-0.27, -1.95, 2.88), 0.130, 0.105), ((-0.34, -1.87, 2.75), 0.040, 0.038)],
        [((0.06, -1.30, 3.23), 0.140, 0.120), ((0.14, -1.60, 3.25), 0.145, 0.122), ((0.22, -1.84, 3.12), 0.105, 0.088), ((0.24, -1.94, 2.97), 0.036, 0.036)],
        [((-0.06, -1.32, 3.22), 0.130, 0.114), ((-0.15, -1.62, 3.23), 0.135, 0.115), ((-0.23, -1.86, 3.10), 0.095, 0.080), ((-0.26, -1.93, 2.95), 0.034, 0.034)],
        [((0.18, -1.34, 3.12), 0.125, 0.105), ((0.42, -1.66, 2.96), 0.135, 0.110), ((0.52, -1.76, 2.76), 0.080, 0.070), ((0.50, -1.70, 2.64), 0.032, 0.032)],
    ]
    for fi, specs in enumerate(forelock_curves):
        parts.append(add_path_loft(f"HairRC_Forelock_{fi}", m_hair, specs, n_seg=14, closed_caps=True))

    # Continuous plush crest spine core underneath tufts so zero skin gaps show between puffs from behind!
    parts.append(add_path_loft("HairRC_CrestSpine", m_hair, [
        ((0.0, -1.24, 3.18), 0.17, 0.16),
        ((0.0, -0.96, 3.00), 0.19, 0.21),
        ((0.0, -0.74, 2.66), 0.19, 0.22),
        ((0.0, -0.62, 2.26), 0.18, 0.20),
        ((0.0, -0.58, 1.84), 0.13, 0.15),
    ], n_seg=16, closed_caps=True))

    # 8 pillowy overlapping classic Shetland mane tufts arching smoothly down back of neck!
    tuft_specs = [
        ((0.0, -1.22, 3.22), (0.21, 0.25, 0.20), (10, 0, 0)),
        ((0.0, -1.04, 3.09), (0.23, 0.27, 0.22), (20, 0, 0)),
        ((0.0, -0.89, 2.91), (0.24, 0.27, 0.22), (26, 0, 0)),
        ((0.0, -0.78, 2.70), (0.24, 0.26, 0.21), (28, 0, 0)),
        ((0.0, -0.70, 2.46), (0.24, 0.25, 0.21), (26, 0, 0)),
        ((0.0, -0.64, 2.22), (0.22, 0.24, 0.20), (24, 0, 0)),
        ((0.0, -0.60, 1.98), (0.20, 0.22, 0.18), (20, 0, 0)),
        ((0.0, -0.57, 1.78), (0.16, 0.18, 0.15), (14, 0, 0)),
    ]
    for ti, (loc, sc, rdeg) in enumerate(tuft_specs):
        parts.append(add_sphere(f"HairRC_Tuft_{ti}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=18, rings=12, apply_loc=True))

    # Cute side-draped mane wisps framing upper neck on both sides
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        parts.append(add_path_loft(f"HairRC_SideTuft_{tag}", m_hair, [
            ((side * 0.14, -1.04, 2.98), 0.13, 0.12),
            ((side * 0.34, -0.92, 2.62), 0.17, 0.14),
            ((side * 0.42, -0.80, 2.24), 0.15, 0.13),
            ((side * 0.36, -0.74, 1.92), 0.055, 0.048),
        ], n_seg=12, closed_caps=True))

    parts.append(add_star_pin("HairRC_BrowStar", m_gold, (0.17, -1.96, 2.99), radius=0.078, thickness=0.032, rot=(math.radians(-16), math.radians(-14), 0)))
    return [join_objects(parts, "MountHair_RoyalCrest")]


def build_hair_twin_pigtails(hm):
    """3. mount_hair_twin_pigtails.glb — Seamless hooded center-part curtain bangs + twin bouncy pigtails with satin ribbon bows!"""
    m_hair = hm["hair"]
    m_acc = hm["accent"]
    m_gold = hm["gold"]
    parts = []

    # Tight-fitting 360-deg cranial hood + rolled nape bob hem (sits neatly UNDERNEATH proud bangs & curls!)
    parts.append(add_cranial_hair_shell(
        "HairTP_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=140.0,
        r_pad=0.032,
        thickness=0.038,
        nape_flare=0.19,
        nape_curl=0.045,
        horn_dimple=0.018,
        center_part_notch_deg=6.0,
    ))

    # Center-parted soft curtain bangs curving PROUDLY outside skull shell (Y=-1.92..-2.04) down past forehead rim!
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for bi, (x_end, y_mid, y_end, z_end, rad) in enumerate([
            (0.24, -2.01, -1.96, 2.81, 0.115),
            (0.42, -1.94, -1.87, 2.78, 0.120),
            (0.58, -1.81, -1.73, 2.72, 0.116),
            (0.70, -1.64, -1.56, 2.64, 0.106),
        ]):
            parts.append(add_path_loft(f"HairTP_Curtain_{tag}_{bi}", m_hair, [
                ((side * (0.06 + bi * 0.05), -1.52 + bi * 0.05, 3.16 - bi * 0.02), 0.102, 0.085),
                ((side * (x_end * 0.65), y_mid, 3.01 - bi * 0.02), rad, rad * 0.84),
                ((side * x_end, y_end, z_end), rad * 0.94, rad * 0.78),
                ((side * (x_end + 0.05), y_end + 0.10, z_end - 0.10), 0.046, 0.040),
            ], n_seg=12, closed_caps=True))

        # Subtle sculpted nape-curl bob transition under each ear/pigtail base for cute rear silhouette
        parts.append(add_path_loft(f"HairTP_BackSwoop_{tag}", m_hair, [
            ((side * 0.20, -0.78, 2.86), 0.18, 0.14),
            ((side * 0.44, -0.72, 2.52), 0.21, 0.16),
            ((side * 0.56, -0.82, 2.20), 0.18, 0.15),
            ((side * 0.64, -1.04, 2.12), 0.14, 0.12),
        ], n_seg=12, closed_caps=True))

        # Big bouncy 4-puff curly Ghibli twin pigtails sweeping joyfully outward & down both sides!
        pt_puffs = [
            ((side * 0.72, -1.24, 2.82), (0.19, 0.18, 0.19), (8, side * 18, 0)),
            ((side * 0.86, -1.20, 2.52), (0.21, 0.20, 0.22), (10, side * 14, 0)),
            ((side * 0.90, -1.16, 2.18), (0.20, 0.19, 0.21), (8, side * 8, 0)),
            ((side * 0.84, -1.14, 1.88), (0.16, 0.16, 0.17), (6, side * -8, 0)),
            ((side * 0.78, -1.14, 1.66), (0.095, 0.095, 0.11), (0, side * -14, 0)),
        ]
        for pi, (loc, sc, rdeg) in enumerate(pt_puffs):
            parts.append(add_sphere(f"HairTP_Pigtail_{tag}_{pi}", m_hair, loc, scale=sc, rot=tuple(math.radians(a) for a in rdeg), segs=18, rings=12, apply_loc=True))

        # Crisp satin ribbon bow + golden knot + twin fluttering ribbon tails at top of each pigtail!
        bx, by, bz = side * 0.68, -1.28, 2.96
        parts.append(add_sphere(f"HairTP_BowKnot_{tag}", m_gold, (bx, by, bz), scale=(0.062, 0.056, 0.056), segs=12, rings=8, apply_loc=True))
        parts.append(add_sphere(f"HairTP_BowLoopF_{tag}", m_acc, (bx + side * 0.04, by - 0.11, bz + 0.04), scale=(0.055, 0.115, 0.080), rot=(math.radians(16), side * math.radians(24), 0), segs=14, rings=10, apply_loc=True))
        parts.append(add_sphere(f"HairTP_BowLoopB_{tag}", m_acc, (bx + side * 0.04, by + 0.11, bz + 0.04), scale=(0.055, 0.115, 0.080), rot=(math.radians(-16), side * math.radians(24), 0), segs=14, rings=10, apply_loc=True))
        for ti, y_t in enumerate([-0.055, 0.055]):
            parts.append(add_path_loft(f"HairTP_BowTail_{tag}_{ti}", m_acc, [
                ((bx + side * 0.02, by + y_t * 0.5, bz - 0.02), 0.028, 0.016),
                ((bx + side * 0.14, by + y_t * 1.4, bz - 0.18), 0.036, 0.016),
                ((bx + side * 0.22, by + y_t * 1.8, bz - 0.34), 0.024, 0.012),
            ], n_seg=8, closed_caps=True))

    return [join_objects(parts, "MountHair_TwinPigtails")]


def build_hair_princess_waves(hm):
    """4. mount_hair_princess_waves.glb — Smooth royal forehead bangs, sculpted cascading spiral ringlets, wavy back mantle & golden star-studded hairband!"""
    m_hair = hm["hair"]
    m_gold = hm["gold"]
    m_pearl = hm["pearl"]
    parts = []

    # Tight-fitting 360-deg cranial hood (sits cleanly UNDERNEATH sculpted bangs & golden headband!)
    parts.append(add_cranial_hair_shell(
        "HairPW_SkullCap",
        m_hair,
        theta_front_deg=50.0,
        theta_side_deg=105.0,
        theta_back_deg=142.0,
        r_pad=0.032,
        thickness=0.038,
        nape_flare=0.20,
        nape_curl=0.036,
        horn_dimple=0.018,
    ))

    # Hugging contoured side-swept royal bangs proud ON TOP of the front hairline (zero helmet sink or floating stick!)
    bang_arcs = [
        # Right-swept main crescent waves parted cleanly below horn (X=-0.26 -> +0.66)
        [(-0.26, -1.82, 3.05, 0.095), (-0.02, -2.01, 2.95, 0.112), (0.28, -1.98, 2.87, 0.112), (0.56, -1.76, 2.77, 0.102), (0.69, -1.58, 2.58, 0.046)],
        [(-0.36, -1.77, 3.02, 0.095), (-0.12, -1.98, 2.92, 0.110), (0.18, -1.99, 2.84, 0.108), (0.48, -1.81, 2.77, 0.098), (0.65, -1.60, 2.62, 0.044)],
        [(0.06, -1.79, 3.07, 0.092), (0.30, -1.93, 2.96, 0.108), (0.55, -1.78, 2.86, 0.104), (0.71, -1.56, 2.64, 0.048)],
        # Cute complementary left-temple crescent hime locks (-0.24 -> -0.71)
        [(-0.24, -1.83, 3.03, 0.095), (-0.45, -1.86, 2.91, 0.108), (-0.65, -1.71, 2.75, 0.100), (-0.72, -1.54, 2.54, 0.046)],
        [(-0.36, -1.78, 2.99, 0.092), (-0.57, -1.76, 2.86, 0.104), (-0.72, -1.58, 2.67, 0.090), (-0.70, -1.48, 2.48, 0.044)],
    ]
    for si, pts in enumerate(bang_arcs):
        specs = [((px, py, pz), rad, rad * 0.72) for (px, py, pz, rad) in pts]
        parts.append(add_path_loft(f"HairPW_SweptBang_{si}", m_hair, specs, n_seg=12, closed_caps=True))

    # 3 lush corkscrew spiral princess ringlets cascading down BOTH left & right shoulders!
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for ri, (x_base, y_base, z_len, amp) in enumerate([
            (0.68, -1.44, 1.12, 0.09),
            (0.74, -1.16, 1.24, 0.10),
            (0.56, -0.88, 1.16, 0.085),
        ]):
            ringlet_specs = []
            for k in range(16):
                u = k / 15.0
                ang = u * math.tau * 2.1 + ri * 1.1
                rx = side * (x_base + 0.08 * math.sin(u * math.pi)) + math.cos(ang) * amp * (0.5 + 0.5 * u)
                ry = y_base + u * 0.14 + math.sin(ang) * amp * (0.5 + 0.5 * u)
                rz = 2.96 - u * z_len
                r_tube = 0.115 * (1.0 - 0.55 * (u ** 1.4)) + 0.025
                ringlet_specs.append(((rx, ry, rz), r_tube, r_tube * 0.88))
            parts.append(add_path_loft(f"HairPW_Ringlet_{tag}_{ri}", m_hair, ringlet_specs, n_seg=12, closed_caps=True))

    # Sculpted wavy princess back-veil curls fanning organically down rear neck (replaces flat boxy sheet!)
    for wi, x_off in enumerate([-0.36, -0.22, -0.08, 0.08, 0.22, 0.36]):
        w_specs = []
        phase = wi * 0.9
        for k in range(11):
            u = k / 10.0
            wx = x_off * (1.0 + u * 0.22) + math.sin(u * math.pi * 2.2 + phase) * 0.055
            wy = (-0.86 + (abs(x_off) * 0.26)) + u * 0.36 - (u * u * 0.04) + math.cos(u * math.pi * 2.0 + phase) * 0.032
            wz = 2.86 - u * 1.16
            rad_w = (0.145 - abs(x_off) * 0.08) * (1.0 - 0.45 * (u ** 1.5)) + 0.025
            w_specs.append(((wx, wy, wz), rad_w, rad_w * 0.82))
        parts.append(add_path_loft(f"HairPW_BackWave_{wi}", m_hair, w_specs, n_seg=12, closed_caps=True))

    # Golden Alice hairband arching neatly outside skull shell with 3 star pins & pearl beads!
    band_specs = []
    for k in range(19):
        a = (k / 18.0 - 0.5) * math.pi * 1.12
        bx = math.sin(a) * 0.775
        by = -1.29 + abs(math.sin(a)) * 0.06
        bz = 2.57 + math.cos(a) * 0.700
        band_specs.append(((bx, by, bz), 0.036, 0.026))
    parts.append(add_path_loft("HairPW_GoldBand", m_gold, band_specs, n_seg=10, closed_caps=True))

    for pi_idx, (sx, sy, sz, ry_deg) in enumerate([
        (-0.34, -1.31, 3.21, 26),
        (0.00, -1.29, 3.30, 0),
        (0.34, -1.31, 3.21, -26),
    ]):
        parts.append(add_star_pin(f"HairPW_BandStar_{pi_idx}", m_gold, (sx, sy, sz), radius=0.082, thickness=0.032, rot=(math.radians(-18), math.radians(ry_deg), 0)))
        parts.append(add_sphere(f"HairPW_BandPearl_{pi_idx}", m_pearl, (sx, sy - 0.035, sz), scale=(0.032, 0.028, 0.032), segs=10, rings=8, apply_loc=True))

    return [join_objects(parts, "MountHair_PrincessWaves")]


def build_hair_cloud_puff(hm):
    """5. mount_hair_cloud_puff.glb — Super-fluffy Ghibli cotton-cloud curly puffs backed by full cranial hood so ZERO skull/neck gaps appear anywhere!"""
    m_hair = hm["hair"]
    m_acc = hm["accent"]
    m_pearl = hm["pearl"]
    parts = []

    # Watertight full cranial hood strictly underneath puffs — guarantees 0% white skull or neck poke-through at ANY angle!
    parts.append(add_cranial_hair_shell(
        "HairCP_SkullCap",
        m_hair,
        theta_front_deg=55.0,
        theta_side_deg=106.0,
        theta_back_deg=139.0,
        r_pad=0.048,
        thickness=0.056,
        nape_flare=0.18,
        nape_curl=0.032,
        horn_dimple=0.026,
    ))

    # Pillowy overlapping cotton-cloud curls framing forehead, crown, temples, AND densely woven back mane!
    cloud_puffs = [
        # Forehead fluffy puffs (Z ~ 2.92..3.18)
        ((-0.52, -1.66, 2.94), 0.22),
        ((-0.34, -1.86, 2.98), 0.22),
        ((-0.14, -1.94, 3.00), 0.21),
        ((0.14, -1.94, 3.00), 0.21),
        ((0.34, -1.86, 2.98), 0.22),
        ((0.52, -1.66, 2.94), 0.22),
        # Crown & temple-bridge puffs behind horn (no bare seams between dome and sides!)
        ((-0.36, -1.52, 3.16), 0.24),
        ((0.36, -1.52, 3.16), 0.24),
        ((-0.24, -1.40, 3.24), 0.25),
        ((0.00, -1.26, 3.27), 0.27),
        ((0.24, -1.40, 3.24), 0.25),
        ((0.00, -1.10, 3.20), 0.26),
        # Cheek & side cloud curls
        ((-0.74, -1.42, 2.66), 0.23),
        ((0.74, -1.42, 2.66), 0.23),
        ((-0.78, -1.22, 2.36), 0.24),
        ((0.78, -1.22, 2.36), 0.24),
        ((-0.70, -1.10, 2.04), 0.22),
        ((0.70, -1.10, 2.04), 0.22),
        # Dense overlapping honeycomb back-of-head & nape cloud mane (shifted well outside Cranium Y=-0.60 & Neck2 Y=-0.56!)
        ((-0.44, -0.96, 2.86), 0.24),
        ((0.00, -0.94, 3.02), 0.27),
        ((0.44, -0.96, 2.86), 0.24),
        ((-0.24, -0.80, 2.82), 0.26),
        ((0.24, -0.80, 2.82), 0.26),
        ((0.00, -0.68, 2.74), 0.27),
        ((-0.46, -0.86, 2.52), 0.25),
        ((0.46, -0.86, 2.52), 0.25),
        ((-0.24, -0.68, 2.48), 0.26),
        ((0.24, -0.68, 2.48), 0.26),
        ((0.00, -0.60, 2.42), 0.27),
        ((-0.38, -0.78, 2.18), 0.24),
        ((0.38, -0.78, 2.18), 0.24),
        ((-0.18, -0.62, 2.14), 0.24),
        ((0.18, -0.62, 2.14), 0.24),
        ((0.00, -0.54, 2.08), 0.24),
        ((-0.22, -0.64, 1.90), 0.21),
        ((0.22, -0.64, 1.90), 0.21),
        ((0.00, -0.54, 1.84), 0.22),
    ]
    for ci, (loc, rad) in enumerate(cloud_puffs):
        sx = rad * (1.06 if ci % 2 == 0 else 0.96)
        sy = rad * 0.98
        sz = rad * (0.94 if ci % 3 == 0 else 1.04)
        parts.append(add_sphere(f"HairCP_Puff_{ci}", m_hair, loc, scale=(sx, sy, sz), segs=16, rings=10, apply_loc=True))

    # 5 tiny cute sakura-pearl blossom dots playfully tucked among the cloud curls!
    for fi, floc in enumerate([
        (-0.46, -1.86, 3.06),
        (0.46, -1.86, 3.06),
        (-0.78, -1.32, 2.52),
        (0.78, -1.32, 2.52),
        (0.00, -1.22, 3.46),
    ]):
        parts.append(add_sphere(f"HairCP_FlowerCore_{fi}", m_pearl, floc, scale=(0.048, 0.048, 0.048), segs=10, rings=8, apply_loc=True))
        for pi in range(5):
            pa = pi * math.tau / 5.0
            px = floc[0] + math.cos(pa) * 0.056
            py = floc[1] - 0.015
            pz = floc[2] + math.sin(pa) * 0.056
            parts.append(add_sphere(f"HairCP_FlowerPet_{fi}_{pi}", m_acc, (px, py, pz), scale=(0.034, 0.026, 0.034), segs=8, rings=6, apply_loc=True))

    return [join_objects(parts, "MountHair_CloudPuff")]


def build_hair_topknot_bun(hm):
    """6. mount_hair_topknot_bun.glb — Full seamless cranial topknot coiffure, overlapping baby bangs & high bun w/ gold cord & bell!"""
    m_hair = hm["hair"]
    m_acc = hm["accent"]
    m_gold = hm["gold"]
    parts = []

    # Watertight full cranial hood covering entire crown, forehead hairline, temples & full back of skull/nape!
    parts.append(add_cranial_hair_shell(
        "HairTB_SkullCap",
        m_hair,
        theta_front_deg=54.0,
        theta_side_deg=106.0,
        theta_back_deg=139.0,
        r_pad=0.050,
        thickness=0.058,
        nape_flare=0.18,
        nape_curl=0.032,
        horn_dimple=0.025,
    ))

    # Neat overlapping rounded baby-bangs fringe blending seamlessly off forehead hairline above eyes (Z ~ 2.83)
    for bi in range(9):
        frac = bi / 8.0 - 0.5
        ang = frac * 2.0 * math.radians(54.0)
        sx, cy = math.sin(ang), math.cos(ang)
        parts.append(add_path_loft(f"HairTB_BabyBang_{bi}", m_hair, [
            ((sx * 0.56, -1.34 - cy * 0.58, 3.06), 0.105, 0.082),
            ((sx * 0.72, -1.35 - cy * 0.74, 2.94), 0.118, 0.090),
            ((sx * 0.73, -1.36 - cy * 0.75, 2.83), 0.072, 0.058),
        ], n_seg=12, closed_caps=True))

    # Cute side ear-framing temple wisps & swept-up gather ridges toward the high topknot!
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        parts.append(add_path_loft(f"HairTB_TempleWisp_{tag}", m_hair, [
            ((side * 0.62, -1.40, 2.96), 0.105, 0.085),
            ((side * 0.76, -1.38, 2.60), 0.115, 0.090),
            ((side * 0.70, -1.34, 2.26), 0.055, 0.048),
        ], n_seg=12, closed_caps=True))
        parts.append(add_path_loft(f"HairTB_Gather_{tag}", m_hair, [
            ((side * 0.34, -0.78, 2.86), 0.13, 0.10),
            ((side * 0.22, -0.96, 3.16), 0.13, 0.11),
            ((side * 0.08, -1.10, 3.34), 0.12, 0.10),
        ], n_seg=10, closed_caps=True))

    # Plump high Ghibli topknot bun perched neatly behind unicorn horn (Y=-1.14, Z=3.48) between ears!
    parts.append(add_sphere("HairTB_BunMain", m_hair, (0.0, -1.14, 3.48), scale=(0.31, 0.29, 0.26), segs=22, rings=14, apply_loc=True))
    # Subtle swirled bun ridges
    for sw_i in range(4):
        sa = sw_i * math.tau / 4.0
        parts.append(add_sphere(f"HairTB_BunSwirl_{sw_i}", m_hair, (math.cos(sa) * 0.16, -1.14 + math.sin(sa) * 0.14, 3.52), scale=(0.15, 0.14, 0.15), segs=14, rings=10, apply_loc=True))

    # Soft fan ponytail crest cascading gracefully behind the bun over the full skull cap!
    parts.append(add_path_loft("HairTB_BunTail", m_hair, [
        ((0.0, -0.92, 3.36), 0.14, 0.12),
        ((0.0, -0.68, 2.98), 0.18, 0.15),
        ((0.0, -0.58, 2.54), 0.17, 0.14),
        ((0.0, -0.56, 2.12), 0.08, 0.07),
    ], n_seg=14, closed_caps=True))

    # Braided golden silk cord wrapping snugly around the bun base + ribbon bow + miniature brass bell charm!
    cord_rings = []
    for k in range(25):
        a = (k / 24.0) * math.tau
        cx = math.cos(a) * 0.285
        cy = -1.14 + math.sin(a) * 0.265
        cz = 3.29 + math.sin(a * 6.0) * 0.010
        cord_rings.append([Vector((cx + math.cos(a) * math.cos(u) * 0.036, cy + math.sin(a) * math.cos(u) * 0.036, cz + math.sin(u) * 0.036)) for u in [s / 8.0 * math.tau for s in range(8)]])
    parts.append(add_loft_tube("HairTB_GoldCord", m_gold, cord_rings, closed_caps=False))

    # Crimson-pink ribbon bow on front-side of bun + little golden bell!
    parts.append(add_sphere("HairTB_BowCenter", m_gold, (0.0, -1.42, 3.32), scale=(0.055, 0.048, 0.052), segs=12, rings=8, apply_loc=True))
    parts.append(add_sphere("HairTB_BowLoopL", m_acc, (0.11, -1.41, 3.35), scale=(0.105, 0.048, 0.072), rot=(0, math.radians(-18), math.radians(-12)), segs=14, rings=10, apply_loc=True))
    parts.append(add_sphere("HairTB_BowLoopR", m_acc, (-0.11, -1.41, 3.35), scale=(0.105, 0.048, 0.072), rot=(0, math.radians(18), math.radians(12)), segs=14, rings=10, apply_loc=True))
    parts.append(add_sphere("HairTB_Bell", m_gold, (0.24, -1.28, 3.20), scale=(0.072, 0.072, 0.076), segs=14, rings=10, apply_loc=True))

    return [join_objects(parts, "MountHair_TopknotBun")]


def render_mounts_preview(out_png):
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(MOUNTS_DIR, "Horse.glb"))
    for o in bpy.context.selected_objects:
        if o.parent is None:
            o.location = (-2.05, 0.0, 0.0)
            o.rotation_euler = (0, 0, math.radians(-82))
    bpy.ops.import_scene.gltf(filepath=os.path.join(CUSTOM_DIR, "mount_hair_mushroom_braid.glb"))
    for o in bpy.context.selected_objects:
        if o.parent is None:
            o.location = (-2.05, 0.0, 0.0)
            o.rotation_euler = (0, 0, math.radians(-82))

    bpy.ops.import_scene.gltf(filepath=os.path.join(MOUNTS_DIR, "Horse_White.glb"))
    for o in bpy.context.selected_objects:
        if o.parent is None:
            o.location = (2.05, 0.0, 0.0)
            o.rotation_euler = (0, 0, math.radians(28))

    for fn in ["mount_hair_mushroom_braid.glb", "mount_saddle.glb", "mount_peytral.glb", "mount_chamfron.glb", "mount_crupper_banner.glb", "mount_unicorn_horn.glb", "mount_wings_pegasus.glb"]:
        bpy.ops.import_scene.gltf(filepath=os.path.join(CUSTOM_DIR, fn))
        for o in bpy.context.selected_objects:
            if o.parent is None:
                o.location = (2.05, 0.0, 0.0)
                o.rotation_euler = (0, 0, math.radians(28))

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("GhibliMountPreview")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.58, 0.78, 0.94, 1.0)
        bg.inputs["Strength"].default_value = 0.9

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=8.5, depth=0.3, location=(0.0, 0.0, -0.15))
    ground = bpy.context.active_object
    ground.data.materials.append(make_mat("MeadowFloor", (0.56, 0.76, 0.44), roughness=0.82))

    bpy.ops.object.light_add(type="SUN", location=(6.0, -8.0, 10.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(52), 0, math.radians(34))

    bpy.ops.object.light_add(type="AREA", location=(-6.0, -6.0, 5.0))
    fill = bpy.context.active_object
    fill.data.energy = 240.0
    fill.data.size = 5.0

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 38.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam)
    cam.location = Vector((0.0, -9.6, 2.7))
    cam.rotation_euler = (Vector((0.0, -0.1, 1.75)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_MOUNTS] Rendered preview: {out_png}")


def main():
    only_hair = "--only-hair" in sys.argv
    if not only_hair:
        build_and_export_horse(False, os.path.join(MOUNTS_DIR, "Horse.glb"))
        build_and_export_horse(True, os.path.join(MOUNTS_DIR, "Horse_White.glb"))

        clear_scene()
        mats = {
            "cloth": make_mat("Mount_Cloth_Primary", (0.28, 0.52, 0.84), roughness=0.68, metallic=0.02),
            "armor": make_mat("Mount_Armor_Plate", (0.42, 0.64, 0.90), roughness=0.42, metallic=0.14, coat=0.10),
            "gold": make_mat("Mount_Gold_Trim", (0.94, 0.76, 0.30), roughness=0.34, metallic=0.45, coat=0.12),
            "leather": make_mat("Mount_Leather", (0.48, 0.28, 0.16), roughness=0.66, metallic=0.02),
            "gem": make_mat("Mount_Gem_Glow", (0.88, 0.92, 1.0), roughness=0.18, metallic=0.04, coat=0.38, emission_srgb=(0.76, 0.88, 1.0), emission_strength=0.65),
        }

        # Build a 100% smooth, legless & hairless core proxy for shrinkwrap so collar/saddle never catch braids or legs!
        fit_obj = add_path_loft("__HorseFitRef__", mats["cloth"], PONY_BODY_SPECS, n_seg=28, closed_caps=True)
        fit_obj.hide_render = True

        saddle_objs = build_saddle_set(fit_obj, mats)
        peytral_objs = build_peytral_set(fit_obj, mats)
        chamfron_objs = build_chamfron_set(fit_obj, mats)
        crupper_objs = build_crupper_banner_set(fit_obj, mats)
        horn_objs = build_unicorn_horn_set(fit_obj, mats)
        wings_root, wing_objs = build_pegasus_wings_set(mats)

        for obj in list(bpy.data.objects):
            if obj.name in ("__HorseFitRef__", "Horse", "AnimalArmature") or obj.name.startswith("RootNode"):
                bpy.data.objects.remove(obj, do_unlink=True)

        export_armor_glb(saddle_objs, os.path.join(CUSTOM_DIR, "mount_saddle.glb"), "MountSaddle_AO", 1024)
        export_armor_glb(peytral_objs, os.path.join(CUSTOM_DIR, "mount_peytral.glb"), "MountPeytral_AO", 512)
        export_armor_glb(chamfron_objs, os.path.join(CUSTOM_DIR, "mount_chamfron.glb"), "MountChamfron_AO", 512)
        export_armor_glb(crupper_objs, os.path.join(CUSTOM_DIR, "mount_crupper_banner.glb"), "MountCrupper_AO", 512)
        export_armor_glb(horn_objs, os.path.join(CUSTOM_DIR, "mount_unicorn_horn.glb"), "MountUnicorn_AO", 512)
        export_armor_glb(wing_objs, os.path.join(CUSTOM_DIR, "mount_wings_pegasus.glb"), "MountPegasusWings_AO", 512, root_obj=wings_root)

    # Export all 6 Modular Studio Ghibli Dwarf Pony Hairstyles cleanly in isolated scenes!
    hair_jobs = [
        ("mount_hair_mushroom_braid.glb", "MountHairMushroomBraid_AO", build_hair_mushroom_braid),
        ("mount_hair_royal_crest.glb", "MountHairRoyalCrest_AO", build_hair_royal_crest),
        ("mount_hair_twin_pigtails.glb", "MountHairTwinPigtails_AO", build_hair_twin_pigtails),
        ("mount_hair_princess_waves.glb", "MountHairPrincessWaves_AO", build_hair_princess_waves),
        ("mount_hair_cloud_puff.glb", "MountHairCloudPuff_AO", build_hair_cloud_puff),
        ("mount_hair_topknot_bun.glb", "MountHairTopknotBun_AO", build_hair_topknot_bun),
    ]
    for fn, ao_nm, builder_fn in hair_jobs:
        clear_scene()
        hm = _make_hair_mats()
        h_objs = builder_fn(hm)
        export_armor_glb(h_objs, os.path.join(CUSTOM_DIR, fn), ao_nm, 512)

    if not only_hair:
        blend_tmp = os.path.join(TMP_DIR, "ghibli_mounts.blend")
        bpy.ops.wm.save_as_mainfile(filepath=blend_tmp)
        preview_png = os.path.join(TMP_DIR, "ghibli_mounts_preview.png")
        render_mounts_preview(preview_png)


if __name__ == "__main__":
    main()
