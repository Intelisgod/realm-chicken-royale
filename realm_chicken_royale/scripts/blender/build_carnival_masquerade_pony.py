r"""
Carnival Masquerade Pony Outfit & Feather Bob Builder (Blender 5.3 OptiX)
Inspired directly by user reference photo (media_1797521550085_74bfa4ca.jpg):
  1. assets/models/custom/mount_carnival_mask.glb      — Turquoise domino masquerade mask with copper-gold
                                                         sequin border & eye-cutout rims, 18 dramatic curled
                                                         charcoal-black paper lashes, gold corner studs &
                                                         fluffy coral-pink ribbon tassels.
  2. assets/models/custom/mount_carnival_cape.glb      — 5-tier ruffled pastel rainbow carnival saddle-blanket
                                                         (lavender / mint / butter yellow / blush pink / lilac)
                                                         with handmade stitch dashes + cozy cream seat pad &
                                                         warm brass stirrups.
  3. assets/models/custom/mount_hair_carnival_bob.glb  — Fluffy dark-brown straight-cut mushroom bob bangs
                                                         framing cheeks & clearing both ears + 3 pastel-pink
                                                         carnival feather plumes rising between the ears.

MANDATORY SILENT CLI USAGE (ZERO GUI WINDOW):
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python realm_chicken_royale/scripts/blender/build_carnival_masquerade_pony.py

All preview renders are written strictly to %TEMP%/carnival_pony_previews/.
CRITICAL PBR RULE: ALWAYS passes multiply_into_albedo=False to gpu_utils.bake_ao_and_wire_gltf
so vibrant Studio Ghibli baseColorFactor colors are preserved (verified bcTex=0, nullMatPrims=0, occTex>0!).
"""

import json
import math
import os
import struct
import sys
import tempfile

import bmesh
import bpy
from mathutils import Euler, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
MOUNTS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "mounts")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "carnival_pony_previews")

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

# Exact dwarf Shetland pony body & cranium coordinates from build_ghibli_mounts.py
CRANIUM_CENTER = Vector((0.0, -1.32, 2.54))
CRANIUM_ROT = Euler((math.radians(8.0), 0.0, 0.0), "XYZ").to_matrix()
CRANIUM_RADII = Vector((0.72, 0.72, 0.65))

MUZZLE_CENTER = Vector((0.0, -1.94, 2.26))
MUZZLE_ROT = Euler((math.radians(10.0), 0.0, 0.0), "XYZ").to_matrix()
MUZZLE_RADII = Vector((0.45, 0.37, 0.30))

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


def srgb_to_lin(col):
    return tuple(c ** 2.2 for c in col)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj and obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def apply_modifiers(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def make_mat(name, base_srgb, roughness=0.62, metallic=0.04, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        r, g, b = srgb_to_lin(base_srgb)
        bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Coat Weight" in bsdf.inputs and coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat
        if emission_srgb is not None and emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
            er, eg, eb = srgb_to_lin(emission_srgb)
            bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = []
    for ring in rings:
        bm_rings.append([bm.verts.new(p) for p in ring])
    bm.verts.ensure_lookup_table()
    n_seg = len(bm_rings[0])
    for ri in range(len(bm_rings) - 1):
        r0 = bm_rings[ri]
        r1 = bm_rings[ri + 1]
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
            except ValueError:
                pass
    if closed_caps and len(bm_rings) >= 2:
        c0 = bm.verts.new(sum((Vector(p) for p in rings[0]), Vector()) / float(n_seg))
        c1 = bm.verts.new(sum((Vector(p) for p in rings[-1]), Vector()) / float(n_seg))
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            try:
                bm.faces.new((bm_rings[0][ns], bm_rings[0][s], c0))
            except ValueError:
                pass
            try:
                bm.faces.new((bm_rings[-1][s], bm_rings[-1][ns], c1))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_path_loft(name, mat, path_specs, n_seg=18, closed_caps=True):
    pts = [Vector(s[0]) for s in path_specs]
    rings = []
    for i in range(len(pts)):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()
        hint_x = Vector((1.0, 0.0, 0.0))
        if abs(tangent.dot(hint_x)) > 0.92:
            hint_x = Vector((0.0, 1.0, 0.0))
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


def add_sphere(name, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0), segs=16, rings=10, apply_loc=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=apply_loc, rotation=apply_loc, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_cylinder(name, mat, loc, radius=0.1, depth=0.1, rot=(0, 0, 0), verts=16, apply_loc=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.transform_apply(location=apply_loc, rotation=apply_loc, scale=True)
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


def build_body_fit_proxy():
    m = make_mat("_FitProxy", (0.5, 0.5, 0.5))
    body = add_path_loft("_HorseBodyFitProxy", m, PONY_BODY_SPECS, n_seg=32, closed_caps=True)
    return body


def shrinkwrap_and_solidify(obj, target, offset=0.05, thickness=0.04, bevel_w=0.008, smooth_iters=3):
    sw = obj.modifiers.new(name="Shrinkwrap", type="SHRINKWRAP")
    sw.target = target
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.wrap_mode = "OUTSIDE_SURFACE"
    sw.offset = offset
    apply_modifiers(obj)

    if smooth_iters > 0:
        sm = obj.modifiers.new(name="Smooth", type="SMOOTH")
        sm.factor = 0.42
        sm.iterations = smooth_iters
        apply_modifiers(obj)

    sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    apply_modifiers(obj)

    if bevel_w > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(40.0)
        apply_modifiers(obj)
    set_smooth(obj)


# ---------------------------------------------------------------------------
# ANALYTIC SURFACE EVALUATOR FOR PONY FRONT FACE (Cranium + Upper Muzzle)
# ---------------------------------------------------------------------------
def eval_face_surface(phi, z, offset=0.052):
    """
    Evaluate a silky-smooth point & outward normal hugging strictly outside BOTH
    Horse_Cranium and Horse_Muzzle at azimuth angle `phi` (0 = center nose,
    +phi = +X left side, -phi = -X right side) and height `z`.
    """
    # Ray origin on vertical axis through Cranium center (0, -1.32, z),
    # shooting forward-outward along dir_xy = (sin(phi), -cos(phi), 0).
    d_dir = Vector((math.sin(phi), -math.cos(phi), 0.0))
    orig = Vector((0.0, CRANIUM_CENTER.y, z))

    def _ellipsoid_hit(center, rot_m, radii):
        inv_r = rot_m.transposed()
        o_l = inv_r @ (orig - center)
        d_l = inv_r @ d_dir
        a = (d_l.x / radii.x) ** 2 + (d_l.y / radii.y) ** 2 + (d_l.z / radii.z) ** 2
        b = 2.0 * (
            (o_l.x * d_l.x) / (radii.x ** 2)
            + (o_l.y * d_l.y) / (radii.y ** 2)
            + (o_l.z * d_l.z) / (radii.z ** 2)
        )
        c = (o_l.x / radii.x) ** 2 + (o_l.y / radii.y) ** 2 + (o_l.z / radii.z) ** 2 - 1.0
        disc = b * b - 4.0 * a * c
        if disc < 0.0 or a < 1e-8:
            return None
        t = (-b + math.sqrt(disc)) / (2.0 * a)
        return t if t > 0.0 else None

    t_c = _ellipsoid_hit(CRANIUM_CENTER, CRANIUM_ROT, CRANIUM_RADII)
    if t_c is None:
        t_c = 0.62
    # C2-smooth snug nose-bridge contour gliding gently over the top of the snout
    # (sleek & form-fitting — zero duckbill visor protrusion!)
    tz = max(0.0, min(1.0, (2.62 - z) / 0.26))
    smooth_z = tz * tz * (3.0 - 2.0 * tz)
    muzzle_ridge = 0.118 * smooth_z * math.exp(-((phi / 0.52) ** 2))
    t_hit = t_c + muzzle_ridge

    p = orig + d_dir * (t_hit + offset)

    # Approximate smooth outward normal
    n_xy = Vector((math.sin(phi), -math.cos(phi), (z - CRANIUM_CENTER.z) * 0.56)).normalized()
    return p, n_xy


# ---------------------------------------------------------------------------
# 1. CARNIVAL MASQUERADE MASK (mount_carnival_mask.glb)
# ---------------------------------------------------------------------------
def build_carnival_mask():
    """
    Turquoise domino masquerade mask with open oval eye cutouts, shimmering
    copper-gold beaded sequin rims, 18 dramatic curled black paper-strip lashes,
    gold side studs & fluffy coral-pink hanging tassels!
    """
    m_mask = make_mat("Carnival_TurquoiseMask", (0.20, 0.78, 0.80), roughness=0.40, metallic=0.06, coat=0.18)
    m_sequin = make_mat("Carnival_CopperSequin", (0.88, 0.58, 0.28), roughness=0.22, metallic=0.82, coat=0.35)
    m_lash = make_mat("Carnival_BlackLashes", (0.13, 0.11, 0.12), roughness=0.52, metallic=0.05)
    m_tassel = make_mat("Carnival_PinkTassel", (0.98, 0.58, 0.63), roughness=0.58, metallic=0.02)
    m_tassel_hi = make_mat("Carnival_PinkTasselHi", (1.00, 0.72, 0.76), roughness=0.54, metallic=0.02)

    objs = []

    # Eye centers in (phi, z) space:
    # Horse_EyeW is at (±0.43, -1.86, 2.56) -> atan2(0.43, 1.86 - 1.32) = atan2(0.43, 0.54) = 0.672 rad!
    EYE_PHI = 0.672
    EYE_Z = 2.562
    EYE_RX = 0.245  # generous inner phi half-width (keeps entire sparkling eye open!)
    EYE_RZ = 0.172  # generous inner Z half-height

    def _outer_band_pt(side, ang):
        """
        Sleek cat-eye domino mask outer perimeter in (phi, z) space.
        Compact upper arch sits right below the fluffy bangs so curled paper lashes
        project cleanly IN FRONT of the hair with zero clipping!
        """
        ca = math.cos(ang)
        sa = math.sin(ang)
        du = -ca * 0.38
        dz = sa * 0.235
        # Pointed cat-eye flare at outer-upper corner (ang ~ 0.85*pi)
        wing = math.exp(-(((ang - math.pi * 0.85) / 0.48) ** 2))
        du += wing * 0.14
        dz += wing * 0.068
        # Soft nose bridge dip toward center (ang near 0)
        if ca > 0.35:
            t_in = (ca - 0.35) / 0.65
            dz *= (1.0 - 0.36 * (t_in ** 1.35))
            du = -(EYE_PHI) * (t_in ** 0.85) + du * (1.0 - t_in ** 0.85)
        # Gentle lower cheek wing dip for tassel stud mount (ang ~ 1.24*pi)
        cheek = math.exp(-(((ang - math.pi * 1.24) / 0.44) ** 2))
        du += cheek * 0.07
        dz -= cheek * 0.045
        phi = side * max(0.0, EYE_PHI + du)
        z = EYE_Z + dz
        return phi, z

    def _inner_eye_pt(side, ang):
        """Smooth oval eye cutout rim around Horse_EyeW."""
        ca = math.cos(ang)
        sa = math.sin(ang)
        # Subtle almond cat-eye shape
        phi = side * (EYE_PHI - ca * EYE_RX)
        z = EYE_Z + sa * EYE_RZ + 0.014 * max(0.0, -ca) * sa
        return phi, z

    # Build thick solid turquoise domino mask (both halves + central nose bridge)
    # Using pure closed quad topology: inner eye loop <-> outer rim loop, front & back thickness!
    n_ang = 36
    mask_thick = 0.036
    base_off = 0.056

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        mesh = bpy.data.meshes.new(f"CarnivalMask_{tag}_Mesh")
        obj = bpy.data.objects.new(f"CarnivalMask_{tag}", mesh)
        link_obj(obj)
        bm = bmesh.new()

        inner_f, inner_b = [], []
        outer_f, outer_b = [], []
        mid_f, mid_b = [], []

        for i in range(n_ang):
            ang = (i / float(n_ang)) * math.tau
            pi_i, zi_i = _inner_eye_pt(side, ang)
            pi_o, zi_o = _outer_band_pt(side, ang)
            pi_m = 0.5 * (pi_i + pi_o)
            zi_m = 0.5 * (zi_i + zi_o)

            p_i, n_i = eval_face_surface(pi_i, zi_i, offset=base_off)
            p_m, n_m = eval_face_surface(pi_m, zi_m, offset=base_off + 0.008)
            p_o, n_o = eval_face_surface(pi_o, zi_o, offset=base_off)

            inner_b.append(bm.verts.new(p_i))
            inner_f.append(bm.verts.new(p_i + n_i * mask_thick))
            mid_b.append(bm.verts.new(p_m))
            mid_f.append(bm.verts.new(p_m + n_m * (mask_thick + 0.006)))
            outer_b.append(bm.verts.new(p_o))
            outer_f.append(bm.verts.new(p_o + n_o * mask_thick))

        bm.verts.ensure_lookup_table()
        for i in range(n_ang):
            ni = (i + 1) % n_ang
            # Front face (2 radial strips for smooth curved shading)
            bm.faces.new((inner_f[i], mid_f[i], mid_f[ni], inner_f[ni]))
            bm.faces.new((mid_f[i], outer_f[i], outer_f[ni], mid_f[ni]))
            # Back face
            bm.faces.new((inner_b[ni], mid_b[ni], mid_b[i], inner_b[i]))
            bm.faces.new((mid_b[ni], outer_b[ni], outer_b[i], mid_b[i]))
            # Inner eye wall & outer perimeter wall
            bm.faces.new((inner_b[i], inner_f[i], inner_f[ni], inner_b[ni]))
            bm.faces.new((outer_f[i], outer_b[i], outer_b[ni], outer_f[ni]))

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(m_mask)
        set_smooth(obj)
        objs.append(obj)

    # Smooth turquoise nose bridge cap joining Left & Right domino rings seamlessly across phi=0!
    # Built explicitly from front & back offset surfaces (identical normal/thickness to L/R halves, zero seam ridge!)
    bm_br = bmesh.new()
    br_mesh = bpy.data.meshes.new("CarnivalMask_Bridge_Mesh")
    bridge = bpy.data.objects.new("CarnivalMask_Bridge", br_mesh)
    link_obj(bridge)
    bu_n, bv_n = 12, 8
    br_f, br_b = [], []
    for iu in range(bu_n + 1):
        u = iu / float(bu_n)
        phi = (u - 0.5) * 0.48
        z_bot = 2.470 + 0.042 * ((u - 0.5) * 2.0) ** 2
        z_top = 2.660 + 0.038 * ((u - 0.5) * 2.0) ** 2
        row_f, row_b = [], []
        for iv in range(bv_n + 1):
            v = iv / float(bv_n)
            z = z_bot + v * (z_top - z_bot)
            p, n = eval_face_surface(phi, z, offset=base_off - 0.001)
            row_b.append(bm_br.verts.new(p))
            row_f.append(bm_br.verts.new(p + n * (mask_thick + 0.0035)))
        br_b.append(row_b)
        br_f.append(row_f)
    bm_br.verts.ensure_lookup_table()
    for iu in range(bu_n):
        for iv in range(bv_n):
            bm_br.faces.new((br_f[iu][iv], br_f[iu + 1][iv], br_f[iu + 1][iv + 1], br_f[iu][iv + 1]))
            bm_br.faces.new((br_b[iu + 1][iv], br_b[iu][iv], br_b[iu][iv + 1], br_b[iu + 1][iv + 1]))
    for iu in range(bu_n):
        bm_br.faces.new((br_b[iu][0], br_b[iu + 1][0], br_f[iu + 1][0], br_f[iu][0]))
        bm_br.faces.new((br_f[iu][bv_n], br_f[iu + 1][bv_n], br_b[iu + 1][bv_n], br_b[iu][bv_n]))
    bmesh.ops.recalc_face_normals(bm_br, faces=bm_br.faces)
    bm_br.to_mesh(br_mesh)
    bm_br.free()
    bridge.data.materials.append(m_mask)
    set_smooth(bridge)
    objs.append(bridge)

    # Shimmering Copper-Gold Beaded Sequin Rims along BOTH outer contour & eye cutouts!
    seq_objs = []
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Eye cutout sequin ring (18 overlapping discs per eye)
        n_eye_seq = 18
        for k in range(n_eye_seq):
            ang = (k / float(n_eye_seq)) * math.tau
            phi, z = _inner_eye_pt(side, ang)
            phi_o, z_o = _outer_band_pt(side, ang)
            phi_s = phi + (phi_o - phi) * 0.14
            z_s = z + (z_o - z) * 0.14
            p, n = eval_face_surface(phi_s, z_s, offset=base_off + mask_thick + 0.012)
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(n)
            seq_objs.append(
                add_cylinder(
                    f"SeqEye_{tag}_{k}",
                    m_sequin,
                    p,
                    radius=0.035,
                    depth=0.018,
                    rot=q.to_euler("XYZ"),
                    verts=12,
                )
            )

        # Outer mask perimeter sequin border (skip inner vertical nose seam so bridge stays smooth!)
        n_out_seq = 24
        for k in range(n_out_seq):
            ang = (k / float(n_out_seq)) * math.tau
            phi, z = _outer_band_pt(side, ang)
            if abs(phi) < 0.22:
                continue  # center bridge top & bottom sequins placed cleanly below!
            phi_i, z_i = _inner_eye_pt(side, ang)
            phi_s = phi + (phi_i - phi) * 0.12
            z_s = z + (z_i - z) * 0.12
            p, n = eval_face_surface(phi_s, z_s, offset=base_off + mask_thick + 0.012)
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(n)
            seq_objs.append(
                add_cylinder(
                    f"SeqOut_{tag}_{k}",
                    m_sequin,
                    p,
                    radius=0.036,
                    depth=0.019,
                    rot=q.to_euler("XYZ"),
                    verts=12,
                )
            )
    # Clean continuous top & bottom bridge sequin border (sitting proudly outside mask surface!)
    for z_base, z_curve, nm in [(2.665, 0.036, "Top"), (2.465, 0.040, "Bot")]:
        for du_b in (-0.21, -0.105, 0.0, 0.105, 0.21):
            t_b = du_b / 0.29
            zb = z_base + z_curve * (t_b * t_b)
            p, n = eval_face_surface(du_b, zb, offset=base_off + mask_thick + 0.015)
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(n)
            seq_objs.append(add_cylinder(f"SeqBridge_{nm}_{du_b:.3f}", m_sequin, p, radius=0.036, depth=0.019, rot=q.to_euler("XYZ"), verts=12))

    objs.append(join_objects(seq_objs, "CarnivalMask_CopperSequins"))

    # Dramatic Curled Charcoal-Black Cut-Paper Eyelashes (8 curved ribbon strips per eye!)
    # Rooted DIRECTLY on the upper-outer turquoise mask rim, springing FORWARD (-Y) & OUTWARD (±X)
    # strictly IN FRONT of the brown bangs and curling upward into a playful scalloped paper flutter!
    lash_objs = []
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        n_lashes = 8
        for li in range(n_lashes):
            frac = li / float(n_lashes - 1)  # 0 = inner-upper brow arch, 1 = outer cat-eye wingtip
            ang = math.pi * (0.38 + frac * 0.56)
            phi_b, z_b = _outer_band_pt(side, ang)
            # Root right on the upper turquoise mask face, proudly outside the bangs!
            p0, n0 = eval_face_surface(phi_b, z_b - 0.012, offset=base_off + mask_thick + 0.014)

            # Tangent along mask rim so the flat width of each paper strip lies naturally along the brow!
            phi_b2, z_b2 = _outer_band_pt(side, ang + 0.05)
            p_next, _ = eval_face_surface(phi_b2, z_b2 - 0.012, offset=base_off + mask_thick + 0.014)
            rim_tan = (p_next - p0).normalized()

            # Stage 1: spring strongly FORWARD (-Y) & OUTWARD (±X) so lashes NEVER touch/pierce the brown bangs!
            fwd_dir = (n0 * 0.78 + Vector((side * (0.28 + 0.56 * frac), -0.52, 0.16))).normalized()
            # Stage 2: curl playfully UPWARD & OUTWARD like hand-curled black construction paper!
            curl_dir = Vector((side * (0.34 + 0.50 * frac), -0.34, 0.88)).normalized()

            lash_len = 0.22 + 0.13 * math.sin(frac * math.pi * 0.80 + 0.24)
            rings = []
            for s_i in range(9):
                t = s_i / 8.0
                # Smooth J-curl in front of the bangs: forward-out first, then sweeping up & flaring out!
                pt = (
                    p0
                    + fwd_dir * (math.sin(t * math.pi * 0.56) * lash_len * 0.72)
                    + curl_dir * ((t ** 1.68) * lash_len * 0.76)
                )
                w = (0.044 + 0.010 * (1.0 - abs(frac - 0.55))) * (1.0 - 0.72 * (t ** 1.45))
                th = 0.011 * (1.0 - 0.35 * t)
                t_dir = (
                    fwd_dir * (math.cos(t * math.pi * 0.56) * math.pi * 0.56 * 0.72)
                    + curl_dir * (1.68 * (max(0.05, t) ** 0.68) * 0.76)
                ).normalized()
                # Keep flat paper ribbon facing outward/front!
                side_vec = rim_tan - t_dir * rim_tan.dot(t_dir)
                if side_vec.length_squared < 1e-5:
                    side_vec = Vector((0.0, 0.0, 1.0)).cross(t_dir)
                side_vec.normalize()
                n_rib = side_vec.cross(t_dir).normalized()
                rings.append([
                    pt - side_vec * w - n_rib * th,
                    pt + side_vec * w - n_rib * th,
                    pt + side_vec * (w * 0.94) + n_rib * th,
                    pt - side_vec * (w * 0.94) + n_rib * th,
                ])
            lash_objs.append(add_loft_tube(f"CarnivalLash_{tag}_{li}", m_lash, rings, closed_caps=True))
    objs.append(join_objects(lash_objs, "CarnivalMask_BlackLashes"))

    # Gold Side Stud Buttons & Fluffy Coral-Pink Hanging Tassels on Left & Right Cheeks!
    tassel_objs = []
    tassel_hi_objs = []
    stud_objs = []
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Lower-outer corner of mask right beside the fuzzy cheeks (ang = 1.24*pi)
        phi_t, z_t = _outer_band_pt(side, math.pi * 1.24)
        p_stud, n_stud = eval_face_surface(phi_t, z_t, offset=base_off + mask_thick + 0.016)
        q_s = Vector((0.0, 0.0, 1.0)).rotation_difference(n_stud)
        stud_objs.append(
            add_cylinder(f"TasselStud_{tag}", m_sequin, p_stud, radius=0.068, depth=0.030, rot=q_s.to_euler("XYZ"), verts=18)
        )
        # Small gold tassel cap collar just below the stud
        cap_c = p_stud + Vector((side * 0.012, -0.010, -0.058))
        stud_objs.append(add_sphere(f"TasselCap_{tag}", m_sequin, cap_c, scale=(0.044, 0.044, 0.036), segs=12, rings=8))

        # 11 lush fluted coral-pink tissue-paper tassel strips flaring downward cleanly!
        n_strips = 11
        for si in range(n_strips):
            az = (si / float(n_strips)) * math.tau
            is_hi = (si % 2 == 1)
            s_mat = m_tassel_hi if is_hi else m_tassel
            # Slight outward bias away from cheek so tassels never clip into muzzle/cheeks!
            rad_x = math.cos(az) * 0.105 + side * 0.065
            rad_y = math.sin(az) * 0.085 - 0.038
            drop_len = 0.44 + 0.055 * math.sin(si * 2.1)
            rings = []
            for k in range(7):
                t = k / 6.0
                flare = (t ** 1.18)
                px = cap_c.x + rad_x * flare + side * 0.025 * math.sin(t * math.pi)
                py = cap_c.y + rad_y * flare - 0.022 * (t ** 1.4)
                pz = cap_c.z - 0.015 - drop_len * t
                w = 0.024 + 0.022 * t
                th = 0.008
                tan = Vector((-math.sin(az), math.cos(az), 0.0)).normalized()
                nrm = Vector((math.cos(az), math.sin(az), 0.0)).normalized()
                rings.append([
                    Vector((px, py, pz)) - tan * w - nrm * th,
                    Vector((px, py, pz)) + tan * w - nrm * th,
                    Vector((px, py, pz)) + tan * w + nrm * th,
                    Vector((px, py, pz)) - tan * w + nrm * th,
                ])
            tobj = add_loft_tube(f"PinkTassel_{tag}_{si}", s_mat, rings, closed_caps=True)
            if is_hi:
                tassel_hi_objs.append(tobj)
            else:
                tassel_objs.append(tobj)

    objs.append(join_objects(stud_objs, "CarnivalMask_GoldStuds"))
    objs.append(join_objects(tassel_objs, "CarnivalMask_PinkTassels"))
    objs.append(join_objects(tassel_hi_objs, "CarnivalMask_PinkTasselsHi"))
    return objs


# ---------------------------------------------------------------------------
# 2. PASTEL RAINBOW RUFFLED CARNIVAL CAPE / SADDLE (mount_carnival_cape.glb)
# ---------------------------------------------------------------------------
def build_carnival_cape(body_proxy):
    """
    5-tier pastel rainbow ruffled carnival skirt-blanket draped across the
    dwarf pony's plump back & flanks + cozy cream seat pad & warm brass stirrups!
    """
    m_lav = make_mat("Carnival_RuffleLavender", (0.82, 0.76, 0.96), roughness=0.68)
    m_mint = make_mat("Carnival_RuffleMint", (0.71, 0.92, 0.81), roughness=0.68)
    m_yel = make_mat("Carnival_RuffleYellow", (0.98, 0.94, 0.64), roughness=0.68)
    m_pink = make_mat("Carnival_RufflePink", (0.98, 0.72, 0.78), roughness=0.68)
    m_lilac = make_mat("Carnival_RuffleLilac", (0.77, 0.73, 0.93), roughness=0.68)
    m_stitch = make_mat("Carnival_StitchAccent", (0.58, 0.42, 0.56), roughness=0.60)
    m_seat = make_mat("Carnival_CreamSeat", (0.97, 0.93, 0.86), roughness=0.58)
    m_brass = make_mat("Carnival_WarmBrass", (0.92, 0.74, 0.34), roughness=0.28, metallic=0.68)
    m_strap = make_mat("Carnival_SoftTanStrap", (0.64, 0.44, 0.28), roughness=0.62)

    objs = []

    # Base pastel lavender back blanket hugging the spine cleanly (prevents any gap under ruffles!)
    def base_blanket_fn(u, v):
        y = -0.58 + u * 1.38
        ang = (v - 0.5) * math.pi * 1.12
        rx = 0.81 + 0.03 * math.sin(u * math.pi)
        rz = 0.73 + 0.03 * math.sin(u * math.pi)
        zc = 1.52 + 0.04 * (u ** 1.2)
        return (math.sin(ang) * rx, y, zc + math.cos(ang) * rz)

    blanket = add_grid_surface("CarnivalCape_BaseBlanket", m_lav, 20, 26, base_blanket_fn)
    shrinkwrap_and_solidify(blanket, body_proxy, offset=0.052, thickness=0.036, bevel_w=0.010, smooth_iters=4)
    objs.append(blanket)

    # 5 Overlapping Pastel Rainbow Scalloped Ruffle Tiers on BOTH flanks!
    # Tiers step downward from top spine toward lower-mid barrel (staying safely above stubby legs!)
    tier_specs = [
        ("Tier1_Lavender", m_lav, 22.0, 48.0, 0.118, 0.044, 10.0, 0.0),
        ("Tier2_Mint", m_mint, 40.0, 66.0, 0.106, 0.046, 11.0, 0.55),
        ("Tier3_Yellow", m_yel, 58.0, 82.0, 0.096, 0.048, 12.0, 1.10),
        ("Tier4_Pink", m_pink, 74.0, 96.0, 0.088, 0.050, 13.0, 1.65),
        ("Tier5_Lilac", m_lilac, 88.0, 108.0, 0.080, 0.048, 14.0, 2.20),
    ]

    stitch_objs = []
    for t_name, t_mat, deg_top, deg_bot, rad_off, wave_amp, n_waves, phase in tier_specs:
        for side in (-1.0, 1.0):
            tag = "L" if side > 0 else "R"

            def ruffle_fn(u, v, s=side, dt=deg_top, db=deg_bot, ro=rad_off, wa=wave_amp, nw=n_waves, ph=phase):
                # u = 0..1 front-to-back along flanks, v = 0..1 top seam -> scalloped ruffled bottom edge!
                y = -0.60 + u * 1.44
                # Gently curl back edge slightly upward around rump so tail remains 100% free!
                rump_lift = 10.0 * (max(0.0, (u - 0.72) / 0.28) ** 1.6)
                ang_deg = (dt + v * (db - dt)) - rump_lift
                ang = s * math.radians(ang_deg)

                # Plump barrel envelope + soft gathered pleat ripples flaring at the bottom hem (v -> 1)!
                pleat = math.sin(u * math.tau * nw + ph) * wa * (v ** 1.35)
                scallop_z = -0.022 * abs(math.sin(u * math.pi * nw + ph)) * (v ** 1.6)
                rx = 0.81 + ro + pleat + 0.045 * (v ** 1.4)
                rz = 0.73 + ro * 0.85 + 0.025 * math.sin(u * math.pi)
                zc = 1.52 + 0.03 * (u ** 1.2)
                px = math.sin(ang) * rx
                pz = zc + math.cos(ang) * rz + scallop_z
                return (px, y, pz)

            rf = add_grid_surface(f"CarnivalCape_{t_name}_{tag}", t_mat, 38, 6, ruffle_fn)
            sol = rf.modifiers.new(name="Solidify", type="SOLIDIFY")
            sol.thickness = 0.028
            sol.offset = 1.0
            apply_modifiers(rf)
            set_smooth(rf)
            objs.append(rf)

            # Cute handmade running-stitch dashes along tiers 3, 4, 5 (just like the photo!)
            if t_name in ("Tier3_Yellow", "Tier4_Pink", "Tier5_Lilac"):
                for sk in range(9):
                    su = 0.08 + (sk / 8.0) * 0.84
                    p_st = Vector(ruffle_fn(su, 0.82)) + Vector((side * 0.024, 0.0, 0.008))
                    stitch_objs.append(
                        add_sphere(
                            f"Stitch_{t_name}_{tag}_{sk}",
                            m_stitch,
                            p_st,
                            scale=(0.012, 0.034, 0.011),
                            segs=8,
                            rings=6,
                        )
                    )

    if stitch_objs:
        objs.append(join_objects(stitch_objs, "CarnivalCape_HandmadeStitches"))

    # Cozy Cream Quilted Rider Seat Cushion on top spine (matches mount_saddle height cleanly!)
    def seat_fn(u, v):
        y = -0.38 + u * 0.76
        ang = (v - 0.5) * math.pi * 0.56
        center_mask = math.cos((v - 0.5) * math.pi)
        pommel_lift = 0.14 * ((1.0 - min(1.0, u * 3.0)) ** 1.6) * max(0.0, center_mask)
        cantle_lift = 0.16 * (max(0.0, (u - 0.58) / 0.42) ** 1.5) * max(0.0, center_mask)
        return (math.sin(ang) * 0.80, y, 1.59 + math.cos(ang) * 0.68 + pommel_lift + cantle_lift)

    seat = add_grid_surface("CarnivalCape_CreamSeat", m_seat, 14, 16, seat_fn)
    sol = seat.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.070
    sol.offset = 1.0
    apply_modifiers(seat)
    bev = seat.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = 0.016
    bev.segments = 2
    apply_modifiers(seat)
    set_smooth(seat)
    objs.append(seat)

    # Subtle cream/tan belly girth strap + warm brass stirrups tucked cleanly!
    girth_rings = []
    for g_i in range(28):
        ang = (g_i / 28.0) * math.tau
        gx = math.sin(ang) * 0.83
        gz = 1.50 + math.cos(ang) * 0.765
        nx, nz = math.sin(ang), math.cos(ang)
        girth_rings.append([
            Vector((gx + nx * 0.020 * math.sin(a), -0.06 + 0.052 * math.cos(a), gz + nz * 0.020 * math.sin(a)))
            for a in [s / 8.0 * math.tau for s in range(8)]
        ])
    girth_rings.append(girth_rings[0])
    objs.append(add_loft_tube("CarnivalCape_GirthStrap", m_strap, girth_rings, closed_caps=False))

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        # Tucked cleanly INSIDE/UNDER the ruffled rainbow skirt so zero leather pokes through yellow/pink pleats!
        strap_rings = []
        for k in range(7):
            frac = k / 6.0
            sx = side * (0.84 + 0.03 * (frac ** 1.5))
            sy = -0.06
            sz = 1.62 - frac * 0.74
            strap_rings.append([
                Vector((sx - 0.014, sy - 0.028, sz)),
                Vector((sx + 0.014, sy - 0.028, sz)),
                Vector((sx + 0.014, sy + 0.028, sz)),
                Vector((sx - 0.014, sy + 0.028, sz)),
            ])
        objs.append(add_loft_tube(f"CarnivalStirrupStrap_{tag}", m_strap, strap_rings))

        stir_rings = []
        bx, by, bz = side * 0.87, -0.06, 0.82
        pts = [(0.0, 0.11), (0.07, 0.075), (0.095, -0.02), (0.085, -0.09), (0.0, -0.10), (-0.085, -0.09), (-0.095, -0.02), (-0.07, 0.075), (0.0, 0.11)]
        for py_off, pz_off in pts:
            stir_rings.append([
                Vector((bx + math.cos(a) * 0.018, by + py_off + math.sin(a) * 0.012, bz + pz_off + math.sin(a) * 0.018))
                for a in [s / 8.0 * math.tau for s in range(8)]
            ])
        objs.append(add_loft_tube(f"CarnivalStirrupBrass_{tag}", m_brass, stir_rings, closed_caps=False))

    return objs


# ---------------------------------------------------------------------------
# 3. CARNIVAL BOB HAIR + FLUFFY PINK FEATHER PLUME (mount_hair_carnival_bob.glb)
# ---------------------------------------------------------------------------
def build_carnival_bob_hair():
    """
    Fluffy straight-cut dark-brown mushroom bob framing the pony's forehead right
    above the curled black lashes, clearing both cute chestnut ears cleanly, plus
    3 pastel-pink fluffy carnival feather plumes rising between the ears!
    """
    # Material "Hair" follows mount skin's mane_tint (dark brown on carnival_masquerade_pony!)
    # Materials "CarnivalPlume_*" stay vibrant pastel pink on EVERY mount skin!
    m_hair = make_mat("Hair", (0.28, 0.18, 0.13), roughness=0.66)
    m_plume = make_mat("CarnivalPlume_Pink", (0.98, 0.58, 0.74), roughness=0.60, coat=0.06)
    m_plume_hi = make_mat("CarnivalPlume_LightPink", (1.00, 0.78, 0.87), roughness=0.56, coat=0.08)
    m_quill = make_mat("CarnivalPlume_Quill", (0.98, 0.88, 0.90), roughness=0.45)

    objs = []

    # 1. Fluffy Straight-Cut Bob Cranial Shell (flares outward on cheeks to frame the turquoise mask!)
    mesh = bpy.data.meshes.new("CarnivalBob_Shell_Mesh")
    obj = bpy.data.objects.new("CarnivalBob_Shell", mesh)
    link_obj(obj)
    bm = bmesh.new()

    u_steps = 18
    v_steps = 44
    r_pad = 0.052
    thickness = 0.072

    def _eval_bob_pt(u, a, is_outer):
        sa = math.sin(a)
        ca = math.cos(a)
        # Straight-cut fluffy bangs clear the ENTIRE turquoise mask & upper copper sequins
        # across |phi| < 1.05 (ca > 0.48 -> theta ~ 55..60 deg), then sweep lushly down BEHIND
        # the outer cat-eye wingtips & pink tassels!
        if ca >= 0.45:
            t_f = (ca - 0.45) / 0.55
            th_max_deg = 62.0 + (54.0 - 62.0) * (t_f ** 0.9)
        elif ca >= 0.0:
            t_s = ca / 0.45
            s_sm = t_s * t_s * (3.0 - 2.0 * t_s)
            th_max_deg = 110.0 + (62.0 - 110.0) * s_sm
        else:
            th_max_deg = 110.0 + (128.0 - 110.0) * ((-ca) ** 1.15)

        theta = u * math.radians(th_max_deg)
        st = math.sin(theta)
        ct = math.cos(theta)
        ux = st * sa
        uy = -st * ca
        uz = ct

        p_base = CRANIUM_CENTER + (CRANIUM_ROT @ Vector((CRANIUM_RADII.x * ux, CRANIUM_RADII.y * uy, CRANIUM_RADII.z * uz)))

        # Generous ear pockets so BOTH perky chestnut ears (±0.40..0.51, -1.24, 2.98..3.56) poke cleanly out!
        d_ear = min(
            math.hypot(p_base.x - 0.41, p_base.y + 1.24),
            math.hypot(p_base.x + 0.41, p_base.y + 1.24),
        )
        ear_atten = 1.0
        if uz > 0.42 and d_ear < 0.25:
            ear_atten = 0.28 + 0.72 * (d_ear / 0.25)

        # Keep front bangs sleek (clearing curled paper lashes 100%), flare lushly on sides & nape!
        front_suppress = 1.0 - 0.85 * (max(0.0, ca) ** 0.85)
        side_weight = (abs(sa) ** 1.20)
        bob_flare = 0.120 * (u ** 1.40) * (0.35 + 0.75 * side_weight) * front_suppress
        # Crisp brushed-hair longitudinal grooves so the bob reads as soft fluffy pony hair (never a smooth bowl!)
        strand_ripple = (0.022 * math.sin(a * 28.0) + 0.011 * math.cos(a * 56.0)) * (u ** 1.10)

        nrm = (CRANIUM_ROT @ Vector((ux / CRANIUM_RADII.x, uy / CRANIUM_RADII.y, uz / CRANIUM_RADII.z))).normalized()
        if is_outer:
            pt = p_base + nrm * ((r_pad * 0.88 + thickness * 0.68) * ear_atten + bob_flare + strand_ripple)
        else:
            pt = p_base + nrm * (r_pad * 0.75 * ear_atten + bob_flare * 0.20)
        return pt

    outer_grid = []
    inner_grid = []
    for iu in range(u_steps + 1):
        u = iu / float(u_steps)
        o_row = []
        i_row = []
        for iv in range(v_steps):
            a = (iv / float(v_steps)) * math.tau
            o_row.append(bm.verts.new(_eval_bob_pt(u, a, True)))
            i_row.append(bm.verts.new(_eval_bob_pt(u, a, False)))
        outer_grid.append(o_row)
        inner_grid.append(i_row)

    bm.verts.ensure_lookup_table()
    for iu in range(u_steps):
        for iv in range(v_steps):
            niv = (iv + 1) % v_steps
            bm.faces.new((outer_grid[iu][iv], outer_grid[iu + 1][iv], outer_grid[iu + 1][niv], outer_grid[iu][niv]))
            bm.faces.new((inner_grid[iu][niv], inner_grid[iu + 1][niv], inner_grid[iu + 1][iv], inner_grid[iu][iv]))
    for iv in range(v_steps):
        niv = (iv + 1) % v_steps
        bm.faces.new((outer_grid[u_steps][iv], inner_grid[u_steps][iv], inner_grid[u_steps][niv], outer_grid[u_steps][niv]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(m_hair)
    set_smooth(obj)
    objs.append(obj)

    # 2. Lush Layered Brushed Bang Strands draped smoothly OVER the front brow of the bob shell
    # (soft feathery straight-cut Ghibli fringe right above the mask — zero stubby teeth or helmet look!)
    bang_objs = []
    n_bangs = 19
    for bi in range(n_bangs):
        frac = (bi / float(n_bangs - 1) - 0.5) * 2.0  # -1..+1
        phi = frac * 0.92
        len_var = 0.022 * math.sin(bi * 2.7)
        # Straight across the center brow, gently feathering slightly longer at the temples
        edge_drop = 0.06 * (max(0.0, abs(frac) - 0.65) / 0.35) ** 1.4
        specs = []
        for k in range(6):
            t = k / 5.0
            z = 3.16 - t * (0.37 + edge_drop + len_var)
            # Ride smoothly across the outer surface of the bob cap (tucked gracefully behind the curled lashes!)
            p, n = eval_face_surface(phi, z, offset=0.076 + 0.026 * math.sin(t * math.pi * 0.72))
            r_w = (0.074 - 0.010 * abs(frac)) * (1.0 - 0.62 * (t ** 1.55))
            r_th = 0.032 * (1.0 - 0.58 * (t ** 1.45))
            specs.append((p, r_w, r_th))
        bang_objs.append(add_path_loft(f"CarnivalBang_{bi}", m_hair, specs, n_seg=10, closed_caps=True))
    objs.append(join_objects(bang_objs, "CarnivalBob_FringeTufts"))

    # 3. 3 Silky Studio Ghibli Pastel-Pink Carnival Feather Plumes rising gracefully between the pony's ears!
    # Built as true curved feather-vane blades with soft scalloped plume notches + slender quills (ZERO beaded spheres!)
    quill_objs = []
    plume_pink_objs = []
    plume_hi_objs = []
    plume_specs = [
        ("Center", 0.00, -1.24, 3.10, 0.00, 0.14, 0.74, 0.185, True),
        ("Left", 0.13, -1.23, 3.08, 0.28, 0.18, 0.66, 0.160, False),
        ("Right", -0.13, -1.23, 3.08, -0.28, 0.18, 0.66, 0.160, False),
    ]
    for p_tag, bx, by, bz, lean_x, lean_y, plen, max_w, is_hi in plume_specs:
        p_mat = m_plume_hi if is_hi else m_plume

        # Delicate central feather rachis/quill
        q_specs = []
        for k in range(8):
            t = k / 7.0
            qx = bx + lean_x * (t ** 1.15)
            qy = by + lean_y * (t ** 1.55)
            qz = bz + plen * t
            q_specs.append(((qx, qy, qz), 0.015 * (1.0 - 0.70 * t), 0.015 * (1.0 - 0.70 * t)))
        quill_objs.append(add_path_loft(f"FeatherQuill_{p_tag}", m_quill, q_specs, n_seg=8, closed_caps=True))

        # Sculpted silky feather-vane blade (curved teardrop with soft scalloped feather splits!)
        def feather_fn(u, v, x0=bx, y0=by, z0=bz, lx=lean_x, ly=lean_y, pl=plen, mw=max_w):
            # u = 0..1 base-to-tip, v = 0..1 left edge to right edge (-1..+1)
            s = (v - 0.5) * 2.0
            # Classic ostrich/carnival plume envelope: narrow at quill base, lush wide rounded top!
            base_env = (math.sin(u * math.pi) ** 0.68) * (0.65 + 0.50 * (u ** 0.55))
            # Soft feather-vane V-notches along the outer edges so it reads unmistakably as fluffy feathers!
            notch = 1.0 - 0.22 * (max(0.0, math.sin(u * math.pi * 6.5)) ** 2.4) * (abs(s) ** 1.5) * (1.0 - 0.5 * u)
            w = mw * base_env * notch
            cx = x0 + lx * (u ** 1.15)
            cy = y0 + ly * (u ** 1.55)
            cz = z0 + pl * u
            # Gently cup the feather vane & curve side axis cleanly perpendicular to lean
            roll_a = -lx * 0.75
            dx = math.cos(roll_a) * (s * w)
            dz_tilt = math.sin(roll_a) * (s * w)
            cup_y = 0.028 * (s * s) * base_env
            return (cx + dx, cy + cup_y, cz + dz_tilt)

        vane = add_grid_surface(f"FeatherVane_{p_tag}", p_mat, 24, 12, feather_fn)
        sol = vane.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol.thickness = 0.024
        sol.offset = 0.0
        apply_modifiers(vane)
        set_smooth(vane)
        if is_hi:
            plume_hi_objs.append(vane)
        else:
            plume_pink_objs.append(vane)

        # Extra layered secondary soft fluff frond behind each plume for lush 3D volume!
        def fluff_fn(u, v, x0=bx, y0=by + 0.032, z0=bz + 0.04, lx=lean_x * 1.18, ly=lean_y * 1.25, pl=plen * 0.86, mw=max_w * 0.82):
            s = (v - 0.5) * 2.0
            base_env = (math.sin(u * math.pi) ** 0.72) * (0.72 + 0.40 * u)
            notch = 1.0 - 0.28 * (max(0.0, math.cos(u * math.pi * 5.5)) ** 2.2) * (abs(s) ** 1.4)
            w = mw * base_env * notch
            cx = x0 + lx * (u ** 1.15)
            cy = y0 + ly * (u ** 1.55)
            cz = z0 + pl * u
            roll_a = -lx * 0.65
            return (cx + math.cos(roll_a) * (s * w), cy + 0.022 * (s * s), cz + math.sin(roll_a) * (s * w))

        fluff = add_grid_surface(f"FeatherFluff_{p_tag}", m_plume if is_hi else m_plume_hi, 20, 10, fluff_fn)
        sol_f = fluff.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol_f.thickness = 0.020
        sol_f.offset = 0.0
        apply_modifiers(fluff)
        set_smooth(fluff)
        if is_hi:
            plume_pink_objs.append(fluff)
        else:
            plume_hi_objs.append(fluff)

    objs.append(join_objects(quill_objs, "CarnivalBob_FeatherQuills"))
    objs.append(join_objects(plume_pink_objs, "CarnivalBob_PinkPlumes"))
    objs.append(join_objects(plume_hi_objs, "CarnivalBob_LightPinkPlumes"))
    return objs


def export_piece_glb(objs, out_path, ao_name, ao_size=512):
    mesh_objs = [o for o in objs if o is not None and o.type == "MESH"]
    gpu_utils.bake_ao_and_wire_gltf(
        mesh_objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.42,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in mesh_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mesh_objs[0]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[CARNIVAL_PONY] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def audit_glb(glb_path):
    with open(glb_path, "rb") as f:
        data = f.read()
    jlen = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20 : 20 + jlen].decode("utf-8"))
    mats = doc.get("materials", [])
    bc_tex = sum(1 for m in mats if "baseColorTexture" in m.get("pbrMetallicRoughness", {}))
    occ_tex = sum(1 for m in mats if "occlusionTexture" in m)
    null_prims = 0
    for ms in doc.get("meshes", []):
        for pr in ms.get("primitives", []):
            if "material" not in pr:
                null_prims += 1
    print(f"[AUDIT] {os.path.basename(glb_path)}: mats={len(mats)} bcTex={bc_tex} occTex={occ_tex} nullMatPrims={null_prims}")
    assert bc_tex == 0 and null_prims == 0 and occ_tex > 0, f"GLB audit failed on {glb_path}"


def render_assembled_previews():
    """Import real Horse.glb + all 3 Carnival GLBs and render 4 Cycles OptiX audit views to %TEMP%."""
    clear_scene()
    os.makedirs(PREVIEW_DIR, exist_ok=True)

    horse_glb = os.path.join(MOUNTS_DIR, "Horse.glb")
    bpy.ops.import_scene.gltf(filepath=horse_glb)
    for fn in ["mount_carnival_mask.glb", "mount_carnival_cape.glb", "mount_hair_carnival_bob.glb"]:
        bpy.ops.import_scene.gltf(filepath=os.path.join(CUSTOM_DIR, fn))

    # Warm sunlit studio backdrop
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=36, use_denoising=True)
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    scene.view_settings.view_transform = "Standard"

    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.76, 0.87, 0.78, 1.0)
        bg.inputs[1].default_value = 0.75

    # Ground disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=4.0, depth=0.06, location=(0.0, 0.0, -0.03))
    gnd = bpy.context.active_object
    gnd.data.materials.append(make_mat("StageGround", (0.78, 0.86, 0.72), roughness=0.82))

    # Key + fill + rim sun lights
    for nm, en, rot_deg, col in [
        ("KeySun", 2.8, (48, 0, -28), (1.0, 0.96, 0.88)),
        ("FillSun", 1.2, (32, 0, 145), (0.82, 0.90, 1.0)),
    ]:
        ldata = bpy.data.lights.new(nm, type="SUN")
        ldata.energy = en
        ldata.color = col
        lobj = bpy.data.objects.new(nm, ldata)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 55.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam)
    scene.camera = cam

    views = [
        ("01_front_closeup.png", Vector((0.0, -4.85, 2.75)), Vector((0.0, -1.60, 2.55))),
        ("02_three_quarter_hero.png", Vector((3.35, -4.65, 2.70)), Vector((0.0, -0.35, 1.85))),
        ("03_side_profile.png", Vector((5.10, -0.35, 2.05)), Vector((0.0, -0.35, 1.75))),
        ("04_back_rainbow_cape.png", Vector((-2.95, 4.35, 2.75)), Vector((0.0, 0.05, 1.75))),
    ]
    for fname, loc, tgt in views:
        cam.location = loc
        direction = tgt - loc
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(PREVIEW_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"[CARNIVAL_PONY] Rendered preview {scene.render.filepath}")


def main():
    # 1. Export Carnival Masquerade Mask
    clear_scene()
    mask_objs = build_carnival_mask()
    export_piece_glb(mask_objs, os.path.join(CUSTOM_DIR, "mount_carnival_mask.glb"), "MountCarnivalMask_AO", ao_size=512)

    # 2. Export Pastel Rainbow Ruffled Carnival Cape / Saddle
    clear_scene()
    proxy = build_body_fit_proxy()
    cape_objs = build_carnival_cape(proxy)
    bpy.data.objects.remove(proxy, do_unlink=True)
    export_piece_glb(cape_objs, os.path.join(CUSTOM_DIR, "mount_carnival_cape.glb"), "MountCarnivalCape_AO", ao_size=512)

    # 3. Export Fluffy Bob Hair + Pink Feather Plumes
    clear_scene()
    hair_objs = build_carnival_bob_hair()
    export_piece_glb(hair_objs, os.path.join(CUSTOM_DIR, "mount_hair_carnival_bob.glb"), "MountHairCarnivalBob_AO", ao_size=512)

    for fn in ["mount_carnival_mask.glb", "mount_carnival_cape.glb", "mount_hair_carnival_bob.glb"]:
        audit_glb(os.path.join(CUSTOM_DIR, fn))

    if "--no-preview" not in sys.argv:
        render_assembled_previews()
    print("[CARNIVAL_PONY] ALL DONE!")


if __name__ == "__main__":
    main()
