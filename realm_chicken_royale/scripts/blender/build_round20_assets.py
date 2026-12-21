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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round20_assets.blend")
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


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kwargs):
    bpy.ops.object.select_all(action="DESELECT")
    if kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot, **kwargs)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def add_diamond_gem(name, mat, center, rx=0.05, ry=0.05, rz=0.08, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    ring = [
        bm.verts.new((0.0, ry, 0.0)),
        bm.verts.new((rx, 0.0, 0.0)),
        bm.verts.new((0.0, -ry, 0.0)),
        bm.verts.new((-rx, 0.0, 0.0)),
    ]
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((v_top, ring[i], ring[ni]))
        bm.faces.new((v_bot, ring[ni], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = center
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# 1. CUTE ROYAL MASTER CHEF TOQUE (6th Chicken Hat — chicken_hat_chef.glb)
# ---------------------------------------------------------------------------
def build_chicken_hat_chef():
    linen = make_mat("Chef_CrispWhite", (0.97, 0.97, 0.99), roughness=0.52, metallic=0.02)
    crimson = make_mat("Chef_CrimsonBand", (0.86, 0.16, 0.22), roughness=0.45, metallic=0.08)
    gold = make_mat("Chef_RoyalGold", (0.98, 0.80, 0.24), roughness=0.22, metallic=0.92, coat=0.22)
    gem = make_mat("Chef_StarGem", (0.28, 0.94, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.24, 0.92, 1.0), emission_strength=3.4)

    objs = []
    # Anchored cleanly atop chicken head crown (cz = 0.945, face is +Y)
    cz = 0.945
    # Crisp pleated lower toque cylinder band + crimson-gold royal ribbon
    objs.append(add_prim("cyl", "Chef_BaseBand", linen, loc=(0, 0, cz + 0.095), vertices=24, radius=0.235, depth=0.19))
    objs.append(add_prim("cyl", "Chef_CrimsonRibbon", crimson, loc=(0, 0, cz + 0.050), vertices=24, radius=0.244, depth=0.082))
    objs.append(add_prim("torus", "Chef_GoldTrimBot", gold, loc=(0, 0, cz + 0.012), major_radius=0.246, minor_radius=0.015, major_segments=28, minor_segments=8))
    objs.append(add_prim("torus", "Chef_GoldTrimTop", gold, loc=(0, 0, cz + 0.090), major_radius=0.246, minor_radius=0.013, major_segments=28, minor_segments=8))

    # Royal Gold Chef Crest Badge on front (+Y)
    objs.append(add_diamond_gem("Chef_BadgeGold", gold, (0.0, 0.258, cz + 0.052), rx=0.056, ry=0.020, rz=0.056))
    objs.append(add_diamond_gem("Chef_BadgeGem", gem, (0.0, 0.274, cz + 0.052), rx=0.028, ry=0.016, rz=0.032))

    # Puffy Cloud-like Master Chef Crown Dome (central dome + 7 fluffy pleats)
    objs.append(add_prim("sphere", "Chef_CenterPuff", linen, loc=(0, 0, cz + 0.30), scale=(0.25, 0.25, 0.17), segments=20, ring_count=14))
    for i in range(7):
        ang = (i / 7.0) * math.tau + 0.18
        px, py = math.cos(ang) * 0.175, math.sin(ang) * 0.175
        objs.append(add_prim("sphere", f"Chef_Puff_{i}", linen, loc=(px, py, cz + 0.255 + (0.018 if i % 2 == 0 else 0.0)), scale=(0.145, 0.145, 0.135), segments=16, ring_count=12))

    # Cute Golden Miniature Wooden Spoon tucked into the right side of the ribbon!
    objs.append(add_prim("cyl", "Chef_SpoonHandle", gold, loc=(0.25, 0.04, cz + 0.14), rot=(math.radians(-18), math.radians(24), 0), vertices=10, radius=0.015, depth=0.30))
    objs.append(add_prim("sphere", "Chef_SpoonBowl", gold, loc=(0.31, 0.09, cz + 0.28), rot=(math.radians(-18), math.radians(24), 0), scale=(0.042, 0.022, 0.064), segments=14, ring_count=10))

    return objs


# ---------------------------------------------------------------------------
# 2. COZY ADVENTURER CAMPFIRE OUTPOST (fantasy_campfire_outpost.glb)
# ---------------------------------------------------------------------------
def build_campfire_outpost():
    stone = make_mat("Camp_Stone", (0.44, 0.46, 0.45), roughness=0.76, metallic=0.04)
    log_bark = make_mat("Camp_OakLog", (0.36, 0.22, 0.12), roughness=0.72, metallic=0.04)
    plank = make_mat("Camp_SeatWood", (0.54, 0.36, 0.19), roughness=0.64, metallic=0.04)
    iron = make_mat("Camp_Iron", (0.14, 0.16, 0.20), roughness=0.36, metallic=0.86)
    ember = make_mat("Camp_EmberGlow", (1.0, 0.44, 0.08), roughness=0.12, metallic=0.05, emission_srgb=(1.0, 0.40, 0.06), emission_strength=5.6)
    stew = make_mat("Camp_StewGlow", (0.34, 0.94, 0.78), roughness=0.14, metallic=0.06, emission_srgb=(0.24, 0.92, 0.76), emission_strength=2.6)
    cloth = make_mat("Camp_RoyalCloth", (0.16, 0.44, 0.88), roughness=0.62, metallic=0.04)
    gold = make_mat("Camp_Brass", (0.94, 0.76, 0.24), roughness=0.25, metallic=0.88)

    objs = []
    # Ring of 10 Hearth Stones around campfire center
    for i in range(10):
        a = (i / 10.0) * math.tau
        rad = 0.78 + (0.04 if i % 2 == 0 else -0.03)
        sx = 0.22 + (0.04 if i % 3 == 0 else 0.0)
        sz = 0.15 + (0.03 if i % 2 == 0 else 0.0)
        objs.append(add_prim("sphere", f"Camp_Stone_{i}", stone, loc=(math.cos(a) * rad, math.sin(a) * rad, sz * 0.72), scale=(sx, 0.19, sz), segments=10, ring_count=8))

    # Crossed Burning Logs + Radiant Glowing Ember Core
    for i in range(4):
        ang = i * (math.pi * 0.25) + 0.2
        objs.append(add_prim("cyl", f"Camp_Log_{i}", log_bark, loc=(math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0.14), rot=(math.radians(76), 0, ang), vertices=8, radius=0.085, depth=0.92))
    objs.append(add_prim("sphere", "Camp_EmberBed", ember, loc=(0, 0, 0.14), scale=(0.42, 0.42, 0.16), segments=14, ring_count=10))
    objs.append(add_prim("cone", "Camp_FlameCore", ember, loc=(0, 0, 0.42), vertices=8, radius1=0.22, radius2=0.02, depth=0.52))

    # Wrought-Iron 3-Leg Tripod + Hanging Simmering Cauldron
    apex = Vector((0.0, 0.0, 1.72))
    for i in range(3):
        a = i * (math.tau / 3.0) + math.pi * 0.16
        foot = Vector((math.cos(a) * 0.92, math.sin(a) * 0.92, 0.0))
        mid = foot.lerp(apex, 0.5)
        vec = apex - foot
        rot_q = vec.normalized().to_track_quat("Z", "Y").to_euler()
        objs.append(add_prim("cyl", f"Camp_TripodLeg_{i}", iron, loc=tuple(mid), rot=tuple(rot_q), vertices=8, radius=0.030, depth=vec.length))
    objs.append(add_prim("cyl", "Camp_Chain", iron, loc=(0, 0, 1.44), vertices=8, radius=0.016, depth=0.52))
    objs.append(add_prim("sphere", "Camp_CauldronBody", iron, loc=(0, 0, 0.92), scale=(0.34, 0.34, 0.28), segments=18, ring_count=12))
    objs.append(add_prim("torus", "Camp_CauldronRim", iron, loc=(0, 0, 1.12), major_radius=0.31, minor_radius=0.036, major_segments=20, minor_segments=8))
    objs.append(add_prim("cyl", "Camp_StewSurface", stew, loc=(0, 0, 1.10), vertices=16, radius=0.28, depth=0.04))

    # Two Cozy Log Benches flanking campfire
    for side, ang_d in [(-1.0, 14.0), (1.0, -18.0)]:
        tag = "L" if side < 0 else "R"
        bx = side * 1.58
        objs.append(add_prim("cyl", f"Camp_BenchLog_{tag}", plank, loc=(bx, 0.08 * side, 0.34), rot=(math.radians(90), 0, math.radians(ang_d)), vertices=10, radius=0.22, depth=1.55))
        for end_y in (-0.48, 0.48):
            objs.append(add_prim("cyl", f"Camp_BenchSupport_{tag}_{end_y:.1f}", log_bark, loc=(bx, end_y, 0.14), vertices=8, radius=0.14, depth=0.28))

    # Rolled Blue Royal Adventurer Bedroll & Lantern Crate beside left bench
    objs.append(add_prim("cyl", "Camp_Bedroll", cloth, loc=(-1.25, -1.18, 0.16), rot=(0, math.radians(90), math.radians(32)), vertices=14, radius=0.16, depth=0.82))
    for off in (-0.22, 0.22):
        objs.append(add_prim("torus", f"Camp_BedStrap_{off:.2f}", gold, loc=(-1.25 + off * 0.85, -1.18 + off * 0.52, 0.16), rot=(0, math.radians(90), math.radians(32)), major_radius=0.168, minor_radius=0.016, major_segments=16, minor_segments=6))
    objs.append(add_prim("cube", "Camp_SupplyCrate", log_bark, loc=(1.32, -1.20, 0.26), rot=(0, 0, math.radians(-22)), scale=(0.28, 0.28, 0.26)))
    objs.append(add_prim("cyl", "Camp_CrateLantern", ember, loc=(1.32, -1.20, 0.64), vertices=6, radius=0.095, depth=0.22))
    objs.append(add_prim("cone", "Camp_CrateLanternCap", iron, loc=(1.32, -1.20, 0.78), vertices=6, radius1=0.13, radius2=0.015, depth=0.10))

    return objs


# ---------------------------------------------------------------------------
# 3. ARCHED FANTASY WOODEN ROAD BRIDGE (fantasy_wooden_bridge.glb)
# ---------------------------------------------------------------------------
def build_wooden_bridge():
    stone = make_mat("Bridge_Stone", (0.50, 0.52, 0.50), roughness=0.72, metallic=0.04)
    timber = make_mat("Bridge_Timber", (0.36, 0.22, 0.12), roughness=0.66, metallic=0.04)
    plank = make_mat("Bridge_Plank", (0.56, 0.39, 0.22), roughness=0.62, metallic=0.04)
    brass = make_mat("Bridge_Brass", (0.94, 0.74, 0.24), roughness=0.24, metallic=0.90)
    lantern = make_mat("Bridge_LanternGlow", (1.0, 0.82, 0.36), roughness=0.10, metallic=0.06, emission_srgb=(1.0, 0.80, 0.30), emission_strength=4.8)

    objs = []
    half_len = 3.6
    half_w = 2.15

    # Stone Abutment Piers at both ends (Y = ±3.6)
    for sy in (-1.0, 1.0):
        tag = "N" if sy > 0 else "S"
        objs.append(add_prim("cube", f"Bridge_Abutment_{tag}", stone, loc=(0, sy * (half_len + 0.15), 0.10), scale=(half_w + 0.28, 0.42, 0.36)))

    # 17 Gently Arched Timber Deck Planks spanning Y = -3.4..+3.4 (gentle 0.48m arch!)
    n_planks = 17
    for i in range(n_planks):
        t = i / float(n_planks - 1)
        u = (t - 0.5) * 2.0  # -1..+1
        py = u * (half_len - 0.15)
        pz = 0.08 + 0.48 * math.cos(u * math.pi * 0.5)
        slope = -0.48 * (math.pi * 0.5 / (half_len - 0.15)) * math.sin(u * math.pi * 0.5)
        pitch = math.atan(slope)
        objs.append(add_prim("cube", f"Bridge_Plank_{i}", plank, loc=(0, py, pz), rot=(pitch, 0, 0), scale=(half_w, 0.18, 0.075)))

    # Twin Heavy Arched Timber Side Railings + 5 Vertical Posts per side + 4 Glowing Corner Lanterns
    for sx in (-1.0, 1.0):
        stag = "L" if sx < 0 else "R"
        post_ys = [-3.35, -1.68, 0.0, 1.68, 3.35]
        for pi, py in enumerate(post_ys):
            u = py / half_len
            base_z = 0.08 + 0.48 * math.cos(u * math.pi * 0.5)
            is_end = (pi == 0 or pi == len(post_ys) - 1)
            ph = 1.42 if is_end else 1.08
            objs.append(add_prim("cube", f"Bridge_Post_{stag}_{pi}", timber, loc=(sx * half_w, py, base_z + ph * 0.5), scale=(0.13, 0.13, ph * 0.5)))
            objs.append(add_prim("cube", f"Bridge_PostCap_{stag}_{pi}", brass, loc=(sx * half_w, py, base_z + ph + 0.04), scale=(0.16, 0.16, 0.045)))
            if is_end:
                # Glowing brass lantern perched atop each of the 4 corner entrance posts!
                lz = base_z + ph + 0.24
                objs.append(add_prim("cyl", f"Bridge_LanternGlass_{stag}_{pi}", lantern, loc=(sx * half_w, py, lz), vertices=6, radius=0.13, depth=0.28))
                objs.append(add_prim("cone", f"Bridge_LanternRoof_{stag}_{pi}", brass, loc=(sx * half_w, py, lz + 0.20), vertices=6, radius1=0.18, radius2=0.02, depth=0.14))

        # Segmented Curved Handrails & Lower Stringers connecting posts
        for pi in range(len(post_ys) - 1):
            y0, y1 = post_ys[pi], post_ys[pi + 1]
            z0 = 0.08 + 0.48 * math.cos((y0 / half_len) * math.pi * 0.5)
            z1 = 0.08 + 0.48 * math.cos((y1 / half_len) * math.pi * 0.5)
            for r_off, r_name, r_sc in [(0.96, "TopRail", 0.075), (0.48, "MidRail", 0.055), (-0.06, "Beam", 0.11)]:
                p0 = Vector((sx * half_w, y0, z0 + r_off))
                p1 = Vector((sx * half_w, y1, z1 + r_off))
                mid = p0.lerp(p1, 0.5)
                vec = p1 - p0
                pitch = math.atan2(vec.z, vec.y)
                objs.append(add_prim("cube", f"Bridge_{r_name}_{stag}_{pi}", timber, loc=tuple(mid), rot=(pitch, 0, 0), scale=(r_sc, vec.length * 0.52, r_sc)))

    return objs


def export_part_glb(objs, out_path, ao_name, ao_size=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.50,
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
    print(f"[ROUND20] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(out_png):
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("Round20PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.10, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=30.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object
    fl.data.materials.append(make_mat("StudioFloor", (0.14, 0.18, 0.24), roughness=0.48, metallic=0.12))

    for name, loc, rot, energy, col in [
        ("KeyLight", (6.0, -10.5, 8.5), (math.radians(52), 0, math.radians(26)), 2000.0, (1.0, 0.95, 0.86)),
        ("FillLight", (-7.5, -6.5, 5.5), (math.radians(64), 0, math.radians(-46)), 820.0, (0.72, 0.88, 1.0)),
        ("RimLight", (0.0, 8.0, 6.5), (math.radians(55), 0, math.radians(180)), 1100.0, (0.60, 0.86, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 4.2
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 40.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.2, -13.5, 4.4))
    direction = Vector((0.2, 0.0, 1.45)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[ROUND20] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    chef_objs = build_chicken_hat_chef()
    export_part_glb(chef_objs, os.path.join(OUT_DIR, "chicken_hat_chef.glb"), "ChickenHatChef_AO", ao_size=512)

    camp_objs = build_campfire_outpost()
    export_part_glb(camp_objs, os.path.join(OUT_DIR, "fantasy_campfire_outpost.glb"), "CampfireOutpost_AO", ao_size=512)

    bridge_objs = build_wooden_bridge()
    export_part_glb(bridge_objs, os.path.join(OUT_DIR, "fantasy_wooden_bridge.glb"), "WoodenBridge_AO", ao_size=512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[ROUND20] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        rig_ch = bpy.data.objects.new("RigChefHat", None)
        link_obj(rig_ch)
        for o in chef_objs:
            o.parent = rig_ch
        rig_ch.location = (-4.5, 0.0, -0.85)
        rig_ch.rotation_euler = (0.0, 0.0, math.radians(160.0))
        rig_ch.scale = (2.4, 2.4, 2.4)

        rig_camp = bpy.data.objects.new("RigCamp", None)
        link_obj(rig_camp)
        for o in camp_objs:
            o.parent = rig_camp
        rig_camp.location = (-0.3, 0.0, 0.0)
        rig_camp.rotation_euler = (0.0, 0.0, math.radians(-18.0))

        rig_br = bpy.data.objects.new("RigBridge", None)
        link_obj(rig_br)
        for o in bridge_objs:
            o.parent = rig_br
        rig_br.location = (4.6, 0.2, 0.0)
        rig_br.rotation_euler = (0.0, 0.0, math.radians(62.0))
        rig_br.scale = (0.62, 0.62, 0.62)

        render_optix_preview(os.path.join(PREVIEW_DIR, "round20_assets_preview.png"))


if __name__ == "__main__":
    main()
