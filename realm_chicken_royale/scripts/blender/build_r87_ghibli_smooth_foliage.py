"""
Round 87 (Phase 1) — Studio Ghibli Smooth Multi-Lobe Foliage Overhaul (Blender 5.3.1 OptiX)
Replaces coarse flat-shaded faceted Bush_1.glb & BushBerries_1.glb and adds 3 biome-native
Studio Ghibli shrubs (Snow Holly, Desert Sage/Agave, Autumn Maple) with:
  - Smooth subdivided organic foliage pillows (zero jagged low-poly face-split triangles!)
  - Painterly vertical sun-to-shadow dapple albedo textures (packed PNGs -> NULL_MAT=0)
  - Natural small satin-matte berry clusters & micro-blossoms (no giant glossy plastic spheres!)
  - Deep grounding root/stem tuck (-0.22m) so bushes NEVER float on slopes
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
NATURE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "nature")
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_smooth_all(obj):
    if obj.type != "MESH" or obj.data is None:
        return
    mesh = obj.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.update()


def make_foliage_gradient_mat(name, low_srgb, mid_srgb, top_srgb, dapple_amp=0.055, roughness=0.80, spec=0.14):
    """Smooth painterly Studio Ghibli vertical canopy gradient with subtle hand-painted leaf dapple."""
    def pixel_fn(u, v):
        # Smooth organic brush dapple (multi-frequency harmonic waves, zero blocky seams)
        n1 = math.sin(u * math.tau * 5.0 + math.cos(v * math.tau * 3.0) * 1.4)
        n2 = math.cos(v * math.tau * 7.0 - math.sin(u * math.tau * 4.0) * 1.1)
        n3 = math.sin((u + v) * math.tau * 11.0) * 0.5
        dapple = (n1 * 0.45 + n2 * 0.35 + n3 * 0.20) * dapple_amp
        t = max(0.0, min(1.0, v + dapple))
        if t < 0.5:
            k = t * 2.0
            c = [low_srgb[i] * (1.0 - k) + mid_srgb[i] * k for i in range(3)]
        else:
            k = (t - 0.5) * 2.0
            c = [mid_srgb[i] * (1.0 - k) + top_srgb[i] * k for i in range(3)]
        # Subtle warm sunlight lift on upper brush strokes
        warm = max(0.0, n1 * 0.5 + 0.5) * 0.03 * t
        return (
            max(0.0, min(1.0, c[0] + warm)),
            max(0.0, min(1.0, c[1] + warm * 0.9)),
            max(0.0, min(1.0, c[2] - warm * 0.3)),
        )

    return gpu_utils.make_packed_image_mat(
        name=name,
        width=256,
        height=256,
        pixel_fn=pixel_fn,
        roughness=roughness,
        metallic=0.0,
        spec=spec,
    )


def create_organic_pillow_mesh(name, lobes, mat, seed=101, wave_amp=0.055, root_tuck=-0.22):
    """
    Build a smooth-shaded multi-lobe Studio Ghibli bush canopy from overlapping
    high-smoothness sculpted UV-spheres with gentle organic wind/leaf undulation
    and clean spherical height UVs (v=0 bottom -> v=1 sunlit crown).
    """
    bm = bmesh.new()
    rng = random.Random(seed)
    z_min_global = 99.0
    z_max_global = -99.0

    for idx, (cx, cy, cz, rx, ry, rz) in enumerate(lobes):
        ph1 = rng.uniform(0.0, math.tau)
        ph2 = rng.uniform(0.0, math.tau)
        ph3 = rng.uniform(0.0, math.tau)
        tilt_m = Euler((rng.uniform(-0.38, 0.38), rng.uniform(-0.38, 0.38), rng.uniform(0.0, math.tau)), "XYZ").to_matrix()
        ret = bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=14, radius=1.0)
        verts = ret["verts"]
        for v in verts:
            rco = tilt_m @ v.co
            nx, ny, nz = rco.x, rco.y, rco.z
            ang = math.atan2(ny, nx)
            # Soft painterly foliage scallops (rounded clouds of leaves, never sharp spikes)
            bump = (
                math.sin(ang * 4.0 + ph1) * math.cos(nz * 2.8 + ph2) * wave_amp
                + math.sin(ang * 7.0 + ph3) * (1.0 - abs(nz)) * (wave_amp * 0.45)
            )
            # Slight plump lower taper so cushion settles organically into the ground
            bottom_squash = 0.84 if nz < 0.0 else 1.0
            sx = nx * rx * (1.0 + bump)
            sy = ny * ry * (1.0 + bump)
            sz = nz * rz * bottom_squash * (1.0 + bump * 0.7)
            wx = cx + sx
            wy = cy + sy
            wz = cz + sz
            # Keep bottom skirt cleanly tucked down to root_tuck on slopes
            if wz < root_tuck:
                wz = root_tuck + (wz - root_tuck) * 0.25
            v.co = Vector((wx, wy, wz))
            z_min_global = min(z_min_global, wz)
            z_max_global = max(z_max_global, wz)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    # Assign clean cylindrical/height UVs so vertical gradient flows seamlessly across all pillows
    uv_layer = mesh.uv_layers.new(name="UVMap")
    z_span = max(0.25, z_max_global - z_min_global)
    for poly in mesh.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vco = mesh.vertices[mesh.loops[li].vertex_index].co
            u = (math.atan2(vco.y, vco.x) / math.tau) % 1.0
            v = max(0.0, min(1.0, (vco.z - z_min_global) / z_span))
            uv_layer.data[li].uv = (u, v)

    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def create_ground_stem_skirt(name, radius=0.46, height=0.34, z_bottom=-0.24, mat=None):
    """Subtle dark earthy wood-base skirt anchoring bush cleanly into sloped terrain."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=14,
        radius1=radius * 0.85,
        radius2=radius * 1.02,
        depth=height,
        matrix=Matrix.Translation((0.0, 0.0, z_bottom + height * 0.5)),
    )
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def lobe_surface_point(lobe, dx, dy, dz, push=1.02):
    """Return exact outer surface position & outward normal on a foliage lobe so berries/blossoms NEVER bury inside."""
    cx, cy, cz, rx, ry, rz = lobe
    d = Vector((dx, dy, dz)).normalized()
    px = cx + d.x * rx * push
    py = cy + d.y * ry * push
    pz = cz + d.z * rz * push
    return (px, py, pz, d.x, d.y, d.z)


def create_berry_clusters(name, centers_and_normals, berry_mat, radius_range=(0.042, 0.054), seed=202):
    """Build adorable natural trios of small satin-matte Ghibli wild berries tucked into foliage."""
    bm = bmesh.new()
    rng = random.Random(seed)
    for cx, cy, cz, nx, ny, nz in centers_and_normals:
        nvec = Vector((nx, ny, nz)).normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(nvec.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        t1 = nvec.cross(up).normalized()
        t2 = nvec.cross(t1).normalized()
        count = rng.choice([2, 3, 3])
        for bi in range(count):
            ang = (bi / float(count)) * math.tau + rng.uniform(-0.35, 0.35)
            spread = rng.uniform(0.032, 0.056) if count > 1 else 0.0
            r = rng.uniform(radius_range[0], radius_range[1])
            pos = Vector((cx, cy, cz)) + t1 * (math.cos(ang) * spread) + t2 * (math.sin(ang) * spread) + nvec * (r * 0.35)
            bmesh.ops.create_uvsphere(
                bm,
                u_segments=10,
                v_segments=7,
                radius=r,
                matrix=Matrix.Translation(pos),
            )
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(berry_mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def create_micro_blossoms(name, positions_and_normals, petal_mat, center_mat, size=0.052, seed=303):
    """Tiny 5-petal Studio Ghibli meadow blossoms perched organically on upper foliage."""
    bm = bmesh.new()
    rng = random.Random(seed)
    for cx, cy, cz, nx, ny, nz in positions_and_normals:
        nvec = Vector((nx, ny, nz)).normalized()
        up = Vector((0.0, 0.0, 1.0)) if abs(nvec.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        t1 = nvec.cross(up).normalized()
        t2 = nvec.cross(t1).normalized()
        base = Vector((cx, cy, cz)) + nvec * 0.025
        rot0 = rng.uniform(0.0, math.tau)
        for pi in range(5):
            a = rot0 + (pi / 5.0) * math.tau
            pdir = t1 * math.cos(a) + t2 * math.sin(a)
            ppos = base + pdir * (size * 0.65)
            rot_m = Matrix.Identity(4)
            rot_m[0][:3] = pdir * (size * 0.58)
            rot_m[1][:3] = nvec.cross(pdir).normalized() * (size * 0.42)
            rot_m[2][:3] = nvec * (size * 0.22)
            rot_m = rot_m.transposed()
            rot_m.translation = ppos
            ret = bmesh.ops.create_uvsphere(bm, u_segments=7, v_segments=5, radius=1.0, matrix=rot_m)
            for v in ret["verts"]:
                for f in v.link_faces:
                    f.material_index = 0
        # Warm golden stamen center
        ret_c = bmesh.ops.create_uvsphere(
            bm, u_segments=7, v_segments=5, radius=size * 0.34, matrix=Matrix.Translation(base + nvec * (size * 0.12))
        )
        for v in ret_c["verts"]:
            for f in v.link_faces:
                f.material_index = 1

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(petal_mat)
    mesh.materials.append(center_mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def create_agave_blades(name, blade_mat, count=11, seed=404):
    """Curved smooth sculpted desert agave / yucca leaf blades emerging gracefully from sage scrub."""
    bm = bmesh.new()
    rng = random.Random(seed)
    for i in range(count):
        ang = (i / float(count)) * math.tau + rng.uniform(-0.14, 0.14)
        length = rng.uniform(0.72, 1.04)
        pitch = rng.uniform(0.48, 0.86) if i % 2 == 0 else rng.uniform(0.92, 1.24)
        width = rng.uniform(0.115, 0.155)
        segs = 6
        ring_verts = []
        for s in range(segs + 1):
            t = s / float(segs)
            w = width * math.sin(max(0.08, (1.0 - t * 0.92)) * math.pi * 0.5) * (1.0 - t * 0.76)
            thick = 0.032 * (1.0 - t * 0.72)
            r_out = t * length * math.cos(pitch - t * 0.30)
            z_out = 0.28 + t * length * math.sin(pitch - t * 0.30) - (t * t) * 0.10
            dir_xy = Vector((math.cos(ang), math.sin(ang), 0.0))
            perp_xy = Vector((-math.sin(ang), math.cos(ang), 0.0))
            center = dir_xy * (0.12 + r_out) + Vector((0.0, 0.0, z_out))
            if s == segs:
                tip = bm.verts.new(center)
                ring_verts.append([tip])
            else:
                v0 = bm.verts.new(center - perp_xy * w)
                v1 = bm.verts.new(center + Vector((0.0, 0.0, thick)))
                v2 = bm.verts.new(center + perp_xy * w)
                v3 = bm.verts.new(center - Vector((0.0, 0.0, thick)))
                ring_verts.append([v0, v1, v2, v3])
        for s in range(segs - 1):
            r0, r1 = ring_verts[s], ring_verts[s + 1]
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
        last_ring = ring_verts[segs - 1]
        tip_v = ring_verts[segs][0]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((last_ring[k], last_ring[kn], tip_v))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.materials.append(blade_mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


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
    print(f"[R87_FOLIAGE] Exported {os.path.basename(filepath)} ({sz_kb:.1f} KB)")


def build_meadow_bush_1():
    clear_scene()
    foliage_mat = make_foliage_gradient_mat(
        "Ghibli_MeadowBush",
        low_srgb=(0.15, 0.34, 0.16),
        mid_srgb=(0.28, 0.56, 0.24),
        top_srgb=(0.48, 0.74, 0.32),
        dapple_amp=0.06,
        roughness=0.82,
    )
    wood_mat = gpu_utils.make_ghibli_mat("Ghibli_BushBark", (0.28, 0.20, 0.13), roughness=0.88, spec=0.12)
    petal_mat = gpu_utils.make_ghibli_mat("Ghibli_MeadowBlossom", (0.99, 0.96, 0.84), roughness=0.66, spec=0.16)
    center_mat = gpu_utils.make_ghibli_mat("Ghibli_BlossomGold", (0.98, 0.78, 0.22), roughness=0.58, spec=0.18)

    # Human-scale smooth multi-pillow meadow shrub (~1.05m tall, ~1.48m wide)
    lobes = [
        (0.00, 0.00, 0.44, 0.56, 0.54, 0.46),
        (-0.42, 0.22, 0.30, 0.44, 0.42, 0.36),
        (0.44, 0.18, 0.29, 0.43, 0.40, 0.35),
        (-0.18, -0.38, 0.28, 0.44, 0.40, 0.34),
        (0.30, -0.34, 0.26, 0.39, 0.38, 0.32),
        (0.06, 0.34, 0.56, 0.38, 0.36, 0.32),
        (-0.22, -0.06, 0.62, 0.36, 0.34, 0.30),
    ]
    create_organic_pillow_mesh("GhibliMeadowBushCanopy", lobes, foliage_mat, seed=8701, wave_amp=0.058, root_tuck=-0.22)
    create_ground_stem_skirt("GhibliMeadowBushBase", radius=0.52, height=0.36, z_bottom=-0.24, mat=wood_mat)

    blossoms = [
        lobe_surface_point(lobes[1], -0.4, 0.6, 0.7),
        lobe_surface_point(lobes[2], 0.5, 0.5, 0.7),
        lobe_surface_point(lobes[3], -0.3, -0.7, 0.65),
        lobe_surface_point(lobes[4], 0.4, -0.65, 0.65),
        lobe_surface_point(lobes[5], 0.2, 0.5, 0.85),
        lobe_surface_point(lobes[6], -0.35, -0.2, 0.90),
        lobe_surface_point(lobes[0], 0.55, -0.1, 0.80),
    ]
    create_micro_blossoms("GhibliMeadowBlossoms", blossoms, petal_mat, center_mat, size=0.062, seed=8711)
    export_glb(os.path.join(NATURE_DIR, "Bush_1.glb"))


def build_meadow_berry_bush():
    clear_scene()
    foliage_mat = make_foliage_gradient_mat(
        "Ghibli_BerryBushLeaf",
        low_srgb=(0.13, 0.31, 0.16),
        mid_srgb=(0.24, 0.52, 0.24),
        top_srgb=(0.43, 0.69, 0.31),
        dapple_amp=0.062,
        roughness=0.82,
    )
    wood_mat = gpu_utils.make_ghibli_mat("Ghibli_BerryBark", (0.27, 0.19, 0.12), roughness=0.88, spec=0.12)
    # Soft satin-matte wild berry coral-crimson (NEVER glossy plastic red balls!)
    berry_mat = gpu_utils.make_ghibli_mat("Ghibli_WildBerryCrimson", (0.82, 0.20, 0.24), roughness=0.46, spec=0.22)
    petal_mat = gpu_utils.make_ghibli_mat("Ghibli_BerryFlower", (0.99, 0.95, 0.90), roughness=0.66, spec=0.15)
    center_mat = gpu_utils.make_ghibli_mat("Ghibli_BerryGold", (0.96, 0.76, 0.24), roughness=0.58, spec=0.18)

    lobes = [
        (0.00, 0.00, 0.46, 0.55, 0.53, 0.45),
        (-0.44, 0.16, 0.30, 0.43, 0.41, 0.35),
        (0.42, 0.24, 0.31, 0.42, 0.41, 0.35),
        (-0.22, -0.40, 0.29, 0.42, 0.39, 0.34),
        (0.34, -0.32, 0.27, 0.40, 0.38, 0.32),
        (0.12, 0.10, 0.68, 0.38, 0.36, 0.31),
        (-0.24, 0.20, 0.58, 0.35, 0.34, 0.29),
    ]
    create_organic_pillow_mesh("GhibliBerryBushCanopy", lobes, foliage_mat, seed=8702, wave_amp=0.056, root_tuck=-0.22)
    create_ground_stem_skirt("GhibliBerryBushBase", radius=0.52, height=0.36, z_bottom=-0.24, mat=wood_mat)

    # Small tucked-in natural berry clusters placed accurately ON outer lobe surfaces (all angles visible!)
    berry_sites = [
        lobe_surface_point(lobes[1], -0.55, 0.50, 0.62),
        lobe_surface_point(lobes[1], -0.75, -0.35, 0.52),
        lobe_surface_point(lobes[2], 0.55, 0.55, 0.58),
        lobe_surface_point(lobes[2], 0.78, -0.15, 0.55),
        lobe_surface_point(lobes[3], -0.30, -0.75, 0.55),
        lobe_surface_point(lobes[4], 0.45, -0.70, 0.52),
        lobe_surface_point(lobes[5], 0.35, 0.45, 0.82),
        lobe_surface_point(lobes[5], 0.25, -0.55, 0.78),
        lobe_surface_point(lobes[6], -0.40, 0.55, 0.74),
        lobe_surface_point(lobes[0], -0.10, -0.82, 0.55),
    ]
    create_berry_clusters("GhibliWildBerryClusters", berry_sites, berry_mat, radius_range=(0.042, 0.054), seed=8722)

    blossoms = [
        lobe_surface_point(lobes[5], -0.20, 0.25, 0.94),
        lobe_surface_point(lobes[2], 0.72, 0.35, 0.58),
        lobe_surface_point(lobes[3], -0.60, -0.45, 0.62),
        lobe_surface_point(lobes[6], -0.45, -0.35, 0.80),
        lobe_surface_point(lobes[4], 0.65, -0.45, 0.60),
    ]
    create_micro_blossoms("GhibliBerryBlossoms", blossoms, petal_mat, center_mat, size=0.054, seed=8723)
    export_glb(os.path.join(NATURE_DIR, "BushBerries_1.glb"))


def build_snow_holly_bush():
    clear_scene()
    # Deep cozy Alpine evergreen pine-holly foliage + pillowy fresh white snowdrift cap!
    pine_mat = make_foliage_gradient_mat(
        "Ghibli_AlpineHollyLeaf",
        low_srgb=(0.10, 0.24, 0.20),
        mid_srgb=(0.16, 0.37, 0.28),
        top_srgb=(0.24, 0.48, 0.36),
        dapple_amp=0.05,
        roughness=0.80,
    )
    snow_mat = make_foliage_gradient_mat(
        "Ghibli_SnowCapPillow",
        low_srgb=(0.76, 0.87, 0.96),
        mid_srgb=(0.91, 0.96, 1.00),
        top_srgb=(0.98, 0.99, 1.00),
        dapple_amp=0.03,
        roughness=0.72,
        spec=0.18,
    )
    wood_mat = gpu_utils.make_ghibli_mat("Ghibli_AlpineBark", (0.24, 0.18, 0.14), roughness=0.88, spec=0.12)
    holly_mat = gpu_utils.make_ghibli_mat("Ghibli_WinterHollyBerry", (0.86, 0.18, 0.22), roughness=0.44, spec=0.24)

    evergreen_lobes = [
        (0.00, 0.00, 0.40, 0.56, 0.54, 0.42),
        (-0.42, 0.20, 0.28, 0.43, 0.41, 0.33),
        (0.44, 0.16, 0.28, 0.43, 0.40, 0.33),
        (-0.18, -0.38, 0.27, 0.42, 0.40, 0.32),
        (0.32, -0.32, 0.26, 0.39, 0.38, 0.30),
        (0.04, 0.10, 0.62, 0.38, 0.36, 0.29),
    ]
    create_organic_pillow_mesh("GhibliSnowHollyLeaves", evergreen_lobes, pine_mat, seed=8703, wave_amp=0.052, root_tuck=-0.24)

    # Pillowy snowdrifts nestled cleanly atop each foliage mound!
    snow_caps = [
        (0.04, 0.10, 0.77, 0.37, 0.35, 0.19),
        (-0.40, 0.20, 0.49, 0.36, 0.34, 0.17),
        (0.42, 0.16, 0.48, 0.35, 0.33, 0.17),
        (-0.18, -0.36, 0.47, 0.34, 0.32, 0.16),
        (0.30, -0.30, 0.45, 0.31, 0.30, 0.15),
    ]
    create_organic_pillow_mesh("GhibliSnowHollyCap", snow_caps, snow_mat, seed=8704, wave_amp=0.042, root_tuck=0.22)
    create_ground_stem_skirt("GhibliSnowHollyBase", radius=0.52, height=0.38, z_bottom=-0.26, mat=wood_mat)

    holly_sites = [
        lobe_surface_point(evergreen_lobes[1], -0.68, 0.52, 0.28),
        lobe_surface_point(evergreen_lobes[2], 0.72, 0.46, 0.26),
        lobe_surface_point(evergreen_lobes[3], -0.32, -0.86, 0.24),
        lobe_surface_point(evergreen_lobes[4], 0.52, -0.78, 0.25),
        lobe_surface_point(evergreen_lobes[5], 0.12, -0.88, 0.22),
        lobe_surface_point(evergreen_lobes[5], -0.62, 0.65, 0.25),
        lobe_surface_point(evergreen_lobes[5], 0.74, -0.35, 0.28),
        lobe_surface_point(evergreen_lobes[0], -0.58, -0.70, 0.24),
    ]
    create_berry_clusters("GhibliWinterHollyBerries", holly_sites, holly_mat, radius_range=(0.040, 0.050), seed=8733)
    export_glb(os.path.join(CUSTOM_DIR, "ghibli_snow_holly_bush.glb"))


def build_desert_sage_bush():
    clear_scene()
    sage_mat = make_foliage_gradient_mat(
        "Ghibli_DesertSageScrub",
        low_srgb=(0.28, 0.35, 0.19),
        mid_srgb=(0.42, 0.50, 0.28),
        top_srgb=(0.58, 0.65, 0.38),
        dapple_amp=0.055,
        roughness=0.84,
    )
    agave_mat = make_foliage_gradient_mat(
        "Ghibli_OasisAgave",
        low_srgb=(0.20, 0.42, 0.34),
        mid_srgb=(0.31, 0.58, 0.44),
        top_srgb=(0.48, 0.72, 0.54),
        dapple_amp=0.04,
        roughness=0.72,
    )
    sand_root_mat = gpu_utils.make_ghibli_mat("Ghibli_DesertRoot", (0.52, 0.40, 0.26), roughness=0.90, spec=0.10)
    bloom_mat = gpu_utils.make_ghibli_mat("Ghibli_DesertTerracotta", (0.94, 0.46, 0.24), roughness=0.58, spec=0.18)
    gold_mat = gpu_utils.make_ghibli_mat("Ghibli_DesertPollen", (0.98, 0.82, 0.28), roughness=0.55, spec=0.18)

    lobes = [
        (0.00, 0.00, 0.26, 0.58, 0.56, 0.30),
        (-0.40, 0.22, 0.22, 0.42, 0.40, 0.25),
        (0.42, -0.18, 0.21, 0.40, 0.38, 0.24),
        (-0.16, -0.38, 0.20, 0.38, 0.36, 0.23),
    ]
    create_organic_pillow_mesh("GhibliDesertSageScrub", lobes, sage_mat, seed=8705, wave_amp=0.062, root_tuck=-0.22)
    create_agave_blades("GhibliOasisAgaveRosette", agave_mat, count=11, seed=8744)
    create_ground_stem_skirt("GhibliDesertSageBase", radius=0.48, height=0.34, z_bottom=-0.24, mat=sand_root_mat)

    blossoms = [
        lobe_surface_point(lobes[1], -0.45, 0.45, 0.75),
        lobe_surface_point(lobes[2], 0.55, -0.35, 0.75),
        lobe_surface_point(lobes[3], -0.25, -0.60, 0.75),
        lobe_surface_point(lobes[0], 0.40, 0.55, 0.75),
        lobe_surface_point(lobes[0], -0.55, -0.35, 0.75),
    ]
    create_micro_blossoms("GhibliDesertBlossoms", blossoms, bloom_mat, gold_mat, size=0.062, seed=8745)
    export_glb(os.path.join(CUSTOM_DIR, "ghibli_desert_sage_bush.glb"))


def build_autumn_shrub():
    clear_scene()
    autumn_mat = make_foliage_gradient_mat(
        "Ghibli_AutumnShrubLeaf",
        low_srgb=(0.56, 0.20, 0.11),
        mid_srgb=(0.82, 0.44, 0.16),
        top_srgb=(0.96, 0.72, 0.26),
        dapple_amp=0.068,
        roughness=0.80,
    )
    wood_mat = gpu_utils.make_ghibli_mat("Ghibli_AutumnBark", (0.30, 0.20, 0.12), roughness=0.88, spec=0.12)
    amber_berry = gpu_utils.make_ghibli_mat("Ghibli_AutumnAmberBerry", (0.94, 0.32, 0.16), roughness=0.46, spec=0.22)

    lobes = [
        (0.00, 0.00, 0.44, 0.56, 0.54, 0.44),
        (-0.42, 0.18, 0.30, 0.44, 0.42, 0.34),
        (0.44, 0.16, 0.29, 0.42, 0.40, 0.34),
        (-0.20, -0.38, 0.28, 0.42, 0.40, 0.33),
        (0.32, -0.32, 0.27, 0.40, 0.38, 0.32),
        (0.08, 0.14, 0.66, 0.39, 0.37, 0.31),
    ]
    create_organic_pillow_mesh("GhibliAutumnShrubCanopy", lobes, autumn_mat, seed=8706, wave_amp=0.058, root_tuck=-0.22)
    create_ground_stem_skirt("GhibliAutumnShrubBase", radius=0.52, height=0.36, z_bottom=-0.24, mat=wood_mat)

    berry_sites = [
        lobe_surface_point(lobes[1], -0.60, 0.45, 0.60),
        lobe_surface_point(lobes[2], 0.62, 0.48, 0.56),
        lobe_surface_point(lobes[3], -0.35, -0.75, 0.54),
        lobe_surface_point(lobes[4], 0.48, -0.70, 0.55),
        lobe_surface_point(lobes[5], 0.32, -0.55, 0.76),
        lobe_surface_point(lobes[5], -0.40, 0.52, 0.74),
        lobe_surface_point(lobes[0], 0.72, -0.25, 0.58),
    ]
    create_berry_clusters("GhibliAutumnBerries", berry_sites, amber_berry, radius_range=(0.042, 0.052), seed=8755)
    export_glb(os.path.join(CUSTOM_DIR, "ghibli_autumn_shrub.glb"))


def main():
    build_meadow_bush_1()
    build_meadow_berry_bush()
    build_snow_holly_bush()
    build_desert_sage_bush()
    build_autumn_shrub()
    print("[R87_FOLIAGE] ALL 5 SMOOTH GHIBLI BUSHES BUILT CLEANLY!")


if __name__ == "__main__":
    main()
