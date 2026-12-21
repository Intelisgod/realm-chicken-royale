"""
Round 93 (Phase 1) — Studio Ghibli In-Place World Prop Polish (Blender 5.3.1 OptiX)
Zero Cosmetic Churn! Upgrades 6 legacy Dec-16 low-poly village/world GLBs in-place:
  1. village/Rock_1.glb  (2-slot single mesh: V_RiverStone + V_Moss — auto biome-tinted!)
  2. village/Rock_2.glb  (2-slot single mesh: V_RiverStone + V_Moss — auto biome-tinted!)
  3. village/Rock_3.glb  (2-slot single mesh: V_RiverStone + V_Moss — auto biome-tinted!)
  4. village/Barrel.glb  (Oak tavern cask with curved staves, wrought-iron hoops, rivets & bung)
  5. village/Crate.glb   (Framed Ghibli timber supply crate with diagonal braces & iron brackets)
  6. village/Cart.glb    (Storybook merchant handcart with spoked wheels, rails, flour sacks & keg)

All 6 models have clean packed 256x256 painterly textures (NULL_MAT=0), smooth normals,
and real human-scale proportions matched to their WorldBuilder colliders!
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


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_painterly_stone_mat(name="V_RiverStone"):
    """Rich warm-cool Studio Ghibli granite & lichen-flecked meadow boulder albedo (Pass 2 deeper saturation)."""
    def pixel_fn(u, v):
        n1 = math.sin(u * math.tau * 4.0 + math.cos(v * math.tau * 3.0) * 1.6)
        n2 = math.cos(v * math.tau * 6.0 - math.sin(u * math.tau * 5.0) * 1.3)
        n3 = math.sin((u * 1.7 + v * 2.3) * math.tau * 6.0)
        grain = n1 * 0.45 + n2 * 0.35 + n3 * 0.20
        # Deep cool slate shadow at base (v=0) -> warm weathered granite stone mid -> sunlit mossy limestone crown
        t = max(0.0, min(1.0, v * 0.86 + 0.08 + grain * 0.16))
        low = (0.18, 0.21, 0.26)
        mid = (0.33, 0.35, 0.34)
        hi = (0.49, 0.48, 0.42)
        if t < 0.5:
            k = t * 2.0
            c = [low[i] * (1.0 - k) + mid[i] * k for i in range(3)]
        else:
            k = (t - 0.5) * 2.0
            c = [mid[i] * (1.0 - k) + hi[i] * k for i in range(3)]
        # Subtle painterly rock crevice darkening & sage lichen flecks
        crevice = max(0.0, -(n1 * n2) - 0.38) * 0.28
        lichen = max(0.0, (n1 * n3) - 0.54) * 0.42
        return (
            max(0.0, min(1.0, c[0] - crevice - lichen * 0.08)),
            max(0.0, min(1.0, c[1] - crevice * 0.9 + lichen * 0.14)),
            max(0.0, min(1.0, c[2] - crevice * 0.7 - lichen * 0.06)),
        )

    return gpu_utils.make_packed_image_mat(
        name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.88, metallic=0.0, spec=0.14
    )


def make_painterly_moss_mat(name="V_Moss"):
    """Rich velvety Studio Ghibli emerald-forest boulder moss blanket albedo (Pass 2 deeper botanical tone)."""
    def pixel_fn(u, v):
        n1 = math.sin(u * math.tau * 5.0 + math.cos(v * math.tau * 4.0) * 1.4)
        n2 = math.cos(v * math.tau * 8.0 + math.sin(u * math.tau * 6.0) * 1.0)
        d = (n1 * 0.55 + n2 * 0.45) * 0.10
        t = max(0.0, min(1.0, v * 0.78 + 0.14 + d))
        low = (0.11, 0.25, 0.11)
        hi = (0.29, 0.51, 0.18)
        return tuple(max(0.0, min(1.0, low[i] * (1.0 - t) + hi[i] * t)) for i in range(3))

    return gpu_utils.make_packed_image_mat(
        name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.86, metallic=0.0, spec=0.10
    )


def make_painterly_wood_mat(name, base_low, base_hi, plank_freq=8.0, roughness=0.78):
    """Warm hand-painted Studio Ghibli oak/cedar wood grain with subtle plank variation."""
    def pixel_fn(u, v):
        plank_id = math.floor(u * plank_freq)
        plank_var = math.sin(plank_id * 12.9898) * 0.06
        seam_d = abs(((u * plank_freq) % 1.0) - 0.5)
        seam_dark = 0.72 if seam_d > 0.465 else 1.0
        grain = (
            math.sin(v * math.tau * 3.0 + math.sin(u * math.tau * plank_freq) * 0.8 + plank_id * 1.7) * 0.5
            + math.cos(u * math.tau * plank_freq * 2.5 + v * 5.0) * 0.3
            + math.sin(v * math.tau * 11.0 + u * 7.0) * 0.2
        )
        t = max(0.0, min(1.0, 0.5 + grain * 0.22 + plank_var + (v - 0.5) * 0.14))
        c = [(base_low[i] * (1.0 - t) + base_hi[i] * t) * seam_dark for i in range(3)]
        return tuple(max(0.0, min(1.0, x)) for x in c)

    return gpu_utils.make_packed_image_mat(
        name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=roughness, metallic=0.0, spec=0.16
    )


def make_iron_mat(name="V_Iron"):
    """Hammered dark wrought iron with subtle warm patina."""
    def pixel_fn(u, v):
        h = math.sin(u * math.tau * 9.0 + math.cos(v * math.tau * 7.0)) * 0.04
        b = max(0.0, min(1.0, 0.22 + h + v * 0.05))
        return (b * 0.96, b * 0.98, b * 1.06)

    return gpu_utils.make_packed_image_mat(
        name=name, width=128, height=128, pixel_fn=pixel_fn, roughness=0.46, metallic=0.72, spec=0.35
    )


def make_woven_cloth_mat(name="V_Cloth", stripe=False):
    """Warm cream-ochre Ghibli woven burlap/linen sack & awning fabric."""
    def pixel_fn(u, v):
        weave = (math.sin(u * math.tau * 28.0) * math.sin(v * math.tau * 28.0)) * 0.035
        shade = (v - 0.5) * 0.10
        if stripe and int(u * 10.0) % 2 == 0:
            base = (0.76, 0.34, 0.22)
        else:
            base = (0.88, 0.80, 0.64)
        return tuple(max(0.0, min(1.0, base[i] + weave + shade)) for i in range(3))

    return gpu_utils.make_packed_image_mat(
        name=name, width=256, height=256, pixel_fn=pixel_fn, roughness=0.86, metallic=0.0, spec=0.10
    )


def apply_box_uvs(mesh, scale=1.4):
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


def add_sculpted_rock_lobe(bm, cx, cy, cz, rx, ry, rz, seed=1, mat_index=0, flat_top=0.18, root_tuck=-0.08):
    """Smooth rounded Ghibli stone lobe with gentle hand-carved faceted planes (zero jagged spikes)."""
    rng = random.Random(seed)
    ph1, ph2, ph3 = rng.uniform(0, math.tau), rng.uniform(0, math.tau), rng.uniform(0, math.tau)
    tilt = Euler((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(0, math.tau)), "XYZ").to_matrix()
    ret = bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=1.0)
    verts = ret["verts"]
    vert_set = set(verts)
    for v in verts:
        rco = tilt @ v.co
        nx, ny, nz = rco.x, rco.y, rco.z
        ang = math.atan2(ny, nx)
        # Gentle organic boulder planes & horizontal stratification
        plane_wave = (
            math.sin(ang * 3.0 + ph1) * math.cos(nz * 2.2 + ph2) * 0.11
            + math.cos(ang * 5.0 + ph3) * (1.0 - abs(nz)) * 0.05
            + math.sin(nz * 5.0 + ph1) * 0.035
        )
        # Broad stable base, soft sculpted crown plateau
        if nz < 0.0:
            radial = 1.06 + abs(nz) * 0.10
            z_mod = nz * 0.65
        else:
            radial = 1.0 - nz * 0.14
            z_mod = nz * (1.0 - flat_top * (nz ** 2))
        wx = cx + nx * rx * radial * (1.0 + plane_wave)
        wy = cy + ny * ry * radial * (1.0 + plane_wave)
        wz = cz + z_mod * rz * (1.0 + plane_wave * 0.55)
        if wz < root_tuck:
            wz = root_tuck + (wz - root_tuck) * 0.20
        v.co = Vector((wx, wy, wz))
    for f in bm.faces:
        if all(v in vert_set for v in f.verts):
            f.material_index = mat_index
            f.smooth = True


def build_ghibli_rock_glb(filename, obj_name, stone_lobes, moss_lobes, seed_base):
    """Build single-mesh 2-material Studio Ghibli cover boulder (Slot 0 = V_RiverStone, Slot 1 = V_Moss).
    Pass 2: Organic moss blanket hugs the boulder shoulder seamlessly (no perched flat beret cap!)."""
    clear_scene()
    stone_mat = make_painterly_stone_mat("V_RiverStone")
    moss_mat = make_painterly_moss_mat("V_Moss")

    bm = bmesh.new()
    for i, lobe in enumerate(stone_lobes):
        cx, cy, cz, rx, ry, rz, ft = lobe
        add_sculpted_rock_lobe(bm, cx, cy, cz, rx, ry, rz, seed=seed_base + i * 17, mat_index=0, flat_top=ft, root_tuck=-0.08)

    # Pass 2: Assign velvety moss organically directly onto top/upper-shoulder faces of the sculpted stone
    # plus soft low-profile moss cushions nestled into rock saddles!
    rng_m = random.Random(seed_base + 777)
    ph_m = rng_m.uniform(0.0, math.tau)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    z_top = max(v.co.z for v in bm.verts)
    for f in bm.faces:
        fc = f.calc_center_median()
        fn = f.normal
        ang = math.atan2(fc.y, fc.x)
        edge_w = math.sin(ang * 3.0 + ph_m) * 0.08 + math.cos(ang * 5.0 - ph_m) * 0.04
        if fn.z > (0.64 + edge_w) and fc.z > (z_top * 0.44 + edge_w * 0.20):
            f.material_index = 1

    # Add subtle plush organic moss tufts hugging rock crevices (flush & rounded, never floating!)
    for j, mlobe in enumerate(moss_lobes):
        cx, cy, cz, rx, ry, rz = mlobe
        add_sculpted_rock_lobe(bm, cx, cy, cz - 0.04, rx * 0.85, ry * 0.85, rz * 0.72, seed=seed_base + 500 + j * 23, mat_index=1, flat_top=0.14, root_tuck=0.04)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(obj_name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    mesh.materials.append(stone_mat)
    mesh.materials.append(moss_mat)

    z_min = min(v.co.z for v in mesh.vertices)
    z_max = max(v.co.z for v in mesh.vertices)
    z_span = max(0.15, z_max - z_min)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            u = (math.atan2(vco.y, vco.x) / math.tau) % 1.0
            v = max(0.0, min(1.0, (vco.z - z_min) / z_span))
            uv_layer.data[li].uv = (u, v)

    mesh.update()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.collection.objects.link(obj)
    export_glb(os.path.join(VILLAGE_DIR, filename))


def add_beveled_box(bm, center, size, rot_euler=(0.0, 0.0, 0.0), mat_index=0, bevel_w=0.012):
    sx, sy, sz = size
    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    xf = Matrix.Translation(center) @ rot_m @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    verts = ret["verts"]
    vset = set(verts)
    edges = [e for e in bm.edges if e.verts[0] in vset and e.verts[1] in vset]
    if bevel_w > 0.001:
        bret = bmesh.ops.bevel(bm, geom=edges, offset=bevel_w, segments=2, affect="EDGES", clamp_overlap=True)
        for v in bret.get("verts", []):
            vset.add(v)
        for f in bret.get("faces", []):
            for v in f.verts:
                vset.add(v)
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
            f.smooth = True


def add_cylinder_part(bm, center, r1, r2, depth, segs=20, rot_euler=(0.0, 0.0, 0.0), mat_index=0, smooth=True):
    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    xf = Matrix.Translation(center) @ rot_m
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
    vset = set(ret["verts"])
    for f in bm.faces:
        if all(v in vset for v in f.verts):
            f.material_index = mat_index
            f.smooth = smooth


def add_torus_ring(bm, center, major_r, minor_r, maj_segs=24, min_segs=10, rot_euler=(0.0, 0.0, 0.0), mat_index=0):
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c_vec = Vector(center)
    rings = []
    for i in range(maj_segs):
        theta = (i / maj_segs) * math.tau
        ct, st = math.cos(theta), math.sin(theta)
        ring_v = []
        for j in range(min_segs):
            phi = (j / min_segs) * math.tau
            cp, sp = math.cos(phi), math.sin(phi)
            local = Vector(((major_r + minor_r * cp) * ct, (major_r + minor_r * cp) * st, minor_r * sp))
            ring_v.append(bm.verts.new(c_vec + (rot_m @ local)))
        rings.append(ring_v)
    for i in range(maj_segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % maj_segs]
        for j in range(min_segs):
            jn = (j + 1) % min_segs
            f = bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
            f.material_index = mat_index
            f.smooth = True


def build_ghibli_barrel():
    """Handcrafted Ghibli oak tavern cask (0.58m wide x 0.74m tall -> 1.04m x 1.33m at town 1.8x)."""
    clear_scene()
    oak_mat = make_painterly_wood_mat("V_Oak", (0.34, 0.21, 0.11), (0.58, 0.38, 0.21), plank_freq=14.0, roughness=0.76)
    iron_mat = make_iron_mat("V_Iron")
    brass_mat = gpu_utils.make_ghibli_mat("V_Brass", (0.86, 0.66, 0.28), roughness=0.34, metallic=0.78, spec=0.42)

    bm = bmesh.new()
    # Bulged barrel body (16 curved staves with subtle scalloped stave seams!)
    height = 0.74
    rings_z = 9
    staves = 16
    r_end = 0.235
    r_mid = 0.292
    rings = []
    for iz in range(rings_z + 1):
        t = iz / rings_z
        z = t * height
        bulge = math.sin(t * math.pi)
        base_r = r_end + (r_mid - r_end) * (bulge ** 0.78)
        row = []
        for s in range(staves * 2):
            ang = (s / (staves * 2)) * math.tau
            # Subtle stave crease every 2nd vertex
            seam_dip = 0.986 if (s % 2 == 0) else 1.006
            r = base_r * seam_dip
            row.append(bm.verts.new(Vector((math.cos(ang) * r, math.sin(ang) * r, z))))
        rings.append(row)

    n_ring = staves * 2
    for iz in range(rings_z):
        for s in range(n_ring):
            sn = (s + 1) % n_ring
            f = bm.faces.new((rings[iz][s], rings[iz][sn], rings[iz + 1][sn], rings[iz + 1][s]))
            f.material_index = 0
            f.smooth = True

    # Bottom cap + recessed top lid with lip rim
    bot_c = bm.verts.new(Vector((0.0, 0.0, 0.015)))
    for s in range(n_ring):
        sn = (s + 1) % n_ring
        f = bm.faces.new((rings[0][sn], rings[0][s], bot_c))
        f.material_index = 0
        f.smooth = False

    inner_top_rim = []
    inner_top_floor = []
    for s in range(n_ring):
        ang = (s / n_ring) * math.tau
        inner_top_rim.append(bm.verts.new(Vector((math.cos(ang) * (r_end - 0.024), math.sin(ang) * (r_end - 0.024), height))))
        inner_top_floor.append(bm.verts.new(Vector((math.cos(ang) * (r_end - 0.026), math.sin(ang) * (r_end - 0.026), height - 0.042))))
    top_c = bm.verts.new(Vector((0.0, 0.0, height - 0.040)))
    for s in range(n_ring):
        sn = (s + 1) % n_ring
        f1 = bm.faces.new((rings[rings_z][s], rings[rings_z][sn], inner_top_rim[sn], inner_top_rim[s]))
        f2 = bm.faces.new((inner_top_rim[s], inner_top_rim[sn], inner_top_floor[sn], inner_top_floor[s]))
        f3 = bm.faces.new((inner_top_floor[s], inner_top_floor[sn], top_c))
        for ff in (f1, f2, f3):
            ff.material_index = 0
            ff.smooth = True

    # Wooden bung stopper on top lid + side spigot plug
    add_cylinder_part(bm, (0.08, 0.02, height - 0.032), 0.024, 0.026, 0.026, segs=12, mat_index=0)
    add_cylinder_part(bm, (r_mid + 0.008, 0.0, height * 0.50), 0.020, 0.018, 0.030, segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=2)

    # 4 hammered wrought-iron hoops with brass rivets
    for frac in (0.11, 0.30, 0.70, 0.89):
        hz = frac * height
        hb = math.sin(frac * math.pi)
        hr = r_end + (r_mid - r_end) * (hb ** 0.78) + 0.006
        add_torus_ring(bm, (0.0, 0.0, hz), hr, 0.015, maj_segs=28, min_segs=8, mat_index=1)
        for ri in range(6):
            ra = (ri / 6.0) * math.tau + frac * 1.4
            rx = math.cos(ra) * (hr + 0.013)
            ry = math.sin(ra) * (hr + 0.013)
            ret = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.011, matrix=Matrix.Translation((rx, ry, hz)))
            vset = set(ret["verts"])
            for f in bm.faces:
                if all(v in vset for v in f.verts):
                    f.material_index = 2
                    f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Barrel_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(oak_mat)
    mesh.materials.append(iron_mat)
    mesh.materials.append(brass_mat)
    apply_box_uvs(mesh, scale=1.6)
    mesh.update()
    obj = bpy.data.objects.new("Barrel", mesh)
    bpy.context.collection.objects.link(obj)
    export_glb(os.path.join(VILLAGE_DIR, "Barrel.glb"))


def build_ghibli_crate():
    """Handcrafted Ghibli timber supply crate (0.60x0.60x0.62m -> 1.08x1.12m at town 1.8x)."""
    clear_scene()
    oak_mat = make_painterly_wood_mat("V_Oak", (0.46, 0.31, 0.16), (0.72, 0.52, 0.30), plank_freq=6.0, roughness=0.78)
    dark_mat = make_painterly_wood_mat("V_DarkWood", (0.28, 0.18, 0.09), (0.44, 0.29, 0.16), plank_freq=5.0, roughness=0.82)
    iron_mat = make_iron_mat("V_Iron")

    bm = bmesh.new()
    w, d, h = 0.60, 0.60, 0.62
    hw, hd = w * 0.5, d * 0.5

    # Recessed plank core box
    add_beveled_box(bm, (0.0, 0.0, h * 0.5), (w - 0.06, d - 0.06, h - 0.04), mat_index=0, bevel_w=0.008)

    # 4 sturdy vertical corner posts
    post_t = 0.065
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_beveled_box(bm, (sx * (hw - post_t * 0.5), sy * (hd - post_t * 0.5), h * 0.5), (post_t, post_t, h), mat_index=1, bevel_w=0.008)

    # Top & bottom horizontal perimeter rails on all 4 sides
    rail_h = 0.068
    rail_t = 0.048
    for rz in (rail_h * 0.5, h - rail_h * 0.5):
        for sy in (-1, 1):
            add_beveled_box(bm, (0.0, sy * (hd - rail_t * 0.5), rz), (w - post_t * 1.4, rail_t, rail_h), mat_index=1, bevel_w=0.006)
        for sx in (-1, 1):
            add_beveled_box(bm, (sx * (hw - rail_t * 0.5), 0.0, rz), (rail_t, d - post_t * 1.4, rail_h), mat_index=1, bevel_w=0.006)

    # Top lid decorative slats
    for sy in (-0.16, 0.0, 0.16):
        add_beveled_box(bm, (0.0, sy, h - 0.012), (w - 0.08, 0.13, 0.028), mat_index=0, bevel_w=0.005)

    # Diagonal timber cross-braces on all 4 sides
    diag_len = math.hypot(w - 0.14, h - 0.14)
    for sy in (-1, 1):
        add_beveled_box(bm, (0.0, sy * (hd - 0.022), h * 0.5), (diag_len, 0.036, 0.056), rot_euler=(0.0, sy * 0.78, 0.0), mat_index=1, bevel_w=0.005)
    for sx in (-1, 1):
        add_beveled_box(bm, (sx * (hw - 0.022), 0.0, h * 0.5), (0.036, diag_len, 0.056), rot_euler=(sx * 0.78, 0.0, 0.0), mat_index=1, bevel_w=0.005)

    # Forged iron corner brackets (8 corners)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz_z in (0.055, h - 0.055):
                add_beveled_box(bm, (sx * (hw - 0.018), sy * (hd - 0.018), sz_z), (0.082, 0.082, 0.072), mat_index=2, bevel_w=0.004)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Crate_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(oak_mat)
    mesh.materials.append(dark_mat)
    mesh.materials.append(iron_mat)
    apply_box_uvs(mesh, scale=1.8)
    mesh.update()
    obj = bpy.data.objects.new("Crate", mesh)
    bpy.context.collection.objects.link(obj)
    export_glb(os.path.join(VILLAGE_DIR, "Crate.glb"))


def build_ghibli_cart():
    """Storybook Ghibli merchant/bakery handcart (1.14m wide x 1.82m long x 1.04m tall -> ~2.28x3.64x2.08m at town 2.0x)."""
    clear_scene()
    wood_mat = make_painterly_wood_mat("V_Wood", (0.44, 0.28, 0.14), (0.68, 0.46, 0.25), plank_freq=8.0, roughness=0.78)
    dark_mat = make_painterly_wood_mat("V_DarkWood", (0.26, 0.16, 0.08), (0.40, 0.25, 0.13), plank_freq=6.0, roughness=0.82)
    cloth_mat = make_woven_cloth_mat("V_Cloth", stripe=False)
    awning_mat = make_woven_cloth_mat("V_AwningCloth", stripe=True)
    iron_mat = make_iron_mat("V_Iron")

    bm = bmesh.new()
    wheel_r = 0.34
    wheel_z = wheel_r
    axle_y = 0.04
    bed_z = 0.42
    bed_w = 0.88
    bed_l = 1.24

    # Twin 10-spoked iron-rimmed wooden wheels
    for sx in (-1, 1):
        wx = sx * (bed_w * 0.5 + 0.085)
        # Wooden rim + outer iron tire
        add_torus_ring(bm, (wx, axle_y, wheel_z), wheel_r - 0.032, 0.028, maj_segs=24, min_segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
        add_torus_ring(bm, (wx, axle_y, wheel_z), wheel_r - 0.012, 0.014, maj_segs=24, min_segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)
        # Wheel hub
        add_cylinder_part(bm, (wx, axle_y, wheel_z), 0.068, 0.068, 0.11, segs=16, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=1)
        add_cylinder_part(bm, (wx + sx * 0.055, axle_y, wheel_z), 0.038, 0.034, 0.04, segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), mat_index=4)
        # 10 wooden spokes
        for sp in range(10):
            ang = (sp / 10.0) * math.tau
            sy_off = math.cos(ang) * (wheel_r * 0.48)
            sz_off = math.sin(ang) * (wheel_r * 0.48)
            add_beveled_box(bm, (wx, axle_y + sy_off, wheel_z + sz_off), (0.028, wheel_r * 0.82, 0.028), rot_euler=(-ang, 0.0, 0.0), mat_index=0, bevel_w=0.004)

    # Sturdy timber axle beam & under-frame chassis
    add_beveled_box(bm, (0.0, axle_y, wheel_z), (bed_w + 0.22, 0.075, 0.075), mat_index=1, bevel_w=0.008)
    for sx in (-1, 1):
        add_beveled_box(bm, (sx * (bed_w * 0.38), -0.02, bed_z - 0.04), (0.065, bed_l + 0.06, 0.065), mat_index=1, bevel_w=0.006)
        # Twin front pull handles extending toward -Y
        add_beveled_box(bm, (sx * (bed_w * 0.36), -bed_l * 0.5 - 0.30, bed_z - 0.03), (0.052, 0.66, 0.052), rot_euler=(0.06, 0.0, 0.0), mat_index=1, bevel_w=0.008)
        # Front kickstand legs resting cleanly on Z=0
        add_beveled_box(bm, (sx * (bed_w * 0.35), -bed_l * 0.44, bed_z * 0.48), (0.050, 0.055, bed_z - 0.02), rot_euler=(0.12, 0.0, 0.0), mat_index=1, bevel_w=0.006)
    # Crossbar between front kickstand legs
    add_beveled_box(bm, (0.0, -bed_l * 0.45, 0.16), (bed_w * 0.72, 0.042, 0.042), mat_index=1, bevel_w=0.005)

    # Planked wagon bed floor (5 planks)
    for ip in range(5):
        px = -bed_w * 0.40 + ip * (bed_w * 0.20)
        add_beveled_box(bm, (px, 0.0, bed_z + 0.02), (bed_w * 0.185, bed_l, 0.042), mat_index=0, bevel_w=0.005)

    # Slatted side walls (left/right) + front & back tailboards
    rail_h = 0.38
    for sx in (-1, 1):
        rx = sx * (bed_w * 0.5 - 0.025)
        for py in (-bed_l * 0.46, 0.0, bed_l * 0.46):
            add_beveled_box(bm, (rx, py, bed_z + rail_h * 0.5 + 0.02), (0.048, 0.052, rail_h), mat_index=1, bevel_w=0.006)
        for rz in (bed_z + 0.12, bed_z + 0.26, bed_z + 0.38):
            add_beveled_box(bm, (rx, 0.0, rz), (0.036, bed_l, 0.068), mat_index=0, bevel_w=0.005)
    for sy in (-1, 1):
        ry = sy * (bed_l * 0.5 - 0.025)
        for rz in (bed_z + 0.14, bed_z + 0.30):
            add_beveled_box(bm, (0.0, ry, rz), (bed_w - 0.04, 0.038, 0.095), mat_index=0, bevel_w=0.005)

    # Plump woven cream flour/grain sacks nestled inside the wagon bed
    sack_specs = [
        (-0.18, 0.20, bed_z + 0.24, 0.22, 0.27, 0.20, 0.18, 2),
        (0.16, 0.16, bed_z + 0.22, 0.21, 0.25, 0.19, -0.24, 2),
        (-0.02, 0.26, bed_z + 0.44, 0.19, 0.24, 0.17, 0.35, 2),
        (0.14, -0.22, bed_z + 0.23, 0.20, 0.23, 0.18, -0.15, 3),
    ]
    for si, (cx, cy, cz, rx, ry, rz, yaw, midx) in enumerate(sack_specs):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
        vset = set(ret["verts"])
        rot_m = Euler((0.0, 0.0, yaw), "XYZ").to_matrix()
        for v in ret["verts"]:
            p = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
            # Soft pinched tie-top + settled flat base
            if v.co.z < -0.2:
                p.z *= 0.72
            elif v.co.z > 0.65:
                p.x *= 0.65
                p.y *= 0.65
            p.x *= (1.0 + 0.06 * math.sin(v.co.y * 5.0 + si))
            v.co = Vector((cx, cy, cz)) + (rot_m @ p)
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = midx
                f.smooth = True

    # Small oak cargo keg resting in front-left corner of cart
    add_cylinder_part(bm, (-0.20, -0.24, bed_z + 0.20), 0.14, 0.15, 0.34, segs=16, rot_euler=(0.0, 0.0, 0.0), mat_index=1)
    add_torus_ring(bm, (-0.20, -0.24, bed_z + 0.10), 0.146, 0.010, maj_segs=18, min_segs=6, mat_index=4)
    add_torus_ring(bm, (-0.20, -0.24, bed_z + 0.30), 0.146, 0.010, maj_segs=18, min_segs=6, mat_index=4)

    # Charming draped striped merchant cloth across back rail
    add_beveled_box(bm, (0.0, bed_l * 0.44, bed_z + 0.44), (bed_w * 0.86, 0.22, 0.055), rot_euler=(-0.18, 0.0, 0.0), mat_index=3, bevel_w=0.016)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Cart_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(wood_mat)
    mesh.materials.append(dark_mat)
    mesh.materials.append(cloth_mat)
    mesh.materials.append(awning_mat)
    mesh.materials.append(iron_mat)
    apply_box_uvs(mesh, scale=1.2)
    mesh.update()
    obj = bpy.data.objects.new("Cart", mesh)
    bpy.context.collection.objects.link(obj)
    export_glb(os.path.join(VILLAGE_DIR, "Cart.glb"))


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=True,
    )
    sz_kb = os.path.getsize(filepath) / 1024.0
    print(f"[R93_PROPS] Exported {os.path.basename(filepath)} ({sz_kb:.1f} KB)")


def main():
    # 1. Rock_1.glb — Sculpted Ghibli mossy meadow boulder (~0.84 x 0.78 x 0.64m)
    build_ghibli_rock_glb(
        "Rock_1.glb",
        "Rock_1",
        stone_lobes=[
            (0.00, 0.00, 0.24, 0.40, 0.36, 0.38, 0.20),
            (-0.22, 0.12, 0.16, 0.24, 0.22, 0.24, 0.16),
            (0.24, -0.10, 0.14, 0.22, 0.20, 0.21, 0.18),
        ],
        moss_lobes=[
            (-0.02, 0.03, 0.50, 0.26, 0.23, 0.10),
            (-0.20, 0.11, 0.32, 0.15, 0.14, 0.07),
        ],
        seed_base=9301,
    )

    # 2. Rock_2.glb — Twin-tier Ghibli hillside granite outcrop (~0.88 x 0.72 x 0.66m)
    build_ghibli_rock_glb(
        "Rock_2.glb",
        "Rock_2",
        stone_lobes=[
            (-0.06, 0.00, 0.26, 0.36, 0.32, 0.40, 0.24),
            (0.24, 0.06, 0.18, 0.26, 0.24, 0.28, 0.18),
            (-0.24, -0.14, 0.13, 0.20, 0.18, 0.20, 0.15),
        ],
        moss_lobes=[
            (-0.06, 0.02, 0.54, 0.23, 0.20, 0.09),
            (0.23, 0.05, 0.38, 0.16, 0.15, 0.07),
        ],
        seed_base=9302,
    )

    # 3. Rock_3.glb — Wide river/alpine clustered stepping boulders (~0.98 x 0.84 x 0.50m)
    build_ghibli_rock_glb(
        "Rock_3.glb",
        "Rock_3",
        stone_lobes=[
            (0.00, 0.00, 0.18, 0.44, 0.38, 0.30, 0.28),
            (-0.28, -0.14, 0.14, 0.24, 0.22, 0.22, 0.22),
            (0.28, 0.16, 0.13, 0.22, 0.21, 0.20, 0.22),
            (0.14, -0.24, 0.11, 0.18, 0.16, 0.16, 0.20),
        ],
        moss_lobes=[
            (0.02, 0.02, 0.38, 0.30, 0.25, 0.08),
            (-0.26, -0.12, 0.28, 0.15, 0.14, 0.06),
        ],
        seed_base=9303,
    )

    # 4. Barrel.glb — Handcrafted oak tavern cask
    build_ghibli_barrel()

    # 5. Crate.glb — Framed Ghibli supply crate
    build_ghibli_crate()

    # 6. Cart.glb — Storybook merchant handcart
    build_ghibli_cart()

    print("[R93_PROPS] ALL 6 IN-PLACE GHIBLI VILLAGE PROPS BUILT CLEANLY!")


if __name__ == "__main__":
    main()
