# R143 NOTE: after exporting, run: python r143_cape_ao_unbake.py <the exported GLB>  (lifts the cape shadow baked into the back AO)
"""
Cute Chibi-Doll Royal Heroine Builder (Blender 5.3.1 OptiX on RTX 4080 SUPER)
Inspired by adorable rounded collectible toy-doll proportions:
  - Plump soft-cheeked chibi head with kawaii glossy dark eyes, winged lashes, rosy cheeks & tiny happy smile
  - Plush sculpted full curved front bangs, chunky twin braided pigtails with side ribbons & removable crown bow
  - Fairytale adventurer tunic-dress with puff sleeves, scalloped collar, golden heart-gem locket, belted flared skirt,
    mini royal cape & chunky lace-up doll boots
  - Full 100% compatible humanoid skeleton (spine_03, head, WeaponHold.R/L, finger curl bones, ponytail/cape bounce)
  - Reuses bake_humanoid_animations() from build_royal_heroine.py for all 6 base + 12 AAA class weapon IK clips!
  - Preserves exact Hero_* material names so all 14 Hero Skins in skin_applier.gd recolor seamlessly!

Exports:
  - realm_chicken_royale/assets/models/heroes_female/RoyalHeroine.glb
  - blender_source/cute_chibi_heroine.blend
  - scratch/cute_chibi_heroine_preview.png (3-angle HD turnaround: Front, 3/4, Back)
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils
import build_royal_heroine as rh
import hair_flow_shell as hfs

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
GLB_OUT = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female", "RoyalHeroine.glb")
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")
BLEND_OUT = os.path.join(TMP_DIR, "cute_chibi_heroine.blend")
PREVIEW_OUT = os.path.join(TMP_DIR, "cute_chibi_heroine_preview.png")
os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)


def srgb_to_lin(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_mat(name, base_srgb, roughness=0.45, metallic=0.04, emission_srgb=None, emission_strength=0.0, coat=0.0, spec=0.35):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    r, g, b = srgb_to_lin(base_srgb)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.18
    if emission_srgb and emission_strength > 0.0:
        er, eg, eb = srgb_to_lin(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 24),
            ring_count=kw.get("ring_count", 16),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("vertices", 20),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 20),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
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
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_loft_tube(name, mat, pts, radii, n_seg=14, aspect_y=1.0, closed_caps=True):
    """Build a smooth organic tube lofted along 3D pts with per-point radii."""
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
            v_pos = p + side * (math.cos(a) * rad) + nrm * (math.sin(a) * rad * aspect_y)
            ring.append(bm.verts.new(v_pos))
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


def build_lathe_shell(name, mat, profile_rz, n_seg=28, scale_y=1.0, flatten_front_y=0.0, z_shift=0.0, cap_bot=True, cap_top=True):
    """Build a smooth revolved mesh from (radius, z) profile rings."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    rings = []
    for rad, z in profile_rz:
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            x = math.cos(a) * rad
            y = math.sin(a) * rad * scale_y
            if flatten_front_y > 0.0 and y < 0.0:
                y *= (1.0 - flatten_front_y)
            ring.append(bm.verts.new((x, y, z + z_shift)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    if cap_bot and len(rings) >= 2:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top and len(rings) >= 2:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_contoured_cloth_panel(
    name,
    mat,
    profile_rz,
    ang_start_deg=-42.0,
    ang_end_deg=42.0,
    scale_y=0.90,
    r_inner_pad=-0.003,
    thickness=0.016,
    n_arc=16,
    hem_round_deg=0.0,
    z_shift=0.0,
):
    """Build a smooth watertight curved cloth panel (apron, tabard, open vest, scarf tail)
    that hugs an underlying build_lathe_shell (radius, z) profile with soft rolled edges.
    Angle convention: 0 deg = straight front (-Y), +90 deg = +X, -90 deg = -X, +/-180 deg = back (+Y).
    """
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()

    # Subdivide vertical profile slightly at ends to create a soft cloth-hem roll (avoids harsh 90-deg shading bands)
    pts = list(profile_rz)
    if len(pts) >= 2:
        p0, p1 = pts[0], pts[1]
        pn_1, pn = pts[-2], pts[-1]
        z_t0 = (p0[0] + (p1[0] - p0[0]) * 0.08, p0[1] + (p1[1] - p0[1]) * 0.08)
        z_t1 = (pn[0] + (pn_1[0] - pn[0]) * 0.08, pn[1] + (pn_1[1] - pn[1]) * 0.08)
        work_pts = [(p0[0], p0[1], 0.42), (z_t0[0], z_t0[1], 1.0)]
        for r, z in pts[1:-1]:
            work_pts.append((r, z, 1.0))
        work_pts.append((z_t1[0], z_t1[1], 1.0))
        work_pts.append((pn[0], pn[1], 0.42))
    else:
        work_pts = [(r, z, 1.0) for r, z in pts]

    # Arc sample parameters with gentle 4% edge border steps for rolled cloth edges
    n_mid = max(2, int(n_arc))
    u_vals = [0.0, 0.045] + [0.045 + 0.91 * (i / float(n_mid)) for i in range(1, n_mid)] + [0.955, 1.0]
    u_thick = [0.42] + [1.0] * (len(u_vals) - 2) + [0.42]

    a0 = math.radians(ang_start_deg)
    a1 = math.radians(ang_end_deg)
    z_min = min(p[1] for p in pts)

    inner_grid = []
    outer_grid = []
    for rad, z, z_tf in work_pts:
        row_a0, row_a1 = a0, a1
        if hem_round_deg > 0.0 and abs(z - z_min) < 0.025:
            t_hem = max(0.0, 1.0 - abs(z - z_min) / 0.025)
            inset = math.radians(hem_round_deg) * t_hem
            if (a1 - a0) > inset * 2.5:
                row_a0 = a0 + inset
                row_a1 = a1 - inset
        r_in = max(0.01, rad + r_inner_pad)
        in_row = []
        out_row = []
        for u, u_tf in zip(u_vals, u_thick):
            ang = row_a0 + (row_a1 - row_a0) * u
            r_out = max(r_in + 0.004, rad + thickness * min(z_tf, u_tf))
            sx = math.sin(ang)
            cy = -math.cos(ang) * scale_y
            in_row.append(bm.verts.new((sx * r_in, cy * r_in, z + z_shift)))
            out_row.append(bm.verts.new((sx * r_out, cy * r_out, z + z_shift)))
        inner_grid.append(in_row)
        outer_grid.append(out_row)

    n_rows = len(inner_grid)
    n_cols = len(u_vals)
    for ri in range(n_rows - 1):
        for ci in range(n_cols - 1):
            bm.faces.new((outer_grid[ri][ci], outer_grid[ri][ci + 1], outer_grid[ri + 1][ci + 1], outer_grid[ri + 1][ci]))
            bm.faces.new((inner_grid[ri][ci], inner_grid[ri + 1][ci], inner_grid[ri + 1][ci + 1], inner_grid[ri][ci + 1]))
    for ri in range(n_rows - 1):
        bm.faces.new((inner_grid[ri][0], outer_grid[ri][0], outer_grid[ri + 1][0], inner_grid[ri + 1][0]))
        bm.faces.new((outer_grid[ri][-1], inner_grid[ri][-1], inner_grid[ri + 1][-1], outer_grid[ri + 1][-1]))
    for ci in range(n_cols - 1):
        bm.faces.new((inner_grid[0][ci], inner_grid[0][ci + 1], outer_grid[0][ci + 1], outer_grid[0][ci]))
        bm.faces.new((outer_grid[-1][ci], outer_grid[-1][ci + 1], inner_grid[-1][ci + 1], inner_grid[-1][ci]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def join_parts(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    set_smooth(obj)
    return obj


def create_chibi_materials():
    """Create warm Studio Ghibli painterly doll materials matching skin_applier.gd Hero_* rules."""
    mats = {
        # Preserved non-recolored face/skin materials:
        "skin": make_mat("Hero_Skin", (0.99, 0.85, 0.75), roughness=0.54, metallic=0.0, coat=0.05, spec=0.22),
        "blush": make_mat("Hero_Lips", (0.98, 0.56, 0.59), roughness=0.64, metallic=0.0, coat=0.02, spec=0.14),
        "eyes": make_mat("Hero_Eyes", (0.18, 0.10, 0.07), roughness=0.12, metallic=0.02, coat=0.65, spec=0.50),
        "eye_iris": make_mat("Hero_Eyes_Iris", (0.50, 0.28, 0.14), roughness=0.18, metallic=0.02, coat=0.45, spec=0.40),
        "eye_sparkle": make_mat("Hero_Eyes_White", (1.0, 0.99, 0.97), roughness=0.06, metallic=0.0, emission_srgb=(1.0, 0.99, 0.96), emission_strength=1.15),
        "eyelash": make_mat("Hero_Eyelash", (0.20, 0.12, 0.09), roughness=0.42, metallic=0.0),
        "eyebrow": make_mat("Hero_Eyebrow", (0.56, 0.36, 0.19), roughness=0.55, metallic=0.0),
        "mouth_dark": make_mat("Hero_Eyelash_Mouth", (0.28, 0.14, 0.11), roughness=0.45, metallic=0.0),
        "mouth_smile": make_mat("Hero_Lips_Smile", (0.95, 0.56, 0.58), roughness=0.44, metallic=0.0),
        # Skin-recolorable Hero_* outfit & hair materials (works with all 16 GameConfig.SKINS!):
        "hair": make_mat("Hero_Hair", (0.93, 0.75, 0.34), roughness=0.52, metallic=0.02, coat=0.10, spec=0.26),
        "primary": make_mat("Hero_Primary_Blue", (0.20, 0.54, 0.84), roughness=0.60, metallic=0.04, coat=0.05, spec=0.24),
        "primary_light": make_mat("Hero_Primary_Light", (0.95, 0.94, 0.89), roughness=0.62, metallic=0.02, coat=0.04, spec=0.22),
        "hairband": make_mat("Hero_Hairband", (0.24, 0.58, 0.88), roughness=0.54, metallic=0.04, coat=0.08, spec=0.26),
        "cape": make_mat("Hero_Cape", (0.18, 0.40, 0.74), roughness=0.68, metallic=0.02, spec=0.20),
        "bronze": make_mat("Hero_Trim_Bronze", (0.90, 0.72, 0.30), roughness=0.34, metallic=0.54, coat=0.12, spec=0.40),
        "gem": make_mat("Hero_Gem_Sapphire", (0.34, 0.86, 0.96), roughness=0.18, metallic=0.06, emission_srgb=(0.28, 0.80, 0.94), emission_strength=1.1, coat=0.45),
        "leather": make_mat("Hero_Secondary_Leather", (0.38, 0.23, 0.14), roughness=0.62, metallic=0.02, coat=0.06, spec=0.22),
    }
    return mats


# ---------------------------------------------------------------------------
# 1. CUTE ROUND TOY-DOLL HEAD + KAWAII EYES, WINGED LASHES, BLUSH & SMILE
#    Head centered at (0, 0, 1.385), faces -Y (+Z in Godot!)
# ---------------------------------------------------------------------------
def build_cute_head_and_face(mats):
    head_z = 1.385
    parts_head = []

    # Sculpted plump toy-doll head (wide soft cheeks, gentle rounded chin, smooth brow)
    profile = []
    n_rings = 22
    for i in range(n_rings + 1):
        t = i / float(n_rings)
        phi = -math.pi * 0.5 + t * math.pi
        z = head_z + math.sin(phi) * 0.215
        base_r = math.cos(phi) * 0.242
        cheek_boost = 1.0 + 0.085 * math.exp(-((t - 0.38) / 0.16) ** 2)
        r = max(0.004, base_r * cheek_boost)
        profile.append((r, z))
    head_sphere = build_lathe_shell("CuteHeadBase", mats["skin"], profile, n_seg=32, scale_y=0.90, flatten_front_y=0.04)
    parts_head.append(head_sphere)

    # Tiny adorable rounded ears + gold stud earrings
    for sgn in (-1.0, 1.0):
        parts_head.append(add_prim("sphere", f"CuteEar_{sgn}", mats["skin"], loc=(sgn * 0.236, 0.015, head_z - 0.015), scale=(0.036, 0.028, 0.048), segments=14, ring_count=10))
        parts_head.append(add_prim("sphere", f"CuteEarring_{sgn}", mats["bronze"], loc=(sgn * 0.242, 0.002, head_z - 0.048), radius=0.014, segments=10, ring_count=8))

    # Tiny sweet button nose
    parts_head.append(add_prim("sphere", "CuteNose", mats["skin"], loc=(0.0, -0.214, head_z - 0.038), scale=(0.020, 0.016, 0.014), segments=14, ring_count=10))

    # Soft rosy Ghibli blush ovals beneath eyes (warm pastel peach flush along cheeks)
    for sgn in (-1.0, 1.0):
        parts_head.append(add_prim(
            "sphere",
            f"CuteBlush_{sgn}",
            mats["blush"],
            loc=(sgn * 0.126, -0.175, head_z - 0.056),
            rot=(0.0, 0.0, math.radians(-sgn * 18.0)),
            scale=(0.050, 0.011, 0.028),
            segments=14,
            ring_count=8,
        ))

    # Expressive Studio Ghibli anime doll eyes (rich two-tone iris, sparkling catchlights, winged lashes & dainty brows)
    for sgn in (-1.0, 1.0):
        ex = sgn * 0.088
        ey = -0.193
        ez = head_z - 0.012
        parts_head.append(add_prim(
            "sphere",
            f"CuteEye_{sgn}",
            mats["eyes"],
            loc=(ex, ey, ez),
            rot=(0.0, 0.0, math.radians(-sgn * 14.0)),
            scale=(0.038, 0.017, 0.043),
            segments=16,
            ring_count=12,
        ))
        parts_head.append(add_prim(
            "sphere",
            f"CuteEyeIris_{sgn}",
            mats["eye_iris"],
            loc=(ex, ey - 0.004, ez - 0.012),
            rot=(0.0, 0.0, math.radians(-sgn * 14.0)),
            scale=(0.027, 0.014, 0.024),
            segments=14,
            ring_count=10,
        ))
        parts_head.append(add_prim(
            "sphere",
            f"CuteEyeSparkleA_{sgn}",
            mats["eye_sparkle"],
            loc=(ex - sgn * 0.010, ey - 0.015, ez + 0.015),
            scale=(0.012, 0.006, 0.013),
            segments=10,
            ring_count=8,
        ))
        parts_head.append(add_prim(
            "sphere",
            f"CuteEyeSparkleB_{sgn}",
            mats["eye_sparkle"],
            loc=(ex + sgn * 0.013, ey - 0.014, ez - 0.013),
            scale=(0.0065, 0.005, 0.0065),
            segments=8,
            ring_count=6,
        ))
        lash_pts = [
            (ex - sgn * 0.032, ey - 0.006, ez + 0.024),
            (ex - sgn * 0.005, ey - 0.015, ez + 0.040),
            (ex + sgn * 0.028, ey - 0.010, ez + 0.036),
            (ex + sgn * 0.052, ey + 0.003, ez + 0.046),
        ]
        parts_head.append(build_loft_tube(f"CuteLash_{sgn}", mats["eyelash"], lash_pts, [0.0045, 0.0080, 0.0085, 0.0032], n_seg=8))
        lash2_pts = [
            (ex + sgn * 0.025, ey - 0.008, ez + 0.020),
            (ex + sgn * 0.048, ey + 0.004, ez + 0.026),
        ]
        parts_head.append(build_loft_tube(f"CuteLashFlick_{sgn}", mats["eyelash"], lash2_pts, [0.0050, 0.0022], n_seg=6))

        # Slender gentle high-arched eyebrows for sweet cheerful doll expression
        brow_pts = [
            (ex - sgn * 0.026, ey - 0.001, ez + 0.070),
            (ex + sgn * 0.002, ey - 0.005, ez + 0.079),
            (ex + sgn * 0.029, ey + 0.002, ez + 0.071),
        ]
        parts_head.append(build_loft_tube(f"CuteBrow_{sgn}", mats["eyebrow"], brow_pts, [0.0036, 0.0045, 0.0030], n_seg=8))

    # Adorable tiny cheerful open-smile doll mouth
    mz = head_z - 0.104
    my = -0.203
    smile_pts = [
        (-0.034, my + 0.006, mz + 0.010),
        (-0.014, my - 0.003, mz - 0.003),
        (0.000, my - 0.005, mz - 0.007),
        (0.014, my - 0.003, mz - 0.003),
        (0.034, my + 0.006, mz + 0.010),
    ]
    parts_head.append(build_loft_tube("CuteSmileLine", mats["mouth_dark"], smile_pts, [0.0035, 0.0065, 0.0075, 0.0065, 0.0035], n_seg=8))
    parts_head.append(add_prim("sphere", "CuteSmileInner", mats["mouth_smile"], loc=(0.0, my - 0.002, mz - 0.004), scale=(0.018, 0.007, 0.012), segments=12, ring_count=8))
    parts_head.append(add_prim("sphere", "CuteSmileTooth", mats["eye_sparkle"], loc=(0.0, my - 0.006, mz + 0.003), scale=(0.011, 0.004, 0.0045), segments=10, ring_count=6))

    head_obj = join_parts(parts_head, "HeroHeadFace")
    return head_obj


# ---------------------------------------------------------------------------
# 2. SCULPTED CHUNKY DOLL HAIR: FULL CURVED BANGS, TWIN BRAIDS & TOP BOW
# ---------------------------------------------------------------------------
def build_cute_hair_and_bow(mats):
    head_z = 1.385
    hair_parts = []
    braid_parts = []

    # R143 shared hair kit: big front bangs + sleek centre-parted back (all back hair goes INTO the
    # braids, so no loose layers hang behind them), and real three-strand French braids that start at
    # the part, hug the scalp to behind the ears, then hang free (replaces the stacked "popcorn" beads).
    hair_parts.append(hfs.build_braided_sleek_hair("HairSleekShell", mats["hair"], cz=head_z + 0.025, head_z=head_z))
    braid_obj, braid_ties, braid_exits = hfs.build_french_braids("HeroBraidsWoven", mats["hair"], mats["hairband"], cz=head_z + 0.025, head_z=head_z)
    braid_parts.append(braid_obj)

    # Ribbon bows tied where each braid leaves the scalp (behind the ear)
    for k, sgn in enumerate((-1.0, 1.0)):
        ex = braid_exits[k]
        rx_b, ry_b, rz_b = ex.x + sgn * 0.018, ex.y + 0.004, ex.z - 0.030
        hair_parts.append(add_prim("sphere", f"BraidBowKnot_{sgn}", mats["hairband"], loc=(rx_b, ry_b, rz_b), radius=0.026, segments=12, ring_count=8))
        for b_dir in (-1.0, 1.0):
            hair_parts.append(add_prim(
                "sphere",
                f"BraidBowLoop_{sgn}_{b_dir}",
                mats["hairband"],
                loc=(rx_b + sgn * 0.016, ry_b + b_dir * 0.032, rz_b + 0.008),
                rot=(0.0, math.radians(sgn * 18.0), math.radians(b_dir * 26.0)),
                scale=(0.026, 0.044, 0.026),
                segments=12,
                ring_count=8,
            ))
        for t_dir in (-1.0, 1.0):
            hair_parts.append(build_loft_tube(
                f"BraidRibTail_{sgn}_{t_dir}",
                mats["hairband"],
                [(rx_b + sgn * 0.012, ry_b + t_dir * 0.008, rz_b - 0.012), (rx_b + sgn * 0.026, ry_b + t_dir * 0.024, rz_b - 0.075)],
                [0.013, 0.008],
                n_seg=8,
                aspect_y=0.5,
            ))

    hair_obj = join_parts(hair_parts, "HeroHair")
    braids_obj = join_parts(braid_parts, "HeroBraids")

    # Removable cute top Hair Ribbon Bow ("HeroTiara" + "TiaraGem" — auto-hidden when any custom Headgear is equipped!)
    bow_parts = []
    bz = head_z + 0.262  # R143: rides on top of the sleek braided shell
    by = -0.032
    bow_parts.append(add_prim("sphere", "BowCenter", mats["hairband"], loc=(0.0, by, bz), scale=(0.038, 0.032, 0.034), segments=12, ring_count=8))
    for sgn in (-1.0, 1.0):
        bow_parts.append(add_prim(
            "sphere",
            f"BowLoop_{sgn}",
            mats["hairband"],
            loc=(sgn * 0.088, by + 0.008, bz + 0.018),
            rot=(0.0, math.radians(-sgn * 14.0), math.radians(-sgn * 10.0)),
            scale=(0.076, 0.032, 0.054),
            segments=14,
            ring_count=10,
        ))
        bow_parts.append(add_prim(
            "torus",
            f"BowGoldRing_{sgn}",
            mats["bronze"],
            loc=(sgn * 0.048, by, bz + 0.006),
            rot=(0.0, math.radians(90.0), 0.0),
            major_radius=0.026,
            minor_radius=0.007,
        ))
    tiara_obj = join_parts(bow_parts, "HeroTiara")
    gem_obj = add_prim("sphere", "TiaraGem", mats["gem"], loc=(0.0, by - 0.028, bz), scale=(0.022, 0.014, 0.024), segments=12, ring_count=8)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return hair_obj, braids_obj, tiara_obj, gem_obj


# ---------------------------------------------------------------------------
# 3. CUTE DOLL BODY: NECK, TUNIC-DRESS, PUFF SLEEVES, HEART LOCKET,
#    FLARED PLEATED SKIRT, MINI CAPE, SMOOTH ARMS/HANDS & CHUNKY LACE-UP BOOTS
# ---------------------------------------------------------------------------
def build_cute_body_and_outfit(mats):
    objs = {}

    torso_parts = []
    torso_parts.append(add_prim("cyl", "CuteNeck", mats["skin"], loc=(0.0, 0.0, 1.135), vertices=18, radius=0.078, depth=0.145))

    dress_profile = [
        (0.285, 0.445),
        (0.278, 0.480),
        (0.255, 0.560),
        (0.222, 0.650),
        (0.180, 0.740),
        (0.156, 0.805),
        (0.168, 0.880),
        (0.182, 0.960),
        (0.175, 1.040),
        (0.142, 1.085),
        (0.082, 1.095),
    ]
    torso_parts.append(build_lathe_shell("CuteDressBody", mats["primary"], dress_profile, n_seg=32, scale_y=0.84))

    n_scallops = 20
    for si in range(n_scallops):
        ang = math.tau * si / n_scallops
        sx = math.cos(ang) * 0.282
        sy = math.sin(ang) * 0.282 * 0.84
        torso_parts.append(add_prim("sphere", f"SkirtScallop_{si}", mats["primary_light"], loc=(sx, sy, 0.448), radius=0.032, segments=10, ring_count=6))
    torso_parts.append(add_prim("torus", "SkirtGoldTrim", mats["bronze"], loc=(0.0, 0.0, 0.482), scale=(1.0, 0.84, 1.0), major_radius=0.279, minor_radius=0.011, major_segments=32, minor_segments=8))

    apron_pts = [
        (0.0, -0.150, 0.785),
        (0.0, -0.195, 0.640),
        (0.0, -0.238, 0.485),
    ]
    for dx in (-0.065, 0.0, 0.065):
        p_stripe = [(px + dx * (1.0 + idx * 0.16), py - 0.008, pz) for idx, (px, py, pz) in enumerate(apron_pts)]
        torso_parts.append(build_loft_tube(f"ApronStripe_{dx}", mats["primary_light"], p_stripe, [0.022, 0.026, 0.028], n_seg=8, aspect_y=0.36))

    for ci in range(12):
        ang = math.tau * ci / 12.0
        cx = math.cos(ang) * 0.125
        cy = math.sin(ang) * 0.125 * 0.86
        torso_parts.append(add_prim("sphere", f"CollarPetal_{ci}", mats["primary_light"], loc=(cx, cy, 1.078), scale=(0.042, 0.038, 0.018), segments=10, ring_count=6))
    chain_pts = []
    for ci in range(11):
        u = (ci / 10.0) * 2.0 - 1.0
        a = u * math.radians(65.0)
        chain_pts.append((math.sin(a) * 0.125, -math.cos(a) * 0.145 - 0.012, 1.055 - math.cos(a) * 0.075))
    torso_parts.append(build_loft_tube("NecklaceChain", mats["bronze"], chain_pts, [0.0065] * 11, n_seg=6))
    # Cute scalloped golden Heart-Locket Necklace resting cleanly on upper chest!
    for hx_s in (-1.0, 1.0):
        torso_parts.append(add_prim("sphere", f"LocketHeartLobe_{hx_s}", mats["bronze"], loc=(hx_s * 0.016, -0.162, 0.978), scale=(0.024, 0.016, 0.024), segments=12, ring_count=8))
    torso_parts.append(add_prim("cone", "LocketHeartTip", mats["bronze"], loc=(0.0, -0.162, 0.955), rot=(math.radians(180.0), 0.0, 0.0), scale=(1.1, 0.55, 1.0), vertices=12, radius1=0.032, radius2=0.004, depth=0.044))
    torso_parts.append(add_prim("sphere", "LocketGem", mats["gem"], loc=(0.0, -0.174, 0.970), scale=(0.019, 0.010, 0.019), segments=12, ring_count=8))

    torso_parts.append(add_prim("torus", "WaistBelt", mats["leather"], loc=(0.0, 0.0, 0.805), scale=(1.0, 0.85, 1.0), major_radius=0.164, minor_radius=0.024, major_segments=28, minor_segments=10))
    torso_parts.append(add_prim("torus", "WaistBuckle", mats["bronze"], loc=(0.0, -0.148, 0.805), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.032, minor_radius=0.009, major_segments=16, minor_segments=8))
    torso_parts.append(add_prim("sphere", "WaistGem", mats["gem"], loc=(0.0, -0.156, 0.805), radius=0.014, segments=10, ring_count=8))

    for sgn in (-1.0, 1.0):
        torso_parts.append(add_prim("sphere", f"PuffShoulder_{sgn}", mats["primary"], loc=(sgn * 0.188, 0.0, 1.028), scale=(0.084, 0.078, 0.078), segments=16, ring_count=12))

    objs["torso"] = join_parts(torso_parts, "HeroDressTorso")

    # Short Royal Mini-Cape behind shoulders (cape_01 / cape_02)
    cape_mesh = bpy.data.meshes.new("HeroCape_Mesh")
    cape_obj = bpy.data.objects.new("HeroCape", cape_mesh)
    link_obj(cape_obj)
    bm = bmesh.new()
    rows = []
    for r in range(6):
        t = r / 5.0
        z = 1.06 - t * 0.50
        y = 0.135 + t * 0.115
        hw = 0.135 + t * 0.120
        row = []
        for c in range(7):
            u = (c / 6.0) * 2.0 - 1.0
            row.append(bm.verts.new((u * hw, y + (1.0 - u * u) * 0.025, z)))
        rows.append(row)
    for r in range(5):
        for c in range(6):
            bm.faces.new((rows[r][c], rows[r][c + 1], rows[r + 1][c + 1], rows[r + 1][c]))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.014)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cape_mesh)
    bm.free()
    cape_obj.data.materials.append(mats["cape"])
    set_smooth(cape_obj)
    objs["cape"] = cape_obj

    # Warm burnished-brass border hem along bottom & edges of RoyalHeroine mini-cape ("CapeBorder")
    border_pts = [
        (-0.135, 0.140, 1.055),
        (-0.252, 0.254, 0.565),
        (-0.120, 0.272, 0.555),
        (0.0, 0.278, 0.550),
        (0.120, 0.272, 0.555),
        (0.252, 0.254, 0.565),
        (0.135, 0.140, 1.055),
    ]
    cape_border_obj = build_loft_tube("CapeBorder", mats["bronze"], border_pts, [0.008] * len(border_pts), n_seg=8, aspect_y=0.7)
    objs["cape_border"] = cape_border_obj

    # Smooth Cute Chibi Arms & Rounded Doll Hands
    arm_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        pts_u = [S.lerp(E, k / 4.0) for k in range(5)]
        arm_parts.append(build_loft_tube(f"UpperArmSleeve_{side}", mats["primary"], pts_u, [0.072, 0.068, 0.060, 0.056, 0.052], n_seg=14))
        pts_l = [E.lerp(W, k / 4.0) for k in range(5)]
        arm_parts.append(build_loft_tube(f"LowerArmSleeve_{side}", mats["primary"], pts_l, [0.052, 0.050, 0.047, 0.044, 0.042], n_seg=14))
        cuff_dir = (W - E).normalized()
        arm_parts.append(build_loft_tube(f"WristCuff_{side}", mats["primary_light"], [W - cuff_dir * 0.030, W - cuff_dir * 0.005], [0.048, 0.047], n_seg=14))
        H_ctr = W + cuff_dir * 0.036
        arm_parts.append(add_prim("sphere", f"HandPalm_{side}", mats["skin"], loc=H_ctr, scale=(0.044, 0.038, 0.046), segments=14, ring_count=10))
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        idx_base = H_ctr + Vector((0.0, -0.018, -0.018))
        arm_parts.append(build_loft_tube(f"FingerIdx_{side}", mats["skin"], [idx_base, idx_base + f_dir * 0.032, idx_base + f_dir * 0.060], [0.018, 0.016, 0.012], n_seg=10))
        mid_base = H_ctr + Vector((0.0, 0.012, -0.022))
        arm_parts.append(build_loft_tube(f"FingerMid_{side}", mats["skin"], [mid_base, mid_base + f_dir * 0.034, mid_base + f_dir * 0.062], [0.024, 0.022, 0.016], n_seg=10))
        thb_base = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        arm_parts.append(build_loft_tube(f"FingerThumb_{side}", mats["skin"], [thb_base, thb_base + t_dir * 0.026, thb_base + t_dir * 0.048], [0.016, 0.014, 0.011], n_seg=8))
    objs["arms"] = join_parts(arm_parts, "HeroArmsHands")

    # Cute Smooth Doll Legs, Socks & Chunky Lace-Up Toy Boots (Z = 0.00..0.60)
    leg_parts = []
    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        leg_parts.append(build_loft_tube(
            f"LegThigh_{side}",
            mats["skin"],
            [(lx, 0.0, 0.60), (lx, 0.0, 0.46), (lx, 0.0, 0.34)],
            [0.082, 0.074, 0.066],
            n_seg=16,
        ))
        leg_parts.append(add_prim("torus", f"SockCuff_{side}", mats["primary_light"], loc=(lx, 0.0, 0.335), major_radius=0.068, minor_radius=0.018, major_segments=18, minor_segments=8))
        leg_parts.append(build_loft_tube(
            f"BootShaft_{side}",
            mats["leather"],
            [(lx, 0.0, 0.325), (lx, 0.0, 0.200), (lx, -0.006, 0.085)],
            [0.074, 0.072, 0.076],
            n_seg=18,
        ))
        leg_parts.append(add_prim("sphere", f"BootToe_{side}", mats["leather"], loc=(lx, -0.072, 0.068), scale=(0.076, 0.108, 0.066), segments=16, ring_count=12))
        leg_parts.append(add_prim("cyl", f"BootSoleRear_{side}", mats["leather"], loc=(lx, 0.0, 0.022), vertices=18, radius=0.078, depth=0.044))
        leg_parts.append(add_prim("cyl", f"BootSoleFront_{side}", mats["leather"], loc=(lx, -0.072, 0.022), vertices=18, radius=0.076, depth=0.044))
        leg_parts.append(add_prim("torus", f"BootGoldTrim_{side}", mats["bronze"], loc=(lx, 0.0, 0.305), major_radius=0.076, minor_radius=0.010, major_segments=18, minor_segments=8))
        for li in range(3):
            leg_parts.append(add_prim("cube", f"BootLace_{side}_{li}", mats["bronze"], loc=(lx, -0.074, 0.145 + li * 0.048), scale=(0.056, 0.016, 0.012)))
    objs["legs"] = join_parts(leg_parts, "HeroLegsBoots")
    return objs


# ---------------------------------------------------------------------------
# 4. COMPATIBLE HUMANOID ARMATURE + SMOOTH SKIN WEIGHTING
# ---------------------------------------------------------------------------
CHIBI_NECK_DROP = 0.055  # Shortens neck by 5.5cm for balanced Studio Ghibli chibi proportions (chin ~1.115 above collar ~1.09)


def build_chibi_armature(mesh_objs):
    # Apply proportional neck shortening cleanly across all head-mounted meshes & torso neck shaft
    # BEFORE building bones and computing vertex skinning weights (keeps head bone <-> headgear 1:1 exact!)
    if CHIBI_NECK_DROP > 0.0:
        for key in ["head", "hair", "braids", "tiara", "gem"]:
            obj_k = mesh_objs.get(key)
            if obj_k is None:
                continue
            obj_k.location.z -= CHIBI_NECK_DROP
            bpy.ops.object.select_all(action="DESELECT")
            obj_k.select_set(True)
            bpy.context.view_layer.objects.active = obj_k
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

        tr_pre = mesh_objs.get("torso")
        if tr_pre is not None and tr_pre.data is not None:
            bpy.ops.object.select_all(action="DESELECT")
            tr_pre.select_set(True)
            bpy.context.view_layer.objects.active = tr_pre
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            skin_mat_idxs = {
                mi for mi, m in enumerate(tr_pre.data.materials)
                if m is not None and "skin" in m.name.lower()
            }
            neck_vidxs = set()
            for poly in tr_pre.data.polygons:
                if poly.material_index in skin_mat_idxs:
                    for vi in poly.vertices:
                        neck_vidxs.add(vi)
            for vi in neck_vidxs:
                v = tr_pre.data.vertices[vi]
                if v.co.z > 1.090:
                    v.co.z = 1.090 + (v.co.z - 1.090) * 0.45
            tr_pre.data.update()

    arm_data = bpy.data.armatures.new("HeroRig")
    arm_obj = bpy.data.objects.new("HeroRig", arm_data)
    link_obj(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_b(name, head, tail, parent=None, roll=0.0):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.roll = roll
        if parent is not None:
            b.parent = eb[parent]
        return b

    nd = CHIBI_NECK_DROP
    add_b("pelvis", (0.0, 0.0, 0.60), (0.0, 0.0, 0.74), None)
    add_b("spine_01", (0.0, 0.0, 0.74), (0.0, 0.0, 0.86), "pelvis")
    add_b("spine_02", (0.0, 0.0, 0.86), (0.0, 0.0, 0.98), "spine_01")
    add_b("spine_03", (0.0, 0.0, 0.98), (0.0, 0.0, 1.092), "spine_02")
    add_b("neck_01", (0.0, 0.0, 1.092), (0.0, 0.0, 1.18 - nd), "spine_03")
    add_b("head", (0.0, 0.0, 1.18 - nd), (0.0, 0.0, 1.62 - nd), "neck_01")

    add_b("ponytail_01", (0.0, 0.06, 1.36 - nd), (0.0, 0.08, 1.18 - nd), "head")
    add_b("ponytail_02", (0.0, 0.08, 1.18 - nd), (0.0, 0.10, 1.00 - nd), "ponytail_01")
    add_b("cape_01", (0.0, 0.15, 1.04), (0.0, 0.21, 0.80), "spine_03")
    add_b("cape_02", (0.0, 0.21, 0.80), (0.0, 0.26, 0.56), "cape_01")

    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        lx = sgn * 0.105
        add_b(f"thigh_{side}", (lx, 0.0, 0.60), (lx, 0.0, 0.32), "pelvis")
        add_b(f"calf_{side}", (lx, 0.0, 0.32), (lx, 0.0, 0.06), f"thigh_{side}")
        add_b(f"foot_{side}", (lx, 0.0, 0.06), (lx, -0.14, 0.03), f"calf_{side}")

    for sgn, side in ((-1.0, "r"), (1.0, "l")):
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()
        H_ctr = W + cuff_dir * 0.036
        H_tip = W + cuff_dir * 0.095
        add_b(f"clavicle_{side}", (sgn * 0.06, 0.0, 1.03), S, "spine_03")
        add_b(f"upperarm_{side}", S, E, f"clavicle_{side}")
        add_b(f"lowerarm_{side}", E, W, f"upperarm_{side}")
        add_b(f"hand_{side}", W, H_tip, f"lowerarm_{side}")

        wh_head = H_ctr + Vector((-sgn * 0.012, -0.020, -0.012))
        add_b(f"WeaponHold.{side.upper()}", wh_head, wh_head + Vector((0.0, 0.0, 0.10)), f"hand_{side}", roll=0.0)

        # Align finger +Z toward inward_palm so positive local +X rotation curls fingers into palm!
        f_dir = Vector((sgn * 0.42, -0.28, -0.86)).normalized()
        inward_palm = Vector((-sgn, 0.0, 0.0))
        for fname, f_off in [("index", Vector((0.0, -0.018, -0.018))), ("middle", Vector((0.0, 0.012, -0.022)))]:
            p0 = H_ctr + f_off
            p1 = p0 + f_dir * 0.022
            p2 = p1 + f_dir * 0.022
            p3 = p2 + f_dir * 0.018
            prev_bn = f"hand_{side}"
            for seg_i, (a_pt, b_pt) in enumerate([(p0, p1), (p1, p2), (p2, p3)], start=1):
                bn = f"{fname}_0{seg_i}_{side}"
                fb = add_b(bn, a_pt, b_pt, prev_bn)
                fb.align_roll(inward_palm)
                prev_bn = bn
        t_dir = Vector((-sgn * 0.42, -0.78, -0.46)).normalized()
        t0 = H_ctr + Vector((-sgn * 0.016, -0.028, 0.004))
        t1 = t0 + t_dir * 0.024
        t2 = t1 + t_dir * 0.024
        tb1 = add_b(f"thumb_01_{side}", t0, t1, f"hand_{side}")
        tb1.align_roll(inward_palm)
        tb2 = add_b(f"thumb_02_{side}", t1, t2, f"thumb_01_{side}")
        tb2.align_roll(inward_palm)

    bpy.ops.object.mode_set(mode="OBJECT")

    def set_rigid_weight(obj, bone_name):
        vg = obj.vertex_groups.new(name=bone_name)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")

    def bind_to_arm(obj):
        obj.parent = arm_obj
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

    for key in ["head", "hair", "tiara", "gem"]:
        obj_k = mesh_objs.get(key)
        if obj_k is None:
            continue
        set_rigid_weight(obj_k, "head")
        bind_to_arm(obj_k)

    br_obj = mesh_objs.get("braids")
    if br_obj is not None:
        vg_h = br_obj.vertex_groups.new(name="head")
        vg_p1 = br_obj.vertex_groups.new(name="ponytail_01")
        vg_p2 = br_obj.vertex_groups.new(name="ponytail_02")
        for vi, v in enumerate(br_obj.data.vertices):
            z = v.co.z + nd
            if z > 1.30:
                vg_h.add([vi], 1.0, "REPLACE")
            elif z > 1.15:
                t = (1.30 - z) / 0.15
                vg_h.add([vi], 1.0 - t * 0.65, "REPLACE")
                vg_p1.add([vi], t * 0.65, "REPLACE")
            else:
                t = min(1.0, (1.15 - z) / 0.16)
                vg_h.add([vi], 0.35 * (1.0 - t), "REPLACE")
                vg_p1.add([vi], 0.65 * (1.0 - t * 0.5), "REPLACE")
                vg_p2.add([vi], 0.55 * t, "REPLACE")
        bind_to_arm(br_obj)

    for key in ["cape", "cape_border"]:
        cp_obj = mesh_objs.get(key)
        if cp_obj is None:
            continue
        vg_s3 = cp_obj.vertex_groups.new(name="spine_03")
        vg_c1 = cp_obj.vertex_groups.new(name="cape_01")
        vg_c2 = cp_obj.vertex_groups.new(name="cape_02")
        for vi, v in enumerate(cp_obj.data.vertices):
            z = v.co.z
            if z > 0.98:
                vg_s3.add([vi], 1.0, "REPLACE")
            elif z > 0.78:
                t = (0.98 - z) / 0.20
                vg_s3.add([vi], 1.0 - t, "REPLACE")
                vg_c1.add([vi], t, "REPLACE")
            else:
                t = min(1.0, (0.78 - z) / 0.22)
                vg_c1.add([vi], 1.0 - t, "REPLACE")
                vg_c2.add([vi], t, "REPLACE")
        bind_to_arm(cp_obj)

    tr_obj = mesh_objs["torso"]
    tr_vgs = {bn: tr_obj.vertex_groups.new(name=bn) for bn in ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "upperarm_l", "upperarm_r", "thigh_l", "thigh_r"]}
    for vi, v in enumerate(tr_obj.data.vertices):
        x, y, z = v.co.x, v.co.y, v.co.z
        if abs(x) > 0.155 and z > 0.94:
            side_b = "upperarm_l" if x > 0 else "upperarm_r"
            w_arm = min(1.0, (abs(x) - 0.155) / 0.065)
            tr_vgs[side_b].add([vi], w_arm * 0.85, "REPLACE")
            tr_vgs["spine_03"].add([vi], 1.0 - w_arm * 0.85, "REPLACE")
        elif z >= 1.092:
            t = min(1.0, (z - 1.092) / 0.042)
            tr_vgs["neck_01"].add([vi], t, "REPLACE")
            tr_vgs["spine_03"].add([vi], 1.0 - t, "REPLACE")
        elif z >= 0.96:
            t = (z - 0.96) / 0.135
            tr_vgs["spine_03"].add([vi], t, "REPLACE")
            tr_vgs["spine_02"].add([vi], 1.0 - t, "REPLACE")
        elif z >= 0.84:
            t = (z - 0.84) / 0.12
            tr_vgs["spine_02"].add([vi], t, "REPLACE")
            tr_vgs["spine_01"].add([vi], 1.0 - t, "REPLACE")
        elif z >= 0.72:
            t = (z - 0.72) / 0.12
            tr_vgs["spine_01"].add([vi], t, "REPLACE")
            tr_vgs["pelvis"].add([vi], 1.0 - t, "REPLACE")
        else:
            sway = min(1.0, (0.72 - z) / 0.24) * 0.34
            lr = max(-1.0, min(1.0, x / 0.12))
            wl = max(0.0, lr) * sway
            wr = max(0.0, -lr) * sway
            tr_vgs["pelvis"].add([vi], 1.0 - wl - wr, "REPLACE")
            if wl > 0.001:
                tr_vgs["thigh_l"].add([vi], wl, "REPLACE")
            if wr > 0.001:
                tr_vgs["thigh_r"].add([vi], wr, "REPLACE")
    bind_to_arm(tr_obj)

    ar_obj = mesh_objs["arms"]
    ar_vgs = {}
    for side in ("r", "l"):
        for bn in [f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}", f"index_01_{side}", f"middle_01_{side}", f"thumb_01_{side}"]:
            ar_vgs[bn] = ar_obj.vertex_groups.new(name=bn)
    for vi, v in enumerate(ar_obj.data.vertices):
        p = v.co
        sgn = 1.0 if p.x >= 0.0 else -1.0
        side = "l" if p.x >= 0.0 else "r"
        S = Vector((sgn * 0.195, 0.0, 1.025))
        E = Vector((sgn * 0.335, 0.010, 0.865))
        W = Vector((sgn * 0.455, -0.020, 0.705))
        cuff_dir = (W - E).normalized()
        H_ctr = W + cuff_dir * 0.036
        se = E - S
        t_u = (p - S).dot(se) / se.length_squared
        ew = W - E
        t_l = (p - E).dot(ew) / ew.length_squared
        if t_u < 0.86 and t_l < 0.05:
            ar_vgs[f"upperarm_{side}"].add([vi], 1.0, "REPLACE")
        elif t_u >= 0.86 and t_l < 0.16:
            w_l = max(0.0, min(1.0, (t_l + 0.08) / 0.24))
            ar_vgs[f"upperarm_{side}"].add([vi], 1.0 - w_l, "REPLACE")
            ar_vgs[f"lowerarm_{side}"].add([vi], w_l, "REPLACE")
        elif t_l < 0.94:
            ar_vgs[f"lowerarm_{side}"].add([vi], 1.0, "REPLACE")
        else:
            dist_from_h = (p - H_ctr).dot(Vector((sgn * 0.42, -0.28, -0.86)).normalized())
            if dist_from_h > 0.026 and p.y < H_ctr.y + 0.002:
                ar_vgs[f"index_01_{side}"].add([vi], 0.85, "REPLACE")
                ar_vgs[f"hand_{side}"].add([vi], 0.15, "REPLACE")
            elif dist_from_h > 0.026:
                ar_vgs[f"middle_01_{side}"].add([vi], 0.85, "REPLACE")
                ar_vgs[f"hand_{side}"].add([vi], 0.15, "REPLACE")
            elif (p - (H_ctr + Vector((-sgn * 0.016, -0.028, 0.004)))).length < 0.042 and p.y < H_ctr.y - 0.028:
                ar_vgs[f"thumb_01_{side}"].add([vi], 0.85, "REPLACE")
                ar_vgs[f"hand_{side}"].add([vi], 0.15, "REPLACE")
            else:
                ar_vgs[f"hand_{side}"].add([vi], 1.0, "REPLACE")
    bind_to_arm(ar_obj)

    lg_obj = mesh_objs["legs"]
    lg_vgs = {"pelvis": lg_obj.vertex_groups.new(name="pelvis")}
    for side in ("r", "l"):
        for bn in [f"thigh_{side}", f"calf_{side}", f"foot_{side}"]:
            lg_vgs[bn] = lg_obj.vertex_groups.new(name=bn)
    for vi, v in enumerate(lg_obj.data.vertices):
        side = "l" if v.co.x >= 0.0 else "r"
        z = v.co.z
        if z > 0.66:
            t = min(1.0, (z - 0.66) / 0.08)
            lg_vgs["pelvis"].add([vi], t, "REPLACE")
            lg_vgs[f"thigh_{side}"].add([vi], 1.0 - t, "REPLACE")
        elif z > 0.36:
            lg_vgs[f"thigh_{side}"].add([vi], 1.0, "REPLACE")
        elif z > 0.28:
            t = (0.36 - z) / 0.08
            lg_vgs[f"thigh_{side}"].add([vi], 1.0 - t, "REPLACE")
            lg_vgs[f"calf_{side}"].add([vi], t, "REPLACE")
        elif z > 0.095:
            lg_vgs[f"calf_{side}"].add([vi], 1.0, "REPLACE")
        else:
            t = min(1.0, (0.095 - z) / 0.04)
            lg_vgs[f"calf_{side}"].add([vi], 1.0 - t, "REPLACE")
            lg_vgs[f"foot_{side}"].add([vi], t, "REPLACE")
    bind_to_arm(lg_obj)
    return arm_obj


def render_turnaround_preview():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=28)

    world = bpy.data.worlds.new("ChibiPreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_lin((0.92, 0.94, 0.98)), 1.0)
        bg.inputs["Strength"].default_value = 0.85

    floor_mat = make_mat("PreviewFloor", (0.86, 0.88, 0.93), roughness=0.55, metallic=0.02)
    add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.10), scale=(16.0, 12.0, 0.20))

    for idx, (px, rot_deg) in enumerate([(-1.35, 12.0), (0.0, -32.0), (1.35, 168.0)]):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=GLB_OUT)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"View_{idx}", None)
        link_obj(wrap)
        for r in roots:
            r.parent = wrap
        wrap.location = (px, 0.0, 0.0)
        wrap.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        for o in imported:
            if o.type == "ARMATURE" and o.animation_data:
                for trk in o.animation_data.nla_tracks:
                    trk.mute = (trk.name != "Idle")
    bpy.context.scene.frame_set(4)

    for nm, loc, rot, energy, col in [
        ("KeyLight", (3.5, -5.5, 4.8), (math.radians(52), 0, math.radians(28)), 420.0, (1.0, 0.97, 0.93)),
        ("FillLight", (-4.5, -3.2, 3.2), (math.radians(60), 0, math.radians(-52)), 210.0, (0.85, 0.92, 1.0)),
        ("RimLight", (0.0, 4.8, 3.8), (math.radians(55), 0, math.radians(180)), 260.0, (0.95, 0.97, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 3.2
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -5.1, 1.10))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 0.88)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[CUTE_CHIBI] Saved 3-angle OptiX preview: {PREVIEW_OUT}")


def main():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    mats = create_chibi_materials()
    head_obj = build_cute_head_and_face(mats)
    hair_obj, braids_obj, tiara_obj, gem_obj = build_cute_hair_and_bow(mats)
    body_objs = build_cute_body_and_outfit(mats)

    mesh_objs = {
        "head": head_obj,
        "hair": hair_obj,
        "braids": braids_obj,
        "tiara": tiara_obj,
        "gem": gem_obj,
        "torso": body_objs["torso"],
        "cape": body_objs["cape"],
        "cape_border": body_objs.get("cape_border"),
        "arms": body_objs["arms"],
        "legs": body_objs["legs"],
    }

    arm_obj = build_chibi_armature(mesh_objs)
    rh.bake_humanoid_animations(arm_obj)

    bpy.context.scene.frame_set(0)
    gpu_utils.bake_ao_and_wire_gltf(
        list(mesh_objs.values()),
        img_name="CuteChibiHeroine_AO",
        size=1024,
        samples=16,
        distance=0.28,
        multiply_into_albedo=False,
    )

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
    )
    print(f"[CUTE_CHIBI] SUCCESSFULLY BUILT & EXPORTED: {GLB_OUT} ({os.path.getsize(GLB_OUT)} bytes)")

    if "--no-preview" not in sys.argv:
        render_turnaround_preview()


if __name__ == "__main__":
    main()
