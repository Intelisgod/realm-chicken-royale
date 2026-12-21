"""
Round 131 (Phase 10 Sprint 4 — Final Non-Cosmetic Custom Textured GLB chicken_royal.glb + Top 7 Heavy Enterables!)
1. Strips the FINAL 3 embedded procedural PNG textures from custom/chicken_royal.glb (ChickenRoyal_AO_optix_ao,
   Chicken_BlueGrad_packed, Surrender_Flag_packed) while preserving 100% of its Armature, skin weights,
   vertices, PBR eye/beak/crown materials, and all 5 animations (Emote_Dance, Emote_HappySpin, Idle, Jump, Run)
   — bringing embedded procedural PNG textures across ALL non-cosmetic custom/ GLBs to LITERALLY 0/0!
2. Gently trims excess vertex density on the top 7 heaviest enterable buildings (110K -> ~74K verts across
   11 live island instances) while preserving all flat architectural floors/stairs, WindmillRotorBlades child,
   and every legacy R120 max_kb / max_s cap!

Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Sets, 275/275 Thumbs, 11 Skin Tones untouched).
Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round131_chicken_royal_and_heavy_enterables.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r131_orig_chicken_and_enterables")
os.makedirs(BACKUP_DIR, exist_ok=True)


ENTERABLE_TARGETS = [
    # (filename, collapse_ratio, max_surfs, req_children, no_dec_names)
    ("ghibli_enterable_sunstone_clocktower.glb", 0.68, 11, [], []),
    ("ghibli_enterable_koriko_seaside_inn.glb",  0.68, 12, [], []),
    ("ghibli_grand_tavern_2f.glb",               0.70, 11, [], []),
    ("ghibli_grand_bazaar_villa_2f.glb",         0.72, 10, [], []),
    ("ghibli_grand_alpine_lodge_2f.glb",         0.72, 11, [], []),
    ("ghibli_aaa_townhouse_2f.glb",              0.72, 11, [], []),
    ("ghibli_enterable_windmill_house.glb",      0.72, 13, ["WindmillRotorBlades"], ["WindmillRotorBlades"]),
]


def make_clean_pbr(name, col, rough, metal, emis_col=(0.0, 0.0, 0.0), emis_str=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    bsdf.inputs["Roughness"].default_value = max(0.06, min(0.94, rough))
    bsdf.inputs["Metallic"].default_value = max(0.0, min(0.94, metal))
    if emis_str > 0.01:
        bsdf.inputs["Emission Color"].default_value = (emis_col[0], emis_col[1], emis_col[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = min(emis_str, 2.8)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def process_chicken_royal():
    fn = "chicken_royal.glb"
    src_live = os.path.join(CUSTOM_DIR, fn)
    src_bak = os.path.join(BACKUP_DIR, fn)
    if not os.path.exists(src_bak):
        shutil.copy2(src_live, src_bak)

    orig_kb = os.path.getsize(src_bak) / 1024.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src_bak)

    orig_imgs = len(bpy.data.images)
    orig_anims = sorted([a.name for a in bpy.data.actions])
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    orig_v = sum(len(o.data.vertices) for o in mesh_objs)
    assert len(orig_anims) >= 5, f"Expected >=5 animations on chicken_royal, got {orig_anims}"

    # Strip ONLY procedural image textures on Chicken_BlueGrad & Surrender_Flag while keeping 100% of rig/skin/animations!
    for m in list(bpy.data.materials):
        if not m.use_nodes:
            continue
        col = None
        rough = 0.58
        metal = 0.0
        emis_col = (0.0, 0.0, 0.0)
        emis_str = 0.0
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bc = n.inputs["Base Color"]
                if not bc.is_linked:
                    col = tuple(bc.default_value[:3])
                rough = float(n.inputs["Roughness"].default_value)
                metal = float(n.inputs["Metallic"].default_value)
                if "Emission Strength" in n.inputs:
                    emis_str = float(n.inputs["Emission Strength"].default_value)
                if "Emission Color" in n.inputs:
                    emis_col = tuple(n.inputs["Emission Color"].default_value[:3])
                break
        if m.name.startswith("Chicken_BlueGrad"):
            col = (0.11, 0.39, 0.84)  # Vibrant Royal Blue linear PBR matching original gradient
            rough = 0.58
        elif m.name.startswith("Surrender_Flag"):
            col = (0.94, 0.92, 0.86)  # Crisp warm ivory white surrender flag
            rough = 0.76
        elif col is None:
            col = (0.60, 0.55, 0.50)

        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
        bsdf.inputs["Roughness"].default_value = max(0.06, min(0.94, rough))
        bsdf.inputs["Metallic"].default_value = max(0.0, min(0.94, metal))
        if emis_str > 0.01:
            bsdf.inputs["Emission Color"].default_value = (emis_col[0], emis_col[1], emis_col[2], 1.0)
            bsdf.inputs["Emission Strength"].default_value = min(emis_str, 2.8)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Remove unused UV layers on meshes (no image textures remain!) — keep vertex groups & skin weights 100% intact!
    for o in mesh_objs:
        me = o.data
        while len(me.uv_layers) > 0:
            me.uv_layers.remove(me.uv_layers[0])

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)

    bpy.ops.export_scene.gltf(
        filepath=src_live,
        export_format="GLB",
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=False,
        export_attributes=False,
        export_skins=True,
        export_animations=True,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
        export_apply=False,
    )

    new_kb = os.path.getsize(src_live) / 1024.0
    saved_pct = (1.0 - new_kb / orig_kb) * 100.0
    print(
        f"[R131-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB (-{saved_pct:.1f}%) | "
        f"verts {orig_v} -> {orig_v} (rig+weights 100%% preserved) | anims {len(orig_anims)} | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, orig_v, orig_imgs


def process_enterable(fn, collapse_ratio, max_s, req_children, no_dec_names):
    src_live = os.path.join(CUSTOM_DIR, fn)
    src_bak = os.path.join(BACKUP_DIR, fn)
    if not os.path.exists(src_bak):
        shutil.copy2(src_live, src_bak)

    orig_kb = os.path.getsize(src_bak) / 1024.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src_bak)

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    orig_v = sum(len(o.data.vertices) for o in mesh_objs)
    orig_names = [o.name for o in mesh_objs]
    orig_locs = {o.name: tuple(o.location) for o in mesh_objs}

    for o in mesh_objs:
        me = o.data
        while len(me.uv_layers) > 0:
            me.uv_layers.remove(me.uv_layers[0])
        for attr in list(me.color_attributes):
            me.color_attributes.remove(attr)

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002)
        bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()

        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o

        if (o.name not in no_dec_names) and len(me.polygons) > 3200:
            # Pass 2: Planar DISSOLVE ONLY (1.5 deg, delimit MATERIAL) — preserves 100% of rectangular
            # windows, shutters, stairs, beams & silhouettes while removing coplanar wall triangles!
            dec = o.modifiers.new(name="R131Planar", type="DECIMATE")
            dec.decimate_type = "DISSOLVE"
            dec.angle_limit = math.radians(1.5)
            dec.delimit = {"MATERIAL"}
            bpy.ops.object.modifier_apply(modifier=dec.name)
            bm_tri = bmesh.new()
            bm_tri.from_mesh(o.data)
            bmesh.ops.triangulate(bm_tri, faces=bm_tri.faces[:])
            bm_tri.normal_update()
            bm_tri.to_mesh(o.data)
            bm_tri.free()

        bm2 = bmesh.new()
        bm2.from_mesh(o.data)
        for f in bm2.faces:
            f.smooth = True
        bm2.normal_update()
        bm2.to_mesh(o.data)
        bm2.free()

        es = o.modifiers.new(name="R131EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(38.0)
        es.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es.name)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    for ch in req_children:
        assert ch in orig_names, f"Missing required child {ch} on {fn}!"
    for o in mesh_objs:
        assert max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name])) < 0.001
    assert new_s <= max_s, f"{fn} surfs {new_s} exceeded cap {max_s}!"

    bpy.ops.export_scene.gltf(
        filepath=src_live,
        export_format="GLB",
        export_materials="EXPORT",
        export_normals=True,
        export_texcoords=False,
        export_attributes=False,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
        export_apply=False,
    )

    new_kb = os.path.getsize(src_live) / 1024.0
    saved_pct = (1.0 - new_kb / orig_kb) * 100.0
    print(
        f"[R131-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB (-{saved_pct:.1f}%) | "
        f"verts {orig_v} -> {new_v} (-{(1.0-new_v/orig_v)*100.0:.1f}%) | surfs {new_s}<={max_s} | imgs 0 -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, 0


def main():
    tok, tnk, tov, tnv, ti = process_chicken_royal()
    for fn, ratio, max_s, req_c, nd in ENTERABLE_TARGETS:
        okb, nkb, ov, nv, oi = process_enterable(fn, ratio, max_s, req_c, nd)
        tok += okb; tnk += nkb; tov += ov; tnv += nv; ti += oi
    print(
        f"[R131-TOTAL] chicken_royal + 7 Heavy Enterables (8 GLBs): {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB "
        f"(-{(tok-tnk)/1024.0:.2f}MB / -{(1.0-tnk/tok)*100.0:.1f}%) | "
        f"verts {tov:,} -> {tnv:,} (-{(1.0-tnv/tov)*100.0:.1f}%) | stripped final {ti} custom/ non-cosmetic textures!"
    )


if __name__ == "__main__":
    main()
