"""
Milestone M1B — Studio Ghibli World, Nature, Props, Village, Boss & Landmarks Builder (Blender 5.3.1 OptiX)

Rebuilds all 73 world/nature/prop/village/boss/event/landmark .glb models in cohesive Studio Ghibli
storybook style while preserving exact Y=0 ground-center origins, AABB footprints/heights,
walkable bridge/pier decks, walk-through arch openings, and animated subnode names & pivots.

All intermediate .blend files and preview renders are written ONLY to tempfile.gettempdir().
"""

import math
import os
import random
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
NATURE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "nature")
PROPS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "props")
VILLAGE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "village")
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
TMP_DIR = os.path.join(tempfile.gettempdir(), "rcr_ghibli_world")
for d in (NATURE_DIR, PROPS_DIR, VILLAGE_DIR, CUSTOM_DIR, TMP_DIR):
    os.makedirs(d, exist_ok=True)


# ---------------------------------------------------------------------------
# CORE HELPERS & GHIBLI MATERIAL PALETTE
# ---------------------------------------------------------------------------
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
        except Exception:
            pass


def make_mat(name, base_srgb, roughness=0.68, metallic=0.04, emission_srgb=None, emission_strength=0.0, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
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


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), bevel_w=0.0, **kw):
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("vertices", 16),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 16),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 16),
            ring_count=kw.get("ring_count", 10),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 24),
            minor_segments=kw.get("minor_segments", 10),
            major_radius=kw.get("major_radius", 0.5),
            minor_radius=kw.get("minor_radius", 0.08),
            location=loc,
            rotation=rot,
        )
    elif kind == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=kw.get("subdivisions", 2), radius=1.0, location=loc, rotation=rot)

    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_w > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(35.0)
        apply_modifiers(obj)
    if kind in ("cyl", "cube", "cone"):
        es = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(42.0)
        apply_modifiers(obj)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_loft(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    for r_i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[r_i], bm_rings[r_i + 1]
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


def add_grid(name, mat, u_steps, v_steps, eval_fn, thickness=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    grid = [[bm.verts.new(eval_fn(iu / float(u_steps), iv / float(v_steps))) for iv in range(v_steps + 1)] for iu in range(u_steps + 1)]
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
    if thickness > 0.0:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
        apply_modifiers(obj)
    set_smooth(obj)
    return obj


def join_objs(objs, name):
    valid = [o for o in objs if o is not None and o.type == "MESH" and len(o.data.polygons) > 0]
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


def add_soft_puff(name, mat, loc, scale=(1, 1, 1), seed=1, wob=0.10):
    obj = add_prim("ico", name, mat, loc=loc, scale=scale, subdivisions=2)
    rng = random.Random(seed)
    for v in obj.data.vertices:
        n = v.co.normalized()
        d = 1.0 + rng.uniform(-wob, wob)
        v.co *= d
        if v.co.z < 0:
            v.co.z *= 0.82
    set_smooth(obj)
    return obj


def add_gable_infill(name, mat, trim_mat, cx, cy, z_eave, width_x, depth_y, peak_h, overhang=0.22, eave_flare=0.14, add_truss=True):
    """Watertight curved-top Ghibli gable attic wall matching add_flared_gable_roof() with optional half-timber beams."""
    parts = []
    hx = width_x * 0.5 + overhang
    wx_half = max(0.08, width_x * 0.5 - 0.015)
    dy_half = max(0.06, depth_y * 0.5 - 0.015)
    n_seg = 12
    z_bot = z_eave - 0.06

    def z_at(x_val):
        t = min(0.995, abs(x_val - cx) / max(0.01, hx))
        return max(z_eave - 0.02, z_eave + peak_h * ((1.0 - t) ** 1.38) + eave_flare * (t ** 3.2) * 0.35 - 0.045)

    mesh = bpy.data.meshes.new(name + "_GableMesh")
    obj = bpy.data.objects.new(name + "_Gable", mesh)
    link_obj(obj)
    bm = bmesh.new()

    front_top, front_bot = [], []
    back_top, back_bot = [], []
    for i in range(n_seg + 1):
        u = (i / float(n_seg)) * 2.0 - 1.0
        xv = cx + u * wx_half
        zt = z_at(xv)
        front_bot.append(bm.verts.new((xv, cy - dy_half, z_bot)))
        front_top.append(bm.verts.new((xv, cy - dy_half, zt)))
        back_bot.append(bm.verts.new((xv, cy + dy_half, z_bot)))
        back_top.append(bm.verts.new((xv, cy + dy_half, zt)))

    for i in range(n_seg):
        try:
            bm.faces.new((front_bot[i], front_bot[i + 1], front_top[i + 1], front_top[i]))
            bm.faces.new((back_bot[i + 1], back_bot[i], back_top[i], back_top[i + 1]))
            bm.faces.new((front_top[i], front_top[i + 1], back_top[i + 1], back_top[i]))
            bm.faces.new((back_bot[i], back_bot[i + 1], front_bot[i + 1], front_bot[i]))
        except ValueError:
            pass
    try:
        bm.faces.new((back_bot[0], front_bot[0], front_top[0], back_top[0]))
        bm.faces.new((front_bot[-1], back_bot[-1], back_top[-1], front_top[-1]))
    except ValueError:
        pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    es = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    apply_modifiers(obj)
    set_smooth(obj)
    parts.append(obj)

    if add_truss and trim_mat is not None and width_x >= 1.2 and peak_h >= 0.45:
        for sy in (-1.0, 1.0):
            ty = cy + sy * (dy_half + 0.015)
            # Horizontal eave timber beam + attic collar tie + vertical king post
            parts.append(add_prim("cube", f"{name}_EaveBeam_{int(sy)}", trim_mat, loc=(cx, ty, z_eave + 0.03), scale=(width_x + 0.05, 0.075, 0.09), bevel_w=0.01))
            collar_z = z_eave + peak_h * 0.46
            collar_w = width_x * 0.52
            parts.append(add_prim("cube", f"{name}_Collar_{int(sy)}", trim_mat, loc=(cx, ty, collar_z), scale=(collar_w, 0.065, 0.075), bevel_w=0.01))
            kp_h = peak_h * 0.86
            parts.append(add_prim("cube", f"{name}_KingPost_{int(sy)}", trim_mat, loc=(cx, ty, z_eave + kp_h * 0.5), scale=(0.085, 0.070, kp_h), bevel_w=0.01))
            # Diagonal storybook timber struts
            for sx in (-1.0, 1.0):
                parts.append(add_prim(
                    "cube", f"{name}_Strut_{int(sy)}_{int(sx)}", trim_mat,
                    loc=(cx + sx * width_x * 0.22, ty, z_eave + peak_h * 0.24),
                    rot=(0.0, math.radians(-sx * 36.0), 0.0),
                    scale=(0.065, 0.060, peak_h * 0.44),
                    bevel_w=0.008,
                ))
    return parts


def add_flared_gable_roof(name, mat, trim_mat, cx, cy, z_eave, width_x, depth_y, peak_h, overhang=0.22, eave_flare=0.14, gable_mat=None, add_truss=True):
    """Cozy Howl's/Kiki-style concave flared gable roof with optional watertight gable attic infill."""
    parts = []
    hx = width_x * 0.5 + overhang
    hy = depth_y * 0.5 + overhang

    def roof_fn(u, v):
        # u along length Y (-hy..+hy), v across arch (-hx..0..+hx)
        y = cy - hy + u * (2.0 * hy)
        s = (v - 0.5) * 2.0  # -1..+1
        t = abs(s)
        x = cx + s * hx
        # Gentle concave swoop upward at ridge & flared eaves
        z = z_eave + peak_h * ((1.0 - t) ** 1.38) + eave_flare * (t ** 3.2) * 0.35
        return (x, y, z)

    parts.append(add_grid(name + "_Shell", mat, 8, 12, roof_fn, thickness=0.08))
    # Ridge timber beam & finials
    parts.append(add_prim("cyl", name + "_Ridge", trim_mat, loc=(cx, cy, z_eave + peak_h + 0.03), rot=(math.radians(90), 0, 0), radius=0.055, depth=hy * 2.08, vertices=10))
    if gable_mat is not None:
        parts.extend(add_gable_infill(name, gable_mat, trim_mat, cx, cy, z_eave, width_x, depth_y, peak_h, overhang=overhang, eave_flare=eave_flare, add_truss=add_truss))
    return parts


def add_curved_cone_roof(name, mat, trim_mat, cx, cy, z_eave, radius, height, flare=1.22, segs=20):
    """Storybook flared conical turret/windmill roof with smooth monotonic concave eave."""
    rings = []
    steps = 10
    for i in range(steps + 1):
        t = i / float(steps)
        # Smooth concave flare from radius*flare at base (t=0) to apex (t=1)
        r = max(0.018, radius * flare * ((1.0 - t) ** 1.32))
        z = z_eave + height * (t ** 0.85)
        rings.append([Vector((cx + math.cos(a) * r, cy + math.sin(a) * r, z)) for a in [s / float(segs) * math.tau for s in range(segs)]])
    cone = add_loft(name + "_Cone", mat, rings, closed_caps=True)
    fin = add_prim("sphere", name + "_Finial", trim_mat, loc=(cx, cy, z_eave + height + 0.06), scale=(0.08, 0.08, 0.12), segs=12, rings=8)
    return [cone, fin]


def bake_and_export(objs, out_path, ao_name, ao_size=512, root_obj=None, multiply_ao=False, ao_strength=0.28):
    mesh_objs = [o for o in objs if o is not None and o.type == "MESH"]
    if mesh_objs:
        gpu_utils.bake_ao_and_wire_gltf(
            mesh_objs,
            img_name=ao_name,
            size=ao_size,
            samples=16,
            ao_node_samples=16,
            distance=0.48,
            multiply_into_albedo=multiply_ao,
            ao_strength=ao_strength,
            shadow_tint=(0.20, 0.19, 0.28),
            skip_mat_keywords=("glow", "flame", "ember", "crystal", "beacon", "dial", "core", "lotus", "star", "water", "window", "elixir", "gem", "lantern"),
        )
    bpy.ops.object.select_all(action="DESELECT")
    if root_obj is not None:
        root_obj.select_set(True)
    for o in objs:
        if o is not None:
            o.select_set(True)
    bpy.context.view_layer.objects.active = root_obj or mesh_objs[0]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_materials="EXPORT",
    )
    print(f"[GHIBLI_WORLD] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)} bytes)")


def make_empty_root(name):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    link_obj(e)
    return e


# ---------------------------------------------------------------------------
# GROUP 1: NATURE (9 GLBs)
# ---------------------------------------------------------------------------
def build_nature_group():
    # 1-5: CommonTree_1..3 & CommonTree_Autumn_1..2
    tree_specs = [
        ("CommonTree_1.glb", (0.24, 0.54, 0.28), (0.36, 0.66, 0.34), (0.44, 0.28, 0.16), 2.48, 0.90, 101),
        ("CommonTree_2.glb", (0.22, 0.50, 0.26), (0.34, 0.64, 0.32), (0.42, 0.26, 0.15), 3.12, 0.84, 102),
        ("CommonTree_3.glb", (0.19, 0.44, 0.25), (0.30, 0.58, 0.31), (0.40, 0.25, 0.15), 3.45, 0.68, 103),
        ("CommonTree_Autumn_1.glb", (0.86, 0.44, 0.18), (0.94, 0.66, 0.24), (0.44, 0.28, 0.16), 2.48, 0.90, 104),
        ("CommonTree_Autumn_2.glb", (0.78, 0.32, 0.18), (0.92, 0.56, 0.20), (0.42, 0.26, 0.15), 3.12, 0.84, 105),
    ]
    for fn, c_dark, c_light, c_bark, h_tot, rad, seed in tree_specs:
        clear_scene()
        rng = random.Random(seed)
        m_bark = make_mat("Ghibli_Bark", c_bark, roughness=0.84)
        m_leaf1 = make_mat("Ghibli_LeafDark", c_dark, roughness=0.76)
        m_leaf2 = make_mat("Ghibli_LeafLight", c_light, roughness=0.72)
        m_moss = make_mat("Ghibli_RootMoss", (0.32, 0.56, 0.26), roughness=0.80)
        parts = []

        # Gnarled flared storybook trunk
        trunk_h = h_tot * 0.56
        t_rings = []
        lean_x = rng.uniform(-0.08, 0.08)
        lean_y = rng.uniform(-0.08, 0.08)
        for i in range(7):
            t = i / 6.0
            r = (0.22 if i == 0 else 0.16) * (1.0 - t * 0.45) + (0.04 if i == 0 else 0.0)
            cx = lean_x * math.sin(t * math.pi)
            cy = lean_y * math.sin(t * math.pi)
            ring = []
            for s in range(10):
                a = (s / 10.0) * math.tau
                flare = 1.0 + (0.22 * max(0.0, math.cos(s * 3.0)) if i <= 1 else 0.0)
                ring.append(Vector((cx + math.cos(a) * r * flare, cy + math.sin(a) * r * flare, t * trunk_h)))
            t_rings.append(ring)
        parts.append(add_loft("Trunk", m_bark, t_rings))
        parts.append(add_soft_puff("RootMoss", m_moss, (0.08, -0.06, 0.09), scale=(0.24, 0.20, 0.10), seed=seed + 1, wob=0.14))

        # 2 short spreading branches
        for b_i, ang_b in enumerate((0.4, 3.6)):
            bx, by = math.cos(ang_b) * 0.35, math.sin(ang_b) * 0.35
            b_rings = [
                [Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, trunk_h * 0.72)) for a in [s / 8.0 * math.tau for s in range(8)]],
                [Vector((bx + math.cos(a) * 0.045, by + math.sin(a) * 0.045, trunk_h * 0.95)) for a in [s / 8.0 * math.tau for s in range(8)]],
            ]
            parts.append(add_loft(f"Branch_{b_i}", m_bark, b_rings))

        # Billowing Totoro-like cloud foliage puffs
        puff_offsets = [
            (0.0, 0.0, h_tot * 0.76, rad * 0.78, h_tot * 0.24, m_leaf1),
            (rad * 0.46, -rad * 0.22, h_tot * 0.64, rad * 0.56, h_tot * 0.20, m_leaf1),
            (-rad * 0.44, rad * 0.26, h_tot * 0.66, rad * 0.58, h_tot * 0.20, m_leaf1),
            (-rad * 0.16, -rad * 0.46, h_tot * 0.68, rad * 0.52, h_tot * 0.19, m_leaf2),
            (rad * 0.20, rad * 0.44, h_tot * 0.72, rad * 0.52, h_tot * 0.20, m_leaf2),
            (0.0, 0.0, h_tot * 0.86, rad * 0.54, h_tot * 0.18, m_leaf2),
        ]
        for idx, (px, py, pz, pr, ph, pmat) in enumerate(puff_offsets):
            parts.append(add_soft_puff(f"Foliage_{idx}", pmat, (px, py, pz), scale=(pr, pr * 0.94, ph), seed=seed + 10 + idx, wob=0.11))

        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(NATURE_DIR, fn), fn.replace(".glb", "_AO"), ao_size=256)

    # 6-7: BirchTree_1 & BirchTree_2
    for idx, (fn, h_tot, rad, seed) in enumerate([("BirchTree_1.glb", 3.57, 0.80, 201), ("BirchTree_2.glb", 4.00, 0.72, 202)]):
        clear_scene()
        m_birch = make_mat("Ghibli_BirchBark", (0.92, 0.89, 0.82), roughness=0.78)
        m_knot = make_mat("Ghibli_BirchKnot", (0.28, 0.24, 0.22), roughness=0.82)
        m_leaf1 = make_mat("Ghibli_BirchGold", (0.52, 0.72, 0.34), roughness=0.72)
        m_leaf2 = make_mat("Ghibli_BirchSun", (0.76, 0.82, 0.36), roughness=0.70)
        parts = []

        t_rings = []
        for i in range(8):
            t = i / 7.0
            r = (0.16 if i == 0 else 0.11) * (1.0 - t * 0.55)
            cx = 0.08 * math.sin(t * math.pi * 1.3 + idx)
            cy = -0.06 * math.sin(t * math.pi)
            t_rings.append([Vector((cx + math.cos(a) * r, cy + math.sin(a) * r, t * h_tot * 0.72)) for a in [s / 10.0 * math.tau for s in range(10)]])
        parts.append(add_loft("BirchTrunk", m_birch, t_rings))
        # Birch bark dark horizontal patches
        for k_i in range(4):
            kz = 0.45 + k_i * 0.48
            parts.append(add_prim("cyl", f"Knot_{k_i}", m_knot, loc=(0.04 * (1 if k_i % 2 == 0 else -1), 0.0, kz), radius=0.095 - k_i * 0.01, depth=0.07, vertices=10))

        # Airy layered birch puffs
        puffs = [
            (0.0, 0.0, h_tot * 0.74, rad * 0.68, h_tot * 0.20, m_leaf1),
            (rad * 0.40, 0.28, h_tot * 0.66, rad * 0.48, h_tot * 0.16, m_leaf2),
            (-rad * 0.38, -0.26, h_tot * 0.78, rad * 0.46, h_tot * 0.16, m_leaf1),
            (0.08, -0.10, h_tot * 0.88, rad * 0.44, h_tot * 0.15, m_leaf2),
        ]
        for p_i, (px, py, pz, pr, ph, pmat) in enumerate(puffs):
            parts.append(add_soft_puff(f"BirchCanopy_{p_i}", pmat, (px, py, pz), scale=(pr, pr * 0.92, ph), seed=seed + p_i, wob=0.12))

        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(NATURE_DIR, fn), fn.replace(".glb", "_AO"), ao_size=256)

    # 8-9: Bush_1 & BushBerries_1
    for fn, has_berries, seed in [("Bush_1.glb", False, 301), ("BushBerries_1.glb", True, 302)]:
        clear_scene()
        m_bush1 = make_mat("Ghibli_BushDark", (0.26, 0.56, 0.30), roughness=0.78)
        m_bush2 = make_mat("Ghibli_BushLight", (0.40, 0.68, 0.36), roughness=0.74)
        m_berry = make_mat("Ghibli_BerryCoral", (0.86, 0.26, 0.30), roughness=0.34, coat=0.35)
        parts = [
            add_soft_puff("Bush_Main", m_bush1, (0.0, 0.0, 0.46), scale=(0.64, 0.72, 0.50), seed=seed, wob=0.10),
            add_soft_puff("Bush_SideL", m_bush2, (-0.34, 0.22, 0.36), scale=(0.40, 0.44, 0.36), seed=seed + 1, wob=0.10),
            add_soft_puff("Bush_SideR", m_bush1, (0.34, -0.20, 0.38), scale=(0.42, 0.46, 0.36), seed=seed + 2, wob=0.10),
            add_soft_puff("Bush_Top", m_bush2, (0.05, 0.08, 0.84), scale=(0.38, 0.42, 0.32), seed=seed + 3, wob=0.10),
        ]
        if has_berries:
            rng = random.Random(seed + 50)
            for bi in range(14):
                ang = (bi / 14.0) * math.tau + rng.uniform(-0.15, 0.15)
                el = rng.uniform(0.28, 0.92)
                rr = 0.56 if el < 0.7 else 0.38
                bx, by = math.cos(ang) * rr, math.sin(ang) * rr * 1.12
                parts.append(add_prim("sphere", f"Berry_{bi}", m_berry, loc=(bx, by, el), scale=(0.065, 0.065, 0.065), segs=10, rings=8))
        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(NATURE_DIR, fn), fn.replace(".glb", "_AO"), ao_size=256)


# ---------------------------------------------------------------------------
# GROUP 2: PROPS (7 GLBs)
# ---------------------------------------------------------------------------
def build_props_group():
    # 1-2: banner_blue.glb & banner_red.glb
    for fn, cloth_col in [("banner_blue.glb", (0.22, 0.48, 0.80)), ("banner_red.glb", (0.82, 0.30, 0.26))]:
        clear_scene()
        m_wood = make_mat("Prop_Timber", (0.44, 0.28, 0.16), roughness=0.72)
        m_stone = make_mat("Prop_StoneBase", (0.62, 0.60, 0.56), roughness=0.80)
        m_gold = make_mat("Prop_Brass", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.55)
        m_cloth = make_mat("Prop_BannerCloth", cloth_col, roughness=0.70)
        parts = [
            add_prim("cyl", "BaseStone", m_stone, loc=(0, 0, 0.12), radius=0.26, depth=0.24, vertices=12, bevel_w=0.02),
            add_prim("cyl", "Pole", m_wood, loc=(0, 0, 1.85), radius=0.055, depth=3.55, vertices=12),
            add_prim("cyl", "Crossbar", m_wood, loc=(0, -0.06, 3.42), rot=(0, math.radians(90), 0), radius=0.04, depth=1.36, vertices=10),
            add_prim("sphere", "Finial", m_gold, loc=(0, 0, 3.68), scale=(0.10, 0.10, 0.13), segs=14, rings=10),
        ]
        # Smooth continuous swallowtail tapestry banner (zero discontinuous Z-jump!)
        def b_fn(u, v):
            x = -0.58 + u * 1.16
            notch = 0.30 * (1.0 - abs(u - 0.5) * 2.0) * (v ** 2.2)
            z = 3.38 - v * 2.18 + notch
            y = -0.10 + math.sin(v * math.pi * 1.5) * 0.06
            return (x, y, z)
        parts.append(add_grid("BannerCloth", m_cloth, 12, 16, b_fn, thickness=0.028))
        # Golden fringe tassels at bottom tips
        for tx in (-0.55, 0.55):
            parts.append(add_prim("sphere", f"Tassel_{tx}", m_gold, loc=(tx, -0.14, 1.16), scale=(0.045, 0.045, 0.08)))
        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(PROPS_DIR, fn), fn.replace(".glb", "_AO"), ao_size=256)

    # 3: bottle_A_green.glb
    clear_scene()
    m_glass = make_mat("Prop_EmeraldGlass", (0.28, 0.78, 0.48), roughness=0.18, coat=0.65, emission_srgb=(0.22, 0.72, 0.42), emission_strength=0.45)
    m_cork = make_mat("Prop_Cork", (0.72, 0.54, 0.34), roughness=0.84)
    m_gold = make_mat("Prop_Twine", (0.86, 0.76, 0.48), roughness=0.68)
    rings = [
        [Vector((math.cos(a) * r, math.sin(a) * r, z)) for a in [s / 18.0 * math.tau for s in range(18)]]
        for r, z in [(0.11, 0.0), (0.185, 0.14), (0.19, 0.34), (0.12, 0.54), (0.075, 0.66), (0.09, 0.74), (0.065, 0.75)]
    ]
    parts = [
        add_loft("FlaskBody", m_glass, rings),
        add_prim("cyl", "NeckRing", m_gold, loc=(0, 0, 0.62), radius=0.088, depth=0.05, vertices=16),
        add_prim("cyl", "Cork", m_cork, loc=(0, 0, 0.80), radius=0.065, depth=0.17, vertices=14, bevel_w=0.012),
    ]
    mesh = join_objs(parts, "bottle_A_green")
    bake_and_export([mesh], os.path.join(PROPS_DIR, "bottle_A_green.glb"), "BottleGreen_AO", ao_size=256)

    # 4-5: chest.glb & chest_gold.glb
    for fn, is_gold in [("chest.glb", False), ("chest_gold.glb", True)]:
        clear_scene()
        m_body = make_mat("Chest_Body", (0.82, 0.62, 0.24) if is_gold else (0.50, 0.31, 0.17), roughness=0.38 if is_gold else 0.68, metallic=0.48 if is_gold else 0.04)
        m_trim = make_mat("Chest_Trim", (0.94, 0.78, 0.32) if is_gold else (0.34, 0.36, 0.40), roughness=0.30 if is_gold else 0.48, metallic=0.58 if is_gold else 0.42)
        m_gem = make_mat("Chest_Gem", (0.32, 0.86, 0.96) if is_gold else (0.86, 0.66, 0.26), roughness=0.20, emission_srgb=(0.30, 0.84, 0.96) if is_gold else None, emission_strength=1.4 if is_gold else 0.0)
        parts = [
            add_prim("cube", "ChestBase", m_body, loc=(0, 0, 0.38), scale=(1.58, 1.24, 0.74), bevel_w=0.06),
            # Curved barrel lid
            add_prim("cyl", "ChestLid", m_body, loc=(0, 0, 0.74), rot=(0, math.radians(90), 0), radius=0.56, depth=1.56, vertices=18, bevel_w=0.04),
            # Side & strap bands
            add_prim("cube", "StrapL", m_trim, loc=(-0.52, 0, 0.40), scale=(0.12, 1.32, 0.80), bevel_w=0.02),
            add_prim("cube", "StrapR", m_trim, loc=(0.52, 0, 0.40), scale=(0.12, 1.32, 0.80), bevel_w=0.02),
            add_prim("cyl", "LidStrapL", m_trim, loc=(-0.52, 0, 0.74), rot=(0, math.radians(90), 0), radius=0.59, depth=0.12, vertices=18),
            add_prim("cyl", "LidStrapR", m_trim, loc=(0.52, 0, 0.74), rot=(0, math.radians(90), 0), radius=0.59, depth=0.12, vertices=18),
            # Lockplate & clasp gem
            add_prim("cube", "LockPlate", m_trim, loc=(0, -0.64, 0.64), scale=(0.30, 0.10, 0.34), bevel_w=0.02),
            add_prim("sphere", "LockGem", m_gem, loc=(0, -0.69, 0.64), scale=(0.09, 0.05, 0.11), segs=12, rings=8),
        ]
        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(PROPS_DIR, fn), fn.replace(".glb", "_AO"), ao_size=256)

    # 6: torch_lit.glb
    clear_scene()
    m_wood = make_mat("Torch_Wood", (0.42, 0.25, 0.14), roughness=0.74)
    m_iron = make_mat("Torch_Iron", (0.28, 0.30, 0.34), roughness=0.48, metallic=0.45)
    m_flame = make_mat("Torch_Flame", (1.0, 0.72, 0.24), roughness=0.30, emission_srgb=(1.0, 0.68, 0.20), emission_strength=2.4)
    parts = [
        add_prim("cyl", "TorchPole", m_wood, loc=(0, 0, 0.38), radius=0.065, depth=0.78, vertices=12, bevel_w=0.01),
        add_prim("cyl", "TorchCup", m_iron, loc=(0, 0, 0.78), radius=0.14, depth=0.16, vertices=14, bevel_w=0.015),
        add_prim("sphere", "TorchFlameOuter", m_flame, loc=(0, 0, 0.98), scale=(0.13, 0.13, 0.22), segs=14, rings=10),
    ]
    mesh = join_objs(parts, "torch_lit")
    bake_and_export([mesh], os.path.join(PROPS_DIR, "torch_lit.glb"), "TorchLit_AO", ao_size=256)

    # 7: pillar_decorated.glb
    clear_scene()
    m_stone = make_mat("Pillar_Stone", (0.72, 0.69, 0.62), roughness=0.78)
    m_moss = make_mat("Pillar_Moss", (0.34, 0.56, 0.30), roughness=0.80)
    m_gold = make_mat("Pillar_Gold", (0.84, 0.66, 0.28), roughness=0.38, metallic=0.48)
    parts = [
        add_prim("cube", "PillarBase", m_stone, loc=(0, 0, 0.24), scale=(1.75, 1.50, 0.48), bevel_w=0.06),
        add_prim("cyl", "PillarShaft", m_stone, loc=(0, 0, 1.98), radius=0.52, depth=3.10, vertices=16),
        add_prim("torus", "PillarRing", m_gold, loc=(0, 0, 3.45), major_radius=0.56, minor_radius=0.07),
        add_prim("cube", "PillarCap", m_stone, loc=(0, 0, 3.74), scale=(1.68, 1.44, 0.48), bevel_w=0.06),
        add_soft_puff("PillarMoss1", m_moss, (-0.52, -0.45, 0.52), scale=(0.35, 0.28, 0.16), seed=401),
        add_soft_puff("PillarMoss2", m_moss, (0.48, 0.42, 3.46), scale=(0.32, 0.26, 0.14), seed=402),
    ]
    mesh = join_objs(parts, "pillar_decorated")
    bake_and_export([mesh], os.path.join(PROPS_DIR, "pillar_decorated.glb"), "PillarDecorated_AO", ao_size=256)


# ---------------------------------------------------------------------------
# GROUP 3: VILLAGE (18 GLBs — Exact footprints & cozy Ghibli architecture!)
# ---------------------------------------------------------------------------
def add_framed_window(name, frame_mat, glass_mat, loc, rot_z=0.0, w=0.38, h=0.42):
    """Framed storybook window with timber surround, cross-mullions, and sill (no bare glowing spheres!)."""
    parts = [
        add_prim("cube", f"{name}_Back", frame_mat, loc=loc, rot=(0, 0, rot_z), scale=(w, 0.08, h), bevel_w=0.015),
        add_prim("cube", f"{name}_Glass", glass_mat, loc=loc, rot=(0, 0, rot_z), scale=(w * 0.76, 0.095, h * 0.78)),
        add_prim("cube", f"{name}_MulV", frame_mat, loc=loc, rot=(0, 0, rot_z), scale=(0.035, 0.105, h * 0.82)),
        add_prim("cube", f"{name}_MulH", frame_mat, loc=loc, rot=(0, 0, rot_z), scale=(w * 0.80, 0.105, 0.035)),
        add_prim("cube", f"{name}_Sill", frame_mat, loc=(loc[0], loc[1], loc[2] - h * 0.52), rot=(0, 0, rot_z), scale=(w + 0.08, 0.14, 0.06), bevel_w=0.01),
    ]
    return parts


def add_arched_door(name, timber_mat, stone_mat, brass_mat, cx, door_y, z_base, w=0.52, h=1.02):
    """Properly framed Ghibli arched doorway with beveled surround and doorstep (zero bulging cap normal!)."""
    parts = [
        add_prim("cube", f"{name}_Step", stone_mat, loc=(cx, door_y - 0.08, z_base + 0.04), scale=(w + 0.24, 0.24, 0.08), bevel_w=0.02),
        add_prim("cube", f"{name}_Panel", timber_mat, loc=(cx, door_y, z_base + h * 0.45), scale=(w, 0.08, h * 0.84), bevel_w=0.015),
        add_prim("cube", f"{name}_JambL", stone_mat, loc=(cx - w * 0.54, door_y - 0.01, z_base + h * 0.42), scale=(0.12, 0.13, h * 0.80), bevel_w=0.02),
        add_prim("cube", f"{name}_JambR", stone_mat, loc=(cx + w * 0.54, door_y - 0.01, z_base + h * 0.42), scale=(0.12, 0.13, h * 0.80), bevel_w=0.02),
        add_prim("sphere", f"{name}_Knob", brass_mat, loc=(cx + w * 0.30, door_y - 0.06, z_base + h * 0.42), scale=(0.035, 0.035, 0.035)),
    ]
    # Smooth arched stone surround curving cleanly over the door top
    arch_rings = []
    for k in range(9):
        ang = (k / 8.0) * math.pi
        ax = cx - math.cos(ang) * (w * 0.54)
        az = z_base + h * 0.78 + math.sin(ang) * (w * 0.46)
        arch_rings.append([Vector((ax + math.cos(a) * 0.07 * math.cos(ang), door_y - 0.02 + math.sin(a) * 0.075, az + math.cos(a) * 0.07 * math.sin(ang))) for a in [s / 8.0 * math.tau for s in range(8)]])
    parts.append(add_loft(f"{name}_ArchRim", stone_mat, arch_rings))
    return parts


def build_cottage_shell(name, cx, cy, w, d, wall_h, roof_h, roof_col, has_dormer=True, has_chimney=True, seed=500):
    m_plaster = make_mat("V_Plaster", (0.83, 0.76, 0.64), roughness=0.82)
    m_stone = make_mat("V_Stone", (0.60, 0.58, 0.53), roughness=0.84)
    m_timber = make_mat("V_Timber", (0.42, 0.26, 0.15), roughness=0.74)
    m_brass = make_mat("V_Brass", (0.84, 0.66, 0.28), roughness=0.38, metallic=0.38)
    m_roof = make_mat("V_Roof", roof_col, roughness=0.74)
    m_win = make_mat("V_WindowGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.15)
    m_leaf = make_mat("V_BoxLeaf", (0.32, 0.62, 0.30), roughness=0.78)
    m_flower = make_mat("V_Flower", (0.92, 0.46, 0.54), roughness=0.64)

    parts = []
    plinth_h = 0.28
    parts.append(add_prim("cube", f"{name}_Plinth", m_stone, loc=(cx, cy, plinth_h * 0.5), scale=(w + 0.12, d + 0.12, plinth_h), bevel_w=0.04))
    parts.append(add_prim("cube", f"{name}_Walls", m_plaster, loc=(cx, cy, plinth_h + wall_h * 0.5), scale=(w, d, wall_h), bevel_w=0.05))

    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(add_prim("cube", f"{name}_Post_{sx}_{sy}", m_timber, loc=(cx + sx * w * 0.48, cy + sy * d * 0.48, plinth_h + wall_h * 0.5), scale=(0.13, 0.13, wall_h + 0.04), bevel_w=0.015))
    parts.append(add_prim("cube", f"{name}_Belt", m_timber, loc=(cx, cy, plinth_h + wall_h * 0.55), scale=(w + 0.06, d + 0.06, 0.10), bevel_w=0.015))

    parts.extend(add_flared_gable_roof(f"{name}_Roof", m_roof, m_timber, cx, cy, plinth_h + wall_h - 0.04, w, d, roof_h, overhang=0.22, eave_flare=0.16, gable_mat=m_plaster, add_truss=True))

    # Proper arched stone & timber front door (-Y = Godot +Z)
    door_y = cy - d * 0.5 - 0.02
    parts.extend(add_arched_door(f"{name}_Door", m_timber, m_stone, m_brass, cx, door_y, plinth_h, w=0.48, h=1.02))

    for wx, wy, wz, rot_z in [
        (cx - w * 0.28, cy - d * 0.5 - 0.02, plinth_h + wall_h * 0.64, 0.0),
        (cx + w * 0.28, cy - d * 0.5 - 0.02, plinth_h + wall_h * 0.64, 0.0),
        (cx - w * 0.5 - 0.02, cy, plinth_h + wall_h * 0.60, math.radians(90)),
        (cx + w * 0.5 - 0.02, cy, plinth_h + wall_h * 0.60, math.radians(90)),
    ]:
        parts.extend(add_framed_window(f"{name}_Win", m_timber, m_win, (wx, wy, wz), rot_z=rot_z, w=0.38, h=0.42))
        parts.append(add_prim("cube", f"{name}_FBox", m_timber, loc=(wx, wy, wz - 0.25), rot=(0, 0, rot_z), scale=(0.42, 0.14, 0.10), bevel_w=0.01))
        parts.append(add_soft_puff(f"{name}_FLeaf", m_leaf, (wx, wy, wz - 0.17), scale=(0.18, 0.09, 0.08), seed=seed + int(abs(wx * 10))))
        parts.append(add_prim("sphere", f"{name}_Flower", m_flower, loc=(wx, wy, wz - 0.13), scale=(0.06, 0.06, 0.06), segs=8, rings=6))

    if has_chimney:
        ch_x, ch_y = cx + w * 0.30, cy + d * 0.22
        ch_z = plinth_h + wall_h + roof_h * 0.72
        parts.append(add_prim("cube", f"{name}_Chimney", m_stone, loc=(ch_x, ch_y, ch_z), scale=(0.34, 0.34, roof_h * 0.95), bevel_w=0.03))
        parts.append(add_prim("cube", f"{name}_ChimCap", m_stone, loc=(ch_x, ch_y, ch_z + roof_h * 0.50), scale=(0.44, 0.44, 0.10), bevel_w=0.02))

    if has_dormer:
        # Positioned cleanly proud on front gable attic wall with watertight dormer gable infill!
        dy = cy - d * 0.5 + 0.14
        dz = plinth_h + wall_h + roof_h * 0.36
        parts.append(add_prim("cube", f"{name}_Dormer", m_plaster, loc=(cx, dy, dz), scale=(0.56, 0.48, 0.42), bevel_w=0.03))
        parts.extend(add_flared_gable_roof(f"{name}_DormRoof", m_roof, m_timber, cx, dy, dz + 0.20, 0.58, 0.50, 0.30, overhang=0.08, eave_flare=0.04, gable_mat=m_plaster, add_truss=False))
        parts.extend(add_framed_window(f"{name}_DormWin", m_timber, m_win, (cx, dy - 0.25, dz + 0.02), rot_z=0.0, w=0.30, h=0.30))

    return parts


def build_village_group():
    # 1-4: House_1, House_2, House_3, Inn
    for fn, cx, cy, w, d, wh, rh, rcol, dormer in [
        ("House_1.glb", 0.0, 0.0, 1.85, 2.25, 1.75, 1.32, (0.76, 0.36, 0.24), True),
        ("House_2.glb", 0.0, 0.25, 1.92, 2.75, 1.70, 1.24, (0.30, 0.48, 0.62), True),
        ("House_3.glb", 0.0, 0.0, 1.70, 1.85, 1.15, 0.72, (0.42, 0.58, 0.38), False),
        ("Inn.glb", 0.0, 0.0, 3.55, 3.55, 1.88, 1.32, (0.74, 0.32, 0.24), True),
    ]:
        clear_scene()
        parts = build_cottage_shell(fn.replace(".glb", ""), cx, cy, w, d, wh, rh, rcol, has_dormer=dormer, has_chimney=True)
        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(VILLAGE_DIR, fn), fn.replace(".glb", "_AO"), ao_size=512)

    # 5: Blacksmith.glb (footprint [-2.56..1.32, -1.62..1.66, 0..3.0])
    clear_scene()
    parts = build_cottage_shell("Blacksmith_Main", -0.20, 0.0, 2.35, 2.65, 1.58, 1.12, (0.74, 0.32, 0.22), has_dormer=False, has_chimney=True)
    m_stone = make_mat("V_Stone", (0.64, 0.61, 0.56), roughness=0.82)
    m_iron = make_mat("V_Iron", (0.28, 0.30, 0.34), roughness=0.45, metallic=0.52)
    m_ember = make_mat("V_Ember", (1.0, 0.56, 0.16), roughness=0.30, emission_srgb=(1.0, 0.50, 0.14), emission_strength=2.2)
    m_timber = make_mat("V_Timber", (0.42, 0.26, 0.15), roughness=0.72)
    # Open forge hearth awning on -X wing (-2.4..-1.35)
    parts.append(add_prim("cube", "ForgeHearth", m_stone, loc=(-1.92, -0.35, 0.55), scale=(1.05, 1.45, 1.10), bevel_w=0.05))
    parts.append(add_prim("sphere", "ForgeGlow", m_ember, loc=(-1.92, -0.35, 0.72), scale=(0.35, 0.42, 0.22)))
    parts.append(add_prim("cube", "AnvilBlock", m_timber, loc=(-1.90, 0.85, 0.24), scale=(0.45, 0.45, 0.48), bevel_w=0.03))
    parts.append(add_prim("cube", "AnvilBody", m_iron, loc=(-1.90, 0.85, 0.58), scale=(0.48, 0.26, 0.24), bevel_w=0.02))
    parts.append(add_prim("cube", "Awning", m_timber, loc=(-1.85, 0.0, 1.68), rot=(0, math.radians(-14), 0), scale=(1.28, 2.75, 0.10), bevel_w=0.02))
    mesh = join_objs(parts, "Blacksmith")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Blacksmith.glb"), "Blacksmith_AO", ao_size=512)

    # 6: Stable.glb (footprint [-3.65..1.04, -2.04..1.28, 0..2.49]) — warm parchment, half-timber & cozy stall arches!
    clear_scene()
    m_plaster = make_mat("V_Plaster", (0.83, 0.76, 0.64), roughness=0.82)
    m_stone = make_mat("V_Stone", (0.60, 0.58, 0.53), roughness=0.84)
    m_timber = make_mat("V_Timber", (0.44, 0.28, 0.16), roughness=0.74)
    m_roof = make_mat("V_RoofBlue", (0.32, 0.50, 0.62), roughness=0.74)
    m_hay = make_mat("V_Hay", (0.86, 0.72, 0.34), roughness=0.86)
    m_glow = make_mat("V_StableLantern", (1.0, 0.80, 0.40), roughness=0.25, emission_srgb=(1.0, 0.76, 0.32), emission_strength=1.35)
    parts = [
        add_prim("cube", "StablePlinth", m_stone, loc=(-1.30, 0.75, 0.12), scale=(4.32, 0.96, 0.24), bevel_w=0.03),
        add_prim("cube", "StableBack", m_plaster, loc=(-1.30, 0.75, 0.94), scale=(4.20, 0.84, 1.56), bevel_w=0.04),
        add_prim("cube", "StableBelt", m_timber, loc=(-1.30, 0.32, 1.05), scale=(4.26, 0.10, 0.12), bevel_w=0.015),
        add_prim("cube", "StableWallL", m_timber, loc=(-3.35, -0.35, 0.85), scale=(0.24, 2.80, 1.65), bevel_w=0.02),
        add_prim("cube", "StableWallR", m_timber, loc=(0.75, -0.35, 0.85), scale=(0.24, 2.80, 1.65), bevel_w=0.02),
        add_prim("cube", "FrontHeader", m_timber, loc=(-1.30, -1.65, 1.56), scale=(4.26, 0.16, 0.16), bevel_w=0.02),
        add_prim("cube", "StallDiv", m_timber, loc=(-1.30, -0.55, 0.45), scale=(0.14, 1.75, 0.90), bevel_w=0.02),
        add_prim("cube", "Trough", m_timber, loc=(-1.30, -1.45, 0.24), scale=(1.10, 0.32, 0.26), bevel_w=0.03),
        add_prim("sphere", "StableLantern", m_glow, loc=(-1.30, -1.78, 1.42), scale=(0.11, 0.11, 0.15)),
    ]
    for sx in (-3.35, -2.0, -0.6, 0.75):
        parts.append(add_prim("cyl", f"Post_{sx}", m_timber, loc=(sx, -1.65, 0.82), radius=0.095, depth=1.64, vertices=10))
        if sx > -3.0:
            parts.append(add_prim("cube", f"Brace_{sx}", m_timber, loc=(sx - 0.25, -1.65, 1.38), rot=(0, math.radians(40), 0), scale=(0.55, 0.09, 0.09)))
    parts.extend(add_flared_gable_roof("StableRoof", m_roof, m_timber, -1.30, -0.35, 1.60, 4.30, 2.95, 0.85, overhang=0.22, eave_flare=0.14, gable_mat=m_plaster, add_truss=True))
    parts.append(add_prim("cube", "Hay1", m_hay, loc=(-2.65, -0.45, 0.25), scale=(0.82, 0.65, 0.50), bevel_w=0.08))
    parts.append(add_prim("cube", "Hay2", m_hay, loc=(0.15, -0.40, 0.25), scale=(0.76, 0.62, 0.50), bevel_w=0.08))
    mesh = join_objs(parts, "Stable")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Stable.glb"), "Stable_AO", ao_size=512)

    # 7: Mill.glb (Mill + Mill_Blades, bounds [-1.7..1.7, -1.39..1.34, 0..4.80])
    clear_scene()
    m_plaster = make_mat("V_Plaster", (0.83, 0.76, 0.64), roughness=0.82)
    m_stone = make_mat("V_Stone", (0.60, 0.58, 0.53), roughness=0.84)
    m_timber = make_mat("V_Timber", (0.42, 0.26, 0.15), roughness=0.74)
    m_roof = make_mat("V_Roof", (0.28, 0.48, 0.62), roughness=0.72)
    m_sail = make_mat("V_Sail", (0.94, 0.89, 0.78), roughness=0.78)
    m_win = make_mat("V_WindowGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.15)
    body_parts = [
        add_prim("cyl", "MillBase", m_stone, loc=(0, 0, 0.65), radius=1.35, depth=1.30, vertices=16, bevel_w=0.04),
        add_prim("cyl", "MillUpper", m_plaster, loc=(0, 0, 2.25), radius=1.18, depth=2.00, vertices=16),
        add_prim("cube", "MillDoor", m_timber, loc=(0, -1.32, 0.55), scale=(0.55, 0.14, 1.05), bevel_w=0.02),
    ]
    body_parts.extend(add_framed_window("MillWin", m_timber, m_win, (0, -1.19, 2.25), w=0.42, h=0.46))
    body_parts.extend(add_curved_cone_roof("MillCap", m_roof, m_timber, 0, 0, 3.20, 1.38, 1.52, flare=1.20))
    mill_body = join_objs(body_parts, "Mill")

    sail_parts = [add_prim("cyl", "SailHub", m_timber, loc=(0, -1.25, 3.05), rot=(math.radians(90), 0, 0), radius=0.14, depth=0.35, vertices=12)]
    for k in range(4):
        ang = k * math.pi * 0.5 + math.radians(22)
        dx, dz = math.cos(ang), math.sin(ang)
        sail_parts.append(add_prim("cube", f"Spar_{k}", m_timber, loc=(dx * 0.85, -1.32, 3.05 + dz * 0.85), rot=(0, -ang, 0), scale=(1.65, 0.07, 0.08)))
        sail_parts.append(add_prim("cube", f"Canvas_{k}", m_sail, loc=(dx * 0.95, -1.34, 3.05 + dz * 0.95), rot=(0, -ang, 0), scale=(1.25, 0.03, 0.36), bevel_w=0.01))
    mill_blades = join_objs(sail_parts, "Mill_Blades")
    bake_and_export([mill_body, mill_blades], os.path.join(VILLAGE_DIR, "Mill.glb"), "VillageMill_AO", ao_size=512)

    # 8: Bell_Tower.glb ([-0.97..0.97, -1.10..1.12, 0..4.76]) — warm parchment, half-timber framing & framed belfry!
    clear_scene()
    m_plaster = make_mat("V_Plaster", (0.83, 0.76, 0.64), roughness=0.82)
    m_stone = make_mat("V_Stone", (0.60, 0.58, 0.53), roughness=0.84)
    m_timber = make_mat("V_Timber", (0.42, 0.26, 0.15), roughness=0.74)
    m_roof = make_mat("V_Roof", (0.74, 0.34, 0.24), roughness=0.72)
    m_bell = make_mat("V_Bell", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.45)
    m_win = make_mat("V_WindowGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.15)
    parts = [
        add_prim("cube", "TowerBase", m_stone, loc=(0, 0, 0.55), scale=(1.88, 1.92, 1.10), bevel_w=0.05),
        add_prim("cube", "TowerShaft", m_plaster, loc=(0, 0, 1.85), scale=(1.55, 1.58, 1.65), bevel_w=0.04),
        add_prim("cube", "TowerBelt", m_timber, loc=(0, 0, 2.66), scale=(1.66, 1.68, 0.14), bevel_w=0.02),
        add_prim("cube", "BelfryDeck", m_stone, loc=(0, 0, 2.74), scale=(1.70, 1.72, 0.12), bevel_w=0.02),
        add_prim("cyl", "Bell", m_bell, loc=(0, 0, 3.08), radius=0.28, depth=0.45, vertices=16),
    ]
    parts.extend(add_framed_window("TowerWin", m_timber, m_win, (0, -0.81, 1.95), w=0.42, h=0.52))
    parts.extend(add_framed_window("TowerWinB", m_timber, m_win, (0, 0.81, 1.95), w=0.42, h=0.52))
    for sx in (-0.74, 0.74):
        for sy in (-0.75, 0.75):
            parts.append(add_prim("cube", f"ShaftTimber_{sx}_{sy}", m_timber, loc=(sx, sy, 1.85), scale=(0.14, 0.14, 1.66), bevel_w=0.015))
    for sx in (-0.58, 0.58):
        for sy in (-0.58, 0.58):
            parts.append(add_prim("cube", f"BelfryP_{sx}_{sy}", m_timber, loc=(sx, sy, 3.08), scale=(0.16, 0.16, 0.82), bevel_w=0.02))
    parts.extend(add_curved_cone_roof("TowerSpire", m_roof, m_bell, 0, 0, 3.45, 1.05, 1.28, flare=1.18))
    mesh = join_objs(parts, "Bell_Tower")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Bell_Tower.glb"), "BellTower_AO", ao_size=512)

    # 9: MarketStand_1.glb (~0.95 x 1.19 x 1.05)
    clear_scene()
    m_timber = make_mat("V_Timber", (0.48, 0.30, 0.18), roughness=0.72)
    m_can1 = make_mat("V_AwningRed", (0.82, 0.32, 0.26), roughness=0.74)
    m_can2 = make_mat("V_AwningCream", (0.96, 0.91, 0.80), roughness=0.74)
    parts = [
        add_prim("cube", "Counter", m_timber, loc=(0, 0, 0.22), scale=(0.88, 0.96, 0.44), bevel_w=0.02),
        add_prim("cyl", "PostFL", m_timber, loc=(-0.40, -0.44, 0.50), radius=0.035, depth=0.92, vertices=8),
        add_prim("cyl", "PostFR", m_timber, loc=(0.40, -0.44, 0.50), radius=0.035, depth=0.92, vertices=8),
        add_prim("cyl", "PostBL", m_timber, loc=(-0.40, 0.44, 0.54), radius=0.035, depth=1.00, vertices=8),
        add_prim("cyl", "PostBR", m_timber, loc=(0.40, 0.44, 0.54), radius=0.035, depth=1.00, vertices=8),
    ]
    for si in range(5):
        cy = -0.42 + si * 0.21
        parts.append(add_prim("cube", f"Awning_{si}", m_can1 if si % 2 == 0 else m_can2, loc=(0, cy, 0.96), rot=(0, math.radians(12), 0), scale=(0.94, 0.22, 0.06), bevel_w=0.01))
    mesh = join_objs(parts, "MarketStand_1")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "MarketStand_1.glb"), "MarketStand_AO", ao_size=256)

    # 10: Cart.glb (~0.46 x 0.93 x 0.80)
    clear_scene()
    m_wood = make_mat("V_Wood", (0.52, 0.34, 0.18), roughness=0.72)
    m_dark = make_mat("V_DarkWood", (0.34, 0.21, 0.12), roughness=0.74)
    m_cloth = make_mat("V_Cloth", (0.92, 0.86, 0.72), roughness=0.78)
    parts = [
        add_prim("cube", "CartBed", m_wood, loc=(0, -0.05, 0.32), scale=(0.38, 0.62, 0.22), bevel_w=0.02),
        add_prim("cyl", "WheelL", m_dark, loc=(-0.21, -0.05, 0.16), rot=(0, math.radians(90), 0), radius=0.16, depth=0.04, vertices=14),
        add_prim("cyl", "WheelR", m_dark, loc=(0.21, -0.05, 0.16), rot=(0, math.radians(90), 0), radius=0.16, depth=0.04, vertices=14),
        add_prim("cube", "HandleL", m_dark, loc=(-0.14, -0.46, 0.26), rot=(math.radians(-16), 0, 0), scale=(0.03, 0.30, 0.03)),
        add_prim("cube", "HandleR", m_dark, loc=(0.14, -0.46, 0.26), rot=(math.radians(-16), 0, 0), scale=(0.03, 0.30, 0.03)),
        add_prim("cyl", "Canopy", m_cloth, loc=(0, -0.05, 0.56), rot=(math.radians(90), 0, 0), radius=0.21, depth=0.58, vertices=14),
    ]
    mesh = join_objs(parts, "Cart")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Cart.glb"), "Cart_AO", ao_size=256)

    # 11-13: Barrel, Crate, Fence
    clear_scene()
    m_oak = make_mat("V_Oak", (0.56, 0.36, 0.20), roughness=0.72)
    m_iron = make_mat("V_Iron", (0.30, 0.32, 0.36), roughness=0.48, metallic=0.45)
    b_rings = [[Vector((math.cos(a) * r, math.sin(a) * r, z)) for a in [s / 14.0 * math.tau for s in range(14)]] for r, z in [(0.064, 0.0), (0.079, 0.06), (0.082, 0.105), (0.079, 0.15), (0.064, 0.205)]]
    mesh = join_objs([
        add_loft("BarrelBody", m_oak, b_rings),
        add_prim("torus", "Hoop1", m_iron, loc=(0, 0, 0.05), major_radius=0.078, minor_radius=0.008),
        add_prim("torus", "Hoop2", m_iron, loc=(0, 0, 0.155), major_radius=0.078, minor_radius=0.008),
    ], "Barrel")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Barrel.glb"), "Barrel_AO", ao_size=128)

    clear_scene()
    m_oak = make_mat("V_Oak", (0.58, 0.38, 0.20), roughness=0.72)
    m_dark = make_mat("V_DarkWood", (0.38, 0.24, 0.13), roughness=0.76)
    mesh = join_objs([
        add_prim("cube", "CrateCore", m_oak, loc=(0, 0, 0.08), scale=(0.145, 0.145, 0.145), bevel_w=0.008),
        add_prim("cube", "CrateFrame", m_dark, loc=(0, 0, 0.08), scale=(0.16, 0.16, 0.03), bevel_w=0.004),
    ], "Crate")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Crate.glb"), "Crate_AO", ao_size=128)

    clear_scene()
    m_oak = make_mat("V_Oak", (0.50, 0.32, 0.18), roughness=0.74)
    mesh = join_objs([
        add_prim("cube", "PostL", m_oak, loc=(-0.34, 0, 0.16), scale=(0.055, 0.055, 0.32), bevel_w=0.008),
        add_prim("cube", "PostR", m_oak, loc=(0.34, 0, 0.16), scale=(0.055, 0.055, 0.32), bevel_w=0.008),
        add_prim("cube", "RailTop", m_oak, loc=(0, 0, 0.25), scale=(0.79, 0.035, 0.04), bevel_w=0.006),
        add_prim("cube", "RailBot", m_oak, loc=(0, 0, 0.12), scale=(0.79, 0.035, 0.04), bevel_w=0.006),
    ], "Fence")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Fence.glb"), "Fence_AO", ao_size=128)

    # 14: Well.glb (~0.67 x 1.00 x 1.25)
    clear_scene()
    m_stone = make_mat("V_Stone", (0.62, 0.60, 0.56), roughness=0.82)
    m_wood = make_mat("V_Timber", (0.44, 0.28, 0.16), roughness=0.72)
    m_roof = make_mat("V_RoofRed", (0.74, 0.34, 0.24), roughness=0.72)
    m_water = make_mat("V_Water", (0.28, 0.68, 0.80), roughness=0.22, coat=0.5)
    parts = [
        add_prim("cyl", "WellWall", m_stone, loc=(0, 0, 0.18), radius=0.32, depth=0.38, vertices=16, bevel_w=0.02),
        add_prim("cyl", "WellWater", m_water, loc=(0, 0, 0.28), radius=0.24, depth=0.04, vertices=14),
        add_prim("cyl", "PostL", m_wood, loc=(-0.26, 0, 0.58), radius=0.035, depth=0.55, vertices=8),
        add_prim("cyl", "PostR", m_wood, loc=(0.26, 0, 0.58), radius=0.035, depth=0.55, vertices=8),
        add_prim("cyl", "Windlass", m_wood, loc=(0, 0, 0.66), rot=(0, math.radians(90), 0), radius=0.035, depth=0.52, vertices=10),
    ]
    parts.extend(add_flared_gable_roof("WellRoof", m_roof, m_wood, 0, 0, 0.78, 0.64, 0.74, 0.38, overhang=0.08, eave_flare=0.06))
    mesh = join_objs(parts, "Well")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Well.glb"), "Well_AO", ao_size=256)

    # 15: Bonfire_Lit.glb (~0.41 x 0.36 x 0.35)
    clear_scene()
    m_stone = make_mat("V_Stone", (0.56, 0.54, 0.50), roughness=0.84)
    m_log = make_mat("V_Log", (0.36, 0.22, 0.12), roughness=0.78)
    m_fire = make_mat("V_Fire", (1.0, 0.68, 0.22), roughness=0.30, emission_srgb=(1.0, 0.58, 0.16), emission_strength=2.4)
    parts = [add_prim("sphere", f"RingStone_{i}", m_stone, loc=(math.cos(i * math.tau / 8) * 0.16, math.sin(i * math.tau / 8) * 0.15, 0.045), scale=(0.055, 0.05, 0.045), segs=10, rings=8) for i in range(8)]
    parts.append(add_prim("cyl", "Log1", m_log, loc=(0, 0, 0.09), rot=(math.radians(74), 0, math.radians(28)), radius=0.035, depth=0.30, vertices=8))
    parts.append(add_prim("cyl", "Log2", m_log, loc=(0, 0, 0.09), rot=(math.radians(74), 0, math.radians(-42)), radius=0.035, depth=0.30, vertices=8))
    parts.append(add_prim("sphere", "Flame", m_fire, loc=(0, 0, 0.20), scale=(0.085, 0.085, 0.14), segs=12, rings=8))
    mesh = join_objs(parts, "Bonfire_Lit")
    bake_and_export([mesh], os.path.join(VILLAGE_DIR, "Bonfire_Lit.glb"), "Bonfire_AO", ao_size=128)

    # 16-18: Rock_1, Rock_2, Rock_3
    for fn, sc, seed in [("Rock_1.glb", (0.13, 0.105, 0.09), 601), ("Rock_2.glb", (0.12, 0.065, 0.08), 602), ("Rock_3.glb", (0.15, 0.13, 0.045), 603)]:
        clear_scene()
        m_stone = make_mat("V_RiverStone", (0.56, 0.55, 0.51), roughness=0.82)
        m_moss = make_mat("V_Moss", (0.34, 0.56, 0.30), roughness=0.80)
        parts = [
            add_soft_puff("RockBody", m_stone, (0, 0, sc[2] * 0.85), scale=sc, seed=seed, wob=0.14),
            add_soft_puff("RockMoss", m_moss, (0.01, -0.01, sc[2] * 1.55), scale=(sc[0] * 0.62, sc[1] * 0.62, sc[2] * 0.25), seed=seed + 5, wob=0.10),
        ]
        mesh = join_objs(parts, fn.replace(".glb", ""))
        bake_and_export([mesh], os.path.join(VILLAGE_DIR, fn), fn.replace(".glb", "_AO"), ao_size=128)


# ---------------------------------------------------------------------------
# GROUP 4: BOSS, EVENTS, REWARDS & VICTORY (8 GLBs)
# ---------------------------------------------------------------------------
def build_boss_and_events_group():
    # 1. boss_arcane_golem.glb (Laputa-inspired mossy stone & warm brass-rune Guardian!)
    # Exact hierarchy: BossArcaneGolem_Root -> BossBody, BossCore (0,-0.62,2.65), BossArmL (-1.56,0,3.05), BossArmR (1.56,0,3.05), BossCrownRing (0,0,4.48)
    clear_scene()
    root = make_empty_root("BossArcaneGolem_Root")
    m_stone = make_mat("Boss_RunicSlate", (0.52, 0.54, 0.50), roughness=0.80)
    m_dark = make_mat("Boss_ObsidianPlate", (0.32, 0.35, 0.36), roughness=0.72)
    m_moss = make_mat("Boss_MossPatch", (0.30, 0.54, 0.28), roughness=0.80)
    m_gold = make_mat("Boss_RoyalGold", (0.84, 0.66, 0.30), roughness=0.36, metallic=0.52)
    m_cyan = make_mat("Boss_CyanRune", (0.32, 0.90, 0.86), roughness=0.20, emission_srgb=(0.30, 0.88, 0.84), emission_strength=2.2)
    m_core = make_mat("Boss_AmethystCore", (0.42, 0.94, 0.78), roughness=0.18, emission_srgb=(0.36, 0.92, 0.74), emission_strength=2.6)

    b_parts = [
        # Rounded Laputa guardian legs & feet
        add_prim("cyl", "LegL", m_stone, loc=(-0.56, 0, 0.72), radius=0.38, depth=1.44, vertices=14, bevel_w=0.05),
        add_prim("cyl", "LegR", m_stone, loc=(0.56, 0, 0.72), radius=0.38, depth=1.44, vertices=14, bevel_w=0.05),
        add_prim("cube", "FootL", m_dark, loc=(-0.56, -0.08, 0.18), scale=(0.66, 0.86, 0.36), bevel_w=0.06),
        add_prim("cube", "FootR", m_dark, loc=(0.56, -0.08, 0.18), scale=(0.66, 0.86, 0.36), bevel_w=0.06),
        # Waist & broad rounded chest
        add_prim("cyl", "Waist", m_dark, loc=(0, 0, 1.56), radius=0.78, depth=0.58, vertices=16, bevel_w=0.06),
        add_prim("torus", "WaistBrass", m_gold, loc=(0, 0, 1.72), major_radius=0.82, minor_radius=0.08),
        add_prim("sphere", "ChestTorso", m_stone, loc=(0, 0, 2.75), scale=(1.28, 0.86, 1.12), segs=20, rings=14),
        add_prim("torus", "ChestCollar", m_gold, loc=(0, -0.04, 3.38), major_radius=0.88, minor_radius=0.08),
        # Cozy Laputa dome head with single glowing sky-emerald eye
        add_prim("cyl", "HeadDome", m_stone, loc=(0, -0.08, 3.88), radius=0.52, depth=0.68, vertices=16, bevel_w=0.08),
        add_prim("sphere", "HeadTop", m_stone, loc=(0, -0.08, 4.20), scale=(0.50, 0.50, 0.24), segs=16, rings=10),
        add_prim("sphere", "EyeGlow", m_cyan, loc=(0, -0.58, 3.92), scale=(0.18, 0.08, 0.18), segs=14, rings=10),
        add_prim("torus", "EyeRim", m_gold, loc=(0, -0.54, 3.92), rot=(math.radians(90), 0, 0), major_radius=0.22, minor_radius=0.04),
        # Moss patches on shoulders & back
        add_soft_puff("MossChestL", m_moss, (-0.82, 0.24, 3.45), scale=(0.45, 0.40, 0.24), seed=701),
        add_soft_puff("MossChestR", m_moss, (0.82, -0.18, 3.42), scale=(0.42, 0.36, 0.22), seed=702),
        add_soft_puff("MossFootL", m_moss, (-0.56, 0.15, 0.36), scale=(0.36, 0.32, 0.14), seed=703),
    ]
    boss_body = join_objs(b_parts, "BossBody")
    boss_body.parent = root

    # BossCore at (0, -0.62, 2.65)
    core_parts = [
        add_prim("ico", "CoreInner", m_core, loc=(0, 0, 0), scale=(0.34, 0.34, 0.42), subdivisions=2),
        add_prim("torus", "CoreRing", m_gold, loc=(0, 0, 0), rot=(math.radians(78), 0, 0), major_radius=0.46, minor_radius=0.05),
    ]
    boss_core = join_objs(core_parts, "BossCore")
    boss_core.location = (0.0, -0.62, 2.65)
    boss_core.parent = root

    # BossArmL / BossArmR at (±1.56, 0, 3.05) — long Laputa guardian arms
    arm_objs = []
    for side in (-1.0, 1.0):
        tag = "L" if side < 0 else "R"
        ap = [
            add_prim("sphere", f"Shoulder_{tag}", m_stone, loc=(0, 0, 0), scale=(0.46, 0.46, 0.42), segs=16, rings=10),
            add_soft_puff(f"ArmMoss_{tag}", m_moss, (side * 0.10, 0.08, 0.32), scale=(0.34, 0.30, 0.16), seed=710 + int(side)),
            add_prim("cyl", f"UpperArm_{tag}", m_dark, loc=(side * 0.08, 0, -0.65), radius=0.24, depth=0.95, vertices=12, bevel_w=0.03),
            add_prim("cyl", f"Forearm_{tag}", m_stone, loc=(side * 0.12, -0.06, -1.48), radius=0.34, depth=0.95, vertices=14, bevel_w=0.05),
            add_prim("torus", f"WristRune_{tag}", m_cyan, loc=(side * 0.12, -0.06, -1.78), major_radius=0.36, minor_radius=0.045),
        ]
        arm = join_objs(ap, f"BossArm{tag}")
        arm.location = (side * 1.56, 0.0, 3.05)
        arm.parent = root
        arm_objs.append(arm)

    # BossCrownRing at (0, 0, 4.48)
    cr_parts = [add_prim("torus", "CrownRingBase", m_gold, loc=(0, 0, 0), major_radius=0.72, minor_radius=0.055)]
    for k in range(6):
        a = k * math.tau / 6.0
        cr_parts.append(add_prim("ico", f"CrownGem_{k}", m_cyan, loc=(math.cos(a) * 0.72, math.sin(a) * 0.72, 0.10), scale=(0.09, 0.09, 0.16), subdivisions=1))
    boss_crown = join_objs(cr_parts, "BossCrownRing")
    boss_crown.location = (0.0, 0.0, 4.48)
    boss_crown.parent = root

    bake_and_export([boss_body, boss_core, *arm_objs, boss_crown], os.path.join(CUSTOM_DIR, "boss_arcane_golem.glb"), "BossGolem_AO", ao_size=512, root_obj=root)

    # 2. boss_arcane_altar.glb (radius ~4.85, height ~3.77, open center)
    clear_scene()
    m_stone = make_mat("Altar_Obsidian", (0.44, 0.45, 0.48), roughness=0.80)
    m_moss = make_mat("Altar_Moss", (0.30, 0.52, 0.28), roughness=0.82)
    m_gold = make_mat("Altar_RoyalGold", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.52)
    m_cyan = make_mat("Altar_CyanRing", (0.32, 0.88, 0.86), roughness=0.22, emission_srgb=(0.30, 0.86, 0.84), emission_strength=2.0)
    m_cryst = make_mat("Altar_AmethystCrystal", (0.58, 0.44, 0.90), roughness=0.18, emission_srgb=(0.54, 0.40, 0.88), emission_strength=2.2)
    parts = [
        add_prim("cyl", "DaisBase", m_stone, loc=(0, 0, 0.22), radius=4.85, depth=0.44, vertices=12, bevel_w=0.06),
        add_prim("cyl", "DaisStep", m_stone, loc=(0, 0, 0.50), radius=4.15, depth=0.20, vertices=12, bevel_w=0.04),
        add_prim("torus", "InlayGold", m_gold, loc=(0, 0, 0.61), major_radius=3.55, minor_radius=0.06),
        add_prim("torus", "RuneRing", m_cyan, loc=(0, 0, 0.61), major_radius=2.55, minor_radius=0.05),
    ]
    for k in range(4):
        a = k * math.pi * 0.5 + math.pi * 0.25
        px, py = math.cos(a) * 3.85, math.sin(a) * 3.85
        parts.append(add_prim("cyl", f"PylonBase_{k}", m_stone, loc=(px, py, 1.55), radius=0.48, depth=2.30, vertices=8, bevel_w=0.05))
        parts.append(add_prim("ico", f"PylonCryst_{k}", m_cryst, loc=(px, py, 3.18), scale=(0.32, 0.32, 0.58), subdivisions=1))
        parts.append(add_soft_puff(f"PylonMoss_{k}", m_moss, (px * 0.94, py * 0.94, 0.68), scale=(0.45, 0.45, 0.18), seed=720 + k))
    mesh = join_objs(parts, "BossArcaneAltar")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "boss_arcane_altar.glb"), "BossAltar_AO", ao_size=512)

    # 3. cursed_golden_vault.glb (CursedGoldenVault_Root -> VaultBody, VaultSeal at (0,0,2.40))
    clear_scene()
    root = make_empty_root("CursedGoldenVault_Root")
    m_stone = make_mat("Vault_RoyalObsidian", (0.34, 0.34, 0.42), roughness=0.76)
    m_gold = make_mat("Vault_RoyalGold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.56)
    m_glow = make_mat("Vault_TreasureGlow", (1.0, 0.80, 0.28), roughness=0.20, emission_srgb=(1.0, 0.76, 0.24), emission_strength=2.2)
    m_amethyst = make_mat("Vault_CursedAmethyst", (0.64, 0.36, 0.88), roughness=0.22, emission_srgb=(0.60, 0.32, 0.86), emission_strength=2.0)
    vp = [
        add_prim("cyl", "VaultPlinth", m_stone, loc=(0, 0, 0.22), radius=1.70, depth=0.44, vertices=12, bevel_w=0.05),
        add_prim("cube", "VaultChest", m_stone, loc=(0, 0, 0.92), scale=(1.75, 1.32, 1.02), bevel_w=0.08),
        add_prim("cyl", "VaultLid", m_gold, loc=(0, 0, 1.42), rot=(0, math.radians(90), 0), radius=0.62, depth=1.78, vertices=18, bevel_w=0.04),
        add_prim("cube", "VaultStrapL", m_gold, loc=(-0.55, 0, 0.95), scale=(0.16, 1.42, 1.12), bevel_w=0.02),
        add_prim("cube", "VaultStrapR", m_gold, loc=(0.55, 0, 0.95), scale=(0.16, 1.42, 1.12), bevel_w=0.02),
        add_prim("sphere", "VaultLock", m_glow, loc=(0, -0.72, 1.15), scale=(0.18, 0.10, 0.22)),
    ]
    vbody = join_objs(vp, "VaultBody")
    vbody.parent = root
    sp = [
        add_prim("torus", "SealRing", m_gold, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), major_radius=0.36, minor_radius=0.045),
        add_prim("ico", "SealGem", m_amethyst, loc=(0, 0, 0), scale=(0.18, 0.18, 0.32), subdivisions=1),
    ]
    vseal = join_objs(sp, "VaultSeal")
    vseal.location = (0, 0, 2.40)
    vseal.parent = root
    bake_and_export([vbody, vseal], os.path.join(CUSTOM_DIR, "cursed_golden_vault.glb"), "CursedVault_AO", ao_size=512, root_obj=root)

    # 4. starfall_meteor_core.glb (StarfallMeteorCore_Root -> MeteorBody, StarRing at (0,0,1.48))
    clear_scene()
    root = make_empty_root("StarfallMeteorCore_Root")
    m_rock = make_mat("Meteor_CosmicBasalt", (0.36, 0.38, 0.44), roughness=0.82)
    m_gold = make_mat("Meteor_CelestialGold", (0.86, 0.68, 0.30), roughness=0.34, metallic=0.55)
    m_cryst = make_mat("Meteor_StarlightCrystal", (0.36, 0.88, 0.98), roughness=0.18, emission_srgb=(0.34, 0.86, 0.98), emission_strength=2.4)
    m_solar = make_mat("Meteor_SolarCore", (1.0, 0.84, 0.42), roughness=0.18, emission_srgb=(1.0, 0.80, 0.36), emission_strength=2.4)
    mp = [add_soft_puff(f"CraterRock_{i}", m_rock, (math.cos(i * math.tau / 10) * 1.25, math.sin(i * math.tau / 10) * 1.25, 0.22), scale=(0.45, 0.40, 0.34), seed=740 + i) for i in range(10)]
    mp.append(add_prim("ico", "MainCrystal", m_cryst, loc=(0, 0, 1.38), scale=(0.55, 0.55, 1.15), subdivisions=1))
    mp.append(add_prim("ico", "SideCrystalL", m_cryst, loc=(-0.52, 0.22, 0.85), rot=(0, math.radians(-26), 0), scale=(0.28, 0.28, 0.64), subdivisions=1))
    mp.append(add_prim("ico", "SideCrystalR", m_cryst, loc=(0.50, -0.25, 0.82), rot=(0, math.radians(24), 0), scale=(0.26, 0.26, 0.58), subdivisions=1))
    mbody = join_objs(mp, "MeteorBody")
    mbody.parent = root
    sr = join_objs([
        add_prim("torus", "RingGold", m_gold, loc=(0, 0, 0), rot=(math.radians(25), math.radians(15), 0), major_radius=0.95, minor_radius=0.05),
        add_prim("sphere", "StarOrb", m_solar, loc=(0.95, 0, 0), scale=(0.12, 0.12, 0.12)),
    ], "StarRing")
    sr.location = (0, 0, 1.48)
    sr.parent = root
    bake_and_export([mbody, sr], os.path.join(CUSTOM_DIR, "starfall_meteor_core.glb"), "StarfallMeteor_AO", ao_size=512, root_obj=root)

    # 5. king_bounty_crown.glb (~0.71 x 0.71 x 0.41)
    clear_scene()
    m_gold = make_mat("KingCrown_Gold", (0.90, 0.72, 0.26), roughness=0.30, metallic=0.60)
    m_ruby = make_mat("KingCrown_RubyGlow", (0.92, 0.28, 0.34), roughness=0.18, emission_srgb=(0.92, 0.28, 0.34), emission_strength=1.4)
    m_halo = make_mat("KingCrown_HaloGlow", (1.0, 0.86, 0.38), roughness=0.22, emission_srgb=(1.0, 0.84, 0.34), emission_strength=1.8)
    parts = [add_prim("torus", "CrownBand", m_gold, loc=(0, 0, 0.10), major_radius=0.28, minor_radius=0.055)]
    for k in range(6):
        a = k * math.tau / 6.0
        parts.append(add_prim("cone", f"Spike_{k}", m_gold, loc=(math.cos(a) * 0.28, math.sin(a) * 0.28, 0.24), radius1=0.07, radius2=0.015, depth=0.22, vertices=10))
        parts.append(add_prim("sphere", f"Pearl_{k}", m_halo, loc=(math.cos(a) * 0.28, math.sin(a) * 0.28, 0.36), scale=(0.048, 0.048, 0.048)))
    parts.append(add_prim("sphere", "FrontRuby", m_ruby, loc=(0, -0.32, 0.12), scale=(0.065, 0.04, 0.08)))
    mesh = join_objs(parts, "king_bounty_crown")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "king_bounty_crown.glb"), "KingCrown_AO", ao_size=256)

    # 6. chicken_trophy.glb (~0.49 x 0.48 x 0.70)
    clear_scene()
    m_gold = make_mat("Trophy_Gold", (0.92, 0.74, 0.26), roughness=0.30, metallic=0.58)
    m_marb = make_mat("Trophy_Marble", (0.92, 0.89, 0.82), roughness=0.56)
    parts = [
        add_prim("cyl", "Plinth", m_marb, loc=(0, 0, 0.10), radius=0.23, depth=0.20, vertices=16, bevel_w=0.02),
        add_prim("sphere", "PlumpEgg", m_gold, loc=(0, 0, 0.40), scale=(0.17, 0.18, 0.22)),
        add_prim("sphere", "WingL", m_gold, loc=(-0.18, 0, 0.42), scale=(0.05, 0.11, 0.09)),
        add_prim("sphere", "WingR", m_gold, loc=(0.18, 0, 0.42), scale=(0.05, 0.11, 0.09)),
        add_prim("cone", "Beak", m_gold, loc=(0, -0.19, 0.46), rot=(math.radians(-90), 0, 0), radius1=0.05, depth=0.10),
        add_prim("sphere", "Comb", m_gold, loc=(0, -0.04, 0.64), scale=(0.04, 0.09, 0.06)),
    ]
    mesh = join_objs(parts, "chicken_trophy")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "chicken_trophy.glb"), "ChickenTrophy_AO", ao_size=256)

    # 7. victory_podium_3d.glb (Top surface at Z = 0.0 so hero & chicken stand flush at pose_y=0!)
    clear_scene()
    m_stone = make_mat("Podium_Marble", (0.90, 0.86, 0.78), roughness=0.62)
    m_slate = make_mat("Podium_Obsidian", (0.42, 0.45, 0.48), roughness=0.72)
    m_gold = make_mat("Podium_Gold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.54)
    m_carpet = make_mat("Podium_SapphireCarpet", (0.24, 0.48, 0.76), roughness=0.72)
    m_moss = make_mat("Podium_Leaf", (0.34, 0.60, 0.32), roughness=0.76)
    m_glow = make_mat("Podium_VictoryFlame", (1.0, 0.82, 0.38), roughness=0.24, emission_srgb=(1.0, 0.80, 0.34), emission_strength=2.0)
    parts = [
        add_prim("cyl", "MainDeck", m_stone, loc=(0, 0, -0.14), radius=1.62, depth=0.28, vertices=24, bevel_w=0.03),
        add_prim("cyl", "LowerStep", m_slate, loc=(0, 0, -0.36), radius=1.80, depth=0.22, vertices=24, bevel_w=0.03),
        add_prim("cyl", "CarpetPad", m_carpet, loc=(0, 0, -0.01), radius=1.22, depth=0.03, vertices=24),
        add_prim("torus", "RimGold", m_gold, loc=(0, 0, 0.0), major_radius=1.58, minor_radius=0.045),
    ]
    for k in range(4):
        a = k * math.pi * 0.5 + math.pi * 0.25
        lx, ly = math.cos(a) * 1.54, math.sin(a) * 1.54
        parts.append(add_prim("cyl", f"Post_{k}", m_stone, loc=(lx, ly, 0.24), radius=0.11, depth=0.52, vertices=12, bevel_w=0.02))
        parts.append(add_prim("sphere", f"Lantern_{k}", m_glow, loc=(lx, ly, 0.58), scale=(0.11, 0.11, 0.14)))
        parts.append(add_soft_puff(f"Garland_{k}", m_moss, (lx * 0.92, ly * 0.92, 0.06), scale=(0.24, 0.22, 0.10), seed=760 + k))
    mesh = join_objs(parts, "VictoryPodium3D")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "victory_podium_3d.glb"), "VictoryPodium_AO", ao_size=512)

    # 8. victory_trophy_pedestal.glb (VictoryTrophyPedestal_Root -> TrophyPedestalBase, TrophyHalo at (0,0,1.92))
    clear_scene()
    root = make_empty_root("VictoryTrophyPedestal_Root")
    m_marb = make_mat("Trophy_Marble", (0.90, 0.87, 0.80), roughness=0.60)
    m_gold = make_mat("Trophy_Gold", (0.90, 0.72, 0.26), roughness=0.30, metallic=0.58)
    m_velvet = make_mat("Trophy_VelvetBlue", (0.22, 0.44, 0.74), roughness=0.72)
    m_gem = make_mat("Trophy_CyanGem", (0.34, 0.88, 0.96), roughness=0.18, emission_srgb=(0.34, 0.88, 0.96), emission_strength=2.0)
    m_star = make_mat("Trophy_StarGlow", (1.0, 0.86, 0.36), roughness=0.20, emission_srgb=(1.0, 0.84, 0.32), emission_strength=2.2)
    bp = [
        add_prim("cyl", "PedestalBase", m_marb, loc=(0, 0, 0.22), radius=0.80, depth=0.44, vertices=16, bevel_w=0.04),
        add_prim("cyl", "PedestalCol", m_marb, loc=(0, 0, 0.78), radius=0.46, depth=0.72, vertices=16),
        add_prim("cyl", "Cushion", m_velvet, loc=(0, 0, 1.22), radius=0.54, depth=0.16, vertices=16, bevel_w=0.04),
        add_prim("sphere", "ChaliceEgg", m_gold, loc=(0, 0, 1.62), scale=(0.28, 0.28, 0.34)),
        add_prim("sphere", "CrownGem", m_gem, loc=(0, -0.28, 1.68), scale=(0.08, 0.06, 0.10)),
    ]
    base_obj = join_objs(bp, "TrophyPedestalBase")
    base_obj.parent = root
    halo = join_objs([
        add_prim("torus", "HaloRing", m_gold, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), major_radius=0.58, minor_radius=0.04),
        add_prim("sphere", "TopStar", m_star, loc=(0, 0, 0.58), scale=(0.11, 0.11, 0.11)),
    ], "TrophyHalo")
    halo.location = (0, 0, 1.92)
    halo.parent = root
    bake_and_export([base_obj, halo], os.path.join(CUSTOM_DIR, "victory_trophy_pedestal.glb"), "VictoryTrophyPed_AO", ao_size=512, root_obj=root)


# ---------------------------------------------------------------------------
# GROUP 5: ANIMATED LANDMARKS (7 GLBs)
# ---------------------------------------------------------------------------
def build_animated_landmarks():
    # 1. crystal_lighthouse_tower.glb (Lighthouse_Root -> LighthouseTowerMesh, LighthouseBeacon at (0,0,9.55))
    clear_scene()
    lh_root = make_empty_root("Lighthouse_Root")
    m_stone = make_mat("LH_DarkSlate", (0.50, 0.52, 0.54), roughness=0.80)
    m_cream = make_mat("LH_IvoryStone", (0.83, 0.77, 0.66), roughness=0.80)
    m_timber = make_mat("LH_Timber", (0.42, 0.26, 0.15), roughness=0.74)
    m_roof = make_mat("LH_RoyalBlue", (0.24, 0.46, 0.72), roughness=0.66)
    m_gold = make_mat("LH_TrimGold", (0.86, 0.68, 0.28), roughness=0.38, metallic=0.42)
    m_win = make_mat("LH_WinGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.25)
    m_beacon = make_mat("LH_BeaconCyan", (0.34, 0.90, 0.98), roughness=0.20, emission_srgb=(0.30, 0.88, 0.98), emission_strength=2.2)

    tp = [
        add_prim("cyl", "CliffBase", m_stone, loc=(0, 0, 0.85), radius=2.55, depth=1.70, vertices=16, bevel_w=0.08),
        add_prim("cyl", "ShaftLow", m_cream, loc=(0, 0, 3.30), radius=1.95, depth=3.30, vertices=18),
        add_prim("cyl", "BandMid", m_roof, loc=(0, 0, 5.15), radius=1.82, depth=0.55, vertices=18),
        add_prim("cyl", "ShaftHigh", m_cream, loc=(0, 0, 7.05), radius=1.62, depth=3.30, vertices=18),
        add_prim("cyl", "Balcony", m_stone, loc=(0, 0, 8.75), radius=2.12, depth=0.34, vertices=18, bevel_w=0.04),
        add_prim("torus", "BalconyRail", m_gold, loc=(0, 0, 9.15), major_radius=2.02, minor_radius=0.05),
    ]
    tp.extend(add_framed_window("LHWinLow", m_timber, m_win, (0, -1.94, 3.20), w=0.52, h=0.72))
    tp.extend(add_framed_window("LHWinHigh", m_timber, m_win, (0, -1.62, 6.80), w=0.46, h=0.64))
    tp.extend(add_curved_cone_roof("LHCap", m_roof, m_gold, 0, 0, 10.25, 1.75, 1.65, flare=1.18))
    tower = join_objs(tp, "LighthouseTowerMesh")
    tower.parent = lh_root

    bp = [
        add_prim("ico", "BeaconCore", m_beacon, loc=(0, 0, 0), scale=(0.56, 0.56, 0.65), subdivisions=2),
        add_prim("torus", "BeaconFrame", m_gold, loc=(0, 0, 0), major_radius=0.72, minor_radius=0.05),
    ]
    beacon = join_objs(bp, "LighthouseBeacon")
    beacon.location = (0, 0, 9.55)
    beacon.parent = lh_root
    bake_and_export([tower, beacon], os.path.join(CUSTOM_DIR, "crystal_lighthouse_tower.glb"), "Lighthouse_AO", ao_size=512, root_obj=lh_root)

    # 2. fantasy_clock_belltower.glb (FantasyClockTower_Root -> ClockTowerBody, ClockHand at (0,-1.61,6.45))
    clear_scene()
    root = make_empty_root("FantasyClockTower_Root")
    m_stone = make_mat("Clock_CutStone", (0.58, 0.56, 0.52), roughness=0.82)
    m_cream = make_mat("Clock_CreamPlaster", (0.80, 0.73, 0.61), roughness=0.82)
    m_timber = make_mat("Clock_OakTimber", (0.42, 0.26, 0.15), roughness=0.74)
    m_roof = make_mat("Clock_RoyalRoof", (0.26, 0.46, 0.64), roughness=0.68)
    m_gold = make_mat("Clock_RoyalGold", (0.86, 0.68, 0.28), roughness=0.38, metallic=0.42)
    m_dial = make_mat("Clock_DialGlow", (0.92, 0.86, 0.72), roughness=0.45, emission_srgb=(0.94, 0.82, 0.56), emission_strength=0.35)
    m_win = make_mat("Clock_WinGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.15)

    cp = [
        add_prim("cube", "ClockBase", m_stone, loc=(0, 0, 1.35), scale=(3.65, 3.65, 2.70), bevel_w=0.08),
        add_prim("cube", "ClockMid", m_cream, loc=(0, 0, 5.10), scale=(3.05, 3.05, 4.90), bevel_w=0.06),
        add_prim("cube", "ClockBelt1", m_timber, loc=(0, 0, 4.10), scale=(3.20, 3.20, 0.18), bevel_w=0.02),
        add_prim("cube", "ClockBelt2", m_timber, loc=(0, 0, 7.45), scale=(3.20, 3.20, 0.18), bevel_w=0.02),
        add_prim("cyl", "ClockFace", m_dial, loc=(0, -1.55, 6.45), rot=(math.radians(90), 0, 0), radius=0.95, depth=0.08, vertices=24),
        add_prim("torus", "ClockRim", m_gold, loc=(0, -1.56, 6.45), rot=(math.radians(90), 0, 0), major_radius=0.98, minor_radius=0.07),
        add_prim("cube", "BelfryBase", m_timber, loc=(0, 0, 8.30), scale=(2.85, 2.85, 1.50), bevel_w=0.04),
        add_prim("cyl", "BelfryBell", m_gold, loc=(0, 0, 8.35), radius=0.48, depth=0.75, vertices=16),
    ]
    cp.extend(add_arched_door("ClockDoor", m_timber, m_stone, m_gold, 0.0, -1.84, 0.0, w=0.95, h=1.85))
    cp.extend(add_framed_window("ClockWinF", m_timber, m_win, (0, -1.54, 4.75), w=0.68, h=0.78))
    for sx in (-1.42, 1.42):
        for sy in (-1.42, 1.42):
            cp.append(add_prim("cube", f"CTBeam_{sx}_{sy}", m_timber, loc=(sx, sy, 5.10), scale=(0.26, 0.26, 5.0), bevel_w=0.02))
    cp.extend(add_curved_cone_roof("ClockSpire", m_roof, m_gold, 0, 0, 9.10, 2.05, 3.72, flare=1.18))
    tbody = join_objs(cp, "ClockTowerBody")
    tbody.parent = root

    hp = [
        add_prim("cube", "MinuteHand", m_gold, loc=(0, 0, 0.34), scale=(0.08, 0.05, 0.72), bevel_w=0.01),
        add_prim("sphere", "HandHub", m_gold, loc=(0, 0, 0), scale=(0.10, 0.06, 0.10)),
    ]
    hand = join_objs(hp, "ClockHand")
    hand.location = (0, -1.61, 6.45)
    hand.parent = root
    bake_and_export([tbody, hand], os.path.join(CUSTOM_DIR, "fantasy_clock_belltower.glb"), "ClockTower_AO", ao_size=512, root_obj=root)

    # 3. fantasy_observatory_gazebo.glb (ObservatoryGazebo_Root -> ObservatoryBody, AstrolabeRing at (0,0,2.38))
    # P2 Upgrade: thicker fluted columns + stone capitals + curved colonnade arches + brass ribbed observatory dome!
    clear_scene()
    root = make_empty_root("ObservatoryGazebo_Root")
    m_marb = make_mat("Obs_WhiteMarble", (0.86, 0.82, 0.74), roughness=0.72)
    m_slate = make_mat("Obs_RoyalSlate", (0.44, 0.46, 0.52), roughness=0.78)
    m_dome = make_mat("Obs_SapphireDome", (0.28, 0.48, 0.72), roughness=0.62)
    m_gold = make_mat("Obs_RoyalGold", (0.86, 0.68, 0.30), roughness=0.38, metallic=0.38)
    m_star = make_mat("Obs_StarGlow", (0.38, 0.90, 0.98), roughness=0.22, emission_srgb=(0.36, 0.88, 0.98), emission_strength=1.4)

    gp = [
        add_prim("cyl", "Terrace", m_marb, loc=(0, 0, 0.24), radius=3.65, depth=0.48, vertices=24, bevel_w=0.05),
        add_prim("torus", "TerraceTrim", m_gold, loc=(0, 0, 0.48), major_radius=3.55, minor_radius=0.05),
        add_prim("cyl", "CenterPed", m_slate, loc=(0, 0, 0.95), radius=0.58, depth=1.10, vertices=14, bevel_w=0.03),
    ]
    col_pts = []
    for k in range(6):
        a = k * math.tau / 6.0
        px, py = math.cos(a) * 3.12, math.sin(a) * 3.12
        col_pts.append((px, py))
        gp.append(add_prim("cyl", f"ColBase_{k}", m_slate, loc=(px, py, 0.62), radius=0.40, depth=0.30, vertices=14, bevel_w=0.03))
        gp.append(add_prim("cyl", f"Col_{k}", m_marb, loc=(px, py, 2.35), radius=0.28, depth=3.40, vertices=14))
        gp.append(add_prim("cyl", f"ColCap_{k}", m_gold, loc=(px, py, 4.05), radius=0.38, depth=0.24, vertices=14, bevel_w=0.03))
    # Colonnade arches between adjacent pillars
    for k in range(6):
        p0, p1 = Vector(col_pts[k]), Vector(col_pts[(k + 1) % 6])
        a_rings = []
        for si in range(9):
            t = si / 8.0
            xy = p0.lerp(p1, t)
            az = 3.55 + math.sin(t * math.pi) * 0.62
            a_rings.append([Vector((xy.x, xy.y + math.cos(a) * 0.14, az + math.sin(a) * 0.16)) for a in [s / 8.0 * math.tau for s in range(8)]])
        gp.append(add_loft(f"ColArch_{k}", m_marb, a_rings))
    gp.append(add_prim("cyl", "DomeRing", m_slate, loc=(0, 0, 4.35), radius=3.48, depth=0.46, vertices=24, bevel_w=0.04))
    gp.append(add_prim("torus", "CorniceGold", m_gold, loc=(0, 0, 4.58), major_radius=3.42, minor_radius=0.07))
    gp.append(add_prim("sphere", "DomeCap", m_dome, loc=(0, 0, 4.50), scale=(3.26, 3.26, 2.52), segs=28, rings=16))
    # Ornate brass meridian ribs & telescope slit shutter on the dome
    for rk in range(6):
        ra = rk * math.tau / 6.0
        rib_rings = []
        for si in range(11):
            el = (si / 10.0) * math.pi * 0.48
            rr = 3.30 * math.cos(el)
            zz = 4.50 + 2.55 * math.sin(el)
            rib_rings.append([Vector((math.cos(ra) * (rr + math.cos(a) * 0.06), math.sin(ra) * (rr + math.cos(a) * 0.06), zz + math.sin(a) * 0.06)) for a in [s / 8.0 * math.tau for s in range(8)]])
        gp.append(add_loft(f"DomeRib_{rk}", m_gold, rib_rings))
    gp.append(add_prim("cone", "DomeSpire", m_gold, loc=(0, 0, 7.45), radius1=0.34, depth=1.15, vertices=14))
    gbody = join_objs(gp, "ObservatoryBody")
    gbody.parent = root

    ap = [
        add_prim("torus", "RingOuter", m_gold, loc=(0, 0, 0), rot=(math.radians(65), 0, 0), major_radius=0.82, minor_radius=0.05),
        add_prim("torus", "RingInner", m_gold, loc=(0, 0, 0), rot=(math.radians(25), math.radians(55), 0), major_radius=0.62, minor_radius=0.04),
        add_prim("sphere", "StarCenter", m_star, loc=(0, 0, 0), scale=(0.24, 0.24, 0.24)),
    ]
    aring = join_objs(ap, "AstrolabeRing")
    aring.location = (0, 0, 2.38)
    aring.parent = root
    bake_and_export([gbody, aring], os.path.join(CUSTOM_DIR, "fantasy_observatory_gazebo.glb"), "Observatory_AO", ao_size=512, root_obj=root)

    # 4. fantasy_waterwheel_mill.glb (WaterwheelMill_Root -> WaterwheelMillBody, WaterwheelBlade at (2.42,0,1.72))
    clear_scene()
    root = make_empty_root("WaterwheelMill_Root")
    mp = build_cottage_shell("WaterMill", -0.25, 0.0, 4.20, 5.80, 2.85, 2.65, (0.28, 0.48, 0.66), has_dormer=True, has_chimney=True)
    m_water = make_mat("Mill_WaterStream", (0.34, 0.78, 0.88), roughness=0.22, coat=0.5, emission_srgb=(0.26, 0.72, 0.82), emission_strength=0.6)
    m_timber = make_mat("Mill_DarkTimber", (0.42, 0.26, 0.15), roughness=0.72)
    m_gold = make_mat("Mill_GoldTrim", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.50)
    mp.append(add_prim("cube", "WaterTrough", m_water, loc=(2.42, 0, 0.18), scale=(1.55, 7.20, 0.36), bevel_w=0.04))
    mbody = join_objs(mp, "WaterwheelMillBody")
    mbody.parent = root

    wp = [
        add_prim("cyl", "WheelAxle", m_gold, loc=(0, 0, 0), rot=(0, math.radians(90), 0), radius=0.22, depth=1.35, vertices=14),
        add_prim("torus", "WheelRimL", m_timber, loc=(-0.38, 0, 0), rot=(0, math.radians(90), 0), major_radius=1.42, minor_radius=0.09),
        add_prim("torus", "WheelRimR", m_timber, loc=(0.38, 0, 0), rot=(0, math.radians(90), 0), major_radius=1.42, minor_radius=0.09),
    ]
    for k in range(10):
        a = k * math.tau / 10.0
        sy, sz = math.cos(a) * 1.40, math.sin(a) * 1.40
        wp.append(add_prim("cube", f"Spoke_{k}", m_timber, loc=(0, sy * 0.5, sz * 0.5), rot=(-a, 0, 0), scale=(0.10, 1.40, 0.08)))
        wp.append(add_prim("cube", f"Paddle_{k}", m_timber, loc=(0, sy, sz), rot=(-a, 0, 0), scale=(0.86, 0.08, 0.34), bevel_w=0.015))
    wheel = join_objs(wp, "WaterwheelBlade")
    wheel.location = (2.42, 0, 1.72)
    wheel.parent = root
    bake_and_export([mbody, wheel], os.path.join(CUSTOM_DIR, "fantasy_waterwheel_mill.glb"), "WaterwheelMill_AO", ao_size=512, root_obj=root)

    # 5. fantasy_windmill_tower.glb (FantasyWindmill_Root -> WindmillTowerMesh, WindmillSails at (0,-2.44,5.45))
    clear_scene()
    wm_root = make_empty_root("FantasyWindmill_Root")
    m_stone = make_mat("Mill_WarmStone", (0.58, 0.56, 0.51), roughness=0.82)
    m_cream = make_mat("Mill_CreamPlaster", (0.80, 0.73, 0.61), roughness=0.82)
    m_roof = make_mat("Mill_RoyalBlueRoof", (0.26, 0.46, 0.66), roughness=0.68)
    m_timber = make_mat("Mill_DarkTimber", (0.42, 0.26, 0.15), roughness=0.74)
    m_sail = make_mat("Mill_SailLinen", (0.94, 0.89, 0.78), roughness=0.76)
    m_win = make_mat("Mill_WindowGlow", (1.0, 0.80, 0.42), roughness=0.38, emission_srgb=(1.0, 0.76, 0.34), emission_strength=1.15)

    wmp = [
        add_prim("cyl", "BaseStone", m_stone, loc=(0, 0, 1.15), radius=2.30, depth=2.30, vertices=16, bevel_w=0.06),
        add_prim("cyl", "UpperTower", m_cream, loc=(0, 0, 3.85), radius=1.92, depth=3.30, vertices=16),
        add_prim("torus", "MidBelt", m_timber, loc=(0, 0, 2.35), major_radius=2.04, minor_radius=0.10),
        add_prim("torus", "TopBelt", m_timber, loc=(0, 0, 5.40), major_radius=1.96, minor_radius=0.09),
    ]
    wmp.extend(add_arched_door("MillDoor", m_timber, m_stone, m_timber, 0.0, -2.28, 0.0, w=0.95, h=1.80))
    wmp.extend(add_framed_window("MillWinF", m_timber, m_win, (0, -1.94, 3.85), w=0.60, h=0.68))
    wmp.extend(add_framed_window("MillWinL", m_timber, m_win, (-1.94, 0, 3.85), rot_z=math.radians(90), w=0.56, h=0.64))
    wmp.extend(add_framed_window("MillWinR", m_timber, m_win, (1.94, 0, 3.85), rot_z=math.radians(90), w=0.56, h=0.64))
    wmp.extend(add_curved_cone_roof("WindmillCap", m_roof, m_timber, 0, 0, 5.45, 2.25, 2.35, flare=1.18))
    wm_tower = join_objs(wmp, "WindmillTowerMesh")
    wm_tower.parent = wm_root

    wsp = [add_prim("cyl", "SailHub", m_timber, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), radius=0.28, depth=0.65, vertices=14)]
    for k in range(4):
        a = k * math.pi * 0.5 + math.radians(24)
        dx, dz = math.cos(a), math.sin(a)
        wsp.append(add_prim("cube", f"Arm_{k}", m_timber, loc=(dx * 1.50, -0.10, dz * 1.50), rot=(0, -a, 0), scale=(2.95, 0.12, 0.12)))
        wsp.append(add_prim("cube", f"Sail_{k}", m_sail, loc=(dx * 1.68, -0.14, dz * 1.68), rot=(0, -a, 0), scale=(2.25, 0.04, 0.68), bevel_w=0.015))
    sails = join_objs(wsp, "WindmillSails")
    sails.location = (0, -2.44, 5.45)
    sails.parent = wm_root
    bake_and_export([wm_tower, sails], os.path.join(CUSTOM_DIR, "fantasy_windmill_tower.glb"), "WindmillTower_AO", ao_size=512, root_obj=wm_root)

    # 6. fountain_wishing_shrine.glb (WishingFountainShrine_Root -> WishingFountainBase, WishingLotus at (0,0,2.48))
    clear_scene()
    root = make_empty_root("WishingFountainShrine_Root")
    m_marb = make_mat("WishFountain_Marble", (0.90, 0.88, 0.82), roughness=0.64)
    m_gold = make_mat("WishFountain_GoldTrim", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.54)
    m_water = make_mat("WishFountain_Water", (0.34, 0.84, 0.92), roughness=0.18, coat=0.55, emission_srgb=(0.28, 0.78, 0.88), emission_strength=0.65)
    m_lotus = make_mat("WishFountain_LotusPink", (0.98, 0.66, 0.78), roughness=0.34, emission_srgb=(0.98, 0.62, 0.76), emission_strength=1.4)
    m_leaf = make_mat("WishFountain_Leaf", (0.32, 0.62, 0.34), roughness=0.72)
    fp = [
        add_prim("cyl", "BasinOuter", m_marb, loc=(0, 0, 0.42), radius=2.32, depth=0.84, vertices=24, bevel_w=0.06),
        add_prim("cyl", "WaterPool", m_water, loc=(0, 0, 0.72), radius=2.05, depth=0.16, vertices=24),
        add_prim("cyl", "Pillar", m_marb, loc=(0, 0, 1.35), radius=0.45, depth=1.35, vertices=16),
        add_prim("cyl", "UpperBowl", m_marb, loc=(0, 0, 1.98), radius=0.98, depth=0.36, vertices=20, bevel_w=0.04),
        add_prim("cyl", "UpperWater", m_water, loc=(0, 0, 2.12), radius=0.82, depth=0.08, vertices=20),
        add_prim("cyl", "Spout", m_marb, loc=(0, 0, 2.26), radius=0.16, depth=0.28, vertices=12),
        add_prim("torus", "GoldRim", m_gold, loc=(0, 0, 0.84), major_radius=2.26, minor_radius=0.06),
        add_prim("cyl", "Lily1", m_leaf, loc=(-1.15, -0.75, 0.81), radius=0.28, depth=0.03, vertices=14),
        add_prim("cyl", "Lily2", m_leaf, loc=(1.25, 0.62, 0.81), radius=0.24, depth=0.03, vertices=14),
    ]
    fbase = join_objs(fp, "WishingFountainBase")
    fbase.parent = root
    lp = [add_prim("sphere", f"Petal_{k}", m_lotus, loc=(math.cos(k * math.tau / 6) * 0.16, math.sin(k * math.tau / 6) * 0.16, 0), rot=(0, 0, k * math.tau / 6), scale=(0.14, 0.08, 0.20)) for k in range(6)]
    lp.append(add_prim("sphere", "LotusCore", m_gold, loc=(0, 0, 0.05), scale=(0.12, 0.12, 0.12)))
    lotus = join_objs(lp, "WishingLotus")
    lotus.location = (0, 0, 2.48)
    lotus.parent = root
    bake_and_export([fbase, lotus], os.path.join(CUSTOM_DIR, "fountain_wishing_shrine.glb"), "WishingShrine_AO", ao_size=512, root_obj=root)

    # 7. royal_bounty_board.glb (RoyalBountyBoard_Root -> RoyalBountyBoardBase, BountyCrest at (0,0,2.92))
    clear_scene()
    root = make_empty_root("RoyalBountyBoard_Root")
    m_wood = make_mat("Bounty_Timber", (0.48, 0.30, 0.17), roughness=0.72)
    m_dark = make_mat("Bounty_DarkWood", (0.30, 0.18, 0.10), roughness=0.76)
    m_roof = make_mat("Bounty_RoyalRoof", (0.74, 0.34, 0.24), roughness=0.70)
    m_paper = make_mat("Bounty_Parchment", (0.95, 0.89, 0.74), roughness=0.78)
    m_seal = make_mat("Bounty_WaxSeal", (0.84, 0.24, 0.24), roughness=0.45)
    m_gold = make_mat("Bounty_Gold", (0.88, 0.70, 0.28), roughness=0.32, metallic=0.55)
    bp = [
        add_prim("cube", "PostL", m_dark, loc=(-1.05, 0, 1.15), scale=(0.18, 0.18, 2.30), bevel_w=0.02),
        add_prim("cube", "PostR", m_dark, loc=(1.05, 0, 1.15), scale=(0.18, 0.18, 2.30), bevel_w=0.02),
        add_prim("cube", "BoardBack", m_wood, loc=(0, 0, 1.38), scale=(2.05, 0.16, 1.25), bevel_w=0.03),
        add_prim("cube", "Notice1", m_paper, loc=(-0.50, -0.10, 1.48), rot=(0, math.radians(-5), 0), scale=(0.54, 0.03, 0.68)),
        add_prim("cube", "Notice2", m_paper, loc=(0.35, -0.10, 1.38), rot=(0, math.radians(6), 0), scale=(0.58, 0.03, 0.64)),
        add_prim("sphere", "Seal1", m_seal, loc=(-0.50, -0.12, 1.72), scale=(0.06, 0.02, 0.06)),
        add_prim("sphere", "Seal2", m_seal, loc=(0.35, -0.12, 1.60), scale=(0.06, 0.02, 0.06)),
    ]
    bp.extend(add_flared_gable_roof("BoardRoof", m_roof, m_dark, 0, 0, 2.15, 2.32, 0.92, 0.55, overhang=0.08, eave_flare=0.08, gable_mat=m_wood, add_truss=False))
    bbase = join_objs(bp, "RoyalBountyBoardBase")
    bbase.parent = root
    crest = join_objs([
        add_prim("torus", "CrestRing", m_gold, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), major_radius=0.22, minor_radius=0.035),
        add_prim("ico", "CrestGem", m_gold, loc=(0, 0, 0), scale=(0.14, 0.08, 0.18), subdivisions=1),
    ], "BountyCrest")
    crest.location = (0, 0, 2.92)
    crest.parent = root
    bake_and_export([bbase, crest], os.path.join(CUSTOM_DIR, "royal_bounty_board.glb"), "BountyBoard_AO", ao_size=512, root_obj=root)


# ---------------------------------------------------------------------------
# GROUP 6: BRIDGES, PIER & WALK-THROUGH ARCHES (6 GLBs — Exact Clearances!)
# ---------------------------------------------------------------------------
def build_bridges_pier_arches():
    # 1. fantasy_stone_arch_bridge.glb (Span along X -5..+5, width Y ±1.95, arched deck matches world_builder.gd 3-box collider!)
    clear_scene()
    m_stone = make_mat("Bridge_WarmStone", (0.70, 0.67, 0.60), roughness=0.80)
    m_cobble = make_mat("Bridge_CobbleSlate", (0.54, 0.54, 0.52), roughness=0.82)
    m_moss = make_mat("Bridge_Moss", (0.34, 0.56, 0.30), roughness=0.80)
    m_gold = make_mat("Bridge_RoyalGold", (0.84, 0.66, 0.28), roughness=0.38, metallic=0.50)
    m_glow = make_mat("Bridge_FairyLantern", (0.40, 0.92, 0.98), roughness=0.20, emission_srgb=(0.36, 0.90, 0.98), emission_strength=2.2)

    def deck_fn(u, v):
        x = -4.95 + u * 9.90
        y = -1.78 + v * 3.56
        arch_z = 1.15 * math.cos((u - 0.5) * math.pi * 0.92)
        return (x, y, arch_z)

    parts = [add_grid("BridgeDeck", m_cobble, 20, 8, deck_fn, thickness=0.36)]
    # Stone parapets & lantern posts along Y=±1.78
    for side in (-1.0, 1.0):
        py = side * 1.78
        for k in range(11):
            u = k / 10.0
            px = -4.6 + u * 9.2
            pz = 1.15 * math.cos((u - 0.5) * math.pi * 0.92)
            parts.append(add_prim("cube", f"Parapet_{side}_{k}", m_stone, loc=(px, py, pz + 0.38), scale=(0.95, 0.32, 0.72), bevel_w=0.04))
        for px_p in (-4.4, 0.0, 4.4):
            pz_p = 1.15 * math.cos((px_p / 9.9) * math.pi * 0.92)
            parts.append(add_prim("cyl", f"LanternPost_{side}_{px_p}", m_stone, loc=(px_p, py, pz_p + 0.95), radius=0.16, depth=1.20, vertices=10, bevel_w=0.02))
            parts.append(add_prim("sphere", f"LanternOrb_{side}_{px_p}", m_glow, loc=(px_p, py, pz_p + 1.65), scale=(0.16, 0.16, 0.20)))
            parts.append(add_prim("cone", f"LanternCap_{side}_{px_p}", m_gold, loc=(px_p, py, pz_p + 1.88), radius1=0.22, depth=0.20, vertices=10))
    # Stone abutments extending to Z = -0.95
    for ax in (-4.2, 4.2):
        parts.append(add_prim("cube", f"Abutment_{ax}", m_stone, loc=(ax, 0, -0.45), scale=(1.60, 3.70, 1.05), bevel_w=0.06))
        parts.append(add_soft_puff(f"BridgeMoss_{ax}", m_moss, (ax * 0.95, 1.72, 0.28), scale=(0.45, 0.28, 0.14), seed=800 + int(ax)))
    mesh = join_objs(parts, "FantasyStoneArchBridge")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_stone_arch_bridge.glb"), "StoneBridge_AO", ao_size=512)

    # 2. fantasy_wooden_bridge.glb (Span along Y -4.17..+4.17, width X ±2.43, clear center X between ±2.05)
    clear_scene()
    m_plank = make_mat("Bridge_Plank", (0.58, 0.39, 0.22), roughness=0.74)
    m_timber = make_mat("Bridge_Timber", (0.40, 0.25, 0.14), roughness=0.76)
    m_stone = make_mat("Bridge_Stone", (0.60, 0.58, 0.54), roughness=0.82)
    m_brass = make_mat("Bridge_Brass", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.52)
    m_glow = make_mat("Bridge_LanternGlow", (1.0, 0.80, 0.36), roughness=0.22, emission_srgb=(1.0, 0.76, 0.30), emission_strength=2.0)

    parts = []
    # Arched timber deck planks
    for pi in range(22):
        u = pi / 21.0
        py = -4.05 + u * 8.10
        pz = 0.42 * math.cos((u - 0.5) * math.pi)
        parts.append(add_prim("cube", f"Plank_{pi}", m_plank, loc=(0, py, pz + 0.08), scale=(4.28, 0.33, 0.14), bevel_w=0.015))
    # Side rails & lantern posts at X = ±2.22
    for sx in (-2.22, 2.22):
        for k in range(5):
            u = k / 4.0
            py = -3.75 + u * 7.50
            pz = 0.42 * math.cos((u - 0.5) * math.pi)
            parts.append(add_prim("cube", f"RailPost_{sx}_{k}", m_timber, loc=(sx, py, pz + 0.62), scale=(0.20, 0.20, 1.18), bevel_w=0.02))
            if k in (0, 2, 4):
                parts.append(add_prim("sphere", f"Lantern_{sx}_{k}", m_glow, loc=(sx, py, pz + 1.38), scale=(0.14, 0.14, 0.18)))
                parts.append(add_prim("cone", f"LCap_{sx}_{k}", m_brass, loc=(sx, py, pz + 1.58), radius1=0.20, depth=0.16, vertices=10))
        parts.append(add_prim("cube", f"TopRail_{sx}", m_timber, loc=(sx, 0, 1.15), scale=(0.14, 7.80, 0.14), bevel_w=0.02))
    for ay in (-3.85, 3.85):
        parts.append(add_prim("cube", f"StoneBase_{ay}", m_stone, loc=(0, ay, -0.05), scale=(4.75, 0.85, 0.42), bevel_w=0.04))
    mesh = join_objs(parts, "FantasyWoodenBridge")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_wooden_bridge.glb"), "WoodenBridge_AO", ao_size=512)

    # 3. harbor_wooden_pier.glb (Origin at shore deck Z=0, extends along +Y 0..11.55m, width ±1.8m)
    clear_scene()
    m_deck = make_mat("Pier_DeckPlanks", (0.58, 0.40, 0.24), roughness=0.74)
    m_piling = make_mat("Pier_WetPilings", (0.36, 0.24, 0.15), roughness=0.80)
    m_crate = make_mat("Pier_CargoCrate", (0.66, 0.46, 0.24), roughness=0.70)
    m_iron = make_mat("Pier_Iron", (0.30, 0.32, 0.36), roughness=0.48, metallic=0.45)
    m_glow = make_mat("Pier_LanternGlow", (1.0, 0.80, 0.36), roughness=0.22, emission_srgb=(1.0, 0.76, 0.30), emission_strength=2.2)
    parts = [
        add_prim("cube", "BeamL", m_piling, loc=(-1.45, 5.75, -0.22), scale=(0.24, 11.4, 0.26), bevel_w=0.02),
        add_prim("cube", "BeamR", m_piling, loc=(1.45, 5.75, -0.22), scale=(0.24, 11.4, 0.26), bevel_w=0.02),
    ]
    for pi in range(28):
        py = 0.20 + pi * 0.41
        parts.append(add_prim("cube", f"DockPlank_{pi}", m_deck, loc=(0, py, -0.02), scale=(3.48, 0.35, 0.14), bevel_w=0.015))
    for k in range(5):
        py = 0.8 + k * 2.6
        for sx in (-1.55, 1.55):
            parts.append(add_prim("cyl", f"Piling_{k}_{sx}", m_piling, loc=(sx, py, -1.60), radius=0.20, depth=4.40, vertices=12, bevel_w=0.02))
    # Harbor lantern post at seaward tip
    parts.append(add_prim("cyl", "LampPost", m_iron, loc=(-0.65, 10.95, 1.55), radius=0.08, depth=3.10, vertices=10))
    parts.append(add_prim("sphere", "LampOrb", m_glow, loc=(-0.65, 10.95, 3.15), scale=(0.20, 0.20, 0.26)))
    parts.append(add_prim("cube", "PierCrate", m_crate, loc=(1.05, 8.60, 0.36), scale=(0.68, 0.68, 0.68), bevel_w=0.03))
    mesh = join_objs(parts, "HarborWoodenPier")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "harbor_wooden_pier.glb"), "HarborPier_AO", ao_size=512)

    # 4. fantasy_stone_arch.glb (Clear interior opening 5.4m wide x 4.6m tall! Pillars centered at X=±3.25)
    clear_scene()
    m_stone = make_mat("ArchStoneWarm", (0.72, 0.69, 0.62), roughness=0.80)
    m_dark = make_mat("ArchStoneDark", (0.50, 0.49, 0.46), roughness=0.82)
    m_roof = make_mat("ArchSlateRoof", (0.28, 0.46, 0.60), roughness=0.70)
    m_moss = make_mat("ArchIvyMoss", (0.34, 0.58, 0.30), roughness=0.78)
    m_gold = make_mat("ArchGoldCrest", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.54)
    m_glow = make_mat("ArchLanternGlow", (1.0, 0.80, 0.36), roughness=0.22, emission_srgb=(1.0, 0.78, 0.32), emission_strength=2.2)

    parts = []
    for sx in (-3.25, 3.25):
        parts.append(add_prim("cube", f"PillarBase_{sx}", m_dark, loc=(sx, 0, 0.45), scale=(1.65, 1.65, 0.90), bevel_w=0.06))
        parts.append(add_prim("cube", f"PillarCol_{sx}", m_stone, loc=(sx, 0, 2.55), scale=(1.35, 1.35, 3.60), bevel_w=0.06))
        parts.append(add_soft_puff(f"ArchMoss_{sx}", m_moss, (sx * 0.88, -0.52, 1.85), scale=(0.42, 0.28, 0.36), seed=820 + int(sx)))
    # High stone arch lintel & flared gable roof above Z = 4.6m
    parts.append(add_prim("cube", "ArchLintel", m_stone, loc=(0, 0, 5.15), scale=(8.10, 1.48, 1.15), bevel_w=0.08))
    parts.extend(add_flared_gable_roof("ArchRoof", m_roof, m_gold, 0, 0, 5.70, 8.10, 1.55, 1.45, overhang=0.20, eave_flare=0.14, gable_mat=m_stone, add_truss=False))
    parts.append(add_prim("sphere", "KeystoneCrest", m_gold, loc=(0, -0.78, 5.18), scale=(0.35, 0.14, 0.44)))
    parts.append(add_prim("sphere", "HangingLantern", m_glow, loc=(0, 0, 4.25), scale=(0.20, 0.20, 0.26)))
    mesh = join_objs(parts, "FantasyStoneArch")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_stone_arch.glb"), "StoneArch_AO", ao_size=512)

    # 5. wind_boost_arch.glb (Pillars at X=±2.25, clear center opening ±1.65m x 4.0m tall)
    clear_scene()
    m_stone = make_mat("WindGate_IvoryStone", (0.86, 0.85, 0.78), roughness=0.72)
    m_moss = make_mat("WindGate_ForestMoss", (0.34, 0.60, 0.32), roughness=0.78)
    m_gold = make_mat("WindGate_ElvenGold", (0.86, 0.70, 0.30), roughness=0.34, metallic=0.52)
    m_em = make_mat("WindGate_EmeraldGlow", (0.30, 0.92, 0.62), roughness=0.20, emission_srgb=(0.26, 0.90, 0.58), emission_strength=2.2)

    parts = []
    for sx in (-2.25, 2.25):
        parts.append(add_prim("cyl", f"WGateBase_{sx}", m_stone, loc=(sx, 0, 0.42), radius=0.58, depth=0.84, vertices=12, bevel_w=0.05))
        parts.append(add_prim("cyl", f"WGateCol_{sx}", m_stone, loc=(sx, 0, 2.25), radius=0.42, depth=3.10, vertices=14))
        parts.append(add_soft_puff(f"WGateMoss_{sx}", m_moss, (sx * 0.92, -0.25, 0.95), scale=(0.38, 0.32, 0.20), seed=840 + int(sx)))
        parts.append(add_prim("ico", f"WGateCryst_{sx}", m_em, loc=(sx, 0, 4.18), scale=(0.24, 0.24, 0.48), subdivisions=1))
    # Graceful curved stone arch spanning X = -2.25..+2.25 above Z = 3.8
    arch_rings = []
    for k in range(13):
        t = k / 12.0
        ang = t * math.pi
        ax = -math.cos(ang) * 2.25
        az = 3.65 + math.sin(ang) * 1.05
        arch_rings.append([Vector((ax, math.cos(a) * 0.38, az + math.sin(a) * 0.34)) for a in [s / 10.0 * math.tau for s in range(10)]])
    parts.append(add_loft("WindArchSpan", m_stone, arch_rings))
    parts.append(add_prim("ico", "CenterGaleGem", m_em, loc=(0, 0, 4.45), scale=(0.26, 0.16, 0.32), subdivisions=1))
    mesh = join_objs(parts, "WindBoostArch")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "wind_boost_arch.glb"), "WindGate_AO", ao_size=512)

    # 6. sakura_gazebo_arch.glb (Pillars at X=±2.25, clear center opening ±1.75m x 3.6m tall)
    # P2 Upgrade: Gnarled cherrywood branches + sculpted layered 5-petal sakura blossom rosettes!
    clear_scene()
    m_wood = make_mat("SakArch_CrimsonWood", (0.72, 0.28, 0.24), roughness=0.66)
    m_branch = make_mat("SakArch_CherryBark", (0.38, 0.24, 0.18), roughness=0.78)
    m_stone = make_mat("SakArch_StonePlinth", (0.62, 0.60, 0.56), roughness=0.82)
    m_gold = make_mat("SakArch_GoldTrim", (0.86, 0.68, 0.28), roughness=0.38, metallic=0.38)
    m_sakura = make_mat("SakArch_SakuraPink", (0.98, 0.72, 0.82), roughness=0.70)
    m_sakura_lt = make_mat("SakArch_SakuraCream", (0.99, 0.86, 0.90), roughness=0.68)
    m_glow = make_mat("SakArch_LanternGlow", (1.0, 0.82, 0.44), roughness=0.26, emission_srgb=(1.0, 0.78, 0.38), emission_strength=1.5)

    parts = []
    for sx in (-2.25, 2.25):
        parts.append(add_prim("cyl", f"SakPlinth_{sx}", m_stone, loc=(sx, 0, 0.26), radius=0.52, depth=0.52, vertices=14, bevel_w=0.04))
        parts.append(add_prim("cyl", f"SakPost_{sx}", m_wood, loc=(sx, 0, 2.05), radius=0.22, depth=3.45, vertices=14))
        parts.append(add_prim("sphere", f"SakLantern_{sx}", m_glow, loc=(sx * 0.76, 0, 3.05), scale=(0.16, 0.16, 0.22)))
        parts.append(add_prim("cone", f"SakLanternCap_{sx}", m_wood, loc=(sx * 0.76, 0, 3.26), radius1=0.22, depth=0.14, vertices=10))
    # Gently upturned curved torii crossbeams
    for bz in (3.45, 3.92):
        beam_rings = []
        for k in range(11):
            t = (k / 10.0 - 0.5) * 2.0
            bx = t * 3.15
            up = (t * t) * 0.28
            beam_rings.append([Vector((bx, math.cos(a) * 0.20, bz + up + math.sin(a) * 0.18)) for a in [s / 8.0 * math.tau for s in range(8)]])
        parts.append(add_loft(f"ToriiBeam_{bz}", m_wood, beam_rings))

    # Gnarled cherry branches curving across the arch + sculpted 5-petal sakura blossom rosettes
    for side in (-1.0, 1.0):
        br_rings = []
        for k in range(8):
            t = k / 7.0
            bx = side * (2.55 - t * 1.85)
            by = math.sin(t * math.pi) * 0.28 * side
            bz = 3.20 + math.sin(t * math.pi * 0.75) * 1.15
            r = 0.095 * (1.0 - t * 0.65)
            br_rings.append([Vector((bx, by + math.cos(a) * r, bz + math.sin(a) * r)) for a in [s / 8.0 * math.tau for s in range(8)]])
        parts.append(add_loft(f"CherryBranch_{side}", m_branch, br_rings))

    rng = random.Random(860)
    blossom_centers = [
        (-2.55, 0.22, 3.95), (-2.10, -0.20, 4.18), (-1.55, 0.25, 4.22), (-1.00, -0.16, 4.10),
        (1.05, 0.18, 4.12), (1.55, -0.24, 4.22), (2.10, 0.20, 4.18), (2.55, -0.22, 3.95),
        (-2.35, -0.25, 3.55), (2.35, 0.25, 3.55),
    ]
    for ci, (cx, cy, cz) in enumerate(blossom_centers):
        for ri in range(4):
            ox = cx + rng.uniform(-0.24, 0.24)
            oy = cy + rng.uniform(-0.18, 0.18)
            oz = cz + rng.uniform(-0.14, 0.18)
            rot_r = (rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, math.tau))
            pmat = m_sakura if (ri + ci) % 2 == 0 else m_sakura_lt
            for pk in range(5):
                pa = pk * math.tau / 5.0 + rot_r[2]
                px = ox + math.cos(pa) * 0.13
                py = oy + math.sin(pa) * 0.13
                parts.append(add_prim("sphere", f"Petal_{ci}_{ri}_{pk}", pmat, loc=(px, py, oz), rot=(rot_r[0], rot_r[1], pa), scale=(0.11, 0.08, 0.05), segs=8, rings=6))
            parts.append(add_prim("sphere", f"FloretCore_{ci}_{ri}", m_gold, loc=(ox, oy, oz + 0.02), scale=(0.04, 0.04, 0.04), segs=8, rings=6))

    parts.append(add_prim("cube", "CenterTablet", m_gold, loc=(0, 0, 3.68), scale=(0.54, 0.26, 0.42), bevel_w=0.03))
    mesh = join_objs(parts, "SakuraGazeboArch")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "sakura_gazebo_arch.glb"), "SakuraArch_AO", ao_size=512)


# ---------------------------------------------------------------------------
# GROUP 7: REMAINING 18 STATIC LANDMARKS & INTERACTABLES
# ---------------------------------------------------------------------------
def build_static_landmarks():
    # 1. arcane_jump_pad.glb (r~2.04, h~0.90)
    clear_scene()
    m_stone = make_mat("JumpPad_Stone", (0.58, 0.58, 0.54), roughness=0.78)
    m_gold = make_mat("JumpPad_Gold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_glow = make_mat("JumpPad_CoreGlow", (0.34, 0.90, 0.96), roughness=0.20, emission_srgb=(0.30, 0.88, 0.96), emission_strength=2.2)
    parts = [
        add_prim("cyl", "PadBase", m_stone, loc=(0, 0, 0.18), radius=2.02, depth=0.36, vertices=20, bevel_w=0.06),
        add_prim("torus", "PadGold", m_gold, loc=(0, 0, 0.36), major_radius=1.68, minor_radius=0.07),
        add_prim("cyl", "PadCore", m_glow, loc=(0, 0, 0.36), radius=1.22, depth=0.08, vertices=20),
    ]
    for k in range(4):
        a = k * math.pi * 0.5
        parts.append(add_prim("ico", f"Fin_{k}", m_glow, loc=(math.cos(a) * 1.72, math.sin(a) * 1.72, 0.55), scale=(0.20, 0.20, 0.36), subdivisions=1))
    mesh = join_objs(parts, "ArcaneJumpPad")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "arcane_jump_pad.glb"), "JumpPad_AO", ao_size=256)

    # 2. arcane_shrine.glb (r~1.39, h~2.73)
    clear_scene()
    m_stone = make_mat("Shrine_DarkSlate", (0.52, 0.54, 0.52), roughness=0.78)
    m_marb = make_mat("Shrine_Marble", (0.90, 0.88, 0.80), roughness=0.66)
    m_gold = make_mat("Shrine_GoldTrim", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_glow = make_mat("Shrine_TurquoiseCore", (0.30, 0.92, 0.84), roughness=0.18, emission_srgb=(0.26, 0.90, 0.82), emission_strength=2.2)
    parts = [
        add_prim("cyl", "Step", m_stone, loc=(0, 0, 0.18), radius=1.38, depth=0.36, vertices=14, bevel_w=0.05),
        add_prim("cyl", "Altar", m_marb, loc=(0, 0, 0.88), radius=0.62, depth=1.10, vertices=14, bevel_w=0.04),
        add_prim("torus", "Ring", m_gold, loc=(0, 0, 1.44), major_radius=0.68, minor_radius=0.06),
        add_prim("ico", "SpiritCore", m_glow, loc=(0, 0, 2.15), scale=(0.32, 0.32, 0.56), subdivisions=1),
    ]
    mesh = join_objs(parts, "ArcaneShrine")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "arcane_shrine.glb"), "ArcaneShrine_AO", ao_size=256)

    # 3. arcane_waystone_portal.glb (r~2.15, h~4.18)
    clear_scene()
    m_stone = make_mat("Portal_AncientStone", (0.62, 0.60, 0.56), roughness=0.80)
    m_moss = make_mat("Portal_Moss", (0.34, 0.56, 0.30), roughness=0.80)
    m_gold = make_mat("Portal_RuneGold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_vio = make_mat("Portal_ArcaneViolet", (0.66, 0.42, 0.92), roughness=0.20, emission_srgb=(0.62, 0.38, 0.90), emission_strength=2.2)
    parts = [add_prim("cyl", "WayDais", m_stone, loc=(0, 0, 0.22), radius=2.14, depth=0.44, vertices=16, bevel_w=0.05)]
    for sx in (-1.55, 1.55):
        parts.append(add_prim("cube", f"Monolith_{sx}", m_stone, loc=(sx, 0, 1.95), scale=(0.68, 0.62, 3.20), bevel_w=0.08))
        parts.append(add_soft_puff(f"WayMoss_{sx}", m_moss, (sx * 0.95, -0.25, 0.62), scale=(0.38, 0.28, 0.16), seed=900 + int(sx)))
    parts.append(add_prim("cube", "TopBeam", m_stone, loc=(0, 0, 3.72), scale=(3.85, 0.72, 0.64), bevel_w=0.08))
    parts.append(add_prim("ico", "PortalGem", m_vio, loc=(0, 0, 3.05), scale=(0.24, 0.18, 0.42), subdivisions=1))
    parts.append(add_prim("torus", "RuneHalo", m_gold, loc=(0, 0, 3.72), rot=(math.radians(90), 0, 0), major_radius=0.42, minor_radius=0.05))
    mesh = join_objs(parts, "ArcaneWaystonePortal")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "arcane_waystone_portal.glb"), "WaystonePortal_AO", ao_size=512)

    # 4. crystal_fountain.glb (r~2.54, h~3.69)
    clear_scene()
    m_marb = make_mat("Fountain_Marble", (0.90, 0.88, 0.82), roughness=0.64)
    m_gold = make_mat("Fountain_GoldTrim", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_water = make_mat("Fountain_ManaWater", (0.34, 0.86, 0.94), roughness=0.18, coat=0.55, emission_srgb=(0.28, 0.82, 0.90), emission_strength=0.7)
    m_cryst = make_mat("Fountain_HeartCrystal", (0.36, 0.90, 0.98), roughness=0.18, emission_srgb=(0.34, 0.88, 0.98), emission_strength=2.2)
    parts = [
        add_prim("cyl", "PoolBase", m_marb, loc=(0, 0, 0.40), radius=2.52, depth=0.80, vertices=24, bevel_w=0.06),
        add_prim("cyl", "PoolWater", m_water, loc=(0, 0, 0.68), radius=2.24, depth=0.18, vertices=24),
        add_prim("cyl", "SpireCol", m_marb, loc=(0, 0, 1.65), radius=0.48, depth=2.10, vertices=16),
        add_prim("cyl", "MidBowl", m_marb, loc=(0, 0, 1.95), radius=1.18, depth=0.34, vertices=20, bevel_w=0.04),
        add_prim("torus", "RimGold", m_gold, loc=(0, 0, 0.82), major_radius=2.44, minor_radius=0.06),
        add_prim("ico", "HeartCrystal", m_cryst, loc=(0, 0, 3.15), scale=(0.42, 0.42, 0.68), subdivisions=1),
    ]
    mesh = join_objs(parts, "CrystalFountain")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "crystal_fountain.glb"), "CrystalFountain_AO", ao_size=512)

    # 5. fantasy_adventurer_tent.glb (r~2.12, h~4.02)
    clear_scene()
    m_can = make_mat("Tent_WarmCanvas", (0.94, 0.88, 0.74), roughness=0.78)
    m_red = make_mat("Tent_RoyalCrimson", (0.78, 0.30, 0.24), roughness=0.74)
    m_wood = make_mat("Tent_OakPoles", (0.44, 0.28, 0.16), roughness=0.74)
    m_gold = make_mat("Tent_SpireGold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_glow = make_mat("Tent_LanternGlow", (1.0, 0.82, 0.42), roughness=0.22, emission_srgb=(1.0, 0.78, 0.36), emission_strength=2.0)
    parts = [
        add_prim("cyl", "TentSkirt", m_can, loc=(0, 0, 0.68), radius=1.92, depth=1.36, vertices=16),
        add_prim("cyl", "TentTrim", m_red, loc=(0, 0, 1.42), radius=1.96, depth=0.24, vertices=16, bevel_w=0.03),
    ]
    parts.extend(add_curved_cone_roof("TentRoof", m_red, m_gold, 0, 0, 1.50, 2.08, 2.40, flare=1.18))
    parts.append(add_prim("cyl", "EntrancePost", m_wood, loc=(0, -1.95, 0.95), radius=0.07, depth=1.90, vertices=8))
    parts.append(add_prim("sphere", "TentLantern", m_glow, loc=(0.35, -1.95, 1.55), scale=(0.14, 0.14, 0.18)))
    mesh = join_objs(parts, "FantasyAdventurerTent")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_adventurer_tent.glb"), "AdventurerTent_AO", ao_size=512)

    # 6. fantasy_campfire_outpost.glb ([-1.97..2.02, -1.56..0.97, 0..1.73])
    clear_scene()
    m_stone = make_mat("Camp_Stone", (0.58, 0.56, 0.52), roughness=0.82)
    m_log = make_mat("Camp_OakLog", (0.42, 0.26, 0.15), roughness=0.76)
    m_fire = make_mat("Camp_EmberGlow", (1.0, 0.64, 0.20), roughness=0.28, emission_srgb=(1.0, 0.58, 0.16), emission_strength=2.4)
    m_iron = make_mat("Camp_Iron", (0.28, 0.30, 0.34), roughness=0.48, metallic=0.45)
    parts = [add_prim("sphere", f"HearthStone_{i}", m_stone, loc=(math.cos(i * math.tau / 10) * 0.72, math.sin(i * math.tau / 10) * 0.70, 0.14), scale=(0.24, 0.22, 0.16)) for i in range(10)]
    parts.append(add_prim("cyl", "LogA", m_log, loc=(0, 0, 0.22), rot=(math.radians(78), 0, math.radians(30)), radius=0.10, depth=0.95, vertices=8))
    parts.append(add_prim("cyl", "LogB", m_log, loc=(0, 0, 0.22), rot=(math.radians(78), 0, math.radians(-45)), radius=0.10, depth=0.95, vertices=8))
    parts.append(add_prim("sphere", "CampFlame", m_fire, loc=(0, 0, 0.46), scale=(0.22, 0.22, 0.36)))
    parts.append(add_prim("cyl", "Pot", m_iron, loc=(0, 0, 1.05), radius=0.28, depth=0.34, vertices=14, bevel_w=0.02))
    for lx, ly, rz in [(-1.35, -0.45, 0.35), (1.35, -0.45, -0.35), (0.0, 1.15, 0.0)]:
        parts.append(add_prim("cyl", f"SeatLog_{lx}", m_log, loc=(lx, ly, 0.20), rot=(0, math.radians(90), rz), radius=0.18, depth=1.15, vertices=10, bevel_w=0.02))
    mesh = join_objs(parts, "FantasyCampfireOutpost")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_campfire_outpost.glb"), "CampfireOutpost_AO", ao_size=256)

    # 7. fantasy_harbor_sailboat.glb ([-2.2..2.2, -3.38..5.37, -0.62..7.82])
    clear_scene()
    m_hull = make_mat("Boat_WarmOak", (0.56, 0.36, 0.20), roughness=0.72)
    m_dark = make_mat("Boat_DarkTimber", (0.36, 0.22, 0.12), roughness=0.76)
    m_sail = make_mat("Boat_SailCanvas", (0.96, 0.92, 0.82), roughness=0.74)
    m_blue = make_mat("Boat_RoyalSapphire", (0.24, 0.46, 0.76), roughness=0.68)
    m_gold = make_mat("Boat_RoyalGold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_glow = make_mat("Boat_LanternGlow", (1.0, 0.82, 0.36), roughness=0.22, emission_srgb=(1.0, 0.78, 0.32), emission_strength=2.2)

    hull_rings = []
    for k in range(11):
        t = k / 10.0
        y = -3.30 + t * 7.80
        w = 1.85 * math.sin(max(0.06, t) * math.pi) ** 0.72
        z_bot = -0.55 + 0.50 * (abs(t - 0.5) * 2.0) ** 2.0
        z_top = 0.85 + 0.42 * max(0.0, (t - 0.7) * 3.0) + 0.25 * max(0.0, (0.25 - t) * 3.0)
        hull_rings.append([Vector((0, y, z_bot)), Vector((w, y, z_bot + 0.45)), Vector((w * 1.05, y, z_top)), Vector((0, y, z_top - 0.22)), Vector((-w * 1.05, y, z_top)), Vector((-w, y, z_bot + 0.45))])
    parts = [
        add_loft("BoatHull", m_hull, hull_rings),
        add_prim("cube", "BoatDeck", m_dark, loc=(0, 0.4, 0.65), scale=(2.85, 5.40, 0.14), bevel_w=0.03),
        add_prim("cyl", "MainMast", m_dark, loc=(0, 0.2, 4.10), radius=0.14, depth=6.90, vertices=12),
        add_prim("cyl", "Yardarm", m_dark, loc=(0, 0.2, 5.40), rot=(0, math.radians(90), 0), radius=0.09, depth=3.80, vertices=10),
        add_prim("sphere", "SternLantern", m_glow, loc=(0, 3.20, 2.85), scale=(0.20, 0.20, 0.26)),
        add_prim("sphere", "MastFinial", m_gold, loc=(0, 0.2, 7.68), scale=(0.14, 0.14, 0.18)),
    ]
    def sail_fn(u, v):
        x = -1.75 + u * 3.50
        z = 2.05 + v * 3.25
        y = 0.05 - 0.68 * math.sin(v * math.pi) * math.sin(u * math.pi)
        return (x, y, z)
    parts.append(add_grid("MainSail", m_sail, 10, 10, sail_fn, thickness=0.04))
    parts.append(add_prim("cube", "FlagPennant", m_blue, loc=(0, 0.65, 7.25), scale=(0.04, 0.95, 0.34)))
    mesh = join_objs(parts, "FantasyHarborSailboat")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_harbor_sailboat.glb"), "HarborSailboat_AO", ao_size=512)

    # 8. fantasy_market_stall.glb ([-1.82..1.84, -1.38..1.23, 0..3.03])
    clear_scene()
    m_oak = make_mat("Stall_WarmOak", (0.56, 0.36, 0.20), roughness=0.72)
    m_dark = make_mat("Stall_DarkBeam", (0.34, 0.21, 0.12), roughness=0.76)
    m_red = make_mat("Stall_CanopyCrimson", (0.82, 0.30, 0.24), roughness=0.74)
    m_cream = make_mat("Stall_CanopyCream", (0.96, 0.91, 0.80), roughness=0.74)
    m_glow = make_mat("Stall_WarmLantern", (1.0, 0.82, 0.38), roughness=0.22, emission_srgb=(1.0, 0.78, 0.34), emission_strength=2.0)
    parts = [
        add_prim("cube", "Counter", m_oak, loc=(0, -0.15, 0.52), scale=(3.40, 1.35, 1.04), bevel_w=0.04),
        add_prim("cyl", "PFL", m_dark, loc=(-1.55, -0.78, 1.25), radius=0.10, depth=2.50, vertices=10),
        add_prim("cyl", "PFR", m_dark, loc=(1.55, -0.78, 1.25), radius=0.10, depth=2.50, vertices=10),
        add_prim("cyl", "PBL", m_dark, loc=(-1.55, 0.95, 1.40), radius=0.10, depth=2.80, vertices=10),
        add_prim("cyl", "PBR", m_dark, loc=(1.55, 0.95, 1.40), radius=0.10, depth=2.80, vertices=10),
        add_prim("sphere", "StallLantern", m_glow, loc=(1.42, -0.92, 2.05), scale=(0.16, 0.16, 0.22)),
    ]
    for si in range(7):
        sx = -1.50 + si * 0.50
        parts.append(add_prim("cube", f"AwningStrip_{si}", m_red if si % 2 == 0 else m_cream, loc=(sx, 0.08, 2.68), rot=(math.radians(16), 0, 0), scale=(0.52, 2.25, 0.10), bevel_w=0.02))
    mesh = join_objs(parts, "FantasyMarketStall")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "fantasy_market_stall.glb"), "FantasyMarketStall_AO", ao_size=512)

    # 9. forge_anvil_altar.glb (r~2.42, h~2.13)
    clear_scene()
    m_stone = make_mat("Stone_Dark", (0.48, 0.46, 0.44), roughness=0.80)
    m_trim = make_mat("Stone_Trim", (0.68, 0.65, 0.58), roughness=0.74)
    m_iron = make_mat("Anvil_Iron", (0.28, 0.30, 0.34), roughness=0.44, metallic=0.52)
    m_molten = make_mat("Rune_Molten", (1.0, 0.58, 0.18), roughness=0.24, emission_srgb=(1.0, 0.52, 0.14), emission_strength=2.2)
    m_cryst = make_mat("Forge_Crystal", (1.0, 0.74, 0.26), roughness=0.20, emission_srgb=(1.0, 0.68, 0.20), emission_strength=2.0)
    parts = [
        add_prim("cyl", "ForgeDais", m_stone, loc=(0, 0, 0.22), radius=2.38, depth=0.44, vertices=16, bevel_w=0.05),
        add_prim("cyl", "HearthBowl", m_trim, loc=(0, 0, 0.58), radius=1.45, depth=0.38, vertices=16, bevel_w=0.04),
        add_prim("torus", "MoltenRing", m_molten, loc=(0, 0, 0.78), major_radius=1.18, minor_radius=0.06),
        add_prim("cyl", "AnvilStand", m_trim, loc=(0, 0, 0.96), radius=0.48, depth=0.60, vertices=12),
        add_prim("cube", "AnvilBody", m_iron, loc=(0, 0, 1.45), scale=(1.15, 0.58, 0.46), bevel_w=0.04),
        add_prim("cone", "AnvilHorn", m_iron, loc=(0.76, 0, 1.50), rot=(0, math.radians(90), 0), radius1=0.20, depth=0.58, vertices=12),
        add_prim("ico", "HammerCryst", m_cryst, loc=(-0.20, 0, 1.92), scale=(0.18, 0.18, 0.28), subdivisions=1),
    ]
    mesh = join_objs(parts, "ForgeAnvilAltar")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "forge_anvil_altar.glb"), "ForgeAnvilAltar_AO", ao_size=512)

    # 10. golden_relic_chest.glb ([-0.69..0.69, -0.51..0.51, 0..1.63])
    clear_scene()
    m_gold = make_mat("Relic_AncientGold", (0.88, 0.70, 0.28), roughness=0.32, metallic=0.56)
    m_marb = make_mat("Relic_IvoryMarble", (0.92, 0.89, 0.80), roughness=0.60)
    m_teal = make_mat("Relic_RoyalTeal", (0.24, 0.62, 0.64), roughness=0.52)
    m_gem = make_mat("Relic_EmeraldGlow", (0.32, 0.92, 0.64), roughness=0.18, emission_srgb=(0.28, 0.90, 0.60), emission_strength=2.2)
    parts = [
        add_prim("cube", "RelicBase", m_marb, loc=(0, 0, 0.36), scale=(1.34, 0.98, 0.72), bevel_w=0.05),
        add_prim("cyl", "RelicLid", m_teal, loc=(0, 0, 0.74), rot=(0, math.radians(90), 0), radius=0.45, depth=1.32, vertices=16, bevel_w=0.03),
        add_prim("cube", "BandL", m_gold, loc=(-0.44, 0, 0.56), scale=(0.12, 1.02, 1.12), bevel_w=0.02),
        add_prim("cube", "BandR", m_gold, loc=(0.44, 0, 0.56), scale=(0.12, 1.02, 1.12), bevel_w=0.02),
        add_prim("ico", "TopRelic", m_gem, loc=(0, 0, 1.38), scale=(0.20, 0.16, 0.28), subdivisions=1),
    ]
    mesh = join_objs(parts, "GoldenRelicVault")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "golden_relic_chest.glb"), "GoldenRelicVault_AO", ao_size=256)

    # 11. loot_orb.glb (~0.61 x 0.36 x 0.58)
    clear_scene()
    m_core = make_mat("Orb_Core", (0.36, 0.88, 0.96), roughness=0.18, emission_srgb=(0.34, 0.86, 0.96), emission_strength=2.0)
    m_gold = make_mat("Orb_Gold", (0.88, 0.70, 0.28), roughness=0.32, metallic=0.56)
    mesh = join_objs([
        add_prim("ico", "OrbGem", m_core, loc=(0, 0, 0.30), scale=(0.24, 0.17, 0.26), subdivisions=2),
        add_prim("torus", "OrbRing", m_gold, loc=(0, 0, 0.30), rot=(math.radians(24), math.radians(18), 0), major_radius=0.27, minor_radius=0.032),
    ], "LootOrb")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "loot_orb.glb"), "LootOrb_AO", ao_size=128)

    # 12. mana_crystal_barrel.glb (r~0.53, h~1.48)
    clear_scene()
    m_oak = make_mat("Barrel_DarkOak", (0.44, 0.28, 0.16), roughness=0.72)
    m_iron = make_mat("Barrel_ForgedIron", (0.30, 0.32, 0.36), roughness=0.45, metallic=0.48)
    m_cyan = make_mat("Barrel_ManaCyan", (0.32, 0.88, 0.96), roughness=0.18, emission_srgb=(0.30, 0.86, 0.96), emission_strength=2.2)
    b_rings = [[Vector((math.cos(a) * r, math.sin(a) * r, z)) for a in [s / 16.0 * math.tau for s in range(16)]] for r, z in [(0.42, 0.0), (0.52, 0.32), (0.53, 0.62), (0.50, 0.92), (0.42, 1.15)]]
    parts = [
        add_loft("BarrelWood", m_oak, b_rings),
        add_prim("torus", "HoopBot", m_iron, loc=(0, 0, 0.22), major_radius=0.50, minor_radius=0.035),
        add_prim("torus", "HoopTop", m_iron, loc=(0, 0, 0.95), major_radius=0.50, minor_radius=0.035),
        add_prim("ico", "ManaCryst", m_cyan, loc=(0, 0, 1.24), scale=(0.24, 0.24, 0.34), subdivisions=1),
    ]
    mesh = join_objs(parts, "ManaCrystalBarrel")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "mana_crystal_barrel.glb"), "ManaBarrel_AO", ao_size=256)

    # 13. mythic_dragon_chest.glb ([-0.90..0.90, -0.56..0.47, 0..1.20])
    clear_scene()
    m_obs = make_mat("Chest_Obsidian", (0.34, 0.34, 0.40), roughness=0.72)
    m_red = make_mat("Chest_CrimsonVelvet", (0.78, 0.28, 0.24), roughness=0.68)
    m_gold = make_mat("Chest_RoyalGold", (0.88, 0.70, 0.28), roughness=0.32, metallic=0.56)
    m_core = make_mat("Chest_AmberCore", (1.0, 0.76, 0.24), roughness=0.18, emission_srgb=(1.0, 0.72, 0.20), emission_strength=2.2)
    parts = [
        add_prim("cube", "DragonBase", m_obs, loc=(0, 0, 0.34), scale=(1.72, 0.96, 0.68), bevel_w=0.06),
        add_prim("cyl", "DragonLid", m_red, loc=(0, 0, 0.70), rot=(0, math.radians(90), 0), radius=0.45, depth=1.70, vertices=16, bevel_w=0.04),
        add_prim("cube", "GoldBandL", m_gold, loc=(-0.54, 0, 0.56), scale=(0.14, 1.02, 0.96), bevel_w=0.02),
        add_prim("cube", "GoldBandR", m_gold, loc=(0.54, 0, 0.56), scale=(0.14, 1.02, 0.96), bevel_w=0.02),
        add_prim("sphere", "DragonCore", m_core, loc=(0, -0.50, 0.68), scale=(0.16, 0.08, 0.20)),
    ]
    mesh = join_objs(parts, "ChestVaultLid")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "mythic_dragon_chest.glb"), "MythicDragonChest_AO", ao_size=256)

    # 14. mythic_statue_hero.glb (r~1.95, h~4.34 — Royal Chicken Sovereign Monument!)
    clear_scene()
    m_gran = make_mat("Statue_Granite", (0.58, 0.57, 0.54), roughness=0.80)
    m_marb = make_mat("Statue_Marble", (0.90, 0.88, 0.80), roughness=0.64)
    m_gold = make_mat("Statue_RoyalGold", (0.88, 0.70, 0.28), roughness=0.32, metallic=0.56)
    m_blue = make_mat("Statue_RoyalAzure", (0.28, 0.52, 0.80), roughness=0.62)
    m_glow = make_mat("Statue_CrystalGlow", (0.36, 0.90, 0.98), roughness=0.18, emission_srgb=(0.34, 0.88, 0.98), emission_strength=2.0)
    parts = [
        add_prim("cyl", "MonBase", m_gran, loc=(0, 0, 0.35), radius=1.92, depth=0.70, vertices=16, bevel_w=0.06),
        add_prim("cyl", "MonPedestal", m_marb, loc=(0, 0, 1.35), radius=1.15, depth=1.35, vertices=14, bevel_w=0.05),
        add_prim("torus", "MonRing", m_gold, loc=(0, 0, 2.02), major_radius=1.18, minor_radius=0.06),
        # Giant sculpted plump Ghibli Royal Chicken sovereign statue!
        add_prim("sphere", "ChickStatueBody", m_gold, loc=(0, 0, 2.95), scale=(0.76, 0.82, 0.96)),
        add_prim("sphere", "ChickWingL", m_gold, loc=(-0.78, 0.05, 2.92), scale=(0.20, 0.44, 0.38)),
        add_prim("sphere", "ChickWingR", m_gold, loc=(0.78, 0.05, 2.92), scale=(0.20, 0.44, 0.38)),
        add_prim("cone", "ChickBeak", m_gold, loc=(0, -0.84, 3.18), rot=(math.radians(-90), 0, 0), radius1=0.18, depth=0.36),
        add_prim("torus", "ChickCrown", m_blue, loc=(0, 0, 3.88), major_radius=0.32, minor_radius=0.06),
        add_prim("ico", "CrownGem", m_glow, loc=(0, 0, 4.18), scale=(0.14, 0.14, 0.22), subdivisions=1),
    ]
    mesh = join_objs(parts, "MythicStatueHero")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "mythic_statue_hero.glb"), "MythicStatue_AO", ao_size=512)

    # 15. poi_signpost_lantern.glb (~1.89 x 1.67 x 3.18)
    clear_scene()
    m_stone = make_mat("Sign_Stone", (0.62, 0.60, 0.56), roughness=0.80)
    m_oak = make_mat("Sign_OakWood", (0.44, 0.28, 0.15), roughness=0.72)
    m_plank = make_mat("Sign_PlankLight", (0.72, 0.52, 0.30), roughness=0.70)
    m_iron = make_mat("Sign_WroughtIron", (0.28, 0.30, 0.34), roughness=0.48, metallic=0.45)
    m_glow = make_mat("Sign_LanternGlow", (1.0, 0.82, 0.36), roughness=0.22, emission_srgb=(1.0, 0.78, 0.32), emission_strength=2.2)
    parts = [
        add_prim("cyl", "SignBase", m_stone, loc=(0, 0, 0.16), radius=0.42, depth=0.32, vertices=12, bevel_w=0.03),
        add_prim("cyl", "SignPost", m_oak, loc=(0, 0, 1.55), radius=0.12, depth=2.85, vertices=12),
        add_prim("cube", "SignBoard1", m_plank, loc=(0.12, 0, 2.02), rot=(0, 0, math.radians(-12)), scale=(1.35, 0.10, 0.34), bevel_w=0.02),
        add_prim("cube", "SignBoard2", m_plank, loc=(-0.10, 0, 2.48), rot=(0, 0, math.radians(16)), scale=(1.25, 0.10, 0.32), bevel_w=0.02),
        add_prim("cube", "LanternArm", m_iron, loc=(0.36, 0, 2.75), scale=(0.72, 0.08, 0.08)),
        add_prim("sphere", "LanternOrb", m_glow, loc=(0.66, 0, 2.24), scale=(0.18, 0.18, 0.24)),
        add_prim("cone", "LanternCap", m_iron, loc=(0.66, 0, 2.48), radius1=0.24, depth=0.18, vertices=10),
    ]
    mesh = join_objs(parts, "POISignpostLantern")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "poi_signpost_lantern.glb"), "POISignpost_AO", ao_size=256)

    # 16. portable_healing_campfire.glb (r~0.84, h~1.26)
    clear_scene()
    m_stone = make_mat("PortFire_Stone", (0.58, 0.56, 0.52), roughness=0.82)
    m_wood = make_mat("PortFire_MossWood", (0.44, 0.28, 0.15), roughness=0.76)
    m_copper = make_mat("PortFire_CopperKettle", (0.78, 0.48, 0.28), roughness=0.38, metallic=0.52)
    m_flame = make_mat("PortFire_AmberFlame", (1.0, 0.68, 0.22), roughness=0.26, emission_srgb=(1.0, 0.62, 0.18), emission_strength=2.2)
    m_heal = make_mat("PortFire_HealEmerald", (0.34, 0.92, 0.62), roughness=0.22, emission_srgb=(0.30, 0.90, 0.58), emission_strength=2.0)
    parts = [add_prim("sphere", f"RingStone_{i}", m_stone, loc=(math.cos(i * math.tau / 8) * 0.66, math.sin(i * math.tau / 8) * 0.64, 0.10), scale=(0.20, 0.18, 0.12)) for i in range(8)]
    parts.append(add_prim("cyl", "Log1", m_wood, loc=(0, 0, 0.14), rot=(math.radians(80), 0, math.radians(25)), radius=0.07, depth=0.80, vertices=8))
    parts.append(add_prim("cyl", "Log2", m_wood, loc=(0, 0, 0.14), rot=(math.radians(80), 0, math.radians(-40)), radius=0.07, depth=0.80, vertices=8))
    parts.append(add_prim("sphere", "Flame", m_flame, loc=(0, 0, 0.34), scale=(0.18, 0.18, 0.26)))
    parts.append(add_prim("sphere", "Kettle", m_copper, loc=(0, 0, 0.72), scale=(0.26, 0.26, 0.22)))
    parts.append(add_prim("sphere", "KettleStew", m_heal, loc=(0, 0, 0.92), scale=(0.18, 0.18, 0.06)))
    mesh = join_objs(parts, "PortableHealingCampfire")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "portable_healing_campfire.glb"), "PortableCampfire_AO", ao_size=256)

    # 17. stone_dragon_guardian.glb ([-1.33..1.33, -1.03..1.03, 0..3.25])
    clear_scene()
    m_stone = make_mat("DragStat_CarvedStone", (0.62, 0.60, 0.56), roughness=0.80)
    m_moss = make_mat("DragStat_AncientMoss", (0.32, 0.56, 0.28), roughness=0.80)
    m_gold = make_mat("DragStat_RoyalGold", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.50)
    m_eye = make_mat("DragStat_EmeraldEye", (0.32, 0.94, 0.64), roughness=0.18, emission_srgb=(0.28, 0.92, 0.60), emission_strength=2.4)
    parts = [
        add_prim("cube", "Pedestal", m_stone, loc=(0, 0, 0.42), scale=(2.10, 1.95, 0.84), bevel_w=0.08),
        add_prim("sphere", "DragonBody", m_stone, loc=(0, 0.10, 1.50), scale=(0.76, 0.78, 0.88)),
        add_prim("sphere", "DragonHead", m_stone, loc=(0, -0.45, 2.48), scale=(0.48, 0.62, 0.44)),
        add_prim("sphere", "EyeL", m_eye, loc=(-0.24, -0.82, 2.55), scale=(0.09, 0.08, 0.09)),
        add_prim("sphere", "EyeR", m_eye, loc=(0.24, -0.82, 2.55), scale=(0.09, 0.08, 0.09)),
        add_prim("cube", "WingL", m_stone, loc=(-0.82, 0.35, 2.05), rot=(0, math.radians(-22), math.radians(-18)), scale=(0.78, 0.16, 1.15), bevel_w=0.04),
        add_prim("cube", "WingR", m_stone, loc=(0.82, 0.35, 2.05), rot=(0, math.radians(22), math.radians(18)), scale=(0.78, 0.16, 1.15), bevel_w=0.04),
        add_prim("torus", "NeckRing", m_gold, loc=(0, -0.18, 2.05), major_radius=0.48, minor_radius=0.06),
        add_soft_puff("DragMoss", m_moss, (-0.52, 0.45, 0.92), scale=(0.44, 0.38, 0.18), seed=950),
    ]
    mesh = join_objs(parts, "StoneDragonGuardian")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "stone_dragon_guardian.glb"), "StoneDragon_AO", ao_size=512)

    # 18. wind_crystal_spire.glb (r~1.50, h~4.92)
    clear_scene()
    m_stone = make_mat("Spire_PaleStone", (0.88, 0.86, 0.78), roughness=0.72)
    m_wood = make_mat("Spire_DarkTimber", (0.44, 0.28, 0.16), roughness=0.74)
    m_gold = make_mat("Spire_BrassGold", (0.86, 0.68, 0.28), roughness=0.34, metallic=0.52)
    m_cryst = make_mat("Spire_WindCrystal", (0.32, 0.92, 0.68), roughness=0.18, emission_srgb=(0.28, 0.90, 0.64), emission_strength=2.2)
    parts = [
        add_prim("cyl", "SpireBase", m_stone, loc=(0, 0, 0.32), radius=1.48, depth=0.64, vertices=16, bevel_w=0.05),
        add_prim("cyl", "SpireCol", m_stone, loc=(0, 0, 1.35), radius=0.68, depth=1.60, vertices=14, bevel_w=0.04),
        add_prim("torus", "Ring1", m_gold, loc=(0, 0, 2.45), major_radius=0.88, minor_radius=0.06),
        add_prim("torus", "Ring2", m_gold, loc=(0, 0, 3.55), major_radius=0.66, minor_radius=0.05),
        add_prim("ico", "WindCore", m_cryst, loc=(0, 0, 3.05), scale=(0.45, 0.45, 0.85), subdivisions=1),
        add_prim("ico", "TopCrystal", m_cryst, loc=(0, 0, 4.42), scale=(0.28, 0.28, 0.52), subdivisions=1),
    ]
    for k in range(3):
        a = k * math.tau / 3.0
        parts.append(add_prim("cyl", f"Rib_{k}", m_wood, loc=(math.cos(a) * 0.88, math.sin(a) * 0.88, 2.25), radius=0.08, depth=2.80, vertices=8))
    mesh = join_objs(parts, "WindCrystalSpire")
    bake_and_export([mesh], os.path.join(CUSTOM_DIR, "wind_crystal_spire.glb"), "WindSpire_AO", ao_size=512)


# ---------------------------------------------------------------------------
# STUDIO PREVIEW LINEUP RENDER (saved ONLY in tempfile.gettempdir())
# ---------------------------------------------------------------------------
def render_world_showcase_preview(out_png):
    clear_scene()
    showcase = [
        ("village/House_1.glb", (-8.0, 4.0, 0.0), 1.0, 15.0),
        ("village/Inn.glb", (-2.2, 6.2, 0.0), 0.85, -15.0),
        ("village/Bell_Tower.glb", (-11.0, 6.5, 0.0), 0.9, 10.0),
        ("village/Stable.glb", (11.5, 6.0, 0.0), 0.85, -35.0),
        ("props/banner_blue.glb", (-5.2, 0.5, 0.0), 0.85, 0.0),
        ("props/banner_red.glb", (-3.8, 0.5, 0.0), 0.85, 0.0),
        ("nature/CommonTree_1.glb", (-13.0, 1.5, 0.0), 1.4, 0.0),
        ("nature/CommonTree_Autumn_1.glb", (13.0, 1.5, 0.0), 1.4, 25.0),
        ("nature/BushBerries_1.glb", (-6.8, 1.2, 0.0), 1.1, 0.0),
        ("custom/boss_arcane_golem.glb", (0.0, 0.0, 0.0), 1.0, 0.0),
        ("custom/fantasy_windmill_tower.glb", (6.5, 6.5, 0.0), 0.72, -25.0),
        ("custom/fountain_wishing_shrine.glb", (5.5, -1.5, 0.0), 0.75, 0.0),
        ("custom/cursed_golden_vault.glb", (-4.8, -2.6, 0.0), 0.75, 20.0),
        ("custom/starfall_meteor_core.glb", (3.2, -3.0, 0.0), 0.75, -10.0),
        ("village/Rock_1.glb", (-2.2, -3.4, 0.0), 4.0, 0.0),
        ("props/chest_gold.glb", (1.8, -3.4, 0.0), 0.75, -20.0),
    ]
    for rel, loc, sc, rot_deg in showcase:
        fp = os.path.join(PROJ_ROOT, "assets", "models", rel)
        bpy.ops.import_scene.gltf(filepath=fp)
        for o in bpy.context.selected_objects:
            if o.parent is None:
                o.location = loc
                o.scale = (sc, sc, sc)
                o.rotation_euler = (0, 0, math.radians(rot_deg))

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 820
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("GhibliWorldPreview")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.50, 0.72, 0.90, 1.0)
        bg.inputs["Strength"].default_value = 0.95

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=24.0, depth=0.3, location=(0, 2.0, -0.15))
    bpy.context.active_object.data.materials.append(make_mat("Meadow", (0.44, 0.64, 0.34), roughness=0.84))

    bpy.ops.object.light_add(type="SUN", location=(10.0, -14.0, 18.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(48), 0, math.radians(32))

    bpy.ops.object.light_add(type="AREA", location=(-10.0, -12.0, 10.0))
    fill = bpy.context.active_object
    fill.data.energy = 600.0
    fill.data.size = 8.0

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 34.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam)
    cam.location = Vector((0.0, -18.5, 6.2))
    cam.rotation_euler = (Vector((0.0, 1.5, 2.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_WORLD] Rendered preview: {out_png}")


def render_landmarks_showcase_preview(out_png):
    clear_scene()
    showcase = [
        ("custom/crystal_lighthouse_tower.glb", (-10.0, 8.0, 0.0), 0.55, 18.0),
        ("custom/fantasy_clock_belltower.glb", (-4.0, 9.0, 0.0), 0.52, -10.0),
        ("custom/fantasy_observatory_gazebo.glb", (3.0, 8.5, 0.0), 0.58, 12.0),
        ("custom/fantasy_waterwheel_mill.glb", (10.0, 7.5, 0.0), 0.65, -28.0),
        ("custom/fantasy_stone_arch.glb", (-7.5, 0.0, 0.0), 0.55, 15.0),
        ("custom/sakura_gazebo_arch.glb", (-1.5, 0.0, 0.0), 0.62, 0.0),
        ("custom/wind_boost_arch.glb", (4.8, 0.0, 0.0), 0.58, -12.0),
        ("custom/fantasy_stone_arch_bridge.glb", (-6.0, -5.5, 0.4), 0.55, 8.0),
        ("custom/fantasy_wooden_bridge.glb", (0.5, -5.5, 0.1), 0.58, 90.0),
        ("custom/fantasy_harbor_sailboat.glb", (7.5, -5.0, 0.2), 0.55, 35.0),
        ("custom/royal_bounty_board.glb", (10.5, -0.5, 0.0), 0.85, -25.0),
        ("custom/stone_dragon_guardian.glb", (-11.0, -4.5, 0.0), 0.85, 22.0),
    ]
    for rel, loc, sc, rot_deg in showcase:
        fp = os.path.join(PROJ_ROOT, "assets", "models", rel)
        bpy.ops.import_scene.gltf(filepath=fp)
        for o in bpy.context.selected_objects:
            if o.parent is None:
                o.location = loc
                o.scale = (sc, sc, sc)
                o.rotation_euler = (0, 0, math.radians(rot_deg))

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 820
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("GhibliLandmarksPreview")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.52, 0.74, 0.92, 1.0)
        bg.inputs["Strength"].default_value = 0.95

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=26.0, depth=0.3, location=(0, 2.0, -0.15))
    bpy.context.active_object.data.materials.append(make_mat("MeadowL", (0.44, 0.64, 0.34), roughness=0.84))

    bpy.ops.object.light_add(type="SUN", location=(10.0, -14.0, 18.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(48), 0, math.radians(32))

    bpy.ops.object.light_add(type="AREA", location=(-10.0, -12.0, 10.0))
    fill = bpy.context.active_object
    fill.data.energy = 600.0
    fill.data.size = 8.0

    cam_data = bpy.data.cameras.new("PreviewCamL")
    cam_data.lens = 32.0
    cam = bpy.data.objects.new("PreviewCamL", cam_data)
    link_obj(cam)
    cam.location = Vector((0.0, -20.5, 7.2))
    cam.rotation_euler = (Vector((0.0, 2.0, 2.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    bpy.ops.render.render(write_still=True)
    print(f"[GHIBLI_WORLD] Rendered landmark preview: {out_png}")


def main():
    args = sys.argv
    groups = set()
    for a in args:
        if a.startswith("--group="):
            groups.add(a.split("=", 1)[1].strip())
    run_all = (len(groups) == 0)

    if run_all or "nature" in groups:
        build_nature_group()
    if run_all or "props" in groups:
        build_props_group()
    if run_all or "village" in groups:
        build_village_group()
    if run_all or "boss" in groups:
        build_boss_and_events_group()
    if run_all or "animated" in groups:
        build_animated_landmarks()
    if run_all or "bridges" in groups:
        build_bridges_pier_arches()
    if run_all or "static" in groups:
        build_static_landmarks()

    if run_all or "preview" in groups:
        blend_tmp = os.path.join(TMP_DIR, "ghibli_world_showcase.blend")
        render_world_showcase_preview(os.path.join(TMP_DIR, "ghibli_world_preview.png"))
        render_landmarks_showcase_preview(os.path.join(TMP_DIR, "ghibli_landmarks_preview.png"))
        bpy.ops.wm.save_as_mainfile(filepath=blend_tmp)


if __name__ == "__main__":
    main()
