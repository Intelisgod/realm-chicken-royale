import math
import os
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_DIR, "assets", "models")

TARGETS = [
    r"heroes_female\Medieval.glb",
    r"heroes_female\Witch.glb",
    r"heroes_female\Punk.glb",
    r"heroes_female\Adventurer.glb",
    r"heroes_female\Formal.glb",
    r"heroes_female\Soldier.glb",
    r"heroes_female\SciFi.glb",
    r"heroes_male\King.glb",
    r"heroes_male\Adventurer.glb",
    r"heroes_male\Punk.glb",
    r"heroes_male\Suit.glb",
    r"heroes_male\Swat.glb",
]


def key_pose(pbones, frame, bone_rots, root_loc=None):
    for bn, rot in bone_rots.items():
        if bn in pbones:
            pb = pbones[bn]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    if root_loc is not None and "Root" in pbones:
        pb = pbones["Root"]
        pb.location = Vector(root_loc)
        pb.keyframe_insert(data_path="location", frame=frame)


def bake_actions_for_glb(rel_path):
    full_path = os.path.join(MODELS_DIR, rel_path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=full_path)

    # Clean up any stray non-armature/non-mesh empty or floating preview artifact if present
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and obj.parent is None and obj.name.startswith("Icosphere"):
            bpy.data.objects.remove(obj, do_unlink=True)

    arm_obj = None
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            arm_obj = o
            break
    if arm_obj is None:
        raise RuntimeError(f"No armature found in {full_path}")

    # Normalize broken armature/mesh world offset or 180-deg flip (fixes heroes_male/Adventurer.glb)
    root_b = arm_obj.data.bones.get("Root")
    foot_l = arm_obj.data.bones.get("Foot.L")
    if root_b is not None:
        rw = arm_obj.matrix_world @ root_b.head_local
        needs_flip = foot_l is not None and (arm_obj.matrix_world @ foot_l.head_local).x < 0.0
        if abs(rw.z) > 0.25 or needs_flip:
            rot_m = Matrix.Rotation(math.pi, 4, "Y") if needs_flip else Matrix.Identity(4)
            m_local = (
                Matrix.Translation((0.0, 0.0, -0.00072))
                @ rot_m
                @ Matrix.Translation((0.0, -root_b.head_local.y, -root_b.head_local.z))
            )
            bpy.context.view_layer.objects.active = arm_obj
            bpy.ops.object.mode_set(mode="EDIT")
            for eb in arm_obj.data.edit_bones:
                eb.transform(m_local)
            bpy.ops.object.mode_set(mode="OBJECT")
            for mesh_obj in bpy.data.objects:
                if mesh_obj.type == "MESH" and mesh_obj.parent == arm_obj:
                    mesh_obj.data.transform(m_local)
                    mesh_obj.data.update()
            print(f"[FIXED OFFSET/FLIP] {rel_path}: rw={tuple(round(v, 3) for v in rw)}, flip={needs_flip}")

    # Clear any existing actions/NLA
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)

    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()

    def make_action(name, fps_len, fn):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        for pb in arm_obj.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
        for frame in range(0, fps_len + 1, 2):
            t = frame / float(fps_len)
            fn(arm_obj.pose.bones, t, frame)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, act)
        strip.action_frame_end = fps_len
        arm_obj.animation_data.action = None

    # Verified Quaternius bone axes:
    # UpperArm.L: -X drops arm down, -Z swings forward; LowerArm.L: -Z bends elbow forward
    # UpperArm.R: -X drops arm down, +Z swings forward; LowerArm.R: +Z bends elbow forward
    # UpperLeg: -X swings thigh forward, +X backward; LowerLeg: +X bends knee backward

    def anim_idle(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        key_pose(pb, f, {
            "Hips": (0, 0, 0),
            "Torso": (2.0 + s * 1.5, 0, 0),
            "Chest": (2.0 + c * 1.5, s * 2.0, 0),
            "Head": (-2.0 - s * 1.5, s * 4.0, 0),
            "UpperArm.L": (-70.0, 0, -2.0 - s * 2.5),
            "LowerArm.L": (0, 0, -28.0 - s * 3.0),
            "UpperArm.R": (-66.0, 0, 10.0 + s * 2.5),
            "LowerArm.R": (0, 0, 36.0 + s * 3.0),
            "UpperLeg.L": (-2.0, 0, 2.5),
            "LowerLeg.L": (5.0, 0, 0),
            "UpperLeg.R": (2.0, 0, -2.5),
            "LowerLeg.R": (5.0, 0, 0),
        })

    def anim_run(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_bend = max(6.0, 34.0 + c * 32.0)
        r_bend = max(6.0, 34.0 - c * 32.0)
        key_pose(pb, f, {
            "Hips": (6.0, -s * 8.0, s * 3.0),
            "Torso": (8.0, s * 6.0, 0),
            "Chest": (6.0, s * 10.0, 0),
            "Head": (-10.0, -s * 6.0, 0),
            "UpperArm.L": (-64.0, 0, s * 42.0 - 8.0),
            "LowerArm.L": (0, 0, -56.0),
            "UpperArm.R": (-64.0, 0, s * 42.0 + 8.0),
            "LowerArm.R": (0, 0, 56.0),
            "UpperLeg.L": (-36.0 * s, 0, 2.0),
            "LowerLeg.L": (l_bend, 0, 0),
            "UpperLeg.R": (36.0 * s, 0, -2.0),
            "LowerLeg.R": (r_bend, 0, 0),
        }, (0, 0, abs(c) * 0.0005))

    def anim_jump(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Torso": (8.0, 0, 0),
            "Chest": (4.0, 0, 0),
            "Head": (-8.0, 0, 0),
            "UpperArm.L": (-38.0 + s * 6.0, 0, -18.0),
            "LowerArm.L": (0, 0, -38.0),
            "UpperArm.R": (-38.0 - s * 6.0, 0, 18.0),
            "LowerArm.R": (0, 0, 38.0),
            "UpperLeg.L": (-34.0, 0, 5.0),
            "LowerLeg.L": (52.0, 0, 0),
            "UpperLeg.R": (-20.0, 0, -5.0),
            "LowerLeg.R": (34.0, 0, 0),
        })

    def anim_sit(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Torso": (6.0 + s * 2.0, 0, 0),
            "Chest": (4.0, 0, 0),
            "Head": (-6.0, 0, 0),
            "UpperArm.L": (-46.0, 0, -34.0),
            "LowerArm.L": (0, 0, -45.0),
            "UpperArm.R": (-46.0, 0, 34.0),
            "LowerArm.R": (0, 0, 45.0),
            "UpperLeg.L": (-66.0, 0, 18.0),
            "LowerLeg.L": (64.0, 0, 0),
            "UpperLeg.R": (-66.0, 0, -18.0),
            "LowerLeg.R": (64.0, 0, 0),
        })

    def anim_attack(pb, t, f):
        swing = math.sin(t * math.pi)
        key_pose(pb, f, {
            "Torso": (6.0, -14.0 * swing, 0),
            "Chest": (8.0, -18.0 * swing, 0),
            "Head": (-6.0, 12.0 * swing, 0),
            "UpperArm.L": (-60.0, 0, -24.0 * swing),
            "LowerArm.L": (0, 0, -36.0),
            "UpperArm.R": (-60.0 + 42.0 * swing, 0, 62.0 * swing),
            "LowerArm.R": (0, 0, 22.0 + 25.0 * (1.0 - swing)),
            "UpperLeg.L": (-14.0 * swing, 0, 4.0),
            "LowerLeg.L": (18.0 * swing, 0, 0),
            "UpperLeg.R": (12.0 * swing, 0, -4.0),
            "LowerLeg.R": (12.0 * swing, 0, 0),
        })

    def anim_dodge(pb, t, f):
        lean = math.sin(t * math.pi)
        key_pose(pb, f, {
            "Torso": (28.0 * lean, 0, 0),
            "Chest": (18.0 * lean, 0, 0),
            "Head": (-22.0 * lean, 0, 0),
            "UpperArm.L": (-54.0, 0, 28.0 * lean),
            "LowerArm.L": (0, 0, -48.0),
            "UpperArm.R": (-54.0, 0, -28.0 * lean),
            "LowerArm.R": (0, 0, 48.0),
            "UpperLeg.L": (-38.0 * lean, 0, 4.0),
            "LowerLeg.L": (46.0 * lean, 0, 0),
            "UpperLeg.R": (30.0 * lean, 0, -4.0),
            "LowerLeg.R": (34.0 * lean, 0, 0),
        })

    def anim_idle_rifle(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Hips": (0, -24.0, 0), "Torso": (4.0, -6.0, 0), "Chest": (4.0, -6.0, 0),
            "Head": (-4.0, 30.0, 0),
            "UpperArm.R": (-56.0, -18.0, 36.0 + s * 1.5), "LowerArm.R": (0, -32.0, 82.0),
            "UpperArm.L": (-52.0, 22.0, -48.0), "LowerArm.L": (0, 24.0, -78.0),
            "UpperLeg.L": (-4.0, 0, 3.0), "LowerLeg.L": (8.0, 0, 0),
            "UpperLeg.R": (4.0, 0, -3.0), "LowerLeg.R": (8.0, 0, 0),
        })

    def anim_run_rifle(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_bend = max(6.0, 34.0 + c * 32.0)
        r_bend = max(6.0, 34.0 - c * 32.0)
        key_pose(pb, f, {
            "Hips": (8.0, -18.0 - s * 4.0, s * 3.0), "Torso": (8.0, -4.0, 0), "Chest": (6.0, -6.0, 0),
            "Head": (-10.0, 24.0, 0),
            "UpperArm.R": (-58.0, -16.0, 42.0), "LowerArm.R": (0, -30.0, 86.0),
            "UpperArm.L": (-52.0, 24.0, -56.0), "LowerArm.L": (0, 24.0, -82.0),
            "UpperLeg.L": (-36.0 * s, 0, 2.0), "LowerLeg.L": (l_bend, 0, 0),
            "UpperLeg.R": (36.0 * s, 0, -2.0), "LowerLeg.R": (r_bend, 0, 0),
        }, (0, 0, abs(c) * 0.0005))

    def anim_attack_rifle(pb, t, f):
        kick = math.sin(min(1.0, t / 0.35) * math.pi) if t < 0.35 else 0.0
        key_pose(pb, f, {
            "Hips": (0, -26.0, 0), "Torso": (2.0 - 4.0 * kick, -6.0, 0), "Chest": (2.0 - 5.0 * kick, -6.0, 0),
            "Head": (-2.0 + 4.0 * kick, 32.0, 0),
            "UpperArm.R": (-50.0 - 8.0 * kick, -14.0, 46.0 + 10.0 * kick), "LowerArm.R": (0, -28.0, 76.0),
            "UpperArm.L": (-48.0 - 8.0 * kick, 18.0, -42.0), "LowerArm.L": (0, 20.0, -66.0),
            "UpperLeg.L": (-6.0, 0, 3.0), "LowerLeg.L": (12.0, 0, 0),
            "UpperLeg.R": (6.0, 0, -3.0), "LowerLeg.R": (10.0, 0, 0),
        })

    def anim_idle_bow(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Hips": (0, -32.0, 0), "Torso": (2.0, -6.0, 0), "Chest": (2.0, -6.0, 0),
            "Head": (-2.0, 38.0, 0),
            "UpperArm.L": (-36.0, 14.0, -48.0 - s * 2.0), "LowerArm.L": (0, 0, -24.0),
            "UpperArm.R": (-48.0, -18.0, 44.0), "LowerArm.R": (0, 0, 68.0),
            "UpperLeg.L": (-6.0, 0, 3.0), "LowerLeg.L": (10.0, 0, 0),
            "UpperLeg.R": (6.0, 0, -3.0), "LowerLeg.R": (10.0, 0, 0),
        })

    def anim_run_bow(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_bend = max(6.0, 34.0 + c * 32.0)
        r_bend = max(6.0, 34.0 - c * 32.0)
        key_pose(pb, f, {
            "Hips": (6.0, -s * 8.0, s * 3.0), "Torso": (8.0, s * 6.0, 0), "Chest": (6.0, s * 10.0, 0),
            "Head": (-10.0, -s * 6.0, 0),
            "UpperArm.L": (-56.0, 0, -34.0), "LowerArm.L": (0, 0, -42.0),
            "UpperArm.R": (-64.0, 0, s * 42.0 + 8.0), "LowerArm.R": (0, 0, 56.0),
            "UpperLeg.L": (-36.0 * s, 0, 2.0), "LowerLeg.L": (l_bend, 0, 0),
            "UpperLeg.R": (36.0 * s, 0, -2.0), "LowerLeg.R": (r_bend, 0, 0),
        }, (0, 0, abs(c) * 0.0005))

    def anim_attack_bow(pb, t, f):
        draw = (t / 0.50) if t < 0.50 else max(0.0, 1.0 - (t - 0.50) / 0.16)
        key_pose(pb, f, {
            "Hips": (0, -36.0, 0), "Torso": (0.0, -6.0, 0), "Chest": (0.0, -6.0, 0),
            "Head": (-2.0, 42.0, 0),
            "UpperArm.L": (-26.0, 10.0, -56.0), "LowerArm.L": (0, 0, -14.0),
            "UpperArm.R": (-28.0, -20.0 - 22.0 * draw, 32.0 - 38.0 * draw), "LowerArm.R": (0, 0, 74.0 + 34.0 * draw),
            "UpperLeg.L": (-8.0, 0, 3.0), "LowerLeg.L": (12.0, 0, 0),
            "UpperLeg.R": (8.0, 0, -3.0), "LowerLeg.R": (10.0, 0, 0),
        })

    def anim_idle_axe(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Hips": (0, 6.0, 0), "Torso": (4.0, 4.0, 0), "Chest": (4.0, 4.0, 0),
            "Head": (-4.0, -12.0, 0),
            "UpperArm.R": (-54.0, -14.0, 32.0 + s * 2.0), "LowerArm.R": (0, -18.0, 56.0),
            "UpperArm.L": (-56.0, 22.0, -44.0), "LowerArm.L": (0, 16.0, -68.0),
            "UpperLeg.L": (-5.0, 0, 3.0), "LowerLeg.L": (10.0, 0, 0),
            "UpperLeg.R": (5.0, 0, -3.0), "LowerLeg.R": (10.0, 0, 0),
        })

    def anim_run_axe(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_bend = max(6.0, 34.0 + c * 32.0)
        r_bend = max(6.0, 34.0 - c * 32.0)
        key_pose(pb, f, {
            "Hips": (8.0, -s * 4.0, s * 3.0), "Torso": (8.0, 4.0, 0), "Chest": (6.0, 4.0, 0),
            "Head": (-10.0, -8.0, 0),
            "UpperArm.R": (-56.0, -14.0, 36.0), "LowerArm.R": (0, -18.0, 60.0),
            "UpperArm.L": (-56.0, 22.0, -46.0), "LowerArm.L": (0, 16.0, -70.0),
            "UpperLeg.L": (-36.0 * s, 0, 2.0), "LowerLeg.L": (l_bend, 0, 0),
            "UpperLeg.R": (36.0 * s, 0, -2.0), "LowerLeg.R": (r_bend, 0, 0),
        }, (0, 0, abs(c) * 0.0005))

    def anim_attack_axe(pb, t, f):
        swing = math.sin(t * math.pi)
        key_pose(pb, f, {
            "Torso": (6.0, -18.0 * swing, 0), "Chest": (8.0, -20.0 * swing, 0), "Head": (-6.0, 18.0 * swing, 0),
            "UpperArm.L": (-52.0, 20.0, -48.0), "LowerArm.L": (0, 14.0, -64.0),
            "UpperArm.R": (-56.0 + 44.0 * swing, -12.0, 64.0 * swing), "LowerArm.R": (0, -12.0, 32.0 + 26.0 * (1.0 - swing)),
            "UpperLeg.L": (-14.0 * swing, 0, 4.0), "LowerLeg.L": (18.0 * swing, 0, 0),
            "UpperLeg.R": (12.0 * swing, 0, -4.0), "LowerLeg.R": (12.0 * swing, 0, 0),
        })

    def anim_idle_staff(pb, t, f):
        s = math.sin(t * math.tau)
        key_pose(pb, f, {
            "Torso": (2.0 + s * 1.5, 0, 0), "Chest": (2.0, 0, 0), "Head": (-2.0, 0, 0),
            "UpperArm.R": (-62.0, 0, 24.0 + s * 2.0), "LowerArm.R": (0, 0, 48.0),
            "UpperArm.L": (-56.0, 0, -28.0 - s * 3.0), "LowerArm.L": (0, 0, -46.0),
            "UpperLeg.L": (-2.0, 0, 2.5), "LowerLeg.L": (5.0, 0, 0),
            "UpperLeg.R": (2.0, 0, -2.5), "LowerLeg.R": (5.0, 0, 0),
        })

    def anim_run_staff(pb, t, f):
        s = math.sin(t * math.tau)
        c = math.cos(t * math.tau)
        l_bend = max(6.0, 34.0 + c * 32.0)
        r_bend = max(6.0, 34.0 - c * 32.0)
        key_pose(pb, f, {
            "Hips": (6.0, -s * 8.0, s * 3.0), "Torso": (8.0, s * 6.0, 0), "Chest": (6.0, s * 10.0, 0),
            "Head": (-10.0, -s * 6.0, 0),
            "UpperArm.L": (-64.0, 0, s * 42.0 - 8.0), "LowerArm.L": (0, 0, -56.0),
            "UpperArm.R": (-60.0, 0, 28.0), "LowerArm.R": (0, 0, 52.0),
            "UpperLeg.L": (-36.0 * s, 0, 2.0), "LowerLeg.L": (l_bend, 0, 0),
            "UpperLeg.R": (36.0 * s, 0, -2.0), "LowerLeg.R": (r_bend, 0, 0),
        }, (0, 0, abs(c) * 0.0005))

    def anim_attack_staff(pb, t, f):
        swing = math.sin(t * math.pi)
        key_pose(pb, f, {
            "Torso": (4.0, -12.0 * swing, 0), "Chest": (6.0, -14.0 * swing, 0), "Head": (-6.0, 10.0 * swing, 0),
            "UpperArm.L": (-56.0, 0, -34.0 * swing), "LowerArm.L": (0, 0, -48.0),
            "UpperArm.R": (-56.0 + 30.0 * swing, 0, 54.0 * swing), "LowerArm.R": (0, 0, 30.0),
            "UpperLeg.L": (-14.0 * swing, 0, 4.0), "LowerLeg.L": (18.0 * swing, 0, 0),
            "UpperLeg.R": (12.0 * swing, 0, -4.0), "LowerLeg.R": (12.0 * swing, 0, 0),
        })

    make_action("Idle", 36, anim_idle)
    make_action("Running_A", 24, anim_run)
    make_action("Jump_Idle", 20, anim_jump)
    make_action("Sit_Chair_Idle", 20, anim_sit)
    make_action("Attack", 16, anim_attack)
    make_action("Dodge_Forward", 18, anim_dodge)
    make_action("Idle_Rifle", 36, anim_idle_rifle)
    make_action("Run_Rifle", 24, anim_run_rifle)
    make_action("Attack_Rifle", 16, anim_attack_rifle)
    make_action("Idle_Bow", 36, anim_idle_bow)
    make_action("Run_Bow", 24, anim_run_bow)
    make_action("Attack_Bow", 18, anim_attack_bow)
    make_action("Idle_Axe", 36, anim_idle_axe)
    make_action("Run_Axe", 24, anim_run_axe)
    make_action("Attack_Axe", 18, anim_attack_axe)
    make_action("Idle_Staff", 36, anim_idle_staff)
    make_action("Run_Staff", 24, anim_run_staff)
    make_action("Attack_Staff", 16, anim_attack_staff)

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.export_scene.gltf(
        filepath=full_path,
        export_format="GLB",
        export_animations=True,
    )
    print(f"Baked 6 anims into: {rel_path} ({os.path.getsize(full_path)} bytes)")


if __name__ == "__main__":
    for rel in TARGETS:
        bake_actions_for_glb(rel)
    print("ALL 12 QUATERNIUS HUMANOIDS ANIMATED!")
