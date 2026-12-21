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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round18_assets.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.42, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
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


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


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


def build_grid_surface(name, mat, u_steps, v_steps, eval_fn):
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
            row.append(bm.verts.new(eval_fn(u, v)))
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


def build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    n_r = len(bm_rings)
    r_count = n_r if cyclic_u else (n_r - 1)
    for ri in range(r_count):
        r0 = bm_rings[ri]
        r1 = bm_rings[(ri + 1) % n_r]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and not cyclic_u and n_r >= 2:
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


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kwargs):
    bpy.ops.object.select_all(action="DESELECT")
    if kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot, **kwargs)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, rotation=rot, **kwargs)
    elif kind == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(location=loc, rotation=rot, **kwargs)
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


def add_diamond_gem(name, mat, center, rx=0.11, ry=0.14, rz=0.06, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz * 0.45))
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


def shrinkwrap_and_solidify(obj, target_mesh, offset=0.05, thickness=0.06, bevel_w=0.012, smooth_iters=5):
    sw = obj.modifiers.new("Shrinkwrap", "SHRINKWRAP")
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.wrap_mode = "OUTSIDE"
    sw.target = target_mesh
    sw.offset = offset

    sm = obj.modifiers.new("Smooth", "SMOOTH")
    sm.factor = 0.5
    sm.iterations = smooth_iters

    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sol.use_rim = True

    if bevel_w > 0.0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel_w
        bev.segments = 2
        bev.limit_method = "ANGLE"
        bev.angle_limit = math.radians(32.0)

    apply_modifiers(obj)
    set_smooth(obj)


# ---------------------------------------------------------------------------
# 1. ROYAL WARHORSE CRUPPER BARDING + TWIN SWALLOWTAIL PENNANTS (Torso bone)
# ---------------------------------------------------------------------------
def build_crupper_banner_set(horse_mesh, mats):
    objs = []

    # 1. Contoured armored rear crupper shell wrapping horse hindquarters (y = +0.52..+1.36)
    def crupper_fn(u, v):
        # u in [0..1] front-to-back along rump, v in [0..1] left-to-right arc over back
        y = 0.50 + u * 0.88
        ang = (v - 0.5) * math.pi * 1.12
        rx = (0.64 - 0.14 * (u ** 1.3)) * (1.0 + 0.05 * math.sin(u * math.pi))
        rz = 0.62 - 0.10 * u
        x = math.sin(ang) * rx
        z_center = 2.66 - 0.08 * u
        z = z_center + math.cos(ang) * rz
        return (x, y, z)

    plate = build_grid_surface("Crupper_ArmorPlate", mats["armor"], 10, 18, crupper_fn)
    shrinkwrap_and_solidify(plate, horse_mesh, offset=0.052, thickness=0.062, bevel_w=0.012, smooth_iters=6)
    objs.append(plate)

    # 2. Flowing Cloth Flank Caparison Skirt hanging beneath crupper armor
    def skirt_fn(u, v):
        y = 0.44 + u * 0.96
        ang = (v - 0.5) * math.pi * 1.24
        rx = 0.68 - 0.10 * u + 0.04 * abs(math.sin(ang))
        rz = 0.72 - 0.08 * u
        x = math.sin(ang) * rx
        z = (2.58 - 0.10 * u) + math.cos(ang) * rz
        return (x, y, z)

    skirt = build_grid_surface("Crupper_ClothSkirt", mats["cloth"], 10, 18, skirt_fn)
    shrinkwrap_and_solidify(skirt, horse_mesh, offset=0.036, thickness=0.040, bevel_w=0.008, smooth_iters=5)
    objs.append(skirt)

    # 3. Sculpted Golden Rim Trim across top crest and rear arch
    for tag, u_band in [("FrontRim", (0.0, 0.16)), ("RearRim", (0.84, 1.0))]:
        def rim_fn(u, v, ub=u_band):
            uu = ub[0] + u * (ub[1] - ub[0])
            y = 0.50 + uu * 0.88
            ang = (v - 0.5) * math.pi * 1.12
            rx = (0.65 - 0.14 * (uu ** 1.3))
            rz = 0.63 - 0.10 * uu
            return (math.sin(ang) * rx, y, (2.66 - 0.08 * uu) + math.cos(ang) * rz)

        rim = build_grid_surface(f"Crupper_Gold{tag}", mats["gold"], 3, 18, rim_fn)
        shrinkwrap_and_solidify(rim, horse_mesh, offset=0.102, thickness=0.042, bevel_w=0.008, smooth_iters=5)
        objs.append(rim)

    # 4. Twin Flank Glowing Rune Medallions
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        objs.append(add_diamond_gem(
            f"Crupper_FlankGold_{tag}", mats["gold"],
            (side * 0.66, 0.90, 2.74), rx=0.14, ry=0.18, rz=0.06,
            rot_euler=(0.0, side * math.radians(82.0), 0.0)
        ))
        objs.append(add_diamond_gem(
            f"Crupper_FlankGem_{tag}", mats["gem"],
            (side * 0.71, 0.90, 2.74), rx=0.085, ry=0.115, rz=0.048,
            rot_euler=(0.0, side * math.radians(82.0), 0.0)
        ))

    # 5. Twin Angled Royal War-Banner Lances + Flowing Swallowtail Pennants behind Saddle
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        base_pt = Vector((side * 0.42, 0.64, 3.30))
        tip_pt = Vector((side * 0.76, 1.24, 4.78))
        axis = (tip_pt - base_pt).normalized()
        up_ref = Vector((0, 0, 1)) if abs(axis.z) < 0.95 else Vector((1, 0, 0))
        side_u = axis.cross(up_ref).normalized()
        side_v = axis.cross(side_u).normalized()

        # Lance shaft
        shaft_rings = []
        for k in range(10):
            t = k / 9.0
            c = base_pt.lerp(tip_pt, t)
            r = 0.036 * (1.0 - 0.35 * t)
            shaft_rings.append([
                c + (side_u * math.cos(s * math.tau / 10.0) + side_v * math.sin(s * math.tau / 10.0)) * r
                for s in range(10)
            ])
        objs.append(build_loft_tube(f"BannerPole_{tag}", mats["gold"], shaft_rings))

        # Lance golden spearhead finial + gem
        objs.append(add_diamond_gem(
            f"BannerTip_{tag}", mats["gem"],
            tuple(tip_pt + axis * 0.14), rx=0.06, ry=0.13, rz=0.06,
            rot_euler=(math.radians(-22.0), side * math.radians(16.0), 0.0)
        ))

        # Flowing wind-swept swallowtail cloth pennant streaming backward (+Y)
        def flag_fn(u, v, bp=base_pt, tp=tip_pt, sgn=side):
            # u along flag streaming back [0..1], v along pole attach height [0..1]
            attach = bp.lerp(tp, 0.44 + v * 0.50)
            # Swallowtail notch at u=1, v=0.5
            notch = 0.24 * (1.0 - abs(v - 0.5) * 2.0) * (u ** 1.5)
            stream_len = (0.96 - notch) * u
            wave_x = sgn * 0.05 * math.sin(u * math.pi * 2.0 + v * 0.8) * u
            droop_z = -0.18 * (u ** 1.4) + 0.04 * math.sin(u * math.pi * 2.0)
            return (attach.x + wave_x + sgn * 0.03 * u, attach.y + stream_len, attach.z + droop_z)

        flag = build_grid_surface(f"BannerPennant_{tag}", mats["cloth"], 10, 6, flag_fn)
        sol = flag.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness = 0.022
        sol.offset = 0.0
        apply_modifiers(flag)
        objs.append(flag)

    return objs


# ---------------------------------------------------------------------------
# 2. CRYSTAL UNICORN HORN & FEATHERED EAR CREST (Head bone)
# ---------------------------------------------------------------------------
def build_unicorn_horn_set(mats):
    objs = []

    # Base sits right on horse forehead crown (0, -2.74, 4.46), pointing forward-up along (-Y, +Z)
    base_pos = Vector((0.0, -2.74, 4.48))
    tip_pos = Vector((0.0, -3.56, 5.26))
    axis = (tip_pos - base_pos).normalized()
    side_u = Vector((1.0, 0.0, 0.0))
    side_v = axis.cross(side_u).normalized()

    # 1. Sculpted Spiraling Crystal Horn (fluted 6-ridge twisted spire!)
    horn_rings = []
    n_r = 26
    n_seg = 18
    for ri in range(n_r):
        t = ri / float(n_r - 1)
        center = base_pos.lerp(tip_pos, t)
        base_rad = 0.115 * ((1.0 - t) ** 0.82) + 0.008
        twist = t * math.tau * 2.6
        ring = []
        for s in range(n_seg):
            ang = (s / float(n_seg)) * math.tau
            flute = 1.0 + 0.18 * math.sin(ang * 3.0 + twist) * (1.0 - 0.65 * t)
            r = base_rad * flute
            p = center + (side_u * math.cos(ang) + side_v * math.sin(ang)) * r
            ring.append(p)
        horn_rings.append(ring)
    objs.append(build_loft_tube("Unicorn_CrystalHorn", mats["gem"], horn_rings))

    # 2. Spiraling Golden Vine Filigree Band hugging base of horn
    vine_rings = []
    for ri in range(18):
        t = ri / 17.0
        h_t = 0.03 + t * 0.42
        center = base_pos.lerp(tip_pos, h_t)
        rad = (0.118 * ((1.0 - h_t) ** 0.82) + 0.015) * 1.15
        ang_c = t * math.tau * 1.8
        pt_c = center + (side_u * math.cos(ang_c) + side_v * math.sin(ang_c)) * rad
        r_wire = 0.022 * (1.0 - 0.45 * t)
        vine_rings.append([
            pt_c + (side_u * math.cos(s * math.tau / 8.0) + axis * math.sin(s * math.tau / 8.0)) * r_wire
            for s in range(8)
        ])
    objs.append(build_loft_tube("Unicorn_GoldSpiral", mats["gold"], vine_rings))

    # 3. Ornate Golden Collar Coronet Ring at base of horn
    coronet_rings = []
    for ri in range(16):
        ang = (ri / 16.0) * math.tau
        c_pt = base_pos + axis * 0.05 + (side_u * math.cos(ang) + side_v * math.sin(ang)) * 0.145
        coronet_rings.append([
            c_pt + (axis * math.cos(s * math.tau / 8.0) + (side_u * math.cos(ang) + side_v * math.sin(ang)) * math.sin(s * math.tau / 8.0)) * 0.036
            for s in range(8)
        ])
    objs.append(build_loft_tube("Unicorn_GoldCollar", mats["gold"], coronet_rings, closed_caps=False, cyclic_u=True))

    # 4. Twin Swept-Back Pegasus Ear-Wing Crests flanking forehead
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for fi in range(3):
            f_len = 0.44 - fi * 0.07
            w_start = Vector((side * 0.18, -2.62 + fi * 0.05, 4.44 - fi * 0.06))
            w_end = Vector((side * (0.48 + fi * 0.04), -2.26 + fi * 0.09, 4.66 - fi * 0.11))
            f_rings = []
            for k in range(8):
                t = k / 7.0
                c = w_start.lerp(w_end, t)
                c.z += 0.07 * math.sin(t * math.pi)
                rx = 0.022 * math.sin(max(0.12, t) * math.pi) + 0.006
                rz = 0.055 * math.sin(max(0.12, t) * math.pi) + 0.008
                f_rings.append([
                    Vector((c.x + math.cos(a * math.tau / 8.0) * rx, c.y, c.z + math.sin(a * math.tau / 8.0) * rz))
                    for a in range(8)
                ])
            objs.append(build_loft_tube(f"Unicorn_EarWing_{tag}_{fi}", mats["gold"] if fi == 0 else mats["armor"], f_rings))

    return objs


# ---------------------------------------------------------------------------
# 3. CROWN FORGE ROYAL GUARDIAN MONUMENT (mythic_statue_hero.glb)
# ---------------------------------------------------------------------------
def build_mythic_statue_monument():
    marble = make_mat("Statue_Marble", (0.86, 0.88, 0.92), roughness=0.38, metallic=0.04, coat=0.12)
    stone = make_mat("Statue_Granite", (0.34, 0.38, 0.44), roughness=0.65, metallic=0.06)
    gold = make_mat("Statue_RoyalGold", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.92, coat=0.25)
    azure = make_mat("Statue_RoyalAzure", (0.14, 0.44, 0.92), roughness=0.35, metallic=0.35, coat=0.18)
    glow = make_mat("Statue_CrystalGlow", (0.26, 0.92, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.24, 0.92, 1.0), emission_strength=4.2)

    objs = []
    # Stepped Octagonal Dais
    objs.append(add_prim("cyl", "Mon_Base1", stone, loc=(0, 0, 0.16), vertices=8, radius=1.95, depth=0.32))
    objs.append(add_prim("cyl", "Mon_Base2", marble, loc=(0, 0, 0.46), vertices=8, radius=1.55, depth=0.30))
    objs.append(add_prim("cyl", "Mon_GoldRing1", gold, loc=(0, 0, 0.62), vertices=16, radius=1.34, depth=0.08))

    # Central Tapered Pedestal Column
    objs.append(add_prim("cone", "Mon_Pedestal", marble, loc=(0, 0, 1.38), vertices=8, radius1=1.08, radius2=0.82, depth=1.50))
    objs.append(add_prim("cyl", "Mon_Cap", gold, loc=(0, 0, 2.18), vertices=8, radius=0.96, depth=0.14))

    # 4 Heraldic Azure Shields + Corner Lantern Pylons
    for i in range(4):
        ang = i * (math.pi * 0.5) + math.pi * 0.25
        px, py = math.cos(ang) * 1.48, math.sin(ang) * 1.48
        objs.append(add_prim("cyl", f"Mon_Pylon_{i}", stone, loc=(px, py, 0.88), vertices=6, radius=0.18, depth=0.90))
        objs.append(add_prim("cyl", f"Mon_PylonCap_{i}", gold, loc=(px, py, 1.36), vertices=6, radius=0.22, depth=0.08))
        objs.append(add_diamond_gem(f"Mon_Lantern_{i}", glow, (px, py, 1.56), rx=0.11, ry=0.11, rz=0.17))

        # Cardinal shield crests on pedestal faces
        c_ang = i * (math.pi * 0.5)
        sx, sy = math.cos(c_ang) * 0.96, math.sin(c_ang) * 0.96
        objs.append(add_diamond_gem(f"Mon_Shield_{i}", azure, (sx, sy, 1.42), rx=0.24, ry=0.24, rz=0.32))

    # Gilded Royal Chicken Guardian Emblem Sculpture atop pedestal (z = 2.25..4.15)
    objs.append(add_prim("sphere", "Mon_ChickenBody", gold, loc=(0, 0, 2.86), scale=(0.54, 0.56, 0.68), segments=24, ring_count=16))
    objs.append(add_prim("cone", "Mon_ChickenBeak", gold, loc=(0, -0.58, 2.94), rot=(math.radians(92), 0, 0), vertices=12, radius1=0.17, radius2=0.015, depth=0.30))
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        objs.append(add_prim("sphere", f"Mon_ChickenEye_{tag}", glow, loc=(side * 0.21, -0.46, 3.10), scale=(0.085, 0.065, 0.095), segments=14, ring_count=10))
    objs.append(add_prim("sphere", "Mon_ChickenComb", azure, loc=(0, -0.04, 3.58), scale=(0.12, 0.22, 0.16), segments=14, ring_count=10))
    objs.append(add_prim("cyl", "Mon_ChickenCrownBase", gold, loc=(0, 0.04, 3.54), vertices=12, radius=0.20, depth=0.12))
    for ci in range(5):
        ca = (ci / 5.0) * math.tau
        objs.append(add_prim("cone", f"Mon_CrownSpire_{ci}", gold, loc=(math.cos(ca) * 0.17, 0.04 + math.sin(ca) * 0.17, 3.68), vertices=6, radius1=0.055, radius2=0.008, depth=0.20))

    # Sweeping Outspread Heraldic Golden Wings (left & right)
    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"
        for fi in range(4):
            w_start = Vector((side * 0.42, 0.06, 2.84 + fi * 0.12))
            w_end = Vector((side * (1.28 - fi * 0.08), 0.26, 3.44 - fi * 0.22))
            rings = []
            for k in range(8):
                t = k / 7.0
                c = w_start.lerp(w_end, t)
                c.z += 0.14 * math.sin(t * math.pi)
                rx = 0.045 * math.sin(max(0.15, t) * math.pi) + 0.015
                rz = 0.12 * math.sin(max(0.15, t) * math.pi) + 0.02
                rings.append([
                    Vector((c.x, c.y + math.cos(a * math.tau / 8.0) * rx, c.z + math.sin(a * math.tau / 8.0) * rz))
                    for a in range(8)
                ])
            objs.append(build_loft_tube(f"Mon_Wing_{tag}_{fi}", gold if fi % 2 == 0 else azure, rings))

    # Radiant Sun-Halo Ring behind sculpture
    halo = add_prim("torus", "Mon_SunHalo", glow, loc=(0, 0.30, 3.16), rot=(math.radians(90), 0, 0), major_radius=1.02, minor_radius=0.055, major_segments=36, minor_segments=10)
    objs.append(halo)
    objs.append(add_prim("torus", "Mon_GoldHaloOuter", gold, loc=(0, 0.30, 3.16), rot=(math.radians(90), 0, 0), major_radius=1.14, minor_radius=0.045, major_segments=36, minor_segments=10))

    return objs


# ---------------------------------------------------------------------------
# 4. TIMBER MILL WIND CRYSTAL SPIRE (wind_crystal_spire.glb)
# ---------------------------------------------------------------------------
def build_wind_crystal_spire():
    stone = make_mat("Spire_PaleStone", (0.72, 0.74, 0.70), roughness=0.68, metallic=0.04)
    timber = make_mat("Spire_DarkTimber", (0.34, 0.21, 0.11), roughness=0.62, metallic=0.06)
    gold = make_mat("Spire_BrassGold", (0.94, 0.74, 0.26), roughness=0.26, metallic=0.88, coat=0.18)
    emerald = make_mat("Spire_WindCrystal", (0.18, 0.96, 0.72), roughness=0.10, metallic=0.08, emission_srgb=(0.16, 0.95, 0.72), emission_strength=4.4)

    objs = []
    # Stone Pedestal
    objs.append(add_prim("cyl", "Spire_Base1", stone, loc=(0, 0, 0.22), vertices=8, radius=1.50, depth=0.44))
    objs.append(add_prim("cyl", "Spire_Base2", stone, loc=(0, 0, 0.62), vertices=8, radius=1.12, depth=0.40))
    objs.append(add_prim("cyl", "Spire_BrassBand", gold, loc=(0, 0, 0.84), vertices=16, radius=1.16, depth=0.08))

    # 3 Interlocking Spiral Timber & Brass Ribs rising around hovering crystal
    for ri in range(3):
        ang0 = ri * (math.tau / 3.0)
        rib_rings = []
        for k in range(20):
            t = k / 19.0
            ang = ang0 + t * math.pi * 1.18
            rad = 0.92 * (1.0 - 0.72 * t) + 0.22 * math.sin(t * math.pi)
            z = 0.82 + t * 3.55
            c = Vector((math.cos(ang) * rad, math.sin(ang) * rad, z))
            r_thick = 0.12 * (1.0 - 0.45 * t)
            rib_rings.append([
                c + Vector((math.cos(s * math.tau / 8.0) * r_thick, math.sin(s * math.tau / 8.0) * r_thick, 0.0))
                for s in range(8)
            ])
        objs.append(build_loft_tube(f"Spire_SpiralRib_{ri}", timber if ri != 1 else gold, rib_rings))

    # Hovering Faceted Wind Crystal Heart
    objs.append(add_diamond_gem("Spire_WindCrystalCore", emerald, (0, 0, 2.55), rx=0.42, ry=0.42, rz=0.92))
    # Upper Mini Crown Crystal
    objs.append(add_diamond_gem("Spire_TopCrystal", emerald, (0, 0, 4.56), rx=0.18, ry=0.18, rz=0.36))

    # Twin Intersecting Golden Astrolabe Rings orbiting the heart crystal
    objs.append(add_prim("torus", "Spire_AstroRing1", gold, loc=(0, 0, 2.55), rot=(math.radians(58), math.radians(22), 0), major_radius=0.86, minor_radius=0.042, major_segments=32, minor_segments=10))
    objs.append(add_prim("torus", "Spire_AstroRing2", gold, loc=(0, 0, 2.55), rot=(math.radians(-52), math.radians(-28), 0), major_radius=0.72, minor_radius=0.036, major_segments=32, minor_segments=10))

    return objs


def export_part_glb(objs, out_path, ao_name, ao_size=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=0.55,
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
    print(f"[ROUND18] Exported {out_path} ({os.path.getsize(out_path)} bytes)")


def render_optix_preview(groups, out_png):
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("Round18PreviewWorld")
    scene.world = world
    if hasattr(world, "use_nodes") and not world.use_nodes:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.08, 0.12, 0.20, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Position the 3 preview islands side-by-side: Horse+Crupper+Unicorn, Crown Monument, Wind Spire
    for grp, offset_x, scale_f in groups:
        for o in grp:
            o.location.x += offset_x
            if scale_f != 1.0:
                o.scale *= scale_f

    bpy.ops.mesh.primitive_plane_add(size=32.0, location=(0.0, 0.0, 0.0))
    fl = bpy.context.active_object
    fl.data.materials.append(make_mat("StudioFloor", (0.14, 0.18, 0.24), roughness=0.48, metallic=0.12))

    for name, loc, rot, energy, col in [
        ("KeyLight", (6.5, -10.5, 9.5), (math.radians(52), 0, math.radians(28)), 2200.0, (1.0, 0.96, 0.88)),
        ("FillLight", (-8.0, -7.0, 6.0), (math.radians(64), 0, math.radians(-48)), 900.0, (0.70, 0.88, 1.0)),
        ("RimLight", (0.0, 8.5, 7.5), (math.radians(55), 0, math.radians(180)), 1400.0, (0.55, 0.88, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 4.5
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 40.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((-0.2, -14.2, 4.35))
    direction = Vector((-0.2, 0.0, 2.20)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[ROUND18] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # Import Horse.glb as exact spatial reference for mount gear
    bpy.ops.import_scene.gltf(filepath=HORSE_GLB)
    bpy.context.view_layer.update()
    horse_mesh = bpy.data.objects.get("Horse")
    if horse_mesh is None:
        raise RuntimeError(f"Could not find 'Horse' mesh in {HORSE_GLB}")
    horse_objs = [o for o in bpy.data.objects]

    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = horse_mesh.evaluated_get(deps)
    fit_mesh = bpy.data.meshes.new_from_object(eval_obj)
    fit_mesh.transform(horse_mesh.matrix_world)
    fit_obj = bpy.data.objects.new("__HorseFitRef__", fit_mesh)
    link_obj(fit_obj)
    fit_obj.hide_render = True

    mount_mats = {
        "cloth": make_mat("Mount_Cloth_Primary", (0.12, 0.36, 0.86), roughness=0.62, metallic=0.05),
        "armor": make_mat("Mount_Armor_Plate", (0.20, 0.44, 0.86), roughness=0.28, metallic=0.72, coat=0.25),
        "gold": make_mat("Mount_Gold_Trim", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92, coat=0.22),
        "gem": make_mat("Mount_Gem_Glow", (0.28, 0.94, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.24, 0.92, 1.0), emission_strength=4.2),
    }

    crupper_objs = build_crupper_banner_set(fit_obj, mount_mats)
    unicorn_objs = build_unicorn_horn_set(mount_mats)
    bpy.data.objects.remove(fit_obj, do_unlink=True)

    # Export mount pieces cleanly in exact Horse-root world coordinates
    export_part_glb(crupper_objs, os.path.join(OUT_DIR, "mount_crupper_banner.glb"), "MountCrupper_AO", ao_size=512)
    export_part_glb(unicorn_objs, os.path.join(OUT_DIR, "mount_unicorn_horn.glb"), "MountUnicorn_AO", ao_size=512)

    # Build & export World Landmarks at clean origin (0,0,0)
    monument_objs = build_mythic_statue_monument()
    export_part_glb(monument_objs, os.path.join(OUT_DIR, "mythic_statue_hero.glb"), "MythicMonument_AO", ao_size=512)

    spire_objs = build_wind_crystal_spire()
    export_part_glb(spire_objs, os.path.join(OUT_DIR, "wind_crystal_spire.glb"), "WindSpire_AO", ao_size=512)

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"[ROUND18] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        # Parent Horse + new mount gear under a single clean Empty rig so transforms stay locked
        rig = bpy.data.objects.new("HorsePreviewRig", None)
        link_obj(rig)
        horse_root_objs = [o for o in horse_objs if o.parent is None]
        for o in horse_root_objs:
            if o.animation_data:
                o.animation_data_clear()
            o.parent = rig
        for o in crupper_objs + unicorn_objs:
            o.parent = rig
        rig.scale = (0.64, 0.64, 0.64)
        rig.rotation_euler = (0.0, 0.0, math.radians(-52.0))
        rig.location = (-4.3, 0.0, 0.0)
        for o in monument_objs:
            o.location.x += 0.2
        for o in spire_objs:
            o.location.x += 4.6
        render_optix_preview([], os.path.join(PREVIEW_DIR, "round18_assets_preview.png"))


if __name__ == "__main__":
    main()
