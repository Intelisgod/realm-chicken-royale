import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils
PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_DIR, "assets", "models")
OUT_DIR = r"C:\Users\intel\.gemini\antigravity\brain\c540afdb-8364-49d3-93f1-c9127a4e46bc\previews"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_and_setup_world():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("StudioWorld")
    w = scene.world
    if hasattr(w, "use_nodes") and not w.use_nodes:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.14, 0.21, 0.34, 1.0)
        bg.inputs[1].default_value = 1.15

    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 640
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"
    return scene


def import_glb(rel_path, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0, idle_names=("Idle", "AnimalArmature|Idle")):
    full_path = os.path.join(MODELS_DIR, rel_path)
    before = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=full_path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    new_acts = [a for a in bpy.data.actions if a not in before_acts]

    # Create a clean parent Empty so scale/loc/rot apply cleanly
    holder = bpy.data.objects.new(os.path.basename(rel_path) + "_Holder", None)
    bpy.context.scene.collection.objects.link(holder)
    for o in new_objs:
        if o.parent is None:
            o.parent = holder

    holder.location = Vector(loc)
    holder.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    holder.scale = Vector((scale, scale, scale))

    # Pose armature with Idle action if present
    for o in new_objs:
        if o.type == "ARMATURE":
            if o.animation_data is None:
                o.animation_data_create()
            chosen = None
            for cand in idle_names:
                for a in new_acts:
                    if a.name == cand or a.name.startswith(cand + "."):
                        chosen = a
                        break
                if chosen is not None:
                    break
            if chosen is not None:
                o.animation_data.action = chosen
    return new_objs, holder


def compute_mesh_bounds(objs):
    bpy.context.scene.frame_set(5)
    deps = bpy.context.evaluated_depsgraph_get()
    min_v = Vector((1e9, 1e9, 1e9))
    max_v = Vector((-1e9, -1e9, -1e9))
    found = False
    for o in objs:
        if o.type != "MESH":
            continue
        eo = o.evaluated_get(deps)
        for corner in eo.bound_box:
            wc = eo.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)
            found = True
    if not found:
        return Vector((-1, -1, 0)), Vector((1, 1, 2))
    return min_v, max_v


def add_studio_rig_and_render(scene, objs, out_name, cam_dir=Vector((-0.42, -1.0, 0.28)), dist_mult=1.65, target_z_bias=0.52, zoom_box=None):
    if zoom_box is None:
        min_v, max_v = compute_mesh_bounds(objs)
    else:
        min_v, max_v = zoom_box

    center = (min_v + max_v) * 0.5
    size = max_v - min_v
    target = Vector((center.x, center.y, min_v.z + size.z * target_z_bias))
    radius = max(size.x, size.y, size.z) * 0.5

    # Floor disc at real ground min_z (never slice through body on zoom_box!)
    actual_min, _actual_max = compute_mesh_bounds(objs)
    floor_z = actual_min.z
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=max(1.5, radius * 2.2), depth=0.06, location=(center.x, center.y, floor_z - 0.03))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("StudioFloor")
    if hasattr(fmat, "use_nodes") and not fmat.use_nodes:
        fmat.use_nodes = True
    fmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.28, 0.22, 1.0)
    fmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    floor.data.materials.append(fmat)

    def add_area(name, loc, look_at, energy, sz):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = sz
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = loc
        lo.rotation_euler = (look_at - loc).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)

    scale_e = max(1.0, radius)
    add_area("Key", target + Vector((-1.6, -2.5, 2.2)) * scale_e, target, 240.0 * scale_e * scale_e, 2.2 * scale_e)
    add_area("Fill", target + Vector((2.2, -1.8, 1.2)) * scale_e, target, 95.0 * scale_e * scale_e, 2.6 * scale_e)
    add_area("Rim", target + Vector((0.4, 2.4, 2.0)) * scale_e, target, 145.0 * scale_e * scale_e, 1.8 * scale_e)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    cam_dist = max(1.2, radius * 2.6 * dist_mult)
    cam_obj.location = target + cam_dir.normalized() * cam_dist
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    out_path = os.path.join(OUT_DIR, out_name)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_path)


def render_chicken_shots():
    # 1. Full chubby blue Realm chicken + surrender flag
    scene = reset_and_setup_world()
    objs, _ = import_glb(r"custom\chicken_royal.glb")
    add_studio_rig_and_render(scene, objs, "01_chicken_derpy.png", Vector((-0.26, -1.0, 0.20)), dist_mult=1.22, target_z_bias=0.50)

    # 1b. Close-up on panicked face & X-eyed chicken surrender flag
    scene = reset_and_setup_world()
    objs, _ = import_glb(r"custom\chicken_royal.glb")
    face_box = (Vector((-0.58, -0.45, 0.56)), Vector((0.32, 0.08, 1.42)))
    add_studio_rig_and_render(scene, objs, "01b_chicken_closeup.png", Vector((-0.22, -1.0, 0.12)), dist_mult=1.32, target_z_bias=0.52, zoom_box=face_box)


def render_hero_shot(char_glb, weapon_glb, out_name):
    scene = reset_and_setup_world()
    objs_c, _ = import_glb(char_glb, loc=(-0.25, 0, 0), scale=1.0)
    objs_w, _ = import_glb(weapon_glb, loc=(0.82, -0.22, 0.55), rot_deg=(0, 0, -18), scale=1.15)
    add_studio_rig_and_render(scene, objs_c + objs_w, out_name, Vector((-0.36, -1.0, 0.22)), dist_mult=1.45, target_z_bias=0.52)


def render_horses():
    scene = reset_and_setup_world()
    o1, _ = import_glb(r"mounts\Horse.glb", loc=(-0.95, 0, 0), rot_deg=(0, 0, 12), scale=0.48)
    o2, _ = import_glb(r"mounts\Horse_White.glb", loc=(0.95, 0, 0), rot_deg=(0, 0, -12), scale=0.48)
    add_studio_rig_and_render(scene, o1 + o2, "06_horses.png", Vector((-0.45, -1.0, 0.25)), dist_mult=1.45, target_z_bias=0.48)


def render_forge_props():
    scene = reset_and_setup_world()
    o1, _ = import_glb(r"custom\forge_anvil_altar.glb", loc=(0, 0.35, 0), scale=0.85)
    o2, _ = import_glb(r"props\chest_gold.glb", loc=(-2.2, -0.7, 0), rot_deg=(0, 0, -25), scale=0.95)
    o3, _ = import_glb(r"custom\chicken_trophy.glb", loc=(2.1, -0.7, 0), rot_deg=(0, 0, 20), scale=1.65)
    add_studio_rig_and_render(scene, o1 + o2 + o3, "07_forge_chest_trophy.png", Vector((-0.32, -1.0, 0.34)), dist_mult=1.40, target_z_bias=0.46)


if __name__ == "__main__":
    render_chicken_shots()
    render_hero_shot(r"characters\Knight.glb", r"custom\weapon_axe.glb", "02_warrior_knight.png")
    render_hero_shot(r"characters\Mage.glb", r"custom\weapon_staff.glb", "03_mage.png")
    render_hero_shot(r"characters\Rogue_Hooded.glb", r"custom\weapon_sniper.glb", "04_assassin_rogue.png")
    render_hero_shot(r"characters\Barbarian.glb", r"custom\weapon_bow.glb", "05_hunter_barbarian.png")
    render_horses()
    render_forge_props()
    print("ALL PREVIEWS RENDERED!")
