#!/usr/bin/env python3
"""Generate q3r_p25reveal "Project 25 Reveal": deathmatch in the hall where
Project 25 is shown for the first time.

Stage 1: the playable hall with its own shader (scripts/q3r_p25reveal.shader),
generated textures (LED screens, stage, sketches) and two models of Project 25.

The layout is open and fast. There are few obstacles, and every raised part can
be driven onto and dropped off.

- The main hall is 4864 x 3584 and 1280 high. In the middle stands the round
  stage: r 640, 24 high, with a lit edge you can drive over. On its turntable
  Project 25 turns (func_rotating). Above it hangs an LED cube.
- East and west: galleries 224 high along the walls with an LED screen each.
  Two ramps (15 degrees) run from the hall floor up to the gallery. Between the
  ramps the inner edge is open: drop off, or drive underneath (clearance 200).
  The railgun is on the east gallery, the rocket launcher on the west.
- The four hall corners have banks, so cars turn there without stopping.
- South: the tribune with the crowd behind a sponsor barrier.
- North: the main LED wall. Two gates lead backstage: the garage (west, with
  car lifts, mega health) and the design studio (east, with the clay model,
  quad). An opening by the hall wall joins the two into a short loop.

Writes baseq3r/maps/q3r_p25reveal.map, scripts/q3r_p25reveal.shader and .arena,
textures/q3r_p25reveal/, models/mapobjects/q3r_p25reveal/ and
docs/maps/p25reveal/ (layout and validation).
Run with Python 3 + numpy + scipy + Pillow.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
from q3r_mapgen import fitted   # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
NAME = "q3r_p25reveal"
TEX = "q3r_p25reveal/"
MODELS = "models/mapobjects/q3r_p25reveal"
DETAIL = 134217728

HX = 2432.0                   # inner half width of the hall (x)
HS, HN = -1920.0, 1664.0      # hall from the tribune barrier (south) to the north wall
ROOF = 1280.0
WALL = 128.0
BS_N, BS_TOP = 2688.0, 320.0  # backstage: from the north wall to y 2688, ceiling 320
TRIB_S = -2880.0              # back of the tribune
STAGE = (0.0, -128.0)
STAGE_R, STAGE_RB, STAGE_H = 560.0, 640.0, 24.0      # top radius, foot radius, height
TURN_R, TURN_RB, TURN_H = 240.0, 272.0, 40.0          # turntable
CAR_R = 72.0                  # solid column round the show car
GAL_X, GAL_Y, GAL_H = 1920.0, 896.0, 224.0           # galleries: x from 1920 to the wall, y +-896
RAMP_X, RAMP_Y = 1120.0, 512.0                        # ramps: x from 1120 to 1920, |y| 512..896
DOORS = ((-1728.0, -1088.0), (1088.0, 1728.0))        # gates to backstage
DOOR_H = 256.0
PART_Y = 2240.0               # backstage partition from here to the north wall
BANK_D, BANK_H = 520.0, 96.0  # corner banks
BARRIER_H = 76.0

BRUSHES, ENTITIES, SOLIDS, FOOT = [], [], [], []
OUT = BRUSHES


# ---------------------------------------------------------------- brush basics

def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def plane(normal, point):
    up = (1, 0, 0) if abs(normal[0]) < 1e-9 and abs(normal[1]) < 1e-9 else (0, 0, 1)
    t1 = cross(up, normal)
    t2 = cross(normal, t1)
    size = max(abs(c) for c in t1 + t2)
    return (point, tuple(p + c * 128 / size for p, c in zip(point, t2)),
            tuple(p + c * 128 / size for p, c in zip(point, t1)))


def num(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def face(points, material, detail=True, tex=None):
    p = " ".join("( %s )" % " ".join(num(v) for v in xyz) for xyz in points)
    t = "0 0 0 0.5 0.5" if tex is None else "%s %s 0 %s %s" % tuple(num(v) for v in tex)
    return f"{p} {material} {t} {DETAIL if detail else 0} 0 0"


def hull(points, top, side=None, bot="common/caulk", detail=True, solid=True, fit=None):
    """Convex brush round the points. Faces up get top, down bot, the rest side.
    fit: {normal: (material, (xo, yo, ss, ts))} for faces that carry a picture."""
    pts = np.array(points, dtype=float)
    h = ConvexHull(pts)
    uniq = []
    for eq in h.equations:
        n, d = eq[:3] / np.linalg.norm(eq[:3]), float(-eq[3]) / np.linalg.norm(eq[:3])
        if not any(np.allclose(n, m, atol=1e-5) and abs(d - e) < 0.05 for m, e in uniq):
            uniq.append((n, d))
    faces, solid_planes = [], []
    for n, d in uniq:
        n = tuple(float(c) for c in n)
        p = tuple(c * d for c in n)
        mat = top if n[2] > 0.7 else bot if n[2] < -0.7 else (side or top)
        tex = None
        for fn, (fmat, ftex) in (fit or {}).items():
            if dot(fn, n) > 0.999:
                mat, tex = fmat, ftex
        faces.append(face(plane(n, p), TEX + mat if "/" not in mat else mat, detail, tex))
        solid_planes.append((n, d))
    OUT.append("{\n" + "\n".join(faces) + "\n}")
    if solid and OUT is BRUSHES:
        SOLIDS.append(solid_planes)
        FOOT.append((pts[:, :2], float(pts[:, 2].max()), top))


def box(x0, y0, z0, x1, y1, z1, top, side=None, bot="common/caulk", **kw):
    hull([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], top, side, bot, **kw)


def prism(xy, z0, z1, top, side=None, bot="common/caulk", **kw):
    hull([(x, y, z) for x, y in xy for z in (z0, z1)], top, side, bot, **kw)


def ngon(cx, cy, r, n, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * k / n), cy + r * math.sin(phase + 2 * math.pi * k / n))
            for k in range(n)]


def beam(a, b, w, mat, **kw):
    d = np.subtract(b, a)
    d = d / np.linalg.norm(d)
    u = np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, (1, 0, 0))
    u = u / np.linalg.norm(u)
    v = np.cross(d, u)
    pts = [tuple(np.add(p, s * w / 2 * u + t * w / 2 * v)) for p in (a, b) for s in (-1, 1) for t in (-1, 1)]
    hull(pts, mat, **kw)


def entity(classname, x, y, z, **keys):
    fields = {"classname": classname, "origin": f"{num(x)} {num(y)} {num(z)}", **keys}
    ENTITIES.append(fields)
    return fields


def brush_entity(classname, **keys):
    global OUT
    ent = {"classname": classname, **keys, "_brushes": []}
    ENTITIES.append(ent)
    OUT = ent["_brushes"]
    return ent


def end_entity():
    global OUT
    OUT = BRUSHES


def light(x, y, z, value, rgb=(1, 0.95, 0.88), shadow=True, cone=None, size=None, **kw):
    """A light entity (kept in the BSP with -keeplights for the lamp shadows of
    the renderer, r_lampShadows). shadow=False: no car shadows from it (a wash
    or accent light; "_q3r_shadowrange" 1 leaves it out). cone: the shadow map
    of a high lamp looks straight down with that radius on the floor instead
    of the wide 120 degrees of a point light: finer shadows under it. The
    baked light is the same either way (q3map2 ignores these keys). size: how
    wide the light is ("_q3r_lampsize", a strip or a panel): the renderer
    makes the shadow softer away from the car, the wider the light."""
    if size:
        kw["_q3r_lampsize"] = num(size)
    if not shadow:
        kw["_q3r_shadowrange"] = "1"
    elif cone:
        kw["_q3r_spotorigin"] = f"{num(x)} {num(y)} 0"
        kw["radius"] = num(cone / 1.25)
    entity("light", x, y, z, light=str(value), _color=" ".join(num(c) for c in rgb), **kw)


def panel(x0, y0, z0, x1, y1, z1, facing, mat, img, frame="frame", **kw):
    """A box whose face towards facing ('+x', '-x', '+y', '-y') shows the
    picture img = (w, h) once, unmirrored; the other faces get frame."""
    n = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0)}[facing]
    right = (-n[1], n[0])     # seen from the front
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    front = [c for c in corners if dot(n[:2], c) >= max(dot(n[:2], q) for q in corners) - 0.01]
    left = min(front, key=lambda c: dot(right, c))
    width = abs(dot(right, (x1 - x0, y1 - y0)))
    tex = fitted(n, (left[0], left[1], 0.0), z1, width, z1 - z0, *img)
    box(x0, y0, z0, x1, y1, z1, frame, frame, frame, fit={n: (mat, tex)}, **kw)


def floor_fit(cx, cy, r, img_w):
    """Texture shift/scale that fits a square picture onto an up face over
    x cx-r..cx+r, y cy-r..cy+r (Q3 axial projection of a floor)."""
    ss = 2 * r / img_w
    return ((-(cx - r) / ss) % img_w, ((cy + r) / ss) % img_w, ss, ss)


# ---------------------------------------------------------------- the hall

def shell():
    """Structural walls, floor and roof (not detail: they carry vis)."""
    w = WALL
    S = lambda *a, **k: box(*a, detail=False, **k)     # noqa: E731
    # floor slab over everything
    S(-HX - w, TRIB_S - w, -64, HX + w, BS_N + w, 0, "common/caulk")
    # outer walls east and west (hall, tribune and backstage in one)
    S(-HX - w, TRIB_S - w, 0, -HX, BS_N + w, ROOF, "wall_panel", "wall_panel")
    S(HX, TRIB_S - w, 0, HX + w, BS_N + w, ROOF, "wall_panel", "wall_panel")
    S(-HX, TRIB_S - w, 0, HX, TRIB_S, ROOF, "wall_panel", "wall_panel")
    # roof over hall and tribune
    S(-HX - w, TRIB_S - w, ROOF, HX + w, HN + w, ROOF + 64, "ceiling", "ceiling", "ceiling")
    # north wall of the hall with the two gates
    xs = [-HX, DOORS[0][0], DOORS[0][1], DOORS[1][0], DOORS[1][1], HX]
    for k in range(0, len(xs) - 1, 2):
        S(xs[k], HN, 0, xs[k + 1], HN + w, ROOF, "wall_panel", "wall_panel")
    for a, b in DOORS:
        S(a, HN, DOOR_H, b, HN + w, ROOF, "wall_panel", "wall_panel")
    # backstage: ceiling, back wall, the roof above it is closed by the ceiling slab
    S(-HX, HN + w, BS_TOP, HX, BS_N, BS_TOP + 64, "bs_ceiling", "bs_ceiling", "bs_ceiling")
    S(-HX - w, BS_N, 0, HX + w, BS_N + w, BS_TOP + 64, "bs_wall", "bs_wall")
    # partition between garage and studio (north part); the south part is open
    S(-64, PART_Y, 0, 64, BS_N, BS_TOP, "bs_wall", "bs_wall")


def floors():
    """Floor surfaces (detail, thin) over the structural slab."""
    box(-HX, HS, 0, HX, HN, 1, "hall_floor", solid=False)
    box(-HX, HN, 0, HX, HN + WALL, 1, "hall_floor", solid=False)
    box(-HX, HN + WALL, 0, -64, BS_N, 1, "garage_floor", solid=False)
    box(64, HN + WALL, 0, HX, BS_N, 1, "studio_floor", solid=False)
    box(-64, HN + WALL, 0, 64, PART_Y, 1, "studio_floor", solid=False)
    box(-HX, TRIB_S, 0, HX, HS, 1, "hall_floor", solid=False)


def stage():
    cx, cy = STAGE
    top = [(x, y, STAGE_H) for x, y in ngon(cx, cy, STAGE_R, 32)]
    foot = [(x, y, 0) for x, y in ngon(cx, cy, STAGE_RB, 32)]
    hull(top + foot, "stage_top", "stage_edge", fit={(0, 0, 1): ("stage_top", floor_fit(cx, cy, STAGE_R, 1024))})
    top = [(x, y, TURN_H) for x, y in ngon(cx, cy, TURN_R, 24)]
    foot = [(x, y, STAGE_H) for x, y in ngon(cx, cy, TURN_RB, 24)]
    hull(top + foot, "turntable", "turntable_edge", fit={(0, 0, 1): ("turntable", floor_fit(cx, cy, TURN_R, 512))})
    # an invisible column round the show car: it turns, the column does not
    prism(ngon(cx, cy, CAR_R, 12), TURN_H, TURN_H + 72, "boundary")
    # the car turns on the turntable (model2 of a rotating brush entity)
    show_car("project25_show", cx, cy, TURN_H, speed=16)
    # LED cube over the stage, hanging on four cables
    h, z0, z1 = 384.0, 656.0, 1040.0
    for facing, (x0, y0, x1, y1) in (("-y", (cx - h, cy - h - 16, cx + h, cy - h)),
                                     ("+y", (cx - h, cy + h, cx + h, cy + h + 16)),
                                     ("-x", (cx - h - 16, cy - h, cx - h, cy + h)),
                                     ("+x", (cx + h, cy - h, cx + h + 16, cy + h))):
        panel(x0, y0, z0, x1, y1, z1, facing, "screen_cube", (1024, 512), solid=False)
    box(cx - h, cy - h, z0, cx + h, cy + h, z0 + 16, "frame", "frame", "frame", solid=False)
    for x, y in ngon(cx, cy, 200, 8, math.pi / 8):
        box(x - 14, y - 14, z0 - 10, x + 14, y + 14, z0, "lamp_white", solid=False)
    box(cx - h, cy - h, z1 - 16, cx + h, cy + h, z1, "frame", "frame", "frame", solid=False)
    for x, y in ((cx - h + 24, cy - h + 24), (cx + h - 24, cy - h + 24), (cx - h + 24, cy + h - 24),
                 (cx + h - 24, cy + h - 24)):
        box(x - 3, y - 3, z1, x + 3, y + 3, ROOF, "cable", solid=False)
    # stage lights round the cube
    for k, (x, y) in enumerate(ngon(cx, cy, 300, 6, math.pi / 6)):
        rgb = (1, 0.82, 0.25) if k % 2 else (0.85, 0.9, 1)
        light(x, y, 600, 1400, rgb, shadow=False)
    light(cx, cy, 320, 1600, (1, 0.96, 0.86), size=80)


def galleries():
    for sx in (-1, 1):
        x_in, x_wall = sx * GAL_X, sx * HX
        lo, hi = min(x_in, x_wall), max(x_in, x_wall)
        # the deck and its lit edge
        box(lo, -GAL_Y, GAL_H - 24, hi, GAL_Y, GAL_H, "deck", "deck_edge", "deck_under")
        for y in (-256.0, 256.0):       # posts at the open edge
            box(x_in + sx * 40 - 14, y - 14, 0, x_in + sx * 40 + 14, y + 14, GAL_H - 24, "post", "post")
        # ramps from the hall floor up onto the deck
        for sy in (-1, 1):
            y0, y1 = sorted((sy * RAMP_Y, sy * GAL_Y))
            xf, xt = sx * RAMP_X, x_in
            hull([(xf, y0, 0), (xf, y1, 0), (xt, y0, GAL_H), (xt, y1, GAL_H), (xt, y0, 0), (xt, y1, 0)],
                 "ramp", "ramp_side")
        # wall screen over the deck
        xw = sx * HX
        panel(min(xw, xw - sx * 16), -512, 320, max(xw, xw - sx * 16), 512, 832, "-x" if sx > 0 else "+x",
              "screen_side", (1024, 512), solid=False)
        for y in (-600.0, 0.0, 600.0):
            light(sx * 2176, y, 170, 700, (0.9, 0.93, 1))
            light(sx * 2000, y, 560, 1500, (1, 0.9, 0.7))


def corner_banks():
    for cx, cy, sx, sy in ((-HX, HS, 1, 1), (HX, HS, -1, 1), (-HX, HN, 1, -1), (HX, HN, -1, -1)):
        hull([(cx, cy, BANK_H), (cx + sx * BANK_D, cy, 0), (cx, cy + sy * BANK_D, 0), (cx, cy, 0)],
             "bank", "bank_side")


def tribune():
    """Sponsor barrier along the south edge, the crowd on steps behind it."""
    seg = (2 * HX) / 8
    for k in range(8):
        x0 = -HX + k * seg
        panel(x0, HS - 64, 0, x0 + seg, HS, BARRIER_H, "+y", f"banner{k % 4}", (1024, 128), frame="barrier_top")
    # invisible but solid above the barrier: nobody drives into the crowd
    box(-HX, HS - 64, BARRIER_H, HX, HS, ROOF, "boundary")
    rows, depth, rise = 7, 112.0, 88.0
    y = HS - 64 - 96
    for r in range(rows):
        z = (r + 1) * rise
        box(-HX, y - depth, 0, HX, y, z, "crowdtop", "tribune_riser", solid=False)
        k = r % 4 + 1
        tex = fitted((0, 1, 0), (HX, y - 40, 0), z + 60, 480, 60, 256, 32)
        box(-HX, y - 42, z, HX, y - 40, z + 60, f"crowdrow{k}", f"crowdrow{k}", f"crowdrow{k}",
            fit={(0, 1, 0): (f"crowdrow{k}", tex)}, solid=False)
        y -= depth
    box(-HX, TRIB_S, 0, HX, y, rows * rise + 24, "tribune_riser", "tribune_riser", solid=False)
    for x in (-1800, -600, 600, 1800):
        light(x, -2300, 900, 3200, (1, 0.93, 0.82), shadow=False)


def north_wall():
    # main LED wall between the gates, a news ticker above
    panel(-960, HN - 16, 96, 960, HN, 576, "-y", "screen_main", (2048, 512), solid=False)
    panel(-960, HN - 16, 600, 960, HN, 720, "-y", "ticker", (1024, 64), solid=False)
    for (a, b), name in zip(DOORS, ("sign_garage", "sign_studio")):
        panel(a + 64, HN - 12, DOOR_H + 24, b - 64, HN, DOOR_H + 24 + (b - a - 128) / 8, "-y", name, (1024, 128),
              solid=False)
        box(a, HN - 16, DOOR_H - 16, b, HN + WALL + 16, DOOR_H, "hazard", "hazard", "hazard", solid=False)
        light((a + b) / 2, HN - 80, DOOR_H + 60, 600, (1, 0.85, 0.4), shadow=False)
    for x in (-600, 0, 600):
        light(x, HN - 240, 360, 1200, (0.85, 0.9, 1))


def roof():
    """Trusses under the roof with the hall lights; warm wash on the walls."""
    for y in np.arange(-1600, 1500, 640):
        for sx in (-1, 1):
            if abs(y) > GAL_Y + 100:
                light(sx * (HX - 48), y, 48, 700, (1, 0.78, 0.25), shadow=False)
    for x in np.arange(-1920, 1921, 640):
        light(x, HN - 48, 48, 600, (1, 0.78, 0.25), shadow=False)
    for x in np.arange(-1920, 1921, 768):
        box(x - 12, TRIB_S, ROOF - 96, x + 12, HN, ROOF - 72, "truss", solid=False)
        box(x - 12, TRIB_S, ROOF - 24, x + 12, HN, ROOF, "truss", solid=False)
    for y in (-2304, -1152, 0, 1152):
        box(-HX, y - 12, ROOF - 72, HX, y + 12, ROOF - 24, "truss", solid=False)
    for x in (-1800, -600, 600, 1800):
        for y in (-1500, -300, 900):
            box(x - 20, y - 20, ROOF - 120, x + 20, y + 20, ROOF - 96, "lamp_white", solid=False)
            light(x, y, ROOF - 140, 9000, (0.95, 0.97, 1), cone=900, size=60)


# ---------------------------------------------------------------- backstage

M = 26.0       # units per metre at car scale (Project 25 is 117 long, 4.5 m)
LIFT_Y = BS_N - 158.0
BAYS = [   # x, lift state, paint of the car on it (None: empty)
    (-2150.0, "up", "red"), (-1750.0, "mid", "green"), (-1350.0, "down", None),
    (-950.0, "up", "blue"), (-550.0, "down", "yellow")]
LIFT_MODEL = {"down": "carlift", "mid": "carlift2", "up": "carlift3"}
LIFT_PAD = {"down": 11.0, "mid": 46.0, "up": 76.0}     # top of the lift arms over the floor


def prop(model, x, y, zc, speed=None):
    """An entity model lit like a car (func_static or, with speed, func_rotating);
    zc is where the model origin ends up."""
    keys = {"model2": model}
    if speed is None:
        brush_entity("func_static", **keys)
    else:
        brush_entity("func_rotating", speed=num(speed), **keys)
    box(x - 8, y - 8, zc - 8, x + 8, y + 8, zc + 8, "common/origin")
    box(x - 3, y - 3, zc - 2, x + 3, y + 3, zc + 2, "common/nodrawnonsolid")
    end_entity()


def lift_posts():
    """Footprints of the two posts of carlift.md3 (model space)."""
    from make_parked_cars import read_md3
    surfs, _, _ = read_md3(ROOT / "baseq3r" / "models" / "mapobjects" / "carlift" / "carlift.md3")
    pts = np.array([v for sf in surfs[:3] for v in sf.xyz if v[2] > 30])
    out = []
    for side in (-1, 1):
        q = pts[pts[:, 1] * side > 0]
        out.append((q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max(), q[:, 2].max()))
    return out


def wall_band(x0, y0, x1, y1, facing):
    """Dark skirting with a yellow line on a backstage wall."""
    t = 2.0
    n = {"+x": (t, 0), "-x": (-t, 0), "+y": (0, t), "-y": (0, -t)}[facing]
    ax0, ay0 = min(x0, x0 + n[0]), min(y0, y0 + n[1])
    ax1, ay1 = max(x1, x1 + n[0]), max(y1, y1 + n[1])
    box(ax0, ay0, 1, ax1, ay1, 40, "wall_band", "wall_band", solid=False)
    box(ax0, ay0, 40, ax1, ay1, 44, "hazard_line", "hazard_line", solid=False)


def tool_chest(x0, y0, w, d, h, facing):
    """A red rolling tool chest, drawers towards facing."""
    x1, y1 = x0 + w, y0 + d
    panel(x0, y0, 3, x1, y1, h, facing, "chest_front", (256, 256), frame="chest_side", solid=False)
    box(x0 - 0.5, y0 - 0.5, h, x1 + 0.5, y1 + 0.5, h + 1.5, "chest_top", "chest_top", solid=False)
    for x, y in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):
        box(x - 1.2, y - 1.2, 1, x + 1.2, y + 1.2, 3, "rubber", solid=False)
    box(x0, y0, 1, x1, y1, h, "boundary")


def tyre_rack(x0, y0, y1, depth=24.0, levels=(2.0, 30.0, 58.0), top=82.0):
    """Steel shelving along the west wall with stacks of tyres."""
    for y in (y0, (y0 + y1) / 2, y1 - 3):
        for x in (x0, x0 + depth - 3):
            box(x, y, 1, x + 3, y + 3, top, "rack_steel", "rack_steel", solid=False)
    for z in levels:
        box(x0, y0, z, x0 + depth, y1, z + 2, "rack_shelf", "rack_steel", "rack_steel", solid=False)
        n = int((y1 - y0 - 10) // 21)
        for k in range(n):
            entity("misc_model", x0 + depth / 2, y0 + 14 + k * 21, z + 2,
                   model="models/mapobjects/q3r_props/tyrestack.md3", angle=str((k * 47) % 360))
    # solid only at the front: a model inside a solid brush gets no light
    box(x0 + depth - 2, y0, 1, x0 + depth, y1, top, "boundary")


def wheel_balancer(x, y):
    """Balancing machine against the west wall, a Project 25 wheel on the shaft."""
    box(x, y - 15, 1, x + 30, y + 15, 27, "machine_top", "machine", solid=False)
    panel(x + 30, y - 15, 8, x + 30.5, y + 15, 24, "+x", "balancer_front", (256, 128), frame="machine", solid=False)
    box(x + 6, y - 10, 27, x + 24, y + 10, 38, "machine_top", "machine", solid=False)      # head with display
    panel(x + 24, y - 8, 29, x + 24.5, y + 8, 36, "+x", "balancer_display", (128, 64), frame="machine",
          solid=False)
    beam((x + 30, y, 31), (x + 40, y, 31), 2.2, "rack_steel", solid=False)
    prop(f"{MODELS}/p25_wheel.md3", x + 46, y, 31)
    box(x + 36, y - 12, 43, x + 56, y + 12, 45, "machine", "machine", solid=False)       # guard over the wheel
    box(x, y - 15, 1, x + 56, y + 15, 45, "boundary")


def tyre_changer(x, y):
    """Tyre changer: a turntable with a wheel lying on it, the mounting head over it."""
    box(x, y - 16, 1, x + 34, y + 16, 22, "machine_red", "machine_red", solid=False)
    prism(ngon(x + 20, y, 14, 16), 22, 25, "rack_steel", "rack_steel", solid=False)
    prop(f"{MODELS}/p25_wheel_flat.md3", x + 20, y, 25 + 6.2)
    box(x, y - 4, 22, x + 6, y + 4, 64, "machine_red", "machine_red", solid=False)          # column
    beam((x + 3, y, 61), (x + 20, y, 61), 3, "machine", solid=False)                        # arm
    box(x + 18, y - 2, 44, x + 22, y + 2, 61, "rack_steel", solid=False)                    # mounting head
    box(x, y - 16, 1, x + 34, y + 16, 64, "boundary")


def compressor(x, y):
    """Air compressor: a red tank on its side, the motor on top."""
    ring = [(math.cos(a) * 9, math.sin(a) * 9) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    hull([(x + dx, y + u, 13 + v) for dx in (0, 56) for u, v in ring], "machine_red", solid=False)
    box(x + 12, y - 7, 22, x + 30, y + 7, 33, "machine", "machine", solid=False)
    prism(ngon(x + 40, y, 5, 10), 22, 30, "machine", solid=False)
    for dx in (6, 50):
        box(x + dx - 2, y - 7, 1, x + dx + 2, y + 7, 6, "rubber", solid=False)
    box(x, y - 10, 1, x + 56, y + 10, 33, "boundary")


def oil_drain(x, y):
    """Rolling oil drain: tank on castors, pole, funnel on top."""
    prism(ngon(x, y, 9, 12), 3, 17, "machine", solid=False)
    prism(ngon(x, y, 1.5, 6), 17, 44, "rack_steel", solid=False)
    hull([(px, py, 44) for px, py in ngon(x, y, 3, 10)] + [(px, py, 52) for px, py in ngon(x, y, 12, 10)],
         "funnel", solid=False)
    for px, py in ngon(x, y, 7, 4, math.pi / 4):
        box(px - 1, py - 1, 1, px + 1, py + 1, 3, "rubber", solid=False)


def trolley_jack(x, y):
    box(x, y - 5, 1, x + 30, y + 5, 7, "machine_red", "machine_red", solid=False)
    box(x + 26, y - 3, 7, x + 32, y + 3, 10, "rack_steel", solid=False)
    beam((x, y, 6), (x - 22, y, 30), 1.6, "rack_steel", solid=False)


def workbench(x0, y0, y1):
    box(x0, y0, 22, x0 + 28, y1, 25, "bench_top", "bench_top", "bench_top", solid=False)
    box(x0, y0, 6, x0 + 28, y1, 7, "rack_shelf", "rack_steel", solid=False)
    for y in (y0 + 1, y1 - 3):
        for x in (x0 + 1, x0 + 25):
            box(x, y, 1, x + 2, y + 2, 22, "rack_steel", solid=False)
    box(x0 + 18, y1 - 20, 25, x0 + 26, y1 - 8, 31, "machine", "machine", solid=False)       # vice
    panel(-HX, y0, 34, -HX + 1, y1, 34 + (y1 - y0) / 2, "+x", "pegboard", (512, 256), frame="rack_steel",
          solid=False)
    box(x0, y0, 1, x0 + 28, y1, 31, "boundary")


def parts_shelf(x0, y0, x1, depth=20.0):
    """Shelf with boxes of parts against the south wall of the garage."""
    for x in (x0, x1 - 3):
        for y in (y0, y0 + depth - 3):
            box(x, y, 1, x + 3, y + 3, 80, "rack_steel", "rack_steel", solid=False)
    rnd = random.Random(int(x0))
    for z in (2.0, 28.0, 54.0):
        box(x0, y0, z, x1, y0 + depth, z + 2, "rack_shelf", "rack_steel", "rack_steel", solid=False)
        x = x0 + 4
        while x < x1 - 20:
            w, h = rnd.choice(((14, 10), (18, 12), (22, 14), (12, 8)))
            box(x, y0 + 2, z + 2, x + w, y0 + depth - 2, z + 2 + h, "carton_top", "carton", solid=False)
            x += w + rnd.uniform(2, 6)
    box(x0, y0, 1, x1, y0 + depth, 80, "boundary")


def loose_tyre(x, y, yaw):
    """A tyre you can knock around (physics prop)."""
    entity("rally_scripted_object", x, y, 2, model="models/mapobjects/q3r_props/tyre.md3", physics="dynamic",
           angle=str(yaw), mins="-8 -8 0", maxs="8 8 5.5", mass="8", health="0", elasticity="0.55",
           friction="0.7", rolling_friction="0.2", collision_shape="auto", vehicle_impact_scale="0.8")


def garage():
    # five lift bays along the back wall, cars nose to the wall at three heights
    posts = lift_posts()
    for k, (bx, state, paint) in enumerate(BAYS):
        entity("misc_model", bx, LIFT_Y, 1, model=f"models/mapobjects/carlift/{LIFT_MODEL[state]}.md3", angle="90")
        for x0, y0, x1, y1, top in posts:          # posts turned by 90 degrees: (x, y) -> (-y, x)
            box(bx - y1, LIFT_Y + x0, 1, bx - y0, LIFT_Y + x1, top + 1, "boundary")
        if paint:
            prop(f"{MODELS}/project25_{paint}_lift.md3", bx, LIFT_Y, 1 + LIFT_PAD[state] + 16.5)
        for x in (bx - 160, bx + 156):                 # painted bay lines
            box(x, 2330, 1, x + 4, BS_N, 1.25, "bay_line", solid=False)
        box(bx - 160, 2330, 1, bx + 160, 2334, 1.25, "bay_line", solid=False)
        panel(bx - 40, BS_N - 1, 150, bx + 40, BS_N, 190, "-y", f"bay{k + 1}", (256, 128), frame="rack_steel",
              solid=False)
        box(bx - 100, 2440, BS_TOP - 30, bx + 100, 2452, BS_TOP - 24, "lamp_strip", "rack_steel", "lamp_strip",
            solid=False)
        beam((bx - 90, 2446, BS_TOP - 24), (bx - 90, 2446, BS_TOP), 1, "cable", solid=False)
        beam((bx + 90, 2446, BS_TOP - 24), (bx + 90, 2446, BS_TOP), 1, "cable", solid=False)
        light(bx, 2446, BS_TOP - 60, 650, (1, 0.97, 0.92), size=160)
        light(bx, LIFT_Y - 60, 24, 160, (1, 0.97, 0.92), shadow=False)    # light under the cars
    # the empty bay: its wheels stacked beside it, oil drain and jack under it
    bx = BAYS[2][0]
    prop(f"{MODELS}/p25_wheelstack.md3", bx + 100, 2420, 1)
    oil_drain(bx - 20, LIFT_Y - 30)
    trolley_jack(bx + 40, 2400)
    # west wall: workbench, tyre rack, tool chests, balancer and tyre changer
    x0 = -HX
    workbench(x0, 1860, 1990)
    tyre_rack(x0, 2040, 2250)
    tool_chest(x0, 2270, 26, 18, 38, "+x")
    tool_chest(x0, 2300, 26, 18, 30, "+x")
    wheel_balancer(x0, 2400)
    tyre_changer(x0, 2560)
    # south wall: compressor, parts shelves; a chest out on the floor by bay 2
    compressor(x0 + 20, 1812)
    parts_shelf(-1000, HN + WALL, -700)
    parts_shelf(-620, HN + WALL, -320)
    tool_chest(-1820, 2300, 26, 18, 38, "-y")
    for x, y, yaw in ((-1250, 2230, 0), (-1210, 2262, 40), (-1290, 2270, 80), (-1700, 2080, 20)):
        loose_tyre(x, y, yaw)
    # walls and ceiling
    wall_band(-HX, BS_N, -64, BS_N, "-y")
    wall_band(-HX, HN + WALL, -HX, BS_N, "+x")
    wall_band(-HX, HN + WALL, DOORS[0][0], HN + WALL, "+y")
    wall_band(DOORS[0][1], HN + WALL, -64, HN + WALL, "+y")
    wall_band(-64, PART_Y, -64, BS_N, "-x")
    for x in (-2150, -1550, -950, -350):
        box(x - 100, 2000, BS_TOP - 30, x + 100, 2012, BS_TOP - 24, "lamp_strip", "rack_steel", "lamp_strip",
            solid=False)
        beam((x - 90, 2006, BS_TOP - 24), (x - 90, 2006, BS_TOP), 1, "cable", solid=False)
        beam((x + 90, 2006, BS_TOP - 24), (x + 90, 2006, BS_TOP), 1, "cable", solid=False)
        light(x, 2006, BS_TOP - 60, 600, (1, 0.97, 0.92), size=160)
    for y in (1925, 2150, 2480):          # work lights over the west wall
        light(-2340, y, 150, 420, (1, 0.96, 0.88), shadow=False)


CLAY = (1250.0, 2430.0)
DESKS = [(260.0, "cad0"), (420.0, "cad1"), (580.0, "cad0"), (1880.0, "cad1"), (2040.0, "cad0"), (2200.0, "cad1")]


def desk(x, screen):
    """A designer's desk against the south wall: two monitors, a chair."""
    y0 = HN + WALL
    box(x - 32, y0 + 2, 19, x + 32, y0 + 34, 21, "desk_top", "desk_top", "desk_top", solid=False)
    for dx in (-30, 28):
        for dy in (4, 30):
            box(x + dx, y0 + dy, 1, x + dx + 2, y0 + dy + 2, 19, "alu", solid=False)
    for dx, tex in ((-13, screen), (13, "cad2")):
        box(x + dx - 1, y0 + 8, 21, x + dx + 1, y0 + 10, 26, "alu", solid=False)
        panel(x + dx - 13, y0 + 9, 26, x + dx + 13, y0 + 10.5, 39, "+y", tex, (512, 256), frame="frame",
              solid=False)
    # chair
    cy = y0 + 50
    prism(ngon(x, cy, 7, 5), 1, 2.5, "frame", solid=False)
    prism(ngon(x, cy, 1.2, 6), 2.5, 11, "alu", solid=False)
    box(x - 8, cy - 8, 11, x + 8, cy + 8, 13, "chair", "chair", solid=False)
    box(x - 8, cy + 7, 13, x + 8, cy + 9, 32, "chair", "chair", solid=False)
    box(x - 32, y0 + 2, 1, x + 32, y0 + 34, 40, "boundary")
    box(x - 9, cy - 9, 1, x + 9, cy + 9, 32, "boundary")


def measuring_bridge(cx, cy):
    """Surface plate with rails along both sides, an aluminium bridge over the car."""
    box(cx - 110, cy - 56, 1, cx + 110, cy + 56, 4, "surface_plate", "surface_plate", solid=False)
    for sy in (-1, 1):
        box(cx - 140, cy + sy * 66 - 4, 1, cx + 140, cy + sy * 66 + 4, 6, "rack_steel", "rack_steel", solid=False)
    bx = cx + 24
    for sy in (-1, 1):
        box(bx - 8, cy + sy * 66 - 6, 6, bx + 8, cy + sy * 66 + 6, 10, "machine_yellow", "machine_yellow",
            solid=False)
        box(bx - 2, cy + sy * 66 - 2, 10, bx + 2, cy + sy * 66 + 2, 62, "alu", "alu", solid=False)
    box(bx - 3, cy - 68, 62, bx + 3, cy + 68, 67, "alu", "alu", solid=False)
    box(bx - 6, cy + 10, 56, bx + 6, cy + 22, 70, "machine_yellow", "machine_yellow", solid=False)   # carriage
    box(bx - 1, cy + 15, 38, bx + 1, cy + 17, 56, "alu", solid=False)                                # probe arm
    box(bx - 1.5, cy + 14.5, 35, bx + 1.5, cy + 17.5, 38, "probe", solid=False)
    for sy in (-1, 1):
        box(bx - 8, cy + sy * 66 - 6, 1, bx + 8, cy + sy * 66 + 6, 68, "boundary")


def clay_oven(x, y):
    box(x, y, 1, x + 30, y + 24, 40, "steel_top", "steel", solid=False)
    panel(x, y - 0.5, 8, x + 30, y, 36, "-y", "oven_front", (256, 256), frame="steel", solid=False)
    box(x, y, 1, x + 30, y + 24, 40, "boundary")


def tool_trolley(x, y):
    box(x, y, 14, x + 24, y + 14, 16, "steel_top", "steel", "steel", solid=False)
    box(x, y, 24, x + 24, y + 14, 26, "clay_tools", "steel", "steel", solid=False)
    for px, py in ((x, y), (x + 22, y), (x, y + 12), (x + 22, y + 12)):
        box(px, py, 3, px + 2, py + 2, 24, "alu", solid=False)
        box(px - 0.5, py - 0.5, 1, px + 2.5, py + 2.5, 3, "rubber", solid=False)
    box(x, y, 1, x + 24, y + 14, 26, "boundary")


def poster(x, y_face, w, h, z0, tex, img, facing="-y"):
    """A framed print on a wall, lit by a spot over it."""
    t = 1.0
    if facing == "-y":
        panel(x - w / 2, y_face - t, z0, x + w / 2, y_face, z0 + h, "-y", tex, img, frame="alu", solid=False)
        light(x, y_face - 40, z0 + h + 30, 260, (1, 0.98, 0.94), shadow=False)
    else:                  # "-x": on the east wall, x = y_face
        panel(y_face - t, x - w / 2, z0, y_face, x + w / 2, z0 + h, "-x", tex, img, frame="alu", solid=False)
        light(y_face - 40, x, z0 + h + 30, 300, (1, 0.98, 0.94), shadow=False)


def studio():
    cx, cy = CLAY
    # the clay model 1:1 on the surface plate under the measuring bridge
    measuring_bridge(cx, cy)
    show_car("project25_clay", cx, cy, 4)
    box(cx - 60, cy - 28, 4, cx + 60, cy + 28, 32, "boundary")     # the model is solid
    clay_oven(cx + 230, cy + 120)
    tool_trolley(cx - 190, cy - 80)
    # the 25-spoke rim, three times its size, turning on a plinth by the opening
    rx, ry = 380.0, 2030.0
    prism(ngon(rx, ry, 26, 16), 1, 22, "plinth", "plinth")
    prop(f"{MODELS}/p25_rim_display.md3", rx, ry, 22 + 27, speed=18)
    prism(ngon(rx, ry, 22, 8), 22, 76, "boundary")
    light(rx, ry, 150, 380, (1, 0.96, 0.85), shadow=False)
    # prints on the back wall: sketches and a colour rendering, the studio graphic above
    for x, tex in ((300, "sketch0"), (520, "render"), (1900, "sketch1"), (2120, "sketch2")):
        poster(x, BS_N, 180, 90, 40, tex, (512, 256))
    panel(700, BS_N - 1, 180, 2300, BS_N, 180 + 1600 / 16, "-y", "studio_graphic", (2048, 128), frame="alu",
          solid=False)
    # east wall: the colour rendering large over the tape drawing
    panel(HX - 1, 1960, 110, HX, 2440, 110 + 240, "-x", "render", (512, 256), frame="alu", solid=False)
    light(HX - 80, 2200, 250, 500, (1, 0.98, 0.94), shadow=False)
    # tape drawing 1:1 on the east wall, colour and material wall on the partition
    poster(2200, HX, 240, 60, 14, "tape", (1024, 256), facing="-x")
    panel(64, 2290, 24, 65, 2650, 24 + 360 / 4, "+x", "cmf", (1024, 256), frame="alu", solid=False)
    light(110, 2470, 150, 320, (1, 0.98, 0.94), shadow=False)
    # workplaces along the south wall
    for x, screen in DESKS:
        desk(x, screen)
    # walls and the light ceiling
    wall_band(64, BS_N, HX, BS_N, "-y")
    wall_band(HX, HN + WALL, HX, BS_N, "-x")
    wall_band(64, HN + WALL, DOORS[1][0], HN + WALL, "+y")
    wall_band(DOORS[1][1], HN + WALL, HX, HN + WALL, "+y")
    wall_band(64, PART_Y, 64, BS_N, "+x")
    for x in (400, 900, 1400, 1900, 2250):
        for y in (2030, 2470):
            box(x - 90, y - 45, BS_TOP - 8, x + 90, y + 45, BS_TOP - 2, "light_panel", "alu", "light_panel",
                solid=False)
            light(x, y, BS_TOP - 40, 560, (0.96, 0.97, 1), size=130)
    light(cx, cy, 300, 900, (1, 0.98, 0.95))


# ---------------------------------------------------------------- players and items

SPAWNS = [(-1500, -1400, 0, 45), (1500, -1400, 0, 135), (-1700, 1300, 0, 315), (1700, 1300, 0, 225),
          (-2176, -600, GAL_H, 0), (2176, 600, GAL_H, 180), (0, -1500, 0, 90), (0, 1250, 0, 270),
          (-1900, 2100, 0, 0), (1900, 2100, 0, 180), (-800, 500, 0, 300), (900, -500, 0, 120)]


def players():
    for x, y, z, yaw in SPAWNS:
        entity("info_player_deathmatch", x, y, z + 40, angle=str(yaw))
    entity("info_player_intermission", 0, -1750, 520, angles="14 90 0")


def items():
    sx, sy = STAGE
    put = [
        ("weapon_railgun", 2176, 0, GAL_H), ("ammo_slugs", 2176, -420, GAL_H), ("ammo_slugs", 2176, 420, GAL_H),
        ("weapon_rocketlauncher", -2176, 0, GAL_H), ("ammo_rockets", -2176, -420, GAL_H),
        ("ammo_rockets", -2176, 420, GAL_H),
        ("weapon_shotgun", 1300, 1350, 0), ("ammo_shells", 2050, 1250, 0), ("ammo_shells", 850, 1500, 0),
        ("weapon_plasmagun", -1600, -1100, 0), ("ammo_cells", -2000, -1400, 0), ("ammo_cells", -1050, -1600, 0),
        ("weapon_flamethrower", 1600, -1100, 0), ("ammo_flame", 2000, -1400, 0), ("ammo_flame", 1050, -1600, 0),
        ("rally_item_quad", 1250, 2150, 0), ("item_health_mega", -1450, 2150, 0),
        ("item_armor_yellow", sx, sy - 420, STAGE_H),
        ("item_armor_green", -2176, 0, 0), ("item_armor_green", 2176, 0, 0),
        ("rally_weapon_mine", -600, 1100, 0), ("rally_weapon_smoke", 600, 1100, 0),
        ("rally_weapon_oil", 0, -1750, 0),
        ("rally_item_turbo", -1000, -704, 0), ("rally_item_turbo", 1000, -704, 0),
        ("item_health_large", -1500, 1100, 0), ("item_health_large", 1500, 1100, 0),
        ("item_health", sx - 760, sy, 0), ("item_health", sx + 760, sy, 0), ("item_health", sx, sy + 760, 0),
        ("item_health", sx, sy - 760, 0),
        ("item_fuelcan", -300, 2450, 0), ("item_fuelcan", 300, 2450, 0),
    ]
    for cls, x, y, z in put:
        entity(cls, x, y, z + 24)


# ---------------------------------------------------------------- models, textures, shader

SHOW_CARS = {   # name: (paint, body lod, shader for all surfaces, yaw)
    "project25_show": ("yellow", "body_1.md3", None, 0),
    "project25_clay": ("yellow", "body_2.md3", f"{MODELS}/clay", 0),
    **{f"project25_{p}_lift": (p, "body_2.md3", None, 90) for p in ("red", "green", "blue", "yellow")},
}


def write_models():
    """Entity models of Project 25 (lit like cars, not baked). Each gets the
    renderer's level of detail files name_1.md3 and name_2.md3 (reduced)."""
    from make_parked_cars import show_model
    out = ROOT / "baseq3r" / MODELS
    tris = {}
    for name, (paint, lod, shader, yaw) in SHOW_CARS.items():
        # the game's 3D wheels: full detail on the turntable, one step lower on
        # the others; the lower levels the light wheel with a picture of the rim
        t = [show_model("project25", paint, out / f"{name}.md3", lod=lod, shader=shader, yaw=yaw,
                        wheel_lod=0 if lod == "body_1.md3" else 1)[0]]
        t.append(show_model("project25", paint, out / f"{name}_1.md3", lod="body_2.md3", shader=shader,
                            target=None if lod != "body_2.md3" else 7000, yaw=yaw, wheel_lod=2)[0])
        t.append(show_model("project25", paint, out / f"{name}_2.md3", lod="body_2.md3", shader=shader,
                            target=2400, yaw=yaw, rim_picture=True)[0])
        tris[name] = t
    tris.update(write_wheels(out))
    from make_parked_cars import rim_paint_shaders
    rim_paint_shaders()
    return tris


def write_wheels(out):
    """Single wheels of Project 25 for the garage and the studio (car shaders)."""
    from make_parked_cars import wheel_model, read_md3, write_md3, transform, merge_by_shader
    tris = {"p25_wheel": wheel_model("project25", out / "p25_wheel.md3", lod=1)[0],
            "p25_wheel_flat": wheel_model("project25", out / "p25_wheel_flat.md3", upright=False, lod=1)[0],
            "p25_rim_display": wheel_model("project25", out / "p25_rim_display.md3", scale=3)[0]}
    wheel_model("project25", out / "p25_wheel_stackpart.md3", upright=False, lod=2)
    flat, _, _ = read_md3(out / "p25_wheel_stackpart.md3")   # four wheels off the car, stacked
    (out / "p25_wheel_stackpart.md3").unlink()
    stack = []
    for k in range(4):
        c, s_ = math.cos(k * 0.7), math.sin(k * 0.7)
        stack += [transform(sf, (0, 0, 6.2 + k * 12.4), ((c, s_, 0), (-s_, c, 0), (0, 0, 1))) for sf in flat]
    write_md3(out / "p25_wheelstack.md3", merge_by_shader(stack))
    tris["p25_wheelstack"] = sum(len(sf.tris) for sf in stack)
    return tris


def show_car(name, x, y, z, speed=None):
    """A car model standing at x y z (z = ground under its wheels)."""
    keys = {"model2": f"{MODELS}/{name}.md3"}
    if speed is None:
        brush_entity("func_static", **keys)
    else:
        brush_entity("func_rotating", speed=num(speed), **keys)
    box(x - 8, y - 8, z + 9, x + 8, y + 8, z + 25, "common/origin")     # origin 17 over the ground
    box(x - 4, y - 4, z + 2, x + 4, y + 4, z + 6, "common/nodrawnonsolid")
    end_entity()


def font(size, bold="Black"):
    from PIL import ImageFont
    for p in (f"/usr/share/fonts/opentype/inter/Inter-{bold}.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit_text(draw, text, box_w, box_h, bold="Black"):
    size = int(box_h)
    f = font(size, bold)
    while (draw.textlength(text, font=f) > box_w or size > box_h) and size > 8:
        size -= 2
        f = font(size, bold)
    return f


YELLOW = (255, 204, 0)


def write_textures():
    from PIL import Image, ImageDraw, ImageFilter
    out = ROOT / "baseq3r" / "textures" / "q3r_p25reveal"
    out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(25)

    def led(img):
        """LED look: a dark grid between the pixels."""
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                if x % 4 == 3 or y % 4 == 3:
                    r, g, b = px[x, y]
                    px[x, y] = (r * 3 // 5, g * 3 // 5, b * 3 // 5)
        return img

    def gradient(w, h, top, bot):
        img = Image.new("RGB", (w, h))
        d = ImageDraw.Draw(img)
        for y in range(h):
            t = y / max(1, h - 1)
            d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
        return img

    def centred(d, text, f, cx, cy, fill):
        w = d.textlength(text, font=f)
        bb = d.textbbox((0, 0), text, font=f)
        d.text((cx - w / 2, cy - (bb[1] + bb[3]) / 2), text, font=f, fill=fill)

    # main screen: the reveal
    img = gradient(2048, 512, (10, 10, 14), (28, 24, 8))
    d = ImageDraw.Draw(img)
    for k in range(12):       # the yellow to black fade of the paint as slanted stripes
        x = 40 + k * 30
        c = tuple(int(v * (1 - k / 12)) for v in YELLOW)
        d.polygon([(x, 512), (x + 60, 0), (x + 78, 0), (x + 18, 512)], fill=c)
        d.polygon([(2048 - x, 512), (2048 - x - 60, 0), (2048 - x - 78, 0), (2048 - x - 18, 512)], fill=c)
    f = fit_text(d, "PROJECT 25", 1300, 250)
    centred(d, "PROJECT 25", f, 1024, 210, YELLOW)
    f = fit_text(d, "THE REVEAL  \u2022  25 YEARS Q3RALLY", 1200, 70, "Bold")
    centred(d, "THE REVEAL  \u2022  25 YEARS Q3RALLY", f, 1024, 400, (235, 235, 235))
    led(img).save(out / "screen_main.jpg", quality=92)
    # cube: the 25 fading from yellow to black
    img = gradient(1024, 512, (8, 8, 10), (18, 16, 6))
    d = ImageDraw.Draw(img)
    f = fit_text(d, "25", 600, 430)
    big = Image.new("L", (1024, 512), 0)
    ImageDraw.Draw(big).text((512 - d.textlength("25", font=f) / 2, -40), "25", font=f, fill=255)
    fade = gradient(1024, 512, YELLOW, (40, 30, 0))
    img.paste(fade, (0, 0), big)
    f = fit_text(d, "PROJECT", 500, 60, "Bold")
    centred(d, "PROJECT", f, 512, 470, (230, 230, 230))
    led(img).save(out / "screen_cube.jpg", quality=92)
    # side screens: the car in lines (from the model) and the years
    side = car_lines(1024, 512, view="side", ink=YELLOW, paper=(12, 12, 16), margin=90, width=2)
    d = ImageDraw.Draw(side)
    f = fit_text(d, "2002 \u2013 2027", 500, 56, "Bold")
    centred(d, "2002 \u2013 2027", f, 512, 456, (230, 230, 230))
    led(side).save(out / "screen_side.jpg", quality=92)
    # ticker
    img = Image.new("RGB", (1024, 64), (12, 10, 4))
    d = ImageDraw.Draw(img)
    f = font(40, "Bold")
    d.text((8, 8), "PROJECT 25  \u2022  25 YEARS Q3RALLY  \u2022  LIVE  \u2022  ", font=f, fill=YELLOW)
    led(img).save(out / "ticker.jpg", quality=92)
    # gate signs
    for name, text in (("sign_garage", "GARAGE"), ("sign_studio", "DESIGN STUDIO")):
        img = Image.new("RGB", (1024, 128), (14, 14, 18))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 1023, 127], outline=YELLOW, width=6)
        f = fit_text(d, text, 900, 86, "Bold")
        centred(d, text, f, 512, 64, (240, 240, 240))
        img.save(out / f"{name}.jpg", quality=92)
    # sponsor banners on the barrier
    for k, (text, fg, bg) in enumerate((("Q3RALLY", YELLOW, (16, 16, 20)), ("PROJECT 25", (16, 16, 20), YELLOW),
                                        ("25 YEARS", (240, 240, 240), (150, 20, 24)),
                                        ("IOQUAKE3", (240, 240, 240), (24, 60, 140)))):
        img = Image.new("RGB", (1024, 128), bg)
        d = ImageDraw.Draw(img)
        f = fit_text(d, text, 860, 92)
        centred(d, text, f, 512, 64, fg)
        img.save(out / f"banner{k}.jpg", quality=92)
    # stage top: black gloss with rings and 25 ticks
    img = Image.new("RGB", (1024, 1024), (14, 14, 16))
    d = ImageDraw.Draw(img)
    for r, c, wd in ((505, YELLOW, 10), (470, (60, 60, 64), 3), (300, (60, 60, 64), 3), (228, YELLOW, 6)):
        d.ellipse([512 - r, 512 - r, 512 + r, 512 + r], outline=c, width=wd)
    for k in range(25):
        a = 2 * math.pi * k / 25
        d.line([(512 + 470 * math.cos(a), 512 + 470 * math.sin(a)), (512 + 430 * math.cos(a), 512 + 430 * math.sin(a))],
               fill=YELLOW, width=6)
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img.save(out / "stage_top.jpg", quality=92)
    # turntable: brushed segments
    img = Image.new("RGB", (512, 512), (40, 40, 44))
    d = ImageDraw.Draw(img)
    for k in range(25):
        a0, a1 = 360 * k / 25, 360 * (k + 1) / 25
        c = 56 if k % 2 else 44
        d.pieslice([0, 0, 511, 511], a0, a1, fill=(c, c, c + 4))
    d.ellipse([4, 4, 507, 507], outline=YELLOW, width=6)
    img.save(out / "turntable.jpg", quality=92)
    # acoustic wall panels
    img = Image.new("RGB", (256, 256), (46, 48, 54))
    d = ImageDraw.Draw(img)
    for x in range(0, 256, 32):
        d.line([(x, 0), (x, 255)], fill=(26, 27, 31), width=3)
    px = img.load()
    for y in range(256):
        for x in range(256):
            n = rnd.randint(-6, 6)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in px[x, y])
    img.save(out / "wall_panel.jpg", quality=90)
    # floors from the road concrete
    src = ROOT / "baseq3r" / "textures" / "q3r_road" / "concrete2.jpg"
    base = Image.open(src).convert("RGB")
    for name, gain in (("hall_floor", (0.74, 0.74, 0.78)),):
        im = Image.merge("RGB", [ch.point(lambda v, g=g: min(255, int(v * g))) for ch, g in zip(base.split(), gain)])
        im.save(out / f"{name}.jpg", quality=90)
    write_backstage_textures(out, rnd)
    # corner banks: chevrons on dark
    img = Image.new("RGB", (256, 256), (30, 30, 34))
    d = ImageDraw.Draw(img)
    for k in range(-256, 512, 64):
        d.polygon([(k, 0), (k + 24, 0), (k + 24 + 256, 256), (k + 256, 256)], fill=(200, 160, 0))
    img.save(out / "bank.jpg", quality=90)
    # hazard stripes
    img = Image.new("RGB", (256, 64), YELLOW)
    d = ImageDraw.Draw(img)
    for x in range(-64, 320, 64):
        d.polygon([(x, 64), (x + 32, 64), (x + 64, 0), (x + 32, 0)], fill=(20, 20, 20))
    img.save(out / "hazard.jpg", quality=90)
    # sketches of the car: side, top, front
    for k, view in enumerate(("side", "top", "front")):
        car_lines(512, 256, view=view, ink=(40, 50, 80), paper=(236, 232, 222), margin=24).save(
            out / f"sketch{k}.jpg", quality=90)
    # clay
    img = Image.new("RGB", (128, 128), (168, 116, 78))
    px = img.load()
    for y in range(128):
        for x in range(128):
            n = rnd.randint(-10, 10)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in px[x, y])
    mdir = ROOT / "baseq3r" / MODELS
    mdir.mkdir(parents=True, exist_ok=True)
    img.filter(ImageFilter.GaussianBlur(0.8)).save(mdir / "clay.jpg", quality=90)


def speckle(img, rnd, amount):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            n = rnd.randint(-amount, amount)
            px[x, y] = tuple(max(0, min(255, c + n)) for c in px[x, y])
    return img


def write_backstage_textures(out, rnd):
    """Garage and studio: floors, prints, machines, screens."""
    from PIL import Image, ImageDraw, ImageFilter

    def centred(d, text, f, cx, cy, fill):
        w = d.textlength(text, font=f)
        bb = d.textbbox((0, 0), text, font=f)
        d.text((cx - w / 2, cy - (bb[1] + bb[3]) / 2), text, font=f, fill=fill)

    # floors: grey epoxy (garage), light smooth resin with faint seams (studio)
    im = speckle(Image.new("RGB", (256, 256), (104, 106, 110)), rnd, 7).filter(ImageFilter.GaussianBlur(0.6))
    im.save(out / "garage_floor.jpg", quality=90)
    im = speckle(Image.new("RGB", (256, 256), (206, 206, 204)), rnd, 3).filter(ImageFilter.GaussianBlur(0.8))
    d = ImageDraw.Draw(im)
    d.line([(0, 0), (255, 0)], fill=(188, 188, 186), width=1)
    d.line([(0, 0), (0, 255)], fill=(188, 188, 186), width=1)
    im.save(out / "studio_floor.jpg", quality=92)
    # tool chest front: red drawers with chrome handles
    im = Image.new("RGB", (256, 256), (178, 24, 22))
    d = ImageDraw.Draw(im)
    y = 6
    for hgt in (26, 26, 26, 34, 34, 44, 52):
        d.rectangle([6, y, 249, y + hgt - 4], outline=(110, 12, 12), width=2)
        d.rectangle([80, y + 6, 176, y + 11], fill=(200, 200, 204))
        y += hgt
    im.save(out / "chest_front.jpg", quality=90)
    # pegboard with tool shapes
    im = Image.new("RGB", (512, 256), (150, 132, 104))
    d = ImageDraw.Draw(im)
    for yy in range(8, 256, 16):
        for xx in range(8, 512, 16):
            d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], fill=(92, 80, 62))
    tool = (46, 48, 54)
    for k in range(7):                      # spanners, getting bigger
        x = 30 + k * 26
        ln = 90 + k * 8
        d.rounded_rectangle([x - 4, 40, x + 4, 40 + ln], 3, fill=tool)
        d.ellipse([x - 10, 28, x + 10, 50], fill=tool)
        d.ellipse([x - 4, 22, x + 4, 34], fill=(150, 132, 104))
    for k in range(5):                      # screwdrivers
        x = 240 + k * 20
        d.rounded_rectangle([x - 6, 30, x + 6, 80], 4, fill=(200, 160, 20) if k % 2 else (180, 30, 30))
        d.rectangle([x - 1, 80, x + 1, 150 + k * 8], fill=tool)
    d.rectangle([370, 40, 380, 190], fill=(120, 80, 40))    # hammer
    d.rectangle([350, 30, 400, 52], fill=tool)
    for k in range(3):                      # pliers
        x = 430 + k * 28
        d.line([(x, 40), (x - 8, 170)], fill=(180, 30, 30), width=7)
        d.line([(x, 40), (x + 8, 170)], fill=(180, 30, 30), width=7)
        d.ellipse([x - 6, 30, x + 6, 48], fill=tool)
    d.rectangle([20, 210, 490, 240], fill=(60, 60, 66))     # socket rail
    for k in range(18):
        d.ellipse([30 + k * 25, 214, 50 + k * 25, 236], fill=(170, 170, 176))
    im.save(out / "pegboard.jpg", quality=90)
    # machines
    im = Image.new("RGB", (256, 128), (70, 74, 80))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 246, 118], outline=(40, 42, 46), width=3)
    d.text((24, 24), "WHEEL BALANCER", font=font(20, "Bold"), fill=(230, 230, 230))
    for k in range(6):
        d.rectangle([24 + k * 36, 70, 52 + k * 36, 100], fill=(40, 42, 46), outline=(120, 120, 126))
    im.save(out / "balancer_front.jpg", quality=90)
    im = Image.new("RGB", (128, 64), (10, 14, 10))
    d = ImageDraw.Draw(im)
    centred(d, "0  0", font(40, "Bold"), 64, 32, (255, 60, 40))
    im.save(out / "balancer_display.jpg", quality=90)
    im = Image.new("RGB", (256, 256), (176, 178, 182))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 240, 200], outline=(120, 122, 126), width=4)
    d.rectangle([40, 40, 216, 176], fill=(36, 30, 26))
    d.rectangle([150, 212, 240, 244], fill=(12, 12, 12))
    d.text((158, 214), "60\u00b0C", font=font(24, "Bold"), fill=(255, 120, 30))
    d.text((18, 214), "CLAY", font=font(24, "Bold"), fill=(60, 60, 64))
    im.save(out / "oven_front.jpg", quality=90)
    # bench top (wood), cartons, surface plate, clay tools, alu
    im = Image.new("RGB", (256, 256), (150, 104, 62))
    d = ImageDraw.Draw(im)
    for yy in range(0, 256, 3):
        c = 140 + rnd.randint(-16, 12)
        d.line([(0, yy), (255, yy + rnd.randint(-2, 2))], fill=(c, int(c * 0.68), int(c * 0.40)))
    im.filter(ImageFilter.GaussianBlur(0.7)).save(out / "bench_top.jpg", quality=90)
    im = speckle(Image.new("RGB", (128, 128), (172, 130, 82)), rnd, 6)
    ImageDraw.Draw(im).rectangle([56, 0, 72, 127], fill=(196, 166, 110))
    im.save(out / "carton.jpg", quality=90)
    im = speckle(Image.new("RGB", (128, 128), (40, 40, 44)), rnd, 14).filter(ImageFilter.GaussianBlur(0.5))
    im.save(out / "surface_plate.jpg", quality=90)
    im = Image.new("RGB", (256, 128), (150, 152, 156))
    d = ImageDraw.Draw(im)
    for k in range(9):
        x = 14 + k * 26
        d.rectangle([x, 20, x + 6, 100], fill=(90, 60, 30))
        d.rectangle([x - 3, 14, x + 9, 24], fill=(70, 70, 74))
    d.ellipse([150, 60, 240, 118], fill=(168, 116, 78))
    im.save(out / "clay_tools.jpg", quality=90)
    im = Image.new("RGB", (128, 128), (196, 198, 202))
    d = ImageDraw.Draw(im)
    for yy in range(128):
        c = 190 + rnd.randint(-8, 8)
        d.line([(0, yy), (127, yy)], fill=(c, c + 2, c + 6))
    im.save(out / "alu.jpg", quality=90)
    # bay numbers
    for k in range(1, 6):
        im = Image.new("RGB", (256, 128), (28, 28, 32))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 255, 127], outline=YELLOW, width=6)
        centred(d, f"BAY {k}", font(64, "Black"), 128, 64, YELLOW)
        im.save(out / f"bay{k}.jpg", quality=92)
    # CAD screens: the car in lines on dark blue, a tool bar
    for k, (view, ink) in enumerate((("side", (120, 220, 255)), ("top", (255, 210, 90)), ("front", (140, 255, 170)))):
        im = car_lines(512, 256, view=view, ink=ink, paper=(14, 22, 44), margin=40)
        d = ImageDraw.Draw(im)
        for x in range(0, 512, 32):
            d.line([(x, 20), (x, 255)], fill=(24, 36, 64))
        for y in range(20, 256, 32):
            d.line([(0, y), (511, y)], fill=(24, 36, 64))
        d.rectangle([0, 0, 511, 18], fill=(40, 46, 60))
        for j in range(8):
            d.rectangle([6 + j * 22, 4, 20 + j * 22, 14], fill=(90, 100, 120))
        im.save(out / f"cad{k}.jpg", quality=90)
    # colour rendering: the car flat shaded in yellow with its fade to black
    car_render(512, 256).save(out / "render.jpg", quality=92)
    # tape drawing 1:1: board 240 x 60 units, the side view at true size, blue grid
    tape_drawing(1024, 256, 240.0).save(out / "tape.jpg", quality=92)
    # colour, material, finish: the four paints with their fade, material chips
    im = Image.new("RGB", (1024, 256), (236, 236, 234))
    d = ImageDraw.Draw(im)
    paints = ((255, 204, 0), (200, 24, 30), (30, 80, 200), (30, 150, 70))
    for k, c in enumerate(paints):
        x = 24 + k * 150
        for j in range(8):
            t = j / 7
            d.rectangle([x, 24 + j * 24, x + 120, 46 + j * 24], fill=tuple(int(v * (1 - t) + 8 * t) for v in c))
    chips = ((30, 30, 32), (120, 122, 126), (90, 60, 40), (210, 210, 214), (20, 20, 20), (180, 150, 110))
    for k, c in enumerate(chips):
        x, y = 640 + (k % 3) * 120, 24 + (k // 3) * 110
        d.rounded_rectangle([x, y, x + 100, y + 90], 8, fill=c)
    for x in range(640, 740, 6):                 # carbon weave on the first chip
        d.line([(x, 24), (x + 20, 114)], fill=(50, 50, 54), width=2)
    im.save(out / "cmf.jpg", quality=92)
    # studio wall graphic
    im = Image.new("RGB", (2048, 128), (236, 236, 234))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 90, 127], fill=YELLOW)
    d.text((130, 14), "PROJECT 25", font=font(92, "Black"), fill=(24, 24, 28))
    d.text((1000, 30), "DESIGN STUDIO", font=font(70, "Bold"), fill=(120, 120, 126))
    im.save(out / "studio_graphic.jpg", quality=92)


def car_render(w, h):
    """Project 25 from the side, flat shaded, yellow fading to black at the back."""
    from PIL import Image, ImageDraw
    from make_parked_cars import PLAYERS, read_md3
    surfs, _, _ = read_md3(PLAYERS / "project25" / "body_2.md3")
    tris = []
    for sf in surfs:
        xyz = np.array(sf.xyz, dtype=float)
        for t in sf.tris:
            p = xyz[list(t)]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            ln = np.linalg.norm(n)
            if ln < 1e-9 or n[1] / ln > -0.05:      # faces towards -y (the viewer)
                continue
            tris.append((p[:, 1].mean(), p, n / ln, sf.name.lower()))
    allp = np.array([q for _, p, _, _ in tris for q in p])
    lo, hi = allp.min(0), allp.max(0)
    k = min((w - 60) / (hi[0] - lo[0]), (h - 60) / (hi[2] - lo[2]))

    def P(q):
        return ((w - k * (hi[0] - lo[0])) / 2 + k * (q[0] - lo[0]), h - 30 - k * (q[2] - lo[2]))
    img = Image.new("RGB", (w, h), (238, 236, 230))
    d = ImageDraw.Draw(img)
    d.ellipse([40, h - 44, w - 40, h - 18], fill=(210, 208, 202))
    light = np.array([-0.3, -0.6, 0.75])
    light /= np.linalg.norm(light)
    for _, p, n, name in sorted(tris, key=lambda a: -a[0]):
        sh = 0.45 + 0.55 * max(0.0, float(n @ light))
        fade = min(1.0, max(0.0, (p[:, 0].mean() - lo[0]) / (hi[0] - lo[0]) * 1.6))
        if "glass" in name or "window" in name:
            c = (40, 44, 52)
        elif "wheel" in name or "tyre" in name or "tire" in name:
            c = (30, 30, 30)
        else:
            c = tuple(int(v * fade + 12 * (1 - fade)) for v in YELLOW)
        d.polygon([P(q) for q in p], fill=tuple(int(v * sh) for v in c))
    return img


def tape_drawing(w, h, width_units):
    """The side view at 1:1 on a board width_units wide: black tape on white, a
    fine blue grid every 10 units (about 40 cm)."""
    from PIL import Image, ImageDraw, ImageFilter
    from make_parked_cars import PLAYERS, read_md3
    surfs, _, _ = read_md3(PLAYERS / "project25" / "body_2.md3")
    k = w / width_units
    pts = np.array([v for sf in surfs for v in sf.xyz])
    lo, hi = pts.min(0), pts.max(0)
    ox = (w - k * (hi[0] - lo[0])) / 2
    base = h - 24

    def P(q):
        return (ox + k * (q[0] - lo[0]), base - k * (q[2] - lo[2]))
    img = Image.new("RGB", (w, h), (244, 244, 242))
    d = ImageDraw.Draw(img)
    for x in np.arange(0, w, 10 * k):
        d.line([(x, 0), (x, h)], fill=(196, 214, 236))
    for y in np.arange(base, 0, -10 * k):
        d.line([(0, y), (w, y)], fill=(196, 214, 236))
    d.line([(0, base), (w, base)], fill=(60, 90, 160), width=2)    # ground line
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    for sf in surfs:
        for t in sf.tris:
            dm.polygon([P(sf.xyz[i]) for i in t], fill=255)
    edge = mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
    img.paste(Image.new("RGB", (w, h), (14, 14, 14)), (0, 0), edge)
    for xt in (34.5, -33.5):                  # wheel centres from the tags
        cx, cy = P((xt, 0, -7.6))
        r = 8.6 * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(14, 14, 14), width=4)
        d.line([(cx - 6, cy), (cx + 6, cy)], fill=(200, 40, 40), width=2)
        d.line([(cx, cy - 6), (cx, cy + 6)], fill=(200, 40, 40), width=2)
    return img


def car_lines(w, h, view, ink, paper, margin, width=1, outline_only=False):
    """Project 25 drawn from its model from one side: the outline and the
    feature lines (edges where the surface bends by more than 35 degrees)."""
    from PIL import Image, ImageDraw, ImageFilter
    from make_parked_cars import PLAYERS, read_md3
    surfs, _, _ = read_md3(PLAYERS / "project25" / "body_2.md3")
    ax = {"side": (0, 2), "top": (0, 1), "front": (1, 2)}[view]
    pts = np.array([v for s in surfs for v in s.xyz])[:, ax]
    lo, hi = pts.min(0), pts.max(0)
    k = min((w - 2 * margin) / (hi[0] - lo[0]), (h - 2 * margin) / (hi[1] - lo[1]))
    ox = (w - k * (hi[0] - lo[0])) / 2
    oy = (h - k * (hi[1] - lo[1])) / 2

    def P(p):
        return (ox + k * (p[ax[0]] - lo[0]), h - oy - k * (p[ax[1]] - lo[1]))
    img = Image.new("RGB", (w, h), paper)
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    for s in surfs:
        for t in s.tris:
            dm.polygon([P(s.xyz[i]) for i in t], fill=255)
    edge = mask.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(2 * width + 1))
    img.paste(Image.new("RGB", (w, h), ink), (0, 0), edge)
    if outline_only:
        return img
    d = ImageDraw.Draw(img, "RGBA")
    col = ink + (150,)
    cos_lim = math.cos(math.radians(35))
    for s in surfs:
        xyz = np.array(s.xyz, dtype=float)
        key = {tuple(np.round(v, 2)): i for i, v in enumerate(xyz)}     # weld split vertices
        idx = [key[tuple(np.round(v, 2))] for v in xyz]
        faces = {}
        for t in s.tris:
            a, b, c = (xyz[i] for i in t)
            n = np.cross(b - a, c - a)
            ln = np.linalg.norm(n)
            if ln < 1e-9:
                continue
            n /= ln
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                faces.setdefault(tuple(sorted((idx[e[0]], idx[e[1]]))), []).append(n)
        for (i, j), ns in faces.items():
            if len(ns) == 2 and float(np.dot(ns[0], ns[1])) > cos_lim:
                continue
            if len(ns) == 1:
                continue      # open borders are mostly seams between parts
            d.line([P(xyz[i]), P(xyz[j])], fill=col, width=width)
    return img


def write_shader():
    T = f"textures/{TEX}"

    def lit(name, image, extra=(), stage=()):
        rgb = [] if any("rgbGen" in s for s in stage) else ["\t\trgbGen identity"]
        return [T + name, "{", f"\tqer_editorimage {image}", *extra, "\t{", f"\t\tmap {image}", *stage, *rgb,
                "\t}", "\t{", "\t\tmap $lightmap", "\t\tblendFunc GL_DST_COLOR GL_ZERO", "\t\trgbGen identity", "\t}",
                "}", ""]

    def tinted(name, image, rgb, extra=()):
        return lit(name, image, extra, (f"\t\trgbGen const ( {rgb[0]:.2f} {rgb[1]:.2f} {rgb[2]:.2f} )",))

    def world(name, image, tile, extra=(), rgb=None):
        k = 1.0 / tile
        st = [f"\t\ttcGen vector ( {k:.6f} 0 0 ) ( 0 {k:.6f} 0 )"]
        if rgb:
            st.append(f"\t\trgbGen const ( {rgb[0]:.2f} {rgb[1]:.2f} {rgb[2]:.2f} )")
        return lit(name, image, ("\tq3map_nonplanar",) + tuple(extra), tuple(st))

    def screen(name, image, value=60, extra_stage=()):
        """Self lit picture (LED): full bright, lights the room a little."""
        return [T + name, "{", f"\tqer_editorimage {image}", "\tsurfaceparm nomarks", "\tsurfaceparm nolightmap",
                f"\tq3map_surfacelight {value}", f"\tq3map_lightImage {image}", "\tq3map_lightSubdivide 128",
                "\t{", f"\t\tmap {image}", *extra_stage, "\t\trgbGen identity", "\t}", "}", ""]

    def glow(name, rgb, value):
        return [T + name, "{", "\tqer_editorimage textures/q3r_signage/white.jpg", "\tsurfaceparm nomarks",
                "\tsurfaceparm nolightmap", f"\tq3map_surfacelight {value}",
                f"\tq3map_lightRGB {rgb[0]} {rgb[1]} {rgb[2]}", "\t{", "\t\tmap textures/q3r_signage/white.jpg",
                f"\t\trgbGen const ( {rgb[0]} {rgb[1]} {rgb[2]} )", "\t}", "}", ""]

    def printed(name, image, k):
        """A print (board, banner, sign): no lightmap, so the renderer makes no
        bumps from the picture (r_genNormalMaps); a fixed brightness instead."""
        return [T + name, "{", f"\tqer_editorimage {image}", "\tsurfaceparm nomarks", "\tsurfaceparm nolightmap",
                "\t{", f"\t\tmap {image}", f"\t\trgbGen const ( {k:.2f} {k:.2f} {k:.2f} )", "\t}", "}", ""]

    def crowd_row(k):
        image = f"textures/q3r_people/peeprow0{k}.tga"
        return [T + f"crowdrow{k}", "{", f"\tqer_editorimage {image}", "\tsurfaceparm nonsolid", "\tsurfaceparm trans",
                "\tsurfaceparm nomarks", "\tsurfaceparm alphashadow", "\tcull none", "\t{", f"\t\tmap {image}",
                "\t\talphaFunc GE128", "\t\tdepthWrite", "\t\trgbGen vertex", "\t}", "}", ""]

    metal = ("\tsurfaceparm SURF_METAL",)
    conc = ("\tsurfaceparm SURF_ASPHALT",)
    own = lambda n: f"textures/{TEX}{n}.jpg"    # noqa: E731
    out = ["// Project 25 Reveal - deathmatch in the launch hall of Project 25.",
           "// Written by tools/maptools/make_p25reveal.py. Compile with -custinfoparms.", ""]
    out += world("floor", own("hall_floor"), 256, conc)
    out += world("hall_floor", own("hall_floor"), 256, conc)
    out += world("garage_floor", own("garage_floor"), 256, conc)
    out += world("studio_floor", own("studio_floor"), 256, conc, (0.80, 0.80, 0.80))
    out += lit("wall_panel", own("wall_panel"))
    out += tinted("ceiling", "textures/q3r_building/wellblech.jpg", (0.16, 0.16, 0.19), metal)
    out += tinted("bs_ceiling", own("wall_panel"), (0.80, 0.80, 0.84))
    out += tinted("bs_wall", "textures/q3r_building/concrete02.jpg", (0.88, 0.88, 0.90))
    out += lit("stage_top", own("stage_top"), conc)
    out += glow("stage_edge", (1.0, 0.80, 0.0), 300)
    out += lit("turntable", own("turntable"), metal)
    out += glow("turntable_edge", (0.90, 0.92, 1.0), 200)
    out += world("deck", "textures/base_floor/diamond2.jpg", 128, metal, (0.70, 0.70, 0.74))
    out += lit("deck_edge", own("hazard"))
    out += tinted("deck_under", "textures/q3r_metals/plate01.tga", (0.30, 0.30, 0.33), metal)
    out += world("ramp", "textures/base_floor/diamond2.jpg", 128, metal, (0.62, 0.62, 0.66))
    out += tinted("ramp_side", "textures/q3r_metals/plate01.tga", (0.55, 0.55, 0.60), metal)
    out += tinted("post", "textures/q3r_metals/plate01.tga", (0.85, 0.66, 0.05), metal)
    out += world("bank", own("bank"), 256, conc)
    out += lit("bank_side", own("hazard"))
    out += lit("hazard", own("hazard"))
    out += tinted("frame", "textures/q3r_metals/plate01.tga", (0.10, 0.10, 0.12), metal)
    out += tinted("truss", "textures/q3r_metals/plate01.tga", (0.34, 0.34, 0.37), metal)
    out += tinted("cable", "textures/q3r_metals/plate01.tga", (0.05, 0.05, 0.05), metal)
    out += tinted("barrier_top", "textures/q3r_road/concrete2.jpg", (0.50, 0.50, 0.54))
    for k in range(4):
        out += printed(f"banner{k}", own(f"banner{k}"), 0.85)
    out += lit("crowdtop", "textures/q3r_people/crowd01.jpg", ("\tsurfaceparm nonsolid", "\tq3map_lightmapSampleSize 32"))
    out += tinted("tribune_riser", "textures/q3r_road/concrete2.jpg", (0.42, 0.42, 0.46))
    for k in range(1, 5):
        out += crowd_row(k)
    out += screen("screen_main", own("screen_main"), 90)
    out += screen("screen_cube", own("screen_cube"), 70)
    out += screen("screen_side", own("screen_side"), 60)
    out += screen("ticker", own("ticker"), 40, ("\t\ttcMod scroll 0.12 0",))
    out += screen("sign_garage", own("sign_garage"), 50)
    out += screen("sign_studio", own("sign_studio"), 50)
    out += glow("cube_under", (1.0, 0.85, 0.45), 200)
    out += glow("lamp_white", (0.95, 0.97, 1.0), 600)
    # backstage: garage and studio
    white = "textures/q3r_signage/white.jpg"
    plate = "textures/q3r_metals/plate01.tga"
    out += tinted("wall_band", own("wall_panel"), (0.42, 0.42, 0.46))
    out += tinted("hazard_line", white, (1.0, 0.78, 0.0))
    out += tinted("bay_line", white, (1.0, 0.80, 0.0))
    out += lit("chest_front", own("chest_front"), metal)
    out += tinted("chest_side", plate, (0.70, 0.10, 0.09), metal)
    out += tinted("chest_top", plate, (0.20, 0.20, 0.22), metal)
    out += tinted("rubber", plate, (0.06, 0.06, 0.07))
    out += tinted("rack_steel", own("alu"), (0.55, 0.57, 0.62), metal)
    out += tinted("rack_shelf", plate, (0.40, 0.42, 0.46), metal)
    out += tinted("machine", plate, (0.30, 0.31, 0.34), metal)
    out += tinted("machine_top", plate, (0.45, 0.46, 0.50), metal)
    out += tinted("machine_red", plate, (0.72, 0.12, 0.10), metal)
    out += tinted("machine_yellow", plate, (0.95, 0.72, 0.05), metal)
    out += tinted("funnel", plate, (0.75, 0.60, 0.06), metal)
    out += printed("balancer_front", own("balancer_front"), 0.8)
    out += screen("balancer_display", own("balancer_display"), 10)
    out += lit("bench_top", own("bench_top"))
    out += printed("pegboard", own("pegboard"), 0.8)
    out += lit("carton", own("carton"))
    out += lit("carton_top", own("carton"))
    for k in range(1, 6):
        out += printed(f"bay{k}", own(f"bay{k}"), 0.9)
    out += glow("lamp_strip", (0.96, 0.97, 1.0), 800)
    out += glow("light_panel", (0.96, 0.97, 1.0), 500)
    out += glow("probe", (1.0, 0.15, 0.1), 60)
    out += tinted("desk_top", white, (0.92, 0.92, 0.92))
    out += tinted("alu", own("alu"), (0.74, 0.75, 0.78), metal)
    out += tinted("chair", plate, (0.12, 0.12, 0.14))
    out += tinted("plinth", white, (0.88, 0.88, 0.88))
    out += lit("surface_plate", own("surface_plate"))
    out += tinted("steel", own("alu"), (0.80, 0.81, 0.84), metal)
    out += tinted("steel_top", own("alu"), (0.62, 0.63, 0.66), metal)
    out += printed("oven_front", own("oven_front"), 0.85)
    out += printed("clay_tools", own("clay_tools"), 0.8)
    for k in range(3):
        out += screen(f"cad{k}", own(f"cad{k}"), 20)
    for name in ("sketch0", "sketch1", "sketch2", "render", "tape", "cmf", "studio_graphic"):
        out += printed(name, own(name), 0.9)
    out += [T + "boundary", "{", "\tqer_trans 0.15", "\t// invisible but SOLID (Bullet only takes solid brushes)",
            "\tsurfaceparm nodraw", "\tsurfaceparm nolightmap", "\tsurfaceparm trans", "\tsurfaceparm nomarks",
            "\tsurfaceparm noimpact", "\tsurfaceparm detail", "}", ""]
    clay = f"{MODELS}/clay.jpg"
    out += [f"{MODELS}/clay", "{", f"\tqer_editorimage {clay}", "\t{", f"\t\tmap {clay}", "\t\trgbGen lightingDiffuse",
            "\t}", "}", ""]
    path = ROOT / "baseq3r" / "scripts" / f"{NAME}.shader"
    path.write_text("\n".join(out), encoding="utf-8")
    lst = ROOT / "baseq3r" / "scripts" / "shaderlist.txt"
    names = lst.read_text(encoding="utf-8").splitlines()
    for need in (NAME, "q3r_parked"):     # q3map2 reads only the listed shader files
        if need not in names:
            names.append(need)
    if True:
        lst.write_text("\n".join(names) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- checks and output

def clear(x, y, z, r=40, h=20):
    for planes in SOLIDS:
        hit = True
        for n, d in planes:
            reach = r * (abs(n[0]) + abs(n[1])) + h * abs(n[2])
            if dot(n, (x, y, z)) - reach > d:
                hit = False
                break
        if hit:
            return False
    return True


def validate():
    starts = [e for e in ENTITIES if e["classname"] == "info_player_deathmatch"]
    pickups = [e for e in ENTITIES if e["classname"].startswith(("item_", "ammo_", "weapon_", "rally_"))
               and e["classname"] != "rally_scripted_object"]
    bad = []
    for e in starts:
        x, y, z = map(float, e["origin"].split())
        if not clear(x, y, z, r=56, h=20):
            bad.append(e)
    for e in pickups:
        x, y, z = map(float, e["origin"].split())
        if not clear(x, y, z, r=20, h=14):
            bad.append(e)
    assert not bad, bad
    pos = [tuple(map(float, e["origin"].split())) for e in starts]
    min_gap = min(math.dist(a, b) for i, a in enumerate(pos) for b in pos[i + 1:])
    assert min_gap > 500, min_gap

    def free(pts, z):
        return all(clear(x, y, z + 24, r=34, h=12) for x, y in pts)
    sx, sy = STAGE
    lines = {
        # a lap round the hall, inside the banks
        "hall_lap": free([(x, HS + 300) for x in np.linspace(-1900, 1900, 40)] +
                         [(x, 1300) for x in np.linspace(-1000, 1000, 20)] +
                         [(-1000, y) for y in np.linspace(-1500, 1300, 30)] +
                         [(1000, y) for y in np.linspace(-1500, 1300, 30)], 1),
        "over_stage": free([(sx + x, sy) for x in np.linspace(-STAGE_R + 20, -TURN_RB - 30, 12)], STAGE_H),
        "galleries": all(free([(s * 2176, y) for y in np.linspace(-GAL_Y + 60, GAL_Y - 60, 30)], GAL_H)
                         for s in (-1, 1)),
        "under_galleries": all(free([(s * 2250, y) for y in np.linspace(-200, 200, 10)], 1) for s in (-1, 1)),
        "ramps": all(clear(s * x, t * 704, GAL_H * (abs(x) - RAMP_X) / (GAL_X - RAMP_X) + 30, r=30, h=8)
                     for s in (-1, 1) for t in (-1, 1) for x in np.linspace(RAMP_X + 40, GAL_X - 40, 20)),
        "gates": free([(x, y) for a, b in DOORS for x in ((a + b) / 2,) for y in np.linspace(HN - 200, HN + 400, 12)], 1),
        "backstage_loop": free([(x, 1950) for x in np.linspace(-2000, 2000, 40)], 1),
    }
    assert all(lines.values()), lines
    return {
        "map": NAME, "hall": [2 * HX, HN - HS, ROOF], "backstage_depth": BS_N - HN - WALL,
        "stage": {"radius": STAGE_R, "height": STAGE_H,
                  "edge_degrees": round(math.degrees(math.atan(STAGE_H / (STAGE_RB - STAGE_R))), 1)},
        "galleries": {"height": GAL_H, "clearance_under": GAL_H - 24,
                      "ramp_degrees": round(math.degrees(math.atan(GAL_H / (GAL_X - RAMP_X))), 1)},
        "corner_banks": {"size": BANK_D, "height": BANK_H,
                         "degrees": round(math.degrees(math.atan(BANK_H / (BANK_D / math.sqrt(2)))), 1)},
        "spawns": len(starts), "spawn_min_gap": round(min_gap), "paths_clear": lines,
        "brushes_world": len(BRUSHES),
        "pickups": {c: sum(1 for e in pickups if e["classname"] == c) for c in sorted({e["classname"] for e in pickups})},
    }


def write_map():
    fields = {"classname": "worldspawn", "message": "Project 25 Reveal", "_ambient": "36", "_minlight": "24",
              "gridsize": "96 96 128", "_blocksize": "1024 1024 4096", "autoExposureMinMax": "-2 1"}
    text = ["// Generated by tools/maptools/make_p25reveal.py. Q3 brush format.", "{"]
    text += [f'"{k}" "{v}"' for k, v in fields.items()]
    text += BRUSHES
    text.append("}")
    for ent in ENTITIES:
        body = [f'"{k}" "{v}"' for k, v in ent.items() if k != "_brushes"] + ent.get("_brushes", [])
        text.append("{\n" + "\n".join(body) + "\n}")
    target = ROOT / "baseq3r" / "maps" / f"{NAME}.map"
    target.write_text("\n".join(text) + "\n", encoding="ascii")
    arena = ROOT / "baseq3r" / "scripts" / f"{NAME}.arena"
    arena.write_text("\n".join([
        "{", f'map "{NAME}"', 'longname "Project 25 Reveal"', "fraglimit 20",
        'type "q3r_dm q3r_team_dm q3r_derby q3r_hotpotato"', 'bots "Jim Bobby Sam Bee Kuro Tanya"', 'starts "12"',
        'observerspots "0"', 'weapons "RL,RG,SG,PG,FT"', 'powerups "Quad & Mines"', 'botsupport "Good"',
        'teams "2"', 'author "Q3Rally Team"', "}", ""]), encoding="ascii")
    return target


def overview(report):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = -HX - 200, HX + 200, TRIB_S - 200, BS_N + 200
    s = 1200 / (x1 - x0)
    W, H = 1200, int((y1 - y0) * s)
    im = Image.new("RGB", (W, H), (24, 24, 28))
    d = ImageDraw.Draw(im, "RGBA")

    def P(x, y):
        return ((x - x0) * s, (y1 - y) * s)
    colours = {"floor": (60, 60, 66), "stage_top": (40, 40, 44), "turntable": (90, 90, 96), "deck": (120, 120, 130),
               "ramp": (100, 100, 110), "bank": (150, 140, 100), "boundary": (200, 60, 60),
               "wall": (140, 140, 150), "garage_floor": (84, 84, 90), "studio_floor": (190, 190, 195)}
    for pts, ztop, mat in sorted(FOOT, key=lambda f: f[1]):
        if mat in ("common/caulk", "ceiling", "bs_ceiling"):
            continue
        if ztop >= BS_TOP:
            mat = "wall"
        hullp = pts[ConvexHull(pts).vertices] if len(np.unique(pts, axis=0)) > 2 else pts
        col = colours.get(mat)
        if col is None:
            g = int(min(235, 110 + ztop / 3))
            col = (g, g, g - 10)
        d.polygon([P(*p) for p in hullp], fill=col + (255,))
    for e in ENTITIES:
        if "origin" not in e:
            continue
        x, y, _ = map(float, e["origin"].split())
        u, v = P(x, y)
        c = e["classname"]
        if c == "info_player_deathmatch":
            a = math.radians(float(e["angle"]))
            d.ellipse([u - 6, v - 6, u + 6, v + 6], fill=(40, 200, 255))
            d.line([u, v, u + 14 * math.cos(a), v - 14 * math.sin(a)], fill=(40, 200, 255), width=2)
        elif c.startswith(("weapon_", "rally_weapon")):
            d.rectangle([u - 5, v - 5, u + 5, v + 5], fill=(230, 40, 40))
        elif c.startswith(("item_", "ammo_", "rally_item")):
            d.rectangle([u - 3, v - 3, u + 3, v + 3], fill=(250, 180, 0))
    for a, b in DOORS:
        d.rectangle([*P(a, HN + WALL), *P(b, HN)], fill=(24, 24, 28))
    u, v = P(*STAGE)
    d.ellipse([u - 9, v - 5, u + 9, v + 5], fill=(255, 204, 0))
    out = ROOT / "docs" / "maps" / "p25reveal"
    out.mkdir(parents=True, exist_ok=True)
    im.save(out / "p25reveal_layout.png")
    (out / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main():
    shell()
    floors()
    stage()
    galleries()
    corner_banks()
    tribune()
    north_wall()
    roof()
    garage()
    studio()
    players()
    items()
    report = validate()
    report["models"] = write_models()
    write_textures()
    write_shader()
    target = write_map()
    overview(report)
    print(json.dumps(report, indent=2))
    print("wrote", target)


if __name__ == "__main__":
    main()
