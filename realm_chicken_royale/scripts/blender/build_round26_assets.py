"""
Round 26 Mega-Milestone Blender 5.3.1 OptiX Asset Builder (RTX 4080 SUPER)
Exports 4 stylized fantasy 3D models with 512x512 OptiX-baked Ambient Occlusion:
  1. chicken_hat_samurai_kabuto.glb — 11th Royal Chicken Hat (Mini Shogun Samurai Kabuto!)
  2. acc_dual_katana_pack.glb       — 8th Hero Back Accessory (Crossed Royal Dual-Katana Sheaths!)
  3. fantasy_harbor_sailboat.glb    — Royal Fantasy Harbor Caravel Sailboat (billowing royal sail + lantern!)
  4. harbor_wooden_pier.glb         — Coastal Wooden Harbor Pier, Pilings, Cargo Crates & Dock Lantern!

Saves blender_source/round26_assets.blend and renders scratch/round26_assets_preview.png.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJ_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_MODELS = os.path.join(PROJ_ROOT, "assets", "models", "custom")
BLEND_DIR = os.path.abspath(os.path.join(PROJ_ROOT, "..", "blender_source"))
PREVIEW_OUT = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch\round26_assets_preview.png"
os.makedirs(OUT_MODELS, exist_ok=True)
os.makedirs(BLEND_DIR, exist_ok=True)
os.makedirs(os.path.dirname(PREVIEW_OUT), exist_ok=True)


def srgb_to_linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else (((v + 0.055) / 1.055) ** 2.4) for v in c)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_obj(obj):
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_mat(name, base_srgb, roughness=0.45, metallic=0.05, emission_srgb=None, emission_strength=0.0, coat=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    r, g, b = srgb_to_linear(base_srgb)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    if emission_srgb and emission_strength > 0.0:
        er, eg, eb = srgb_to_linear(emission_srgb)
        bsdf.inputs["Emission Color"].default_value = (er, eg, eb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_prim(kind, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), **kw):
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("vertices", 16),
            radius=kw.get("radius", 0.5),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("vertices", 16),
            radius1=kw.get("radius1", 0.5),
            radius2=kw.get("radius2", 0.0),
            depth=kw.get("depth", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("segments", 18),
            ring_count=kw.get("ring_count", 10),
            radius=kw.get("radius", 1.0),
            location=loc,
            rotation=rot,
        )
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_segments=kw.get("major_segments", 24),
            minor_segments=kw.get("minor_segments", 10),
            major_radius=kw.get("major_radius", 0.5),
            minor_radius=kw.get("minor_radius", 0.08),
            location=loc,
            rotation=rot,
        )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_loft_tube(name, mat, rings, closed_caps=True):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n_r = len(bm_rings)
    n_s = len(bm_rings[0])
    for i in range(n_r - 1):
        r0, r1 = bm_rings[i], bm_rings[i + 1]
        for j in range(n_s):
            nj = (j + 1) % n_s
            bm.faces.new((r0[j], r0[nj], r1[nj], r1[j]))
    if closed_caps and n_r >= 2:
        bm.faces.new(list(reversed(bm_rings[0])))
        bm.faces.new(bm_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_tapered_spike(name, mat, pts, radii, n_seg=8):
    rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[i - 1])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        up_ref = Vector((0.0, 1.0, 0.0)) if abs(tang.y) < 0.9 else Vector((1.0, 0.0, 0.0))
        side = tang.cross(up_ref).normalized()
        up2 = side.cross(tang).normalized()
        ring = []
        for s in range(n_seg):
            a = 2.0 * math.pi * s / n_seg
            ring.append(p + side * (math.cos(a) * rad) + up2 * (math.sin(a) * rad * 0.85))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True)


def build_open_hemisphere(name, mat, center, rx, ry, rz, n_seg=22, n_rings=8):
    """Upper-only dome (z >= 0) so chicken hats never clip down over eyes/beak."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    cx, cy, cz = center
    rings = []
    for r in range(n_rings):
        phi = (math.pi * 0.48) * (r / float(n_rings - 1))
        ring = []
        for s in range(n_seg):
            th = math.tau * s / n_seg
            x = cx + math.cos(th) * math.cos(phi) * rx
            y = cy + math.sin(th) * math.cos(phi) * ry
            z = cz + math.sin(phi) * rz
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    top_v = bm.verts.new((cx, cy, cz + rz))
    for r in range(n_rings - 1):
        for s in range(n_seg):
            ns = (s + 1) % n_seg
            bm.faces.new((rings[r][s], rings[r][ns], rings[r + 1][ns], rings[r + 1][s]))
    for s in range(n_seg):
        ns = (s + 1) % n_seg
        bm.faces.new((rings[-1][s], rings[-1][ns], top_v))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# 1. MINI SHOGUN SAMURAI KABUTO (11th Chicken Hat — chicken_hat_samurai_kabuto.glb)
#    Anchored proudly atop chicken crown (z_base = 0.995, rx/ry = 0.265), front brow = -Y in Blender (+Z in Godot toward beak!)
# ---------------------------------------------------------------------------
def build_chicken_samurai_kabuto():
    lacquer_red = make_mat("Kabuto_CrimsonLacquer", (0.78, 0.10, 0.14), roughness=0.22, metallic=0.24, coat=0.55)
    dark_iron = make_mat("Kabuto_DarkIron", (0.14, 0.15, 0.20), roughness=0.32, metallic=0.82)
    gold = make_mat("Kabuto_ShogunGold", (1.0, 0.80, 0.20), roughness=0.18, metallic=0.95, coat=0.25)
    ruby = make_mat("Kabuto_RubyGem", (1.0, 0.22, 0.28), roughness=0.08, metallic=0.12, emission_srgb=(1.0, 0.26, 0.22), emission_strength=3.2)

    parts = []
    cz = 0.995
    # Proud open-bottom lacquered samurai dome cap sitting cleanly over chicken crown (never buries in head or clips eyes!)
    parts.append(build_open_hemisphere("Kabuto_Dome", lacquer_red, (0.0, 0.0, cz), rx=0.268, ry=0.268, rz=0.215))
    # Flared gold brow rim & 2-tier curved neck shikoro plates wrapping sides & back (+Y in Blender, open in front -Y for face!)
    parts.append(add_prim("torus", "Kabuto_BrimRim", gold, loc=(0.0, 0.0, cz + 0.010), major_radius=0.270, minor_radius=0.024))
    for tier in range(2):
        rad = 0.295 + tier * 0.032
        tz = cz - 0.008 - tier * 0.036
        arc_pts = []
        for i in range(13):
            # Angle from -120 deg through 0 (+Y back) to +120 deg (leaves front -Y 100% open for eyes & beak!)
            a = math.radians(-115.0 + 230.0 * (i / 12.0))
            arc_pts.append((math.sin(a) * rad, math.cos(a) * rad + 0.012, tz))
        parts.append(build_tapered_spike(f"Kabuto_Shikoro_{tier}", dark_iron if tier == 0 else lacquer_red, arc_pts, [0.024] * 13, n_seg=6))
    # Top golden finial ring (Tehen) & vertical armor rib ridges
    parts.append(add_prim("cyl", "Kabuto_TopCap", gold, loc=(0.0, 0.0, cz + 0.218), vertices=12, radius=0.056, depth=0.028))
    arch_lr = [(math.cos(a) * 0.272, 0.0, cz + 0.01 + math.sin(a) * 0.218) for a in [math.pi * k / 12.0 for k in range(13)]]
    parts.append(build_tapered_spike("Kabuto_GoldRidgeLR", gold, arch_lr, [0.016] * len(arch_lr), n_seg=6))
    # Sweeping golden crescent Kuwagata horns flaring proudly upward & outward on front brow (-Y in Blender = +Z Godot)!
    for sgn in (-1.0, 1.0):
        horn_pts = [
            (sgn * 0.028, -0.268, cz + 0.072),
            (sgn * 0.145, -0.285, cz + 0.165),
            (sgn * 0.245, -0.255, cz + 0.295),
            (sgn * 0.185, -0.235, cz + 0.395),
        ]
        parts.append(build_tapered_spike(f"Kabuto_Kuwagata_{sgn}", gold, horn_pts, [0.028, 0.038, 0.030, 0.007], n_seg=8))
    # Central blazing golden sun crest medallion & glowing ruby gem on front brow (-Y)!
    parts.append(add_prim("cyl", "Kabuto_CrestDisc", gold, loc=(0.0, -0.278, cz + 0.092), rot=(math.radians(82.0), 0.0, 0.0), vertices=14, radius=0.068, depth=0.026))
    parts.append(add_prim("sphere", "Kabuto_CrestRuby", ruby, loc=(0.0, -0.294, cz + 0.092), scale=(0.040, 0.022, 0.040), segments=12, ring_count=8))
    return parts


# ---------------------------------------------------------------------------
# 2. CROSSED ROYAL DUAL-KATANA PACK (8th Back Acc — acc_dual_katana_pack.glb)
#    Centered at (0,0,0), +Y is behind hero's back (-Z in Godot), +Z is up
# ---------------------------------------------------------------------------
def build_dual_katana_pack():
    obsidian = make_mat("Katana_ObsidianSaya", (0.10, 0.11, 0.17), roughness=0.22, metallic=0.42, coat=0.55)
    gold = make_mat("Katana_RoyalGold", (0.98, 0.80, 0.22), roughness=0.18, metallic=0.94, coat=0.25)
    crimson = make_mat("Katana_SilkWrap", (0.82, 0.12, 0.18), roughness=0.58, metallic=0.05)
    rune_cyan = make_mat("Katana_SapphireRune", (0.24, 0.90, 1.0), roughness=0.12, emission_srgb=(0.24, 0.90, 1.0), emission_strength=3.4)
    leather = make_mat("Katana_HarnessLeather", (0.24, 0.14, 0.09), roughness=0.66, metallic=0.06)

    parts = []
    # Central ornate leather & gold cross-harness resting flush against hero's back + outer locking royal crest over the X crossing!
    parts.append(add_prim("cyl", "Katana_BackCrestPlate", leather, loc=(0.0, 0.055, -0.02), rot=(math.radians(90.0), 0.0, 0.0), vertices=12, radius=0.105, depth=0.032))
    parts.append(add_prim("cyl", "Katana_OuterEmblemPlate", obsidian, loc=(0.0, 0.148, -0.04), rot=(math.radians(90.0), 0.0, 0.0), vertices=14, radius=0.072, depth=0.026))
    parts.append(add_prim("torus", "Katana_BackCrestRim", gold, loc=(0.0, 0.162, -0.04), rot=(math.radians(90.0), 0.0, 0.0), major_radius=0.070, minor_radius=0.013))
    parts.append(add_prim("sphere", "Katana_BackCrestGem", rune_cyan, loc=(0.0, 0.168, -0.04), scale=(0.036, 0.018, 0.036), segments=12, ring_count=8))

    # Twin crossed katanas (Left & Right angled X behind shoulders!)
    for idx, sgn in enumerate((-1.0, 1.0)):
        ang = math.radians(sgn * 34.0)
        y_off = 0.095 + idx * 0.034 # Slightly staggered in depth so sheaths cross cleanly without z-fighting
        # Direction vector along blade (top-outward handle -> bottom-inward scabbard tip)
        dx = math.sin(ang)
        dz = math.cos(ang)

        def kpt(s):
            return (dx * s, y_off, -0.04 + dz * s)

        # Scabbard body (Saya) from s = -0.44 to s = +0.26
        parts.append(add_prim(
            "cyl", f"Katana_Saya_{idx}", obsidian,
            loc=kpt(-0.09), rot=(0.0, ang, 0.0),
            vertices=12, radius=0.026, depth=0.70, scale=(1.0, 0.62, 1.0)
        ))
        # Golden scabbard tip cap (Kojiri) & collar (Koiguchi) + mid band
        parts.append(add_prim("cone", f"Katana_Tip_{idx}", gold, loc=kpt(-0.46), rot=(math.radians(180.0), -ang, 0.0), vertices=10, radius1=0.028, radius2=0.008, depth=0.06))
        parts.append(add_prim("cyl", f"Katana_Collar_{idx}", gold, loc=kpt(0.25), rot=(0.0, ang, 0.0), vertices=12, radius=0.032, depth=0.045, scale=(1.0, 0.72, 1.0)))
        parts.append(add_prim("cyl", f"Katana_MidBand_{idx}", gold, loc=kpt(-0.12), rot=(0.0, ang, 0.0), vertices=12, radius=0.030, depth=0.040, scale=(1.0, 0.72, 1.0)))
        # Glowing sapphire rune strip inlaid along back face of scabbard
        parts.append(add_prim("cube", f"Katana_Rune_{idx}", rune_cyan, loc=(dx * (-0.09), y_off + 0.018, -0.04 + dz * (-0.09)), rot=(0.0, ang, 0.0), scale=(0.012, 0.008, 0.44)))
        # Ornate golden Tsuba handguard above collar
        parts.append(add_prim("cyl", f"Katana_Tsuba_{idx}", gold, loc=kpt(0.285), rot=(0.0, ang, 0.0), vertices=14, radius=0.068, depth=0.016))
        # Crimson silk-wrapped Tsuka handle emerging above hero's shoulders (+s = 0.30..0.54)
        parts.append(add_prim("cyl", f"Katana_Hilt_{idx}", crimson, loc=kpt(0.42), rot=(0.0, ang, 0.0), vertices=10, radius=0.022, depth=0.25, scale=(1.0, 0.78, 1.0)))
        for wr in range(4):
            s_wr = 0.33 + wr * 0.055
            parts.append(add_prim("torus", f"Katana_Wrap_{idx}_{wr}", gold, loc=kpt(s_wr), rot=(0.0, ang, 0.0), major_radius=0.022, minor_radius=0.006))
        # Golden pommel cap (Kashira)
        parts.append(add_prim("sphere", f"Katana_Pommel_{idx}", gold, loc=kpt(0.55), scale=(0.028, 0.024, 0.028), segments=10, ring_count=6))

    return parts


# ---------------------------------------------------------------------------
# 3. ROYAL FANTASY HARBOR SAILBOAT (fantasy_harbor_sailboat.glb)
#    Origin at waterline (z=0), prow faces +Y, length ~7.4m, mast height ~7.4m
# ---------------------------------------------------------------------------
def build_harbor_sailboat():
    hull_oak = make_mat("Boat_WarmOak", (0.48, 0.28, 0.14), roughness=0.62, metallic=0.05)
    hull_dark = make_mat("Boat_DarkTimber", (0.28, 0.16, 0.08), roughness=0.70, metallic=0.05)
    royal_blue = make_mat("Boat_RoyalSapphire", (0.14, 0.42, 0.86), roughness=0.38, metallic=0.14)
    gold = make_mat("Boat_RoyalGold", (0.98, 0.80, 0.22), roughness=0.20, metallic=0.92, coat=0.25)
    sail_cream = make_mat("Boat_SailCanvas", (0.97, 0.94, 0.86), roughness=0.68, metallic=0.02)
    lantern_glow = make_mat("Boat_LanternGlow", (1.0, 0.84, 0.36), roughness=0.10, emission_srgb=(1.0, 0.78, 0.24), emission_strength=4.5)

    parts = []
    # Sculpted curved caravel boat hull via lofted U-cross-section rings from stern (y=-3.2) to sharp prow (y=+3.8)
    stations = [
        (-3.2, 0.95, -0.35, 1.35),
        (-2.2, 1.32, -0.55, 1.12),
        (-0.8, 1.48, -0.62, 0.98),
        (0.8, 1.42, -0.60, 1.00),
        (2.2, 1.02, -0.45, 1.18),
        (3.3, 0.38, -0.18, 1.42),
        (3.85, 0.06, 0.22, 1.60),
    ]
    hull_rings = []
    for y_st, half_w, z_bot, z_top in stations:
        ring = []
        n_s = 12
        for k in range(n_s):
            a = math.pi + math.pi * (k / float(n_s - 1)) # bottom curve from -X through keel to +X
            if k < 9:
                t = k / 8.0
                ang = math.pi * (1.0 - t)
                x = -math.cos(ang) * half_w
                z = z_bot + (1.0 - math.sin(ang)) * (z_top - z_bot) * 0.65 if abs(x) < half_w * 0.98 else z_top
                # Clean symmetric U-profile:
                u = -1.0 + 2.0 * t
                x = u * half_w
                z = z_bot + (u * u) * (z_top - z_bot)
                ring.append((x, y_st, z))
            else:
                # Deck top returning from +X to -X
                t2 = (k - 8) / 4.0
                u2 = 1.0 - 2.0 * t2
                x = u2 * half_w * 0.92
                z = z_top - 0.12
                ring.append((x, y_st, z))
        hull_rings.append(ring)
    parts.append(build_loft_tube("Boat_Hull", hull_oak, hull_rings, closed_caps=True))

    # Royal blue gunwale trim stripes + golden side rails
    for sgn in (-1.0, 1.0):
        rail_pts = [(sgn * (hw + 0.04), ys, zt + 0.02) for ys, hw, _, zt in stations[:-1]]
        parts.append(build_tapered_spike(f"Boat_Rail_{sgn}", royal_blue, rail_pts, [0.09] * len(rail_pts), n_seg=6))
        gold_pts = [(sgn * (hw + 0.08), ys, zt - 0.16) for ys, hw, _, zt in stations[:-1]]
        parts.append(build_tapered_spike(f"Boat_GoldTrim_{sgn}", gold, gold_pts, [0.045] * len(gold_pts), n_seg=6))

    # Elevated Aft Stern Cabin with glowing warm lantern
    parts.append(add_prim("cube", "Boat_SternCabin", hull_dark, loc=(0.0, -2.25, 1.48), scale=(1.95, 1.75, 0.85)))
    parts.append(add_prim("cube", "Boat_CabinRoof", royal_blue, loc=(0.0, -2.25, 1.96), scale=(2.12, 1.92, 0.14)))
    parts.append(add_prim("cube", "Boat_SternWindow", lantern_glow, loc=(0.0, -3.14, 1.54), scale=(0.95, 0.06, 0.36)))
    parts.append(add_prim("cyl", "Boat_LanternPost", gold, loc=(0.0, -3.18, 2.38), vertices=8, radius=0.045, depth=0.78))
    parts.append(add_prim("sphere", "Boat_SternLantern", lantern_glow, loc=(0.0, -3.18, 2.82), radius=0.20, segments=12, ring_count=8))

    # Bowsprit spar & golden royal crest figurehead at prow (+Y)
    parts.append(add_prim("cyl", "Boat_Bowsprit", hull_dark, loc=(0.0, 4.35, 1.88), rot=(math.radians(72.0), 0.0, 0.0), vertices=10, radius=0.075, depth=2.1))
    parts.append(add_prim("sphere", "Boat_Figurehead", gold, loc=(0.0, 3.85, 1.68), scale=(0.20, 0.26, 0.24), segments=12, ring_count=8))

    # Tall Central Mast, Cross-Yardarm & Billowing Curved Main Sail!
    parts.append(add_prim("cyl", "Boat_MainMast", hull_dark, loc=(0.0, 0.35, 4.05), vertices=12, radius=0.115, depth=6.6))
    parts.append(add_prim("cyl", "Boat_YardTop", hull_dark, loc=(0.0, 0.55, 6.25), rot=(0.0, math.radians(90.0), 0.0), vertices=10, radius=0.065, depth=4.4))
    parts.append(add_prim("cyl", "Boat_YardBot", hull_dark, loc=(0.0, 0.55, 2.35), rot=(0.0, math.radians(90.0), 0.0), vertices=10, radius=0.060, depth=3.8))
    # Crow's nest & golden mast spire + fluttering sapphire pennant
    parts.append(add_prim("cyl", "Boat_CrowsNest", hull_oak, loc=(0.0, 0.35, 6.65), vertices=12, radius=0.42, depth=0.38))
    parts.append(add_prim("cone", "Boat_MastFinial", gold, loc=(0.0, 0.35, 7.55), vertices=10, radius1=0.10, radius2=0.01, depth=0.55))
    parts.append(build_tapered_spike("Boat_Pennant", royal_blue, [(0.0, 0.35, 7.35), (0.55, -0.45, 7.22), (1.15, -1.35, 7.05)], [0.16, 0.11, 0.02], n_seg=6))

    # Billowing curved canvas sail mesh (clean manifold extruded quad grid so BOTH front & back sides render silky-smooth!)
    smesh = bpy.data.meshes.new("Boat_MainSail_Mesh")
    sobj = bpy.data.objects.new("Boat_MainSail", smesh)
    link_obj(sobj)
    bm_s = bmesh.new()
    nu_s, nv_s = 9, 9
    front_grid = []
    back_grid = []
    for iv in range(nv_s):
        tv = iv / float(nv_s - 1)
        z_s = 2.40 + tv * 3.82
        half_w = 1.86 + 0.26 * math.sin(tv * math.pi)
        bulge = 0.84 * math.sin(tv * math.pi)
        f_row, b_row = [], []
        for iu in range(nu_s):
            tu = -1.0 + 2.0 * (iu / float(nu_s - 1))
            x_s = tu * half_w
            y_base = 0.56 + bulge * (1.0 - 0.30 * tu * tu)
            f_row.append(bm_s.verts.new((x_s, y_base + 0.045, z_s)))
            b_row.append(bm_s.verts.new((x_s, y_base - 0.045, z_s)))
        front_grid.append(f_row)
        back_grid.append(b_row)
    # Front and back curved faces
    for iv in range(nv_s - 1):
        for iu in range(nu_s - 1):
            bm_s.faces.new((front_grid[iv][iu], front_grid[iv][iu + 1], front_grid[iv + 1][iu + 1], front_grid[iv + 1][iu]))
            bm_s.faces.new((back_grid[iv][iu + 1], back_grid[iv][iu], back_grid[iv + 1][iu], back_grid[iv + 1][iu + 1]))
    # Stitch all 4 perimeter hems closed cleanly
    for iu in range(nu_s - 1):
        bm_s.faces.new((back_grid[0][iu], back_grid[0][iu + 1], front_grid[0][iu + 1], front_grid[0][iu]))
        bm_s.faces.new((front_grid[-1][iu], front_grid[-1][iu + 1], back_grid[-1][iu + 1], back_grid[-1][iu]))
    for iv in range(nv_s - 1):
        bm_s.faces.new((back_grid[iv][0], front_grid[iv][0], front_grid[iv + 1][0], back_grid[iv + 1][0]))
        bm_s.faces.new((front_grid[iv][-1], back_grid[iv][-1], back_grid[iv + 1][-1], front_grid[iv + 1][-1]))
    bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
    bm_s.to_mesh(smesh)
    bm_s.free()
    sobj.data.materials.append(sail_cream)
    set_smooth(sobj)
    parts.append(sobj)
    # Sapphire-and-gold heraldic crest emblem mounted onto the front curve of the sail
    parts.append(add_prim("cyl", "Boat_SailEmblemRim", royal_blue, loc=(0.0, 1.44, 4.30), rot=(math.radians(90.0), 0.0, 0.0), vertices=16, radius=0.68, depth=0.06))
    parts.append(add_prim("cyl", "Boat_SailEmblemGold", gold, loc=(0.0, 1.48, 4.30), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.44, depth=0.05))
    return parts


# ---------------------------------------------------------------------------
# 4. COASTAL WOODEN HARBOR PIER (harbor_wooden_pier.glb)
#    Origin at shore-end deck height (z=0), extends along +Y to y=+11.5m, width 3.4m
# ---------------------------------------------------------------------------
def build_harbor_wooden_pier():
    deck_oak = make_mat("Pier_DeckPlanks", (0.54, 0.36, 0.20), roughness=0.72, metallic=0.04)
    piling_dark = make_mat("Pier_WetPilings", (0.30, 0.20, 0.12), roughness=0.80, metallic=0.04)
    crate_wood = make_mat("Pier_CargoCrate", (0.64, 0.44, 0.22), roughness=0.66, metallic=0.05)
    rope_tan = make_mat("Pier_Rope", (0.78, 0.68, 0.48), roughness=0.82, metallic=0.02)
    iron = make_mat("Pier_Iron", (0.20, 0.22, 0.26), roughness=0.42, metallic=0.82)
    lantern_glow = make_mat("Pier_LanternGlow", (1.0, 0.80, 0.30), roughness=0.10, emission_srgb=(1.0, 0.74, 0.20), emission_strength=4.8)

    parts = []
    # Main longitudinal stringer beams under planks
    for sx in (-1.35, 0.0, 1.35):
        parts.append(add_prim("cube", f"Pier_Beam_{sx}", piling_dark, loc=(sx, 5.75, -0.22), scale=(0.24, 11.6, 0.26)))
    # 22 thick weathered wooden deck planks along +Y (y = 0.25 .. 11.25)
    for i in range(22):
        py = 0.25 + i * 0.51
        parts.append(add_prim("cube", f"Pier_Plank_{i}", deck_oak, loc=(0.0, py, -0.02), scale=(3.45, 0.45, 0.14)))
    # Deep seabed timber support pilings + mooring bollards sticking up above deck!
    piling_ys = [0.6, 3.2, 5.8, 8.4, 11.0]
    for yi, py in enumerate(piling_ys):
        for sgn in (-1.0, 1.0):
            # Tall piling extending from seabed z=-3.8 up to bollard post z=+1.05
            parts.append(add_prim("cyl", f"Pier_Piling_{yi}_{sgn}", piling_dark, loc=(sgn * 1.62, py, -1.35), vertices=10, radius=0.19, depth=4.95))
            parts.append(add_prim("cyl", f"Pier_PostCap_{yi}_{sgn}", iron, loc=(sgn * 1.62, py, 1.12), vertices=10, radius=0.205, depth=0.08))
        # Rope rails connecting posts along both sides (skip last right-side bay for boat boarding!)
        if yi < len(piling_ys) - 1:
            ny = piling_ys[yi + 1]
            mid_y = (py + ny) * 0.5
            for sgn in (-1.0, 1.0):
                if sgn > 0.0 and yi == len(piling_ys) - 2:
                    continue # Open boarding gap toward the moored sailboat!
                parts.append(add_prim("cyl", f"Pier_Rope_{yi}_{sgn}", rope_tan, loc=(sgn * 1.62, mid_y, 0.78), rot=(math.radians(90.0), 0.0, 0.0), vertices=8, radius=0.042, depth=(ny - py)))

    # Dockside fantasy cargo crates & barrel cluster near shore-side left
    parts.append(add_prim("cube", "Pier_Crate1", crate_wood, loc=(-0.95, 2.2, 0.48), rot=(0.0, 0.0, math.radians(14.0)), scale=(0.82, 0.82, 0.82)))
    parts.append(add_prim("cube", "Pier_Crate2", crate_wood, loc=(-0.72, 3.15, 0.36), rot=(0.0, 0.0, math.radians(-22.0)), scale=(0.62, 0.62, 0.62)))
    parts.append(add_prim("cyl", "Pier_Barrel", piling_dark, loc=(-1.02, 2.35, 1.24), vertices=12, radius=0.28, depth=0.68))

    # Tall Wooden Harbor Lamp Post with Hanging Warm Glowing Lantern at pier tip!
    parts.append(add_prim("cyl", "Pier_LampPost", piling_dark, loc=(-1.55, 10.95, 1.85), vertices=10, radius=0.11, depth=3.65))
    parts.append(add_prim("cube", "Pier_LampArm", iron, loc=(-1.08, 10.95, 3.45), scale=(1.05, 0.10, 0.10)))
    parts.append(add_prim("cone", "Pier_LanternRoof", iron, loc=(-0.65, 10.95, 3.28), vertices=8, radius1=0.28, radius2=0.04, depth=0.24))
    parts.append(add_prim("cyl", "Pier_LanternGlass", lantern_glow, loc=(-0.65, 10.95, 3.00), vertices=8, radius=0.18, depth=0.38))
    parts.append(add_prim("cyl", "Pier_LanternBot", iron, loc=(-0.65, 10.95, 2.78), vertices=8, radius=0.20, depth=0.08))
    return parts


def bake_and_export(parts, out_path, asset_name, ao_size=512):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = asset_name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    gpu_utils.bake_ao_and_wire_gltf(
        [joined],
        img_name=f"AO_{asset_name}",
        size=ao_size,
        samples=16,
        multiply_into_albedo=False,
    )

    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.context.view_layer.objects.active = joined
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_materials="EXPORT",
        export_yup=True,
    )
    print(f"EXPORTED: {out_path} ({os.path.getsize(out_path)} bytes)")
    return joined


def render_preview_lineup():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    models = [
        ("chicken_hat_samurai_kabuto.glb", (-3.55, 0.0, -0.65), 2.2, (0.0, 0.0, math.radians(155.0))),
        ("acc_dual_katana_pack.glb", (-1.55, 0.0, 1.35), 1.55, (0.0, 0.0, math.radians(180.0))),
        ("fantasy_harbor_sailboat.glb", (0.75, 0.0, 0.35), 0.36, (0.0, 0.0, math.radians(145.0))),
        ("harbor_wooden_pier.glb", (3.65, -0.6, 1.05), 0.25, (0.0, 0.0, math.radians(135.0))),
    ]
    for fn, loc, sc, rot in models:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_MODELS, fn))
        roots = [o for o in bpy.context.selected_objects if o.parent is None]
        for r in roots:
            r.location = loc
            r.scale = (sc, sc, sc)
            r.rotation_euler = rot

    # Studio lighting + camera
    bpy.ops.object.light_add(type="SUN", location=(5, -8, 10))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(32))

    bpy.ops.object.light_add(type="AREA", location=(-6, -7, 6))
    fill = bpy.context.active_object
    fill.data.energy = 240.0
    fill.data.size = 6.0

    world = bpy.data.worlds.new("R26PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.05, 0.08, 0.15, 1.0)
        bg.inputs["Strength"].default_value = 0.75

    bpy.ops.object.camera_add(location=(0.1, -11.5, 2.9), rotation=(math.radians(82), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 35.0
    bpy.context.scene.camera = cam
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.filepath = PREVIEW_OUT
    bpy.ops.render.render(write_still=True)

    blend_path = os.path.join(BLEND_DIR, "round26_assets.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"SAVED BLEND: {blend_path} ({os.path.getsize(blend_path)} bytes)")
    print(f"SAVED PREVIEW: {PREVIEW_OUT}")


def main():
    clear_scene()
    gpu_utils.enable_optix_gpu(bpy.context.scene, samples=24)

    p1 = build_chicken_samurai_kabuto()
    bake_and_export(p1, os.path.join(OUT_MODELS, "chicken_hat_samurai_kabuto.glb"), "SamuraiKabutoHat")

    clear_scene()
    p2 = build_dual_katana_pack()
    bake_and_export(p2, os.path.join(OUT_MODELS, "acc_dual_katana_pack.glb"), "DualKatanaPack")

    clear_scene()
    p3 = build_harbor_sailboat()
    bake_and_export(p3, os.path.join(OUT_MODELS, "fantasy_harbor_sailboat.glb"), "HarborSailboat")

    clear_scene()
    p4 = build_harbor_wooden_pier()
    bake_and_export(p4, os.path.join(OUT_MODELS, "harbor_wooden_pier.glb"), "HarborWoodenPier")

    render_preview_lineup()


if __name__ == "__main__":
    main()
