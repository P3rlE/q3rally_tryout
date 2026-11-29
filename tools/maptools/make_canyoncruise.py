#!/usr/bin/env python3
"""Generate q3r_sk1 "Canyon Cruise": the canyon with rocks instead of flat walls.

Rework of the original map (tools/maptools/src/q3r_sk1_orig.map). The track
stays as it was: the floor, the road, the checkpoints, the spawns, both track
lengths, the props (start gate, the water ditch with its two kickers, the
wooden barriers, the foot bridge) and the rain. What changes:

- The old walls were flat vertical slabs with a wood-like texture. The tall
  ones stay as invisible clip, so the track drives exactly as before; the low
  wooden blocks and barriers on the road stay as they were. Behind the clip
  the canyon is now jagged angular rock, 560 to 980 high: along each ring of
  the old wall line a mesh of rows (foot to rim) by columns, every vertex
  set back by its own amount, two rows stepping back as ledges, fissures
  cut in, the cap running back to the plateau. Each triangle of the mesh is
  one thin solid prism (front textured, the rest caulk), neighbours share
  their vertices, so q3map2 merges them into few surfaces. Below the clip
  lid (291) no rock comes in front of the old wall line; it leans out only
  above it, where no car gets. In stretches the foot stands back with scree
  in front of it.
- The map grows as backdrop: a plateau behind the rim, the two inner blocks
  as stepped mesas, buttes all round in the rain haze. Nothing new to drive.
- Highlights: a rock overhang over the start grid; the narrow passage after
  the start as a slot canyon (walls lean in); a rock needle on the
  roundabout island; the foot bridge over a gorge between two rock noses; a
  natural arch over the long top straight; scree cones in the corners of
  the top right loop; a waterfall feeding the water ditch; boulders and
  more cacti in the long valley (the second track length).

Writes the .map, the rock textures (textures/q3r_canyoncruise/, generated
here), scripts/q3r_canyoncruise.shader and docs/maps/canyoncruise/ (overview
and validation).
Run with Python 3 + numpy + scipy + shapely + Pillow.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mapparse import Brush, load  # noqa: E402

NAME = "q3r_sk1"
SRC = ROOT / "tools" / "maptools" / "src" / "q3r_sk1_orig.map"
DOCS = ROOT / "docs" / "maps" / "canyoncruise"
DETAIL = 134217728
SEED = 1729

SAFE_Z = 300.0            # the clip lid starts at 291: above this no car gets
WORLD = (-7424, -3968, 5888, 6272)           # the new sky box (x0, y0, x1, y1), on a 512 grid
SKY_Z = (-520.0, 3200.0)
FLOOR = -300.0            # bottom of the height field prisms
GORGE_Z = -380.0          # floor of the gorge under the foot bridge

TEX = "q3r_canyoncruise/"
ROCK, WET, LEDGE, CAULK, CLIP = TEX + "rock", TEX + "rock_wet", TEX + "ledge", "common/caulk", "common/clip"
ROCK_FAR, LEDGE_FAR = TEX + "rock_far", TEX + "ledge_far"   # the backdrop: coarser lightmaps
TEXDIR = ROOT / "baseq3r" / "textures" / "q3r_canyoncruise"
SHADER = ROOT / "baseq3r" / "scripts" / "q3r_canyoncruise.shader"
WATERFALL = TEX + "waterfall"          # q3r_liquids/q3r_waterfall, dimmed for the stormy light

# the zones of the highlights (x0, y0, x1, y1)
SLOT = (-2640.0, 2300.0, -1900.0, 3330.0)       # after the start: the walls lean in
TOPRIGHT = (2100.0, 2050.0, 3550.0, 3750.0)     # the loop: scree cones in the corners
VALLEY = (-5100.0, -1180.0, -4380.0, 2950.0)    # the long valley (track length 1)
FALLS_X = (-1468.0, -1284.0)                    # the waterfall over the ditch, on the south cliff
NEEDLE = (-1024.0, 2186.0)                      # the roundabout island
ARCH_X = 900.0                                  # the arch over the top straight
BRIDGE = box(262.0, 2236.0, 1364.0, 2604.0)     # the gorge under the foot bridge
OVERHANG_X = (-3560.0, -2700.0)                 # over the start grid
BRIDGE_VOL = (170.0, 2150.0, 1415.0, 2705.0, 96.0, 372.0)   # the covered foot bridge: no rock in it

BRUSHES: list[str] = []          # new world brushes (text)
NEW_SOLIDS: list[tuple] = []     # (name, hull points) of new solid brushes, for the checks
ENTITIES: list[dict] = []
REPORT: dict = {}


# ---------------------------------------------------------------- helpers

def num(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def h2(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, scale, seed):
    """Value noise in 0..1."""
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b = h2(ix, iy, seed), h2(ix + 1, iy, seed)
    c, d = h2(ix, iy + 1, seed), h2(ix + 1, iy + 1, seed)
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty


def inside(zone, x, y):
    return zone[0] <= x <= zone[2] and zone[1] <= y <= zone[3]


def rim(x, y):
    """Height of the canyon rim."""
    z = 560 + 300 * vnoise(x, y, 1100, 3) + 90 * vnoise(x, y, 380, 5)
    if inside(SLOT, x, y):
        z = 900 + 80 * vnoise(x, y, 300, 7)
    return z


# ---------------------------------------------------------------- brushes

def plane_points(n, d):
    """Three points of the plane n.x = d, wound so the normal faces out (q3 map format)."""
    n = np.asarray(n, float)
    p = n * d
    up = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    t1 = np.cross(up, n)
    t1 /= np.linalg.norm(t1)
    t2 = np.cross(n, t1)
    return p, p + t2 * 64, p + t1 * 64


def face_text(pts, tex, scale=0.5, detail=True):
    s = " ".join("( %s )" % " ".join(num(v) for v in q) for q in pts)
    return f"{s} {tex} 0 0 0 {num(scale)} {num(scale)} {DETAIL if detail else 0} 0 0"


def hull_brush(points, texfn, name=None, solid=True, detail=True, scale=0.75):
    """A convex brush from points; texfn(normal) -> texture."""
    P = np.round(np.asarray(points, float), 1)
    # points closer than 2 units make sliver faces: keep one of each such pair
    from scipy.spatial import cKDTree
    drop = {j for i, j in cKDTree(P).query_pairs(2.0)}
    P = P[[i for i in range(len(P)) if i not in drop]]
    try:
        h = ConvexHull(P)
    except Exception:
        return False
    planes = []
    for eq in h.equations:
        n, d = eq[:3], -eq[3]
        if any(np.allclose(n, q[0], atol=1e-4) and abs(d - q[1]) < 0.05 for q in planes):
            continue
        planes.append((n, d))
    if len(planes) < 4:
        return False
    faces = []
    for n, d in planes:
        a, b, c = plane_points(n, d)
        faces.append(face_text((a, b, c), texfn(n), scale=scale, detail=detail))
    BRUSHES.append("{\n" + "\n".join(faces) + "\n}")
    if solid and name:
        NEW_SOLIDS.append((name, P[h.vertices]))
    return True


def rock_tex(z0):
    def f(n):
        if n[2] > 0.6:
            return LEDGE
        return WET if z0 < 60 else ROCK
    return f


def box_brush(x0, y0, z0, x1, y1, z1, tex, detail=False):
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    hull_brush(pts, lambda n: tex, detail=detail, scale=0.5)


FREE_ZONE = None          # the canyon, a little smaller: what nothing solid may enter below SAFE_Z


def low_shape(P, zlo=-1.0):
    """The footprint of a convex point set between the floor (zlo) and SAFE_Z: what a car could meet."""
    P = np.asarray(P, float)
    pts = [tuple(p[:2]) for p in P if zlo <= p[2] < SAFE_Z]
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            a, b = P[i], P[j]
            for zc in (zlo, SAFE_Z):
                if (a[2] - zc) * (b[2] - zc) < 0:
                    t = (zc - a[2]) / (b[2] - a[2])
                    pts.append(tuple((a + (b - a) * t)[:2]))
    if not pts:
        return None
    return MultiPoint(pts).convex_hull


def intrudes(P):
    shape = low_shape(P)
    return shape is not None and FREE_ZONE is not None and shape.intersection(FREE_ZONE).area > 1.0


# ---------------------------------------------------------------- the old map

def split_brushes(entity_text):
    """The key values and the brush texts (patches whole) of one entity, by brace depth."""
    import re
    body = entity_text.strip()[1:-1]
    brushes, depth, start, rest = [], 0, None, []
    pos = 0
    for m in re.finditer(r"^[{}]\s*$", body, re.M):
        if m.group().strip() == "{":
            if depth == 0:
                start = m.start()
                rest.append(body[pos:start])
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                brushes.append(body[start:m.end()])
                pos = m.end()
    rest.append(body[pos:])
    kv = dict(re.findall(r'"([^"]*)" "([^"]*)"', "".join(rest)))
    return kv, brushes


def read_original():
    from mapparse import split_entities
    ents = [split_brushes(e) for e in split_entities(SRC.read_text(encoding="latin1"))]
    kv, brushes = ents[0]
    kept, floors, walls, clips = [], [], [], []
    # the upper parts of the old wooden walls (each wall is a stack of slabs)
    uppers = []
    for text in brushes:
        if "patchDef" in text:
            continue
        b = Brush(text)
        if b.mins is not None and "q3r_dirt_grass/dirt01road03" in b.textures and b.mins[2] >= 60:
            uppers.append(MultiPoint([tuple(v[:2]) for v in b.verts]).convex_hull)
    upper_union = unary_union([u for u in uppers if u.area > 1]).buffer(2)
    stats = {"walls_to_clip": 0, "sky_dropped": 0, "caps_dropped": 0}
    for text in brushes:
        if "patchDef" in text:
            kept.append(text.strip())
            pts = [tuple(map(float, q.split())) for q in
                   __import__("re").findall(r"\( (-?[\d.]+ -?[\d.]+ -?[\d.]+) -?[\d.e+-]+ -?[\d.e+-]+ \)", text)][1:]
            if len(pts) >= 3 and max(p[2] for p in pts) < 60:
                floors.append(MultiPoint([p[:2] for p in pts]).convex_hull)
            continue
        b = Brush(text)
        if b.mins is None:
            continue
        tex = set(b.textures)
        if any("sky" in t for t in tex):
            stats["sky_dropped"] += 1
            continue
        hull = MultiPoint([tuple(v[:2]) for v in b.verts]).convex_hull
        bridge = BRIDGE.buffer(120).contains(Point((b.mins[0] + b.maxs[0]) / 2, (b.mins[1] + b.maxs[1]) / 2))
        if "q3r_dirt_grass/dirt01road03" in tex and b.mins[2] >= 60:
            if bridge and b.maxs[2] < 360:
                kept.append(text.strip())          # the foot bridge
            else:
                stats["caps_dropped"] += 1         # caps on the old slabs
            continue
        if "q3r_dirt_grass/dirt01road03" in tex and b.maxs[2] > 60 and b.maxs[2] < 300 \
                and hull.intersection(upper_union).area < 0.3 * hull.area:
            kept.append(text.strip())              # a low wooden block or barrier on the road: stays as it was
            stats["obstacles_kept"] = stats.get("obstacles_kept", 0) + 1
            continue
        if "q3r_dirt_grass/dirt01road03" in tex and b.maxs[2] > 60:
            walls.append(hull)
            stats["walls_to_clip"] += 1
            kept.append(retexture(text, CLIP))
            continue
        if tex <= {CLIP, CAULK} and CLIP in tex:
            if b.mins[2] < 60 and hull.area > 50000:
                clips.append(hull)
        elif 0.5 < b.maxs[2] <= 60 and not tex <= {CAULK} and not any("checkpoint" in t for t in tex) and hull.area > 1:
            floors.append(hull)            # (the sub-floors at z 0 and below are not the canyon)
        kept.append(text.strip())
    others = ents[1:]
    REPORT["original"] = stats
    return kv, kept, others, floors, walls, clips


def retexture(text, tex):
    import re
    out = []
    for line in text.strip().splitlines():
        m = re.match(r"^(\s*(?:\( [^)]* \) ){3})(\S+)(.*)$", line)
        out.append(m.group(1) + tex + m.group(3) if m else line)
    return "\n".join(out)


def canyon(floors, walls, clips):
    """The space the cars drive in: the floor less the old walls (their gaps closed)."""
    F = unary_union(floors).buffer(6, join_style=2).buffer(-6, join_style=2)
    Wc = unary_union(walls).buffer(40, join_style=2).buffer(-40, join_style=2)
    free = F.difference(unary_union([Wc] + clips)).buffer(0)
    parts = getattr(free, "geoms", [free])
    main = [g for g in parts if g.contains(Point(-3000, 3330))][0]
    main = main.buffer(-1, join_style=2).buffer(1, join_style=2)
    if hasattr(main, "geoms"):
        main = max(main.geoms, key=lambda g: g.area)
    # tiny holes (sliver pillars) stay as they were: rock only where it fits
    main = Polygon(main.exterior, [r for r in main.interiors if Polygon(r).area > 6000])
    return orient(main, 1.0)


# ---------------------------------------------------------------- the cliffs

def ring_vertices(ring, rng):
    """The wall line, simplified, cut into pieces of 90..190."""
    line = LineString(ring.coords).simplify(5)
    c = list(line.coords)
    if c[0] != c[-1]:
        c.append(c[0])
    out = []
    for a, b in zip(c[:-1], c[1:]):
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b - a)
        if L < 1:
            continue
        out.append(a)
        n = max(1, int(round(L / 140)))
        cuts = sorted(rng.uniform(0.15, 0.85) if n > 1 else 0.5 for _ in range(n - 1))
        cuts = [(k + 0.5 + rng.uniform(-0.3, 0.3)) / n for k in range(n - 1)] if n > 1 else []
        for t in cuts:
            out.append(a + (b - a) * t)
    return out


def miters(V):
    """Per vertex: the miter vector into the rock (the right side of the travel direction)."""
    n = len(V)
    N = []
    for i in range(n):
        d = V[(i + 1) % n] - V[i]
        d = d / np.linalg.norm(d)
        N.append(np.array([d[1], -d[0]]))
    M = []
    for i in range(n):
        n1, n2 = N[i - 1], N[i]
        s = n1 + n2
        L2 = s @ s
        if L2 < 0.05:
            m = n2 * 2.2
        else:
            m = 2 * s / L2
            if np.linalg.norm(m) > 2.2:
                m = m / np.linalg.norm(m) * 2.2
        M.append(m)
    return N, M


def depth(p, m, avoid):
    """How deep rock may go from p along m before it meets open space again."""
    u = m / np.linalg.norm(m)
    ray = LineString([p + u * 4, p + u * 900])
    hit = ray.intersection(avoid)
    if hit.is_empty:
        return 420.0
    return max(10.0, min(420.0, Point(p).distance(hit) - 14))


ROW_F = (0.0, 0.11, 0.23, 0.36, 0.37, 0.50, 0.63, 0.70, 0.71, 0.84, 1.0)   # rows of the cliff mesh, 0 foot, 1 top
LEDGE_ROWS = (4, 8)                       # rows that sit just above the one below and stand back: the ledges


def in_bridge(P, pad=0.0):
    P = np.asarray(P, float)
    x0, y0, x1, y1, z0, z1 = BRIDGE_VOL
    mn, mx = P.min(0), P.max(0)
    return mn[0] < x1 + pad and mx[0] > x0 - pad and mn[1] < y1 + pad and mx[1] > y0 - pad \
        and mn[2] < z1 + pad and mx[2] > z0 - pad


def prism(tri, ext, front_tex):
    """One front triangle of the cliff mesh, made solid by pushing it back by the vectors ext (per vertex).
    The planes go through the exact (whole-unit) vertices, so neighbours share their edges; the front gets
    front_tex, everything else caulk."""
    P = [np.round(np.asarray(p, float)) for p in tri]
    B = [np.round(P[k] + ext[k]) for k in range(3)]
    if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 2:
        return False
    allp = np.array(P + B)
    if in_bridge(allp):
        return False
    hidden = front_tex if in_bridge(allp, 64) else CAULK    # by the bridge the cut shows its sides
    c = allp.mean(0)
    faces = [((P[0], P[1], P[2]), front_tex), ((B[0], B[1], B[2]), hidden)]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        faces.append(((P[a], P[b], B[a]), hidden))
    out = []
    for (p1, p2, p3), tex in faces:
        nrm = np.cross(p2 - p1, p3 - p1)
        if np.linalg.norm(nrm) < 1e-2:
            return False
        # (p2-p1)x(p3-p1) must point into the brush
        if nrm @ (c - (p1 + p2 + p3) / 3) < 0:
            p2, p3 = p3, p2
        out.append(face_text((p1, p2, p3), tex, scale=0.75))
    BRUSHES.append("{\n" + "\n".join(out) + "\n}")
    NEW_SOLIDS.append(("cliff", allp))
    return True


def cliff_tex(n, z):
    if n[2] > 0.6:
        return LEDGE
    if n[2] < -0.6:
        return ROCK
    return WET if z < 60 else ROCK


def cliff_ring(V, open_space, bottom, rng, tag):
    """One ring of the wall line as a jagged rock face: a mesh of rows (foot to rim) by columns
    (the ring's vertices), each vertex set back from the wall line by its own amount. Neighbouring
    triangles share their vertices, so q3map2 merges them into few surfaces; flat shading keeps the
    facets sharp. Two rows step back as ledges; fissures cut in; up high the face may lean out."""
    N, M = miters(V)
    n = len(V)
    D = [depth(V[i], M[i], open_space) for i in range(n)]
    U = [m / np.linalg.norm(m) for m in M]
    canyon = tag == "canyon"
    # runs of scree (the foot stands back), fissures, the waterfall
    scree_o = [0.0] * n
    i = 0
    while i < n:
        run = rng.randint(2, 6)
        x, y = V[i]
        p = 0.85 if canyon and (inside(VALLEY, x, y) or inside(TOPRIGHT, x, y)) else (0.3 if canyon else 0.0)
        if rng.random() < p:
            big = inside(VALLEY, x, y)
            for k in range(i, min(n, i + run)):
                if D[k] > 160:
                    scree_o[k] = rng.uniform(46, 120 if big else 90)
        i += run
    fissure = [rng.random() < 0.12 for _ in range(n)]
    falls = [canyon and FALLS_X[0] - 40 <= V[k][0] <= FALLS_X[1] + 40 and -1260 <= V[k][1] <= -980 for k in range(n)]
    R = len(ROW_F)
    Z = np.zeros((n, R + 1))
    O = np.zeros((n, R + 1))
    for k in range(n):
        x, y = V[k]
        top = rim(x, y) + rng.uniform(-45, 45) + 40 * vnoise(x, y, 260, 31)
        if not canyon and FREE_ZONE is not None and FREE_ZONE.buffer(48).contains(Point(x, y)):
            top = -10.0                              # the gorge under the road: stop below the floor
        slot = canyon and inside(SLOT, x, y)
        lim = max(0.0, min(D[k] - 70, D[k] * 0.5 - 6)) if D[k] < 420 else D[k] - 70
        o = scree_o[k] + rng.uniform(0, 8)
        z = bottom
        for r, f in enumerate(ROW_F):
            if r == 0:
                z = bottom
            elif r in LEDGE_ROWS:
                z = Z[k, r - 1] + rng.uniform(6, 16)
            else:
                z = bottom + (top - bottom) * f + rng.uniform(-18, 18) * (1 if r < R - 1 else 0.5)
                z = max(z, Z[k, r - 1] + 18)
            if r > 0:
                step = rng.uniform(-12, 30) + 10 * vnoise(x, y, 300, 37 + r)
                if r in LEDGE_ROWS:
                    step = rng.uniform(30, 85)
                if z > SAFE_Z + 40 and rng.random() < (0.5 if slot else 0.18):
                    step = -rng.uniform(16, 50)            # leans out, high up
                if slot and z > SAFE_Z + 60:
                    step -= rng.uniform(10, 30)
                o += step
            oo = o + (rng.uniform(35, 80) if fissure[k] and 0 < r < R - 1 else 0.0)
            floor_o = 0.0 if z < SAFE_Z + 20 else (-80.0 if slot else -40.0)
            if D[k] < 220:
                floor_o = 0.0                        # thin ribs stay upright: no shards leaning out
            oo = min(max(oo, floor_o), lim)
            if falls[k] and r < R - 1:
                oo = 56.0
            Z[k, r], O[k, r] = z, oo
            o = min(o, lim)
        # the cap: back over the top to the plateau
        Z[k, R] = Z[k, R - 1] + rng.uniform(-8, 12)
        if D[k] < 220:
            O[k, R] = max(O[k, R - 1], lim)            # a thin rib: the cap stays inside it
        else:
            O[k, R] = min(O[k, R - 1] + rng.uniform(90, 200), max(lim + 50, O[k, R - 1] + 20))
    T = 56.0                                         # the thickness of the rock shell

    def vert(k, r):
        return np.array([*(V[k] + M[k] * O[k, r]), Z[k, r]])

    def ext(k, r, horiz):
        if horiz == "down":
            return np.array([0.0, 0.0, -T])
        if horiz == "up":
            return np.array([0.0, 0.0, T])
        room = max(6.0, min(T, (D[k] if D[k] < 420 else 1e9) - max(O[k, r], 0.0) - 8))
        return np.array([*(U[k] * room), 0.0])

    def triangles():
        for k in range(n):
            j = (k + 1) % n
            for r in range(R):
                q = [(k, r), (j, r), (j, r + 1), (k, r + 1)]
                P = [vert(*v) for v in q]
                if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]):
                    tris = ((0, 1, 2), (0, 2, 3))
                else:
                    tris = ((0, 1, 3), (1, 2, 3))
                for t in tris:
                    tri = [P[a] for a in t]
                    nn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                    if np.linalg.norm(nn) < 1e-3:
                        continue
                    nn /= np.linalg.norm(nn)
                    inward = np.array([*U[q[t[0]][0]], 0.0])
                    if nn @ inward > 0:
                        nn = -nn                     # nn: the face normal, out of the rock
                    mode = "down" if nn[2] > 0.55 else ("up" if nn[2] < -0.55 else "back")
                    E = [ext(*q[a], mode) for a in t]
                    yield [q[a] for a in t], tri, E, nn, r

    # nothing in front of the wall line below the lid: push the offending vertices back
    for _ in range(16):
        bad = set()
        for ids, tri, E, nn, r in triangles():
            if min(p[2] for p in tri) >= SAFE_Z:
                continue
            if intrudes(list(tri) + [tri[a] + E[a] for a in range(3)]):
                bad.update(ids)
        if not bad:
            break
        for k, r in bad:
            O[k, r] = 0.0 if abs(O[k, r]) < 6 else O[k, r] * 0.5   # back towards the wall line
    made = skipped = 0
    for ids, tri, E, nn, r in triangles():
        zmin = min(p[2] for p in tri)
        if zmin < SAFE_Z and intrudes(list(tri) + [tri[a] + E[a] for a in range(3)]):
            skipped += 1
            REPORT.setdefault("cliff_holes", []).append([round(v) for v in np.mean(tri, 0)])
            continue
        # one texture per row of quads, so the rows stay whole and merge into few surfaces
        tex = LEDGE if (r + 1 in LEDGE_ROWS or r == R - 1) else (WET if r == 0 else ROCK)
        if prism(tri, E, tex):
            made += 1
        else:
            skipped += 1
    REPORT["cliff_skipped"] = REPORT.get("cliff_skipped", 0) + skipped
    # the foot: scree in front of a face that stands back
    for k in range(n):
        j = (k + 1) % n
        o = min(scree_o[k], scree_o[j])
        if o > 0:
            scree(V[k], V[j], N[k], o, rng, big=canyon and (inside(VALLEY, *V[k]) or inside(TOPRIGHT, *V[k])))
    REPORT.setdefault("segments", {}).setdefault(tag, 0)
    REPORT["segments"][tag] += n
    REPORT["cliff_prisms"] = REPORT.get("cliff_prisms", 0) + made


def boulder(cx, cy, z0, r, height, rng, name="scree", solid=True):
    k = rng.randint(7, 11)
    pts = []
    for _ in range(k):
        ang = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.55, 1.0)
        zz = z0 + height * rng.uniform(0.0, 1.0) ** 0.8
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang), zz))
    pts.append((cx, cy, z0 + height))
    pts += [(cx + r * 0.6 * math.cos(t), cy + r * 0.6 * math.sin(t), z0 - 6) for t in (0.3, 2.4, 4.4)]
    if name in ("scree", "gorge rubble") and intrudes(pts):
        return False
    return hull_brush(pts, lambda n: LEDGE if n[2] > 0.75 else ROCK, name=name, solid=solid, scale=0.5)


def scree(a, b, n, setback, rng, big=False):
    """Stones between the wall line and a tier that stands back."""
    L = np.linalg.norm(b - a)
    t = (b - a) / L
    count = int(L / (38 if big else 55)) + 1
    for _ in range(count):
        r = rng.uniform(16, 52 if big else 34)
        off = rng.uniform(r * 0.8 + 4, max(r * 0.8 + 6, setback + r * 0.6))
        s = rng.uniform(r * 0.4, L - r * 0.4) if L > r else L / 2
        c = a + t * s + n * off
        hgt = rng.uniform(0.5, 1.1) * r * (1.4 if big else 1.0)
        boulder(c[0], c[1], -4, r, hgt, rng)


def cliffs(free, gorge):
    rng = random.Random(SEED)
    open_space = unary_union([free, gorge]).buffer(0)
    rings = [free.exterior] + list(free.interiors)
    for ring in rings:
        V = ring_vertices(ring, rng)
        if len(V) >= 3:
            cliff_ring(V, open_space, -24.0, rng, "canyon")
    g = orient(gorge, 1.0)
    V = ring_vertices(g.exterior, rng)
    cliff_ring(V, open_space, GORGE_Z - 20, rng, "gorge")
    # the gorge floor: rubble
    xs, ys = gorge.exterior.xy
    box_brush(min(xs) - 40, min(ys) - 40, GORGE_Z - 16, max(xs) + 40, max(ys) + 40, GORGE_Z, LEDGE, detail=True)
    for _ in range(26):
        p = Point(rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys)))
        if gorge.buffer(-30).contains(p):
            boulder(p.x, p.y, GORGE_Z - 4, rng.uniform(20, 60), rng.uniform(20, 70), rng, name="gorge rubble")


# ---------------------------------------------------------------- the plateau, the mesas, the buttes

BUTTES = [(-6400, 5200, 560, 1700), (-6600, 2000, 460, 1500), (-6500, -1800, 620, 1800), (-3500, 5600, 420, 1400),
          (300, 5700, 600, 1900), (3700, 5500, 460, 1600), (5000, 3600, 420, 1450), (5100, 600, 560, 1750),
          (4700, -2600, 620, 1800), (1000, -3200, 500, 1550), (-2600, -3200, 560, 1650), (-5200, -3300, 380, 1400)]


def terrain(free, gorge):
    """Prisms under a triangulated height field: 128 near the canyon, 256 and 512 further out."""
    x0, y0, x1, y1 = WORLD
    STEP = 128
    holes = [Polygon(r) for r in free.interiors]
    big_holes = [h for h in holes if h.area > 1e6]
    keepout = unary_union([free, gorge]).buffer(0)
    cache = {}

    def dist(x, y):
        k = (x, y)
        if k not in cache:
            cache[k] = keepout.exterior.distance(Point(x, y)) if not keepout.contains(Point(x, y)) else -1.0
            if hasattr(keepout, "geoms"):
                cache[k] = keepout.distance(Point(x, y))
            else:
                p = Point(x, y)
                cache[k] = -1.0 if keepout.contains(p) else keepout.distance(p)
        return cache[k]

    def height(x, y):
        p = Point(x, y)
        z = rim(x, y) - 40 + 40 * vnoise(x, y, 230, 11)
        for h in big_holes:
            if h.contains(p):
                din = h.exterior.distance(p)
                z += min(400.0, 100.0 * math.floor(din / 240.0)) + 18 * vnoise(x, y, 170, 13)
                return z
        dfar = free.distance(p)
        if dfar > 700:
            z = 620 + 80 * vnoise(x, y, 900, 17) + 30 * vnoise(x, y, 260, 19)
            z = max(z, rim(x, y) - 40 - (dfar - 700) * 0.1)
        for bx, by, r, top in BUTTES:
            d = math.hypot(x - bx, y - by) / (r * (0.85 + 0.3 * vnoise(x, y, 300, 23)))
            if d < 1.0:
                return top + 30 * vnoise(x, y, 150, 29)
            if d < 1.35:
                # two steps down the sides
                f = (d - 1.0) / 0.35
                step = math.floor(f * 3) / 3
                z = max(z, top - (top - z) * min(1.0, step * 1.2 + 0.15))
        return z

    G = {}
    for y in range(y0, y1 + 1, STEP):
        for x in range(x0, x1 + 1, STEP):
            G[x, y] = height(x, y)
    leaves = []
    for cy in range(y0, y1, 512):
        for cx in range(x0, x1, 512):
            if box(cx, cy, cx + 512, cy + 512).distance(keepout) > 2400:
                leaves.append((cx, cy, 512))
                continue
            for qy in (cy, cy + 256):
                for qx in (cx, cx + 256):
                    if box(qx, qy, qx + 256, qy + 256).distance(keepout) > 900:
                        leaves.append((qx, qy, 256))
                        continue
                    for fy in (qy, qy + 128):
                        for fx in (qx, qx + 128):
                            leaves.append((fx, fy, 128))
    # bigger cells straighten their edges so finer neighbours meet them without gaps
    for (lx, ly, size) in sorted(leaves, key=lambda c: -c[2]):
        for (ax, ay), (bx, by) in (((lx, ly), (lx + size, ly)), ((lx + size, ly), (lx + size, ly + size)),
                                   ((lx, ly + size), (lx + size, ly + size)), ((lx, ly), (lx, ly + size))):
            n = size // STEP
            for k in range(1, n):
                G[ax + (bx - ax) * k // n, ay + (by - ay) * k // n] = G[ax, ay] + (G[bx, by] - G[ax, ay]) * k / n
    kept_cells = [(lx, ly, size) for (lx, ly, size) in leaves
                  if box(lx, ly, lx + size, ly + size).distance(keepout) >= 120]   # nearer: the cliffs
    covered = unary_union([box(lx, ly, lx + size, ly + size) for (lx, ly, size) in kept_cells]).buffer(0.5)
    cells = 0
    for (lx, ly, size) in kept_cells:
        cell = box(lx, ly, lx + size, ly + size)
        a = (lx, ly, G[lx, ly]); b = (lx + size, ly, G[lx + size, ly])
        c = (lx + size, ly + size, G[lx + size, ly + size]); d = (lx, ly + size, G[lx, ly + size])
        tris = ((a, b, c), (a, c, d)) if abs(a[2] - c[2]) <= abs(b[2] - d[2]) else ((a, b, d), (b, c, d))
        far = cell.distance(keepout) > 1200
        top, side = (LEDGE_FAR, ROCK_FAR) if far else (LEDGE, ROCK)
        mx, my = lx + size / 2, ly + size / 2
        # a side shows only where no other cell stands next to it
        open_side = {(1, 0): not covered.contains(Point(lx + size + 4, my)),
                     (-1, 0): not covered.contains(Point(lx - 4, my)),
                     (0, 1): not covered.contains(Point(mx, ly + size + 4)),
                     (0, -1): not covered.contains(Point(mx, ly - 4))}

        def texfn(n, top=top, side=side, open_side=open_side):
            if n[2] > 0.5:
                return top
            if n[2] < -0.5:
                return CAULK
            key = (int(round(n[0])), int(round(n[1])))
            if abs(abs(n[0]) + abs(n[1]) - 1) < 1e-3 and key in open_side:
                return side if open_side[key] else CAULK
            return CAULK                             # the diagonal inside the cell
        for tri in tris:
            pts = [p for p in tri] + [(p[0], p[1], FLOOR) for p in tri]
            hull_brush(pts, texfn, name=None, scale=1.0)
        cells += 1
    REPORT["terrain_cells"] = cells


# ---------------------------------------------------------------- highlights

def start_overhang(free):
    """A slab over the north side of the start grid, its underside above the lid."""
    rng = random.Random(SEED + 1)
    x = OVERHANG_X[0]
    while x < OVERHANG_X[1]:
        w = rng.uniform(150, 230)
        x2 = min(OVERHANG_X[1], x + w)
        # the north face line here
        ln = LineString([((x + x2) / 2, 3300), ((x + x2) / 2, 3900)])
        cut = ln.intersection(free)
        yface = max(c[1] for g in getattr(cut, "geoms", [cut]) for c in g.coords) if not cut.is_empty else 3640
        reach = rng.uniform(150, 230)
        under = rng.uniform(318, 360)
        thick = rng.uniform(90, 150)
        pts = []
        for xx in (x, x2):
            for yy, zu, zt in ((yface - reach, under + rng.uniform(0, 20), under + thick * 0.6),
                               (yface + 160, SAFE_Z + 10, under + thick + rng.uniform(0, 40))):
                pts += [(xx + rng.uniform(-10, 10), yy + rng.uniform(-14, 14), zu),
                        (xx + rng.uniform(-10, 10), yy + rng.uniform(-14, 14), zt)]
        hull_brush(pts, lambda n: LEDGE if n[2] > 0.6 else ROCK, name="start overhang")
        if x2 >= OVERHANG_X[1]:
            break
        x = x2 - 6


def needle():
    """A rock needle on the roundabout island: tapering, leaning tiers."""
    rng = random.Random(SEED + 2)
    cx, cy = NEEDLE
    z, r = -4.0, 74.0
    for k in range(6):
        h = rng.uniform(95, 130)
        r2 = r * rng.uniform(0.78, 0.9)
        cx2, cy2 = cx + rng.uniform(-10, 10), cy + rng.uniform(-8, 8)
        pts = []
        for t in np.linspace(0, 2 * math.pi, 8, endpoint=False):
            t2 = t + rng.uniform(-0.2, 0.2)
            pts.append((cx + r * math.cos(t2) * rng.uniform(0.85, 1.0), cy + r * 0.8 * math.sin(t2) * rng.uniform(0.85, 1.0), z - (6 if k else 0)))
            pts.append((cx2 + r2 * math.cos(t2) * rng.uniform(0.85, 1.0), cy2 + r2 * 0.8 * math.sin(t2) * rng.uniform(0.85, 1.0), z + h + rng.uniform(-8, 8)))
        hull_brush(pts, lambda n, k=k: LEDGE if n[2] > 0.7 else (WET if k == 0 else ROCK), name="needle")
        z += h
        r, cx, cy = r2, cx2, cy2
    rr = random.Random(SEED + 3)
    for _ in range(6):
        a = rr.uniform(0, 2 * math.pi)
        boulder(NEEDLE[0] + 95 * math.cos(a), NEEDLE[1] + 62 * math.sin(a), -4, rr.uniform(14, 24), rr.uniform(12, 22), rr, name="needle scree")


def arch(free):
    """A natural arch across the top straight, its underside above the lid."""
    rng = random.Random(SEED + 4)
    ln = LineString([(ARCH_X, 2900), (ARCH_X, 3900)])
    cut = ln.intersection(free)
    ys = [c[1] for g in getattr(cut, "geoms", [cut]) for c in g.coords]
    ys0, yn0 = min(ys), max(ys)
    ys0, yn0 = ys0 - 90, yn0 + 90
    n = 8
    prev = None
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        pts = []
        for t in (t0, t1):
            y = ys0 + (yn0 - ys0) * t
            under = SAFE_Z + 22 + 150 * math.sin(math.pi * t)
            top = under + rng.uniform(95, 135)
            for xx in (ARCH_X - rng.uniform(60, 80), ARCH_X + rng.uniform(60, 80)):
                pts.append((xx, y + rng.uniform(-6, 6), under + rng.uniform(0, 12)))
                pts.append((xx, y + rng.uniform(-6, 6), top + rng.uniform(-10, 10)))
        hull_brush(pts, lambda n: LEDGE if n[2] > 0.6 else ROCK, name="arch")
    REPORT["arch"] = {"from_y": round(ys0), "to_y": round(yn0)}


def waterfall(free):
    """The waterfall on the south cliff over the ditch."""
    x0, x1 = FALLS_X
    xm = (x0 + x1) / 2
    ln = LineString([(xm, -900), (xm, -1400)])
    cut = ln.intersection(free)
    yb = min(c[1] for g in getattr(cut, "geoms", [cut]) for c in g.coords)
    y = yb - 44
    top = rim(xm, y) - 30
    pts = [(xx, yy, zz) for xx in (x0 + 20, x1 - 20) for yy in (y - 2, y + 2) for zz in (-4, top)]
    hull_brush(pts, lambda n: WATERFALL, solid=False, scale=0.5)
    ENTITIES.append({"classname": "target_speaker", "origin": f"{num(xm)} {num(y + 40)} 80",
                     "noise": "sound/world/waterfall.ogg", "spawnflags": "1"})
    REPORT["waterfall"] = {"x": [x0, x1], "y": round(y), "top": round(top)}


def cacti(free):
    """More cacti along the edges of the long valley, each with its clip box."""
    rng = random.Random(SEED + 5)
    edge = free.exterior
    placed = []
    tries = 0
    while len(placed) < 9 and tries < 400:
        tries += 1
        x, y = rng.uniform(VALLEY[0], VALLEY[2]), rng.uniform(VALLEY[1] + 200, VALLEY[3] - 200)
        p = Point(x, y)
        if not free.contains(p):
            continue
        d = free.boundary.distance(p)
        if not 34 <= d <= 70:
            continue
        if any(math.hypot(x - q[0], y - q[1]) < 380 for q in placed):
            continue
        placed.append((x, y))
        ENTITIES.append({"classname": "misc_model", "origin": f"{num(x)} {num(y)} 8",
                         "model": "models/mapobjects/cactus/cactus.md3", "angle": num(rng.uniform(0, 360))})
        box_brush(x - 14, y - 14, 8, x + 14, y + 14, 86, CLIP, detail=True)
    REPORT["cacti"] = len(placed)
    del edge


def sky():
    x0, y0, x1, y1 = WORLD
    z0, z1 = SKY_Z
    t = 16
    for b in ((x0 - t, y0 - t, z0 - t, x1 + t, y0, z1 + t), (x0 - t, y1, z0 - t, x1 + t, y1 + t, z1 + t),
              (x0 - t, y0, z0 - t, x0, y1, z1 + t), (x1, y0, z0 - t, x1 + t, y1, z1 + t),
              (x0, y0, z1, x1, y1, z1 + t), (x0, y0, z0 - t, x1, y1, z0)):
        box_brush(*b, "skies/hellsky")


# ---------------------------------------------------------------- textures

def tile_noise(size, cells, seed):
    """Tileable value noise, size x size, in 0..1."""
    r = np.random.default_rng(seed).random((cells, cells))
    t = np.arange(size) * cells / size
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    a = r[np.ix_(i0, i0)]; b = r[np.ix_(i0, i1)]; c = r[np.ix_(i1, i0)]; d = r[np.ix_(i1, i1)]
    fy, fx = f[:, None], f[None, :]
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def facets(size, count, seed, squash=1.0):
    """Tileable Voronoi (cells squashed in y): per pixel the cell, the distance to its border, a ramp across it."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    pts = rng.random((count, 2)) * size
    tiled = np.concatenate([pts + (dx * size, dy * size) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    ids = np.tile(np.arange(count), 9)
    yy, xx = np.mgrid[0:size, 0:size]
    q = np.stack([xx.ravel() + 0.5, yy.ravel() + 0.5], 1)
    scale = np.array([squash, 1.0])
    d, k = cKDTree(tiled * scale).query(q * scale, k=2)
    border = ((d[:, 1] - d[:, 0]) / 2).reshape(size, size)
    cell = ids[k[:, 0]].reshape(size, size)
    rel = q - tiled[k[:, 0]]
    ang = rng.random(count) * 2 * np.pi
    c = ids[k[:, 0]]
    slope = (rel[:, 0] * np.cos(ang[c]) + rel[:, 1] * np.sin(ang[c])).reshape(size, size)
    return cell, border, slope


def octaves(size, seed, cells=(8, 16, 32, 64, 128), gain=0.55):
    v, w, tot = 0.0, 1.0, 0.0
    for i, c in enumerate(cells):
        v = v + w * tile_noise(size, c, seed + i)
        tot += w
        w *= gain
    return v / tot


def write_textures():
    """The canyon's rock: angular slabs (wider than high), cracks of varying depth, grain;
    darker and wet at the foot; ledges of grit."""
    size = 512
    TEXDIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(13)
    big_cell, big_border, big_slope = facets(size, 26, 11, squash=0.45)
    mid_cell, mid_border, mid_slope = facets(size, 90, 12, squash=0.6)
    grain = octaves(size, 30)
    fine = np.random.default_rng(16).random((size, size))
    v = rng.uniform(0.72, 1.22, 26)[big_cell] * rng.uniform(0.9, 1.1, 90)[mid_cell]
    v = v * (1 + np.clip(big_slope / 70.0, -1, 1) * 0.22 + np.clip(mid_slope / 30.0, -1, 1) * 0.08)
    v = v * (0.62 + 0.75 * grain) * (0.88 + 0.24 * fine)
    depth = rng.uniform(0.25, 1.0, 26)[big_cell]
    width = rng.uniform(0.8, 3.2, 26)[big_cell]
    crack = 1 - depth * np.exp(-big_border / width)
    crack *= 1 - 0.35 * rng.uniform(0, 1, 90)[mid_cell] * np.exp(-mid_border / 0.9)
    v = v * (0.3 + 0.7 * crack)
    flecks = np.random.default_rng(17).random((size, size))
    v = np.where(flecks > 0.996, v * 1.5, v)
    base = np.array([64.0, 47.0, 37.0])
    for name, k, tint in (("rock", 1.0, (1.0, 1.0, 1.0)), ("rock_wet", 0.64, (0.94, 0.97, 1.03))):
        img = np.clip(v[..., None] * base * k * np.array(tint), 0, 255).astype(np.uint8)
        Image.fromarray(img).save(TEXDIR / f"{name}.jpg", quality=88)
    # ledges: grit, a few pebbles, dark dirt
    g = (0.55 + 0.7 * octaves(size, 40, cells=(16, 32, 64, 128, 256))) * (0.8 + 0.4 * np.random.default_rng(41).random((size, size)))
    peb = np.random.default_rng(42).random((size, size))
    g = np.where(peb > 0.985, g * 1.35, np.where(peb < 0.01, g * 0.6, g))
    img = np.clip(g[..., None] * np.array([60.0, 45.0, 33.0]), 0, 255).astype(np.uint8)
    Image.fromarray(img).save(TEXDIR / "ledge.jpg", quality=88)


SHADER_HEAD = """// q3r_sk1 "Canyon Cruise": the rock. Written by tools/maptools/make_canyoncruise.py.
// Non-planar with a shade angle so the faceted cliffs merge into few draw surfaces; the backdrop gets
// coarse lightmaps.
"""


def write_shaders():
    out = [SHADER_HEAD]
    # the shade angle also lets q3map2 weld the vertices of neighbouring facets, which is what merges them;
    # folds sharper than it (ledges, fissures, overhangs) keep their hard edge
    for name, image, sample, angle in (("rock", "rock", 16, 40), ("rock_wet", "rock_wet", 16, 40),
                                       ("ledge", "ledge", 16, 40), ("rock_far", "rock", 64, 60),
                                       ("ledge_far", "ledge", 64, 60)):
        out.append(f"""textures/q3r_canyoncruise/{name}
{{
	qer_editorimage textures/q3r_canyoncruise/{image}.jpg
	q3map_nonplanar
	q3map_shadeAngle {angle}
	q3map_lightmapSampleSize {sample}
	surfaceparm nomarks
	{{
		map $lightmap
		rgbGen identity
	}}
	{{
		map textures/q3r_canyoncruise/{image}.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}}
}}
""")
    out.append("""textures/q3r_canyoncruise/waterfall
{
	qer_editorimage textures/q3r_liquids/waterfall_body.jpg
	qer_trans 0.7
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm nolightmap
	cull disable
	{
		map textures/q3r_liquids/waterfall_body.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.30 0.29 0.27 )
		alphaGen const 0.78
		tcMod turb 0 0.012 0 0.6
		tcMod scroll 0 -1.1
	}
	{
		map textures/q3r_liquids/waterfall_streaks.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen const ( 0.22 0.22 0.22 )
		tcMod scroll 0 -2.4
	}
	{
		map textures/q3r_liquids/waterfall_streaks.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen const ( 0.14 0.16 0.18 )
		tcMod scale 1.3 0.8
		tcMod scroll 0.06 -1.7
	}
}
""")
    SHADER.write_text("\n".join(out))
    lst = ROOT / "baseq3r" / "scripts" / "shaderlist.txt"
    names = lst.read_text().split()
    if "q3r_canyoncruise" not in names:
        lst.write_text(lst.read_text().rstrip("\n") + "\nq3r_canyoncruise\n")


# ---------------------------------------------------------------- checks and output

def validate(free):
    """No new solid comes in front of the old wall line below the lid, but the needle and the cacti."""
    zone = free.buffer(-3, join_style=2)
    hits = []
    for name, P in NEW_SOLIDS:
        if name in ("needle", "needle scree"):
            continue
        shape = low_shape(P)
        if shape is None:
            continue
        inter = shape.intersection(zone).area
        if inter > 4:
            hits.append((name, round(inter, 1), [round(v) for v in shape.bounds]))
    REPORT["intrusions"] = hits[:20]
    REPORT["intrusion_count"] = len(hits)
    return hits


def write_map(kv, kept, others):
    # (not "Generated by": the layout is the original authors', the license inventory keeps it as theirs)
    lines = ["// Canyon Cruise by SystemKrash & insellium, rock rework: tools/maptools/make_canyoncruise.py "
             "(source tools/maptools/src/q3r_sk1_orig.map)", "{"]
    kv = dict(kv)
    kv["message"] = "Canyon Cruise by SystemKrash, rocks by Claude"
    for k, v in kv.items():
        lines.append(f'"{k}" "{v}"')
    for b in kept + BRUSHES:
        lines.append(b)
    lines.append("}")
    for kv2, brs in others:
        lines.append("{")
        for k, v in kv2.items():
            lines.append(f'"{k}" "{v}"')
        for b in brs:
            lines.append(b.strip())
        lines.append("}")
    for e in ENTITIES:
        lines.append("{")
        for k, v in e.items():
            lines.append(f'"{k}" "{v}"')
        lines.append("}")
    target = ROOT / "baseq3r" / "maps" / f"{NAME}.map"
    target.write_text("\n".join(lines) + "\n", encoding="latin1")
    return target


def overview(free, gorge):
    x0, y0, x1, y1 = WORLD
    S = 0.08
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    img = Image.new("RGB", (W, H), (34, 28, 26))
    d = ImageDraw.Draw(img)

    def P(x, y):
        return ((x - x0) * S, (y1 - y) * S)
    for bx, by, r, top in BUTTES:
        d.ellipse([P(bx - r, by + r), P(bx + r, by - r)], fill=(70, 54, 44))
    for h in free.interiors:
        d.polygon([P(*c) for c in h.coords], fill=(84, 60, 44))
    d.polygon([P(*c) for c in free.exterior.coords], outline=(176, 112, 72), width=6)
    d.polygon([P(*c) for c in free.exterior.coords], fill=(118, 116, 118))
    for h in free.interiors:
        d.polygon([P(*c) for c in h.coords], fill=(84, 60, 44), outline=(176, 112, 72))
    d.polygon([P(*c) for c in gorge.exterior.coords], fill=(30, 24, 22), outline=(176, 112, 72))
    DOCS.mkdir(parents=True, exist_ok=True)
    img.save(DOCS / "overview.png")


def build():
    """The whole map in memory: (kv, kept, others, free, gorge); the report in REPORT."""
    import time
    t0 = time.time()
    kv, kept, others, floors, walls, clips = read_original()
    free = canyon(floors, walls, clips)
    gorge = orient(BRIDGE.difference(free.buffer(24)).buffer(0), 1.0)
    if hasattr(gorge, "geoms"):
        gorge = max(gorge.geoms, key=lambda g: g.area)
    REPORT["canyon_area"] = round(free.area)
    global FREE_ZONE
    FREE_ZONE = free.buffer(-3, join_style=2)
    cliffs(free, gorge)
    start_overhang(free)
    needle()
    arch(free)
    waterfall(free)
    cacti(free)
    terrain(free, gorge)
    sky()
    validate(free)
    REPORT["new_brushes"] = len(BRUSHES)
    REPORT["seconds"] = round(time.time() - t0, 1)
    return kv, kept, others, free, gorge


def main():
    write_textures()
    write_shaders()
    kv, kept, others, free, gorge = build()
    target = write_map(kv, kept, others)
    overview(free, gorge)
    DOCS.mkdir(parents=True, exist_ok=True)
    report = {k: v for k, v in REPORT.items() if k != "seconds"}
    (DOCS / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in REPORT.items() if k != "intrusions"}, indent=2))
    if REPORT["intrusions"]:
        print("intrusions:", REPORT["intrusions"][:8])
    print("wrote", target)


if __name__ == "__main__":
    main()
