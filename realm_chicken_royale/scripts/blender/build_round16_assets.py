import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
import blender_gpu_utils as gpu_utils

PROJECT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(PROJECT_DIR, ".."))
HEROINE_GLB = os.path.join(PROJECT_DIR, "assets", "models", "heroes_female", "RoyalHeroine.glb")
OUT_DIR = os.path.join(PROJECT_DIR, "assets", "models", "custom")
BLEND_OUT = os.path.join(ROOT_DIR, "blender_source", "round16_assets.blend")
PREVIEW_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb\scratch"


def srgb_to_lin(col):
    return tuple(pow(max(0.0, min(1.0, c)), 2.2) for c in col)


def set_bsdf(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def make_mat(name, base_srgb, roughness=0.42, metallic=0.0, emission_srgb=None, emission_strength=0.0, coat=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = srgb_to_lin(base_srgb)
    set_bsdf(bsdf, "Base Color", (*lin, 1.0))
    set_bsdf(bsdf, "Roughness", roughness)
    set_bsdf(bsdf, "Metallic", metallic)
    if coat > 0.0:
        set_bsdf(bsdf, "Coat Weight", coat)
        set_bsdf(bsdf, "Coat Roughness", 0.08)
    if emission_srgb is not None and emission_strength > 0.0:
        elin = srgb_to_lin(emission_srgb)
        set_bsdf(bsdf, "Emission Color", (*elin, 1.0))
        set_bsdf(bsdf, "Emission Strength", emission_strength)
    return mat


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True


def build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bm_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_seg = len(rings[0])
    n_r = len(bm_rings)
    r_count = n_r if cyclic_u else (n_r - 1)
    for ri in range(r_count):
        r0 = bm_rings[ri]
        r1 = bm_rings[(ri + 1) % n_r]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            except ValueError:
                pass
    if closed_caps and not cyclic_u and n_r >= 2:
        try:
            bm.faces.new(list(reversed(bm_rings[0])))
        except ValueError:
            pass
        try:
            bm.faces.new(bm_rings[-1])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_faceted_gem(name, mat, center, rx=0.018, ry=0.012, rz=0.028, sides=6):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    c = Vector(center)
    v_top = bm.verts.new(c + Vector((0.0, 0.0, rz)))
    v_bot = bm.verts.new(c + Vector((0.0, 0.0, -rz)))
    ring = []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        ring.append(bm.verts.new(c + Vector((math.cos(a) * rx, math.sin(a) * ry, 0.0))))
    for i in range(sides):
        ni = (i + 1) % sides
        bm.faces.new((ring[i], ring[ni], v_top))
        bm.faces.new((ring[ni], ring[i], v_bot))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def build_beveled_box(name, mat, center, size_xyz, rot_euler=(0.0, 0.0, 0.0), bevel_w=0.04):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size_xyz), verts=bm.verts)
    if bevel_w > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=2, affect="EDGES")
    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(center)) @ rot_m, verts=bm.verts)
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
            rx_s = rad * (1.25 if s in (0, n_seg // 2) else 0.78)
            ry_s = rad * 0.72
            ring.append(p + side * (math.cos(a) * rx_s) + up2 * (math.sin(a) * ry_s))
        rings.append(ring)
    return build_loft_tube(name, mat, rings, closed_caps=True, cyclic_u=False)


def build_elven_crown():
    """
    Moonlight Elven Circlet centered at local head crown origin (0, 0, 0).
    Front brow = -Y in Blender (+Z in Godot).
    Designed to sit gracefully around RoyalHeroine / RoyalHero forehead & temples.
    """
    m_silver = make_mat("ElvenSilver", (0.86, 0.91, 0.96), roughness=0.20, metallic=0.92, coat=0.25)
    m_gold = make_mat("ElvenGoldTrim", (0.98, 0.80, 0.30), roughness=0.22, metallic=0.92)
    m_gem = make_mat(
        "ElvenMoonGem",
        (0.28, 0.96, 0.88),
        roughness=0.06,
        metallic=0.10,
        emission_srgb=(0.24, 0.96, 0.90),
        emission_strength=3.6,
        coat=0.65,
    )
    parts = []

    # Main elliptical circlet wrapping brow & temples (open slight gap at very back for hair/ponytail clearance)
    rx = 0.128
    ry = 0.124
    n_arc = 36
    band_rings = []
    for i in range(n_arc + 1):
        # Angle from -128 deg to +128 deg where 0 deg is straight front (-Y)
        u = i / n_arc
        ang = math.radians(-128.0 + 256.0 * u)
        front_fac = max(0.0, math.cos(ang))
        cx = math.sin(ang) * rx
        cy = -math.cos(ang) * ry
        # Elegant V-dip at brow then sweeping upward at temples
        cz = 0.008 + 0.022 * math.sin(abs(ang) * 1.15) - 0.012 * (front_fac ** 2)
        h_half = 0.014 + 0.013 * (front_fac ** 2)
        thick = 0.0065
        nx = math.sin(ang)
        ny = -math.cos(ang)
        r_in = Vector((cx - nx * thick, cy - ny * thick, cz))
        r_out = Vector((cx + nx * thick, cy + ny * thick, cz))
        ring = [
            r_out + Vector((0, 0, h_half)),
            r_in + Vector((0, 0, h_half * 0.85)),
            r_in + Vector((0, 0, -h_half * 0.85)),
            r_out + Vector((0, 0, -h_half)),
        ]
        band_rings.append(ring)
    parts.append(build_loft_tube("ElvenCircletBand", m_silver, band_rings, closed_caps=True))

    # Upper delicate gold filigree wire crest along the brow
    wire_rings = []
    for i in range(29):
        u = i / 28.0
        ang = math.radians(-105.0 + 210.0 * u)
        front_fac = max(0.0, math.cos(ang))
        cx = math.sin(ang) * (rx + 0.004)
        cy = -math.cos(ang) * (ry + 0.004)
        cz = 0.024 + 0.044 * (front_fac ** 2.4) + 0.018 * math.sin(abs(ang) * 1.3)
        tang = Vector((math.cos(ang), math.sin(ang), 0.0)).normalized()
        rad_n = Vector((math.sin(ang), -math.cos(ang), 0.0)).normalized()
        up_n = Vector((0.0, 0.0, 1.0))
        rad = 0.0045 + 0.0022 * front_fac
        wire_rings.append([
            Vector((cx, cy, cz)) + rad_n * (math.cos(a) * rad) + up_n * (math.sin(a) * rad)
            for a in [k * 2.0 * math.pi / 8 for k in range(8)]
        ])
    parts.append(build_loft_tube("ElvenGoldArchWire", m_gold, wire_rings, closed_caps=True))

    # Twin swept elven leaf-wings rising on Left & Right temples
    for sgn in (-1.0, 1.0):
        # Upper primary wing
        pts_u = [
            (sgn * 0.068, -0.106, 0.032),
            (sgn * 0.118, -0.068, 0.064),
            (sgn * 0.156, -0.005, 0.106),
            (sgn * 0.172, 0.066, 0.142),
            (sgn * 0.168, 0.112, 0.158),
        ]
        parts.append(build_tapered_spike(
            f"ElvenWingUpper_{'R' if sgn > 0 else 'L'}",
            m_silver,
            pts_u,
            [0.013, 0.015, 0.012, 0.007, 0.0018],
            n_seg=8,
        ))
        # Lower golden leaf feather
        pts_l = [
            (sgn * 0.095, -0.088, 0.022),
            (sgn * 0.142, -0.032, 0.048),
            (sgn * 0.168, 0.038, 0.078),
            (sgn * 0.164, 0.092, 0.096),
        ]
        parts.append(build_tapered_spike(
            f"ElvenWingLower_{'R' if sgn > 0 else 'L'}",
            m_gold,
            pts_l,
            [0.010, 0.011, 0.007, 0.0018],
            n_seg=8,
        ))

    # Center front moonstone teardrop gem + gold bezel + 2 side starlight gems
    parts.append(build_faceted_gem("ElvenCenterGem", m_gem, (0.0, -(ry + 0.012), 0.044), rx=0.019, ry=0.011, rz=0.034, sides=6))
    parts.append(build_faceted_gem("ElvenCenterBezel", m_gold, (0.0, -(ry + 0.006), 0.044), rx=0.024, ry=0.010, rz=0.040, sides=6))
    for sgn in (-1.0, 1.0):
        ang = sgn * math.radians(34.0)
        gx = math.sin(ang) * (rx + 0.009)
        gy = -math.cos(ang) * (ry + 0.009)
        parts.append(build_faceted_gem(f"ElvenSideGem_{'R' if sgn > 0 else 'L'}", m_gem, (gx, gy, 0.030), rx=0.010, ry=0.008, rz=0.016, sides=6))

    return parts


def build_dragon_crown():
    """
    Dragon Sovereign Crown centered at local head crown origin (0, 0, 0).
    Obsidian-gold royal war crown with 5 bold swept draconic spires & crimson ruby core.
    """
    m_obsidian = make_mat("DragonObsidian", (0.14, 0.13, 0.18), roughness=0.28, metallic=0.82, coat=0.22)
    m_gold = make_mat("DragonMoltenGold", (0.98, 0.72, 0.20), roughness=0.22, metallic=0.94)
    m_ruby = make_mat(
        "DragonRubyCore",
        (1.0, 0.20, 0.12),
        roughness=0.07,
        metallic=0.12,
        emission_srgb=(1.0, 0.26, 0.10),
        emission_strength=4.2,
        coat=0.65,
    )
    parts = []

    rx = 0.130
    ry = 0.126
    n_ring = 36
    # Full 360 sculpted obsidian crown band with raised front peak
    band_rings = []
    for i in range(n_ring):
        ang = 2.0 * math.pi * i / n_ring
        front_fac = max(0.0, math.cos(ang))
        cx = math.sin(ang) * rx
        cy = -math.cos(ang) * ry
        z_bot = -0.004 - 0.008 * (front_fac ** 2)
        z_top = 0.034 + 0.036 * (front_fac ** 2.6)
        thick = 0.009
        nx = math.sin(ang)
        ny = -math.cos(ang)
        band_rings.append([
            Vector((cx + nx * thick, cy + ny * thick, z_top)),
            Vector((cx - nx * thick, cy - ny * thick, z_top)),
            Vector((cx - nx * thick, cy - ny * thick, z_bot)),
            Vector((cx + nx * thick, cy + ny * thick, z_bot)),
        ])
    parts.append(build_loft_tube("DragonCrownBand", m_obsidian, band_rings, closed_caps=False, cyclic_u=True))

    # Gold beveled lower & upper royal rims
    for rim_name, z_off, r_boost in [("DragonRimBot", -0.004, 0.009), ("DragonRimTop", 0.033, 0.009)]:
        rrings = []
        for i in range(n_ring):
            ang = 2.0 * math.pi * i / n_ring
            front_fac = max(0.0, math.cos(ang))
            cx = math.sin(ang) * (rx + r_boost)
            cy = -math.cos(ang) * (ry + r_boost)
            cz = z_off + (0.034 * (front_fac ** 2.6) if "Top" in rim_name else -0.007 * (front_fac ** 2))
            rad_n = Vector((math.sin(ang), -math.cos(ang), 0.0))
            up_n = Vector((0.0, 0.0, 1.0))
            rad = 0.0055
            rrings.append([
                Vector((cx, cy, cz)) + rad_n * (math.cos(a) * rad) + up_n * (math.sin(a) * rad)
                for a in [k * 2.0 * math.pi / 6 for k in range(6)]
            ])
        parts.append(build_loft_tube(rim_name, m_gold, rrings, closed_caps=False, cyclic_u=True))

    # 5 Dramatic Draconic Horn Spires around the front & temples
    spire_specs = [
        # (angle_deg, height, out_flare, back_sweep, base_rad, mat)
        (0.0, 0.142, 0.018, 0.012, 0.022, m_gold),
        (-36.0, 0.118, 0.036, 0.028, 0.017, m_obsidian),
        (36.0, 0.118, 0.036, 0.028, 0.017, m_obsidian),
        (-78.0, 0.098, 0.048, 0.046, 0.014, m_gold),
        (78.0, 0.098, 0.048, 0.046, 0.014, m_gold),
    ]
    for idx, (deg, h, flare, sweep, brad, smat) in enumerate(spire_specs):
        ang = math.radians(deg)
        nx, ny = math.sin(ang), -math.cos(ang)
        bx, by = nx * (rx + 0.005), ny * (ry + 0.005)
        bz = 0.032 + 0.028 * max(0.0, math.cos(ang)) ** 2
        pts = [
            (bx, by, bz),
            (bx + nx * flare * 0.45, by + ny * flare * 0.45 + sweep * 0.25, bz + h * 0.42),
            (bx + nx * flare * 0.85, by + ny * flare * 0.85 + sweep * 0.65, bz + h * 0.78),
            (bx + nx * flare, by + ny * flare + sweep, bz + h),
        ]
        parts.append(build_tapered_spike(f"DragonSpire_{idx}", smat, pts, [brad, brad * 0.72, brad * 0.36, 0.002], n_seg=8))

    # Central blazing Dragon Ruby Heart + 4 fiery side studs
    parts.append(build_faceted_gem("DragonRubyCenter", m_ruby, (0.0, -(ry + 0.016), 0.040), rx=0.022, ry=0.012, rz=0.032, sides=6))
    parts.append(build_faceted_gem("DragonRubyBezel", m_gold, (0.0, -(ry + 0.009), 0.040), rx=0.028, ry=0.011, rz=0.038, sides=6))
    for deg in (-36.0, 36.0, -78.0, 78.0):
        ang = math.radians(deg)
        sx = math.sin(ang) * (rx + 0.012)
        sy = -math.cos(ang) * (ry + 0.012)
        parts.append(build_faceted_gem(f"DragonStud_{int(deg)}", m_ruby, (sx, sy, 0.020), rx=0.009, ry=0.008, rz=0.013, sides=6))

    return parts


def build_fantasy_stone_arch():
    """
    Grand Royal Stone Road Archway (7.8m wide x 6.0m tall, clear span 5.4m x 4.6m).
    Spans the cobbled roads leading from Crown Forge to outer POIs with hanging warm lanterns!
    """
    m_stone_base = make_mat("ArchStoneDark", (0.34, 0.37, 0.42), roughness=0.76, metallic=0.04)
    m_stone_light = make_mat("ArchStoneWarm", (0.56, 0.54, 0.50), roughness=0.68, metallic=0.04)
    m_gold = make_mat("ArchGoldCrest", (0.94, 0.76, 0.28), roughness=0.26, metallic=0.88)
    m_iron = make_mat("ArchWroughtIron", (0.16, 0.18, 0.22), roughness=0.38, metallic=0.84)
    m_slate = make_mat("ArchSlateRoof", (0.20, 0.34, 0.44), roughness=0.52, metallic=0.14)
    m_lantern = make_mat(
        "ArchLanternGlow",
        (1.0, 0.86, 0.42),
        roughness=0.10,
        metallic=0.05,
        emission_srgb=(1.0, 0.78, 0.30),
        emission_strength=4.5,
    )
    m_moss = make_mat("ArchIvyMoss", (0.24, 0.56, 0.26), roughness=0.72, metallic=0.0)

    parts = []
    pillar_x = 3.25
    arch_center_z = 2.65
    arch_rad = 3.15

    # Twin stepped stone pillars on Left (-X) & Right (+X)
    for sgn in (-1.0, 1.0):
        px = sgn * pillar_x
        tag = "R" if sgn > 0 else "L"
        parts.append(build_beveled_box(f"ArchPlinthBot_{tag}", m_stone_base, (px, 0.0, 0.32), (1.72, 1.72, 0.64), bevel_w=0.07))
        parts.append(build_beveled_box(f"ArchPlinthTop_{tag}", m_stone_light, (px, 0.0, 0.78), (1.44, 1.44, 0.32), bevel_w=0.05))
        parts.append(build_beveled_box(f"ArchShaft_{tag}", m_stone_light, (px, 0.0, 1.98), (1.18, 1.18, 2.15), bevel_w=0.06))
        # Masonry stone courses / gold accent band
        parts.append(build_beveled_box(f"ArchBandMid_{tag}", m_stone_base, (px, 0.0, 1.92), (1.30, 1.30, 0.20), bevel_w=0.04))
        parts.append(build_beveled_box(f"ArchCapital_{tag}", m_stone_base, (px, 0.0, 3.16), (1.52, 1.52, 0.34), bevel_w=0.06))
        parts.append(build_beveled_box(f"ArchGoldCollar_{tag}", m_gold, (px, 0.0, 2.94), (1.28, 1.28, 0.10), bevel_w=0.02))

        # Hanging wrought-iron lantern arm & glowing royal lantern on inner face
        ix = px - sgn * 0.78
        parts.append(build_beveled_box(f"LanternArm_{tag}", m_iron, (ix, 0.0, 3.12), (0.64, 0.09, 0.09), bevel_w=0.015))
        lx = px - sgn * 1.04
        parts.append(build_beveled_box(f"LanternChain_{tag}", m_iron, (lx, 0.0, 2.86), (0.06, 0.06, 0.44), bevel_w=0.01))
        parts.append(build_beveled_box(f"LanternCap_{tag}", m_iron, (lx, 0.0, 2.60), (0.34, 0.34, 0.12), bevel_w=0.03))
        parts.append(build_beveled_box(f"LanternBase_{tag}", m_iron, (lx, 0.0, 2.16), (0.28, 0.28, 0.08), bevel_w=0.02))
        parts.append(build_faceted_gem(f"LanternCore_{tag}", m_lantern, (lx, 0.0, 2.38), rx=0.14, ry=0.14, rz=0.20, sides=6))

        # Lush stylized moss/ivy accent tufts draped near plinth & pillar shoulders
        for mi, (mx, my, mz, ms) in enumerate([
            (px + sgn * 0.48, 0.56, 3.30, (0.48, 0.34, 0.24)),
            (px - sgn * 0.42, -0.58, 0.92, (0.44, 0.28, 0.22)),
        ]):
            parts.append(build_beveled_box(f"ArchMoss_{tag}_{mi}", m_moss, (mx, my, mz), ms, bevel_w=0.07))

    # Semicircular segmented stone voussoir arch (13 distinct beveled stones!)
    n_vous = 13
    for i in range(n_vous):
        u = i / (n_vous - 1)
        ang = math.radians(10.0 + 160.0 * u)
        ax = math.cos(ang) * arch_rad
        az = arch_center_z + math.sin(ang) * arch_rad
        is_key = (i == n_vous // 2)
        s_mat = m_stone_base if (i % 2 == 0 or is_key) else m_stone_light
        w_tang = 0.88 if is_key else 0.72
        h_rad = 1.06 if is_key else 0.78
        depth_y = 1.38 if is_key else 1.24
        rot_y = -(ang - math.pi * 0.5)
        parts.append(build_beveled_box(
            f"ArchVoussoir_{i}",
            s_mat,
            (ax, 0.0, az),
            (w_tang, depth_y, h_rad),
            rot_euler=(0.0, rot_y, 0.0),
            bevel_w=0.06,
        ))

    # Royal Golden Keystone Crest Emblem on BOTH front (-Y) and back (+Y)
    kz = arch_center_z + arch_rad + 0.06
    for y_sgn in (-1.0, 1.0):
        parts.append(build_faceted_gem(f"ArchKeyCrest_{'F' if y_sgn < 0 else 'B'}", m_gold, (0.0, y_sgn * 0.74, kz), rx=0.34, ry=0.10, rz=0.44, sides=6))
        parts.append(build_faceted_gem(f"ArchKeyGem_{'F' if y_sgn < 0 else 'B'}", m_lantern, (0.0, y_sgn * 0.80, kz), rx=0.14, ry=0.08, rz=0.20, sides=6))

    # Sloped fantasy blue-slate gable roof tiles capping the top peak of the arch (/\)
    parts.append(build_beveled_box("ArchRoofL", m_slate, (-1.12, 0.0, kz + 0.56), (2.52, 1.62, 0.24), rot_euler=(0.0, -0.28, 0.0), bevel_w=0.05))
    parts.append(build_beveled_box("ArchRoofR", m_slate, (1.12, 0.0, kz + 0.56), (2.52, 1.62, 0.24), rot_euler=(0.0, 0.28, 0.0), bevel_w=0.05))
    parts.append(build_beveled_box("ArchRoofRidge", m_gold, (0.0, 0.0, kz + 0.90), (0.36, 1.66, 0.22), bevel_w=0.04))
    parts.append(build_beveled_box("ArchRoofFinial", m_gold, (0.0, 0.0, kz + 1.18), (0.28, 0.28, 0.42), bevel_w=0.04))

    return parts


def export_asset(objs, out_glb, bake_name, res=512):
    gpu_utils.bake_ao_and_wire_gltf(
        objs,
        img_name=bake_name,
        size=res,
        samples=16,
        ao_node_samples=16,
        distance=0.45,
        multiply_into_albedo=False,
    )
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {out_glb} ({os.path.getsize(out_glb):,} bytes)")


def render_preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    gpu_utils.enable_optix_gpu(scene, samples=48, use_denoising=True)
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("R16World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.07, 0.11, 0.18, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Studio backdrop floor
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=9.5, depth=0.25, location=(0.0, 0.0, -0.125))
    floor = bpy.context.active_object
    floor.data.materials.append(make_mat("StudioFloor", (0.14, 0.18, 0.24), roughness=0.58, metallic=0.12))

    # Left: RoyalHeroine wearing Moonlight Elven Circlet (close-up scale 1.4x)
    if os.path.exists(HEROINE_GLB):
        bpy.ops.import_scene.gltf(filepath=HEROINE_GLB)
        hero1 = [o for o in bpy.context.selected_objects]
        for o in hero1:
            if o.type == "MESH" and ("Tiara" in o.name):
                o.hide_render = True
            if o.parent is None:
                o.location = Vector((-2.45, 0.35, 0.0))
                o.rotation_euler = Euler((0.0, 0.0, math.radians(16.0)), "XYZ")

    elven = build_elven_crown()
    for o in elven:
        o.location = Vector((-2.45, 0.35 + 0.020, 1.698))
        o.rotation_euler = Euler((0.0, 0.0, math.radians(16.0)), "XYZ")

    # Center: RoyalHeroine wearing Dragon Sovereign Crown
    if os.path.exists(HEROINE_GLB):
        bpy.ops.import_scene.gltf(filepath=HEROINE_GLB)
        hero2 = [o for o in bpy.context.selected_objects]
        for o in hero2:
            if o.type == "MESH" and ("Tiara" in o.name):
                o.hide_render = True
            if o.parent is None:
                o.location = Vector((-1.15, 0.45, 0.0))
                o.rotation_euler = Euler((0.0, 0.0, math.radians(-12.0)), "XYZ")

    dragon = build_dragon_crown()
    for o in dragon:
        o.location = Vector((-1.15, 0.45 + 0.020, 1.698))
        o.rotation_euler = Euler((0.0, 0.0, math.radians(-12.0)), "XYZ")

    # Right: Grand Royal Stone Archway (scaled 0.45 for studio lineup comparison)
    arch = build_fantasy_stone_arch()
    for o in arch:
        o.scale = Vector((0.46, 0.46, 0.46))
        o.location = Vector((1.75, 0.15, 0.0))
        o.rotation_euler = Euler((0.0, 0.0, math.radians(-22.0)), "XYZ")

    # Studio 3-point lighting
    for lname, loc, rot, energy, col in [
        ("KeyLight", (3.8, -5.2, 5.2), (math.radians(52), 0.0, math.radians(32)), 750.0, (1.0, 0.95, 0.88)),
        ("FillLight", (-4.2, -3.4, 3.2), (math.radians(60), 0.0, math.radians(-42)), 260.0, (0.68, 0.82, 1.0)),
        ("RimLight", (0.2, 4.8, 4.4), (math.radians(-48), 0.0, math.radians(180)), 420.0, (0.85, 0.92, 1.0)),
    ]:
        ldata = bpy.data.lights.new(name=lname, type="AREA")
        ldata.energy = energy
        ldata.color = col
        ldata.size = 2.8
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        lobj.location = loc
        lobj.rotation_euler = rot
        link_obj(lobj)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    cam_obj.location = Vector((0.05, -6.45, 2.08))
    direction = Vector((0.0, 0.15, 1.38)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_obj(cam_obj)
    scene.camera = cam_obj

    os.makedirs(os.path.dirname(BLEND_OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    preview_path = os.path.join(PREVIEW_DIR, "round16_assets_preview.png")
    scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW SAVED: {preview_path}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Export Moonlight Elven Circlet
    bpy.ops.wm.read_factory_settings(use_empty=True)
    elven_objs = build_elven_crown()
    export_asset(elven_objs, os.path.join(OUT_DIR, "acc_head_elven_crown.glb"), "ElvenCrown_AO", res=512)

    # 2. Export Dragon Sovereign Crown
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dragon_objs = build_dragon_crown()
    export_asset(dragon_objs, os.path.join(OUT_DIR, "acc_head_dragon_tiara.glb"), "DragonCrown_AO", res=512)

    # 3. Export Grand Royal Stone Archway
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arch_objs = build_fantasy_stone_arch()
    export_asset(arch_objs, os.path.join(OUT_DIR, "fantasy_stone_arch.glb"), "StoneArch_AO", res=512)

    # 4. Render Studio Preview (with RoyalHeroine wearing both crowns + Archway!)
    render_preview()


if __name__ == "__main__":
    main()
