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
HORSE_GLB = os.path.join(PROJECT_DIR, "assets", "models", "mounts", "Horse.glb")
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "mount_armor.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.45, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    if hasattr(mat, "use_nodes") and not mat.use_nodes:
        mat.use_nodes = True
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


def set_smooth(obj):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def apply_modifiers(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as e:
            print(f"[WARN] Could not apply modifier {mod.name} on {obj.name}: {e}")


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_grid_surface(name, mat, u_steps, v_steps, eval_fn):
    """Create a clean quad-grid surface from parametric function eval_fn(u, v) -> (x, y, z)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    grid = []
    for iu in range(u_steps + 1):
        u = iu / float(u_steps)
        row = []
        for iv in range(v_steps + 1):
            v = iv / float(v_steps)
            co = eval_fn(u, v)
            row.append(bm.verts.new(co))
        grid.append(row)
    bm.verts.ensure_lookup_table()
    for iu in range(u_steps):
        for iv in range(v_steps):
            try:
                bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_loft_tube(name, mat, rings, closed_caps=True):
    """Loft a list of vertex rings (each ring list of Vector) into a smooth solid mesh."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = []
    for ring in rings:
        bm_rings.append([bm.verts.new(p) for p in ring])
    n_seg = len(rings[0])
    for r_i in range(len(bm_rings) - 1):
        r0 = bm_rings[r_i]
        r1 = bm_rings[r_i + 1]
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


def add_diamond_gem(name, mat, center, rx=0.11, ry=0.14, rz=0.06, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    top = bm.verts.new((0.0, 0.0, rz))
    bot = bm.verts.new((0.0, 0.0, -rz * 0.45))
    mid = [
        bm.verts.new((rx, 0.0, 0.0)),
        bm.verts.new((0.0, ry, 0.0)),
        bm.verts.new((-rx, 0.0, 0.0)),
        bm.verts.new((0.0, -ry, 0.0)),
    ]
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((mid[i], mid[ni], top))
        bm.faces.new((mid[ni], mid[i], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    obj.location = Vector(center)
    obj.rotation_euler = Euler(rot_euler, "XYZ")
    return obj


def shrinkwrap_and_solidify(obj, target_mesh, offset=0.055, thickness=0.065, bevel_w=0.015, smooth_iters=3):
    sw = obj.modifiers.new(name="Shrinkwrap", type="SHRINKWRAP")
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.wrap_mode = "OUTSIDE_SURFACE"
    sw.target = target_mesh
    sw.offset = offset
    apply_modifiers(obj)

    if smooth_iters > 0:
        sm = obj.modifiers.new(name="Smooth", type="SMOOTH")
        sm.factor = 0.55
        sm.iterations = smooth_iters
        apply_modifiers(obj)

    sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sol.use_even_offset = True
    apply_modifiers(obj)

    if bevel_w > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(38.0)
        apply_modifiers(obj)
    set_smooth(obj)


def build_saddle_set(horse_mesh, mats):
    """Build Royal Caparison Saddlecloth, Fantasy Leather War Saddle, Gold Pommel/Cantle, Girth, and Stirrups."""
    objs = []

    # 1. Royal Caparison Saddlecloth draped smoothly over the horse's barrel (Y: -0.78 to +0.94)
    def cloth_fn(u, v):
        # u in [0..1] front-to-back, v in [0..1] left-to-right arch over spine
        y = -0.78 + u * 1.74
        ang = (v - 0.5) * math.pi * 1.12  # -100..+100 deg around top arch
        # Slightly pointed royal banner hem on rear flank
        hem_drop = 0.08 * math.sin(u * math.pi) + 0.14 * max(0.0, u - 0.55)
        rx = 0.59 + 0.05 * (u ** 1.4)
        rz = 0.72 + hem_drop
        zc = 2.78 + 0.12 * (u ** 1.6)
        x = math.sin(ang) * rx
        z = zc + math.cos(ang) * rz
        return (x, y, z)

    cloth = build_grid_surface("SaddleCloth_Primary", mats["cloth"], 18, 22, cloth_fn)
    shrinkwrap_and_solidify(cloth, horse_mesh, offset=0.048, thickness=0.055, bevel_w=0.012)
    objs.append(cloth)

    # 2. Gold Embroidered Trim Strips along front, back, and lower side hems of saddlecloth
    for side in (-1.0, 1.0):
        def hem_fn(u, v, s=side):
            y = -0.80 + u * 1.78
            ang = s * (0.48 + v * 0.095) * math.pi * 1.12
            hem_drop = 0.08 * math.sin(u * math.pi) + 0.14 * max(0.0, u - 0.55)
            rx = 0.62 + 0.05 * (u ** 1.4)
            rz = 0.74 + hem_drop
            zc = 2.78 + 0.12 * (u ** 1.6)
            return (math.sin(ang) * rx, y, zc + math.cos(ang) * rz)

        hem = build_grid_surface(f"SaddleCloth_GoldHem_{'L' if side > 0 else 'R'}", mats["gold"], 16, 4, hem_fn)
        shrinkwrap_and_solidify(hem, horse_mesh, offset=0.098, thickness=0.042, bevel_w=0.008)
        objs.append(hem)

        # Side royal crest shield & sapphire gem on flank skirt
        cx = side * 0.685
        cy = 0.34
        cz = 2.86
        crest_bg = add_diamond_gem(
            f"FlankCrest_Gold_{'L' if side > 0 else 'R'}",
            mats["gold"],
            (cx, cy, cz),
            rx=0.16,
            ry=0.19,
            rz=0.055,
            rot_euler=(0.0, side * math.radians(90.0), 0.0),
        )
        objs.append(crest_bg)
        crest_gem = add_diamond_gem(
            f"FlankCrest_Gem_{'L' if side > 0 else 'R'}",
            mats["gem"],
            (cx + side * 0.038, cy, cz),
            rx=0.105,
            ry=0.125,
            rz=0.048,
            rot_euler=(0.0, side * math.radians(90.0), 0.0),
        )
        objs.append(crest_gem)

    # Front & back gold cloth trim borders
    for tag, y_start, y_end in [("Front", -0.80, -0.66), ("Back", 0.80, 0.96)]:
        def border_fn(u, v, ys=y_start, ye=y_end):
            y = ys + u * (ye - ys)
            u_full = (y + 0.78) / 1.74
            ang = (v - 0.5) * math.pi * 1.12
            hem_drop = 0.08 * math.sin(max(0.0, min(1.0, u_full)) * math.pi)
            rx = 0.61 + 0.05 * (max(0.0, u_full) ** 1.4)
            rz = 0.73 + hem_drop
            zc = 2.78 + 0.12 * (max(0.0, u_full) ** 1.6)
            return (math.sin(ang) * rx, y, zc + math.cos(ang) * rz)

        bdr = build_grid_surface(f"SaddleCloth_Gold{tag}", mats["gold"], 3, 20, border_fn)
        shrinkwrap_and_solidify(bdr, horse_mesh, offset=0.092, thickness=0.038, bevel_w=0.008)
        objs.append(bdr)

    # 3. Sculpted Leather War Saddle Seat + Side Flaps (Y: -0.54 to +0.52)
    def saddle_seat_fn(u, v):
        # u: 0 (front pommel) -> 1 (rear cantle), v: 0 (left) -> 1 (right)
        y = -0.54 + u * 1.06
        ang = (v - 0.5) * math.pi * 0.78
        # Classic deep dip in middle of seat, rising into high pommel & cantle!
        center_mask = math.cos((v - 0.5) * math.pi)
        pommel_lift = 0.34 * ((1.0 - min(1.0, u * 3.0)) ** 1.7) * max(0.0, center_mask)
        cantle_lift = 0.38 * (max(0.0, (u - 0.58) / 0.42) ** 1.6) * max(0.0, center_mask)
        rx = 0.62
        rz = 0.68
        zc = 2.86
        x = math.sin(ang) * rx
        z = zc + math.cos(ang) * rz + pommel_lift + cantle_lift
        return (x, y, z)

    seat = build_grid_surface("WarSaddle_Leather", mats["leather"], 16, 18, saddle_seat_fn)
    sol_s = seat.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol_s.thickness = 0.095
    sol_s.offset = 1.0
    apply_modifiers(seat)
    bev_s = seat.modifiers.new(name="Bevel", type="BEVEL")
    bev_s.width = 0.018
    bev_s.segments = 2
    apply_modifiers(seat)
    set_smooth(seat)
    objs.append(seat)

    # 4. Golden Horned Pommel Crest (front arch) & Gilded Cantle Crown (back arch)
    pommel_rings = []
    for t_i in range(13):
        t = (t_i / 12.0 - 0.5) * 2.0  # -1..+1
        cx = t * 0.44
        cy = -0.54 + abs(t) * 0.14
        cz = 3.88 - (t * t) * 0.52 + (0.07 if abs(t) < 0.25 else 0.0)
        rad = 0.066 - 0.020 * abs(t)
        ring = []
        for s in range(10):
            a = (s / 10.0) * math.tau
            ring.append(Vector((cx, cy + math.cos(a) * rad, cz + math.sin(a) * rad)))
        pommel_rings.append(ring)
    pommel_arch = build_loft_tube("WarSaddle_PommelGold", mats["gold"], pommel_rings)
    objs.append(pommel_arch)

    pommel_gem = add_diamond_gem(
        "WarSaddle_PommelGem",
        mats["gem"],
        (0.0, -0.59, 3.92),
        rx=0.078,
        ry=0.055,
        rz=0.115,
        rot_euler=(math.radians(15.0), 0.0, 0.0),
    )
    objs.append(pommel_gem)

    cantle_rings = []
    for t_i in range(13):
        t = (t_i / 12.0 - 0.5) * 2.0
        cx = t * 0.48
        cy = 0.52 - abs(t) * 0.16
        cz = 3.94 - (t * t) * 0.54
        rad = 0.064 - 0.018 * abs(t)
        ring = []
        for s in range(10):
            a = (s / 10.0) * math.tau
            ring.append(Vector((cx, cy + math.cos(a) * rad, cz + math.sin(a) * rad)))
        cantle_rings.append(ring)
    cantle_arch = build_loft_tube("WarSaddle_CantleGold", mats["gold"], cantle_rings)
    objs.append(cantle_arch)

    # 5. Belly Girth Strap wrapping completely around barrel (Y = -0.20)
    girth_rings = []
    for g_i in range(28):
        ang = (g_i / 28.0) * math.tau
        gx = math.sin(ang) * 0.605
        gz = 2.74 + math.cos(ang) * 0.775
        ring = []
        for s in range(8):
            a = (s / 8.0) * math.tau
            nx = math.sin(ang)
            nz = math.cos(ang)
            w_rad = 0.075 * math.cos(a)
            t_rad = 0.028 * math.sin(a)
            ring.append(Vector((gx + nx * t_rad, -0.20 + w_rad, gz + nz * t_rad)))
        girth_rings.append(ring)
    # Close loop by repeating first ring
    girth_rings.append(girth_rings[0])
    girth = build_loft_tube("WarSaddle_GirthStrap", mats["leather"], girth_rings, closed_caps=False)
    objs.append(girth)

    # 6. Twin Hanging Stirrup Straps + Golden Stirrup Irons
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        strap_rings = []
        for k in range(8):
            frac = k / 7.0
            sx = side * (0.61 + 0.06 * math.sin(frac * math.pi * 0.6))
            sy = -0.14 - frac * 0.04
            sz = 3.24 - frac * 1.02
            ring = [
                Vector((sx - 0.018, sy - 0.045, sz)),
                Vector((sx + 0.018, sy - 0.045, sz)),
                Vector((sx + 0.018, sy + 0.045, sz)),
                Vector((sx - 0.018, sy + 0.045, sz)),
            ]
            strap_rings.append(ring)
        objs.append(build_loft_tube(f"StirrupStrap_{tag}", mats["leather"], strap_rings))

        # Golden Stirrup Arch + Footplate
        stir_rings = []
        base_x = side * 0.66
        base_y = -0.18
        base_z = 2.10
        pts = [
            (0.0, 0.14), (0.09, 0.10), (0.12, -0.02), (0.11, -0.12),
            (0.0, -0.13), (-0.11, -0.12), (-0.12, -0.02), (-0.09, 0.10), (0.0, 0.14)
        ]
        for py_off, pz_off in pts:
            ring = []
            for s in range(8):
                a = (s / 8.0) * math.tau
                r = 0.024
                ring.append(Vector((base_x + math.cos(a) * r, base_y + py_off + math.sin(a) * r * 0.6, base_z + pz_off + math.sin(a) * r)))
            stir_rings.append(ring)
        objs.append(build_loft_tube(f"StirrupIron_{tag}", mats["gold"], stir_rings, closed_caps=False))

    return objs


def build_peytral_set(horse_mesh, mats):
    """Build Royal Chest Armor (Peytral) wrapping cleanly across the horse's chest (attached to Torso3)."""
    objs = []

    def chest_fn(u, v):
        # u in [0..1] top-to-bottom of chest shield, v in [0..1] left-to-right arc around front chest
        ang = (v - 0.5) * math.pi * 0.92  # -83..+83 deg around front (-Y)
        v_dip = 0.18 * (math.cos(ang) ** 1.5) * u  # graceful knightly V-point above legs
        z = 3.24 - u * 0.58 - v_dip
        rx = 0.62 - 0.05 * u
        ry = 0.68 - 0.03 * u
        x = math.sin(ang) * rx
        y = -0.96 - math.cos(ang) * ry
        return (x, y, z)

    plate = build_grid_surface("Peytral_ArmorPlate", mats["armor"], 10, 18, chest_fn)
    shrinkwrap_and_solidify(plate, horse_mesh, offset=0.058, thickness=0.068, bevel_w=0.014, smooth_iters=6)
    objs.append(plate)

    # Sculpted Golden Collar Rim along top & bottom edges of Peytral
    for tag, u_band in [("TopTrim", (0.0, 0.17)), ("BotTrim", (0.83, 1.0))]:
        def trim_fn(u, v, ub=u_band):
            uu = ub[0] + u * (ub[1] - ub[0])
            ang = (v - 0.5) * math.pi * 0.92
            v_dip = 0.18 * (math.cos(ang) ** 1.5) * uu
            z = 3.24 - uu * 0.58 - v_dip
            rx = 0.63 - 0.05 * uu
            ry = 0.69 - 0.03 * uu
            return (math.sin(ang) * rx, -0.96 - math.cos(ang) * ry, z)

        trim = build_grid_surface(f"Peytral_Gold{tag}", mats["gold"], 3, 18, trim_fn)
        shrinkwrap_and_solidify(trim, horse_mesh, offset=0.105, thickness=0.044, bevel_w=0.008, smooth_iters=6)
        objs.append(trim)

    # Central Royal Winged Medallion + Glowing Sapphire Crystal proudly protruding on chest
    med_gold = add_diamond_gem(
        "Peytral_CenterGold",
        mats["gold"],
        (0.0, -1.78, 2.64),
        rx=0.19,
        ry=0.23,
        rz=0.075,
        rot_euler=(math.radians(96.0), 0.0, 0.0),
    )
    objs.append(med_gold)
    med_gem = add_diamond_gem(
        "Peytral_CenterGem",
        mats["gem"],
        (0.0, -1.84, 2.64),
        rx=0.115,
        ry=0.145,
        rz=0.062,
        rot_euler=(math.radians(96.0), 0.0, 0.0),
    )
    objs.append(med_gem)

    return objs


def build_chamfron_set(horse_mesh, mats):
    """Build Royal Golden Chamfron (Head Armor Plate, Cheek Wings, Forehead Gem, and Royal Plume on Head bone)."""
    objs = []

    # 1. Contoured Armored Chamfron Shield hugging forehead & snout slope
    def chamfron_fn(u, v):
        # u=0 at brow crown (-2.60, 4.46), u=1 near muzzle (-3.34, 3.84)
        y = -2.60 - u * 0.74
        z_top = 4.46 - u * 0.62
        ang = (v - 0.5) * math.pi * 0.88
        rx = (0.28 - u * 0.105) * (1.0 + 0.10 * math.sin(u * math.pi))
        rz = 0.24 - u * 0.07
        x = math.sin(ang) * rx
        z = (z_top - rz * 0.72) + math.cos(ang) * rz
        return (x, y, z)

    faceplate = build_grid_surface("Chamfron_ArmorPlate", mats["armor"], 10, 14, chamfron_fn)
    shrinkwrap_and_solidify(faceplate, horse_mesh, offset=0.044, thickness=0.050, bevel_w=0.010, smooth_iters=5)
    objs.append(faceplate)

    # 2. Central Golden Nose Ridge & Brow Crown Tiara
    ridge_rings = []
    for k in range(10):
        u = k / 9.0
        cy = -2.62 - u * 0.76
        cz = 4.58 - u * 0.64
        w = 0.078 - u * 0.030
        h = 0.054 - u * 0.012
        ring = [
            Vector((0.0, cy, cz + h)),
            Vector((w, cy, cz)),
            Vector((0.0, cy, cz - h * 0.45)),
            Vector((-w, cy, cz)),
        ]
        ridge_rings.append(ring)
    objs.append(build_loft_tube("Chamfron_GoldRidge", mats["gold"], ridge_rings))

    # Brow Gold Wing-Arch & Glowing Sapphire Forehead Gem
    brow_rings = []
    for k in range(11):
        t = (k / 10.0 - 0.5) * 2.0
        bx = t * 0.36
        by = -2.72 + abs(t) * 0.16
        bz = 4.56 - (t * t) * 0.22 + (0.08 if abs(t) > 0.62 else 0.0)
        rad = 0.046 - 0.012 * abs(t)
        ring = []
        for s in range(8):
            a = (s / 8.0) * math.tau
            ring.append(Vector((bx, by + math.cos(a) * rad, bz + math.sin(a) * rad)))
        brow_rings.append(ring)
    objs.append(build_loft_tube("Chamfron_GoldBrow", mats["gold"], brow_rings))

    brow_gem = add_diamond_gem(
        "Chamfron_BrowGem",
        mats["gem"],
        (0.0, -2.84, 4.56),
        rx=0.085,
        ry=0.115,
        rz=0.062,
        rot_euler=(math.radians(48.0), 0.0, 0.0),
    )
    objs.append(brow_gem)

    # 3. Flowing Royal Crest Plume arching gracefully between the horse's ears!
    plume_rings = []
    for k in range(12):
        t = k / 11.0
        py = -2.62 + t * 0.48 + 0.06 * math.sin(t * math.pi)
        pz = 4.44 + math.sin(t * math.pi * 0.82) * 0.48 - t * 0.10
        rx = 0.056 * math.sin(max(0.12, t) * math.pi) + 0.018
        rz = 0.115 * math.sin(max(0.14, t) * math.pi) + 0.024
        ring = []
        for s in range(8):
            a = (s / 8.0) * math.tau
            ring.append(Vector((math.cos(a) * rx, py, pz + math.sin(a) * rz)))
        plume_rings.append(ring)
    objs.append(build_loft_tube("Chamfron_RoyalPlume", mats["cloth"], plume_rings))

    return objs


def export_part_glb(objs, out_path, ao_name, ao_size=512):
    # Bake OptiX raytraced AO cleanly onto UV_AO -> glTF Material Output Occlusion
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
    print(f"[MOUNT_ARMOR] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(out_png):
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 860
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    # Studio sky background
    world = bpy.data.worlds.new("MountPreviewWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.10, 0.14, 0.24, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Pedestal floor
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.6, depth=0.25, location=(0.0, -0.5, -0.14))
    ped = bpy.context.active_object
    ped.data.materials.append(make_mat("PreviewPedestal", (0.18, 0.22, 0.28), roughness=0.42, metallic=0.2))

    # 3-point lighting
    for name, loc, rot, energy, col in [
        ("KeyLight", (4.8, -6.5, 6.2), (math.radians(52), 0, math.radians(36)), 950.0, (1.0, 0.95, 0.88)),
        ("FillLight", (-5.5, -4.0, 4.0), (math.radians(65), 0, math.radians(-55)), 380.0, (0.72, 0.86, 1.0)),
        ("RimLight", (-2.0, 5.5, 5.8), (math.radians(58), 0, math.radians(-155)), 620.0, (0.65, 0.85, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 3.2
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 46.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((5.8, -7.8, 4.45))
    direction = Vector((0.0, -0.75, 2.75)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[MOUNT_ARMOR] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=HORSE_GLB)
    bpy.context.view_layer.update()

    horse_mesh = bpy.data.objects.get("Horse")
    if horse_mesh is None:
        raise RuntimeError(f"Could not find 'Horse' mesh in {HORSE_GLB}")

    # Create baked world-space copy of Horse mesh for accurate Shrinkwrap fitting
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = horse_mesh.evaluated_get(deps)
    fit_mesh = bpy.data.meshes.new_from_object(eval_obj)
    fit_mesh.transform(horse_mesh.matrix_world)
    fit_obj = bpy.data.objects.new("__HorseFitRef__", fit_mesh)
    link_obj(fit_obj)
    fit_obj.hide_render = True

    mats = {
        "cloth": make_mat("Mount_Cloth_Primary", (0.12, 0.36, 0.86), roughness=0.62, metallic=0.05),
        "armor": make_mat("Mount_Armor_Plate", (0.18, 0.42, 0.82), roughness=0.30, metallic=0.68, coat=0.25),
        "gold": make_mat("Mount_Gold_Trim", (0.96, 0.76, 0.24), roughness=0.24, metallic=0.92, coat=0.20),
        "leather": make_mat("Mount_Leather", (0.28, 0.16, 0.10), roughness=0.58, metallic=0.06),
        "gem": make_mat("Mount_Gem_Glow", (0.24, 0.88, 1.0), roughness=0.12, metallic=0.1, emission_srgb=(0.24, 0.88, 1.0), emission_strength=3.6),
    }

    saddle_objs = build_saddle_set(fit_obj, mats)
    peytral_objs = build_peytral_set(fit_obj, mats)
    chamfron_objs = build_chamfron_set(fit_obj, mats)

    # Remove helper fit mesh before baking/exporting
    bpy.data.objects.remove(fit_obj, do_unlink=True)

    # Export 3 separate bone-friendly GLBs (all in exact Horse-root world space!)
    export_part_glb(saddle_objs, os.path.join(OUT_DIR, "mount_saddle.glb"), "MountSaddle_AO", ao_size=1024)
    export_part_glb(peytral_objs, os.path.join(OUT_DIR, "mount_peytral.glb"), "MountPeytral_AO", ao_size=512)
    export_part_glb(chamfron_objs, os.path.join(OUT_DIR, "mount_chamfron.glb"), "MountChamfron_AO", ao_size=512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[MOUNT_ARMOR] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        render_optix_preview(os.path.join(PREVIEW_DIR, "mount_armor_preview.png"))


if __name__ == "__main__":
    main()
