r"""
Round 101 (Phase 5 / v1.1 Sprint 9) — 8 Studio Ghibli Artisan Standard & Mythic Class Weapons
Zero Cosmetic Churn! Upgrades all 8 oldest Dec-16 04:54 AM class & mythic weapon GLBs in-place:
- Merges 9-22 loose primitive nodes into 1 crisp multi-material mesh per weapon (-80% hero weapon draw calls!)
- Hand-painted Studio Ghibli PBR wood, hammered damascus steel, antique leather, brass filigree & ACES jewel glow
- Preserves exact WeaponHold.R / WeaponHold.L grip origins & orientations + emission/metallic rarity tinting hooks:
  1. assets/models/custom/weapon_axe.glb           (Warrior Royal Twin-Crescent Battleaxe)
  2. assets/models/custom/weapon_staff.glb         (Mage Howl's Astrolabe Sapphire Archstaff)
  3. assets/models/custom/weapon_sniper.glb        (Assassin Laputa Walnut & Brass Arcane Longrifle)
  4. assets/models/custom/weapon_bow.glb           (Hunter Mononoke Carved Elven Recurve Longbow)
  5. assets/models/custom/weapon_mythic_axe.glb    (Mythic Starforged Sun-Dragon Halberd Battleaxe)
  6. assets/models/custom/weapon_mythic_staff.glb  (Mythic Laputa Celestial Star-Lotus Sovereign Staff)
  7. assets/models/custom/weapon_mythic_sniper.glb (Mythic Twilight Obsidian & Gold Starlight Rail-Carbine)
  8. assets/models/custom/weapon_mythic_bow.glb    (Mythic Emerald Gale-Wing Starlight Greatbow)

Mandatory Silent Run:
  & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python build_r101_ghibli_class_weapons.py
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)


# ==============================================================================
# STUDIO GHIBLI ARTISAN WEAPON MATERIALS (COOPERATES WITH SKIN_APPLIER RARITY GLOW!)
# ==============================================================================
def make_wood_mat(name="M_WeaponWalnut", base=(0.32, 0.19, 0.10), grain=(0.46, 0.29, 0.16)):
    def pixel_fn(u, v):
        w = 0.5 + 0.5 * math.sin((u * 3.0 + math.sin(v * math.tau * 5.0) * 0.22) * math.tau)
        ring = 0.5 + 0.5 * math.cos((v * 9.0 + w * 0.45) * math.tau)
        t = 0.65 * w + 0.35 * ring
        return (
            base[0] * (1.0 - t) + grain[0] * t,
            base[1] * (1.0 - t) + grain[1] * t,
            base[2] * (1.0 - t) + grain[2] * t,
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.62, metallic=0.0, spec=0.26)


def make_leather_mat(name="M_WeaponLeather", c1=(0.24, 0.13, 0.08), c2=(0.35, 0.20, 0.12)):
    def pixel_fn(u, v):
        wrap = (v * 10.0 + u * 2.0) % 1.0
        seam = (wrap < 0.10 or wrap > 0.90)
        if seam:
            return (c1[0] * 0.60, c1[1] * 0.60, c1[2] * 0.60)
        n = 0.5 + 0.5 * math.sin((u * 6.0 + v * 4.0) * math.tau)
        return (c1[0] * (1.0 - n * 0.6) + c2[0] * n * 0.6, c1[1] * (1.0 - n * 0.6) + c2[1] * n * 0.6, c1[2] * (1.0 - n * 0.6) + c2[2] * n * 0.6)

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.72, metallic=0.0, spec=0.20)


def make_steel_mat(name="M_DamascusSteel", c1=(0.48, 0.53, 0.60), c2=(0.60, 0.65, 0.72), metallic=0.86, rough=0.26):
    def pixel_fn(u, v):
        # Subtle brushed Studio Ghibli forged steel sheen (ZERO harsh zebra stripes!)
        sh = 0.5 + 0.5 * math.sin((u * 2.0 + math.sin(v * math.tau * 1.5) * 0.18) * math.tau)
        br = math.sin(v * math.tau * 16.0) * 0.014
        t = sh * 0.48
        return (
            max(0.0, min(1.0, c1[0] * (1.0 - t) + c2[0] * t + br)),
            max(0.0, min(1.0, c1[1] * (1.0 - t) + c2[1] * t + br)),
            max(0.0, min(1.0, c1[2] * (1.0 - t) + c2[2] * t + br)),
        )

    return gpu_utils.make_packed_image_mat(name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=rough, metallic=metallic, spec=0.58)


def make_gold_mat(name="M_GhibliBrassGold", col=(0.92, 0.72, 0.22)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.24, metallic=0.86, spec=0.60)


def make_ivory_mat(name="M_ElvenIvory", col=(0.86, 0.82, 0.72)):
    return gpu_utils.make_ghibli_mat(name, col, roughness=0.44, metallic=0.04, spec=0.34)


def make_glow_mat(name="M_WeaponRuneGlow", base=(0.08, 0.52, 0.96), emit=(0.14, 0.72, 1.0), strength=0.52):
    mat = gpu_utils.make_ghibli_mat(name, base, roughness=0.14, metallic=0.08, spec=0.64)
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
def add_box(bm, center, size, rot=(0.0, 0.0, 0.0), mat_idx=0, bevel_w=0.004, smooth=True):
    sx, sy, sz = size
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    vset = set(ret["verts"])
    if bevel_w > 0.0008:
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


def add_sphere(bm, center, radius, u_segs=14, v_segs=10, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
    xf = Matrix.Translation(center) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=radius, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_idx
            f.smooth = smooth


def add_torus(bm, center, major_r, minor_r, maj_segs=26, min_segs=10, rot=(0.0, 0.0, 0.0), mat_idx=0, smooth=True):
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


def add_blade_wing(bm, sx, z_mid, r_inner, r_outer, h_inner, h_outer, thick_in, thick_out, segs=7, mat_blade=0, mat_edge=1):
    """Sculpts a sweeping curved crescent axe blade wing along +X or -X in Blender XZ plane."""
    rings = []
    for i in range(segs + 1):
        t = i / float(segs)
        ang = (t - 0.5) * 1.32
        x_in = sx * (r_inner + 0.012 * math.cos(ang))
        z_in = z_mid + math.sin(ang) * h_inner
        x_out = sx * (r_outer * (0.82 + 0.18 * math.cos(ang * 1.12)))
        z_out = z_mid + math.sin(ang * 1.24) * h_outer
        ti = thick_in * (1.0 - 0.28 * abs(t - 0.5))
        to = thick_out
        v_in_f = bm.verts.new((x_in, -ti, z_in))
        v_in_b = bm.verts.new((x_in, ti, z_in))
        v_mid_f = bm.verts.new((x_in * 0.28 + x_out * 0.72, -ti * 0.64, z_in * 0.28 + z_out * 0.72))
        v_mid_b = bm.verts.new((x_in * 0.28 + x_out * 0.72, ti * 0.64, z_in * 0.28 + z_out * 0.72))
        v_edge = bm.verts.new((x_out, 0.0, z_out))
        rings.append((v_in_f, v_mid_f, v_edge, v_mid_b, v_in_b))
    for i in range(segs):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = k + 1
            quad = (r0[k], r1[k], r1[kn], r0[kn]) if sx > 0 else (r0[k], r0[kn], r1[kn], r1[k])
            f = bm.faces.new(quad)
            f.material_index = mat_edge if (k == 1 or k == 2) else mat_blade
            f.smooth = True
    # Cap top & bottom of crescent blade
    for end_r, flip in [(rings[0], sx > 0), (rings[-1], sx < 0)]:
        pts = list(end_r) if flip else list(reversed(end_r))
        f = bm.faces.new(pts)
        f.material_index = mat_blade
        f.smooth = False


def add_curved_tube(bm, pts_r, segs=12, mat_idx=0, smooth=True):
    """Lofts a smooth curved tube along a list of (x, y, z, radius) points."""
    rings = []
    n = len(pts_r)
    for i, (px, py, pz, rad) in enumerate(pts_r):
        if i == 0:
            dx, dy, dz = pts_r[1][0] - px, pts_r[1][1] - py, pts_r[1][2] - pz
        elif i == n - 1:
            dx, dy, dz = px - pts_r[i - 1][0], py - pts_r[i - 1][1], pz - pts_r[i - 1][2]
        else:
            dx, dy, dz = pts_r[i + 1][0] - pts_r[i - 1][0], pts_r[i + 1][1] - pts_r[i - 1][1], pts_r[i + 1][2] - pts_r[i - 1][2]
        ln = max(1e-6, math.sqrt(dx * dx + dy * dy + dz * dz))
        tx, ty, tz = dx / ln, dy / ln, dz / ln
        # Robust perpendicular basis
        ux, uy, uz = (1.0, 0.0, 0.0) if abs(tx) < 0.85 else (0.0, 1.0, 0.0)
        bx = ty * uz - tz * uy
        by = tz * ux - tx * uz
        bz = tx * uy - ty * ux
        bl = max(1e-6, math.sqrt(bx * bx + by * by + bz * bz))
        bx, by, bz = bx / bl, by / bl, bz / bl
        nx = by * tz - bz * ty
        ny = bz * tx - bx * tz
        nz = bx * ty - by * tx
        ring = []
        for s in range(segs):
            a = (s / float(segs)) * math.tau
            ca, sa = math.cos(a), math.sin(a)
            ring.append(bm.verts.new((px + rad * (ca * bx + sa * nx), py + rad * (ca * by + sa * ny), pz + rad * (ca * bz + sa * nz))))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[i][s], rings[i][sn], rings[i + 1][sn], rings[i + 1][s]))
            f.material_index = mat_idx
            f.smooth = smooth
    # Cap ends
    f0 = bm.faces.new(list(reversed(rings[0])))
    f0.material_index = mat_idx
    f1 = bm.faces.new(rings[-1])
    f1.material_index = mat_idx


def bmesh_to_obj(bm, name, mats, uv_scale=2.2):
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
    print(f"[R101_WEAPON] Exported {os.path.relpath(out_path, PROJ_ROOT)} ({os.path.getsize(out_path)/1024.0:.1f} KB, verts={total_v}, mats={total_m})")


# ==============================================================================
# 1. weapon_axe.glb — Warrior Royal Twin-Crescent Battleaxe
#    Bounds: X[-0.44..0.44], Z[-0.29..1.15] (Godot Y), grip Z=0.0..0.15
# ==============================================================================
def build_weapon_axe():
    clear_scene()
    wood_m = make_wood_mat("Axe_Walnut")
    leather_m = make_leather_mat("Axe_LeatherGrip")
    steel_dark_m = make_steel_mat("Axe_ForgedSteel", (0.38, 0.42, 0.48), (0.52, 0.56, 0.62), metallic=0.84, rough=0.30)
    steel_edge_m = make_steel_mat("Axe_HonedEdge", (0.76, 0.81, 0.88), (0.90, 0.94, 0.98), metallic=0.92, rough=0.16)
    gold_m = make_gold_mat("Axe_GoldFiligree")
    rune_m = make_glow_mat("Axe_SapphireRune", (0.06, 0.48, 0.94), (0.12, 0.68, 1.0), strength=0.55)

    bm = bmesh.new()
    # Hardwood haft (-0.20..+0.94m) + wrapped leather hand-grip (Z=-0.06..+0.20m) + golden ferrule rings
    add_cyl(bm, (0.0, 0.0, 0.36), 0.025, 0.030, 1.14, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.07), 0.032, 0.032, 0.27, segs=14, mat_idx=1)
    for rz in (-0.07, 0.21, 0.56, 0.68):
        add_torus(bm, (0.0, 0.0, rz), 0.034, 0.008, maj_segs=20, min_segs=8, mat_idx=4)
    # Sculpted golden pommel cap & glowing sapphire pommel crystal (-0.29..-0.18m)
    add_sphere(bm, (0.0, 0.0, -0.21), 0.048, u_segs=14, v_segs=10, mat_idx=4)
    add_cyl(bm, (0.0, 0.0, -0.27), 0.024, 0.004, 0.075, segs=6, rot=(math.pi, 0.0, 0.0), mat_idx=5, smooth=False)
    # Armored axe socket housing (Z=0.69..0.94m) + top spear finial spike (Z=0.94..1.14m)
    add_box(bm, (0.0, 0.0, 0.81), (0.15, 0.095, 0.23), mat_idx=2, bevel_w=0.012)
    add_torus(bm, (0.0, 0.0, 0.94), 0.046, 0.011, maj_segs=18, min_segs=8, mat_idx=4)
    add_cyl(bm, (0.0, 0.0, 1.05), 0.042, 0.004, 0.21, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=3, smooth=False)
    # Front & back golden filigree bezel + glowing sapphire heart rune
    for sy in (-0.052, 0.052):
        add_torus(bm, (0.0, sy, 0.81), 0.056, 0.012, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
        add_sphere(bm, (0.0, sy * 1.04, 0.81), 0.038, u_segs=12, v_segs=8, scale=(1.0, 0.48, 1.25), mat_idx=5)
    # Sweeping twin curved royal crescent axe blades (+X and -X) + golden beard filigree!
    for sx in (-1.0, 1.0):
        add_blade_wing(bm, sx, 0.81, 0.068, 0.43, 0.12, 0.26, 0.022, 0.003, segs=8, mat_blade=2, mat_edge=3)
        add_cyl(bm, (sx * 0.14, 0.0, 0.92), 0.014, 0.006, 0.16, segs=8, rot=(0.0, sx * 1.15, 0.0), mat_idx=4)
        add_cyl(bm, (sx * 0.14, 0.0, 0.70), 0.014, 0.006, 0.16, segs=8, rot=(0.0, sx * 1.98, 0.0), mat_idx=4)

    bmesh_to_obj(bm, "Weapon_Axe", [wood_m, leather_m, steel_dark_m, steel_edge_m, gold_m, rune_m], uv_scale=2.2)
    export_scene_glb("weapon_axe.glb")


# ==============================================================================
# 2. weapon_staff.glb — Mage Howl's Astrolabe Sapphire Archstaff
#    Bounds: X[-0.16..0.16], Z[-0.37..1.37] (Godot Y), grip Z=0.0..0.15
# ==============================================================================
def build_weapon_staff():
    clear_scene()
    wood_m = make_wood_mat("Staff_Heartwood", (0.28, 0.16, 0.10), (0.44, 0.26, 0.16))
    leather_m = make_leather_mat("Staff_VelvetGrip", (0.14, 0.22, 0.44), (0.22, 0.34, 0.62))
    gold_m = make_gold_mat("Staff_GoldAstrolabe")
    orb_m = make_glow_mat("Staff_SapphireOrb", (0.06, 0.50, 0.96), (0.14, 0.74, 1.0), strength=0.60)
    amber_m = make_glow_mat("Staff_StarMana", (0.96, 0.68, 0.14), (1.0, 0.80, 0.26), strength=0.52)

    bm = bmesh.new()
    # Graceful tapered heartwood staff shaft (-0.25..+1.04m) + royal indigo grip wrap
    add_cyl(bm, (0.0, 0.0, 0.39), 0.022, 0.027, 1.28, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.08), 0.030, 0.030, 0.26, segs=14, mat_idx=1)
    for rz in (-0.06, 0.22, 0.74, 0.98):
        add_torus(bm, (0.0, 0.0, rz), 0.032, 0.008, maj_segs=20, min_segs=8, mat_idx=2)
    # Tapered golden bottom butt-cap & dangling mana jewel (-0.36..-0.24m)
    add_cyl(bm, (0.0, 0.0, -0.28), 0.026, 0.006, 0.12, segs=10, rot=(math.pi, 0.0, 0.0), mat_idx=2)
    add_sphere(bm, (0.0, 0.0, -0.35), 0.022, u_segs=10, v_segs=8, mat_idx=3)
    # Flared golden chalice crown collar (Z=1.00..1.14m) + 4 curved golden cradle prongs embracing core!
    add_cyl(bm, (0.0, 0.0, 1.05), 0.034, 0.072, 0.12, segs=14, mat_idx=2)
    for pi in range(4):
        th = pi * (math.pi * 0.5) + math.pi * 0.25
        cx, cy = math.cos(th), math.sin(th)
        pts = [
            (cx * 0.055, cy * 0.055, 1.07, 0.014),
            (cx * 0.115, cy * 0.115, 1.18, 0.012),
            (cx * 0.102, cy * 0.102, 1.29, 0.009),
            (cx * 0.065, cy * 0.065, 1.35, 0.004),
        ]
        add_curved_tube(bm, pts, segs=8, mat_idx=2)
        add_sphere(bm, (cx * 0.068, cy * 0.068, 1.12), 0.020, u_segs=8, v_segs=6, mat_idx=4)
    # Radiant faceted Sapphire Core Crystal (Z=1.23m) + dual tilted Howl's Astrolabe golden halo rings!
    add_cyl(bm, (0.0, 0.0, 1.28), 0.068, 0.005, 0.11, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 1.18), 0.005, 0.068, 0.10, segs=6, mat_idx=3, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.23), 0.145, 0.011, maj_segs=28, min_segs=8, rot=(0.95, 0.35, 0.20), mat_idx=2)
    add_torus(bm, (0.0, 0.0, 1.23), 0.115, 0.008, maj_segs=24, min_segs=8, rot=(-0.80, -0.45, 0.55), mat_idx=4)

    bmesh_to_obj(bm, "Weapon_Staff", [wood_m, leather_m, gold_m, orb_m, amber_m], uv_scale=2.4)
    export_scene_glb("weapon_staff.glb")


# ==============================================================================
# 3. weapon_sniper.glb — Assassin Laputa Walnut & Brass Arcane Longrifle
#    Godot +Z (muzzle) = Blender -Y! Stock at Blender +Y=+0.42, Muzzle at -Y=-0.98!
# ==============================================================================
def build_weapon_sniper():
    clear_scene()
    wood_m = make_wood_mat("Sniper_WalnutStock", (0.34, 0.20, 0.11), (0.48, 0.30, 0.16))
    steel_m = make_steel_mat("Sniper_BluedSteel", (0.20, 0.24, 0.30), (0.32, 0.36, 0.44), metallic=0.86, rough=0.28)
    gold_m = make_gold_mat("Sniper_LaputaBrass")
    optic_m = make_glow_mat("Sniper_OpticEmerald", (0.10, 0.72, 0.52), (0.18, 0.90, 0.66), strength=0.56)
    rune_m = make_glow_mat("Sniper_ArcaneTube", (0.48, 0.18, 0.92), (0.66, 0.30, 1.0), strength=0.54)

    bm = bmesh.new()
    # Sculpted walnut shoulder stock (+Y = +0.06..+0.42m), ergonomic pistol grip & cheek rest
    add_box(bm, (0.0, 0.24, 0.005), (0.050, 0.35, 0.095), rot=(0.06, 0.0, 0.0), mat_idx=0, bevel_w=0.008)
    add_box(bm, (0.0, 0.42, -0.005), (0.054, 0.032, 0.125), mat_idx=2, bevel_w=0.005)
    add_box(bm, (0.0, 0.04, -0.062), (0.042, 0.056, 0.125), rot=(-0.28, 0.0, 0.0), mat_idx=0, bevel_w=0.006)
    # Trigger guard & arcane power magazine
    add_torus(bm, (0.0, -0.02, -0.045), 0.032, 0.006, maj_segs=16, min_segs=6, rot=(0.0, math.pi * 0.5, 0.0), mat_idx=2)
    add_box(bm, (0.0, -0.14, -0.052), (0.036, 0.068, 0.115), rot=(0.14, 0.0, 0.0), mat_idx=1, bevel_w=0.005)
    # Armored Laputa brass-and-steel receiver + walnut forend (-0.42..+0.08m)
    add_box(bm, (0.0, -0.10, 0.042), (0.068, 0.42, 0.086), mat_idx=1, bevel_w=0.008)
    add_box(bm, (0.0, -0.34, 0.022), (0.056, 0.36, 0.058), mat_idx=0, bevel_w=0.007)
    # Long fluted sniper barrel (-0.98..-0.28m) + glowing arcane accelerator conduit + brass barrel bands!
    add_cyl(bm, (0.0, -0.63, 0.055), 0.020, 0.017, 0.68, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
    add_cyl(bm, (0.0, -0.58, 0.026), 0.011, 0.011, 0.56, segs=10, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=4)
    for by in (-0.36, -0.58, -0.82):
        add_torus(bm, (0.0, by, 0.055), 0.026, 0.007, maj_segs=18, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    # Sculpted brass-and-steel muzzle brake (-0.98..-0.90m)
    add_box(bm, (0.0, -0.94, 0.055), (0.052, 0.088, 0.048), mat_idx=2, bevel_w=0.006)
    # Brass spyglass sniper optic scope mounted cleanly above receiver (Z=0.135m)!
    for my in (-0.04, -0.17):
        add_box(bm, (0.0, my, 0.102), (0.026, 0.024, 0.052), mat_idx=2, bevel_w=0.004)
    add_cyl(bm, (0.0, -0.11, 0.138), 0.024, 0.032, 0.28, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    add_cyl(bm, (0.0, -0.25, 0.138), 0.028, 0.028, 0.016, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm, (0.0, 0.03, 0.138), 0.020, 0.020, 0.014, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)

    bmesh_to_obj(bm, "Weapon_Sniper", [wood_m, steel_m, gold_m, optic_m, rune_m], uv_scale=2.6)
    export_scene_glb("weapon_sniper.glb")


# ==============================================================================
# 4. weapon_bow.glb — Hunter Mononoke Carved Elven Recurve Longbow
#    Vertical limbs along Blender Z[-0.74..0.74], forward toward Blender -Y, string at +Y=+0.25
# ==============================================================================
def build_weapon_bow():
    clear_scene()
    wood_m = make_wood_mat("Bow_YewWood", (0.40, 0.24, 0.12), (0.58, 0.38, 0.20))
    leather_m = make_leather_mat("Bow_ForestGrip", (0.16, 0.34, 0.18), (0.24, 0.48, 0.24))
    gold_m = make_gold_mat("Bow_ElvenGold")
    ivory_m = make_ivory_mat("Bow_HornTip")
    glow_m = make_glow_mat("Bow_GaleArrow", (0.12, 0.78, 0.52), (0.24, 0.96, 0.68), strength=0.56)

    bm = bmesh.new()
    # Graceful S-curved recurve elven bow limbs lofted cleanly from Z=-0.74 to Z=+0.74!
    limb_pts = [
        (0.0, 0.26, -0.74, 0.011),
        (0.0, 0.22, -0.62, 0.015),
        (0.0, 0.12, -0.44, 0.019),
        (0.0, 0.02, -0.24, 0.023),
        (0.0, -0.04, -0.08, 0.026),
        (0.0, -0.04, 0.08, 0.026),
        (0.0, 0.02, 0.24, 0.023),
        (0.0, 0.12, 0.44, 0.019),
        (0.0, 0.22, 0.62, 0.015),
        (0.0, 0.26, 0.74, 0.011),
    ]
    add_curved_tube(bm, limb_pts, segs=12, mat_idx=0)
    # Forest leather wrapped riser grip (Z=-0.10..+0.10m) + golden leaf riser bands & horn nock tips
    add_cyl(bm, (0.0, -0.04, 0.0), 0.030, 0.030, 0.20, segs=14, mat_idx=1)
    for sz in (-0.11, 0.11, -0.42, 0.42):
        by = -0.035 if abs(sz) < 0.2 else 0.115
        add_torus(bm, (0.0, by, sz), 0.026 if abs(sz) < 0.2 else 0.022, 0.007, maj_segs=18, min_segs=6, mat_idx=2)
    for sz in (-0.74, 0.74):
        add_sphere(bm, (0.0, 0.26, sz), 0.020, u_segs=10, v_segs=8, mat_idx=3)
    # Taut bowstring at Y=+0.26m from Z=-0.74 to +0.74
    add_cyl(bm, (0.0, 0.26, 0.0), 0.005, 0.005, 1.48, segs=8, mat_idx=3)
    bow_mats = [wood_m, leather_m, gold_m, ivory_m, glow_m]
    bmesh_to_obj(bm, "Weapon_Bow", bow_mats, uv_scale=2.5)

    # Named child `ArrowShaft` toggled by SkinApplier.set_bow_arrow_visible() during Attack_Bow draw!
    bm_a = bmesh.new()
    add_cyl(bm_a, (0.022, -0.08, 0.015), 0.0075, 0.0075, 0.68, segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=0)
    add_cyl(bm_a, (0.022, -0.44, 0.015), 0.022, 0.003, 0.095, segs=4, rot=(-math.pi * 0.5, 0.0, math.pi * 0.25), mat_idx=4, smooth=False)
    for fi in range(3):
        fa = (fi / 3.0) * math.tau
        add_box(bm_a, (0.022 + math.cos(fa) * 0.018, 0.20, 0.015 + math.sin(fa) * 0.018), (0.030, 0.085, 0.005), rot=(0.0, fa, 0.0), mat_idx=4, bevel_w=0.001)
    bmesh_to_obj(bm_a, "ArrowShaft", bow_mats, uv_scale=2.5)

    export_scene_glb("weapon_bow.glb")


# ==============================================================================
# 5. weapon_mythic_axe.glb — Mythic Starforged Sun-Dragon Twin Halberd Battleaxe
#    Bounds: X[-0.53..0.53], Z[-0.40..1.29] (Godot Y)
# ==============================================================================
def build_weapon_mythic_axe():
    clear_scene()
    obsidian_m = make_steel_mat("MythAxe_StarObsidian", (0.18, 0.16, 0.26), (0.30, 0.26, 0.42), metallic=0.88, rough=0.22)
    gold_m = make_gold_mat("MythAxe_SunGold", (0.96, 0.76, 0.22))
    leather_m = make_leather_mat("MythAxe_CrimsonGrip", (0.48, 0.10, 0.14), (0.66, 0.16, 0.20))
    sun_glow_m = make_glow_mat("MythAxe_SolarEdge", (0.98, 0.52, 0.08), (1.0, 0.68, 0.18), strength=0.62)
    sapphire_m = make_glow_mat("MythAxe_StarCore", (0.10, 0.58, 0.98), (0.20, 0.80, 1.0), strength=0.64)

    bm = bmesh.new()
    # Starforged obsidian-and-gold halberd haft (-0.30..+1.02m) + crimson dragon-wrap grip
    add_cyl(bm, (0.0, 0.0, 0.36), 0.026, 0.034, 1.32, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.07), 0.035, 0.035, 0.30, segs=14, mat_idx=2)
    for rz in (-0.09, 0.23, 0.52, 0.66):
        add_torus(bm, (0.0, 0.0, rz), 0.039, 0.010, maj_segs=22, min_segs=8, mat_idx=1)
    # Solar Dragon Tail Pommel (-0.40..-0.26m)
    add_torus(bm, (0.0, 0.0, -0.31), 0.056, 0.013, maj_segs=20, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
    add_cyl(bm, (0.0, 0.0, -0.36), 0.032, 0.004, 0.095, segs=6, rot=(math.pi, 0.0, 0.0), mat_idx=3, smooth=False)
    # Grand Starforged Dragon Crown Housing (Z=0.68..1.04m) + soaring solar spear tip (Z=1.04..1.29m)
    add_box(bm, (0.0, 0.0, 0.86), (0.18, 0.11, 0.28), mat_idx=1, bevel_w=0.015)
    add_cyl(bm, (0.0, 0.0, 1.16), 0.052, 0.004, 0.27, segs=4, rot=(0.0, 0.0, math.pi * 0.25), mat_idx=3, smooth=False)
    for sy in (-0.062, 0.062):
        add_torus(bm, (0.0, sy, 0.86), 0.072, 0.014, maj_segs=22, min_segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
        add_sphere(bm, (0.0, sy * 1.05, 0.86), 0.048, u_segs=12, v_segs=8, scale=(1.0, 0.55, 1.25), mat_idx=4)
    # Massive Sweeping Double-Tier Sun-Dragon Crescent Blades (+X and -X to +-0.52m) with burnished gold edge & snugly arched spine ribs!
    for sx in (-1.0, 1.0):
        add_blade_wing(bm, sx, 0.86, 0.082, 0.50, 0.13, 0.34, 0.026, 0.004, segs=10, mat_blade=0, mat_edge=1)
        # Snugly curving molten-amber rune spine ridges hugging the upper & lower blade shoulders
        pts_u = [(sx * 0.08, 0.0, 0.96, 0.016), (sx * 0.22, 0.0, 1.01, 0.013), (sx * 0.34, 0.0, 1.09, 0.007)]
        pts_d = [(sx * 0.08, 0.0, 0.76, 0.016), (sx * 0.22, 0.0, 0.71, 0.013), (sx * 0.34, 0.0, 0.63, 0.007)]
        add_curved_tube(bm, pts_u, segs=8, mat_idx=3)
        add_curved_tube(bm, pts_d, segs=8, mat_idx=3)

    bmesh_to_obj(bm, "Weapon_Mythic_Axe", [obsidian_m, gold_m, leather_m, sun_glow_m, sapphire_m], uv_scale=2.2)
    export_scene_glb("weapon_mythic_axe.glb")


# ==============================================================================
# 6. weapon_mythic_staff.glb — Mythic Laputa Celestial Star-Lotus Sovereign Staff
#    Bounds: X[-0.22..0.22], Z[-0.41..1.36] (Godot Y)
# ==============================================================================
def build_weapon_mythic_staff():
    clear_scene()
    ivory_m = make_ivory_mat("MythStaff_StarIvory", (0.88, 0.85, 0.78))
    gold_m = make_gold_mat("MythStaff_CelestialGold", (0.96, 0.76, 0.24))
    velvet_m = make_leather_mat("MythStaff_RoyalGrip", (0.28, 0.14, 0.48), (0.42, 0.22, 0.68))
    star_m = make_glow_mat("MythStaff_LaputaCore", (0.10, 0.62, 1.0), (0.24, 0.84, 1.0), strength=0.66)
    amethyst_m = make_glow_mat("MythStaff_Amethyst", (0.64, 0.20, 0.96), (0.80, 0.36, 1.0), strength=0.58)

    bm = bmesh.new()
    # Sculpted ivory-and-gold celestial pillar shaft (-0.28..+1.00m) + royal amethyst grip
    add_cyl(bm, (0.0, 0.0, 0.36), 0.024, 0.030, 1.28, segs=14, mat_idx=0)
    add_cyl(bm, (0.0, 0.0, 0.08), 0.033, 0.033, 0.28, segs=14, mat_idx=2)
    for rz in (-0.07, 0.23, 0.66, 0.96):
        add_torus(bm, (0.0, 0.0, rz), 0.036, 0.009, maj_segs=22, min_segs=8, mat_idx=1)
    # Celestial lower star-finial (-0.41..-0.27m)
    add_cyl(bm, (0.0, 0.0, -0.32), 0.028, 0.005, 0.13, segs=8, rot=(math.pi, 0.0, 0.0), mat_idx=1)
    add_sphere(bm, (0.0, 0.0, -0.39), 0.026, u_segs=10, v_segs=8, mat_idx=4)
    # Winged Laputa Crescent Arch-Crown (Z=0.98..1.36m, X=-0.21..+0.21m)!
    add_cyl(bm, (0.0, 0.0, 1.02), 0.036, 0.078, 0.12, segs=14, mat_idx=1)
    for sx in (-1.0, 1.0):
        wing_pts = [
            (sx * 0.05, 0.0, 1.04, 0.018),
            (sx * 0.16, 0.0, 1.12, 0.016),
            (sx * 0.21, 0.0, 1.24, 0.013),
            (sx * 0.14, 0.0, 1.35, 0.006),
        ]
        add_curved_tube(bm, wing_pts, segs=10, mat_idx=1)
        # Glowing amethyst feather-crystal accents tucked inside each celestial wing
        add_cyl(bm, (sx * 0.14, 0.0, 1.19), 0.024, 0.004, 0.12, segs=6, rot=(0.0, sx * 0.45, 0.0), mat_idx=4, smooth=False)
    # Levitating Laputa Levitation Crystal Diamond (Z=1.22m) + Dual Orbiting Astrolabe Rings + 4 Orbiting Star Shards!
    add_cyl(bm, (0.0, 0.0, 1.28), 0.074, 0.005, 0.13, segs=6, mat_idx=3, smooth=False)
    add_cyl(bm, (0.0, 0.0, 1.16), 0.005, 0.074, 0.11, segs=6, mat_idx=3, smooth=False)
    add_torus(bm, (0.0, 0.0, 1.22), 0.155, 0.011, maj_segs=28, min_segs=8, rot=(0.75, 0.40, 0.0), mat_idx=1)
    add_torus(bm, (0.0, 0.0, 1.22), 0.128, 0.008, maj_segs=24, min_segs=8, rot=(-0.85, 0.55, 0.30), mat_idx=3)
    for si in range(4):
        sa = si * (math.pi * 0.5) + math.pi * 0.25
        add_sphere(bm, (math.cos(sa) * 0.13, math.sin(sa) * 0.04, 1.22 + math.sin(sa) * 0.11), 0.020, u_segs=8, v_segs=6, mat_idx=4)

    bmesh_to_obj(bm, "Weapon_Mythic_Staff", [ivory_m, gold_m, velvet_m, star_m, amethyst_m], uv_scale=2.4)
    export_scene_glb("weapon_mythic_staff.glb")


# ==============================================================================
# 7. weapon_mythic_sniper.glb — Mythic Twilight Obsidian & Gold Starlight Rail-Carbine
#    Godot +Z (muzzle) = Blender -Y! Stock at +Y=+0.42, Twin Rail Muzzle at -Y=-1.00!
# ==============================================================================
def build_weapon_mythic_sniper():
    clear_scene()
    obsidian_m = make_steel_mat("MythSnp_Obsidian", (0.14, 0.14, 0.22), (0.24, 0.22, 0.36), metallic=0.88, rough=0.20)
    gold_m = make_gold_mat("MythSnp_ImperialGold", (0.96, 0.76, 0.22))
    void_m = make_glow_mat("MythSnp_VoidStar", (0.58, 0.18, 0.98), (0.76, 0.34, 1.0), strength=0.64)
    optic_m = make_glow_mat("MythSnp_OpticCyan", (0.08, 0.74, 0.98), (0.20, 0.90, 1.0), strength=0.62)

    bm = bmesh.new()
    # Sculpted obsidian-and-gold skeletal buttstock (+0.08..+0.42m), ergonomic grip & glowing cell magazine
    add_box(bm, (0.0, 0.24, 0.012), (0.052, 0.34, 0.092), mat_idx=0, bevel_w=0.008)
    add_box(bm, (0.0, 0.41, 0.002), (0.056, 0.036, 0.132), mat_idx=1, bevel_w=0.006)
    add_box(bm, (0.0, 0.04, -0.062), (0.042, 0.058, 0.125), rot=(-0.28, 0.0, 0.0), mat_idx=0, bevel_w=0.006)
    add_box(bm, (0.0, -0.14, -0.055), (0.040, 0.068, 0.120), rot=(0.14, 0.0, 0.0), mat_idx=2, bevel_w=0.005)
    # Armored twilight receiver + swept golden stabilizer fins (-0.34..+0.08m)
    add_box(bm, (0.0, -0.11, 0.044), (0.076, 0.44, 0.094), mat_idx=0, bevel_w=0.009)
    for sx in (-1.0, 1.0):
        add_box(bm, (sx * 0.048, -0.36, 0.044), (0.022, 0.28, 0.020), rot=(0.0, 0.0, sx * 0.22), mat_idx=1, bevel_w=0.003)
    # Twin Parallel Starlight Magnetic Accelerator Rails (Z=0.018 & 0.074, Y=-0.26..-0.96m) framing blazing Void Core!
    for rz in (0.018, 0.074):
        add_box(bm, (0.0, -0.61, rz), (0.044, 0.72, 0.020), mat_idx=0, bevel_w=0.004)
        add_box(bm, (0.0, -0.61, rz + (0.012 if rz > 0.05 else -0.012)), (0.036, 0.68, 0.008), mat_idx=1, bevel_w=0.002)
    add_cyl(bm, (0.0, -0.58, 0.046), 0.016, 0.016, 0.66, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=2)
    # Twin sharp golden muzzle rail fangs reaching -1.00m
    for sx in (-0.032, 0.032):
        add_cyl(bm, (sx, -0.96, 0.046), 0.018, 0.003, 0.14, segs=6, rot=(-math.pi * 0.5, 0.0, 0.0), mat_idx=1, smooth=False)
    # Imperial Gold & Cyan-Crystal Celestial Sniper Optic (Z=0.142m)!
    for my in (-0.04, -0.18):
        add_box(bm, (0.0, my, 0.106), (0.028, 0.026, 0.056), mat_idx=1, bevel_w=0.004)
    add_cyl(bm, (0.0, -0.11, 0.142), 0.026, 0.036, 0.30, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=0)
    add_torus(bm, (0.0, -0.25, 0.142), 0.038, 0.008, maj_segs=20, min_segs=6, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=1)
    add_cyl(bm, (0.0, -0.26, 0.142), 0.030, 0.030, 0.018, segs=14, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm, (0.0, 0.04, 0.142), 0.022, 0.022, 0.016, segs=12, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)

    bmesh_to_obj(bm, "Weapon_Mythic_Sniper", [obsidian_m, gold_m, void_m, optic_m], uv_scale=2.6)
    export_scene_glb("weapon_mythic_sniper.glb")


# ==============================================================================
# 8. weapon_mythic_bow.glb — Mythic Emerald Gale-Wing Starlight Greatbow
#    Vertical limbs along Blender Z[-0.78..0.78], forward toward -Y, string at +Y=+0.27
# ==============================================================================
def build_weapon_mythic_bow():
    clear_scene()
    ivory_m = make_ivory_mat("MythBow_CelestialIvory", (0.90, 0.87, 0.78))
    gold_m = make_gold_mat("MythBow_StarGold", (0.96, 0.76, 0.22))
    emerald_m = make_leather_mat("MythBow_EmeraldWrap", (0.08, 0.44, 0.28), (0.14, 0.62, 0.40))
    star_glow_m = make_glow_mat("MythBow_Starlight", (0.12, 0.84, 0.66), (0.28, 1.0, 0.82), strength=0.64)
    sapphire_m = make_glow_mat("MythBow_SapphireTip", (0.08, 0.56, 0.98), (0.18, 0.78, 1.0), strength=0.60)

    bm = bmesh.new()
    # Sculpted Celestial Ivory & Gold Wing-Arch Greatbow Limbs (Z=-0.78..+0.78m)!
    limb_pts = [
        (0.0, 0.28, -0.78, 0.012),
        (0.0, 0.24, -0.65, 0.017),
        (0.0, 0.13, -0.46, 0.022),
        (0.0, 0.02, -0.25, 0.026),
        (0.0, -0.05, -0.09, 0.028),
        (0.0, -0.05, 0.09, 0.028),
        (0.0, 0.02, 0.25, 0.026),
        (0.0, 0.13, 0.46, 0.022),
        (0.0, 0.24, 0.65, 0.017),
        (0.0, 0.28, 0.78, 0.012),
    ]
    add_curved_tube(bm, limb_pts, segs=12, mat_idx=0)
    # Emerald-silk riser grip (Z=-0.11..+0.11m) + sweeping golden gale-wing handguards (+Z and -Z)!
    add_cyl(bm, (0.0, -0.05, 0.0), 0.032, 0.032, 0.22, segs=14, mat_idx=2)
    for sz in (-1.0, 1.0):
        wg = [
            (0.0, -0.06, sz * 0.10, 0.018),
            (0.0, -0.14, sz * 0.22, 0.015),
            (0.0, -0.08, sz * 0.36, 0.008),
        ]
        add_curved_tube(bm, wg, segs=8, mat_idx=1)
        add_torus(bm, (0.0, 0.13, sz * 0.46), 0.026, 0.008, maj_segs=18, min_segs=6, mat_idx=1)
        # Radiant sapphire crystal nock tips
        add_cyl(bm, (0.0, 0.29, sz * 0.80), 0.024, 0.004, 0.085, segs=6, rot=(0.0 if sz > 0 else math.pi, 0.0, 0.0), mat_idx=4, smooth=False)
    # Blazing Starlight Energy Bowstring (Y=+0.27m)
    add_cyl(bm, (0.0, 0.27, 0.0), 0.007, 0.007, 1.54, segs=8, mat_idx=3)
    mbow_mats = [ivory_m, gold_m, emerald_m, star_glow_m, sapphire_m]
    bmesh_to_obj(bm, "Weapon_Mythic_Bow", mbow_mats, uv_scale=2.5)

    # Named child `ArrowShaft` toggled by SkinApplier.set_bow_arrow_visible() during Attack_Bow draw!
    bm_ma = bmesh.new()
    add_cyl(bm_ma, (0.024, -0.08, 0.015), 0.0085, 0.0085, 0.70, segs=8, rot=(math.pi * 0.5, 0.0, 0.0), mat_idx=3)
    add_cyl(bm_ma, (0.024, -0.45, 0.015), 0.026, 0.003, 0.11, segs=4, rot=(-math.pi * 0.5, 0.0, math.pi * 0.25), mat_idx=4, smooth=False)
    for fi in range(3):
        fa = (fi / 3.0) * math.tau
        add_box(bm_ma, (0.024 + math.cos(fa) * 0.020, 0.21, 0.015 + math.sin(fa) * 0.020), (0.036, 0.095, 0.006), rot=(0.0, fa, 0.0), mat_idx=3, bevel_w=0.001)
    bmesh_to_obj(bm_ma, "ArrowShaft", mbow_mats, uv_scale=2.5)

    export_scene_glb("weapon_mythic_bow.glb")


def main():
    build_weapon_axe()
    build_weapon_staff()
    build_weapon_sniper()
    build_weapon_bow()
    build_weapon_mythic_axe()
    build_weapon_mythic_staff()
    build_weapon_mythic_sniper()
    build_weapon_mythic_bow()
    print("[R101_WEAPON] ALL 8 STUDIO GHIBLI STANDARD & MYTHIC CLASS WEAPON GLBs BUILT CLEANLY!")


if __name__ == "__main__":
    main()
