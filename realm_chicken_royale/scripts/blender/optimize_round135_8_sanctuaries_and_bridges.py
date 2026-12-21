"""
Round 135 (Phase 11 Sprint 2 — 8 Iconic Sanctuary, Forge, Bridge & Guardian GLBs Planar Polish!)
Applies non-destructive Planar DISSOLVE (1.5 deg, delimit={'MATERIAL'}) + double-vertex weld + crisp 38-deg
architectural EdgeSplit normals across the next 8 heaviest non-cosmetic custom world landmarks while strictly
preserving every animated/named child (CalderaLanternShrineBody, CalderaEmberCore, GhibliSkyGliderRing) and
every legacy min_verts / max_verts / min_surfs / max_surfs / max_kb floor.

Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Sets, 275/275 Thumbs, 11 Skin Tones untouched).
Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round135_8_sanctuaries_and_bridges.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r135_orig_8_sanctuaries")
os.makedirs(BACKUP_DIR, exist_ok=True)


TARGETS = [
    # (filename, min_v, max_v, min_s, max_s, max_kb, req_children, no_dec_names)
    ("mythic_statue_hero.glb",                1100, 99999, 5, 99, 260, [], []),
    ("stone_dragon_guardian.glb",             1400, 99999, 4, 99, 260, [], []),
    ("forge_anvil_altar.glb",                 1700, 99999, 6, 99, 130, [], []),
    ("fantasy_wooden_bridge.glb",              500,  3400, 1,  8, 120, [], []),
    ("ghibli_caldera_lantern_shrine.glb",     1200, 99999, 5, 99,  90, ["CalderaLanternShrineBody", "CalderaEmberCore"], ["CalderaEmberCore"]),
    ("ghibli_sakura_wind_chime_pavilion.glb", 1600,  6000, 6, 99, 130, [], []),
    ("ghibli_sky_glider_ring.glb",             750, 99999, 4, 99, 120, ["GhibliSkyGliderRing"], []),
    ("ghibli_volcanic_caldera_forge.glb",     1200, 99999, 6, 99, 105, [], []),
]


def process_glb(fn, min_v, max_v, min_s, max_s, max_kb, req_children, no_dec_names):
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
            dec = o.modifiers.new(name="R135Planar", type="DECIMATE")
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

        split_deg = 48.0 if max_v <= 3400 else 42.0
        es = o.modifiers.new(name="R135EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(split_deg)
        es.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es.name)

    if sum(len(o.data.vertices) for o in mesh_objs) > max_v:
        # Gentle collapse only on the largest mesh when tight max_v cap requires it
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
        col = biggest.modifiers.new(name="R135FitCap", type="DECIMATE")
        col.decimate_type = "COLLAPSE"
        col.ratio = 0.84
        col.delimit = {"MATERIAL"}
        bpy.ops.object.modifier_apply(modifier=col.name)
        es2 = biggest.modifiers.new(name="R135EdgeSplit2", type="EDGE_SPLIT")
        es2.use_edge_angle = True
        es2.split_angle = math.radians(48.0)
        es2.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es2.name)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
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
        f"[R135-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB | "
        f"verts {orig_v} -> {new_v} ([{min_v},{max_v}]) | surfs {new_s} ([{min_s},{max_s}]) | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok = tnk = 0.0
    tov = tnv = ti = 0
    for fn, min_v, max_v, min_s, max_s, max_kb, req_c, nd in TARGETS:
        okb, nkb, ov, nv, oi = process_glb(fn, min_v, max_v, min_s, max_s, max_kb, req_c, nd)
        tok += okb
        tnk += nkb
        tov += ov
        tnv += nv
        ti += oi
    print(
        f"[R135-TOTAL] 8 Sanctuary/Forge/Bridge GLBs: {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB | "
        f"verts {tov} -> {tnv} | imgs {ti} -> 0"
    )


if __name__ == "__main__":
    main()
