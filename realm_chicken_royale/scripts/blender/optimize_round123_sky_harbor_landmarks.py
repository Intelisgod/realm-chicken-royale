"""
Round 123 (Phase 9 Sprint 1 — 10 Sky, Harbor, Windmill & Alpine Landmark GLBs!)
Strips 32 embedded procedural PNG textures & UV splits while preserving 100% of
animated child nodes and every legacy R98/R100/R102/R103/R105/R107 min_verts/min_surfs floor!

Optimizes in-place from untouched backups (%TEMP%/r123_orig_landmarks/):
  1. harbor_wooden_pier.glb             (287.3 KB, 5,153v, 6s, min_v>=1800, max_v<=8000, min_s>=5, 3 imgs)
  2. crystal_lighthouse_tower.glb       (273.4 KB, 4,058v, 9s, min_v>=1800, min_s>=7, child=LighthouseBeacon, 4 imgs)
  3. fantasy_stone_arch.glb             (272.6 KB, 3,344v, 6s, min_v>=1400, min_s>=6, 4 imgs)
  4. fantasy_windmill_tower.glb         (265.3 KB, 3,782v, 9s, min_v>=1150, min_s>=7, child=WindmillSails, 4 imgs)
  5. ghibli_laputa_guardian_shrine.glb  (251.9 KB, 3,984v, 5s, min_v>=1800, min_s>=4, 3 imgs)
  6. ghibli_laputa_floating_citadel.glb (249.4 KB, 5,794v, 7s, min_v>=1800, min_s>=6, child=LaputaLevitationCrystal, 2 imgs)
  7. arcane_waystone_portal.glb         (247.8 KB, 2,540v, 5s, min_v>=1200, min_s>=5, 3 imgs)
  8. ghibli_starlight_balloon.glb       (246.7 KB, 4,798v, 7s, min_v>=1000, min_s>=6, child=BalloonBurnerFlame, 2 imgs)
  9. ghibli_alpine_snow_chalet.glb      (236.5 KB, 3,078v, 8s, min_v>=500,  min_s>=5, 6 imgs)
 10. ghibli_royal_sky_airship.glb       (232.3 KB, 5,218v,10s, min_v>=1800, min_s>=6, children=AirshipPropellerL/R, 1 img)

Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round123_sky_harbor_landmarks.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r123_orig_landmarks")
os.makedirs(BACKUP_DIR, exist_ok=True)


# (filename, collapse_ratio, min_verts_floor, min_surfs_floor, anim_children)
LANDMARK_TARGETS = [
    ("harbor_wooden_pier.glb",             0.62, 2000, 5, []),
    ("crystal_lighthouse_tower.glb",       0.68, 2100, 7, ["LighthouseBeacon"]),
    ("fantasy_stone_arch.glb",             0.65, 1600, 6, []),
    ("fantasy_windmill_tower.glb",         0.68, 1500, 7, ["WindmillSails"]),
    ("ghibli_laputa_guardian_shrine.glb",  0.65, 2000, 4, []),
    ("ghibli_laputa_floating_citadel.glb", 0.58, 2200, 6, ["LaputaLevitationCrystal"]),
    ("arcane_waystone_portal.glb",         0.72, 1400, 5, []),
    ("ghibli_starlight_balloon.glb",       0.55, 1400, 6, ["BalloonBurnerFlame"]),
    ("ghibli_alpine_snow_chalet.glb",      0.72, 1200, 5, []),
    ("ghibli_royal_sky_airship.glb",       0.62, 2200, 6, ["AirshipPropellerL", "AirshipPropellerR"]),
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
        if "Snow" in name or "snow" in name:
            r, g, b = 0.64, 0.73, 0.85
        elif lum > 0.62:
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
                    clean_cache[key] = make_clean_pbr(key + "_R123", *extract_mat_props(m))
                new_slots.append(clean_cache[key])
        poly_mats = [p.material_index for p in me.polygons]
        me.materials.clear()
        for nm in new_slots:
            me.materials.append(nm)
        for p, mi in zip(me.polygons, poly_mats):
            p.material_index = min(mi, len(me.materials) - 1)


def optimize_obj(obj, collapse_ratio, is_anim_child):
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

    if (not is_anim_child) and collapse_ratio < 0.95 and len(me.polygons) > 1600:
        dec = obj.modifiers.new(name="R123Decimate", type="DECIMATE")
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

    es = obj.modifiers.new(name="R123EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(40.0)
    es.use_edge_sharp = False
    bpy.ops.object.modifier_apply(modifier=es.name)


def process_landmark(fn, collapse_ratio, min_v, min_s, anim_children):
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
        optimize_obj(o, collapse_ratio, o.name in anim_children)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    for ch in anim_children:
        assert ch in orig_names, f"Missing required child {ch} on {fn}!"
    for o in mesh_objs:
        assert max(abs(a - b) for a, b in zip(tuple(o.location), orig_locs[o.name])) < 0.001
    assert new_v >= min_v, f"{fn} verts {new_v} fell below floor {min_v}!"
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
        f"[R123-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB (-{saved_pct:.1f}%) | "
        f"verts {orig_v} -> {new_v} (floor {min_v}) | surfs {orig_s} -> {new_s} (floor {min_s}) | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok, tnk, tov, tnv, ti = 0.0, 0.0, 0, 0, 0
    for fn, ratio, min_v, min_s, anim_ch in LANDMARK_TARGETS:
        okb, nkb, ov, nv, oi = process_landmark(fn, ratio, min_v, min_s, anim_ch)
        tok += okb; tnk += nkb; tov += ov; tnv += nv; ti += oi
    print(
        f"[R123-TOTAL] 10 Sky/Harbor/Alpine Landmarks: {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB "
        f"(-{(tok-tnk)/1024.0:.2f}MB / -{(1.0-tnk/tok)*100.0:.1f}%) | "
        f"verts {tov:,} -> {tnv:,} (-{(1.0-tnv/tov)*100.0:.1f}%) | stripped {ti} embedded textures!"
    )


if __name__ == "__main__":
    main()
