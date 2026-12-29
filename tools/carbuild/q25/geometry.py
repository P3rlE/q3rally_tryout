"""Project 25: the body as triangles with materials, from design.py.

    tris, mats = build()          # tris: (n, 3, 3) in design space, mats: names

Design space: x forward, y left, z up, ground at design.GROUND (the build
script lifts everything onto the game's ground). Materials:

  paint      body panels (paint atlas)
  glass      windscreen, side and rear glass
  trim       window seals, door handle slot, mirror glass housing (dark)
  grille     intake openings, scoop mouth, side scoop, louvres (black mesh)
  under      underside, wheel wells, diffuser (dark grey)
  chrome     tailpipes, projector rings, mirror glass
  hlamp      headlamp lenses
  tlamp      tail light bar and the four rings
  interior   dashboard, seats, steering wheel
"""
import math
import os

import numpy as np

import design as D

NX, NS = 190, 64          # stations along the car, points round each half section


# ---------------------------------------------------------------- shell

def stations():
    u = np.linspace(0, 1, NX)
    cos = 0.5 - 0.5 * np.cos(np.pi * u)              # denser at the nose and the tail
    t = 0.55 * u + 0.45 * cos
    xs = list(D.X_REAR + (D.X_NOSE - D.X_REAR) * t)
    for ax in (D.AXLE_F, D.AXLE_R):
        xs += list(ax + D.ARCH_R * np.cos(np.linspace(0, np.pi, 28)))
        xs += [ax + D.ARCH_R + 0.25, ax - D.ARCH_R - 0.25]
    xs = np.unique(np.round(np.array(xs), 4))
    keep = np.r_[True, np.diff(xs) > 0.05]
    return xs[keep]


def shell_grid():
    """The left half of the shell as a grid, and a mask of the points that the
    wheel openings moved (the wheel wells are the cells next to them)."""
    xs = stations()
    G = np.zeros((len(xs), NS, 3))
    secs = []
    for i, x in enumerate(xs):
        sec = D.section(x, NS - 6)
        secs.append(sec)
        for j, (y, z) in enumerate(sec):
            G[i, j] = (x, y, z)
    # wheel openings: the side wall over each wheel follows the arch
    lifted = np.zeros(G.shape[:2], bool)
    inboard = np.zeros(G.shape[:2], bool)       # in the opening but inboard (the floor under the wheel)
    for ax, tr in ((D.AXLE_F, D.TRACK_F), (D.AXLE_R, D.TRACK_R)):
        dx = G[..., 0] - ax
        inside = np.abs(dx) < D.ARCH_R
        za = D.WHEEL_Z + np.sqrt(np.clip(D.ARCH_R ** 2 - dx ** 2, 0, None))
        # only the side wall and the shoulder follow the arch, not the bonnet
        wx = np.array([[D.HALF_W(x)] * G.shape[1] for x in G[:, 0, 0]])
        side = (G[..., 1] > tr - 6.0) & (G[..., 1] > wx - 2.5)
        lift = inside & side & (G[..., 2] < za - 1e-6)
        # the floor under the wheel, not the bonnet valley inside the wing crest
        inboard |= inside & ~side & (G[..., 2] < D.WHEEL_Z - 1.0)
        # a moved point goes to where the arch meets the side wall (height za on
        # the section), so the points it gathers lie on one spot and fold nothing
        for i, j in zip(*np.nonzero(lift)):
            w = D.width_at(secs[i][:len(secs[i]) // 2 + 6], za[i, j])
            G[i, j, 2] = za[i, j]
            if w > 0:
                G[i, j, 1] = w
        lifted |= lift
    return G, lifted, inboard


def grid_tris(G):
    a, b = G.shape[:2]
    out = []
    for i in range(a - 1):
        for j in range(b - 1):
            p, q, r, s = G[i, j], G[i, j + 1], G[i + 1, j], G[i + 1, j + 1]
            out.append((p, r, s))
            out.append((p, s, q))
    return np.array(out)


def end_cap(G, i, facing):
    """Closes the open end section i with a fan (facing +1 nose, -1 tail)."""
    row = G[i]
    c = row.mean(0)
    tris = []
    for j in range(len(row)):                  # the last one closes along the centre line
        tris.append((c, row[j], row[(j + 1) % len(row)]))
    return np.array(tris)


def mirror_y(T):
    M = T.copy()
    M[..., 1] *= -1
    return M[:, [0, 2, 1]]           # keep the winding outward


def orient(T, inside_point):
    """Turn triangles to face away from inside_point(centroid) -> point inside."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    c = T.mean(1)
    flip = np.einsum('ij,ij->i', n, c - inside_point(c)) < 0
    T = T.copy()
    T[flip] = T[flip][:, [0, 2, 1]]
    return T


def body_axis(c):
    """A point inside the body below/inside each centroid (for orientation)."""
    p = c.copy()
    p[:, 1] = 0.0
    xs = np.clip(p[:, 0], D.X_REAR + 0.5, D.X_NOSE - 0.5)
    mid = np.array([0.5 * (D.TOP(x) + D.BOTTOM(x)) for x in xs])
    p[:, 2] = np.minimum(np.clip(p[:, 2], -10.0, -2.0), mid)
    return p


# ---------------------------------------------------------------- ray casting / decals

class Caster:
    def __init__(self, T):
        self.a, self.b, self.c = T[:, 0], T[:, 1], T[:, 2]
        self.e1, self.e2 = self.b - self.a, self.c - self.a

    def hit(self, o, d):
        """First hit distance of rays o + t d (one ray per row); nan if none."""
        o, d = np.atleast_2d(o), np.atleast_2d(d)
        out = np.full(len(o), np.nan)
        for k in range(len(o)):
            p = np.cross(d[k], self.e2)
            det = np.einsum('ij,ij->i', self.e1, p)
            ok = np.abs(det) > 1e-9
            inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = o[k] - self.a
            u = np.einsum('ij,ij->i', s, p) * inv
            q = np.cross(s, self.e1)
            v = (q @ d[k]) * inv
            t = np.einsum('ij,ij->i', self.e2, q) * inv
            m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4)
            if m.any():
                out[k] = t[m].min()
        return out


def decal(caster, shape_pts, origin_fn, direction, lift=0.06, res=(14, 6), max_reach=1e9):
    """A grid over a 2D shape, projected onto the shell along `direction`.
    shape_pts(u, v) -> 3D point on a plane in front of the body (u, v in 0..1).
    Returns triangles (lifted off the shell by `lift` against the direction)."""
    nu, nv = res
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    P = np.zeros((nu + 1, nv + 1, 3))
    O = np.zeros((nu + 1, nv + 1, 3))
    Tt = np.zeros((nu + 1, nv + 1))
    miss = np.zeros((nu + 1, nv + 1), bool)
    for i in range(nu + 1):
        for j in range(nv + 1):
            o = np.array(shape_pts(i / nu, j / nv), float)
            t = caster.hit(o, d)[0]
            miss[i, j] = np.isnan(t) or t > max_reach
            O[i, j], Tt[i, j] = o, (0.0 if miss[i, j] else t)
            P[i, j] = o + d * ((0.0 if miss[i, j] else t) - lift)
    # lift along the surface normal (from the grid itself), not the ray: on a
    # slanted panel a lift along the ray leaves the decal in the paint
    H = O + d * Tt[..., None]
    du = np.gradient(H, axis=0)
    dv = np.gradient(H, axis=1)
    nrm = np.cross(du, dv)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=-1), 1e-9)[..., None]
    nrm *= np.where((nrm @ d) > 0, -1.0, 1.0)[..., None]
    P = H + nrm * (lift + 0.02)
    out = []
    for i in range(nu):
        for j in range(nv):
            if miss[i, j] or miss[i + 1, j] or miss[i, j + 1] or miss[i + 1, j + 1]:
                continue
            tt = Tt[i:i + 2, j:j + 2]
            size = max(np.linalg.norm(O[i + 1, j + 1] - O[i, j]), np.linalg.norm(O[i + 1, j] - O[i, j + 1]))
            if tt.max() - tt.min() > 2.5 * size + 0.3:
                continue
            p, q, r, s = P[i, j], P[i, j + 1], P[i + 1, j], P[i + 1, j + 1]
            out += [(p, r, s), (p, s, q)]
    out = np.array(out).reshape(-1, 3, 3)
    if len(out):                                   # face back along the ray, towards the viewer
        n = np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0])
        flip = n @ d > 0
        out[flip] = out[flip][:, [0, 2, 1]]
    return out


# ---------------------------------------------------------------- primitives

def cylinder(p0, p1, r, segs=16, caps=(False, False)):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    ax = p1 - p0
    ax /= np.linalg.norm(ax)
    u = np.cross(ax, (0, 0, 1)) if abs(ax[2]) < 0.9 else np.cross(ax, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    ring = [u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs) for k in range(segs + 1)]
    T = []
    for k in range(segs):
        a0, a1 = p0 + ring[k] * r, p0 + ring[k + 1] * r
        b0, b1 = p1 + ring[k] * r, p1 + ring[k + 1] * r
        T += [(a0, b0, b1), (a0, b1, a1)]
        if caps[0]:
            T.append((p0, a1, a0))
        if caps[1]:
            T.append((p1, b0, b1))
    return np.array(T)


def torus(c, axis, R, r, segs=24, tube=8):
    c, ax = np.array(c, float), np.array(axis, float)
    ax /= np.linalg.norm(ax)
    u = np.cross(ax, (0, 0, 1)) if abs(ax[2]) < 0.9 else np.cross(ax, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    P = np.zeros((segs + 1, tube + 1, 3))
    for i in range(segs + 1):
        a = 2 * math.pi * i / segs
        rad = u * math.cos(a) + v * math.sin(a)
        for j in range(tube + 1):
            b = 2 * math.pi * j / tube
            P[i, j] = c + rad * (R + r * math.cos(b)) + ax * r * math.sin(b)
    return grid_tris(P)


def disc(c, axis, r, segs=20):
    c, ax = np.array(c, float), np.array(axis, float)
    ax /= np.linalg.norm(ax)
    u = np.cross(ax, (0, 0, 1)) if abs(ax[2]) < 0.9 else np.cross(ax, (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    pts = [c + (u * math.cos(2 * math.pi * k / segs) + v * math.sin(2 * math.pi * k / segs)) * r
           for k in range(segs + 1)]
    return np.array([(c, pts[k], pts[k + 1]) for k in range(segs)])


def box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
         (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return np.array([[v[a], v[b], v[c]] for a, b, c in f])


def outward(T, center):
    c = np.array(center, float)
    return orient(T, lambda cc: np.repeat(c[None], len(cc), 0))


# ---------------------------------------------------------------- the car

LOWER_LINE = -12.2


def classify_shell(T):
    c = T.mean(1)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    mats = np.array(['paint'] * len(T), dtype=object)
    for k, (x, y, z) in enumerate(c):
        ay = abs(y)
        top = D.TOP(x)
        # a dark sill / lip / rear valance below one clean line, and the floor
        if z < LOWER_LINE or n[k, 2] < -0.6:
            mats[k] = 'under'
        # the rear valance and diffuser below the tail lights
        if x < -51.5 and z < -8.4:
            mats[k] = 'under'
        # bonnet scoop mouth
        if D.SCOOP_MOUTH - 0.3 < x < D.SCOOP_MOUTH + 1.4 and ay < D.SCOOP_W - 0.5 and z > top + 0.15 and n[k, 0] > 0.4:
            mats[k] = 'grille'
    return mats


def side_scoop(G):
    """Push the side ahead of the rear wheel in: the scoop feeding the engine."""
    poly = np.array([(-13.6, -0.6), (-22.0, -1.4), (-22.6, -7.6), (-18.0, -9.6), (-14.4, -8.6)])

    def inside(x, z):
        # point in polygon (x, z)
        c = False
        for (x0, z0), (x1, z1) in zip(poly, np.roll(poly, -1, 0)):
            if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
                c = not c
        return c

    depth = np.zeros(G.shape[:2])
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            x, y, z = G[i, j]
            if y > D.HALF_W(x) - 1.6 and inside(x, z):
                # deepest at the front edge, running out to the rear
                k = (x - (-22.6)) / 9.0
                depth[i, j] = 2.6 * min(max(k, 0.25), 1.0)
    G[..., 1] -= depth
    return depth


def airfoil(x_le, z_le, chord, thick, angle_deg, span, n=16):
    """a wing along y (|y| <= span), leading edge at the front (+x), trailing
    edge raised by angle_deg; inverted section (flat top, curved underside)"""
    a = math.radians(angle_deg)
    us = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, n))
    th = lambda u: thick * 2.6 * math.sqrt(max(u, 0.0)) * (1.0 - u) ** 1.1
    prof = [(u, 0.25 * th(u)) for u in us] + [(u, -th(u)) for u in us[::-1][1:-1]]
    loop = [(x_le - u * chord * math.cos(a) - t * math.sin(a), z_le + u * chord * math.sin(a) + t * math.cos(a))
            for u, t in prof]
    G = np.array([[(x, y, z) for x, z in loop + loop[:1]] for y in np.linspace(-span, span, 28)])
    T = [grid_tris(G)]
    for y in (-span, span):
        ring = [(x, y, z) for x, z in loop]
        cc = np.mean(ring, 0)
        T.append(np.array([(cc, ring[k], ring[(k + 1) % len(ring)]) for k in range(len(ring))]))
    T = np.concatenate(T)
    cx, cz = np.mean([p[0] for p in loop]), np.mean([p[1] for p in loop])
    return orient(T, lambda cc: np.c_[np.full(len(cc), cx), cc[:, 1] * 0.97, np.full(len(cc), cz)])


def plate_sweep(path, y, depth, thick):
    """a flat plate (in the x-z plane at y) along a path of (x, z) points"""
    P = np.array(path, float)
    tan = np.gradient(P, axis=0)
    tan /= np.linalg.norm(tan, axis=1)[:, None]
    nrm = np.c_[-tan[:, 1], tan[:, 0]]
    rows = []
    for (x, z), (nx, nz) in zip(P, nrm):
        rows.append([(x + nx * depth / 2, y - thick / 2, z + nz * depth / 2),
                     (x - nx * depth / 2, y - thick / 2, z - nz * depth / 2),
                     (x - nx * depth / 2, y + thick / 2, z - nz * depth / 2),
                     (x + nx * depth / 2, y + thick / 2, z + nz * depth / 2)])
    G = np.array([r + r[:1] for r in rows])
    T = grid_tris(G)
    cen = np.repeat(np.array([(x, y, z) for x, z in P]), 1, axis=0)
    return orient(T, lambda cc: cen[np.argmin(((cc[:, None, [0, 2]] - cen[None, :, [0, 2]]) ** 2).sum(-1), axis=1)]
                  * np.array((1, 0, 1)) + np.c_[np.zeros(len(cc)), cc[:, 1] * 0 + y, np.zeros(len(cc))])


SPOILERS = {
    # main plane: leading edge x, z, chord, angle; flap: the same; span; pylon y
    'gt3rs': dict(main=(-48.4, 9.4, 7.0, 6.0), flap=(-53.6, 10.5, 3.8, 22.0), span=21.0, pylon=9.0,
                  plate=((-47.4, 7.0), (-58.6, 6.0), (-58.6, 12.6), (-50.2, 11.4))),
}


def spoiler(style, part='wing'):
    S = SPOILERS[style]
    span = S['span']
    if part == 'wing':
        x, z, c, a = S['main']
        T = [airfoil(x, z, c, 0.62, a, span)]
        x, z, c, a = S['flap']
        T.append(airfoil(x, z, c, 0.42, a, span))
        for y in (-span - 0.2, span + 0.2):              # big trapezoid end plates
            pl = S['plate']
            ring = [(px, y, pz) for px, pz in pl]
            for dy in (-0.15, 0.15):
                cc = np.mean(ring, 0) + np.array((0, dy, 0))
                q = [np.array(p) + np.array((0, dy, 0)) for p in ring]
                T.append(np.array([(cc, q[k], q[(k + 1) % 4]) for k in range(4)]))
            for k in range(4):
                p0, p1 = np.array(ring[k]), np.array(ring[(k + 1) % 4])
                T.append(np.array([(p0 - (0, 0.15, 0), p1 - (0, 0.15, 0), p1 + (0, 0.15, 0)),
                                   (p0 - (0, 0.15, 0), p1 + (0, 0.15, 0), p0 + (0, 0.15, 0))]))
        T = np.concatenate(T)
        return T
    # swan necks: flat plates from the engine cover, up behind the wing and
    # over it, holding it from above
    x_m, z_m, c_m, a_m = S['main']
    out = []
    for y in (-S['pylon'], S['pylon']):
        x_base = -40.5
        pts = []
        for t in np.linspace(0.0, 1.0, 18):
            # up and back from the deck to a crest over the wing's back half,
            # then down onto its top surface
            x = x_base + (x_m - 0.55 * c_m - x_base) * t
            z_attach = z_m + 0.55 * c_m * math.sin(math.radians(a_m)) + 0.2
            crest = z_attach + 1.6
            z_deck = D.TOP(x_base) - 0.3
            z = z_deck + (crest - z_deck) * math.sin(min(t / 0.8, 1.0) * math.pi / 2)
            if t > 0.8:
                z = crest - (crest - z_attach) * ((t - 0.8) / 0.2) ** 1.5
            pts.append((x, z))
        out.append(plate_sweep(pts, y, 1.5, 0.35))
    return np.concatenate(out)


def build():
    G, lifted, inboard = shell_grid()
    scoop_depth = side_scoop(G)
    scoop_mask = scoop_depth > 1.5
    T = grid_tris(G)
    # which grid cells are in the side scoop or next to a moved arch point
    a, b = G.shape[:2]
    cell_scoop = np.zeros(2 * (a - 1) * (b - 1), bool)
    cell_well = np.zeros(2 * (a - 1) * (b - 1), bool)
    k = 0
    for i in range(a - 1):
        for j in range(b - 1):
            q = (scoop_mask[i, j], scoop_mask[i + 1, j], scoop_mask[i, j + 1], scoop_mask[i + 1, j + 1])
            cell_scoop[k] = cell_scoop[k + 1] = any(q)
            q = (lifted[i, j], lifted[i + 1, j], lifted[i, j + 1], lifted[i + 1, j + 1])
            r = (inboard[i, j], inboard[i + 1, j], inboard[i, j + 1], inboard[i + 1, j + 1])
            # a cell from the arch edge down to the floor would cover the tyre; one from
            # the arch edge up to the body above is the fender itself and stays
            cell_well[k] = cell_well[k + 1] = (any(q) and any(r)) or all(q)
            k += 2
    # the grid winds the same way everywhere: turn it as a whole by the majority
    # (per triangle tests fail in the valley between the wing crest and the bonnet)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    c = T.mean(1)
    if (np.einsum('ij,ij->i', n, c - body_axis(c)) > 0).mean() < 0.5:
        T = T[:, [0, 2, 1]]
    mats = classify_shell(T)
    mats[cell_scoop & (mats == 'paint')] = 'grille'
    # the cells next to a moved point are the opening itself: left out (the tubs close it)
    mats[cell_well] = 'drop'
    caps = [orient(end_cap(G, 0, -1), lambda c: c + np.array((5.0, 0, 0))),
            orient(end_cap(G, -1, 1), lambda c: c - np.array((5.0, 0, 0)))]
    shell = np.concatenate([T] + caps)
    mats = np.concatenate([mats, ['paint'] * len(caps[0]), ['paint'] * len(caps[1])])
    keep = mats != 'drop'
    shell, mats = shell[keep], mats[keep]
    # mirror to the right side
    parts = [(shell, mats)]
    full = np.concatenate([shell, mirror_y(shell)])
    caster = Caster(full)
    extra = []

    def add(T, mat, mirror=True):
        extra.append((T, mat))
        if mirror:
            extra.append((mirror_y(T), mat))

    # ---- head lamps: slim strips on the nose, two round projectors each
    def lamp_edge(u):
        return 20.6 - 4.6 * u ** 1.4

    def lamp_shape(u, v):
        x = 47.5 + 8.8 * u
        y0 = lamp_edge(u)
        y1 = y0 - 4.4 + 1.2 * u
        return (x, y1 + (y0 - y1) * v, 20.0)
    add(decal(caster, lamp_shape, None, (0, 0, -1), lift=0.06, res=(44, 8)), 'glass')

    def led(u, v):                                            # a thin LED line along the outer edge
        x = 47.7 + 8.4 * u
        y0 = lamp_edge(u) - 0.25
        return (x, y0 - 0.55 * v, 20.0)
    add(decal(caster, led, None, (0, 0, -1), lift=0.09, res=(44, 2)), 'hlamp')

    def lamp_rim(u, v):
        x = 47.1 + 9.6 * u
        y0 = lamp_edge(min(max((x - 47.5) / 8.8, 0), 1)) + 0.35
        y1 = y0 - 5.2 + 1.2 * u
        return (x, y1 + (y0 - y1) * v, 20.0)
    add(decal(caster, lamp_rim, None, (0, 0, -1), lift=0.03, res=(44, 8)), 'trim')
    for xc in (49.8, 53.6):
        u = (xc - 47.5) / 8.8
        yc = lamp_edge(u) - 2.2 + 0.6 * u
        t = caster.hit(np.array([xc, yc, 20.0]), np.array([0, 0, -1.0]))[0]
        zc = 20.0 - t
        add(outward(torus((xc, yc, zc + 0.14), (0.45, 0, 1), 0.95, 0.18, 20, 6), (xc, yc, zc - 2)), 'chrome')
        add(outward(disc((xc, yc, zc + 0.16), (0.45, 0, 1), 0.78, 18), (xc, yc, zc - 2)), 'hlamp')
    # ---- front intakes on the nose (dark mesh) and the splitter lip
    def intake(y0, y1, z0, z1):
        return lambda u, v: (70.0, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v)
    add(decal(caster, intake(-7.6, 7.6, -11.9, -9.6), None, (-1, 0, 0), 0.05, (48, 10)), 'grille', mirror=False)
    add(decal(caster, intake(10.4, 15.4, -11.9, -9.9), None, (-1, 0, 0), 0.05, (24, 10)), 'grille')
    zs = D.BOTTOM(55.0)
    xs = 50.0 + caster.hit(np.array([50.0, 0.0, zs + 0.3]), np.array([1.0, 0, 0]))[0]
    add(outward(box((46.0, -17.5, zs - 0.45), (xs + 0.6, 17.5, zs + 0.05)), (50, 0, zs + 4)), 'under', mirror=False)
    # ---- tail: the light bar and four rings, the plate recess, diffuser and four pipes
    def bar(u, v):
        return (-80.0, -21.4 + 42.8 * u, -1.0 + 1.5 * v)
    add(decal(caster, bar, None, (1, 0, 0), 0.06, (26, 2)), 'tlamp', mirror=False)
    for yc in (12.0, 17.5):
        hits = [-80.0 + caster.hit(np.array([-80.0, yc + 2.3 * math.cos(a), -0.25 + 2.3 * math.sin(a)]),
                                   np.array([1.0, 0, 0]))[0] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        xc = min(hits)
        add(outward(cylinder((xc - 0.45, yc, -0.25), (max(hits) + 1.0, yc, -0.25), 2.35, 24, (True, False)),
                    (xc + 4, yc, -0.25)), 'trim')
        add(outward(torus((xc - 0.6, yc, -0.25), (1, 0, 0), 1.85, 0.36, 24, 8), (xc + 3, yc, -0.25)), 'tlamp')
        add(outward(disc((xc - 0.5, yc, -0.25), (-1, 0, 0), 1.05, 20), (xc + 3, yc, -0.25)), 'tlamp')
    def plate(u, v):
        return (-80.0, -6.0 + 12.0 * u, -7.2 + 2.6 * v)
    add(decal(caster, plate, None, (1, 0, 0), 0.04, (30, 10)), 'trim', mirror=False)
    for k in range(-3, 4):                                  # diffuser fins under the rising tail
        y = k * 4.6
        if abs(y) < 9:
            continue
        pts = []
        for x in np.linspace(-56.8, -47.0, 8):
            pts.append([(x, y - 0.15, D.BOTTOM(x) + 0.2), (x, y - 0.15, max(-13.4, D.BOTTOM(x) - 2.2))])
        fin = grid_tris(np.array(pts))
        add(np.concatenate([fin, fin[:, [0, 2, 1]] + np.array((0, 0.3, 0))]), 'under', mirror=False)
    for yc in (2.1, 6.3):
        t = caster.hit(np.array([-80.0, yc, -11.2]), np.array([1.0, 0, 0]))[0]
        xr = -80.0 + t
        add(outward(cylinder((xr - 1.0, yc, -11.2), (xr + 2.5, yc, -11.2), 1.25, 18), (xr, yc, -11.2)),
            'chrome')
        add(outward(disc((xr - 0.6, yc, -11.2), (-1, 0, 0), 1.05, 18), (xr + 2, yc, -11.2)), 'under')
    # ---- side: door handle slot, NACA on the haunch, mirrors
    def handle(u, v):
        return (-9.0 + 5.0 * u, 40.0, -1.7 + 0.7 * v)
    add(decal(caster, handle, None, (0, -1, 0), 0.04, (4, 1)), 'trim')
    def naca(u, v):
        x = -36.0 + 8.0 * u
        w = 0.5 + 1.3 * u
        return (x, 20.4 + (v - 0.5) * 2 * w, 30.0)
    add(decal(caster, naca, None, (0, 0, -1), 0.05, (8, 2), max_reach=30.0), 'grille')
    # ---- glass and its seals, laid over the shell
    # ---- glass. The A pillar is one band of constant width A_W (seen from
    # above) along a line from the cowl corner to the front of the roof rail;
    # the windscreen ends on its inner edge, the side glass on its outer edge,
    # and further back the side glass ends on the roof rail.
    A_W = 2.8
    X_ROOF, X_COWL = 9.2, D.GH_FRONT - 0.9
    y_roof = lambda x: D.ROOF_W(x) + 1.6 - A_W / 2          # rail centre line
    y_cowl = D.GH_BASE_W(X_COWL) - 1.2 - A_W / 2

    def pillar(x):
        """centre line of the A pillar and the roof rail (top view)"""
        if x <= X_ROOF:
            return y_roof(x)
        t = min((x - X_ROOF) / (X_COWL - X_ROOF), 1.0)
        return y_roof(X_ROOF) + (y_cowl - y_roof(X_ROOF)) * t

    A_SURF = 3.0                                             # pillar width on the surface

    def z_below_edge(sec, y_edge, dist):
        """height of the point `dist` down the canopy surface (round the section)
        from where it crosses y_edge: the outer edge of a band of constant width"""
        pts = np.array(sec[6:][::-1])                         # centre of the roof -> belt
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        arc = np.r_[0.0, np.cumsum(seg)]
        s0 = None
        for k in range(len(pts) - 1):
            (y0, z0), (y1, z1) = pts[k], pts[k + 1]
            if y0 <= y_edge < y1:
                s0 = arc[k] + seg[k] * (y_edge - y0) / (y1 - y0)
                break
        if s0 is None:
            return pts[-1][1]
        s1 = min(s0 + dist, arc[-1])
        return float(np.interp(s1, arc, pts[:, 1]))

    secs = {}
    A_SIDE = 2.6                                             # pillar width seen from the side

    def z_edge(x):
        """height of the windscreen's side edge at x"""
        pts = np.array(section_at(x)[6:][::-1])
        return float(np.interp(pillar(x) - A_W / 2, pts[:, 0], pts[:, 1]))

    def z_pillar_back(x):
        """the side glass's front edge: the windscreen edge moved back by A_SIDE
        across its own slope, so the pillar is one width from cowl to roof"""
        h = 0.5
        slope = (z_edge(x - h) - z_edge(x + h)) / (2 * h)     # rises towards the back
        return z_edge(x) - A_SIDE * math.sqrt(1 + slope * slope)

    # the side glass is shot at the canopy from out and above (along its slope),
    # not sideways: sideways rays graze the top of the canopy
    tilt = np.array((0.0, math.cos(math.radians(38)), math.sin(math.radians(38))))
    def section_at(x):
        key = round(x, 3)
        if key not in secs:
            secs[key] = D.section(x, NS - 6)
        return secs[key]

    def side_window(grow):
        x_front = X_COWL - 0.4
        def f(u, v):
            x = D.DLO_REAR - grow + (x_front - D.DLO_REAR + 2 * grow) * u
            xx = min(max(x, D.DLO_REAR), x_front)
            sec = section_at(xx)
            z0 = D.DLO_LOW(min(xx, D.DLO_FRONT)) - grow
            ztop = min(z_below_edge(sec, pillar(xx) - A_W / 2, A_SURF), z_pillar_back(xx)) + grow
            if xx < 2.0:
                ztop = min(ztop, D.DLO_TOP(xx) + grow)
            z1 = max(ztop, z0)
            z = z0 + (z1 - z0) * v
            y = D.width_at(sec[6:], z) or D.width_at(sec, z)
            return tuple(np.array((x, y, z)) + tilt * 12.0)
        return f
    add(decal(caster, side_window(0.45), None, -tilt, 0.03, (64, 10), max_reach=20.0), 'trim')
    add(decal(caster, side_window(0.0), None, -tilt, 0.06, (64, 10), max_reach=20.0), 'glass')

    def screen(grow):
        def f(u, v):
            x = X_ROOF - grow + (X_COWL - X_ROOF + 2 * grow) * u
            xx = min(max(x, X_ROOF), X_COWL)
            half = pillar(xx) - A_W / 2 + grow
            return (x, -half + 2 * half * v, 30.0)
        return f
    add(decal(caster, screen(0.5), None, (0, 0, -1), 0.03, (18, 40), max_reach=31.0), 'trim', mirror=False)
    add(decal(caster, screen(0.0), None, (0, 0, -1), 0.06, (18, 40), max_reach=31.0), 'glass', mirror=False)

    def rear_glass(grow):
        def f(u, v):
            x = -28.6 - grow + (13.4 + 2 * grow) * u
            xx = min(max(x, -28.6), -15.2)
            half = D.ROOF_W(xx) - 1.0 + grow
            return (x, -half + 2 * half * v, 30.0)
        return f
    add(decal(caster, rear_glass(0.45), None, (0, 0, -1), 0.03, (20, 24), max_reach=31.0), 'trim', mirror=False)
    add(decal(caster, rear_glass(0.0), None, (0, 0, -1), 0.06, (20, 24), max_reach=31.0), 'glass', mirror=False)
    for k in range(4):                                        # fins in the side scoop
        z = -2.6 - 1.6 * k
        x0, x1 = -14.8 - 0.2 * k, -21.8
        y = D.HALF_W(-18.0) - 1.2
        add(outward(box((x1, y - 1.2, z - 0.18), (x0, y + 0.4, z + 0.18)), (-18, 0, z)), 'trim')
    mx = D.DLO_FRONT - 3.0
    mz = D.DLO_LOW(mx) + 0.45                                 # on the belt line
    ys = 40.0 - caster.hit(np.array([mx, 40.0, mz - 0.45]), np.array([0, -1.0, 0]))[0]   # the door glass
    my = ys + 2.6
    pod = []
    for i in range(9):                                        # mirror pod: a small loft
        s = i / 8
        xx = mx - 1.6 + 3.4 * s
        r = 1.0 * math.sin(math.pi * min(max(s, 0.08), 0.92)) ** 0.6
        pod.append([(xx, my + 1.5 * math.cos(a) * r, mz + 0.75 * math.sin(a) * r)
                    for a in np.linspace(0, 2 * math.pi, 13)])
    add(outward(grid_tris(np.array(pod)), (mx, my, mz)), 'paint')
    add(outward(box((mx - 0.15, ys - 0.4, mz - 0.62), (mx + 0.55, my - 1.1, mz - 0.3)), (mx, ys - 3, mz - 0.46)), 'paint')
    add(outward(disc((mx - 1.65, my, mz), (-1, 0, 0), 0.75, 14), (mx + 1, my, mz)), 'chrome')
    # ---- optional rear wing (Q25_SPOILER=gt3rs: a big two element wing hung
    # from swan necks, carbon black)
    style = os.environ.get('Q25_SPOILER', '')
    if style:
        add(spoiler(style), 'trim', mirror=False)
        add(spoiler(style, part='mounts'), 'trim', mirror=False)
    # ---- engine louvres on the deck
    for k in range(6):
        def louvre(u, v, k=k):
            x = -34.0 - 2.2 * k - 1.1 * v
            return (x, -(8.6 - 0.35 * k) + 2 * (8.6 - 0.35 * k) * u, 30.0)
        add(decal(caster, louvre, None, (0, 0, -1), 0.05, (8, 1)), 'grille', mirror=False)
    # ---- interior (seen through the tinted glass)
    add(outward(box((7.0, -14.5, -2.0), (12.5, 14.5, 1.2)), (10, 0, -6)), 'interior', mirror=False)
    for ys in (8.0, -8.0):
        add(outward(box((-12.0, ys - 4.5, -9.0), (-4.0, ys + 4.5, -6.0)), (-8, ys, -12)), 'interior',
            mirror=False)
        add(outward(box((-12.5, ys - 4.0, -6.0), (-10.0, ys + 4.0, 3.8)), (-14, ys, 0)), 'interior',
            mirror=False)
    add(outward(torus((5.2, 8.0, 0.4), (1, 0, 0.35), 3.0, 0.45, 20, 6), (5.2, 8.0, 0.4)), 'interior', mirror=False)
    # ---- the wheel openings: arch over the wheel, straight sides down to the sill
    Z_SILL = -13.6

    def opening(ax, R, n_arc=64, n_leg=10):
        """(x, z, outward direction) round an opening, front leg -> arch -> rear leg"""
        pts = [(ax + R, z, (1.0, 0.0)) for z in np.linspace(Z_SILL, D.WHEEL_Z, n_leg, endpoint=False)]
        pts += [(ax + R * math.cos(t), D.WHEEL_Z + R * math.sin(t), (math.cos(t), math.sin(t)))
                for t in np.linspace(0.0, math.pi, n_arc)]
        pts += [(ax - R, z, (-1.0, 0.0)) for z in np.linspace(D.WHEEL_Z, Z_SILL, n_leg + 1)[1:]]
        return pts

    for ax in (D.AXLE_F, D.AXLE_R):                         # a rolled lip: a clean fender edge
        path = []
        for x, z, (dx, dz) in opening(ax, D.ARCH_R):
            sec = D.section(x, NS - 6)
            ys = D.width_at(sec, z + 0.3 * dz)
            if ys <= 0.0:                                      # over the shoulder: the widest point
                ys = max(y for y, _ in sec)
            path.append((x, ys - 0.2, z, dx, dz))
        rings = []
        for x, y, z, dx, dz in path:
            c, r_ = np.array((x, y, z)), np.array((dx, 0.0, dz))
            rings.append([c + 0.5 * (math.cos(a) * r_ + math.sin(a) * np.array((0, 1.0, 0)))
                          for a in np.linspace(0, 2 * math.pi, 9)])
        lip = grid_tris(np.array(rings))
        cen = np.array([p[:3] for p in path])
        lip = orient(lip, lambda cc, cen=cen: cen[np.argmin(((cc[:, None, :] - cen[None]) ** 2).sum(-1), axis=1)])
        add(lip, 'paint')
    # ---- wheel well tubs behind the openings (dark)
    for ax, tr, wid in ((D.AXLE_F, D.TRACK_F, 9.6), (D.AXLE_R, D.TRACK_R, 11.6)):
        # the tub round the tyre, inside the body: from the inner side of the
        # tyre out past the body side; an inner wall closes it
        y_in = tr - wid / 2 - 1.6
        prof = opening(ax, D.ARCH_R - 0.15, 28, 4)
        # several rows across, each kept under the bonnet / wing top (the valley
        # inside the wing crest dips below the arch)
        tops = {}

        def top_z(x, y):
            if x not in tops:
                p = np.array(D.section(x, NS - 6)[6:][::-1])
                k = int(np.argmax(p[:, 0]))
                tops[x] = p[:k + 1]
            p = tops[x]
            return float(np.interp(y, p[:, 0], p[:, 1])) if y <= p[-1, 0] else 1e9
        def y_out(x, z):
            # out to just inside the body side at that height (not past the shoulder)
            sec = D.section(x, NS - 6)
            w = D.width_at(sec, z)
            if w <= 0.0:
                w = max(y for y, _ in sec)
            return min(tr + wid / 2 + 1.2, max(w - 0.25, y_in + 1.0))
        rows = [[(x, y_in + (y_out(x, z) - y_in) * k, min(z, top_z(x, y_in + (y_out(x, z) - y_in) * k) - 0.6))
                 for x, z, _ in prof] for k in np.linspace(0.0, 1.0, 7)]
        tub = grid_tris(np.array(rows))
        tub = orient(tub, lambda cc, ax=ax: np.c_[np.full(len(cc), ax), cc[:, 1], np.full(len(cc), D.WHEEL_Z)])
        add(tub[:, [0, 2, 1]], 'under')                        # faces the wheel
        wall = np.array([[(ax, y_in, Z_SILL)] * len(prof), list(map(tuple, np.array(rows[0])))])
        add(outward(grid_tris(wall), (ax, y_in - 5, D.WHEEL_Z)), 'under')
    tris = [shell, mirror_y(shell)] + [t for t, _ in extra]
    mats_all = [mats, mats] + [np.array([m] * len(t), dtype=object) for t, m in extra]
    return np.concatenate(tris), np.concatenate(mats_all)
