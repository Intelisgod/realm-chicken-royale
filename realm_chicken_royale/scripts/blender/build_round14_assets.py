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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round14_assets.blend")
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


def add_star_gem(name, mat, loc, r_out=0.065, r_in=0.025, depth=0.022, rot=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    front = bm.verts.new((0.0, -depth, 0.0))
    back = bm.verts.new((0.0, depth * 0.6, 0.0))
    ring = []
    for k in range(8):
        a = (k / 8.0) * math.tau
        r = r_out if (k % 2 == 0) else r_in
        ring.append(bm.verts.new((math.sin(a) * r, 0.0, math.cos(a) * r)))
    for k in range(8):
        kn = (k + 1) % 8
        bm.faces.new((ring[k], ring[kn], front))
        bm.faces.new((ring[kn], ring[k], back))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, "XYZ")
    return obj


def build_chicken_wizard_hat(mats):
    """Cute whimsical crooked Wizard Hat sculpted in Chicken world space (Z ~ 1.05..1.66)."""
    objs = []
    base_z = 1.07
    base_y = -0.02

    # 1. Curved Wide Floppy Brim (with playful wave!)
    brim_rings = []
    n_seg = 28
    for ir, (rad, z_off, th) in enumerate([
        (0.18, 0.015, 0.020),
        (0.26, 0.005, 0.024),
        (0.36, -0.018, 0.018),
        (0.37, -0.026, 0.008),
    ]):
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            wave = 0.022 * math.sin(a * 2.0 + 0.6) * (rad / 0.36)
            x = math.cos(a) * rad
            y = base_y + math.sin(a) * rad * 0.96
            z = base_z + z_off + wave
            ring.append(Vector((x, y, z)))
        brim_rings.append(ring)
    brim = build_loft_tube("WizHat_Brim", mats["cloth"], brim_rings, closed_caps=False)
    sol = brim.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.024
    sol.offset = 0.0
    bpy.ops.object.select_all(action="DESELECT")
    brim.select_set(True)
    bpy.context.view_layer.objects.active = brim
    bpy.ops.object.modifier_apply(modifier=sol.name)
    set_smooth(brim)
    objs.append(brim)

    # 2. Gold Brim Rim Trim Loop
    trim_rings = []
    for s in range(n_seg + 1):
        a = (s / float(n_seg)) * math.tau
        wave = 0.022 * math.sin(a * 2.0 + 0.6)
        cx = math.cos(a) * 0.365
        cy = base_y + math.sin(a) * 0.365 * 0.96
        cz = base_z - 0.022 + wave
        nx, ny = math.cos(a), math.sin(a)
        r_t = 0.014
        ring = []
        for k in range(8):
            ka = (k / 8.0) * math.tau
            ring.append(Vector((cx + nx * math.cos(ka) * r_t, cy + ny * math.cos(ka) * r_t, cz + math.sin(ka) * r_t)))
        trim_rings.append(ring)
    objs.append(build_loft_tube("WizHat_GoldBrim", mats["gold"], trim_rings, closed_caps=False))

    # 3. Crooked Tapered Wizard Hat Cone curving playfully back-and-left!
    cone_rings = []
    steps = 14
    tip_pos = Vector((0.0, 0.0, 0.0))
    for i in range(steps):
        t = i / float(steps - 1)
        rad = 0.215 * ((1.0 - t) ** 1.15) + 0.008
        cx = -0.10 * (t ** 2.0)
        cy = base_y + 0.20 * (t ** 2.1)
        cz = base_z + 0.01 + t * 0.52 - 0.08 * (max(0.0, t - 0.65) ** 1.5)
        tip_pos = Vector((cx, cy, cz))
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            ring.append(Vector((cx + math.cos(a) * rad, cy + math.sin(a) * rad, cz)))
        cone_rings.append(ring)
    objs.append(build_loft_tube("WizHat_Cone", mats["cloth"], cone_rings, closed_caps=True))

    # 4. Golden Hatband + Glowing Cyan Star Emblem on Front + Golden Tip Pom-Pom!
    band_rings = []
    for z_off, rad in [(0.02, 0.218), (0.095, 0.194)]:
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            ring.append(Vector((math.cos(a) * rad, base_y + math.sin(a) * rad, base_z + z_off)))
        band_rings.append(ring)
    band = build_loft_tube("WizHat_GoldBand", mats["gold"], band_rings, closed_caps=False)
    sol_b = band.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol_b.thickness = 0.016
    sol_b.offset = 1.0
    bpy.ops.object.select_all(action="DESELECT")
    band.select_set(True)
    bpy.context.view_layer.objects.active = band
    bpy.ops.object.modifier_apply(modifier=sol_b.name)
    set_smooth(band)
    objs.append(band)

    objs.append(add_star_gem("WizHat_FrontStar", mats["gem"], (0.0, base_y - 0.225, base_z + 0.08), r_out=0.072, r_in=0.026, depth=0.026))
    objs.append(add_star_gem("WizHat_SideStarL", mats["gem"], (0.145, base_y - 0.06, base_z + 0.26), r_out=0.042, r_in=0.016, depth=0.018, rot=(0.0, 0.0, math.radians(-68.0))))
    objs.append(add_star_gem("WizHat_SideStarR", mats["gem"], (-0.155, base_y - 0.03, base_z + 0.30), r_out=0.042, r_in=0.016, depth=0.018, rot=(0.0, 0.0, math.radians(72.0))))

    # Cute Glowing Pom-Pom at Hat Tip!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.048, location=tip_pos + Vector((-0.01, 0.02, -0.02)))
    pom = bpy.context.active_object
    pom.name = "WizHat_TipPom"
    pom.data.materials.append(mats["gold"])
    set_smooth(pom)
    objs.append(pom)

    # Slight jaunty tilt on whole hat around chicken head center!
    pivot = Vector((0.0, base_y, base_z))
    tilt = Euler((math.radians(-6.0), math.radians(-8.0), 0.0), "XYZ").to_matrix().to_4x4()
    xf = Matrix.Translation(pivot) @ tilt @ Matrix.Translation(-pivot)
    for o in objs:
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(xf)

    return objs


def build_chicken_knight_helm(mats):
    """Cute Royal Mini-Paladin Horned Helmet sitting snugly atop Royal Chicken's head!"""
    objs = []
    base_z = 1.06
    base_y = -0.02
    n_seg = 24

    # 1. Rounded Dome Cap hugging top of chicken's egg-head cleanly above eyes
    dome_rings = []
    for i in range(10):
        t = i / 9.0
        ang = t * (math.pi * 0.49)
        rad = 0.235 * math.cos(ang)
        if rad < 0.008:
            rad = 0.008
        cz = base_z + math.sin(ang) * 0.245
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau
            ring.append(Vector((math.cos(a) * rad, base_y + math.sin(a) * rad * 0.96, cz)))
        dome_rings.append(ring)
    dome = build_loft_tube("KnightHelm_Dome", mats["metal"], dome_rings, closed_caps=True)
    objs.append(dome)

    # 2. Polished Golden Rim Band + Front Nose-Crest Guard
    rim_rings = []
    for s in range(n_seg + 1):
        a = (s / float(n_seg)) * math.tau
        cx = math.cos(a) * 0.240
        cy = base_y + math.sin(a) * 0.240 * 0.96
        cz = base_z + 0.018
        nx, ny = math.cos(a), math.sin(a)
        ring = []
        for k in range(8):
            ka = (k / 8.0) * math.tau
            ring.append(Vector((cx + nx * math.cos(ka) * 0.020, cy + ny * math.cos(ka) * 0.020, cz + math.sin(ka) * 0.026)))
        rim_rings.append(ring)
    objs.append(build_loft_tube("KnightHelm_GoldRim", mats["gold"], rim_rings, closed_caps=False))

    # Central Golden Brow Gem
    objs.append(add_star_gem("KnightHelm_BrowGem", mats["gem"], (0.0, base_y - 0.255, base_z + 0.045), r_out=0.056, r_in=0.030, depth=0.025))

    # 3. Twin Cute Curved Golden Mini-Horns on Left & Right!
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        horn_rings = []
        for k in range(11):
            t = k / 10.0
            hx = side * (0.21 + 0.14 * math.sin(t * math.pi * 0.72) + 0.04 * t)
            hy = base_y - 0.02 - 0.06 * math.sin(t * math.pi)
            hz = base_z + 0.10 + (t ** 1.35) * 0.24
            r = 0.042 * ((1.0 - t) ** 0.85) + 0.005
            ring = []
            for s in range(8):
                a = (s / 8.0) * math.tau
                ring.append(Vector((hx + math.cos(a) * r * 0.65, hy + math.cos(a) * r, hz + math.sin(a) * r)))
            horn_rings.append(ring)
        objs.append(build_loft_tube(f"KnightHelm_Horn_{tag}", mats["gold"], horn_rings, closed_caps=True))

    # 4. Cute Royal Plume Crest sweeping over top of mini-helm!
    plume_rings = []
    for k in range(12):
        t = k / 11.0
        py = base_y - 0.10 + t * 0.34
        pz = base_z + 0.26 + math.sin(t * math.pi * 0.88) * 0.14 - t * 0.06
        rx = 0.032 * math.sin(max(0.10, t) * math.pi) + 0.008
        rz = 0.065 * math.sin(max(0.12, t) * math.pi) + 0.012
        ring = []
        for s in range(8):
            a = (s / 8.0) * math.tau
            ring.append(Vector((math.cos(a) * rx, py, pz + math.sin(a) * rz)))
        plume_rings.append(ring)
    objs.append(build_loft_tube("KnightHelm_Plume", mats["cloth"], plume_rings, closed_caps=True))

    return objs


def build_arcane_jump_pad(mats):
    """Sculpted Fantasy Arcane Rune Jump Pad (radius ~ 2.05m, grounded at Z=0)."""
    objs = []
    n_seg = 16

    # 1. Heavy Octagonal Beveled Stone Pedestal Rim
    stone_rings = []
    for z, r in [(0.0, 2.08), (0.14, 2.00), (0.28, 1.84), (0.34, 1.68), (0.24, 1.48)]:
        ring = []
        for s in range(n_seg):
            a = (s / float(n_seg)) * math.tau + math.pi / float(n_seg)
            ring.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
        stone_rings.append(ring)
    objs.append(build_loft_tube("JumpPad_StoneBase", mats["stone"], stone_rings, closed_caps=True))

    # 2. Glowing Recessed Cyan Vortex Disk
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=1.52, depth=0.10, location=(0.0, 0.0, 0.22))
    core = bpy.context.active_object
    core.name = "JumpPad_CoreGlow"
    core.data.materials.append(mats["gem"])
    set_smooth(core)
    objs.append(core)

    # 3. Floating Outer Gold Rune Ring (hovering cleanly at Z=0.46)
    ring_segs = 32
    gold_rings = []
    for s in range(ring_segs + 1):
        a = (s / float(ring_segs)) * math.tau
        cx, cy = math.cos(a) * 1.48, math.sin(a) * 1.48
        nx, ny = math.cos(a), math.sin(a)
        ring = []
        for k in range(8):
            ka = (k / 8.0) * math.tau
            ring.append(Vector((cx + nx * math.cos(ka) * 0.085, cy + ny * math.cos(ka) * 0.085, 0.44 + math.sin(ka) * 0.055)))
        gold_rings.append(ring)
    objs.append(build_loft_tube("JumpPad_GoldRing", mats["gold"], gold_rings, closed_caps=False))

    # 4. 4 Sculpted Golden Corner Anchor Claws + 4 Glowing Upward Wind-Crystals!
    for i in range(4):
        a = (i / 4.0) * math.tau + math.pi * 0.25
        nx, ny = math.cos(a), math.sin(a)
        # Anchor bracket
        claw_rings = []
        for t, r_rad, z_h, w in [(0.0, 2.06, 0.06, 0.24), (0.5, 1.88, 0.36, 0.20), (1.0, 1.56, 0.56, 0.12)]:
            tx, ty = -ny, nx
            cx, cy = nx * r_rad, ny * r_rad
            claw_rings.append([
                Vector((cx - tx * w, cy - ty * w, z_h)),
                Vector((cx + tx * w, cy + ty * w, z_h)),
                Vector((cx + tx * w * 0.7, cy + ty * w * 0.7, z_h + 0.10)),
                Vector((cx - tx * w * 0.7, cy - ty * w * 0.7, z_h + 0.10)),
            ])
        objs.append(build_loft_tube(f"JumpPad_Claw_{i}", mats["gold"], claw_rings, closed_caps=True))

        # Floating glowing crystal prism hovering above each anchor!
        crys = add_star_gem(
            f"JumpPad_Crystal_{i}",
            mats["gem"],
            (nx * 1.52, ny * 1.52, 0.76),
            r_out=0.14,
            r_in=0.075,
            depth=0.065,
            rot=(0.0, 0.0, a + math.pi * 0.5),
        )
        objs.append(crys)

    return objs


def export_glb(objs, out_path, ao_name, ao_size=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.40,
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
    print(f"[R14_ASSETS] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(wiz_objs, knight_objs, pad_objs, out_png):
    # Import two Royal Chickens side-by-side to preview BOTH hats ON THE REAL CHICKEN + Jump Pad in center!
    for o in wiz_objs:
        o.location.x -= 1.65
    for o in knight_objs:
        o.location.x += 1.65
    for o in pad_objs:
        o.scale = Vector((0.46, 0.46, 0.46))
        o.location.y += 0.45

    # Remove minimal export-only glTF node group so Blender's glTF importer creates its full node group cleanly
    ggrp = bpy.data.node_groups.get("glTF Material Output")
    if ggrp is not None:
        bpy.data.node_groups.remove(ggrp)

    for x_off in (-1.65, 1.65):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=CHICKEN_GLB)
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.location.x += x_off

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("R14PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.12, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    for name, loc, rot, energy, col in [
        ("KeyLight", (3.2, -5.2, 4.8), (math.radians(56), 0, math.radians(32)), 720.0, (1.0, 0.96, 0.88)),
        ("FillLight", (-4.2, -3.5, 3.0), (math.radians(66), 0, math.radians(-48)), 310.0, (0.72, 0.88, 1.0)),
        ("RimLight", (0.0, 4.5, 4.2), (math.radians(-58), 0, 0), 480.0, (0.55, 0.86, 1.0)),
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
    cam_obj.location = Vector((0.0, -5.4, 2.05))
    direction = Vector((0.0, 0.0, 0.72)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[R14_ASSETS] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    mats_wiz = {
        "cloth": make_mat("ChickHat_Primary_Wiz", (0.28, 0.18, 0.74), roughness=0.58, metallic=0.06),
        "gold": make_mat("ChickHat_Gold_Wiz", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92),
        "gem": make_mat("ChickHat_Gem_Wiz", (0.28, 0.94, 1.0), roughness=0.12, metallic=0.10, emission_srgb=(0.28, 0.94, 1.0), emission_strength=3.6),
    }
    wiz_objs = build_chicken_wizard_hat(mats_wiz)
    export_glb(wiz_objs, os.path.join(OUT_DIR, "chicken_hat_wizard.glb"), "ChickenHatWizard_AO", 512)

    mats_knight = {
        "metal": make_mat("ChickHat_Metal_Knight", (0.76, 0.82, 0.90), roughness=0.26, metallic=0.84, coat=0.22),
        "gold": make_mat("ChickHat_Gold_Knight", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92),
        "cloth": make_mat("ChickHat_Primary_Knight", (0.86, 0.18, 0.26), roughness=0.55, metallic=0.05),
        "gem": make_mat("ChickHat_Gem_Knight", (0.28, 0.92, 1.0), roughness=0.12, metallic=0.10, emission_srgb=(0.28, 0.92, 1.0), emission_strength=3.6),
    }
    knight_objs = build_chicken_knight_helm(mats_knight)
    export_glb(knight_objs, os.path.join(OUT_DIR, "chicken_hat_knight.glb"), "ChickenHatKnight_AO", 512)

    mats_pad = {
        "stone": make_mat("JumpPad_Stone", (0.24, 0.27, 0.34), roughness=0.72, metallic=0.08),
        "gold": make_mat("JumpPad_Gold", (0.96, 0.76, 0.24), roughness=0.24, metallic=0.90),
        "gem": make_mat("JumpPad_CoreGlow", (0.20, 0.90, 1.0), roughness=0.12, metallic=0.10, emission_srgb=(0.20, 0.90, 1.0), emission_strength=4.0),
    }
    pad_objs = build_arcane_jump_pad(mats_pad)
    export_glb(pad_objs, os.path.join(OUT_DIR, "arcane_jump_pad.glb"), "ArcaneJumpPad_AO", 512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[R14_ASSETS] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        render_optix_preview(wiz_objs, knight_objs, pad_objs, os.path.join(PREVIEW_DIR, "round14_assets_preview.png"))


if __name__ == "__main__":
    main()
