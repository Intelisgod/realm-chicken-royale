"""R143 hair-kit migration pass (Blender 5.3, background).

Rewrites the hair of an already-exported hero GLB (outfit model) or standalone hairstyle GLB with the
shared hair kit (hair_flow_shell.py), WITHOUT re-running the huge per-round pack builders:

  * scalp / bangs / back-layer hair islands (everything hugging the skull) are removed and replaced by one
    seamless kit shell (big locks, or a sleek gathered back when the hair is tied up);
  * hair that leaves the head (ponytails, buns, twintails, drills) is kept with its skin weights;
  * stacked-bead braids ("popcorn") are replaced by woven three-strand braids along the same path;
  * accessories (ribbons, ties, gems, crowns...) are kept untouched.

Usage:
  blender -b --factory-startup --python r143_hair_kit_migrate.py -- --glb <in.glb> [--out <out.glb>]
          [--mode outfit|standalone] [--gender f|m] [--spec '<json>'] [--report] [--preview <png_prefix>]
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import hair_flow_shell as hfs  # noqa: E402

HEAD_BONE_Z = 1.125


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {"mode": "outfit", "gender": "f", "spec": "{}", "report": False, "out": None, "preview": None}
    i = 0
    while i < len(argv):
        k = argv[i]
        if k == "--report":
            a["report"] = True
            i += 1
            continue
        a[k.lstrip("-")] = argv[i + 1]
        i += 2
    a["spec"] = json.loads(a["spec"]) if isinstance(a["spec"], str) else a["spec"]
    return a


def is_hair_mat(m):
    if m is None:
        return False
    n = m.name.lower()
    if "hair" not in n:
        return False
    for bad in ("band", "acc", "ribbon", "tie", "clip", "pin", "bow", "gem", "gold", "orn"):
        if bad in n:
            return False
    return True


# ---------------------------------------------------------------------------
# geometry analysis
# ---------------------------------------------------------------------------
def islands(bm):
    """Face islands, treating coincident vertices (tube caps, UV seams) as connected."""
    parent = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    key_of = {}
    for v in bm.verts:
        k = (round(v.co.x * 2000), round(v.co.y * 2000), round(v.co.z * 2000))
        key_of[v.index] = ("k",) + k
    for f in bm.faces:
        fk = ("f", f.index)
        for v in f.verts:
            union(fk, key_of[v.index])
    groups = {}
    for f in bm.faces:
        groups.setdefault(find(("f", f.index)), []).append(f)
    return list(groups.values())


class Island:
    def __init__(self, faces, mw):
        self.faces = faces
        vs = {v for f in faces for v in f.verts}
        self.verts = vs
        self.pts = [mw @ v.co for v in vs]
        n = len(self.pts)
        self.c = sum(self.pts, Vector()) / n
        self.lo = Vector((min(p.x for p in self.pts), min(p.y for p in self.pts), min(p.z for p in self.pts)))
        self.hi = Vector((max(p.x for p in self.pts), max(p.y for p in self.pts), max(p.z for p in self.pts)))
        self.ext = self.hi - self.lo
        self.mats = {f.material_index for f in faces}


def env_inside(p, cz, k=1.28):
    rx, ry, rz = hfs.RX * k, (hfs.RY if p.y < 0 else hfs.RYB) * k, hfs.RZ * 1.38
    dx, dy = p.x / rx, p.y / ry
    if p.z >= cz:
        return dx * dx + dy * dy + ((p.z - cz) / rz) ** 2 <= 1.0
    return dx * dx + dy * dy <= 1.0 and p.z >= cz - 0.42


def classify(isl, cz):
    e = sorted(isl.ext)
    if e[2] < 0.10 and e[0] > 0.45 * e[2] and len(isl.verts) < 400:
        return "bead"
    # buns / topknots: compact roundish blobs sitting on top or on the upper sides of the head
    if 0.09 < e[2] < 0.27 and e[0] > 0.6 * e[2] and isl.c.z > cz + 0.06 and len(isl.verts) > 150:
        return "attach"
    frac = sum(1 for p in isl.pts if env_inside(p, cz)) / len(isl.pts)
    return "scalp" if frac >= 0.85 else "attach"


def chain_beads(beads):
    """Order bead centroids into chains (nearest-neighbour walks)."""
    pts = [b.c.copy() for b in beads]
    used = [False] * len(pts)
    chains = []
    while not all(used):
        # start at the highest unused bead
        i0 = max((i for i in range(len(pts)) if not used[i]), key=lambda i: pts[i].z)
        chain = [i0]
        used[i0] = True
        while True:
            last = pts[chain[-1]]
            best, bd = None, max(0.11, 1.4 * max(beads[chain[-1]].ext))
            for j in range(len(pts)):
                if not used[j]:
                    d = (pts[j] - last).length
                    if d < bd:
                        best, bd = j, d
            if best is None:
                break
            chain.append(best)
            used[best] = True
        chains.append([beads[i] for i in chain])
    # merge paired beads (side-by-side pairs at the same level) into one path point
    out = []
    for ch in chains:
        if len(ch) < 3:
            continue
        pts_c = []
        for b in ch:
            if pts_c and (b.c - pts_c[-1][0]).length < 0.045:
                p, n = pts_c[-1]
                pts_c[-1] = ((p * n + b.c) / (n + 1), n + 1)
            else:
                pts_c.append((b.c.copy(), 1))
        widths = [max(b.ext) for b in ch]
        out.append(([p for p, _ in pts_c], sum(widths) / len(widths)))
    return out


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    a = _args()
    glb = a["glb"]
    spec = a["spec"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    scene = bpy.context.scene
    arms = [o for o in scene.objects if o.type == "ARMATURE"]
    for arm in arms:
        arm.data.pose_position = "REST"
    bpy.context.view_layer.update()

    if a["mode"] == "standalone":
        head_z = 1.330 - HEAD_BONE_Z
        hair_objs = [o for o in scene.objects if o.type == "MESH"]
    else:
        head_z = 1.330
        heads = [o for o in scene.objects if o.type == "MESH" and "head" in o.name.lower() and "gear" not in o.name.lower()]
        if heads:
            h = max(heads, key=lambda o: len(o.data.vertices))
            zs = [(h.matrix_world @ v.co).z for v in h.data.vertices]
            head_z = (min(zs) + max(zs)) * 0.5
        hair_objs = [o for o in scene.objects if o.type == "MESH" and (o.name.startswith("HeroHair") or o.name.startswith("HeroBraids"))]
    head_z += float(spec.get("head_dz", 0.0))
    cz = head_z + 0.025

    report = {"glb": os.path.basename(glb), "head_z": round(head_z, 4), "objs": {}}
    plan = []  # (obj, bm, islands_by_class)
    all_scalp, all_attach, all_beads = [], [], []
    hair_mat = None
    band_mat = None
    for ob in hair_objs:
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bm.verts.index_update()
        bm.faces.index_update()
        isls = [Island(c, ob.matrix_world) for c in islands(bm)]
        cls = {"scalp": [], "attach": [], "bead": [], "acc": []}
        for isl in isls:
            mats = [me.materials[i] if i < len(me.materials) else None for i in isl.mats]
            if all(is_hair_mat(m) for m in mats):
                if hair_mat is None:
                    hair_mat = mats[0]
                kind = classify(isl, cz)
                if kind == "scalp" and ob.name.startswith("HeroBraids"):
                    kind = "attach"
                if kind == "bead" and spec.get("beads") == "keep":
                    kind = "attach"
                if kind == "attach" and spec.get("attach_as_braid") and ob.name.startswith("HeroBraids"):
                    kind = "bead"
                cls[kind].append(isl)
                if spec.get("debug"):
                    print("ISL", ob.name, kind, [round(x, 3) for x in isl.c], [round(x, 3) for x in isl.ext], len(isl.verts))
            else:
                cls["acc"].append(isl)
                if spec.get("debug"):
                    print("ACC", ob.name, [m.name if m else None for m in mats], [round(x, 3) for x in isl.c], [round(x, 3) for x in isl.ext], len(isl.verts))
                for m in mats:
                    if m is not None and band_mat is None and any(k in m.name.lower() for k in ("band", "ribbon")):
                        band_mat = m
        plan.append((ob, bm, cls))
        all_scalp += cls["scalp"]
        all_attach += cls["attach"]
        all_beads += cls["bead"]
        report["objs"][ob.name] = {k: len(v) for k, v in cls.items()}
        report["objs"][ob.name]["mats"] = [m.name if m else None for m in me.materials]

    # measured lengths (metres below the shell equator) of the old scalp hair
    def drop_at(pred):
        zs = [p.z for isl in all_scalp for p in isl.pts if pred(p)]
        return round(cz - min(zs), 3) if zs else None
    back_len = drop_at(lambda p: p.y > 0.12 and abs(p.x) < 0.12)
    side_len = drop_at(lambda p: abs(p.x) > 0.18 and -0.05 < p.y < 0.10)
    report.update({"back_len": back_len, "side_len": side_len,
                   "attach": [{"c": [round(x, 3) for x in i.c], "ext": [round(x, 3) for x in i.ext], "nv": len(i.verts)} for i in all_attach],
                   "bead_chains": len(chain_beads(all_beads)) if all_beads else 0,
                   "band_mat": band_mat.name if band_mat else None})
    print("R143_REPORT " + json.dumps(report))
    if a["report"] or hair_mat is None:
        return

    # ---------------- build replacement ----------------
    beads = chain_beads(all_beads) if all_beads else []
    style = spec.get("style") or auto_style(a["gender"], back_len, side_len, all_attach, beads, cz)
    report["style"] = style
    gathers = [root_of(i, cz) for i in all_attach] if spec.get("gather", True) else []
    new_objs = []
    shell = build_shell(style, hair_mat, cz, head_z, back_len, side_len, gathers, beads, spec)
    if shell is not None:
        new_objs.append(("hair", shell))
    for k, (path, w) in enumerate(beads):
        if len(path) < 3:
            continue
        if (path[0].z - path[-1].z) > 0.08:
            # hanging braid: make sure it grows out of the hair (old scalp lock that fed it is gone)
            p0 = path[0]
            hd = Vector((p0.x, p0.y, 0.0))
            if hd.length > 1e-3:
                hd.normalize()
                ry = hfs.RY if hd.y < 0 else hfs.RYB
                root = Vector((hd.x * hfs.RX * 1.02, hd.y * ry * 1.02, cz - 0.07))
                if (root - p0).length > 0.045:
                    path = [root, root.lerp(p0, 0.5)] + list(path)
        b = hfs.build_braid_along("KitBraid_%d" % k, hair_mat, band_mat or hair_mat, path, width=w * 1.25, head_c=Vector((0, 0, cz)))
        new_objs.append(("braid", b))

    # remove replaced islands, then merge new geometry into the right hair object
    target = next((o for o, _, _ in plan if o.name.startswith("HeroHair")), plan[0][0])
    braid_target = next((o for o, _, _ in plan if o.name.startswith("HeroBraids")), target)
    for ob, bm, cls in plan:
        kill = cls["scalp"] + cls["bead"]
        if spec.get("drop_attach"):
            kill += cls["attach"]
            # ornaments that hung on the dropped long locks (end rings, flowers) would float: drop them too
            dropped_pts = [q for isl in cls["attach"] for q in isl.pts]
            for acc in ([] if spec.get("keep_acc") else cls["acc"]):
                if max(acc.ext) < 0.45 and dropped_pts and acc.c.z < cz - 0.05:
                    near = min((q - acc.c).length for q in dropped_pts) < max(acc.ext) * 0.5 + 0.06
                    below_hem = spec.get("drop_below_hem") and acc.c.z < cz - float(spec.get("back_len", 0.40)) - 0.01
                    c = acc.c
                    ryy = hfs.RY if c.y < 0 else hfs.RYB
                    radial = math.hypot(c.x / (hfs.RX * 1.10 + 0.02), c.y / (ryy * 1.10 + 0.02))
                    floating = max(acc.ext) < 0.05 and radial > 1.12
                    if near or below_hem or floating:
                        kill.append(acc)
        # small ornaments (bows, clips, gems) that the new shell swallowed: slide them back onto the surface
        killed = set(id(i) for i in kill)
        for acc in cls["acc"]:
            if id(acc) in killed or max(acc.ext) > 0.14 or acc.c.z < cz - 0.06:
                continue
            push = surface_push(acc.c, cz, min(acc.ext))
            if push is not None:
                inv = ob.matrix_world.inverted().to_3x3()
                d_local = inv @ push
                for v in acc.verts:
                    v.co += d_local
        dead = {f for isl in kill for f in isl.faces}
        bmesh.ops.delete(bm, geom=list(dead), context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    for kind, nob in new_objs:
        tgt = braid_target if kind == "braid" else target
        merge_into(nob, tgt, arms)

    strip_occlusion(hair_mat)
    if band_mat is not None:
        strip_occlusion(band_mat)
    for arm in arms:
        arm.data.pose_position = "POSE"

    if a.get("preview"):
        render_preview(a["preview"], cz)
    out = a["out"] or glb
    export(out, a["mode"])
    print("R143_DONE " + json.dumps({"out": out, "style": style}))


def surface_push(c, cz, thin):
    """If point c lies inside the new hair shell, return the offset that puts it just on the outer surface."""
    k = 1.035
    rx, rz = hfs.RX * k + hfs.THICKNESS, hfs.RZ * k + hfs.THICKNESS
    ry = (hfs.RY if c.y < 0 else hfs.RYB) * k + hfs.THICKNESS
    q = Vector((c.x / rx, c.y / ry, max(0.0, c.z - cz) / rz))
    s = q.length
    if s >= 1.0 or s < 0.35:
        return None
    target = 1.0 + 0.4 * thin / rx
    rel = Vector((c.x, c.y, max(0.0, c.z - cz)))
    return rel * (target / s - 1.0)


def root_of(isl, cz):
    c = Vector((0, 0, cz))
    p = min(isl.pts, key=lambda q: (Vector((q.x / hfs.RX, q.y / (hfs.RY if q.y < 0 else hfs.RYB), (q.z - cz) / hfs.RZ))).length)
    return (p - c).normalized()


def auto_style(gender, back_len, side_len, attach, beads, cz):
    tied = bool(attach) or any((p[0].z - p[-1].z) > 0.08 for p, _w in beads)
    bl = back_len or 0.15
    if gender == "m":
        if bl > 0.30:
            return "m_long"
        if bl > 0.245:
            return "m_bob"
        return "m_short"
    if tied:
        return "f_gathered"
    return "f_locks"


def build_shell(style, mat, cz, head_z, back_len, side_len, gathers, beads, spec):
    bl = max(0.08, min(0.42, float(spec.get("back_len", back_len or 0.18))))
    sl = max(0.06, min(0.40, float(spec.get("side_len", side_len or bl * 0.8))))
    if style == "f_gathered":
        g = list(gathers)
        for path, _w in beads:
            if (path[0].z - path[-1].z) > 0.08:
                g.append((path[0] - Vector((0, 0, cz))).normalized())
        return hfs.build_gathered_hair("KitShell", mat, cz, head_z, g, front=spec.get("front", "f"), part=spec.get("part"))
    if style == "f_braided":
        return hfs.build_braided_sleek_hair("KitShell", mat, cz, head_z)
    if style.startswith("m_"):
        return hfs.build_lock_hair("KitShell", mat, cz, hfs.male_locks(style, bl, sl, spec.get("front", "swept")), nape_tuck=0.07 if style == "m_short" else 0.04)
    return hfs.build_lock_hair("KitShell", mat, cz, hfs.female_locks(bl, sl, spec.get("front", "f")), nape_tuck=0.05)


def merge_into(nob, target, arms):
    """Join nob into target, rigid-weighting the new verts to the head bone (target keeps its weights)."""
    if target.vertex_groups:
        vg = nob.vertex_groups.new(name="head")
        vg.add(list(range(len(nob.data.vertices))), 1.0, "REPLACE")
    # bring into target's local space
    mats_t = [m for m in target.data.materials]
    for m in nob.data.materials:
        if m not in mats_t:
            target.data.materials.append(m)
    bpy.ops.object.select_all(action="DESELECT")
    nob.select_set(True)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.join()
    for p in target.data.polygons:
        p.use_smooth = True


def strip_occlusion(mat):
    """New faces have no baked AO UVs: drop the occlusion map from the hair material (avoids dark stains)."""
    if mat is None or not mat.use_nodes:
        return
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type == "GROUP" and n.node_tree and "gltf" in n.node_tree.name.lower():
            for inp in n.inputs:
                if "occlusion" in inp.name.lower():
                    for l in list(inp.links):
                        nt.links.remove(l)


def render_preview(prefix, cz):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = scene.render.resolution_y = 360
    w = bpy.data.worlds.new("W")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.85, 0.9, 0.88, 1)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-30))
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 85
    scene.collection.objects.link(cam)
    scene.camera = cam
    tgt = Vector((0, 0, cz - 0.02))
    for vn, d in {"q34": Vector((0.7, -0.75, 0.25)), "back": Vector((-0.4, 1.0, 0.25))}.items():
        cam.location = tgt + d.normalized() * 2.2
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{prefix}_{vn}.png"
        bpy.ops.render.render(write_still=True)
    for o in [sun, cam]:
        bpy.data.objects.remove(o)


def restore_material_names(path):
    """Blender renames same-named glTF materials to X.001; the game matches names exactly (hero_trim_bronze...).
    Keep the materials distinct (they may differ in colour) and only strip the suffix in the exported JSON."""
    import re
    import struct
    with open(path, "rb") as f:
        data = bytearray(f.read())
    jlen = struct.unpack_from("<I", data, 12)[0]
    j = json.loads(bytes(data[20:20 + jlen]))
    changed = False
    for m in j.get("materials", []):
        nm = m.get("name", "")
        mm = re.match(r"^(.*)\.\d{3}$", nm)
        if mm:
            m["name"] = mm.group(1)
            changed = True
    if not changed:
        return
    js = json.dumps(j, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    rest = bytes(data[20 + jlen:])
    total = 12 + 8 + len(js) + len(rest)
    out = bytearray(data[:8]) + struct.pack("<I", total) + struct.pack("<I", len(js)) + b"JSON" + js + rest
    with open(path, "wb") as f:
        f.write(out)


def export(out, mode):
    kw = dict(filepath=out, export_format="GLB", export_yup=True, export_materials="EXPORT")
    if mode == "outfit":
        kw.update(export_animations=True, export_skins=True, export_animation_mode="ACTIONS", export_nla_strips=True)
    bpy.ops.export_scene.gltf(**kw)
    restore_material_names(out)
    print(f"[R143] exported {out} ({os.path.getsize(out):,} bytes)")


if __name__ == "__main__":
    main()
