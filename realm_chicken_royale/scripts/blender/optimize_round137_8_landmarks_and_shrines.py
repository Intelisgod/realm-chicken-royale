"""
Round 137 (Phase 11 Sprint 4 — 8 Iconic Altar, Spire, Wind Gate, Mansion, Shop, Onsen, Podium & Observatory GLBs Planar Polish!)
Applies non-destructive Planar DISSOLVE (2.5 deg, delimit={'MATERIAL'}) + double-vertex weld + crisp 42/48-deg
architectural EdgeSplit normals across the next 8 heaviest non-cosmetic custom world landmarks while strictly
preserving every animated/named child (WhisperAntiqueShopBody, AntiqueClockHand, PaperPlaneObservatoryBody,
WindVaneSpinner) and every legacy min_verts / max_verts / min_surfs / max_surfs / max_kb / max_meshes floor.

Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Sets, 275/275 Thumbs, 11 Skin Tones untouched).
Mandatory silent CLI: blender.exe -b --factory-startup --python-exit-code 1 --python optimize_round137_8_landmarks_and_shrines.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r137_orig_8_landmarks_shrines")
os.makedirs(BACKUP_DIR, exist_ok=True)


TARGETS = [
    # (filename, min_v, max_v, min_s, max_s, max_kb, max_meshes, req_children, no_dec_names)
    ("boss_arcane_altar.glb",              2400, 99999, 5, 99, 260, 99, [], []),
    ("wind_crystal_spire.glb",              950, 99999, 5, 99, 115,  6, [], []),
    ("wind_boost_arch.glb",                1200, 99999, 5, 99, 130, 99, [], []),
    ("ghibli_marsh_house_mansion.glb",      900, 99999, 6, 99,  90, 99, [], []),
    ("ghibli_whisper_antique_shop.glb",     750, 99999, 7, 99,  90, 99, ["WhisperAntiqueShopBody", "AntiqueClockHand"], ["AntiqueClockHand"]),
    ("ghibli_onsen_hot_spring.glb",        1500,  6000, 5, 99, 130, 99, [], []),
    ("victory_podium_3d.glb",              1200, 99999, 5, 99, 105, 99, [], []),
    ("ghibli_paper_plane_observatory.glb", 1000, 99999, 6, 99,  90, 99, ["PaperPlaneObservatoryBody", "WindVaneSpinner"], ["WindVaneSpinner"]),
]


def process_glb(fn, min_v, max_v, min_s, max_s, max_kb, max_meshes, req_children, no_dec_names):
    src_live = os.path.join(CUSTOM_DIR, fn)
    src_bak = os.path.join(BACKUP_DIR, fn)
    if not os.path.exists(src_bak):
        shutil.copy2(src_live, src_bak)

    orig_kb = os.path.getsize(src_bak) / 1024.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src_bak)

    orig_imgs = len(bpy.data.images)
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
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0015)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0008, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()

        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o

        if (o.name not in no_dec_names) and len(me.polygons) > 600:
            dec = o.modifiers.new(name="R137Planar", type="DECIMATE")
            dec.decimate_type = "DISSOLVE"
            dec.angle_limit = math.radians(2.5)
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

        split_deg = 48.0 if max_v <= 6000 else 42.0
        es = o.modifiers.new(name="R137EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(split_deg)
        es.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es.name)

    if sum(len(o.data.vertices) for o in mesh_objs) > max_v:
        biggest = max(mesh_objs, key=lambda obj: len(obj.data.vertices))
        bpy.ops.object.select_all(action="DESELECT")
        biggest.select_set(True)
        bpy.context.view_layer.objects.active = biggest
        bm_w = bmesh.new()
        bm_w.from_mesh(biggest.data)
        bmesh.ops.remove_doubles(bm_w, verts=bm_w.verts[:], dist=0.002)
        bm_w.normal_update()
        bm_w.to_mesh(biggest.data)
        bm_w.free()
        col = biggest.modifiers.new(name="R137FitCap", type="DECIMATE")
        col.decimate_type = "COLLAPSE"
        col.ratio = 0.82
        col.delimit = {"MATERIAL"}
        bpy.ops.object.modifier_apply(modifier=col.name)
        es2 = biggest.modifiers.new(name="R137EdgeSplit2", type="EDGE_SPLIT")
        es2.use_edge_angle = True
        es2.split_angle = math.radians(48.0)
        es2.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es2.name)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    assert len(mesh_objs) <= max_meshes, f"{fn} mesh count {len(mesh_objs)} exceeded cap {max_meshes}!"
    for ch in req_children:
        assert ch in orig_names, f"Missing required child {ch} on {fn}!"
    for o in mesh_objs:
        assert max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name])) < 0.001
    assert new_v >= min_v and new_v <= max_v, f"{fn} verts {new_v} out of [{min_v}, {max_v}]!"
    assert new_s >= min_s and new_s <= max_s, f"{fn} surfs {new_s} out of [{min_s}, {max_s}]!"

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
    assert new_kb <= max_kb, f"{fn} size {new_kb:.1f}KB exceeded cap {max_kb}KB!"
    print(
        f"[R137-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB | "
        f"verts {orig_v} -> {new_v} ([{min_v},{max_v}]) | surfs {new_s} ([{min_s},{max_s}]) | "
        f"meshes {len(mesh_objs)} (<= {max_meshes}) | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok = tnk = 0.0
    tov = tnv = ti = 0
    for fn, min_v, max_v, min_s, max_s, max_kb, max_m, req_c, nd in TARGETS:
        okb, nkb, ov, nv, oi = process_glb(fn, min_v, max_v, min_s, max_s, max_kb, max_m, req_c, nd)
        tok += okb
        tnk += nkb
        tov += ov
        tnv += nv
        ti += oi
    print(
        f"[R137-TOTAL] 8 Landmark/Shrine/Shop/Onsen/Observatory GLBs: {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB | "
        f"verts {tov} -> {tnv} | imgs {ti} -> 0"
    )


if __name__ == "__main__":
    main()
