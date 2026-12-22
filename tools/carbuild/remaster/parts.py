"""
Q3Rally: small parts that low-poly car bodies lack, built on the body in
remaster.py: door mirrors and exhaust tips.

  mirrors   a rounded housing on a stalk on each door, in the colour of the
            door it sits on (it is part of the painted body surface and takes
            its texture coordinates from the spot on the door behind it, so
            every skin and Paintshop paint colours it); the glass is surface
            b_mirror (shader models/carparts/mirror)
  exhaust   round tips: chrome outside (b_exhaust, models/carparts/chrome),
            sooty inside (b_exhaust_in, models/carparts/soot)

Where each part goes is set per car in PARTS (model space: x forward, y left,
z up; mirrors are given for the left side and copied to the right).
"""
import math
import os

import numpy as np

PARTS = {
    "alpine": {
        "mirror": {"centre": (15.0, 24.4, 8.4), "size": (2.4, 4.2, 2.6), "body": "b_main"},
        "exhaust": {"tips": [(-51.3, 3.1, -7.3), (-51.3, -3.1, -7.3)], "radius": 1.2, "length": 4.5},
    },
}

SHADERS = {
    "b_mirror": "models/carparts/mirror",
    "b_exhaust": "models/carparts/chrome",
    "b_exhaust_in": "models/carparts/soot",
}


class Mesh:
    """triangles of one surface being built, with the way each must face"""

    def __init__(self):
        self.P, self.N, self.T = [], [], []

    def grid(self, rings, outward, closed=True, smooth=True):
        """connect rings of points (same count each); outward(p) gives the
        direction the surface faces at p"""
        rings = [np.asarray(r, float) for r in rings]
        n = len(rings[0])
        base = len(self.P)
        pts = np.concatenate(rings)
        tris = []
        for i in range(len(rings) - 1):
            for j in range(n if closed else n - 1):
                a = base + i * n + j
                b = base + i * n + (j + 1) % n
                c = a + n
                d = b + n
                tris += [[a, b, c], [b, d, c]]
        self.P += list(pts)
        self.N += [np.zeros(3)] * len(pts)
        self._add(tris, outward, smooth)

    def fan(self, ring, centre, normal):
        ring = np.asarray(ring, float)
        base = len(self.P)
        self.P += list(ring) + [np.asarray(centre, float)]
        self.N += [np.asarray(normal, float)] * (len(ring) + 1)
        n = len(ring)
        tris = [[base + j, base + (j + 1) % n, base + n] for j in range(n)]
        self._add(tris, lambda p: normal, smooth=False)

    def _add(self, tris, outward, smooth):
        P = np.array(self.P)
        for t in tris:
            fn = np.cross(P[t[2]] - P[t[0]], P[t[1]] - P[t[0]])
            if fn @ np.asarray(outward(P[t].mean(0))) < 0:
                t[1], t[2] = t[2], t[1]
            self.T.append(t)
            for v in t:
                if smooth:
                    fn = np.cross(P[t[2]] - P[t[0]], P[t[1]] - P[t[0]])
                    self.N[v] = self.N[v] + fn
                else:
                    self.N[v] = np.asarray(outward(P[v]), float)


def superellipse(hy, hz, n=24, e=4.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    return np.c_[hy * np.sign(c) * np.abs(c) ** (2 / e), hz * np.sign(s) * np.abs(s) ** (2 / e)]


def ray_hit(surf, origin, direction):
    """nearest hit of a ray on a surface's triangles (Möller–Trumbore)"""
    best = None
    for t in surf.tris:
        v0, v1, v2 = surf.P[t]
        e1, e2 = v1 - v0, v2 - v0
        h = np.cross(direction, e2)
        a = e1 @ h
        if abs(a) < 1e-9:
            continue
        f = 1 / a
        s = origin - v0
        u = f * (s @ h)
        if u < 0 or u > 1:
            continue
        q = np.cross(s, e1)
        v = f * (direction @ q)
        if v < 0 or u + v > 1:
            continue
        d = f * (e2 @ q)
        if d > 0 and (best is None or d < best[0]):
            st = (1 - u - v) * surf.st[t[0]] + u * surf.st[t[1]] + v * surf.st[t[2]]
            best = (d, origin + direction * d, st)
    return best


def mirror(cfg, body, side):
    """housing and stalk (painted, into the body surface) and glass"""
    cx, cy, cz = cfg["centre"]
    cy *= side
    hx, hy, hz = (v / 2 for v in cfg["size"])
    paint, glass = Mesh(), Mesh()
    sec = superellipse(hy, hz)
    rear = cx - hx * 0.5
    length = hx * 1.5

    def ring(x, scale, dz=0.0):
        return np.c_[np.full(len(sec), x), cy + sec[:, 0] * scale, cz + dz + sec[:, 1] * scale]

    centre = np.array([cx, cy, cz])

    # the shell: from the rear face forwards, closing in a rounded nose
    rings = [ring(rear, 1.0)]
    for k in range(1, 9):
        u = k / 9
        rings.append(ring(rear + length * u, math.sqrt(1 - u * u) * 0.97 + 0.03, -0.15 * u))
    paint.grid(rings, lambda p: p - (centre + [0.3 * hx, 0, 0]))
    nose = rings[-1]
    paint.fan(nose, nose.mean(0) + [0.05, 0, 0], (1.0, 0, 0))
    # the rear face: a frame round a recessed glass
    inset = ring(rear, 0.84)
    paint.grid([rings[0], inset], lambda p: (-1.0, 0, 0), smooth=False)
    deep = ring(rear + 0.3, 0.84)
    paint.grid([inset, deep], lambda p: np.array([0, p[1] - cy, p[2] - cz]) * -1, smooth=False)
    glass.fan(deep, deep.mean(0), (-1.0, 0, 0))

    # the stalk, from the housing's inner side into the door
    start = np.array([cx - hx * 0.1, cy - side * hy * 0.75, cz - hz * 0.35])
    down = np.array([0.0, -side, -0.7])
    hit = ray_hit(body, start, down / np.linalg.norm(down))
    if hit is None or hit[0] > 6.0:
        raise SystemExit("mirror: no door found inside %s" % (start,))
    dist, end, st = hit
    end = end + np.array([0.0, -side * 0.5, -0.35])
    a = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    ell = np.c_[np.cos(a) * hx * 0.38, np.sin(a) * hz * 0.2]
    stalk = []
    for u in (0.0, 1.0):
        p = start + (end - start) * u
        stalk.append(np.c_[np.full(10, p[0]) + ell[:, 0], np.full(10, p[1]), p[2] + ell[:, 1]])
    axis_pt = lambda p: np.array([0, 0, 0]) + (p - (start + (end - start) * np.clip(
        ((p - start) @ (end - start)) / ((end - start) @ (end - start)), 0, 1)))
    paint.grid(stalk, axis_pt)
    return paint, glass, st


def exhaust(cfg):
    chrome, soot = Mesh(), Mesh()
    r = cfg["radius"]
    a = np.linspace(0, 2 * math.pi, 20, endpoint=False)
    circ = np.c_[np.cos(a), np.sin(a)]
    for tx, ty, tz in cfg["tips"]:
        def ring(x, rad):
            return np.c_[np.full(20, x), ty + circ[:, 0] * rad, tz + circ[:, 1] * rad]
        axis = lambda p, s=1.0: s * np.array([0, p[1] - ty, p[2] - tz])
        inner = r * 0.85
        # outer pipe, a rolled lip at the end, and the dark inside
        chrome.grid([ring(tx + cfg["length"], r), ring(tx + 0.25, r), ring(tx, r * 0.97)], axis)
        chrome.grid([ring(tx, r * 0.97), ring(tx - 0.05, (r + inner) / 2), ring(tx, inner)],
                    lambda p: (-1.0, 0, 0))
        soot.grid([ring(tx, inner), ring(tx + 1.4, inner)], lambda p, ax=axis: ax(p, -1.0))
        end = ring(tx + 1.4, inner)
        soot.fan(end, end.mean(0), (-1.0, 0, 0))
    return chrome, soot


def add_parts(surfs, car, Surf, log):
    cfg = PARTS.get(car)
    if not cfg:
        return surfs
    by_name = {s.name: s for s in surfs}
    meshes = {}

    def put(name, mesh, st):
        meshes.setdefault(name, []).append((mesh, st))

    if "mirror" in cfg:
        body = by_name[cfg["mirror"]["body"]]
        for side in (1.0, -1.0):
            paint, glass, st = mirror(cfg["mirror"], body, side)
            put(body.name, paint, st)
            put("b_mirror", glass, np.array([0.5, 0.5]))
        log.append("mirrors on %s" % body.name)
    if "exhaust" in cfg:
        chrome, soot = exhaust(cfg["exhaust"])
        put("b_exhaust", chrome, np.array([0.5, 0.5]))
        put("b_exhaust_in", soot, np.array([0.5, 0.5]))
        log.append("%d exhaust tips" % len(cfg["exhaust"]["tips"]))

    for name, parts in meshes.items():
        s = by_name.get(name)
        if s is None:
            s = Surf(name, 0, [(SHADERS[name], 0)], np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3)))
            surfs.append(s)
            by_name[name] = s
        for mesh, st in parts:
            P = np.array(mesh.P)
            N = np.array(mesh.N)
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
            base = len(s.P)
            s.P = np.concatenate([s.P, P])
            s.N = np.concatenate([s.N, N])
            s.st = np.concatenate([s.st, np.tile(st, (len(P), 1))])
            s.tris = np.concatenate([s.tris.reshape(-1, 3), np.array(mesh.T, np.int64) + base])
    return surfs


def update_skins(car_dir, car):
    """name the new surfaces in every skin of the car (engines that predate
    the renderer's fallback to the md3's own shader need it)"""
    cfg = PARTS.get(car)
    if not cfg:
        return 0
    names = []
    if "mirror" in cfg:
        names.append("b_mirror")
    if "exhaust" in cfg:
        names += ["b_exhaust", "b_exhaust_in"]
    count = 0
    for f in sorted(os.listdir(car_dir)):
        if not f.endswith(".skin"):
            continue
        path = os.path.join(car_dir, f)
        lines = open(path, newline="").read().splitlines()
        have = {l.split(",")[0].strip().lower() for l in lines}
        new = ["%s,%s" % (n, SHADERS[n]) for n in names if n not in have]
        if not new:
            continue
        at = next((i for i, l in enumerate(lines) if l.lower().startswith("tag_")), len(lines))
        lines[at:at] = new
        open(path, "w", newline="").write("\n".join(lines) + "\n")
        count += 1
    return count
