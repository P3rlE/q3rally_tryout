#!/usr/bin/env python3
"""3D tyres and rims for Q3Rally.

Every car draws the same tyre model and the rim the player picked. Both are
built for a wheel of radius 64 and width 64 (x -32..32), centred on the axle,
in the wheel model space of the cars: +x out of the car, y forward, z down.
cgame and q3_ui scale them to the size of the car's own wheel.md3 (its bounds),
see engine/code/qcommon/rally_wheels.h. The rim paint takes the colour the
player picked (rgbGen entity), the polished and machined parts do not.

Writes:
  baseq3r/models/rims/tyre.md3            the tyre
  baseq3r/models/rims/<design>.md3        one rim per design (DESIGNS)
  baseq3r/models/rims/*.tga               tread, sidewall, metal, brake textures
  baseq3r/scripts/rims.shader

usage: python tools/carbuild/rims/make_wheels.py [design ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "mapobjects"))
import meshlib  # noqa: E402

OUT = os.path.join(ROOT, "baseq3r", "models", "rims")
SHADER_FILE = os.path.join(ROOT, "baseq3r", "scripts", "rims.shader")

R = 64.0            # tyre radius
HW = 32.0           # half the tyre width
RB = 0.72 * R       # bead: where tyre and rim meet
RI = RB - 3.0       # inside of the rim barrel, where the spokes end

TREAD = "models/rims/tread"
SIDEWALL = "models/rims/sidewall"
PAINT = "models/rims/paint"          # takes the player's rim colour
MACHINED = "models/rims/machined"    # diamond-cut faces, bare metal
CHROME = "models/rims/chrome"        # polished lip, cap
DARK = "models/rims/dark"            # barrel, back, nuts
BRAKE = "models/rims/brake"


# ---------------------------------------------------------------- geometry helpers

def to3(x, r, a):
    return (x, r * math.cos(a), r * math.sin(a))


def lathe_x(mesh, shader, prof, segs, phase=0.0, uv=None, prefer=(1.0, 0.25)):
    """Turn a (x, r) polyline around the x axis. Each band faces the side of
    the profile that points along prefer (x, r): (1, 0.25) = towards the
    viewer outside the car, (0, -1) = towards the axle (inside a barrel)."""
    pts = list(prof)
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        # one band per segment: flat shading across the profile keeps edges crisp
        dx, dr = x1 - x0, r1 - r0
        ln = math.hypot(dx, dr) or 1.0
        nx, nr = dr / ln, -dx / ln
        if nx * prefer[0] + nr * prefer[1] < 0:
            nx, nr = -nx, -nr
        verts, norms, sts, tris = [], [], [], []
        for s in range(segs + 1):
            a = phase + 2 * math.pi * s / segs
            for (x, r) in ((x0, r0), (x1, r1)):
                verts.append(to3(x, r, a))
                norms.append((nx, nr * math.cos(a), nr * math.sin(a)))
                if uv:
                    sts.append(uv(x, r, a))
                else:
                    sts.append((r * math.cos(a) / 128 + 0.5, r * math.sin(a) / 128 + 0.5))
        for s in range(segs):
            a, b, c, d = 2 * s, 2 * s + 1, 2 * s + 2, 2 * s + 3
            tris += [(a, b, d), (a, d, c)]
        mesh.add(shader, verts, norms, sts, tris)


def lathe_smooth(mesh, shader, prof, segs, uv=None):
    """Turn a (x, r) polyline with smooth normals (tyre)."""
    pts = list(prof)
    n = len(pts)
    seg_n = []
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        dx, dr = x1 - x0, r1 - r0
        ln = math.hypot(dx, dr) or 1.0
        seg_n.append((dr / ln, -dx / ln))
    vn = []
    for i in range(n):
        ns = [seg_n[j] for j in (i - 1, i) if 0 <= j < len(seg_n)]
        nx, nr = sum(q[0] for q in ns), sum(q[1] for q in ns)
        ln = math.hypot(nx, nr) or 1.0
        vn.append((nx / ln, nr / ln))
    verts, norms, sts, tris = [], [], [], []
    for s in range(segs + 1):
        a = 2 * math.pi * s / segs
        for i, (x, r) in enumerate(pts):
            verts.append(to3(x, r, a))
            nx, nr = vn[i]
            norms.append((nx, nr * math.cos(a), nr * math.sin(a)))
            sts.append(uv(x, r, a, i))
    for s in range(segs):
        for i in range(n - 1):
            a = s * n + i
            b, c, d = a + 1, a + n, a + n + 1
            tris += [(a, b, d), (a, d, c)]
    mesh.add(shader, verts, norms, sts, tris)


def quad(mesh, shader, p, nrm=None, uv_scale=1 / 64.0):
    """Flat quad/polygon (convex, ordered); normal from the points unless given."""
    P = np.array(p, float)
    n = np.cross(P[1] - P[0], P[2] - P[0])
    if nrm is not None:
        n = np.array(nrm, float)
    ln = np.linalg.norm(n)
    if ln < 1e-9:
        return
    n = n / ln
    sts = [(q[1] * uv_scale + 0.5, q[2] * uv_scale + 0.5) for q in P]
    tris = [(0, i, i + 1) for i in range(1, len(P) - 1)]
    mesh.add(shader, [tuple(q) for q in P], [tuple(n)] * len(P), sts, tris)


def loft(mesh, sections, shaders, closed=True):
    """Join cross sections (lists of 3D points, same count) with flat quads.
    shaders[k]: shader of the band between point k and k+1 of each section."""
    m = len(sections[0])
    for i in range(len(sections) - 1):
        A, B = sections[i], sections[i + 1]
        for k in range(m if closed else m - 1):
            k2 = (k + 1) % m
            p = [A[k], A[k2], B[k2], B[k]]
            sh = shaders[k]
            if sh is None:
                continue
            # outward normal: away from the section's centre
            c = np.mean(np.array(A), axis=0)
            P = np.array(p, float)
            n = np.cross(P[1] - P[0], P[3] - P[0])
            if np.linalg.norm(n) < 1e-9:
                n = np.cross(P[2] - P[1], P[3] - P[1])
            if np.dot(n, P.mean(axis=0) - c) < 0:
                n = -n
            quad(mesh, sh, p, nrm=n)


# ---------------------------------------------------------------- tyre

def tyre():
    mesh = meshlib.Mesh()
    # half profile from the bead over the sidewall to the middle of the tread
    side = [(26.5, RB + 0.5), (28.8, RB + 3.0), (30.6, RB + 7.0), (31.6, 0.80 * R), (31.8, 0.86 * R),
            (31.2, 0.92 * R), (29.6, 0.965 * R), (27.4, 0.99 * R)]
    tread = [(27.4, 0.99 * R), (24.0, R), (12.0, R + 0.2), (0.0, R + 0.3)]

    def side_uv(x, r, a, i):
        return (a / (2 * math.pi) * 8, (r - RB) / (R - RB))

    def tread_uv(x, r, a, i):
        return (a / math.pi * 6, 0.5 - x / 64.0)

    for sgn in (1, -1):
        sp = [(sgn * x, r) for x, r in side]
        tp = [(sgn * x, r) for x, r in tread]
        if sgn < 0:
            sp, tp = sp[::-1], tp[::-1]
            lathe_smooth(mesh, TREAD, tp, 64, tread_uv)
            lathe_smooth(mesh, SIDEWALL, sp, 64, side_uv)
        else:
            lathe_smooth(mesh, SIDEWALL, sp, 64, side_uv)
            lathe_smooth(mesh, TREAD, tp, 64, tread_uv)
    return mesh


# ---------------------------------------------------------------- rim parts

def lip_and_barrel(mesh, d):
    """Rim flange, lip down to the face, barrel, back closure."""
    lip = CHROME if d.get("lip", "chrome") == "chrome" else PAINT
    xf = d["face_x"]                                   # where the spokes meet the barrel
    prof = [(27.0, RB + 2.6), (28.6, RB + 1.6), (28.9, RB + 0.2), (28.2, RB - 1.2), (26.8, RB - 2.2),
            (26.0, RB - 2.9)]
    lathe_x(mesh, lip, prof, 64)
    # step down the lip to the face (deep lip designs show a polished band)
    lathe_x(mesh, lip if d.get("deep_lip") else DARK, [(26.0, RI), (xf + 1.0, RI)], 64, prefer=(0.0, -1.0))
    # barrel inside, seen through the spokes: normals point to the axle
    lathe_x(mesh, DARK, [(-27.0, RI), (xf + 1.0, RI)], 48, prefer=(0.0, -1.0))
    lathe_x(mesh, DARK, [(-28.0, RB + 1.5), (-27.0, RI)], 48, prefer=(1.0, -0.5))
    # back plate closing the wheel on the car side
    lathe_x(mesh, DARK, [(-26.0, 0.0), (-26.0, RI)], 32)


def brake(mesh, d):
    rd = 0.84 * RI
    lathe_x(mesh, BRAKE, [(-4.0, 14.0), (-4.0, rd), (-10.0, rd)], 48, prefer=(1.0, 1.0),
            uv=lambda x, r, a: (0.5 + r * math.cos(a) / (2 * rd), 0.5 + r * math.sin(a) / (2 * rd)))
    # hub hat
    lathe_x(mesh, DARK, [(-4.0, 14.0), (d["face_x"] - d["concave"] - 3.0, 12.0)], 24, prefer=(0.0, 1.0))


def hub(mesh, d):
    xh = d["face_x"] - d["concave"]                   # face height at the hub
    rh = d.get("hub_r", 13.0)
    shader = MACHINED if d.get("machined") else PAINT
    lathe_x(mesh, shader, [(xh - 1.5, rh), (xh, rh - 0.6), (xh + 0.3, rh - 2.0), (xh + 0.3, 7.5)], 40)
    # centre cap
    lathe_x(mesh, CHROME, [(xh + 0.3, 7.5), (xh + 1.6, 6.8), (xh + 2.3, 4.5), (xh + 2.5, 0.0)], 32)
    # lug nuts
    n = d.get("lugs", 5)
    rl = 0.68 * rh + 1.0
    for k in range(n):
        a0 = 2 * math.pi * (k + 0.5) / n + d.get("phase", 0.0)
        cy, cz = rl * math.cos(a0), rl * math.sin(a0)
        hexa = [(cy + 1.25 * math.cos(j * math.pi / 3), cz + 1.25 * math.sin(j * math.pi / 3)) for j in range(6)]
        top = [(xh + 1.6, y, z) for y, z in hexa]
        bot = [(xh - 0.5, y, z) for y, z in hexa]
        loft(mesh, [bot, top], [DARK] * 6)
        quad(mesh, DARK, top[::-1], nrm=(1, 0, 0))


def section(r, ac, hw, xt, thick, ch, k):
    """Cross section of a spoke at radius r: centre angle ac, half width hw
    (measured along the circle, so wide spokes follow it), top at x = xt,
    chamfer ch. Returns the ring of points and the band shaders' roles."""
    def p(s, x):
        a = ac + s / r
        return (x, r * math.cos(a), r * math.sin(a))
    ch = min(ch, hw * 0.45)
    top = [p(-hw + ch + (2 * hw - 2 * ch) * i / k, xt) for i in range(k + 1)]
    bot = [p(hw - 2 * hw * i / k, xt - thick) for i in range(k + 1)]
    return [p(-hw, xt - ch)] + top + [p(hw, xt - ch)] + bot, k


def face_x(d, r):
    """Height of the face at radius r: concave towards the hub."""
    r0, r1 = d.get("hub_r", 13.0), RI
    f = min(1.0, max(0.0, (r - r0) / (r1 - r0)))
    return d["face_x"] - d["concave"] * (1 - f) ** d.get("curve", 1.6)


def spokes(mesh, d):
    """Spoke families. Each family: count, width at hub and at the rim, twist
    (radians over the length), split (Y spokes: angle of each arm at the rim),
    bulge (extra width in the middle, negative = waist), phase."""
    top_shader = MACHINED if d.get("machined") else PAINT
    r0, r1 = d.get("hub_r", 13.0) - 1.5, RI + 1.2
    steps = d.get("steps", 12)
    for fam in d["spokes"]:
        n = fam["n"]
        arms = [0.0] if not fam.get("split") else [-1.0, 1.0]
        for k in range(n):
            a0 = 2 * math.pi * k / n + fam.get("phase", 0.0)
            wmax = max(fam["w0"], fam["w1"]) + max(0.0, fam.get("bulge", 0.0))
            k = max(1, int(math.ceil(wmax / 6.0)))       # top split along the arc for wide spokes
            for arm in arms:
                secs = []
                for i in range(steps + 1):
                    f = i / steps
                    r = r0 + (r1 - r0) * f
                    ac = a0 + fam.get("twist", 0.0) * f ** fam.get("twist_pow", 1.0)
                    if arm:
                        ac += arm * fam["split"] * max(0.0, (f - fam.get("split_at", 0.3)) /
                                                        (1 - fam.get("split_at", 0.3))) ** 1.3
                    w = fam["w0"] + (fam["w1"] - fam["w0"]) * f
                    w += fam.get("bulge", 0.0) * math.sin(math.pi * f)
                    if arm:
                        w *= fam.get("arm_w", 0.62) if f > fam.get("split_at", 0.3) else 1.0
                    xt = face_x(d, r) + fam.get("lift", 0.0)
                    sec, _ = section(r, ac, w / 2, xt, fam.get("thick", 5.0), fam.get("chamfer", 1.0), k)
                    secs.append(sec)
                # bands: chamfer, k top pieces, chamfer, side, k bottom pieces, side
                roles = [PAINT] + [top_shader] * k + [PAINT, PAINT] + [PAINT] * k + [PAINT]
                loft(mesh, secs, roles)


def ring(mesh, d, r_in, r_out, x_top, thick=4.0):
    shader = MACHINED if d.get("machined") else PAINT
    lathe_x(mesh, shader, [(x_top - thick, r_out), (x_top, r_out - 0.6), (x_top, r_in + 0.6)], 64)
    lathe_x(mesh, shader, [(x_top, r_in + 0.6), (x_top - thick, r_in)], 64, prefer=(0.3, -1.0))


def rim(d):
    mesh = meshlib.Mesh()
    lip_and_barrel(mesh, d)
    brake(mesh, d)
    hub(mesh, d)
    spokes(mesh, d)
    for rr in d.get("rings", []):
        ring(mesh, d, *rr)
    return mesh


# ---------------------------------------------------------------- designs

DESIGNS = {
    # cross-spoke mesh, after the classic two-piece motorsport mesh rims
    "mesh10": dict(face_x=22.0, concave=7.0, hub_r=12.0, deep_lip=True, lugs=5, steps=10,
                   spokes=[dict(n=10, w0=3.8, w1=3.0, twist=0.63, thick=4.0, chamfer=0.6),
                           dict(n=10, w0=3.8, w1=3.0, twist=-0.63, thick=4.0, chamfer=0.6, lift=-0.3)],
                   rings=[(RI - 3.0, RI + 0.5, 21.6, 3.0)]),
    # classic five spoke, after the star-shaped sports rims
    "star5": dict(face_x=24.0, concave=5.0, hub_r=13.0, lugs=5, steps=12, machined=False,
                  spokes=[dict(n=5, w0=14.0, w1=10.0, bulge=-2.0, twist=0.0, thick=5.5, chamfer=1.6)]),
    # aero disc with five windows, after the 90s turbine/aero rims
    "aero5": dict(face_x=24.5, concave=3.0, hub_r=13.5, lugs=5, steps=14, machined=True, phase=math.pi / 5,
                  spokes=[dict(n=5, w0=2 * math.pi * 11.5 / 5, w1=2 * math.pi * (RI + 1.2) / 5,
                               bulge=-16.0, twist=0.25, thick=5.0, chamfer=1.2)]),
}


# ---------------------------------------------------------------- textures and shaders

def noise(size, cells, seed):
    return meshlib.noise(size, cells, seed)


def textures():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(5)
    S = 256
    # sidewall: rubber, a little lighter on the bulge, subtle moulding rings
    v = np.linspace(0, 1, S)[:, None] * np.ones((1, S))
    base = 0.13 + 0.05 * np.sin(np.pi * v) + 0.02 * noise(S, 16, 3)
    base -= 0.03 * ((np.abs(v - 0.18) < 0.01) | (np.abs(v - 0.9) < 0.008))
    img = np.clip(np.stack([base, base, base * 1.02], -1), 0, 1)
    meshlib.write_tga(os.path.join(OUT, "sidewall.tga"), (img * 255).astype(np.uint8))
    # tread: blocks with a centre groove, two lateral grooves and sipes (u around, v across)
    W, H = 256, 128
    u = np.arange(W)[None, :] * np.ones((H, 1))
    vv = np.arange(H)[:, None] * np.ones((1, W)) / H
    g = np.full((H, W), 0.16)
    g -= 0.02 * noise(W, 16, 7)[:H, :W]
    grooves = (np.abs(vv - 0.5) < 0.03) | (np.abs(vv - 0.27) < 0.022) | (np.abs(vv - 0.73) < 0.022)
    g[grooves] = 0.05
    shoulder = (vv < 0.14) | (vv > 0.86)
    sipe = ((u + (vv * 40).astype(int)) % 32 < 3) & ~grooves
    g[sipe & ~shoulder] = 0.08
    g[((u % 32) < 4) & shoulder] = 0.06
    img = np.stack([g, g, g * 1.03], -1)
    meshlib.write_tga(os.path.join(OUT, "tread.tga"), (np.clip(img, 0, 1) * 255).astype(np.uint8))
    # metal: light grey, fine brushed noise; alpha = how much of the paint covers the reflection
    n = noise(S, 64, 11)
    m = 0.90 + 0.06 * n
    a = np.full((S, S), 0.85)
    img = np.dstack([m, m, m * 1.01, a])
    meshlib.write_tga(os.path.join(OUT, "metal.tga"), (np.clip(img, 0, 1) * 255).astype(np.uint8))
    # machined: brighter, concentric cutting rings (planar uv centred on the axle)
    yy, xx = np.mgrid[0:S, 0:S] / S - 0.5
    rr = np.hypot(xx, yy)
    m = 0.90 + 0.07 * np.sin(rr * 900) * 0.5 + 0.03 * n
    a = np.full((S, S), 0.7)
    img = np.dstack([m, m, m * 1.01, a])
    meshlib.write_tga(os.path.join(OUT, "machined.tga"), (np.clip(img, 0, 1) * 255).astype(np.uint8))
    # brake disc: dark steel, polished friction ring, slots
    ang = np.arctan2(yy, xx)
    d = 0.30 + 0.05 * n
    ring = (rr > 0.2) & (rr < 0.49)
    d[ring] = 0.48 + 0.08 * np.sin(rr[ring] * 600) + 0.04 * n[ring]
    slot = ring & (np.abs(((ang * 6 / np.pi + rr * 14) % 1.0) - 0.5) < 0.04)
    d[slot] = 0.2
    img = np.dstack([d, d * 0.98, d * 0.96])
    meshlib.write_tga(os.path.join(OUT, "brake.tga"), (np.clip(img, 0, 1) * 255).astype(np.uint8))
    # dark: barrel, nuts, back
    d = 0.22 + 0.04 * n
    meshlib.write_tga(os.path.join(OUT, "dark.tga"), (np.clip(np.dstack([d, d, d]), 0, 1) * 255).astype(np.uint8))


SHADERS = """// Generated by tools/carbuild/rims/make_wheels.py - do not edit.
// 3D tyres and rims. models/rims/paint takes the player's rim colour (rgbGen entity).

models/rims/tread
{
	{
		map models/rims/tread.tga
		rgbGen lightingDiffuse
	}
}

models/rims/sidewall
{
	{
		map models/rims/sidewall.tga
		rgbGen lightingDiffuse
	}
}

models/rims/paint
{
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/metal.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen entity
	}
}

models/rims/machined
{
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/machined.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
}

models/rims/chrome
{
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/machined.tga
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.08 0.08 0.08 )
	}
}

models/rims/dark
{
	{
		map models/rims/dark.tga
		rgbGen lightingDiffuse
	}
}

models/rims/brake
{
	{
		map models/rims/brake.tga
		rgbGen lightingDiffuse
	}
}
"""


def main():
    names = sys.argv[1:] or list(DESIGNS)
    textures()
    with open(SHADER_FILE, "w", newline="\n") as f:
        f.write(SHADERS)
    info = meshlib.write_md3(os.path.join(OUT, "tyre.md3"), "tyre", tyre())
    print("tyre: %d surfaces, %d verts, %d tris" % info[:3])
    for name in names:
        info = meshlib.write_md3(os.path.join(OUT, name + ".md3"), name, rim(DESIGNS[name]))
        print("%s: %d surfaces, %d verts, %d tris" % ((name,) + info[:3]))


if __name__ == "__main__":
    main()
