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
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round22_assets.blend")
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


# ---------------------------------------------------------------------------
# 1. CUTE SAKURA BLOSSOM FLOWER CROWN (7th Chicken Hat — chicken_hat_flower_crown.glb)
#    Anchored at chicken head crown cz = 0.945 (+Y forward toward beak)
# ---------------------------------------------------------------------------
def build_chicken_flower_crown():
    vine = make_mat("Flower_VineGreen", (0.20, 0.56, 0.24), roughness=0.60, metallic=0.02)
    leaf = make_mat("Flower_LeafBright", (0.30, 0.74, 0.32), roughness=0.52, metallic=0.02)
    petal_pink = make_mat("Flower_SakuraPink", (1.0, 0.62, 0.78), roughness=0.38, metallic=0.02, coat=0.15)
    petal_cream = make_mat("Flower_BlossomCream", (1.0, 0.92, 0.78), roughness=0.38, metallic=0.02)
    pollen_gold = make_mat("Flower_PollenGold", (1.0, 0.82, 0.18), roughness=0.20, metallic=0.45, emission_srgb=(1.0, 0.80, 0.16), emission_strength=1.8)
    dew_gem = make_mat("Flower_DewCrystal", (0.36, 0.96, 1.0), roughness=0.06, metallic=0.10, emission_srgb=(0.30, 0.94, 1.0), emission_strength=3.6)

    parts = []
    cz = 0.948
    # Woven emerald wreath ring sitting cleanly around top of chicken head
    parts.append(add_prim("torus", "Flower_WreathBase", vine, loc=(0.0, 0.0, cz + 0.032), major_radius=0.245, minor_radius=0.038))

    # 10 tilted bright green leaves fanning gently around the wreath
    for i in range(10):
        a = (i / 10.0) * math.tau + 0.15
        lx = math.cos(a) * 0.268
        ly = math.sin(a) * 0.268
        parts.append(add_prim(
            "sphere",
            f"Flower_Leaf_{i}",
            leaf,
            loc=(lx, ly, cz + 0.048),
            rot=(math.radians(24.0 * math.sin(a)), math.radians(-24.0 * math.cos(a)), a),
            scale=(0.075, 0.038, 0.018),
            segments=10,
            ring_count=6,
        ))

    # 6 lush 5-petal sakura & daisy blossoms around the crown (front blossom largest + dewdrop gem!)
    for idx in range(6):
        ang = math.pi * 0.5 + (idx / 6.0) * math.tau # idx=0 at +Y front!
        is_front = (idx == 0)
        sc = 1.28 if is_front else (1.02 if idx in (1, 5) else 0.90)
        fx = math.cos(ang) * 0.262
        fy = math.sin(ang) * 0.262
        fz = cz + (0.078 if is_front else 0.062)
        p_mat = petal_pink if (idx % 2 == 0) else petal_cream
        # Blossom center stamen
        parts.append(add_prim(
            "sphere",
            f"Flower_Center_{idx}",
            dew_gem if is_front else pollen_gold,
            loc=(fx, fy, fz + 0.015),
            scale=(0.036 * sc, 0.036 * sc, 0.026 * sc),
            segments=10,
            ring_count=6,
        ))
        # 5 round overlapping petals tilted slightly outward from center
        out_dir = Vector((math.cos(ang), math.sin(ang), 0.35)).normalized()
        tan_dir = Vector((-math.sin(ang), math.cos(ang), 0.0)).normalized()
        up_dir = out_dir.cross(tan_dir).normalized()
        for pk in range(5):
            pa = (pk / 5.0) * math.tau
            off = tan_dir * (math.cos(pa) * 0.050 * sc) + up_dir * (math.sin(pa) * 0.050 * sc)
            parts.append(add_prim(
                "sphere",
                f"Flower_Petal_{idx}_{pk}",
                p_mat,
                loc=(fx + off.x, fy + off.y, fz + off.z),
                scale=(0.040 * sc, 0.040 * sc, 0.022 * sc),
                segments=10,
                ring_count=6,
            ))

    return parts


# ---------------------------------------------------------------------------
# 2. CUTE CHERUB ANGEL HALO & MINI WINGS (8th Chicken Hat — chicken_hat_angel_halo.glb)
#    Floating golden radiant halo + cute twin cherub feather winglets atop crown!
# ---------------------------------------------------------------------------
def build_chicken_angel_halo():
    gold_halo = make_mat("Angel_RadiantHalo", (1.0, 0.86, 0.28), roughness=0.14, metallic=0.82, emission_srgb=(1.0, 0.84, 0.26), emission_strength=3.6, coat=0.35)
    pearl = make_mat("Angel_CherubPearl", (0.98, 0.98, 1.0), roughness=0.32, metallic=0.06, coat=0.25)
    sky_gem = make_mat("Angel_SkySapphire", (0.34, 0.94, 1.0), roughness=0.08, metallic=0.12, emission_srgb=(0.28, 0.92, 1.0), emission_strength=3.8)
    gold_trim = make_mat("Angel_GoldBand", (0.98, 0.80, 0.26), roughness=0.20, metallic=0.92)

    parts = []
    cz = 0.945
    # Delicate gold-and-pearl circlet band hugging the chicken crown
    parts.append(add_prim("torus", "Angel_HeadCirclet", gold_trim, loc=(0.0, 0.0, cz + 0.028), major_radius=0.228, minor_radius=0.020))
    parts.append(build_faceted_gem("Angel_FrontGem", sky_gem, (0.0, 0.246, cz + 0.036), rx=0.036, ry=0.024, rz=0.050, sides=6))

    # Floating glowing golden Angel Halo hovering gracefully above the chicken's head!
    parts.append(add_prim(
        "torus",
        "Angel_FloatingHalo",
        gold_halo,
        loc=(0.0, -0.02, cz + 0.265),
        rot=(math.radians(-8.0), 0.0, 0.0),
        major_radius=0.245,
        minor_radius=0.026,
    ))
    # 4 tiny starlight beads orbiting the halo rim
    for k in range(4):
        a = k * math.pi * 0.5 + math.pi * 0.25
        parts.append(build_faceted_gem(
            f"Angel_HaloStar_{k}",
            sky_gem,
            (math.cos(a) * 0.245, -0.02 + math.sin(a) * 0.245, cz + 0.268),
            rx=0.022,
            ry=0.022,
            rz=0.032,
            sides=4,
        ))

    # Cute twin layered pearl-white cherub winglets flaring out from Left & Right temples!
    for sgn in (-1.0, 1.0):
        tag = "R" if sgn > 0 else "L"
        feathers = [
            ((sgn * 0.265, -0.01, cz + 0.125), (0.0, math.radians(-sgn * 34.0), math.radians(-sgn * 14.0)), (0.145, 0.042, 0.024)),
            ((sgn * 0.280, -0.03, cz + 0.075), (0.0, math.radians(-sgn * 22.0), math.radians(-sgn * 16.0)), (0.128, 0.038, 0.022)),
            ((sgn * 0.255, -0.04, cz + 0.030), (0.0, math.radians(-sgn * 10.0), math.radians(-sgn * 18.0)), (0.102, 0.034, 0.020)),
        ]
        for fi, (loc, rot, sc) in enumerate(feathers):
            parts.append(add_prim("sphere", f"Angel_Wing_{tag}_{fi}", pearl, loc=loc, rot=rot, scale=sc, segments=12, ring_count=8))
        # Tiny gold clasp joining each winglet to the circlet
        parts.append(add_prim("sphere", f"Angel_WingClasp_{tag}", gold_trim, loc=(sgn * 0.225, 0.005, cz + 0.055), scale=(0.032, 0.036, 0.042), segments=10, ring_count=6))

    return parts


# ---------------------------------------------------------------------------
# 3. AEGIS ROYAL PALADIN BACK-SHIELD (5th Hero Back Accessory — acc_shield_royal_crest.glb)
#    Centered at (0,0,0), +Y is behind hero's back, +Z is up, +-X is left/right
# ---------------------------------------------------------------------------
def build_royal_aegis_shield():
    cobalt = make_mat("Aegis_RoyalCobalt", (0.14, 0.36, 0.86), roughness=0.26, metallic=0.58, coat=0.35)
    steel = make_mat("Aegis_SilverSteel", (0.84, 0.88, 0.94), roughness=0.22, metallic=0.88, coat=0.25)
    gold = make_mat("Aegis_SunGold", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.94, coat=0.30)
    leather = make_mat("Aegis_BackStrap", (0.30, 0.16, 0.09), roughness=0.68, metallic=0.05)
    sapphire = make_mat("Aegis_CoreSapphire", (0.28, 0.94, 1.0), roughness=0.06, metallic=0.12, emission_srgb=(0.24, 0.92, 1.0), emission_strength=4.2, coat=0.6)

    parts = []
    # Ornate stylized fantasy heater/kite shield profile (x_half, z) — tapers gracefully to heraldic point
    outline = [
        (0.00, 0.36),
        (0.20, 0.33),
        (0.28, 0.22),
        (0.26, 0.02),
        (0.18, -0.20),
        (0.00, -0.40),
        (-0.18, -0.20),
        (-0.26, 0.02),
        (-0.28, 0.22),
        (-0.20, 0.33),
    ]

    def make_shield_slab(name, mat, scale_xy, y_front, y_back, dome_bulge=0.035):
        mesh = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, mesh)
        link_obj(obj)
        bm = bmesh.new()
        f_verts = []
        b_verts = []
        for ox, oz in outline:
            f_verts.append(bm.verts.new((ox * scale_xy, y_front, oz * scale_xy)))
            b_verts.append(bm.verts.new((ox * scale_xy, y_back, oz * scale_xy)))
        c_front = bm.verts.new((0.0, y_front + dome_bulge, 0.02))
        c_back = bm.verts.new((0.0, y_back, 0.02))
        n = len(outline)
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((c_front, f_verts[ni], f_verts[i]))
            bm.faces.new((c_back, b_verts[i], b_verts[ni]))
            bm.faces.new((f_verts[i], f_verts[ni], b_verts[ni], b_verts[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(mat)
        set_smooth(obj)
        return obj

    # Outer golden beveled border plate + recessed royal cobalt shield body + inner steel backing
    parts.append(make_shield_slab("Aegis_GoldRimPlate", gold, 1.08, 0.088, 0.042, dome_bulge=0.025))
    parts.append(make_shield_slab("Aegis_CobaltFace", cobalt, 0.94, 0.104, 0.056, dome_bulge=0.042))
    parts.append(make_shield_slab("Aegis_BackPlate", steel, 1.02, 0.046, 0.022, dome_bulge=0.0))

    # Central golden heraldic cross-ribs & radiant sunburst boss framing the sapphire core gem
    parts.append(add_prim("cube", "Aegis_CrossVert", gold, loc=(0.0, 0.132, -0.01), scale=(0.046, 0.028, 0.64)))
    parts.append(add_prim("cube", "Aegis_CrossHoriz", gold, loc=(0.0, 0.132, 0.08), scale=(0.44, 0.028, 0.046)))
    parts.append(add_prim("torus", "Aegis_CenterBossRing", gold, loc=(0.0, 0.140, 0.08), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.105, minor_radius=0.020))
    parts.append(build_faceted_gem("Aegis_CenterGem", sapphire, (0.0, 0.155, 0.08), rx=0.068, ry=0.042, rz=0.095, sides=6))

    # 6 metallic shield rivets & corner wing embellishments
    for rx, rz in [(-0.23, 0.22), (0.23, 0.22), (-0.21, -0.02), (0.21, -0.02), (0.0, 0.31), (0.0, -0.34)]:
        parts.append(add_prim("sphere", f"Aegis_Rivet_{len(parts)}", steel, loc=(rx, 0.118, rz), scale=(0.022, 0.016, 0.022), segments=8, ring_count=6))

    # Leather harness strap tucked cleanly behind shield toward hero spine
    parts.append(add_prim("cube", "Aegis_HarnessStrap", leather, loc=(0.0, 0.014, 0.04), rot=(0.0, math.radians(12.0), 0.0), scale=(0.12, 0.024, 0.44)))

    # Slight heroic diagonal tilt (10 deg around Y) so it sits naturally slung across the hero's back
    for p in parts:
        p.rotation_euler.y += math.radians(10.0)
        p.location.z -= 0.04

    return parts


# ---------------------------------------------------------------------------
# 4. HIDDEN ANCIENT GOLDEN RELIC VAULT (Interactive Secret Chest — golden_relic_chest.glb)
#    Grounded at Z=0, size ~1.35m x 0.96m x 1.25m
# ---------------------------------------------------------------------------
def build_golden_relic_chest():
    ivory = make_mat("Relic_IvoryMarble", (0.86, 0.84, 0.78), roughness=0.48, metallic=0.08)
    royal_teal = make_mat("Relic_RoyalTeal", (0.10, 0.36, 0.46), roughness=0.34, metallic=0.45, coat=0.25)
    gold = make_mat("Relic_AncientGold", (0.98, 0.78, 0.20), roughness=0.20, metallic=0.94, coat=0.32)
    emerald = make_mat("Relic_EmeraldGlow", (0.20, 0.98, 0.62), roughness=0.08, metallic=0.12, emission_srgb=(0.18, 0.96, 0.58), emission_strength=4.2, coat=0.6)
    amber_glow = make_mat("Relic_KeySunGlow", (1.0, 0.84, 0.24), roughness=0.10, metallic=0.72, emission_srgb=(1.0, 0.80, 0.18), emission_strength=3.8)

    parts = []
    # Stepped ancient stone-and-gold reliquary pedestal plinth
    parts.append(add_prim("cube", "Relic_PlinthBot", ivory, loc=(0.0, 0.0, 0.08), scale=(1.38, 1.02, 0.16)))
    parts.append(add_prim("cube", "Relic_PlinthTrim", gold, loc=(0.0, 0.0, 0.175), scale=(1.30, 0.94, 0.04)))

    # Main ornate chest body (royal teal lacquer framed by heavy ancient gold corner pillars)
    parts.append(add_prim("cube", "Relic_ChestBody", royal_teal, loc=(0.0, 0.0, 0.46), scale=(1.12, 0.78, 0.54)))
    for sx in (-0.54, 0.54):
        for sy in (-0.37, 0.37):
            parts.append(add_prim("cube", f"Relic_Corner_{len(parts)}", gold, loc=(sx, sy, 0.46), scale=(0.11, 0.11, 0.58)))
    # Horizontal gilded reinforcement band & front keyhole escutcheon
    parts.append(add_prim("cube", "Relic_MidGoldBand", gold, loc=(0.0, 0.0, 0.72), scale=(1.22, 0.86, 0.07)))
    parts.append(add_prim("cube", "Relic_LockPlate", gold, loc=(0.0, -0.41, 0.64), scale=(0.24, 0.06, 0.28)))
    parts.append(build_faceted_gem("Relic_LockEmerald", emerald, (0.0, -0.445, 0.64), rx=0.068, ry=0.036, rz=0.095, sides=6))

    # Vaulted half-cylinder gilded lid with glowing emerald side inlays
    parts.append(add_prim(
        "cyl",
        "Relic_VaultLid",
        royal_teal,
        loc=(0.0, 0.0, 0.74),
        rot=(0.0, math.radians(90.0), 0.0),
        vertices=16,
        radius=0.39,
        depth=1.10,
    ))
    for rx in (-0.52, -0.18, 0.18, 0.52):
        parts.append(add_prim(
            "cyl",
            f"Relic_LidRib_{len(parts)}",
            gold,
            loc=(rx, 0.0, 0.74),
            rot=(0.0, math.radians(90.0), 0.0),
            vertices=16,
            radius=0.415,
            depth=0.065,
        ))
    # Side glowing emerald crest gems
    for sx in (-0.61, 0.61):
        parts.append(build_faceted_gem(f"Relic_SideGem_{len(parts)}", emerald, (sx, 0.0, 0.50), rx=0.035, ry=0.085, rz=0.105, sides=6))

    # Floating radiant golden relic key-crest hovering gracefully right above the vault lid!
    parts.append(add_prim("torus", "Relic_HoverRing", amber_glow, loc=(0.0, 0.0, 1.42), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.18, minor_radius=0.028))
    parts.append(build_faceted_gem("Relic_HoverCrystal", emerald, (0.0, 0.0, 1.42), rx=0.085, ry=0.085, rz=0.145, sides=6))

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

    # IMPORTANT: multiply_into_albedo=False keeps rich PBR Base Color intact in Godot 4.8 glTF!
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

    # 1. Sakura Blossom Flower Crown (Chicken Hat #7)
    fl_objs = build_chicken_flower_crown()
    fl_joined = bake_ao_and_export(fl_objs, os.path.join(OUT_DIR, "chicken_hat_flower_crown.glb"), "ChickenFlowerCrown", res=512)
    fl_joined.location = (-3.6, 0.0, 0.0)

    # 2. Cherub Angel Halo & Mini Wings (Chicken Hat #8)
    an_objs = build_chicken_angel_halo()
    an_joined = bake_ao_and_export(an_objs, os.path.join(OUT_DIR, "chicken_hat_angel_halo.glb"), "ChickenAngelHalo", res=512)
    an_joined.location = (-1.6, 0.0, 0.0)

    # 3. Aegis Royal Paladin Back-Shield (Hero Back Accessory #5)
    sh_objs = build_royal_aegis_shield()
    sh_joined = bake_ao_and_export(sh_objs, os.path.join(OUT_DIR, "acc_shield_royal_crest.glb"), "RoyalAegisShield", res=512)
    sh_joined.location = (0.4, 0.0, 1.0)

    # 4. Hidden Ancient Golden Relic Vault (Secret Chest)
    rc_objs = build_golden_relic_chest()
    rc_joined = bake_ao_and_export(rc_objs, os.path.join(OUT_DIR, "golden_relic_chest.glb"), "GoldenRelicVault", res=512)
    rc_joined.location = (2.8, 0.0, 0.0)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"SAVED BLEND: {BLEND_OUT} ({os.path.getsize(BLEND_OUT)} bytes)")

    # Quick studio preview render of all 4 Round 22 OptiX assets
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
        ("KeyLight", (-3.5, -6.5, 5.5), (math.radians(52), 0, math.radians(-26)), 280.0, (1.0, 0.95, 0.88)),
        ("FillLight", (5.5, -5.0, 3.8), (math.radians(65), 0, math.radians(45)), 150.0, (0.65, 0.82, 1.0)),
        ("RimLight", (0.5, 6.5, 4.8), (math.radians(-55), 0, math.radians(180)), 210.0, (0.45, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(l_name, type="AREA")
        ldata.energy = l_eng
        ldata.size = 3.5
        ldata.color = l_col
        lobj = bpy.data.objects.new(l_name, ldata)
        lobj.location = l_loc
        lobj.rotation_euler = l_rot
        link_obj(lobj)

    # Frame all 4 assets cleanly facing camera (-Y)
    fl_joined.scale = (2.0, 2.0, 2.0)
    fl_joined.location = (-3.4, 0.0, -1.0)
    fl_joined.rotation_euler = (0.0, 0.0, math.pi)
    an_joined.scale = (2.0, 2.0, 2.0)
    an_joined.location = (-1.4, 0.0, -1.0)
    an_joined.rotation_euler = (0.0, 0.0, math.pi)
    sh_joined.scale = (1.6, 1.6, 1.6)
    sh_joined.location = (0.6, 0.0, 0.95)
    sh_joined.rotation_euler = (0.0, 0.0, math.pi)
    rc_joined.location = (2.7, 0.0, 0.15)
    rc_joined.rotation_euler = (0.0, 0.0, math.radians(18.0))

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 40.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = (-0.2, -8.8, 2.3)
    direction = Vector((-0.2, 0.0, 0.95)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    prev_path = os.path.join(PREVIEW_DIR, "round22_assets_preview.png")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED PREVIEW: {prev_path}")


if __name__ == "__main__":
    main()
