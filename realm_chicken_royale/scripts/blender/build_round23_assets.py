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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round23_assets.blend")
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


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kwargs):
    bpy.ops.object.select_all(action="DESELECT")
    if kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot, **kwargs)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, rotation=rot, **kwargs)
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot, **kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, **kwargs)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_gem(name, mat, center, rx=0.05, ry=0.05, rz=0.08, sides=6, rot_euler=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, rz))
    v_bot = bm.verts.new((0.0, 0.0, -rz))
    ring = []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        ring.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, 0.0)))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], v_top))
        bm.faces.new((ring[ni], ring[i], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = center
    obj.rotation_euler = rot_euler
    obj.data.materials.append(mat)
    return obj


def build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_r = len(bm_rings)
    n_s = len(bm_rings[0])
    for i in range(n_r - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    if cyclic_u and n_r > 2:
        r0, r1 = bm_rings[-1], bm_rings[0]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    elif closed_caps and n_r >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_tapered_spike(name, mat, pts, radii, n_seg=8):
    rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up_ref = Vector((0.0, 1.0, 0.0)) if abs(tang.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        side = tang.cross(up_ref).normalized()
        up2 = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = 2.0 * math.pi * s / n_seg
            ring.append(p + side * (math.cos(a) * rad) + up2 * (math.sin(a) * rad * 0.85))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


def make_wing_lobe(name, mat, outline_xz, y_sweep, thickness=0.018):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    f_vs = []
    b_vs = []
    cx = sum(p[0] for p in outline_xz) / len(outline_xz)
    cz = sum(p[1] for p in outline_xz) / len(outline_xz)
    cy = 0.08 + abs(cx) * y_sweep
    for ox, oz in outline_xz:
        oy = 0.08 + abs(ox) * y_sweep
        f_vs.append(bm.verts.new((ox, oy + thickness * 0.5, oz)))
        b_vs.append(bm.verts.new((ox, oy - thickness * 0.5, oz)))
    cf = bm.verts.new((cx, cy + thickness * 0.85, cz))
    cb = bm.verts.new((cx, cy - thickness * 0.85, cz))
    n = len(outline_xz)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((cf, f_vs[i], f_vs[ni]))
        bm.faces.new((cb, b_vs[ni], b_vs[i]))
        bm.faces.new((f_vs[i], b_vs[i], b_vs[ni], f_vs[ni]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. PRISM CRYSTAL BUTTERFLY WINGS (6th Hero Back Accessory — acc_wings_butterfly_crystal.glb)
#    Centered at (0,0,0), +Y is behind back, +Z is up, +-X is left/right
# ---------------------------------------------------------------------------
def build_butterfly_wings():
    gold = make_mat("Bfly_FiligreeGold", (0.98, 0.82, 0.28), roughness=0.18, metallic=0.94, coat=0.30)
    wing_cyan = make_mat("Bfly_PrismCyan", (0.34, 0.90, 1.0), roughness=0.12, metallic=0.18, emission_srgb=(0.24, 0.88, 1.0), emission_strength=2.6, coat=0.65)
    wing_pink = make_mat("Bfly_SakuraCrystal", (1.0, 0.52, 0.84), roughness=0.12, metallic=0.15, emission_srgb=(1.0, 0.44, 0.82), emission_strength=2.4, coat=0.65)
    wing_violet = make_mat("Bfly_AmethystGlow", (0.68, 0.36, 1.0), roughness=0.14, metallic=0.22, emission_srgb=(0.64, 0.32, 1.0), emission_strength=2.8, coat=0.6)

    parts = []
    # Ornate central golden butterfly spine clasp + glowing prism sapphire
    parts.append(build_faceted_gem("Bfly_SpineGold", gold, (0.0, 0.068, 0.02), rx=0.055, ry=0.036, rz=0.125, sides=6))
    parts.append(build_faceted_gem("Bfly_SpineGem", wing_cyan, (0.0, 0.098, 0.02), rx=0.036, ry=0.028, rz=0.075, sides=6))

    for sgn in (-1.0, 1.0):
        tag = "R" if sgn > 0 else "L"
        # Upper broad sweeping crystal butterfly forewing
        up_pts = [
            (sgn * 0.05, 0.06),
            (sgn * 0.24, 0.34),
            (sgn * 0.54, 0.56),
            (sgn * 0.86, 0.54),
            (sgn * 0.96, 0.32),
            (sgn * 0.78, 0.08),
            (sgn * 0.42, 0.00),
            (sgn * 0.08, -0.02),
        ]
        parts.append(make_wing_lobe(f"Bfly_UpperCrystal_{tag}", wing_pink, up_pts, y_sweep=0.34, thickness=0.018))
        # Inner luminous cyan crystal heart panel on upper wing
        up_in = [
            (sgn * 0.16, 0.10),
            (sgn * 0.44, 0.40),
            (sgn * 0.74, 0.40),
            (sgn * 0.78, 0.22),
            (sgn * 0.48, 0.08),
        ]
        parts.append(make_wing_lobe(f"Bfly_UpperInner_{tag}", wing_cyan, up_in, y_sweep=0.35, thickness=0.028))

        # Lower graceful swallowtail hindwing
        lo_pts = [
            (sgn * 0.06, -0.02),
            (sgn * 0.46, -0.04),
            (sgn * 0.68, -0.22),
            (sgn * 0.56, -0.46),
            (sgn * 0.36, -0.58),
            (sgn * 0.18, -0.40),
            (sgn * 0.05, -0.18),
        ]
        parts.append(make_wing_lobe(f"Bfly_LowerCrystal_{tag}", wing_violet, lo_pts, y_sweep=0.36, thickness=0.018))

        # Sculpted golden filigree perimeter frame & wing veins
        up_frame = [(p[0], 0.08 + abs(p[0]) * 0.34, p[1]) for p in up_pts] + [(sgn * 0.05, 0.097, 0.06)]
        parts.append(build_tapered_spike(f"Bfly_UpFrame_{tag}", gold, up_frame, [0.015] * len(up_frame), n_seg=6))
        lo_frame = [(p[0], 0.08 + abs(p[0]) * 0.36, p[1]) for p in lo_pts] + [(sgn * 0.06, 0.10, -0.02)]
        parts.append(build_tapered_spike(f"Bfly_LoFrame_{tag}", gold, lo_frame, [0.013] * len(lo_frame), n_seg=6))

        # Glowing jewel eyespots on upper & lower wing lobes
        parts.append(build_faceted_gem(f"Bfly_EyeTop_{tag}", wing_cyan, (sgn * 0.64, 0.31, 0.34), rx=0.058, ry=0.026, rz=0.072, sides=6))
        parts.append(build_faceted_gem(f"Bfly_EyeBot_{tag}", wing_pink, (sgn * 0.38, 0.23, -0.32), rx=0.044, ry=0.024, rz=0.055, sides=6))

    return parts


# ---------------------------------------------------------------------------
# 2. EMERALD RANGER HOOD & FEATHER CIRCLET (6th Hero Headgear — acc_head_ranger_hood.glb)
#    Origin at head crown (0,0,0), front brow = -Y in Blender (+Z in Godot)
# ---------------------------------------------------------------------------
def build_hero_ranger_hood():
    forest_cloth = make_mat("Ranger_ForestCloak", (0.12, 0.42, 0.24), roughness=0.62, metallic=0.04)
    leather = make_mat("Ranger_LeatherTrim", (0.38, 0.22, 0.11), roughness=0.56, metallic=0.08)
    gold = make_mat("Ranger_ElvenGold", (0.96, 0.78, 0.24), roughness=0.20, metallic=0.92, coat=0.25)
    feather_em = make_mat("Ranger_EmeraldPlume", (0.20, 0.94, 0.56), roughness=0.26, metallic=0.12, emission_srgb=(0.16, 0.90, 0.52), emission_strength=2.2)
    gem = make_mat("Ranger_AmberGem", (1.0, 0.76, 0.18), roughness=0.08, metallic=0.14, emission_srgb=(1.0, 0.72, 0.16), emission_strength=3.6)

    parts = []
    # Open-front fantasy archer hood arch curving cleanly over crown & down temples (leaves face & eyes 100% clear!)
    hood_rings = []
    n_u = 22
    # Loft from front brow hood brim (-Y = -0.145) over top to tapered pointed hood tail (+Y = +0.25)
    spine_spec = [
        (-0.145, 0.025, 0.142, 0.125),
        (-0.085, 0.055, 0.148, 0.132),
        (0.000, 0.072, 0.144, 0.126),
        (0.085, 0.068, 0.130, 0.112),
        (0.155, 0.048, 0.096, 0.082),
        (0.225, 0.015, 0.046, 0.040),
        (0.275, -0.020, 0.012, 0.010),
    ]
    for cy, cz, rx, rz in spine_spec:
        ring = []
        # Horseshoe arch wrapping top & sides (from -125 deg to +125 deg around top)
        for i in range(n_u):
            a = math.radians(-125.0 + 250.0 * (i / (n_u - 1)))
            px = math.sin(a) * rx
            pz = cz + math.cos(a) * rz
            ring.append((px, cy, pz))
        # Return inner shell offset slightly inward for clean solid hood wall
        for i in range(n_u - 1, -1, -1):
            a = math.radians(-125.0 + 250.0 * (i / (n_u - 1)))
            px = math.sin(a) * (rx - 0.014)
            pz = cz + math.cos(a) * (rz - 0.014)
            ring.append((px, cy, pz))
        hood_rings.append(ring)
    parts.append(build_loft_tube("RangerHoodCowl", forest_cloth, hood_rings, closed_caps=True))

    # Golden stitched front hood rim & leather temple band
    rim_pts = []
    for i in range(17):
        a = math.radians(-118.0 + 236.0 * (i / 16.0))
        rim_pts.append((math.sin(a) * 0.147, -0.146, 0.025 + math.cos(a) * 0.130))
    parts.append(build_tapered_spike("RangerHoodGoldRim", gold, rim_pts, [0.009] * len(rim_pts), n_seg=6))

    # Sculpted leather & gold brow circlet with glowing amber leaf emblem on forehead
    band_pts = []
    for i in range(17):
        a = math.radians(-105.0 + 210.0 * (i / 16.0))
        band_pts.append((math.sin(a) * 0.136, -math.cos(a) * 0.132, 0.016))
    parts.append(build_tapered_spike("RangerBrowBand", leather, band_pts, [0.012] * len(band_pts), n_seg=6))
    parts.append(build_faceted_gem("RangerBrowBezel", gold, (0.0, -0.140, 0.032), rx=0.024, ry=0.012, rz=0.036, sides=6))
    parts.append(build_faceted_gem("RangerBrowGem", gem, (0.0, -0.148, 0.032), rx=0.016, ry=0.010, rz=0.026, sides=6))

    # Twin jaunty emerald-gold forest archer feathers pinned on right temple!
    parts.append(build_tapered_spike(
        "RangerFeatherMain",
        feather_em,
        [(0.134, -0.062, 0.042), (0.168, -0.022, 0.118), (0.195, 0.042, 0.195), (0.202, 0.105, 0.235)],
        [0.012, 0.024, 0.018, 0.003],
        n_seg=8,
    ))
    parts.append(build_tapered_spike(
        "RangerFeatherSub",
        gold,
        [(0.136, -0.056, 0.034), (0.172, -0.005, 0.082), (0.196, 0.055, 0.128)],
        [0.009, 0.014, 0.002],
        n_seg=6,
    ))
    return parts


# ---------------------------------------------------------------------------
# 3. CUTE MINI VIKING HORNED HELM (9th Chicken Hat — chicken_hat_viking_helm.glb)
#    Anchored at chicken head crown cz = 0.945 (+Y forward toward beak)
# ---------------------------------------------------------------------------
def build_chicken_viking_helm():
    iron = make_mat("Viking_BrushedSteel", (0.48, 0.52, 0.58), roughness=0.34, metallic=0.86, coat=0.18)
    gold = make_mat("Viking_NordGold", (0.98, 0.78, 0.22), roughness=0.22, metallic=0.92, coat=0.22)
    horn = make_mat("Viking_IvoryHorn", (0.96, 0.92, 0.80), roughness=0.36, metallic=0.04)
    crimson = make_mat("Viking_CrimsonPlume", (0.88, 0.16, 0.22), roughness=0.45, metallic=0.05)

    parts = []
    cz = 0.945
    # Crisp open-bottom hemisphere dome cap perched cleanly atop the chicken crown (never clips eyes!)
    mesh = bpy.data.meshes.new("Viking_DomeCap_Mesh")
    dome_obj = bpy.data.objects.new("Viking_DomeCap", mesh)
    link_obj(dome_obj)
    bm = bmesh.new()
    rings_d = []
    for ri in range(7):
        phi = (ri / 6.0) * (math.pi * 0.48) # equator -> crown apex
        r_xy = math.cos(phi) * 0.252
        z_pt = cz + 0.025 + math.sin(phi) * 0.205
        ring = []
        for si in range(20):
            a = (si / 20.0) * math.tau
            ring.append(bm.verts.new((math.cos(a) * r_xy, math.sin(a) * r_xy, z_pt)))
        rings_d.append(ring)
    v_apex = bm.verts.new((0.0, 0.0, cz + 0.236))
    for ri in range(len(rings_d) - 1):
        for si in range(20):
            ns = (si + 1) % 20
            bm.faces.new((rings_d[ri][si], rings_d[ri][ns], rings_d[ri + 1][ns], rings_d[ri + 1][si]))
    for si in range(20):
        ns = (si + 1) % 20
        bm.faces.new((rings_d[-1][si], rings_d[-1][ns], v_apex))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    dome_obj.data.materials.append(iron)
    set_smooth(dome_obj)
    parts.append(dome_obj)

    # Gold brow rim & upper-only riveted gold cross-straps
    parts.append(add_prim("torus", "Viking_GoldRim", gold, loc=(0.0, 0.0, cz + 0.028), major_radius=0.255, minor_radius=0.028))
    arch_fb = [(0.0, math.cos(a) * 0.258, cz + 0.028 + math.sin(a) * 0.212) for a in [math.pi * k / 12.0 for k in range(13)]]
    arch_lr = [(math.cos(a) * 0.258, 0.0, cz + 0.028 + math.sin(a) * 0.212) for a in [math.pi * k / 12.0 for k in range(13)]]
    parts.append(build_tapered_spike("Viking_StrapFB", gold, arch_fb, [0.018] * len(arch_fb), n_seg=6))
    parts.append(build_tapered_spike("Viking_StrapLR", gold, arch_lr, [0.018] * len(arch_lr), n_seg=6))
    # Top brass boss spike + cheeky crimson tuft plume
    parts.append(add_prim("cone", "Viking_TopSpike", gold, loc=(0.0, 0.0, cz + 0.275), vertices=12, radius1=0.055, radius2=0.008, depth=0.10))
    parts.append(add_prim("sphere", "Viking_Plume", crimson, loc=(0.0, -0.02, cz + 0.262), scale=(0.055, 0.115, 0.055), segments=12, ring_count=8))

    # Oversized adorable curved ivory Viking horns curling up on Left & Right!
    for sgn in (-1.0, 1.0):
        tag = "R" if sgn > 0 else "L"
        parts.append(add_prim("torus", f"Viking_HornBase_{tag}", gold, loc=(sgn * 0.245, 0.01, cz + 0.095), rot=(0.0, math.radians(sgn * 76.0), 0.0), major_radius=0.068, minor_radius=0.022))
        h_pts = [
            (sgn * 0.235, 0.01, cz + 0.095),
            (sgn * 0.345, 0.02, cz + 0.125),
            (sgn * 0.425, 0.05, cz + 0.215),
            (sgn * 0.415, 0.08, cz + 0.335),
            (sgn * 0.345, 0.10, cz + 0.415),
        ]
        parts.append(build_tapered_spike(f"Viking_Horn_{tag}", horn, h_pts, [0.064, 0.056, 0.044, 0.026, 0.008], n_seg=10))
    return parts


# ---------------------------------------------------------------------------
# 4. RUNIC ARCANE TELEPORT WAYSTONE (Interactive Teleporter — arcane_waystone_portal.glb)
#    Grounded at Z=0, dais radius ~1.9m, 3 curved rune monoliths around glowing portal vortex
# ---------------------------------------------------------------------------
def build_arcane_waystone_portal():
    stone = make_mat("Portal_AncientStone", (0.34, 0.36, 0.44), roughness=0.72, metallic=0.10)
    slate = make_mat("Portal_DarkSlate", (0.18, 0.20, 0.28), roughness=0.58, metallic=0.22)
    gold = make_mat("Portal_RuneGold", (0.98, 0.78, 0.24), roughness=0.20, metallic=0.92, coat=0.28)
    violet = make_mat("Portal_ArcaneViolet", (0.70, 0.28, 1.0), roughness=0.08, metallic=0.12, emission_srgb=(0.68, 0.26, 1.0), emission_strength=4.2, coat=0.6)
    cyan = make_mat("Portal_CoreCyan", (0.24, 0.94, 1.0), roughness=0.06, metallic=0.10, emission_srgb=(0.20, 0.92, 1.0), emission_strength=4.5, coat=0.6)

    parts = []
    # Stepped octagonal runic dais platform (walk/ride cleanly up onto pad!)
    parts.append(add_prim("cyl", "Portal_BaseStep1", stone, loc=(0, 0, 0.10), vertices=8, radius=2.15, depth=0.20))
    parts.append(add_prim("cyl", "Portal_BaseStep2", slate, loc=(0, 0, 0.22), vertices=8, radius=1.78, depth=0.14))
    parts.append(add_prim("torus", "Portal_FloorGoldRing", gold, loc=(0, 0, 0.30), major_radius=1.55, minor_radius=0.055))
    parts.append(add_prim("cyl", "Portal_VortexDisc", violet, loc=(0, 0, 0.285), vertices=24, radius=1.42, depth=0.04))
    parts.append(add_prim("torus", "Portal_InnerCyanRing", cyan, loc=(0, 0, 0.31), major_radius=0.92, minor_radius=0.040))

    # 3 dramatic inward-curving ancient rune obelisks spaced 120 degrees around outer perimeter (wide walk-in gaps!)
    for i in range(3):
        ang = math.radians(30.0 + i * 120.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Base stone pedestal & tilted monolithic rune spire
        parts.append(add_prim("cube", f"Portal_PillarBase_{i}", stone, loc=(ca * 1.85, sa * 1.85, 0.42), rot=(0, 0, ang), scale=(0.62, 0.72, 0.56)))
        ob_pts = [
            (ca * 1.82, sa * 1.82, 0.60),
            (ca * 1.92, sa * 1.92, 1.65),
            (ca * 1.68, sa * 1.68, 2.75),
            (ca * 1.15, sa * 1.15, 3.65),
        ]
        parts.append(build_tapered_spike(f"Portal_Monolith_{i}", stone, ob_pts, [0.28, 0.24, 0.18, 0.05], n_seg=6))
        # Glowing violet rune inlay crystal on inner face of each monolith + floating cyan crystal cap
        parts.append(build_faceted_gem(f"Portal_RuneGem_{i}", violet, (ca * 1.66, sa * 1.66, 1.75), rx=0.09, ry=0.09, rz=0.34, sides=6))
        parts.append(build_faceted_gem(f"Portal_TipGem_{i}", cyan, (ca * 1.05, sa * 1.05, 3.92), rx=0.14, ry=0.14, rz=0.26, sides=6))
        parts.append(add_prim("torus", f"Portal_GoldCollar_{i}", gold, loc=(ca * 1.88, sa * 1.88, 1.25), rot=(0, 0, ang), major_radius=0.30, minor_radius=0.04))

    # Crown golden astrolabe ring hovering high overhead uniting all 3 spires
    parts.append(add_prim("torus", "Portal_CrownGoldHalo", gold, loc=(0, 0, 3.88), major_radius=1.08, minor_radius=0.055))
    parts.append(add_prim("torus", "Portal_CrownCyanHalo", cyan, loc=(0, 0, 3.88), major_radius=0.86, minor_radius=0.032))
    return parts


def bake_ao_and_export(objs, glb_path, ao_name, res=512):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = ao_name

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")

    gpu_utils.bake_ao_and_wire_gltf([joined], img_name=ao_name, size=res, samples=16, multiply_into_albedo=False)

    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    os.makedirs(os.path.dirname(glb_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return joined


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)

    # 1. Prism Crystal Butterfly Wings
    bf_objs = build_butterfly_wings()
    bf_joined = bake_ao_and_export(bf_objs, os.path.join(OUT_DIR, "acc_wings_butterfly_crystal.glb"), "PrismButterflyWings", res=512)
    bf_joined.location = (-4.0, 0.0, 1.4)

    # 2. Emerald Ranger Hood
    rg_objs = build_hero_ranger_hood()
    rg_joined = bake_ao_and_export(rg_objs, os.path.join(OUT_DIR, "acc_head_ranger_hood.glb"), "EmeraldRangerHood", res=512)
    rg_joined.location = (-1.6, 0.0, 1.4)

    # 3. Cute Mini Viking Horned Helm (Chicken Hat #9)
    vk_objs = build_chicken_viking_helm()
    vk_joined = bake_ao_and_export(vk_objs, os.path.join(OUT_DIR, "chicken_hat_viking_helm.glb"), "ChickenVikingHelm", res=512)
    vk_joined.location = (0.4, 0.0, 0.0)

    # 4. Runic Arcane Teleport Waystone
    pt_objs = build_arcane_waystone_portal()
    pt_joined = bake_ao_and_export(pt_objs, os.path.join(OUT_DIR, "arcane_waystone_portal.glb"), "ArcaneWaystonePortal", res=512)
    pt_joined.location = (3.6, 0.0, 0.0)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED BLEND: {BLEND_OUT} ({os.path.getsize(BLEND_OUT)} bytes)")

    # Quick studio preview render of all 4 Round 23 OptiX assets
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.cycles.samples = 32
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.06, 0.08, 0.15, 1.0)
        bg.inputs[1].default_value = 0.9

    for l_name, l_loc, l_rot, l_eng, l_col in [
        ("KeyLight", (-3.5, -7.5, 6.2), (math.radians(52), 0, math.radians(-24)), 300.0, (1.0, 0.95, 0.90)),
        ("FillLight", (6.0, -5.5, 4.2), (math.radians(65), 0, math.radians(45)), 160.0, (0.65, 0.84, 1.0)),
        ("RimLight", (0.5, 7.0, 5.2), (math.radians(-55), 0, math.radians(180)), 220.0, (0.72, 0.48, 1.0)),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 4.0
        ldata.color = l_col
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    bf_joined.scale = (1.45, 1.45, 1.45)
    bf_joined.location = (-3.8, 0.0, 1.65)
    bf_joined.rotation_euler = (0.0, 0.0, math.pi)
    rg_joined.scale = (3.2, 3.2, 3.2)
    rg_joined.location = (-1.4, 0.0, 1.45)
    vk_joined.scale = (2.0, 2.0, 2.0)
    vk_joined.location = (0.4, 0.0, -0.75)
    vk_joined.rotation_euler = (0.0, 0.0, math.pi)
    pt_joined.location = (3.4, 0.5, 0.0)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 36.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (-0.1, -11.8, 3.1)
    direction = Vector((-0.1, 0.0, 1.55)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    prev_path = os.path.join(PREVIEW_DIR, "round23_assets_preview.png")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED PREVIEW: {prev_path}")


if __name__ == "__main__":
    main()
