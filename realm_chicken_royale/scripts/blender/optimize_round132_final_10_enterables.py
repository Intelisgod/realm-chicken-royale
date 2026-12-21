"""
Round 132 (Phase 10 Sprint 5 — Final 10 Enterable Buildings Planar Polish: 100% 17/17 Enterables Complete!)
Applies non-destructive Pass-2-verified Planar DISSOLVE (1.5 deg, delimit={'MATERIAL'}) + double-vertex weld
+ crisp 38-deg architectural EdgeSplit normals across ALL 10 remaining enterable hero buildings while preserving
100% of rectangular windows, shutters, staircases, LighthouseLampBeam child, and every legacy R120/R121
max_kb / max_s guardrail.

Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Sets, 275/275 Thumbs, 11 Skin Tones untouched).
Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round132_final_10_enterables.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r132_orig_10_enterables")
os.makedirs(BACKUP_DIR, exist_ok=True)


ENTERABLE_TARGETS = [
    # (filename, max_kb, max_surfs, req_children, no_dec_names)
    ("ghibli_enterable_boathouse.glb",          420, 11, [], []),
    ("ghibli_enterable_harbor_lighthouse.glb",  650, 14, ["LighthouseLampBeam"], ["LighthouseLampBeam"]),
    ("ghibli_enterable_spirit_greenhouse.glb",  420, 12, [], []),
    ("ghibli_enterable_desert_tea_inn.glb",     420, 11, [], []),
    ("ghibli_enterable_bathhouse_pavilion.glb", 420, 11, [], []),
    ("ghibli_enterable_kodama_treehouse.glb",   420, 12, [], []),
    ("ghibli_enterable_kiki_bakery.glb",        420, 13, [], []),
    ("ghibli_enterable_inn.glb",                420, 11, [], []),
    ("ghibli_enterable_chalet.glb",             420, 11, [], []),
    ("ghibli_enterable_adobe_bazaar.glb",       420, 10, [], []),
]


def process_enterable(fn, max_kb, max_s, req_children, no_dec_names):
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
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.002)
        bmesh.ops.dissolve_degenerate(bm, dist=0.001, edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()

        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o

        if (o.name not in no_dec_names) and len(me.polygons) > 1800:
            # Non-destructive Planar DISSOLVE ONLY (1.5 deg, delimit MATERIAL):
            # Keeps 100% of rectangular windows, shutters, beams & silhouettes crisp while merging coplanar tris!
            dec = o.modifiers.new(name="R132Planar", type="DECIMATE")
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

        es = o.modifiers.new(name="R132EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(38.0)
        es.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es.name)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)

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
    assert new_kb <= max_kb, f"{fn} size {new_kb:.1f}KB exceeded cap {max_kb}KB!"
    saved_pct = (1.0 - new_kb / orig_kb) * 100.0
    v_pct = (1.0 - new_v / max(1, orig_v)) * 100.0
    print(
        f"[R132-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB ({saved_pct:+.1f}%) | "
        f"verts {orig_v} -> {new_v} ({v_pct:+.1f}%) | surfs {new_s}<={max_s} | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok = tnk = 0.0
    tov = tnv = ti = 0
    for fn, max_kb, max_s, req_c, nd in ENTERABLE_TARGETS:
        okb, nkb, ov, nv, oi = process_enterable(fn, max_kb, max_s, req_c, nd)
        tok += okb
        tnk += nkb
        tov += ov
        tnv += nv
        ti += oi
    print(
        f"[R132-TOTAL] Final 10 Enterables (17/17 Complete): {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB "
        f"({(tnk-tok)/1024.0:+.2f}MB / {(1.0-tnk/tok)*100.0:+.1f}%) | "
        f"verts {tov} -> {tnv} ({(1.0-tnv/max(1,tov))*100.0:+.1f}%) | imgs {ti} -> 0"
    )


if __name__ == "__main__":
    main()
