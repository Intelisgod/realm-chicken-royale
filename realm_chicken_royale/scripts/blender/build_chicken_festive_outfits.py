"""
Studio Ghibli / Chiikawa Festive & Cozy Chicken Outfits Builder (Blender 5.3.1 OptiX)

Builds all 9 Chicken Outfit GLBs under assets/models/custom/ matching the exact
egg body & BoneAttachment3D ("Body") coordinate system of chicken_royal.glb:
  1. chicken_outfit_xmas_tree.glb      (Fluffy 4-tier pine tree suit + golden star top)
  2. chicken_outfit_santa_claus.glb    (Red plush Santa suit, gold belt + floppy Santa hat & drumstick prop)
  3. chicken_outfit_winter_scarf.glb   (Forest knit winter scarf + snow gift sack + cider bottle, mixes w/ hats!)
  4. chicken_outfit_carol_cape.glb     (Crimson caroler capelet w/ white fur hem + red beret + glowing candle)
  5. chicken_outfit_snowman_buddy.glb  (Snowman plush body + striped knit scarf + mini snowman hat & carrot prop)
  6. chicken_outfit_stollen_loaf.glb   (Cozy baked Stollen pastry loaf wrap w/ cream glaze & berry bits)
  7. chicken_outfit_star_angel.glb     (Cream star onesie w/ pointed hood, angel wing tufts & blue candy cane)
  8. chicken_outfit_ugly_sweater.glb   (Red-green holiday knit sweater + round glasses + pom-pom knit beanie)
  9. chicken_outfit_reindeer_bell.glb  (Fluffy white garland collar w/ golden bow-bell + branched reindeer antlers)

Also renders a 3x3 front-3/4 studio contact sheet preview directly on the real
chicken_royal.blend mesh to %TEMP%/rcr_blender_tmp/chicken_outfits_3x3_preview.png.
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
import build_ghibli_cosmetics_weapons as gcw

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CHICKEN_BLEND = os.path.abspath(os.path.join(PROJ_ROOT, "..", "blender_source", "chicken_royal.blend"))
TMP_DIR = gpu_utils.get_temp_dir("rcr_blender_tmp")

_EXPORT_MODE = True
_LAST_BUILT_OUTFIT = None


def _begin_build():
    if _EXPORT_MODE:
        gcw.clear_scene()


def _finish_build(parts, glb_name, ao_name):
    global _LAST_BUILT_OUTFIT
    if _EXPORT_MODE:
        gcw.export_static_glb(parts, glb_name, ao_name, 512, 0.24, join_all=True)
        _LAST_BUILT_OUTFIT = None
    else:
        _LAST_BUILT_OUTFIT = gcw.join_parts(parts, ao_name + "_Prev")
    return _LAST_BUILT_OUTFIT


# ===========================================================================
# Exact chicken_royal.glb Egg Profile Helpers
# ===========================================================================
def chicken_egg_pt(t, ang, dr=0.0, dz=0.0, sx=1.0, sy=1.0):
    """Evaluates exact surface point on chicken_royal.glb egg body + outward offset."""
    t_clamped = max(0.0, min(1.0, t))
    sp = max(-0.9999, min(0.9999, 2.0 * t_clamped - 1.0))
    cp = math.sqrt(max(0.0001, 1.0 - sp * sp))
    egg_taper = 1.06 - 0.20 * t_clamped - 0.12 * (t_clamped * t_clamped)
    rx = (0.415 * cp * egg_taper) * sx + dr
    ry = (0.395 * cp * egg_taper) * sy + dr
    z = 0.14 + t_clamped * 0.99 + dz
    y_shift = -0.025 * math.sin(t_clamped * math.pi)
    x = math.cos(ang) * rx
    sin_a = math.sin(ang)
    y = sin_a * ry + y_shift
    if sin_a < 0.0:
        # Match belly forward swell (+ extra dr clearance over eyes/wattle)
        y += sin_a * (0.035 + 0.22 * max(0.0, dr)) * math.sin(t_clamped * math.pi)
    return Vector((x, y, z))


def _wrap_angle_diff(a, b):
    d = (a - b + math.pi) % math.tau - math.pi
    return d


def face_oval_ruv(ang, z, d_ang=0.78, d_z=0.258, cz=0.812):
    da = _wrap_angle_diff(ang, -math.pi * 0.5)
    dz = z - cz
    return math.hypot(da / d_ang, dz / d_z), da, dz


def wing_window_sdf(pt, include_wings=True):
    """Negative inside left/right wing sockets on ±X so wings sprout cleanly from full-body suits."""
    if not include_wings or abs(pt.x) < 0.20:
        return 1.0
    dz = abs(pt.z - 0.62) / 0.115
    dy = abs(pt.y - 0.01) / 0.125
    return (dz * dz + dy * dy) - 1.0


def build_wing_cuffs(name_prefix, mat, radius=0.036, dr_side=0.045):
    """Plush sleeve cuffs framing both wing sockets cleanly so zero raw edge shows."""
    cuffs = []
    for side, tag in [(-1.0, "L"), (1.0, "R")]:
        pts = []
        n_pts = 20
        cx = side * (0.375 + dr_side)
        cy = 0.01
        cz = 0.62
        for i in range(n_pts):
            a = (i / float(n_pts)) * math.tau
            pts.append(Vector((cx, cy + math.cos(a) * 0.125, cz + math.sin(a) * 0.115)))
        mesh = bpy.data.meshes.new(f"{name_prefix}_{tag}_Mesh")
        obj = bpy.data.objects.new(f"{name_prefix}_{tag}", mesh)
        gcw.link_obj(obj)
        bm = bmesh.new()
        n_seg = 10
        bm_rings = []
        for i in range(n_pts):
            p = pts[i]
            tang = (pts[(i + 1) % n_pts] - pts[(i - 1) % n_pts]).normalized()
            out_x = Vector((side, 0.0, 0.0))
            binrm = tang.cross(out_x).normalized()
            nrm = binrm.cross(tang).normalized()
            ring = [bm.verts.new(p + binrm * (math.cos(k * math.tau / n_seg) * radius) + nrm * (math.sin(k * math.tau / n_seg) * radius)) for k in range(n_seg)]
            bm_rings.append(ring)
        for i in range(n_pts):
            r0, r1 = bm_rings[i], bm_rings[(i + 1) % n_pts]
            for k in range(n_seg):
                kn = (k + 1) % n_seg
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(mat)
        gcw.set_smooth(obj)
        cuffs.append(obj)
    return cuffs


def build_egg_garment_shell(
    name,
    mat,
    z_min=0.25,
    z_max=0.56,
    dr_fn=None,
    flare_fn=None,
    use_face_cutout=False,
    use_wing_cutouts=False,
    segs=72,
    rings=42,
    solid_thick=0.018,
    rim_caps=True,
):
    """Builds a smooth garment shell hugging ChickenBodyMesh with snapped oval face cutout."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()

    t0 = max(0.02, (z_min - 0.14) / 0.99)
    t1 = min(0.985, (z_max - 0.14) / 0.99)
    d_ang, d_z, cz = 0.78, 0.258, 0.812

    raw_ang_t = []
    grid = []
    ruv_grid = []
    for ri in range(rings + 1):
        v_frac = ri / float(rings)
        t = t0 + (t1 - t0) * v_frac
        row_pts = []
        row_at = []
        row_r = []
        for si in range(segs):
            ang = (si / float(segs)) * math.tau
            z_cur = 0.14 + t * 0.99
            ruv, da, dz_f = face_oval_ruv(ang, z_cur, d_ang, d_z, cz)
            t_use, ang_use, v_use = t, ang, v_frac
            if use_face_cutout and ruv < 1.0 and ruv > 1e-4:
                # Snap inside boundary vertices smoothly onto the exact oval rim curve ruv = 1.0
                scale_r = 1.0 / ruv
                ang_use = -math.pi * 0.5 + da * scale_r
                z_snap = max(z_min, min(z_max, cz + dz_f * scale_r))
                t_use = max(0.02, min(0.985, (z_snap - 0.14) / 0.99))
                v_use = (t_use - t0) / max(1e-5, (t1 - t0))
            dr = dr_fn(v_use, ang_use) if dr_fn else 0.024
            fl = flare_fn(v_use, ang_use) if flare_fn else (1.0, 1.0, 0.0)
            p = chicken_egg_pt(t_use, ang_use, dr=dr, dz=fl[2], sx=fl[0], sy=fl[1])
            row_pts.append(p)
            row_at.append((t_use, ang_use))
            row_r.append(ruv)
        grid.append(row_pts)
        raw_ang_t.append(row_at)
        ruv_grid.append(row_r)

    v_grid = [[None for _ in range(segs)] for _ in range(rings + 1)]
    quads = []
    for ri in range(rings):
        for si in range(segs):
            sn = (si + 1) % segs
            if use_face_cutout:
                rs = [ruv_grid[ri][si], ruv_grid[ri][sn], ruv_grid[ri + 1][sn], ruv_grid[ri + 1][si]]
                # Skip quads completely or mostly inside the face opening
                if max(rs) <= 1.001:
                    continue
            pts_q = [grid[ri][si], grid[ri][sn], grid[ri + 1][sn], grid[ri + 1][si]]
            center = (pts_q[0] + pts_q[1] + pts_q[2] + pts_q[3]) * 0.25
            if use_wing_cutouts and wing_window_sdf(center) < 0.0:
                continue
            quads.append((ri, si, ri, sn, ri + 1, sn, ri + 1, si))

    for q in quads:
        verts_q = []
        for rr, ss in [(q[0], q[1]), (q[2], q[3]), (q[4], q[5]), (q[6], q[7])]:
            if v_grid[rr][ss] is None:
                v_grid[rr][ss] = bm.verts.new(grid[rr][ss])
            verts_q.append(v_grid[rr][ss])
        if len(set(verts_q)) < 3:
            continue
        try:
            f = bm.faces.new(verts_q)
            f.smooth = True
        except ValueError:
            pass

    if rim_caps and t1 > 0.94:
        top_verts = [v_grid[rings][si] for si in range(segs) if v_grid[rings][si] is not None]
        if len(top_verts) >= 3:
            try:
                f = bm.faces.new(top_verts)
                f.smooth = True
            except ValueError:
                pass

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)

    if solid_thick > 0.001:
        sol = obj.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = solid_thick
        sol.offset = 0.2
        sol.use_rim = True
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=sol.name)
        gcw.set_smooth(obj)
    return obj


def build_face_window_collar(name, mat, radius=0.046, z_min=0.24, z_max=1.10, dr_fn=None, flare_fn=None, n_pts=48):
    """Plush rolled collar hugging the exact snapped oval face rim (r_uv = 1.0)."""
    t0 = max(0.02, (z_min - 0.14) / 0.99)
    t1 = min(0.985, (z_max - 0.14) / 0.99)
    d_ang, d_z, cz = 0.78, 0.258, 0.812
    pts = []
    for i in range(n_pts):
        theta = (i / float(n_pts)) * math.tau
        ang = -math.pi * 0.5 + math.cos(theta) * d_ang
        z = max(z_min, min(z_max, cz + math.sin(theta) * d_z))
        t = max(0.02, min(0.985, (z - 0.14) / 0.99))
        v_frac = (t - t0) / max(1e-5, (t1 - t0))
        dr = dr_fn(v_frac, ang) if dr_fn else 0.036
        fl = flare_fn(v_frac, ang) if flare_fn else (1.0, 1.0, 0.0)
        pts.append(chicken_egg_pt(t, ang, dr=dr, dz=fl[2], sx=fl[0], sy=fl[1]))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_seg = 14
    bm_rings = []
    for i in range(n_pts):
        p = pts[i]
        p_prev = pts[(i - 1) % n_pts]
        p_next = pts[(i + 1) % n_pts]
        tang = (p_next - p_prev).normalized()
        nrm_fwd = Vector((0.0, -1.0, 0.0))
        binrm = tang.cross(nrm_fwd).normalized()
        nrm = binrm.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            ring.append(bm.verts.new(p + binrm * (math.cos(a) * radius) + nrm * (math.sin(a) * radius)))
        bm_rings.append(ring)
    for i in range(n_pts):
        r0 = bm_rings[i]
        r1 = bm_rings[(i + 1) % n_pts]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def build_body_ring_torus(name, mat, z_center, rad_tube=0.036, dr=0.028, n_u=48, z_wave=0.0, freq=6):
    """Builds a snug closed ring hugging the egg body perimeter at height z_center."""
    t = max(0.04, min(0.96, (z_center - 0.14) / 0.99))
    pts = []
    for si in range(n_u):
        ang = (si / float(n_u)) * math.tau
        dz = z_wave * math.sin(ang * freq) if z_wave != 0.0 else 0.0
        pts.append(chicken_egg_pt(t, ang, dr=dr, dz=dz))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    n_seg = 12
    bm_rings = []
    for i in range(n_u):
        p = pts[i]
        tang = (pts[(i + 1) % n_u] - pts[(i - 1) % n_u]).normalized()
        up = Vector((0.0, 0.0, 1.0))
        side = tang.cross(up).normalized()
        nrm = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            ring.append(bm.verts.new(p + side * (math.cos(a) * rad_tube) + nrm * (math.sin(a) * rad_tube)))
        bm_rings.append(ring)
    for i in range(n_u):
        r0 = bm_rings[i]
        r1 = bm_rings[(i + 1) % n_u]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    gcw.set_smooth(obj)
    return obj


def add_five_star(name, mat, loc, r_out=0.095, r_in=0.044, thick=0.042, rot_deg=(0, 0, 0)):
    """Smooth chubby 5-point cartoon star (for Xmas tree top & Star Angel hood)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gcw.link_obj(obj)
    bm = bmesh.new()
    vf = bm.verts.new((0.0, -thick * 0.5, 0.0))
    vb = bm.verts.new((0.0, thick * 0.5, 0.0))
    pts = []
    for i in range(10):
        a = math.pi * 0.5 + i * (math.tau / 10.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(bm.verts.new((math.cos(a) * r, 0.0, math.sin(a) * r)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((vf, pts[i], pts[ni]))
        bm.faces.new((vb, pts[ni], pts[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    return obj


def add_bow(name, mat, loc, scale=1.0, rot_deg=(0, 0, 0)):
    """Cute sculpted ribbon bow for scarf/cape/reindeer collar."""
    parts = [
        gcw.add_prim("sphere", name + "_Knot", mat, loc=loc, scale=(0.028 * scale, 0.024 * scale, 0.028 * scale), segments=12, ring_count=8),
        gcw.add_prim("cone", name + "_LoopL", mat, loc=(loc[0] - 0.048 * scale, loc[1], loc[2] + 0.005 * scale), rot_deg=(0, 90, 12), radius1=0.040 * scale, radius2=0.012 * scale, depth=0.088 * scale, vertices=12),
        gcw.add_prim("cone", name + "_LoopR", mat, loc=(loc[0] + 0.048 * scale, loc[1], loc[2] + 0.005 * scale), rot_deg=(0, -90, -12), radius1=0.040 * scale, radius2=0.012 * scale, depth=0.088 * scale, vertices=12),
        gcw.add_prim("cube", name + "_TailL", mat, loc=(loc[0] - 0.024 * scale, loc[1], loc[2] - 0.048 * scale), rot_deg=(0, 16, 0), scale=(0.022 * scale, 0.012 * scale, 0.070 * scale), bevel=0.003),
        gcw.add_prim("cube", name + "_TailR", mat, loc=(loc[0] + 0.024 * scale, loc[1], loc[2] - 0.048 * scale), rot_deg=(0, -16, 0), scale=(0.022 * scale, 0.012 * scale, 0.070 * scale), bevel=0.003),
    ]
    joined = gcw.join_parts(parts, name)
    if rot_deg != (0, 0, 0):
        joined.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        bpy.context.view_layer.objects.active = joined
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return joined


# ===========================================================================
# 1. chicken_outfit_xmas_tree.glb
# ===========================================================================
def build_xmas_tree():
    _begin_build()
    pine = gcw.gmat("ChTree_PineGreen", (0.24, 0.68, 0.22), roughness=0.68)
    pine_tip = gcw.gmat("ChTree_LightFringe", (0.34, 0.78, 0.26), roughness=0.64)
    star_gold = gcw.gmat("ChTree_StarGold", (1.0, 0.86, 0.24), roughness=0.24, metallic=0.35, emission_srgb=(1.0, 0.84, 0.20), emission_strength=0.9)
    bauble_red = gcw.gmat("ChTree_OrnRed", (0.94, 0.22, 0.24), roughness=0.22, coat=0.4)
    bauble_sky = gcw.gmat("ChTree_OrnSky", (0.38, 0.80, 1.0), roughness=0.22, coat=0.4)

    # Outer fluffy conical evergreen body shell wrapping egg with clean face & wing cutouts
    def dr_tree(v, ang):
        scallop = 0.018 * abs(math.sin(ang * 7.0))
        tier = (v * 3.5) % 1.0
        bough = 0.028 * (1.0 - tier)
        return 0.036 + 0.112 * (1.0 - v) + bough + scallop * (1.0 - 0.35 * v)

    shell = build_egg_garment_shell(
        "XmasTreeShell", pine,
        z_min=0.26, z_max=1.08,
        dr_fn=dr_tree, flare_fn=None,
        use_face_cutout=True, use_wing_cutouts=True,
        segs=72, rings=44, solid_thick=0.022, rim_caps=True
    )
    parts = [shell]
    parts.extend(build_wing_cuffs("TreeWingCuff", pine_tip, radius=0.036, dr_side=0.088))
    # Layered pine crown & spire topping nicely from Z=1.02..1.44 without stretching face opening!
    parts.append(gcw.add_prim("cone", "TreeSpireBase", pine, loc=(0.0, -0.02, 1.15), radius1=0.315, radius2=0.145, depth=0.22, vertices=24))
    parts.append(gcw.add_prim("cone", "TreeSpireTop", pine, loc=(0.0, -0.02, 1.32), radius1=0.225, radius2=0.018, depth=0.26, vertices=24))
    # Fluffy scalloped pine edge puffs wrapping bottom hem snugly
    parts.append(build_body_ring_torus("TreeBottomScallop", pine_tip, z_center=0.278, rad_tube=0.038, dr=0.148, n_u=56, z_wave=0.016, freq=14))
    # Smooth thick rolled pine collar framing the snapped oval face window cleanly!
    parts.append(build_face_window_collar("TreeFaceHoodTrim", pine_tip, radius=0.042, z_min=0.26, z_max=1.08, dr_fn=dr_tree, flare_fn=None))
    # Tiny festive baubles tucked neatly on side tree slopes
    for bx, by, bz, bmat in [
        (-0.36, -0.26, 0.42, bauble_red),
        (0.36, -0.24, 0.44, bauble_sky),
        (-0.26, 0.28, 0.72, bauble_sky),
        (0.28, 0.26, 0.76, bauble_red),
        (0.0, 0.24, 1.08, bauble_red),
    ]:
        parts.append(gcw.add_prim("sphere", "TreeBauble", bmat, loc=(bx, by, bz), radius=0.036, segments=12, ring_count=8))
    # Glowing 5-point yellow star perched right on top!
    parts.append(add_five_star("TreeTopStar", star_gold, loc=(0.0, -0.02, 1.47), r_out=0.105, r_in=0.048, thick=0.046))

    return _finish_build(parts, "chicken_outfit_xmas_tree.glb", "ChickenOutfitXmasTree_AO")


# ===========================================================================
# 2. chicken_outfit_santa_claus.glb
# ===========================================================================
def build_santa_claus():
    _begin_build()
    red = gcw.gmat("ChSanta_PlushRed", (0.90, 0.14, 0.16), roughness=0.58)
    white = gcw.gmat("ChSanta_FurWhite", (0.99, 0.98, 0.96), roughness=0.72)
    belt_blk = gcw.gmat("ChSanta_BeltBlack", (0.11, 0.11, 0.13), roughness=0.42)
    buckle_gold = gcw.gmat("ChSanta_BuckleGold", (1.0, 0.84, 0.24), roughness=0.22, metallic=0.82)
    meat_crisp = gcw.gmat("ChSanta_DrumstickCrispy", (0.86, 0.46, 0.18), roughness=0.45)
    bone_w = gcw.gmat("ChSanta_DrumstickBone", (0.98, 0.95, 0.88), roughness=0.52)

    parts = []
    # Red plush Santa tunic wrapping lower torso (below beak/wattle) with gentle skirt flare
    def dr_coat(v, _ang):
        return 0.032 + 0.026 * (1.0 - v)

    parts.append(build_egg_garment_shell(
        "SantaCoat", red,
        z_min=0.25, z_max=0.545,
        dr_fn=dr_coat, use_face_cutout=False, use_wing_cutouts=False,
        segs=56, rings=20, solid_thick=0.018
    ))
    # Fluffy white fur hem along bottom and white fur collar at Z=0.54 (under wattle!)
    parts.append(build_body_ring_torus("SantaBottomFur", white, z_center=0.265, rad_tube=0.038, dr=0.056))
    parts.append(build_body_ring_torus("SantaNeckFur", white, z_center=0.538, rad_tube=0.032, dr=0.038))
    # White center front placket strip down chest
    parts.append(gcw.add_prim("cube", "SantaFrontPlacket", white, loc=(0.0, -0.455, 0.405), rot_deg=(-12, 0, 0), scale=(0.056, 0.030, 0.24), bevel=0.010))
    # Snug black belt & bright gold square buckle
    parts.append(build_body_ring_torus("SantaBelt", belt_blk, z_center=0.385, rad_tube=0.026, dr=0.048))
    parts.append(gcw.add_prim("cube", "SantaBuckleTop", buckle_gold, loc=(0.0, -0.476, 0.415), scale=(0.095, 0.026, 0.016), bevel=0.004))
    parts.append(gcw.add_prim("cube", "SantaBuckleBot", buckle_gold, loc=(0.0, -0.476, 0.355), scale=(0.095, 0.026, 0.016), bevel=0.004))
    parts.append(gcw.add_prim("cube", "SantaBuckleL", buckle_gold, loc=(-0.040, -0.476, 0.385), scale=(0.016, 0.026, 0.072), bevel=0.004))
    parts.append(gcw.add_prim("cube", "SantaBuckleR", buckle_gold, loc=(0.040, -0.476, 0.385), scale=(0.016, 0.026, 0.072), bevel=0.004))

    # Plush Santa Hat perched snugly on top of chicken head (covering comb cleanly)
    parts.append(gcw.add_prim("torus", "SantaHatCuff", white, loc=(0.0, -0.02, 1.035), rot_deg=(8, 0, 0), major_radius=0.255, minor_radius=0.054, major_segments=28, minor_segments=12))
    hat_pts = [
        (0.0, -0.02, 1.055),
        (0.02, -0.01, 1.175),
        (0.09, 0.02, 1.290),
        (0.21, 0.06, 1.320),
        (0.30, 0.08, 1.235),
    ]
    hat_rads = [0.240, 0.175, 0.112, 0.062, 0.028]
    parts.append(gcw.build_loft_tube("SantaHatDropCone", red, hat_pts, hat_rads, n_seg=22, closed_caps=True))
    parts.append(gcw.add_prim("sphere", "SantaHatPomPom", white, loc=(0.315, 0.085, 1.205), radius=0.062, segments=16, ring_count=10))

    # Signature Ref Detail: Adorable cartoon holiday turkey/chicken drumstick held on right flank (+X)!
    drum_pts = [
        (0.39, -0.24, 0.56),
        (0.45, -0.27, 0.65),
        (0.49, -0.29, 0.74),
    ]
    parts.append(gcw.build_loft_tube("SantaDrumBone", bone_w, [(0.36, -0.22, 0.49), (0.39, -0.24, 0.57)], [0.020, 0.020], n_seg=10))
    parts.append(gcw.add_prim("sphere", "SantaBoneKnobA", bone_w, loc=(0.345, -0.21, 0.475), radius=0.024, segments=10, ring_count=8))
    parts.append(gcw.add_prim("sphere", "SantaBoneKnobB", bone_w, loc=(0.372, -0.228, 0.475), radius=0.024, segments=10, ring_count=8))
    parts.append(gcw.build_loft_tube("SantaDrumMeat", meat_crisp, drum_pts, [0.036, 0.072, 0.056], n_seg=14))

    return _finish_build(parts, "chicken_outfit_santa_claus.glb", "ChickenOutfitSantaClaus_AO")


# ===========================================================================
# 3. chicken_outfit_winter_scarf.glb (Compatible w/ Chicken Hats!)
# ===========================================================================
def build_winter_scarf():
    _begin_build()
    knit_grn = gcw.gmat("ChScarf_ForestKnit", (0.20, 0.42, 0.28), roughness=0.72)
    cream = gcw.gmat("ChScarf_CreamStitches", (0.96, 0.94, 0.86), roughness=0.72)
    sack_w = gcw.gmat("ChScarf_GiftSackWhite", (0.98, 0.98, 0.99), roughness=0.68)
    bottle_gl = gcw.gmat("ChScarf_WarmCider", (0.64, 0.42, 0.28), roughness=0.28, coat=0.35)
    cork = gcw.gmat("ChScarf_BottleCork", (0.76, 0.56, 0.34), roughness=0.68)
    ribbon = gcw.gmat("ChScarf_GoldCharm", (1.0, 0.86, 0.32), roughness=0.24, metallic=0.45, emission_srgb=(1.0, 0.88, 0.34), emission_strength=0.65)

    parts = []
    # Cozy thick knitted collar hugging upper belly below wattle
    parts.append(build_body_ring_torus("WinterScarfLoop", knit_grn, z_center=0.515, rad_tube=0.044, dr=0.036, n_u=48))
    # Knit cream embroidery dots around the scarf
    for i in range(14):
        ang = (i / 14.0) * math.tau
        pt = chicken_egg_pt(0.38, ang, dr=0.076)
        parts.append(gcw.add_prim("sphere", f"ScarfStitch_{i}", cream, loc=(pt.x, pt.y, pt.z), radius=0.011, segments=8, ring_count=6))
    # Trailing front-left scarf drape & fringed ends
    parts.append(gcw.add_prim("cube", "WinterScarfDrape", knit_grn, loc=(-0.19, -0.39, 0.405), rot_deg=(-18, 12, -16), scale=(0.105, 0.042, 0.215), bevel=0.012))
    parts.append(gcw.add_prim("sphere", "WinterScarfKnot", knit_grn, loc=(-0.15, -0.405, 0.495), scale=(0.056, 0.046, 0.050), segments=12, ring_count=8))
    for fi in range(3):
        fx = -0.245 + fi * 0.036
        parts.append(gcw.add_prim("cyl", f"ScarfFringe_{fi}", cream, loc=(fx, -0.42, 0.285), rot_deg=(-18, 0, -14), radius=0.010, depth=0.055, vertices=8))

    # Big plump snow-white Santa gift sack & warm amber cider bottle visible clearly on hips!
    parts.append(gcw.add_prim("sphere", "WinterGiftSack", sack_w, loc=(-0.38, -0.25, 0.38), scale=(0.155, 0.145, 0.165), segments=18, ring_count=12))
    parts.append(gcw.add_prim("cyl", "WinterSackNeck", sack_w, loc=(-0.36, -0.28, 0.52), rot_deg=(18, 20, 0), radius=0.055, depth=0.085, vertices=12))
    parts.append(gcw.add_prim("torus", "WinterSackTie", knit_grn, loc=(-0.37, -0.26, 0.49), rot_deg=(18, 20, 0), major_radius=0.050, minor_radius=0.014, major_segments=14, minor_segments=6))

    # Cute ribbon-tied warm cider bottle tucked neatly on Right Front Hip!
    parts.append(gcw.add_prim("cyl", "CiderBottleBody", bottle_gl, loc=(0.455, -0.26, 0.480), rot_deg=(12, 16, 0), radius=0.048, depth=0.150, vertices=14))
    parts.append(gcw.add_prim("cyl", "CiderBottleLabel", cream, loc=(0.458, -0.262, 0.470), rot_deg=(12, 16, 0), radius=0.050, depth=0.065, vertices=14))
    parts.append(gcw.add_prim("cyl", "CiderBottleNeck", bottle_gl, loc=(0.432, -0.275, 0.585), rot_deg=(12, 16, 0), radius=0.020, depth=0.085, vertices=12))
    parts.append(gcw.add_prim("cyl", "CiderBottleCork", cork, loc=(0.422, -0.282, 0.635), rot_deg=(12, 16, 0), radius=0.022, depth=0.028, vertices=10))
    parts.append(add_bow("CiderBottleBow", knit_grn, loc=(0.432, -0.310, 0.570), scale=0.68, rot_deg=(12, 16, 0)))

    # Cute shiny 4-point star charm pin on chest scarf knot!
    parts.append(add_five_star("WinterScarfPin", ribbon, loc=(-0.15, -0.452, 0.505), r_out=0.036, r_in=0.016, thick=0.016, rot_deg=(-12, 0, -18)))

    return _finish_build(parts, "chicken_outfit_winter_scarf.glb", "ChickenOutfitWinterScarf_AO")


# ===========================================================================
# 4. chicken_outfit_carol_cape.glb
# ===========================================================================
def build_carol_cape():
    _begin_build()
    crimson = gcw.gmat("ChCarol_VelvetRed", (0.86, 0.16, 0.20), roughness=0.56)
    fur_w = gcw.gmat("ChCarol_FluffWhite", (0.99, 0.97, 0.95), roughness=0.72)
    bow_burg = gcw.gmat("ChCarol_BowCrimson", (0.64, 0.10, 0.16), roughness=0.45)
    brass = gcw.gmat("ChCarol_CandleBrass", (0.88, 0.64, 0.22), roughness=0.24, metallic=0.80)
    wax = gcw.gmat("ChCarol_CandleWax", (0.98, 0.96, 0.90), roughness=0.42)
    flame = gcw.gmat("ChCarol_CandleFlame", (1.0, 0.72, 0.18), roughness=0.20, emission_srgb=(1.0, 0.68, 0.14), emission_strength=2.6)

    parts = []
    # Flared velvety crimson caroler capelet with gentle outward bell flare
    def dr_cape(v, _ang):
        return 0.030 + 0.052 * (1.0 - v)

    parts.append(build_egg_garment_shell(
        "CarolCapeShell", crimson,
        z_min=0.28, z_max=0.545,
        dr_fn=dr_cape, use_face_cutout=False, use_wing_cutouts=False,
        segs=56, rings=20, solid_thick=0.018
    ))
    # Scalloped fluffy white fur hem & soft collar trim
    parts.append(build_body_ring_torus("CarolFurHem", fur_w, z_center=0.295, rad_tube=0.038, dr=0.080, n_u=52, z_wave=0.016, freq=12))
    parts.append(build_body_ring_torus("CarolNeckCollar", fur_w, z_center=0.540, rad_tube=0.028, dr=0.034, n_u=44))
    # Ribbon bow clasp centered clearly on front collar!
    parts.append(add_bow("CarolClaspBow", bow_burg, loc=(0.0, -0.478, 0.525), scale=1.10, rot_deg=(-12, 0, 0)))

    # Adorable tilted red velvet pillbox / caroler hat on top of head!
    parts.append(gcw.add_prim("cyl", "CarolHatBase", crimson, loc=(-0.03, -0.02, 1.075), rot_deg=(8, -12, 0), radius=0.215, depth=0.115, vertices=24))
    parts.append(gcw.add_prim("sphere", "CarolHatDome", crimson, loc=(-0.04, -0.02, 1.132), rot_deg=(8, -12, 0), scale=(0.212, 0.212, 0.055), segments=22, ring_count=10))
    parts.append(gcw.add_prim("torus", "CarolHatFurTrim", fur_w, loc=(-0.02, -0.02, 1.022), rot_deg=(8, -12, 0), major_radius=0.218, minor_radius=0.030, major_segments=24, minor_segments=10))

    # Warm glowing beeswax candle in brass saucer holder clear at Right Front Side (+X)!
    cx, cy, cz = 0.41, -0.34, 0.53
    parts.append(gcw.add_prim("cyl", "CandleSaucer", brass, loc=(cx, cy, cz), radius=0.074, depth=0.018, vertices=18))
    parts.append(gcw.add_prim("torus", "CandleHandleRing", brass, loc=(cx + 0.074, cy, cz + 0.016), rot_deg=(90, 0, 0), major_radius=0.024, minor_radius=0.008, major_segments=12, minor_segments=6))
    parts.append(gcw.add_prim("cyl", "CandleStick", wax, loc=(cx, cy, cz + 0.072), radius=0.027, depth=0.125, vertices=14))
    parts.append(gcw.add_prim("sphere", "CandleFlameOrb", flame, loc=(cx, cy, cz + 0.156), scale=(0.026, 0.026, 0.046), segments=10, ring_count=8))

    return _finish_build(parts, "chicken_outfit_carol_cape.glb", "ChickenOutfitCarolCape_AO")


# ===========================================================================
# 5. chicken_outfit_snowman_buddy.glb
# ===========================================================================
def build_snowman_buddy():
    _begin_build()
    snow = gcw.gmat("ChSnowBuddy_White", (0.98, 0.99, 1.0), roughness=0.46)
    coal = gcw.gmat("ChSnowBuddy_Coal", (0.12, 0.13, 0.16), roughness=0.38)
    stripe_red = gcw.gmat("ChSnowBuddy_ScarfRed", (0.86, 0.24, 0.24), roughness=0.60)
    cream = gcw.gmat("ChSnowBuddy_ScarfCream", (0.98, 0.95, 0.88), roughness=0.64)
    teal = gcw.gmat("ChSnowBuddy_Teal", (0.34, 0.56, 0.54), roughness=0.58)
    carrot = gcw.gmat("ChSnowBuddy_Carrot", (0.98, 0.48, 0.16), roughness=0.44)
    leaf_grn = gcw.gmat("ChSnowBuddy_LeafGreen", (0.32, 0.58, 0.42), roughness=0.56)

    parts = []
    # Cozy round snowman belly suit covering torso below scarf
    parts.append(build_egg_garment_shell(
        "SnowmanBellySuit", snow,
        z_min=0.245, z_max=0.535,
        dr_fn=lambda v, _a: 0.030 + 0.020 * math.sin(v * math.pi),
        use_face_cutout=False, use_wing_cutouts=False,
        segs=56, rings=20, solid_thick=0.018
    ))
    # 2 glossy coal snowman buttons on front chest/belly!
    parts.append(gcw.add_prim("sphere", "SnowButtonTop", coal, loc=(0.0, -0.456, 0.415), scale=(0.026, 0.016, 0.026), segments=10, ring_count=8))
    parts.append(gcw.add_prim("sphere", "SnowButtonBot", coal, loc=(0.0, -0.448, 0.335), scale=(0.026, 0.016, 0.026), segments=10, ring_count=8))

    # Striped crimson & cream winter scarf around collar + diagonal hanging end
    parts.append(build_body_ring_torus("SnowMainScarf", stripe_red, z_center=0.532, rad_tube=0.042, dr=0.036, n_u=48))
    for i in range(12):
        if i % 2 == 0:
            ang = (i / 12.0) * math.tau
            p_ring = chicken_egg_pt(0.395, ang, dr=0.038)
            parts.append(gcw.add_prim("sphere", f"ScarfCreamBead_{i}", cream, loc=(p_ring.x, p_ring.y, p_ring.z), radius=0.044, segments=10, ring_count=8))
    parts.append(gcw.add_prim("cube", "SnowScarfTail", stripe_red, loc=(0.18, -0.39, 0.41), rot_deg=(-18, -14, 14), scale=(0.095, 0.036, 0.185), bevel=0.010))
    parts.append(gcw.add_prim("cube", "SnowScarfTailStripe", cream, loc=(0.195, -0.40, 0.385), rot_deg=(-18, -14, 14), scale=(0.099, 0.040, 0.032), bevel=0.004))

    # Adorable mini snowman perched happily right atop head!
    hz = 1.005
    parts.append(gcw.add_prim("torus", "MiniSnowTealScarf", teal, loc=(0.0, -0.02, hz + 0.045), major_radius=0.145, minor_radius=0.036, major_segments=22, minor_segments=10))
    parts.append(gcw.add_prim("cube", "MiniSnowTealTail", teal, loc=(0.125, -0.10, hz + 0.015), rot_deg=(0, -32, 0), scale=(0.085, 0.032, 0.024), bevel=0.006))
    parts.append(gcw.add_prim("sphere", "MiniSnowHead", snow, loc=(0.0, -0.02, hz + 0.155), scale=(0.135, 0.135, 0.118), segments=20, ring_count=12))
    parts.append(gcw.add_prim("cone", "MiniSnowNose", carrot, loc=(0.0, -0.175, hz + 0.150), rot_deg=(90, 0, 0), radius1=0.024, radius2=0.005, depth=0.092, vertices=10))
    parts.append(gcw.add_prim("sphere", "MiniSnowEyeL", coal, loc=(-0.046, -0.138, hz + 0.182), radius=0.014, segments=8, ring_count=6))
    parts.append(gcw.add_prim("sphere", "MiniSnowEyeR", coal, loc=(0.046, -0.138, hz + 0.182), radius=0.014, segments=8, ring_count=6))
    parts.append(gcw.add_prim("cone", "MiniSnowPartyCap", stripe_red, loc=(-0.016, -0.02, hz + 0.270), rot_deg=(0, 12, 0), radius1=0.072, radius2=0.008, depth=0.135, vertices=14))
    parts.append(gcw.add_prim("torus", "MiniSnowCapStripe", cream, loc=(-0.012, -0.02, hz + 0.252), rot_deg=(0, 12, 0), major_radius=0.050, minor_radius=0.011, major_segments=14, minor_segments=6))

    # Cute plush holiday carrot bolster clearly visible on right hip!
    parts.append(gcw.add_prim("cone", "PlushCarrotBody", carrot, loc=(0.48, -0.35, 0.45), rot_deg=(12, -16, 0), radius1=0.044, radius2=0.078, depth=0.27, vertices=14))
    parts.append(gcw.add_prim("sphere", "PlushCarrotLeaves", leaf_grn, loc=(0.505, -0.33, 0.300), scale=(0.072, 0.062, 0.054), segments=10, ring_count=8))
    parts.append(add_bow("PlushCarrotBow", stripe_red, loc=(0.470, -0.405, 0.50), scale=0.75, rot_deg=(12, -16, 0)))

    return _finish_build(parts, "chicken_outfit_snowman_buddy.glb", "ChickenOutfitSnowmanBuddy_AO")


# ===========================================================================
# 6. chicken_outfit_stollen_loaf.glb
# ===========================================================================
def build_stollen_loaf():
    _begin_build()
    crust = gcw.gmat("ChStollen_BakedCrust", (0.76, 0.52, 0.26), roughness=0.64)
    icing = gcw.gmat("ChStollen_SugarGlaze", (0.99, 0.98, 0.96), roughness=0.48)
    berry_r = gcw.gmat("ChStollen_Cranberry", (0.68, 0.20, 0.24), roughness=0.38)
    almond = gcw.gmat("ChStollen_RaisinDark", (0.36, 0.22, 0.16), roughness=0.52)

    parts = []
    # Baked golden pastry wrap hugging the chicken egg with plump rounded loaf silhouette
    def dr_loaf(v, ang):
        side_puff = 0.048 * (abs(math.cos(ang)) ** 1.6)
        back_puff = 0.072 * max(0.0, math.sin(ang))
        return 0.042 + side_puff + back_puff * (0.6 + 0.4 * math.sin(v * math.pi))

    parts.append(build_egg_garment_shell(
        "StollenBakedLoaf", crust,
        z_min=0.25, z_max=1.10,
        dr_fn=dr_loaf, use_face_cutout=True, use_wing_cutouts=True,
        segs=68, rings=40, solid_thick=0.022, rim_caps=True
    ))
    # Fluffy powdered-sugar white icing blanket draped cleanly across upper/back dome of the loaf
    def dr_icing(v, ang):
        return dr_loaf(v, ang) + 0.015 * (0.4 + 0.6 * max(0.0, math.sin(ang) + 0.25))

    parts.append(build_egg_garment_shell(
        "StollenSugarBlanket", icing,
        z_min=0.40, z_max=1.11,
        dr_fn=dr_icing, use_face_cutout=True, use_wing_cutouts=True,
        segs=64, rings=34, solid_thick=0.016, rim_caps=True
    ))
    # Smooth icing dome cap sealing Z=1.11 apex cleanly!
    parts.append(gcw.add_prim("sphere", "StollenTopIcingCap", icing, loc=(0.0, -0.02, 1.095), scale=(0.250, 0.250, 0.088), segments=20, ring_count=12))
    # Plush golden pastry sleeve cuffs around wings + rolled rim around face cutout!
    parts.extend(build_wing_cuffs("StollenWingCuff", crust, radius=0.036, dr_side=0.072))
    parts.append(build_face_window_collar("StollenFaceCrustRim", crust, radius=0.042, z_min=0.25, z_max=1.10, dr_fn=dr_loaf))
    # Candied berries & roasted raisins peeking around the pastry cheeks & loaf sides
    for px, py, pz, smat in [
        (-0.32, -0.34, 0.72, berry_r),
        (0.32, -0.34, 0.74, almond),
        (-0.28, -0.37, 0.56, almond),
        (0.29, -0.36, 0.58, berry_r),
        (0.0, -0.43, 0.49, berry_r),
        (-0.18, 0.36, 0.86, berry_r),
        (0.20, 0.35, 0.84, almond),
    ]:
        parts.append(gcw.add_prim("sphere", "StollenFruitBit", smat, loc=(px, py, pz), scale=(0.032, 0.022, 0.028), segments=10, ring_count=8))

    return _finish_build(parts, "chicken_outfit_stollen_loaf.glb", "ChickenOutfitStollenLoaf_AO")


# ===========================================================================
# 7. chicken_outfit_star_angel.glb
# ===========================================================================
def build_star_angel():
    _begin_build()
    cream_plush = gcw.gmat("ChAngel_CreamPlush", (0.98, 0.97, 0.94), roughness=0.72)
    star_gold = gcw.gmat("ChAngel_StarGold", (1.0, 0.86, 0.30), roughness=0.24, metallic=0.30, emission_srgb=(1.0, 0.88, 0.32), emission_strength=0.75)
    star_sky = gcw.gmat("ChAngel_StarSky", (0.58, 0.84, 1.0), roughness=0.40)
    star_pink = gcw.gmat("ChAngel_StarPink", (1.0, 0.74, 0.82), roughness=0.40)
    cane_w = gcw.gmat("ChAngel_CaneWhite", (0.98, 0.98, 0.99), roughness=0.28)
    cane_blue = gcw.gmat("ChAngel_CaneBlue", (0.54, 0.78, 0.96), roughness=0.28)

    parts = []
    # Cozy full-body cream plush onesie with soft hood peak rising toward Z=1.24
    def dr_angel(v, _ang):
        return 0.036 + 0.022 * math.sin(v * math.pi)

    def flare_angel(v, _ang):
        dz = 0.14 * max(0.0, v - 0.70) / 0.30
        sx = 1.0 - 0.18 * max(0.0, v - 0.78) / 0.22
        return (sx, sx, dz)

    parts.append(build_egg_garment_shell(
        "StarAngelOnesie", cream_plush,
        z_min=0.24, z_max=1.10,
        dr_fn=dr_angel, flare_fn=None,
        use_face_cutout=True, use_wing_cutouts=True,
        segs=68, rings=42, solid_thick=0.020, rim_caps=True
    ))
    parts.extend(build_wing_cuffs("AngelWingCuff", cream_plush, radius=0.032, dr_side=0.044))
    # Pointed teardrop hood crest & glowing golden 5-point star perched cleanly at tip!
    parts.append(gcw.add_prim("cone", "AngelHoodTip", cream_plush, loc=(0.0, -0.02, 1.155), radius1=0.255, radius2=0.024, depth=0.24, vertices=24))
    parts.append(add_five_star("AngelHoodStar", star_gold, loc=(0.0, -0.02, 1.300), r_out=0.090, r_in=0.042, thick=0.040))
    parts.append(build_face_window_collar("AngelFaceRim", cream_plush, radius=0.042, z_min=0.24, z_max=1.10, dr_fn=dr_angel, flare_fn=None))

    # Cute fluffy miniature angel wing puffs on upper sides/back
    for side in (-1.0, 1.0):
        parts.append(gcw.add_prim("sphere", "AngelWingPuffA", cream_plush, loc=(side * 0.34, 0.24, 0.74), rot_deg=(0, side * 22, side * 18), scale=(0.08, 0.12, 0.14), segments=14, ring_count=10))
        parts.append(gcw.add_prim("sphere", "AngelWingPuffB", cream_plush, loc=(side * 0.36, 0.30, 0.60), rot_deg=(0, side * 16, side * 14), scale=(0.065, 0.10, 0.10), segments=12, ring_count=8))

    # Pastel stars sewn onto plump white belly
    for sx, sy, sz, smat, sr in [
        (-0.130, -0.456, 0.38, star_gold, 0.038),
        (0.015, -0.464, 0.455, star_sky, 0.034),
        (0.145, -0.448, 0.36, star_pink, 0.036),
        (-0.020, -0.422, 0.295, star_gold, 0.030),
    ]:
        parts.append(add_five_star("OnesieBellyStar", smat, loc=(sx, sy, sz), r_out=sr, r_in=sr * 0.46, thick=0.016, rot_deg=(-14, 0, sx * 60.0)))

    # Blue & white striped candy cane propped cleanly outside Right Side (+X)!
    cane_pts = [
        (0.435, -0.29, 0.29),
        (0.435, -0.29, 0.45),
        (0.435, -0.29, 0.60),
        (0.462, -0.29, 0.665),
        (0.505, -0.29, 0.660),
        (0.525, -0.29, 0.608),
    ]
    parts.append(gcw.build_loft_tube("CandyCaneRod", cane_w, cane_pts, [0.024] * len(cane_pts), n_seg=12))
    for k, cz_s in enumerate([0.34, 0.42, 0.50, 0.58]):
        parts.append(gcw.add_prim("torus", f"CandyStripe_{k}", cane_blue, loc=(0.435, -0.29, cz_s), major_radius=0.025, minor_radius=0.007, major_segments=12, minor_segments=6))

    return _finish_build(parts, "chicken_outfit_star_angel.glb", "ChickenOutfitStarAngel_AO")


# ===========================================================================
# 8. chicken_outfit_ugly_sweater.glb
# ===========================================================================
def build_ugly_sweater():
    _begin_build()
    red_knit = gcw.gmat("ChUgly_SweaterRed", (0.82, 0.18, 0.20), roughness=0.72)
    grn_knit = gcw.gmat("ChUgly_RibGreen", (0.24, 0.58, 0.34), roughness=0.74)
    cream = gcw.gmat("ChUgly_TrimCream", (0.98, 0.94, 0.84), roughness=0.68)
    roast_gold = gcw.gmat("ChUgly_RoastGold", (0.82, 0.46, 0.20), roughness=0.44)
    pom_red = gcw.gmat("ChUgly_PomRed", (0.92, 0.26, 0.28), roughness=0.78)
    glasses_frm = gcw.gmat("ChUgly_GlassesFrame", (0.14, 0.14, 0.16), roughness=0.22, metallic=0.55)

    parts = []
    # Cozy red knit sweater covering torso below wattle
    parts.append(build_egg_garment_shell(
        "UglySweaterBody", red_knit,
        z_min=0.255, z_max=0.535,
        dr_fn=lambda v, _a: 0.032,
        use_face_cutout=False, use_wing_cutouts=False,
        segs=56, rings=20, solid_thick=0.018
    ))
    # Green ribbed hem & collar cuffs + cream zigzag dot border
    parts.append(build_body_ring_torus("SweaterGreenHem", grn_knit, z_center=0.268, rad_tube=0.032, dr=0.044, n_u=48))
    parts.append(build_body_ring_torus("SweaterGreenCollar", grn_knit, z_center=0.534, rad_tube=0.032, dr=0.036, n_u=48))
    for i in range(16):
        ang = (i / 16.0) * math.tau
        pt = chicken_egg_pt(0.365, ang, dr=0.048)
        parts.append(gcw.add_prim("sphere", f"SweaterKnitDot_{i}", cream, loc=(pt.x, pt.y, pt.z), radius=0.014, segments=8, ring_count=6))
    # Signature ugly-sweater golden turkey crest right in center chest!
    parts.append(gcw.add_prim("sphere", "SweaterRoastCrest", roast_gold, loc=(0.0, -0.455, 0.395), scale=(0.085, 0.025, 0.058), segments=14, ring_count=10))
    parts.append(gcw.add_prim("cyl", "SweaterRoastLegL", cream, loc=(-0.055, -0.456, 0.425), rot_deg=(0, 35, 0), radius=0.012, depth=0.045, vertices=8))
    parts.append(gcw.add_prim("cyl", "SweaterRoastLegR", cream, loc=(0.055, -0.456, 0.425), rot_deg=(0, -35, 0), radius=0.012, depth=0.045, vertices=8))

    # Cute green knit beanie + big fluffy red pom-pom on head!
    parts.append(gcw.add_prim("torus", "UglyBeanieCuff", grn_knit, loc=(0.0, -0.02, 1.035), major_radius=0.238, minor_radius=0.048, major_segments=26, minor_segments=10))
    parts.append(gcw.add_prim("sphere", "UglyBeanieDome", grn_knit, loc=(0.0, -0.02, 1.110), scale=(0.228, 0.228, 0.145), segments=24, ring_count=12))
    parts.append(gcw.add_prim("torus", "UglyBeanieStripe", red_knit, loc=(0.0, -0.02, 1.135), major_radius=0.195, minor_radius=0.018, major_segments=22, minor_segments=8))
    parts.append(gcw.add_prim("sphere", "UglyBeaniePomPom", pom_red, loc=(0.0, -0.02, 1.290), radius=0.078, segments=16, ring_count=10))

    # Adorable Round Wire-Rimmed Glasses centered cleanly over eyes (X=±0.136, Y=-0.436, Z=0.886)!
    gz = 0.886
    gy = -0.436
    parts.append(gcw.add_prim("torus", "GlassesRimL", glasses_frm, loc=(-0.136, gy, gz), rot_deg=(90, 0, 12), major_radius=0.068, minor_radius=0.010, major_segments=24, minor_segments=8))
    parts.append(gcw.add_prim("torus", "GlassesRimR", glasses_frm, loc=(0.136, gy, gz), rot_deg=(90, 0, -12), major_radius=0.068, minor_radius=0.010, major_segments=24, minor_segments=8))
    parts.append(gcw.add_prim("cyl", "GlassesBridge", glasses_frm, loc=(0.0, gy - 0.008, gz + 0.014), rot_deg=(0, 90, 0), radius=0.009, depth=0.125, vertices=8))
    for side in (-1.0, 1.0):
        parts.append(gcw.add_prim("cyl", "GlassesTemple", glasses_frm, loc=(side * 0.215, gy + 0.08, gz + 0.006), rot_deg=(90, 0, -side * 12), radius=0.008, depth=0.16, vertices=8))

    return _finish_build(parts, "chicken_outfit_ugly_sweater.glb", "ChickenOutfitUglySweater_AO")


# ===========================================================================
# 9. chicken_outfit_reindeer_bell.glb
# ===========================================================================
def build_reindeer_bell():
    _begin_build()
    fluff_w = gcw.gmat("ChRein_FluffBoaWhite", (0.99, 0.99, 1.0), roughness=0.76)
    bell_gold = gcw.gmat("ChRein_JingleGold", (1.0, 0.80, 0.22), roughness=0.18, metallic=0.88)
    ribbon_gold = gcw.gmat("ChRein_BowGold", (0.96, 0.70, 0.16), roughness=0.34, metallic=0.35)
    antler_brn = gcw.gmat("ChRein_AntlerBrown", (0.48, 0.29, 0.16), roughness=0.48)
    band_tan = gcw.gmat("ChRein_BandCream", (0.86, 0.68, 0.44), roughness=0.58)
    slit_dark = gcw.gmat("ChRein_BellSlitDark", (0.20, 0.14, 0.06), roughness=0.50)

    parts = []
    # Fluffy cloud-like white tinsel garland boa encircling neck & upper chest!
    boa_count = 30
    for i in range(boa_count):
        ang = (i / float(boa_count)) * math.tau
        dz_w = 0.012 * math.sin(i * 2.1)
        pt = chicken_egg_pt(0.41, ang, dr=0.044, dz=dz_w)
        rad = 0.046 + (0.010 if i % 2 == 0 else 0.0)
        parts.append(gcw.add_prim("sphere", f"BoaFluff_{i}", fluff_w, loc=(pt.x, pt.y, pt.z), radius=rad, segments=12, ring_count=8))

    # Golden ribbon bow & gleaming spherical jingle bell centered below wattle!
    parts.append(add_bow("ReindeerBow", ribbon_gold, loc=(0.0, -0.478, 0.515), scale=1.18, rot_deg=(-14, 0, 0)))
    parts.append(gcw.add_prim("sphere", "ReindeerJingleBell", bell_gold, loc=(0.0, -0.486, 0.442), radius=0.060, segments=18, ring_count=12))
    parts.append(gcw.add_prim("cube", "ReindeerBellSlit", slit_dark, loc=(0.0, -0.538, 0.430), scale=(0.058, 0.014, 0.012), bevel=0.002))

    # Cozy caramel-cream headband + branched reindeer antlers perched cleanly on crown!
    parts.append(gcw.add_prim("torus", "ReindeerHeadband", band_tan, loc=(0.0, -0.02, 1.015), rot_deg=(4, 0, 0), major_radius=0.255, minor_radius=0.026, major_segments=24, minor_segments=10))
    for side in (-1.0, 1.0):
        # Main antler beam curving nicely outward and upward
        stem_pts = [
            (side * 0.135, -0.02, 1.045),
            (side * 0.195, -0.01, 1.165),
            (side * 0.255, 0.01, 1.295),
            (side * 0.285, 0.02, 1.385),
        ]
        parts.append(gcw.build_loft_tube("AntlerBeam", antler_brn, stem_pts, [0.026, 0.022, 0.018, 0.012], n_seg=10))
        # Cute front tine & inner upper tine
        tine1 = [
            (side * 0.195, -0.01, 1.165),
            (side * 0.155, -0.06, 1.255),
            (side * 0.130, -0.08, 1.325),
        ]
        parts.append(gcw.build_loft_tube("AntlerTineFront", antler_brn, tine1, [0.018, 0.014, 0.010], n_seg=8))
        tine2 = [
            (side * 0.245, 0.005, 1.265),
            (side * 0.320, 0.01, 1.315),
            (side * 0.355, 0.01, 1.355),
        ]
        parts.append(gcw.build_loft_tube("AntlerTineSide", antler_brn, tine2, [0.016, 0.012, 0.009], n_seg=8))

    return _finish_build(parts, "chicken_outfit_reindeer_bell.glb", "ChickenOutfitReindeerBell_AO")


# ===========================================================================
# 3x3 Contact-Sheet Studio Preview Renderer (mounted onto real chicken_royal.blend!)
# ===========================================================================
def render_3x3_preview():
    global _EXPORT_MODE
    out_specs = [
        (build_xmas_tree, True, "01 Xmas Tree"),
        (build_santa_claus, True, "02 Santa Claus"),
        (build_winter_scarf, False, "03 Winter Scarf"),
        (build_carol_cape, True, "04 Carol Cape"),
        (build_snowman_buddy, True, "05 Snowman"),
        (build_stollen_loaf, True, "06 Stollen Loaf"),
        (build_star_angel, True, "07 Star Angel"),
        (build_ugly_sweater, True, "08 Ugly Sweater"),
        (build_reindeer_bell, True, "09 Reindeer Bell"),
    ]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("StudioWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.86, 0.92, 0.90, 1.0)
        bg.inputs[1].default_value = 1.2

    # Vertical studio backdrop behind all 3 rows + soft pastel stage discs per slot
    bpy.ops.mesh.primitive_plane_add(size=18.0, location=(0.0, 1.45, 0.72), rotation=(math.radians(90.0), 0.0, 0.0))
    wall = bpy.context.active_object
    wmat = gcw.gmat("PreviewWall", (0.88, 0.92, 0.88), roughness=0.90)
    wall.data.materials.append(wmat)
    ped_mat = gcw.gmat("PreviewPedestal", (0.72, 0.80, 0.68), roughness=0.72)

    def add_light(name, loc, rot_deg, energy, size=4.0, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)

    add_light("KeyLight", (-2.6, -6.4, 5.2), (55, 0, -22), 1800.0, 6.0, (1.0, 0.97, 0.92))
    add_light("FillLight", (4.5, -5.0, 3.8), (62, 0, 38), 900.0, 6.5, (0.85, 0.93, 1.0))
    add_light("RimLight", (0.0, 5.5, 4.5), (120, 0, 180), 950.0, 5.5, (1.0, 0.92, 0.78))

    spacing_x = 1.72
    spacing_z = 1.76
    _EXPORT_MODE = False
    try:
        for idx, (builder_fn, hide_comb, _label) in enumerate(out_specs):
            col = idx % 3
            row = idx // 3  # 0=top, 1=mid, 2=bottom
            gx = (col - 1) * spacing_x
            gz = (1 - row) * spacing_z

            with bpy.data.libraries.load(CHICKEN_BLEND, link=False) as (data_from, data_to):
                data_to.objects = [n for n in data_from.objects if n.startswith("Chicken")]

            slot_parent = bpy.data.objects.new(f"Slot_{idx}", None)
            slot_parent.location = (gx, 0.0, gz)
            slot_parent.rotation_euler = (0.0, 0.0, math.radians(-16.0))
            scene.collection.objects.link(slot_parent)

            arm_obj = None
            for ob in data_to.objects:
                if ob is None:
                    continue
                scene.collection.objects.link(ob)
                if ob.type == "ARMATURE":
                    arm_obj = ob
                    ob.parent = slot_parent
            for ob in data_to.objects:
                if ob is None or ob.type == "ARMATURE":
                    continue
                if arm_obj is not None:
                    ob.parent = arm_obj
                else:
                    ob.parent = slot_parent
                if ob.name.startswith("ChickenBodyMesh") and ob.data:
                    for p in ob.data.polygons:
                        m = ob.data.materials[p.material_index] if p.material_index < len(ob.data.materials) else None
                        mname = m.name.lower() if m else ""
                        if ("crown" in mname) or (hide_comb and "comb" in mname):
                            p.hide = True
                    bpy.ops.object.select_all(action="DESELECT")
                    ob.select_set(True)
                    bpy.context.view_layer.objects.active = ob
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.select_all(action="DESELECT")
                    bpy.ops.object.mode_set(mode="OBJECT")
                    for p in ob.data.polygons:
                        if p.hide:
                            p.hide = False
                            p.select = True
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.delete(type="FACE")
                    bpy.ops.object.mode_set(mode="OBJECT")

            outfit_obj = builder_fn()
            if outfit_obj is not None:
                outfit_obj.parent = slot_parent
                outfit_obj.matrix_parent_inverse = Matrix.Identity(4)

            bpy.context.view_layer.update()

            # Individual pedestal disc cleanly under this slot's feet!
            gcw.add_prim("cyl", f"Ped_{idx}", ped_mat, loc=(gx, 0.0, gz - 0.025), radius=0.56, depth=0.05, vertices=24)
    finally:
        _EXPORT_MODE = True

    # Orthographic Front-Slightly-3/4 Studio Camera framing all 9 cleanly!
    cam_data = bpy.data.cameras.new("GridCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 5.65
    cam_obj = bpy.data.objects.new("GridCam", cam_data)
    cam_obj.location = Vector((0.0, -7.0, 0.72))
    target = Vector((0.0, 0.0, 0.72))
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1536
    scene.render.resolution_y = 1536
    out_png = os.path.join(TMP_DIR, "chicken_outfits_3x3_preview.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[CHICKEN_OUTFITS] Rendered 3x3 preview -> {out_png}")


def main():
    if "--preview-only" not in sys.argv:
        build_xmas_tree()
        build_santa_claus()
        build_winter_scarf()
        build_carol_cape()
        build_snowman_buddy()
        build_stollen_loaf()
        build_star_angel()
        build_ugly_sweater()
        build_reindeer_bell()
    render_3x3_preview()


if __name__ == "__main__":
    main()
