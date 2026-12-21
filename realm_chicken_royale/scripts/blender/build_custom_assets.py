import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils
PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"
os.makedirs(OUT_DIR, exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, base_color, roughness=0.45, metallic=0.0, emission_color=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def shade_smooth_obj(obj):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def assign_mat(obj, mat):
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def add_sphere(name, loc, scale, mat, segs=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    shade_smooth_obj(obj)
    assign_mat(obj, mat)
    return obj


def add_cone(name, loc, rot_deg, r1, r2, depth, mat, verts=16):
    bpy.ops.mesh.primitive_cone_add(
        vertices=verts,
        radius1=r1,
        radius2=r2,
        depth=depth,
        location=loc,
        rotation=tuple(math.radians(a) for a in rot_deg),
    )
    obj = bpy.context.active_object
    obj.name = name
    shade_smooth_obj(obj)
    assign_mat(obj, mat)
    return obj


def add_cyl(name, loc, rot_deg, r, depth, mat, verts=20):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts,
        radius=r,
        depth=depth,
        location=loc,
        rotation=tuple(math.radians(a) for a in rot_deg),
    )
    obj = bpy.context.active_object
    obj.name = name
    shade_smooth_obj(obj)
    assign_mat(obj, mat)
    return obj


def add_box(name, loc, scale, rot_deg, mat, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=loc,
        rotation=tuple(math.radians(a) for a in rot_deg),
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new(name="Bevel", type="BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    shade_smooth_obj(obj)
    assign_mat(obj, mat)
    return obj


def export_glb(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_animations=True,
    )
    print(f"Exported: {path} ({os.path.getsize(path)} bytes)")


def join_with_bone(parts, arm_obj, bone_name, out_name):
    if not parts:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    mesh_obj = bpy.context.active_object
    mesh_obj.name = out_name
    vg = mesh_obj.vertex_groups.new(name=bone_name)
    verts = [v.index for v in mesh_obj.data.vertices]
    vg.add(verts, 1.0, "REPLACE")
    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mesh_obj.parent = arm_obj
    return mesh_obj


def make_packed_image_mat(name, width, height, pixel_fn, roughness=0.5, double_sided=False):
    import tempfile
    img = bpy.data.images.new(name + "_Img", width=width, height=height, alpha=False)
    pixels = [0.0] * (width * height * 4)
    for py in range(height):
        v = py / float(max(1, height - 1))
        for px in range(width):
            u = px / float(max(1, width - 1))
            r, g, b = pixel_fn(u, v)
            idx = (py * width + px) * 4
            pixels[idx] = r
            pixels[idx + 1] = g
            pixels[idx + 2] = b
            pixels[idx + 3] = 1.0
    img.pixels.foreach_set(pixels)
    tmp_path = os.path.join(tempfile.gettempdir(), f"{name}_packed.png")
    img.filepath_raw = tmp_path
    img.file_format = "PNG"
    img.save()
    img.pack()

    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
    if double_sided:
        mat.use_backface_culling = False
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def create_egg_body_mesh(name, mat):
    bm = bmesh.new()
    segs = 36
    rings = 26
    verts_grid = []

    for r_idx in range(rings + 1):
        # phi from -pi/2 (bottom) to +pi/2 (top)
        frac = r_idx / float(rings)
        phi = (frac - 0.5) * math.pi
        sin_p = math.sin(phi)
        cos_p = math.cos(phi)
        t = (sin_p + 1.0) * 0.5  # 0 at bottom, 1 at top

        # Chubby Realm Royale pear/gumdrop taper: plump lower belly, cute rounded head dome
        egg_taper = 1.06 - 0.20 * t - 0.12 * (t * t)
        rx = 0.415 * cos_p * egg_taper
        ry = 0.395 * cos_p * egg_taper
        z = 0.14 + t * 0.99
        y_shift = -0.025 * math.sin(t * math.pi)

        row = []
        for s_idx in range(segs + 1):
            ang = (s_idx / float(segs)) * math.tau
            x = math.cos(ang) * rx
            y = math.sin(ang) * ry + y_shift
            # Slight plump chest protrusion on -Y around mid-belly
            if math.sin(ang) < 0.0:
                y += math.sin(ang) * 0.035 * math.sin(t * math.pi)
            v = bm.verts.new((x, y, z))
            row.append(v)
        verts_grid.append((t, row))

    bm.verts.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for r_idx in range(rings):
        t0, row0 = verts_grid[r_idx]
        t1, row1 = verts_grid[r_idx + 1]
        for s_idx in range(segs):
            u0 = s_idx / float(segs)
            u1 = (s_idx + 1) / float(segs)
            v00 = row0[s_idx]
            v10 = row0[s_idx + 1]
            v11 = row1[s_idx + 1]
            v01 = row1[s_idx]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            uvs = [(u0, t0), (u1, t0), (u1, t1), (u0, t1)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def create_rounded_beak_half(name, loc, scale_xyz, rot_deg, mat, is_upper=True):
    bm = bmesh.new()
    segs = 24
    rings = 14
    grid = []
    for r in range(rings + 1):
        # v from 0 (rim) to pi/2 (dome tip)
        phi = (r / float(rings)) * (math.pi * 0.5)
        cp = math.cos(phi)
        sp = math.sin(phi)
        row = []
        for s in range(segs + 1):
            ang = (s / float(segs)) * math.tau
            x = math.cos(ang) * cp * scale_xyz[0]
            y = math.sin(ang) * cp * scale_xyz[1]
            z = (sp if is_upper else -sp) * scale_xyz[2]
            # Smooth bird-bill arch forward (-Y)
            if y < 0.0:
                y *= 1.25
                z += (-0.015 if is_upper else 0.012) * (-y / max(0.01, scale_xyz[1]))
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for r in range(rings):
        for s in range(segs):
            v00 = grid[r][s]
            v10 = grid[r][s + 1]
            v11 = grid[r + 1][s + 1]
            v01 = grid[r + 1][s]
            verts = (v00, v10, v11, v01) if is_upper else (v01, v11, v10, v00)
            try:
                f = bm.faces.new(verts)
                f.smooth = True
            except ValueError:
                pass

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.materials.append(mat)
    mod = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    mod.thickness = 0.016
    mod.offset = -1.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def create_wavy_flag(name, width, height, mat):
    bm = bmesh.new()
    nx, nz = 18, 12
    grid = []
    for iz in range(nz + 1):
        v = iz / float(nz)
        row = []
        for ix in range(nx + 1):
            u = ix / float(nx)
            x = u * width
            z = (v - 0.5) * height
            # Gentle fabric wave rippling away from pole (u=0 anchored)
            y = math.sin(u * math.pi * 2.2 + v * 1.4) * 0.045 * u
            z += math.sin(u * math.pi * 1.3) * 0.025 * u
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for iz in range(nz):
        for ix in range(nx):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True
            uvs = [
                (ix / float(nx), iz / float(nz)),
                ((ix + 1) / float(nx), iz / float(nz)),
                ((ix + 1) / float(nx), (iz + 1) / float(nz)),
                (ix / float(nx), (iz + 1) / float(nz)),
            ]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)

    mod = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    mod.thickness = 0.010
    mod.offset = 0.0
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def build_chicken():
    reset_scene()

    def blue_grad_px(u, v):
        # Deep cobalt belly bottom -> vibrant Realm Royale sky-blue -> bright cyan upper dome
        if v < 0.45:
            t = v / 0.45
            r, g, b = 0.04 + 0.06 * t, 0.17 + 0.35 * t, 0.56 + 0.35 * t
        else:
            t = (v - 0.45) / 0.55
            r, g, b = 0.10 + 0.22 * t, 0.52 + 0.28 * t, 0.91 + 0.08 * t

        # Subtle stylized downy feather scallop shading
        scallop = 0.5 + 0.5 * math.sin(u * math.tau * 18.0 + (1.0 if int(v * 20.0) % 2 else 0.0) * math.pi) * math.sin(v * math.pi * 16.0)
        r = min(1.0, r * (0.94 + 0.10 * scallop))
        g = min(1.0, g * (0.95 + 0.09 * scallop))
        b = min(1.0, b * (0.97 + 0.05 * scallop))

        # Front -Y is at u = 0.75: soft bright sky-aqua plush belly patch
        du_front = min(abs(u - 0.75), 1.0 - abs(u - 0.75))
        belly_d = (du_front / 0.145) ** 2 + ((v - 0.42) / 0.24) ** 2
        if belly_d < 1.8:
            bw = math.exp(-belly_d * 1.45) * 0.48
            r = r * (1.0 - bw) + 0.58 * bw
            g = g * (1.0 - bw) + 0.90 * bw
            b = b * (1.0 - bw) + 0.99 * bw

        # Cute rosy coral-pink blushing cheeks under both eyes (front -Y left & right)
        for cu in (0.675, 0.825):
            du_c = min(abs(u - cu), 1.0 - abs(u - cu))
            cd = (du_c / 0.042) ** 2 + ((v - 0.65) / 0.055) ** 2
            if cd < 2.2:
                cw = math.exp(-cd * 1.35) * 0.44
                r = r * (1.0 - cw) + 0.99 * cw
                g = g * (1.0 - cw) + 0.46 * cw
                b = b * (1.0 - cw) + 0.58 * cw

        return (r, g, b)

    def flag_doodle_px(u, v):
        # Off-white cloth base with subtle weave
        weave = 0.94 - 0.03 * abs(math.sin(u * 45.0) * math.cos(v * 45.0))
        r, g, b = weave, weave * 0.98, weave * 0.94

        # Hand-drawn dark charcoal chicken doodle centered around (0.50, 0.50)
        ink = False
        # Body oval loop
        dx = (u - 0.50) / 0.20
        dy = (v - 0.46) / 0.26
        dist_oval = math.sqrt(dx * dx + dy * dy)
        if 0.87 <= dist_oval <= 1.03:
            ink = True
        # Little comb bumps on top
        for cx, cy, cr in [(0.45, 0.74, 0.045), (0.52, 0.75, 0.048), (0.58, 0.72, 0.040)]:
            d = math.hypot(u - cx, v - cy)
            if 0.025 <= d <= cr:
                ink = True
        # X-eye on left side of doodle head
        ex, ey = 0.42, 0.56
        if abs(u - ex) < 0.055 and abs(v - ey) < 0.055:
            if abs((u - ex) - (v - ey)) < 0.015 or abs((u - ex) + (v - ey)) < 0.015:
                ink = True
        # Little open beak jutting left
        if 0.23 <= u <= 0.33 and abs(v - (0.50 + (0.33 - u) * 0.25)) < 0.015:
            ink = True
        if 0.24 <= u <= 0.33 and abs(v - (0.48 - (0.33 - u) * 0.25)) < 0.015:
            ink = True
        # Little wing squiggle on right side
        wd = math.hypot((u - 0.62) / 0.10, (v - 0.48) / 0.14)
        if 0.82 <= wd <= 1.05 and u > 0.58:
            ink = True
        # Two tiny stick legs
        if (abs(u - 0.45) < 0.014 or abs(u - 0.56) < 0.014) and 0.14 <= v <= 0.24:
            ink = True

        if ink:
            return (0.14, 0.13, 0.16)
        return (r, g, b)

    m_blue_grad = make_packed_image_mat("Chicken_BlueGrad", 256, 256, blue_grad_px, roughness=0.52)
    m_blue_mid = make_mat("Chicken_BlueMid", (0.10, 0.50, 0.90), roughness=0.52)
    m_blue_tip = make_mat("Chicken_BlueLight", (0.26, 0.76, 0.98), roughness=0.48)
    m_comb = make_mat("Chicken_CombMagenta", (0.60, 0.04, 0.24), roughness=0.36)
    m_eyelid = make_mat("Chicken_EyelidPink", (0.72, 0.06, 0.22), roughness=0.34)
    m_eye_crease = make_mat("Chicken_EyeCrease", (0.14, 0.02, 0.06), roughness=0.35)
    m_sclera = make_mat("Chicken_EyeWhite", (0.99, 0.98, 0.96), roughness=0.12)
    m_iris = make_mat("Chicken_EyeIris", (0.08, 0.46, 0.96), roughness=0.14)
    m_pupil = make_mat("Chicken_Pupil", (0.03, 0.02, 0.03), roughness=0.06)
    m_sparkle = make_mat("Chicken_EyeSparkle", (1.0, 1.0, 1.0), roughness=0.05, emission_color=(1.0, 1.0, 1.0), emission_strength=0.9)
    m_beak = make_mat("Chicken_BeakGold", (0.96, 0.48, 0.04), roughness=0.30)
    m_mouth = make_mat("Chicken_MouthDark", (0.12, 0.015, 0.02), roughness=0.60)
    m_tongue = make_mat("Chicken_Tongue", (0.80, 0.22, 0.30), roughness=0.36)
    m_wattle = make_mat("Chicken_Wattle", (0.78, 0.08, 0.26), roughness=0.34)
    m_crown_gold = make_mat("Chicken_CrownGold", (0.98, 0.78, 0.20), roughness=0.22, metallic=0.88)
    m_crown_gem = make_mat("Chicken_CrownGem", (0.24, 0.88, 1.0), roughness=0.08, metallic=0.10, emission_color=(0.24, 0.86, 1.0), emission_strength=2.2)
    m_sweat = make_mat("Chicken_SweatDrop", (0.30, 0.86, 1.0), roughness=0.06, emission_color=(0.24, 0.78, 1.0), emission_strength=0.45)
    m_wood = make_mat("Flag_Wood", (0.34, 0.18, 0.08), roughness=0.68)
    m_flag = make_packed_image_mat("Surrender_Flag", 256, 256, flag_doodle_px, roughness=0.72, double_sided=True)

    # Armature (Z-up in Blender -> Y-up in Godot, -Y faces +Z forward in Godot)
    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    arm_obj = bpy.context.active_object
    arm_obj.name = "ChickenArmature"
    arm = arm_obj.data
    eb = arm.edit_bones
    root = eb[0]
    root.name = "Root"
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.25)

    def add_bone(name, head, tail, parent):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        b.parent = parent
        return b

    b_body = add_bone("Body", (0, 0, 0.16), (0, -0.02, 0.95), root)
    b_head = add_bone("Head", (0, -0.02, 0.95), (0, -0.04, 1.22), b_body)
    b_wing_l = add_bone("Wing_L", (-0.34, -0.03, 0.56), (-0.62, -0.03, 0.82), b_body)
    b_wing_r = add_bone("Wing_R", (0.34, -0.03, 0.56), (0.62, -0.03, 0.82), b_body)
    b_tail = add_bone("Tail", (0, 0.34, 0.34), (0, 0.56, 0.52), b_body)
    b_leg_l = add_bone("Leg_L", (-0.17, -0.04, 0.22), (-0.17, -0.04, 0.02), root)
    b_leg_r = add_bone("Leg_R", (0.17, -0.04, 0.22), (0.17, -0.04, 0.02), root)

    bpy.ops.object.mode_set(mode="OBJECT")

    # 1. Seamless Chubby Egg Body + Heavy-Lidded Panicked Eyes + Rounded Screaming O-Beak + Comb
    body_obj = create_egg_body_mesh("C_EggBody", m_blue_grad)

    # Upper & lower rounded beaks hinged WIDE OPEN forming screaming "O" mouth (protruding cleanly past -0.42 chest!)
    beak_top = create_rounded_beak_half("C_BeakTop", (0, -0.418, 0.755), (0.145, 0.140, 0.072), (-18, 0, 0), m_beak, is_upper=True)
    beak_bot = create_rounded_beak_half("C_BeakBot", (0, -0.418, 0.705), (0.138, 0.142, 0.082), (18, 0, 0), m_beak, is_upper=False)

    face_parts = [
        body_obj,
        beak_top,
        beak_bot,
        # Deep dark hollow screaming mouth interior + recessed tongue
        add_sphere("C_MouthInner", (0, -0.405, 0.730), (0.112, 0.095, 0.072), m_mouth, 18, 12),
        add_sphere("C_TongueInner", (0, -0.435, 0.692), (0.058, 0.052, 0.022), m_tongue, 14, 10),

        # Viewer's Left Eye (-X): big sparkling worried anime eye under slanted magenta eyelid
        add_sphere("C_EyeBall_L", (-0.138, -0.318, 0.885), (0.076, 0.066, 0.072), m_sclera, 18, 14),
        add_sphere("C_Iris_L", (-0.141, -0.369, 0.881), (0.044, 0.022, 0.046), m_iris, 16, 12),
        add_sphere("C_Pupil_L", (-0.142, -0.383, 0.880), (0.025, 0.016, 0.027), m_pupil, 14, 10),
        add_sphere("C_EyeCatch1_L", (-0.158, -0.391, 0.896), (0.014, 0.010, 0.014), m_sparkle, 10, 8),
        add_sphere("C_EyeCatch2_L", (-0.128, -0.391, 0.868), (0.008, 0.008, 0.008), m_sparkle, 10, 8),
        add_sphere("C_EyelidTop_L", (-0.138, -0.322, 0.920), (0.088, 0.074, 0.056), m_eyelid, 18, 12),
        add_sphere("C_EyeBagBot_L", (-0.138, -0.324, 0.828), (0.080, 0.062, 0.024), m_eyelid, 16, 10),

        # Viewer's Right Eye (+X): iconic squinted-shut thick magenta eyelid ball with dark crease slit!
        add_sphere("C_EyelidPuff_R", (0.140, -0.322, 0.885), (0.086, 0.072, 0.080), m_eyelid, 20, 14),
        add_box("C_EyeSquintSlit_R", (0.142, -0.386, 0.880), (0.105, 0.026, 0.018), (0, -14, 10), m_eye_crease, 0.006),
        add_sphere("C_EyePeek_R", (0.140, -0.382, 0.872), (0.036, 0.018, 0.012), m_sclera, 12, 8),

        # Cute cartoon cyan teardrop sweat drop sliding down right temple cheek!
        add_sphere("C_SweatBall", (0.258, -0.275, 0.840), (0.024, 0.020, 0.032), m_sweat, 12, 10),
        add_cone("C_SweatTip", (0.256, -0.275, 0.876), (0, -6, 0), 0.021, 0.003, 0.044, m_sweat, 12),

        # Cute twin coral-red wattles under lower beak + fluffy chest feather tufts!
        add_sphere("C_Wattle_L", (-0.062, -0.436, 0.606), (0.040, 0.036, 0.054), m_wattle, 14, 10),
        add_sphere("C_Wattle_R", (0.062, -0.436, 0.606), (0.040, 0.036, 0.054), m_wattle, 14, 10),
        add_sphere("C_ChestTuftC", (0.0, -0.412, 0.515), (0.072, 0.048, 0.064), m_blue_tip, 14, 10),
        add_sphere("C_ChestTuftL", (-0.082, -0.398, 0.530), (0.054, 0.042, 0.050), m_blue_tip, 12, 10),
        add_sphere("C_ChestTuftR", (0.082, -0.398, 0.530), (0.054, 0.042, 0.050), m_blue_tip, 12, 10),

        # Compact 3-Lobe Magenta Comb snugly on top of the egg head
        add_sphere("C_Comb1", (-0.015, -0.09, 1.135), (0.054, 0.056, 0.076), m_comb, 16, 12),
        add_sphere("C_Comb2", (-0.010, -0.02, 1.158), (0.058, 0.064, 0.088), m_comb, 16, 12),
        add_sphere("C_Comb3", (-0.015, 0.05, 1.125), (0.050, 0.054, 0.070), m_comb, 16, 12),
    ]

    # Cute jaunty golden mini Royal Crown perched on right crown side!
    from mathutils import Matrix as _Mat
    cr_c = Vector((0.115, -0.045, 1.115))
    cr_rot = Euler((math.radians(8.0), math.radians(24.0), math.radians(-10.0)), "XYZ").to_matrix()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.082, minor_radius=0.016, location=cr_c)
    cr_band = bpy.context.active_object
    cr_band.name = "C_MiniCrownBand"
    cr_band.rotation_euler = cr_rot.to_euler()
    shade_smooth_obj(cr_band)
    assign_mat(cr_band, m_crown_gold)
    face_parts.append(cr_band)
    for ci in range(5):
        cang = (ci / 5.0) * math.tau - math.pi * 0.5
        sp_local = Vector((math.cos(cang) * 0.080, math.sin(cang) * 0.080, 0.048))
        sp_pos = cr_c + cr_rot @ sp_local
        sp_obj = add_cone(f"C_CrownSpire_{ci}", sp_pos, (8.0, 24.0, -10.0), 0.024, 0.004, 0.078, m_crown_gold, 8)
        face_parts.append(sp_obj)
        tip_pos = cr_c + cr_rot @ Vector((math.cos(cang) * 0.080, math.sin(cang) * 0.080, 0.088))
        face_parts.append(add_sphere(f"C_CrownPearl_{ci}", tip_pos, (0.012, 0.012, 0.012), m_crown_gold, 10, 8))
    gem_pos = cr_c + cr_rot @ Vector((0.0, -0.092, 0.012))
    face_parts.append(add_sphere("C_CrownFrontGem", gem_pos, (0.020, 0.014, 0.024), m_crown_gem, 12, 10))
    join_with_bone(face_parts, arm_obj, "Body", "ChickenBodyMesh")

    # 2. Left Wing (-X, viewer's left): Raised 3-Finger Blue Wing + Wooden Surrender Flag!
    from mathutils import Matrix
    pole_tilt = -8.0
    pole_center = Vector((-0.53, -0.15, 0.88))
    pole_rot = Matrix.Rotation(math.radians(pole_tilt), 3, "Y")

    def along_pole(dz):
        return pole_center + pole_rot @ Vector((0.0, 0.0, dz))

    flag_cloth = create_wavy_flag("C_SurrenderFlagCloth", 0.46, 0.35, m_flag)
    flag_cloth.location = along_pole(0.42)
    flag_cloth.rotation_euler = (0.0, math.radians(pole_tilt), math.radians(-5))

    wing_l = [
        add_sphere("C_WingL_Palm", (-0.43, -0.04, 0.68), (0.11, 0.09, 0.17), m_blue_mid, 18, 14),
        add_sphere("C_WingL_Fing1", (-0.52, -0.05, 0.85), (0.055, 0.055, 0.14), m_blue_tip, 14, 10),
        add_sphere("C_WingL_Fing2", (-0.57, -0.02, 0.78), (0.055, 0.055, 0.13), m_blue_tip, 14, 10),
        add_sphere("C_WingL_Fing3", (-0.59, 0.01, 0.70), (0.052, 0.052, 0.11), m_blue_mid, 14, 10),
        # Wooden Pole gripped in left wing + exact rotated rope bands + finial knob + wavy chicken-doodle flag!
        add_cyl("C_FlagPole", pole_center, (0, pole_tilt, 0), 0.023, 1.32, m_wood, 12),
        add_sphere("C_FlagKnob", along_pole(0.67), (0.032, 0.032, 0.032), m_wood, 12, 10),
        add_cyl("C_FlagRope1", along_pole(0.25), (0, pole_tilt, 0), 0.029, 0.034, m_comb, 12),
        add_cyl("C_FlagRope2", along_pole(0.58), (0, pole_tilt, 0), 0.029, 0.034, m_comb, 12),
        flag_cloth,
    ]
    join_with_bone(wing_l, arm_obj, "Wing_L", "ChickenWingLMesh")

    # 3. Right Wing (+X, viewer's right): Raised 3-Finger Blue Wing flaring in panic!
    wing_r = [
        add_sphere("C_WingR_Palm", (0.42, -0.03, 0.66), (0.11, 0.09, 0.16), m_blue_mid, 18, 14),
        add_sphere("C_WingR_Fing1", (0.49, -0.04, 0.83), (0.055, 0.055, 0.13), m_blue_tip, 14, 10),
        add_sphere("C_WingR_Fing2", (0.55, -0.01, 0.76), (0.055, 0.055, 0.12), m_blue_tip, 14, 10),
        add_sphere("C_WingR_Fing3", (0.57, 0.02, 0.68), (0.052, 0.052, 0.10), m_blue_mid, 14, 10),
    ]
    join_with_bone(wing_r, arm_obj, "Wing_R", "ChickenWingRMesh")

    # 4. Short Sky-Blue Tail Tuft
    tail_parts = [
        add_sphere("C_Tail1", (0.0, 0.42, 0.42), (0.075, 0.14, 0.07), m_blue_mid, 14, 10),
        add_sphere("C_Tail2", (-0.07, 0.40, 0.46), (0.055, 0.12, 0.055), m_blue_tip, 12, 8),
        add_sphere("C_Tail3", (0.07, 0.40, 0.46), (0.055, 0.12, 0.055), m_blue_tip, 12, 8),
    ]
    join_with_bone(tail_parts, arm_obj, "Tail", "ChickenTailMesh")

    # 5. Tiny Stubby Orange Claw Feet emerging under the plump blue belly
    for side, sx, bname in [("L", -0.17, "Leg_L"), ("R", 0.17, "Leg_R")]:
        toe_yaw = 18.0 if sx < 0 else -18.0
        leg_parts = [
            add_cyl(f"C_StubLeg_{side}", (sx, -0.04, 0.11), (0, 0, 0), 0.036, 0.16, m_beak, 12),
            add_cone(f"C_ClawMid_{side}", (sx, -0.11, 0.028), (90, 0, toe_yaw), 0.034, 0.010, 0.13, m_beak, 10),
            add_cone(f"C_ClawIn_{side}", (sx + (0.045 if sx < 0 else -0.045), -0.09, 0.028), (90, 0, (-34 if sx < 0 else 34) + toe_yaw), 0.028, 0.008, 0.11, m_beak, 10),
            add_cone(f"C_ClawOut_{side}", (sx - (0.045 if sx < 0 else -0.045), -0.09, 0.028), (90, 0, (34 if sx < 0 else -34) + toe_yaw), 0.028, 0.008, 0.11, m_beak, 10),
            add_cone(f"C_ClawBack_{side}", (sx, 0.03, 0.028), (-90, 0, toe_yaw), 0.024, 0.008, 0.07, m_beak, 8),
        ]
        join_with_bone(leg_parts, arm_obj, bname, f"ChickenLeg{side}Mesh")

    # Pose bones & 3 NLA-backed Actions: Idle, Run, Jump
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    arm_obj.animation_data_create()

    def make_action(name, fps_len, key_fn):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        arm_obj.animation_data.action = act
        for pb in arm_obj.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
        for frame in range(0, fps_len + 1, 2):
            t = frame / float(fps_len)
            key_fn(arm_obj.pose.bones, t, frame)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, 0, act)
        strip.action_frame_end = fps_len
        arm_obj.animation_data.action = None

    def key_bones(pbones, frame, bone_rots, bone_locs=None):
        for bn, rot in bone_rots.items():
            pb = pbones[bn]
            pb.rotation_euler = Euler(tuple(math.radians(a) for a in rot), "XYZ")
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if bone_locs:
            for bn, loc in bone_locs.items():
                pb = pbones[bn]
                pb.location = Vector(loc)
                pb.keyframe_insert(data_path="location", frame=frame)

    def anim_idle(pb, t, f):
        s = math.sin(t * math.tau)
        twitch = math.sin(t * math.tau * 2.0)
        key_bones(pb, f, {
            "Body": (s * 4.0, 0, twitch * 4.5),
            "Wing_L": (0, twitch * 10.0, s * 6.0),
            "Wing_R": (0, -twitch * 12.0, -s * 6.0),
            "Tail": (-s * 8.0, 0, 0),
        }, {"Body": (0, 0, abs(s) * 0.025)})

    def anim_run(pb, t, f):
        s = math.sin(t * math.tau * 2.0)
        flap = math.sin(t * math.tau * 4.0)
        key_bones(pb, f, {
            "Body": (16.0 + abs(s) * 5.0, s * 7.0, s * 10.0),
            "Wing_L": (0, flap * 26.0, s * 8.0),
            "Wing_R": (0, -flap * 32.0, -s * 8.0),
            "Leg_L": (s * 48.0, 0, 0),
            "Leg_R": (-s * 48.0, 0, 0),
            "Tail": (flap * 14.0, s * 10.0, 0),
        }, {"Body": (0, 0, abs(s) * 0.065)})

    def anim_jump(pb, t, f):
        flap = math.sin(t * math.tau * 4.0)
        key_bones(pb, f, {
            "Body": (-12.0, 0, flap * 7.0),
            "Wing_L": (0, 18.0 + flap * 28.0, 0),
            "Wing_R": (0, -18.0 - flap * 28.0, 0),
            "Leg_L": (-40.0 + flap * 14.0, 0, 12.0),
            "Leg_R": (-32.0 - flap * 14.0, 0, -12.0),
            "Tail": (-22.0, flap * 12.0, 0),
        })

    make_action("Idle", 36, anim_idle)
    make_action("Run", 24, anim_run)
    make_action("Jump", 24, anim_jump)

    bpy.ops.object.mode_set(mode="OBJECT")
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="ChickenRoyal_AO",
        size=512,
        samples=16,
        distance=0.35,
        multiply_into_albedo=False,
    )
    blend_dir = os.path.abspath(os.path.join(PROJECT_DIR, "..", "blender_source"))
    os.makedirs(blend_dir, exist_ok=True)
    blend_path = os.path.join(blend_dir, "chicken_royal.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb("chicken_royal.glb")

    if "--render-preview" in sys.argv:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        scene = bpy.context.scene
        if scene.world is None:
            scene.world = bpy.data.worlds.new("ChickenPreviewWorld")
        if hasattr(scene.world, "use_nodes") and not scene.world.use_nodes:
            scene.world.use_nodes = True
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.08, 0.12, 0.18, 1.0)
            bg.inputs[1].default_value = 0.85

        def add_area(nm, loc, tgt, energy, sz):
            ld = bpy.data.lights.new(name=nm, type="AREA")
            ld.energy = energy
            ld.size = sz
            lo = bpy.data.objects.new(name=nm, object_data=ld)
            lo.location = Vector(loc)
            lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
            scene.collection.objects.link(lo)
            return lo

        lights = [
            add_area("Key", (-1.5, -2.4, 2.3), (0, -0.1, 0.65), 220.0, 2.0),
            add_area("Fill", (2.1, -1.7, 1.5), (0, -0.1, 0.65), 110.0, 2.4),
            add_area("Rim", (0.2, 2.2, 2.1), (0, 0.0, 0.65), 150.0, 1.5),
        ]
        cam_d = bpy.data.cameras.new("ChickenCam")
        cam_d.lens = 46.0
        cam_o = bpy.data.objects.new("ChickenCam", cam_d)
        cam_o.location = Vector((-0.78, -2.15, 1.05))
        cam_o.rotation_euler = (Vector((0.0, -0.10, 0.68)) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o

        gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
        scene.render.resolution_x = 768
        scene.render.resolution_y = 768
        out_png = os.path.join(PREVIEW_DIR, "chicken_royal_preview.png")
        scene.render.filepath = out_png
        scene.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True)
        print("RENDERED CHICKEN PREVIEW:", out_png)
        for o in lights + [cam_o]:
            bpy.data.objects.remove(o, do_unlink=True)


def build_forge_altar():
    reset_scene()
    m_stone = make_mat("Stone_Dark", (0.20, 0.21, 0.25), roughness=0.78)
    m_stone_light = make_mat("Stone_Trim", (0.34, 0.35, 0.40), roughness=0.65)
    m_anvil = make_mat("Anvil_Iron", (0.16, 0.17, 0.21), roughness=0.35, metallic=0.88)
    m_molten = make_mat("Rune_Molten", (1.0, 0.42, 0.08), roughness=0.25, emission_color=(1.0, 0.38, 0.05), emission_strength=4.2)
    m_crystal = make_mat("Forge_Crystal", (1.0, 0.65, 0.15), roughness=0.15, metallic=0.2, emission_color=(1.0, 0.55, 0.12), emission_strength=3.5)

    # Octagonal stepped pedestal
    add_cyl("BaseTier1", (0, 0, 0.12), (0, 0, 22.5), 1.85, 0.24, m_stone, 8)
    add_cyl("BaseTier2", (0, 0, 0.32), (0, 0, 22.5), 1.45, 0.20, m_stone_light, 8)
    add_cyl("RuneRing", (0, 0, 0.43), (0, 0, 22.5), 1.25, 0.04, m_molten, 16)
    add_cyl("AnvilPlinth", (0, 0, 0.62), (0, 0, 0), 0.72, 0.40, m_stone, 8)

    # Corner rune pillars
    for i in range(4):
        ang = math.radians(45 + i * 90)
        px = math.cos(ang) * 1.48
        py = math.sin(ang) * 1.48
        add_box(f"Pillar_{i}", (px, py, 0.72), (0.28, 0.28, 0.92), (0, 0, 45 + i * 90), m_stone_light, 0.025)
        add_cone(f"Crystal_{i}", (px, py, 1.38), (0, 0, 0), 0.11, 0.01, 0.32, m_crystal, 6)

    # Stylized Anvil
    add_box("AnvilFoot", (0, 0, 0.90), (0.68, 0.42, 0.20), (0, 0, 0), m_anvil, 0.03)
    add_box("AnvilWaist", (0, 0, 1.08), (0.42, 0.26, 0.22), (0, 0, 0), m_anvil, 0.02)
    add_box("AnvilTop", (0, 0, 1.26), (0.96, 0.42, 0.22), (0, 0, 0), m_anvil, 0.03)
    add_cone("AnvilHorn", (-0.64, 0, 1.27), (0, -90, 0), 0.15, 0.02, 0.44, m_anvil, 12)
    add_box("AnvilMoltenCore", (0, 0, 1.38), (0.45, 0.24, 0.04), (0, 0, 0), m_molten, 0.01)
    add_box("AnvilRuneSideL", (0, -0.22, 1.26), (0.58, 0.02, 0.08), (0, 0, 0), m_molten, 0.005)
    add_box("AnvilRuneSideR", (0, 0.22, 1.26), (0.58, 0.02, 0.08), (0, 0, 0), m_molten, 0.005)

    # Floating forging crystals above anvil
    add_cone("FloatCrystalTop", (0, 0, 1.96), (0, 0, 0), 0.14, 0.01, 0.34, m_crystal, 6)
    add_cone("FloatCrystalBot", (0, 0, 1.72), (180, 0, 0), 0.14, 0.01, 0.22, m_crystal, 6)

    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="ForgeAltar_AO",
        size=512,
        samples=16,
        distance=0.65,
        multiply_into_albedo=False,
    )
    export_glb("forge_anvil_altar.glb")


def create_faceted_crystal(name, loc, radius, height, mat, rot_deg=(0, 0, 0), sides=6):
    bm = bmesh.new()
    top_v = bm.verts.new((0.0, 0.0, height * 0.55))
    bot_v = bm.verts.new((0.0, 0.0, -height * 0.45))
    ring = []
    for i in range(sides):
        ang = (i / float(sides)) * math.tau
        r = radius * (1.0 if i % 2 == 0 else 0.88)
        ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, 0.0)))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], top_v))
        bm.faces.new((ring[ni], ring[i], bot_v))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    assign_mat(obj, mat)
    return obj


def create_crescent_axe_blade(name, side, mat):
    """Curved double-horned beveled battleaxe blade centered at z=0.80 along +/-X."""
    bm = bmesh.new()
    rows_n = 11
    grid = []
    # Cross-section profile points: back_edge -> spine -> bevel -> sharp_edge (top then bottom back)
    profile_specs = [
        (-0.04, 0.022),  # inner socket top-back
        (0.28, 0.024),   # blade spine
        (0.66, 0.015),   # mid taper
        (1.00, 0.002),   # razor edge
    ]
    for ir in range(rows_n):
        v = ir / float(rows_n - 1)  # 0 (bottom horn) .. 1 (top horn)
        t = (v - 0.5) * 2.0  # -1 .. +1
        # Inner socket height narrower, outer crescent fans wide with horned tips
        in_z = 0.80 + t * 0.095
        out_z = 0.80 + t * 0.255 + (0.045 if abs(t) > 0.72 else 0.0)
        curve_reach = 0.28 + 0.095 * (1.0 - t * t * 0.55) + (0.055 if abs(t) > 0.80 else 0.0)
        z_curve_mid = (in_z * 0.45 + out_z * 0.55) + 0.015 * t

        sec = []
        for u_frac, half_thick in profile_specs:
            px = side * (0.06 + u_frac * curve_reach)
            pz = in_z + (z_curve_mid - in_z) * min(1.0, u_frac * 1.4) if u_frac < 0.5 else z_curve_mid + (out_z - z_curve_mid) * ((u_frac - 0.5) * 2.0)
            # Build closed loop: front -> edge -> back -> inner
            sec.append((px, -half_thick, pz))
        for u_frac, half_thick in reversed(profile_specs[1:-1]):
            px = side * (0.06 + u_frac * curve_reach)
            pz = in_z + (z_curve_mid - in_z) * min(1.0, u_frac * 1.4) if u_frac < 0.5 else z_curve_mid + (out_z - z_curve_mid) * ((u_frac - 0.5) * 2.0)
            sec.append((px, half_thick, pz))
        # Inner back vertex
        sec.append((side * 0.045, 0.022, in_z))
        grid.append([bm.verts.new(pt) for pt in sec])

    m = len(grid[0])
    for ir in range(rows_n - 1):
        for j in range(m):
            nj = (j + 1) % m
            f = bm.faces.new((grid[ir][j], grid[ir][nj], grid[ir + 1][nj], grid[ir + 1][j]))
            f.smooth = True
    # Cap bottom and top horn ends
    bm.faces.new(list(reversed(grid[0]))).smooth = True
    bm.faces.new(grid[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    assign_mat(obj, mat)
    return obj


def create_curved_bow_limb(name, sign_z, mat):
    """Sculpted recurve S-arc bow limb extending along sign_z * Z and curving toward +Y."""
    bm = bmesh.new()
    steps = 14
    rings = []
    for i in range(steps + 1):
        t = i / float(steps)  # 0 (grip) .. 1 (tip)
        z = sign_z * (0.10 + t * 0.58)
        # Graceful S-recurve profile toward +Y (string side)
        y = 0.01 + 0.25 * math.pow(t, 1.35) - 0.065 * math.sin(t * math.pi * 1.15)
        if t > 0.78:
            y += (t - 0.78) * 0.30  # flared elven tip hook toward string
        rx = 0.024 * (1.0 - 0.58 * t)
        ry = 0.030 * (1.0 - 0.52 * t)
        # Octagonal flattened limb cross-section
        pts = [
            (0.0, y - ry, z),
            (rx * 0.78, y - ry * 0.65, z),
            (rx, y, z),
            (rx * 0.78, y + ry * 0.65, z),
            (0.0, y + ry, z),
            (-rx * 0.78, y + ry * 0.65, z),
            (-rx, y, z),
            (-rx * 0.78, y - ry * 0.65, z),
        ]
        rings.append([bm.verts.new(p) for p in pts])

    m = len(rings[0])
    for i in range(steps):
        for j in range(m):
            nj = (j + 1) % m
            f = bm.faces.new((rings[i][j], rings[i][nj], rings[i + 1][nj], rings[i + 1][j]))
            f.smooth = True
    bm.faces.new(list(reversed(rings[0]))).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    assign_mat(obj, mat)
    return obj


def build_weapons():
    # 1. Runic Battle Axe (Warrior) - grip at origin, blade extends +Z in Blender (+Y up in Godot)
    reset_scene()
    m_wood = make_mat("Wood_Dark", (0.26, 0.14, 0.07), roughness=0.62)
    m_leather = make_mat("Grip_Leather", (0.34, 0.16, 0.08), roughness=0.72)
    m_gold = make_mat("Gold_Trim", (0.96, 0.76, 0.24), roughness=0.22, metallic=0.92)
    m_dark_steel = make_mat("Steel_Dark", (0.22, 0.25, 0.31), roughness=0.35, metallic=0.88)
    m_steel = make_mat("Steel_Blade", (0.78, 0.83, 0.90), roughness=0.18, metallic=0.95)
    m_rune = make_mat("Axe_Rune", (1.0, 0.42, 0.12), roughness=0.15, emission_color=(1.0, 0.36, 0.08), emission_strength=3.6)

    # Fluted hardwood haft + leather grip wrap + gold collar rings
    add_cyl("Shaft", (0, 0, 0.38), (0, 0, 0), 0.030, 1.18, m_wood, 14)
    add_cyl("GripLeather", (0, 0, 0.08), (0, 0, 0), 0.035, 0.28, m_leather, 14)
    for cz in (-0.08, 0.22, 0.56, 0.68):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.008, location=(0, 0, cz))
        cobj = bpy.context.active_object
        cobj.name = f"HaftCollar_{cz:.2f}"
        shade_smooth_obj(cobj)
        assign_mat(cobj, m_gold)
    # Spiked pommel + glowing bottom ember crystal
    add_sphere("PommelCap", (0, 0, -0.19), (0.052, 0.052, 0.058), m_gold, 14, 10)
    create_faceted_crystal("PommelGem", (0, 0, -0.25), 0.028, 0.085, m_rune, (180, 0, 0), 6)

    # Ornate head housing + central top spear spike
    add_box("HeadHousing", (0, 0, 0.80), (0.14, 0.105, 0.22), (0, 0, 0), m_dark_steel, 0.018)
    add_box("HeadGoldBezel", (0, 0, 0.80), (0.155, 0.072, 0.16), (0, 0, 0), m_gold, 0.012)
    add_cone("TopSpearSpike", (0, 0, 1.03), (0, 0, 0), 0.048, 0.005, 0.25, m_steel, 8)
    add_cyl("SpikeCollar", (0, 0, 0.92), (0, 0, 0), 0.054, 0.045, m_gold, 12)

    # Twin swept curved crescent blades + gold filigree edge brackets
    create_crescent_axe_blade("BladeL", -1.0, m_steel)
    create_crescent_axe_blade("BladeR", 1.0, m_steel)
    for sx in (-1.0, 1.0):
        add_box(f"GoldFiligreeTop_{sx}", (sx * 0.14, 0, 0.90), (0.12, 0.052, 0.032), (0, sx * -22, 0), m_gold, 0.008)
        add_box(f"GoldFiligreeBot_{sx}", (sx * 0.14, 0, 0.70), (0.12, 0.052, 0.032), (0, sx * 22, 0), m_gold, 0.008)
        create_faceted_crystal(f"SideRune_{sx}", (sx * 0.20, 0, 0.80), 0.028, 0.075, m_rune, (0, 90, 0), 6)

    # Blazing central hexagonal runic fire crystal on both faces
    create_faceted_crystal("CenterRuneFront", (0, -0.056, 0.80), 0.052, 0.135, m_rune, (0, 0, 0), 6)
    create_faceted_crystal("CenterRuneBack", (0, 0.056, 0.80), 0.052, 0.135, m_rune, (0, 0, 0), 6)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="WeaponAxe_AO",
        size=512,
        samples=16,
        distance=0.22,
        multiply_into_albedo=False,
    )
    export_glb("weapon_axe.glb")

    # 2. Crystal Fire Staff (Mage) - grip at origin, extends +Z
    reset_scene()
    m_staff_wood = make_mat("Staff_Wood", (0.20, 0.11, 0.28), roughness=0.48)
    m_gold = make_mat("Staff_Gold", (0.98, 0.78, 0.24), roughness=0.20, metallic=0.92)
    m_mana = make_mat("Staff_Mana", (0.24, 0.90, 1.0), roughness=0.12, emission_color=(0.24, 0.88, 1.0), emission_strength=3.4)
    m_fire_orb = make_mat("Staff_Orb", (1.0, 0.48, 0.10), roughness=0.10, emission_color=(1.0, 0.42, 0.06), emission_strength=4.6)

    # Tapered obsidian-purple rod + wrapped golden grip + bottom finial
    add_cyl("StaffPole", (0, 0, 0.40), (0, 0, 0), 0.025, 1.24, m_staff_wood, 14)
    add_cyl("StaffGrip", (0, 0, 0.08), (0, 0, 0), 0.032, 0.26, m_gold, 14)
    for gz in (-0.04, 0.08, 0.20, 0.90):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.007, location=(0, 0, gz))
        gr = bpy.context.active_object
        gr.name = f"StaffRing_{gz:.2f}"
        shade_smooth_obj(gr)
        assign_mat(gr, m_gold)
    add_cone("BottomFinial", (0, 0, -0.26), (180, 0, 0), 0.038, 0.005, 0.14, m_gold, 8)
    create_faceted_crystal("BottomGem", (0, 0, -0.34), 0.022, 0.06, m_mana, (180, 0, 0), 6)

    # Ornate lotus ferrule + 4 swept golden crown prongs + 4 mana crystal accents
    add_cone("LotusFerrule", (0, 0, 1.04), (0, 0, 0), 0.028, 0.068, 0.14, m_gold, 12)
    for i in range(4):
        ang_deg = 45 + i * 90
        rad = math.radians(ang_deg)
        cx, cy = math.cos(rad) * 0.095, math.sin(rad) * 0.095
        add_cone(
            f"CrownProng_{i}",
            (cx, cy, 1.21),
            (math.sin(rad) * -22, math.cos(rad) * 22, 0),
            0.026, 0.006, 0.26, m_gold, 8,
        )
        create_faceted_crystal(
            f"ManaShard_{i}",
            (math.cos(rad) * 0.072, math.sin(rad) * 0.072, 1.11),
            0.018, 0.075, m_mana,
            (math.sin(rad) * -28, math.cos(rad) * 28, 0), 6,
        )

    # Tilted golden orbital halo + large faceted floating solar crystal core
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.145, minor_radius=0.013,
        location=(0, 0, 1.24),
        rotation=(math.radians(68), math.radians(20), 0),
    )
    halo = bpy.context.active_object
    halo.name = "SolarHalo"
    shade_smooth_obj(halo)
    assign_mat(halo, m_gold)
    create_faceted_crystal("SolarCrystalCore", (0, 0, 1.24), 0.088, 0.24, m_fire_orb, (0, 0, 15), 6)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="WeaponStaff_AO",
        size=512,
        samples=16,
        distance=0.22,
        multiply_into_albedo=False,
    )
    export_glb("weapon_staff.glb")

    # 3. Arcane Marksman Rifle / Venom Sniper (Assassin) - grip at origin, barrel points -Y in Blender (-Z in Godot)
    reset_scene()
    m_wood_stock = make_mat("Rifle_Stock", (0.28, 0.14, 0.09), roughness=0.50)
    m_body = make_mat("Rifle_Body", (0.14, 0.16, 0.22), roughness=0.32, metallic=0.82)
    m_gold = make_mat("Rifle_Gold", (0.95, 0.74, 0.24), roughness=0.22, metallic=0.92)
    m_barrel = make_mat("Rifle_Steel", (0.48, 0.54, 0.62), roughness=0.22, metallic=0.94)
    m_venom = make_mat("Rifle_Venom", (0.26, 0.96, 0.44), roughness=0.12, emission_color=(0.24, 0.98, 0.42), emission_strength=3.8)

    # Contoured stock + gold buttpad + ergonomic angled pistol grip
    add_box("StockMain", (0, 0.25, 0.01), (0.056, 0.34, 0.105), (0, 0, 0), m_wood_stock, 0.015)
    add_box("CheekRiser", (0, 0.23, 0.075), (0.048, 0.16, 0.035), (0, 0, 0), m_body, 0.008)
    add_box("Buttpad", (0, 0.425, 0.01), (0.060, 0.028, 0.115), (0, 0, 0), m_gold, 0.006)
    add_box("PistolGrip", (0, 0.01, -0.055), (0.044, 0.060, 0.13), (20, 0, 0), m_body, 0.010)
    add_box("TriggerGuard", (0, -0.06, -0.040), (0.022, 0.075, 0.035), (0, 0, 0), m_gold, 0.005)

    # Sculpted receiver + raised gold arcane rail + angled foregrip
    add_box("Receiver", (0, -0.10, 0.045), (0.072, 0.38, 0.105), (0, 0, 0), m_body, 0.014)
    add_box("TopRail", (0, -0.12, 0.104), (0.044, 0.34, 0.020), (0, 0, 0), m_gold, 0.004)
    add_box("Foregrip", (0, -0.32, 0.015), (0.058, 0.16, 0.068), (0, 0, 0), m_wood_stock, 0.012)

    # Long precision barrel + reinforcing rings + flared gold muzzle brake
    add_cyl("BarrelMain", (0, -0.60, 0.062), (90, 0, 0), 0.020, 0.66, m_barrel, 16)
    add_cyl("BarrelShroud", (0, -0.38, 0.062), (90, 0, 0), 0.028, 0.22, m_body, 14)
    add_cyl("MuzzleCollar", (0, -0.88, 0.062), (90, 0, 0), 0.027, 0.04, m_gold, 14)
    add_box("MuzzleBrake", (0, -0.945, 0.062), (0.044, 0.085, 0.044), (0, 0, 0), m_gold, 0.008)

    # Twin-ring Arcane Sniper Scope with flared bell & glowing emerald optic lenses
    add_cyl("ScopeRingRear", (0, -0.04, 0.132), (90, 0, 0), 0.022, 0.025, m_gold, 12)
    add_cyl("ScopeRingFront", (0, -0.22, 0.132), (90, 0, 0), 0.022, 0.025, m_gold, 12)
    add_cyl("ScopeTube", (0, -0.13, 0.150), (90, 0, 0), 0.025, 0.32, m_body, 16)
    add_cone("ScopeFrontBell", (0, -0.315, 0.150), (90, 0, 0), 0.036, 0.025, 0.075, m_body, 16)
    add_cyl("ScopeEyepiece", (0, 0.04, 0.150), (90, 0, 0), 0.030, 0.055, m_gold, 16)
    add_cyl("ScopeLensFront", (0, -0.352, 0.150), (90, 0, 0), 0.028, 0.015, m_venom, 14)
    add_cyl("ScopeLensRear", (0, 0.068, 0.150), (90, 0, 0), 0.022, 0.012, m_venom, 14)

    # Side-mounted glowing Venom Vial + brass caps
    add_cyl("VenomVial", (0.052, -0.12, 0.045), (90, 0, 0), 0.022, 0.18, m_venom, 14)
    add_cyl("VialCapFront", (0.052, -0.215, 0.045), (90, 0, 0), 0.026, 0.024, m_gold, 12)
    add_cyl("VialCapRear", (0.052, -0.025, 0.045), (90, 0, 0), 0.026, 0.024, m_gold, 12)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="WeaponSniper_AO",
        size=512,
        samples=16,
        distance=0.22,
        multiply_into_albedo=False,
    )
    export_glb("weapon_sniper.glb")

    # 4. Elven Crescent Longbow (Hunter) - grip at origin, limbs along +/-Z, string toward +Y, arrow points -Y
    reset_scene()
    m_bow = make_mat("Bow_Wood", (0.34, 0.18, 0.09), roughness=0.40)
    m_gold = make_mat("Bow_Gold", (0.96, 0.78, 0.25), roughness=0.20, metallic=0.92)
    m_energy = make_mat("Bow_Energy", (0.24, 0.92, 1.0), roughness=0.12, emission_color=(0.24, 0.90, 1.0), emission_strength=3.8)
    m_arrow_shaft = make_mat("Arrow_Shaft", (0.85, 0.96, 1.0), roughness=0.22, emission_color=(0.25, 0.85, 1.0), emission_strength=2.4)

    # Contoured golden grip + crescent arrow-rest guard
    add_cyl("GripCore", (0, 0, 0), (0, 0, 0), 0.028, 0.22, m_gold, 14)
    add_box("ArrowGuard", (0, -0.055, 0.02), (0.038, 0.075, 0.15), (0, 0, 0), m_gold, 0.010)
    for gz in (-0.09, 0.09):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.008, location=(0, 0, gz))
        gr = bpy.context.active_object
        gr.name = f"BowCollar_{gz:.2f}"
        shade_smooth_obj(gr)
        assign_mat(gr, m_gold)

    # Twin sculpted S-recurve limbs + golden wing-tip nocks + cyan tip crystals
    create_curved_bow_limb("LimbTop", 1.0, m_bow)
    create_curved_bow_limb("LimbBot", -1.0, m_bow)
    add_cone("WingTipTop", (0, 0.28, 0.67), (-48, 0, 0), 0.024, 0.005, 0.13, m_gold, 8)
    add_cone("WingTipBot", (0, 0.28, -0.67), (48, 0, 0), 0.024, 0.005, 0.13, m_gold, 8)
    create_faceted_crystal("TipGemTop", (0, 0.26, 0.685), 0.026, 0.072, m_energy, (20, 0, 0), 6)
    create_faceted_crystal("TipGemBot", (0, 0.26, -0.685), 0.026, 0.072, m_energy, (-20, 0, 0), 6)

    # Taut glowing Elven energy bowstring connecting limb tips
    add_cyl("BowString", (0, 0.26, 0), (0, 0, 0), 0.006, 1.35, m_energy, 8)

    # Nocked Elven Energy Arrow pointing forward (-Y)
    add_cyl("NockedArrowShaft", (0.026, -0.08, 0.015), (90, 0, 0), 0.009, 0.68, m_arrow_shaft, 10)
    create_faceted_crystal("NockedArrowHead", (0.026, -0.45, 0.015), 0.026, 0.095, m_energy, (90, 0, 0), 4)
    add_box("ArrowFletch", (0.026, 0.21, 0.015), (0.042, 0.09, 0.005), (0, 0, 0), m_energy, 0.001)
    gpu_utils.bake_ao_and_wire_gltf(
        [o for o in bpy.context.scene.objects if o.type == "MESH"],
        img_name="WeaponBow_AO",
        size=512,
        samples=16,
        distance=0.22,
        multiply_into_albedo=False,
    )
    export_glb("weapon_bow.glb")


def build_loot_and_trophy():
    # Loot Orb Crystal
    reset_scene()
    m_gold = make_mat("Orb_Gold", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.92)
    m_gem = make_mat("Orb_Core", (0.35, 0.85, 1.0), roughness=0.1, emission_color=(0.3, 0.82, 1.0), emission_strength=3.8)
    add_cone("CrystalTop", (0, 0, 0.42), (0, 0, 0), 0.18, 0.01, 0.28, m_gem, 6)
    add_cone("CrystalBot", (0, 0, 0.18), (180, 0, 0), 0.18, 0.01, 0.22, m_gem, 6)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.026, location=(0, 0, 0.30), rotation=(math.radians(65), 0, 0))
    ring = bpy.context.active_object
    shade_smooth_obj(ring)
    assign_mat(ring, m_gold)
    export_glb("loot_orb.glb")

    # Golden Chubby Realm Egg Chicken Trophy
    reset_scene()
    m_plinth = make_mat("Trophy_Marble", (0.14, 0.14, 0.18), roughness=0.35, metallic=0.2)
    m_gold = make_mat("Trophy_Gold", (1.0, 0.78, 0.16), roughness=0.18, metallic=0.95, emission_color=(1.0, 0.70, 0.1), emission_strength=0.4)
    add_cyl("Plinth", (0, 0, 0.10), (0, 0, 0), 0.24, 0.20, m_plinth, 12)
    add_cyl("Rim", (0, 0, 0.22), (0, 0, 0), 0.20, 0.05, m_gold, 12)
    egg_t = create_egg_body_mesh("TrophyEgg", m_gold)
    egg_t.scale = Vector((0.46, 0.46, 0.46))
    egg_t.location = Vector((0, 0, 0.18))
    bpy.context.view_layer.objects.active = egg_t
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    add_sphere("TrophyEyeL", (-0.06, -0.12, 0.56), (0.034, 0.030, 0.034), m_gold, 12, 10)
    add_sphere("TrophyEyeR", (0.06, -0.12, 0.56), (0.036, 0.032, 0.036), m_gold, 12, 10)
    add_sphere("TrophyBeak", (0, -0.16, 0.50), (0.058, 0.048, 0.044), m_gold, 12, 10)
    add_sphere("TrophyWingL", (-0.19, -0.02, 0.47), (0.055, 0.040, 0.11), m_gold, 12, 10)
    add_sphere("TrophyWingR", (0.19, -0.02, 0.47), (0.055, 0.040, 0.11), m_gold, 12, 10)
    export_glb("chicken_trophy.glb")


def build_accessories():
    # 1. Valkyrie Crystal Tiara (origin at Head bone center; -Y faces +Z in Godot)
    reset_scene()
    m_gold = make_mat("Acc_Gold", (0.98, 0.78, 0.22), roughness=0.20, metallic=0.92)
    m_gem = make_mat("Acc_Gem", (0.25, 0.88, 1.0), roughness=0.10, metallic=0.15, emission_color=(0.25, 0.86, 1.0), emission_strength=3.2)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.150, minor_radius=0.014, location=(0, -0.01, 0.11), rotation=(math.radians(8), 0, 0))
    band = bpy.context.active_object
    shade_smooth_obj(band)
    assign_mat(band, m_gold)

    # Front V-crest & side Valkyrie swept wing-crests
    add_box("TiaraCenterSpike", (0, -0.155, 0.165), (0.045, 0.018, 0.095), (-14, 0, 0), m_gold, 0.006)
    add_cone("TiaraWingL1", (-0.135, -0.05, 0.165), (-22, -38, 18), 0.030, 0.004, 0.14, m_gold, 8)
    add_cone("TiaraWingL2", (-0.150, 0.02, 0.145), (-32, -48, 25), 0.024, 0.004, 0.12, m_gold, 8)
    add_cone("TiaraWingR1", (0.135, -0.05, 0.165), (-22, 38, -18), 0.030, 0.004, 0.14, m_gold, 8)
    add_cone("TiaraWingR2", (0.150, 0.02, 0.145), (-32, 48, -25), 0.024, 0.004, 0.12, m_gold, 8)
    # Glowing Diamond Crystal Gem in front
    add_cone("GemTop", (0, -0.166, 0.175), (0, 0, 0), 0.026, 0.003, 0.042, m_gem, 6)
    add_cone("GemBot", (0, -0.166, 0.138), (180, 0, 0), 0.026, 0.003, 0.035, m_gem, 6)
    export_glb("acc_tiara_valkyrie.glb")

    # 2. Royal Fantasy Crown (origin at Head bone center)
    reset_scene()
    m_gold = make_mat("Acc_Gold", (0.98, 0.78, 0.22), roughness=0.20, metallic=0.92)
    m_gem = make_mat("Acc_Gem", (0.25, 0.88, 1.0), roughness=0.10, metallic=0.15, emission_color=(0.25, 0.86, 1.0), emission_strength=3.0)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.152, minor_radius=0.018, location=(0, -0.01, 0.15))
    cband = bpy.context.active_object
    shade_smooth_obj(cband)
    assign_mat(cband, m_gold)

    for i in range(6):
        ang = (i / 6.0) * math.tau - math.pi * 0.5
        px = math.cos(ang) * 0.150
        py = math.sin(ang) * 0.150 - 0.01
        add_cone(f"CrownSpire_{i}", (px, py, 0.205), (0, 0, 0), 0.028, 0.004, 0.095, m_gold, 6)
        add_sphere(f"CrownGem_{i}", (px * 1.06, py * 1.06, 0.155), (0.014, 0.014, 0.018), m_gem, 10, 8)
    export_glb("acc_crown_royal.glb")

    # 3. Flowing Stylized Fantasy Cape (origin at Chest bone; hangs down -Z along +Y back!)
    reset_scene()
    m_cape = make_mat("Acc_Cape", (0.14, 0.36, 0.82), roughness=0.70, metallic=0.05)
    m_gold = make_mat("Acc_Gold", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.90)

    bm = bmesh.new()
    nx, nz = 12, 16
    grid = []
    for iz in range(nz + 1):
        t = iz / float(nz)  # 0 at shoulders, 1 at bottom hem
        z = 0.06 - t * 1.05
        half_w = 0.17 + t * 0.19
        back_y = 0.11 + math.pow(t, 0.85) * 0.24
        row = []
        for ix in range(nx + 1):
            u = (ix / float(nx)) * 2.0 - 1.0  # -1..+1
            x = u * half_w
            # Gentle vertical cloth pleats
            pleat_y = math.cos(u * math.pi * 2.5) * 0.022 * t
            curve_y = -(1.0 - u * u) * 0.03 * (1.0 - t)
            row.append(bm.verts.new((x, back_y + pleat_y + curve_y, z)))
        grid.append(row)

    for iz in range(nz):
        for ix in range(nx):
            f = bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
            f.smooth = True

    mesh = bpy.data.meshes.new("CapeMesh")
    bm.to_mesh(mesh)
    bm.free()
    cape_obj = bpy.data.objects.new("RoyalCape", mesh)
    bpy.context.scene.collection.objects.link(cape_obj)
    cape_obj.data.materials.append(m_cape)
    mod = cape_obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    mod.thickness = 0.016
    mod.offset = 0.0
    bpy.context.view_layer.objects.active = cape_obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

    # Golden shoulder clasps + top collar trim
    add_sphere("Clasp_L", (-0.165, 0.085, 0.055), (0.038, 0.024, 0.038), m_gold, 14, 10)
    add_sphere("Clasp_R", (0.165, 0.085, 0.055), (0.038, 0.024, 0.038), m_gold, 14, 10)
    add_box("CollarTrim", (0, 0.11, 0.065), (0.34, 0.025, 0.035), (0, 0, 0), m_gold, 0.008)
    export_glb("acc_cape_royal.glb")


if __name__ == "__main__":
    if "--weapons-only" in sys.argv:
        build_weapons()
    else:
        build_chicken()
        if "--chicken-only" not in sys.argv:
            build_forge_altar()
            build_weapons()
            build_loot_and_trophy()
            build_accessories()
    print("ALL CUSTOM BLENDER ASSETS BUILT SUCCESSFULLY!")
