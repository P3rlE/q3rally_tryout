"""Project 25: the design of the birthday car as curves (game units).

x forward (nose at +), y left, z up. The same curves drive the blueprint
(blueprint.py) and later the body mesh.

Proportions: a low mid-engined coupe with a short nose and a fastback; 116
long, 54 wide over the rear haunches, 27 high. The wheels: 18 radius arches.
"""
import math

# scale for the drawings: 25 units to the metre (the game cars are 110-117 long)
UNITS_PER_M = 25.0

GROUND = -17.6
WHEEL_R = 8.6            # tyre radius
RIM_R = 6.4
WHEEL_Z = GROUND + WHEEL_R
AXLE_F, AXLE_R = 34.5, -33.5
TRACK_F, TRACK_R = 18.4, 19.2     # half tracks (wheel centres)
ARCH_R = 10.1


def spline(pts):
    """Monotone cubic through (x, v) points, x ascending; returns f(x)."""
    xs = [p[0] for p in pts]
    vs = [p[1] for p in pts]
    n = len(pts)
    d = [(vs[i + 1] - vs[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2
    for i in range(n - 1):                      # Fritsch-Carlson limiter
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        s = a * a + b * b
        if s > 9:
            t = 3 / math.sqrt(s)
            m[i], m[i + 1] = t * a * d[i], t * b * d[i]

    def f(x):
        if x <= xs[0]:
            return vs[0] + m[0] * (x - xs[0])
        if x >= xs[-1]:
            return vs[-1] + m[-1] * (x - xs[-1])
        i = max(k for k in range(n - 1) if xs[k] <= x)
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]
    return f


X_REAR, X_NOSE = -58.0, 58.0

# side view: the top line over the middle of the car (nose, bonnet with its
# bulge, windscreen, roof, fastback, ducktail) and the underside
TOP = spline([(-58.0, -3.0), (-56.5, 1.6), (-53.0, 3.6), (-50.0, 3.9), (-46.0, 3.1), (-38.0, 3.6), (-28.0, 6.4),
              (-16.0, 9.2), (-6.0, 10.2), (2.0, 9.7), (8.0, 7.2), (14.0, 3.4), (19.0, 0.8), (30.0, 0.3),
              (40.0, -0.6), (47.0, -2.2), (52.5, -4.6), (56.5, -7.4), (58.0, -9.6)])
BOTTOM = spline([(-58.0, -9.0), (-55.0, -13.2), (-50.0, -14.6), (-40.0, -15.2), (40.0, -15.2), (52.0, -14.9),
                 (56.0, -14.2), (58.0, -12.0)])
# the shoulder: the height of the belt crease, and the half width there
BELT_Z = spline([(-58.0, -4.0), (-50.0, 2.2), (-42.0, 2.0), (-33.0, 1.6), (-22.0, 0.6), (-8.0, 0.2), (8.0, 0.0),
                 (20.0, -0.8), (34.0, -1.6), (48.0, -3.4), (56.0, -6.0), (58.0, -8.0)])
HALF_W = spline([(-58.0, 19.8), (-54.0, 23.4), (-44.0, 24.8), (-34.0, 25.1), (-24.0, 24.0), (-14.0, 22.2),
                 (-4.0, 21.7), (8.0, 21.9), (20.0, 22.6), (32.0, 23.4), (42.0, 23.0), (50.0, 21.6), (55.0, 19.0),
                 (58.0, 14.8)])
# greenhouse: from the windscreen foot (x 19) to the rear of the fastback glass
GH_FRONT, GH_REAR = 19.0, -30.0
GH_BASE_W = spline([(-30.0, 13.6), (-20.0, 17.0), (-8.0, 18.4), (4.0, 18.6), (12.0, 17.8), (19.0, 16.4)])
ROOF_W = spline([(-30.0, 8.2), (-20.0, 11.8), (-8.0, 13.8), (2.0, 14.0), (10.0, 13.0), (19.0, 11.0)])
# side glass (DLO) in the side view: lower edge, upper edge
DLO_FRONT, DLO_REAR = 14.5, -24.0
DLO_LOW = spline([(-24.0, 3.6), (-12.0, 2.4), (0.0, 2.0), (14.5, 2.4)])
DLO_TOP = spline([(-24.0, 4.6), (-16.0, 8.0), (-6.0, 9.2), (2.0, 8.8), (8.0, 6.6), (14.5, 3.0)])


def smoothstep(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def cabin_blend(x):
    """0 over the bonnet and the engine deck, 1 in the greenhouse."""
    return smoothstep(GH_REAR, GH_REAR + 9.0, x) * (1 - smoothstep(GH_FRONT - 6.0, GH_FRONT + 1.0, x))


# bonnet scoop between the wing crests: low at the windscreen, its mouth
# open to the front
SCOOP_X0, SCOOP_MOUTH, SCOOP_H, SCOOP_W = 21.0, 43.0, 1.7, 6.2


def scoop_height(x, y):
    """Lift of the bonnet by the scoop at (x, y)."""
    if not SCOOP_X0 < x < SCOOP_MOUTH + 1.2:
        return 0.0
    if x <= SCOOP_MOUTH:
        along = smoothstep(SCOOP_X0, SCOOP_MOUTH - 4.0, x)
    else:
        along = 1 - smoothstep(SCOOP_MOUTH, SCOOP_MOUTH + 1.2, x)
    half = SCOOP_W * (0.85 + 0.15 * smoothstep(SCOOP_X0, SCOOP_MOUTH, x))
    across = 1 - smoothstep(half - 1.6, half + 0.4, abs(y))
    return SCOOP_H * along * across


def section(x, n=24):
    """Right half of the cross-section at x, from the bottom centre round the
    side to the top centre: [(y, z)]. Always the same number of points (a grid
    for the body mesh): 6 below the belt, n above it."""
    zb, zt, zbelt, w = BOTTOM(x), TOP(x), BELT_Z(x), HALF_W(x)
    pts = [(0.0, zb), (w - 3.0, zb), (w - 0.8, zb + 2.0),
           (w, zb + 4.0 + 0.45 * (zbelt - zb - 4.0)), (w + 0.2, zbelt - 0.8), (w, zbelt)]
    g = cabin_blend(x)
    # front: the bonnet spreads out wide and nearly as high as the wings; the
    # wings only peek out over the wheels (a little like a Corvette)
    fr = smoothstep(16.0, 24.0, x)
    bump = math.exp(-((x - AXLE_F) / 13.0) ** 2)
    zf = zt + 0.3 + 1.5 * bump                     # wing crest (clears the arch over the tyre)
    fy = [w, w - 1.2, w - 3.4, w - 6.2, w - 9.0, 0.0]
    fz = [zbelt, zf - 0.5, zf, zf - 0.45 * bump - 0.15, zt + 0.05, zt]
    gw = GH_BASE_W(min(max(x, GH_REAR), GH_FRONT))
    rw = ROOF_W(min(max(x, GH_REAR), GH_FRONT))
    for k in range(1, n + 1):
        t = k / n
        # bonnet / deck: one crown from the shoulder to the middle
        yd = w * (1 - t) ** 0.9 * (1 - 0.06 * t)
        zd = zbelt + (zt - zbelt) * math.sin(t * math.pi / 2) ** 0.8
        if fr > 0:
            # piecewise smooth through the wing crest and over the wide bonnet
            knots = [0.0, 0.07, 0.17, 0.30, 0.45, 1.0]
            i = max(k for k in range(len(knots) - 1) if knots[k] <= t) if t < 1 else len(knots) - 2
            u = (t - knots[i]) / (knots[i + 1] - knots[i])
            u = u * u * (3 - 2 * u)
            yf = fy[i] + (fy[i + 1] - fy[i]) * u
            if i == 4:                              # bonnet crown to the middle
                v = (t - 0.45) / 0.55
                yf = fy[4] * (1 - v) ** 0.85
                zfv = fz[4] + (zt - fz[4]) * math.sin(v * math.pi / 2)
            else:
                zfv = fz[i] + (fz[i + 1] - fz[i]) * u
            yd = yd + (yf - yd) * fr
            zd = zd + (zfv - zd) * fr
        # greenhouse: shoulder in to the glass, glass leaning in, roof crown
        if t < 0.15:
            u = t / 0.15
            yg = w + (gw - w) * u
            zg = zbelt + 1.0 * math.sin(u * math.pi / 2)
        elif t < 0.75:
            u = (t - 0.15) / 0.6
            yg = gw + (rw - gw) * u ** 1.1
            zg = zbelt + 1.0 + (zt - 1.6 - zbelt - 1.0) * math.sin(u * math.pi / 2)
        else:
            u = (t - 0.75) / 0.25
            yg = rw * (1 - u) ** 1.2
            zg = zt - 1.6 + 1.6 * math.sin(u * math.pi / 2)
        y_ = max(yd + (yg - yd) * g, 0.0)
        z_ = zd + (zg - zd) * g
        pts.append((y_, z_ + scoop_height(x, y_) * (1 - g)))
    return pts


def width_at(pts, z):
    """Largest half width of a section polyline at height z (0 if none)."""
    best = 0.0
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if (z0 - z) * (z1 - z) <= 0 and z0 != z1:
            t = (z - z0) / (z1 - z0)
            best = max(best, y0 + (y1 - y0) * t)
    return best
