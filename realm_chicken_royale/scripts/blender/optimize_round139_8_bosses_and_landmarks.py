"""
Round 139 (Phase 1 — 8 Iconic Boss & Landmark GLBs Planar Polish!)
Applies non-destructive Planar DISSOLVE (2.5 deg, delimit={'MATERIAL'}) + double-vertex weld + crisp 42/48-deg
architectural EdgeSplit normals across the 8 heaviest remaining non-cosmetic custom world/boss GLBs while
strictly preserving every animated/named child (BossBody, BossStagBody, BossCore, BossArmL, BossArmR,
BossCrownRing, BountyCrest, RoyalBountyBoardBase, SakuraGazeboArch, GhibliAncientSpiritCanopyTree),
NULL_MAT=0, 0 embedded images, local transforms (<0.001), and every legacy verify_game.gd bound.

Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Theme Sets, 11 Skin Tones untouched).
Mandatory silent CLI:
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python-exit-code 1 --python optimize_round139_8_bosses_and_landmarks.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r139_orig_8_bosses_landmarks")
os.makedirs(BACKUP_DIR, exist_ok=True)


TARGETS = [
    # (filename, min_v, max_v, min_s, max_s, max_kb, split_deg, req_children, no_dec_names)
    (
        "boss_sun_sphinx.glb",
        1600, 7500, 5, 20, 205, 42.0,
        ["BossBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        ["BossCore", "BossCrownRing"],
    ),
    (
        "boss_arcane_golem.glb",
        3000, 8500, 10, 24, 205, 42.0,
        ["BossBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        ["BossCore", "BossCrownRing"],
    ),
    (
        "boss_frost_wyrm.glb",
        1200, 7500, 6, 22, 195, 42.0,
        ["BossBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        ["BossCore", "BossCrownRing"],
    ),
    (
        "ghibli_magma_colossus_boss.glb",
        2200, 8500, 6, 24, 205, 42.0,
        ["BossBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        ["BossCore", "BossCrownRing"],
    ),
    (
        "boss_forest_deer_spirit.glb",
        2400, 8000, 10, 24, 205, 42.0,
        ["BossStagBody", "BossCore", "BossArmL", "BossArmR", "BossCrownRing"],
        ["BossCore", "BossCrownRing"],
    ),
    (
        "royal_bounty_board.glb",
        1000, 4000, 7, 12, 125, 42.0,
        ["BountyCrest", "RoyalBountyBoardBase"],
        ["BountyCrest"],
    ),
    (
        "sakura_gazebo_arch.glb",
        1200, 4000, 5, 10, 100, 42.0,
        ["SakuraGazeboArch"],
        [],
    ),
    (
        "ghibli_ancient_spirit_canopy_tree.glb",
        600, 2500, 3, 5, 90, 48.0,
        ["GhibliAncientSpiritCanopyTree"],
        [],
    ),
]


def count_null_mats(mesh_objs):
    null_count = 0
    for o in mesh_objs:
        mats = list(o.data.materials)
        if len(mats) == 0:
            null_count += 1
            continue
        for m in mats:
            if m is None:
                null_count += 1
        for p in o.data.polygons:
            if p.material_index < 0 or p.material_index >= len(mats) or mats[p.material_index] is None:
                null_count += 1
    return null_count


def apply_collapse_fallback(mesh_objs, no_dec_names, split_deg, ratio=0.82):
    candidates = [o for o in mesh_objs if o.name not in no_dec_names]
    if not candidates:
        return False
    biggest = max(candidates, key=lambda obj: len(obj.data.vertices))
    bpy.ops.object.select_all(action="DESELECT")
    biggest.select_set(True)
    bpy.context.view_layer.objects.active = biggest

    bm_w = bmesh.new()
    bm_w.from_mesh(biggest.data)
    bmesh.ops.remove_doubles(bm_w, verts=bm_w.verts[:], dist=0.002)
    bm_w.normal_update()
    bm_w.to_mesh(biggest.data)
    bm_w.free()

    col = biggest.modifiers.new(name="R139FitCap", type="DECIMATE")
    col.decimate_type = "COLLAPSE"
    col.ratio = ratio
    col.delimit = {"MATERIAL"}
    bpy.ops.object.modifier_apply(modifier=col.name)

    bm_t = bmesh.new()
    bm_t.from_mesh(biggest.data)
    bmesh.ops.triangulate(bm_t, faces=bm_t.faces[:])
    for f in bm_t.faces:
        f.smooth = True
    bm_t.normal_update()
    bm_t.to_mesh(biggest.data)
    bm_t.free()

    es2 = biggest.modifiers.new(name="R139EdgeSplit2", type="EDGE_SPLIT")
    es2.use_edge_angle = True
    es2.split_angle = math.radians(split_deg)
    es2.use_edge_sharp = False
    bpy.ops.object.modifier_apply(modifier=es2.name)
    return True


def export_glb(filepath):
    bpy.ops.export_scene.gltf(
        filepath=filepath,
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


def verify_reimport(filepath, fn, orig_names, orig_mats, orig_locs, min_v, max_v, min_s, max_s, max_kb, req_children):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=filepath)

    assert len(bpy.data.images) == 0, f"{fn} re-import still has {len(bpy.data.images)} embedded images!"
    reimp_meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    reimp_names = [o.name for o in reimp_meshes]
    assert sorted(reimp_names) == sorted(orig_names), f"{fn} re-import names drifted: {reimp_names} vs {orig_names}"
    for ch in req_children:
        assert ch in reimp_names, f"{fn} re-import missing required child {ch}!"

    for o in reimp_meshes:
        loc_diff = max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name]))
        assert loc_diff < 0.001, f"{fn} {o.name} location drifted by {loc_diff}"
        mat_diff = max(abs(o.matrix_local[r][c] - orig_mats[o.name][r][c]) for r in range(4) for c in range(4))
        assert mat_diff < 0.001, f"{fn} {o.name} matrix_local drifted by {mat_diff}"

    null_mats = count_null_mats(reimp_meshes)
    assert null_mats == 0, f"{fn} re-import has NULL_MAT={null_mats}!"

    rv = sum(len(o.data.vertices) for o in reimp_meshes)
    rs = sum(len(o.data.materials) for o in reimp_meshes)
    rkb = os.path.getsize(filepath) / 1024.0
    assert min_v <= rv <= max_v, f"{fn} re-import verts {rv} out of [{min_v}, {max_v}]!"
    assert min_s <= rs <= max_s, f"{fn} re-import surfs {rs} out of [{min_s}, {max_s}]!"
    assert rkb <= max_kb, f"{fn} re-import size {rkb:.1f}KB exceeded {max_kb}KB!"
    return rv, rs, rkb


def process_glb(fn, min_v, max_v, min_s, max_s, max_kb, split_deg, req_children, no_dec_names):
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
    orig_s = sum(len(o.data.materials) for o in mesh_objs)
    orig_names = [o.name for o in mesh_objs]
    orig_locs = {o.name: tuple(o.location) for o in mesh_objs}
    orig_mats = {o.name: o.matrix_local.copy() for o in mesh_objs}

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
            dec = o.modifiers.new(name="R139Planar", type="DECIMATE")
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

        es = o.modifiers.new(name="R139EdgeSplit", type="EDGE_SPLIT")
        es.use_edge_angle = True
        es.split_angle = math.radians(split_deg)
        es.use_edge_sharp = False
        bpy.ops.object.modifier_apply(modifier=es.name)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)

    if sum(len(o.data.vertices) for o in mesh_objs) > max_v:
        apply_collapse_fallback(mesh_objs, no_dec_names, split_deg, ratio=0.82)

    assert len(bpy.data.images) == 0, f"{fn} pre-export images != 0!"
    assert count_null_mats(mesh_objs) == 0, f"{fn} pre-export NULL_MAT != 0!"

    export_glb(src_live)
    new_kb = os.path.getsize(src_live) / 1024.0

    # Collapse fallback if file size exceeds max_kb (e.g. boss_sun_sphinx.glb <= 205 KB)
    attempts = 0
    while new_kb > max_kb and attempts < 3:
        attempts += 1
        applied = apply_collapse_fallback(mesh_objs, no_dec_names, split_deg, ratio=0.82)
        if not applied:
            break
        export_glb(src_live)
        new_kb = os.path.getsize(src_live) / 1024.0

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    for ch in req_children:
        assert ch in orig_names, f"Missing required child {ch} on {fn}!"
    for o in mesh_objs:
        assert max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name])) < 0.001
    assert min_v <= new_v <= max_v, f"{fn} verts {new_v} out of [{min_v}, {max_v}]!"
    assert min_s <= new_s <= max_s, f"{fn} surfs {new_s} out of [{min_s}, {max_s}]!"
    assert new_kb <= max_kb, f"{fn} size {new_kb:.1f}KB exceeded cap {max_kb}KB!"

    # Re-import exported GLB in Blender to verify all invariants on disk artifact
    rv, rs, rkb = verify_reimport(
        src_live, fn, orig_names, orig_mats, orig_locs,
        min_v, max_v, min_s, max_s, max_kb, req_children
    )

    print(
        f"[R139-OPT] {fn}: {orig_kb:.1f}KB -> {rkb:.1f}KB (cap {max_kb}KB) | "
        f"verts {orig_v} -> {rv} ([{min_v},{max_v}]) | surfs {orig_s} -> {rs} ([{min_s},{max_s}]) | "
        f"meshes {len(orig_names)} | imgs {orig_imgs} -> 0 | NULL_MAT=0 | REIMPORT_OK=True"
    )
    return orig_kb, rkb, orig_v, rv, orig_s, rs, orig_imgs


def main():
    tok = tnk = 0.0
    tov = tnv = ti = 0
    for fn, min_v, max_v, min_s, max_s, max_kb, split_deg, req_c, nd in TARGETS:
        okb, nkb, ov, nv, os_, ns, oi = process_glb(
            fn, min_v, max_v, min_s, max_s, max_kb, split_deg, req_c, nd
        )
        tok += okb
        tnk += nkb
        tov += ov
        tnv += nv
        ti += oi
    print(
        f"[R139-TOTAL] 8 Boss & Landmark GLBs: {tok:.1f}KB ({tok/1024.0:.2f}MB) -> "
        f"{tnk:.1f}KB ({tnk/1024.0:.2f}MB) | verts {tov} -> {tnv} | imgs {ti} -> 0 | NULL_MAT=0"
    )


if __name__ == "__main__":
    main()
