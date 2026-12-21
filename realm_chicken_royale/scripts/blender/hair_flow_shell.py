"""Continuous 'flowing locks' chibi hair shell (R142).

One seamless shell over the whole skull: the locks stay merged at the root and only separate
toward the tips (V-notches + grooves that deepen with length), so no strand ever looks like a
separate tube stuck into the scalp.

All coordinates are Blender Z-up, face toward -Y. `cz` is the shell's equator height.
"""
import math

import bpy
import bmesh
from mathutils import Vector

RX, RY, RYB, RZ = 0.262, 0.240, 0.268, 0.232
THICKNESS = 0.020


def _smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _hem_drop(theta, lengths):
    """Metres below the equator where the hem sits (negative = above). theta 0 = front."""
    a = abs(math.atan2(math.sin(theta), math.cos(theta)))
    front, temple, side, back = lengths
    if a < math.radians(42):
        return front
    if a < math.radians(70):
        return front + (temple - front) * _smoothstep(math.radians(42), math.radians(70), a)
    if a < math.radians(110):
        return temple + (side - temple) * _smoothstep(math.radians(70), math.radians(110), a)
    return side + (back - side) * _smoothstep(math.radians(110), math.radians(180), a)


def _lock(theta, n_locks):
    """0 = centre of a lock (its tip), 1 = V-notch between two locks; irregular widths."""
    ph = theta * n_locks / 2.0 + 0.35 * math.sin(theta * 3.0 + 0.7)
    return 1.0 - abs(math.sin(ph))


def _point(theta, t, cz, lengths, n_locks):
    lp = _lock(theta, n_locks)
    drop = _hem_drop(theta, lengths)
    total = drop - (0.030 if drop < 0.0 else 0.050) * lp
    arc = math.pi / 2.0 * RZ
    s = t * (arc + total)
    sx, sy = math.sin(theta), -math.cos(theta)
    ry = RY if sy < 0 else RYB
    if s <= arc:
        phi = s / RZ
        h = math.sin(phi)
        p = Vector((sx * RX * h, sy * ry * h, cz + RZ * math.cos(phi)))
        n = Vector((p.x, p.y, p.z - cz)).normalized()
    else:
        d = s - arc
        flare = 1.0 + 0.10 * (d / 0.15) ** 1.4
        nape = _smoothstep(0.10, 0.30, d) * max(0.0, sy) * 0.05
        p = Vector((sx * RX * flare, sy * (ry * flare - nape), cz - d))
        n = Vector((sx, sy, 0.0)).normalized()
    groove = (t ** 1.8) * lp * 0.020
    tip_in = _smoothstep(0.80, 1.0, t) * 0.020
    return p - n * (groove + tip_in)


def build_flowing_hair_shell(name, mat, cz, lengths=(-0.025, 0.075, 0.215, 0.300), n_locks=22, n_theta=120, n_rows=18):
    """Build and return a finished (modifiers applied) mesh object."""
    bm = bmesh.new()
    rows = []
    for j in range(n_rows + 1):
        t = j / n_rows
        if j == 0:
            rows.append([bm.verts.new(Vector((0.0, 0.0, cz + RZ)))] * n_theta)
            continue
        rows.append([bm.verts.new(_point(math.tau * i / n_theta, t, cz, lengths, n_locks)) for i in range(n_theta)])
    for i in range(n_theta):
        bm.faces.new((rows[0][0], rows[1][(i + 1) % n_theta], rows[1][i]))
    for j in range(1, n_rows):
        for i in range(n_theta):
            ni = (i + 1) % n_theta
            bm.faces.new((rows[j][i], rows[j][ni], rows[j + 1][ni], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sol = ob.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = THICKNESS
    sol.offset = 1.0
    sol.use_even_offset = True
    sol.use_rim = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return ob


# ---------------------------------------------------------------------------
# v3 "chunky magical-girl locks": a few BIG leaf/comma-shaped locks (5 bangs, long pointed
# cheek locks, 5 back locks) growing seamlessly out of a smooth, groove-free skull mass.
# Separation happens only at the outline (deep V notches near the hem), never at the root.
# Each lock: (centre_deg, half_width_deg, hem_drop_m, notch_frac, sweep_m)
#   centre 0 = front (-Y), +deg toward +X. hem_drop < 0 means the hem sits above the equator.
#   notch_frac: how far (fraction of the hanging/arc length) the V-notch climbs between locks.
#   sweep_m: sideways comma curl of the tip (+ toward +X).
# ---------------------------------------------------------------------------
CHUNKY_LOCKS = [
    (0.0, 13.0, -0.012, 0.16, 0.000),     # big centre bang
    (-23.0, 10.0, -0.030, 0.16, 0.012),   # inner bangs curl toward the centre
    (23.0, 10.0, -0.026, 0.16, -0.012),
    (-44.0, 11.0, -0.008, 0.18, 0.014),   # outer bangs
    (44.0, 11.0, -0.012, 0.18, -0.014),
    (-68.0, 13.0, 0.135, 0.24, 0.018),    # long pointed cheek locks (frame the face, curl forward)
    (68.0, 13.0, 0.135, 0.24, -0.018),
    (-99.0, 18.0, 0.170, 0.20, 0.000),
    (99.0, 18.0, 0.170, 0.20, 0.000),
    (-137.0, 20.0, 0.215, 0.20, 0.010),
    (137.0, 20.0, 0.215, 0.20, -0.010),
    (180.0, 23.0, 0.240, 0.18, 0.000),
]


def _which_lock(theta_deg, locks=None):
    best, best_u = None, 9.0
    for lk in (locks or CHUNKY_LOCKS):
        d = (theta_deg - lk[0] + 180.0) % 360.0 - 180.0
        u = d / lk[1]
        if abs(u) < abs(best_u):
            best, best_u = lk, u
    return best, max(-1.0, min(1.0, best_u))


def _chunky_point(theta, t, cz, locks=None, nape_tuck=0.05):
    deg = math.degrees(math.atan2(math.sin(theta), math.cos(theta)))
    lk, u = _which_lock(deg, locks)
    _c, _hw, drop, notch_frac, sweep = lk
    arc = math.pi / 2.0 * RZ
    full = arc + drop
    # pointed leaf tip: centre of the lock is longest, edges climb up into a V-notch
    tip = 1.0 - notch_frac * (abs(u) ** 1.25)
    s = t * full * tip
    sx, sy = math.sin(theta), -math.cos(theta)
    ry = RY if sy < 0 else RYB
    if s <= arc:
        phi = s / RZ
        h = math.sin(phi)
        p = Vector((sx * RX * h, sy * ry * h, cz + RZ * math.cos(phi)))
        n = Vector((p.x, p.y, p.z - cz)).normalized()
    else:
        d = s - arc
        flare = 1.0 + 0.09 * (d / 0.15) ** 1.3
        nape = _smoothstep(0.04, 0.20, d) * max(0.0, sy) * nape_tuck
        p = Vector((sx * RX * flare, sy * (ry * flare - nape), cz - d))
        n = Vector((sx, sy, 0.0)).normalized()
    # only the lower part of each lock separates: soft crease toward the notch edges
    low = _smoothstep(0.50, 1.0, t)
    crease = low * (abs(u) ** 2.2) * 0.016
    # tips tuck in toward the face/neck and curl sideways like a comma
    tuck = _smoothstep(0.78, 1.0, t) * 0.018
    tang = Vector((math.cos(theta), math.sin(theta), 0.0))
    curl = tang * (sweep * (low ** 2) * (1.0 - u * u))  # zero at lock edges -> seamless neighbours
    return p - n * (crease + tuck) + curl


def build_chunky_lock_hair(name, mat, cz, n_theta=180, n_rows=22):
    """v3: big leaf-shaped locks on a smooth mass. Returns a finished mesh object."""
    bm = bmesh.new()
    rows = []
    top = bm.verts.new(Vector((0.0, 0.0, cz + RZ)))
    for j in range(1, n_rows + 1):
        t = j / n_rows
        rows.append([bm.verts.new(_chunky_point(math.tau * i / n_theta, t, cz)) for i in range(n_theta)])
    for i in range(n_theta):
        bm.faces.new((top, rows[0][(i + 1) % n_theta], rows[0][i]))
    for j in range(n_rows - 1):
        for i in range(n_theta):
            ni = (i + 1) % n_theta
            bm.faces.new((rows[j][i], rows[j][ni], rows[j + 1][ni], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sol = ob.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = THICKNESS
    sol.offset = 1.0
    sol.use_even_offset = True
    sol.use_rim = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return ob


# ---------------------------------------------------------------------------
# v4 "braided": twin-braid hairstyles gather ALL back hair into the braids, so the back is
# sleek and skull-hugging with a centre part running to the nape (no loose hanging layers).
# Front keeps the v3 big bangs; cheek wisps are short. Behind the ears the surface follows the
# original skull cap profile (known to cover the head) slightly inflated.
# ---------------------------------------------------------------------------
BRAIDED_FRONT_LOCKS = [
    (0.0, 13.0, -0.012, 0.16, 0.000),
    (-23.0, 10.0, -0.030, 0.16, 0.012),
    (23.0, 10.0, -0.026, 0.16, -0.012),
    (-44.0, 11.0, -0.008, 0.18, 0.014),
    (44.0, 11.0, -0.012, 0.18, -0.014),
    (-68.0, 13.0, 0.070, 0.26, 0.016),   # short cheek wisps in front of the ears
    (68.0, 13.0, 0.070, 0.26, -0.016),
    (-110.0, 30.0, 0.070, 0.0, 0.0),     # placeholders behind the ear (overridden by sleek blend)
    (110.0, 30.0, 0.070, 0.0, 0.0),
    (180.0, 40.0, 0.070, 0.0, 0.0),
]

# original skull cap profile (radius, height above the cap's head_z), Y scaled by 0.93
_CAP_PROFILE = [(0.012, 0.255), (0.132, 0.242), (0.205, 0.205), (0.244, 0.145), (0.258, 0.072), (0.258, -0.010), (0.250, -0.085), (0.228, -0.145)]


def _cap_at(frac):
    """Walk the cap profile by arc fraction 0 (crown) .. 1 (nape). Returns (radius, dz)."""
    segs = []
    tot = 0.0
    for a, b in zip(_CAP_PROFILE, _CAP_PROFILE[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, L))
        tot += L
    d = frac * tot
    for a, b, L in segs:
        if d <= L:
            k = d / L
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        d -= L
    return _CAP_PROFILE[-1]


def _sleek_point(theta, t, head_z, cz=None):
    """Rounded skull-hugging back: ellipsoid continued below the equator, tucking in to the nape."""
    if cz is None:
        cz = head_z + 0.025
    phi_end = math.radians(124.0)
    phi = t * phi_end
    sx, sy = math.sin(theta), -math.cos(theta)
    ry = RY if sy < 0 else RYB
    infl = 1.035
    h = math.sin(phi)
    p = Vector((sx * RX * h * infl, sy * ry * h * infl, cz + RZ * math.cos(phi)))
    nrm = Vector((p.x, p.y, p.z - cz)).normalized()
    deg = math.degrees(math.atan2(math.sin(theta), math.cos(theta)))
    # centre part running from the crown to the nape
    dpart = 180.0 - abs(deg)
    part = math.exp(-(dpart / 4.0) ** 2) * _smoothstep(0.05, 0.18, t) * 0.014
    # flow lines: from the part, sweeping down & sideways into the braid roots (behind the ears)
    q = min(1.0, dpart / 95.0)                    # 0 at the part, 1 at the side
    sweep = min(1.0, (t / 0.62) ** 1.4)           # how far the hair has been pulled toward the side
    q0 = (q - sweep) / max(1e-3, 1.0 - sweep) if sweep < 0.999 else 1.0
    lines = 0.0
    if 0.0 <= q0 <= 1.0:
        k = q0 * 4.0
        dist = abs(k - round(k))
        lines = math.exp(-(dist / 0.16) ** 2) * 0.0055 * _smoothstep(0.08, 0.25, t) * (1.0 - _smoothstep(0.80, 0.98, t))
    return p - nrm * (part + lines)


def _braided_point(theta, t, cz, head_z):
    front = _chunky_point(theta, t, cz, BRAIDED_FRONT_LOCKS)
    sleek = _sleek_point(theta, t, head_z, cz)
    a = abs(math.degrees(math.atan2(math.sin(theta), math.cos(theta))))
    w = _smoothstep(80.0, 104.0, a)
    return front.lerp(sleek, w)


def build_braided_sleek_hair(name, mat, cz, head_z, n_theta=180, n_rows=22):
    """v4: big front bangs + sleek parted back for twin-braid hairstyles. Finished mesh object."""
    bm = bmesh.new()
    rows = []
    top = bm.verts.new(Vector((0.0, 0.0, max(cz + RZ, head_z + 0.255))))
    for j in range(1, n_rows + 1):
        t = j / n_rows
        rows.append([bm.verts.new(_braided_point(math.tau * i / n_theta, t, cz, head_z)) for i in range(n_theta)])
    for i in range(n_theta):
        bm.faces.new((top, rows[0][(i + 1) % n_theta], rows[0][i]))
    for j in range(n_rows - 1):
        for i in range(n_theta):
            ni = (i + 1) % n_theta
            bm.faces.new((rows[j][i], rows[j][ni], rows[j + 1][ni], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sol = ob.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = THICKNESS
    sol.offset = 1.0
    sol.use_even_offset = True
    sol.use_rim = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return ob


# ---------------------------------------------------------------------------
# Three-strand French braids (R142): start high beside the centre part, hug the scalp down the
# back-side of the head (picking up hair -> they thicken), leave the head behind the ear and hang
# free (tapering), ending in a hair tie + soft pointed tail tuft. Each "lobe" is a tilted
# teardrop crossing toward the braid's centre line, alternating sides -> herringbone pattern
# instead of stacked balls.
# ---------------------------------------------------------------------------
from mathutils import Matrix


def _catmull(pts, n_out):
    """Resample a Catmull-Rom spline through pts into n_out points evenly by arc length."""
    dense = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(24):
            u = k / 24.0
            u2, u3 = u * u, u * u * u
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    dense.append(pts[-1])
    acc = [0.0]
    for a, b in zip(dense, dense[1:]):
        acc.append(acc[-1] + (b - a).length)
    total = acc[-1]
    out = []
    j = 0
    for i in range(n_out):
        d = total * i / (n_out - 1)
        while j < len(acc) - 2 and acc[j + 1] < d:
            j += 1
        seg = max(1e-9, acc[j + 1] - acc[j])
        out.append(dense[j].lerp(dense[j + 1], (d - acc[j]) / seg))
    return out, total


def _surface(theta_deg, t, cz, head_z, lift):
    th = math.radians(theta_deg)
    p = _sleek_point(th, t, head_z, cz)
    n = Vector((p.x, p.y, p.z - cz)).normalized()
    return p + n * (THICKNESS + lift), n


def _lobe(bm, centre, axis, side, nrm, half_len, half_w, half_d, segs=12, rings=7, taper=0.38):
    """Teardrop lobe: fuller at the top, pointed toward the bottom (along +axis)."""
    m = Matrix((side, nrm, axis)).transposed()  # columns: x=side, y=nrm, z=axis
    verts = []
    for r in range(rings + 1):
        v = r / rings
        ang = math.pi * v
        z = -math.cos(ang)                          # -1 (top) .. +1 (bottom tip)
        rad = math.sin(ang) * (1.0 - taper * max(0.0, z))   # taper toward the tip
        ring = []
        for s in range(segs if 0 < r < rings else 1):
            a = math.tau * s / segs
            local = Vector((math.cos(a) * rad * half_w, math.sin(a) * rad * half_d, z * half_len))
            ring.append(bm.verts.new(centre + m @ local))
        verts.append(ring)
    for r in range(rings):
        a_ring, b_ring = verts[r], verts[r + 1]
        for s in range(segs):
            ns = (s + 1) % segs
            if len(a_ring) == 1:
                bm.faces.new((a_ring[0], b_ring[ns], b_ring[s]))
            elif len(b_ring) == 1:
                bm.faces.new((a_ring[s], a_ring[ns], b_ring[0]))
            else:
                bm.faces.new((a_ring[s], a_ring[ns], b_ring[ns], b_ring[s]))


def build_french_braids(name, hair_mat, band_mat, cz, head_z):
    """Returns (braid_object, [tie_point_left, tie_point_right], [scalp_exit_left, scalp_exit_right])."""
    bm = bmesh.new()
    ties, exits = [], []
    band_faces_start = None
    for sgn in (-1.0, 1.0):
        # ---- path: scalp-hugging section (theta, t on the sleek shell), then free hang
        scalp_ctrl = [(sgn * 168.0, 0.12), (sgn * 150.0, 0.30), (sgn * 128.0, 0.50), (sgn * 108.0, 0.68)]
        ctrl, nrms = [], []
        for th, tt in scalp_ctrl:
            p, n = _surface(th, tt, cz, head_z, 0.004)
            ctrl.append(p)
            nrms.append(n)
        exit_p = ctrl[-1]
        exits.append(exit_p.copy())
        hang = [Vector((sgn * 0.026, -0.006, -0.065)), Vector((sgn * 0.040, -0.012, -0.140)), Vector((sgn * 0.044, -0.014, -0.205))]
        n_scalp = len(ctrl)
        ctrl += [exit_p + h for h in hang]
        n_lobes = 18
        path, total = _catmull(ctrl, n_lobes + 2)
        scalp_len = sum((ctrl[i + 1] - ctrl[i]).length for i in range(n_scalp - 1))
        acc = 0.0
        for i in range(1, n_lobes + 1):
            c = path[i]
            tang = (path[i + 1] - path[i - 1]).normalized()
            acc += (path[i] - path[i - 1]).length
            on_scalp = acc < scalp_len * 1.02
            if on_scalp:
                n_out = Vector((c.x, c.y, c.z - cz)).normalized()
            else:
                n_out = Vector((sgn * 0.75, 0.62, 0.0)).normalized()
            n_out = (n_out - tang * n_out.dot(tang)).normalized()
            side = n_out.cross(tang).normalized()
            f = acc / total
            # French braid thickens while it gathers hair, then tapers toward the tie
            if acc < scalp_len:
                w = 0.058 + 0.040 * (acc / scalp_len)
            else:
                w = 0.098 - 0.030 * ((acc - scalp_len) / max(1e-3, total - scalp_len))
            alt = 1.0 if i % 2 == 0 else -1.0
            tilt = math.radians(42.0)
            axis = (tang * math.cos(tilt) - side * alt * math.sin(tilt)).normalized()
            lside = n_out.cross(axis).normalized()
            centre = c + side * alt * w * 0.20 - n_out * (w * 0.06 if on_scalp else 0.0)
            pitch = total / (n_lobes + 1)
            _lobe(bm, centre, axis, lside, n_out, half_len=pitch * 1.75, half_w=w * 0.40, half_d=w * 0.24, taper=0.15)
        end = path[-1]
        tang_end = (path[-1] - path[-2]).normalized()
        ties.append(end.copy())
        # soft pointed tail tuft below the tie (3 little leaf points)
        for k, (ox, ln) in enumerate(((-0.013, 0.062), (0.0, 0.078), (0.014, 0.060))):
            side_e = Vector((1.0, 0.0, 0.0)) * ox
            c_t = end + tang_end * (ln * 0.55) + side_e
            _lobe(bm, c_t, tang_end, Vector((1, 0, 0)), Vector((0, 1, 0)), half_len=ln * 0.55, half_w=0.024, half_d=0.020, segs=10, rings=6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(hair_mat)
    # hair ties at the braid ends
    for k, tp in enumerate(ties):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.030, minor_radius=0.011, major_segments=16, minor_segments=8, location=tp)
        tor = bpy.context.active_object
        tor.name = f"{name}_Tie_{k}"
        tor.data.materials.append(band_mat)
        for poly in tor.data.polygons:
            poly.use_smooth = True
        bpy.ops.object.select_all(action="DESELECT")
        tor.select_set(True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.join()
    return ob, ties, exits



# ---------------------------------------------------------------------------
# Shared kit (R143): one lock-table driven builder for every short/loose style, so all heads use
# the same skull shell (hats then fit every hairstyle with one tune).
#   lock = (centre_deg, half_width_deg, drop_below_equator_m, notch_frac, curl_sweep_m)
# ---------------------------------------------------------------------------
# Boy "prince" cut: big side-swept bangs (all curling the same way), sideburns past the ear,
# short rounded back tucked in at the nape (no hanging layers).
MALE_SHORT_LOCKS = [
    (-6.0, 15.0, -0.022, 0.26, 0.030),
    (-33.0, 12.0, -0.034, 0.26, 0.028),
    (21.0, 13.0, -0.028, 0.26, 0.030),
    (47.0, 12.0, -0.010, 0.26, 0.022),
    (-57.0, 11.0, 0.000, 0.26, 0.018),
    (-80.0, 12.0, 0.075, 0.30, 0.012),   # short sideburns in front of the ear
    (78.0, 12.0, 0.075, 0.30, -0.012),
    (-112.0, 20.0, 0.105, 0.26, 0.010),
    (110.0, 20.0, 0.105, 0.26, -0.010),
    (-148.0, 18.0, 0.150, 0.24, 0.008),
    (146.0, 18.0, 0.150, 0.24, -0.008),
    (180.0, 16.0, 0.165, 0.22, 0.000),
]


def build_lock_hair(name, mat, cz, locks, nape_tuck=0.05, n_theta=180, n_rows=22):
    """Generic big-lock hair shell from a lock table. Finished (solidified) mesh object."""
    bm = bmesh.new()
    rows = []
    top = bm.verts.new(Vector((0.0, 0.0, cz + RZ)))
    for j in range(1, n_rows + 1):
        t = j / n_rows
        rows.append([bm.verts.new(_chunky_point(math.tau * i / n_theta, t, cz, locks, nape_tuck)) for i in range(n_theta)])
    for i in range(n_theta):
        bm.faces.new((top, rows[0][(i + 1) % n_theta], rows[0][i]))
    for j in range(n_rows - 1):
        for i in range(n_theta):
            ni = (i + 1) % n_theta
            bm.faces.new((rows[j][i], rows[j][ni], rows[j + 1][ni], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sol = ob.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = THICKNESS
    sol.offset = 1.0
    sol.use_even_offset = True
    sol.use_rim = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return ob


def build_male_short_hair(name, mat, cz):
    return build_lock_hair(name, mat, cz, MALE_SHORT_LOCKS, nape_tuck=0.07)


# ---------------------------------------------------------------------------
# R143 kit, part 2: parametric lock tables, gathered (tied-up) shell, braid along any path.
# ---------------------------------------------------------------------------
_F_BANGS = CHUNKY_LOCKS[:5]
_F_BANGS_SIDE = [
    (-6.0, 14.0, -0.004, 0.18, 0.022),
    (-30.0, 12.0, -0.022, 0.18, 0.022),
    (20.0, 13.0, 0.006, 0.18, 0.024),
    (44.0, 12.0, 0.030, 0.20, 0.020),
    (-52.0, 11.0, 0.004, 0.20, 0.016),
]


def female_locks(back_len, side_len, front="f"):
    """Big-lock table for loose female hair of a given back / side length (metres below the equator)."""
    bl = max(0.10, back_len)
    sl = max(0.08, side_len)
    bangs = _F_BANGS_SIDE if front == "side" else _F_BANGS
    cheek = min(0.140, sl * 0.72)
    return list(bangs) + [
        (-68.0, 13.0, cheek, 0.24, 0.018),
        (68.0, 13.0, cheek, 0.24, -0.018),
        (-99.0, 18.0, sl, 0.20, 0.000),
        (99.0, 18.0, sl, 0.20, 0.000),
        (-137.0, 20.0, (sl + bl) * 0.5, 0.20, 0.010),
        (137.0, 20.0, (sl + bl) * 0.5, 0.20, -0.010),
        (180.0, 23.0, bl, 0.18, 0.000),
    ]


_M_BANGS_BLUNT = [
    (0.0, 14.0, -0.012, 0.14, 0.000),
    (-26.0, 12.0, -0.016, 0.14, 0.008),
    (26.0, 12.0, -0.016, 0.14, -0.008),
    (-50.0, 12.0, 0.000, 0.16, 0.010),
    (50.0, 12.0, 0.000, 0.16, -0.010),
]
_M_BANGS_SPIKY = [
    (-6.0, 13.0, -0.030, 0.34, 0.034),
    (-30.0, 11.0, -0.042, 0.34, 0.030),
    (18.0, 12.0, -0.036, 0.34, 0.036),
    (42.0, 11.0, -0.020, 0.34, 0.030),
    (-54.0, 11.0, -0.010, 0.34, 0.024),
]


def male_locks(style, back_len, side_len, front="swept"):
    """Male lock tables: m_short (pilot cut), m_bob (chin-length), m_long (shoulder-length)."""
    bangs = {"blunt": _M_BANGS_BLUNT, "spiky": _M_BANGS_SPIKY}.get(front, MALE_SHORT_LOCKS[:5])
    if style == "m_short":
        tail = MALE_SHORT_LOCKS[5:]
        if front == "spiky":
            tail = [(c, w, d, 0.34, s) for (c, w, d, _n, s) in tail]
        return list(bangs) + list(tail)
    bl = max(0.18, back_len)
    sl = max(0.12, min(side_len, bl))
    return list(bangs) + [
        (-80.0, 12.0, min(0.12, sl * 0.6), 0.26, 0.012),
        (78.0, 12.0, min(0.12, sl * 0.6), 0.26, -0.012),
        (-112.0, 20.0, sl, 0.22, 0.008),
        (110.0, 20.0, sl, 0.22, -0.008),
        (-148.0, 18.0, (sl + bl) * 0.5, 0.20, 0.006),
        (146.0, 18.0, (sl + bl) * 0.5, 0.20, -0.006),
        (180.0, 16.0, bl, 0.18, 0.000),
    ]


def _gathered_point(theta, t, cz, head_z, gathers, part):
    """Sleek skull-hugging back whose grooves radiate from the tie point(s) (ponytail, buns, low tie)."""
    front = _chunky_point(theta, t, cz, BRAIDED_FRONT_LOCKS)
    phi_end = math.radians(124.0)
    phi = t * phi_end
    sx, sy = math.sin(theta), -math.cos(theta)
    ry = RY if sy < 0 else RYB
    infl = 1.035
    h = math.sin(phi)
    p = Vector((sx * RX * h * infl, sy * ry * h * infl, cz + RZ * math.cos(phi)))
    u = Vector((p.x / RX, p.y / ry, (p.z - cz) / RZ)).normalized()
    nrm = Vector((p.x, p.y, p.z - cz)).normalized()
    deg = math.degrees(math.atan2(math.sin(theta), math.cos(theta)))
    dent = 0.0
    if part:
        dpart = 180.0 - abs(deg)
        dent += math.exp(-(dpart / 4.0) ** 2) * _smoothstep(0.05, 0.18, t) * 0.012
    if gathers:
        g = max(gathers, key=lambda q: u.dot(q))
        ang = math.acos(max(-1.0, min(1.0, u.dot(g))))
        ref = g.cross(Vector((0.0, 0.0, 1.0)))
        if ref.length < 1e-3:
            ref = g.cross(Vector((1.0, 0.0, 0.0)))
        ref.normalize()
        ref2 = g.cross(ref)
        w = u - g * u.dot(g)
        psi = math.atan2(w.dot(ref2), w.dot(ref))
        k = psi * 14.0 / math.tau
        dist = abs(k - round(k))
        dent += math.exp(-(dist / 0.17) ** 2) * 0.0055 * _smoothstep(0.20, 0.55, ang) * (1.0 - _smoothstep(0.85, 0.99, t))
        # hair is pulled taut toward the tie: a slight lift right around the tie point
        dent -= math.exp(-(ang / 0.22) ** 2) * 0.010
    sleek = p - nrm * dent
    a = abs(deg)
    wb = _smoothstep(80.0, 104.0, a)
    return front.lerp(sleek, wb)


def _shell_from(fn, name, mat, cz, top_z, n_theta=180, n_rows=22):
    bm = bmesh.new()
    rows = []
    top = bm.verts.new(Vector((0.0, 0.0, top_z)))
    for j in range(1, n_rows + 1):
        t = j / n_rows
        rows.append([bm.verts.new(fn(math.tau * i / n_theta, t)) for i in range(n_theta)])
    for i in range(n_theta):
        bm.faces.new((top, rows[0][(i + 1) % n_theta], rows[0][i]))
    for j in range(n_rows - 1):
        for i in range(n_theta):
            ni = (i + 1) % n_theta
            bm.faces.new((rows[j][i], rows[j][ni], rows[j + 1][ni], rows[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    sol = ob.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = THICKNESS
    sol.offset = 1.0
    sol.use_even_offset = True
    sol.use_rim = True
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    return ob


def build_gathered_hair(name, mat, cz, head_z, gathers, front="f", part=None):
    """Tied-up styles (ponytail, buns, low tie, side braids): big bangs + sleek back flowing to the tie(s)."""
    gs = [Vector(g).normalized() for g in gathers]
    if part is None:
        part = len(gs) >= 2 and any(g.x < -0.2 for g in gs) and any(g.x > 0.2 for g in gs)
    return _shell_from(lambda th, t: _gathered_point(th, t, cz, head_z, gs, part), name, mat, cz, max(cz + RZ, head_z + 0.255))


def build_braid_along(name, hair_mat, band_mat, path, width, head_c):
    """Woven three-strand braid along an arbitrary path (replaces stacked-bead braids).
    Crown/loop braids (mostly horizontal) get no tie; hanging braids end in a tie + pointed tuft."""
    w0 = max(0.060, min(0.100, width))
    hanging = (path[0].z - path[-1].z) > 0.08
    total_est = sum((b - a).length for a, b in zip(path, path[1:]))
    n_lobes = max(6, int(total_est / 0.030))
    pts, total = _catmull([Vector(p) for p in path], n_lobes + 2)
    bm = bmesh.new()
    pitch = total / (n_lobes + 1)
    for i in range(1, n_lobes + 1):
        c = pts[i]
        tang = (pts[i + 1] - pts[i - 1]).normalized()
        n_out = c - head_c
        n_out = (n_out - tang * n_out.dot(tang))
        if n_out.length < 1e-4:
            n_out = Vector((0.0, 1.0, 0.0))
        n_out.normalize()
        side = n_out.cross(tang).normalized()
        f = i / n_lobes
        w = w0 * (1.0 - 0.28 * f) if hanging else w0
        alt = 1.0 if i % 2 == 0 else -1.0
        tilt = math.radians(42.0)
        axis = (tang * math.cos(tilt) - side * alt * math.sin(tilt)).normalized()
        lside = n_out.cross(axis).normalized()
        centre = c + side * alt * w * 0.20
        _lobe(bm, centre, axis, lside, n_out, half_len=pitch * 1.75, half_w=w * 0.40, half_d=w * 0.26, taper=0.15)
    tie = None
    if hanging:
        end = pts[-1]
        tang_end = (pts[-1] - pts[-2]).normalized()
        side_e = tang_end.cross(Vector((0.0, 1.0, 0.0)))
        if side_e.length < 1e-3:
            side_e = Vector((1.0, 0.0, 0.0))
        side_e.normalize()
        nrm_e = side_e.cross(tang_end).normalized()
        for ox, ln in ((-0.012, 0.056), (0.0, 0.070), (0.013, 0.054)):
            _lobe(bm, end + tang_end * (ln * 0.55) + side_e * ox, tang_end, side_e, nrm_e, half_len=ln * 0.55, half_w=0.022, half_d=0.018, segs=10, rings=6)
        tie = (end.copy(), tang_end)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(hair_mat)
    if tie is not None:
        tp, td = tie
        bpy.ops.mesh.primitive_torus_add(major_radius=w0 * 0.34, minor_radius=0.010, major_segments=16, minor_segments=8, location=tp)
        tor = bpy.context.active_object
        tor.rotation_euler = Vector((0.0, 0.0, 1.0)).rotation_difference(td).to_euler()
        tor.data.materials.append(band_mat)
        for poly in tor.data.polygons:
            poly.use_smooth = True
        bpy.ops.object.select_all(action="DESELECT")
        tor.select_set(True)
        bpy.context.view_layer.objects.active = tor
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.join()
    return ob
