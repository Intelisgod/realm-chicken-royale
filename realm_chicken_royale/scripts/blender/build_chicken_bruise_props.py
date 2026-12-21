"""
Cartoon Chicken Battle-Damage & Bruise Props Builder (Blender 5.3.1 OptiX on RTX 4080 SUPER)
Inspired by Realm Royale's iconic comedic chicken knockdown aesthetic:
  1. chicken_prop_cross_bandaid.glb   — Concave curved X-Cross Adhesive Band-Aid Plaster
  2. chicken_prop_single_bandaid.glb  — Concave curved Single Strip Band-Aid Plaster
  3. chicken_prop_cartoon_bump.glb    — Classic Swollen Glossy Reddish-Pink Cartoon Bump ("ตุ่มโน")
  4. chicken_prop_gauze_patch.glb     — Curved White Woven Medical Gauze Square + Tape Strips
  5. chicken_prop_dizzy_stars.glb     — Orbiting Golden Cartoon Stars Ring (pivot DizzyOrbit)

Orientation convention for props 1–4:
  - Origin (0, 0, 0) sits flush on the chicken egg surface!
  - Local +Z in Blender (+Y in Godot) is the outward surface normal!
  - Backing curve gently wraps around ~0.38m sphere radius so plasters hug the plump chicken body seamlessly without floating!

Saves blender_source/chicken_bruise_props.blend and renders scratch/chicken_bruise_props_preview.png.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_MODELS = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BLEND_DIR = os.path.abspath(os.path.join(PROJ_ROOT, "..", "blender_source"))
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\chicken_bruise_props_preview.png"
os.makedirs(OUT_MODELS, exist_ok=True)
os.makedirs(BLEND_DIR, exist_ok=True)
os.makedirs(os.path.dirname(PREVIEW_OUT), exist_ok=True)


def srgb_to_lin(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_mat(name, base_srgb, roughness=0.45, metallic=0.02, emission_srgb=None, emission_strength=0.0, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    r, g, b = srgb_to_lin(base_srgb)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.16
    if emission_srgb and emission_strength > 0.0:
        er, eg, eb = srgb_to_lin(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 18),
            ring_count=kw.get("ring_count", 12),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 24),
            minor_segments=kw.get("minor_segments", 10),
            major_radius=kw.get("major_radius", 0.5),
            minor_radius=kw.get("minor_radius", 0.05),
            location=loc,
            rotation=rot,
        )
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def join_parts(parts, group_name, pivot=(0.0, 0.0, 0.0)):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = group_name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    piv = Vector(pivot)
    if piv.length_squared > 1e-8:
        for v in joined.data.vertices:
            v.co -= piv
        joined.data.update()
    joined.location = piv
    return joined


def build_curved_strip(name, mat, length=0.145, width=0.044, thickness=0.011, yaw_deg=0.0, z_lift=0.002, sphere_r=0.38, n_len=12, n_wid=5):
    """Build a rounded capsule-like plaster strip curving over a sphere of radius sphere_r around +Z normal."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    yaw = math.radians(yaw_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)

    top_grid = []
    bot_grid = []
    for il in range(n_len):
        u = (il / float(n_len - 1)) * 2.0 - 1.0  # -1..+1 along length
        # Rounded ends taper slightly in width and dome softly near edges
        end_round = math.sqrt(max(0.08, 1.0 - max(0.0, abs(u) - 0.58) / 0.42 * 0.92)) if abs(u) > 0.58 else 1.0
        lx = u * (length * 0.5)
        t_row = []
        b_row = []
        for iw in range(n_wid):
            v = (iw / float(n_wid - 1)) * 2.0 - 1.0
            ly = v * (width * 0.5) * end_round
            # Rotate (lx, ly) by yaw_deg in surface tangent plane
            px = lx * cy - ly * sy
            py = lx * sy + ly * cy
            # Drop down to match underlying spherical chicken curvature + subtle pillow edge bevel
            r2 = px * px + py * py
            curve_drop = sphere_r - math.sqrt(max(0.02, sphere_r * sphere_r - r2))
            edge_bevel = (1.0 - 0.35 * (v * v)) * (0.65 + 0.35 * end_round)
            z_bot = z_lift - curve_drop
            z_top = z_bot + thickness * edge_bevel
            b_row.append(bm.verts.new((px, py, z_bot)))
            t_row.append(bm.verts.new((px, py, z_top)))
        top_grid.append(t_row)
        bot_grid.append(b_row)

    for il in range(n_len - 1):
        for iw in range(n_wid - 1):
            bm.faces.new((top_grid[il][iw], top_grid[il + 1][iw], top_grid[il + 1][iw + 1], top_grid[il][iw + 1]))
            bm.faces.new((bot_grid[il][iw], bot_grid[il][iw + 1], bot_grid[il + 1][iw + 1], bot_grid[il + 1][iw]))
    for il in range(n_len - 1):
        bm.faces.new((bot_grid[il][0], top_grid[il][0], top_grid[il + 1][0], bot_grid[il + 1][0]))
        bm.faces.new((top_grid[il][-1], bot_grid[il][-1], bot_grid[il + 1][-1], top_grid[il + 1][-1]))
    for iw in range(n_wid - 1):
        bm.faces.new((bot_grid[0][iw], bot_grid[0][iw + 1], top_grid[0][iw + 1], top_grid[0][iw]))
        bm.faces.new((top_grid[-1][iw], top_grid[-1][iw + 1], bot_grid[-1][iw + 1], bot_grid[-1][iw]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. X-CROSS ADHESIVE BAND-AID PLASTER (chicken_prop_cross_bandaid.glb)
# ---------------------------------------------------------------------------
def build_cross_bandaid():
    tan = make_mat("Bruise_BandAidTan", (0.94, 0.78, 0.58), roughness=0.58, metallic=0.02)
    pad = make_mat("Bruise_GauzeWhite", (0.98, 0.96, 0.92), roughness=0.72, metallic=0.0)
    dot = make_mat("Bruise_BandAidDot", (0.78, 0.58, 0.40), roughness=0.62, metallic=0.02)

    parts = []
    # Two curved overlapping plaster strips forming iconic X-cross
    parts.append(build_curved_strip("CrossStrip_A", tan, length=0.142, width=0.042, thickness=0.009, yaw_deg=42.0, z_lift=0.002))
    parts.append(build_curved_strip("CrossStrip_B", tan, length=0.142, width=0.042, thickness=0.010, yaw_deg=-42.0, z_lift=0.008))
    # Soft central gauze cushion bump on top strip & micro perforation dimples
    parts.append(build_curved_strip("CrossPad", pad, length=0.044, width=0.036, thickness=0.004, yaw_deg=-42.0, z_lift=0.017, n_len=6, n_wid=4))
    for ang_deg, z_off in [(42.0, 0.010), (-42.0, 0.016)]:
        yaw = math.radians(ang_deg)
        for d in (-0.044, 0.044):
            for s in (-0.008, 0.008):
                px = d * math.cos(yaw) - s * math.sin(yaw)
                py = d * math.sin(yaw) + s * math.cos(yaw)
                drop = 0.38 - math.sqrt(max(0.02, 0.38 * 0.38 - (px * px + py * py)))
                parts.append(add_prim("sphere", f"Dot_{ang_deg}_{d}_{s}", dot, loc=(px, py, z_off - drop), radius=0.0038, segments=8, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 2. SINGLE STRIP BAND-AID PLASTER (chicken_prop_single_bandaid.glb)
# ---------------------------------------------------------------------------
def build_single_bandaid():
    tan = make_mat("Bruise_BandAidPeach", (0.96, 0.80, 0.62), roughness=0.56, metallic=0.02)
    pad = make_mat("Bruise_GauzeWhite", (0.98, 0.96, 0.92), roughness=0.72, metallic=0.0)
    dot = make_mat("Bruise_BandAidDot", (0.78, 0.58, 0.40), roughness=0.62, metallic=0.02)

    parts = []
    parts.append(build_curved_strip("SingleStrip", tan, length=0.148, width=0.046, thickness=0.010, yaw_deg=0.0, z_lift=0.003))
    parts.append(build_curved_strip("SinglePad", pad, length=0.046, width=0.038, thickness=0.0045, yaw_deg=0.0, z_lift=0.012, n_len=6, n_wid=4))
    for d in (-0.046, -0.036, 0.036, 0.046):
        for s in (-0.010, 0.0, 0.010):
            drop = 0.38 - math.sqrt(max(0.02, 0.38 * 0.38 - (d * d + s * s)))
            parts.append(add_prim("sphere", f"SDot_{d}_{s}", dot, loc=(d, s, 0.012 - drop), radius=0.0036, segments=8, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 3. SWOLLEN CARTOON BUMP ("ตุ่มโน" — chicken_prop_cartoon_bump.glb)
# ---------------------------------------------------------------------------
def build_cartoon_bump():
    bump_red = make_mat("Bruise_SwollenRed", (0.96, 0.36, 0.44), roughness=0.26, metallic=0.02, coat=0.45)
    bump_ring = make_mat("Bruise_SwollenPlum", (0.72, 0.28, 0.56), roughness=0.42, metallic=0.02)
    hi_shine = make_mat("Bruise_BumpShine", (1.0, 0.82, 0.86), roughness=0.14, metallic=0.02, emission_srgb=(1.0, 0.62, 0.68), emission_strength=0.65)

    parts = []
    # Swollen magenta base collar hugging egg curve (slightly recessed at z=-0.012 so zero floating!)
    parts.append(add_prim("sphere", "BumpCollar", bump_ring, loc=(0.0, 0.0, 0.002), scale=(0.070, 0.068, 0.028), segments=18, ring_count=12))
    # Plump glossy red-pink anime bonk bump rising smoothly from center!
    parts.append(add_prim("sphere", "BumpDome", bump_red, loc=(0.0, 0.0, 0.034), scale=(0.052, 0.050, 0.048), segments=20, ring_count=14))
    # Cartoon glossy highlight crescent near bump crest
    parts.append(add_prim("sphere", "BumpHighlight", hi_shine, loc=(-0.018, -0.016, 0.072), scale=(0.016, 0.012, 0.009), segments=10, ring_count=8))
    return parts


# ---------------------------------------------------------------------------
# 4. WHITE MEDICAL GAUZE PATCH WITH TAPE STRIPS (chicken_prop_gauze_patch.glb)
# ---------------------------------------------------------------------------
def build_gauze_patch():
    gauze = make_mat("Bruise_GauzeWhite", (0.98, 0.96, 0.92), roughness=0.74, metallic=0.0)
    tape = make_mat("Bruise_BandAidTan", (0.94, 0.78, 0.58), roughness=0.58, metallic=0.02)
    tint = make_mat("Bruise_TintPink", (0.94, 0.54, 0.62), roughness=0.65, metallic=0.0)

    parts = []
    parts.append(build_curved_strip("GauzeMain", gauze, length=0.105, width=0.095, thickness=0.012, yaw_deg=0.0, z_lift=0.003, n_len=10, n_wid=9))
    # Twin crossing beige medical tape strips anchoring corners cleanly
    parts.append(build_curved_strip("TapeTop", tape, length=0.132, width=0.026, thickness=0.007, yaw_deg=18.0, z_lift=0.013, n_len=10, n_wid=4))
    parts.append(build_curved_strip("TapeBot", tape, length=0.132, width=0.026, thickness=0.007, yaw_deg=-16.0, z_lift=0.014, n_len=10, n_wid=4))
    # Subtle tiny pink medicine drop mark in center of gauze pad
    parts.append(add_prim("sphere", "GauzeDrop", tint, loc=(0.0, 0.0, 0.014), scale=(0.018, 0.015, 0.005), segments=10, ring_count=6))
    return parts


# ---------------------------------------------------------------------------
# 5. DIZZY GOLDEN CARTOON STARS RING (chicken_prop_dizzy_stars.glb)
#    Centered at (0,0,0), orbits smoothly in X-Y plane (X-Z in Godot!)
# ---------------------------------------------------------------------------
def build_star_mesh(name, mat, center, outer_r=0.056, inner_r=0.024, depth=0.020, tilt_deg=18.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    front_c = bm.verts.new((0.0, -depth * 0.5, 0.0))
    back_c = bm.verts.new((0.0, depth * 0.5, 0.0))
    pts = []
    for i in range(10):
        ang = math.pi * 0.5 + i * (math.tau / 10.0)
        r = outer_r if (i % 2 == 0) else inner_r
        pts.append(bm.verts.new((math.cos(ang) * r, 0.0, math.sin(ang) * r)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((front_c, pts[i], pts[ni]))
        bm.faces.new((back_c, pts[ni], pts[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    obj.location = Vector(center)
    obj.rotation_euler = (math.radians(tilt_deg), 0.0, 0.0)
    return obj


def build_dizzy_stars():
    star_gold = make_mat("Bruise_DizzyGold", (1.0, 0.84, 0.16), roughness=0.14, metallic=0.30, emission_srgb=(1.0, 0.78, 0.12), emission_strength=1.55)
    trail_glow = make_mat("Bruise_DizzyTrail", (1.0, 0.80, 0.22), roughness=0.22, metallic=0.15, emission_srgb=(1.0, 0.80, 0.22), emission_strength=0.95)

    parts = []
    orb_r = 0.215
    # Thin glowing motion halo ring connecting stars subtly
    parts.append(add_prim("torus", "DizzyMotionRing", trail_glow, loc=(0.0, 0.0, 0.0), major_radius=orb_r, minor_radius=0.0040, major_segments=32, minor_segments=8))
    # 4 plump cartoon golden stars spaced unevenly with cute height wave!
    for i in range(4):
        ang = math.tau * i / 4.0 + 0.35
        sx = math.cos(ang) * orb_r
        sy = math.sin(ang) * orb_r
        sz = math.sin(ang * 2.0) * 0.028
        star = build_star_mesh(f"DizzyStar_{i}", star_gold, (sx, sy, sz), outer_r=0.056 if i % 2 == 0 else 0.044, inner_r=0.024, depth=0.022, tilt_deg=14.0)
        star.rotation_euler = (math.radians(16.0), 0.0, ang + math.pi * 0.5)
        parts.append(star)
        # Cute mini sparkle bead trailing behind each star!
        ang_b = ang - 0.38
        parts.append(add_prim("sphere", f"DizzyBead_{i}", trail_glow, loc=(math.cos(ang_b) * orb_r, math.sin(ang_b) * orb_r, sz * 0.5), radius=0.014, segments=10, ring_count=6))
    return [join_parts(parts, "DizzyOrbit", pivot=(0.0, 0.0, 0.0))]


def export_asset(parts, glb_name, ao_name, join_all=True):
    out_path = os.path.join(OUT_MODELS, glb_name)
    if join_all:
        export_objs = [join_parts(parts, ao_name, pivot=(0.0, 0.0, 0.0))]
        root_empty = None
    else:
        export_objs = list(parts)
        root_empty = bpy.data.objects.new(ao_name + "_Root", None)
        link_obj(root_empty)
        for o in export_objs:
            o.parent = root_empty

    gpu_utils.bake_ao_and_wire_gltf(
        export_objs,
        img_name=f"ChickenBruise_{ao_name}_AO",
        size=512,
        samples=16,
        distance=0.25,
        multiply_into_albedo=False,
    )

    bpy.ops.object.select_all(action="DESELECT")
    if root_empty is not None:
        root_empty.select_set(True)
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root_empty if root_empty is not None else export_objs[0]

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_materials="EXPORT",
        export_yup=True,
    )
    print(f"[CHICK_BRUISE] Exported {glb_name} ({os.path.getsize(out_path)} bytes)")
    return root_empty if root_empty is not None else export_objs[0]


def render_studio_preview(specs):
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    world = bpy.data.worlds.new("BruisePropsWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*srgb_to_lin((0.14, 0.20, 0.34)), 1.0)
        bg.inputs["Strength"].default_value = 0.78

    floor_mat = make_mat("PreviewFloor", (0.20, 0.26, 0.38), roughness=0.55, metallic=0.08)
    add_prim("cube", "Floor", floor_mat, loc=(0.0, 0.0, -0.05), scale=(10.0, 6.0, 0.10))

    xs = [-1.40, -0.70, 0.00, 0.70, 1.45]
    for idx, (_, glb_name, _, _) in enumerate(specs):
        p = os.path.join(OUT_MODELS, glb_name)
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        wrap = bpy.data.objects.new(f"Wrap_{idx}", None)
        link_obj(wrap)
        for r in roots:
            r.parent = wrap
        wrap.location = (xs[idx], 0.0, 0.24 if idx == 4 else 0.10)
        wrap.rotation_euler = (math.radians(18.0) if idx == 4 else math.radians(52.0), 0.0, math.radians(-12.0))
        wrap.scale = (1.15, 1.15, 1.15) if idx == 4 else (2.4, 2.4, 2.4)

    for nm, loc, rot, energy, col in [
        ("KeyLight", (2.8, -4.5, 4.2), (math.radians(50), 0, math.radians(24)), 340.0, (1.0, 0.96, 0.90)),
        ("FillLight", (-3.2, -2.5, 2.4), (math.radians(60), 0, math.radians(-48)), 160.0, (0.72, 0.88, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=nm, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 2.6
        lobj = bpy.data.objects.new(name=nm, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj)
    cam_obj.location = Vector((0.0, -4.1, 1.35))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 0.16)) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj

    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 560
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)
    print(f"[CHICK_BRUISE] Saved OptiX preview: {PREVIEW_OUT}")


def main():
    specs = [
        (build_cross_bandaid, "chicken_prop_cross_bandaid.glb", "CrossBandAid", True),
        (build_single_bandaid, "chicken_prop_single_bandaid.glb", "SingleBandAid", True),
        (build_cartoon_bump, "chicken_prop_cartoon_bump.glb", "CartoonBump", True),
        (build_gauze_patch, "chicken_prop_gauze_patch.glb", "GauzePatch", True),
        (build_dizzy_stars, "chicken_prop_dizzy_stars.glb", "DizzyStars", False),
    ]

    for builder_fn, glb_name, ao_name, join_all in specs:
        clear_scene()
        gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)
        parts = builder_fn()
        export_asset(parts, glb_name, ao_name, join_all=join_all)

    clear_scene()
    for idx, (_, glb_name, _, _) in enumerate(specs):
        p = os.path.join(OUT_MODELS, glb_name)
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        for o in bpy.context.scene.objects:
            if o not in before and o.parent is None:
                o.location.x += (idx - 2.0) * 0.8
    blend_out = os.path.join(BLEND_DIR, "chicken_bruise_props.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_out)
    print(f"[CHICK_BRUISE] Saved archive blend: {blend_out}")

    render_studio_preview(specs)


if __name__ == "__main__":
    main()
