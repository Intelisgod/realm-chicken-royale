"""R143b: remove the cape's baked shadow from hero bodies.

The hero AO atlases were baked with HeroCape/CapeBorder in place. When a back accessory is equipped the game hides
the cape (skin_applier._attach_back_accessory), which leaves a dark cape-shaped stain on the back. This lifts the AO
of every body triangle that faces the cape and lies under it up to the body's own typical (front-facing) AO level.
While the cape is shown those texels are covered by it, so nothing changes in that case.

usage: python r143_cape_ao_unbake.py <glb> [<glb> ...]   (edits in place; prints a line per file)
       python r143_cape_ao_unbake.py --check <glb> ...    (report only)
Run again after rebuilding a hero GLB (it is idempotent: lifted texels are already at the target level).
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CAPE_KEYS = ("HeroCape", "CapeBorder")
COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_glb(path):
    d = open(path, "rb").read()
    jlen = struct.unpack_from("<I", d, 12)[0]
    j = json.loads(d[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack_from("<I", d, off)[0]
    return j, bytearray(d[off + 8:off + 8 + blen])


def save_glb(path, j, bin_):
    js = json.dumps(j, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    bin_ = bytes(bin_) + b"\0" * ((4 - len(bin_) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(bin_)
    out = b"glTF" + struct.pack("<II", 2, total) + struct.pack("<I", len(js)) + b"JSON" + js
    out += struct.pack("<I", len(bin_)) + b"BIN\0" + bin_
    open(path, "wb").write(out)


def accessor(j, bin_, idx):
    a = j["accessors"][idx]
    bv = j["bufferViews"][a["bufferView"]]
    dt = np.dtype(COMP[a["componentType"]])
    nc = NCOMP[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or dt.itemsize * nc
    raw = np.frombuffer(bytes(bin_[start:start + stride * a["count"]]), dtype=np.uint8).reshape(a["count"], stride)
    arr = raw[:, :dt.itemsize * nc].copy().view(dt).reshape(a["count"], nc).astype(np.float64)
    if a.get("normalized"):
        arr /= float(np.iinfo(dt).max)
    return arr


def node_mats(j):
    mats = {}

    def local(n):
        if "matrix" in n:
            return np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T
        t = np.array(n.get("translation", [0, 0, 0]), dtype=np.float64)
        x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        s = np.array(n.get("scale", [1, 1, 1]), dtype=np.float64)
        m = np.eye(4)
        m[:3, :3] = r * s
        m[:3, 3] = t
        return m

    def walk(i, parent):
        m = parent @ local(j["nodes"][i])
        mats[i] = m
        for c in j["nodes"][i].get("children", []):
            walk(c, m)

    roots = set(range(len(j["nodes"])))
    for n in j["nodes"]:
        roots -= set(n.get("children", []))
    for r in roots:
        walk(r, np.eye(4))
    return mats


def prims(j, bin_, mats):
    """yield (node_name, prim, world positions, world normals, indices)"""
    for ni, n in enumerate(j["nodes"]):
        if "mesh" not in n:
            continue
        m = mats[ni]
        for p in j["meshes"][n["mesh"]]["primitives"]:
            at = p["attributes"]
            if "POSITION" not in at:
                continue
            pos = accessor(j, bin_, at["POSITION"])
            pos = (np.c_[pos, np.ones(len(pos))] @ m.T)[:, :3]
            nrm = None
            if "NORMAL" in at:
                nrm = accessor(j, bin_, at["NORMAL"]) @ m[:3, :3].T
                nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            idx = accessor(j, bin_, p["indices"]).astype(np.int64).ravel() if "indices" in p else np.arange(len(pos))
            yield n.get("name", ""), p, pos, nrm, idx.reshape(-1, 3)


def process(path, check=False):
    j, bin_ = load_glb(path)
    mats = node_mats(j)
    all_prims = list(prims(j, bin_, mats))
    cape = [pp for pp in all_prims if any(k in pp[0] for k in CAPE_KEYS)]
    if not cape:
        return "no cape"
    cpos = np.vstack([pp[2] for pp in cape])
    body = [pp for pp in all_prims if not any(k in pp[0] for k in CAPE_KEYS)]
    bpos = np.vstack([pp[2] for pp in body])
    bc = bpos.mean(axis=0)
    cc = cpos.mean(axis=0)
    back = cc - bc
    back[1] = 0.0
    if np.linalg.norm(back) < 1e-4:
        return "cape centred on body?"
    back /= np.linalg.norm(back)
    side = np.cross([0.0, 1.0, 0.0], back)
    cs = (cpos - bc) @ side
    s_lo, s_hi = cs.min() - 0.02, cs.max() + 0.02
    y_lo, y_hi = cpos[:, 1].min() - 0.02, cpos[:, 1].max() + 0.04

    # group triangles per AO image + texcoord set
    jobs = {}   # image index -> list of (uv tris, is_under_cape bool array, front bool array)
    for name, p, pos, nrm, tri in body:
        mi = p.get("material")
        if mi is None or nrm is None:
            continue
        occ = j["materials"][mi].get("occlusionTexture")
        if occ is None:
            continue
        img_i = j["textures"][occ["index"]]["source"]
        uv_key = "TEXCOORD_%d" % occ.get("texCoord", 0)
        if uv_key not in p["attributes"]:
            continue
        uv = accessor(j, bin_, p["attributes"][uv_key])
        fn = nrm[tri].mean(axis=1)
        fc = pos[tri].mean(axis=1)
        facing = fn @ back
        fs = (fc - bc) @ side
        under = (facing > 0.25) & (fs > s_lo) & (fs < s_hi) & (fc[:, 1] > y_lo) & (fc[:, 1] < y_hi) & ((fc - bc) @ back > -0.02)
        front = facing < -0.5
        jobs.setdefault(img_i, []).append((uv[tri], under, front))

    report = []
    changed = False
    for img_i, items in jobs.items():
        img = j["images"][img_i]
        bv = j["bufferViews"][img["bufferView"]]
        s0 = bv.get("byteOffset", 0)
        im = Image.open(io.BytesIO(bytes(bin_[s0:s0 + bv["byteLength"]])))
        mode = im.mode
        arr = np.asarray(im.convert("RGB")).astype(np.float32)
        W, H = im.size
        under_mask = Image.new("L", (W, H), 0)
        front_mask = Image.new("L", (W, H), 0)
        du, dfm = ImageDraw.Draw(under_mask), ImageDraw.Draw(front_mask)
        n_under = 0
        for uvt, under, front in items:
            for t, u, f in zip(uvt, under, front):
                poly = [(float(x * W), float(y * H)) for x, y in t]
                if u:
                    du.polygon(poly, fill=255)
                    n_under += 1
                elif f:
                    dfm.polygon(poly, fill=255)
        um = np.asarray(under_mask.filter(ImageFilter.MaxFilter(5))) > 0
        fm = np.asarray(front_mask) > 0
        if n_under == 0 or fm.sum() < 50:
            report.append("img%d: nothing under cape" % img_i)
            continue
        target = float(np.percentile(arr[..., 0][fm], 75))
        before = float(arr[..., 0][um].mean())
        lift = um & (arr[..., 0] < target)
        arr[lift] = target
        after = float(arr[..., 0][um].mean())
        report.append("img%d: %d tris, mean AO under cape %.0f -> %.0f (target %.0f)" % (img_i, n_under, before, after, target))
        if lift.sum() and not check:
            buf = io.BytesIO()
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
            if mode == "L":
                out = out.convert("L")
            out.save(buf, format="PNG", optimize=True)
            new = buf.getvalue()
            # append the new image and point its bufferView at it; then compact the buffer
            pad = (4 - len(bin_) % 4) % 4
            bin_ += b"\0" * pad
            bv["byteOffset"] = len(bin_)
            bv["byteLength"] = len(new)
            bin_ += new
            changed = True
    if changed:
        bin_ = compact(j, bin_)
        save_glb(path, j, bin_)
    return "; ".join(report) + ("" if changed or check else " (unchanged)")


def compact(j, bin_):
    out = bytearray()
    for bv in j["bufferViews"]:
        s = bv.get("byteOffset", 0)
        data = bin_[s:s + bv["byteLength"]]
        out += b"\0" * ((4 - len(out) % 4) % 4)
        bv["byteOffset"] = len(out)
        out += data
    j["buffers"][0]["byteLength"] = len(out)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    check = False
    if args and args[0] == "--check":
        check = True
        args = args[1:]
    for a in args:
        try:
            print("%-60s %s" % (a, process(a, check)))
        except Exception as e:  # keep going over the batch
            print("%-60s FAIL %r" % (a, e))
