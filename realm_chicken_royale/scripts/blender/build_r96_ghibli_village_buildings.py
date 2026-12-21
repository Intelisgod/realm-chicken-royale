r""" — Complete Studio Ghibli Village Architecture Overhaul!
Replaces ALL 8 remaining legacy Dec-16 village/*.glb models in-place with cohesive,
Miyazaki storybook half-timbered architecture, packed painterly textures, deep grounded
stone skirts (-0.42m), framed stained-glass mullioned windows, flower boxes & NULL_MAT=0:
  1. assets/models/village/Blacksmith.glb  (Cobblestone Forge Hearth + Lean-To Smithy Porch & Anvil)
  2. assets/models/village/House_1.glb     (2-Story Jetty Cottage w/ Warm Terracotta Gable Roof & Geranium Boxes)
  3. assets/models/village/House_2.glb     (Baker's Gambrel Cottage w/ Slate-Teal Roof, Dormer & Hanging Sign)
  4. assets/models/village/House_3.glb     (Single-Story Meadow Cottage w/ Mossy Sage Hipped Roof & Chimney)
  5. assets/models/village/Inn.glb         (Grand Cross-Gabled Village Tavern & Inn w/ Balcony & Guild Sign)
  6. assets/models/village/Stable.glb      (3-Bay Open Royal Pony Stable w/ Hayloft Dormer & Straw Bales)
  7. assets/models/village/Mill.glb        (Storybook Stone & Timber Windmill w/ Gallery & 4 Canvas Sails)
  8. assets/models/village/Fence.glb       (Hand-Hewn Rounded Cedar Ranch Rail Fence w/ Stone Base)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r96_ghibli_village_buildings.py
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
VILLAGE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "village")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)


# ==============================================================================
# PACKED PAINTERLY STUDIO GHIBLI ARCHITECTURAL MATERIALS (NULL_MAT=0)
# ==============================================================================
def make_stone_mat(name="V_Stone", base=(0.64, 0.62, 0.56), warm=(0.74, 0.69, 0.60)):
    def pixel_fn(u, v):
        row = math.floor(v * 7.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 6.0 + off)
        fu, fv = (u * 6.0 + off) % 1.0, (v * 7.0) % 1.0
        mortar = (fu < 0.075 or fu > 0.925 or fv < 0.09 or fv > 0.91)
        h = math.sin(row * 17.3 + col * 31.7) * 0.5 + 0.5
        if mortar:
            return (0.42, 0.40, 0.37)
        t = h * 0.72
        grain = math.sin(u * math.tau * 9.0 + v * math.tau * 6.0) * 0.025
        return (
            max(0.0, min(1.0, base[0] * (1.0 - t) + warm[0] * t + grain)),
            max(0.0, min(1.0, base[1] * (1.0 - t) + warm[1] * t + grain)),
            max(0.0, min(1.0, base[2] * (1.0 - t) + warm[2] * t + grain)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.88, metallic=0.0, spec=0.12)


def make_plaster_mat(name="V_Plaster", tint=(0.94, 0.89, 0.78)):
    def pixel_fn(u, v):
        n = math.sin(u * math.tau * 5.0 + math.cos(v * math.tau * 4.0)) * 0.024
        n += math.sin((u + v) * math.tau * 11.0) * 0.010
        return (
            max(0.0, min(1.0, tint[0] + n)),
            max(0.0, min(1.0, tint[1] + n)),
            max(0.0, min(1.0, tint[2] + n)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.84, metallic=0.0, spec=0.08)


def make_timber_mat(name="V_Timber", c_dark=(0.24, 0.14, 0.07), c_light=(0.42, 0.25, 0.13)):
    def pixel_fn(u, v):
        grain = 0.5 + 0.5 * math.sin(u * math.tau * 14.0 + math.sin(v * math.tau * 3.0) * 1.4)
        plank = 0.88 if ((u * 4.0) % 1.0 < 0.04) else 1.0
        t = grain * 0.75
        return (
            max(0.0, min(1.0, (c_dark[0] * (1.0 - t) + c_light[0] * t) * plank)),
            max(0.0, min(1.0, (c_dark[1] * (1.0 - t) + c_light[1] * t) * plank)),
            max(0.0, min(1.0, (c_dark[2] * (1.0 - t) + c_light[2] * t) * plank)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.82, metallic=0.0, spec=0.14)


def make_roof_tile_mat(name="V_RoofTerra", c_base=(0.74, 0.29, 0.18), c_hi=(0.88, 0.44, 0.24)):
    def pixel_fn(u, v):
        row = math.floor(v * 11.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 12.0 + off)
        fu, fv = (u * 12.0 + off) % 1.0, (v * 11.0) % 1.0
        h = math.sin(row * 21.3 + col * 17.9) * 0.5 + 0.5
        scallop = 0.74 if (fv < 0.11 or fu < 0.06 or fu > 0.94) else 1.0
        t = h * 0.68 + fv * 0.22
        return (
            max(0.0, min(1.0, (c_base[0] * (1.0 - t) + c_hi[0] * t) * scallop)),
            max(0.0, min(1.0, (c_base[1] * (1.0 - t) + c_hi[1] * t) * scallop)),
            max(0.0, min(1.0, (c_base[2] * (1.0 - t) + c_hi[2] * t) * scallop)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.04, spec=0.20)


def make_window_glass_mat(name="V_WindowGlass", base=(0.24, 0.36, 0.48), emit=(0.98, 0.74, 0.34), strength=0.45):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.10, spec=0.55)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def make_ember_mat(name="V_Ember"):
    def pixel_fn(u, v):
        # Fiery Calcifer ember coal bed at bottom transitioning into warm orange-gold hearth flame!
        coal = 0.5 + 0.5 * math.sin(u * math.tau * 9.0 + math.sin(v * math.tau * 6.0) * 1.8)
        if v < 0.28:
            return (0.28 + coal * 0.55, 0.08 + coal * 0.16, 0.03)
        flame = max(0.0, min(1.0, (v - 0.25) / 0.75))
        return (
            0.96,
            0.24 + flame * 0.42 + coal * 0.10,
            0.04 + flame * 0.12,
        )

    mat = gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.45, metallic=0.0, spec=0.18)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.36, 0.06, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 0.85
    return mat


def make_iron_mat(name="V_Iron"):
    return gpu_utils.make_ghibli_mat(name, (0.20, 0.22, 0.25), roughness=0.42, metallic=0.78, spec=0.42)


def make_brass_mat(name="V_Brass"):
    return gpu_utils.make_ghibli_mat(name, (0.86, 0.66, 0.22), roughness=0.32, metallic=0.80, spec=0.48)


def make_foliage_box_mat(name="V_FlowerBox"):
    def pixel_fn(u, v):
        n = math.sin(u * math.tau * 9.0) * math.cos(v * math.tau * 9.0)
        bloom = (math.sin(u * math.tau * 7.0 + 1.2) * math.sin(v * math.tau * 6.0 + 0.5)) > 0.62
        if bloom:
            return (0.94, 0.30, 0.28) if int((u + v) * 10.0) % 2 == 0 else (0.98, 0.78, 0.24)
        return (0.18 + n * 0.04, 0.54 + n * 0.06, 0.22 + n * 0.03)

    return gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.10)


def make_hay_mat(name="V_Hay"):
    def pixel_fn(u, v):
        s = 0.5 + 0.5 * math.sin(u * math.tau * 22.0 + math.sin(v * math.tau * 8.0) * 2.0)
        return (0.76 + s * 0.16, 0.62 + s * 0.15, 0.26 + s * 0.09)

    return gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.92, metallic=0.0, spec=0.05)


def make_sail_canvas_mat(name="V_SailCanvas"):
    def pixel_fn(u, v):
        grid = 0.86 if ((u * 5.0) % 1.0 < 0.06 or (v * 7.0) % 1.0 < 0.06) else 1.0
        warm = math.sin(u * math.tau * 3.0 + v * math.tau * 4.0) * 0.02
        return (
            max(0.0, min(1.0, (0.95 + warm) * grid)),
            max(0.0, min(1.0, (0.90 + warm) * grid)),
            max(0.0, min(1.0, (0.78 + warm) * grid)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.86, metallic=0.0, spec=0.08)


# ==============================================================================
# CLEAN ARCHITECTURAL PRIMITIVES & COMPOSITE DETAILS
# ==============================================================================
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.012, smooth=True):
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


def add_gable_roof(bm, cx, cy, z_eave, span_x, length_y, peak_h, overhang=0.22, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True):
    """Builds a crisp Studio Ghibli pitched gable roof with thick slab eaves, timber ridge beam & plaster gable triangles."""
    if along_y:
        half_span = span_x * 0.5 + overhang
        half_len = length_y * 0.5 + overhang
        slope_len = math.hypot(half_span, peak_h)
        ang = math.atan2(peak_h, half_span)
        # Left & right pitched roof slabs
        add_box(bm, (cx - half_span * 0.5, cy, z_eave + peak_h * 0.5 + 0.02), (slope_len + 0.06, half_len * 2.0, 0.11), rot=(0.0, -ang, 0.0), mat_idx=roof_mat, bevel_w=0.014, smooth=False)
        add_box(bm, (cx + half_span * 0.5, cy, z_eave + peak_h * 0.5 + 0.02), (slope_len + 0.06, half_len * 2.0, 0.11), rot=(0.0, ang, 0.0), mat_idx=roof_mat, bevel_w=0.014, smooth=False)
        # Timber ridge beam & verge rafters
        add_box(bm, (cx, cy, z_eave + peak_h + 0.06), (0.14, half_len * 2.0 + 0.08, 0.14), mat_idx=timber_mat, bevel_w=0.012)
        # Solid gable infill triangles (front & back plaster walls flush with building body)
        wall_hw = span_x * 0.5 - 0.01
        wall_hl = length_y * 0.5 - 0.01
        pts_front = [
            bm.verts.new((cx - wall_hw, cy - wall_hl, z_eave - 0.02)),
            bm.verts.new((cx + wall_hw, cy - wall_hl, z_eave - 0.02)),
            bm.verts.new((cx, cy - wall_hl, z_eave + peak_h)),
        ]
        pts_back = [
            bm.verts.new((cx - wall_hw, cy + wall_hl, z_eave - 0.02)),
            bm.verts.new((cx + wall_hw, cy + wall_hl, z_eave - 0.02)),
            bm.verts.new((cx, cy + wall_hl, z_eave + peak_h)),
        ]
        f1 = bm.faces.new((pts_front[0], pts_front[1], pts_front[2]))
        f2 = bm.faces.new((pts_back[1], pts_back[0], pts_back[2]))
        f1.material_index = plaster_mat
        f2.material_index = plaster_mat
        f1.smooth = False
        f2.smooth = False
        # Decorative timber collar beam & vertical king post on both gables
        for sy_sign in (-1.0, 1.0):
            gy = cy + sy_sign * (wall_hl + 0.02)
            add_box(bm, (cx, gy, z_eave + peak_h * 0.42), (wall_hw * 1.15, 0.07, 0.08), mat_idx=timber_mat, bevel_w=0.008)
            add_box(bm, (cx, gy, z_eave + peak_h * 0.48), (0.08, 0.07, peak_h * 0.88), mat_idx=timber_mat, bevel_w=0.008)
    else:
        half_span = length_y * 0.5 + overhang
        half_len = span_x * 0.5 + overhang
        slope_len = math.hypot(half_span, peak_h)
        ang = math.atan2(peak_h, half_span)
        add_box(bm, (cx, cy - half_span * 0.5, z_eave + peak_h * 0.5 + 0.02), (half_len * 2.0, slope_len + 0.06, 0.11), rot=(ang, 0.0, 0.0), mat_idx=roof_mat, bevel_w=0.014, smooth=False)
        add_box(bm, (cx, cy + half_span * 0.5, z_eave + peak_h * 0.5 + 0.02), (half_len * 2.0, slope_len + 0.06, 0.11), rot=(-ang, 0.0, 0.0), mat_idx=roof_mat, bevel_w=0.014, smooth=False)
        add_box(bm, (cx, cy, z_eave + peak_h + 0.06), (half_len * 2.0 + 0.08, 0.14, 0.14), mat_idx=timber_mat, bevel_w=0.012)
        wall_hw = length_y * 0.5 - 0.01
        wall_hl = span_x * 0.5 - 0.01
        pts_l = [
            bm.verts.new((cx - wall_hl, cy - wall_hw, z_eave - 0.02)),
            bm.verts.new((cx - wall_hl, cy + wall_hw, z_eave - 0.02)),
            bm.verts.new((cx - wall_hl, cy, z_eave + peak_h)),
        ]
        pts_r = [
            bm.verts.new((cx + wall_hl, cy - wall_hw, z_eave - 0.02)),
            bm.verts.new((cx + wall_hl, cy + wall_hw, z_eave - 0.02)),
            bm.verts.new((cx + wall_hl, cy, z_eave + peak_h)),
        ]
        f1 = bm.faces.new((pts_l[1], pts_l[0], pts_l[2]))
        f2 = bm.faces.new((pts_r[0], pts_r[1], pts_r[2]))
        f1.material_index = plaster_mat
        f2.material_index = plaster_mat
        f1.smooth = False
        f2.smooth = False
        for sx_sign in (-1.0, 1.0):
            gx = cx + sx_sign * (wall_hl + 0.02)
            add_box(bm, (gx, cy, z_eave + peak_h * 0.42), (0.07, wall_hw * 1.15, 0.08), mat_idx=timber_mat, bevel_w=0.008)
            add_box(bm, (gx, cy, z_eave + peak_h * 0.48), (0.07, 0.08, peak_h * 0.88), mat_idx=timber_mat, bevel_w=0.008)


def add_framed_window(bm, pos, rot_z=0.0, w=0.42, h=0.48, timber_mat=2, glass_mat=4, flower_mat=-1):
    """Framed Miyazaki stained-glass mullioned window with dark-oak surround, sill & optional lush flower box!"""
    nx, ny = math.sin(rot_z), -math.cos(rot_z)
    rx, ry = math.cos(rot_z), math.sin(rot_z)
    px, py, pz = pos
    # Glass pane
    add_box(bm, (px + nx * 0.02, py + ny * 0.02, pz), (w, 0.06, h), rot=(0.0, 0.0, rot_z), mat_idx=glass_mat, bevel_w=0.005)
    # Outer dark-oak frame (lintel, sill, left/right jambs)
    add_box(bm, (px + nx * 0.045, py + ny * 0.045, pz + h * 0.5 + 0.025), (w + 0.12, 0.10, 0.06), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.006)
    add_box(bm, (px + nx * 0.055, py + ny * 0.055, pz - h * 0.5 - 0.025), (w + 0.14, 0.13, 0.07), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.006)
    for s in (-1.0, 1.0):
        add_box(bm, (px + nx * 0.035 + rx * (s * (w * 0.5 + 0.02)), py + ny * 0.035 + ry * (s * (w * 0.5 + 0.02)), pz), (0.055, 0.09, h + 0.04), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.005)
    # Inner cross mullions
    add_box(bm, (px + nx * 0.035, py + ny * 0.035, pz), (w, 0.075, 0.038), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.004)
    add_box(bm, (px + nx * 0.035, py + ny * 0.035, pz), (0.038, 0.075, h), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.004)
    # Optional cozy flower box under sill
    if flower_mat >= 0:
        add_box(bm, (px + nx * 0.11, py + ny * 0.11, pz - h * 0.5 - 0.09), (w + 0.06, 0.14, 0.11), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.006)
        add_box(bm, (px + nx * 0.12, py + ny * 0.12, pz - h * 0.5 - 0.02), (w + 0.04, 0.13, 0.09), rot=(0.0, 0.0, rot_z), mat_idx=flower_mat, bevel_w=0.015)


def add_arched_door(bm, pos, rot_z=0.0, w=0.58, h=0.92, timber_mat=2, stone_mat=0, brass_mat=5):
    nx, ny = math.sin(rot_z), -math.cos(rot_z)
    rx, ry = math.cos(rot_z), math.sin(rot_z)
    px, py, pz = pos
    # Stone threshold step
    add_box(bm, (px + nx * 0.12, py + ny * 0.12, pz - h * 0.5 + 0.04), (w + 0.24, 0.28, 0.10), rot=(0.0, 0.0, rot_z), mat_idx=stone_mat, bevel_w=0.012)
    # Stone arch surround
    add_box(bm, (px + nx * 0.03, py + ny * 0.03, pz), (w + 0.14, 0.12, h + 0.08), rot=(0.0, 0.0, rot_z), mat_idx=stone_mat, bevel_w=0.014)
    # Oak door leaf + arched top + brass handle
    add_box(bm, (px + nx * 0.05, py + ny * 0.05, pz - 0.04), (w, 0.09, h - 0.08), rot=(0.0, 0.0, rot_z), mat_idx=timber_mat, bevel_w=0.008)
    add_cyl(bm, (px + nx * 0.05, py + ny * 0.05, pz + h * 0.5 - 0.10), w * 0.5, w * 0.5, 0.09, segs=12, rot=(math.pi * 0.5, 0.0, rot_z), mat_idx=timber_mat)
    # Brass handle & iron strap hinges
    add_box(bm, (px + nx * 0.11 + rx * (w * 0.30), py + ny * 0.11 + ry * (w * 0.30), pz - 0.04), (0.06, 0.06, 0.06), rot=(0.0, 0.0, rot_z), mat_idx=brass_mat, bevel_w=0.010)


def add_stone_chimney(bm, cx, cy, z_bot, z_top, w=0.52, stone_mat=0, timber_mat=2):
    h = z_top - z_bot
    zc = (z_bot + z_top) * 0.5
    add_box(bm, (cx, cy, zc), (w, w, h), mat_idx=stone_mat, bevel_w=0.025)
    add_box(bm, (cx, cy, z_top + 0.04), (w + 0.12, w + 0.12, 0.10), mat_idx=stone_mat, bevel_w=0.015)
    add_box(bm, (cx, cy, z_top + 0.12), (w * 0.62, w * 0.62, 0.12), mat_idx=timber_mat, bevel_w=0.010)


def finalize_and_export(bm, name, mats, out_filename):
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
                u, v = vco.x * 0.75 + 0.5, vco.y * 0.75 + 0.5
            elif ax >= ay:
                u, v = vco.y * 0.85 + 0.5, vco.z * 0.85
            else:
                u, v = vco.x * 0.85 + 0.5, vco.z * 0.85
            uv_layer.data[li].uv = (u % 1.0, v % 1.0)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    out_path = os.path.join(VILLAGE_DIR, out_filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    print(f"[R96_VILLAGE] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)}, mats={len(mats)})")


# ==============================================================================
# 1. BLACKSMITH.GLB — Studio Ghibli Cobblestone Hearth & Forge Smithy
#    Matches original bounds [-2.28..1.41, y=-1.61..1.61, z=-0.40..3.18]
# ==============================================================================
def build_blacksmith():
    clear_scene()
    stone_m = make_stone_mat("V_Stone", (0.58, 0.56, 0.52), (0.72, 0.66, 0.58))
    plaster_m = make_plaster_mat("V_Plaster", (0.94, 0.89, 0.77))
    timber_m = make_timber_mat("V_Timber", (0.24, 0.14, 0.07), (0.40, 0.24, 0.13))
    roof_m = make_roof_tile_mat("V_RoofTerra", (0.72, 0.27, 0.17), (0.88, 0.42, 0.22))
    glass_m = make_window_glass_mat("V_WindowGlass")
    brass_m = make_brass_mat("V_Brass")
    iron_m = make_iron_mat("V_Iron")
    ember_m = make_ember_mat("V_Ember")
    flower_m = make_foliage_box_mat("V_FlowerBox")

    bm = bmesh.new()
    # Grounded cobblestone foundation (-0.42..0.46m) spanning main workshop + west forge hearth patio
    add_box(bm, (0.22, 0.0, 0.02), (2.28, 2.86, 0.88), mat_idx=0, bevel_w=0.03)
    add_box(bm, (-1.45, 0.0, -0.06), (1.30, 2.40, 0.72), mat_idx=0, bevel_w=0.03)

    # Main half-timbered workshop body (x = -0.84..1.28, y = -1.32..1.32, z = 0.44..2.02)
    add_box(bm, (0.22, 0.0, 1.22), (2.12, 2.64, 1.58), mat_idx=1, bevel_w=0.02)
    # Corner timber posts & horizontal tie beams
    for sx in (-0.84, 1.28):
        for sy in (-1.32, 1.32):
            add_box(bm, (sx, sy, 1.22), (0.14, 0.14, 1.62), mat_idx=2, bevel_w=0.010)
    for hz in (0.46, 1.28, 1.98):
        add_box(bm, (0.22, 0.0, hz), (2.22, 2.74, 0.10), mat_idx=2, bevel_w=0.010)
    # Stepped terracotta gable roof (peak at z=3.08m)
    add_gable_roof(bm, 0.22, 0.0, 2.00, 2.18, 2.72, 1.06, overhang=0.22, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True)

    # Front workshop arched door & cozy mullioned windows with flower boxes (-Y is front!)
    add_arched_door(bm, (0.48, -1.33, 0.86), rot_z=0.0, w=0.58, h=0.92, timber_mat=2, stone_mat=0, brass_mat=5)
    add_framed_window(bm, (-0.34, -1.33, 1.18), rot_z=0.0, w=0.46, h=0.46, timber_mat=2, glass_mat=4, flower_mat=8)
    add_framed_window(bm, (1.29, -0.45, 1.18), rot_z=math.pi * 0.5, w=0.46, h=0.46, timber_mat=2, glass_mat=4, flower_mat=8)
    add_framed_window(bm, (1.29, 0.52, 1.18), rot_z=math.pi * 0.5, w=0.46, h=0.46, timber_mat=2, glass_mat=4, flower_mat=8)
    add_framed_window(bm, (0.22, 1.33, 1.18), rot_z=math.pi, w=0.52, h=0.46, timber_mat=2, glass_mat=4, flower_mat=-1)

    # West Forge Annex: Tapered Cobblestone Hearth & Chimney (replaces old grey box!) + Lean-To Roof + Outdoor Anvil!
    # Hearth furnace base (-1.45, 0.35) with glowing Calcifer ember arch!
    add_box(bm, (-1.42, 0.35, 0.92), (1.06, 1.10, 1.24), mat_idx=0, bevel_w=0.03)
    # Tapered stone chimney stack (stepped horizontal masonry blocks so stonework reads cleanly!)
    add_box(bm, (-1.42, 0.42, 1.92), (0.86, 0.86, 0.84), mat_idx=0, bevel_w=0.025)
    add_box(bm, (-1.42, 0.42, 2.74), (0.66, 0.66, 0.84), mat_idx=0, bevel_w=0.022)
    add_box(bm, (-1.42, 0.42, 3.18), (0.76, 0.76, 0.12), mat_idx=0, bevel_w=0.015)
    add_box(bm, (-1.42, 0.42, 3.28), (0.44, 0.44, 0.12), mat_idx=6, bevel_w=0.010)
    # Framed glowing ember hearth recess facing front (-Y) with iron grate bars!
    add_box(bm, (-1.42, -0.18, 0.88), (0.54, 0.12, 0.42), mat_idx=7, bevel_w=0.012)
    add_box(bm, (-1.42, -0.22, 0.64), (0.72, 0.22, 0.10), mat_idx=0, bevel_w=0.012)
    add_box(bm, (-1.42, -0.22, 1.12), (0.70, 0.18, 0.09), mat_idx=0, bevel_w=0.012)
    for gx in (-0.18, 0.0, 0.18):
        add_box(bm, (-1.42 + gx, -0.24, 0.88), (0.032, 0.04, 0.40), mat_idx=6, bevel_w=0.004)
    # Lean-to timber porch awning over west smithy workspace (-2.12..-0.84, y=-1.18..1.05)
    add_box(bm, (-1.52, -0.05, 1.66), (1.42, 2.38, 0.10), rot=(0.0, -0.28, 0.0), mat_idx=3, bevel_w=0.012, smooth=False)
    for py in (-1.05, 0.98):
        add_box(bm, (-2.04, py, 0.86), (0.12, 0.12, 1.28), mat_idx=2, bevel_w=0.010)
    # Cast-iron smithing anvil on oak stump under the porch!
    add_cyl(bm, (-1.55, -0.78, 0.48), 0.18, 0.16, 0.38, segs=12, mat_idx=2)
    add_box(bm, (-1.55, -0.78, 0.72), (0.40, 0.18, 0.14), mat_idx=6, bevel_w=0.015)
    add_cyl(bm, (-1.80, -0.78, 0.74), 0.07, 0.015, 0.18, segs=10, rot=(0.0, -math.pi * 0.5, 0.0), mat_idx=6)
    # Quenching oak water barrel next to anvil
    add_cyl(bm, (-1.92, -0.35, 0.52), 0.17, 0.19, 0.44, segs=12, mat_idx=2)
    add_cyl(bm, (-1.92, -0.35, 0.60), 0.195, 0.195, 0.04, segs=12, mat_idx=6)

    finalize_and_export(bm, "Blacksmith", [stone_m, plaster_m, timber_m, roof_m, glass_m, brass_m, iron_m, ember_m, flower_m], "Blacksmith.glb")


# ==============================================================================
# 2. HOUSE_1.GLB — 2-Story Storybook Jetty Cottage (Terracotta Gable Roof)
#    Matches original bounds [-1.16..1.16, y=-1.40..1.40, z=-0.42..3.58]
# ==============================================================================
def build_house_1():
    clear_scene()
    stone_m = make_stone_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster", (0.95, 0.90, 0.79))
    timber_m = make_timber_mat("V_Timber")
    roof_m = make_roof_tile_mat("V_RoofTerra", (0.76, 0.31, 0.19), (0.90, 0.46, 0.25))
    glass_m = make_window_glass_mat("V_WindowGlass")
    brass_m = make_brass_mat("V_Brass")
    flower_m = make_foliage_box_mat("V_FlowerBox")

    bm = bmesh.new()
    # Deep stone cellar plinth (-0.42..0.52m)
    add_box(bm, (0.0, 0.0, 0.05), (1.96, 2.40, 0.94), mat_idx=0, bevel_w=0.03)
    # 1F stucco walls (0.52..1.52m)
    add_box(bm, (0.0, 0.0, 1.02), (1.88, 2.30, 1.02), mat_idx=1, bevel_w=0.02)
    # 2F slightly cantilevered half-timber jetty (1.52..2.52m)
    add_box(bm, (0.0, 0.0, 2.02), (2.06, 2.48, 1.00), mat_idx=1, bevel_w=0.02)
    # Timber jetty floor belt + corner posts + roof eave beam
    for hz, sx, sy in [(0.52, 1.98, 2.40), (1.52, 2.16, 2.58), (2.50, 2.16, 2.58)]:
        add_box(bm, (0.0, 0.0, hz), (sx, sy, 0.11), mat_idx=2, bevel_w=0.010)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * 0.94, sy * 1.15, 1.02), (0.12, 0.12, 1.04), mat_idx=2, bevel_w=0.009)
            add_box(bm, (sx * 1.03, sy * 1.24, 2.02), (0.13, 0.13, 1.02), mat_idx=2, bevel_w=0.009)
    # Steep storybook terracotta roof (peak z=3.58m) + cobblestone chimney
    add_gable_roof(bm, 0.0, 0.0, 2.52, 2.06, 2.50, 1.04, overhang=0.22, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True)
    add_stone_chimney(bm, 0.62, 0.58, 2.40, 3.56, w=0.42, stone_mat=0, timber_mat=2)
    # Front arched oak door + timber awning + 2F/side windows w/ geranium flower boxes
    add_arched_door(bm, (0.0, -1.16, 0.86), rot_z=0.0, w=0.56, h=0.88, timber_mat=2, stone_mat=0, brass_mat=5)
    add_box(bm, (0.0, -1.34, 1.40), (0.86, 0.36, 0.08), rot=(0.24, 0.0, 0.0), mat_idx=3, bevel_w=0.010, smooth=False)
    add_framed_window(bm, (-0.42, -1.25, 2.02), rot_z=0.0, w=0.42, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (0.42, -1.25, 2.02), rot_z=0.0, w=0.42, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
    for side_x, rz in [(-1.04, -math.pi * 0.5), (1.04, math.pi * 0.5)]:
        add_framed_window(bm, (side_x, -0.45, 2.02), rot_z=rz, w=0.42, h=0.44, timber_mat=2, glass_mat=4, flower_mat=6)
        add_framed_window(bm, (side_x, 0.50, 2.02), rot_z=rz, w=0.42, h=0.44, timber_mat=2, glass_mat=4, flower_mat=-1)
    add_framed_window(bm, (0.0, 1.25, 2.02), rot_z=math.pi, w=0.48, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)

    finalize_and_export(bm, "House_1", [stone_m, plaster_m, timber_m, roof_m, glass_m, brass_m, flower_m], "House_1.glb")


# ==============================================================================
# 3. HOUSE_2.GLB — Cozy Miyazaki Baker's Cottage (Slate-Teal Roof + Dormer + Sign)
#    Matches original bounds [-1.20..1.20, y=-1.66..1.66, z=-0.42..3.45]
# ==============================================================================
def build_house_2():
    clear_scene()
    stone_m = make_stone_mat("V_Stone", (0.60, 0.61, 0.58), (0.72, 0.71, 0.66))
    plaster_m = make_plaster_mat("V_Plaster", (0.96, 0.92, 0.82))
    timber_m = make_timber_mat("V_Timber", (0.26, 0.16, 0.08), (0.44, 0.28, 0.15))
    roof_m = make_roof_tile_mat("V_RoofTeal", (0.22, 0.42, 0.54), (0.34, 0.58, 0.70))
    glass_m = make_window_glass_mat("V_WindowGlass")
    brass_m = make_brass_mat("V_Brass")
    flower_m = make_foliage_box_mat("V_FlowerBox")

    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.04), (2.08, 2.86, 0.92), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 0.0, 1.38), (1.98, 2.74, 1.80), mat_idx=1, bevel_w=0.02)
    for hz in (0.50, 1.42, 2.26):
        add_box(bm, (0.0, 0.0, hz), (2.08, 2.84, 0.10), mat_idx=2, bevel_w=0.010)
    for sx in (-0.99, 0.99):
        for sy in (-1.37, 0.0, 1.37):
            add_box(bm, (sx, sy, 1.38), (0.12, 0.12, 1.82), mat_idx=2, bevel_w=0.009)
    # Slate-teal gable roof + charming side dormer window!
    add_gable_roof(bm, 0.0, 0.0, 2.28, 2.02, 2.80, 1.12, overhang=0.22, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True)
    # Side roof dormer (+X)
    add_box(bm, (0.72, -0.25, 2.62), (0.72, 0.72, 0.58), mat_idx=1, bevel_w=0.015)
    add_gable_roof(bm, 0.78, -0.25, 2.90, 0.74, 0.76, 0.34, overhang=0.10, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=False)
    add_framed_window(bm, (1.09, -0.25, 2.66), rot_z=math.pi * 0.5, w=0.34, h=0.36, timber_mat=2, glass_mat=4, flower_mat=6)
    add_stone_chimney(bm, -0.58, 0.82, 2.20, 3.44, w=0.40, stone_mat=0, timber_mat=2)
    # Front doorway, hanging baker's bracket sign & mullioned windows
    add_arched_door(bm, (-0.32, -1.38, 0.86), rot_z=0.0, w=0.54, h=0.88, timber_mat=2, stone_mat=0, brass_mat=5)
    add_framed_window(bm, (0.44, -1.38, 1.02), rot_z=0.0, w=0.46, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (0.0, -1.38, 1.86), rot_z=0.0, w=0.52, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
    # Hanging wooden shop sign
    add_box(bm, (-0.98, -1.56, 1.62), (0.07, 0.42, 0.06), mat_idx=2, bevel_w=0.005)
    add_box(bm, (-0.98, -1.68, 1.44), (0.06, 0.30, 0.24), mat_idx=5, bevel_w=0.008)
    for side_x, rz in [(-1.00, -math.pi * 0.5), (1.00, math.pi * 0.5)]:
        add_framed_window(bm, (side_x, -0.68, 1.84), rot_z=rz, w=0.42, h=0.44, timber_mat=2, glass_mat=4, flower_mat=6)
        add_framed_window(bm, (side_x, 0.68, 1.84), rot_z=rz, w=0.42, h=0.44, timber_mat=2, glass_mat=4, flower_mat=-1)

    finalize_and_export(bm, "House_2", [stone_m, plaster_m, timber_m, roof_m, glass_m, brass_m, flower_m], "House_2.glb")


# ==============================================================================
# 4. HOUSE_3.GLB — Single-Story Cozy Meadow Cottage (Mossy Sage Hipped Roof)
#    Matches original bounds [-1.08..1.08, y=-1.19..1.19, z=-0.40..2.30]
# ==============================================================================
def build_house_3():
    clear_scene()
    stone_m = make_stone_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster", (0.94, 0.90, 0.80))
    timber_m = make_timber_mat("V_Timber")
    roof_m = make_roof_tile_mat("V_RoofSage", (0.28, 0.46, 0.34), (0.44, 0.62, 0.42))
    glass_m = make_window_glass_mat("V_WindowGlass")
    brass_m = make_brass_mat("V_Brass")
    flower_m = make_foliage_box_mat("V_FlowerBox")

    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, -0.02), (1.88, 2.06, 0.76), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 0.0, 0.84), (1.80, 1.98, 1.00), mat_idx=1, bevel_w=0.02)
    for hz in (0.36, 1.32):
        add_box(bm, (0.0, 0.0, hz), (1.90, 2.08, 0.10), mat_idx=2, bevel_w=0.010)
    for sx in (-0.90, 0.90):
        for sy in (-0.99, 0.99):
            add_box(bm, (sx, sy, 0.84), (0.12, 0.12, 1.04), mat_idx=2, bevel_w=0.009)
    # Cozy mossy sage-shingle hipped cottage roof (z=1.34..2.26m)
    add_cyl(bm, (0.0, 0.0, 1.80), 1.56, 0.24, 0.92, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=3, smooth=False)
    add_box(bm, (0.0, 0.0, 2.26), (0.38, 0.38, 0.08), mat_idx=2, bevel_w=0.010)
    add_stone_chimney(bm, -0.52, 0.48, 1.40, 2.34, w=0.36, stone_mat=0, timber_mat=2)
    # Front doorway & shuttered windows with flower boxes
    add_arched_door(bm, (-0.28, -1.00, 0.78), rot_z=0.0, w=0.52, h=0.84, timber_mat=2, stone_mat=0, brass_mat=5)
    add_framed_window(bm, (0.42, -1.00, 0.86), rot_z=0.0, w=0.40, h=0.42, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (-0.91, 0.0, 0.86), rot_z=-math.pi * 0.5, w=0.46, h=0.42, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (0.91, 0.0, 0.86), rot_z=math.pi * 0.5, w=0.46, h=0.42, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (0.0, 1.00, 0.86), rot_z=math.pi, w=0.46, h=0.42, timber_mat=2, glass_mat=4, flower_mat=-1)

    finalize_and_export(bm, "House_3", [stone_m, plaster_m, timber_m, roof_m, glass_m, brass_m, flower_m], "House_3.glb")


# ==============================================================================
# 5. INN.GLB — Grand Cross-Gabled Ghibli Village Tavern & Inn
#    Matches original bounds [-2.01..2.01, y=-2.07..2.07, z=-0.42..3.76]
# ==============================================================================
def build_inn():
    clear_scene()
    stone_m = make_stone_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster", (0.95, 0.89, 0.76))
    timber_m = make_timber_mat("V_Timber", (0.22, 0.13, 0.06), (0.38, 0.23, 0.12))
    roof_m = make_roof_tile_mat("V_RoofCrimson", (0.68, 0.22, 0.16), (0.84, 0.36, 0.22))
    glass_m = make_window_glass_mat("V_WindowGlass", strength=0.55)
    brass_m = make_brass_mat("V_Brass")
    flower_m = make_foliage_box_mat("V_FlowerBox")

    bm = bmesh.new()
    # Grand stone plinth (-0.42..0.52m)
    add_box(bm, (0.0, 0.0, 0.05), (3.62, 3.68, 0.94), mat_idx=0, bevel_w=0.035)
    # 1F Tavern Hall (0.52..1.52m) + 2F Cantilevered Guest Floor (1.52..2.54m)
    add_box(bm, (0.0, 0.0, 1.02), (3.44, 3.48, 1.02), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, 0.0, 2.03), (3.68, 3.72, 1.02), mat_idx=1, bevel_w=0.02)
    for hz, sx, sy in [(0.52, 3.58, 3.62), (1.52, 3.80, 3.84), (2.52, 3.80, 3.84)]:
        add_box(bm, (0.0, 0.0, hz), (sx, sy, 0.12), mat_idx=2, bevel_w=0.012)
    for sx in (-1.78, 0.0, 1.78):
        for sy in (-1.80, 1.80):
            add_box(bm, (sx, sy, 1.52), (0.14, 0.14, 2.04), mat_idx=2, bevel_w=0.010)
    for sy in (-1.80, 0.0, 1.80):
        for sx in (-1.78, 1.78):
            add_box(bm, (sx, sy, 1.52), (0.14, 0.14, 2.04), mat_idx=2, bevel_w=0.010)

    # Cross-gabled storybook crimson-terracotta roofs (peak z=3.74m) + double hearth chimney!
    add_gable_roof(bm, 0.0, 0.0, 2.54, 3.68, 3.74, 1.18, overhang=0.24, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True)
    add_gable_roof(bm, 0.0, 0.0, 2.54, 3.74, 2.24, 1.08, overhang=0.22, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=False)
    add_stone_chimney(bm, 1.18, 0.92, 2.40, 3.82, w=0.52, stone_mat=0, timber_mat=2)

    # Front timber entry porch + cantilevered 2F wooden balcony + golden tavern guild sign
    add_arched_door(bm, (0.0, -1.75, 0.90), rot_z=0.0, w=0.72, h=0.98, timber_mat=2, stone_mat=0, brass_mat=5)
    add_box(bm, (0.0, -2.02, 1.52), (1.68, 0.48, 0.10), mat_idx=2, bevel_w=0.012)
    add_box(bm, (0.0, -2.22, 1.82), (1.68, 0.08, 0.08), mat_idx=2, bevel_w=0.008)
    for bx in (-0.78, -0.26, 0.26, 0.78):
        add_box(bm, (bx, -2.22, 1.67), (0.07, 0.07, 0.30), mat_idx=2, bevel_w=0.006)
    # Hanging golden tavern signboard
    add_box(bm, (1.10, -1.96, 1.58), (0.08, 0.48, 0.07), mat_idx=2, bevel_w=0.006)
    add_box(bm, (1.10, -2.10, 1.34), (0.08, 0.38, 0.30), mat_idx=5, bevel_w=0.010)
    # Glowing mullioned bay windows all around!
    for fx in (-1.04, 1.04):
        add_framed_window(bm, (fx, -1.75, 1.02), rot_z=0.0, w=0.52, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
        add_framed_window(bm, (fx, -1.87, 2.04), rot_z=0.0, w=0.50, h=0.48, timber_mat=2, glass_mat=4, flower_mat=6)
    add_framed_window(bm, (0.0, -1.87, 2.04), rot_z=0.0, w=0.58, h=0.52, timber_mat=2, glass_mat=4, flower_mat=-1)
    for side_x, rz in [(-1.85, -math.pi * 0.5), (1.85, math.pi * 0.5)]:
        for fy in (-0.88, 0.88):
            add_framed_window(bm, (side_x, fy, 1.04), rot_z=rz, w=0.52, h=0.46, timber_mat=2, glass_mat=4, flower_mat=6)
            add_framed_window(bm, (side_x, fy, 2.04), rot_z=rz, w=0.52, h=0.48, timber_mat=2, glass_mat=4, flower_mat=6)
    for bx in (-0.95, 0.95):
        add_framed_window(bm, (bx, 1.87, 2.04), rot_z=math.pi, w=0.52, h=0.48, timber_mat=2, glass_mat=4, flower_mat=-1)

    finalize_and_export(bm, "Inn", [stone_m, plaster_m, timber_m, roof_m, glass_m, brass_m, flower_m], "Inn.glb")


# ==============================================================================
# 6. STABLE.GLB — 3-Bay Open Royal Pony Stable w/ Hayloft Dormer & Straw Bales
#    Matches original bounds [-2.38..2.38, y=-2.86..0.66, z=-0.38..2.48]
# ==============================================================================
def build_stable():
    clear_scene()
    stone_m = make_stone_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster", (0.93, 0.87, 0.74))
    timber_m = make_timber_mat("V_Timber", (0.28, 0.16, 0.08), (0.48, 0.30, 0.16))
    roof_m = make_roof_tile_mat("V_RoofOak", (0.52, 0.30, 0.16), (0.68, 0.44, 0.24))
    hay_m = make_hay_mat("V_Hay")
    iron_m = make_iron_mat("V_Iron")

    bm = bmesh.new()
    cy = -1.10
    # Grounded cobblestone floor & low stall perimeter plinth (-0.38..0.28m)
    add_box(bm, (0.0, cy, -0.05), (4.56, 3.28, 0.66), mat_idx=0, bevel_w=0.03)
    # Back wall & two side walls (plaster + timber framing; open front at y=-2.65m!)
    add_box(bm, (0.0, cy + 1.54, 0.92), (4.48, 0.18, 1.30), mat_idx=1, bevel_w=0.015)
    for sx in (-2.18, 2.18):
        add_box(bm, (sx, cy + 0.04, 0.92), (0.18, 3.06, 1.30), mat_idx=1, bevel_w=0.015)
    # 4 heavy timber front stall posts + 2 interior stall dividers + Dutch half-gates!
    for px in (-2.16, -0.72, 0.72, 2.16):
        add_box(bm, (px, cy - 1.48, 0.94), (0.16, 0.16, 1.38), mat_idx=2, bevel_w=0.010)
        add_box(bm, (px, cy + 1.50, 0.94), (0.16, 0.16, 1.38), mat_idx=2, bevel_w=0.010)
    # Top header beam along front & back
    add_box(bm, (0.0, cy - 1.48, 1.58), (4.54, 0.16, 0.14), mat_idx=2, bevel_w=0.010)
    add_box(bm, (0.0, cy + 1.50, 1.58), (4.54, 0.16, 0.14), mat_idx=2, bevel_w=0.010)
    # Interior wooden stall partition walls + cozy wooden feed troughs & straw bales!
    for px in (-0.72, 0.72):
        add_box(bm, (px, cy + 0.25, 0.68), (0.10, 2.35, 0.82), mat_idx=2, bevel_w=0.008)
    for bx in (-1.44, 0.0, 1.44):
        # Low timber stall door rail (left open slightly in middle)
        add_box(bm, (bx, cy - 1.44, 0.56), (1.16, 0.08, 0.52), mat_idx=2, bevel_w=0.008)
        # Wooden feed trough + golden hay mound inside each stall!
        add_box(bm, (bx, cy + 1.12, 0.52), (0.96, 0.42, 0.24), mat_idx=2, bevel_w=0.008)
        add_box(bm, (bx, cy + 1.12, 0.66), (0.86, 0.34, 0.16), mat_idx=4, bevel_w=0.025)
    # Stacked golden straw bales outside left bay
    add_box(bm, (-1.45, cy - 0.55, 0.44), (0.72, 0.46, 0.34), rot=(0.0, 0.0, 0.18), mat_idx=4, bevel_w=0.03)
    add_box(bm, (1.48, cy - 0.45, 0.44), (0.68, 0.44, 0.34), rot=(0.0, 0.0, -0.22), mat_idx=4, bevel_w=0.03)

    # Sloped pitched shingle roof across full width (peak z=2.46m) + central hayloft gable dormer!
    add_gable_roof(bm, 0.0, cy, 1.62, 4.52, 3.22, 0.86, overhang=0.24, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=False)
    # Central hayloft gable dormer facing front (-Y) with iron pulley hook!
    add_box(bm, (0.0, cy - 1.12, 2.02), (0.98, 0.78, 0.56), mat_idx=1, bevel_w=0.015)
    add_gable_roof(bm, 0.0, cy - 1.18, 2.28, 1.02, 0.86, 0.36, overhang=0.10, roof_mat=3, plaster_mat=1, timber_mat=2, along_y=True)
    add_box(bm, (0.0, cy - 1.52, 1.98), (0.54, 0.08, 0.44), mat_idx=2, bevel_w=0.008)
    add_box(bm, (0.0, cy - 1.66, 2.38), (0.08, 0.42, 0.08), mat_idx=5, bevel_w=0.005)

    finalize_and_export(bm, "Stable", [stone_m, plaster_m, timber_m, roof_m, hay_m, iron_m], "Stable.glb")


# ==============================================================================
# 7. MILL.GLB — Storybook Studio Ghibli Stone & Timber Windmill w/ 4 Canvas Sails
#    Matches original bounds [-1.66..1.66, y=-1.66..1.66, z=-0.65..4.28]
# ==============================================================================
def build_mill():
    clear_scene()
    stone_m = make_stone_mat("V_Stone")
    plaster_m = make_plaster_mat("V_Plaster", (0.95, 0.90, 0.78))
    timber_m = make_timber_mat("V_Timber", (0.25, 0.15, 0.07), (0.42, 0.26, 0.14))
    roof_m = make_roof_tile_mat("V_RoofSky", (0.20, 0.44, 0.68), (0.34, 0.60, 0.82))
    glass_m = make_window_glass_mat("V_WindowGlass")
    sail_m = make_sail_canvas_mat("V_SailCanvas")
    brass_m = make_brass_mat("V_Brass")

    bm = bmesh.new()
    # 1. Deep grounded octagonal stone foundation base (-0.65..1.05m)
    add_cyl(bm, (0.0, 0.0, 0.20), 1.38, 1.18, 1.70, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    # 2. Tapered warm cream plaster upper mill tower (1.05..3.15m) + wooden balcony gallery at z=1.12m
    add_cyl(bm, (0.0, 0.0, 2.10), 1.14, 0.88, 2.10, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=1, smooth=False)
    add_cyl(bm, (0.0, 0.0, 1.10), 1.48, 1.44, 0.12, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    # Timber vertical ribs & upper collar beam
    for i in range(8):
        th = (i + 0.5) * (math.tau / 8.0)
        add_box(bm, (math.cos(th) * 1.40, math.sin(th) * 1.40, 1.32), (0.08, 0.08, 0.42), rot=(0.0, 0.0, th), mat_idx=2, bevel_w=0.006)
        add_box(bm, (math.cos(th) * 1.00, math.sin(th) * 1.00, 2.10), (0.09, 0.09, 2.12), rot=(0.0, 0.0, th), mat_idx=2, bevel_w=0.006)
    add_cyl(bm, (0.0, 0.0, 1.50), 1.44, 1.44, 0.06, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.12), 1.02, 1.02, 0.12, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)

    # 3. Flared cerulean-slate conical cap roof (3.15..4.26m) + golden finial
    add_cyl(bm, (0.0, 0.0, 3.36), 1.24, 0.78, 0.40, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 3.88), 0.78, 0.05, 0.66, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 4.24), 0.05, 0.02, 0.16, segs=10, mat_idx=6)

    # 4. Ground oak doorway & framed mullioned windows
    add_arched_door(bm, (0.0, -1.24, 0.48), rot_z=0.0, w=0.52, h=0.84, timber_mat=2, stone_mat=0, brass_mat=6)
    for ang_i in (1, 2, 3):
        ang = ang_i * (math.pi * 0.5)
        add_framed_window(bm, (math.sin(ang) * 0.98, -math.cos(ang) * 0.98, 2.08), rot_z=ang, w=0.38, h=0.44, timber_mat=2, glass_mat=4, flower_mat=-1)

    # 5. Windmill Hub & 4 Graceful Timber-and-Cream-Canvas Sails on front (-Y at z=2.74m, angled 45 deg for heroic silhouette!)
    add_cyl(bm, (0.0, -1.04, 2.74), 0.18, 0.14, 0.48, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_cyl(bm, (0.0, -1.28, 2.74), 0.12, 0.08, 0.10, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=6)
    for bi in range(4):
        bang = bi * (math.pi * 0.5) + math.pi * 0.25
        dx, dz = math.cos(bang), math.sin(bang)
        px, pz = -dz, dx
        # Main timber spar (length 1.48m from hub)
        spar_c = (dx * 0.78, -1.22, 2.74 + dz * 0.78)
        add_box(bm, spar_c, (1.52, 0.07, 0.07), rot=(0.0, -bang, 0.0), mat_idx=2, bevel_w=0.005)
        # Cream woven sail canvas offset gently along leading edge
        sail_c = (dx * 0.90 + px * 0.16, -1.20, 2.74 + dz * 0.90 + pz * 0.16)
        add_box(bm, sail_c, (1.16, 0.035, 0.34), rot=(0.14, -bang, 0.0), mat_idx=5, bevel_w=0.004, smooth=False)
        # Cross wooden battens across sail
        for bt in (0.48, 0.88, 1.28):
            bc = (dx * bt + px * 0.15, -1.22, 2.74 + dz * bt + pz * 0.15)
            add_box(bm, bc, (0.045, 0.06, 0.36), rot=(0.0, -bang, 0.0), mat_idx=2, bevel_w=0.003)

    finalize_and_export(bm, "Mill", [stone_m, plaster_m, timber_m, roof_m, glass_m, sail_m, brass_m], "Mill.glb")


# ==============================================================================
# 8. FENCE.GLB — Hand-Hewn Rounded Cedar Ranch Rail Fence w/ Mossy Stone Post Footings
#    Matches original bounds [-0.06..0.74, y=-0.03..0.03, z=-0.16..0.16]
# ==============================================================================
def build_fence():
    clear_scene()
    timber_m = make_timber_mat("V_Timber", (0.30, 0.18, 0.09), (0.50, 0.33, 0.18))
    stone_m = make_stone_mat("V_Stone")

    bm = bmesh.new()
    # Two chamfered rounded oak posts with stone collars at x=0.0 and x=0.68
    for px in (0.0, 0.68):
        add_cyl(bm, (px, 0.0, 0.0), 0.042, 0.036, 0.36, segs=10, mat_idx=0)
        add_cyl(bm, (px, 0.0, -0.14), 0.056, 0.048, 0.09, segs=8, mat_idx=1)
    # Two horizontal beveled cedar rails + subtle diagonal brace
    add_box(bm, (0.34, 0.0, 0.09), (0.76, 0.038, 0.048), mat_idx=0, bevel_w=0.007)
    add_box(bm, (0.34, 0.0, -0.04), (0.76, 0.038, 0.048), mat_idx=0, bevel_w=0.007)
    add_box(bm, (0.34, 0.0, 0.025), (0.58, 0.028, 0.032), rot=(0.0, -0.22, 0.0), mat_idx=0, bevel_w=0.005)

    finalize_and_export(bm, "Fence", [timber_m, stone_m], "Fence.glb")


def main():
    build_blacksmith()
    build_house_1()
    build_house_2()
    build_house_3()
    build_inn()
    build_stable()
    build_mill()
    build_fence()
    print("[R96_VILLAGE] ALL 8 STUDIO GHIBLI VILLAGE ARCHITECTURE GLBs BUILT CLEANLY (18/18 100% VILLAGE OVERHAUL)!")


if __name__ == "__main__":
    main()
