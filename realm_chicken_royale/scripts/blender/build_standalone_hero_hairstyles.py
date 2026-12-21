# R143 NOTE: the hero/hair GLBs this script exports get their hair rewritten by the shared hair kit afterwards.
# After re-running it, run: python r143_hair_kit_run_all.py <dir with the fresh GLBs> INPLACE  (see r143_hair_kit_specs.json)
# and then: python r143_cape_ao_unbake.py <the hero GLBs>  (lifts the cape shadow baked into the back AO)
"""
Standalone Studio Ghibli Hero Hairstyle Sculptor (Blender 5.3.1 OptiX)

Builds & exports all 14 standalone modular Studio Ghibli hero hairstyles under
assets/models/custom/hero_hair_*.glb with NVIDIA OptiX GPU Ambient Occlusion
baking (multiply_into_albedo=False, baseColorTex=0, nullMatPrims=0):

  1. hero_hair_twin_braids.glb       — Classic curved bangs + chunky twin braided pigtails w/ sky-blue bows
  2. hero_hair_kiki_bob.glb          — Kiki cozy rounded chin-length bob w/ wispy curved bangs & ear-tuck curve
  3. hero_hair_hime_long.glb         — Kaguya silky long princess hime-cut w/ straight cheek locks & gold hair-tie
  4. hero_hair_high_ponytail.glb     — Chihiro lively high swish ponytail w/ crimson cloth scrunchie & soft bangs
  5. hero_hair_fluffy_twintails.glb  — Voluminous puffy high twintails w/ twin golden star ribbons
  6. hero_hair_space_buns.glb        — Cozy double space buns on upper sides w/ pearl pins & curved side locks
  7. hero_hair_side_braid.glb        — Sophie gentle long over-left-shoulder side braid w/ soft ribbon bow
  8. hero_hair_princess_waves.glb    — Marnie lush layered wavy princess hair w/ dainty gold side barrette
  9. hero_hair_howl_breeze.glb       — Howl iconic silky center-parted chin-length layered windswept curtains
 10. hero_hair_haku_bob.glb          — Haku sleek geometric river-spirit short bob w/ crisp parted bangs & tapered nape
 11. hero_hair_pazu_short.glb        — Pazu playful tousled short sky-adventurer hair w/ fluffy layered crown tufts
 12. hero_hair_warrior_topknot.glb   — Ashitaka noble high warrior back topknot ponytail w/ crimson-gold cloth wrap
 13. hero_hair_calcifer_spiky.glb    — Energetic shaggy spiky Ghibli hero hair w/ layered swept tufts & bright brows
 14. hero_hair_scholar_curls.glb     — Sho gentle side-parted soft fluffy curls w/ refined wavy side-swept bangs

EXACT COORDINATE CONTRACT (verified across all 45 Female & Male Hero GLBs):
  - Head bone rest origin in exported Hero GLBs: Blender Z-up (0.0, 0.0, 1.125)
  - Exported HeroHeadFace center:                Blender Z-up (0.0, 0.0, 1.330)
      (1.385 pre-drop minus CHIBI_NECK_DROP = 0.055!)
      Female HeroHeadFace bounds: x in [-0.271, +0.271], y in [-0.230, +0.230], z in [1.115, 1.545]
      Male   HeroHeadFace bounds: x in [-0.257, +0.257], y in [-0.225, +0.230], z in [1.116, 1.544]
  - All hairstyles are sculpted in actual exported hero world space (HEAD_Z = 1.330)
    and then shifted by z -= HEAD_BONE_Z (1.125) + transform_apply BEFORE glTF export,
    so (0, 0, 0) IS the exact `head` bone origin (`Transform3D.IDENTITY` attachment!).

MATERIAL NAMING CONTRACT (independent hair color support in SkinApplier):
  - ALL hair geometry uses exact material name `Hero_Hair`
  - ALL decorative accessories use `HairAcc_*` (`HairAcc_Ribbon`, `HairAcc_Gold`, `HairAcc_Pearl`)

MANDATORY SILENT EXECUTION:
  blender.exe -b --factory-startup --python build_standalone_hero_hairstyles.py
  Optional CLI flags:
    --only <id1,id2,...>   Build only named hairstyles
    --preview-only         Skip building GLBs, only render Cycles audit sheets
    --no-preview           Build GLBs only, skip Cycles audit sheets
    --verify-only          Run glTF JSON verification on all 14 GLBs only
"""

import json
import math
import os
import struct
import sys
import tempfile
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import blender_gpu_utils as gpu_utils
import build_cute_chibi_heroine as ch
import build_ghibli_cosmetics_weapons as gcw

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
CUSTOM_DIR = os.path.join(PROJ_ROOT, "assets", "models", "custom")
FEMALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_female")
MALE_DIR = os.path.join(PROJ_ROOT, "assets", "models", "heroes_male")
PREVIEW_DIR = os.path.join(tempfile.gettempdir(), "hero_hair_previews")
os.makedirs(CUSTOM_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)

# Exact exported Hero GLB coordinates (after CHIBI_NECK_DROP = 0.055):
HEAD_BONE_Z = 1.125
HEAD_Z = 1.330  # Exact center of HeroHeadFace in RoyalHeroine.glb & RoyalHero.glb (z in [1.115, 1.545])


# ===========================================================================
# Shared Sculpting & Material Helpers
# ===========================================================================
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_hair_mat(base_srgb, roughness=0.46, metallic=0.02, coat=0.12, spec=0.28):
    """Create the canonical `Hero_Hair` material (recolored cleanly by SkinApplier)."""
    return gpu_utils.make_ghibli_mat(
        "Hero_Hair",
        base_srgb,
        roughness=roughness,
        metallic=metallic,
        spec=spec,
        coat=coat,
        reuse=True,
    )


def make_acc_mat(suffix, base_srgb, roughness=0.44, metallic=0.04, coat=0.10, spec=0.30):
    """Create a `HairAcc_*` material (preserved untouched when Hair Color changes!)."""
    name = suffix if suffix.startswith("HairAcc_") else f"HairAcc_{suffix}"
    return gpu_utils.make_ghibli_mat(
        name,
        base_srgb,
        roughness=roughness,
        metallic=metallic,
        spec=spec,
        coat=coat,
        reuse=True,
    )


def build_ribbon_tube(name, mat, pts, rx_list, ry_list=None, n_seg=12, closed_caps=True, twist_list=None):
    """Build a smooth organic hair lock / ribbon lofted along 3D points with elliptical cross-section.
    rx_list controls width along side-axis, ry_list controls thickness along normal-axis.
    """
    if ry_list is None:
        ry_list = [r * 0.55 for r in rx_list]
    if twist_list is None:
        twist_list = [0.0] * len(pts)

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    ch.link_obj(obj)
    bm = bmesh.new()
    bm_rings = []

    prev_side = None
    for i, (pt, rx, ry, tw) in enumerate(zip(pts, rx_list, ry_list, twist_list)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        if tang.length < 1e-6:
            tang = Vector((0.0, 0.0, -1.0))

        # Radial outward reference from head center keeps flat hair strands hugging the skull cleanly!
        rad_out = Vector((p.x, p.y, (p.z - HEAD_Z) * 0.35))
        if rad_out.length < 0.03:
            rad_out = Vector((0.0, -1.0, 0.0))
        else:
            rad_out.normalize()

        side = tang.cross(rad_out)
        if side.length < 1e-4:
            up_fb = Vector((0.0, 0.0, 1.0)) if abs(tang.z) < 0.9 else Vector((1.0, 0.0, 0.0))
            side = tang.cross(up_fb)
        side.normalize()
        if prev_side is not None and side.dot(prev_side) < 0.0:
            side = -side
        prev_side = side
        nrm = side.cross(tang).normalized()

        if abs(tw) > 1e-5:
            ct, st = math.cos(tw), math.sin(tw)
            side, nrm = (side * ct + nrm * st), (-side * st + nrm * ct)

        ring = []
        for s in range(n_seg):
            a = math.tau * s / n_seg
            v_pos = p + side * (math.cos(a) * rx) + nrm * (math.sin(a) * ry)
            ring.append(bm.verts.new(v_pos))
        bm_rings.append(ring)

    for i in range(len(bm_rings) - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((r0[s], r0[ns], r1[ns], r1[s]))
    if closed_caps and len(bm_rings) >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    ch.set_smooth(obj)
    return obj


def build_scalp_cap(
    hair_mat,
    back_drop=0.155,
    scale_y=0.960,
    rx_boost=1.0,
    face_cut_z=0.078,
    top_lift=0.255,
    center_part_dip=0.0,
    part_x=0.0,
    n_seg=40,
):
    """Build a smooth watertight chibi scalp cap hugging BOTH female & male HeroHeadFace
    with >=0.015m outer clearance so ZERO scalp skin pokes through and all 30 acc_head_* hats
    & crowns sit 100% flush on top!
    """
    cap_profile = [
        (0.188 * rx_boost, HEAD_Z - back_drop - 0.018),
        (0.228 * rx_boost, HEAD_Z - back_drop),
        (0.254 * rx_boost, HEAD_Z - 0.095),
        (0.264 * rx_boost, HEAD_Z - 0.030),
        (0.264 * rx_boost, HEAD_Z + 0.032),
        (0.260 * rx_boost, HEAD_Z + 0.088),
        (0.246 * rx_boost, HEAD_Z + 0.145),
        (0.207 * rx_boost, HEAD_Z + 0.205),
        (0.134 * rx_boost, HEAD_Z + 0.242),
        (0.012 * rx_boost, HEAD_Z + top_lift),
    ]
    cap = ch.build_lathe_shell("HairCapDome", hair_mat, cap_profile, n_seg=n_seg, scale_y=scale_y)
    for v in cap.data.vertices:
        # Smooth face window opening on -Y below forehead bangs line
        if v.co.y < -0.022 and v.co.z < HEAD_Z + face_cut_z:
            y_blend = min(1.0, (-0.022 - v.co.y) / 0.145)
            z_blend = min(1.0, (HEAD_Z + face_cut_z - v.co.z) / 0.055)
            blend = y_blend * z_blend
            v.co.y += (0.115 - v.co.y) * 0.68 * blend
            v.co.x *= (1.0 - 0.18 * blend)
        # Subtle sculpted hair parting groove along front/upper crown (fades smoothly before top pole to avoid pole notch!)
        if center_part_dip > 0.0 and v.co.z > HEAD_Z + 0.155 and v.co.z < HEAD_Z + 0.242:
            dx = abs(v.co.x - part_x)
            if dx < 0.048 and v.co.y < 0.04:
                t_p = math.cos((dx / 0.048) * math.pi * 0.5) ** 2
                z_lo = min(1.0, (v.co.z - (HEAD_Z + 0.155)) / 0.045)
                z_hi = min(1.0, (HEAD_Z + 0.242 - v.co.z) / 0.030)
                v.co.z -= center_part_dip * t_p * z_lo * z_hi
    cap.data.update()
    return cap


def build_standard_bangs(
    hair_mat,
    n_bangs=13,
    span_deg=68.0,
    drop_center=0.052,
    drop_edge=0.032,
    part_gap=0.0,
    part_x_u=0.0,
    sweep_x=0.0,
    alternating_lift=0.009,
    r_mid=0.250,
    w_base=0.036,
    tip_r=0.012,
    thick_ratio=0.40,
    prefix="Bang",
):
    """Sculpt smooth curved Studio Ghibli bangs safely clearing eyes & brows (z >= HEAD_Z + 0.046 over eyes)."""
    parts = []
    for i in range(n_bangs):
        u = (i / float(max(1, n_bangs - 1))) * 2.0 - 1.0
        # Optional parting split around part_x_u
        du = u - part_x_u
        part_shift = 0.0
        if part_gap > 0.0:
            if abs(du) < 0.06:
                continue
            part_shift = (part_gap if du > 0.0 else -part_gap) * math.exp(-abs(du) * 1.6)

        ang = u * math.radians(span_deg)
        drop_z = drop_center + (drop_edge - drop_center) * (abs(u) ** 1.25)
        if i % 2 == 0:
            drop_z += alternating_lift
        # Guarantee eye clearance over central face zone |u| < 0.62
        if abs(u) < 0.62:
            drop_z = max(drop_z, 0.046)

        sw = sweep_x + part_shift
        p0 = (math.sin(ang) * 0.140, -math.cos(ang) * 0.132, HEAD_Z + 0.228)
        p1 = (
            math.sin(ang) * r_mid + sw * 0.42,
            -math.cos(ang) * (r_mid * 0.90) - 0.013,
            HEAD_Z + 0.145,
        )
        p2 = (
            math.sin(ang) * (r_mid + 0.005) + sw,
            -math.cos(ang) * (r_mid * 0.89) - 0.015,
            HEAD_Z + drop_z,
        )
        w_mid = w_base * (1.08 if abs(u) > 0.78 else 1.0)
        parts.append(build_ribbon_tube(
            f"{prefix}_{i}",
            hair_mat,
            [p0, p1, p2],
            [w_base * 0.76, w_mid, tip_r],
            [w_base * 0.76 * thick_ratio, w_mid * thick_ratio, tip_r * 0.55],
            n_seg=10,
        ))
    return parts


def add_bow(parts, prefix, ribbon_mat, knot_mat, loc, rot_deg=(0, 0, 0), scale=1.0, with_tails=True, tail_len=0.088):
    """Build a cute sculpted Studio Ghibli ribbon bow with knot, twin plush loops & optional fluttering tails."""
    rmat = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix()
    ctr = Vector(loc)
    s = scale

    def xform(v):
        return ctr + rmat @ (Vector(v) * s)

    # Center knot
    parts.append(gcw.add_prim(
        "sphere", f"{prefix}_Knot", knot_mat,
        loc=xform((0, 0, 0)), rot_deg=rot_deg,
        scale=(0.024 * s, 0.022 * s, 0.024 * s), segments=12, ring_count=8,
    ))
    # Twin sculpted ribbon loops
    for sgn in (-1.0, 1.0):
        loop_rot = (Euler(tuple(math.radians(a) for a in rot_deg), "XYZ").to_matrix() @
                    Euler((0.0, math.radians(-sgn * 14.0), math.radians(sgn * 16.0)), "XYZ").to_matrix()).to_euler()
        parts.append(gcw.add_prim(
            "sphere", f"{prefix}_Loop_{sgn}", ribbon_mat,
            loc=xform((sgn * 0.044, 0.004, 0.008)),
            rot_deg=tuple(math.degrees(a) for a in loop_rot),
            scale=(0.046 * s, 0.019 * s, 0.032 * s),
            segments=14, ring_count=10,
        ))
        if with_tails:
            t_pts = [
                xform((sgn * 0.012, 0.002, -0.010)),
                xform((sgn * 0.032, 0.008, -tail_len * 0.52)),
                xform((sgn * 0.044, 0.016, -tail_len)),
            ]
            parts.append(build_ribbon_tube(
                f"{prefix}_Tail_{sgn}", ribbon_mat, t_pts,
                [0.013 * s, 0.016 * s, 0.009 * s],
                [0.006 * s, 0.006 * s, 0.004 * s],
                n_seg=8,
            ))


def build_braid_chain(parts, prefix, hair_mat, pts, radii, n_beads_per_seg=None):
    """Build a lush, sculptural interlocking braid along a 3D spine curve `pts` with radii `radii`.
    Samples pairs of alternating angled plump plait ovals along the curve for unmistakable Ghibli braids!
    """
    # Resample curve into evenly spaced braid plait steps
    n_steps = n_beads_per_seg if n_beads_per_seg is not None else max(6, len(pts) * 2)
    def sample_curve(t):
        t = max(0.0, min(1.0, t))
        seg_f = t * (len(pts) - 1)
        idx = min(len(pts) - 2, int(seg_f))
        frac = seg_f - idx
        p = Vector(pts[idx]).lerp(Vector(pts[idx + 1]), frac)
        r = radii[idx] * (1.0 - frac) + radii[idx + 1] * frac
        return p, r

    # Subtle continuous inner core so no tiny gap ever shows between braid plaits
    parts.append(build_ribbon_tube(
        f"{prefix}_Core", hair_mat, pts,
        [r * 0.62 for r in radii], [r * 0.56 for r in radii], n_seg=10,
    ))

    for bi in range(n_steps):
        t = bi / float(max(1, n_steps - 1))
        p, r = sample_curve(t)
        p_next, _ = sample_curve(min(1.0, t + 0.04))
        p_prev, _ = sample_curve(max(0.0, t - 0.04))
        tang = (p_next - p_prev).normalized()
        if tang.length < 1e-5:
            tang = Vector((0, 0, -1))
        fwd = Vector((0, -1, 0))
        if abs(tang.dot(fwd)) > 0.92:
            fwd = Vector((1, 0, 0))
        side = tang.cross(fwd).normalized()
        nrm = side.cross(tang).normalized()

        # Left & right interlocking angled plait puffs (staggered slightly along tangent)
        for sgn, stg in ((-1.0, 0.0), (1.0, 0.34)):
            pos = p + side * (sgn * r * 0.36) + tang * (stg * r * 0.65) + nrm * (sgn * r * 0.12)
            # Align puff along diagonal braid weave angle
            diag_z = (tang - side * (sgn * 0.55)).normalized()
            diag_x = side.cross(diag_z).normalized()
            diag_y = diag_z.cross(diag_x).normalized()
            rot_m = Matrix((diag_x, diag_y, diag_z)).transposed()
            rot_deg = tuple(math.degrees(a) for a in rot_m.to_euler())
            parts.append(gcw.add_prim(
                "sphere", f"{prefix}_Plait_{bi}_{sgn}", hair_mat,
                loc=pos, rot_deg=rot_deg,
                scale=(r * 0.72, r * 0.78, r * 1.12),
                segments=12, ring_count=8,
            ))


def add_back_nape_curtain(parts, prefix, hair_mat, n_locks=11, span_deg=118.0, drop_z=-0.165, flare_y=0.0, flare_r=0.0, w_mid=0.044, thick=0.55, z_start=0.06):
    """Sculpt layered Studio Ghibli back hair locks around the rear hemisphere (+Y) so back views are rich & lush."""
    for bi in range(n_locks):
        u = (bi / float(max(1, n_locks - 1))) * 2.0 - 1.0
        a = u * math.radians(span_deg)
        sx, cy = math.sin(a), math.cos(a)
        r0 = 0.246
        r1 = 0.258 + flare_r * 0.65
        r2 = 0.242 + flare_r
        y_sc = 0.945
        p0 = (sx * r0, cy * r0 * y_sc, HEAD_Z + z_start)
        p1 = (sx * r1, cy * r1 * y_sc + flare_y * 0.55, HEAD_Z + (z_start + drop_z) * 0.52)
        p2 = (sx * r2, cy * r2 * y_sc + flare_y, HEAD_Z + drop_z - 0.012 * (bi % 2))
        parts.append(build_ribbon_tube(
            f"{prefix}_{bi}", hair_mat, [p0, p1, p2],
            [w_mid * 0.85, w_mid, w_mid * 0.34],
            [w_mid * 0.85 * thick, w_mid * thick, w_mid * 0.22],
            n_seg=10,
        ))


def export_standalone_hair_glb(parts, glb_name, mesh_name, ao_name, ao_size=512, dist=0.25):
    """Join parts, shift world Z by -HEAD_BONE_Z (1.125) so (0,0,0) = exact head bone origin,
    bake OptiX GPU AO (multiply_into_albedo=False), and export GLB to assets/models/custom/."""
    obj = ch.join_parts(parts, mesh_name)

    # CRITICAL COORDINATE SHIFT: move from exported hero world space (head bone @ Z=1.125)
    # into head-bone-local space where (0, 0, 0) IS the head bone origin!
    obj.location.z -= HEAD_BONE_Z
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Bake raytraced OptiX AO cleanly into UV_AO -> glTF Occlusion (multiply_into_albedo=False -> baseColorTex=0!)
    gpu_utils.bake_ao_and_wire_gltf(
        [obj],
        img_name=ao_name,
        size=ao_size,
        samples=16,
        ao_node_samples=16,
        distance=dist,
        multiply_into_albedo=False,
    )

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    out_path = os.path.join(CUSTOM_DIR, glb_name)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"[HERO_HAIR] Exported {glb_name} ({os.path.getsize(out_path):,} bytes)")
    return out_path


# ===========================================================================
# 1. hero_hair_twin_braids.glb — Classic Curved Bangs + Chunky Twin Braids w/ Sky-Blue Bows
# ===========================================================================
def build_twin_braids():
    clear_scene()
    m_hair = make_hair_mat((0.88, 0.68, 0.32), roughness=0.48)
    m_rib = make_acc_mat("Ribbon", (0.24, 0.60, 0.92), roughness=0.46, coat=0.10)
    m_gold = make_acc_mat("Gold", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.76, coat=0.14)

    parts = [build_scalp_cap(m_hair, back_drop=0.148, scale_y=0.945)]
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.052, drop_edge=0.032,
        alternating_lift=0.008, w_base=0.036, tip_r=0.013, thick_ratio=0.40, prefix="TB_Bang",
    ))
    add_back_nape_curtain(parts, "TB_Back", m_hair, n_locks=11, span_deg=110.0, drop_z=-0.162, w_mid=0.042, thick=0.50)

    for sgn in (-1.0, 1.0):
        # Soft cheek-framing front side locks (cleanly in front of ears, clear of eyes)
        parts.append(build_ribbon_tube(
            f"TB_SideLock_{sgn}", m_hair,
            [
                (sgn * 0.212, -0.068, HEAD_Z + 0.145),
                (sgn * 0.258, -0.062, HEAD_Z + 0.045),
                (sgn * 0.254, -0.052, HEAD_Z - 0.060),
                (sgn * 0.222, -0.042, HEAD_Z - 0.142),
            ],
            [0.032, 0.036, 0.028, 0.011],
            [0.018, 0.022, 0.018, 0.008],
            n_seg=10,
        ))
        # Cute sky-blue ribbon bow anchoring top of each twin braid behind ear (angled slightly forward so clearly visible in front & 3/4!)
        bx, by, bz = sgn * 0.264, 0.048, HEAD_Z - 0.015
        add_bow(parts, f"TB_Bow_{sgn}", m_rib, m_rib, (bx, by, bz), rot_deg=(6.0, sgn * 14.0, sgn * -58.0), scale=1.18, with_tails=True, tail_len=0.098)

        # Chunky sculpted interlocking twin braided pigtails clearing shoulders cleanly
        braid_pts = [
            (sgn * 0.254, 0.055, HEAD_Z - 0.035),
            (sgn * 0.284, 0.064, HEAD_Z - 0.135),
            (sgn * 0.292, 0.072, HEAD_Z - 0.245),
            (sgn * 0.278, 0.080, HEAD_Z - 0.340),
        ]
        build_braid_chain(parts, f"TB_Braid_{sgn}", m_hair, braid_pts, [0.052, 0.048, 0.042, 0.034], n_beads_per_seg=7)
        # Gold end tie + plump tapered brush puff
        parts.append(gcw.add_prim("torus", f"TB_EndTie_{sgn}", m_gold, loc=(sgn * 0.278, 0.080, HEAD_Z - 0.348), major_radius=0.030, minor_radius=0.009, major_segments=16, minor_segments=8))
        parts.append(gcw.add_prim("sphere", f"TB_TipPuff_{sgn}", m_hair, loc=(sgn * 0.278, 0.082, HEAD_Z - 0.388), scale=(0.038, 0.035, 0.050), segments=12, ring_count=8))

    return export_standalone_hair_glb(parts, "hero_hair_twin_braids.glb", "HeroHair_TwinBraids", "HeroHair_TwinBraids_AO")


# ===========================================================================
# 2. hero_hair_kiki_bob.glb — Kiki Cozy Rounded Chin-Length Bob w/ Wispy Bangs & Ear-Tuck
# ===========================================================================
def build_kiki_bob():
    clear_scene()
    m_hair = make_hair_mat((0.17, 0.14, 0.17), roughness=0.44, coat=0.15)

    parts = [build_scalp_cap(m_hair, back_drop=0.140, scale_y=0.950)]
    # Wispy airy Kiki bangs with soft gaps cleanly above eyes & brows
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=11, span_deg=64.0, drop_center=0.055, drop_edge=0.038,
        part_gap=0.010, part_x_u=-0.12, sweep_x=0.012, alternating_lift=0.012,
        w_base=0.032, tip_r=0.010, thick_ratio=0.38, prefix="KB_Bang",
    ))

    # Cozy rounded bell-shaped bob curtains hugging all around sides & back, curling softly inward at chin!
    # Left side (+X) has full lush rounded bob curtain; Right side (-X) has Kiki's charming tucked-behind-ear curve!
    n_curt = 18
    for i in range(n_curt):
        u = (i / float(n_curt - 1)) * 2.0 - 1.0
        a = u * math.radians(112.0)
        sx, cy = math.sin(a), math.cos(a)
        is_tuck_side = (u < -0.68)  # right ear side (-X): gentle tucked-behind-ear curve!
        if is_tuck_side:
            pts = [
                (sx * 0.210, cy * 0.200 + 0.015, HEAD_Z + 0.175),
                (sx * 0.254, cy * 0.242 + 0.030, HEAD_Z + 0.095),
                (sx * 0.272, cy * 0.256 + 0.055, HEAD_Z - 0.005),
                (sx * 0.264, cy * 0.248 + 0.048, HEAD_Z - 0.110),
                (sx * 0.228, cy * 0.216 + 0.036, HEAD_Z - 0.188),
            ]
            w_rad = 0.046
        else:
            r_bulge = 0.290 if abs(u) > 0.55 else 0.284
            pts = [
                (sx * 0.208, cy * 0.198, HEAD_Z + 0.180),
                (sx * 0.258, cy * 0.248, HEAD_Z + 0.095),
                (sx * r_bulge, cy * (r_bulge * 0.955), HEAD_Z - 0.015),
                (sx * (r_bulge - 0.010), cy * ((r_bulge - 0.010) * 0.955), HEAD_Z - 0.125),
                (sx * 0.236, cy * 0.228, HEAD_Z - 0.192 - 0.008 * (i % 2)),
            ]
            w_rad = 0.052
        parts.append(build_ribbon_tube(
            f"KB_Bob_{i}", m_hair, pts,
            [w_rad * 0.72, w_rad * 0.94, w_rad, w_rad * 0.94, w_rad * 0.44],
            [w_rad * 0.38, w_rad * 0.50, w_rad * 0.54, w_rad * 0.52, w_rad * 0.30],
            n_seg=10,
        ))

    # Playful wispy cheek curl framing the left cheek (+X) and tucked ear-hug curl on right (-X)
    parts.append(build_ribbon_tube(
        "KB_CheekCurl_L", m_hair,
        [
            (0.215, -0.072, HEAD_Z + 0.135),
            (0.272, -0.072, HEAD_Z + 0.015),
            (0.264, -0.068, HEAD_Z - 0.105),
            (0.212, -0.068, HEAD_Z - 0.188),
        ],
        [0.034, 0.040, 0.036, 0.014], [0.020, 0.024, 0.022, 0.010], n_seg=10,
    ))
    # Subtle soft strand sweeping back over right ear top (classic tucked-behind-ear look!)
    parts.append(build_ribbon_tube(
        "KB_EarTuckStrand_R", m_hair,
        [
            (-0.185, -0.105, HEAD_Z + 0.138),
            (-0.246, -0.042, HEAD_Z + 0.075),
            (-0.268, 0.038, HEAD_Z + 0.022),
            (-0.258, 0.066, HEAD_Z - 0.095),
        ],
        [0.028, 0.030, 0.028, 0.018], [0.016, 0.018, 0.018, 0.012], n_seg=10,
    ))

    return export_standalone_hair_glb(parts, "hero_hair_kiki_bob.glb", "HeroHair_KikiBob", "HeroHair_KikiBob_AO")


# ===========================================================================
# 3. hero_hair_hime_long.glb — Kaguya Silky Long Princess Hime-Cut w/ Gold Hair-Tie
# ===========================================================================
def build_hime_long():
    clear_scene()
    m_hair = make_hair_mat((0.14, 0.12, 0.17), roughness=0.38, coat=0.22, spec=0.34)
    m_gold = make_acc_mat("Gold", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.80, coat=0.16)

    parts = [build_scalp_cap(m_hair, back_drop=0.148, scale_y=0.950)]
    # Crisp straight blunt hime-cut front bangs cleanly above brows
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=13, span_deg=62.0, drop_center=0.056, drop_edge=0.050,
        alternating_lift=0.002, w_base=0.036, tip_r=0.024, thick_ratio=0.34, prefix="HL_Bang",
    ))

    # Signature blunt straight cheek-framing princess hime side-locks (smoothly rounded from temple down to crisp level trim!)
    for sgn in (-1.0, 1.0):
        for layer, (x_off, y_off, w_l, z_bot) in enumerate([
            (0.0, 0.0, 0.044, -0.195),
            (0.012, 0.032, 0.042, -0.185),
        ]):
            parts.append(build_ribbon_tube(
                f"HL_HimeLock_{sgn}_{layer}", m_hair,
                [
                    (sgn * (0.192 + x_off * 0.4), -0.072 + y_off, HEAD_Z + 0.185),
                    (sgn * (0.248 + x_off * 0.7), -0.072 + y_off, HEAD_Z + 0.105),
                    (sgn * (0.268 + x_off), -0.068 + y_off, HEAD_Z + 0.010),
                    (sgn * (0.264 + x_off), -0.060 + y_off, HEAD_Z - 0.095),
                    (sgn * (0.246 + x_off), -0.054 + y_off, HEAD_Z + z_bot),
                ],
                [w_l * 0.68, w_l * 0.94, w_l, w_l * 0.96, w_l * 0.72],
                [w_l * 0.34, w_l * 0.42, w_l * 0.44, w_l * 0.42, w_l * 0.30],
                n_seg=10,
            ))

    # Silky long flowing back princess curtain sweeping smoothly & continuously behind shoulders (ZERO kink, ZERO torso clip!)
    n_back = 15
    for bi in range(n_back):
        u = (bi / float(n_back - 1)) * 2.0 - 1.0
        a = u * math.radians(96.0)
        sx, cy = math.sin(a), math.cos(a)
        x_crown = sx * 0.210
        x_mid = sx * 0.258
        x_sh = sx * 0.252
        x_tie = sx * 0.168
        x_end = sx * 0.222
        y_crown = cy * 0.200
        y_mid = cy * 0.248 + 0.008
        y_sh = max(0.185, cy * 0.258 + 0.025)
        y_tie = 0.264 + cy * 0.036
        y_end = 0.292 + cy * 0.044
        z_end = HEAD_Z - 0.56 - (1.0 - abs(u)) * 0.045
        parts.append(build_ribbon_tube(
            f"HL_Curtain_{bi}", m_hair,
            [
                (x_crown, y_crown, HEAD_Z + 0.175),
                (x_mid, y_mid, HEAD_Z + 0.065),
                (x_sh, y_sh, HEAD_Z - 0.075),
                (x_tie * 1.15, y_tie - 0.010, HEAD_Z - 0.220),
                (x_tie, y_tie, HEAD_Z - 0.345),
                (x_end, y_end, z_end),
            ],
            [0.038, 0.050, 0.052, 0.046, 0.042, 0.034],
            [0.020, 0.026, 0.028, 0.026, 0.024, 0.014],
            n_seg=10,
        ))

    # Elegant Kaguya gold hair-tie band & twin hanging gold cord tassels gathering the long back curtain!
    ty, tz = 0.278, HEAD_Z - 0.345
    parts.append(gcw.add_prim(
        "torus", "HL_GoldTieBand", m_gold,
        loc=(0.0, ty, tz), rot_deg=(10.0, 0.0, 0.0),
        scale=(1.55, 0.55, 1.0), major_radius=0.115, minor_radius=0.015,
        major_segments=28, minor_segments=10,
    ))
    parts.append(gcw.add_prim(
        "sphere", "HL_GoldTieClasp", m_gold,
        loc=(0.0, ty + 0.062, tz), scale=(0.042, 0.022, 0.032), segments=14, ring_count=8,
    ))
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"HL_GoldCord_{sgn}", m_gold,
            [
                (sgn * 0.016, ty + 0.064, tz - 0.010),
                (sgn * 0.048, ty + 0.076, tz - 0.082),
                (sgn * 0.062, ty + 0.088, tz - 0.158),
            ],
            [0.010, 0.010, 0.008], [0.008, 0.008, 0.007], n_seg=8,
        ))
        parts.append(gcw.add_prim(
            "cone", f"HL_GoldTassel_{sgn}", m_gold,
            loc=(sgn * 0.064, ty + 0.090, tz - 0.175),
            radius1=0.018, radius2=0.006, depth=0.042, vertices=10,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_hime_long.glb", "HeroHair_HimeLong", "HeroHair_HimeLong_AO")


# ===========================================================================
# 4. hero_hair_high_ponytail.glb — Chihiro Lively High Swish Ponytail w/ Crimson Scrunchie
# ===========================================================================
def build_high_ponytail():
    clear_scene()
    m_hair = make_hair_mat((0.36, 0.22, 0.14), roughness=0.46, coat=0.12)
    m_rib = make_acc_mat("Ribbon", (0.86, 0.18, 0.22), roughness=0.52, coat=0.06)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.948)]
    # Soft parted Chihiro front bangs
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=11, span_deg=64.0, drop_center=0.056, drop_edge=0.036,
        part_gap=0.018, part_x_u=0.08, sweep_x=-0.010, alternating_lift=0.010,
        w_base=0.034, tip_r=0.010, thick_ratio=0.38, prefix="HP_Bang",
    ))

    # Dainty ear-framing temple wisps + sleek swept-up hairline ridges feeding into the high ponytail
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"HP_TempleWisp_{sgn}", m_hair,
            [
                (sgn * 0.205, -0.072, HEAD_Z + 0.130),
                (sgn * 0.246, -0.066, HEAD_Z + 0.030),
                (sgn * 0.236, -0.054, HEAD_Z - 0.065),
                (sgn * 0.204, -0.042, HEAD_Z - 0.125),
            ],
            [0.026, 0.028, 0.022, 0.008], [0.014, 0.016, 0.014, 0.006], n_seg=10,
        ))
        # Swept-back side ridge pulling smoothly up toward the scrunchie (hugs scalp cleanly with zero rear nub!)
        parts.append(build_ribbon_tube(
            f"HP_SweepRidge_{sgn}", m_hair,
            [
                (sgn * 0.232, -0.015, HEAD_Z + 0.065),
                (sgn * 0.205, 0.148, HEAD_Z + 0.108),
                (sgn * 0.052, 0.232, HEAD_Z + 0.135),
            ],
            [0.032, 0.034, 0.026], [0.014, 0.016, 0.014], n_seg=8,
        ))

    # Clean nape locks swept UP smoothly toward scrunchie
    for bi in range(7):
        u = (bi / 6.0) * 2.0 - 1.0
        a = u * math.radians(68.0)
        parts.append(build_ribbon_tube(
            f"HP_NapeUp_{bi}", m_hair,
            [
                (math.sin(a) * 0.220, math.cos(a) * 0.214, HEAD_Z - 0.142),
                (math.sin(a) * 0.180, math.cos(a) * 0.236, HEAD_Z - 0.010),
                (math.sin(a) * 0.055, 0.234, HEAD_Z + 0.125),
            ],
            [0.038, 0.040, 0.026], [0.015, 0.016, 0.014], n_seg=8,
        ))

    # Plump ruffled crimson cloth scrunchie (HairAcc_Ribbon) at high rear crown (vividly visible from 3/4 & Back, clear of headgear!)
    sx_c, sy_c, sz_c = 0.0, 0.242, HEAD_Z + 0.138
    parts.append(gcw.add_prim(
        "torus", "HP_ScrunchieCore", m_rib,
        loc=(sx_c, sy_c, sz_c), rot_deg=(54.0, 0.0, 0.0),
        major_radius=0.068, minor_radius=0.030, major_segments=22, minor_segments=10,
    ))
    # Sculpted ruffled cloth pleats around scrunchie ring!
    rmat_sc = Euler((math.radians(54.0), 0.0, 0.0), "XYZ").to_matrix()
    for ri in range(10):
        ra = ri * math.tau / 10.0
        p_ruff = Vector((sx_c, sy_c, sz_c)) + rmat_sc @ Vector((math.cos(ra) * 0.074, math.sin(ra) * 0.074, 0.0))
        parts.append(gcw.add_prim(
            "sphere", f"HP_ScrunchieRuff_{ri}", m_rib,
            loc=p_ruff, scale=(0.034, 0.034, 0.030), segments=10, ring_count=6,
        ))

    # Lively Chihiro high swishing ponytail arcing cleanly OUT of the scrunchie!
    parts.append(build_ribbon_tube(
        "HP_PonyCore", m_hair,
        [
            (0.000, 0.252, HEAD_Z + 0.145),
            (0.010, 0.330, HEAD_Z + 0.168),
            (0.026, 0.398, HEAD_Z + 0.065),
            (0.040, 0.405, HEAD_Z - 0.088),
            (0.056, 0.378, HEAD_Z - 0.230),
            (0.078, 0.352, HEAD_Z - 0.325),
        ],
        [0.044, 0.080, 0.092, 0.078, 0.054, 0.016],
        [0.042, 0.072, 0.082, 0.070, 0.048, 0.014],
        n_seg=14,
    ))
    # 6 Layered dynamic sweeping outer ponytail locks for crisp Studio Ghibli volume & silhouette!
    swish_specs = [
        (-0.042, 0.014, -0.055, -0.285, 0.052),
        (0.046, 0.016, 0.092, -0.315, 0.052),
        (-0.024, 0.040, -0.010, -0.348, 0.050),
        (0.026, 0.042, 0.108, -0.355, 0.048),
        (-0.058, -0.008, -0.078, -0.215, 0.042),
        (0.062, -0.006, 0.118, -0.235, 0.042),
    ]
    for li, (ox, oy, end_x, end_z, rw) in enumerate(swish_specs):
        parts.append(build_ribbon_tube(
            f"HP_PonyLock_{li}", m_hair,
            [
                (ox * 0.40, 0.264, HEAD_Z + 0.150),
                (ox * 1.15, 0.352 + oy, HEAD_Z + 0.178),
                (ox * 1.35 + 0.02, 0.438 + oy, HEAD_Z + 0.055),
                (end_x * 0.85, 0.432 + oy, HEAD_Z + end_z * 0.52),
                (end_x, 0.388 + oy * 0.5, HEAD_Z + end_z),
            ],
            [rw * 0.62, rw, rw * 1.05, rw * 0.78, 0.012],
            [rw * 0.44, rw * 0.65, rw * 0.68, rw * 0.50, 0.010],
            n_seg=10,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_high_ponytail.glb", "HeroHair_HighPonytail", "HeroHair_HighPonytail_AO")


# ===========================================================================
# 5. hero_hair_fluffy_twintails.glb — Voluminous Puffy High Twintails w/ Golden Star Ribbons
# ===========================================================================
def build_fluffy_twintails():
    clear_scene()
    m_hair = make_hair_mat((0.88, 0.60, 0.34), roughness=0.48, coat=0.10)
    m_rib = make_acc_mat("Ribbon", (0.92, 0.34, 0.52), roughness=0.46, coat=0.10)
    m_gold = make_acc_mat("Gold", (0.98, 0.80, 0.26), roughness=0.22, metallic=0.80, coat=0.16)

    parts = [build_scalp_cap(m_hair, back_drop=0.146, scale_y=0.945)]
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=13, span_deg=68.0, drop_center=0.050, drop_edge=0.032,
        alternating_lift=0.009, w_base=0.036, tip_r=0.013, thick_ratio=0.42, prefix="FT_Bang",
    ))
    add_back_nape_curtain(parts, "FT_Back", m_hair, n_locks=11, span_deg=110.0, drop_z=-0.158, w_mid=0.042, thick=0.52)

    for sgn in (-1.0, 1.0):
        # Cute wispy curved cheek tendrils framing cheeks
        parts.append(build_ribbon_tube(
            f"FT_CheekWisp_{sgn}", m_hair,
            [
                (sgn * 0.210, -0.070, HEAD_Z + 0.142),
                (sgn * 0.258, -0.064, HEAD_Z + 0.035),
                (sgn * 0.252, -0.056, HEAD_Z - 0.070),
                (sgn * 0.220, -0.048, HEAD_Z - 0.150),
            ],
            [0.030, 0.034, 0.026, 0.010], [0.016, 0.020, 0.016, 0.008], n_seg=10,
        ))

        # High side anchor point (clear of crown headgear socket at center top!)
        ax, ay, az = sgn * 0.225, 0.068, HEAD_Z + 0.125

        # Berry-pink ribbon bow + gleaming front-facing 5-pointed golden star pin at each twintail base!
        add_bow(parts, f"FT_Bow_{sgn}", m_rib, m_rib, (ax + sgn * 0.008, ay - 0.032, az + 0.028), rot_deg=(-8.0, sgn * 16.0, sgn * -28.0), scale=1.18, with_tails=True, tail_len=0.095)
        parts.append(gcw.add_star(
            f"FT_GoldStar_{sgn}", m_gold,
            (ax + sgn * 0.008, ay - 0.066, az + 0.032),
            r_out=0.044, r_in=0.019, depth=0.020,
            rot_deg=(-6.0, sgn * 8.0, sgn * -14.0),
        ))

        # Sculpted fluffy multi-strand puffy twintail (graceful fountain arc breaking into wispy curled anime tips!)
        core_pts, core_rxs, core_rys = [], [], []
        for si in range(10):
            t = si / 9.0
            arc_x = 0.225 + 0.165 * math.sin(t * math.pi * 0.72) + 0.022 * (t ** 2.0)
            arc_y = 0.068 + 0.058 * math.sin(t * math.pi * 0.65)
            arc_z = HEAD_Z + 0.125 + 0.038 * math.sin(t * math.pi) * (1.0 - t) - 0.485 * (t ** 1.15)
            core_pts.append((sgn * arc_x, arc_y, arc_z))
            # Plump fluffy upper-mid puff tapering smoothly into a lively curled point!
            rad = 0.042 + 0.056 * math.sin(t * math.pi * 0.86) * (1.0 - 0.45 * t)
            if si == 9:
                rad = 0.010
            core_rxs.append(rad)
            core_rys.append(rad * 0.86)
        parts.append(build_ribbon_tube(f"FT_TailCore_{sgn}", m_hair, core_pts, core_rxs, core_rys, n_seg=14))

        # 6 Sculpted wispy outer fluffy curl locks fanning out with distinct playful Ghibli tips!
        for ci, (ph_c, out_x, out_y, z_frac, tip_flare, rw) in enumerate([
            (0.0, 0.048, -0.034, 0.78, 0.038, 0.046),
            (1.1, 0.054, 0.028, 0.88, 0.044, 0.048),
            (2.2, -0.026, 0.044, 0.92, -0.024, 0.044),
            (3.3, 0.024, -0.046, 0.84, 0.026, 0.042),
            (4.4, 0.036, 0.012, 1.06, 0.032, 0.044),
            (5.4, -0.018, -0.022, 0.98, -0.018, 0.040),
        ]):
            c_pts, c_rx, c_ry = [], [], []
            for si in range(9):
                t = si / 8.0
                tt = min(1.0, t * z_frac)
                bx = 0.225 + 0.165 * math.sin(tt * math.pi * 0.72) + 0.022 * (tt ** 2.0)
                by = 0.068 + 0.058 * math.sin(tt * math.pi * 0.65)
                bz = HEAD_Z + 0.125 + 0.038 * math.sin(tt * math.pi) * (1.0 - tt) - 0.485 * (tt ** 1.15)
                sw_env = math.sin(t * math.pi * 0.85)
                cx = bx + out_x * sw_env + tip_flare * (t ** 2.2) + 0.016 * math.cos(t * 4.8 + ph_c) * sw_env
                cy = by + out_y * sw_env + 0.016 * math.sin(t * 4.8 + ph_c) * sw_env
                c_pts.append((sgn * cx, cy, bz))
                r_c = rw * (0.50 + 0.56 * math.sin(t * math.pi * 0.82)) * (1.0 - 0.35 * (t ** 2)) if si < 8 else 0.008
                c_rx.append(r_c)
                c_ry.append(r_c * 0.72)
            parts.append(build_ribbon_tube(f"FT_FluffCurl_{sgn}_{ci}", m_hair, c_pts, c_rx, c_ry, n_seg=10))

    return export_standalone_hair_glb(parts, "hero_hair_fluffy_twintails.glb", "HeroHair_FluffyTwintails", "HeroHair_FluffyTwintails_AO")


# ===========================================================================
# 6. hero_hair_space_buns.glb — Cozy Double Space Buns w/ Pearl Pins & Curved Side Locks
# ===========================================================================
def build_space_buns():
    clear_scene()
    m_hair = make_hair_mat((0.30, 0.19, 0.14), roughness=0.45, coat=0.14)
    m_pearl = make_acc_mat("Pearl", (0.98, 0.96, 0.91), roughness=0.18, metallic=0.04, coat=0.48)
    m_gold = make_acc_mat("Gold", (0.96, 0.78, 0.28), roughness=0.22, metallic=0.78, coat=0.16)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.946)]
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=11, span_deg=64.0, drop_center=0.054, drop_edge=0.036,
        part_gap=0.012, part_x_u=0.0, alternating_lift=0.010,
        w_base=0.034, tip_r=0.011, thick_ratio=0.40, prefix="SB_Bang",
    ))
    add_back_nape_curtain(parts, "SB_Back", m_hair, n_locks=11, span_deg=110.0, drop_z=-0.155, w_mid=0.042, thick=0.50)

    for sgn in (-1.0, 1.0):
        # Playful S-curved cheek-framing side locks (cleanly in front of ears & cheeks)
        parts.append(build_ribbon_tube(
            f"SB_SideLockA_{sgn}", m_hair,
            [
                (sgn * 0.210, -0.072, HEAD_Z + 0.140),
                (sgn * 0.264, -0.068, HEAD_Z + 0.035),
                (sgn * 0.252, -0.060, HEAD_Z - 0.065),
                (sgn * 0.270, -0.055, HEAD_Z - 0.140),
                (sgn * 0.236, -0.048, HEAD_Z - 0.188),
            ],
            [0.032, 0.038, 0.034, 0.026, 0.011],
            [0.018, 0.024, 0.022, 0.018, 0.008],
            n_seg=10,
        ))
        parts.append(build_ribbon_tube(
            f"SB_SideLockB_{sgn}", m_hair,
            [
                (sgn * 0.228, -0.030, HEAD_Z + 0.115),
                (sgn * 0.274, -0.018, HEAD_Z + 0.005),
                (sgn * 0.256, 0.002, HEAD_Z - 0.110),
            ],
            [0.026, 0.030, 0.012], [0.016, 0.018, 0.008], n_seg=8,
        ))

        # Cozy sculpted swirled space bun positioned on upper-outer crown (wide enough so crowns fit right between!)
        bx, by, bz = sgn * 0.224, 0.048, HEAD_Z + 0.182
        parts.append(gcw.add_prim(
            "sphere", f"SB_BunCore_{sgn}", m_hair,
            loc=(bx, by, bz), scale=(0.094, 0.090, 0.088), segments=18, ring_count=12,
        ))
        # Layered sculpted spiral hair coils wrapping each bun so it reads as genuine coiled hair!
        tilt = Euler((math.radians(-10.0), math.radians(sgn * 44.0), 0.0), "XYZ").to_matrix()
        ctr = Vector((bx, by, bz))
        for ci, (r_maj, r_min, dz_l) in enumerate([(0.080, 0.026, -0.024), (0.066, 0.025, 0.022), (0.038, 0.022, 0.056)]):
            coil_pts = []
            for k in range(15):
                ca = k * math.tau / 14.0 + ci * 0.8
                coil_pts.append(ctr + tilt @ Vector((math.cos(ca) * r_maj, math.sin(ca) * r_maj, dz_l + 0.008 * math.sin(ca * 2.0))))
            parts.append(build_ribbon_tube(
                f"SB_BunCoil_{sgn}_{ci}", m_hair, coil_pts,
                [r_min] * len(coil_pts), [r_min * 0.85] * len(coil_pts), n_seg=8,
            ))

        # Delicate gold bun ring collar + bright forward-facing lustrous pearl hairpins!
        parts.append(gcw.add_prim(
            "torus", f"SB_GoldRing_{sgn}", m_gold,
            loc=ctr + tilt @ Vector((0, 0, -0.050)),
            rot_deg=(-10.0, sgn * 44.0, 0.0),
            major_radius=0.082, minor_radius=0.013, major_segments=20, minor_segments=8,
        ))
        for pi, (ang_d, rad_p, r_prl) in enumerate([(-62, 0.094, 0.020), (-92, 0.096, 0.024), (-122, 0.094, 0.019)]):
            pa = math.radians(ang_d if sgn > 0 else (180.0 - ang_d))
            p_loc = ctr + tilt @ Vector((math.cos(pa) * rad_p, math.sin(pa) * rad_p, -0.036))
            parts.append(gcw.add_prim(
                "sphere", f"SB_Pearl_{sgn}_{pi}", m_pearl,
                loc=p_loc, radius=r_prl, segments=12, ring_count=8,
            ))

    return export_standalone_hair_glb(parts, "hero_hair_space_buns.glb", "HeroHair_SpaceBuns", "HeroHair_SpaceBuns_AO")


# ===========================================================================
# 7. hero_hair_side_braid.glb — Sophie Gentle Long Over-One-Shoulder Side Braid w/ Ribbon Bow
# ===========================================================================
def build_side_braid():
    clear_scene()
    m_hair = make_hair_mat((0.48, 0.34, 0.24), roughness=0.47, coat=0.11)
    m_rib = make_acc_mat("Ribbon", (0.78, 0.30, 0.42), roughness=0.48, coat=0.08)
    m_gold = make_acc_mat("Gold", (0.96, 0.78, 0.28), roughness=0.24, metallic=0.76)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.946, center_part_dip=0.008, part_x=-0.055)]
    # Gentle romantic Sophie side-swept bangs sweeping gracefully from right-of-center to left
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=11, span_deg=66.0, drop_center=0.056, drop_edge=0.036,
        part_gap=0.016, part_x_u=-0.22, sweep_x=0.022, alternating_lift=0.008,
        w_base=0.035, tip_r=0.011, thick_ratio=0.38, prefix="SO_Bang",
    ))

    # Soft cheek-framing front tendrils on both sides
    for sgn, z_end in ((-1.0, -0.145), (1.0, -0.155)):
        parts.append(build_ribbon_tube(
            f"SO_SideWisp_{sgn}", m_hair,
            [
                (sgn * 0.210, -0.072, HEAD_Z + 0.140),
                (sgn * 0.258, -0.066, HEAD_Z + 0.035),
                (sgn * 0.248, -0.056, HEAD_Z - 0.065),
                (sgn * 0.218, -0.048, HEAD_Z + z_end),
            ],
            [0.030, 0.034, 0.026, 0.010], [0.016, 0.020, 0.016, 0.008], n_seg=10,
        ))

    # Smooth back hair sweeping gracefully diagonally toward Hero's LEFT nape (+X) where the braid forms!
    for bi in range(10):
        u = (bi / 9.0) * 2.0 - 1.0
        a = u * math.radians(102.0)
        sx, cy = math.sin(a), math.cos(a)
        p0 = (sx * 0.245, cy * 0.236, HEAD_Z + 0.070)
        p1 = (sx * 0.220 + 0.075, cy * 0.238 + 0.015, HEAD_Z - 0.045)
        p2 = (0.218 + (u * 0.035), 0.095 + (1.0 - abs(u)) * 0.035, HEAD_Z - 0.125)
        parts.append(build_ribbon_tube(
            f"SO_SweepBack_{bi}", m_hair, [p0, p1, p2],
            [0.044, 0.046, 0.034], [0.024, 0.026, 0.020], n_seg=10,
        ))

    # Sophie's signature gentle long over-LEFT-shoulder (+X) side braid!
    # Carefully sculpted to curve around left neck/shoulder (+X=0.255) and drape cleanly IN FRONT OF
    # left chest/bodice (y <= -0.195..-0.225, x = +0.165..+0.215) so ZERO torso/collar/arm clipping!
    braid_pts = [
        (0.228, 0.088, HEAD_Z - 0.115),   # behind left ear / nape gather
        (0.264, -0.015, HEAD_Z - 0.168),  # sweeping smoothly around left neck/shoulder
        (0.248, -0.135, HEAD_Z - 0.222),  # clearing clavicle/epaulette cleanly
        (0.205, -0.205, HEAD_Z - 0.295),  # draping in front of upper chest
        (0.178, -0.222, HEAD_Z - 0.378),  # mid chest (well clear of bodice y=-0.18!)
        (0.168, -0.225, HEAD_Z - 0.455),  # lower chest braid tie
    ]
    braid_rads = [0.056, 0.054, 0.050, 0.046, 0.042, 0.034]
    build_braid_chain(parts, "SO_SideBraid", m_hair, braid_pts, braid_rads, n_beads_per_seg=10)

    # Soft rose-crimson ribbon bow (HairAcc_Ribbon) & gold clasp tying the lower braid + soft tapered brush tip!
    tx, ty, tz = 0.168, -0.225, HEAD_Z - 0.462
    parts.append(gcw.add_prim("torus", "SO_EndTie", m_gold, loc=(tx, ty, tz), major_radius=0.030, minor_radius=0.008, major_segments=16, minor_segments=8))
    add_bow(parts, "SO_BraidBow", m_rib, m_rib, (tx, ty - 0.026, tz), rot_deg=(0.0, 0.0, 12.0), scale=0.95, with_tails=True, tail_len=0.085)
    parts.append(build_ribbon_tube(
        "SO_BraidTip", m_hair,
        [
            (tx, ty, tz - 0.005),
            (tx - 0.004, ty - 0.004, tz - 0.048),
            (tx - 0.008, ty - 0.002, tz - 0.095),
        ],
        [0.034, 0.040, 0.010], [0.030, 0.034, 0.009], n_seg=10,
    ))

    return export_standalone_hair_glb(parts, "hero_hair_side_braid.glb", "HeroHair_SideBraid", "HeroHair_SideBraid_AO")


# ===========================================================================
# 8. hero_hair_princess_waves.glb — Marnie Lush Layered Wavy Princess Hair w/ Gold Barrette
# ===========================================================================
def build_princess_waves():
    clear_scene()
    m_hair = make_hair_mat((0.92, 0.76, 0.38), roughness=0.45, coat=0.14)
    m_gold = make_acc_mat("Gold", (0.98, 0.80, 0.28), roughness=0.22, metallic=0.80, coat=0.16)
    m_pearl = make_acc_mat("Pearl", (0.99, 0.97, 0.92), roughness=0.18, coat=0.46)

    parts = [build_scalp_cap(m_hair, back_drop=0.148, scale_y=0.950, center_part_dip=0.009, part_x=-0.060)]
    # Soft side-parted romantic Marnie curtain bangs
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=12, span_deg=68.0, drop_center=0.056, drop_edge=0.034,
        part_gap=0.022, part_x_u=-0.24, sweep_x=0.018, alternating_lift=0.009,
        w_base=0.036, tip_r=0.011, thick_ratio=0.40, prefix="PW_Bang",
    ))

    # Lush layered wavy princess hair wrapping cheeks, sides & flowing mid-back curtain (cohesive soft curled waves, zero gaps!)
    n_waves = 17
    for wi in range(n_waves):
        u = (wi / float(n_waves - 1)) * 2.0 - 1.0
        a = u * math.radians(110.0)
        sx, cy = math.sin(a), math.cos(a)
        phase = wi * 0.95
        is_side = abs(u) > 0.74
        z_bot = HEAD_Z - (0.31 if is_side else 0.43) - 0.020 * (wi % 2)
        y_clear = 0.048 if not is_side else 0.012
        pts = []
        rxs = []
        rys = []
        for s_i in range(7):
            t = s_i / 6.0
            z = (HEAD_Z + 0.165) * (1.0 - t) + z_bot * t
            wave_r = 0.024 * math.sin(t * math.pi * 2.3 + phase) * (0.25 + 0.75 * t)
            wave_lat = 0.018 * math.cos(t * math.pi * 2.1 + phase) * t
            base_r = 0.218 + 0.068 * math.sin(t * math.pi * 0.78) + wave_r
            px = sx * base_r + cy * wave_lat
            py = cy * (base_r * 0.96) + y_clear * (t ** 0.85) - sx * wave_lat * 0.35
            if not is_side and z < HEAD_Z - 0.08:
                py = max(py, 0.228 + 0.056 * t)
            pts.append((px, py, z))
            w = 0.056 * (0.76 + 0.32 * math.sin(t * math.pi * 0.85) - 0.34 * (t ** 2.4))
            rxs.append(max(0.022, w))
            rys.append(max(0.014, w * 0.60))
        parts.append(build_ribbon_tube(f"PW_Wave_{wi}", m_hair, pts, rxs, rys, n_seg=10))

    # Soft extra curled front-cheek locks framing face gently
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"PW_FaceCurl_{sgn}", m_hair,
            [
                (sgn * 0.214, -0.072, HEAD_Z + 0.135),
                (sgn * 0.274, -0.068, HEAD_Z + 0.020),
                (sgn * 0.285, -0.056, HEAD_Z - 0.095),
                (sgn * 0.262, -0.048, HEAD_Z - 0.195),
                (sgn * 0.280, -0.042, HEAD_Z - 0.258),
            ],
            [0.034, 0.042, 0.042, 0.034, 0.014],
            [0.022, 0.028, 0.028, 0.022, 0.010],
            n_seg=10,
        ))

    # Dainty gold side barrette w/ twin mini pearls clipped proudly on right temple!
    bx, by, bz = -0.196, -0.166, HEAD_Z + 0.104
    rot_b = (-8.0, -14.0, -38.0)
    parts.append(gcw.add_prim("cube", "PW_BarretteBar", m_gold, loc=(bx, by, bz), rot_deg=rot_b, scale=(0.076, 0.016, 0.022), bevel=0.005))
    rmat_b = Euler(tuple(math.radians(a) for a in rot_b), "XYZ").to_matrix()
    for dx_p, r_p in ((-0.024, 0.011), (0.0, 0.014), (0.024, 0.011)):
        parts.append(gcw.add_prim(
            "sphere", f"PW_BarrettePearl_{dx_p}", m_pearl,
            loc=Vector((bx, by, bz)) + rmat_b @ Vector((dx_p, -0.009, 0.0)),
            radius=r_p, segments=10, ring_count=6,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_princess_waves.glb", "HeroHair_PrincessWaves", "HeroHair_PrincessWaves_AO")


# ===========================================================================
# 9. hero_hair_howl_breeze.glb — Howl Iconic Silky Center-Parted Chin-Length Layered Curtains
# ===========================================================================
def build_howl_breeze():
    clear_scene()
    m_hair = make_hair_mat((0.94, 0.78, 0.36), roughness=0.40, coat=0.18, spec=0.32)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.948, center_part_dip=0.014, part_x=0.0)]

    # Iconic Howl silky center-parted sweeping curtain bangs (open handsome V-window clearing eyes & brows!)
    for sgn in (-1.0, 1.0):
        curtain_specs = [
            # (x_root, x_mid, x_tip, y_mid, z_tip, w_mid)
            (0.025, 0.125, 0.195, -0.228, 0.022, 0.036),
            (0.048, 0.170, 0.242, -0.200, -0.032, 0.040),
            (0.088, 0.218, 0.268, -0.155, -0.095, 0.042),
            (0.138, 0.252, 0.278, -0.095, -0.158, 0.044),
        ]
        for ci, (xr, xm, xt, ym, zt, wm) in enumerate(curtain_specs):
            breeze = 0.016  # subtle gentle wind kiss sweeping softly to +X
            parts.append(build_ribbon_tube(
                f"HB_Curtain_{sgn}_{ci}", m_hair,
                [
                    (sgn * xr, -0.125 + ci * 0.018, HEAD_Z + 0.232 - ci * 0.006),
                    (sgn * xm + breeze * 0.3, ym, HEAD_Z + 0.148 - ci * 0.010),
                    (sgn * (xt * 0.98) + breeze * 0.7, ym + 0.025, HEAD_Z + (0.12 + zt) * 0.5),
                    (sgn * xt + breeze, ym + 0.048, HEAD_Z + zt),
                ],
                [wm * 0.75, wm, wm * 0.90, 0.011],
                [wm * 0.36, wm * 0.44, wm * 0.42, 0.008],
                n_seg=10,
            ))

    # Chin-length layered feathered curtains wrapping smoothly around sides & back with romantic wind-tapered tips!
    n_back = 16
    for bi in range(n_back):
        u = (bi / float(n_back - 1)) * 2.0 - 1.0
        a = u * math.radians(108.0)
        sx, cy = math.sin(a), math.cos(a)
        breeze_x = 0.020 * (0.4 + 0.6 * abs(u))
        r_mid = 0.278 + 0.010 * (bi % 2)
        z_tip = HEAD_Z - 0.195 - 0.025 * (1.0 - abs(u)) - 0.014 * (bi % 2)
        parts.append(build_ribbon_tube(
            f"HB_Layer_{bi}", m_hair,
            [
                (sx * 0.212, cy * 0.204, HEAD_Z + 0.175),
                (sx * 0.262, cy * 0.252, HEAD_Z + 0.075),
                (sx * r_mid + breeze_x * 0.4, cy * (r_mid * 0.955), HEAD_Z - 0.030),
                (sx * (r_mid + 0.010) + breeze_x * 0.85, cy * ((r_mid + 0.012) * 0.955), HEAD_Z - 0.125),
                (sx * (r_mid - 0.008) + breeze_x * 1.15, cy * (r_mid * 0.955) + 0.020, z_tip),
            ],
            [0.040, 0.052, 0.054, 0.046, 0.013],
            [0.020, 0.026, 0.028, 0.024, 0.009],
            n_seg=10,
        ))
    # Silky upper crown feathered accent sweeps framing the center part
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"HB_CrownSweep_{sgn}", m_hair,
            [
                (sgn * 0.024, -0.055, HEAD_Z + 0.242),
                (sgn * 0.125, 0.005, HEAD_Z + 0.235),
                (sgn * 0.222, 0.075, HEAD_Z + 0.145),
            ],
            [0.032, 0.040, 0.018], [0.016, 0.020, 0.012], n_seg=8,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_howl_breeze.glb", "HeroHair_HowlBreeze", "HeroHair_HowlBreeze_AO")


# ===========================================================================
# 10. hero_hair_haku_bob.glb — Haku Sleek Geometric River-Spirit Short Bob w/ Tapered Nape
# ===========================================================================
def build_haku_bob():
    clear_scene()
    m_hair = make_hair_mat((0.14, 0.18, 0.20), roughness=0.40, coat=0.18, spec=0.30)

    parts = [build_scalp_cap(m_hair, back_drop=0.148, scale_y=0.946, center_part_dip=0.006, part_x=0.020)]
    # Crisp geometric Haku parted bangs with sharp tapered tips cleanly above eyes/brows
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=12, span_deg=64.0, drop_center=0.052, drop_edge=0.040,
        part_gap=0.018, part_x_u=0.10, sweep_x=0.0, alternating_lift=0.006,
        w_base=0.036, tip_r=0.010, thick_ratio=0.34, prefix="HK_Bang",
    ))

    # Sleek precision-cut geometric straight jaw-skimming bob shelf wrapping sides & back!
    n_bob = 16
    for bi in range(n_bob):
        u = (bi / float(n_bob - 1)) * 2.0 - 1.0
        a = u * math.radians(112.0)
        sx, cy = math.sin(a), math.cos(a)
        z_bot = HEAD_Z - (0.115 + 0.046 * (abs(u) ** 1.4))
        r_mid = 0.274 if abs(u) > 0.6 else 0.270
        parts.append(build_ribbon_tube(
            f"HK_BobShelf_{bi}", m_hair,
            [
                (sx * 0.208, cy * 0.200, HEAD_Z + 0.180),
                (sx * 0.256, cy * 0.246, HEAD_Z + 0.095),
                (sx * r_mid, cy * (r_mid * 0.955), HEAD_Z - 0.005),
                (sx * (r_mid - 0.006), cy * ((r_mid - 0.006) * 0.955), z_bot + 0.032),
                (sx * (r_mid - 0.016), cy * ((r_mid - 0.016) * 0.955), z_bot),
            ],
            [0.038, 0.048, 0.050, 0.048, 0.022],
            [0.018, 0.022, 0.024, 0.022, 0.012],
            n_seg=10,
        ))

    # Sleek crisp cheek-framing geometric points (covering ears cleanly at |x|=0.270)
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"HK_CheekBlade_{sgn}", m_hair,
            [
                (sgn * 0.214, -0.072, HEAD_Z + 0.145),
                (sgn * 0.270, -0.070, HEAD_Z + 0.025),
                (sgn * 0.264, -0.068, HEAD_Z - 0.088),
                (sgn * 0.232, -0.064, HEAD_Z - 0.162),
            ],
            [0.034, 0.040, 0.036, 0.010], [0.016, 0.020, 0.018, 0.006], n_seg=10,
        ))

    # Clean tapered river-spirit nape undercut hugging lower rear skull beneath the bob shelf!
    for ni in range(7):
        u = (ni / 6.0) * 2.0 - 1.0
        a = u * math.radians(68.0)
        sx, cy = math.sin(a), math.cos(a)
        parts.append(build_ribbon_tube(
            f"HK_TaperNape_{ni}", m_hair,
            [
                (sx * 0.232, cy * 0.222, HEAD_Z - 0.085),
                (sx * 0.205, cy * 0.198, HEAD_Z - 0.148),
                (sx * 0.168, cy * 0.165, HEAD_Z - 0.188),
            ],
            [0.038, 0.032, 0.010], [0.018, 0.016, 0.008], n_seg=8,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_haku_bob.glb", "HeroHair_HakuBob", "HeroHair_HakuBob_AO")


# ===========================================================================
# 11. hero_hair_pazu_short.glb — Pazu Playful Tousled Short Sky-Adventurer Hair
# ===========================================================================
def build_pazu_short():
    clear_scene()
    m_hair = make_hair_mat((0.40, 0.25, 0.15), roughness=0.50, coat=0.08)

    parts = [build_scalp_cap(m_hair, back_drop=0.142, scale_y=0.946)]
    # Playful tousled asymmetric boyish bangs with bright brow clearance
    parts.extend(build_standard_bangs(
        m_hair, n_bangs=11, span_deg=66.0, drop_center=0.056, drop_edge=0.038,
        sweep_x=0.018, alternating_lift=0.014,
        w_base=0.034, tip_r=0.010, thick_ratio=0.42, prefix="PZ_Bang",
    ))

    # Crisp short adventurer sideburns framing temples cleanly in front of ears
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"PZ_Sideburn_{sgn}", m_hair,
            [
                (sgn * 0.206, -0.068, HEAD_Z + 0.135),
                (sgn * 0.250, -0.062, HEAD_Z + 0.045),
                (sgn * 0.228, -0.054, HEAD_Z - 0.045),
                (sgn * 0.196, -0.046, HEAD_Z - 0.095),
            ],
            [0.030, 0.034, 0.024, 0.009], [0.018, 0.020, 0.016, 0.007], n_seg=10,
        ))

    # Short lively tousled nape tufts
    for bi in range(11):
        u = (bi / 10.0) * 2.0 - 1.0
        a = u * math.radians(104.0)
        sx, cy = math.sin(a), math.cos(a)
        flare = 0.018 if bi % 2 == 0 else 0.006
        parts.append(build_ribbon_tube(
            f"PZ_Nape_{bi}", m_hair,
            [
                (sx * 0.236, cy * 0.226, HEAD_Z + 0.025),
                (sx * (0.258 + flare), cy * (0.246 + flare), HEAD_Z - 0.088),
                (sx * (0.234 + flare * 1.4), cy * (0.224 + flare * 1.4), HEAD_Z - 0.168 - 0.014 * (bi % 2)),
            ],
            [0.040, 0.042, 0.012], [0.022, 0.024, 0.009], n_seg=8,
        ))

    # Fluffy layered tousled Pazu crown tufts (smooth 4-point gentle arcs, compact <= HEAD_Z + 0.280 for crowns!)
    tufts = [
        ((0.00, -0.05, 0.236), (-0.06, -0.01, 0.270), (-0.13, 0.05, 0.272), (-0.20, 0.12, 0.210), 0.040),
        ((0.02, -0.06, 0.236), (0.08, -0.02, 0.270), (0.15, 0.04, 0.268), (0.22, 0.11, 0.202), 0.040),
        ((-0.02, 0.00, 0.242), (-0.02, 0.07, 0.272), (-0.03, 0.15, 0.258), (-0.04, 0.22, 0.195), 0.040),
        ((0.04, 0.01, 0.240), (0.08, 0.08, 0.268), (0.12, 0.15, 0.248), (0.15, 0.21, 0.180), 0.038),
        ((-0.07, -0.08, 0.224), (-0.13, -0.06, 0.248), (-0.19, -0.01, 0.232), (-0.24, 0.05, 0.168), 0.036),
        ((0.07, -0.08, 0.224), (0.13, -0.06, 0.250), (0.19, -0.01, 0.234), (0.24, 0.05, 0.170), 0.036),
    ]
    for ti, (p0, p1, p2, p3, rw) in enumerate(tufts):
        parts.append(build_ribbon_tube(
            f"PZ_CrownTuft_{ti}", m_hair,
            [
                (p0[0], p0[1], HEAD_Z + p0[2]),
                (p1[0], p1[1], HEAD_Z + p1[2]),
                (p2[0], p2[1], HEAD_Z + p2[2]),
                (p3[0], p3[1], HEAD_Z + p3[2]),
            ],
            [rw * 0.72, rw, rw * 0.88, 0.011], [rw * 0.56, rw * 0.72, rw * 0.62, 0.008], n_seg=10,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_pazu_short.glb", "HeroHair_PazuShort", "HeroHair_PazuShort_AO")


# ===========================================================================
# 12. hero_hair_warrior_topknot.glb — Ashitaka Noble High Warrior Back Topknot w/ Crimson-Gold Wrap
# ===========================================================================
def build_warrior_topknot():
    clear_scene()
    m_hair = make_hair_mat((0.19, 0.15, 0.15), roughness=0.44, coat=0.14)
    m_rib = make_acc_mat("Ribbon", (0.82, 0.18, 0.18), roughness=0.50, coat=0.06)
    m_gold = make_acc_mat("Gold", (0.96, 0.78, 0.26), roughness=0.22, metallic=0.80, coat=0.16)

    parts = [build_scalp_cap(m_hair, back_drop=0.142, scale_y=0.946)]

    # Noble swept-back Ashitaka hairline + 5 sleek windswept warrior forelocks clearing brows cleanly!
    for fi, (x0, x1, x2, z2, rw) in enumerate([
        (-0.125, -0.185, -0.215, 0.048, 0.028),
        (-0.050, -0.088, -0.105, 0.072, 0.024),
        (0.015, 0.055, 0.082, 0.078, 0.022),
        (0.072, 0.128, 0.158, 0.062, 0.026),
        (0.128, 0.188, 0.218, 0.046, 0.028),
    ]):
        parts.append(build_ribbon_tube(
            f"WT_Forelock_{fi}", m_hair,
            [
                (x0, -0.155, HEAD_Z + 0.215),
                (x1, -0.218 + abs(x1) * 0.22, HEAD_Z + 0.145),
                (x2, -0.222 + abs(x2) * 0.25, HEAD_Z + z2),
            ],
            [rw * 0.75, rw, 0.009], [rw * 0.36, rw * 0.40, 0.006], n_seg=8,
        ))

    # Crisp warrior temple sideburns + sleek swept-back ridges leading cleanly into the topknot!
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"WT_Sideburn_{sgn}", m_hair,
            [
                (sgn * 0.204, -0.066, HEAD_Z + 0.132),
                (sgn * 0.246, -0.060, HEAD_Z + 0.045),
                (sgn * 0.220, -0.052, HEAD_Z - 0.045),
                (sgn * 0.192, -0.044, HEAD_Z - 0.095),
            ],
            [0.028, 0.032, 0.022, 0.008], [0.016, 0.018, 0.014, 0.006], n_seg=8,
        ))
        for ri, z_r in enumerate([0.135, 0.055, -0.045]):
            parts.append(build_ribbon_tube(
                f"WT_PullRidge_{sgn}_{ri}", m_hair,
                [
                    (sgn * (0.218 - ri * 0.010), -0.045 + ri * 0.045, HEAD_Z + z_r),
                    (sgn * 0.175, 0.145, HEAD_Z + 0.105 + ri * 0.012),
                    (sgn * 0.038, 0.212, HEAD_Z + 0.150),
                ],
                [0.030, 0.032, 0.024], [0.016, 0.018, 0.014], n_seg=8,
            ))

    # Clean nape strands swept neatly up to the topknot
    for ni in range(7):
        u = (ni / 6.0) * 2.0 - 1.0
        a = u * math.radians(66.0)
        parts.append(build_ribbon_tube(
            f"WT_NapeSweep_{ni}", m_hair,
            [
                (math.sin(a) * 0.214, math.cos(a) * 0.202, HEAD_Z - 0.132),
                (math.sin(a) * 0.165, math.cos(a) * 0.224, HEAD_Z - 0.010),
                (math.sin(a) * 0.048, 0.214, HEAD_Z + 0.138),
            ],
            [0.034, 0.036, 0.026], [0.018, 0.020, 0.016], n_seg=8,
        ))

    # Noble Samurai/Warrior Crimson Cloth Wrap + Twin Gold Binding Cords at proud high rear crown (behind headgear!)
    wx, wy, wz = 0.0, 0.218, HEAD_Z + 0.175
    parts.append(gcw.add_prim(
        "cyl", "WT_ClothWrap", m_rib,
        loc=(wx, wy, wz), rot_deg=(-42.0, 0.0, 0.0),
        radius=0.058, depth=0.098, vertices=20,
    ))
    rmat_w = Euler((math.radians(-42.0), 0.0, 0.0), "XYZ").to_matrix()
    wctr = Vector((wx, wy, wz))
    for dz_b, r_b in ((-0.036, 0.060), (0.0, 0.061), (0.036, 0.059)):
        parts.append(gcw.add_prim(
            "torus", f"WT_GoldCord_{dz_b}", m_gold,
            loc=wctr + rmat_w @ Vector((0, 0, dz_b)),
            rot_deg=(-42.0, 0.0, 0.0),
            major_radius=r_b, minor_radius=0.009, major_segments=20, minor_segments=8,
        ))
    # Trailing crimson cloth wrap streamers
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"WT_WrapTail_{sgn}", m_rib,
            [
                (sgn * 0.028, wy + 0.025, wz - 0.020),
                (sgn * 0.068, wy + 0.075, wz - 0.078),
                (sgn * 0.088, wy + 0.115, wz - 0.155),
            ],
            [0.016, 0.020, 0.011], [0.006, 0.007, 0.005], n_seg=8,
        ))

    # Dynamic warrior ponytail plume erupting cleanly upward & back from the topknot wrap!
    plume_specs = [
        (0.000, 0.342, 0.278, 0.000, 0.435, 0.068, 0.064),
        (-0.048, 0.332, 0.258, -0.094, 0.415, 0.035, 0.050),
        (0.048, 0.332, 0.258, 0.094, 0.415, 0.035, 0.050),
        (-0.032, 0.352, 0.195, -0.060, 0.398, -0.105, 0.052),
        (0.032, 0.352, 0.195, 0.060, 0.398, -0.105, 0.052),
        (0.000, 0.342, 0.155, 0.000, 0.382, -0.168, 0.056),
        (0.000, 0.305, 0.298, 0.015, 0.395, 0.245, 0.044),
    ]
    for pi, (xm, ym, zm, xt, yt, zt, rw) in enumerate(plume_specs):
        parts.append(build_ribbon_tube(
            f"WT_Plume_{pi}", m_hair,
            [
                (xm * 0.25, wy + 0.028, wz + 0.024),
                (xm, ym, HEAD_Z + zm),
                (xt, yt, HEAD_Z + zt),
            ],
            [rw * 0.72, rw, 0.011], [rw * 0.56, rw * 0.68, 0.009], n_seg=10,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_warrior_topknot.glb", "HeroHair_WarriorTopknot", "HeroHair_WarriorTopknot_AO")


# ===========================================================================
# 13. hero_hair_calcifer_spiky.glb — Energetic Shaggy Spiky Ghibli Hero Hair
# ===========================================================================
def build_calcifer_spiky():
    clear_scene()
    m_hair = make_hair_mat((0.68, 0.24, 0.12), roughness=0.45, coat=0.12)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.948)]

    # Dynamic energetic spiky swept bangs with BRIGHT brow clearance (smooth 4-point swooping anime locks!)
    spike_bangs = [
        (-60, -0.022, 0.036, 0.140, 0.036),
        (-42, -0.010, 0.056, 0.150, 0.038),
        (-22, 0.018, 0.068, 0.158, 0.038),
        (-4, -0.014, 0.062, 0.156, 0.038),
        (14, 0.024, 0.072, 0.160, 0.040),
        (32, 0.014, 0.060, 0.152, 0.038),
        (48, 0.022, 0.048, 0.145, 0.036),
        (62, 0.024, 0.034, 0.138, 0.036),
    ]
    for bi, (adeg, sw, dz, zmid, wm) in enumerate(spike_bangs):
        a = math.radians(adeg)
        r_m = 0.252
        parts.append(build_ribbon_tube(
            f"CS_Bang_{bi}", m_hair,
            [
                (math.sin(a) * 0.138, -math.cos(a) * 0.132, HEAD_Z + 0.232),
                (math.sin(a) * 0.222 + sw * 0.25, -math.cos(a) * 0.204 - 0.012, HEAD_Z + 0.185),
                (math.sin(a) * r_m + sw * 0.65, -math.cos(a) * (r_m * 0.90) - 0.016, HEAD_Z + zmid * 0.80),
                (math.sin(a) * (r_m + 0.010) + sw, -math.cos(a) * (r_m * 0.89) - 0.020, HEAD_Z + dz),
            ],
            [wm * 0.72, wm * 0.96, wm, 0.008], [wm * 0.38, wm * 0.46, wm * 0.46, 0.006], n_seg=10,
        ))

    # Shaggy energetic curved side flame-sweeps framing ears & cheeks dynamically
    for sgn in (-1.0, 1.0):
        parts.append(build_ribbon_tube(
            f"CS_SideSpikeA_{sgn}", m_hair,
            [
                (sgn * 0.204, -0.068, HEAD_Z + 0.148),
                (sgn * 0.258, -0.064, HEAD_Z + 0.055),
                (sgn * 0.284, -0.050, HEAD_Z - 0.045),
                (sgn * 0.256, -0.040, HEAD_Z - 0.125),
            ],
            [0.034, 0.040, 0.032, 0.008], [0.020, 0.024, 0.020, 0.006], n_seg=10,
        ))
        parts.append(build_ribbon_tube(
            f"CS_SideFlare_{sgn}", m_hair,
            [
                (sgn * 0.222, 0.015, HEAD_Z + 0.110),
                (sgn * 0.278, 0.042, HEAD_Z + 0.032),
                (sgn * 0.312, 0.078, HEAD_Z - 0.035),
                (sgn * 0.296, 0.100, HEAD_Z - 0.095),
            ],
            [0.036, 0.040, 0.032, 0.009], [0.022, 0.024, 0.020, 0.007], n_seg=10,
        ))

    # Shaggy outward-flaring layered nape spikes around the back (dense 13 locks for lush full back view!)
    for ni in range(13):
        u = (ni / 12.0) * 2.0 - 1.0
        a = u * math.radians(108.0)
        sx, cy = math.sin(a), math.cos(a)
        fl = 0.042 if ni % 2 == 0 else 0.020
        parts.append(build_ribbon_tube(
            f"CS_NapeSpike_{ni}", m_hair,
            [
                (sx * 0.232, cy * 0.222, HEAD_Z + 0.080),
                (sx * 0.264, cy * 0.254, HEAD_Z - 0.010),
                (sx * (0.280 + fl * 0.65), cy * (0.266 + fl * 0.65), HEAD_Z - 0.100),
                (sx * (0.286 + fl), cy * (0.272 + fl), HEAD_Z - 0.180 - 0.018 * (ni % 2)),
            ],
            [0.040, 0.048, 0.042, 0.009], [0.022, 0.028, 0.024, 0.007], n_seg=8,
        ))

    # 8 Playful swept flame-lick crown & upper-back spikes (kept <= HEAD_Z + 0.285 for headgear compatibility!)
    crown_spikes = [
        ((-0.03, -0.05, 0.235), (-0.11, 0.02, 0.282), (-0.21, 0.10, 0.248), 0.042),
        ((0.03, -0.05, 0.235), (0.11, 0.03, 0.284), (0.22, 0.11, 0.245), 0.042),
        ((0.00, 0.00, 0.242), (0.02, 0.10, 0.282), (0.04, 0.22, 0.238), 0.044),
        ((-0.07, 0.04, 0.230), (-0.16, 0.14, 0.258), (-0.25, 0.22, 0.195), 0.038),
        ((0.07, 0.04, 0.230), (0.16, 0.14, 0.258), (0.25, 0.22, 0.195), 0.038),
        ((0.00, 0.10, 0.205), (-0.04, 0.22, 0.212), (-0.06, 0.30, 0.145), 0.040),
        ((0.05, 0.10, 0.200), (0.12, 0.22, 0.205), (0.16, 0.29, 0.135), 0.038),
        ((-0.08, -0.09, 0.218), (-0.18, -0.06, 0.244), (-0.27, 0.01, 0.188), 0.034),
    ]
    for si, (p0, p1, p2, rw) in enumerate(crown_spikes):
        parts.append(build_ribbon_tube(
            f"CS_CrownSpike_{si}", m_hair,
            [
                (p0[0], p0[1], HEAD_Z + p0[2]),
                (p1[0], p1[1], HEAD_Z + p1[2]),
                (p2[0], p2[1], HEAD_Z + p2[2]),
            ],
            [rw * 0.78, rw, 0.009], [rw * 0.56, rw * 0.68, 0.007], n_seg=8,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_calcifer_spiky.glb", "HeroHair_CalciferSpiky", "HeroHair_CalciferSpiky_AO")


# ===========================================================================
# 14. hero_hair_scholar_curls.glb — Sho Gentle Side-Parted Soft Fluffy Curls
# ===========================================================================
def build_scholar_curls():
    clear_scene()
    m_hair = make_hair_mat((0.24, 0.18, 0.15), roughness=0.49, coat=0.10)

    parts = [build_scalp_cap(m_hair, back_drop=0.145, scale_y=0.950, center_part_dip=0.010, part_x=-0.075)]

    # Refined wavy side-swept Sho scholar bangs sweeping softly from left-of-center part (-0.28) to right (+X)
    for bi in range(10):
        u = (bi / 9.0) * 2.0 - 1.0
        du = u - (-0.28)
        if abs(du) < 0.05:
            continue
        ang = u * math.radians(66.0)
        sweep = (0.036 if du > 0 else -0.022)
        wave_s = 0.014 * math.sin(bi * 1.4)
        drop_z = max(0.048, 0.058 - abs(u) * 0.018 + (0.008 if bi % 2 == 0 else 0.0))
        r_m = 0.252
        parts.append(build_ribbon_tube(
            f"SC_Bang_{bi}", m_hair,
            [
                (math.sin(ang) * 0.142, -math.cos(ang) * 0.132, HEAD_Z + 0.228),
                (math.sin(ang) * r_m + sweep * 0.35 + wave_s, -math.cos(ang) * (r_m * 0.90) - 0.014, HEAD_Z + 0.152),
                (math.sin(ang) * (r_m + 0.008) + sweep * 0.78 - wave_s * 0.5, -math.cos(ang) * (r_m * 0.89) - 0.018, HEAD_Z + 0.102),
                (math.sin(ang) * (r_m + 0.005) + sweep, -math.cos(ang) * (r_m * 0.89) - 0.015, HEAD_Z + drop_z),
            ],
            [0.028, 0.038, 0.035, 0.013],
            [0.016, 0.024, 0.022, 0.010],
            n_seg=10,
        ))

    # Soft fluffy layered curls gently hugging temples, ears & rounded nape (wide overlapping curls, zero gaps!)
    n_curls = 16
    for ci in range(n_curls):
        u = (ci / float(n_curls - 1)) * 2.0 - 1.0
        a = u * math.radians(114.0)
        sx, cy = math.sin(a), math.cos(a)
        ph = ci * 1.25
        r_m = 0.274 + 0.010 * math.sin(ph)
        z_bot = HEAD_Z - (0.145 if abs(u) > 0.75 else 0.182) - 0.012 * (ci % 2)
        parts.append(build_ribbon_tube(
            f"SC_Curl_{ci}", m_hair,
            [
                (sx * 0.210, cy * 0.200, HEAD_Z + 0.175),
                (sx * 0.258, cy * 0.248, HEAD_Z + 0.088),
                (sx * r_m + cy * 0.012 * math.sin(ph), cy * (r_m * 0.955), HEAD_Z - 0.005),
                (sx * (r_m + 0.006) - cy * 0.012 * math.sin(ph), cy * ((r_m + 0.006) * 0.955), HEAD_Z - 0.098),
                (sx * 0.236, cy * 0.228, z_bot),
            ],
            [0.038, 0.048, 0.052, 0.048, 0.022],
            [0.024, 0.032, 0.036, 0.034, 0.016],
            n_seg=10,
        ))

    # Soft sculpted wave-ribbon crown puffs blending seamlessly over upper crown (compact <= HEAD_Z + 0.275 for hats!)
    crown_waves = [
        ((-0.075, -0.06, 0.236), (0.04, -0.04, 0.264), (0.16, 0.01, 0.224), 0.048),
        ((-0.075, -0.01, 0.242), (-0.16, 0.02, 0.246), (-0.24, 0.08, 0.176), 0.046),
        ((-0.055, 0.04, 0.244), (0.06, 0.08, 0.262), (0.19, 0.13, 0.195), 0.048),
        ((-0.02, 0.08, 0.238), (-0.11, 0.15, 0.238), (-0.18, 0.21, 0.165), 0.046),
        ((0.02, 0.10, 0.234), (0.04, 0.19, 0.224), (0.06, 0.25, 0.135), 0.048),
    ]
    for ki, (p0, p1, p2, rw) in enumerate(crown_waves):
        parts.append(build_ribbon_tube(
            f"SC_CrownWave_{ki}", m_hair,
            [
                (p0[0], p0[1], HEAD_Z + p0[2]),
                (p1[0], p1[1], HEAD_Z + p1[2]),
                (p2[0], p2[1], HEAD_Z + p2[2]),
            ],
            [rw * 0.78, rw, rw * 0.45], [rw * 0.50, rw * 0.62, rw * 0.34], n_seg=10,
        ))

    return export_standalone_hair_glb(parts, "hero_hair_scholar_curls.glb", "HeroHair_ScholarCurls", "HeroHair_ScholarCurls_AO")


# ===========================================================================
# Registry of all 14 Standalone Hero Hairstyles
# ===========================================================================
HAIRSTYLE_BUILDERS = [
    ("twin_braids", "hero_hair_twin_braids.glb", build_twin_braids),
    ("kiki_bob", "hero_hair_kiki_bob.glb", build_kiki_bob),
    ("hime_long", "hero_hair_hime_long.glb", build_hime_long),
    ("high_ponytail", "hero_hair_high_ponytail.glb", build_high_ponytail),
    ("fluffy_twintails", "hero_hair_fluffy_twintails.glb", build_fluffy_twintails),
    ("space_buns", "hero_hair_space_buns.glb", build_space_buns),
    ("side_braid", "hero_hair_side_braid.glb", build_side_braid),
    ("princess_waves", "hero_hair_princess_waves.glb", build_princess_waves),
    ("howl_breeze", "hero_hair_howl_breeze.glb", build_howl_breeze),
    ("haku_bob", "hero_hair_haku_bob.glb", build_haku_bob),
    ("pazu_short", "hero_hair_pazu_short.glb", build_pazu_short),
    ("warrior_topknot", "hero_hair_warrior_topknot.glb", build_warrior_topknot),
    ("calcifer_spiky", "hero_hair_calcifer_spiky.glb", build_calcifer_spiky),
    ("scholar_curls", "hero_hair_scholar_curls.glb", build_scholar_curls),
]


# ===========================================================================
# glTF JSON Material & AO Verification
# ===========================================================================
def verify_all_glbs():
    print("\n=== glTF JSON VERIFICATION (ALL 14 STANDALONE HERO HAIRSTYLES) ===")
    all_ok = True
    results = []
    for hid, fname, _ in HAIRSTYLE_BUILDERS:
        path = os.path.join(CUSTOM_DIR, fname)
        if not os.path.isfile(path):
            print(f"  [FAIL] {fname}: FILE MISSING!")
            all_ok = False
            continue
        fsize = os.path.getsize(path)
        with open(path, "rb") as f:
            hdr = f.read(12)
            magic, version, length = struct.unpack("<4sII", hdr)
            chunk_len, chunk_type = struct.unpack("<II", f.read(8))
            gltf = json.loads(f.read(chunk_len).decode("utf-8"))

        mats = gltf.get("materials", [])
        mat_names = [m.get("name", "") for m in mats]
        has_hero_hair = "Hero_Hair" in mat_names
        bad_mats = [n for n in mat_names if n != "Hero_Hair" and not n.startswith("HairAcc_")]
        base_col_tex = sum(1 for m in mats if m.get("pbrMetallicRoughness", {}).get("baseColorTexture") is not None)
        occ_tex = sum(1 for m in mats if m.get("occlusionTexture") is not None)
        null_mat_prims = 0
        total_prims = 0
        for mesh in gltf.get("meshes", []):
            for prim in mesh.get("primitives", []):
                total_prims += 1
                if prim.get("material") is None:
                    null_mat_prims += 1

        ok = (has_hero_hair and not bad_mats and null_mat_prims == 0 and base_col_tex == 0 and occ_tex > 0 and total_prims > 0)
        if not ok:
            all_ok = False
        status = "PASS" if ok else "FAIL"
        print(
            f"  [{status}] {fname:34s} | {fsize:8,d} B | mats={mat_names} | "
            f"nullMatPrims={null_mat_prims} | baseColorTex={base_col_tex} | occTex={occ_tex}/{len(mats)}"
        )
        results.append((hid, fname, fsize, mat_names, null_mat_prims, base_col_tex, occ_tex, ok))
    print(f"=== VERIFY SUMMARY: {sum(1 for r in results if r[-1])}/{len(HAIRSTYLE_BUILDERS)} PASS ===\n")
    return all_ok, results


# ===========================================================================
# Silent Cycles Visual Fit Audit Contact Sheets (%TEMP%/hero_hair_previews/)
# ===========================================================================
def _setup_studio_scene(bg_col=(0.88, 0.92, 0.96)):
    clear_scene()
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("HairAuditWorld")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (*bg_col, 1.0)
        bg.inputs[1].default_value = 1.15

    def add_area(name, loc, rot_deg, energy, size=6.0, col=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)

    add_area("KeyLight", (-3.5, -7.5, 6.0), (54, 0, -24), 2400.0, 7.0, (1.0, 0.97, 0.92))
    add_area("FillLight", (5.0, -5.8, 4.5), (60, 0, 38), 1250.0, 7.0, (0.88, 0.94, 1.0))
    add_area("RimLight", (0.0, 6.5, 5.2), (122, 0, 180), 1300.0, 6.0, (1.0, 0.93, 0.82))
    return scene


def _import_glb_under_parent(glb_path, parent_obj, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    added = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    holder = bpy.data.objects.new("Holder_" + os.path.basename(glb_path), None)
    bpy.context.scene.collection.objects.link(holder)
    holder.parent = parent_obj
    holder.location = Vector(loc)
    holder.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    holder.scale = (scale, scale, scale)
    for r in roots:
        r.parent = holder
    return holder, added


def _hide_nodes_by_substr(objs, substrs):
    for o in objs:
        if any(s in o.name for s in substrs):
            o.hide_render = True
            o.hide_viewport = True


def _reset_armatures_to_rest(objs):
    """Force imported Hero GLB armatures to exact REST pose (preventing Blender's glTF importer
    from leaving frame 1 of the Attack animation active, which shifts the head bone +4.75cm back!)."""
    for o in objs:
        if o.type == "ARMATURE" and o.data:
            o.data.pose_position = "REST"


def _render_hair_grid_sheet(hero_glb, gender_label, style_slice, out_filename):
    """Render a crisp bust-focused studio contact sheet in exact REST pose:
    Each row = 1 hairstyle on `hero_glb` (built-in hair hidden, custom hair attached at exact head bone Z=1.125!),
    Columns = Front (0 deg) | 3/4 (-36 deg) | Back (152 deg).
    """
    scene = _setup_studio_scene((0.88, 0.92, 0.96) if gender_label == "female" else (0.86, 0.90, 0.94))
    n_rows = len(style_slice)
    col_yaws = [0.0, -36.0, 152.0]
    col_xs = [-1.08, 0.0, 1.08]
    row_step = 1.26
    z_top = (n_rows - 1) * 0.5 * row_step

    for r_idx, (hid, fname, _) in enumerate(style_slice):
        hair_glb = os.path.join(CUSTOM_DIR, fname)
        gz = z_top - r_idx * row_step - 1.10  # center bust + upper torso cleanly with zero row overlap!
        for c_idx, (gx, yaw) in enumerate(zip(col_xs, col_yaws)):
            slot = bpy.data.objects.new(f"Slot_{hid}_{c_idx}", None)
            slot.location = (gx, 0.0, gz)
            slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
            scene.collection.objects.link(slot)
            _, h_objs = _import_glb_under_parent(hero_glb, slot)
            _reset_armatures_to_rest(h_objs)
            # Hide built-in outfit hair/braids/tiara identically to SkinApplier._attach_hero_hair(),
            # plus hide boots in bust grid so row r never clips into row r+1!
            _hide_nodes_by_substr(h_objs, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem", "HeroLegsBoots"])
            # Attach standalone hairstyle at EXACT head bone origin (0, 0, 1.125) with IDENTITY rot & scale!
            _import_glb_under_parent(hair_glb, slot, loc=(0.0, 0.0, HEAD_BONE_Z))

    cam_d = bpy.data.cameras.new("AuditCam")
    cam_d.type = "ORTHO"
    width_m = 3.45
    height_m = n_rows * row_step + 0.30
    res_x = 1350
    res_y = int(round(res_x * (height_m / width_m)))
    cam_d.ortho_scale = max(width_m, height_m)
    cam = bpy.data.objects.new("AuditCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.0))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=32, use_denoising=True)
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    out_png = os.path.join(PREVIEW_DIR, out_filename)
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[AUDIT] Rendered {out_png} ({res_x}x{res_y})")
    return out_png


def _render_crowns_on_hair_sheet():
    """Render Crown-on-Hair compatibility sheet in exact REST pose testing acc_head_elven_crown.glb &
    acc_head_calcifer_ember_crown.glb worn on top of diverse custom hairstyles across BOTH RoyalHeroine & RoyalHero!"""
    scene = _setup_studio_scene((0.90, 0.92, 0.96))
    fem_glb = os.path.join(FEMALE_DIR, "RoyalHeroine.glb")
    male_glb = os.path.join(MALE_DIR, "RoyalHero.glb")
    elven_glb = os.path.join(CUSTOM_DIR, "acc_head_elven_crown.glb")
    calc_glb = os.path.join(CUSTOM_DIR, "acc_head_calcifer_ember_crown.glb")

    tests = [
        (0, 0, -24.0, fem_glb, False, "hero_hair_twin_braids.glb", elven_glb, "elven"),
        (1, 0, -24.0, fem_glb, False, "hero_hair_space_buns.glb", elven_glb, "elven"),
        (2, 0, -24.0, fem_glb, False, "hero_hair_fluffy_twintails.glb", calc_glb, "calcifer"),
        (3, 0, -24.0, fem_glb, False, "hero_hair_kiki_bob.glb", calc_glb, "calcifer"),
        (0, 1, -24.0, male_glb, True, "hero_hair_pazu_short.glb", elven_glb, "elven"),
        (1, 1, -32.0, male_glb, True, "hero_hair_warrior_topknot.glb", elven_glb, "elven"),
        (2, 1, -24.0, male_glb, True, "hero_hair_calcifer_spiky.glb", calc_glb, "calcifer"),
        (3, 1, -24.0, male_glb, True, "hero_hair_scholar_curls.glb", calc_glb, "calcifer"),
    ]
    col_xs = [-1.62, -0.54, 0.54, 1.62]
    row_zs = [0.76, -0.76]

    for col, row, yaw, h_glb, is_male, h_file, c_glb, c_kind in tests:
        slot = bpy.data.objects.new(f"CrownSlot_{row}_{col}", None)
        slot.location = (col_xs[col], 0.0, row_zs[row] - 1.16)
        slot.rotation_euler = (0.0, 0.0, math.radians(yaw))
        scene.collection.objects.link(slot)
        _, h_objs = _import_glb_under_parent(h_glb, slot)
        _reset_armatures_to_rest(h_objs)
        _hide_nodes_by_substr(h_objs, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem", "HeroLegsBoots"])
        _import_glb_under_parent(os.path.join(CUSTOM_DIR, h_file), slot, loc=(0.0, 0.0, HEAD_BONE_Z))

        if c_kind == "elven":
            c_loc = (0.0, 0.006, HEAD_BONE_Z + 0.376)
            c_sc = 1.00
        else:
            c_loc = (0.0, 0.002, HEAD_BONE_Z + 0.360) if is_male else (0.0, 0.008, HEAD_BONE_Z + 0.340)
            c_sc = 1.00 if is_male else 0.96
        _import_glb_under_parent(c_glb, slot, loc=c_loc, scale=c_sc)

    cam_d = bpy.data.cameras.new("CrownCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 4.60
    cam = bpy.data.objects.new("CrownCam", cam_d)
    cam.location = Vector((0.0, -7.5, 0.04))
    cam.rotation_euler = (Vector((0.0, 0.0, 0.04)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam

    gpu_utils.enable_optix_gpu(scene, samples=36, use_denoising=True)
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    out_png = os.path.join(PREVIEW_DIR, "sheet_crowns_on_hair.png")
    scene.render.filepath = out_png
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print(f"[AUDIT] Rendered {out_png}")
    return out_png


def render_all_audit_sheets():
    fem_glb = os.path.join(FEMALE_DIR, "RoyalHeroine.glb")
    male_glb = os.path.join(MALE_DIR, "RoyalHero.glb")
    chunks = [
        ("01_05", HAIRSTYLE_BUILDERS[0:5]),
        ("06_10", HAIRSTYLE_BUILDERS[5:10]),
        ("11_14", HAIRSTYLE_BUILDERS[10:14]),
    ]
    for tag, sl in chunks:
        _render_hair_grid_sheet(fem_glb, "female", sl, f"sheet_female_{tag}.png")
    for tag, sl in chunks:
        _render_hair_grid_sheet(male_glb, "male", sl, f"sheet_male_{tag}.png")
    _render_crowns_on_hair_sheet()


# ===========================================================================
# Main CLI Entry Point
# ===========================================================================
def main():
    argv = sys.argv
    only_ids = None
    if "--only" in argv:
        idx = argv.index("--only")
        if idx + 1 < len(argv):
            only_ids = {s.strip() for s in argv[idx + 1].split(",") if s.strip()}

    if "--verify-only" in argv:
        verify_all_glbs()
        return

    if "--preview-only" not in argv:
        for hid, fname, fn in HAIRSTYLE_BUILDERS:
            if only_ids is not None and hid not in only_ids:
                continue
            print(f"\n[HERO_HAIR] Building {hid} -> {fname} ...")
            fn()

    all_ok, _ = verify_all_glbs()
    if not all_ok:
        print("[HERO_HAIR] WARNING: One or more GLBs failed JSON verification!")

    if "--no-preview" not in argv:
        render_all_audit_sheets()

    print("[HERO_HAIR] COMPLETE!")


if __name__ == "__main__":
    main()
