"""
Round 94 (Phase 1) — Studio Ghibli In-Place Town & Treasure Chest Prop Overhaul (Blender 5.3.1)
Zero Cosmetic Churn! Replaces 8 legacy Dec-16 blocky town & prop GLBs in-place with handcrafted
Studio Ghibli painterly PBR models (100% packed textures, NULL_MAT=0, exact collider footprints):
  1. village/Well.glb          (Cobblestone Wishing Well + winch, bucket, turquoise water & shingle roof)
  2. village/MarketStand_1.glb (Bakery & Spice Market Stall + scalloped awning, bread/fruit baskets & jars)
  3. village/Bonfire_Lit.glb   (Stone-Ring Hearth Bonfire + charred logs, glowing embers & Calcifer flames)
  4. props/banner_blue.glb     (Royal Azure Guild Standard + stone plinth, sun finial, billowing swallowtail)
  5. props/banner_red.glb      (Royal Crimson Guild Standard + phoenix crest & golden tassels)
  6. props/torch_lit.glb       (Storybook Wrought-Iron Town Street Lantern + glowing amber Calcifer core)
  7. props/chest.glb           (Traveler's Ironbound Oak Treasure Chest + barrel lid & aquamarine clasp)
  8. props/chest_gold.glb      (Imperial Sun-Forged Royal Gold Chest + filigree & luminous sun-ruby gem)
"""

import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
VILLAGE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "village")
PROPS_DIR = os.path.join(PROJ_ROOT, "assets", "models", "props")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_emissive_mat(name, base_srgb, emit_srgb, emit_strength=2.2, roughness=0.25, metallic=0.0):
    mat = gpu_utils.make_ghibli_mat(name, base_srgb, roughness=roughness, metallic=metallic, spec=0.4)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emit_srgb[0], emit_srgb[1], emit_srgb[2], 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def make_wood_mat(name, low_c, hi_c, freq=8.0, roughness=0.76):
    def pixel_fn(u, v):
        pid = math.floor(u * freq)
        pvar = math.sin(pid * 13.71) * 0.055
        seam = 0.74 if abs(((u * freq) % 1.0) - 0.5) > 0.468 else 1.0
        g = (
            math.sin(v * math.tau * 3.0 + math.sin(u * math.tau * freq) * 0.7 + pid * 1.9) * 0.5
            + math.cos(u * math.tau * freq * 2.0 + v * 6.0) * 0.3
            + math.sin(v * math.tau * 10.0 + u * 5.0) * 0.2
        )
        t = max(0.0, min(1.0, 0.5 + g * 0.22 + pvar + (v - 0.5) * 0.14))
        return tuple(max(0.0, min(1.0, (low_c[i] * (1.0 - t) + hi_c[i] * t) * seam)) for i in range(3))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=roughness, metallic=0.0, spec=0.16)


def make_cobble_mat(name="V_CobbleStone"):
    def pixel_fn(u, v):
        row = math.floor(v * 7.0)
        off = 0.5 if (int(row) % 2 == 1) else 0.0
        col = math.floor((u * 6.0) + off)
        fu = ((u * 6.0) + off) % 1.0
        fv = (v * 7.0) % 1.0
        mortar = (fu < 0.075 or fu > 0.925 or fv < 0.095 or fv > 0.905)
        h = (math.sin(row * 17.3 + col * 31.7) * 0.5 + 0.5)
        n = math.sin(u * math.tau * 10.0 + v * math.tau * 8.0) * 0.04
        if mortar:
            return (0.19, 0.23, 0.18)
        base = [0.36 + h * 0.16 + n, 0.37 + h * 0.15 + n, 0.35 + h * 0.12 + n]
        # Subtle warm stone tint + moss near bottom
        moss = max(0.0, (0.28 - v) * 1.4)
        base[0] *= (1.0 - moss * 0.35)
        base[1] = min(1.0, base[1] + moss * 0.12)
        base[2] *= (1.0 - moss * 0.35)
        return tuple(max(0.0, min(1.0, x)) for x in base)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.88, metallic=0.0, spec=0.14)


def make_shingle_roof_mat(name="V_ShingleRoof"):
    def pixel_fn(u, v):
        row = math.floor(v * 9.0)
        off = 0.5 if (int(row) % 2 == 1) else 0.0
        col = math.floor(u * 10.0 + off)
        fu = (u * 10.0 + off) % 1.0
        fv = (v * 9.0) % 1.0
        h = math.sin(row * 19.1 + col * 27.3) * 0.5 + 0.5
        edge = 0.72 if (fv < 0.10 or fu < 0.06 or fu > 0.94) else 1.0
        base = [
            (0.56 + h * 0.18 + fv * 0.06) * edge,
            (0.24 + h * 0.09 + fv * 0.04) * edge,
            (0.16 + h * 0.05) * edge,
        ]
        return tuple(max(0.0, min(1.0, x)) for x in base)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.18)


def make_striped_awning_mat(name="V_AwningStriped", stripe_col=(0.76, 0.25, 0.18), cream_col=(0.94, 0.89, 0.77)):
    def pixel_fn(u, v):
        weave = math.sin(u * math.tau * 36.0) * math.sin(v * math.tau * 36.0) * 0.025
        is_stripe = (int(u * 10.0) % 2 == 0)
        base = stripe_col if is_stripe else cream_col
        shade = (v - 0.5) * 0.08
        return tuple(max(0.0, min(1.0, base[i] + weave + shade)) for i in range(3))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.84, metallic=0.0, spec=0.10)


def make_banner_tapestry_mat(name, primary_srgb, dark_srgb, gold_srgb=(0.94, 0.76, 0.28), emblem="crown"):
    """Painterly woven guild tapestry with golden border & central heraldic crest."""
    def pixel_fn(u, v):
        weave = math.sin(u * math.tau * 40.0) * math.sin(v * math.tau * 40.0) * 0.025
        # Border trim along left/right/top edges
        border = (u < 0.085 or u > 0.915 or v > 0.925 or (0.125 < u < 0.155) or (0.845 < u < 0.875))
        # Heraldic central crest around (0.5, 0.58)
        dx = (u - 0.50) * 2.2
        dy = (v - 0.58) * 1.9
        r = math.hypot(dx, dy)
        is_gold = border
        if 0.36 < r < 0.43:
            is_gold = True
        elif emblem == "crown":
            # Stylised diamond + three-peak royal crown silhouette inside crest
            if abs(dx) < 0.25 and -0.18 < dy < 0.06:
                is_gold = True
            if abs(dx) < 0.24 and 0.04 <= dy < 0.22:
                peak = 0.20 - abs((abs(dx) * 8.0) % 2.0 - 1.0) * 0.14
                if dy < peak:
                    is_gold = True
        else:
            # Radiant 8-point sun/phoenix star inside crest
            ang = math.atan2(dy, dx)
            star_r = 0.22 + 0.12 * math.cos(ang * 8.0)
            if r < star_r and r > 0.07:
                is_gold = True
            elif r <= 0.07:
                is_gold = True
        if is_gold:
            return tuple(max(0.0, min(1.0, gold_srgb[i] + weave * 0.6 + (v - 0.5) * 0.06)) for i in range(3))
        grad = max(0.0, min(1.0, v * 0.85 + 0.10))
        return tuple(max(0.0, min(1.0, dark_srgb[i] * (1.0 - grad) + primary_srgb[i] * grad + weave)) for i in range(3))

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.08, spec=0.18)


def make_iron_mat(name="V_WroughtIron"):
    def pixel_fn(u, v):
        h = math.sin(u * math.tau * 9.0 + math.cos(v * math.tau * 7.0)) * 0.035
        b = max(0.0, min(1.0, 0.20 + h + v * 0.05))
        return (b * 0.95, b * 0.98, b * 1.07)

    return gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.44, metallic=0.76, spec=0.38)


def make_gold_mat(name="V_BurnishedGold", rough=0.30):
    def pixel_fn(u, v):
        h = math.sin(u * math.tau * 8.0 + v * math.tau * 6.0) * 0.04
        return (
            max(0.0, min(1.0, 0.92 + h)),
            max(0.0, min(1.0, 0.72 + h * 0.8)),
            max(0.0, min(1.0, 0.24 + h * 0.5)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=rough, metallic=0.84, spec=0.48)


def apply_box_uvs(mesh, scale=1.35):
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = vco.x * scale + 0.5, vco.y * scale + 0.5
            elif ax >= ay:
                u, v = vco.y * scale + 0.5, vco.z * scale + 0.5
            else:
                u, v = vco.x * scale + 0.5, vco.z * scale + 0.5
            uv_layer.data[li].uv = (u % 1.0, max(0.0, min(1.0, v % 1.0)))


def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.010):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.001:
        edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = True


def add_cyl(bm, center, r1, r2, depth, segs=18, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_sphere(bm, center, radii, segs_u=14, segs_v=10, rot=(0.0, 0.0, 0.0), mat_idx=0):
    rx, ry, rz = radii
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((rx, ry, rz, 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs_u, v_segments=segs_v, radius=1.0, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = True


def add_torus(bm, center, major_r, minor_r, maj_segs=24, min_segs=10, rot=(0.0, 0.0, 0.0), mat_idx=0):
    rot_m = Euler(rot, "XYZ").to_matrix()
    c_vec = Vector(center)
    rings = []
    for i in range(maj_segs):
        th = (i / maj_segs) * math.tau
        ct, st = math.cos(th), math.sin(th)
        rv = []
        for j in range(min_segs):
            ph = (j / min_segs) * math.tau
            cp, sp = math.cos(ph), math.sin(ph)
            local = Vector(((major_r + minor_r * cp) * ct, (major_r + minor_r * cp) * st, minor_r * sp))
            rv.append(bm.verts.new(c_vec + (rot_m @ local)))
        rings.append(rv)
    for i in range(maj_segs):
        r0, r1 = rings[i], rings[(i + 1) % maj_segs]
        for j in range(min_segs):
            jn = (j + 1) % min_segs
            f = bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
            f.material_index = mat_idx
            f.smooth = True


def finalize_and_export(bm, obj_name, mats, out_path, uv_scale=1.35, custom_uv_fn=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(obj_name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for m in mats:
        mesh.materials.append(m)
    if custom_uv_fn is not None:
        custom_uv_fn(mesh)
    else:
        apply_box_uvs(mesh, scale=uv_scale)
    mesh.update()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.collection.objects.link(obj)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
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
    print(f"[R94_PROPS] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)})")


# 1. village/Well.glb (~1.12 x 1.12 x 1.48m -> ~2.24 x 2.96m at town scale=2.0)
def build_ghibli_well():
    clear_scene()
    stone_m = make_cobble_mat("V_Stone")
    water_m = make_emissive_mat("V_Water", (0.14, 0.62, 0.72), (0.12, 0.56, 0.66), emit_strength=0.45, roughness=0.12)
    wood_m = make_wood_mat("V_Timber", (0.34, 0.21, 0.11), (0.56, 0.37, 0.20), freq=7.0)
    roof_m = make_shingle_roof_mat("V_RoofRed")
    iron_m = make_iron_mat("V_Iron")
    rope_m = gpu_utils.make_ghibli_mat("V_Rope", (0.76, 0.64, 0.42), roughness=0.90)

    bm = bmesh.new()
    # Stepped circular cobblestone base plinth + hollow masonry well wall (ring of 14 rounded stone blocks x 3 courses!)
    add_cyl(bm, (0.0, 0.0, 0.04), 0.58, 0.56, 0.08, segs=20, mat_idx=0)
    rng = random.Random(9401)
    for course in range(3):
        cz = 0.14 + course * 0.135
        n_stones = 12
        for si in range(n_stones):
            ang = ((si + (0.5 if course % 2 else 0.0)) / n_stones) * math.tau
            r_mid = 0.44 + rng.uniform(-0.012, 0.012)
            sx = math.cos(ang) * r_mid
            sy = math.sin(ang) * r_mid
            add_box(bm, (sx, sy, cz), (0.14, 0.235, 0.128), rot=(0.0, 0.0, ang), mat_idx=0, bevel_w=0.018)
    # Smooth beveled top coping stone torus lip
    add_torus(bm, (0.0, 0.0, 0.50), 0.455, 0.072, maj_segs=24, min_segs=10, mat_idx=0)
    # Dark interior well shaft & shimmering turquoise water disc
    add_cyl(bm, (0.0, 0.0, 0.24), 0.38, 0.38, 0.44, segs=20, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.41), 0.375, 0.375, 0.03, segs=20, mat_idx=1)

    # Twin timber roof support posts with diagonal knee braces
    for sx in (-1, 1):
        px = sx * 0.46
        add_box(bm, (px, 0.0, 0.80), (0.085, 0.085, 0.68), mat_idx=2, bevel_w=0.008)
        add_box(bm, (px - sx * 0.08, 0.0, 1.04), (0.20, 0.06, 0.06), rot=(0.0, sx * 0.72, 0.0), mat_idx=2, bevel_w=0.006)
        # Iron post collar strap
        add_box(bm, (px, 0.0, 0.56), (0.098, 0.098, 0.045), mat_idx=4, bevel_w=0.004)

    # Wooden windlass winch axle + coiled hemp rope + iron crank handle + hanging oak bucket!
    add_cyl(bm, (0.0, 0.0, 0.82), 0.042, 0.042, 0.94, segs=14, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 0.82), 0.068, 0.068, 0.26, segs=16, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=5)
    # Crank arm + handle on +X side
    add_box(bm, (0.54, 0.0, 0.82), (0.04, 0.04, 0.18), rot=(0.4, 0.0, 0.0), mat_idx=4, bevel_w=0.004)
    add_cyl(bm, (0.61, 0.05, 0.89), 0.022, 0.022, 0.14, segs=10, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    # Hanging vertical rope + oak bucket perched cleanly above water
    add_cyl(bm, (0.08, 0.0, 0.68), 0.012, 0.012, 0.28, segs=8, mat_idx=5)
    add_cyl(bm, (0.08, 0.0, 0.54), 0.088, 0.105, 0.17, segs=14, mat_idx=2)
    add_torus(bm, (0.08, 0.0, 0.58), 0.102, 0.008, maj_segs=16, min_segs=6, mat_idx=4)
    add_torus(bm, (0.08, 0.0, 0.49), 0.092, 0.008, maj_segs=16, min_segs=6, mat_idx=4)

    # Storybook pitched gable roof with thick carved ridge beam & scalloped shingle slopes
    add_box(bm, (0.0, 0.0, 1.41), (1.16, 0.09, 0.09), mat_idx=2, bevel_w=0.010)
    for sy in (-1, 1):
        add_box(bm, (0.0, sy * 0.28, 1.24), (1.14, 0.66, 0.075), rot=(-sy * 0.62, 0.0, 0.0), mat_idx=3, bevel_w=0.012)
        # Decorative timber bargeboard eaves
        for sx in (-1, 1):
            add_box(bm, (sx * 0.55, sy * 0.28, 1.22), (0.055, 0.68, 0.09), rot=(-sy * 0.62, 0.0, 0.0), mat_idx=2, bevel_w=0.006)
    # Gable cross-beam & decorative finial knob
    add_box(bm, (0.0, 0.0, 1.12), (1.02, 0.08, 0.08), mat_idx=2, bevel_w=0.008)
    for sx in (-1, 1):
        add_sphere(bm, (sx * 0.58, 0.0, 1.44), (0.055, 0.055, 0.065), mat_idx=4)

    finalize_and_export(bm, "Well", [stone_m, water_m, wood_m, roof_m, iron_m, rope_m], os.path.join(VILLAGE_DIR, "Well.glb"), uv_scale=1.4)


# 2. village/MarketStand_1.glb (~1.42 x 1.04 x 1.32m -> ~3.1 x 2.9m at town scale=2.2)
def build_ghibli_market_stand():
    clear_scene()
    wood_m = make_wood_mat("V_Timber", (0.40, 0.25, 0.13), (0.65, 0.44, 0.24), freq=7.0)
    dark_m = make_wood_mat("V_DarkTimber", (0.24, 0.15, 0.08), (0.38, 0.24, 0.13), freq=6.0)
    awning_m = make_striped_awning_mat("V_AwningStriped", (0.78, 0.24, 0.17), (0.95, 0.90, 0.78))
    wicker_m = make_wood_mat("V_Wicker", (0.64, 0.48, 0.24), (0.82, 0.66, 0.36), freq=14.0, roughness=0.86)
    apple_m = gpu_utils.make_ghibli_mat("V_AppleRed", (0.86, 0.20, 0.16), roughness=0.42, spec=0.28)
    bread_m = gpu_utils.make_ghibli_mat("V_GoldenLoaf", (0.84, 0.58, 0.24), roughness=0.68, spec=0.18)
    jar_m = gpu_utils.make_ghibli_mat("V_CeramicTeal", (0.24, 0.56, 0.60), roughness=0.28, spec=0.40)

    bm = bmesh.new()
    w, d = 1.38, 0.88
    cnt_h = 0.48
    # Counter skirt box + overhanging plank tabletop + shelf bar
    add_box(bm, (0.0, 0.0, cnt_h * 0.5), (w - 0.10, d - 0.12, cnt_h - 0.04), mat_idx=0, bevel_w=0.010)
    add_box(bm, (0.0, 0.0, cnt_h + 0.025), (w + 0.04, d + 0.04, 0.06), mat_idx=1, bevel_w=0.010)
    # 4 sturdy timber canopy posts (taller at back, slightly sloped forward for rainwater runoff)
    for sx in (-1, 1):
        add_box(bm, (sx * (w * 0.46), -d * 0.44, 0.58), (0.075, 0.075, 1.16), mat_idx=1, bevel_w=0.008)
        add_box(bm, (sx * (w * 0.46), d * 0.44, 0.65), (0.075, 0.075, 1.30), mat_idx=1, bevel_w=0.008)
        # Side diagonal bracing
        add_box(bm, (sx * (w * 0.46), 0.0, 0.92), (0.055, d * 0.86, 0.055), rot=(-0.14, 0.0, 0.0), mat_idx=1, bevel_w=0.005)
    # Front/back top rafters
    add_box(bm, (0.0, -d * 0.44, 1.14), (w + 0.08, 0.06, 0.06), mat_idx=1, bevel_w=0.006)
    add_box(bm, (0.0, d * 0.44, 1.28), (w + 0.08, 0.06, 0.06), mat_idx=1, bevel_w=0.006)

    # Sloped striped canvas awning + clean flat hanging scalloped terracotta cloth valance (Pass 2: zero lollipop cylinders!)
    trim_m = gpu_utils.make_ghibli_mat("V_AwningTrim", (0.76, 0.23, 0.16), roughness=0.82, spec=0.12)
    add_box(bm, (0.0, 0.0, 1.24), (w + 0.18, d + 0.30, 0.085), rot=(-0.16, 0.0, 0.0), mat_idx=2, bevel_w=0.018)
    # Continuous front valance curtain strip + subtle notched pennant tabs along front eave
    add_box(bm, (0.0, -d * 0.5 - 0.12, 1.12), (w + 0.18, 0.036, 0.11), mat_idx=7, bevel_w=0.008)
    n_sc = 7
    sc_w = (w + 0.14) / n_sc
    for i in range(n_sc):
        sc_x = -(w + 0.14) * 0.5 + (i + 0.5) * sc_w
        add_box(bm, (sc_x, -d * 0.5 - 0.122, 1.055), (sc_w * 0.80, 0.030, 0.055), mat_idx=7, bevel_w=0.012)

    # 3 overflowing wicker baskets on the counter (red apples, golden bakery loaves, glazed teal spice jars!)
    # Basket 1 (left): Apples
    add_cyl(bm, (-0.42, -0.06, cnt_h + 0.10), 0.14, 0.18, 0.12, segs=14, mat_idx=3)
    for ax, ay, az in [(-0.46, -0.10, 0.17), (-0.37, -0.09, 0.17), (-0.42, -0.01, 0.18), (-0.42, -0.06, 0.22)]:
        add_sphere(bm, (ax, ay, cnt_h + az), (0.052, 0.052, 0.048), segs_u=10, segs_v=8, mat_idx=4)
    # Basket 2 (center): Golden Ghibli bakery boules & baguettes
    add_box(bm, (0.02, -0.04, cnt_h + 0.09), (0.34, 0.26, 0.10), mat_idx=3, bevel_w=0.012)
    add_sphere(bm, (-0.06, -0.04, cnt_h + 0.17), (0.095, 0.085, 0.065), segs_u=12, segs_v=8, mat_idx=5)
    add_sphere(bm, (0.09, -0.05, cnt_h + 0.16), (0.11, 0.065, 0.055), segs_u=12, segs_v=8, rot=(0.0, 0.0, 0.35), mat_idx=5)
    # Right side: Glazed teal ceramic spice jars
    for jx, jy, jr, jh in [(0.38, -0.08, 0.075, 0.18), (0.52, 0.02, 0.062, 0.15), (0.43, 0.14, 0.068, 0.16)]:
        add_sphere(bm, (jx, jy, cnt_h + 0.05 + jh * 0.42), (jr, jr, jh * 0.50), segs_u=12, segs_v=10, mat_idx=6)
        add_cyl(bm, (jx, jy, cnt_h + 0.05 + jh * 0.90), jr * 0.52, jr * 0.62, 0.05, segs=12, mat_idx=6)

    finalize_and_export(bm, "MarketStand_1", [wood_m, dark_m, awning_m, wicker_m, apple_m, bread_m, jar_m, trim_m], os.path.join(VILLAGE_DIR, "MarketStand_1.glb"), uv_scale=1.2)


# 3. village/Bonfire_Lit.glb (~0.78 x 0.78 x 0.56m -> ~1.7m wide at town scale=2.2)
def build_ghibli_bonfire():
    clear_scene()
    stone_m = make_cobble_mat("V_Stone")
    log_m = make_wood_mat("V_Log", (0.16, 0.10, 0.06), (0.34, 0.21, 0.12), freq=6.0, roughness=0.88)
    ember_m = make_emissive_mat("V_EmberBed", (0.68, 0.16, 0.04), (1.0, 0.32, 0.05), emit_strength=2.6, roughness=0.75)
    flame_outer = make_emissive_mat("V_Fire", (0.98, 0.44, 0.08), (1.0, 0.48, 0.08), emit_strength=2.8, roughness=0.35)
    flame_core = make_emissive_mat("V_FireCore", (1.0, 0.88, 0.32), (1.0, 0.90, 0.36), emit_strength=3.6, roughness=0.25)

    bm = bmesh.new()
    rng = random.Random(9403)
    # Ring of 12 organic hearth fieldstones
    for i in range(12):
        ang = (i / 12.0) * math.tau
        rad = 0.32 + rng.uniform(-0.025, 0.025)
        sx, sy = math.cos(ang) * rad, math.sin(ang) * rad
        add_sphere(bm, (sx, sy, 0.065), (0.095 + rng.uniform(-0.015, 0.02), 0.085, 0.072), segs_u=12, segs_v=8, rot=(0.0, 0.0, ang), mat_idx=0)
    # Glowing coal & ember mound at center
    add_sphere(bm, (0.0, 0.0, 0.05), (0.25, 0.25, 0.09), segs_u=16, segs_v=10, mat_idx=2)
    # 5 crossed oak firewood logs resting in teepee campfire stack
    for i in range(5):
        ang = (i / 5.0) * math.tau + 0.25
        lx, ly = math.cos(ang) * 0.12, math.sin(ang) * 0.12
        add_cyl(bm, (lx, ly, 0.13), 0.046, 0.040, 0.46, segs=12, rot=(0.0, 1.02, ang), mat_idx=1)

    # Sculpted curved Studio Ghibli Calcifer flame tongues (outer amber + inner bright gold core)
    def add_flame_tongue(cx, cy, base_z, rx, h, lean_x, lean_y, midx):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=12, radius=1.0)
        vset = set(ret["verts"])
        for v in ret["verts"]:
            t = (v.co.z + 1.0) * 0.5  # 0 bottom -> 1 tip
            taper = math.sin(t * math.pi) ** 0.65 * (1.0 - t * 0.68)
            sway = (t ** 1.6) * math.sin(t * 3.5) * 0.03
            vx = cx + v.co.x * rx * taper + lean_x * (t ** 1.5) + sway
            vy = cy + v.co.y * rx * taper + lean_y * (t ** 1.5)
            vz = base_z + t * h
            v.co = Vector((vx, vy, vz))
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = midx
                f.smooth = True

    add_flame_tongue(0.0, 0.0, 0.08, 0.19, 0.48, 0.03, -0.02, 3)
    add_flame_tongue(-0.08, 0.05, 0.08, 0.12, 0.34, -0.05, 0.03, 3)
    add_flame_tongue(0.09, -0.04, 0.08, 0.11, 0.31, 0.04, -0.04, 3)
    add_flame_tongue(0.0, 0.0, 0.10, 0.11, 0.30, 0.01, -0.01, 4)

    finalize_and_export(bm, "Bonfire_Lit", [stone_m, log_m, ember_m, flame_outer, flame_core], os.path.join(VILLAGE_DIR, "Bonfire_Lit.glb"), uv_scale=1.8)


# 4 & 5. props/banner_blue.glb & props/banner_red.glb (~1.26 x 0.42 x 3.68m)
def build_ghibli_guild_banner(filename, obj_name, primary_col, dark_col, emblem):
    clear_scene()
    stone_m = make_cobble_mat("Prop_StoneBase")
    wood_m = make_wood_mat("Prop_Timber", (0.28, 0.17, 0.09), (0.46, 0.30, 0.16), freq=6.0)
    gold_m = make_gold_mat("Prop_Brass", rough=0.32)
    cloth_m = make_banner_tapestry_mat("Prop_BannerCloth", primary_col, dark_col, emblem=emblem)

    bm = bmesh.new()
    # Octagonal stepped stone plinth base (grounded at Z=0)
    add_cyl(bm, (0.0, 0.0, 0.12), 0.34, 0.30, 0.24, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.28), 0.24, 0.20, 0.10, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.34), 0.12, 0.032, maj_segs=16, min_segs=8, mat_idx=2)

    # Turned dark-oak main standard pole + brass rings
    add_cyl(bm, (0.0, 0.0, 1.88), 0.068, 0.054, 3.24, segs=16, mat_idx=1)
    for rz in (1.20, 2.20, 3.30):
        add_torus(bm, (0.0, 0.0, rz), 0.068, 0.018, maj_segs=18, min_segs=8, mat_idx=2)

    # Ornate golden sun-crest finial spear at top (Z=3.48..3.74)
    add_sphere(bm, (0.0, 0.0, 3.48), (0.095, 0.095, 0.095), segs_u=14, segs_v=10, mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 3.63), 0.062, 0.006, 0.22, segs=10, mat_idx=2)

    # Carved brass crossbar with acorn end-caps at Z=3.26
    bar_w = 1.16
    add_cyl(bm, (0.0, 0.08, 3.26), 0.036, 0.036, bar_w, segs=14, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    for sx in (-1, 1):
        add_sphere(bm, (sx * (bar_w * 0.5 + 0.04), 0.08, 3.26), (0.062, 0.055, 0.055), segs_u=12, segs_v=8, mat_idx=2)
    # Decorative hanging rings along crossbar
    for ix in range(5):
        rx = -0.44 + ix * 0.22
        add_torus(bm, (rx, 0.08, 3.23), 0.046, 0.010, maj_segs=14, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)

    # Gently wind-billowing tapered swallowtail tapestry (two-sided thin solid cloth grid with dedicated exact UVs!)
    nx, nz = 12, 16
    cloth_w = 0.98
    z_top = 3.21
    z_bot = 1.24
    thick = 0.024
    front_grid = []
    back_grid = []
    cloth_verts_uv = {}
    for iz in range(nz + 1):
        tv = 1.0 - (iz / nz)  # 1 at top -> 0 at bottom
        f_row = []
        b_row = []
        for ix in range(nx + 1):
            tu = ix / nx  # 0 left -> 1 right
            # Slight graceful taper toward bottom + swallowtail V-notch at bottom center!
            taper_w = cloth_w * (0.94 + 0.06 * tv)
            x = (tu - 0.5) * taper_w
            notch = (1.0 - abs(tu - 0.5) * 2.0) * 0.34 * ((1.0 - tv) ** 2.2)
            z = z_bot + tv * (z_top - z_bot) + notch
            # Gentle Studio Ghibli breeze billow curve (anchored at top bar!)
            sway = (1.0 - tv) * (0.14 * math.sin((1.0 - tv) * math.pi * 1.15) + 0.035 * math.cos(tu * math.pi * 2.0))
            y_base = 0.11 + sway
            vf = bm.verts.new(Vector((x, y_base + thick * 0.5, z)))
            vb = bm.verts.new(Vector((x, y_base - thick * 0.5, z)))
            cloth_verts_uv[vf] = (tu, tv)
            cloth_verts_uv[vb] = (tu, tv)
            f_row.append(vf)
            b_row.append(vb)
        front_grid.append(f_row)
        back_grid.append(b_row)

    for iz in range(nz):
        for ix in range(nx):
            ff = bm.faces.new((front_grid[iz][ix], front_grid[iz + 1][ix], front_grid[iz + 1][ix + 1], front_grid[iz][ix + 1]))
            fb = bm.faces.new((back_grid[iz][ix + 1], back_grid[iz + 1][ix + 1], back_grid[iz + 1][ix], back_grid[iz][ix]))
            ff.material_index = 3
            fb.material_index = 3
            ff.smooth = True
            fb.smooth = True
    # Stitch outer hem edges
    for iz in range(nz):
        for col_i, flip in ((0, False), (nx, True)):
            a, b, c, d = front_grid[iz][col_i], back_grid[iz][col_i], back_grid[iz + 1][col_i], front_grid[iz + 1][col_i]
            fe = bm.faces.new((d, c, b, a) if flip else (a, b, c, d))
            fe.material_index = 3
    for ix in range(nx):
        fe = bm.faces.new((front_grid[nz][ix], back_grid[nz][ix], back_grid[nz][ix + 1], front_grid[nz][ix + 1]))
        fe.material_index = 3

    # 3 golden tassels hanging from the twin swallowtail tips + center notch
    for tx, tz in ((-0.44, 1.18), (0.0, 1.50), (0.44, 1.18)):
        add_cyl(bm, (tx, 0.16, tz), 0.022, 0.034, 0.11, segs=10, mat_idx=2)

    # Custom UV mapper preserving exact (0..1, 0..1) tapestry UVs on material 3!
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(obj_name + "_Mesh")
    # Store vertex-index UV table before freeing bm
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    v_uv_map = {v.index: uv for v, uv in cloth_verts_uv.items()}
    bm.to_mesh(mesh)
    bm.free()

    for m in [stone_m, wood_m, gold_m, cloth_m]:
        mesh.materials.append(m)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        if poly.material_index == 3:
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                uv_layer.data[li].uv = v_uv_map.get(vi, (0.5, 0.5))
        else:
            for li in poly.loop_indices:
                vco = mesh.vertices[mesh.loops[li].vertex_index].co
                uv_layer.data[li].uv = ((vco.x * 1.4 + 0.5) % 1.0, (vco.z * 1.4) % 1.0)
    mesh.update()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.collection.objects.link(obj)
    out_path = os.path.join(PROPS_DIR, filename)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=True, export_materials="EXPORT", export_normals=True, export_texcoords=True,
    )
    print(f"[R94_PROPS] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={len(mesh.vertices)})")


# 6. props/torch_lit.glb (~0.46 x 0.46 x 1.62m -> ~2.1m tall town street lantern at scale=1.3)
def build_ghibli_street_lantern():
    clear_scene()
    stone_m = make_cobble_mat("Torch_Stone")
    wood_m = make_wood_mat("Torch_Wood", (0.28, 0.17, 0.09), (0.45, 0.29, 0.16), freq=6.0)
    iron_m = make_iron_mat("Torch_Iron")
    brass_m = make_gold_mat("Torch_Brass", rough=0.35)
    flame_m = make_emissive_mat("Torch_Flame", (1.0, 0.80, 0.36), (1.0, 0.74, 0.24), emit_strength=3.2, roughness=0.18)

    bm = bmesh.new()
    # Stepped carved stone pedestal (grounded at Z=0)
    add_cyl(bm, (0.0, 0.0, 0.10), 0.22, 0.18, 0.20, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.24), 0.16, 0.13, 0.09, segs=8, mat_idx=0, smooth=False)
    # Tapered chamfered oak post + iron bandings
    add_cyl(bm, (0.0, 0.0, 0.74), 0.078, 0.062, 0.94, segs=8, mat_idx=1)
    add_torus(bm, (0.0, 0.0, 0.34), 0.082, 0.016, maj_segs=16, min_segs=6, mat_idx=2)
    add_torus(bm, (0.0, 0.0, 1.14), 0.072, 0.016, maj_segs=16, min_segs=6, mat_idx=2)

    # Wrought-iron lantern cradle & hexagonal brass lantern housing (Z=1.18..1.62)
    add_cyl(bm, (0.0, 0.0, 1.21), 0.10, 0.15, 0.07, segs=6, mat_idx=2)
    # Warm glowing amber Calcifer flame crystal core inside lantern glass
    add_cyl(bm, (0.0, 0.0, 1.37), 0.115, 0.132, 0.26, segs=6, mat_idx=4)
    # 6 wrought-iron lantern corner struts framing the luminous core
    for i in range(6):
        ang = (i / 6.0) * math.tau
        sx, sy = math.cos(ang) * 0.145, math.sin(ang) * 0.145
        add_box(bm, (sx, sy, 1.37), (0.022, 0.022, 0.28), rot=(0.0, 0.0, ang), mat_idx=2, bevel_w=0.003)
    # Peaked hexagonal brass/iron pagoda cap + top spire ring
    add_cyl(bm, (0.0, 0.0, 1.54), 0.21, 0.04, 0.14, segs=6, mat_idx=2)
    add_sphere(bm, (0.0, 0.0, 1.62), (0.042, 0.042, 0.048), segs_u=12, segs_v=8, mat_idx=3)
    # Subtle side decorative iron scroll curls
    for sx in (-1, 1):
        add_torus(bm, (sx * 0.105, 0.0, 1.14), 0.045, 0.011, maj_segs=14, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)

    finalize_and_export(bm, "torch_lit", [stone_m, wood_m, iron_m, brass_m, flame_m], os.path.join(PROPS_DIR, "torch_lit.glb"), uv_scale=1.6)


# 7 & 8. props/chest.glb & props/chest_gold.glb (~1.46 x 1.04 x 1.16m -> exact 0.85x match for LootChest!)
def build_ghibli_chest(filename, obj_name, is_gold=False):
    clear_scene()
    if is_gold:
        body_m = make_wood_mat("Chest_Body", (0.52, 0.18, 0.10), (0.76, 0.34, 0.16), freq=8.0, roughness=0.58)
        trim_m = make_gold_mat("Chest_Trim", rough=0.26)
        gem_m = make_emissive_mat("Chest_Gem", (1.0, 0.30, 0.14), (1.0, 0.52, 0.12), emit_strength=3.0, roughness=0.14)
        velvet_m = gpu_utils.make_ghibli_mat("Chest_Velvet", (0.68, 0.10, 0.14), roughness=0.78, spec=0.16)
    else:
        body_m = make_wood_mat("Chest_Body", (0.34, 0.21, 0.11), (0.58, 0.38, 0.21), freq=8.0, roughness=0.74)
        trim_m = make_iron_mat("Chest_Trim")
        gem_m = make_emissive_mat("Chest_Gem", (0.20, 0.86, 0.96), (0.26, 0.92, 1.0), emit_strength=2.6, roughness=0.14)
        velvet_m = make_gold_mat("Chest_BrassStuds", rough=0.34)

    bm = bmesh.new()
    w, d, base_h = 1.42, 0.96, 0.66
    # Base oak chest box with subtle bottom plinth feet
    add_box(bm, (0.0, 0.0, base_h * 0.5 + 0.04), (w, d, base_h), mat_idx=0, bevel_w=0.025)
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (sx * (w * 0.44), sy * (d * 0.42), 0.045), (0.18, 0.16, 0.09), mat_idx=1, bevel_w=0.012)

    # Arched barrel-vaulted lid (smooth half-cylinder along X axis resting cleanly on Z=base_h+0.04)
    lid_z = base_h + 0.04
    lid_r = d * 0.49
    segs_arc = 14
    x_steps = 8
    arc_rings = []
    for ix in range(x_steps + 1):
        lx = -w * 0.5 + (ix / x_steps) * w
        row = []
        for ia in range(segs_arc + 1):
            ang = (ia / segs_arc) * math.pi  # 0 (+Y) -> pi (-Y)
            ly = math.cos(ang) * lid_r
            lz = lid_z + math.sin(ang) * (lid_r * 0.84)
            row.append(bm.verts.new(Vector((lx, ly, lz))))
        arc_rings.append(row)
    for ix in range(x_steps):
        for ia in range(segs_arc):
            f = bm.faces.new((arc_rings[ix][ia], arc_rings[ix + 1][ia], arc_rings[ix + 1][ia + 1], arc_rings[ix][ia + 1]))
            f.material_index = 0
            f.smooth = True
    # Close left & right half-moon end caps of the arched lid
    for end_i, flip in ((0, False), (x_steps, True)):
        cx = -w * 0.5 if end_i == 0 else w * 0.5
        c_v = bm.verts.new(Vector((cx, 0.0, lid_z)))
        for ia in range(segs_arc):
            v1, v2 = arc_rings[end_i][ia], arc_rings[end_i][ia + 1]
            f = bm.faces.new((v1, v2, c_v) if flip else (v2, v1, c_v))
            f.material_index = 0
            f.smooth = False

    # 3 forged metal strap bands wrapping box + arched lid (plus center velvet/gold trim!)
    for bx in (-w * 0.45, 0.0, w * 0.45):
        band_w = 0.11 if abs(bx) > 0.1 else (0.14 if is_gold else 0.10)
        # Vertical lower chest band
        add_box(bm, (bx, 0.0, base_h * 0.5 + 0.04), (band_w, d + 0.045, base_h + 0.01), mat_idx=1, bevel_w=0.008)
        # Arched lid strap segments
        for ia in range(segs_arc):
            a_mid = ((ia + 0.5) / segs_arc) * math.pi
            sy_b = math.cos(a_mid) * (lid_r + 0.020)
            sz_b = lid_z + math.sin(a_mid) * (lid_r * 0.84 + 0.020)
            seg_len = (math.pi * lid_r / segs_arc) * 1.12
            add_box(bm, (bx, sy_b, sz_b), (band_w, seg_len, 0.036), rot=(a_mid - math.pi * 0.5, 0.0, 0.0), mat_idx=1, bevel_w=0.005)
        # Domed rivets / gold studs along the front face of each band
        for rz in (0.20, 0.42, 0.62):
            add_sphere(bm, (bx, -d * 0.5 - 0.028, rz), (0.026, 0.020, 0.026), segs_u=8, segs_v=6, mat_idx=3)

    # Horizontal rim collar separating base and lid
    add_box(bm, (0.0, 0.0, lid_z), (w + 0.06, d + 0.06, 0.075), mat_idx=1, bevel_w=0.010)
    if is_gold:
        # Royal crimson inlay band around waist
        add_box(bm, (0.0, 0.0, base_h * 0.52 + 0.04), (w + 0.025, d + 0.025, 0.14), mat_idx=3, bevel_w=0.006)

    # Sculpted ornate front lockplate escutcheon + glowing arcane/sun-ruby centerpiece crystal gem (front = -Y & +Y symmetric for visibility!)
    for sy_f in (-1, 1):
        fy = sy_f * (d * 0.5 + 0.042)
        add_box(bm, (0.0, fy, lid_z - 0.04), (0.28, 0.055, 0.30), mat_idx=1, bevel_w=0.014)
        add_sphere(bm, (0.0, fy + sy_f * 0.032, lid_z - 0.02), (0.082, 0.048, 0.095), segs_u=12, segs_v=10, mat_idx=2)

    # Heavy forged carry-ring handles on both sides (-X and +X)
    for sx in (-1, 1):
        add_torus(bm, (sx * (w * 0.5 + 0.04), 0.0, 0.42), 0.11, 0.022, maj_segs=18, min_segs=8, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=1)

    finalize_and_export(bm, obj_name, [body_m, trim_m, gem_m, velvet_m], os.path.join(PROPS_DIR, filename), uv_scale=1.1)


def main():
    build_ghibli_well()
    build_ghibli_market_stand()
    build_ghibli_bonfire()
    build_ghibli_guild_banner("banner_blue.glb", "banner_blue", (0.14, 0.36, 0.78), (0.08, 0.20, 0.52), emblem="crown")
    build_ghibli_guild_banner("banner_red.glb", "banner_red", (0.78, 0.18, 0.16), (0.48, 0.09, 0.10), emblem="sun")
    build_ghibli_street_lantern()
    build_ghibli_chest("chest.glb", "chest", is_gold=False)
    build_ghibli_chest("chest_gold.glb", "chest_gold", is_gold=True)
    print("[R94_PROPS] ALL 8 IN-PLACE GHIBLI TOWN & CHEST PROPS BUILT CLEANLY!")


if __name__ == "__main__":
    main()
