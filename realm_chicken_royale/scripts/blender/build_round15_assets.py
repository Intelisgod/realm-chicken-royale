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

PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(PROJECT_DIR, ".."))
CHICKEN_GLB = os.path.join(PROJECT_DIR, "assets", "models", "custom", "chicken_royal.glb")
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round15_assets.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.42, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    set_bsdf(bsdf, "Base Color", (*lin, 1.0))
    set_bsdf(bsdf, "Roughness", roughness)
    set_bsdf(bsdf, "Metallic", metallic)
    if coat > 0.0:
        set_bsdf(bsdf, "Coat Weight", coat)
        set_bsdf(bsdf, "Coat Roughness", 0.08)
    if emission_srgb is not None and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        set_bsdf(bsdf, "Emission Color", (*elin, 1.0))
        set_bsdf(bsdf, "Emission Strength", emission_strength)
    return mat


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def build_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    for ri in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[ri], bm_rings[ri + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and len(bm_rings) >= 2:
        try:
            bm.faces.new(list(reversed(bm_rings[0])))
        except ValueError:
            pass
        try:
            bm.faces.new(bm_rings[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_crystal(name, mat, center, rad_xy=0.34, half_h=0.58, sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    top = bm.verts.new(Vector(center) + Vector((0.0, 0.0, half_h)))
    bot = bm.verts.new(Vector(center) + Vector((0.0, 0.0, -half_h)))
    upper = []
    lower = []
    for k in range(sides):
        a = (k / float(sides)) * math.tau
        a2 = ((k + 0.5) / float(sides)) * math.tau
        upper.append(bm.verts.new(Vector(center) + Vector((math.cos(a) * rad_xy, math.sin(a) * rad_xy, half_h * 0.22))))
        lower.append(bm.verts.new(Vector(center) + Vector((math.cos(a2) * rad_xy * 0.86, math.sin(a2) * rad_xy * 0.86, -half_h * 0.25))))
    for k in range(sides):
        kn = (k + 1) % sides
        bm.faces.new((top, upper[k], upper[kn]))
        bm.faces.new((upper[k], lower[k], upper[kn]))
        bm.faces.new((upper[kn], lower[k], lower[kn]))
        bm.faces.new((bot, lower[kn], lower[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_chicken_ninja_band(mats):
    """Cute Royal Shinobi Headband with steel crest plate and twin fluttering tails."""
    objs = []
    base_z = 1.02
    base_y = -0.015
    n_seg = 28

    # 1. Crimson cloth headband hugging top forehead cleanly above chicken eyes
    band_rings = []
    for z_off, rad in [(-0.042, 0.268), (-0.015, 0.273), (0.022, 0.266), (0.050, 0.254)]:
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            ring.append(Vector((math.cos(a) * rad, base_y + math.sin(a) * rad * 0.96, base_z + z_off)))
        band_rings.append(ring)
    band = build_loft_tube("NinjaBand_Cloth", mats["cloth"], band_rings, closed_caps=False)
    sol = band.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.022
    sol.offset = 1.0
    bpy.ops.object.select_all(action="DESELECT")
    band.select_set(True)
    bpy.context.view_layer.objects.active = band
    bpy.ops.object.modifier_apply(modifier=sol.name)
    set_smooth(band)
    objs.append(band)

    # 2. Gold trim bands top & bottom of cloth
    for idx, (z_off, rad) in enumerate([(-0.042, 0.289), (0.050, 0.275)]):
        t_rings = []
        for s in range(n_seg + 1):
            a = (s / float(n_seg)) * math.tau
            cx, cy = math.cos(a) * rad, base_y + math.sin(a) * rad * 0.96
            nx, ny = math.cos(a), math.sin(a)
            ring = []
            for k in range(6):
                ka = (k / 6.0) * math.tau
                ring.append(Vector((cx + nx * math.cos(ka) * 0.009, cy + ny * math.cos(ka) * 0.009, base_z + z_off + math.sin(ka) * 0.009)))
            t_rings.append(ring)
        objs.append(build_loft_tube(f"NinjaBand_GoldTrim_{idx}", mats["gold"], t_rings, closed_caps=False))

    # 3. Curved Brushed-Steel Shinobi Forehead Plate (facing -Y front)
    plate_rings = []
    plate_r = 0.296
    for i in range(9):
        t = (i / 8.0) - 0.5
        ang = -math.pi * 0.5 + t * math.radians(58.0)
        nx, ny = math.cos(ang), math.sin(ang)
        cx, cy = nx * plate_r, base_y + ny * plate_r * 0.96
        h_half = 0.056 * (1.0 - 0.14 * (t * 2.0) ** 2)
        thick = 0.018
        plate_rings.append([
            Vector((cx - nx * 0.005, cy - ny * 0.005, base_z - h_half)),
            Vector((cx + nx * thick, cy + ny * thick, base_z - h_half * 0.88)),
            Vector((cx + nx * thick, cy + ny * thick, base_z + h_half * 0.88)),
            Vector((cx - nx * 0.005, cy - ny * 0.005, base_z + h_half)),
        ])
    objs.append(build_loft_tube("NinjaBand_SteelPlate", mats["metal"], plate_rings, closed_caps=True))

    # 4. Glowing Cyan-Gold Shuriken Emblem on Forehead Plate + 4 Gold Corner Rivets
    emblem = build_faceted_crystal("NinjaBand_CrestGem", mats["gem"], (0.0, base_y - 0.308, base_z + 0.004), rad_xy=0.036, half_h=0.042, sides=4)
    emblem.scale = Vector((1.0, 0.38, 1.0))
    objs.append(emblem)

    for rx in (-0.115, 0.115):
        for rz in (-0.032, 0.032):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.011, location=(rx, base_y - 0.285, base_z + rz))
            rv = bpy.context.active_object
            rv.name = f"NinjaBand_Rivet_{int(rx*100)}_{int(rz*100)}"
            rv.data.materials.append(mats["gold"])
            set_smooth(rv)
            objs.append(rv)

    # 5. Rear Knot + Twin Fluttering Crimson Tails curving playfully behind head (+Y)
    knot_pos = Vector((0.0, base_y + 0.285, base_z + 0.005))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.052, location=knot_pos)
    knot = bpy.context.active_object
    knot.name = "NinjaBand_RearKnot"
    knot.scale = Vector((1.25, 0.85, 0.90))
    knot.data.materials.append(mats["cloth"])
    set_smooth(knot)
    objs.append(knot)

    for side in (-1.0, 1.0):
        tail_rings = []
        steps = 10
        for i in range(steps):
            t = i / float(steps - 1)
            tx = side * (0.04 + 0.22 * t + 0.04 * math.sin(t * math.pi * 1.4))
            ty = knot_pos.y + 0.02 + 0.34 * t
            tz = knot_pos.z + (0.06 if side > 0 else -0.02) * math.sin(t * math.pi) - 0.14 * (t ** 1.6)
            w = 0.038 * (1.0 - 0.45 * t) + 0.014
            th = 0.011 * (1.0 - 0.35 * t)
            tail_rings.append([
                Vector((tx - w * 0.4, ty, tz - w)),
                Vector((tx + w * 0.4, ty + th, tz - w * 0.5)),
                Vector((tx + w * 0.4, ty + th, tz + w)),
                Vector((tx - w * 0.4, ty, tz + w * 0.5)),
            ])
        objs.append(build_loft_tube(f"NinjaBand_Tail_{'L' if side < 0 else 'R'}", mats["cloth"], tail_rings, closed_caps=True))

    return objs


def build_arcane_shrine(mats):
    """Interactive Fantasy Arcane Blessing Shrine (2.7m tall) with marble base, 4 gold arches, and floating crystal."""
    objs = []
    n_oct = 8

    # 1. Stepped Octagonal Carved Marble Pedestal Base
    base_rings = []
    for z, rad in [
        (0.0, 1.48), (0.16, 1.44), (0.20, 1.24),
        (0.42, 1.18), (0.48, 0.96), (0.94, 0.78),
        (1.06, 0.96), (1.18, 0.92), (1.14, 0.68), (0.98, 0.58)
    ]:
        ring = []
        for s in range(n_oct):
            a = (s / float(n_oct)) * math.tau + math.pi / 8.0
            ring.append(Vector((math.cos(a) * rad, math.sin(a) * rad, z)))
        base_rings.append(ring)
    objs.append(build_loft_tube("Shrine_MarblePedestal", mats["marble"], base_rings, closed_caps=True))

    # 2. Luminous Turquoise Mana Pool Disk nested inside the upper basin
    pool_rings = []
    for z, rad in [(1.02, 0.66), (1.08, 0.67), (1.09, 0.06)]:
        ring = []
        for s in range(16):
            a = (s / 16.0) * math.tau
            ring.append(Vector((math.cos(a) * rad, math.sin(a) * rad, z)))
        pool_rings.append(ring)
    objs.append(build_loft_tube("Shrine_ManaPool", mats["gem"], pool_rings, closed_caps=True))

    # 3. Golden Ornamental Floor & Basin Trim Rings
    for idx, (z, rad, tube_r) in enumerate([(0.19, 1.35, 0.042), (0.46, 1.09, 0.036), (1.15, 0.94, 0.034)]):
        t_rings = []
        segs = 24
        for s in range(segs + 1):
            a = (s / float(segs)) * math.tau
            nx, ny = math.cos(a), math.sin(a)
            cx, cy = nx * rad, ny * rad
            ring = []
            for k in range(8):
                ka = (k / 8.0) * math.tau
                ring.append(Vector((cx + nx * math.cos(ka) * tube_r, cy + ny * math.cos(ka) * tube_r, z + math.sin(ka) * tube_r)))
            t_rings.append(ring)
        objs.append(build_loft_tube(f"Shrine_GoldRing_{idx}", mats["gold"], t_rings, closed_caps=False))

    # 4. 4 Sculpted Curved Arch Pillars framing the floating crystal
    for i in range(4):
        a = (i / 4.0) * math.tau + math.pi * 0.25
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny, nx
        arch_rings = []
        for t, r_rad, z_h, w in [
            (0.0, 1.06, 0.42, 0.14),
            (0.28, 1.02, 1.10, 0.12),
            (0.62, 0.88, 1.92, 0.10),
            (0.88, 0.56, 2.48, 0.08),
            (1.0, 0.34, 2.62, 0.05),
        ]:
            cx, cy = nx * r_rad, ny * r_rad
            d = w * 0.75
            arch_rings.append([
                Vector((cx - tx * w - nx * d, cy - ty * w - ny * d, z_h)),
                Vector((cx + tx * w - nx * d, cy + ty * w - ny * d, z_h)),
                Vector((cx + tx * w + nx * d, cy + ty * w + ny * d, z_h)),
                Vector((cx - tx * w + nx * d, cy - ty * w + ny * d, z_h)),
            ])
        objs.append(build_loft_tube(f"Shrine_ArchPillar_{i}", mats["slate"], arch_rings, closed_caps=True))

        # Gold finial cap on each pillar
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.075, location=(nx * 0.34, ny * 0.34, 2.66))
        cap = bpy.context.active_object
        cap.name = f"Shrine_PillarCap_{i}"
        cap.data.materials.append(mats["gold"])
        set_smooth(cap)
        objs.append(cap)

    # 5. Levitating Faceted Turquoise Blessing Crystal + Tilted Golden Orbit Halo
    objs.append(build_faceted_crystal("Shrine_BlessingCrystal", mats["gem"], (0.0, 0.0, 1.90), rad_xy=0.28, half_h=0.52, sides=6))

    halo_rings = []
    segs = 28
    tilt = Euler((math.radians(22.0), math.radians(-14.0), 0.0), "XYZ").to_matrix()
    for s in range(segs + 1):
        a = (s / float(segs)) * math.tau
        local_c = Vector((math.cos(a) * 0.54, math.sin(a) * 0.54, 0.0))
        local_n = Vector((math.cos(a), math.sin(a), 0.0))
        ring = []
        for k in range(8):
            ka = (k / 8.0) * math.tau
            p = local_c + local_n * (math.cos(ka) * 0.026) + Vector((0.0, 0.0, math.sin(ka) * 0.026))
            ring.append(tilt @ p + Vector((0.0, 0.0, 1.90)))
        halo_rings.append(ring)
    objs.append(build_loft_tube("Shrine_OrbitGoldHalo", mats["gold"], halo_rings, closed_caps=False))

    return objs


def export_glb(objs, out_path, ao_name, ao_size=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.45,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[R15_ASSETS] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(ninja_objs, shrine_objs, out_png):
    for o in ninja_objs:
        o.location.x -= 1.25
    for o in shrine_objs:
        o.scale = Vector((0.68, 0.68, 0.68))
        o.location.x += 1.05

    ggrp = bpy.data.node_groups.get("glTF Material Output")
    if ggrp is not None:
        bpy.data.node_groups.remove(ggrp)

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=CHICKEN_GLB)
    for o in set(bpy.data.objects) - before:
        if o.parent is None:
            o.location.x -= 1.25

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("R15PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.10, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    for name, loc, rot, energy, col in [
        ("KeyLight", (3.2, -5.2, 4.8), (math.radians(56), 0, math.radians(32)), 760.0, (1.0, 0.96, 0.88)),
        ("FillLight", (-4.2, -3.5, 3.0), (math.radians(66), 0, math.radians(-48)), 320.0, (0.72, 0.88, 1.0)),
        ("RimLight", (0.0, 4.5, 4.2), (math.radians(-58), 0, 0), 500.0, (0.45, 0.92, 0.98)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 2.6
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -5.2, 2.05))
    direction = Vector((0.0, 0.0, 0.95)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[R15_ASSETS] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mats_ninja = {
        "cloth": make_mat("ChickHat_NinjaCloth", (0.78, 0.12, 0.18), roughness=0.58, metallic=0.05),
        "metal": make_mat("ChickHat_NinjaSteel", (0.72, 0.78, 0.86), roughness=0.24, metallic=0.88, coat=0.22),
        "gold": make_mat("ChickHat_NinjaGold", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92),
        "gem": make_mat("ChickHat_NinjaGem", (0.24, 0.96, 1.0), roughness=0.12, metallic=0.10, emission_srgb=(0.24, 0.96, 1.0), emission_strength=3.8),
    }
    ninja_objs = build_chicken_ninja_band(mats_ninja)
    export_glb(ninja_objs, os.path.join(OUT_DIR, "chicken_hat_ninja.glb"), "ChickenHatNinja_AO", 512)

    mats_shrine = {
        "marble": make_mat("Shrine_Marble", (0.76, 0.80, 0.85), roughness=0.46, metallic=0.06, coat=0.15),
        "slate": make_mat("Shrine_DarkSlate", (0.24, 0.28, 0.36), roughness=0.58, metallic=0.14),
        "gold": make_mat("Shrine_GoldTrim", (0.96, 0.76, 0.22), roughness=0.24, metallic=0.92),
        "gem": make_mat("Shrine_TurquoiseCore", (0.16, 0.94, 0.86), roughness=0.10, metallic=0.12, emission_srgb=(0.16, 0.94, 0.86), emission_strength=4.2),
    }
    shrine_objs = build_arcane_shrine(mats_shrine)
    export_glb(shrine_objs, os.path.join(OUT_DIR, "arcane_shrine.glb"), "ArcaneShrine_AO", 512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[R15_ASSETS] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        render_optix_preview(ninja_objs, shrine_objs, os.path.join(PREVIEW_DIR, "round15_assets_preview.png"))


if __name__ == "__main__":
    main()
