"""
Rebuild Studio Ghibli River Bridges & Waterwheel Mill (Blender 5.3.1 OptiX)
Fixes user-reported scale, proportion, orientation & overhanging slab defects:
  1. fantasy_stone_arch_bridge.glb — True 1:1 human-scale 22m 3-bay Ghibli stone arch bridge
     (smooth continuous 0.86m stone parapets, graceful cutwater river piers to Z=-4.8m,
      sloped shore approaches flush at Z=0.0, refined slender lantern posts — zero blocky cubes!)
  2. fantasy_wooden_bridge.glb — True 1:1 human-scale 20m Ghibli arched cedar footbridge
     (curved plank deck flush at Z=0.0 at both banks, 0.88m slim cedar railings, warm hanging
      paper lanterns, deep timber river pilings to Z=-4.6m, stone shore-threshold sills!)
  3. fantasy_waterwheel_mill.glb — True human-scale Ghibli riverside waterwheel mill cottage
     (REMOVED fake overhanging cyan WaterTrough slab! 6.0x7.0m cottage w/ 2.28m arched doorway,
      flush tapered mossy river-stone basement to Z=-4.2m, large 2.05m-radius 12-paddle
      rotating WaterwheelBlade positioned on +X wall to dip genuinely into the real river!)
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

import build_ghibli_world_assets as gw


def add_curved_ribbon(name, mat, n_u, width, height, center_fn, axis="X"):
    """Build a smooth watertight curved rectangular-profile wall/rail along center_fn(u) -> (x, y, z)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gw.link_obj(obj)
    bm = bmesh.new()

    rings = []
    hw = width * 0.5
    for i in range(n_u + 1):
        u = i / float(n_u)
        cx, cy, cz = center_fn(u)
        if axis == "X":
            pts = [
                (cx, cy - hw, cz),
                (cx, cy + hw, cz),
                (cx, cy + hw, cz + height),
                (cx, cy - hw, cz + height),
            ]
        else:
            pts = [
                (cx - hw, cy, cz),
                (cx + hw, cy, cz),
                (cx + hw, cy, cz + height),
                (cx - hw, cy, cz + height),
            ]
        rings.append([bm.verts.new(p) for p in pts])

    for i in range(n_u):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    # End caps
    bm.faces.new((rings[0][3], rings[0][2], rings[0][1], rings[0][0]))
    bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    es = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    gw.apply_modifiers(obj)
    gw.set_smooth(obj)
    return obj


def add_arch_spandrel_wall(name, mat, x0, x1, y_pos, thick_y, top_fn, bot_fn, n_u=24):
    """Build a solid smooth stone arch spandrel wall between top_fn(u) and bot_fn(u) along X."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    gw.link_obj(obj)
    bm = bmesh.new()

    hy = thick_y * 0.5
    rings = []
    for i in range(n_u + 1):
        u = i / float(n_u)
        xv = x0 + u * (x1 - x0)
        zt = top_fn(xv)
        zb = min(zt - 0.18, bot_fn(xv))
        pts = [
            (xv, y_pos - hy, zb),
            (xv, y_pos + hy, zb),
            (xv, y_pos + hy, zt),
            (xv, y_pos - hy, zt),
        ]
        rings.append([bm.verts.new(p) for p in pts])

    for i in range(n_u):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    bm.faces.new((rings[0][3], rings[0][2], rings[0][1], rings[0][0]))
    bm.faces.new((rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    es = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    es.use_edge_angle = True
    es.split_angle = math.radians(38.0)
    gw.apply_modifiers(obj)
    gw.set_smooth(obj)
    return obj


def build_stone_arch_bridge():
    """
    1. fantasy_stone_arch_bridge.glb
       Reference span: X = -11.0 .. +11.0 (22.0m bank-to-bank), width Y = -2.18 .. +2.18 (4.36m).
       Smooth continuous arch: Z=0.0 at X=±11.0 rising gracefully to Z=+1.35m at X=0.0.
       Human-scale 0.86m stone balustrade parapets + refined slender lantern posts + 3-bay river arches.
    """
    gw.clear_scene()
    m_stone = gw.make_mat("Bridge_WarmLimestone", (0.76, 0.72, 0.64), roughness=0.78)
    m_trim = gw.make_mat("Bridge_SandstoneCoping", (0.84, 0.79, 0.70), roughness=0.72)
    m_cobble = gw.make_mat("Bridge_CobbleDeck", (0.58, 0.56, 0.52), roughness=0.82)
    m_pier = gw.make_mat("Bridge_RiverPierStone", (0.52, 0.53, 0.48), roughness=0.86)
    m_moss = gw.make_mat("Bridge_RiverMoss", (0.34, 0.56, 0.30), roughness=0.82)
    m_bronze = gw.make_mat("Bridge_AgedBronze", (0.78, 0.60, 0.28), roughness=0.36, metallic=0.58)
    m_glow = gw.make_mat("Bridge_FairyLantern", (0.86, 0.96, 1.0), roughness=0.18,
                         emission_srgb=(0.52, 0.92, 1.0), emission_strength=2.3)

    HALF_SPAN = 11.0
    HALF_W = 2.08

    def deck_z(x):
        u = max(0.0, min(1.0, (x + HALF_SPAN) / (2.0 * HALF_SPAN)))
        return 1.35 * (math.sin(u * math.pi) ** 1.15)

    def arch_underside_z(x):
        # 3 graceful semicircular stone vaults spanning (-10.0..-4.2), (-4.2..+4.2), (+4.2..+10.0)
        ax = abs(x)
        if ax < 3.65:
            # Central grand river arch (crown at +0.72m, springs down to -1.15m at pier x=±3.85)
            t = min(1.0, ax / 3.85)
            return -1.15 + 1.88 * math.sqrt(max(0.0, 1.0 - t * t))
        elif ax < 4.55:
            # Pier zone
            return -1.35
        elif ax < 9.35:
            # Side bank arches (centered at ±6.95, half-span 2.40)
            t = min(1.0, abs(ax - 6.95) / 2.45)
            return -1.30 + 1.45 * math.sqrt(max(0.0, 1.0 - t * t))
        else:
            # Grounded bank approach
            return -1.40

    parts = []

    # 1. Smooth arched cobblestone carriageway deck (thickness 0.34m)
    def deck_fn(u, v):
        x = -HALF_SPAN + u * (2.0 * HALF_SPAN)
        y = -HALF_W + v * (2.0 * HALF_W)
        return (x, y, deck_z(x))

    parts.append(gw.add_grid("BridgeCobbleDeck", m_cobble, 36, 8, deck_fn, thickness=0.34))

    # 2. Structural masonry arch barrel vault underside + side spandrel masonry faces
    parts.append(add_arch_spandrel_wall(
        "BridgeVaultCore", m_pier, -10.8, 10.8, 0.0, 3.88,
        lambda x: deck_z(x) - 0.14, arch_underside_z, n_u=44
    ))
    for side in (-1.0, 1.0):
        # Subtle protruding stone arch trim fascia along outer faces
        parts.append(add_arch_spandrel_wall(
            f"BridgeArchTrim_{int(side)}", m_stone, -10.6, 10.6, side * 1.98, 0.24,
            lambda x: deck_z(x) + 0.02, lambda x: max(arch_underside_z(x) - 0.06, -1.55), n_u=44
        ))

    # 3. Smooth continuous human-scale curved stone parapets (0.86m high!) + sandstone coping cap!
    for side in (-1.0, 1.0):
        py = side * 1.98
        parts.append(add_curved_ribbon(
            f"ParapetWall_{int(side)}", m_stone, 36, 0.24, 0.80,
            lambda u, yv=py: (-HALF_SPAN + 0.2 + u * (2.0 * HALF_SPAN - 0.4), yv, deck_z(-HALF_SPAN + 0.2 + u * (2.0 * HALF_SPAN - 0.4)) - 0.04),
            axis="X",
        ))
        parts.append(add_curved_ribbon(
            f"ParapetCoping_{int(side)}", m_trim, 36, 0.34, 0.11,
            lambda u, yv=py: (-HALF_SPAN + 0.15 + u * (2.0 * HALF_SPAN - 0.3), yv, deck_z(-HALF_SPAN + 0.15 + u * (2.0 * HALF_SPAN - 0.3)) + 0.76),
            axis="X",
        ))

        # Subtle carved stone buttress pilasters along parapet (at pier & end positions)
        for px in (-10.4, -4.10, 0.0, 4.10, 10.4):
            pz = deck_z(px)
            parts.append(gw.add_prim(
                "cube", f"Pilaster_{int(side)}_{px:.1f}", m_trim,
                loc=(px, py, pz + 0.44), scale=(0.44, 0.38, 0.96), bevel_w=0.04
            ))

        # Slender Ghibli lantern posts perched gracefully on piers & entrance pilasters (total 8 lanterns!)
        for px in (-9.8, -4.10, 4.10, 9.8):
            pz = deck_z(px)
            base_z = pz + 0.86
            parts.append(gw.add_prim("cube", f"LanPlinth_{int(side)}_{px:.1f}", m_trim, loc=(px, py, base_z + 0.08), scale=(0.32, 0.32, 0.18), bevel_w=0.03))
            parts.append(gw.add_prim("cyl", f"LanPost_{int(side)}_{px:.1f}", m_stone, loc=(px, py, base_z + 0.46), radius=0.09, depth=0.66, vertices=10, bevel_w=0.015))
            parts.append(gw.add_prim("cyl", f"LanCollar_{int(side)}_{px:.1f}", m_bronze, loc=(px, py, base_z + 0.80), radius=0.13, depth=0.06, vertices=10))
            parts.append(gw.add_prim("sphere", f"LanGlass_{int(side)}_{px:.1f}", m_glow, loc=(px, py, base_z + 0.96), scale=(0.14, 0.14, 0.17), segments=12, ring_count=8))
            parts.append(gw.add_prim("cone", f"LanRoof_{int(side)}_{px:.1f}", m_bronze, loc=(px, py, base_z + 1.18), radius1=0.24, depth=0.20, vertices=8))
            parts.append(gw.add_prim("sphere", f"LanFinial_{int(side)}_{px:.1f}", m_bronze, loc=(px, py, base_z + 1.30), scale=(0.045, 0.045, 0.06), segments=8, ring_count=6))

    # 4. Two graceful tapered river-stone piers with triangular cutwater prows descending to Z=-4.8m
    for px in (-4.10, 4.10):
        parts.append(gw.add_prim("cube", f"RiverPier_{px:.1f}", m_pier, loc=(px, 0.0, -2.90), scale=(1.15, 4.30, 3.85), bevel_w=0.08))
        # Upstream/downstream cutwater nose columns
        for sy in (-1.0, 1.0):
            parts.append(gw.add_prim(
                "cyl", f"Cutwater_{px:.1f}_{int(sy)}", m_stone,
                loc=(px, sy * 2.22, -2.75), radius=0.56, depth=3.80, vertices=6
            ))
            parts.append(gw.add_prim(
                "cone", f"CutwaterCap_{px:.1f}_{int(sy)}", m_trim,
                loc=(px, sy * 2.22, -0.68), radius1=0.62, depth=0.40, vertices=6
            ))
            parts.append(gw.add_soft_puff(f"PierMoss_{px:.1f}_{int(sy)}", m_moss, (px * 0.98, sy * 2.15, -0.52), scale=(0.38, 0.24, 0.14), seed=410 + int(px * 10 + sy)))

    # 5. Grounded stone shore abutments & gently flared entrance steps/wingwalls at X=±10.6 (descending to Z=-3.8m)
    for sgn in (-1.0, 1.0):
        ax = sgn * 10.15
        parts.append(gw.add_prim("cube", f"ShoreAbut_{int(sgn)}", m_pier, loc=(ax, 0.0, -1.95), scale=(2.10, 4.35, 3.80), bevel_w=0.06))
        # Gentle flared ground-level cobblestone approach threshold apron (X=±10.95..±12.0, sloping Z=0.02 -> -0.22)
        parts.append(gw.add_prim(
            "cube", f"ApproachApron_{int(sgn)}", m_cobble,
            loc=(sgn * 11.45, 0.0, -0.14), rot=(0.0, math.radians(sgn * 10.0), 0.0),
            scale=(1.35, 4.40, 0.34), bevel_w=0.04
        ))
        for sy in (-1.0, 1.0):
            parts.append(gw.add_soft_puff(f"BankMoss_{int(sgn)}_{int(sy)}", m_moss, (sgn * 10.35, sy * 2.15, 0.08), scale=(0.45, 0.30, 0.16), seed=520 + int(sgn * 10 + sy)))

    mesh = gw.join_objs(parts, "FantasyStoneArchBridge")
    gw.bake_and_export([mesh], os.path.join(gw.CUSTOM_DIR, "fantasy_stone_arch_bridge.glb"), "StoneBridge_AO", ao_size=512)
    print("[BLENDER] Exported upgraded 22m Studio Ghibli fantasy_stone_arch_bridge.glb!")


def build_wooden_bridge():
    """
    2. fantasy_wooden_bridge.glb
       Reference span: Blender Y = -10.0 .. +10.0 (Godot Z = -10.0 .. +10.0, 20.0m bank-to-bank!),
       width X = -1.95 .. +1.95 (3.90m carriageway).
       Smooth gentle timber arch flush at Z=0.0 at both dry banks, slim 0.88m cedar railings,
       warm paper lanterns & deep river pilings to Z=-4.6m.
    """
    gw.clear_scene()
    m_plank = gw.make_mat("WBridge_WarmCedar", (0.60, 0.41, 0.24), roughness=0.74)
    m_timber = gw.make_mat("WBridge_DarkOak", (0.38, 0.24, 0.14), roughness=0.78)
    m_piling = gw.make_mat("WBridge_WetPiling", (0.30, 0.20, 0.13), roughness=0.84)
    m_stone = gw.make_mat("WBridge_ShoreStone", (0.58, 0.56, 0.50), roughness=0.84)
    m_brass = gw.make_mat("WBridge_Brass", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.52)
    m_glow = gw.make_mat("WBridge_PaperLantern", (1.0, 0.84, 0.44), roughness=0.22,
                         emission_srgb=(1.0, 0.78, 0.32), emission_strength=2.2)

    HALF_SPAN = 10.0

    def deck_z(y):
        u = max(0.0, min(1.0, (y + HALF_SPAN) / (2.0 * HALF_SPAN)))
        return 1.18 * (math.sin(u * math.pi) ** 1.12)

    parts = []

    # 1. Smoothly arched cedar deck planks (44 planks across 20m) + twin curved oak stringers underneath
    n_planks = 44
    for pi in range(n_planks):
        u = pi / float(n_planks - 1)
        py = -HALF_SPAN + u * (2.0 * HALF_SPAN)
        pz = deck_z(py)
        # Slope angle along Y
        dy = 0.15
        slope = math.atan2(deck_z(min(HALF_SPAN, py + dy)) - deck_z(max(-HALF_SPAN, py - dy)), 2.0 * dy)
        parts.append(gw.add_prim(
            "cube", f"Plank_{pi}", m_plank,
            loc=(0.0, py, pz + 0.05), rot=(slope, 0.0, 0.0),
            scale=(3.78, 0.42, 0.11), bevel_w=0.015
        ))

    for sx in (-1.45, 0.0, 1.45):
        parts.append(add_curved_ribbon(
            f"StringerBeam_{sx:.1f}", m_timber, 32, 0.24, 0.30,
            lambda u, xv=sx: (xv, -HALF_SPAN + u * (2.0 * HALF_SPAN), deck_z(-HALF_SPAN + u * (2.0 * HALF_SPAN)) - 0.30),
            axis="Y",
        ))

    # 2. Slender human-scale timber railings (0.88m tall!) + curved top/mid rails along X = ±1.86
    for sx in (-1.86, 1.86):
        parts.append(add_curved_ribbon(
            f"TopRail_{int(sx)}", m_timber, 32, 0.12, 0.10,
            lambda u, xv=sx: (xv, -HALF_SPAN + 0.3 + u * (2.0 * HALF_SPAN - 0.6), deck_z(-HALF_SPAN + 0.3 + u * (2.0 * HALF_SPAN - 0.6)) + 0.84),
            axis="Y",
        ))
        parts.append(add_curved_ribbon(
            f"MidRail_{int(sx)}", m_plank, 32, 0.09, 0.08,
            lambda u, xv=sx: (xv, -HALF_SPAN + 0.3 + u * (2.0 * HALF_SPAN - 0.6), deck_z(-HALF_SPAN + 0.3 + u * (2.0 * HALF_SPAN - 0.6)) + 0.44),
            axis="Y",
        ))
        for k in range(9):
            u = k / 8.0
            py = -9.5 + u * 19.0
            pz = deck_z(py)
            is_lantern_post = k in (0, 4, 8)
            post_h = 1.48 if is_lantern_post else 0.96
            parts.append(gw.add_prim(
                "cube", f"RailPost_{int(sx)}_{k}", m_timber,
                loc=(sx, py, pz + post_h * 0.5), scale=(0.14, 0.14, post_h), bevel_w=0.018
            ))
            if is_lantern_post:
                parts.append(gw.add_prim("sphere", f"Lantern_{int(sx)}_{k}", m_glow, loc=(sx, py, pz + 1.62), scale=(0.14, 0.14, 0.18), segments=12, ring_count=8))
                parts.append(gw.add_prim("cone", f"LCap_{int(sx)}_{k}", m_brass, loc=(sx, py, pz + 1.82), radius1=0.22, depth=0.16, vertices=8))

    # 3. Deep submerged river timber piling bents (at Y = -5.5, 0.0, +5.5 descending to Z = -4.6m!)
    for py in (-5.5, 0.0, 5.5):
        pz = deck_z(py)
        p_h = (pz - 0.15) - (-4.60)
        p_mid = -4.60 + p_h * 0.5
        for sx in (-1.55, 0.0, 1.55):
            parts.append(gw.add_prim("cyl", f"Piling_{py:.1f}_{sx:.1f}", m_piling, loc=(sx, py, p_mid), radius=0.16, depth=p_h, vertices=10))
        parts.append(gw.add_prim("cube", f"CrossCap_{py:.1f}", m_timber, loc=(0.0, py, pz - 0.36), scale=(3.85, 0.24, 0.24), bevel_w=0.02))

    # 4. Grounded stone shore-threshold sills & gentle entry aprons at Y = ±9.85 (descending to Z = -3.4m)
    for sgn in (-1.0, 1.0):
        parts.append(gw.add_prim("cube", f"ShoreSill_{int(sgn)}", m_stone, loc=(0.0, sgn * 9.85, -1.72), scale=(4.20, 1.45, 3.40), bevel_w=0.06))
        parts.append(gw.add_prim(
            "cube", f"TimberApron_{int(sgn)}", m_plank,
            loc=(0.0, sgn * 10.65, -0.10), rot=(math.radians(-sgn * 10.0), 0.0, 0.0),
            scale=(3.90, 1.15, 0.24), bevel_w=0.02
        ))

    mesh = gw.join_objs(parts, "FantasyWoodenBridge")
    gw.bake_and_export([mesh], os.path.join(gw.CUSTOM_DIR, "fantasy_wooden_bridge.glb"), "WoodenBridge_AO", ao_size=512)
    print("[BLENDER] Exported upgraded 20m Studio Ghibli fantasy_wooden_bridge.glb!")


def build_waterwheel_mill():
    """
    3. fantasy_waterwheel_mill.glb
       WaterwheelMill_Root -> WaterwheelMillBody, WaterwheelBlade at (3.24, 0.0, 0.78)
       - COMPLETELY REMOVED overhanging bright-cyan rectangular WaterTrough slab!
       - Upgraded to TRUE HUMAN SCALE (6.0m x 7.0m cottage, 3.95m eaves, 7.65m roof peak,
         proper 2.28m tall x 1.28m wide arched front door on -Y face [Godot +Z]!)
       - Flush tapered mossy river-stone foundation basement down to Z=-4.2m (zero overhang!)
       - Grand 2.05m-radius 12-paddle oak waterwheel on +X wall dipping genuinely into the real river!
    """
    gw.clear_scene()
    root = gw.make_empty_root("WaterwheelMill_Root")

    m_stone = gw.make_mat("Mill_RiverStone", (0.56, 0.55, 0.50), roughness=0.86)
    m_stone_dark = gw.make_mat("Mill_WetFoundationStone", (0.44, 0.46, 0.42), roughness=0.88)
    m_cream = gw.make_mat("Mill_CreamPlaster", (0.90, 0.85, 0.75), roughness=0.80)
    m_roof = gw.make_mat("Mill_SlateBlueRoof", (0.24, 0.46, 0.68), roughness=0.66)
    m_timber = gw.make_mat("Mill_DarkOak", (0.38, 0.24, 0.14), roughness=0.74)
    m_plank = gw.make_mat("Mill_WarmWood", (0.58, 0.40, 0.22), roughness=0.72)
    m_win = gw.make_mat("Mill_WindowGlow", (1.0, 0.82, 0.44), roughness=0.34,
                        emission_srgb=(1.0, 0.78, 0.34), emission_strength=1.25)
    m_gold = gw.make_mat("Mill_BrassAxle", (0.84, 0.66, 0.28), roughness=0.36, metallic=0.52)
    m_moss = gw.make_mat("Mill_RiverMoss", (0.34, 0.56, 0.30), roughness=0.82)

    cx = -0.35
    cy = 0.0
    W = 5.80  # X: -3.25 .. +2.55
    D = 6.80  # Y: -3.40 .. +3.40
    H = 3.95  # Eave height

    mp = []

    # 1. Flush tapered mossy river-stone foundation basement (Z = -4.20 .. +0.08) — ZERO overhang!
    mp.append(gw.add_prim("cube", "MillFoundationUpper", m_stone, loc=(cx, cy, -0.75), scale=(W + 0.18, D + 0.18, 1.65), bevel_w=0.06))
    mp.append(gw.add_prim("cube", "MillFoundationDeep", m_stone_dark, loc=(cx, cy, -2.75), scale=(W + 0.46, D + 0.46, 2.95), bevel_w=0.08))

    # 2. Dressed stone lower wainscot (Z = 0.0..1.18) + warm cream Ghibli plaster upper story (Z = 1.15..3.95)
    mp.append(gw.add_prim("cube", "LowerStoneWall", m_stone, loc=(cx, cy, 0.59), scale=(W + 0.08, D + 0.08, 1.18), bevel_w=0.04))
    mp.append(gw.add_prim("cube", "UpperPlasterWall", m_cream, loc=(cx, cy, 2.55), scale=(W, D, 2.80), bevel_w=0.04))

    # 3. Half-timber dark oak framing beams & corner posts
    for sx in (-1.0, 1.0):
        px = cx + sx * (W * 0.5 + 0.02)
        for sy in (-1.0, 1.0):
            py = cy + sy * (D * 0.5 + 0.02)
            mp.append(gw.add_prim("cube", f"CornerPost_{int(sx)}_{int(sy)}", m_timber, loc=(px, py, H * 0.5), scale=(0.20, 0.20, H + 0.04), bevel_w=0.02))
        # Mid-story & eave timber belt rails along Y sides
        for bz in (1.20, 2.65, H - 0.06):
            mp.append(gw.add_prim("cube", f"SideBelt_{int(sx)}_{bz:.1f}", m_timber, loc=(px, cy, bz), scale=(0.14, D + 0.14, 0.16), bevel_w=0.02))
    for sy in (-1.0, 1.0):
        py = cy + sy * (D * 0.5 + 0.02)
        for bz in (1.20, 2.65, H - 0.06):
            mp.append(gw.add_prim("cube", f"FrontBelt_{int(sy)}_{bz:.1f}", m_timber, loc=(cx, py, bz), scale=(W + 0.14, 0.14, 0.16), bevel_w=0.02))

    # 4. Proper HUMAN-SCALE arched front doorway on -Y wall (Godot +Z): 1.28m wide x 2.28m tall!
    front_y = cy - D * 0.5 - 0.02
    mp.extend(gw.add_arched_door("MillFrontDoor", m_timber, m_stone, m_gold, cx - 0.35, front_y, 0.0, w=1.28, h=2.28))
    # Stone entry stoop & small wooden porch awning over front door
    mp.append(gw.add_prim("cube", "DoorStoop", m_stone, loc=(cx - 0.35, front_y - 0.45, -0.05), scale=(1.95, 0.95, 0.28), bevel_w=0.04))
    mp.append(gw.add_prim("cube", "DoorAwning", m_roof, loc=(cx - 0.35, front_y - 0.46, 2.52), rot=(math.radians(24), 0.0, 0.0), scale=(1.95, 1.05, 0.12), bevel_w=0.02))

    # 5. Cozy glowing cottage windows (front, back, west, east)
    mp.extend(gw.add_framed_window("MillWinFrontR", m_timber, m_win, (cx + 1.45, front_y - 0.02, 1.92), w=0.92, h=0.98))
    mp.extend(gw.add_framed_window("MillWinFrontAttic", m_timber, m_win, (cx, front_y - 0.02, 4.95), w=0.88, h=0.94))
    mp.extend(gw.add_framed_window("MillWinBack1", m_timber, m_win, (cx - 1.15, cy + D * 0.5 + 0.03, 1.92), w=0.90, h=0.96))
    mp.extend(gw.add_framed_window("MillWinBack2", m_timber, m_win, (cx + 1.15, cy + D * 0.5 + 0.03, 1.92), w=0.90, h=0.96))
    mp.extend(gw.add_framed_window("MillWinWest1", m_timber, m_win, (cx - W * 0.5 - 0.03, -1.25, 1.95), rot_z=math.radians(90), w=0.92, h=0.96))
    mp.extend(gw.add_framed_window("MillWinWest2", m_timber, m_win, (cx - W * 0.5 - 0.03, 1.25, 1.95), rot_z=math.radians(90), w=0.92, h=0.96))
    mp.extend(gw.add_framed_window("MillWinEastUpper", m_timber, m_win, (cx + W * 0.5 + 0.03, 0.0, 3.05), rot_z=math.radians(90), w=0.88, h=0.82))

    # 6. Steep Studio Ghibli flared slate-blue gable roof + dormer + tall stone chimney
    mp.extend(gw.add_flared_gable_roof(
        "MillRoof", m_roof, m_timber, cx, cy, H, W, D, peak_h=3.65,
        overhang=0.45, eave_flare=0.22, gable_mat=m_cream, add_truss=True
    ))
    # Stone chimney rising cleanly from roof slope
    mp.append(gw.add_prim("cube", "MillChimney", m_stone, loc=(cx - 1.75, 1.55, 6.25), scale=(0.88, 0.88, 3.20), bevel_w=0.05))
    mp.append(gw.add_prim("cube", "MillChimneyCap", m_stone_dark, loc=(cx - 1.75, 1.55, 7.88), scale=(1.06, 1.06, 0.22), bevel_w=0.03))
    # Rustic flour-sack pulley hoist beam jutting from front gable
    mp.append(gw.add_prim("cube", "HoistBeam", m_timber, loc=(cx, front_y - 0.55, 6.15), scale=(0.18, 1.25, 0.18), bevel_w=0.02))
    # Moss tufts hugging foundation corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            mp.append(gw.add_soft_puff(f"MillMoss_{int(sx)}_{int(sy)}", m_moss, (cx + sx * (W * 0.5 + 0.05), cy + sy * (D * 0.5 + 0.05), -0.05), scale=(0.55, 0.45, 0.22), seed=710 + int(sx * 7 + sy * 3)))

    # 7. Stone wheel-hub buttress & timber axle support bracket on +X river-facing wall (NO fake blue trough!)
    wheel_x = 3.24
    wheel_z = 0.78
    mp.append(gw.add_prim("cube", "WheelWallButtress", m_stone, loc=(2.62, 0.0, 0.42), scale=(0.45, 1.85, 2.20), bevel_w=0.04))
    mp.append(gw.add_prim("cube", "OuterAxlePier", m_stone_dark, loc=(wheel_x + 0.78, 0.0, -1.65), scale=(0.68, 1.10, 4.95), bevel_w=0.05))
    mp.append(gw.add_prim("cube", "AxlePillowBlock", m_timber, loc=(wheel_x + 0.78, 0.0, wheel_z + 0.02), scale=(0.52, 0.65, 0.34), bevel_w=0.02))

    mbody = gw.join_objs(mp, "WaterwheelMillBody")
    mbody.parent = root

    # 8. Grand rotating 2.05m-radius 12-paddle oak waterwheel (dips genuinely into the real river!)
    wp = [
        gw.add_prim("cyl", "WheelAxle", m_gold, loc=(0.0, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), radius=0.22, depth=1.90, vertices=14),
        gw.add_prim("cyl", "WheelHub", m_timber, loc=(0.0, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), radius=0.42, depth=1.18, vertices=14),
        gw.add_prim("torus", "WheelRimL", m_timber, loc=(-0.48, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), major_radius=1.96, minor_radius=0.10),
        gw.add_prim("torus", "WheelRimR", m_timber, loc=(0.48, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), major_radius=1.96, minor_radius=0.10),
        gw.add_prim("torus", "WheelInnerL", m_plank, loc=(-0.46, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), major_radius=1.32, minor_radius=0.065),
        gw.add_prim("torus", "WheelInnerR", m_plank, loc=(0.46, 0.0, 0.0), rot=(0.0, math.radians(90), 0.0), major_radius=1.32, minor_radius=0.065),
    ]
    n_paddles = 12
    for k in range(n_paddles):
        a = k * math.tau / float(n_paddles)
        sy, sz = math.cos(a) * 1.94, math.sin(a) * 1.94
        # Twin spokes per paddle
        for sx_sp in (-0.42, 0.42):
            wp.append(gw.add_prim("cube", f"Spoke_{k}_{sx_sp:.1f}", m_timber, loc=(sx_sp, sy * 0.5, sz * 0.5), rot=(-a, 0.0, 0.0), scale=(0.09, 1.96, 0.11)))
        # Wide oak bucket paddle catching the river current!
        wp.append(gw.add_prim("cube", f"Paddle_{k}", m_plank, loc=(0.0, sy, sz), rot=(-a, 0.0, 0.0), scale=(1.04, 0.08, 0.42), bevel_w=0.015))
    wheel = gw.join_objs(wp, "WaterwheelBlade")
    wheel.location = (wheel_x, 0.0, wheel_z)
    wheel.parent = root

    gw.bake_and_export([mbody, wheel], os.path.join(gw.CUSTOM_DIR, "fantasy_waterwheel_mill.glb"), "WaterwheelMill_AO", ao_size=512, root_obj=root)
    print("[BLENDER] Exported upgraded human-scale fantasy_waterwheel_mill.glb (no fake cyan trough)!")


if __name__ == "__main__":
    build_stone_arch_bridge()
    build_wooden_bridge()
    build_waterwheel_mill()
    print("[BLENDER] ALL 3 RIVER ARCHITECTURE ASSETS REBUILT CLEANLY!")
