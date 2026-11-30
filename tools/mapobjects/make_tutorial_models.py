#!/usr/bin/env python3
"""Generate the models of the tutorial map q3r_tutorial (Red Mesa Junction).

    python3 tools/mapobjects/make_tutorial_models.py [--out baseq3r]

  models/mapobjects/q3r_tutorial/
    station.md3      the depot: adobe walls on a brick plinth, windows and doors
                     in painted frames, gabled corrugated roof, a canopy on posts
                     over the platform (-y), the name board on both long sides, a
                     chimney. 1800 x 420 (canopy to y -640), 400 high; origin on
                     the ground at the centre, the road side is +y.
    water_tower.md3  four raked timber legs with braces and a ladder, a stave
                     tank with steel hoops, conical roof, a swung-up spout.
                     Origin on the ground at the centre, 760 high.
    semaphore.md3    a lattice-look steel mast with ladder and platform, the arm
                     (red/white) at 470 pointing to +y, spectacle with a red and
                     a green lens, counterweight, concrete foot. Origin on the
                     ground at the mast.
    buffer_stop.md3  rail buffer: two bent rails, a red/white beam across y at
                     z 60 facing +x with two buffers, a heap of ballast.
    roundhouse_bay.md3 one stall of the roundhouse: brick piers and back wall,
                     an arched brick front with a painted trim, open wooden doors,
                     a sloped roof, the sign board above the arch (shader
                     textures/q3r_tutorial/sign_racing, _remap it per bay).
                     The door is at x 0, the stall runs to x 800, y +-190.
  plus their textures (trim.tga, window.tga, lens.tga).

The other textures are the map's (textures/q3r_tutorial/, written by
tools/maptools/make_tutorial.py). misc_models do not collide: the map gives
each an invisible solid brush. md3 coordinates stop at +-512, so the station,
the water tower and the stall are stored at half size: place them with
"modelscale" "2". Needs numpy.
"""
import argparse
import math
import os

import numpy as np

from meshlib import Mesh, box_uv, frustum, lathe_pts, rot_z, tube, write_md3, write_tga, noise

D = "models/mapobjects/q3r_tutorial/"
T = "textures/q3r_tutorial/"
TRIM, WINDOW, LENS = D + "trim", D + "window", D + "lens"
WALL, BRICK, WOOD, ROOF, STEEL = T + "station_wall", T + "brick", T + "wood", T + "roof", T + "steel"
TANK, ARM, BUFFER, PLANKS = T + "tank", T + "signal_arm", T + "buffer", T + "planks"
SIGN_STATION, SIGN_BAY = T + "sign_station", T + "sign_racing"
BALLAST = "textures/q3r_ctf4_03/ballast"


def quad(m, shader, pts, uv=None, scale=1 / 128, facing=None):
    """A flat quad facing `facing` (else as wound); uv: four (s, t), else planar world mapping."""
    p = np.array(pts, float)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n /= np.linalg.norm(n)
    if facing is not None and np.dot(n, facing) < 0:
        n = -n
    if uv is None:
        u = p[1] - p[0]
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        uv = [(np.dot(q, u) * scale, -np.dot(q, v) * scale) for q in p]
    m.add(shader, [tuple(q) for q in p], [tuple(n)] * 4, uv, [(0, 1, 2), (0, 2, 3)])


def beam(m, shader, a, b, w, scale=1 / 64):
    """A square timber from a to b, w thick (any direction)."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = np.linalg.norm(d)
    t = d / L
    ref = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(t, ref)
    u /= np.linalg.norm(u)
    v = np.cross(t, u)
    h = w / 2
    corners = [u * h + v * h, -u * h + v * h, -u * h - v * h, u * h - v * h]
    for k in range(4):
        c0, c1 = corners[k], corners[(k + 1) % 4]
        quad(m, shader, [a + c0, a + c1, b + c1, b + c0],
             uv=[(0, 0), (w * scale, 0), (w * scale, L * scale), (0, L * scale)], facing=c0 + c1)
    for end, sgn in ((a, -1), (b, 1)):
        quad(m, shader, [end + c for c in corners], uv=[(0, 0), (w * scale, 0), (w * scale, w * scale), (0, w * scale)],
             facing=t * sgn)


def cyl(m, shader, x, y, r, z0, z1, segs=12, r1=None, caps=True, urep=1.0):
    r1 = r if r1 is None else r1
    pts = ([(0.0, z0)] if caps else []) + [(r, z0), (r1, z1)] + ([(0.0, z1)] if caps else [])
    sub = Mesh()
    lathe_pts(sub, shader, pts, segs, u_rep=urep)
    for shd, pieces in sub.parts.items():
        for V, N, S, Tr in pieces:
            m.add(shd, [tuple(v + np.array((x, y, 0.0))) for v in V], list(N), list(S), Tr)


def rotated(m, build, angle, t):
    sub = Mesh()
    build(sub)
    R = rot_z(angle)
    for shd, pieces in sub.parts.items():
        for V, N, S, Tr in pieces:
            m.add(shd, [tuple(R @ v + np.array(t, float)) for v in V], [tuple(R @ n) for n in N], list(S), Tr)


# ---------------------------------------------------------------- station

def station():
    m = Mesh()
    L, W, H = 900.0, 210.0, 250.0            # half length, half width, eaves
    box_uv(m, BRICK, (-L - 6, -W - 6, -8), (L + 6, W + 6, 34), 1 / 128, skip=("bot",))
    box_uv(m, WALL, (-L, -W, 34), (L, W, H), 1 / 160, skip=("bot", "top"))
    # gabled roof (ridge along x), overhang 40, gable walls up to the ridge
    ridge, over = H + 120, 40.0
    for sgn in (1, -1):
        a = (-L - over, sgn * (W + over), H - 14)
        b = (L + over, sgn * (W + over), H - 14)
        c = (L + over, 0.0, ridge)
        d = (-L - over, 0.0, ridge)
        quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, 1))
        quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, -1))      # seen from below too
    for sx in (1, -1):
        pts = [(sx * L, -W, H), (sx * L, W, H), (sx * L, 0, ridge - 6)]
        p = pts if sx > 0 else pts[::-1]
        m.add(WALL, p, [(sx, 0, 0)] * 3, [(q[1] / 160, -q[2] / 160) for q in p], [(0, 1, 2)])
    # chimney
    box_uv(m, BRICK, (300, 40, H + 40), (350, 90, ridge + 70), 1 / 128, skip=("bot",))
    # corner pilasters and the trim under the eaves
    for sx in (1, -1):
        for sy in (1, -1):
            box_uv(m, TRIM, (sx * L - 10, sy * W - 10, 34), (sx * L + 10, sy * W + 10, H), 1 / 64,
                   skip=("bot", "top"))
    for sy in (1, -1):
        box_uv(m, TRIM, (-L - 8, sy * W - 8, H - 22), (L + 8, sy * W + 8, H - 8), 1 / 64, skip=("bot",))
    # windows and doors on both long sides, framed
    for sy in (1, -1):
        y = sy * (W + 1.5)
        for k in range(-4, 5):
            x = k * 190.0
            if k == 0:
                opening(m, x, y, sy, 90, 34, 200, WOOD, door=True)
            elif abs(k) in (2,):
                opening(m, x, y, sy, 70, 34, 190, WOOD, door=True)
            else:
                opening(m, x, y, sy, 70, 90, 200, WINDOW)
        # the name board above the middle door
        zb = H + 4
        ys = y + sy * 6
        pts = [(sy * 300, ys, zb), (-sy * 300, ys, zb), (-sy * 300, ys, zb + 90), (sy * 300, ys, zb + 90)]
        quad(m, SIGN_STATION, pts, uv=[(0, 1), (1, 1), (1, 0), (0, 0)], facing=(0, sy, 0))
        box_uv(m, WOOD, (-310, min(y, y + sy * 5), zb - 6), (310, max(y, y + sy * 5), zb + 96), 1 / 64)
    # the canopy over the platform: posts, braces, a lean-to roof
    depth, zc = 180.0, 230.0
    for k in range(-4, 5):
        x = k * 200.0
        cyl(m, TRIM, x, -W - depth + 20, 7, 0, zc, segs=8)
        beam(m, TRIM, (x, -W - depth + 20, zc - 60), (x, -W - depth + 80, zc - 4), 6)
        beam(m, TRIM, (x, -W, zc - 70), (x, -W - 60, zc - 4), 6)
    beam(m, TRIM, (-L + 60, -W - depth + 20, zc), (L - 60, -W - depth + 20, zc), 10)
    a, b = (-L + 40, -W - depth - 20, zc + 4), (L - 40, -W - depth - 20, zc + 4)
    c, d = (L - 40, -W, zc + 40), (-L + 40, -W, zc + 40)
    quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, 1))
    quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, -1))
    return m


def opening(m, x, y, sy, hw, z0, z1, shader, door=False):
    """A window or door at x on the wall plane y (outward sy): the pane and a painted frame."""
    f = 9.0
    yo = y + sy * 1.0
    pts = [(x - sy * hw, yo, z0), (x + sy * hw, yo, z0), (x + sy * hw, yo, z1), (x - sy * hw, yo, z1)]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)] if not door else \
        [(0, (z1 - z0) / 128), (2 * hw / 128, (z1 - z0) / 128), (2 * hw / 128, 0), (0, 0)]
    quad(m, shader, pts, uv=uv, facing=(0, sy, 0))
    yi, yf = (y, y + sy * 6)
    lo, hi = min(yi, yf), max(yi, yf)
    box_uv(m, TRIM, (x - hw - f, lo, z1), (x + hw + f, hi, z1 + f), 1 / 64, skip=("bot",))
    if not door:
        box_uv(m, TRIM, (x - hw - f, lo - (sy < 0) * 4, z0 - f), (x + hw + f, hi + (sy > 0) * 4, z0), 1 / 64)
    for sx in (-1, 1):
        box_uv(m, TRIM, (x + sx * hw - (f if sx < 0 else 0), lo, z0), (x + sx * hw + (f if sx > 0 else 0), hi, z1),
               1 / 64, skip=("bot", "top"))


# ---------------------------------------------------------------- water tower

def water_tower():
    m = Mesh()
    top, base, spread = 420.0, 150.0, 112.0
    legs = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    for sx, sy in legs:
        beam(m, WOOD, (sx * base, sy * base, -10), (sx * spread, sy * spread, top), 18)
    # braces: rings and crosses between neighbouring legs at two levels
    def leg_at(sx, sy, z):
        k = (z + 10) / (top + 10)
        r = base + (spread - base) * k
        return (sx * r, sy * r, z)
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for z in (130.0, 280.0, top - 10):
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            beam(m, WOOD, leg_at(*a, z), leg_at(*b, z), 9)
    for z0, z1 in ((10.0, 130.0), (130.0, 280.0), (280.0, top - 10)):
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            beam(m, STEEL, leg_at(*a, z0), leg_at(*b, z1), 3)
            beam(m, STEEL, leg_at(*b, z0), leg_at(*a, z1), 3)
    # deck, tank, hoops, roof
    box_uv(m, PLANKS, (-170, -170, top), (170, 170, top + 12), 1 / 128)
    cyl(m, TANK, 0, 0, 160, top + 12, top + 230, segs=24, urep=6.0)
    for z in (top + 40, top + 110, top + 180):
        cyl(m, STEEL, 0, 0, 163, z, z + 6, segs=24, caps=False)
    lathe_pts(m, ROOF, [(0.0, top + 300), (178.0, top + 224), (178.0, top + 216), (0.0, top + 216)], 24, u_rep=6.0)
    cyl(m, STEEL, 0, 0, 6, top + 296, top + 330, segs=6)
    # spout: a pipe swung up along the tank, chain, the ladder on +x
    tube(m, STEEL, [(150, 0, top + 120), (210, 0, top + 120), (240, 0, top + 30)], 11, sides=8)
    tube(m, STEEL, [(240, 0, top + 30), (232, 0, top + 200)], 1.5, sides=4)
    for sy in (-1, 1):
        beam(m, STEEL, (base + 14, sy * 22, -6), (spread + 14, sy * 22, top + 4), 4)
    for k in range(14):
        z = 20 + k * 28.0
        r = base + (spread - base) * (z + 10) / (top + 10) + 14
        beam(m, STEEL, (r, -22, z), (r, 22, z), 3)
    return m


# ---------------------------------------------------------------- semaphore

def semaphore():
    m = Mesh()
    box_uv(m, T + "ramp", (-30, -30, -20), (30, 30, 16), 1 / 64, skip=("bot",))
    frustum(m, STEEL, 4, 16, 16, 500, 9, cap1=True, uv=1 / 32)
    for k in range(17):                                  # lattice look: rungs on two faces
        z = 30 + k * 27.0
        beam(m, STEEL, (-12, 14, z), (12, 14, z + 22), 2)
        beam(m, STEEL, (-12, -14, z + 22), (12, -14, z), 2)
    box_uv(m, PLANKS, (-40, -30, 410), (40, 30, 416), 1 / 64)          # platform
    for sx in (-1, 1):
        beam(m, STEEL, (sx * 40, -30, 416), (sx * 40, -30, 450), 2)
    beam(m, STEEL, (-40, -30, 450), (40, -30, 450), 2)
    # the arm: a board towards +y, the spectacle at the pivot
    zp = 470.0
    quad(m, ARM, [(-14, 10, zp - 9), (-14, 150, zp - 9), (-14, 150, zp + 9), (-14, 10, zp + 9)],
         uv=[(0, 1), (1, 1), (1, 0), (0, 0)], facing=(-1, 0, 0))
    quad(m, ARM, [(-12, 150, zp - 9), (-12, 10, zp - 9), (-12, 10, zp + 9), (-12, 150, zp + 9)],
         uv=[(1, 1), (0, 1), (0, 0), (1, 0)], facing=(1, 0, 0))
    box_uv(m, STEEL, (-16, -30, zp - 40), (-12, 10, zp + 10), 1 / 32)
    for k, z in enumerate((zp - 28, zp - 6)):
        quad(m, LENS, [(-17, -24, z - 9), (-17, -6, z - 9), (-17, -6, z + 9), (-17, -24, z + 9)],
             uv=[(0.5 * k, 1), (0.5 * k + 0.5, 1), (0.5 * k + 0.5, 0), (0.5 * k, 0)], facing=(-1, 0, 0))
    box_uv(m, STEEL, (-18, -40, zp - 6), (-10, -26, zp + 6), 1 / 32)          # counterweight
    cyl(m, STEEL, -10, 0, 5, zp - 5, zp + 5, segs=8)
    # the lamp case behind the spectacle
    box_uv(m, STEEL, (-8, -26, zp - 40), (12, -4, zp + 4), 1 / 32)
    return m


# ---------------------------------------------------------------- buffer stop

def buffer_stop():
    m = Mesh()
    for sy in (-1, 1):
        y = sy * 36
        tube(m, STEEL, [(140, y, 5), (40, y, 5), (10, y, 30), (0, y, 66), (8, y, 70), (40, y, 18), (60, y, 5)],
             3.5, sides=6)
    box_uv(m, BUFFER, (-6, -120, 46), (12, 120, 86), 1 / 64)
    for sy in (-1, 1):
        tube(m, STEEL, [(12, sy * 70, 66), (34, sy * 70, 66)], 8, sides=10)
        tube(m, STEEL, [(34, sy * 70, 66), (38, sy * 70, 66)], 14, sides=12)
    lathe_pts(m, BALLAST, [(0.0, 26.0), (60.0, 18.0), (110.0, 0.0), (120.0, -4.0)], 12, u_rep=3.0)
    return m


# ---------------------------------------------------------------- roundhouse stall

def roundhouse_bay():
    m = Mesh()
    D_, W_, H_ = 800.0, 190.0, 340.0
    ow, oh = 140.0, 250.0                    # half width and height of the arch top
    for sy in (-1, 1):                       # side walls
        box_uv(m, BRICK, (40, sy * W_ - 16, -20), (D_, sy * W_ + 16, H_), 1 / 128, skip=("bot", "top"))
    box_uv(m, BRICK, (D_ - 32, -W_, -20), (D_, W_, H_), 1 / 128, skip=("bot", "top"))
    # the front: piers beside the opening and the arched header (a fan of quads)
    for sy in (-1, 1):
        box_uv(m, BRICK, (0, sy * ow if sy > 0 else -W_ - 16, -20), (40, W_ + 16 if sy > 0 else -ow, H_),
               1 / 128, skip=("bot",))
    spring, rise = oh - 50, 50.0
    steps = 10
    for k in range(steps):
        a0, a1 = math.pi * k / steps, math.pi * (k + 1) / steps
        p0 = (ow * math.cos(a0), spring + rise * math.sin(a0))
        p1 = (ow * math.cos(a1), spring + rise * math.sin(a1))
        am = (a0 + a1) / 2
        for x, sx in ((0.0, -1), (40.0, 1)):
            quad(m, BRICK, [(x, p0[0], p0[1]), (x, p0[0], H_), (x, p1[0], H_), (x, p1[0], p1[1])],
                 facing=(sx, 0, 0))
        quad(m, BRICK, [(0, p0[0], p0[1]), (0, p1[0], p1[1]), (40, p1[0], p1[1]), (40, p0[0], p0[1])],
             facing=(0, -math.cos(am), -math.sin(am)))
        # the painted trim round the arch
        quad(m, TRIM, [(-2, p0[0] * 1.08, p0[1] + 12), (-2, p1[0] * 1.08, p1[1] + 12),
                       (-2, p1[0], p1[1]), (-2, p0[0], p0[1])], scale=1 / 64, facing=(-1, 0, 0))
    for sy in (-1, 1):
        box_uv(m, TRIM, (-2, sy * ow - 8 if sy > 0 else -ow - 4, -20),
               (0, sy * ow + 4 if sy > 0 else -ow + 8, spring), 1 / 64, skip=("bot",))
    box_uv(m, TRIM, (-4, -W_ - 18, H_ - 14), (42, W_ + 18, H_), 1 / 64, skip=("bot",))
    # the open doors, swung back against the inside of the piers
    for sy in (-1, 1):
        y = sy * (ow + 4)
        pts = [(44, y, 0), (44 + ow, y, 0), (44 + ow, y, oh - 40), (44, y, oh - 40)]
        quad(m, PLANKS, pts, scale=1 / 128, facing=(0, sy, 0))
        quad(m, PLANKS, [(p[0], p[1] - sy * 6, p[2]) for p in pts], scale=1 / 128, facing=(0, -sy, 0))
    # sloped roof, high at the door
    a, b = (-30, -W_ - 30, H_ + 30), (-30, W_ + 30, H_ + 30)
    c, d = (D_ + 30, W_ + 30, H_ - 10), (D_ + 30, -W_ - 30, H_ - 10)
    quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, 1))
    quad(m, ROOF, [a, b, c, d], scale=1 / 96, facing=(0, 0, -1))
    # the sign board above the arch
    zb = spring + rise + 18
    quad(m, SIGN_BAY, [(-6, 150, zb), (-6, -150, zb), (-6, -150, zb + 72), (-6, 150, zb + 72)],
         uv=[(0, 1), (1, 1), (1, 0), (0, 0)], facing=(-1, 0, 0))
    box_uv(m, WOOD, (-5, -156, zb - 6), (0, 156, zb + 78), 1 / 64)
    return m


# ---------------------------------------------------------------- textures

def textures(mdir):
    rng = noise(64, 8, 3)

    def img(w, h, f):
        a = np.zeros((h, w, 4), np.uint8)
        for y in range(h):
            for x in range(w):
                a[y, x] = f(x, y)
        return a

    def trim(x, y):
        k = 0.9 + 0.1 * rng[y % 64, x % 64]
        return (int(60 * k), int(130 * k), int(130 * k), 255)          # faded turquoise paint
    write_tga(os.path.join(mdir, "trim.tga"), img(64, 64, trim))

    def window(x, y):
        bar = x % 64 in (31, 32, 33) or y % 64 in (31, 32, 33) or x < 3 or x > 124 or y < 3 or y > 124
        if bar:
            return (90, 64, 40, 255)
        g = 26 + int(30 * (1 - y / 128)) + (18 if (x + y) % 90 < 12 else 0)
        return (g, g + 8, g + 16, 255)
    write_tga(os.path.join(mdir, "window.tga"), img(128, 128, window))

    def lens(x, y):
        dx, dy = (x % 32) - 15.5, y - 15.5
        if dx * dx + dy * dy > 13 * 13:
            return (20, 20, 20, 255)
        return (230, 40, 30, 255) if x < 32 else (40, 220, 90, 255)
    write_tga(os.path.join(mdir, "lens.tga"), img(64, 32, lens))


HALF = ("station.md3", "water_tower.md3", "roundhouse_bay.md3")     # placed with "modelscale" "2"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.normpath(os.path.join(here, "..", "..", "baseq3r")))
    args = ap.parse_args()
    mdir = os.path.join(args.out, "models", "mapobjects", "q3r_tutorial")
    os.makedirs(mdir, exist_ok=True)
    for fname, build in (("station.md3", station), ("water_tower.md3", water_tower), ("semaphore.md3", semaphore),
                         ("buffer_stop.md3", buffer_stop), ("roundhouse_bay.md3", roundhouse_bay)):
        mesh = build()
        if fname in HALF:                    # md3 stops at +-512: built full size, stored at half
            for pieces in mesh.parts.values():
                for k, (V, N, S, Tr) in enumerate(pieces):
                    pieces[k] = (V * 0.5, N, S, Tr)
        ns, nv, nt, mins, maxs = write_md3(os.path.join(mdir, fname), D + fname, mesh)
        print(f"{fname}: {ns} surfaces, {nv} verts, {nt} tris, bounds {np.round(mins)} .. {np.round(maxs)}")
    textures(mdir)


if __name__ == "__main__":
    main()
