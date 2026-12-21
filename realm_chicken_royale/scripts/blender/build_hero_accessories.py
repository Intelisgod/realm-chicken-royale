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
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "hero_accessories.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.40, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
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


def add_crystal(name, mat, loc, rx=0.05, ry=0.05, rz=0.14, rot=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    top = bm.verts.new((0.0, 0.0, rz))
    bot = bm.verts.new((0.0, 0.0, -rz * 0.65))
    mid = []
    for k in range(6):
        a = (k / 6.0) * math.tau
        mid.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
    for k in range(6):
        kn = (k + 1) % 6
        bm.faces.new((mid[k], mid[kn], top))
        bm.faces.new((mid[kn], mid[k], bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, "XYZ")
    return obj


def make_sculpted_feather(name, mat, length, width, thickness, arch, base_pos, rot_euler):
    """Build a gracefully curved, beveled diamond-tapered fantasy wing feather."""
    rings = []
    steps = 9
    for i in range(steps):
        t = i / float(steps - 1)
        # Elegant silhouette: narrow root -> lush mid-blade -> sharp aerodynamic tip
        w = width * math.sin(max(0.06, t) ** 0.78 * math.pi)
        w = max(0.004, w)
        th = thickness * (1.0 - 0.65 * t)
        z = -t * length
        y = arch * (t * t)
        # 6-point diamond airfoil cross-section with central quill ridge
        ring = [
            Vector((0.0, y + th * 1.15, z)),
            Vector((w * 0.55, y + th * 0.45, z)),
            Vector((w, y, z)),
            Vector((0.0, y - th * 0.75, z)),
            Vector((-w, y, z)),
            Vector((-w * 0.55, y + th * 0.45, z)),
        ]
        rings.append(ring)
    obj = build_loft_tube(name, mat, rings, closed_caps=True)
    obj.location = Vector(base_pos)
    obj.rotation_euler = Euler(rot_euler, "XYZ")
    return obj


def build_seraph_wings(mats):
    """
    Build Royal Celestial Valkyrie / Seraph Wings centered at (0,0,0).
    In Blender: -Y is hero front, +Y is hero back, +Z is up, +-X is left/right.
    """
    objs = []

    # 1. Central Back Wing-Clasp Medallion + Glowing Core Gem
    clasp = add_crystal("Wings_CenterClasp", mats["gold"], (0.0, 0.04, 0.02), rx=0.072, ry=0.038, rz=0.105)
    objs.append(clasp)
    core_gem = add_crystal("Wings_CenterGem", mats["gem"], (0.0, 0.068, 0.02), rx=0.042, ry=0.028, rz=0.068)
    objs.append(core_gem)

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"

        # 2. Main Sculpted Golden Wing-Arch Spine (dramatic S-curve sweeping out, up, and back!)
        arch_pts = []
        arch_rings = []
        n_pts = 16
        for i in range(n_pts):
            t = i / float(n_pts - 1)
            x = side * (0.05 + t * 0.68 + 0.08 * math.sin(t * math.pi))
            y = 0.05 + (t ** 1.25) * 0.34 + 0.04 * math.sin(t * math.pi)
            z = 0.04 + math.sin(t * math.pi * 0.78) * 0.44 - (t ** 2.2) * 0.14
            arch_pts.append(Vector((x, y, z)))
            rad = 0.032 * (1.0 - 0.62 * t) + 0.008
            ring = []
            for s in range(8):
                a = (s / 8.0) * math.tau
                ring.append(Vector((x, y + math.cos(a) * rad, z + math.sin(a) * rad * 1.15)))
            arch_rings.append(ring)
        objs.append(build_loft_tube(f"Wings_GoldArch_{tag}", mats["gold"], arch_rings))

        # Ornate Golden Upper Wing Crest / Talon at apex
        apex = arch_pts[7]
        crest = add_crystal(
            f"Wings_ApexCrest_{tag}",
            mats["gold"],
            (apex.x, apex.y + 0.02, apex.z + 0.07),
            rx=0.032,
            ry=0.024,
            rz=0.11,
            rot=(math.radians(-18.0), side * math.radians(28.0), 0.0),
        )
        objs.append(crest)

        # 3. Tier 1 — Primary Long Sculpted Flight Feathers (8 sweeping plumes per wing!)
        for k in range(8):
            frac = k / 7.0
            idx = min(n_pts - 1, 3 + int(frac * (n_pts - 4)))
            base = arch_pts[idx]
            flen = 0.44 + 0.34 * math.sin(frac * math.pi * 0.75 + 0.35)
            fwidth = 0.052 + 0.016 * (1.0 - frac * 0.4)
            # Fan outward and slightly backward
            yaw_z = side * math.radians(16.0 + frac * 18.0)
            roll_y = side * math.radians(-(12.0 + frac * 48.0))
            pitch_x = math.radians(12.0 + frac * 14.0)
            fmat = mats["gem"] if k in (6, 7) else mats["feather"]
            feath = make_sculpted_feather(
                f"Wings_PrimFeather_{tag}_{k}",
                fmat,
                length=flen,
                width=fwidth,
                thickness=0.014,
                arch=0.07,
                base_pos=base,
                rot_euler=(pitch_x, roll_y, yaw_z),
            )
            objs.append(feath)

        # 4. Tier 2 — Mid-Layer Covert Feathers (6 lush overlapping feathers for rich volume!)
        for k in range(6):
            frac = k / 5.0
            idx = min(n_pts - 2, 2 + int(frac * (n_pts - 6)))
            base = arch_pts[idx] + Vector((0.0, 0.032, -0.02))
            flen = 0.28 + 0.18 * math.sin(frac * math.pi * 0.8 + 0.2)
            yaw_z = side * math.radians(20.0 + frac * 14.0)
            roll_y = side * math.radians(-(14.0 + frac * 38.0))
            pitch_x = math.radians(16.0 + frac * 10.0)
            feath = make_sculpted_feather(
                f"Wings_MidFeather_{tag}_{k}",
                mats["feather"],
                length=flen,
                width=0.048,
                thickness=0.013,
                arch=0.055,
                base_pos=base,
                rot_euler=(pitch_x, roll_y, yaw_z),
            )
            objs.append(feath)

        # 5. Tier 3 — Upper Gold-Accented Shoulder Plumes (4 gilded coverts framing the top arch)
        for k in range(4):
            frac = k / 3.0
            idx = 1 + int(frac * 6)
            base = arch_pts[idx] + Vector((0.0, 0.048, 0.01))
            flen = 0.19 + 0.08 * frac
            yaw_z = side * math.radians(22.0 + frac * 10.0)
            roll_y = side * math.radians(-(18.0 + frac * 32.0))
            pitch_x = math.radians(18.0)
            feath = make_sculpted_feather(
                f"Wings_GoldPlume_{tag}_{k}",
                mats["gold"],
                length=flen,
                width=0.036,
                thickness=0.012,
                arch=0.035,
                base_pos=base,
                rot_euler=(pitch_x, roll_y, yaw_z),
            )
            objs.append(feath)

    return objs


def build_arcane_halo(mats):
    """
    Build Floating Arcane Crystal Rune Halo centered behind hero's upper back at (0,0,0).
    In Blender: +Y is behind back, +Z is up, +-X is left/right.
    """
    objs = []
    ring_y = 0.14
    ring_z = 0.18

    # 1. Outer Beveled Golden Runic Halo Ring (radius 0.45m)
    outer_rings = []
    n_seg = 40
    for i in range(n_seg + 1):
        a = (i / float(n_seg)) * math.tau
        cx = math.cos(a) * 0.45
        cz = ring_z + math.sin(a) * 0.45
        nx, nz = math.cos(a), math.sin(a)
        rad_r = 0.026
        rad_y = 0.016
        ring = []
        for s in range(8):
            sa = (s / 8.0) * math.tau
            ring.append(Vector((cx + nx * math.cos(sa) * rad_r, ring_y + math.sin(sa) * rad_y, cz + nz * math.cos(sa) * rad_r)))
        outer_rings.append(ring)
    objs.append(build_loft_tube("Halo_OuterGoldRing", mats["gold"], outer_rings, closed_caps=False))

    # 2. Inner Glowing Arcane Energy Ring (radius 0.32m)
    inner_rings = []
    for i in range(n_seg + 1):
        a = (i / float(n_seg)) * math.tau
        cx = math.cos(a) * 0.32
        cz = ring_z + math.sin(a) * 0.32
        nx, nz = math.cos(a), math.sin(a)
        rad_r = 0.014
        ring = []
        for s in range(8):
            sa = (s / 8.0) * math.tau
            ring.append(Vector((cx + nx * math.cos(sa) * rad_r, ring_y + 0.015 + math.sin(sa) * rad_r, cz + nz * math.cos(sa) * rad_r)))
        inner_rings.append(ring)
    objs.append(build_loft_tube("Halo_InnerEnergyRing", mats["gem"], inner_rings, closed_caps=False))

    # 3. 8 Golden Compass Spikes + 6 Floating Faceted Arcane Crystals radiating around halo!
    for k in range(8):
        a = (k / 8.0) * math.tau + math.pi / 8.0
        sx = math.cos(a) * 0.50
        sz = ring_z + math.sin(a) * 0.50
        sp = add_crystal(
            f"Halo_GoldSpike_{k}",
            mats["gold"],
            (sx, ring_y, sz),
            rx=0.024,
            ry=0.016,
            rz=0.095 if (k % 2 == 0) else 0.068,
            rot=(0.0, -(a - math.pi * 0.5), 0.0),
        )
        objs.append(sp)

    for k in range(6):
        a = (k / 6.0) * math.tau + math.pi / 6.0
        r_c = 0.62 if (k % 2 == 0) else 0.57
        cx = math.cos(a) * r_c
        cz = ring_z + math.sin(a) * r_c
        # Golden crystal cradle + glowing sapphire crystal shard
        cradle = add_crystal(
            f"Halo_CrystalBase_{k}",
            mats["gold"],
            (cx * 0.88, ring_y + 0.01, ring_z + (cz - ring_z) * 0.88),
            rx=0.036,
            ry=0.026,
            rz=0.055,
            rot=(0.0, -(a - math.pi * 0.5), 0.0),
        )
        objs.append(cradle)
        crys = add_crystal(
            f"Halo_ManaCrystal_{k}",
            mats["gem"],
            (cx, ring_y + 0.025, cz),
            rx=0.044,
            ry=0.034,
            rz=0.135,
            rot=(0.0, -(a - math.pi * 0.5), 0.0),
        )
        objs.append(crys)

    # Central Back Star Emblem
    objs.append(add_crystal("Halo_CenterGold", mats["gold"], (0.0, ring_y - 0.03, ring_z), rx=0.09, ry=0.028, rz=0.09))
    objs.append(add_crystal("Halo_CenterGem", mats["gem"], (0.0, ring_y - 0.005, ring_z), rx=0.052, ry=0.024, rz=0.052))

    return objs


def _make_dragon_membrane(name, mat, p_root, p_tip_a, p_tip_b, scallop_depth=0.14):
    """Build a gracefully scalloped, curved, solidified dragon wing membrane panel between two finger spars."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    u_steps, v_steps = 8, 8
    grid = []
    for iu in range(u_steps + 1):
        u = iu / float(u_steps)  # 0 at root -> 1 at trailing edge
        row = []
        for iv in range(v_steps + 1):
            v = iv / float(v_steps)  # 0 along rib A -> 1 along rib B
            pa = p_root.lerp(p_tip_a, u)
            pb = p_root.lerp(p_tip_b, u)
            pt = pa.lerp(pb, v)
            # Concave scalloped trailing arch + gentle aerodynamic billow
            arch = math.sin(v * math.pi)
            dir_in = (p_root - pt).normalized() if (p_root - pt).length > 1e-4 else Vector((0, 0, 1))
            pt = pt + dir_in * (scallop_depth * (u ** 1.75) * arch)
            pt.y += 0.038 * math.sin(u * math.pi) * arch
            row.append(bm.verts.new(pt))
        grid.append(row)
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
    sol = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    sol.thickness = 0.014
    sol.offset = 0.0
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=sol.name)
    set_smooth(obj)
    return obj


def _make_tapered_spar(name, mat, pts, r0=0.028, r1=0.008):
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        t = i / float(max(1, n - 1))
        r = r0 * (1.0 - t) + r1 * t
        ring = []
        for s in range(8):
            a = (s / 8.0) * math.tau
            ring.append(Vector((p.x + math.cos(a) * r * 0.75, p.y + math.cos(a) * r, p.z + math.sin(a) * r)))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


def build_dragon_wings(mats):
    """
    Build Fantasy Dragon Monarch Wings centered at (0,0,0).
    In Blender: +Y is behind back, +Z is up, +-X is left/right.
    """
    objs = []

    # Central Draconic Spine Crest + Glowing Core Gem
    objs.append(add_crystal("Dragon_CenterCrest", mats["gold"], (0.0, 0.045, 0.02), rx=0.075, ry=0.040, rz=0.115))
    objs.append(add_crystal("Dragon_CenterGem", mats["gem"], (0.0, 0.078, 0.02), rx=0.044, ry=0.030, rz=0.072))

    for side in (-1.0, 1.0):
        tag = "L" if side > 0 else "R"

        # 1. Primary Sweeping Wing-Bone Arm (Shoulder -> High Apex Joint -> Swept Outer Wingtip)
        p_sh = Vector((side * 0.06, 0.06, 0.04))
        p_mid = Vector((side * 0.24, 0.14, 0.28))
        p_apex = Vector((side * 0.44, 0.22, 0.48))
        p_outer_mid = Vector((side * 0.72, 0.30, 0.44))
        p_tip = Vector((side * 0.96, 0.42, 0.30))
        objs.append(_make_tapered_spar(f"Dragon_MainBone_{tag}", mats["gold"], [p_sh, p_mid, p_apex, p_outer_mid, p_tip], 0.032, 0.010))

        # Glowing Energy Vein running just below the upper wing arch
        vein_pts = [p + Vector((0.0, 0.018, -0.026)) for p in [p_mid, p_apex, p_outer_mid, p_tip]]
        objs.append(_make_tapered_spar(f"Dragon_EnergyVein_{tag}", mats["gem"], vein_pts, 0.014, 0.006))

        # Dramatic Curved Golden Wing-Claw Spur on the Apex!
        claw_pts = [
            p_apex,
            p_apex + Vector((side * 0.03, 0.01, 0.11)),
            p_apex + Vector((side * 0.07, -0.03, 0.19)),
        ]
        objs.append(_make_tapered_spar(f"Dragon_ApexClaw_{tag}", mats["gold"], claw_pts, 0.024, 0.004))

        # 2. 4 Radiating Wing-Finger Ribs from Apex & Shoulder
        tip_f1 = Vector((side * 0.92, 0.44, -0.10))
        tip_f2 = Vector((side * 0.68, 0.38, -0.34))
        tip_f3 = Vector((side * 0.38, 0.28, -0.44))
        tip_in = Vector((side * 0.12, 0.14, -0.32))

        for idx, (r_start, r_end, rad0) in enumerate([
            (p_apex, tip_f1, 0.019),
            (p_apex, tip_f2, 0.018),
            (p_apex, tip_f3, 0.016),
            (p_sh, tip_in, 0.014),
        ]):
            mid_p = r_start.lerp(r_end, 0.5) + Vector((0.0, 0.03, 0.02))
            objs.append(_make_tapered_spar(f"Dragon_FingerRib_{tag}_{idx}", mats["gold"], [r_start, mid_p, r_end], rad0, 0.005))

        # 3. 4 Continuous Scalloped Wing Membranes (zero gaps along wing arm!)
        objs.append(_make_dragon_membrane(f"Dragon_Web_{tag}_0", mats["wing"], p_apex, p_tip, tip_f1, 0.13))
        objs.append(_make_dragon_membrane(f"Dragon_Web_{tag}_1", mats["wing"], p_apex, tip_f1, tip_f2, 0.16))
        objs.append(_make_dragon_membrane(f"Dragon_Web_{tag}_2", mats["wing"], p_apex, tip_f2, tip_f3, 0.15))
        # Inner wing web spans smoothly along shoulder-to-apex arm down to tip_in..tip_f3
        m_in = bpy.data.meshes.new(f"Dragon_Web_{tag}_3_Mesh")
        o_in = bpy.data.objects.new(f"Dragon_Web_{tag}_3", m_in)
        link_obj(o_in)
        bm_in = bmesh.new()
        g_in = []
        for iu in range(9):
            u = iu / 8.0
            row = []
            for iv in range(9):
                v = iv / 8.0
                top_pt = p_sh.lerp(p_apex, v)
                bot_pt = tip_in.lerp(tip_f3, v)
                pt = top_pt.lerp(bot_pt, u)
                arch = math.sin(v * math.pi)
                pt.z += 0.13 * (u ** 1.7) * arch
                pt.y += 0.032 * math.sin(u * math.pi) * arch
                row.append(bm_in.verts.new(pt))
            g_in.append(row)
        for iu in range(8):
            for iv in range(8):
                bm_in.faces.new((g_in[iu][iv], g_in[iu + 1][iv], g_in[iu + 1][iv + 1], g_in[iu][iv + 1]))
        bmesh.ops.recalc_face_normals(bm_in, faces=bm_in.faces)
        bm_in.to_mesh(m_in)
        bm_in.free()
        o_in.data.materials.append(mats["wing"])
        sol_in = o_in.modifiers.new(name="Solidify", type="SOLIDIFY")
        sol_in.thickness = 0.014
        sol_in.offset = 0.0
        bpy.ops.object.select_all(action="DESELECT")
        o_in.select_set(True)
        bpy.context.view_layer.objects.active = o_in
        bpy.ops.object.modifier_apply(modifier=sol_in.name)
        set_smooth(o_in)
        objs.append(o_in)

    return objs


def export_accessory(objs, glb_path, ao_name):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=ao_name,
        size=1024,
        samples=16,
        ao_node_samples=16,
        distance=0.35,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[HERO_ACC] Exported {glb_path} ({os.path.getsize(glb_path)} bytes)")


def render_optix_preview(wings_objs, halo_objs, out_png, dragon_objs=None):
    if dragon_objs is not None and not wings_objs and not halo_objs:
        pass  # Center dragon wings alone for crisp solo showcase!
    else:
        for o in wings_objs:
            o.location.x -= 0.92
        for o in halo_objs:
            o.location.x += 0.92

    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=64, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 760
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("AccPreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.10, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    for name, loc, rot, energy, col in [
        ("KeyLight", (2.2, 4.2, 3.0), (math.radians(-62), 0, math.radians(155)), 420.0, (1.0, 0.96, 0.88)),
        ("FillLight", (-2.8, 3.4, 1.8), (math.radians(-70), 0, math.radians(-145)), 210.0, (0.72, 0.86, 1.0)),
        ("RimLight", (0.0, -3.6, 2.5), (math.radians(55), 0, 0), 320.0, (0.65, 0.88, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 2.0
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, 3.65, 0.45))
    direction = Vector((0.0, 0.12, 0.08)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    bpy.ops.render.render(write_still=True)
    print(f"[HERO_ACC] Saved OptiX studio preview: {out_png}")


def main():
    render_preview = "--render-preview" in sys.argv
    dragon_only = "--dragon-only" in sys.argv
    bpy.ops.wm.read_factory_settings(use_empty=True)

    wings_objs = []
    halo_objs = []
    if not dragon_only:
        mats = {
            "feather": make_mat("Acc_Wing_Primary", (0.86, 0.93, 1.0), roughness=0.34, metallic=0.12, coat=0.35),
            "gold": make_mat("Acc_Gold_Trim", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92, coat=0.22),
            "gem": make_mat("Acc_Gem_Glow", (0.28, 0.90, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.28, 0.90, 1.0), emission_strength=3.8),
        }
        wings_objs = build_seraph_wings(mats)
        export_accessory(wings_objs, os.path.join(OUT_DIR, "acc_wings_seraph.glb"), "AccWingsSeraph_AO")

        mats_halo = {
            "gold": make_mat("Acc_Gold_Trim_Halo", (0.98, 0.78, 0.24), roughness=0.22, metallic=0.92, coat=0.22),
            "gem": make_mat("Acc_Gem_Glow_Halo", (0.28, 0.90, 1.0), roughness=0.10, metallic=0.10, emission_srgb=(0.28, 0.90, 1.0), emission_strength=3.8),
        }
        halo_objs = build_arcane_halo(mats_halo)
        export_accessory(halo_objs, os.path.join(OUT_DIR, "acc_arcane_halo.glb"), "AccArcaneHalo_AO")

    mats_dragon = {
        "wing": make_mat("Acc_Wing_DragonMembrane", (0.72, 0.14, 0.20), roughness=0.36, metallic=0.18, coat=0.30),
        "gold": make_mat("Acc_Gold_Trim_Dragon", (0.98, 0.76, 0.22), roughness=0.22, metallic=0.92, coat=0.22),
        "gem": make_mat("Acc_Gem_Glow_Dragon", (1.0, 0.46, 0.12), roughness=0.12, metallic=0.10, emission_srgb=(1.0, 0.46, 0.12), emission_strength=3.8),
    }
    dragon_objs = build_dragon_wings(mats_dragon)
    export_accessory(dragon_objs, os.path.join(OUT_DIR, "acc_wings_dragon.glb"), "AccWingsDragon_AO")

    if not dragon_only:
        os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
        print(f"[HERO_ACC] Saved source .blend: {BLEND_OUT}")

    if render_preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        out_name = "dragon_wings_preview.png" if dragon_only else "hero_accessories_preview.png"
        render_optix_preview(wings_objs, halo_objs, os.path.join(PREVIEW_DIR, out_name), dragon_objs)


if __name__ == "__main__":
    main()
