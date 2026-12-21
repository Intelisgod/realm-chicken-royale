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
BLEND_PATH = os.path.abspath(os.path.join(PROJECT_DIR, "..", "blender_source", "chicken_royal.blend"))
OUT_PNG = r"C:\Users\intel\.gemini\antigravity\brain\c540afdb-8364-49d3-93f1-c9127a4e46bc\scratch\chicken_derpy_preview.png"
os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    # Clean sky world
    if scene.world is None:
        scene.world = bpy.data.worlds.new("PreviewWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.16, 0.24, 0.36, 1.0)
        bg.inputs[1].default_value = 1.2

    # Ground disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1.2, depth=0.06, location=(0, 0, -0.03))
    floor = bpy.context.active_object
    fmat = bpy.data.materials.new("PreviewFloor")
    fmat.use_nodes = True
    fmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.34, 0.22, 1.0)
    floor.data.materials.append(fmat)

    # 3-Point studio lighting
    def add_light(name, ltype, loc, rot_deg, energy, size=1.5):
        ldata = bpy.data.lights.new(name=name, type=ltype)
        ldata.energy = energy
        if ltype == "AREA":
            ldata.size = size
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lobj)

    add_light("Key", "AREA", (-1.5, -2.4, 2.5), (58, 0, -32), 180.0, 2.0)
    add_light("Fill", "AREA", (2.2, -1.6, 1.6), (65, 0, 52), 75.0, 2.5)
    add_light("Rim", "AREA", (0.2, 2.2, 2.2), (118, 0, 180), 120.0, 1.5)

    # 3/4 Front Camera focused on the derpy face & full body
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = Vector((-0.85, -2.05, 1.05))
    target = Vector((0.0, -0.15, 0.72))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 768
    scene.render.resolution_y = 768
    scene.render.filepath = OUT_PNG
    scene.render.image_settings.file_format = "PNG"

    bpy.ops.render.render(write_still=True)
    print("RENDERED PREVIEW:", OUT_PNG)


if __name__ == "__main__":
    main()
