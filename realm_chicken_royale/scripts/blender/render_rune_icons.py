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
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "ui", "icons")


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.35, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    set_bsdf(bsdf, "Base Color", (*lin, 1.0))
    set_bsdf(bsdf, "Roughness", roughness)
    set_bsdf(bsdf, "Metallic", metallic)
    if coat > 0.0:
        set_bsdf(bsdf, "Coat Weight", coat)
        set_bsdf(bsdf, "Coat Roughness", 0.06)
    if emission_srgb is not None and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        set_bsdf(bsdf, "Emission Color", (*elin, 1.0))
        set_bsdf(bsdf, "Emission Strength", emission_strength)
    return mat


def make_radial_bg_mat(center_col, edge_col):
    mat = bpy.data.materials.new(name="IconBG")
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*srgb_to_lin(center_col), 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (*srgb_to_lin(edge_col), 1.0)
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "QUADRATIC_SPHERE"
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (-1.0, -1.0, 0.0)
    mapping.inputs["Scale"].default_value = (2.0, 2.0, 1.0)
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(texcoord.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def setup_icon_stage(bg_center, bg_edge, accent_col):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("IconWorld")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_lin(bg_edge), 1.0)
        bg.inputs["Strength"].default_value = 0.45

    # Backdrop square plane at z = -0.55
    bpy.ops.mesh.primitive_plane_add(size=3.2, location=(0.0, 0.0, -0.55))
    bpy.context.active_object.data.materials.append(make_radial_bg_mat(bg_center, bg_edge))

    # Ortho top-down studio camera looking straight down -Z onto XY icon craft plane!
    cam_data = bpy.data.cameras.new("IconCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.05
    cam_obj = bpy.data.objects.new("IconCam", cam_data)
    cam_obj.location = (0.0, 0.0, 3.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    link_obj(cam_obj)
    scene.camera = cam_obj

    for lname, loc, rot, energy, col in [
        ("Key", (2.0, 2.2, 2.8), (math.radians(-38), math.radians(32), 0.0), 420.0, (1.0, 0.96, 0.88)),
        ("Fill", (-2.2, -1.5, 2.2), (math.radians(28), math.radians(-42), 0.0), 220.0, accent_col),
        ("Rim", (0.0, -2.6, 1.4), (math.radians(55), 0.0, 0.0), 280.0, (1.0, 0.92, 0.78)),
    ]:
        ldata = bpy.data.lights.new(name=lname, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 2.2
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)
    return scene


def add_faceted_prism(name, mat, pts2d, z_bot, z_top, center_peak_z=None, bevel_w=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bot_v = [bm.verts.new(Vector((x, y, z_bot))) for x, y in pts2d]
    top_v = [bm.verts.new(Vector((x, y, z_top))) for x, y in pts2d]
    n = len(pts2d)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((bot_v[i], bot_v[ni], top_v[ni], top_v[i]))
    bm.faces.new(list(reversed(bot_v)))
    if center_peak_z is not None:
        cx = sum(x for x, _ in pts2d) / n
        cy = sum(y for _, y in pts2d) / n
        vc = bm.verts.new(Vector((cx, cy, center_peak_z)))
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((top_v[i], top_v[ni], vc))
    else:
        bm.faces.new(top_v)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def add_loft(name, mat, rings, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    br = [[bm.verts.new(p) for p in r] for r in rings]
    ns = len(rings[0])
    nr = len(br)
    for ri in range(nr if cyclic_u else nr - 1):
        r0, r1 = br[ri], br[(ri + 1) % nr]
        for s in range(ns):
            sn = (s + 1) % ns
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if not cyclic_u and nr >= 2:
        try:
            bm.faces.new(list(reversed(br[0])))
            bm.faces.new(br[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def add_spark(name, mat, cx, cy, z, r=0.06):
    pts = []
    for i in range(8):
        a = i * math.pi * 0.25
        rad = r if i % 2 == 0 else r * 0.28
        pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
    return add_faceted_prism(name, mat, pts, z - 0.02, z + 0.02, center_peak_z=z + 0.04)


def render_shield_ward():
    scene = setup_icon_stage((0.06, 0.28, 0.36), (0.02, 0.05, 0.10), (0.28, 0.92, 1.0))
    m_gold = make_mat("SW_Gold", (0.98, 0.78, 0.24), roughness=0.20, metallic=0.95, coat=0.25)
    m_cyan = make_mat("SW_CyanCore", (0.20, 0.92, 0.98), roughness=0.08, metallic=0.12, emission_srgb=(0.18, 0.88, 0.96), emission_strength=2.6, coat=0.7)
    m_deep = make_mat("SW_NavyField", (0.08, 0.22, 0.36), roughness=0.25, metallic=0.45, emission_srgb=(0.06, 0.28, 0.42), emission_strength=0.9)

    hex_out = [(math.cos(math.radians(30 + i * 60)) * 0.72, math.sin(math.radians(30 + i * 60)) * 0.78) for i in range(6)]
    hex_in = [(math.cos(math.radians(30 + i * 60)) * 0.56, math.sin(math.radians(30 + i * 60)) * 0.62) for i in range(6)]
    add_faceted_prism("SW_GoldRim", m_gold, hex_out, -0.08, 0.08, bevel_w=0.025)
    add_faceted_prism("SW_InnerField", m_deep, hex_in, 0.04, 0.12, center_peak_z=0.16)

    # Glowing inner arcane barrier hexagon + floating cross rune
    hex_core = [(math.cos(math.radians(30 + i * 60)) * 0.38, math.sin(math.radians(30 + i * 60)) * 0.43) for i in range(6)]
    add_faceted_prism("SW_CyanCore", m_cyan, hex_core, 0.12, 0.22, center_peak_z=0.34)
    # Four corner gold filigree chevrons + glowing sparks
    for i in range(6):
        a = math.radians(30 + i * 60)
        add_spark(f"SW_Spark_{i}", m_cyan, math.cos(a) * 0.76, math.sin(a) * 0.82, 0.24, r=0.085)

    scene.render.filepath = os.path.join(OUT_DIR, "rune_shield_ward.png")
    bpy.ops.render.render(write_still=True)


def render_frost_nova():
    scene = setup_icon_stage((0.08, 0.22, 0.44), (0.02, 0.04, 0.12), (0.45, 0.85, 1.0))
    m_ice = make_mat("FN_IceCrystal", (0.72, 0.94, 1.0), roughness=0.08, metallic=0.10, emission_srgb=(0.38, 0.82, 1.0), emission_strength=2.2, coat=0.8)
    m_sapphire = make_mat("FN_Sapphire", (0.18, 0.56, 0.98), roughness=0.12, metallic=0.25, emission_srgb=(0.16, 0.58, 1.0), emission_strength=1.8, coat=0.6)
    m_white = make_mat("FN_Core", (0.94, 0.99, 1.0), roughness=0.05, metallic=0.0, emission_srgb=(0.76, 0.95, 1.0), emission_strength=3.6)

    # 6 Major sharp glacial crystal blades radiating out
    for i in range(6):
        a = i * (math.pi / 3.0)
        ca, sa = math.cos(a), math.sin(a)
        pa, qa = -sa, ca
        pts = [
            (ca * 0.12 + pa * 0.09, sa * 0.12 + qa * 0.09),
            (ca * 0.56 + pa * 0.13, sa * 0.56 + qa * 0.13),
            (ca * 0.84, sa * 0.84),
            (ca * 0.56 - pa * 0.13, sa * 0.56 - qa * 0.13),
            (ca * 0.12 - pa * 0.09, sa * 0.12 - qa * 0.09),
        ]
        add_faceted_prism(f"FN_Blade_{i}", m_ice, pts, -0.02, 0.14, center_peak_z=0.28)
        # Twin side crystalline barbs
        for bsgn in (-1.0, 1.0):
            bx, by = ca * 0.48, sa * 0.48
            ang2 = a + bsgn * 0.68
            tx, ty = bx + math.cos(ang2) * 0.28, by + math.sin(ang2) * 0.28
            px2, py2 = -math.sin(ang2) * 0.045, math.cos(ang2) * 0.045
            bpts = [(bx + px2, by + py2), (tx, ty), (bx - px2, by - py2)]
            add_faceted_prism(f"FN_Barb_{i}_{bsgn}", m_sapphire, bpts, -0.02, 0.10, center_peak_z=0.20)

    # Offset minor frost shards + brilliant diamond center
    for i in range(6):
        a = i * (math.pi / 3.0) + math.pi / 6.0
        add_spark(f"FN_Shard_{i}", m_sapphire, math.cos(a) * 0.68, math.sin(a) * 0.68, 0.16, r=0.11)
    core_pts = [(math.cos(i * math.pi / 3.0) * 0.24, math.sin(i * math.pi / 3.0) * 0.24) for i in range(6)]
    add_faceted_prism("FN_Center", m_white, core_pts, 0.12, 0.28, center_peak_z=0.40)

    scene.render.filepath = os.path.join(OUT_DIR, "rune_frost_nova.png")
    bpy.ops.render.render(write_still=True)


def render_phoenix_feather():
    scene = setup_icon_stage((0.40, 0.13, 0.04), (0.04, 0.02, 0.04), (1.0, 0.52, 0.16))
    m_gold = make_mat("PF_QuillGold", (1.0, 0.82, 0.26), roughness=0.18, metallic=0.88, emission_srgb=(1.0, 0.68, 0.14), emission_strength=1.8)
    m_flame = make_mat("PF_Crimson", (0.98, 0.28, 0.10), roughness=0.20, metallic=0.10, emission_srgb=(1.0, 0.34, 0.08), emission_strength=2.8)
    m_ember = make_mat("PF_AmberGlow", (1.0, 0.72, 0.18), roughness=0.10, metallic=0.05, emission_srgb=(1.0, 0.68, 0.16), emission_strength=3.6)

    # Graceful S-curved diagonal central golden quill spine
    spine_pts = [
        (-0.56, -0.58, 0.08),
        (-0.24, -0.20, 0.14),
        (0.08, 0.14, 0.18),
        (0.38, 0.48, 0.14),
        (0.66, 0.76, 0.08),
    ]
    rings = []
    for idx, (pt, rad) in enumerate(zip(spine_pts, [0.022, 0.044, 0.046, 0.036, 0.012])):
        p = Vector(pt)
        rings.append([p + Vector((math.cos(a) * rad, math.sin(a) * rad * 0.4, math.sin(a) * rad)) for a in [k * 2.0 * math.pi / 8 for k in range(8)]])
    add_loft("PF_QuillSpine", m_gold, rings)

    # Sweeping layered feather barbs on both sides of the spine (alternating glowing amber & crimson!)
    for idx in range(9):
        u = idx / 8.0
        cx = -0.34 + 0.88 * u
        cy = -0.34 + 0.94 * u
        w_len = math.sin(max(0.12, u) * math.pi * 0.92) * 0.46 + 0.14
        bmat = m_ember if (idx % 2 == 0) else m_flame
        # Upper-left plume barb
        pts_l = [(cx, cy), (cx - w_len * 0.72, cy + w_len * 0.35), (cx - w_len * 0.92, cy + w_len * 0.78), (cx - w_len * 0.35, cy + w_len * 0.56)]
        add_faceted_prism(f"PF_BarbL_{idx}", bmat, pts_l, 0.02, 0.12, center_peak_z=0.18)
        # Lower-right plume barb
        pts_r = [(cx, cy), (cx + w_len * 0.52, cy - w_len * 0.45), (cx + w_len * 0.82, cy - w_len * 0.18), (cx + w_len * 0.44, cy + w_len * 0.04)]
        add_faceted_prism(f"PF_BarbR_{idx}", bmat, pts_r, 0.02, 0.12, center_peak_z=0.18)

    # Radiant fire sparks floating around feather
    for i, (sx, sy) in enumerate([(-0.48, 0.24), (0.18, 0.68), (0.58, 0.18), (-0.12, -0.54), (0.44, -0.34)]):
        add_spark(f"PF_Spark_{i}", m_ember, sx, sy, 0.26, r=0.075)

    scene.render.filepath = os.path.join(OUT_DIR, "rune_phoenix_feather.png")
    bpy.ops.render.render(write_still=True)


def render_emote_crown():
    scene = setup_icon_stage((0.34, 0.24, 0.05), (0.03, 0.04, 0.08), (1.0, 0.84, 0.32))
    m_gold = make_mat("EC_Gold", (0.98, 0.80, 0.24), roughness=0.18, metallic=0.95, coat=0.30)
    m_sapphire = make_mat("EC_Sapphire", (0.20, 0.86, 1.0), roughness=0.06, metallic=0.10, emission_srgb=(0.18, 0.86, 1.0), emission_strength=3.4, coat=0.7)
    m_velvet = make_mat("EC_RoyalVelvet", (0.68, 0.12, 0.18), roughness=0.52, metallic=0.08)

    # Rich royal crimson inner velvet cushion
    cush = [(-0.52, -0.22), (0.52, -0.22), (0.44, 0.42), (0.0, 0.54), (-0.44, 0.42)]
    add_faceted_prism("EC_VelvetCap", m_velvet, cush, -0.05, 0.08, center_peak_z=0.14)

    # Base golden crown headband
    base_pts = [(-0.62, -0.44), (0.62, -0.44), (0.66, -0.24), (-0.66, -0.24)]
    add_faceted_prism("EC_GoldBase", m_gold, base_pts, 0.02, 0.20, center_peak_z=0.25, bevel_w=0.02)

    # 5 Dramatic Crown Spires (center tallest)
    spires = [
        (-0.56, -0.26, -0.76, 0.26, 0.12),
        (-0.28, -0.26, -0.34, 0.44, 0.12),
        (0.0, -0.26, 0.0, 0.60, 0.15),
        (0.28, -0.26, 0.34, 0.44, 0.12),
        (0.56, -0.26, 0.76, 0.26, 0.12),
    ]
    for idx, (bx, by, tx, ty, bw) in enumerate(spires):
        pts = [(bx - bw, by), (bx + bw, by), (tx, ty)]
        add_faceted_prism(f"EC_Spire_{idx}", m_gold, pts, 0.04, 0.18, center_peak_z=0.24, bevel_w=0.015)
        add_spark(f"EC_Finial_{idx}", m_sapphire if idx == 2 else m_gold, tx, ty + 0.05, 0.24, r=0.085 if idx == 2 else 0.06)

    # Twin glowing cyan sapphire gems studded on front headband & sparkle rays
    for gx, gr in [(-0.34, 0.065), (0.0, 0.095), (0.34, 0.065)]:
        pts = [(math.cos(k * math.pi / 3.0) * gr + gx, math.sin(k * math.pi / 3.0) * gr - 0.34) for k in range(6)]
        add_faceted_prism(f"EC_Gem_{gx}", m_sapphire, pts, 0.18, 0.30, center_peak_z=0.38)
    for sx, sy in [(-0.62, 0.56), (0.62, 0.56), (0.0, 0.78)]:
        add_spark(f"EC_Ray_{sx}", m_gold, sx, sy, 0.22, r=0.075)

    scene.render.filepath = os.path.join(OUT_DIR, "emote_crown_cheer.png")
    bpy.ops.render.render(write_still=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    render_shield_ward()
    render_frost_nova()
    render_phoenix_feather()
    render_emote_crown()
    print("RENDERED ALL 4 ROUND 17 RPG ICONS!")


if __name__ == "__main__":
    main()
