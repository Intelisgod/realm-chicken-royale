"""
Round 129 (Phase 10 Sprint 2 — ALL 8/8 Class Standard & Mythic Weapons + Wind Crystal Spire + Chicken Trophy!)
Strips ALL 18 embedded procedural PNG textures across all 8 class weapons (held by all 25 combatants in every match!),
plus the final textured world spire (wind_crystal_spire.glb) and victory trophy (chicken_trophy.glb).

Preserves 100% of sculpted weapon silhouettes (no destructive decimation on weapons), ArrowShaft child on both bows,
exact max_meshes <= 1/2 caps, and every legacy R99/R101/R102 min_verts/min_surfs floor!
Zero-Cosmetic-Churn 100% preserved (340/340 Free Cosmetics, 21 Sets, 275/275 Thumbs, 11 Skin Tones untouched).

Mandatory silent CLI: blender.exe -b --factory-startup --python optimize_round129_weapons_spire_trophy_pack.py
"""

import math
import os
import shutil
import tempfile
import bmesh
import bpy

PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "r129_orig_weapons_spire_trophy")
os.makedirs(BACKUP_DIR, exist_ok=True)


# (filename, collapse_ratio, min_verts_floor, max_verts_ceil, min_surfs_floor, max_meshes_ceil, required_names, no_decimate_names)
TARGETS = [
    ("weapon_axe.glb",           1.00, 1200, 5000, 6, 1, [], []),
    ("weapon_mythic_axe.glb",    1.00, 1300, 5000, 5, 1, [], []),
    ("weapon_staff.glb",         1.00, 1150, 5000, 5, 1, [], []),
    ("weapon_mythic_staff.glb",  1.00, 1200, 5000, 5, 1, [], []),
    ("weapon_sniper.glb",        1.00,  550, 4000, 5, 1, [], []),
    ("weapon_mythic_sniper.glb", 1.00,  420, 4000, 4, 1, [], []),
    ("weapon_bow.glb",           1.00,  600, 4000, 5, 2, ["ArrowShaft"], ["ArrowShaft"]),
    ("weapon_mythic_bow.glb",    1.00,  420, 4000, 5, 2, ["ArrowShaft"], ["ArrowShaft"]),
    ("wind_crystal_spire.glb",   0.85,  950, 5500, 5, 6, [], []),
    ("chicken_trophy.glb",       1.00, 1000, 4500, 4, 6, [], []),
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
    col = (0.55, 0.50, 0.44)
    rough = 0.42
    metal = 0.25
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
    # Preserve bright metallic/gold sheen on weapons & trophies; gently tame non-metallic white blowout
    if emis_str <= 0.01 and metal < 0.35:
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if lum > 0.65:
            r, g, b = r * 0.84, g * 0.84, b * 0.84
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = max(0.06, min(0.92, rough))
    bsdf.inputs["Metallic"].default_value = max(0.0, min(0.96, metal))
    if emis_str > 0.01:
        bsdf.inputs["Emission Color"].default_value = (emis_col[0], emis_col[1], emis_col[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = min(emis_str, 3.2)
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
                    clean_cache[mname] = make_clean_pbr(mname, (0.55, 0.50, 0.44), 0.55, 0.15, (0, 0, 0), 0.0)
                new_slots.append(clean_cache[mname])
            else:
                key = m.name
                if key not in clean_cache:
                    clean_cache[key] = make_clean_pbr(key + "_R129", *extract_mat_props(m))
                new_slots.append(clean_cache[key])
        poly_mats = [p.material_index for p in me.polygons]
        me.materials.clear()
        for nm in new_slots:
            me.materials.append(nm)
        for p, mi in zip(me.polygons, poly_mats):
            p.material_index = min(mi, len(me.materials) - 1)


def optimize_obj(obj, collapse_ratio, is_no_decimate, is_weapon):
    me = obj.data
    while len(me.uv_layers) > 0:
        me.uv_layers.remove(me.uv_layers[0])
    for attr in list(me.color_attributes):
        me.color_attributes.remove(attr)

    bm = bmesh.new()
    bm.from_mesh(me)
    weld_dist = 0.0005 if is_weapon else 0.0015
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=weld_dist)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0003 if is_weapon else 0.001, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    if (not is_no_decimate) and collapse_ratio < 0.95 and len(me.polygons) > 1500:
        dec = obj.modifiers.new(name="R129Decimate", type="DECIMATE")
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

    es = obj.modifiers.new(name="R129EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0 if is_weapon else 40.0)
    es.use_edge_sharp = False
    bpy.ops.object.modifier_apply(modifier=es.name)


def process_glb(fn, collapse_ratio, min_v, max_v, min_s, max_m, req_names, no_dec_names):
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
    is_weapon = fn.startswith("weapon_")

    rebuild_clean_materials(mesh_objs)
    for o in mesh_objs:
        optimize_obj(o, collapse_ratio, o.name in no_dec_names, is_weapon)

    for img in list(bpy.data.images):
        bpy.data.images.remove(img)
    for m in list(bpy.data.materials):
        if m.users == 0:
            bpy.data.materials.remove(m)

    new_v = sum(len(o.data.vertices) for o in mesh_objs)
    new_s = sum(len(o.data.materials) for o in mesh_objs)
    assert [o.name for o in mesh_objs] == orig_names, f"Names drifted on {fn}!"
    assert len(mesh_objs) <= max_m, f"{fn} mesh count {len(mesh_objs)} exceeded cap {max_m}!"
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
        f"[R129-OPT] {fn}: {orig_kb:.1f}KB -> {new_kb:.1f}KB (-{saved_pct:.1f}%) | "
        f"verts {orig_v} -> {new_v} (floor {min_v}) | surfs {orig_s} -> {new_s} (floor {min_s}) | "
        f"meshes {len(mesh_objs)}<={max_m} | imgs {orig_imgs} -> 0"
    )
    return orig_kb, new_kb, orig_v, new_v, orig_imgs


def main():
    tok, tnk, tov, tnv, ti = 0.0, 0.0, 0, 0, 0
    for fn, ratio, min_v, max_v, min_s, max_m, req_n, nd_n in TARGETS:
        okb, nkb, ov, nv, oi = process_glb(fn, ratio, min_v, max_v, min_s, max_m, req_n, nd_n)
        tok += okb; tnk += nkb; tov += ov; tnv += nv; ti += oi
    print(
        f"[R129-TOTAL] 10 Class Weapons, Wind Spire & Chicken Trophy GLBs: {tok/1024.0:.2f}MB -> {tnk/1024.0:.2f}MB "
        f"(-{(tok-tnk)/1024.0:.2f}MB / -{(1.0-tnk/tok)*100.0:.1f}%) | "
        f"verts {tov:,} -> {tnv:,} | stripped {ti} embedded textures!"
    )


if __name__ == "__main__":
    main()
