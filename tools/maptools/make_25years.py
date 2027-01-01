#!/usr/bin/env python3
"""Generate q3r_25years (25 Years Circuit): the birthday circuit for Q3Rally's 25th.

A round of about 5 km at sunset through five landscapes, counter clockwise
seen from above:

  1. the start/finish straight on the north shore of a lake (festival ground,
     fireworks over the lake at the finish),
  2. the forest: fast bends climbing north,
  3. the canyon: sandstone, bends along the mesa,
  4. a tunnel through the ridge and the crest of a dam (the reservoir on the
     right, the valley below on the left),
  5. down into the city, whose streets draw a "25" as on a digital display
     (right angled corners), then over a bridge across the river,
  6. the riverside avenue back to the start.

The ground is one height field (as in Riviera Run), cut and filled to the
road; ground layers are blended per vertex with a q3map2 index map; collision
is closed triangular detail brushes on a 64/128/256/512 grid, fine only near
the road. The centre line is a closed loop (LoopCourse below): sample 0 is the
start/finish line.

Stage 1: the drivable shell (ground, road, tunnel, dam, city blocks, bridge,
water, walls, start/finish, checkpoints, start grid, bot route). Forest,
canyon dressing, facades, the festival ground and the fireworks follow.

Writes the .map, index map, shader script, arena, bot route, intro camera
route, an overview image and docs/maps/25years/validation.json.
Run with Python 3 + Pillow + numpy.
"""
from __future__ import annotations

import json
import math
import random
from functools import partial
from itertools import combinations
from pathlib import Path

from q3r_mapgen import (Course, HeightField, MapBuilder, Race, ShaderKit, fitted, keyed, num, plane, runs,
                        smooth)
from q3r_mapgen import strip as course_strip

ROOT = Path(__file__).resolve().parents[2]
NAME = "q3r_25years"
TITLE = "25 Years Circuit"
TEX = "q3r_25years/"
DETAIL = 134217728
STEP = 64
FLOOR = -256
SAMPLE = 32
SHOULDER = 36           # verge beside the asphalt
CUT, FILL = 1.0, 0.9     # side slopes of the cuttings and embankments
U = 24.0                # units per metre of the plan
ORIGIN = (700.0, 600.0)  # plan metres at the map origin
LAKE_Z = 150            # the lake at the finish
RES_Z = 1080            # the reservoir behind the dam
CITY_Z = 380            # the city streets


def P(xm, ym):
    """Plan metres to map units."""
    return ((xm - ORIGIN[0]) * U, (ym - ORIGIN[1]) * U)


def rounded(pts, r, n=7):
    """A polyline with its corners rounded by radius r (plan metres): the
    control points of the city streets (90 degree corners)."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        ua = (a[0] - b[0], a[1] - b[1])
        la = math.hypot(*ua)
        uc = (c[0] - b[0], c[1] - b[1])
        lc = math.hypot(*uc)
        p0 = (b[0] + ua[0] / la * r, b[1] + ua[1] / la * r)
        p1 = (b[0] + uc[0] / lc * r, b[1] + uc[1] / lc * r)
        # points along the straight before the bend keep the spline straight
        out.append((p0[0] + (a[0] - b[0]) / la * r, p0[1] + (a[1] - b[1]) / la * r))
        for k in range(n):
            t = k / (n - 1)
            out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * b[0] + t * t * p1[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * b[1] + t * t * p1[1]))
        out.append((p1[0] + (c[0] - b[0]) / lc * r, p1[1] + (c[1] - b[1]) / lc * r))
    out.append(pts[-1])
    # even spacing along the straights: Catmull-Rom overshoots (and loops) where a
    # long segment follows the short ones of a bend
    even = [out[0]]
    for a, b in zip(out, out[1:]):
        k = max(1, int(math.dist(a, b) // 15))
        for j in range(1, k + 1):
            even.append((a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k))
    return even


# the round in plan metres with the road height (units), from the start line on
OPEN = [  # start straight, forest, canyon, tunnel, dam, descent
    (620, 120, 330), (720, 120, 330), (820, 120, 332), (920, 120, 340), (1020, 126, 352),
    (1110, 160, 380), (1160, 260, 430), (1250, 330, 500), (1235, 450, 560), (1300, 540, 620),
    (1360, 620, 680), (1330, 720, 740),
    (1270, 815, 800), (1150, 840, 880), (1080, 950, 960), (960, 1000, 1040), (880, 935, 1090),
    (780, 965, 1130), (700, 1025, 1165),
    (610, 1010, 1180), (500, 965, 1180),
    (420, 945, 1172), (290, 940, 1160), (165, 942, 1150),
    (70, 905, 1080), (5, 815, 930), (-20, 700, 700), (-15, 600, 480), (10, 540, 400)]
CITY = [(40, 520), (220, 520), (220, 390), (80, 390), (80, 260), (440, 260), (440, 390), (300, 390), (300, 520),
        (440, 520)]
EXIT = [(500, 520, CITY_Z), (545, 518, CITY_Z), (585, 480, 375), (600, 400, 365), (592, 300, 350),
        (595, 210, 340), (605, 150, 332)]
CITY_CORNER_R = 18

CTRL = [(*P(x, y), z) for x, y, z in OPEN]
CTRL += [(*P(x, y), CITY_Z) for x, y in rounded(CITY, CITY_CORNER_R)]
CTRL += [(*P(x, y), z) for x, y, z in EXIT]

HALF_WIDTH_M = 11.0     # metres: 22 m of asphalt, a wide racing road
CITY_HW = 9.5
CITY_RECT_M = (-60, 205, 470, 590)      # the built city (plan metres): the house grid
# side streets (plan metres, on the 10 m house grid): closed for the race at the
# junctions, parked cars, chargers; they give the city its junctions
SIDE_STREETS_M = (((220, 455), (300, 455)), ((260, 260), (260, 455)), ((80, 325), (-35, 325)),
                  ((130, 520), (130, 568)), ((370, 520), (370, 566)))
SIDE_STREETS = tuple(tuple(P(*p) for p in st) for st in SIDE_STREETS_M)
SIDE_HW = 5.0 * U       # half the asphalt of a side street
SIDE_FRONT = 13.5 * U   # house cells closer to a side street stay open (road and sidewalks)

LAYERS = ("grass", "gravel", "asphalt", "rock", "sandstone", "sand", "forest")
L_GRASS, L_GRAVEL, L_ASPHALT, L_ROCK, L_SANDSTONE, L_SAND, L_FOREST = range(7)
FRICTION = {L_GRASS: "grass", L_GRAVEL: "gravel", L_ASPHALT: "asphalt", L_ROCK: "rock", L_SANDSTONE: "rock",
            L_SAND: "sand", L_FOREST: "grass"}


class LoopCourse(Course):
    """A Course whose centre line closes on itself: the spline runs through the
    control points and back to the first, the samples wrap round, the heights
    are joined round the loop, and nothing has an end."""

    def build_path(self):
        CTRL, SAMPLE = self.ctrl, self.sample
        pts2 = [(p[0], p[1]) for p in CTRL]
        m = len(pts2)
        dense, marks = [], []
        for i in range(m):
            p0, p1, p2, p3 = pts2[(i - 1) % m], pts2[i], pts2[(i + 1) % m], pts2[(i + 2) % m]
            marks.append(len(dense))
            n = max(4, int(math.dist(p1, p2) / 8))
            for k in range(n):
                t = k / n
                dense.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t
                                          + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                          + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3)
                                   for j in range(2)))
        dense.append(pts2[0])
        acc_d = [0.0]
        for a, b in zip(dense, dense[1:]):
            acc_d.append(acc_d[-1] + math.dist(a, b))
        total = acc_d[-1]
        n = int(total // SAMPLE)
        self.sample = SAMPLE = total / n            # whole samples round the loop
        self.ctrl_s.extend(acc_d[mk] for mk in marks)
        PATH = self.path
        k = 0
        for i in range(n):
            s = i * SAMPLE
            while acc_d[k + 1] < s:
                k += 1
            t = (s - acc_d[k]) / max(1e-9, acc_d[k + 1] - acc_d[k])
            a, b = dense[k], dense[k + 1]
            PATH.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        for i in range(n):
            self.s.append(i * SAMPLE)
            q0, q1 = PATH[(i - 1) % n], PATH[(i + 1) % n]
            d = math.dist(q0, q1)
            t = ((q1[0] - q0[0]) / d, (q1[1] - q0[1]) / d)
            self.tan.append(t)
            self.nor.append((-t[1], t[0]))
        heading = [math.atan2(t[1], t[0]) for t in self.tan]
        raw = []
        for i in range(n):
            a, b = heading[(i - 1) % n], heading[(i + 1) % n]
            db = (b - a + math.pi) % (2 * math.pi) - math.pi
            raw.append(db / (2 * SAMPLE))
        w = 8
        for i in range(n):
            part = [raw[(i + d) % n] for d in range(-w, w + 1)]
            self.kappa.append(sum(part) / len(part))

    def length(self):
        return len(self.path) * self.sample

    def wrap_s(self, s):
        return s % self.length()

    def road_z(self, s):
        n = len(self.path)
        u = (s / self.sample) % n
        i = int(u)
        t = u - i
        return self.ztab[i] * (1 - t) + self.ztab[(i + 1) % n] * t

    def idx(self, i):
        return i % len(self.path)

    def at(self, s):
        return self.idx(int(round(s / self.sample)))

    def local(self, i, x, y):
        PATH, TAN, NOR, S, SAMPLE = self.path, self.tan, self.nor, self.s, self.sample
        px, py = PATH[i]
        dx, dy = x - px, y - py
        along = dx * TAN[i][0] + dy * TAN[i][1]
        lat = dx * NOR[i][0] + dy * NOR[i][1]
        return S[i] + max(-SAMPLE / 2, min(SAMPLE / 2, along)), lat

    def leg_nearest(self, x, y, radius):
        PATH, n = self.path, len(self.path)
        cand = sorted(i for i in self.nearby(x, y, radius)
                      if abs(x - PATH[i][0]) <= radius and abs(y - PATH[i][1]) <= radius)
        groups, prev = [], -10
        for i in cand:
            if i - prev > 2:
                groups.append([])
            groups[-1].append(i)
            prev = i
        if len(groups) > 1 and groups[0][0] <= 2 and groups[-1][-1] >= n - 3:
            groups[0] = groups.pop() + groups[0]              # the seam: one leg
        return [min(g, key=lambda i: (x - PATH[i][0]) ** 2 + (y - PATH[i][1]) ** 2) for g in groups]

    def speed_profile(self):
        PATH, KAPPA, ZTAB, SAMPLE = self.path, self.kappa, self.ztab, self.sample
        vmax, alat, acc, brake = 640.0, 900.0, 160.0, 450.0
        n = len(PATH)
        lim = [min(vmax, math.sqrt(alat / max(1e-6, abs(KAPPA[i])))) for i in range(n)]
        v = lim[:]
        for _ in range(2):                               # twice round: the loop has no standing start
            for i in range(n):
                g = (ZTAB[i] - ZTAB[i - 1]) / SAMPLE
                v[i] = min(lim[i], math.sqrt(max(0.0, v[i - 1] ** 2 + 2 * (acc - 800 * g) * SAMPLE)))
            for i in range(n - 1, -1, -1):
                v[i] = min(v[i], math.sqrt(v[(i + 1) % n] ** 2 + 2 * brake * SAMPLE))
        return v


def cdist(i, j):
    """Samples between i and j the short way round the loop."""
    n = len(PATH)
    d = abs(i - j) % n
    return min(d, n - d)


BOUNDS = {}
COURSE = LoopCourse(CTRL, SAMPLE)
MAP = MapBuilder(floor=FLOOR, detail=DETAIL)
TERRAIN = HeightField(STEP, BOUNDS)
PATH, S, TAN, NOR, KAPPA, ZTAB = COURSE.path, COURSE.s, COURSE.tan, COURSE.nor, COURSE.kappa, COURSE.ztab
CTRL_S = COURSE.ctrl_s
GRID, MAT, LEAVES, LEAFOF, TRIS = TERRAIN.grid, TERRAIN.mat, TERRAIN.leaves, TERRAIN.leafof, TERRAIN.tris
BRUSHES, GROUPS, ENTITIES, SOLIDS, TRIGGERS = MAP.brushes, MAP.groups, MAP.entities, MAP.solids, MAP.triggers
(build_path, length, road_z, idx, at, sample_at, heading_deg, road_point, local, speed_profile,
 hash_path, nearby, leg_nearest, nearest) = (
    COURSE.build_path, COURSE.length, COURSE.road_z, COURSE.idx, COURSE.at, COURSE.sample_at, COURSE.heading_deg,
    COURSE.road_point, COURSE.local, COURSE.speed_profile, COURSE.hash_path, COURSE.nearby, COURSE.leg_nearest,
    COURSE.nearest)
face, brush, prism, convex, obox, hexa, box, entity = (MAP.face, MAP.brush, MAP.prism, MAP.convex, MAP.obox,
                                                      MAP.hexa, MAP.box, MAP.entity)
cell_height, ground = TERRAIN.cell_height, TERRAIN.ground
SECTIONS = {}
TUNNEL, DAM, BRIDGE, CITY_S = set(), set(), set(), set()
DROPSIDE = {}
COVERED = {-1: set(), 1: set()}
PLACED = {}


def strip(i0, i1, *a, **k):
    """course_strip for runs that do not cross the seam."""
    assert 0 <= i0 <= i1 < len(PATH), (i0, i1)
    return course_strip(COURSE, MAP, i0, i1, *a, **k)


# ---------------------------------------------------------------- course

def half_width(s):
    i = COURSE.at(s)
    if i in CITY_S:
        return CITY_HW * U
    # blend into the city width over 20 samples either side
    d = min((cdist(i, j) for j in (SECTIONS["city"][0], SECTIONS["city"][1])), default=99)
    f = smooth(0, 20, d)
    return (CITY_HW + (HALF_WIDTH_M - CITY_HW) * f) * U


COURSE.half_width = half_width


def build_profile():
    """Road height per sample: the control point heights joined linearly over
    the arc length round the loop, then smoothed over +-640 units."""
    n = len(PATH)
    zs = [p[2] for p in CTRL]
    m = len(CTRL)
    L = length()
    marks = CTRL_S + [L]
    lin = []
    for i in range(n):
        s = S[i]
        k = 0
        while k < m - 1 and marks[k + 1] < s:
            k += 1
        s0, s1 = marks[k], marks[k + 1]
        t = min(1.0, max(0.0, (s - s0) / max(1.0, s1 - s0)))
        lin.append(zs[k] + (zs[(k + 1) % m] - zs[k]) * t)
    w = 20
    for i in range(n):
        part = [lin[(i + d) % n] for d in range(-w, w + 1)]
        ZTAB.append(sum(part) / len(part))
    # the city is flat (its own height everywhere, the smoothing must not lift it)
    for i in CITY_S:
        ZTAB[i] = CITY_Z


def bank(i):
    if i in CITY_S or i in DAM or i in TUNNEL:
        return 0.0
    return max(-0.06, min(0.06, -110 * KAPPA[i]))


COURSE.bank = bank


def sections():
    def near(xm, ym):
        return sample_at(*P(xm, ym))
    n = len(PATH)
    SECTIONS.update(start=(0, near(1020, 126)), forest=(near(1020, 126), near(1330, 720)),
                    canyon=(near(1330, 720), near(700, 1025)), tunnel=(near(640, 1018), near(520, 972)),
                    dam=(near(415, 945), near(170, 942)), descent=(near(165, 942), near(40, 520)),
                    city=(near(40, 520), near(440, 520)), bridge=(near(497, 520), near(560, 512)),
                    avenue=(near(560, 512), n - 1))
    t0, t1 = SECTIONS["tunnel"]
    TUNNEL.update(range(t0 - 6, t1 + 7))
    d0, d1 = SECTIONS["dam"]
    DAM.update(range(d0 - 2, d1 + 3))
    b0, b1 = SECTIONS["bridge"]
    BRIDGE.update(range(b0 - 2, b1 + 3))
    c0, c1 = SECTIONS["city"]
    CITY_S.update(range(c0, c1 + 1))


# ---------------------------------------------------------------- landscape

def seg_dist(x, y, poly):
    """Distance to a polyline and the fraction along it there."""
    best, at_ = 1e18, 0.0
    acc, total = 0.0, sum(math.dist(a, b) for a, b in zip(poly, poly[1:]))
    for (ax, ay), (bx, by) in zip(poly, poly[1:]):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
        d = math.hypot(x - ax - dx * t, y - ay - dy * t)
        if d < best:
            best, at_ = d, (acc + math.sqrt(L2) * t) / total
        acc += math.sqrt(L2)
    return best, at_


def in_city(x, y, margin=0.0):
    xm, ym = x / U + ORIGIN[0], y / U + ORIGIN[1]
    m = margin / U
    return CITY_RECT_M[0] - m < xm < CITY_RECT_M[2] + m and CITY_RECT_M[1] - m < ym < CITY_RECT_M[3] + m


def side_dist(x, y):
    """Distance to the nearest side street centre line and its index."""
    best, k_ = 1e18, -1
    for k, st in enumerate(SIDE_STREETS):
        d = seg_dist(x, y, list(st))[0]
        if d < best:
            best, k_ = d, k
    return best, k_


# the river: from the foot of the dam down to the lake, under the city exit
RIVER_M = [(300, 905), (330, 830), (420, 740), (500, 640), (515, 560), (520, 470), (530, 330), (540, 200),
           (545, 90), (550, -40)]
RIVER = [P(x, y) for x, y in RIVER_M]
RIVER_Z = (500, 175)                 # water level at the dam and at the lake
RESERVOIR = [P(x, y) for x, y in ((120, 952), (470, 952), (560, 1060), (520, 1180), (300, 1230), (60, 1150),
                                  (40, 1040))]


def inside(x, y, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            c = not c
    return c


def poly_dist(x, y, poly):
    d = seg_dist(x, y, poly + poly[:1])[0]
    return -d if inside(x, y, poly) else d


def river_level(f):
    return RIVER_Z[0] + (RIVER_Z[1] - RIVER_Z[0]) * f ** 0.8


def land_height(x, y):
    """The land without the road, in map units."""
    xm, ym = x / U + ORIGIN[0], y / U + ORIGIN[1]
    h = 520 + 380 * smooth(250, 950, ym)                           # rising to the north
    h += 160 * math.sin(xm / 95 + 0.7) * math.cos(ym / 120) + 60 * math.cos(xm / 37) * math.sin(ym / 41)
    # the ridge with the tunnel and the hills round the reservoir and the dam
    h += 900 * math.exp(-((xm - 570) / 90) ** 2 - ((ym - 1010) / 110) ** 2)
    h += 500 * math.exp(-((ym - 960) / 120) ** 2) * (1 - smooth(1100, 1300, xm))
    # the canyon country: a high mesa
    h += 650 * smooth(700, 820, xm) * smooth(760, 880, ym)
    # the forest hills
    h += 200 * smooth(1000, 1150, xm) * (1 - smooth(700, 850, ym))
    # mountains round the edge of the map
    edge = min(xm + 120, 1520 - xm, ym + 160, 1300 - ym)
    h += 1400 * (1 - smooth(0, 260, edge))
    # the lake shore and the city plain
    h = h + (LAKE_Z - 120 - h) * (1 - smooth(-20, 110, ym))
    cd = max(-60 - xm, xm - 470, 220 - ym, ym - 580)
    h = h + (CITY_Z - 40 - h) * (1 - smooth(0, 160, cd))
    return h


def macro(x, y):
    h = land_height(x, y)
    # the reservoir basin
    pd = poly_dist(x, y, RESERVOIR)
    if pd < 900:
        bed = RES_Z - 260
        h = min(h, bed + (max(h, RES_Z + 140) - bed) * smooth(-600, 700, pd))
        if pd < 0:
            h = min(h, bed + (RES_Z - 60 - bed) * smooth(-600, 0, pd))
    # the river valley: from the dam down to the lake
    d, f = seg_dist(x, y, RIVER)
    if d < 3000:
        lvl = river_level(f)
        bedz = lvl - 70
        width = 380 + 900 * (1 - smooth(0.0, 0.3, f))      # a wide valley below the dam
        h = min(h, bedz + (h - bedz) * smooth(width * 0.2, width + 1600, d) ** 0.8)
    return h


def road_bounds(i, x, y):
    s, dsig = local(i, x, y)
    d = abs(dsig)
    hw = half_width(s)
    h = road_z(s)
    if i in BRIDGE or i in DAM:
        e = max(0.0, d - hw - SHOULDER - 34)
        ends = BRIDGE if i in BRIDGE else DAM
        r = min(cdist(i, min(ends)), cdist(i, max(ends)))
        if r <= 1:
            ze = h + bank(i) * max(-hw - SHOULDER, min(hw + SHOULDER, dsig))
            return ze - e * FILL, ze + e * 2.6, d - hw
        if r < 5:
            zd = h - 10
            return zd - e * FILL, zd + e * 2.6, d - hw
        return -1e9, h - 140 + e * 2.6, d - hw
    ze = h + bank(i) * max(-hw - SHOULDER, min(hw + SHOULDER, dsig))
    if d <= hw + SHOULDER:
        return ze, ze, d - hw
    e = d - hw - SHOULDER
    cut = 2.6 if i in TUNNEL else (2.0 if canyon(i) else CUT)
    t0, t1 = SECTIONS["tunnel"]
    fill = 0.5 if i in CITY_S else FILL
    if t0 - PORTAL_RUN <= i < t0 or t1 < i <= t1 + PORTAL_RUN:
        # the approach runs between retaining walls (tunnel()): behind them the
        # ground stands up to the hill, no steep rock wedges
        return ze - e * fill, ze + min(e, 8) * CUT + max(0.0, e - 8) * 40, d - hw
    if i in RAMP and e > 40:
        return -1e9, ze + e * cut, d - hw         # the ramp into the city has walls
    return ze - e * fill, ze + e * cut, d - hw


def canyon(i):
    c0, c1 = SECTIONS["canyon"]
    return c0 <= i <= c1


def base(x, y, legs):
    m = macro(x, y)
    legs = [i for i in legs if i not in BRIDGE and i not in DAM]
    if not legs:
        return m
    acc = wsum = 0.0
    pull = 0.0
    for i in legs:
        s, dsig = local(i, x, y)
        e = max(0.0, abs(dsig) - half_width(s))
        w = math.exp(-(e / 380) ** 2) + 1e-9
        acc += w * road_z(s)
        wsum += w
        reach = 1200 if i in CITY_S else (260 if canyon(i) else 520)
        pull = max(pull, math.exp(-(e / reach) ** 2))
    return m + (acc / wsum - m) * pull


def height(x, y):
    legs = leg_nearest(x, y, 1500)
    z = base(x, y, legs)
    if in_city(x, y):
        z = min(z, CITY_Z - 4)          # the city stands on flat ground (the ramp in has walls)
    lo, hi = -1e9, 1e9
    for lo_i, hi_i, _ in sorted((road_bounds(i, x, y) for i in legs), key=lambda c: c[2]):
        nl, nh = max(lo, lo_i), min(hi, hi_i)
        if nl <= nh:
            lo, hi = nl, nh
    return tunnel_hill(x, y, min(max(z, lo), hi))


CAP_IN, CAP_OUT = 120, 330      # beyond the shoulder: the ground rises from here; the cap ends here
PORTAL_RUN = 14                 # samples of walled approach outside each portal
RAMP = set()                    # samples of the road down into the city that stand above it (walls)


def find_ramp():
    """The road into the city comes down from the hills: where it is inside the
    city (or close) and still above the streets, it runs between walls."""
    for i in range(len(PATH)):
        if i in CITY_S:
            continue
        x, y = PATH[i]
        if in_city(x, y, 400) and road_z(S[i]) > CITY_Z + 6:
            RAMP.add(i)
    BOUNDS["ramp_samples"] = len(RAMP)


def cap_target(x, y, i):
    """The hill over the tunnel: the natural ridge, but at least 620 units over
    the road at the portals and 820 inside, so the vault is always covered."""
    t0, t1 = SECTIONS["tunnel"]
    r = min(i - t0, t1 - i)
    return max(macro(x, y), road_z(S[i]) + 620 + 200 * smooth(0, 10, r))


def tunnel_hill(x, y, z):
    """Beside the tunnel (and round its portals) the ground is raised to the hill;
    over the tunnel itself the ground stays the floor and the cap (tunnel())
    closes the hill."""
    t0, t1 = SECTIONS["tunnel"]
    bb = BOUNDS.get("tunnel_bb")
    if bb is None:
        pts = [PATH[k] for k in range(t0 - PORTAL_RUN, t1 + PORTAL_RUN + 1)]
        bb = BOUNDS["tunnel_bb"] = (min(p[0] for p in pts) - 2700, max(p[0] for p in pts) + 2700,
                                    min(p[1] for p in pts) - 2700, max(p[1] for p in pts) + 2700)
    if not (bb[0] < x < bb[1] and bb[2] < y < bb[3]):
        return z
    d, i = nearest(x, y, 2600)
    if d > 1e8 or not (t0 - PORTAL_RUN <= i <= t1 + PORTAL_RUN):
        return z
    e = d - half_width(S[i]) - SHOULDER
    r_out = max(t0 - i, i - t1, 0)
    # over the tunnel the vault needs room; along the walled approach the hill
    # stands right behind the walls and falls away with the distance from the portal
    if e < (CAP_IN if r_out == 0 else 46):
        return z
    target = cap_target(x, y, min(max(i, t0), t1))
    w = (1 - smooth(500, 1400, e)) * (1 - smooth(0, PORTAL_RUN, r_out))
    return max(z, z + (target - z) * w)


def region(x, y):
    xm, ym = x / U + ORIGIN[0], y / U + ORIGIN[1]
    if xm > 690 and ym > 760:
        return "canyon"
    if xm > 980 and ym < 780:
        return "forest"
    if -70 < xm < 480 and 200 < ym < 600:
        return "city"
    return "land"


# ---------------------------------------------------------------- terrain mesh

def build_terrain():
    xs = [p[0] for p in PATH]
    ys = [p[1] for p in PATH]
    x0 = math.floor((min(xs) - 3000) / 512) * 512
    x1 = math.ceil((max(xs) + 3000) / 512) * 512
    y0 = math.floor((min(ys) - 3600) / 512) * 512
    y1 = math.ceil((max(ys) + 3600) / 512) * 512
    BOUNDS.update(x0=x0, x1=x1, y0=y0, y1=y1)
    edge = {}
    for y in range(y0, y1 + 1, STEP):
        for x in range(x0, x1 + 1, STEP):
            GRID[x, y] = height(x, y)
            d, i = nearest(x, y, 2400)
            edge[x, y] = d - half_width(S[i]) if d < 1e8 else 1e9
    raw = dict(GRID)

    def split(cx, cy, size):
        pts = [(cx + a * STEP, cy + b * STEP) for a in range(size // STEP + 1) for b in range(size // STEP + 1)]
        near = min(edge[p] for p in pts)
        limit = {512: 2000, 256: 650, 128: 160}.get(size)
        if size == STEP or near > limit:
            LEAVES.append((cx, cy, size))
            return
        h = size // 2
        for qy in (cy, cy + h):
            for qx in (cx, cx + h):
                split(qx, qy, h)
    for cy in range(y0, y1, 512):
        for cx in range(x0, x1, 512):
            split(cx, cy, 512)
    for (lx, ly, size) in sorted(LEAVES, key=lambda c: -c[2]):
        for (ax, ay), (bx, by) in (((lx, ly), (lx + size, ly)), ((lx + size, ly), (lx + size, ly + size)),
                                   ((lx, ly + size), (lx + size, ly + size)), ((lx, ly), (lx, ly + size))):
            n = size // STEP
            for k in range(1, n):
                GRID[ax + (bx - ax) * k // n, ay + (by - ay) * k // n] = \
                    GRID[ax, ay] + (GRID[bx, by] - GRID[ax, ay]) * k / n
    for k in GRID:
        GRID[k] = round(GRID[k] * 8) / 8
    for (x, y), z in raw.items():
        gx = (raw.get((x + STEP, y), z) - raw.get((x - STEP, y), z)) / (2 * STEP)
        gy = (raw.get((x, y + STEP), z) - raw.get((x, y - STEP), z)) / (2 * STEP)
        slope = math.hypot(gx, gy)
        e = edge[x, y]
        reg = region(x, y)
        if e < -8:
            m = L_ASPHALT
        elif reg == "city" and side_dist(x, y)[0] < SIDE_HW + 48:
            m = L_ASPHALT                    # a side street
        elif e < SHOULDER + 8:
            m = L_GRAVEL
        elif reg == "canyon":
            m = L_SANDSTONE if slope > 0.55 else L_SAND
        elif slope > 1.0:
            m = L_ROCK
        elif reg == "city":
            m = L_GRAVEL
        elif z < LAKE_Z + 40:
            m = L_SAND
        elif reg == "forest" or (reg == "land" and z > 750):
            m = L_FOREST
        else:
            m = L_GRASS
        MAT[x, y] = m
    order = ("rock", "grass", "sand", "gravel", "asphalt")
    for (lx, ly, size) in LEAVES:
        a, b = (lx, ly, GRID[lx, ly]), (lx + size, ly, GRID[lx + size, ly])
        c, d = (lx + size, ly + size, GRID[lx + size, ly + size]), (lx, ly + size, GRID[lx, ly + size])
        hc = height(lx + size / 2, ly + size / 2) if size == STEP else raw[lx + size // 2, ly + size // 2]
        ac, bd = abs((a[2] + c[2]) / 2 - hc), abs((b[2] + d[2]) / 2 - hc)
        diag = "ac" if ac <= bd else "bd"
        for fx in range(lx, lx + size, STEP):
            for fy in range(ly, ly + size, STEP):
                LEAFOF[fx, fy] = (lx, ly, size, diag)
        tris = ((a, b, c), (a, c, d)) if diag == "ac" else ((a, b, d), (b, c, d))
        for tri in tris:
            TRIS.append(tri)
            classes = [FRICTION[MAT[p[0], p[1]]] for p in tri]
            major = max(set(classes), key=lambda k: (classes.count(k), -order.index(k)))
            if classes.count("asphalt") >= 2:
                major = "asphalt"
            prism(tri, TEX + "t_" + major, group=major)


# ---------------------------------------------------------------- walls

def find_dropside():
    """Per sample: the side where the ground falls away. Guard rails go there."""
    for i in range(len(PATH)):
        if i in CITY_S or i in TUNNEL or i in DAM or i in BRIDGE:
            continue
        hw = half_width(S[i])
        drops = {}
        for side in (-1, 1):
            x, y, z = road_point(i, side * (hw + SHOULDER + 260))
            drops[side] = z - ground(x, y)
        side = max(drops, key=drops.get)
        if drops[side] > 110:
            DROPSIDE[i] = side


def ramp_walls():
    """The road down into the city between concrete walls (the ground beside it
    is the flat city, not an embankment over the houses); a parapet on top."""
    pieces = 0
    for a, b in runs(sorted(RAMP)):
        for k in range(a, b + 1):
            e = idx(k + 1)
            for side in (-1, 1):
                def edge(off, side=side):
                    return lambda j: side * (half_width(S[j]) + SHOULDER + off)
                lo = CITY_Z - 40 - max(road_z(S[k]), road_z(S[e]))
                strip(k, e, *sorted((edge(4)(k), edge(44)(k))), lo, 34, TEX + "concrete", step=1)
                pieces += 1
    BOUNDS["ramp_walls"] = pieces


def guard_rails():
    for side in (-1, 1):
        for a, b in runs(i for i in sorted(DROPSIDE) if DROPSIDE[i] == side):
            if b - a < 4:
                continue

            def edge(off, side=side):
                return lambda j: side * (half_width(S[j]) + SHOULDER + off)
            strip(a, b, edge(-6), edge(0), 26, 44, TEX + "rail", step=4)
            for k in range(a, b, 4):
                x, y, z = road_point(k, side * (half_width(S[k]) + SHOULDER - 2))
                obox(x, y, TAN[k], 4, 4, ground(x, y) - 30, z + 40, TEX + "railpost")
            strip(a, b, edge(0), edge(24), -20, 420, TEX + "boundary", step=4, solid=False)
            COVERED[side].update(range(a, b + 1))


GAP = 120       # verge between the shoulder and the invisible wall


def corridor():
    """Invisible walls on every side of the road that has none yet; where
    another part of the course is close the wall moves in between the two.
    In the city the wall stands at the house fronts."""
    n = len(PATH)
    done = 0
    for side in (-1, 1):
        placed = {}
        for i in range(n):
            if i in COVERED[side]:
                continue
            hw = half_width(S[i])
            gap = 60 if i in CITY_S else GAP
            while gap >= 10:
                lat = side * (hw + SHOULDER + gap)
                x, y, _ = road_point(i, lat)
                d, j = nearest(x, y, abs(lat) + 600)
                ok = cdist(j, i) <= 10 and d >= abs(lat) - 30
                if ok:
                    for k in leg_nearest(x, y, 900):
                        if cdist(k, i) > 10:
                            s, dsig = local(k, x, y)
                            if abs(dsig) - half_width(s) - SHOULDER < 30:
                                ok = False
                                break
                if ok:
                    placed[i] = hw + SHOULDER + gap
                    break
                gap -= 10
        PLACED[side] = placed
        for a, b in runs(placed):
            a0, b0 = max(0, a - 1), min(n - 1, b + 1)
            for k in range(a0, b0, 2):
                e = min(k + 2, b0)
                lat = side * min(placed.get(k, placed.get(k + 1, 0)), placed.get(e, placed.get(e - 1, 1e9)))
                strip(k, e, *sorted((lat, lat + side * 24)), -420, 520, TEX + "boundary", step=2, solid=False)
                done += 1
            for k, e in ((a0, a0 + 1), (b0 - 1, b0)):
                j = a if k == a0 else b
                hw = half_width(S[j])
                strip(k, e, *sorted((side * (hw + SHOULDER - 4), side * (placed[j] + 24))), -420, 520,
                      TEX + "boundary", step=1, solid=False)
        # across the seam (the start/finish line): join the last and the first piece
        if (n - 1) in placed and 0 in placed:
            x0_, y0_, z0_ = road_point(n - 1, side * placed[n - 1])
            x1_, y1_, z1_ = road_point(0, side * placed[0])
            t = TAN[0]
            obox((x0_ + x1_) / 2, (y0_ + y1_) / 2, t, SAMPLE + 40, 24, min(z0_, z1_) - 420,
                 max(z0_, z1_) + 520, TEX + "boundary", solid=False)
    BOUNDS["corridor_blocks"] = done



# ---------------------------------------------------------------- stage 2: trees and rocks

OWN_MODELS = f"models/mapobjects/{NAME}/"      # written by make_25years_models.py
# tree kinds: model, sprite, scale range
TREE_KINDS = {"beech": ("tree_beech", "cross_beech", (2.0, 2.7)), "oak": ("tree_oak", "cross_oak", (1.9, 2.5)),
              "spruce": ("tree_spruce", "cross_spruce", (3.0, 4.4))}
TREE_MIX = {"forest": (("spruce", 5), ("beech", 3), ("oak", 1)),
            "land": (("oak", 4), ("beech", 4), ("spruce", 1)),
            "high": (("spruce", 7), ("beech", 2))}
NEAR_TREES = 520        # real models up to this far beyond the shoulder, flat crosses beyond
FAR_TREES = 3200
FESTIVAL = 1700         # keep the land beside the start straight free for the festival ground


def clump(x, y):
    """0..1 noise for groups of trees on open land."""
    v = (math.sin(x * 0.00061 + 1.3) * math.cos(y * 0.00053 - 0.7) + math.sin((x + y) * 0.00037 + 2.1)
         + 0.6 * math.sin(x * 0.0013 - y * 0.0011))
    return smooth(0.35, 1.25, v)


def dressing_spot(x, y, need):
    """Distance beyond the shoulder of the nearest road, the sample, the lateral offset
    and the slope; None where nothing may stand."""
    if not (BOUNDS["x0"] + 200 < x < BOUNDS["x1"] - 200 and BOUNDS["y0"] + 200 < y < BOUNDS["y1"] - 200):
        return None
    d, i = nearest(x, y, FAR_TREES + 600)
    if d > 1e8:
        return None
    e = d - half_width(S[i]) - SHOULDER
    if e < need or e > FAR_TREES:
        return None
    s, dsig = local(i, x, y)
    wall = PLACED.get(1 if dsig > 0 else -1, {}).get(i)
    if wall is not None and abs(dsig) < wall + 60:
        return None
    if i in TUNNEL and e < 900 or (i in DAM or i in BRIDGE) and e < 700:
        return None
    t0, t1 = SECTIONS["tunnel"]
    if t0 - PORTAL_RUN - 2 <= i <= t1 + PORTAL_RUN + 2 and e < 320:
        return None                      # the walled approaches
    if min(cdist(i, 0), cdist(i, len(PATH) - 1)) < 160 and e < FESTIVAL:
        return None
    z = ground(x, y)
    if z < LAKE_Z + 30 or inside(x, y, RESERVOIR) or poly_dist(x, y, RESERVOIR) < 250:
        return None
    if seg_dist(x, y, RIVER)[0] < 420:
        return None
    sl = max(abs(ground(x + 48, y) - ground(x - 48, y)), abs(ground(x, y + 48) - ground(x, y - 48))) / 96
    return e, i, z, sl


def pick_kind(rng, mix):
    r = rng.uniform(0, sum(w for _, w in mix))
    for kind, w in mix:
        r -= w
        if r <= 0:
            return kind
    return mix[-1][0]


def forest():
    """Trees: the forest section dense, the meadows in groups, the high land (above the
    dam) with spruce. Real models near the road, crossed sprites further out. All of
    them stand outside the invisible walls: no car gets to a trunk."""
    rng = random.Random(25)
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    counts = {"models": 0, "sprites": 0}
    kinds = {}
    for cell, zone in ((150, "near"), (230, "far")):
        for gy in range(y0, y1, cell):
            for gx in range(x0, x1, cell):
                x, y = gx + rng.uniform(0, cell), gy + rng.uniform(0, cell)
                roll, kroll, srand, ang = rng.random(), rng.random(), rng.random(), rng.randrange(360)
                reg = region(x, y)
                if reg in ("city", "canyon"):
                    continue
                spot = dressing_spot(x, y, 70)
                if spot is None:
                    continue
                e, i, z, sl = spot
                if (zone == "near") != (e < NEAR_TREES) or sl > 0.85:
                    continue
                if reg == "forest":
                    area, dens = "forest", 0.8 if zone == "far" else 0.62
                elif z > 750:
                    area, dens = "high", 0.55 * clump(x, y) + 0.15
                else:
                    area, dens = "land", 0.85 * clump(x, y) ** 1.2
                    if zone == "near":
                        dens *= 0.6
                if roll > dens:
                    continue
                kind = pick_kind(random.Random(kroll), TREE_MIX[area])
                model, sprite, (a, b) = TREE_KINDS[kind]
                scale = a + (b - a) * srand
                if zone == "near":
                    entity("misc_model", x, y, z - 6 - sl * 30, model=OWN_MODELS + model + ".md3",
                           modelscale=f"{scale:.2f}", angle=str(ang), _cs="1", _rs="1")
                    counts["models"] += 1
                else:
                    entity("misc_model", x, y, z - 8 - sl * 30, model=OWN_MODELS + sprite + ".md3",
                           modelscale=f"{scale:.2f}", angle=str(ang % 90), _cs="0")
                    counts["sprites"] += 1
                kinds[kind] = kinds.get(kind, 0) + 1
    BOUNDS["forest"] = {**counts, "kinds": kinds}


def rocks():
    """Boulders: red sandstone in the canyon, a few grey ones in the forest and on the
    meadows, a few cacti on the canyon floor."""
    rng = random.Random(2027)
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    counts = {"red": 0, "grey": 0, "cactus": 0}
    for gy in range(y0, y1, 260):
        for gx in range(x0, x1, 260):
            x, y = gx + rng.uniform(0, 260), gy + rng.uniform(0, 260)
            roll, srand, ang, var, kind = rng.random(), rng.random(), rng.randrange(360), rng.randrange(5), rng.random()
            reg = region(x, y)
            if reg == "city":
                continue
            spot = dressing_spot(x, y, 60)
            if spot is None:
                continue
            e, i, z, sl = spot
            if reg == "canyon":
                # none on the steep walls (round lumps on the smooth wall looked like
                # pimples, flat ledges like fungi): the wall shows its rock layers;
                # fallen boulders lie at the foot of the walls and on the land above
                if sl > 0.5:
                    continue
                dens = 0.35 * (1 - smooth(150, 900, e)) + 0.16 * (1 - smooth(400, 2600, e))
                if roll > dens:
                    continue
                if kind < 0.35 and sl < 0.3:
                    entity("misc_model", x, y, z - 4, model="models/mapobjects/cactus/cactus.md3",
                           modelscale=f"{1.4 + srand:.2f}", angle=str(ang), _rs="1")
                    counts["cactus"] += 1
                    continue
                # on the floor and the land above: fallen boulders resting on the ground
                scale = 0.6 + 2.4 * srand ** 2.2
                entity("misc_model", x, y, z - 10 * scale - 12 * scale * sl, model=OWN_MODELS + f"boulder_red_{var}.md3",
                       modelscale=f"{scale:.2f}", angle=str(ang), _rs="1")
                counts["red"] += 1
            else:
                if roll > 0.015 + 0.03 * (reg == "forest") or sl > 1.0:
                    continue
                scale = 0.5 + 1.6 * srand ** 2
                entity("misc_model", x, y, z - 10 * scale - sl * 40,
                       model=OWN_MODELS + f"boulder_grey_{var % 4}.md3", modelscale=f"{scale:.2f}",
                       angle=str(ang), _rs="1")
                counts["grey"] += 1
    BOUNDS["rocks"] = counts


def model_shaders():
    M = OWN_MODELS
    out = ["// stage 2 models: leaves alpha tested and vertex lit, rocks vertex lit"]
    for own in ("leaf_beech", "leaf_oak", "leaf_spruce"):
        # no alphashadow: with the low sun and the skylight the leaf tests made the light
        # compile many times slower; trunks and rocks still cast shadows
        out += [f"{M}{own}", "{", f"\tqer_editorimage {M}{own}.tga", "\tsurfaceparm nonsolid",
                "\tsurfaceparm nomarks", "\tsurfaceparm nolightmap",
                "\tsurfaceparm trans", "\tcull disable", "\t{", f"\t\tmap {M}{own}.tga", "\t\talphaFunc GE128",
                "\t\tdepthWrite", "\t\trgbGen vertex", "\t}", "}", ""]
    for own in ("sprite_beech", "sprite_oak", "sprite_spruce"):
        out += [f"{M}{own}", "{", f"\tqer_editorimage {M}{own}.tga", "\tsurfaceparm nonsolid",
                "\tsurfaceparm nomarks", "\tsurfaceparm nolightmap", "\tsurfaceparm trans", "\tsurfaceparm noimpact",
                "\tcull disable", "\t{", f"\t\tmap {M}{own}.tga", "\t\talphaFunc GE128", "\t\tdepthWrite",
                "\t\trgbGen vertex", "\t}", "}", ""]
    for own, img in (("bark", "models/mapobjects/GR_trees/stamm.jpg"), ("oakbark", "models/mapobjects/oak/oakstamm.jpg"),
                     ("rock_red", f"textures/{TEX}rock_red.jpg"), ("rock_grey", f"textures/{TEX}rock_grey.jpg")):
        out += [f"{M}{own}", "{", f"\tqer_editorimage {img}", "\tsurfaceparm nonsolid", "\tsurfaceparm nolightmap",
                "\t{", f"\t\tmap {img}", "\t\trgbGen vertex", "\t}", "}", ""]
    return out

# ---------------------------------------------------------------- course objects

ROUTE_TOL = 64
ROUTE_SPAN = 110
HANDLE_MAX = 900

RACE = Race(COURSE, MAP, NAME, ROOT, 0, 0, route_tol=ROUTE_TOL, route_span=ROUTE_SPAN, handle_max=HANDLE_MAX,
            bounds=BOUNDS)
CHECKPOINTS, ROUTE = RACE.checkpoints, RACE.route


def trigger(classname, i, keys=None, target=None):
    """Thin trigger across the road (Race.trigger with the loop's distances and
    extra keys)."""
    C = COURSE
    (px, py), t, n = PATH[i], TAN[i], NOR[i]
    hw = half_width(S[i])
    z = road_z(S[i])
    reach = hw + 200
    for j in C.nearby(px, py, 1400):
        if cdist(j, i) * SAMPLE > 1500:
            dlat = (PATH[j][0] - px) * n[0] + (PATH[j][1] - py) * n[1]
            dalong = (PATH[j][0] - px) * t[0] + (PATH[j][1] - py) * t[1]
            if abs(dalong) < half_width(S[j]) + 80:
                reach = min(reach, abs(dlat) - half_width(S[j]) - 40)
    reach = max(reach, hw + 40)
    kv = {"classname": classname}
    kv.update(keys or {})
    if target:
        kv["target"] = target
    tex = "common/checkpoint" if classname == "rally_checkpoint" else "common/startfinish"
    planes = [((t[0], t[1], 0), (px + t[0] * 24, py + t[1] * 24, z), tex),
              ((-t[0], -t[1], 0), (px - t[0] * 24, py - t[1] * 24, z), tex),
              ((n[0], n[1], 0), (px + n[0] * reach, py + n[1] * reach, z), tex),
              ((-n[0], -n[1], 0), (px - n[0] * reach, py - n[1] * reach, z), tex),
              ((0, 0, 1), (px, py, z + 400), tex),
              ((0, 0, -1), (px, py, z - 100), tex)]
    body = "\n".join(face(plane(nn, p), m, detail=False) for nn, p, m in planes)
    TRIGGERS.append("{\n" + "\n".join(f'"{k}" "{v}"' for k, v in kv.items()) + "\n{\n" + body + "\n}\n}")
    if target:
        x, y, zz = road_point(i)
        entity("info_notnull", x, y, zz + 40, targetname=target, angle=f"{heading_deg(i):.0f}")
    return reach


def course():
    """Start/finish line at sample 0, the checkpoints round the loop (where the
    bot route needs them: before every bend), the start grid."""
    n = len(PATH)
    BOUNDS.update(i_start=0, i_finish=0)
    trigger("rally_startfinish", 0, {"laps": "3"}, target="sf")
    for k, (i, h) in enumerate(RACE.plan_checkpoints(0, n - 1), 1):
        reach = trigger("rally_checkpoint", i, {"number": str(k), "spawnflags": "4"}, target=f"cp{k}")
        CHECKPOINTS.append({"number": k, "sample": i, "fraction": round(i / n, 3), "half_reach": round(reach),
                            "handle": round(h)})
    for row in range(4):
        for col, lat in enumerate((130, -130)):
            num_ = row * 2 + col + 1
            j = idx(-int((200 + row * 220 + col * 110) / SAMPLE))
            x, y, z = road_point(j, lat)
            entity("info_player_start", x, y, z + 48, angle=f"{heading_deg(j):.0f}", number=num_)
    j = idx(-int(1300 / SAMPLE))
    x, y, z = road_point(j)
    entity("info_player_deathmatch", x, y, z + 48, angle=f"{heading_deg(j):.0f}")
    # chequered line on the asphalt
    hw = half_width(S[0])
    strip(0, 1, -hw, hw, 0.5, 1.5, {"default": "common/nodraw", 4: TEX + "checker"}, step=1, solid=False)


def gantry(i, banner):
    (px, py), t, n = PATH[i], TAN[i], NOR[i]
    hw = half_width(S[i])
    z = road_z(S[i])
    for side in (-1, 1):
        cx, cy = px + n[0] * side * (hw + SHOULDER + 60), py + n[1] * side * (hw + SHOULDER + 60)
        obox(cx, cy, t, 24, 24, ground(cx, cy) - 40, z + 520, TEX + "metal")
    half, z0, z1 = hw + SHOULDER + 84, z + 420, z + 520
    faces = []
    for f in (t, (-t[0], -t[1])):
        right = (-f[1], f[0])
        c = (px + f[0] * 14, py + f[1] * 14)
        left = (c[0] - right[0] * half, c[1] - right[1] * half, 0.0)
        xo, yo, ss, ts = fitted((f[0], f[1], 0.0), left, z1, 2 * half, z1 - z0, 1024, 128)
        pts = " ".join("( %s )" % " ".join(num(v) for v in q) for q in plane((f[0], f[1], 0), (c[0], c[1], z0)))
        faces.append(f"{pts} {TEX + banner} {num(xo)} {num(yo)} 0 {num(ss)} {num(ts)} {DETAIL} 0 0")
    for nn, p in (((n[0], n[1], 0), (px + n[0] * half, py + n[1] * half, z0)),
                  ((-n[0], -n[1], 0), (px - n[0] * half, py - n[1] * half, z0)),
                  ((0, 0, 1), (px, py, z1)), ((0, 0, -1), (px, py, z0))):
        faces.append(face(plane(nn, p), TEX + "metal"))
    brush(faces)
    # the start lights (as on Timber Run): one under the middle of the beam, one
    # on an arm from the left post at the drivers' eye height; they follow the
    # countdown (rally_startlight) and look back at the grid
    face_yaw = (math.degrees(math.atan2(t[1], t[0])) + 180) % 360
    post = hw + SHOULDER + 60
    for lx, lat, lz in ((-6.0, 0.0, 394), (-32.0, post - 62, 78)):
        x, y = px + t[0] * lx + n[0] * lat, py + t[1] * lx + n[1] * lat
        entity("misc_model", x, y, z + lz, model="models/mapobjects/startlight/startlight.md3",
               angle=f"{face_yaw:.1f}", _cs="1")
        entity("rally_startlight", x, y, z + lz, angle=f"{face_yaw:.1f}")
    ax_, ay_ = px + t[0] * -14 + n[0] * (post - 40), py + t[1] * -14 + n[1] * (post - 40)
    obox(ax_, ay_, t, 3, 18, z + 100, z + 105, TEX + "metal", solid=False)
    for lat in (-30, 30):                      # hangers of the middle light
        x, y = px + n[0] * lat, py + n[1] * lat
        obox(x, y, t, 1.5, 1.5, z + 410, z + 420, TEX + "metal", solid=False)
    BOUNDS["startlights"] = 2


def tunnel():
    """Tunnel through the ridge: walls, vault, the rock over it, portals, lights."""
    t0, t1 = SECTIONS["tunnel"]
    hw = max(half_width(S[k]) for k in range(t0, t1 + 1))
    w = hw + SHOULDER
    for side in (-1, 1):
        strip(t0, t1, *sorted((side * (w + 6), side * (w + 46))), -30, 300, TEX + "tunnelwall", step=4)
        strip(t0, t1, *sorted((side * (w - 70), side * (w + 46))), 300, 380, TEX + "tunnelwall", step=4)
    strip(t0, t1, -w - 46, w + 46, 380, 430, TEX + "tunnelwall", step=4)
    strip(t0, t1, -w - PORTAL_W + 20, w + PORTAL_W - 20, 430, 600, TEX + "caprock", step=4)
    strip(t0 + 8, t1 - 8, -w - 360, w + 360, 600, 760, TEX + "caprock", step=4)
    for i, d in ((t0, -1), (t1, 1)):
        portal(i, d, w)
    for side in (-1, 1):
        COVERED[side].update(range(t0 - PORTAL_RUN, t1 + PORTAL_RUN + 1))
    for k in range(t0 + 6, t1 - 2, 10):
        x, y, z = road_point(k)
        entity("light", x, y, z + 340, light="320", _color="1 0.82 0.55")
        strip(k, k + 1, -50, 50, 372, 380, TEX + "tunnellamp", step=1, solid=False)
    tunnel_cap(t0, t1, w)


PORTAL_W, PORTAL_TOP = 420, 660        # head wall: beyond the opening, height over the road


def portal(i, d, w):
    """A tunnel portal as it is built: a concrete head wall over the opening
    with a coping, a frame round the opening, and retaining walls along the
    approach that hold the hill back; their tops follow the ground behind."""
    mat = TEX + "portalframe"
    a, b = (i - 2, i) if d < 0 else (i, i + 2)
    strip(a, b, w + 6, w + PORTAL_W, -30, PORTAL_TOP, mat, step=2)
    strip(a, b, -w - PORTAL_W, -w - 6, -30, PORTAL_TOP, mat, step=2)
    strip(a, b, -w - 6, w + 6, 380, PORTAL_TOP, mat, step=2)
    c0, c1 = (i - 3, i) if d < 0 else (i, i + 3)
    strip(c0, c1, -w - PORTAL_W - 12, w + PORTAL_W + 12, PORTAL_TOP, PORTAL_TOP + 18, mat, step=3)
    o = (i - 3, i - 2) if d < 0 else (i + 2, i + 3)
    strip(*o, -w - 46, -w - 6, -30, 420, mat, step=1)
    strip(*o, w + 6, w + 46, -30, 420, mat, step=1)
    strip(*o, -w - 46, w + 46, 380, 420, mat, step=1)
    pieces = [(k - 1, k) for k in range(i - 2, i - PORTAL_RUN, -1)] if d < 0 else \
             [(k, k + 1) for k in range(i + 2, i + PORTAL_RUN)]
    walls = 0
    for side in (-1, 1):
        tops = {}
        for p_, q_ in pieces:
            for j in (p_, q_):
                if j in tops:
                    continue
                top = 36.0
                for lat in (w + 46, w + 80, w + 130, w + 190, w + 260):
                    x, y, _ = road_point(j, side * lat)
                    top = max(top, ground(x, y) - road_z(S[j]) + 14)
                tops[j] = min(top, PORTAL_TOP)
        for p_, q_ in pieces:
            sloped_wall(p_, q_, side * (w + 6), side * (w + 40), -30, tops[p_], tops[q_], mat, True)
            sloped_wall(p_, q_, side * (w + 2), side * (w + 44), None, tops[p_], tops[q_], mat, False)
            walls += 1
    BOUNDS.setdefault("portal_walls", 0)
    BOUNDS["portal_walls"] += walls


def sloped_wall(a, b, lat0, lat1, z0, top_a, top_b, mat, solid):
    """A wall block from sample a to b whose top runs from top_a to top_b
    (heights over the road); z0 None: a 10 unit coping on that top."""
    lat0, lat1 = sorted((lat0, lat1))
    corners = []
    for j, top in ((a, top_a), (b, top_b)):
        (px, py), n = PATH[j], NOR[j]
        lo, hi = (top, top + 10) if z0 is None else (z0, top)
        for lat, z in ((lat0, lo), (lat1, lo), (lat1, hi), (lat0, hi)):
            corners.append((px + n[0] * lat, py + n[1] * lat, z + road_z(S[j]) + bank(j) * lat))
    hexa(corners, mat, solid=solid)


def tunnel_cap(t0, t1, w):
    """Close the hill over the tunnel: the heightfield can only be the floor
    there, so a cap of ground triangles (the terrain's own shaders) lies over
    the vault, from the ground raised beside the tunnel (tunnel_hill) across;
    its edge dips under the ground. Trees on top."""
    lats = (-(w + CAP_OUT), -(w + 210), -(w + 90), -0.5 * w, 0.0, 0.5 * w, w + 90, w + 210, w + CAP_OUT)
    rows = []
    for k in list(range(t0 + 1, t1 - 1, 2)) + [t1 - 1]:
        row = []
        for lat in lats:
            x, y, _ = road_point(k, lat)
            z = cap_target(x, y, k) - (40 if abs(lat) >= w + CAP_OUT else 0)
            row.append((round(x, 1), round(y, 1), round(z * 8) / 8))
        rows.append((k, row))
    count = 0
    for (k, ra), (_, rb) in zip(rows, rows[1:]):
        zbot = road_z(S[k]) + 440
        for a in range(len(lats) - 1):
            p, q, r_, t = ra[a], ra[a + 1], rb[a + 1], rb[a]
            for tri in ((p, q, r_), (p, r_, t)):
                # own ground shaders: the terrain's t_* are drawn from the index map, which
                # has the tunnel floor (asphalt) here
                mat = TEX + ("caprock" if max(v[2] for v in tri) - min(v[2] for v in tri) > 140 else "capgrass")
                cap_prism(tri, mat, zbot)
                count += 1
    BOUNDS["tunnel_cap"] = count
    rng = random.Random(1533)
    trees = 0
    for k, row in rows[2:-2]:
        for _ in range(3):
            lat = rng.uniform(-(w + 260), w + 260)
            x, y, _ = road_point(k, lat)
            z = cap_target(x, y, k)
            model, sprite, (a_, b_) = TREE_KINDS[rng.choice(("spruce", "spruce", "beech"))]
            entity("misc_model", x, y, z - 10, model=OWN_MODELS + model + ".md3",
                   modelscale=f"{a_ + (b_ - a_) * rng.random():.2f}", angle=str(rng.randrange(360)), _cs="1", _rs="1")
            trees += 1
    BOUNDS["tunnel_cap_trees"] = trees


def cap_prism(tri, material, zbot):
    """A ground triangle with its own floor (over the tunnel vault)."""
    a, b, c = tri
    n = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
         (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
         (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    if n[2] < 0:                       # top face up: wind the triangle counter clockwise seen from above
        b, c = c, b
    faces = [face((a, c, b), material, scale=0.5), face(plane((0, 0, -1), (0, 0, zbot)), "common/caulk")]
    for p_, q_ in ((a, b), (b, c), (c, a)):
        faces.append(face(((p_[0], p_[1], zbot), p_, q_), "common/caulk"))
    brush(faces)


def deck(a0, a1, w, top):
    """A road deck from sample a0 to a1 (bridge, dam crest): the first and last
    piece lie on the road surface and show it through (no drawn top)."""
    plain = {"default": TEX + "concrete", 4: TEX + "deck", 0: "common/caulk", 1: "common/caulk"}
    strip(a0, a0 + 1, -w, w, -60, 0, {**plain, 4: "common/caulk"}, step=1)
    deck_tris(a0 + 1, a1 - 1, w)
    strip(a1 - 1, a1, -w, w, -60, 0, {**plain, 4: "common/caulk"}, step=1)
    for side in (-1, 1):
        strip(a0, a1, *sorted((side * w, side * (w + 30))), -20, 60, TEX + top, step=2)
        strip(a0, a1, *sorted((side * (w + 4), side * (w + 30))), 60, 460, TEX + "boundary", step=4, solid=False)
        COVERED[side].update(range(a0, a1 + 1))


def deck_tris(a0, a1, w):
    """The driven deck as triangular blocks: four corners from two samples on a
    curving, sloping road do not lie in one plane, and a block's top built
    from them leaves thin cracks to see through. Triangles always lie flat and
    share their edges exactly."""
    for k in range(a0, a1, 2):
        j = min(k + 2, a1)
        p0, p1 = road_point(k, -w), road_point(k, w)
        q0, q1 = road_point(j, -w), road_point(j, w)
        zbot = min(p0[2], p1[2], q0[2], q1[2]) - 60
        for tri in ((p0, p1, q1), (p0, q1, q0)):
            a, b, c = tri
            n_z = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if n_z < 0:
                b, c = c, b
            faces = [face((a, c, b), TEX + "deck", scale=0.5), face(plane((0, 0, -1), (0, 0, zbot)), "common/caulk")]
            for p_, q_ in ((a, b), (b, c), (c, a)):
                faces.append(face(((p_[0], p_[1], zbot), p_, q_), TEX + "concrete"))
            brush(faces)
            MAP.solids.append(((min(v[0] for v in tri), min(v[1] for v in tri), zbot),
                               (max(v[0] for v in tri), max(v[1] for v in tri), max(v[2] for v in tri))))


def dam():
    """The dam: the road on its crest, the reservoir on one side right up to
    it, the downstream face sloping down to the valley floor on the other."""
    d0, d1 = SECTIONS["dam"]
    a0, a1 = d0 - 2, d1 + 2
    hw = max(half_width(S[k]) for k in range(a0, a1 + 1))
    w = hw + SHOULDER
    deck(a0, a1, w, "parapet")
    # which side the reservoir lies on (it is north of the crest)
    mid = (a0 + a1) // 2
    res_side = 1 if NOR[mid][1] > 0 else -1
    for k in range(a0 + 1, a1 - 1, 2):
        b = min(k + 2, a1 - 1)
        corners = []
        for j in (k, b):
            (px, py), n = PATH[j], NOR[j]
            zt = road_z(S[j]) - 60
            zg = min(ground(px + n[0] * side * (w + 200), py + n[1] * side * (w + 200))
                     for side in (-1, 1)) - 120
            down = -res_side
            lat_in = res_side * (w + 30)                      # the reservoir face: upright
            lat_top = down * (w + 30)
            lat_foot = down * (w + 30 + 0.55 * (zt - zg))     # the downstream face slopes out
            for lat, z in ((lat_in, zg), (lat_foot, zg), (lat_top, zt), (lat_in, zt)):
                corners.append((px + n[0] * lat, py + n[1] * lat, z))
        if res_side < 0:        # keep the corner order of the strips (lateral low to high)
            corners = [corners[i] for i in (1, 0, 3, 2, 5, 4, 7, 6)]
        hexa(corners, {"default": TEX + "damface"}, scale=1.0)
    # lamps on the crest
    for k in range(a0 + 4, a1 - 2, 12):
        for side in (-1, 1):
            x, y, z = road_point(k, side * (w + 15))
            street_lamp(x, y, z + 60, k, side)
    BOUNDS["dam"] = {"from": round(road_z(S[a0])), "samples": a1 - a0}


def bridge():
    """The bridge over the river at the city exit: deck, parapets, two piers."""
    b0, b1 = SECTIONS["bridge"]
    a0, a1 = b0 - 2, b1 + 2
    hw = max(half_width(S[k]) for k in range(a0, a1 + 1))
    w = hw + SHOULDER
    deck(a0, a1, w, "parapet")
    for p in (a0 + (a1 - a0) // 3, a0 + 2 * (a1 - a0) // 3):
        x, y, z = road_point(p)
        g = ground(x, y) - 40
        obox(x, y, TAN[p], 40, w + 20, min(g, z - 200), z - 60, TEX + "concrete")


# ---------------------------------------------------------------- the city

STOREY = 3.2 * U         # 76.8 units
GROUND_FLOOR = 110       # shop fronts
# house types: facade textures (own name, storeys per texture tile) by height
FACADES = {"low": (("facade_brick_a", 6), ("facade_brick_b", 6), ("facade_pier_a", 6), ("facade_pier_b", 6)),
           "mid": (("facade_concrete_a", 6), ("facade_concrete_b", 6), ("facade_glass", 8), ("facade_brick_a", 6)),
           "high": (("facade_tower_a", 12), ("facade_tower_b", 12), ("facade_tower_c", 12), ("facade_tower_d", 12))}


def wall_tex(normal, lo, z0, scale, height_px=1024, width_px=1024, shift=0):
    """Texture fit for a vertical face of an axis aligned box (Quake's planar
    projection): a tile starts at z0, columns start at the left corner seen
    from outside, and the faces that would show the texture mirrored get a
    negative x scale."""
    ax = abs(normal[0]) > 0.5
    flip = (normal[0] < 0) if ax else (normal[1] > 0)
    sx = -scale if flip else scale
    corner = lo[1] if ax else lo[0]
    xo = (-corner / sx + shift) % width_px
    yo = (z0 / scale) % height_px
    return (xo, yo, sx, scale)


def house(lo, hi, top, facade, rows, rnd, facing):
    """A house: the solid block with a photo facade; on the sides that face a
    street a ground floor of single units (shops, entrances, ...) between
    pilasters, a cornice over them; a parapet and roof boxes. All but the
    block is non solid detail. facing(key) tells the street sides."""
    z_bot, z_gf = CITY_Z - 80, CITY_Z + GROUND_FLOOR
    scale = rows * STOREY / 1024
    keys = ("bot", "top", "-x", "+x", "-y", "+y")
    normals = ((0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0))
    x1, y1 = lo
    x2, y2 = hi
    points = ((x1, y1, z_bot), (x2, y2, top), (x1, y1, z_bot), (x2, y2, top), (x1, y1, z_bot), (x2, y2, top))
    faces = []
    for k, n, p in zip(keys, normals, points):
        if k == "bot":
            faces.append(face(plane(n, p), "common/caulk"))
        elif k == "top":
            faces.append(face(plane(n, p), TEX + "roof", scale=0.4))
        else:
            faces.append(face(plane(n, p), TEX + facade, tex=wall_tex(n, (x1, y1), z_gf, scale)))
    brush(faces)
    MAP.solids.append(((x1, y1, z_bot), (x2, y2, top)))

    def skin(a, b, z0, z1, side, top_mat, tex_of=None):
        fs = []
        pts = ((a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z0), (b[0], b[1], z1))
        for k, n, p in zip(keys, normals, pts):
            if k == "bot":
                fs.append(face(plane(n, p), TEX + "nonsolidcaulk"))
            elif k == "top":
                fs.append(face(plane(n, p), top_mat, scale=0.25))
            else:
                mat = side[k] if isinstance(side, dict) else side
                fs.append(face(plane(n, p), mat, tex=tex_of(k, n) if tex_of else None, scale=0.25))
        brush(fs)
    ground_floor(x1, y1, x2, y2, rnd, facing)
    # parapet round the roof
    t = 10
    for a, b in (((x1, y1), (x2, y1 + t)), ((x1, y2 - t), (x2, y2)), ((x1, y1), (x1 + t, y2)), ((x2 - t, y1), (x2, y2))):
        skin(a, b, top, top + 22, TEX + "cornice", TEX + "cornice")
    # roof boxes: a stair house, machines
    w, d = x2 - x1, y2 - y1
    for _ in range(rnd.randrange(1, 4)):
        bw, bd, bh = rnd.choice(((90, 90, 70), (60, 40, 34), (40, 40, 26), (120, 60, 40)))
        if w < bw + 60 or d < bd + 60:
            continue
        cx = rnd.uniform(x1 + 30 + bw / 2, x2 - 30 - bw / 2)
        cy = rnd.uniform(y1 + 30 + bd / 2, y2 - 30 - bd / 2)
        skin((cx - bw / 2, cy - bd / 2), (cx + bw / 2, cy + bd / 2), top - 2, top + bh,
             TEX + ("cornice" if bw >= 90 else "metal_nonsolid"), TEX + "cornice")


NODRAW = TEX + "nonsolidcaulk"
BACK = {"-y": "+y", "+y": "-y", "-x": "+x", "+x": "-x"}
ALONG = {"-y": ("-x", "+x"), "+y": ("-x", "+x"), "-x": ("-y", "+y"), "+x": ("-y", "+y")}
UNIT_KINDS = (("shop", 56), ("lobby", 16), ("wall", 11), ("shutter", 9), ("garage", 4))
UNIT_COUNTS = {"shop": 16, "lobby": 3, "wall": 2, "shutter": 3, "garage": 1}
PIL_W, PIL_D, UNIT_D = 14, 10, 5      # pilaster width and depth, unit skin depth
SHOP_DECK = []
SIDE_KEYS = {"-y": ((1, 0), (0, -1)), "+y": ((1, 0), (0, 1)), "-x": ((0, 1), (-1, 0)), "+x": ((0, 1), (1, 0))}


def unit_tex(normal, corner, z0, w, h, wpx, hpx):
    """Planar fit of one image (wpx x hpx) onto an axis aligned vertical face
    w x h, starting at its left edge seen from outside (as wall_tex)."""
    ax = abs(normal[0]) > 0.5
    flip = (normal[0] < 0) if ax else (normal[1] > 0)
    sx = (w / wpx) * (-1 if flip else 1)
    sy = h / hpx
    return ((-corner / sx) % wpx, (z0 / sy) % hpx, sx, sy)


def abox(lo, hi, mats, tex=None, scale=0.25):
    """Non solid axis aligned detail box: mats/tex per side key (default key
    "default"), the bottom unseen."""
    keys = ("bot", "top", "-x", "+x", "-y", "+y")
    normals = ((0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0))
    pts = (lo, hi, lo, hi, lo, hi)
    fs = []
    for k, n, p_ in zip(keys, normals, pts):
        m = TEX + "nonsolidcaulk" if k == "bot" else mats.get(k, mats["default"])
        fs.append(face(plane(n, p_), m, tex=(tex or {}).get(k), scale=scale))
    brush(fs)


def side_box(x1, y1, x2, y2, key, a0, a1, o0, o1, z0, z1):
    """lo, hi of a box on one side of a house: along a0..a1 (from the side's
    start corner), out o0..o1 from the wall."""
    (ax_, ay_), (nx, ny) = SIDE_KEYS[key]
    wall = {"-y": y1, "+y": y2, "-x": x1, "+x": x2}[key]
    if ay_ == 0:                                   # along x
        ys = sorted((wall + ny * o0, wall + ny * o1))
        return (x1 + a0, ys[0], z0), (x1 + a1, ys[1], z1)
    xs = sorted((wall + nx * o0, wall + nx * o1))
    return (xs[0], y1 + a0, z0), (xs[1], y1 + a1, z1)


def unit_mat(kind, rnd):
    if kind == "shop":
        if not SHOP_DECK:
            deck = list(range(UNIT_COUNTS["shop"]))
            rnd.shuffle(deck)
            SHOP_DECK.extend(deck)
        return f"unit_shop_{SHOP_DECK.pop()}"
    if kind == "garage":
        return "unit_garage"
    return f"unit_{kind}_{rnd.randrange(UNIT_COUNTS[kind])}"


def ground_floor(x1, y1, x2, y2, rnd, facing):
    """Street sides of a house: a row of single units (one picture each, fitted
    to its width) between pilasters, awnings over some shops, a cornice."""
    z0, z1 = CITY_Z - 4, CITY_Z + GROUND_FLOOR
    faces_ = {k: facing(k) for k in SIDE_KEYS}
    if not any(faces_.values()):
        return
    stone = TEX + "cornice"
    # corner pilasters stand out only on the street sides
    for cx, cy, kx, ky in ((x1, y1, "-x", "-y"), (x2, y1, "+x", "-y"), (x1, y2, "-x", "+y"), (x2, y2, "+x", "+y")):
        if not (faces_[kx] or faces_[ky]):
            continue
        ex = PIL_D if faces_[kx] else 0
        ey = PIL_D if faces_[ky] else 0
        lx = (cx - ex, cx + PIL_W) if kx == "-x" else (cx - PIL_W, cx + ex)
        ly = (cy - ey, cy + PIL_W) if ky == "-y" else (cy - PIL_W, cy + ey)
        abox((lx[0], ly[0], z0), (lx[1], ly[1], z1), {"default": stone, "top": NODRAW})
    counts = BOUNDS.setdefault("ground_units", {})
    for key, on in faces_.items():
        if not on:
            continue
        (ax_, ay_), n = SIDE_KEYS[key]
        L = (x2 - x1) if ay_ == 0 else (y2 - y1)
        run = L - 2 * PIL_W
        if run < 120:
            continue
        n_units = max(1, round(run / 235))
        weights = [rnd.uniform(0.8, 1.25) for _ in range(n_units)]
        free = run - (n_units - 1) * PIL_W
        widths = [free * w_ / sum(weights) for w_ in weights]
        a = PIL_W
        for k, wd in enumerate(widths):
            kind = rnd.choices([u for u, _ in UNIT_KINDS], [wt for _, wt in UNIT_KINDS])[0]
            mat = unit_mat(kind, rnd)
            lo, hi = side_box(x1, y1, x2, y2, key, a, a + wd, -1, UNIT_D, z0, z1)
            corner = lo[1] if abs(n[0]) > 0.5 else lo[0]
            # unseen: the top (under the cornice), the ends (between the pilasters), the back
            hid = {"top": NODRAW, BACK[key]: NODRAW}
            hid.update({k_: NODRAW for k_ in ALONG[key]})
            abox(lo, hi, {"default": stone, key: TEX + mat, **hid},
                 {key: unit_tex((n[0], n[1], 0), corner, CITY_Z, wd, GROUND_FLOOR, 512, 256)})
            counts[kind] = counts.get(kind, 0) + 1
            if kind == "shop" and rnd.random() < 0.35:
                awning_over(x1, y1, x2, y2, key, a + 8, a + wd - 8, z1 - 8, rnd)
            a += wd
            if k < n_units - 1:
                lo, hi = side_box(x1, y1, x2, y2, key, a, a + PIL_W, -1, PIL_D, z0, z1)
                abox(lo, hi, {"default": stone, "top": NODRAW, BACK[key]: NODRAW})
                a += PIL_W
        # the cornice over the ground floor; the x sides reach over the corners
        e0 = 12 if ay_ == 1 and faces_["-y"] else 0
        e1 = 12 if ay_ == 1 and faces_["+y"] else 0
        lo, hi = side_box(x1, y1, x2, y2, key, -e0, L + e1, -1, 12, z1, z1 + 10)
        abox(lo, hi, {"default": stone})


def awning_over(x1, y1, x2, y2, key, a0, a1, ztop, rnd):
    """A sloping striped awning, 56 out from the wall."""
    (ax_, ay_), (nx, ny) = SIDE_KEYS[key]
    wall = {"-y": y1, "+y": y2, "-x": x1, "+x": x2}[key]

    def pt(a, o, z):
        if ay_ == 0:
            return (x1 + a, wall + ny * o, z)
        return (wall + nx * o, y1 + a, z)
    ring = lambda a: [pt(a, 0, ztop), pt(a, 56, ztop - 30), pt(a, 56, ztop - 33), pt(a, 0, ztop - 3)]
    hexa(ring(a0) + ring(a1), TEX + "awning_" + rnd.choice(("red", "green", "blue")), solid=False, scale=0.25)
    BOUNDS["awnings"] = BOUNDS.get("awnings", 0) + 1


def city_blocks():
    """The houses of the city: the lots along the streets of the 25 filled with
    axis aligned blocks (the streets are axis aligned). Each house gets a photo
    facade by its height, shop fronts on the ground floor, a parapet and roof
    boxes; sidewalks with kerbs line the streets."""
    rnd = random.Random(25)
    look = random.Random(2027)           # the looks: separate, so the blocks stay where they were
    hw = CITY_HW * U
    front = hw + SHOULDER + 70
    # occupancy: a fine grid over the city; a cell is built unless the street is near
    xm0, xm1, ym0, ym1 = -60, 470, 205, 590
    cell = 10.0                          # metres
    cells = {}
    for gx in range(int((xm1 - xm0) / cell)):
        for gy in range(int((ym1 - ym0) / cell)):
            cx, cy = xm0 + (gx + 0.5) * cell, ym0 + (gy + 0.5) * cell
            x, y = P(cx, cy)
            d, i = nearest(x, y, 3000)
            # the river and its banks stay open
            if seg_dist(x, y, RIVER)[0] < 900:
                continue
            if side_dist(x, y)[0] < SIDE_FRONT:
                continue                 # a side street with its sidewalks
            if d > front + cell * U * 0.75:
                if height(x, y) > CITY_Z + 2:
                    BOUNDS["city_cells_raised"] = BOUNDS.get("city_cells_raised", 0) + 1
                    continue             # never a house in the ground
                cells[gx, gy] = True
    # merge the cells into houses: greedy rectangles of up to 3 x 4 cells
    used = set()
    count = 0
    kinds = {}
    for gy in range(int((ym1 - ym0) / cell)):
        for gx in range(int((xm1 - xm0) / cell)):
            if (gx, gy) in used or (gx, gy) not in cells:
                continue
            w = 1
            while w < rnd.choice((2, 3, 3, 4)) and (gx + w, gy) in cells and (gx + w, gy) not in used:
                w += 1
            h = 1
            while h < rnd.choice((2, 3, 4)) and all((gx + a, gy + h) in cells and (gx + a, gy + h) not in used
                                                     for a in range(w)):
                h += 1
            for a in range(w):
                for b in range(h):
                    used.add((gx + a, gy + b))
            lo = P(xm0 + gx * cell, ym0 + gy * cell)
            hi = P(xm0 + (gx + w) * cell, ym0 + (gy + h) * cell)
            storeys = rnd.choice((4, 5, 6, 6, 7, 8, 10, 12, 14))
            rnd.choice(("bldga", "bldgb", "bldgc", "bldgd"))   # keeps the random sequence of stage 1 (block sizes)
            top = CITY_Z + storeys * STOREY
            kind = "low" if storeys <= 6 else "mid" if storeys <= 8 else "high"
            facade, rows = look.choice(FACADES[kind])
            look.randrange(8)                # keeps the look sequence of stage 3

            def facing(key, lo=lo, hi=hi):
                """A side faces a street when the ground in front of it is open
                (no house cell) and a street is near."""
                (ax_, ay_), (nx, ny) = SIDE_KEYS[key]
                mx = (lo[0] + hi[0]) / 2 if ay_ == 0 else (lo[0] if nx < 0 else hi[0])
                my = (lo[1] + hi[1]) / 2 if ay_ == 1 else (lo[1] if ny < 0 else hi[1])
                px_, py_ = mx + nx * 60, my + ny * 60
                cx_ = int(((px_ / U + ORIGIN[0]) - xm0) // cell)
                cy_ = int(((py_ / U + ORIGIN[1]) - ym0) // cell)
                if (cx_, cy_) in cells:
                    return False
                dm, _ = nearest(px_, py_, 3000)
                return dm < front + 320 or side_dist(px_, py_)[0] < SIDE_FRONT + 200
            house((lo[0] + 4, lo[1] + 4), (hi[0] - 4, hi[1] - 4), top, facade, rows, look, facing)
            kinds[facade] = kinds.get(facade, 0) + 1
            count += 1
    BOUNDS["city_houses"] = count
    BOUNDS["city_facades"] = kinds
    sidewalks(hw, front)
    # street lamps along the city streets: a post at the kerb, an arm over the road, a lamp
    # (staggered, one every 16 samples: the lamps are props drawn for every
    # shadow pass too)
    for m, k in enumerate(sorted(CITY_S)[::16]):
        side = 1 if m % 2 else -1
        x, y, z = road_point(k, side * (hw + SHOULDER + 30))
        street_lamp(x, y, z, k, side, light=560)


LAMP_MODEL = "models/mapobjects/q3r_lanterns/streetlamp_lite.md3"   # make_lamp_lite.py: pole at the origin, arm along +x, head at x 95, 328 high


def street_lamp(x, y, z, k, side, light=420):
    """A sodium street lamp (the model of Industrial Crossfire) with its arm over
    the road, an invisible pole to hit, the light under the head."""
    n = NOR[k]
    dx, dy = -side * n[0], -side * n[1]          # towards the road
    entity("misc_model", x, y, z, model=LAMP_MODEL, angle=f"{math.degrees(math.atan2(dy, dx)):.0f}")
    obox(x, y, TAN[k], 6, 6, z, z + 330, TEX + "boundary", solid=False)
    entity("light", x + dx * 95, y + dy * 95, z + 290, light=str(light), _color="1 0.78 0.5")


def sidewalks(hw, front):
    """Paving from the asphalt edge to under the houses, with a kerb: non solid,
    3 units high, so the drivable surface and the AAS stay as they were."""
    runs_ = sorted(CITY_S)
    a, b = runs_[0], runs_[-1]
    mats = {"default": TEX + "sidewalk", 5: TEX + "kerb", 0: TEX + "kerb", 1: TEX + "kerb"}
    count = 0
    for side in (-1, 1):
        for k in range(a, b, 2):
            j = min(k + 2, b)
            corners, ok = [], True
            for m in (k, j):
                for lat, z in ((hw + 8, -8), (front + 300, -8), (front + 300, 3), (hw + 8, 3)):
                    x, y, zr = road_point(m, side * lat)
                    corners.append((x, y, zr + z))
            # on the inside of the bends the strip would fold over the road: leave that piece
            for x, y, _ in corners:
                d, i = nearest(x, y, hw + 400)
                if d < hw + 4:
                    ok = False
                    break
            # the mouth of a side street stays open
            for m in (k, j):
                for lat in (hw + 8, front, front + 300):
                    x, y, _ = road_point(m, side * lat)
                    if side_dist(x, y)[0] < SIDE_HW + 6:
                        ok = False
            if ok:
                hexa(corners, mats, solid=False, scale=0.16)
                count += 1
    BOUNDS["sidewalk_pieces"] = count
    side_streets(hw)


def side_streets(hw):
    """The side streets: sidewalks with kerbs, closed for the race at the
    junction (barriers, an invisible wall), parked cars along the kerbs,
    chargers, lamps, a dumpster at the dead end."""
    mats = {"default": TEX + "sidewalk", 2: TEX + "kerb", 3: TEX + "kerb", 4: TEX + "kerb", 5: TEX + "kerb"}
    rng = random.Random(1725)
    light, heavy = parked_models()
    count = {"sidewalk": 0, "barriers": 0, "cars": 0, "chargers": 0, "lamps": 0}
    front = hw + SHOULDER + 70
    for k, (a, b) in enumerate(SIDE_STREETS):
        L = math.dist(a, b)
        t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-t[1], t[0])
        mouths = [end for end in (0, 1) if nearest(*(a if end == 0 else b), 600)[0] < 300]

        def at(s_, lat):
            return a[0] + t[0] * s_ + n[0] * lat, a[1] + t[1] * s_ + n[1] * lat
        # sidewalks: 64 long pieces from the kerb to under the houses; where they
        # meet other paving they lie a little lower (main sidewalks 3, the paving
        # at a dead end 2.5, crossing side streets 2 and 1.5), never level with it
        top = 2.0 - 0.5 * (k % 2)
        for side in (-1, 1):
            for s0 in range(-200, int(L) + 200, 64):
                s1 = s0 + 64
                c = []
                for s_ in (s0, s1):
                    for lat, z in ((SIDE_HW, -8), (SIDE_HW + 260, -8), (SIDE_HW + 260, top), (SIDE_HW, top)):
                        x, y = at(s_, side * lat)
                        c.append((x, y, CITY_Z + z))
                if any(nearest(x, y, 900)[0] < hw + 8 for x, y, _ in c):
                    continue
                if any(side_dist(x, y)[0] < SIDE_HW - 2 for x, y, _ in c):
                    continue
                hexa(c, mats, solid=False, scale=0.16)
                count["sidewalk"] += 1
        # the dead end: paving across
        if len(mouths) == 1:
            far = L if mouths[0] == 0 else 0.0
            sgn = 1 if mouths[0] == 0 else -1
            c = []
            for s_ in (far + sgn * SIDE_HW, far + sgn * (SIDE_HW + 260)):
                for lat, z in ((-SIDE_HW - 260, -8), (SIDE_HW + 260, -8), (SIDE_HW + 260, 2.5), (-SIDE_HW - 260, 2.5)):
                    x, y = at(s_, lat)
                    c.append((x, y, CITY_Z + z))
            hexa(c, mats, solid=False, scale=0.16)
            x, y = at(far + sgn * (SIDE_HW + 40), SIDE_HW + 80)
            dumpster(x, y)
        # closed at the junction: water barriers across, an invisible wall behind
        for end in mouths:
            s_b = (front + 70) if end == 0 else (L - front - 70)
            m = 0
            lat = -SIDE_HW - 40
            while lat <= SIDE_HW + 40:
                x, y = at(s_b, lat)
                entity("misc_model", x, y, CITY_Z,
                       model="models/mapobjects/q3r_props/waterbarrier_%s.md3" % ("red" if m % 2 else "white"),
                       angle=f"{math.degrees(math.atan2(n[1], n[0])):.0f}")
                lat += 54
                m += 1
                count["barriers"] += 1
        # parked cars along both kerbs, facing the way they drive (on the right)
        s_lo = (front + 230) if 0 in mouths else 120
        s_hi = (L - front - 230) if 1 in mouths else L - 120
        for side in (-1, 1):
            s_ = s_lo + rng.uniform(0, 60)
            while s_ < s_hi:
                if rng.random() < 0.5:
                    x, y = at(s_, side * (SIDE_HW - 36))
                    yaw = math.degrees(math.atan2(t[1], t[0])) + (0 if side < 0 else 180)
                    if heavy and rng.random() < 0.25:
                        model, dz = heavy.pop(rng.randrange(len(heavy)))
                    else:
                        model, dz = rng.choice(light)
                    entity("misc_model", x, y, CITY_Z + dz, model=model, angle=f"{yaw % 360:.0f}")
                    count["cars"] += 1
                s_ += rng.uniform(150, 190)
        # chargers on the long side street, in front of parking bays
        if k == 1:
            for s_ in (0.42 * L, 0.42 * L + 170, 0.42 * L + 340):
                x, y = at(s_, SIDE_HW + 34)
                charger_post(x, y, n)
                count["chargers"] += 1
        # lamps
        for s_ in (L * 0.3, L * 0.75):
            for side in (-1, 1):
                x, y = at(s_ + side * 40, side * (SIDE_HW + 30))
                side_lamp(x, y, (-n[0] * side, -n[1] * side), t)
                count["lamps"] += 1
    BOUNDS["side_streets"] = count


def parked_models():
    """The parked cars: the hand made map models plus every player car
    (make_parked_cars.py); the detailed new cars (big files) come once each."""
    light = [("models/mapobjects/carmodels/raptor/raptor_mapmodel.md3", 16),
             ("models/mapobjects/carmodels/raptor2/raptor2_mapmodel.md3", 16),
             ("models/mapobjects/carmodels/sidepipe/sidepipe_mapmodel.md3", 17),
             ("models/mapobjects/vehicles/pickup.md3", 0)]
    heavy = []
    for f in sorted((ROOT / "baseq3r" / "models" / "mapobjects" / "parked").glob("*.md3")):
        entry = (f"models/mapobjects/parked/{f.name}", 16.2)
        (heavy if f.stat().st_size > 400_000 else light).append(entry)
    return light, heavy


def dumpster(x, y):
    """A waste container: a green box with a lid and a black rim (brushes: the
    dumpster model has 6000 triangles)."""
    z0 = CITY_Z + 2.5
    abox((x - 34, y - 20, z0 + 4), (x + 34, y + 20, z0 + 44), {"default": TEX + "binbody"})
    abox((x - 36, y - 22, z0 + 44), (x + 36, y + 22, z0 + 48), {"default": TEX + "binlid"})
    for dx in (-26, 26):
        for dy in (-14, 14):
            abox((x + dx - 3, y + dy - 3, z0), (x + dx + 3, y + dy + 3, z0 + 4), {"default": TEX + "binlid"})


def charger_post(x, y, n):
    """An EV charger on the sidewalk, its screen to the street (n points away
    from it): an axis aligned post (the side streets are axis aligned)."""
    z0 = CITY_Z + 3
    ax = abs(n[0]) > 0.5
    hx, hy = (9, 14) if ax else (14, 9)
    lo, hi = (x - hx, y - hy, z0), (x + hx, y + hy, z0 + 84)
    front = ("-x" if n[0] > 0 else "+x") if ax else ("-y" if n[1] > 0 else "+y")
    nrm = {"-x": (-1, 0, 0), "+x": (1, 0, 0), "-y": (0, -1, 0), "+y": (0, 1, 0)}[front]
    corner = lo[1] if ax else lo[0]
    abox(lo, hi, {"default": TEX + "chargerside", front: TEX + "charger"},
         {front: unit_tex(nrm, corner, z0, 28, 84, 128, 256)})
    abox((x - 3, y - 3, z0 + 84), (x + 3, y + 3, z0 + 92), {"default": TEX + "chargerside"})


def side_lamp(x, y, to_road, t):
    entity("misc_model", x, y, CITY_Z + 3, model=LAMP_MODEL,
           angle=f"{math.degrees(math.atan2(to_road[1], to_road[0])):.0f}", modelscale="0.8")
    obox(x, y, t, 5, 5, CITY_Z, CITY_Z + 260, TEX + "boundary", solid=False)
    entity("light", x + to_road[0] * 76, y + to_road[1] * 76, CITY_Z + 235, light="300", _color="1 0.78 0.5")


# ---------------------------------------------------------------- water

def water():
    """The lake at the finish, the reservoir, the river between them."""
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    lake_n = P(0, 90)[1]
    box((x0, y0, LAKE_Z - 40), (x1, lake_n, LAKE_Z), "common/nodrawnonsolid", collision=False,
        faces={"top": TEX + "water"})
    rx = [p[0] for p in RESERVOIR]
    ry = [p[1] for p in RESERVOIR]
    dam_n = P(0, 948)[1]
    box((min(rx) - 600, dam_n, RES_Z - 40), (max(rx) + 600, max(ry) + 600, RES_Z), "common/nodrawnonsolid",
        collision=False, faces={"top": TEX + "water"})
    # the river: flat pieces stepping down along its course
    acc = [0.0]
    for a, b in zip(RIVER, RIVER[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    total = acc[-1]
    for (ax, ay), (bx, by), sa in zip(RIVER, RIVER[1:], acc):
        seg = math.dist((ax, ay), (bx, by))
        n = max(1, int(seg / 700))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            cx = ax + (bx - ax) * (t0 + t1) / 2
            cy = ay + (by - ay) * (t0 + t1) / 2
            f = (sa + seg * (t0 + t1) / 2) / total
            z = river_level(f)
            if z <= LAKE_Z + 4 and cy < lake_n:
                continue
            t = ((bx - ax) / seg, (by - ay) / seg)
            obox(cx, cy, t, seg / n / 2 + 60, 520, z - 40, z, "common/nodrawnonsolid",
                 top=TEX + "water", side="common/nodrawnonsolid", solid=False)


# ---------------------------------------------------------------- frame

def shell():
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    top = max(GRID.values()) + 2400
    m = 64
    sky = TEX + "sky"
    for lo, hi, mat in (((x0 - m, y0 - m, FLOOR - 64), (x1 + m, y1 + m, FLOOR), "common/caulk"),
                        ((x0 - m, y0 - m, FLOOR), (x0, y1 + m, top), sky),
                        ((x1, y0 - m, FLOOR), (x1 + m, y1 + m, top), sky),
                        ((x0, y0 - m, FLOOR), (x1, y0, top), sky),
                        ((x0, y1, FLOOR), (x1, y1 + m, top), sky),
                        ((x0 - m, y0 - m, top), (x1 + m, y1 + m, top + m), sky)):
        (ax, ay, az), (bx, by, bz) = lo, hi
        brush([face(plane(nrm, pt), mat, detail=False) for nrm, pt in
               (((0, 0, -1), (ax, ay, az)), ((0, 0, 1), (bx, by, bz)), ((-1, 0, 0), (ax, ay, az)),
                ((1, 0, 0), (bx, by, bz)), ((0, -1, 0), (ax, ay, az)), ((0, 1, 0), (bx, by, bz)))])
    xs = [p[0] for p in PATH]
    ys = [p[1] for p in PATH]
    brush([face(plane(nrm, pt), "common/lightgrid") for nrm, pt in
           (((0, 0, -1), (min(xs) - 800, min(ys) - 800, 0)), ((0, 0, 1), (max(xs) + 800, max(ys) + 800, 2200)),
            ((-1, 0, 0), (min(xs) - 800, 0, 0)), ((1, 0, 0), (max(xs) + 800, 0, 0)),
            ((0, -1, 0), (0, min(ys) - 800, 0)), ((0, 1, 0), (0, max(ys) + 800, 0)))])


FUEL_AT = (0.12, 0.33, 0.56, 0.74, 0.92)     # fractions of the lap: forest, canyon, high land, city, avenue


def fuel():
    """Fuel cans: pairs across the road at five places round the lap, never in
    the tunnel, on the dam or on the bridge."""
    n = len(PATH)
    count = 0
    for f in FUEL_AT:
        i = idx(int(f * n))
        while i in TUNNEL or i in DAM or i in BRIDGE:
            i = idx(i + 10)
        hw = half_width(S[i])
        for lat in (-0.45 * hw, 0.45 * hw):
            x, y, z = road_point(i, lat)
            entity("item_fuelcan", x, y, z + 24)
            count += 1
    BOUNDS["fuel"] = count


PICKUPS = [   # fraction of the lap, lateral offset in road half widths, item
    (0.05, -0.35, "weapon_rocketlauncher"), (0.05, 0.35, "ammo_rockets"), (0.09, 0.0, "rally_item_turbo"),
    (0.16, -0.35, "weapon_shotgun"), (0.16, 0.35, "ammo_shells"), (0.20, 0.0, "rally_weapon_mine"),
    (0.26, 0.35, "weapon_plasmagun"), (0.26, -0.35, "ammo_cells"), (0.29, 0.0, "item_armor_yellow"),
    (0.37, -0.35, "rally_weapon_oil"), (0.37, 0.35, "item_health"), (0.445, 0.0, "rally_weapon_smoke"),
    (0.52, -0.35, "weapon_grenadelauncher"), (0.52, 0.35, "ammo_grenades"), (0.59, 0.0, "rally_item_turbo"),
    (0.65, -0.35, "weapon_rocketlauncher"), (0.65, 0.35, "ammo_rockets"), (0.69, 0.0, "item_health_large"),
    (0.78, -0.35, "weapon_flamethrower"), (0.78, 0.35, "ammo_flame"), (0.82, 0.0, "rally_weapon_bio"),
    (0.86, -0.35, "item_armor_green"), (0.86, 0.35, "ammo_shells"), (0.95, 0.0, "item_health"),
]


def pickups():
    """Weapons and items for Racing DM and Team Racing DM, on the road round the
    lap: weapons on one side, their ammo on the other, items on the line. Never
    in the tunnel, on the dam or the bridge, or next to the fuel cans."""
    n = len(PATH)
    fuel = [idx(int(f * n)) for f in FUEL_AT]
    for f, lat, cls in PICKUPS:
        i = idx(int(f * n))
        while (i in TUNNEL or i in DAM or i in BRIDGE
               or any(min(abs(i - j), n - abs(i - j)) < 12 for j in fuel)):
            i = idx(i + 10)
        x, y, z = road_point(i, lat * half_width(S[i]))
        entity(cls, x, y, z + 24)
    BOUNDS["pickups"] = len(PICKUPS)


def misc_entities():
    n = len(PATH)
    for f, lat, up in ((0.02, 900, 400), (0.14, -900, 500), (0.30, 900, 450), (0.43, -1000, 400),
                       (0.62, 1200, 900), (0.85, -900, 400)):
        i = idx(int(f * n))
        x, y, z = road_point(i, lat)
        ang = math.degrees(math.atan2(PATH[i][1] - y, PATH[i][0] - x))
        entity("info_observer_spot", x, y, max(z, ground(x, y)) + up, angles=f"15 {ang:.0f} 0", spawnflags="1")
    x, y = P(720, 40)
    entity("info_player_intermission", x, y, 900, angles="16 100 0")



# ---------------------------------------------------------------- stage 4: festival ground and fireworks

FEST_X = (-1500, 2700)          # along the start straight (it runs along +x at y = FEST_Y)
FEST_Y = -11520.0
FLAG_COLOURS = ("blue", "red", "green", "yellow")      # the four Project 25 colours


def fbox(x0, y0, z0, x1, y1, z1, mat, faces=None, scale=0.5, tex=None):
    """A non solid detail box (all festival shaders are non solid): faces per side,
    tex per side (x offset, y offset, x scale, y scale)."""
    keys = ("bot", "top", "-x", "+x", "-y", "+y")
    normals = ((0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0))
    pts = ((x0, y0, z0), (x1, y1, z1), (x0, y0, z0), (x1, y1, z1), (x0, y0, z0), (x1, y1, z1))
    brush([face(plane(n, p), (faces or {}).get(k, mat), scale=scale, tex=(tex or {}).get(k))
           for k, n, p in zip(keys, normals, pts)])


def grandstand(x0, x1):
    """Ten rows of seats full of people facing the straight, a back wall, a roof on
    pillars with the anniversary banner along its front, a big lit 25 on top."""
    lat0, depth, rise, rows = 650, 50, 34, 10
    zf = ground(0.5 * (x0 + x1), FEST_Y + lat0) - 4
    for k in range(rows):
        y0, y1 = FEST_Y + lat0 + k * depth, FEST_Y + lat0 + (k + 1) * depth
        top = zf + 30 + k * rise
        # each row: the crowd photo on the seats (seen from the road over the row
        # in front), a row of people cut-outs (the Q3Rally people textures, as on
        # Floodlight Speedway) sitting on them; the risers are plain
        fbox(x0, y0, zf - 80, x1, y1, top, TEX + "f_concrete",
             faces={"top": TEX + "f_crowdtop", "-y": TEX + "f_seatfront", "bot": TEX + "nonsolidcaulk"},
             tex={"top": (0, 0, 0.3, 0.3)})
        L, ph = x1 - x0, 44
        n_t = max(1, round(L / (ph * 8)))
        fbox(x0, y0 + 14, top, x1, y0 + 16, top + ph, TEX + "nonsolidcaulk",
             faces={"-y": TEX + f"f_crowdrow{k % 4 + 1}"},
             tex={"-y": fitted((0, -1, 0), (x0, y0 + 14, 0), top + ph, L / n_t, ph, 256, 32)})
    yb = FEST_Y + lat0 + rows * depth
    ztop = zf + 30 + (rows - 1) * rise
    fbox(x0, yb, zf - 80, x1, yb + 20, ztop + 230, TEX + "f_concrete", faces={"bot": TEX + "nonsolidcaulk"})
    roof_z = ztop + 210
    fbox(x0 - 40, FEST_Y + lat0 - 60, roof_z, x1 + 40, yb + 20, roof_z + 14, TEX + "f_roof",
         faces={"-y": TEX + "f_concrete"})
    # the banner along the front of the roof, 46 units high: a whole number of
    # banner images (1024 x 128) along it, none cut
    L = (x1 + 40) - (x0 - 40)
    n_b = max(1, round(L / (46 * 8)))
    fbox(x0 - 40, FEST_Y + lat0 - 66, roof_z - 32, x1 + 40, FEST_Y + lat0 - 60, roof_z + 14, TEX + "f_concrete",
         faces={"-y": TEX + "f_banner"},
         tex={"-y": fitted((0, -1, 0), (x0 - 40, FEST_Y + lat0 - 66, 0), roof_z + 14, L / n_b, 46, 1024, 128)})
    for px in range(int(x0), int(x1) + 1, 400):
        fbox(px - 6, FEST_Y + lat0 - 50, zf - 40, px + 6, FEST_Y + lat0 - 38, roof_z, TEX + "f_metal")
    return roof_z


def tent(cx, cy, w, d, mat):
    """A festival tent: striped walls, a pointed roof."""
    z = ground(cx, cy) - 6
    fbox(cx - w / 2, cy - d / 2, z - 30, cx + w / 2, cy + d / 2, z + 110, TEX + mat,
         faces={"top": TEX + "nonsolidcaulk", "bot": TEX + "nonsolidcaulk"}, scale=0.25)
    e = 14       # eaves
    a, b, t = (cx - w / 2 - e, cy - d / 2 - e), (cx + w / 2 + e, cy + d / 2 + e), z + 110
    corners = [(a[0], a[1], t), (b[0], a[1], t), (b[0], b[1], t), (a[0], b[1], t),
               (cx - 6, cy - 6, t + 120), (cx + 6, cy - 6, t + 120), (cx + 6, cy + 6, t + 120), (cx - 6, cy + 6, t + 120)]
    hexa(corners, {"default": TEX + mat, 0: TEX + "nonsolidcaulk"}, solid=False, scale=0.25)


def flag(x, y, colour, k):
    z = ground(x, y) - 4
    fbox(x - 3, y - 3, z - 20, x + 3, y + 3, z + 320, TEX + "f_metal")
    # the cloth: thin, waving (deformVertexes in the shader), 90 x 56
    fbox(x + 3, y - 1, z + 250, x + 93, y + 1, z + 306, TEX + f"f_flag_{colour}", scale=90 / 256,
         tex={"-y": fitted((0, -1, 0), (x + 3, y - 1, 0), z + 306, 90, 56, 256, 128),
              "+y": fitted((0, 1, 0), (x + 93, y + 1, 0), z + 306, 90, 56, 256, 128)})


def festival():
    """The festival ground beside the start straight (north side, the trees keep
    clear of it): a grandstand along the straight, tents behind it, flags in the
    four Project 25 colours on both sides, fireworks over the lake."""
    x0, x1 = FEST_X
    count = {"stands": 0, "tents": 0, "flags": 0}
    for gx0 in range(-900, 1900, 700):
        grandstand(gx0, gx0 + 620)
        count["stands"] += 1
    rng = random.Random(2002)
    mats = ("f_tent_red", "f_tent_blue", "f_tent_green", "f_tent_yellow")
    x = x0 + 100
    while x < x1 - 200:
        w, d = rng.choice(((240, 200), (300, 220), (200, 200)))
        tent(x + w / 2, FEST_Y + 1420 + rng.uniform(-40, 60), w, d, rng.choice(mats))
        count["tents"] += 1
        x += w + rng.uniform(60, 160)
    k = 0
    for fx in range(x0, x1, 240):
        for lat in (480, -480):
            y = FEST_Y + lat
            if lat < 0 and ground(fx, y) < LAKE_Z + 10:
                continue
            flag(fx, y, FLAG_COLOURS[k % 4], k)
            count["flags"] += 1
            k += 1
    # the big 25 over the middle stand
    cx = 0.5 * (x0 + x1)
    z = ground(cx, FEST_Y + 900) + 30 + 9 * 34 + 210 + 14
    fbox(cx - 150, FEST_Y + 780, z, cx + 150, FEST_Y + 792, z + 150, TEX + "f_sign25",
         faces={"+y": TEX + "f_metal", "top": TEX + "f_metal", "bot": TEX + "f_metal", "-x": TEX + "f_metal",
                "+x": TEX + "f_metal"}, tex={"-y": ((-(cx - 150) / (300 / 256)) % 256, ((z + 150) / (150 / 128)) % 128,
                                                  300 / 256, 150 / 128)})
    entity("light", cx, FEST_Y + 700, z + 60, light="500", _color="1 0.55 0.2")
    # fireworks: three launch sites behind the festival ground, to the north east, where
    # the evening sky is darker than over the lake (the sun sets in the west); the cars
    # crossing the line see them ahead over the grandstands
    for fx in (200, 1500, 2800):
        y = FEST_Y + 2800
        entity("rally_fireworks", fx, y, ground(fx, y) + 8, height="2000", spread="900", rate="1.3",
               duration="16", size="1000")
    BOUNDS["festival"] = count

# ---------------------------------------------------------------- shaders, textures

LAYER_TEX = (("grass", "textures/q3r_dirt_grass/grass07.tga", 320),
             ("gravel", "textures/q3r_dirt_grass/stones01.tga", 160),
             ("asphalt", "textures/q3r_road/asph02.jpg", 256),
             ("rock", "textures/q3r_dirt_grass/rock03.tga", 288),
             ("cliff", "textures/q3r_dirt_grass/redrock03.tga", 384),
             ("sand", "textures/dip_valley/sand.jpg", 256),
             ("forest", "textures/q3r_dirt_grass/grass07.tga", 256))
PARENTS = (("grass", "surfaceparm SURF_GRASS", 0), ("gravel", "surfaceparm SURF_GRAVEL", 1),
           ("asphalt", "surfaceparm SURF_ASPHALT", 2), ("rock", None, 3), ("sand", "surfaceparm SURF_SAND", 5))
TINT = {"asphalt": "\t\trgbGen const ( 0.60 0.60 0.62 )", "rock": "\t\trgbGen const ( 0.92 0.88 0.80 )",
        "cliff": "\t\trgbGen const ( 0.95 0.78 0.62 )", "forest": "\t\trgbGen const ( 0.62 0.66 0.46 )"}
SHADERS = ShaderKit(TEX, LAYER_TEX, TINT)
lit, glow, tail, tinted, stage = SHADERS.lit, SHADERS.glow, SHADERS.tail, SHADERS.tinted, SHADERS.stage


def write_shader():
    T = f"textures/{TEX}"
    out = [f"// {TITLE} - the birthday circuit for Q3Rally's 25th, at sunset.",
           "// Written by tools/maptools/make_25years.py. Compile with -custinfoparms.", ""]
    out += [f"{T}sky", "{", "\tqer_editorimage env/q3r_riviera/sunset_ft.tga", "\tsurfaceparm noimpact",
            "\tsurfaceparm nolightmap", "\tsurfaceparm sky", "\tq3map_globaltexture",
            "\tq3map_sun 1 0.64 0.40 170 250 10", "\tq3map_skylight 135 4",
            "\tq3gl2_sun 1 0.64 0.40 120 250 10 0.6", "\tskyparms env/q3r_riviera/sunset - -",
            "\tq3r_haze 0.62 0.48 0.44 9000\t// Q3Rally: warm evening haze", "}", ""]
    out += [f"{T}water", "{", "\tqer_editorimage textures/q3r_liquids/water.tga", "\tqer_trans 0.35",
            "\tsurfaceparm nonsolid", "\tsurfaceparm trans", "\tsurfaceparm nomarks", "\tsurfaceparm nolightmap",
            "\tq3map_globaltexture", "\tcull disable",
            "\tq3r_water textures/q3r_liquids/water_normal.tga 320 0.02 0.018", "\tq3r_waterColor 0.05 0.14 0.18 0.75",
            "\tq3r_waterFresnel 0.10 4", "\tq3r_waterSpecular 1.0",
            "\t{", "\t\tmap textures/q3r_liquids/water.tga", "\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA",
            "\t\trgbGen const ( 0.12 0.26 0.32 )", "\t\talphaGen const 0.82", "\t\ttcMod scale 0.25 0.25",
            "\t\ttcMod scroll 0.006 0.009", "\t}", "\t{", "\t\tmap textures/q3r_liquids/water.tga",
            "\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA", "\t\trgbGen const ( 0.95 0.62 0.42 )",
            "\t\talphaGen const 0.14", "\t\ttcMod scale 0.33 0.33", "\t\ttcMod scroll -0.005 0.007", "\t}", "}", ""]
    out += lit("metal", "textures/base_trim/tin.jpg", ("\tsurfaceparm SURF_METAL",))
    out += lit("rail", "textures/q3r_metals/plate01.tga", ("\tsurfaceparm SURF_METAL",))
    out += tinted("railpost", "textures/base_trim/tin.jpg", (0.6, 0.6, 0.62), ("\tsurfaceparm SURF_METAL",))
    out += tinted("concrete", "textures/q3r_road/concrete2.jpg", (0.88, 0.86, 0.82), ("\tq3map_lightmapSampleSize 24",))
    out += tinted("damface", "textures/q3r_road/concrete2.jpg", (0.80, 0.78, 0.74), ("\tq3map_lightmapSampleSize 32",))
    out += tinted("parapet", "textures/q3r_road/concrete2.jpg", (0.95, 0.93, 0.88), ("\tsurfaceparm trans",))
    out += [f"{T}deck", "{", "\tqer_editorimage textures/q3r_road/asph02.jpg", "\tq3map_nonplanar",
            "\tq3map_lightmapMergable", "\tq3map_lightmapSampleOffset 4",
            "\tq3map_shadeAngle 30", "\tsurfaceparm SURF_ASPHALT", "\t{", "\t\tmap textures/q3r_road/asph02.jpg",
            "\t\ttcGen vector ( 0.0039063 0 0 ) ( 0 0.0039063 0 )", TINT["asphalt"], "\t}"] + tail() + ["}", ""]
    out += tinted("tunnelwall", "textures/q3r_building/concrete02.jpg", (0.85, 0.82, 0.78),
                  ("\tq3map_lightmapSampleSize 24",))
    out += tinted("portal", "textures/q3r_dirt_grass/rock03.tga", (0.9, 0.84, 0.74))
    out += tinted("portalframe", f"{T}concrete.jpg", (0.82, 0.8, 0.76))
    # the hill over the tunnel and the rock round the portals: the forest and rock
    # layers of the ground, as plain shaders (not from the index map)
    out += tinted("capgrass", "textures/q3r_dirt_grass/grass07.tga", (0.62, 0.66, 0.46), ("\tq3map_shadeAngle 120",
                                                                                        "\tsurfaceparm SURF_GRASS"))
    out += tinted("caprock", "textures/q3r_dirt_grass/rock03.tga", (0.92, 0.88, 0.80), ("\tq3map_shadeAngle 70",))
    out += [f"{T}rockmass", "{", "\tqer_editorimage textures/q3r_dirt_grass/rock03.tga", "\tq3map_shadeAngle 70",
            "\tq3map_lightmapSampleSize 32", "\t{", "\t\tmap textures/q3r_dirt_grass/rock03.tga",
            "\t\ttcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )", TINT["rock"], "\t}"] + tail() + ["}", ""]
    out += glow("tunnellamp", (1.0, 0.85, 0.6), 400)
    # stage 1 city: plain blocks with windows; the facades come in stage 2
    for k, (img, rgb) in enumerate((("stuccowin01", (0.92, 0.88, 0.80)), ("stuccowin03", (0.85, 0.80, 0.72)),
                                    ("stuccowin04", (0.80, 0.82, 0.86)), ("stuccowin01", (0.78, 0.70, 0.62)))):
        out += tinted("bldg" + "abcd"[k], f"textures/q3r_building/{img}.jpg", rgb)
    out += tinted("roofflat", "textures/q3r_road/concrete2.jpg", (0.55, 0.55, 0.56))
    # stage 3 city: photo facades (ambientCG, CC0), own shop fronts, paving
    for kind in FACADES.values():
        for fac, _ in kind:
            if f"{T}{fac}\n" not in "\n".join(out) + "\n":
                out += lit(fac, f"{T}{fac}.jpg", ("\tq3map_lightmapSampleSize 32",))
    # ground floor units (make_25years_models.py): shops and entrances are lit inside
    units = [f"unit_shop_{k}" for k in range(16)] + [f"unit_lobby_{k}" for k in range(3)]
    plain = [f"unit_shutter_{k}" for k in range(3)] + [f"unit_wall_{k}" for k in range(2)] + ["unit_garage"]
    for name in units:
        out += [f"{T}{name}", "{", f"\tqer_editorimage {T}{name}.jpg", "\tsurfaceparm nonsolid",
                "\tq3map_lightmapSampleSize 16", "\t{", f"\t\tmap {T}{name}.jpg", "\t\trgbGen identity", "\t}",
                "\t{", "\t\tmap $lightmap", "\t\tblendFunc GL_DST_COLOR GL_ZERO", "\t\trgbGen identity", "\t}",
                "\t{", f"\t\tmap {T}{name}.jpg", "\t\tblendFunc GL_ONE GL_ONE",
                "\t\trgbGen const ( 0.22 0.17 0.11 )\t// lit inside", "\t}", "}", ""]
    for name in plain + ["awning_red", "awning_green", "awning_blue", "charger"]:
        out += lit(name, f"{T}{name}.jpg", ("\tsurfaceparm nonsolid", "\tq3map_lightmapSampleSize 16"))
    out += tinted("chargerside", f"{T}concrete.jpg", (0.95, 0.95, 0.94), ("\tsurfaceparm nonsolid",))
    out += tinted("binbody", "textures/base_trim/tin.jpg", (0.22, 0.42, 0.26), ("\tsurfaceparm nonsolid",))
    out += tinted("binlid", "textures/base_trim/tin.jpg", (0.12, 0.12, 0.13), ("\tsurfaceparm nonsolid",))
    out += lit("cornice", f"{T}concrete.jpg", ("\tsurfaceparm nonsolid", "\tq3map_lightmapSampleSize 24"))
    out += lit("roof", f"{T}roof.jpg", ("\tq3map_lightmapSampleSize 48",))
    out += tinted("sidewalk", f"{T}sidewalk.jpg", (0.70, 0.68, 0.66), ("\tsurfaceparm nonsolid",
                                                                     "\tq3map_lightmapSampleSize 16"))
    out += tinted("kerb", f"{T}concrete.jpg", (0.9, 0.9, 0.88), ("\tsurfaceparm nonsolid",))
    out += lit("metal_nonsolid", "textures/base_trim/tin.jpg", ("\tsurfaceparm nonsolid",))
    out += glow("lamphead", (1.0, 0.82, 0.55), 600)
    # stage 4 festival ground: all non solid (behind the walls, no car gets there)
    out += tinted("f_concrete", f"{T}concrete.jpg", (0.86, 0.85, 0.82), ("\tsurfaceparm nonsolid",))
    out += tinted("f_seatfront", f"{T}concrete.jpg", (0.55, 0.56, 0.60), ("\tsurfaceparm nonsolid",))
    out += lit("f_crowdtop", "textures/q3r_people/crowd01.jpg", ("\tsurfaceparm nonsolid", "\tq3map_lightmapSampleSize 32"))
    for k in range(1, 5):
        image = f"textures/q3r_people/peeprow0{k}.tga"
        out += [f"{T}f_crowdrow{k}", "{", f"\tqer_editorimage {image}", "\tsurfaceparm nonsolid",
                "\tsurfaceparm trans", "\tsurfaceparm nomarks", "\tsurfaceparm alphashadow", "\tcull none",
                "\t{", f"\t\tmap {image}", "\t\talphaFunc GE128", "\t\tdepthWrite", "\t\trgbGen vertex", "\t}", "}", ""]
    out += tinted("f_roof", "textures/base_trim/tin.jpg", (0.75, 0.76, 0.80), ("\tsurfaceparm nonsolid",))
    out += lit("f_metal", "textures/base_trim/tin.jpg", ("\tsurfaceparm nonsolid",))
    out += [f"{T}f_banner", "{", f"\tqer_editorimage {T}banner_sf.jpg", "\tsurfaceparm nonsolid",
            "\tsurfaceparm nolightmap", "\t{", f"\t\tmap {T}banner_sf.jpg", "\t\trgbGen const ( 0.9 0.86 0.8 )",
            "\t}", "}", ""]
    for c in ("red", "blue", "green", "yellow"):
        out += lit(f"f_tent_{c}", f"{T}tent_{c}.jpg", ("\tsurfaceparm nonsolid",))
    for c in FLAG_COLOURS:
        out += [f"{T}f_flag_{c}", "{", f"\tqer_editorimage {T}flag_{c}.jpg", "\tsurfaceparm nonsolid",
                "\tsurfaceparm nolightmap", "\tcull disable", "\tdeformVertexes wave 40 sin 0 3 0 0.9",
                "\t{", f"\t\tmap {T}flag_{c}.jpg", "\t\trgbGen const ( 0.85 0.8 0.75 )", "\t}", "}", ""]
    out += [f"{T}f_sign25", "{", f"\tqer_editorimage {T}sign25.jpg", "\tsurfaceparm nonsolid",
            "\tsurfaceparm nolightmap", "\tq3map_surfacelight 300", "\tq3map_lightRGB 1 0.55 0.2",
            "\t{", f"\t\tmap {T}sign25.jpg", "\t\trgbGen identity", "\t}", "}", ""]
    out += [f"{T}nonsolidcaulk", "{", "\tqer_editorimage textures/common/caulk.tga", "\tsurfaceparm nodraw",
            "\tsurfaceparm nonsolid", "\tsurfaceparm nolightmap", "\tsurfaceparm nomarks", "}", ""]
    out += lit("checker", f"{T}checker.jpg")
    out += lit("banner_sf", f"{T}banner_sf.jpg")
    out += [f"{T}boundary", "{", "\tqer_editorimage textures/base_floor/concrete.jpg", "\tqer_trans 0.15",
            "\t// invisible but SOLID; trans lets light through",
            "\tsurfaceparm nodraw", "\tsurfaceparm nolightmap", "\tsurfaceparm trans", "\tsurfaceparm nomarks",
            "\tsurfaceparm noimpact", "\tsurfaceparm detail", "}", ""]
    out += ["// ground: t_* parents on the brush sides (collision, friction); q3map2 draws",
            f"// ter_<layer> / ter_<a>to<b> from maps/{NAME}_index.pcx. Layers: " +
            ", ".join(f"{i} {n}" for i, (n, _, _) in enumerate(LAYER_TEX)), ""]
    for name, parm, layer in PARENTS:
        out += [f"{T}t_{name}", "{", f"\tqer_editorimage {LAYER_TEX[layer][1]}", "\tq3map_indexed",
                "\tq3map_shadeAngle 120", "\tq3map_nonplanar"] + ([f"\t{parm}"] if parm else []) + ["}", ""]
    for i in range(len(LAYER_TEX)):
        out += [f"{T}ter_{i}", "{", f"\tqer_editorimage {LAYER_TEX[i][1]}", "\tq3map_shadeAngle 120",
                "\tq3map_lightmapSampleSize 24",
                "\tq3map_nonplanar"] + stage(i, False) + tail() + ["}", ""]
    for i, j in combinations(range(len(LAYER_TEX)), 2):
        out += [f"{T}ter_{i}to{j}", "{", f"\tqer_editorimage {LAYER_TEX[i][1]}", "\tq3map_shadeAngle 120",
                "\tq3map_lightmapSampleSize 24",
                "\tq3map_nonplanar"] + stage(i, False) + stage(j, True) + tail() + ["}", ""]
    out += model_shaders()
    (ROOT / "baseq3r" / "scripts" / f"{NAME}.shader").write_text("\n".join(out), encoding="utf-8")


def write_textures():
    """The macro texture the ShaderKit stages use, the chequered line and the
    start/finish banner."""
    from PIL import Image, ImageDraw, ImageFont
    out = ROOT / "baseq3r" / "textures" / "q3r_25years"
    out.mkdir(parents=True, exist_ok=True)
    src = ROOT / "baseq3r" / "textures" / "q3r_riviera" / "macro.jpg"
    Image.open(src).save(out / "macro.jpg", quality=92)
    im = Image.new("RGB", (256, 256), (245, 245, 240))
    d = ImageDraw.Draw(im)
    for a in range(8):
        for b in range(8):
            if (a + b) % 2:
                d.rectangle([a * 32, b * 32, a * 32 + 31, b * 32 + 31], fill=(20, 20, 22))
    im.save(out / "checker.jpg", quality=92)
    im = Image.new("RGB", (1024, 128), (18, 18, 22))
    d = ImageDraw.Draw(im)
    for k in range(0, 1024, 32):
        for r in (0, 1):
            if (k // 32 + r) % 2 == 0:
                d.rectangle([k, r * 12, k + 31, r * 12 + 11], fill=(240, 240, 235))
                d.rectangle([k, 104 + r * 12, k + 31, 104 + r * 12 + 11], fill=(240, 240, 235))
    text = "25 YEARS OF Q3RALLY  ·  2002 – 2027"
    size = 72
    try:
        while ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", size).getlength(text) > 940:
            size -= 2
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", size)
    except OSError:
        f = ImageFont.load_default()
    d.text((512, 66), text, font=f, fill=(255, 112, 32), anchor="mm")
    im.save(out / "banner_sf.jpg", quality=92)
    # stage 4: tent stripes, flags, the big 25 (the crowd uses the Q3Rally people textures)
    for c, rgb in (("red", (200, 30, 30)), ("blue", (30, 70, 190)), ("green", (30, 150, 60)), ("yellow", (240, 190, 20))):
        im = Image.new("RGB", (256, 256), (240, 238, 230))
        d = ImageDraw.Draw(im)
        for k in range(0, 256, 64):
            d.rectangle([k, 0, k + 31, 256], fill=rgb)
        im.save(out / f"tent_{c}.jpg", quality=90)
    try:
        f25 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", 96)
        fsmall = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf", 64)
    except OSError:
        f25 = fsmall = ImageFont.load_default()
    for c, rgb in (("blue", (12, 46, 200)), ("red", (200, 10, 12)), ("green", (22, 168, 40)), ("yellow", (250, 188, 6))):
        im = Image.new("RGB", (256, 128), rgb)
        d = ImageDraw.Draw(im)
        d.text((128, 64), "25", font=fsmall, fill=(255, 255, 255), anchor="mm")
        im.save(out / f"flag_{c}.jpg", quality=90)
    im = Image.new("RGB", (256, 128), (16, 12, 10))
    d = ImageDraw.Draw(im)
    d.text((128, 66), "25", font=f25, fill=(255, 140, 40), anchor="mm")
    im.save(out / "sign25.jpg", quality=92)
    # boulders: the terrain's rock textures, tinted (vertex light on the models is brighter
    # than the lightmapped walls)
    import numpy as np
    for name, srcp, tint in (("rock_red", "q3r_dirt_grass/redrock03.tga", (0.86, 0.52, 0.36)),
                             ("rock_grey", "q3r_dirt_grass/rock03.tga", (0.66, 0.64, 0.60))):
        a = np.asarray(Image.open(ROOT / "baseq3r" / "textures" / srcp).convert("RGB")).astype(np.float32)
        Image.fromarray(np.clip(a * np.array(tint), 0, 255).astype(np.uint8)).save(out / f"{name}.jpg", quality=90)


# ---------------------------------------------------------------- checks and output

def validate():
    n = len(PATH)
    grades = [abs(ZTAB[(i + 1) % n] - ZTAB[i]) / SAMPLE for i in range(n)]
    assert max(grades) < 0.2, max(grades)
    worst = max(abs(ground(*PATH[i]) - road_z(S[i])) for i in range(0, n, 3) if i not in BRIDGE and i not in DAM)
    close = 1e9
    for i in range(0, n, 3):
        for j in nearby(*PATH[i], 1600):
            if cdist(j, i) * SAMPLE > 3000:
                close = min(close, math.dist(PATH[i], PATH[j]) - half_width(S[i]) - half_width(S[j]))
    assert close > 450, ("legs too close", close)
    starts = [e for e in ENTITIES if e["classname"] in ("info_player_start", "info_player_deathmatch")]
    for e in starts:
        x, y, z = map(float, e["origin"].split())
        assert z - 26 > max(ground(x + dx, y + dy) for dx in (-50, 50) for dy in (-50, 50)), e
    v = speed_profile()
    t = sum(SAMPLE / max(30.0, (v[i] + v[(i + 1) % n]) / 2) for i in range(n))
    return {"map": NAME, "lap_length": round(length()), "lap_length_m": round(length() / U),
            "estimated_lap_s": round(t, 1), "max_grade_pct": round(100 * max(grades), 1),
            "min_turn_radius": round(1 / max(abs(k) for k in KAPPA)),
            "road_mesh_error": round(worst, 2), "closest_legs_gap": round(close),
            "sections": {k: [round(S[a]), round(S[b])] for k, (a, b) in SECTIONS.items()},
            "terrain_triangles": len(TRIS),
            "leaves": {s: sum(1 for leaf in LEAVES if leaf[2] == s) for s in (64, 128, 256, 512)},
            "brushes": len(BRUSHES) + sum(len(g) for g in GROUPS.values()), "checkpoints": CHECKPOINTS,
            "city_houses": BOUNDS.get("city_houses"), "city_facades": BOUNDS.get("city_facades"),
            "dam": BOUNDS.get("dam"), "festival": BOUNDS.get("festival"), "fuel": BOUNDS.get("fuel"), "pickups": BOUNDS.get("pickups"),
            "tunnel_cap": BOUNDS.get("tunnel_cap"), "tunnel_cap_trees": BOUNDS.get("tunnel_cap_trees"),
            "forest": BOUNDS.get("forest"), "rocks": BOUNDS.get("rocks")}


def overview(report):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    scale = max(x1 - x0, y1 - y0) / 1600
    w, h = int((x1 - x0) / scale), int((y1 - y0) / scale)
    im = Image.new("RGB", (w, h))
    pix = im.load()
    colors = {L_GRASS: (120, 140, 70), L_GRAVEL: (150, 148, 140), L_ASPHALT: (50, 52, 58),
              L_ROCK: (170, 160, 150), L_SANDSTONE: (190, 110, 70), L_SAND: (215, 180, 130),
              L_FOREST: (60, 95, 50)}
    zmax = max(GRID.values())
    lake_n = P(0, 90)[1]
    dam_n = P(0, 948)[1]
    for v in range(h):
        y = y1 - v * scale
        gy = y0 + round((y - y0) / STEP) * STEP
        for u in range(w):
            x = x0 + u * scale
            gx = x0 + round((x - x0) / STEP) * STEP
            z = GRID.get((gx, gy), 0)
            if (z < LAKE_Z and y < lake_n) or (z < RES_Z and y > dam_n and inside(x, y, RESERVOIR)):
                pix[u, v] = (50, 100, 140)
                continue
            zx = GRID.get((gx + STEP, gy), z)
            shade = 0.6 + 0.4 * z / zmax - (zx - z) / STEP * 0.2
            c = colors[MAT.get((gx, gy), L_GRASS)]
            pix[u, v] = tuple(max(0, min(255, int(k * shade))) for k in c)
    d = ImageDraw.Draw(im)
    for lo, hi in SOLIDS:
        pass
    for e in ENTITIES:
        x, y, _ = map(float, e["origin"].split())
        u, vv = (x - x0) / scale, (y1 - y) / scale
        if e["classname"] == "info_notnull":
            d.ellipse((u - 6, vv - 6, u + 6, vv + 6), outline=(255, 255, 255), width=2)
    out = ROOT / "docs" / "maps" / "25years"
    out.mkdir(parents=True, exist_ok=True)
    im.save(out / "25years_layout.png")
    (out / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def write_map():
    fields = {"classname": "worldspawn", "message": TITLE, "_ambient": "20", "_minlight": "14",
              "gridsize": "128 128 256", "_blocksize": "2048 2048 8192"}
    text = [f"// Generated by tools/maptools/make_25years.py. Q3 brush format.",
            f"// The terrain func_groups use maps/{NAME}_index.pcx at compile time.", "{"]
    text += [f'"{k}" "{v}"' for k, v in fields.items()]
    text += BRUSHES
    text.append("}")
    x0, x1, y0, y1 = BOUNDS["x0"], BOUNDS["x1"], BOUNDS["y0"], BOUNDS["y1"]
    for group in ("grass", "gravel", "asphalt", "rock", "sand"):
        if group not in GROUPS:
            continue
        keys = {"classname": "func_group", "_terrain": f"25 years ground, {group} friction",
                "_indexmap": f"maps/{NAME}_index.pcx", "_layers": str(len(LAYER_TEX)),
                "_shader": TEX + "ter", "min": f"{x0} {y0} {FLOOR}", "max": f"{x1} {y1} 4096"}
        text.append("{\n" + "\n".join(f'"{k}" "{v}"' for k, v in keys.items()))
        text += GROUPS[group]
        text.append("}")
    text += TRIGGERS
    for ent in ENTITIES:
        text.append("{\n" + "\n".join(f'"{k}" "{v}"' for k, v in ent.items()) + "\n}")
    target = ROOT / "baseq3r" / "maps" / f"{NAME}.map"
    target.write_text("\n".join(text) + "\n", encoding="ascii")
    arena = ROOT / "baseq3r" / "scripts" / f"{NAME}.arena"
    arena.write_text(
        '{\n'
        f'\tmap "{NAME}"\n'
        f'\tlongname "{TITLE}"\n'
        '\tauthor "Q3Rally Team"\n'
        '\ttype "q3r_racing q3r_team_racing q3r_racing_dm q3r_team_racing_dm q3r_elimination"\n'
        '\tbots "Paul Josh Alexandra Samuel Chloe Zack Emma"\n'
        '\tstarts "8"\n'
        '\tlaps "3"\n'
        f'\tcheckpoints "{len(CHECKPOINTS)}"\n'
        '\tobserverspots "6"\n'
        '\tweapons "RL,SG,PG,GL,FT"\n'
        '\tpowerups "Turbo & Mines"\n'
        '\tteams "2"\n'
        '\tbotsupport "Ok"\n'
        '}\n', encoding="ascii")
    return target


def main():
    build_path()
    hash_path()
    sections()
    build_profile()
    find_ramp()
    build_terrain()
    find_dropside()
    course()
    gantry(idx(-6), "banner_sf")
    guard_rails()
    ramp_walls()
    tunnel()
    dam()
    bridge()
    city_blocks()
    corridor()
    forest()
    rocks()
    water()
    misc_entities()
    fuel()
    pickups()
    festival()
    shell()
    report = validate()
    write_textures()
    write_shader()
    TERRAIN.index_map(ROOT / "baseq3r" / "maps" / f"{NAME}_index.pcx")
    target = write_map()
    RACE.write_bpd()
    RACE.write_route()
    overview(report)
    print(json.dumps({k: v for k, v in report.items() if k != "checkpoints"}, indent=2))
    print("checkpoints", len(CHECKPOINTS))
    print("Wrote", target)


if __name__ == "__main__":
    main()
