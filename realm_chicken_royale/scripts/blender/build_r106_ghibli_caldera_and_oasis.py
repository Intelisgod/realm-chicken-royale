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
# STUDIO GHIBLI CALM PACKED PBR MATERIALS (ZERO CHECKERBOARD, ZERO BLOTCHES)
# ==============================================================================
def make_stone_mat(name="M_BasaltStone", c1=(0.18, 0.16, 0.18), c2=(0.29, 0.26, 0.28), rough=0.80):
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


def make_plaster_mat(name="M_SandstoneAdobe", tint=(0.88, 0.76, 0.56)):
    def pixel_fn(u, v):
        n1 = math.sin((u * 3.0 + math.cos(v * math.tau * 2.0) * 0.24) * math.tau)
        n2 = math.cos((v * 2.5 - u * 1.8) * math.tau)
        dv = (0.20 * n1 + 0.14 * n2) * 0.055
        return (max(0.0, min(1.0, tint[0] + dv)), max(0.0, min(1.0, tint[1] + dv * 0.95)), max(0.0, min(1.0, tint[2] + dv * 0.88)))
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.78, metallic=0.0, spec=0.14)


def make_wood_mat(name="M_PalmBark", base=(0.44, 0.30, 0.18), grain=(0.58, 0.42, 0.25)):
    def pixel_fn(u, v):
        plank = math.floor(v * 8.0)
        fv = (v * 8.0) % 1.0
        if fv < 0.06 or fv > 0.94:
            return (base[0] * 0.56, base[1] * 0.56, base[2] * 0.56)
        w = 0.5 + 0.5 * math.sin((u * 2.2 + math.sin(v * math.tau * 4.0) * 0.14 + plank * 0.41) * math.tau)
        t = w * 0.66
        return (base[0] * (1.0 - t) + grain[0] * t, base[1] * (1.0 - t) + grain[1] * t, base[2] * (1.0 - t) + grain[2] * t)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.76, metallic=0.0, spec=0.16)


def make_awning_mat(name="M_OasisStripe", c1=(0.14, 0.56, 0.58), c2=(0.94, 0.72, 0.24)):
    def pixel_fn(u, v):
        s = int(math.floor(u * 8.0)) % 2
        c = c1 if s == 0 else c2
        w = 0.94 + 0.06 * math.sin(v * math.tau * 6.0)
        return (min(1.0, c[0] * w), min(1.0, c[1] * w), min(1.0, c[2] * w))
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.14)


def make_foliage_mat(name="M_GhibliLeaf", c1=(0.18, 0.48, 0.24), c2=(0.34, 0.66, 0.30)):
    def pixel_fn(u, v):
        n = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 2.5) * 0.35) * math.tau)
        return (c1[0] * (1.0 - n) + c2[0] * n, c1[1] * (1.0 - n) + c2[1] * n, c1[2] * (1.0 - n) + c2[2] * n)
    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.74, metallic=0.0, spec=0.14)


def make_gold_mat(name="M_BrassGold", col=(0.88, 0.68, 0.22)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.28, metallic=0.82, spec=0.55)


def make_copper_mat(name="M_AgedCopper", col=(0.56, 0.30, 0.18)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.36, metallic=0.66, spec=0.46)


def make_turquoise_mat(name="M_OasisTurquoise", col=(0.14, 0.58, 0.56)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.32, metallic=0.22, spec=0.44)


def make_obsidian_mat(name="M_CalmObsidian", col=(0.17, 0.15, 0.17)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.68, metallic=0.14, spec=0.28)


def make_glow_mat(name="M_MagmaGlow", base=(1.0, 0.44, 0.10), emit=(1.0, 0.50, 0.12), strength=0.68):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.20, metallic=0.08, spec=0.52)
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
    print(f"[R106_CALDERA_OASIS] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. ghibli_magma_colossus_boss.glb — World Boss #3: Calcifer Magma Colossus
#    Preserves ALL 5 EXACT animated child nodes & pivots:
#      BossBody @(0,0,0), BossCore @(0.00,-0.82,3.16),
#      BossArmL @(1.74,-0.04,3.64), BossArmR @(-1.74,-0.04,3.64),
#      BossCrownRing @(0.00,-0.14,5.18)
# ==============================================================================
def build_ghibli_magma_colossus_boss():
    clear_scene()
    basalt_m = make_obsidian_mat("M_ColossusBasalt", (0.18, 0.16, 0.18))
    slate_m = make_stone_mat("M_ColossusArmorPlate", (0.24, 0.21, 0.22), (0.34, 0.28, 0.26), rough=0.72)
    copper_m = make_copper_mat("M_ColossusBronze", (0.64, 0.36, 0.18))
    gold_m = make_gold_mat("M_ColossusGold", (0.94, 0.72, 0.22))
    magma_m = make_glow_mat("M_ColossusMagma", (1.0, 0.36, 0.06), (1.0, 0.44, 0.08), strength=0.68)
    core_m = make_glow_mat("M_ColossusCalcifer", (1.0, 0.78, 0.20), (1.0, 0.68, 0.14), strength=0.84)
    mats = [basalt_m, slate_m, copper_m, gold_m, magma_m, core_m]

    # 1) BossBody @(0,0,0) — Grounded monumental Volcanic Ghibli Titan with connected shoulder axles!
    bm = bmesh.new()
    # Heavy grounded volcanic pillar boots & legs (z=0..1.72)
    for sx in (-0.72, 0.72):
        add_box(bm, (sx, -0.06, 0.28), (0.92, 1.18, 0.56), mat_idx=0, bevel_w=0.06)
        add_box(bm, (sx, -0.14, 0.22), (0.68, 0.98, 0.16), mat_idx=4, bevel_w=0.02)
        add_cyl(bm, (sx, 0.0, 0.98), 0.44, 0.38, 1.12, segs=8, mat_idx=1, smooth=False)
        add_sphere(bm, (sx, -0.26, 1.08), 0.28, u_segs=10, v_segs=8, mat_idx=2)
        add_torus(bm, (sx, 0.0, 0.60), 0.44, 0.055, maj_segs=16, min_segs=6, mat_idx=3)
    # Waist forge-girdle & armored pelvis (z=1.50..2.18)
    add_cyl(bm, (0.0, 0.0, 1.78), 0.96, 1.18, 0.72, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.88), 1.14, 0.095, maj_segs=20, min_segs=8, mat_idx=3)
    add_box(bm, (0.0, -0.96, 1.86), (0.58, 0.24, 0.44), mat_idx=2, bevel_w=0.03)
    add_sphere(bm, (0.0, -1.06, 1.86), 0.14, u_segs=10, v_segs=8, mat_idx=5)
    # Massive sculpted volcanic chest furnace chassis (z=2.12..4.08) — V-shaped pectoral plates framing blazing BossCore!
    add_cyl(bm, (0.0, 0.0, 3.06), 1.14, 1.38, 1.92, segs=8, mat_idx=0, smooth=False)
    for px in (-0.82, 0.82):
        add_box(bm, (px, -1.04, 3.36), (0.76, 0.42, 0.88), rot=(0.0, 0.0, 0.28 if px > 0 else -0.28), mat_idx=1, bevel_w=0.05)
        add_box(bm, (px, -1.16, 2.66), (0.58, 0.30, 0.48), rot=(0.0, 0.0, 0.22 if px > 0 else -0.22), mat_idx=2, bevel_w=0.03)
    # Glowing vertical lava-seam chest plate & recessed molten furnace collar framing BossCore @(0, -1.40 world)!
    add_box(bm, (0.0, -1.18, 3.16), (0.94, 0.26, 0.94), mat_idx=4, bevel_w=0.04)
    add_torus(bm, (0.0, -1.32, 3.16), 0.64, 0.10, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # Twin back furnace exhaust stacks with glowing ember caps (z=3.4..4.85)
    for sx in (-0.68, 0.68):
        add_cyl(bm, (sx, 0.88, 3.96), 0.28, 0.22, 1.56, segs=10, rot=(-0.22, 0.0, 0.0), mat_idx=1)
        add_torus(bm, (sx, 1.04, 4.68), 0.25, 0.055, maj_segs=14, min_segs=6, mat_idx=3)
        add_sphere(bm, (sx, 1.04, 4.74), 0.19, u_segs=8, v_segs=6, mat_idx=4)
    # Connected sturdy bronze shoulder axles bridging torso directly into BossArmL/R @(±1.74, -0.04, 3.64)!
    add_cyl(bm, (0.0, -0.04, 3.64), 0.34, 0.34, 3.48, segs=12, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    for sx in (-1.28, 1.28):
        add_sphere(bm, (sx, -0.04, 3.78), 0.60, u_segs=12, v_segs=8, scale=(1.18, 1.05, 0.94), mat_idx=1)
        add_torus(bm, (sx, -0.04, 3.78), 0.62, 0.065, maj_segs=16, min_segs=6, rot=(0.0, 0.42 if sx > 0 else -0.42, 0.0), mat_idx=3)
    # Horned Obsidian-and-Gold Volcanic Helm Head (z=4.05..5.05) + copper jaw-plate + blazing Calcifer eyes!
    add_cyl(bm, (0.0, -0.10, 4.48), 0.66, 0.56, 0.88, segs=8, mat_idx=0, smooth=False)
    add_box(bm, (0.0, -0.60, 4.24), (0.78, 0.28, 0.24), mat_idx=2, bevel_w=0.03)
    add_box(bm, (0.0, -0.64, 4.52), (0.86, 0.22, 0.26), mat_idx=1, bevel_w=0.025)
    add_box(bm, (0.0, -0.10, 4.98), (0.18, 0.72, 0.34), mat_idx=3, bevel_w=0.02)
    for ex in (-0.22, 0.22):
        add_sphere(bm, (ex, -0.72, 4.52), 0.12, u_segs=8, v_segs=6, mat_idx=5)
        # Sweeping upturned bronze-gold bull horns
        add_cyl(bm, (ex * 3.1, -0.14, 4.86), 0.18, 0.04, 0.88, segs=8, rot=(0.15, -0.68 if ex > 0 else 0.68, 0.0), mat_idx=3)
    bmesh_to_obj(bm, "BossBody", mats, uv_scale=0.45)

    # 2) BossCore @(0.00, -0.82, 3.16) — Radiant Calcifer Furnace Heart Crystal protruding cleanly at chest front (local Y=-0.56 -> world Y=-1.38)!
    bm_c = bmesh.new()
    add_cyl(bm_c, (0.0, -0.56, 0.26), 0.46, 0.04, 0.52, segs=6, mat_idx=5, smooth=False)
    add_cyl(bm_c, (0.0, -0.56, -0.26), 0.04, 0.46, 0.52, segs=6, mat_idx=5, smooth=False)
    add_sphere(bm_c, (0.0, -0.56, 0.0), 0.36, u_segs=12, v_segs=8, mat_idx=5)
    add_torus(bm_c, (0.0, -0.56, 0.0), 0.52, 0.055, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    bmesh_to_obj(bm_c, "BossCore", mats, uv_scale=0.80, location=(0.00, -0.82, 3.16))

    # 3 & 4) BossArmL @(1.74, -0.04, 3.64) & BossArmR @(-1.74, -0.04, 3.64) — Heavy Magma-Fist Gauntlets!
    for arm_name, side, loc in [("BossArmL", 1.0, (1.74, -0.04, 3.64)), ("BossArmR", -1.0, (-1.74, -0.04, 3.64))]:
        bm_a = bmesh.new()
        add_sphere(bm_a, (0.0, 0.0, 0.0), 0.46, u_segs=12, v_segs=8, mat_idx=2)
        add_cyl(bm_a, (side * 0.14, -0.08, -0.68), 0.36, 0.42, 1.18, segs=8, rot=(0.14, side * -0.12, 0.0), mat_idx=1, smooth=False)
        add_torus(bm_a, (side * 0.22, -0.18, -1.24), 0.44, 0.068, maj_segs=16, min_segs=6, mat_idx=3)
        # Giant sculpted basalt-and-magma crusher forearm & fist (local z=-1.28..-2.22)
        add_box(bm_a, (side * 0.24, -0.26, -1.78), (0.86, 0.92, 1.02), mat_idx=0, bevel_w=0.07)
        add_box(bm_a, (side * 0.24, -0.58, -1.78), (0.64, 0.34, 0.64), mat_idx=4, bevel_w=0.03)
        for ki in (-0.24, 0.0, 0.24):
            add_sphere(bm_a, (side * 0.24 + ki, -0.70, -1.94), 0.14, u_segs=8, v_segs=6, mat_idx=3)
        bmesh_to_obj(bm_a, arm_name, mats, uv_scale=0.50, location=loc)

    # 5) BossCrownRing @(0.00, -0.14, 5.18) — Spinning Volcanic Flame-Rune Halo!
    bm_r = bmesh.new()
    add_torus(bm_r, (0.0, 0.0, 0.0), 0.92, 0.072, maj_segs=26, min_segs=8, mat_idx=3)
    for fi in range(6):
        th = (fi / 6.0) * math.tau
        fx, fy = math.cos(th) * 0.92, math.sin(th) * 0.92
        add_cyl(bm_r, (fx, fy, 0.16), 0.13, 0.02, 0.38, segs=6, mat_idx=5, smooth=False)
    bmesh_to_obj(bm_r, "BossCrownRing", mats, uv_scale=0.70, location=(0.00, -0.14, 5.18))

    export_scene_glb("ghibli_magma_colossus_boss.glb")


# ==============================================================================
# 2. ghibli_volcanic_caldera_forge.glb — Enterable Calcifer Obsidian Foundry Hall
#    MILLIMETER-EXACT match to world_builder.gd:2113-2145 (Blender Y = -Godot Z, Blender Z = Godot Y!):
#    Floor Z=-0.65..+0.35 (9.20x8.40), Open Front arch Y=-3.69 (2.80m), Open Side arch X=-4.09 (2.40m),
#    Rooftop deck_y=4.00, East exterior stair X=+5.025 climbing Y=+3.35..-2.15, Chimney at (0,+3.32,4.0..7.2)
# ==============================================================================
def build_ghibli_volcanic_caldera_forge():
    clear_scene()
    basalt_m = make_stone_mat("M_HallBasalt", (0.20, 0.18, 0.20), (0.31, 0.28, 0.30), rough=0.82)
    obsidian_m = make_obsidian_mat("M_HallObsidian", (0.15, 0.14, 0.16))
    copper_m = make_copper_mat("M_HallCopper", (0.58, 0.30, 0.16))
    gold_m = make_gold_mat("M_HallBrass")
    wood_m = make_wood_mat("M_HallCharOak", (0.26, 0.17, 0.11), (0.38, 0.25, 0.16))
    magma_m = make_glow_mat("M_HallCalciferFire", (1.0, 0.44, 0.08), (1.0, 0.56, 0.14), strength=0.72)
    mats = [basalt_m, obsidian_m, copper_m, gold_m, wood_m, magma_m]

    bm = bmesh.new()
    # Grounded foundation floor slab (Z=-0.65..+0.35, 9.20 x 8.40) + front & side entry stone ramps!
    add_box(bm, (0.0, 0.0, -0.15), (9.20, 8.40, 1.00), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, -4.55, 0.14), (2.84, 0.88, 0.32), rot=(-0.38, 0.0, 0.0), mat_idx=0, bevel_w=0.02)
    add_box(bm, (-4.95, 0.0, 0.14), (0.88, 2.44, 0.32), rot=(0.0, 0.38, 0.0), mat_idx=0, bevel_w=0.02)
    # Millimeter-exact open-arch perimeter walls (Z=0.35..3.70, h=3.35):
    # Front (-Y = -3.69): Left & Right walls + gilded archway lintel leaving 2.80m x 2.90m clear doorway!
    add_box(bm, (-2.85, -3.69, 2.025), (2.90, 0.42, 3.35), mat_idx=0, bevel_w=0.03)
    add_box(bm, (2.85, -3.69, 2.025), (2.90, 0.42, 3.35), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, -3.69, 3.48), (2.92, 0.46, 0.44), mat_idx=2, bevel_w=0.025)
    for dx in (-1.42, 1.42):
        add_box(bm, (dx, -3.86, 1.85), (0.24, 0.24, 3.00), mat_idx=2, bevel_w=0.02)
        add_sphere(bm, (dx, -3.94, 3.36), 0.16, u_segs=8, v_segs=6, mat_idx=5)
    # Left (-X = -4.09): Front & Back walls + copper lintel leaving 2.40m x 2.80m clear side archway!
    add_box(bm, (-4.09, -2.55, 2.025), (0.42, 2.70, 3.35), mat_idx=0, bevel_w=0.03)
    add_box(bm, (-4.09, 2.55, 2.025), (0.42, 2.70, 3.35), mat_idx=0, bevel_w=0.03)
    add_box(bm, (-4.09, 0.0, 3.42), (0.46, 2.52, 0.54), mat_idx=2, bevel_w=0.025)
    # Back (+Y = +3.69) & Right (+X = +4.09) solid obsidian walls + corner buttresses
    add_box(bm, (0.0, 3.69, 2.025), (8.60, 0.42, 3.35), mat_idx=0, bevel_w=0.03)
    add_box(bm, (4.09, 0.0, 2.025), (0.42, 7.80, 3.35), mat_idx=0, bevel_w=0.03)
    for cx in (-4.28, 4.28):
        for cy in (-3.88, 3.88):
            add_box(bm, (cx, cy, 2.04), (0.56, 0.56, 3.48), mat_idx=1, bevel_w=0.03)
    # Shallow glowing Calcifer hearth fireplace recessed against interior back wall (+Y=+3.42) & warm front windows
    add_box(bm, (0.0, 3.36, 1.56), (2.30, 0.42, 2.38), mat_idx=1, bevel_w=0.03)
    add_box(bm, (0.0, 3.16, 1.18), (1.42, 0.16, 1.24), mat_idx=5, bevel_w=0.02)
    for wx in (-2.75, 2.75):
        add_box(bm, (wx, -3.90, 2.08), (1.16, 0.10, 1.16), mat_idx=5, bevel_w=0.01)
        add_box(bm, (wx, -3.96, 2.08), (0.07, 0.04, 1.18), mat_idx=4, bevel_w=0.004)
        add_box(bm, (wx, -3.96, 2.08), (1.18, 0.04, 0.07), mat_idx=4, bevel_w=0.004)
        for sdir in (-1.0, 1.0):
            add_box(bm, (wx + sdir * 0.72, -3.92, 2.08), (0.28, 0.08, 1.20), mat_idx=4, bevel_w=0.01)
    # Rooftop lookout deck slab (Z=3.70..4.00, 8.90 x 8.10) + low battlements (leaving east landing & front leap clear!)
    add_box(bm, (0.0, 0.0, 3.85), (8.90, 8.10, 0.30), mat_idx=0, bevel_w=0.03)
    add_box(bm, (0.0, 3.92, 4.38), (8.90, 0.28, 0.76), mat_idx=1, bevel_w=0.02)
    add_box(bm, (-4.32, 0.0, 4.38), (0.28, 8.10, 0.76), mat_idx=1, bevel_w=0.02)
    add_box(bm, (4.32, 1.05, 4.38), (0.28, 5.70, 0.76), mat_idx=1, bevel_w=0.02)  # leaves Y=-4.0..-2.0 open for top landing!
    for mx in (-3.30, 2.35):
        add_box(bm, (mx, -3.92, 4.38), (2.25, 0.28, 0.76), mat_idx=1, bevel_w=0.02)  # leaves X=-2.1..+1.2 open for Balcony Leap!
    # Rooftop copper-and-basalt forge chimney rising cleanly at back (0, +3.32, Z=4.00..7.20)
    add_box(bm, (0.0, 3.32, 5.45), (1.84, 1.12, 2.90), mat_idx=0, bevel_w=0.04)
    add_box(bm, (0.0, 3.32, 6.96), (2.14, 1.40, 0.26), mat_idx=2, bevel_w=0.03)
    add_box(bm, (0.0, 3.32, 7.12), (1.36, 0.76, 0.14), mat_idx=5, bevel_w=0.015)
    for px in (-1.08, 1.08):
        add_cyl(bm, (px, 3.32, 5.85), 0.16, 0.14, 2.10, segs=8, mat_idx=2)
    add_torus(bm, (0.0, 2.72, 5.45), 0.44, 0.065, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    # East Exterior Staircase (X=+5.025, climbing from Y=+3.35/Z=0.35 to Y=-2.15/Z=4.00) + top & bottom landings!
    add_box(bm, (5.025, -3.10, 3.85), (1.45, 1.90, 0.30), mat_idx=0, bevel_w=0.025)
    add_box(bm, (5.025, 3.875, -0.15), (1.45, 1.05, 1.00), mat_idx=0, bevel_w=0.025)
    for si in range(14):
        t = (si + 0.5) / 14.0
        sy = 3.35 - t * 5.50
        sz = 0.35 + t * 3.65
        add_box(bm, (5.025, sy, sz - 0.14), (1.42, 0.44, 0.28), mat_idx=0, bevel_w=0.015)
    # Stair stringer beam & bronze outer safety handrail
    add_box(bm, (5.72, 0.60, 2.95), (0.10, 6.50, 0.12), rot=(-0.586, 0.0, 0.0), mat_idx=3, bevel_w=0.01)
    for py, pz in [(3.35, 0.85), (0.60, 2.68), (-2.15, 4.50), (-3.95, 4.50)]:
        add_cyl(bm, (5.72, py, pz), 0.06, 0.06, 1.00, segs=6, mat_idx=2)

    bmesh_to_obj(bm, "GhibliVolcanicCalderaForge", mats, uv_scale=0.28)
    export_scene_glb("ghibli_volcanic_caldera_forge.glb")


# ==============================================================================
# 3. ghibli_caldera_lantern_shrine.glb — Calcifer Caldera Lantern Shrine
#    Preserves EXACT child nodes: CalderaLanternShrineBody @(0,0,0) & CalderaEmberCore @(0,0,2.15)
#    Optimized from 11,850 -> ~1,900 verts (-84%!)
# ==============================================================================
def build_ghibli_caldera_lantern_shrine():
    clear_scene()
    basalt_m = make_stone_mat("M_CalShrineBasalt", (0.20, 0.18, 0.20), (0.32, 0.28, 0.28))
    obsidian_m = make_obsidian_mat("M_CalShrineObsidian", (0.14, 0.13, 0.15))
    copper_m = make_copper_mat("M_CalShrineCopper", (0.62, 0.30, 0.16))
    gold_m = make_gold_mat("M_CalShrineGold")
    ember_m = make_glow_mat("M_CalShrineEmber", (1.0, 0.48, 0.10), (1.0, 0.56, 0.12), strength=0.72)
    mats = [basalt_m, obsidian_m, copper_m, gold_m, ember_m]

    # 1) CalderaLanternShrineBody @(0, 0, 0)
    bm = bmesh.new()
    # Grounded 8-sided basalt sanctuary dais (-0.60..+0.60) with glowing magma ring inlay
    add_cyl(bm, (0.0, 0.0, 0.0), 3.30, 2.98, 1.18, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.62), 2.38, 2.26, 0.18, segs=8, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.68), 2.15, 0.068, maj_segs=24, min_segs=6, mat_idx=4)
    # Central hearth altar bowl beneath CalderaEmberCore @(0,0,2.15)
    add_cyl(bm, (0.0, 0.0, 1.08), 0.88, 0.68, 0.82, segs=8, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.48), 0.74, 0.072, maj_segs=20, min_segs=8, mat_idx=3)
    # 4 Carved obsidian-and-copper lantern columns supporting tiered copper pagoda canopy (z=0.65..5.25)!
    for pi in range(4):
        th = (pi / 4.0) * math.tau + math.pi * 0.25
        px, py = math.cos(th) * 2.12, math.sin(th) * 2.12
        add_cyl(bm, (px, py, 2.10), 0.24, 0.18, 2.94, segs=8, mat_idx=1, smooth=False)
        add_torus(bm, (px, py, 3.45), 0.24, 0.048, maj_segs=12, min_segs=6, mat_idx=3)
        # Hanging golden hearth lantern suspended outward from each eave corner!
        lx, ly = math.cos(th) * 2.75, math.sin(th) * 2.75
        add_cyl(bm, (lx, ly, 3.24), 0.03, 0.03, 0.56, segs=6, mat_idx=3)
        add_box(bm, (lx, ly, 2.86), (0.34, 0.34, 0.44), rot=(0.0, 0.0, th), mat_idx=4, bevel_w=0.02)
        add_cyl(bm, (lx, ly, 3.12), 0.28, 0.06, 0.16, segs=6, mat_idx=2, smooth=False)
    # Sweeping 2-tier Studio Ghibli copper pagoda lantern roof (z=3.48..5.24) + brass finial!
    add_cyl(bm, (0.0, 0.0, 3.74), 3.22, 1.95, 0.56, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_torus(bm, (0.0, 0.0, 3.52), 3.05, 0.075, maj_segs=24, min_segs=6, mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 4.38), 2.15, 0.18, 0.88, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=2, smooth=False)
    add_cyl(bm, (0.0, 0.0, 5.02), 0.16, 0.03, 0.48, segs=8, mat_idx=3)
    add_sphere(bm, (0.0, 0.0, 4.86), 0.20, u_segs=10, v_segs=8, mat_idx=3)
    bmesh_to_obj(bm, "CalderaLanternShrineBody", mats, uv_scale=0.38)

    # 2) Named spinning child `CalderaEmberCore` @(0.0, 0.0, 2.15)
    bm_e = bmesh.new()
    add_cyl(bm_e, (0.0, 0.0, 0.34), 0.44, 0.02, 0.68, segs=6, mat_idx=4, smooth=False)
    add_cyl(bm_e, (0.0, 0.0, -0.34), 0.02, 0.44, 0.68, segs=6, mat_idx=4, smooth=False)
    add_torus(bm_e, (0.0, 0.0, 0.0), 0.72, 0.048, maj_segs=22, min_segs=6, rot=(0.48, 0.30, 0.0), mat_idx=3)
    add_torus(bm_e, (0.0, 0.0, 0.0), 0.88, 0.036, maj_segs=22, min_segs=6, rot=(-0.50, -0.38, 0.0), mat_idx=2)
    bmesh_to_obj(bm_e, "CalderaEmberCore", mats, uv_scale=0.80, location=(0.0, 0.0, 2.15))

    export_scene_glb("ghibli_caldera_lantern_shrine.glb")


# ==============================================================================
# 4. ghibli_basalt_geyser_spire.glb — Volcanic Basalt Thermal Geyser Spire
#    Exact bounds: X[-2.5..2.5], Y[-2.2..3.2], Z[-0.65..4.60]
# ==============================================================================
def build_ghibli_basalt_geyser_spire():
    clear_scene()
    basalt_m = make_stone_mat("M_GeyserBasalt", (0.18, 0.17, 0.19), (0.30, 0.27, 0.29))
    mineral_m = gpu_utils.make_ghibli_mat("M_GeyserSulfurRim", (0.74, 0.56, 0.26), roughness=0.72, metallic=0.08, spec=0.22)
    magma_m = make_glow_mat("M_GeyserMagmaVent", (1.0, 0.46, 0.10), (1.0, 0.54, 0.14), strength=0.68)
    steam_m = make_glow_mat("M_GeyserHotPool", (0.24, 0.84, 0.92), (0.38, 0.92, 0.98), strength=0.46)
    mats = [basalt_m, mineral_m, magma_m, steam_m]

    bm = bmesh.new()
    # Grounded volcanic basalt mound (-0.65..+0.95) & steaming turquoise-amber geyser crater pool!
    add_cyl(bm, (0.0, 0.0, 0.12), 2.52, 1.92, 1.54, segs=12, mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.92), 1.38, 0.26, maj_segs=22, min_segs=10, mat_idx=1)
    add_cyl(bm, (0.0, 0.0, 0.86), 1.24, 1.24, 0.22, segs=14, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 0.96), 0.72, 0.12, maj_segs=20, min_segs=8, mat_idx=2)
    # Organic cluster of 10 stepped hexagonal basalt spire columns + 4 mineral crust boulders!
    spire_specs = [
        (0.0, 1.75, 4.42, 0.62, 0.36, -0.14, 0.0),
        (-1.15, 1.48, 3.62, 0.56, 0.34, -0.12, -0.16),
        (1.18, 1.42, 3.35, 0.56, 0.34, -0.10, 0.18),
        (-1.78, 0.55, 2.55, 0.52, 0.36, -0.06, -0.22),
        (1.80, 0.48, 2.38, 0.52, 0.36, -0.04, 0.20),
        (-1.62, -0.95, 1.82, 0.48, 0.36, 0.10, -0.14),
        (1.60, -0.98, 1.68, 0.48, 0.36, 0.12, 0.14),
        (0.65, 2.28, 2.75, 0.48, 0.32, -0.22, 0.10),
        (-0.68, 2.22, 2.48, 0.46, 0.30, -0.20, -0.10),
        (0.0, -1.68, 1.25, 0.54, 0.42, 0.14, 0.0),
    ]
    for sx, sy, sh, r1, r2, rx, ry in spire_specs:
        add_cyl(bm, (sx, sy, sh * 0.5 - 0.35), r1, r2, sh, segs=6, rot=(rx, ry, sx * 0.4), mat_idx=0, smooth=False)
        if sh > 2.3:
            add_cyl(bm, (sx, sy, sh * 0.46 - 0.12), r1 * 0.80, r2 * 1.10, 0.16, segs=6, rot=(rx, ry, sx * 0.4), mat_idx=2, smooth=False)
    for bi in range(4):
        ba = (bi / 4.0) * math.tau + 0.55
        add_sphere(bm, (math.cos(ba) * 2.15, math.sin(ba) * 2.15, 0.18), 0.46, u_segs=8, v_segs=6, scale=(1.2, 1.0, 0.72), mat_idx=1)

    bmesh_to_obj(bm, "GhibliBasaltGeyserSpire", mats, uv_scale=0.40)
    export_scene_glb("ghibli_basalt_geyser_spire.glb")


# ==============================================================================
# 5. ghibli_volcanic_ember_cedar.glb — Sculpted Volcanic Ember-Leaf Ghibli Cedar
#    Exact bounds: X[-2.8..3.0], Y[-2.7..2.8], Z[-0.62..6.80] (cut 7,454 -> ~1,150 verts!)
# ==============================================================================
def build_ghibli_volcanic_ember_cedar():
    clear_scene()
    bark_m = make_wood_mat("M_EmberCedarBark", (0.20, 0.14, 0.13), (0.32, 0.21, 0.18))
    crimson_m = make_foliage_mat("M_EmberCedarVermilion", (0.72, 0.20, 0.10), (0.90, 0.36, 0.14))
    amber_m = gpu_utils.make_ghibli_mat("M_EmberCedarGold", (0.94, 0.58, 0.16), roughness=0.72, metallic=0.0, spec=0.14)
    ember_m = make_glow_mat("M_EmberBarkCrack", (1.0, 0.46, 0.10), (1.0, 0.52, 0.12), strength=0.48)
    mats = [bark_m, crimson_m, amber_m, ember_m]

    bm = bmesh.new()
    # Grounded gnarled volcanic root flare & gently curved cedar trunk (z=-0.62..5.55)
    add_cyl(bm, (0.0, 0.0, 0.72), 0.72, 0.42, 2.68, segs=10, mat_idx=0)
    add_cyl(bm, (0.14, -0.06, 3.15), 0.42, 0.24, 2.65, segs=10, rot=(0.06, 0.08, 0.0), mat_idx=0)
    add_cyl(bm, (0.24, -0.10, 4.95), 0.24, 0.10, 1.45, segs=8, rot=(-0.05, 0.04, 0.0), mat_idx=0)
    for ri in range(4):
        ra = (ri / 4.0) * math.tau + 0.4
        add_cyl(bm, (math.cos(ra) * 0.72, math.sin(ra) * 0.72, -0.06), 0.28, 0.14, 1.35, segs=7, rot=(math.sin(ra) * 0.75, -math.cos(ra) * 0.75, ra), mat_idx=0)
    # Subtle glowing volcanic sap ring at root base
    add_torus(bm, (0.0, 0.0, 0.22), 0.58, 0.048, maj_segs=16, min_segs=5, mat_idx=3)
    # Tiered painterly Studio Ghibli ember-vermilion & golden canopy bough clouds (z=3.0..6.75)!
    canopy_clouds = [
        (0.24, -0.10, 6.08, 1.38, 0.68, 2),
        (-1.28, 0.92, 4.88, 1.42, 0.62, 1),
        (1.48, -0.82, 4.68, 1.36, 0.60, 2),
        (-0.98, -1.26, 4.18, 1.32, 0.58, 1),
        (1.12, 1.24, 4.02, 1.36, 0.60, 1),
        (-1.62, -0.14, 3.22, 1.18, 0.54, 2),
        (1.52, 0.30, 3.12, 1.14, 0.52, 1),
        (0.08, 0.04, 5.18, 1.56, 0.66, 1),
    ]
    for cx, cy, cz, rad, zsc, midx in canopy_clouds:
        # Visible structural bough connecting trunk to each foliage cloud
        if math.hypot(cx, cy) > 0.6:
            ang = math.atan2(cy, cx)
            add_cyl(bm, (cx * 0.48, cy * 0.48, cz - 0.55), 0.16, 0.08, math.hypot(cx, cy) * 0.95, segs=6, rot=(0.0, 1.25, ang), mat_idx=0)
        add_sphere(bm, (cx, cy, cz), rad, u_segs=12, v_segs=8, scale=(1.12, 1.06, zsc), mat_idx=midx)

    bmesh_to_obj(bm, "GhibliVolcanicEmberCedar", mats, uv_scale=0.40)
    export_scene_glb("ghibli_volcanic_ember_cedar.glb")


# ==============================================================================
# 6. ghibli_mirage_oasis_shrine.glb — Sunfire Mirage Oasis Shrine Sanctuary
#    Preserves EXACT child nodes: MirageOasisShrineBody @(0,0,0) & MirageSunCrystal @(0,0,2.88)
#    Optimized from 5,262 -> ~2,200 verts (-58%!)
# ==============================================================================
def build_ghibli_mirage_oasis_shrine():
    clear_scene()
    sandstone_m = make_stone_mat("M_OasisSandstone", (0.76, 0.60, 0.38), (0.90, 0.76, 0.52))
    adobe_m = make_plaster_mat("M_OasisCreamAdobe", (0.94, 0.86, 0.68))
    turq_m = make_turquoise_mat("M_OasisDomeTile", (0.12, 0.58, 0.58))
    gold_m = make_gold_mat("M_OasisSunGold", (0.96, 0.76, 0.22))
    water_m = make_glow_mat("M_OasisSpringWater", (0.16, 0.78, 0.74), (0.24, 0.86, 0.80), strength=0.38)
    sun_m = make_glow_mat("M_OasisSunCrystal", (1.0, 0.84, 0.24), (1.0, 0.88, 0.32), strength=0.70)
    mats = [sandstone_m, adobe_m, turq_m, gold_m, water_m, sun_m]

    # 1) MirageOasisShrineBody @(0, 0, 0)
    bm = bmesh.new()
    # Stepped octagonal sandstone dais (-0.33..+0.68) with emerald-turquoise spring reflection pool!
    add_cyl(bm, (0.0, 0.0, 0.14), 4.28, 4.02, 0.94, segs=8, mat_idx=0, smooth=False)
    add_cyl(bm, (0.0, 0.0, 0.64), 3.38, 3.38, 0.14, segs=8, mat_idx=4, smooth=False)
    add_torus(bm, (0.0, 0.0, 0.70), 3.44, 0.12, maj_segs=24, min_segs=8, mat_idx=0)
    add_torus(bm, (0.0, 0.0, 0.74), 2.55, 0.055, maj_segs=24, min_segs=6, mat_idx=3)
    # Central sun-altar lotus pedestal directly beneath MirageSunCrystal @(0,0,2.88)
    add_cyl(bm, (0.0, 0.0, 1.32), 0.94, 0.66, 1.24, segs=8, mat_idx=1, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.94), 0.74, 0.068, maj_segs=20, min_segs=8, mat_idx=3)
    # 4 Tall desert sandstone columns + turquoise-tiled cornice arches supporting grand gilded onion cupola (z=0.65..7.55)!
    for pi in range(4):
        th = (pi / 4.0) * math.tau + math.pi * 0.25
        px, py = math.cos(th) * 2.55, math.sin(th) * 2.55
        add_cyl(bm, (px, py, 2.48), 0.30, 0.24, 3.68, segs=10, mat_idx=1)
        add_cyl(bm, (px, py, 0.88), 0.44, 0.34, 0.44, segs=8, mat_idx=0, smooth=False)
        add_cyl(bm, (px, py, 4.24), 0.26, 0.44, 0.38, segs=8, mat_idx=3, smooth=False)
        # Corner mini-finials atop cornice
        add_sphere(bm, (px, py, 5.02), 0.22, u_segs=8, v_segs=6, mat_idx=3)
    # Octagonal arched cornice drum (z=4.34..5.10) + grand spherical turquoise onion dome hugging gold meridian ribs flush (z=4.95..7.55)!
    add_cyl(bm, (0.0, 0.0, 4.64), 2.98, 2.98, 0.62, segs=8, rot=(0.0, 0.0, math.pi / 8.0), mat_idx=0, smooth=False)
    add_torus(bm, (0.0, 0.0, 4.96), 2.96, 0.088, maj_segs=26, min_segs=8, mat_idx=3)
    add_sphere(bm, (0.0, 0.0, 5.26), 1.96, u_segs=18, v_segs=12, scale=(1.0, 1.0, 1.0), mat_idx=2)
    add_cyl(bm, (0.0, 0.0, 7.04), 0.62, 0.06, 0.68, segs=12, mat_idx=2)
    for gi in range(4):
        add_torus(bm, (0.0, 0.0, 5.26), 1.98, 0.044, maj_segs=26, min_segs=6, rot=(math.pi * 0.5, 0.0, (gi / 4.0) * math.pi), mat_idx=3)
    add_cyl(bm, (0.0, 0.0, 7.42), 0.08, 0.03, 0.52, segs=8, mat_idx=3)
    add_torus(bm, (0.0, 0.0, 7.62), 0.22, 0.046, maj_segs=16, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    bmesh_to_obj(bm, "MirageOasisShrineBody", mats, uv_scale=0.35)

    # 2) Named levitating child `MirageSunCrystal` @(0.0, 0.0, 2.88)
    bm_s = bmesh.new()
    add_cyl(bm_s, (0.0, 0.0, 0.42), 0.46, 0.02, 0.84, segs=6, mat_idx=5, smooth=False)
    add_cyl(bm_s, (0.0, 0.0, -0.42), 0.02, 0.46, 0.84, segs=6, mat_idx=5, smooth=False)
    add_torus(bm_s, (0.0, 0.0, 0.0), 0.86, 0.055, maj_segs=24, min_segs=8, rot=(0.55, 0.35, 0.0), mat_idx=3)
    add_torus(bm_s, (0.0, 0.0, 0.0), 1.04, 0.04, maj_segs=24, min_segs=6, rot=(-0.48, -0.42, 0.0), mat_idx=2)
    bmesh_to_obj(bm_s, "MirageSunCrystal", mats, uv_scale=0.80, location=(0.0, 0.0, 2.88))

    export_scene_glb("ghibli_mirage_oasis_shrine.glb")


# ==============================================================================
# 7. ghibli_desert_adobe_pavilion.glb — Sunfire Desert Adobe Wind-Catcher Pavilion
#    Exact bounds: X[-2.70..2.70], Y[-3.33..2.45], Z[-0.36..6.64]
# ==============================================================================
def build_ghibli_desert_adobe_pavilion():
    clear_scene()
    sandstone_m = make_stone_mat("M_PavSandstone", (0.74, 0.58, 0.38), (0.88, 0.72, 0.50))
    adobe_m = make_plaster_mat("M_PavOchreAdobe", (0.92, 0.78, 0.56))
    wood_m = make_wood_mat("M_PavCedarViga", (0.38, 0.24, 0.13), (0.52, 0.34, 0.18))
    awning_m = make_awning_mat("M_PavStripedAwning", (0.14, 0.56, 0.58), (0.94, 0.70, 0.22))
    turq_m = make_turquoise_mat("M_PavTurquoiseTile", (0.14, 0.58, 0.56))
    gold_m = make_gold_mat("M_PavBrass")
    glow_m = make_glow_mat("M_PavLanternGlow", (1.0, 0.80, 0.34), (1.0, 0.86, 0.42), strength=0.52)
    mats = [sandstone_m, adobe_m, wood_m, awning_m, turq_m, gold_m, glow_m]

    bm = bmesh.new()
    # Grounded sandstone plinth (-0.36..+0.62) & warm sun-baked adobe pavilion body (0.62..3.68)
    add_box(bm, (0.0, -0.30, 0.12), (5.16, 4.96, 0.98), mat_idx=0, bevel_w=0.05)
    add_box(bm, (0.0, -0.30, 2.16), (4.76, 4.52, 3.08), mat_idx=1, bevel_w=0.08)
    # Rooftop crenelated adobe parapet walls & projecting cedar roof viga beams!
    for py in (-2.42, 1.82):
        add_box(bm, (0.0, py, 3.92), (4.78, 0.28, 0.56), mat_idx=1, bevel_w=0.03)
    for px in (-2.24, 2.24):
        add_box(bm, (px, -0.30, 3.92), (0.28, 4.52, 0.56), mat_idx=1, bevel_w=0.03)
    for vx in (-1.75, -0.88, 0.0, 0.88, 1.75):
        add_cyl(bm, (vx, -0.30, 3.52), 0.085, 0.085, 5.18, segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    # Striped turquoise-and-saffron front bazaar cloth awning canopy (-Y = -2.55..-3.30) + timber support posts!
    add_box(bm, (0.0, -2.92, 2.66), (4.36, 1.12, 0.12), rot=(0.28, 0.0, 0.0), mat_idx=3, bevel_w=0.015)
    for ax in (-1.92, 1.92):
        add_cyl(bm, (ax, -3.26, 1.56), 0.075, 0.075, 1.98, segs=8, mat_idx=2)
        add_sphere(bm, (ax, -3.26, 2.48), 0.12, u_segs=8, v_segs=6, mat_idx=5)
    # Arched turquoise-trimmed entrance doorway, glowing brass bazaar lantern, & shuttered side/front windows!
    add_box(bm, (0.0, -2.56, 1.56), (1.38, 0.18, 1.88), mat_idx=4, bevel_w=0.025)
    add_box(bm, (0.0, -2.62, 1.50), (1.08, 0.14, 1.74), mat_idx=2, bevel_w=0.02)
    add_sphere(bm, (0.0, -2.86, 2.40), 0.15, u_segs=8, v_segs=6, mat_idx=6)
    for wx in (-1.48, 1.48):
        add_box(bm, (wx, -2.58, 1.86), (0.86, 0.12, 0.94), mat_idx=6, bevel_w=0.01)
        add_box(bm, (wx, -2.65, 1.86), (0.06, 0.04, 0.96), mat_idx=2, bevel_w=0.004)
        add_box(bm, (wx, -2.65, 1.86), (0.88, 0.04, 0.06), mat_idx=2, bevel_w=0.004)
    # Iconic Persian/Ghibli Desert Wind-Catcher Tower (*Badgir*) rising on rear rooftop (z=3.70..6.58)!
    add_box(bm, (0.82, 0.58, 4.98), (1.68, 1.48, 2.58), mat_idx=1, bevel_w=0.05)
    add_box(bm, (0.82, 0.58, 6.26), (1.92, 1.72, 0.24), mat_idx=4, bevel_w=0.025)
    for sx in (0.44, 0.82, 1.20):
        add_box(bm, (sx, -0.18, 5.42), (0.14, 0.08, 1.18), mat_idx=2, bevel_w=0.008)
    add_cyl(bm, (0.82, 0.58, 6.50), 0.14, 0.03, 0.34, segs=8, mat_idx=5)
    # Pair of clay desert amphora spice jars & turquoise rooftop dome accent
    add_sphere(bm, (-1.28, -0.25, 4.02), 0.98, u_segs=14, v_segs=8, scale=(1.0, 1.0, 0.72), mat_idx=4)
    add_sphere(bm, (-1.28, -0.25, 4.74), 0.14, u_segs=8, v_segs=6, mat_idx=5)
    for jx, jy in [(-1.38, -2.92), (1.38, -2.92)]:
        add_sphere(bm, (jx, jy, 0.92), 0.26, u_segs=10, v_segs=8, scale=(0.95, 0.95, 1.32), mat_idx=0)
        add_torus(bm, (jx, jy, 1.22), 0.14, 0.035, maj_segs=12, min_segs=5, mat_idx=4)

    bmesh_to_obj(bm, "GhibliDesertAdobePavilion_AO", mats, uv_scale=0.34)
    export_scene_glb("ghibli_desert_adobe_pavilion.glb")


# ==============================================================================
# 8. ghibli_oasis_date_palm.glb — Sunfire Oasis Date Palm
#    Exact bounds: X[-1.7..3.2], Y[-2.1..2.8], Z[-0.42..6.24] (cut 3,624 -> ~950 verts!)
# ==============================================================================
def build_ghibli_oasis_date_palm():
    clear_scene()
    bark_m = make_wood_mat("M_OasisPalmBark", (0.46, 0.31, 0.18), (0.62, 0.44, 0.26))
    frond_m = make_foliage_mat("M_OasisPalmFrond", (0.18, 0.50, 0.22), (0.34, 0.68, 0.28))
    date_m = make_gold_mat("M_OasisGoldenDates", (0.84, 0.52, 0.14))
    mats = [bark_m, frond_m, date_m]

    bm = bmesh.new()
    # Gracefully curving segmented ringed desert palm trunk (z=-0.42..5.40, subtle scenic lean toward +X/+Y!)
    segs = 10
    prev_p = (0.0, 0.0, -0.42)
    crown_p = (0.68, 0.34, 5.42)
    for si in range(segs):
        t0 = si / float(segs)
        t1 = (si + 1) / float(segs)
        tm = 0.5 * (t0 + t1)
        cx = 0.68 * (tm ** 1.45)
        cy = 0.34 * (tm ** 1.45)
        cz = -0.42 + tm * 5.84
        r_bot = 0.44 * (1.0 - t0 * 0.48)
        r_top = 0.44 * (1.0 - t1 * 0.48)
        tilt_x = -0.09 * tm
        tilt_y = 0.18 * tm
        add_cyl(bm, (cx, cy, cz), r_bot, r_top, 0.64, segs=10, rot=(tilt_x, tilt_y, 0.0), mat_idx=0)
    # Palm crown heart & 4 golden-amber hanging desert date clusters!
    add_sphere(bm, crown_p, 0.38, u_segs=10, v_segs=8, mat_idx=0)
    for di in range(4):
        da = (di / 4.0) * math.tau + 0.4
        dx = crown_p[0] + math.cos(da) * 0.42
        dy = crown_p[1] + math.sin(da) * 0.42
        add_sphere(bm, (dx, dy, crown_p[2] - 0.34), 0.22, u_segs=8, v_segs=6, scale=(0.85, 0.85, 1.35), mat_idx=2)
    # 10 Graceful 3-segment sweeping feathery Studio Ghibli emerald palm fronds arching upward then drooping organically!
    for fi in range(10):
        fa = (fi / 10.0) * math.tau + (0.20 if fi % 2 else 0.0)
        ca, sa = math.cos(fa), math.sin(fa)
        elev = 0.28 if fi % 2 == 0 else -0.08
        # Segment 1: rising arch from crown
        p1x, p1y, p1z = crown_p[0] + ca * 0.68, crown_p[1] + sa * 0.68, crown_p[2] + 0.30 + elev * 0.48
        add_cyl(bm, (p1x, p1y, p1z), 0.28, 0.42, 1.18, segs=6, rot=(0.0, 1.24 - elev * 0.35, fa), mat_idx=1, smooth=False)
        # Segment 2: arching mid-frond blade
        p2x, p2y, p2z = crown_p[0] + ca * 1.62, crown_p[1] + sa * 1.62, crown_p[2] + 0.34 + elev * 0.52
        add_cyl(bm, (p2x, p2y, p2z), 0.40, 0.26, 1.08, segs=6, rot=(0.0, 1.72 - elev * 0.24, fa), mat_idx=1, smooth=False)
        # Segment 3: tapered gracefully drooping palm tip
        p3x, p3y, p3z = crown_p[0] + ca * 2.38, crown_p[1] + sa * 2.38, crown_p[2] - 0.14 + elev * 0.28
        add_cyl(bm, (p3x, p3y, p3z), 0.24, 0.03, 0.96, segs=6, rot=(0.0, 2.28 - elev * 0.18, fa), mat_idx=1, smooth=False)

    bmesh_to_obj(bm, "GhibliOasisDatePalm_AO", mats, uv_scale=0.45)
    export_scene_glb("ghibli_oasis_date_palm.glb")


def main():
    build_ghibli_magma_colossus_boss()
    build_ghibli_volcanic_caldera_forge()
    build_ghibli_caldera_lantern_shrine()
    build_ghibli_basalt_geyser_spire()
    build_ghibli_volcanic_ember_cedar()
    build_ghibli_mirage_oasis_shrine()
    build_ghibli_desert_adobe_pavilion()
    build_ghibli_oasis_date_palm()
    print("[R106_CALDERA_OASIS] ALL 8 STUDIO GHIBLI VOLCANIC CALDERA, MAGMA BOSS & SUNFIRE OASIS GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
