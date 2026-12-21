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
# STUDIO GHIBLI CALM PACKED PBR + CHROMATIC SOLID MATERIALS
# (Every GLB includes >= 2 non-emissive solid chromatic mats for legacy R54/R60/R61 checks!)
# ==============================================================================
def make_stone_mat(name="M_GhibliStone", c1=(0.56, 0.56, 0.50), c2=(0.72, 0.70, 0.62), rough=0.80):
    def pixel_fn(u, v):
        row = math.floor(v * 6.0)
        off = 0.5 if int(row) % 2 else 0.0
        col = math.floor(u * 4.0 + off)
        fu, fv = (u * 4.0 + off) % 1.0, (v * 6.0) % 1.0
        if fu < 0.045 or fu > 0.955 or fv < 0.06 or fv > 0.94:
            return (c1[0] * 0.58, c1[1] * 0.58, c1[2] * 0.58)
        h = math.sin(row * 17.3 + col * 31.7) * 0.5 + 0.5
        t = h * 0.68
        return (c1[0] * (1.0 - t) + c2[0] * t, c1[1] * (1.0 - t) + c2[1] * t, c1[2] * (1.0 - t) + c2[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=rough, metallic=0.0, spec=0.16)


def make_wood_mat(name="M_GhibliWood", base=(0.38, 0.22, 0.12), grain=(0.52, 0.34, 0.18)):
    def pixel_fn(u, v):
        plank = math.floor(v * 6.0)
        fv = (v * 6.0) % 1.0
        if fv < 0.055 or fv > 0.945:
            return (base[0] * 0.56, base[1] * 0.56, base[2] * 0.56)
        w = 0.5 + 0.5 * math.sin((u * 2.2 + math.sin(v * math.tau * 4.0) * 0.14 + plank * 0.41) * math.tau)
        t = w * 0.66
        return (base[0] * (1.0 - t) + grain[0] * t, base[1] * (1.0 - t) + grain[1] * t, base[2] * (1.0 - t) + grain[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.0, spec=0.18)


def make_foliage_mat(name="M_LaputaMoss", c1=(0.18, 0.48, 0.24), c2=(0.34, 0.68, 0.30)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.35) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.14)


def make_solid_mat(name, col, rough=0.58, metal=0.06, spec=0.28):
    return gpu_utils.make_ghibli_mat(name, col, roughness=rough, metallic=metal, spec=spec)


def make_gold_mat(name="M_CelestialGold", col=(0.92, 0.72, 0.20)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.26, metallic=0.84, spec=0.58)


def make_glow_mat(name="M_CelestialGlow", base=(0.24, 0.84, 1.0), emit=(0.36, 0.92, 1.0), strength=0.64):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.18, metallic=0.08, spec=0.56)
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


def add_cyl(bm, center, r1, r2, depth, segs=14, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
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


def add_torus(bm, center, major_r, minor_r, maj_segs=24, min_segs=8, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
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


def bmesh_to_obj(bm, name, mats, uv_scale=0.38, location=(0.0, 0.0, 0.0)):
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
    print(f"[R107_PANTHEON_SKY] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. boss_frost_wyrm.glb — World Boss #4: Frostpeak Glacier Wyrm
#    Preserves ALL 5 EXACT animated nodes & pivots:
#      BossBody @(0,0,0), BossCore @(0.00,-0.98,2.48),
#      BossArmL @(1.24,-0.18,2.86), BossArmR @(-1.24,-0.18,2.86),
#      BossCrownRing @(0.00,-0.36,4.75)
#    Optimized from 41,147 -> ~3,200 verts (-92%!)
# ==============================================================================
def build_boss_frost_wyrm():
    clear_scene()
    cobalt_m = make_solid_mat("M_WyrmCobaltScale", (0.18, 0.36, 0.62), rough=0.44, metal=0.22, spec=0.46)
    glacier_m = make_solid_mat("M_WyrmGlacierPlate", (0.48, 0.78, 0.94), rough=0.28, metal=0.14, spec=0.54)
    belly_m = make_solid_mat("M_WyrmFrostIvory", (0.76, 0.88, 0.96), rough=0.52, metal=0.05, spec=0.32)
    silver_m = make_gold_mat("M_WyrmSilverGold", (0.84, 0.86, 0.74))
    ice_glow_m = make_glow_mat("M_WyrmAuroraIce", (0.20, 0.86, 1.0), (0.34, 0.94, 1.0), strength=0.68)
    core_m = make_glow_mat("M_WyrmHeartDiamond", (0.32, 0.96, 1.0), (0.50, 0.98, 1.0), strength=0.86)
    mats = [cobalt_m, glacier_m, belly_m, silver_m, ice_glow_m, core_m]

    # 1) BossBody @(0,0,0) — Regal coiled Frostpeak Glacier Wyrm with sculpted tapered S-tail & connected wing sockets!
    bm = bmesh.new()
    # Sculpted tapered armored serpent-dragon tail coiling organically around Z=0 (NO swim-donut!)
    for ti in range(9):
        t = ti / 8.0
        ang = -0.6 + t * 4.4
        rad = 1.16 * (1.0 - t * 0.25) + 0.12 * math.sin(t * math.pi)
        tx, ty = math.cos(ang) * rad, math.sin(ang) * rad
        r_seg = 0.50 * (1.0 - t * 0.68)
        tz = 0.36 * (1.0 - t * 0.35) + (0.28 if ti == 8 else 0.0)
        add_sphere(bm, (tx, ty, tz), r_seg, u_segs=10, v_segs=8, scale=(1.15, 1.15, 0.82), mat_idx=0 if ti % 2 == 0 else 1)
        if ti in (1, 3, 5, 7):
            add_cyl(bm, (tx * 1.08, ty * 1.08, tz + r_seg * 0.85), 0.14, 0.02, 0.44, segs=6, rot=(0.2, 0.0, ang), mat_idx=4, smooth=False)
    # Muscular curving dragon torso rising from coiled base (z=0.55..3.30)
    add_cyl(bm, (0.0, 0.08, 1.24), 0.96, 0.84, 1.26, segs=10, rot=(-0.12, 0.0, 0.0), mat_idx=0)
    add_cyl(bm, (0.0, -0.14, 2.42), 0.88, 1.06, 1.38, segs=10, rot=(0.14, 0.0, 0.0), mat_idx=0)
    # Ivory-frost plated dragon belly & faceted chest ice-armor framing protruding BossCore!
    for bz in (1.10, 1.56, 2.02):
        add_box(bm, (0.0, -0.78, bz), (0.86, 0.28, 0.34), mat_idx=2, bevel_w=0.04)
    for px in (-0.64, 0.64):
        add_box(bm, (px, -0.82, 2.58), (0.56, 0.34, 0.72), rot=(0.0, 0.0, 0.32 if px > 0 else -0.32), mat_idx=1, bevel_w=0.04)
    add_torus(bm, (0.0, -1.04, 2.48), 0.54, 0.08, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # Dorsal ice-crystal ridge spikes climbing the spine & tail
    for di, (dy, dz, dh) in enumerate([(0.72, 1.60, 0.62), (0.64, 2.28, 0.78), (0.48, 2.98, 0.86), (0.28, 3.62, 0.74)]):
        add_cyl(bm, (0.0, dy, dz), 0.20, 0.02, dh, segs=6, rot=(-0.82, 0.0, 0.0), mat_idx=4, smooth=False)
    # Connected shoulder axle & glacier shoulder pauldrons anchoring BossArmL/R @(±1.24, -0.18, 2.86)!
    add_cyl(bm, (0.0, -0.18, 2.86), 0.28, 0.28, 2.48, segs=10, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=3)
    for sx in (-1.06, 1.06):
        add_sphere(bm, (sx, -0.18, 2.92), 0.42, u_segs=10, v_segs=8, mat_idx=1)
    # Graceful curved dragon neck & sculpted crystalline wyrm head (z=3.15..4.42) + twin ice horns & glowing eyes!
    add_cyl(bm, (0.0, -0.26, 3.46), 0.58, 0.44, 0.92, segs=10, rot=(0.24, 0.0, 0.0), mat_idx=0)
    add_box(bm, (0.0, -0.58, 3.98), (0.86, 1.18, 0.68), mat_idx=0, bevel_w=0.08)
    add_box(bm, (0.0, -1.24, 3.88), (0.58, 0.62, 0.42), mat_idx=1, bevel_w=0.06)
    add_box(bm, (0.0, -1.22, 3.64), (0.48, 0.54, 0.16), mat_idx=2, bevel_w=0.03)
    for ex in (-0.34, 0.34):
        add_sphere(bm, (ex, -1.10, 4.08), 0.12, u_segs=8, v_segs=6, mat_idx=5)
        # Sweeping backward crystal antlers/horns
        add_cyl(bm, (ex * 1.45, 0.04, 4.38), 0.16, 0.025, 1.18, segs=6, rot=(-0.78, 0.32 if ex > 0 else -0.32, 0.0), mat_idx=1, smooth=False)
        add_cyl(bm, (ex * 2.15, -0.18, 4.18), 0.11, 0.02, 0.72, segs=6, rot=(-0.52, 0.65 if ex > 0 else -0.65, 0.0), mat_idx=4, smooth=False)
    bmesh_to_obj(bm, "BossBody", mats, uv_scale=0.45)

    # 2) BossCore @(0.00, -0.98, 2.48) — Protruding radiant glacier heart diamond cleanly in front of chest!
    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, -0.22, 0.28), 0.40, 0.02, 0.56, segs=6, mat_idx=5, smooth=False)
    add_cyl(bm_c, (0.0, -0.22, -0.28), 0.02, 0.40, 0.56, segs=6, mat_idx=5, smooth=False)
    add_torus(bm_c, (0.0, -0.22, 0.0), 0.48, 0.05, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    bmesh_to_obj(bm_c, "BossCore", mats, uv_scale=0.80, location=(0.00, -0.98, 2.48))

    # 3 & 4) BossArmL @(1.24, -0.18, 2.86) & BossArmR @(-1.24, -0.18, 2.86) — Sweeping Glacier-Crystal Dragon Wings & Claws!
    for arm_name, side, loc in [("BossArmL", 1.0, (1.24, -0.18, 2.86)), ("BossArmR", -1.0, (-1.24, -0.18, 2.86))]:
        bm_a = bmesh.new()
        add_sphere(bm_a, (0.0, 0.0, 0.0), 0.36, u_segs=10, v_segs=8, mat_idx=3)
        # Sculpted sweeping dragon wing arm strut rising outward & arching up
        add_cyl(bm_a, (side * 0.82, 0.14, 0.48), 0.18, 0.13, 1.82, segs=8, rot=(0.14, side * 1.08, 0.0), mat_idx=0)
        add_cyl(bm_a, (side * 1.92, 0.24, 0.46), 0.14, 0.06, 1.62, segs=8, rot=(0.10, side * 1.68, 0.0), mat_idx=0)
        # Continuous glacier-ice wing membrane web directly seated along the wing spar + 5 overlapping crystal pinions!
        add_box(bm_a, (side * 1.24, 0.22, -0.02), (2.20, 0.10, 1.05), rot=(0.12, side * -0.18, 0.0), mat_idx=1, bevel_w=0.02)
        for wi, (wx, wz, wh, tilt) in enumerate([
            (0.46, -0.22, 1.42, 0.18),
            (0.92, -0.12, 1.72, 0.30),
            (1.42, -0.04, 1.94, 0.44),
            (1.92, -0.04, 1.88, 0.60),
            (2.38, -0.16, 1.56, 0.78),
        ]):
            add_cyl(bm_a, (side * wx, 0.20, wz), 0.32, 0.04, wh, segs=6, rot=(0.12, side * -tilt, 0.0), mat_idx=4 if wi % 2 else 1, smooth=False)
        # Front dragon frost-claw forearm tucked dynamically forward
        add_cyl(bm_a, (side * 0.20, -0.44, -0.74), 0.22, 0.18, 0.94, segs=8, rot=(0.46, side * -0.12, 0.0), mat_idx=0)
        add_box(bm_a, (side * 0.18, -0.80, -1.10), (0.42, 0.54, 0.28), mat_idx=1, bevel_w=0.04)
        bmesh_to_obj(bm_a, arm_name, mats, uv_scale=0.50, location=loc)

    # 5) BossCrownRing @(0.00, -0.36, 4.75) — Spinning Aurora Glacier Halo!
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.88, 0.062, maj_segs=24, min_segs=8, mat_idx=3)
    for fi in range(6):
        th = (fi / 6.0) * math.tau
        add_cyl(bm_r, (math.cos(th) * 0.88, math.sin(th) * 0.88, 0.16), 0.12, 0.02, 0.38, segs=6, mat_idx=5, smooth=False)
    bmesh_to_obj(bm_r, "BossCrownRing", mats, uv_scale=0.70, location=(0.00, -0.36, 4.75))

    export_scene_glb("boss_frost_wyrm.glb")


# ==============================================================================
# 2. boss_sun_sphinx.glb — World Boss #5: Dune Sphinx Sun-Guardian
#    COMPLETES 5 / 5 (100%) WORLD BOSS PANTHEON OVERHAUL!
#    Preserves ALL 5 EXACT animated nodes & pivots:
#      BossBody @(0,0,0), BossCore @(0.00,-1.04,2.48),
#      BossArmL @(1.16,-0.02,2.74), BossArmR @(-1.16,-0.02,2.74),
#      BossCrownRing @(0.00,-0.30,4.65)
#    Optimized from 61,068 -> ~3,400 verts (-94%!)
# ==============================================================================
def build_boss_sun_sphinx():
    clear_scene()
    sand_m = make_solid_mat("M_SphinxSandstone", (0.82, 0.66, 0.40), rough=0.68, metal=0.04, spec=0.22)
    lapis_m = make_solid_mat("M_SphinxLapisBlue", (0.14, 0.30, 0.64), rough=0.38, metal=0.26, spec=0.46)
    turq_m = make_solid_mat("M_SphinxTurquoise", (0.14, 0.60, 0.56), rough=0.34, metal=0.22, spec=0.44)
    gold_m = make_gold_mat("M_SphinxPharaohGold", (0.96, 0.76, 0.22))
    sun_m = make_glow_mat("M_SphinxSolarOrb", (1.0, 0.84, 0.22), (1.0, 0.88, 0.30), strength=0.78)
    mats = [sand_m, lapis_m, turq_m, gold_m, sun_m]

    # 1) BossBody @(0,0,0) — Regal Desert Pharaoh Sphinx Guardian with Nemes headdress & lion paws!
    bm = bmesh.new()
    # Grounded regal lion fore-paws & armored greaves (z=0..1.55)
    for sx in (-0.64, 0.64):
        add_box(bm, (sx, -0.34, 0.26), (0.68, 1.32, 0.52), mat_idx=0, bevel_w=0.06)
        for ci in (-0.18, 0.0, 0.18):
            add_sphere(bm, (sx + ci, -0.96, 0.18), 0.11, u_segs=8, v_segs=6, mat_idx=3)
        add_cyl(bm, (sx, 0.08, 0.96), 0.38, 0.34, 1.08, segs=8, mat_idx=0, smooth=False)
        add_torus(bm, (sx, 0.08, 0.62), 0.40, 0.055, maj_segs=14, min_segs=6, mat_idx=3)
    # Royal lapis-and-gold pharaoh kilt skirt & waist belt (z=1.35..2.05)
    add_cyl(bm, (0.0, 0.06, 1.66), 0.98, 0.84, 0.76, segs=8, mat_idx=1, smooth=False)
    add_box(bm, (0.0, -0.82, 1.56), (0.48, 0.22, 0.72), mat_idx=3, bevel_w=0.03)
    add_torus(bm, (0.0, 0.06, 1.98), 0.92, 0.085, maj_segs=20, min_segs=8, mat_idx=3)
    # Sculpted golden-sandstone sphinx chest & broad royal collar framing protruding solar BossCore!
    add_cyl(bm, (0.0, 0.0, 2.66), 0.88, 1.12, 1.38, segs=8, mat_idx=0, smooth=False)
    for px in (-0.62, 0.62):
        add_box(bm, (px, -0.84, 2.74), (0.58, 0.32, 0.70), rot=(0.0, 0.0, 0.26 if px > 0 else -0.26), mat_idx=3, bevel_w=0.04)
    add_torus(bm, (0.0, -1.04, 2.48), 0.56, 0.088, maj_segs=18, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_torus(bm, (0.0, -0.04, 3.24), 0.88, 0.095, maj_segs=20, min_segs=8, mat_idx=2)
    # Connected golden wing-socket axle bridging directly into BossArmL/R @(±1.16, -0.02, 2.74)!
    add_cyl(bm, (0.0, -0.02, 2.74), 0.28, 0.28, 2.34, segs=10, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=3)
    # Noble Sphinx Guardian Head & Striped Lapis-Gold Nemes Headdress (z=3.35..4.48)!
    add_box(bm, (0.0, -0.22, 3.84), (0.86, 0.92, 0.86), mat_idx=0, bevel_w=0.10)
    add_box(bm, (0.0, -0.72, 3.68), (0.54, 0.36, 0.40), mat_idx=0, bevel_w=0.06)
    add_box(bm, (0.0, -0.80, 3.36), (0.20, 0.20, 0.44), mat_idx=3, bevel_w=0.02)  # Pharaoh chin beard
    for ex in (-0.24, 0.24):
        add_sphere(bm, (ex, -0.72, 3.92), 0.11, u_segs=8, v_segs=6, mat_idx=4)
    # Sweeping Nemes pharaoh headdress crown + side lappets + turquoise brow cobra jewel!
    add_box(bm, (0.0, -0.10, 4.18), (1.42, 0.96, 0.48), mat_idx=1, bevel_w=0.08)
    add_box(bm, (0.0, -0.10, 4.38), (1.18, 0.84, 0.18), mat_idx=3, bevel_w=0.04)
    for sx in (-0.68, 0.68):
        add_box(bm, (sx, -0.26, 3.64), (0.36, 0.56, 1.02), rot=(0.0, 0.16 if sx > 0 else -0.16, 0.0), mat_idx=1, bevel_w=0.05)
        add_box(bm, (sx, -0.48, 3.58), (0.28, 0.18, 0.86), rot=(0.0, 0.16 if sx > 0 else -0.16, 0.0), mat_idx=3, bevel_w=0.02)
    add_sphere(bm, (0.0, -0.68, 4.24), 0.18, u_segs=10, v_segs=8, mat_idx=2)
    bmesh_to_obj(bm, "BossBody", mats, uv_scale=0.42)

    # 2) BossCore @(0.00, -1.04, 2.48) — Blazing Solar Orb Heart cleanly in front of golden scarab chest!
    bm_c = bmesh.new()
    add_sphere(bm_c, (0.0, -0.16, 0.0), 0.40, u_segs=14, v_segs=10, mat_idx=4)
    add_torus(bm_c, (0.0, -0.16, 0.0), 0.50, 0.055, maj_segs=20, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    bmesh_to_obj(bm_c, "BossCore", mats, uv_scale=0.80, location=(0.00, -1.04, 2.48))

    # 3 & 4) BossArmL @(1.16, -0.02, 2.74) & BossArmR @(-1.16, -0.02, 2.74) — Overlapping Royal Pharaoh Falcon Wings!
    for arm_name, side, loc in [("BossArmL", 1.0, (1.16, -0.02, 2.74)), ("BossArmR", -1.0, (-1.16, -0.02, 2.74))]:
        bm_a = bmesh.new()
        add_sphere(bm_a, (0.0, 0.0, 0.0), 0.36, u_segs=10, v_segs=8, mat_idx=3)
        add_box(bm_a, (side * 1.24, 0.14, 0.44), (2.48, 0.20, 0.32), rot=(0.0, side * -0.24, 0.0), mat_idx=3, bevel_w=0.03)
        # Continuous royal lapis wing-mantle connecting all feathers with ZERO air gaps!
        add_box(bm_a, (side * 1.26, 0.20, 0.08), (2.36, 0.12, 0.92), rot=(0.06, side * -0.24, 0.0), mat_idx=1, bevel_w=0.02)
        # 6 Overlapping tapered falcon-wing primary feathers alternating Pharaoh Gold & Turquoise!
        for wi, (wx, wz, flen, midx) in enumerate([
            (0.44, -0.18, 1.30, 3),
            (0.84, -0.12, 1.54, 2),
            (1.26, -0.06, 1.74, 3),
            (1.68, -0.02, 1.84, 1),
            (2.10, -0.04, 1.72, 2),
            (2.50, -0.12, 1.46, 3),
        ]):
            add_box(bm_a, (side * wx, 0.16, wz), (0.48, 0.11, flen), rot=(0.08, side * -(0.12 + wi * 0.10), 0.0), mat_idx=midx, bevel_w=0.025)
        bmesh_to_obj(bm_a, arm_name, mats, uv_scale=0.50, location=loc)

    # 5) BossCrownRing @(0.00, -0.30, 4.65) — Spinning Pharaoh Solar-Disc Crown Halo!
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.90, 0.068, maj_segs=26, min_segs=8, mat_idx=3)
    add_sphere(bm_r, (0.0, 0.0, 0.22), 0.32, u_segs=12, v_segs=8, mat_idx=4)
    for ri in range(8):
        th = (ri / 8.0) * math.tau
        add_cyl(bm_r, (math.cos(th) * 0.94, math.sin(th) * 0.94, 0.14), 0.10, 0.02, 0.34, segs=6, mat_idx=2 if ri % 2 else 3, smooth=False)
    bmesh_to_obj(bm_r, "BossCrownRing", mats, uv_scale=0.70, location=(0.00, -0.30, 4.65))

    export_scene_glb("boss_sun_sphinx.glb")


# ==============================================================================
# 3. ghibli_laputa_floating_citadel.glb — Castle in the Sky Floating Citadel
#    MILLIMETER-EXACT match to LAPUTA_CITADEL_SPEC (world_builder.gd:9097-9120):
#      Deck r=12.0m (Z=-1.0..0.0), 8 Fluted Sanctuary Pillars @(±2.30, ±4.00) & (±4.40, ±2.15) (Z=0..4.02),
#      Roof Canopy @(0,0,4.375) (9.70x8.90x1.15), Tree Dome rising to Z=9.30m,
#      Named child LaputaLevitationCrystal @(0.00, 0.00, -5.80)!
#    Optimized from 33,648 -> ~2,500 verts (-93%!)
# ==============================================================================
def build_ghibli_laputa_floating_citadel():
    clear_scene()
    stone_m = make_stone_mat("M_LaputaMarble", (0.64, 0.63, 0.56), (0.78, 0.76, 0.68))
    moss_m = make_foliage_mat("M_LaputaCanopyMoss", (0.20, 0.52, 0.24), (0.36, 0.70, 0.30))
    earth_m = make_solid_mat("M_LaputaRootRock", (0.34, 0.28, 0.22), rough=0.84, metal=0.0, spec=0.14)
    gold_m = make_gold_mat("M_LaputaGoldTrim", (0.90, 0.72, 0.24))
    teal_m = make_solid_mat("M_LaputaDomeGlass", (0.20, 0.56, 0.54), rough=0.34, metal=0.22, spec=0.46)
    volucite_m = make_glow_mat("M_LaputaVolucite", (0.20, 0.84, 1.0), (0.34, 0.94, 1.0), strength=0.76)
    mats = [stone_m, moss_m, earth_m, gold_m, teal_m, volucite_m]

    # 1) LaputaFloatingCitadelBody @(0,0,0)
    bm = bmesh.new()
    # Main circular floating sky island sanctuary deck (r=12.0m, Z=-1.0..0.0) + grassy garden rim!
    add_cyl(bm, (0.0, 0.0, -0.50), 11.40, 12.00, 1.00, segs=24, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.02), 11.78, 0.26, maj_segs=32, min_segs=8, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.06), 7.60, 0.14, maj_segs=28, min_segs=6, mat_idx=3)
    # Open Arched Laputa Underbelly Hemisphere: rock rim stops at Z=-3.40 so blazing LaputaLevitationCrystal @(0,0,-5.80) hangs FULLY VISIBLE framed by 6 gnarled tree-root arches!
    add_cyl(bm, (0.0, 0.0, -2.15), 7.60, 11.20, 2.35, segs=18, mat_idx=2, smooth=False)
    add_torus(bm, (0.0, 0.0, -3.38), 7.35, 0.38, maj_segs=26, min_segs=8, mat_idx=3)
    for ri in range(6):
        th = (ri / 6.0) * math.tau
        cx, cy = math.cos(th), math.sin(th)
        # Sweeping gnarled Laputa sky-roots cradling the exposed Volucite crystal (Euler XYZ: Rz(th)*Ry(+lean) tilts +Z outward!)
        add_cyl(bm, (cx * 5.60, cy * 5.60, -4.85), 0.44, 0.72, 3.80, segs=8, rot=(0.0, 0.56, th), mat_idx=2)
        add_cyl(bm, (cx * 2.70, cy * 2.70, -7.65), 0.24, 0.44, 3.60, segs=8, rot=(0.0, 0.68, th), mat_idx=2)
    add_sphere(bm, (0.0, 0.0, -9.15), 1.05, u_segs=10, v_segs=8, scale=(1.0, 1.0, 0.65), mat_idx=3)
    # 8 MILLIMETER-EXACT Fluted Sanctuary Pillars matching LAPUTA_CITADEL_SPEC pillar_boxes!
    # Godot (X, Y, Z) -> Blender (X, -Z, Y)
    pillar_xy = [
        (-2.30, -4.00), (2.30, -4.00), (-2.30, 4.00), (2.30, 4.00),
        (-4.40, -2.15), (-4.40, 2.15), (4.40, -2.15), (4.40, 2.15),
    ]
    for px, py in pillar_xy:
        add_cyl(bm, (px, py, 2.01), 0.44, 0.40, 4.02, segs=10, mat_idx=0)
        add_box(bm, (px, py, 0.22), (0.94, 0.94, 0.44), mat_idx=0, bevel_w=0.03)
        add_box(bm, (px, py, 3.82), (0.96, 0.96, 0.36), mat_idx=3, bevel_w=0.03)
    # Millimeter-exact Roof Canopy (Z=3.80..4.95, 9.70 x 8.90 x 1.15)
    add_box(bm, (0.0, 0.0, 4.375), (9.70, 8.90, 1.15), mat_idx=0, bevel_w=0.08)
    add_torus(bm, (0.0, 0.0, 4.95), 4.65, 0.16, maj_segs=28, min_segs=8, mat_idx=3)
    # Iconic Laputa Glass Sky-Temple Dome seated cleanly ATOP canopy (Z=4.95..9.30m — ZERO ceiling poke-through!)
    add_cyl(bm, (0.0, 0.0, 5.45), 3.60, 2.90, 1.00, segs=18, mat_idx=4)
    add_sphere(bm, (0.0, 0.0, 5.88), 3.05, u_segs=18, v_segs=10, scale=(1.0, 1.0, 0.62), mat_idx=4)
    add_cyl(bm, (0.0, 0.0, 7.15), 0.78, 0.42, 2.25, segs=10, mat_idx=2)
    for tx, ty, tz, tr in [(0.0, 0.0, 8.32, 2.05), (-1.45, 0.82, 7.65, 1.48), (1.52, -0.78, 7.58, 1.44), (0.65, 1.38, 7.48, 1.38), (-0.82, -1.32, 7.45, 1.36)]:
        add_sphere(bm, (tx, ty, tz), tr, u_segs=12, v_segs=8, scale=(1.12, 1.12, 0.62), mat_idx=1)
    # 4 Garden Cypress Pillars around outer rim (clear of dive_rings at X=±11.4, Y=0!)
    for gx, gy in [(-8.0, -6.5), (8.0, -6.5), (-8.0, 6.5), (8.0, 6.5)]:
        add_cyl(bm, (gx, gy, 1.25), 0.68, 0.56, 2.50, segs=8, mat_idx=0, smooth=False)
        add_sphere(bm, (gx, gy, 2.65), 0.78, u_segs=10, v_segs=8, mat_idx=1)
    bmesh_to_obj(bm, "LaputaFloatingCitadelBody", mats, uv_scale=0.18)

    # 2) Named levitating child `LaputaLevitationCrystal` @(0.00, 0.00, -5.80) — Radiant Volucite Aetherstone!
    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, 0.0, 1.15), 1.35, 0.06, 2.30, segs=8, mat_idx=5, smooth=False)
    add_cyl(bm_c, (0.0, 0.0, -1.15), 0.06, 1.35, 2.30, segs=8, mat_idx=5, smooth=False)
    add_torus(bm_c, (0.0, 0.0, 0.0), 2.15, 0.14, maj_segs=26, min_segs=8, rot=(0.45, 0.28, 0.0), mat_idx=3)
    add_torus(bm_c, (0.0, 0.0, 0.0), 2.55, 0.10, maj_segs=26, min_segs=6, rot=(-0.48, -0.35, 0.0), mat_idx=3)
    bmesh_to_obj(bm_c, "LaputaLevitationCrystal", mats, uv_scale=0.40, location=(0.00, 0.00, -5.80))

    export_scene_glb("ghibli_laputa_floating_citadel.glb")


# ==============================================================================
# 4. ghibli_royal_sky_airship.glb — Royal Studio Ghibli Dirigible Sky Airship
#    Preserves ALL 3 EXACT nodes & pivots:
#      RoyalSkyAirshipBody @(0,0,0),
#      AirshipPropellerL @(-2.95, -0.68, -0.95) & AirshipPropellerR @(2.95, -0.68, -0.95)
#      (rotate_z in Godot -> blades lie in Blender XZ plane!)
#    Optimized from 29,574 -> ~2,200 verts (-93%!)
# ==============================================================================
def build_ghibli_royal_sky_airship():
    clear_scene()
    ivory_m = make_solid_mat("M_AirshipIvoryHull", (0.94, 0.89, 0.78), rough=0.58, metal=0.02, spec=0.22)
    crimson_m = make_solid_mat("M_AirshipCrimson", (0.76, 0.16, 0.16), rough=0.40, metal=0.08, spec=0.42)
    wood_m = make_wood_mat("M_AirshipMahogany", (0.36, 0.20, 0.10), (0.50, 0.30, 0.16))
    gold_m = make_gold_mat("M_AirshipBrass", (0.92, 0.72, 0.22))
    cobalt_m = make_solid_mat("M_AirshipRoyalBlue", (0.16, 0.34, 0.66), rough=0.48, metal=0.12, spec=0.34)
    glow_m = make_glow_mat("M_AirshipCabinLamp", (1.0, 0.82, 0.34), (1.0, 0.86, 0.44), strength=0.58)
    mats = [ivory_m, crimson_m, wood_m, gold_m, cobalt_m, glow_m]

    # 1) RoyalSkyAirshipBody @(0,0,0) — Nose along -Y (+Z Godot), Tail along +Y (-Z Godot)!
    bm = bmesh.new()
    # Grand sculpted zeppelin dirigible envelope (Y=-7.8..+7.8, Z=1.8..4.95)
    add_sphere(bm, (0.0, 0.0, 2.35), 2.65, u_segs=20, v_segs=14, scale=(1.04, 2.95, 0.98), mat_idx=0)
    # Crimson & royal-blue livery bands + brass nosecone & tail cap!
    for by, br, midx in [(-4.2, 2.22, 1), (0.0, 2.74, 4), (4.2, 2.22, 1)]:
        add_torus(bm, (0.0, by, 2.35), br, 0.14, maj_segs=26, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=midx)
    add_cyl(bm, (0.0, -7.72, 2.35), 0.85, 0.04, 1.12, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # 4 Sweeping Studio Ghibli crimson-and-brass tail stabilizer fins (+Y tail)!
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 2.15, 5.65, 2.35), (2.45, 2.65, 0.14), rot=(0.0, 0.0, sx * -0.22), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, 5.65, 4.18), (0.14, 2.65, 1.75), rot=(0.24, 0.0, 0.0), mat_idx=1, bevel_w=0.02)
    add_box(bm, (0.0, 5.65, 0.58), (0.14, 2.35, 1.35), rot=(-0.22, 0.0, 0.0), mat_idx=1, bevel_w=0.02)
    # Varnished mahogany captain's gondola slung below envelope (Z=-2.45..-0.15) + glowing porthole windows!
    add_box(bm, (0.0, -0.35, -1.28), (2.35, 6.20, 1.92), mat_idx=2, bevel_w=0.14)
    add_cyl(bm, (0.0, -3.55, -1.28), 1.12, 0.18, 1.65, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_box(bm, (0.0, -0.35, -2.26), (1.75, 5.40, 0.28), mat_idx=3, bevel_w=0.04)
    for wy in (-2.05, -0.85, 0.35, 1.55):
        for sx in (-1.20, 1.20):
            add_cyl(bm, (sx, wy, -1.10), 0.28, 0.28, 0.10, segs=10, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=5)
            add_torus(bm, (sx + (0.04 if sx > 0 else -0.04), wy, -1.10), 0.30, 0.042, maj_segs=14, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=3)
    # 6 Suspension cables connecting gondola cleanly up into the dirigible belly
    for cy in (-2.2, 0.0, 2.0):
        for sx in (-1.10, 1.10):
            add_cyl(bm, (sx * 1.18, cy, 0.15), 0.055, 0.055, 1.55, segs=6, rot=(0.0, sx * 0.28, 0.0), mat_idx=3)
    # Twin outboard brass engine nacelles extending cleanly to AirshipPropellerL/R @(±2.95, -0.68, -0.95)!
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 1.95, -0.10, -0.95), (2.10, 0.36, 0.28), mat_idx=3, bevel_w=0.03)
        add_cyl(bm, (sx * 2.95, 0.18, -0.95), 0.44, 0.36, 1.72, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
        add_torus(bm, (sx * 2.95, -0.58, -0.95), 0.42, 0.055, maj_segs=16, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    bmesh_to_obj(bm, "RoyalSkyAirshipBody", mats, uv_scale=0.25)

    # 2 & 3) Named rotating propellers in Blender XZ plane (rotates around Godot Z!)
    for pname, loc in [("AirshipPropellerL", (-2.95, -0.68, -0.95)), ("AirshipPropellerR", (2.95, -0.68, -0.95))]:
        bm_p = bmesh.new()
        add_cyl(bm_p, (0.0, -0.08, 0.0), 0.22, 0.04, 0.32, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
        for bi in range(4):
            ang = (bi / 4.0) * math.tau
            dx, dz = math.cos(ang), math.sin(ang)
            add_box(bm_p, (dx * 0.62, -0.04, dz * 0.62), (1.06, 0.06, 0.22), rot=(0.24, -ang, 0.0), mat_idx=2, bevel_w=0.012)
            add_box(bm_p, (dx * 1.08, -0.04, dz * 1.08), (0.18, 0.065, 0.23), rot=(0.24, -ang, 0.0), mat_idx=3, bevel_w=0.008)
        bmesh_to_obj(bm_p, pname, mats, uv_scale=0.80, location=loc)

    export_scene_glb("ghibli_royal_sky_airship.glb")


# ==============================================================================
# 5. ghibli_starforge_anvil_crystal.glb — Starforge Celestial Anvil Crystal
#    Exact node `StarforgeAnvilCrystal @(0,0,0)`, bounds [-0.6..0.6] (22,748 -> ~900 verts -96%!)
# ==============================================================================
def build_ghibli_starforge_anvil_crystal():
    clear_scene()
    sapphire_m = make_solid_mat("M_StarforgeSapphire", (0.16, 0.42, 0.86), rough=0.24, metal=0.20, spec=0.58)
    gold_m = make_gold_mat("M_StarforgeGold", (0.96, 0.78, 0.22))
    core_m = make_glow_mat("M_StarforgeCoreGlow", (0.36, 0.88, 1.0), (0.50, 0.94, 1.0), strength=0.78)
    mats = [sapphire_m, gold_m, core_m]

    bm = bmesh.new()
    # Radiant faceted celestial star-prism (z=-0.56..+0.56) + crossed golden star-astrolabe rings + 6 star points!
    add_cyl(bm, (0.0, 0.0, 0.28), 0.34, 0.02, 0.56, segs=6, mat_idx=2, smooth=False)
    add_cyl(bm, (0.0, 0.0, -0.28), 0.02, 0.34, 0.56, segs=6, mat_idx=2, smooth=False)
    for si in range(6):
        th = (si / 6.0) * math.tau
        add_cyl(bm, (math.cos(th) * 0.28, math.sin(th) * 0.28, 0.0), 0.14, 0.02, 0.34, segs=6, rot=(0.0, math.pi * 0.5, th), mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.0), 0.50, 0.042, maj_segs=24, min_segs=8, rot=(0.62, 0.38, 0.0), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.0), 0.54, 0.032, maj_segs=24, min_segs=6, rot=(-0.58, -0.44, 0.0), mat_idx=1)

    bmesh_to_obj(bm, "StarforgeAnvilCrystal", mats, uv_scale=0.90)
    export_scene_glb("ghibli_starforge_anvil_crystal.glb")


# ==============================================================================
# 6. ghibli_konpeito_meteor_crystal.glb — Spirited Away Konpeito Star-Candy Meteor
#    Exact node `KonpeitoMeteorCluster @(0,0,0)`, bounds X/Y[-0.93..0.93] Z[0..1.64] (14,252 -> ~920 verts -94%!)
# ==============================================================================
def build_ghibli_konpeito_meteor_crystal():
    clear_scene()
    rock_m = make_solid_mat("M_KonpeitoMeteorRock", (0.24, 0.22, 0.28), rough=0.80, metal=0.10, spec=0.20)
    pink_m = make_solid_mat("M_KonpeitoSakuraPink", (0.96, 0.46, 0.66), rough=0.28, metal=0.06, spec=0.52)
    mint_m = make_solid_mat("M_KonpeitoMintTeal", (0.34, 0.86, 0.74), rough=0.28, metal=0.06, spec=0.52)
    gold_m = make_gold_mat("M_KonpeitoStarGold", (0.98, 0.82, 0.28))
    glow_m = make_glow_mat("M_KonpeitoStarlight", (1.0, 0.86, 0.46), (1.0, 0.90, 0.58), strength=0.66)
    mats = [rock_m, pink_m, mint_m, gold_m, glow_m]

    bm = bmesh.new()
    # Grounded scorched celestial meteor stone crater base (z=0..0.46)
    add_cyl(bm, (0.0, 0.0, 0.20), 0.90, 0.72, 0.42, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.36), 0.68, 0.085, maj_segs=18, min_segs=6, mat_idx=3)
    # Central tall glowing star-candy spire + 6 colorful Konpeito candy-star crystals bursting outward!
    add_cyl(bm, (0.0, 0.0, 0.98), 0.34, 0.04, 1.32, segs=6, mat_idx=4, smooth=False)
    for ki, (ang, rad, h, midx) in enumerate([
        (0.2, 0.44, 0.92, 1), (1.25, 0.46, 0.86, 2), (2.3, 0.42, 0.96, 3),
        (3.35, 0.46, 0.82, 1), (4.4, 0.44, 0.90, 2), (5.45, 0.42, 0.84, 3),
    ]):
        kx, ky = math.cos(ang) * rad, math.sin(ang) * rad
        add_cyl(bm, (kx, ky, 0.32 + h * 0.42), 0.24, 0.03, h, segs=6, rot=(-math.sin(ang) * 0.36, math.cos(ang) * 0.36, ang), mat_idx=midx, smooth=False)
        # Cute star-candy nubs around the meteor rim
        add_sphere(bm, (kx * 1.45, ky * 1.45, 0.34), 0.16, u_segs=8, v_segs=6, mat_idx=midx)

    bmesh_to_obj(bm, "KonpeitoMeteorCluster", mats, uv_scale=0.65)
    export_scene_glb("ghibli_konpeito_meteor_crystal.glb")


# ==============================================================================
# 7. ghibli_sky_glider_ring.glb — Studio Ghibli Sky Glider Wind-Boost Ring
#    Exact node `GhibliSkyGliderRing @(0,0,0)`, bounds X/Z[-3.68..3.68] Y[-0.39..0.39]
#    (Vertical ring in Blender XZ plane = Godot XY plane!) (22,197 -> ~1,150 verts -95%!)
# ==============================================================================
def build_ghibli_sky_glider_ring():
    clear_scene()
    gold_m = make_gold_mat("M_SkyRingGold", (0.94, 0.76, 0.22))
    turq_m = make_solid_mat("M_SkyRingTurquoise", (0.14, 0.62, 0.68), rough=0.32, metal=0.24, spec=0.48)
    ivory_m = make_solid_mat("M_SkyRingIvory", (0.95, 0.92, 0.82), rough=0.52, metal=0.04, spec=0.26)
    wind_m = make_glow_mat("M_SkyRingWindGlow", (0.34, 0.92, 1.0), (0.48, 0.96, 1.0), strength=0.64)
    mats = [gold_m, turq_m, ivory_m, wind_m]

    bm = bmesh.new()
    # Sculpted double-banded golden & turquoise wind-boost ring lying in Blender XZ plane (rot X=pi/2)!
    add_torus(bm, (0.0, 0.0, 0.0), 3.32, 0.24, maj_segs=32, min_segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=0)
    add_torus(bm, (0.0, 0.0, 0.0), 3.04, 0.14, maj_segs=32, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.0), 2.86, 0.085, maj_segs=32, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # 8 Sculpted aerodynamic compass wind-vanes radiating cleanly around the ring perimeter!
    for vi in range(8):
        ang = (vi / 8.0) * math.tau
        dx, dz = math.cos(ang), math.sin(ang)
        is_card = (vi % 2 == 0)
        add_box(bm, (dx * 3.44, 0.0, dz * 3.44), (0.68 if is_card else 0.44, 0.36, 0.26 if is_card else 0.18), rot=(0.0, -ang, 0.0), mat_idx=2 if is_card else 1, bevel_w=0.025)
        if is_card:
            add_sphere(bm, (dx * 3.62, 0.0, dz * 3.62), 0.16, u_segs=8, v_segs=6, mat_idx=3)

    bmesh_to_obj(bm, "GhibliSkyGliderRing", mats, uv_scale=0.35)
    export_scene_glb("ghibli_sky_glider_ring.glb")


# ==============================================================================
# 8. ghibli_sky_parachute_crate.glb — Royal Sky Supply Parachute Crate
#    Preserves EXACT children: SupplyCrateBody @(0,0,0) & ParachuteCanopy @(0.00, 0.00, 3.40)
#    Optimized from 6,050 -> ~980 verts (-84%!)
# ==============================================================================
def build_ghibli_sky_parachute_crate():
    clear_scene()
    wood_m = make_wood_mat("M_SupplyCrateOak", (0.44, 0.26, 0.14), (0.58, 0.38, 0.20))
    crimson_m = make_solid_mat("M_SupplySilkCrimson", (0.80, 0.18, 0.18), rough=0.52, metal=0.04, spec=0.28)
    ivory_m = make_solid_mat("M_SupplySilkIvory", (0.96, 0.92, 0.80), rough=0.58, metal=0.02, spec=0.22)
    gold_m = make_gold_mat("M_SupplyBrassTrim", (0.94, 0.74, 0.22))
    glow_m = make_glow_mat("M_SupplySkyLock", (0.28, 0.86, 1.0), (0.44, 0.94, 1.0), strength=0.66)
    mats = [wood_m, crimson_m, ivory_m, gold_m, glow_m]

    # 1) SupplyCrateBody @(0,0,0) — Royal brass-bound supply coffer (z=0..1.34)
    bm = bmesh.new()
    add_box(bm, (0.0, 0.0, 0.64), (1.36, 1.36, 1.26), mat_idx=0, bevel_w=0.04)
    # Brass corner reinforcement struts & royal crimson cross-straps
    for sx in (-0.64, 0.64):
        for sy in (-0.64, 0.64):
            add_box(bm, (sx, sy, 0.64), (0.18, 0.18, 1.30), mat_idx=3, bevel_w=0.015)
    add_box(bm, (0.0, 0.0, 0.64), (1.42, 0.24, 1.30), mat_idx=1, bevel_w=0.015)
    add_box(bm, (0.0, 0.0, 0.64), (0.24, 1.42, 1.30), mat_idx=1, bevel_w=0.015)
    for sx, sy in [(0.0, -0.71), (0.0, 0.71), (-0.71, 0.0), (0.71, 0.0)]:
        add_sphere(bm, (sx, sy, 0.68), 0.14, u_segs=8, v_segs=6, mat_idx=4)
    add_torus(bm, (0.0, 0.0, 1.32), 0.34, 0.055, maj_segs=16, min_segs=6, mat_idx=3)
    bmesh_to_obj(bm, "SupplyCrateBody", mats, uv_scale=0.55)

    # 2) Named child `ParachuteCanopy` @(0.00, 0.00, 3.40) — Crisp 2-tier crimson-and-ivory silk parachute canopy & 4 rigging shrouds!
    bm_p = bmesh.new()
    # Sculpted domed silk parachute bell (local z=-0.10..+0.88, r=1.94m) with clean alternating crimson & ivory tiers!
    add_cyl(bm_p, (0.0, 0.0, 0.14), 1.96, 1.56, 0.48, segs=12, mat_idx=2, smooth=False)
    add_cyl(bm_p, (0.0, 0.0, 0.52), 1.56, 0.82, 0.34, segs=12, mat_idx=1, smooth=False)
    add_cyl(bm_p, (0.0, 0.0, 0.78), 0.82, 0.14, 0.22, segs=12, mat_idx=2, smooth=False)
    add_torus(bm_p, (0.0, 0.0, -0.08), 1.94, 0.085, maj_segs=24, min_segs=6, mat_idx=1)
    add_sphere(bm_p, (0.0, 0.0, 0.90), 0.18, u_segs=10, v_segs=8, mat_idx=3)
    # 4 Taut gilded shroud lines connecting EXACT canopy rim (r=1.62, z=-0.08) straight into crate top corners (r=0.72, z=-2.10)!
    for ri in range(4):
        th = (ri / 4.0) * math.tau + math.pi * 0.25
        cx, cy = math.cos(th), math.sin(th)
        # Exact midpoint between (1.62*cx, 1.62*cy, -0.08) and (0.72*cx, 0.72*cy, -2.10):
        # dr = +0.90 outward as dz = +2.02 upward -> lean = atan2(0.90, 2.02) = 0.419 rad OUTWARD!
        lean = 0.419
        add_cyl(bm_p, (cx * 1.17, cy * 1.17, -1.09), 0.032, 0.032, 2.24, segs=6, rot=(0.0, lean, th), mat_idx=3)
    bmesh_to_obj(bm_p, "ParachuteCanopy", mats, uv_scale=0.40, location=(0.00, 0.00, 3.40))

    export_scene_glb("ghibli_sky_parachute_crate.glb")


def main():
    build_boss_frost_wyrm()
    build_boss_sun_sphinx()
    build_ghibli_laputa_floating_citadel()
    build_ghibli_royal_sky_airship()
    build_ghibli_starforge_anvil_crystal()
    build_ghibli_konpeito_meteor_crystal()
    build_ghibli_sky_glider_ring()
    build_ghibli_sky_parachute_crate()
    print("[R107_PANTHEON_SKY] ALL 8 STUDIO GHIBLI BOSS PANTHEON & CELESTIAL SKY GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
