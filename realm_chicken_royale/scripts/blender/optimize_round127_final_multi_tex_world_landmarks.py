"""
Round 127 (Phase 9 Sprint 5 — PHASE 9 FINALE! 10 Final Multi-Texture & Hero Transit World GLBs!)
Strips 18 embedded procedural PNG textures across ALL 8 remaining 2-texture world/flora/chest GLBs
plus Spirit Express Train & Starfall Meteor Core — reaching 100% ZERO multi-texture world GLBs left
in custom/ (139 embedded PNG textures stripped across Phase 9 R123-R127!) and pushing ALL 4/4 modes
toward SUB-900MB VRAM!

Optimizes in-place from untouched backups (%TEMP%/r127_orig_landmarks/):
  1. arcane_shrine.glb                (145.7 KB, 2 imgs, min_v>=650,  min_s>=5 — multi-placed shrines!)
  2. sakura_gazebo_arch.glb           (140.2 KB, 2 imgs, min_v>=1200, max_v<=4000, min_s>=5)
  3. ghibli_oasis_date_palm.glb       (128.3 KB, 2 imgs, min_v>=750,  min_s>=3 — multi-placed Oasis palms!)
  4. ghibli_scroll_shrine_desk.glb    (119.0 KB, 2 imgs, min_v>=400,  min_s>=5)
  5. mythic_dragon_chest.glb          (118.7 KB, 2 imgs, min_v>=580,  min_s>=4)
  6. ghibli_floating_sky_lantern.glb  (116.5 KB, 2 imgs, min_v>=600,  min_s>=4 — multi-placed lanterns!)
  7. ghibli_volcanic_ember_cedar.glb  (115.4 KB, 2 imgs, min_v>=800,  min_s>=4 — multi-placed Caldera cedars!)
  8. ghibli_tidal_treasure_chest.glb  ( 86.8 KB, 2 imgs, min_v>=500,  min_s>=4)
  9. ghibli_spirit_express_train.glb  (193.2 KB, 1 img,  min_v>=1600, min_s>=5)
 10. starfall_meteor_core.glb         (128.6 KB, 1 img,  min_v>=950,  min_s>=4, child=StarRing)

Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round127_final_multi_tex_world_landmarks.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r127_orig_landmarks")
os.makedirs(BACKUP_DIR, exist_ok=True)


# (filename, collapse_ratio, min_verts_floor, max_verts_ceil, min_surfs_floor, required_names, no_decimate_names)
LANDMARK_TARGETS = [
    ("arcane_shrine.glb",               0.70,  750, 5800, 5, [], []),
    ("sakura_gazebo_arch.glb",          0.68, 1300, 3900, 5, [], []),
    ("ghibli_oasis_date_palm.glb",      0.70,  850, 5800, 3, [], []),
    ("ghibli_scroll_shrine_desk.glb",   0.72,  500, 5800, 5, [], []),
    ("mythic_dragon_chest.glb",         0.70,  650, 5800, 4, [], []),
    ("ghibli_floating_sky_lantern.glb", 0.72,  650, 5800, 4, [], []),
    ("ghibli_volcanic_ember_cedar.glb", 0.70,  850, 5800, 4, [], []),
    ("ghibli_tidal_treasure_chest.glb", 0.72,  550, 5800, 4, [], []),
    ("ghibli_spirit_express_train.glb", 0.66, 1750, 5800, 5, [], []),
    ("starfall_meteor_core.glb",        0.68, 1050, 5800, 4, ["StarRing"], ["StarRing"]),
]


def sample_image_avg_rgb(img):
    if img is None:
        return None
    try:
        w, h = img.size[0], img.size[1]
        if w <= 0 or h <= 0:
            return None
        px = img.pixels[:]
        step = max(1, (w * h) // 256)
        sr, sg, sb, cnt = 0.0, 0.0, 0.0, 0
        for i in range(0, w * h, step):
            base = i * 4
            sr += px[base]
            sg += px[base + 1]
            sb += px[base + 2]
            cnt += 1
        if cnt > 0:
            def s2l(c):
                return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            return (s2l(sr / cnt), s2l(sg / cnt), s2l(sb / cnt))
    except Exception:
        pass
    return None


def extract_mat_props(mat):
    col = (0.50, 0.46, 0.40)
    rough = 0.62
    metal = 0.05
    emis_col = (0.0, 0.0, 0.0)
    emis_str = 0.0
    if mat and mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bc = n.inputs["Base Color"]
                if not bc.is_linked:
                    col = tuple(bc.default_value[:3])
                else:
                    src = bc.links[0].from_node
                    if src.type == "TEX_IMAGE" and src.image is not None:
                        avg = sample_image_avg_rgb(src.image)
                        if avg is not None:
                            col = avg
                    else:
                        found_c = None
                        for inp in src.inputs:
                            if inp.type == "RGBA" and not inp.is_linked:
                                found_c = tuple(inp.default_value[:3])
                                break
                        if found_c is None:
                            for inp in src.inputs:
                                if inp.is_linked and inp.links[0].from_node.type == "TEX_IMAGE":
                                    found_c = sample_image_avg_rgb(inp.links[0].from_node.image)
                                    if found_c is not None:
                                        break
                        if found_c is not None:
                            col = found_c
                rough = float(n.inputs["Roughness"].default_value)
                metal = float(n.inputs["Metallic"].default_value)
                if "Emission Strength" in n.inputs:
                    emis_str = float(n.inputs["Emission Strength"].default_value)
                if "Emission Color" in n.inputs:
                    emis_col = tuple(n.inputs["Emission Color"].default_value[:3])
                break
    return col, rough, metal, emis_col, emis_str


def make_clean_pbr(name, col, rough, metal, emis_col, emis_str):
    r, g, b = col[0], col[1], col[2]
    if emis_str <= 0.01:
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if lum > 0.62:
            r, g, b = r * 0.80, g * 0.80, b * 0.80
        elif lum > 0.45:
            r, g, b = r * 0.90, g * 0.90, b * 0.90
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = max(0.06, min(0.94, rough))
    bsdf.inputs["Metallic"].default_value = max(0.0, min(0.92, metal))
    if emis_str > 0.01:
        bsdf.inputs["Emission Color"].default_value = (emis_col[0], emis_col[1], emis_col[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = min(emis_str, 2.8)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def rebuild_clean_materials(mesh_objs):
    clean_cache = {}
    for o in mesh_objs:
        me = o.data
        new_slots = []
        for m in me.materials:
            if m is None:
                mname = f"{o.name}_Fallback"
                if mname not in clean_cache:
                    clean_cache[mname] = make_clean_pbr(mname, (0.50, 0.46, 0.40), 0.72, 0.04, (0, 0, 0), 0.0)
                new_slots.append(clean_cache[mname])
            else:
                key = m.name
                if key not in clean_cache:
                    clean_cache[key] = make_clean_pbr(key + "_R127", *extract_mat_props(m))
                new_slots.append(clean_cache[key])
        poly_mats = [p.material_index for p in me.polygons]
        me.materials.clear()
        for nm in new_slots:
            me.materials.append(nm)
        for p, mi in zip(me.polygons, poly_mats):
            p.material_index = min(mi, len(me.materials) - 1)


def optimize_obj(obj, collapse_ratio, is_no_decimate):
    me = obj.data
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
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if (not is_no_decimate) and collapse_ratio < 0.95 and len(me.polygons) > 1600:
        dec = obj.modifiers.new(name="R127Decimate", type="DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.ratio = collapse_ratio
        dec.delimit = {"MATERIAL"}
        dec.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=dec.name)

    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    for f in bm2.faces:
        f.smooth = True
    bm2.normal_update()
    bm2.to_mesh(obj.data)
    bm2.free()

    es = obj.modifiers.new(name="R127EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(40.0)
    es.use_edge_sharp = False
    bpy.ops.object.modifier_apply(modifier=es.name)


def process_landmark(fn, collapse_ratio, min_v, max_v, min_s, req_names, no_dec_names):
    src_live = os.path.join(CUSTOM_DIR, fn)
    src_bak = os.path.join(BACKUP_DIR, fn)
    if not os.path.exists(src_bak):
        shutil.copy2(src_live, src_bak)

    orig_kb = os.path.getsize(src_bak) / 1024.0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src_bak)

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    orig_v = sum(len(o.data.vertices) for o in mesh_objs)
    orig_s = sum(len(o.data.materials) for o in mesh_objs)
    orig_imgs = len(bpy.data.images)
    orig_names = [o.name for o in mesh_objs]
    orig_locs = {o.name: tuple(o.location) for o in mesh_objs}

    rebuild_clean_materials(mesh_objs)
    for o in mesh_objs:
        optimize_obj(o, collapse_ratio, o.name in no_dec_names)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    for ch in req_names:
        assert ch in orig_names, f"Missing required child {ch} on {fn}!"
    for o in mesh_objs:
        assert max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name])) < 0.001
    assert new_v >= min_v, f"{fn} verts {new_v} fell below floor {min_v}!"
    assert new_v <= max_v, f"{fn} verts {new_v} exceeded ceiling {max_v}!"
    assert new_s >= min_s, f"{fn} surfs {new_s} fell below floor {min_s}!"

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
        f"[R127-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB (-{saved_pct:.1f}%) | "
        f"verts {orig_v} -> {new_v} (floor {min_v}) | surfs {orig_s} -> {new_s} (floor {min_s}) | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok, tnk, tov, tnv, ti = 0.0, 0.0, 0, 0, 0
    for fn, ratio, min_v, max_v, min_s, req_n, nd_n in LANDMARK_TARGETS:
        okb, nkb, ov, nv, oi = process_landmark(fn, ratio, min_v, max_v, min_s, req_n, nd_n)
        tok += okb; tnk += nkb; tov += ov; tnv += nv; ti += oi
    print(
        f"[R127-TOTAL] 10 Final Multi-Tex & Hero Transit World GLBs: {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB "
        f"(-{(tok-tnk)/1024.0:.2f}MB / -{(1.0-tnk/tok)*100.0:.1f}%) | "
        f"verts {tov:,} -> {tnv:,} (-{(1.0-tnv/tov)*100.0:.1f}%) | stripped {ti} embedded textures!"
    )


if __name__ == "__main__":
    main()
