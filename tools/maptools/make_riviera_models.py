#!/usr/bin/env python3
"""Props for q3r_riviera "Riviera Run": the lighthouse with the keeper's house
and the fishing boats in the harbour, models and their textures.

    python3 tools/maptools/make_riviera_models.py [--out baseq3r]

Everything is generated here (own content, GPL like the game).

  models/mapobjects/q3r_riviera/
    lighthouse.md3     HALF size with the origin 500 above the tower foot:
                       misc_model at foot + 500 with modelscale 2.
                       Tower on its octagonal stone plinth, gallery with railing,
                       lantern room and dome, the keeper's house beside it.
                       Tower axis at x 0 y 0; the plinth goes to 40 below the foot.
                       The house stands at x 140..460, y 140..380. make_riviera.py
                       keeps the old brushes as clip, so collision and the bot AAS
                       stay the same.
    gozzo_<colour>.md3 small double-ended boat (L 360, W 124) with a lateen rig,
                       colours blue, green, red, yellow.
    trawler_<colour>.md3  fishing boat (L 540, W 176) with wheelhouse, mast and
                       tyre fenders, colours blue, red.
                       Boats: origin at the waterline amidships, bow along +x.
Shaders lh_glass and lh_lens (glowing lens) are written by make_riviera.py into
scripts/q3r_riviera.shader. Needs numpy and Pillow.
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "koth"))
sys.path.insert(0, HERE)
from make_koth_models import Mesh, grid, noise, write_md3  # noqa: E402
from make_figure8_models import beam, box, quad  # noqa: E402

DIR = "models/mapobjects/q3r_riviera"
ROOF = "textures/q3r_building/roof3"
BOAT_COLOURS = {"blue": (34, 86, 160), "green": (30, 120, 84), "red": (176, 44, 36), "yellow": (222, 170, 40)}
TRAWLER_COLOURS = {"blue": (28, 70, 132), "red": (150, 36, 30)}


# ---------------------------------------------------------------- textures

def _img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def streaks(size, seed, strength):
    """Vertical rain streaks: darker runs from the top, uneven."""
    rnd = np.random.default_rng(seed)
    s = np.zeros((size, size))
    for _ in range(size // 6):
        x = rnd.integers(0, size)
        y0 = rnd.integers(0, size)
        ln = rnd.integers(size // 8, size // 2)
        w = rnd.integers(1, 4)
        ys = np.arange(y0, y0 + ln) % size
        fade = np.linspace(1, 0, ln) ** 1.5
        for k in range(w):
            s[ys, (x + k) % size] += fade * rnd.uniform(0.4, 1.0)
    s = np.array(_img(s * 255).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    return s * strength


def stucco(rgb, seed, size=512, dirt=26.0):
    """Lime render: blotchy, a little grainy, streaked by rain."""
    n = noise(size, 5, seed) * 0.6 + noise(size, 24, seed + 1) * 0.4
    grain = np.random.default_rng(seed + 2).random((size, size)) * 0.06
    img = np.ones((size, size, 3)) * np.array(rgb, float)
    img *= (0.90 + 0.12 * n + grain)[..., None]
    img -= (streaks(size, seed + 3, dirt))[..., None]
    return img


def masonry(seed, size=512, rgb=(196, 178, 146), rows=8, cols=4):
    """Ashlar blocks in a sandy limestone with recessed mortar joints."""
    rnd = np.random.default_rng(seed)
    img = np.ones((size, size, 3)) * np.array(rgb, float)
    img *= (0.86 + 0.2 * noise(size, 12, seed))[..., None]
    rh = size // rows
    for r in range(rows):
        off = (r % 2) * (size // cols // 2)
        img[r * rh:(r + 1) * rh] *= rnd.uniform(0.90, 1.06)
        for c in range(cols + 1):
            x = (c * size // cols + off) % size
            tint = rnd.uniform(0.86, 1.08)
            x1 = min(size, x + size // cols)
            img[r * rh:(r + 1) * rh, x:x1] *= tint
            img[r * rh:(r + 1) * rh, max(0, x - 2):x + 2] = (118, 108, 92)
        img[r * rh:r * rh + 3] = (118, 108, 92)
    img -= streaks(size, seed + 5, 18)[..., None]
    return img


def painted_metal(rgb, seed, size=128):
    img = np.ones((size, size, 3)) * np.array(rgb, float)
    img *= (0.88 + 0.16 * noise(size, 8, seed))[..., None]
    rnd = np.random.default_rng(seed)
    im = _img(img)
    d = ImageDraw.Draw(im)
    for _ in range(14):                                     # rust spots
        x, y = rnd.integers(0, size, 2)
        r = rnd.integers(1, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(112, 62, 34))
    return np.array(im.filter(ImageFilter.GaussianBlur(0.6)), float)


def window_tex(size=(128, 192), frame=(238, 236, 228)):
    """Small window: white frame and glazing bars, dark panes with a sky glint."""
    w, h = size
    img = np.zeros((h, w, 3))
    yy = (1 - np.linspace(0, 1, h)) ** 3
    img[:] = np.array((24, 30, 38), float)[None, None, :] + np.array((60, 54, 50), float)[None, None, :] * yy[:, None, None]
    f = 12
    img[:f], img[-f:], img[:, :f], img[:, -f:] = frame, frame, frame, frame
    img[:, w // 2 - 4:w // 2 + 4] = frame
    img[h // 2 - 4:h // 2 + 4] = frame
    img[h // 4 - 3:h // 4 + 3] = frame
    img[3 * h // 4 - 3:3 * h // 4 + 3] = frame
    return img


def shutter_tex(rgb, size=(128, 192)):
    """A pair of closed louvred shutters with their frame."""
    w, h = size
    img = np.ones((h, w, 3)) * np.array(rgb, float)
    for y in range(10, h - 10, 8):                          # louvres: light top edge, dark under
        img[y:y + 2, 8:w - 8] *= 1.25
        img[y + 5:y + 8, 8:w - 8] *= 0.62
    img[:, w // 2 - 2:w // 2 + 2] *= 0.45
    img[:8], img[-8:] = img[:8] * 0.8, img[-8:] * 0.8
    img[:, :8], img[:, -8:] = img[:, :8] * 0.8, img[:, -8:] * 0.8
    img *= (0.9 + 0.12 * noise(max(w, h), 6, 31)[:h, :w])[..., None]
    return img


def door_tex(rgb, size=(128, 256)):
    w, h = size
    img = np.ones((h, w, 3)) * np.array(rgb, float)
    for x in range(10, w - 10, 18):                          # vertical boards
        img[:, x:x + 2] *= 0.6
    img[:10], img[:, :10], img[:, -10:] = (226, 222, 210), (226, 222, 210), (226, 222, 210)
    img[int(h * 0.52):int(h * 0.55), w - 34:w - 22] = (196, 170, 90)   # brass handle
    img *= (0.9 + 0.12 * noise(max(w, h), 8, 32)[:h, :w])[..., None]
    return img


def glass_tex(size=128):
    """Lantern glazing: faint, with a brighter sky reflection band (added)."""
    yy = np.linspace(0, 1, size)[:, None] * np.ones((1, size))
    xx = np.linspace(0, 1, size)[None, :] * np.ones((size, 1))
    v = 34 + 70 * np.exp(-((xx - yy * 0.6 - 0.2) / 0.12) ** 2)
    return np.dstack([v * 0.9, v * 0.95, v * 1.05])


def lens_tex(size=128):
    """Fresnel lens: bright core, prism rings."""
    yy, xx = np.mgrid[0:size, 0:size] / (size - 1)
    r = np.abs(yy - 0.5) * 2
    rings = 0.75 + 0.25 * np.cos(r * 40)
    core = np.exp(-(r / 0.55) ** 2)
    v = 255 * np.clip(0.35 + 0.75 * core * rings, 0, 1.2)
    return np.dstack([v, v * 0.93, v * 0.74])


def hull_tex(rgb, seed, size=256):
    """Boat side, top (v 0) to keel (v 1): wooden rubbing strake, coloured
    sheer band, white topside, a thin waterline stripe, red antifouling."""
    img = np.ones((size, size, 3))
    rows = [(0.00, 0.07, (120, 82, 50)), (0.07, 0.20, rgb), (0.20, 0.23, (240, 238, 230)),
            (0.23, 0.56, (238, 236, 228)), (0.56, 0.59, (30, 30, 34)), (0.59, 1.0, (140, 52, 40))]
    for a, b, c in rows:
        img[int(a * size):int(b * size)] = c
    img *= (0.88 + 0.14 * noise(size, 10, seed))[..., None]
    img -= streaks(size, seed + 7, 20)[..., None] * (np.linspace(0, 1, size)[:, None, None] < 0.56)
    for x in range(0, size, 32):                           # plank seams
        img[:, x] *= 0.86
    return img


def planks(seed, size=256, rgb=(150, 112, 72)):
    img = np.ones((size, size, 3)) * np.array(rgb, float)
    img *= (0.84 + 0.2 * noise(size, 6, seed))[..., None]
    grain = noise(size, 48, seed + 1)
    img *= (0.92 + 0.12 * grain)[..., None]
    for y in range(0, size, 32):
        img[y:y + 2] *= 0.55
    return img


def canvas(seed, size=128):
    img = np.ones((size, size, 3)) * np.array((226, 216, 192), float)
    img *= (0.86 + 0.16 * noise(size, 6, seed))[..., None]
    for y in range(0, size, 16):
        img[y:y + 2] *= 0.8
    return img


def cabin_tex(seed, size=(256, 128)):
    """Wheelhouse side: white with a row of dark windows."""
    w, h = size
    img = np.ones((h, w, 3)) * np.array((236, 234, 226), float)
    for x in range(14, w - 40, 60):
        img[24:72, x:x + 44] = (28, 36, 46)
        img[24:30, x:x + 44] = (70, 84, 96)
    img[h - 16:] = (150, 150, 150)
    img *= (0.9 + 0.12 * noise(w, 8, seed)[:h, :w])[..., None]
    return img


def rubber(seed, size=64):
    return np.ones((size, size, 3)) * 30 * (0.8 + 0.4 * noise(size, 8, seed))[..., None]


def write_textures(out):
    d = os.path.join(out, DIR)
    os.makedirs(d, exist_ok=True)
    def save(name, arr, q=90):
        _img(arr).save(os.path.join(d, name + ".jpg"), quality=q)
    save("lh_stucco", stucco((226, 222, 212), 101))
    save("lh_band", stucco((178, 38, 30), 102, dirt=14))
    save("lh_stone", masonry(103))
    save("lh_metal", painted_metal((40, 74, 60), 104))
    save("lh_white", painted_metal((228, 226, 218), 105))
    save("lh_dome", stucco((78, 132, 112), 106, size=256, dirt=30))
    save("lh_window", window_tex())
    save("lh_door", door_tex((44, 88, 70)))
    save("lh_glass", glass_tex())
    save("lh_lens", lens_tex())
    save("house_wall", stucco((228, 198, 150), 107))
    save("house_shutter", shutter_tex((52, 104, 78)))
    for name, rgb in BOAT_COLOURS.items():
        save(f"hull_{name}", hull_tex(rgb, 120 + len(name)))
    for name, rgb in TRAWLER_COLOURS.items():
        save(f"hull_trawler_{name}", hull_tex(rgb, 140 + len(name)))
    save("boat_wood", planks(150))
    save("boat_deck", planks(151, rgb=(176, 146, 104)))
    save("boat_sail", canvas(152))
    save("boat_cabin", cabin_tex(153))
    save("boat_rubber", rubber(154))


# ---------------------------------------------------------------- shapes

def cone(m, shader, r0, r1, z0, z1, segs, u_rep, v_scale=256.0, phase=0.0, c=(0.0, 0.0)):
    """Side of a truncated cone around a vertical axis through c."""
    slope = (r0 - r1) / max(z1 - z0, 1e-6)
    nz = slope / math.hypot(1, slope)
    nr = 1 / math.hypot(1, slope)
    P, N, U, V = [], [], [], []
    for r, z in ((r0, z0), (r1, z1)):
        P.append([(c[0] + r * math.cos(phase + 2 * math.pi * s / segs), c[1] + r * math.sin(phase + 2 * math.pi * s / segs), z)
                  for s in range(segs + 1)])
        N.append([(nr * math.cos(phase + 2 * math.pi * s / segs), nr * math.sin(phase + 2 * math.pi * s / segs), nz)
                  for s in range(segs + 1)])
        U.append([u_rep * s / segs for s in range(segs + 1)])
        V.append([-z / v_scale] * (segs + 1))
    grid(m, shader, P, N, U, V)


def disc(m, shader, r, z, segs, up=True, uv=128.0, phase=0.0, c=(0.0, 0.0), r_in=0.0):
    """Flat ring (r_in > 0) or disc."""
    n = (0, 0, 1 if up else -1)
    verts, sts, tris = [], [], []
    for s in range(segs + 1):
        a = phase + 2 * math.pi * s / segs
        for rr in (r_in, r):
            p = (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), z)
            verts.append(p)
            sts.append((p[0] / uv, p[1] / uv))
    for s in range(segs):
        a, b, cc, d = 2 * s, 2 * s + 1, 2 * s + 2, 2 * s + 3
        tris += [(a, b, d), (a, d, cc)]
    m.add(shader, verts, [n] * len(verts), sts, tris)


def lathe_pts(m, shader, pts, segs, u_rep, v_scale=128.0, c=(0.0, 0.0)):
    """Surface of revolution from (r, z) points (bottom to top), smooth normals."""
    P, N, U, V = [], [], [], []
    acc = 0.0
    for i, (r, z) in enumerate(pts):
        if i:
            acc += math.hypot(r - pts[i - 1][0], z - pts[i - 1][1])
        a0 = pts[max(i - 1, 0)]
        a1 = pts[min(i + 1, len(pts) - 1)]
        dr, dz = a1[0] - a0[0], a1[1] - a0[1]
        ln = math.hypot(dr, dz) or 1
        nr, nz = dz / ln, -dr / ln
        P.append([(c[0] + r * math.cos(2 * math.pi * s / segs), c[1] + r * math.sin(2 * math.pi * s / segs), z)
                  for s in range(segs + 1)])
        N.append([(nr * math.cos(2 * math.pi * s / segs), nr * math.sin(2 * math.pi * s / segs), nz)
                  for s in range(segs + 1)])
        U.append([u_rep * s / segs for s in range(segs + 1)])
        V.append([acc / v_scale] * (segs + 1))
    grid(m, shader, P, N, U, V)


def panel(m, shader, center, right, up, w, h, out, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Quad facing `out`, w along `right`, h along `up` (bottom-left first, uv v down)."""
    c, r, u = np.array(center, float), np.array(right, float), np.array(up, float)
    p = [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]
    (u0, v0), (u1, _), (_, v1), _ = uvs
    quad(m, shader, [tuple(q) for q in p], tuple(out), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])


def obox(m, shader, center, right, up, hw, hd, hh, uv=64.0):
    """Oriented box: half sizes hw along right, hd along the third axis, hh along up."""
    c = np.array(center, float)
    r = np.array(right, float) / np.linalg.norm(right)
    u = np.array(up, float) / np.linalg.norm(up)
    f = np.cross(u, r)
    for n, a, b, ha, hb, d in ((f, r, u, hw, hh, hd), (-f, -r, u, hw, hh, hd), (r, -f, u, hd, hh, hw),
                               (-r, f, u, hd, hh, hw), (u, r, f, hw, hd, hh), (-u, r, -f, hw, hd, hh)):
        cc = c + n * d
        pts = [cc - a * ha - b * hb, cc + a * ha - b * hb, cc + a * ha + b * hb, cc - a * ha + b * hb]
        quad(m, shader, [tuple(q) for q in pts], tuple(n),
             [(0, 2 * hb / uv), (2 * ha / uv, 2 * hb / uv), (2 * ha / uv, 0), (0, 0)])


# ---------------------------------------------------------------- lighthouse

def lighthouse():
    m = Mesh()
    S, B, ST, MT, WH = (f"{DIR}/lh_stucco", f"{DIR}/lh_band", f"{DIR}/lh_stone", f"{DIR}/lh_metal",
                        f"{DIR}/lh_white")
    oct_phase = math.radians(22.5)
    # octagonal plinth (as the clip brush: r 150 at the corners... the octagon of
    # make_riviera has its faces at 22.5 + 45 k, corners at 0, 45, ...)
    rc = 150 / math.cos(math.radians(22.5))
    cone(m, ST, rc + 4, rc, -40, 70, 8, 8, 128, phase=0.0)
    cone(m, ST, rc + 8, rc + 8, 70, 82, 8, 8, 64, phase=0.0)          # coping stones
    disc(m, ST, rc + 8, 82, 8, uv=96, phase=0.0, r_in=0.0)
    disc(m, ST, rc + 8, 70, 8, up=False, uv=96, phase=0.0, r_in=rc)
    # tower: tapering, white with the red band
    segs = 32
    cone(m, S, 112, 106, 82, 520, segs, 4, 256)
    cone(m, B, 112, 110, 520, 600, segs, 4, 128)
    disc(m, B, 112, 600, segs, r_in=105)
    disc(m, B, 112, 520, segs, up=False, r_in=106)
    cone(m, S, 105, 100, 600, 812, segs, 4, 256)
    # corbels under the gallery
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        r = (math.cos(a), math.sin(a), 0)
        t = (-math.sin(a), math.cos(a), 0)
        for j, (rr, z, hh) in enumerate(((104, 800, 10), (112, 810, 8), (120, 818, 5))):
            obox(m, ST, (rr * r[0], rr * r[1], z), t, (0, 0, 1), 6, 6 + 4 * j, hh)
    # gallery deck and railing
    cone(m, ST, 132, 132, 822, 846, segs, 8, 64)
    disc(m, ST, 132, 846, segs, uv=96)
    disc(m, ST, 132, 822, segs, up=False, uv=96, r_in=100)
    posts = 32
    for k in range(posts):
        a = 2 * math.pi * k / posts
        p = (128 * math.cos(a), 128 * math.sin(a))
        beam(m, MT, (p[0], p[1], 846), (p[0], p[1], 884), 2.4)
    for z, t in ((884, 3.2), (866, 2.0)):
        for k in range(posts):
            a0, a1 = 2 * math.pi * k / posts, 2 * math.pi * (k + 1) / posts
            beam(m, MT, (128 * math.cos(a0), 128 * math.sin(a0), z), (128 * math.cos(a1), 128 * math.sin(a1), z), t)
    # lantern room: low wall, glazing with bars, the lens inside
    ls = 12
    cone(m, WH, 80, 80, 846, 870, ls, 6, 64, phase=oct_phase)
    disc(m, WH, 80, 870, ls, phase=oct_phase, r_in=76)
    cone(m, f"{DIR}/lh_glass", 78, 78, 870, 942, ls, ls, 72, phase=oct_phase)
    for k in range(ls):
        a = oct_phase + 2 * math.pi * k / ls
        beam(m, MT, (79 * math.cos(a), 79 * math.sin(a), 870), (79 * math.cos(a), 79 * math.sin(a), 942), 3.0)
    for z in (906,):
        for k in range(ls):
            a0, a1 = oct_phase + 2 * math.pi * k / ls, oct_phase + 2 * math.pi * (k + 1) / ls
            beam(m, MT, (79 * math.cos(a0), 79 * math.sin(a0), z), (79 * math.cos(a1), 79 * math.sin(a1), z), 2.0)
    lathe_pts(m, f"{DIR}/lh_lens", [(0.1, 878), (22, 884), (30, 900), (30, 920), (22, 936), (0.1, 940)], 16, 4, 64)
    cone(m, MT, 92, 88, 942, 954, ls, 6, 32, phase=oct_phase)
    disc(m, MT, 92, 942, ls, up=False, phase=oct_phase, r_in=78)
    dome = [(88 * math.cos(t), 954 + 58 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)]
    dome[-1] = (0.1, dome[-1][1])
    lathe_pts(m, f"{DIR}/lh_dome", dome, 24, 6, 64)
    lathe_pts(m, MT, [(0.1, 1008), (10, 1012), (14, 1022), (10, 1032), (0.1, 1036)], 12, 2, 32)
    beam(m, MT, (0, 0, 1034), (0, 0, 1074), 1.6)
    # door on the tower towards the house, steps up the plinth, windows spiralling up
    ad = math.radians(22.5)
    out = (math.cos(ad), math.sin(ad), 0)
    right = (-math.sin(ad), math.cos(ad), 0)
    panel(m, f"{DIR}/lh_door", (113.2 * out[0], 113.2 * out[1], 132), right, (0, 0, 1), 48, 100, out)
    obox(m, ST, (116 * out[0], 116 * out[1], 186), right, (0, 0, 1), 30, 6, 5)       # lintel
    apo = 150
    for k in range(5):                                             # steps against the plinth face
        z = -40 + (k + 1) * 24
        d = apo + 14 + (4 - k) * 18
        obox(m, ST, (d * out[0], d * out[1], z - 12), right, (0, 0, 1), 40, 9 + 0 * k, 12)
    for ang, z in ((200, 260), (290, 420), (20, 560), (110, 700)):
        a = math.radians(ang)
        r_at = 112 - 6 * (z - 82) / 438 if z < 520 else 105 - 5 * (z - 600) / 212
        o = (math.cos(a), math.sin(a), 0)
        rt = (-math.sin(a), math.cos(a), 0)
        panel(m, f"{DIR}/lh_window", ((r_at + 0.8) * o[0], (r_at + 0.8) * o[1], z), rt, (0, 0, 1), 26, 42, o)
        obox(m, ST, ((r_at + 3) * o[0], (r_at + 3) * o[1], z - 24), rt, (0, 0, 1), 18, 4, 3)   # sill
    keepers_house(m)
    return m


def keepers_house(m):
    """Two storeys in ochre render, green shutters, a hipped tile roof."""
    W, SH, ST = f"{DIR}/house_wall", f"{DIR}/house_shutter", f"{DIR}/lh_stone"
    x0, x1, y0, y1, z0, ze = 140, 460, 140, 380, -40, 196
    box(m, W, (x0, y0, z0 + 46), (x1, y1, ze), uv=256, faces="xXyY")
    box(m, ST, (x0 - 3, y0 - 3, z0), (x1 + 3, y1 + 3, z0 + 50), uv=128, faces="xXyYt")      # stone base
    box(m, ST, (x0 - 2, y0 - 2, ze - 8), (x1 + 2, y1 + 2, ze), uv=96, faces="xXyY")          # cornice
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):                                  # quoins
        sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1)
        for k, z in enumerate(range(z0 + 50, ze - 10, 20)):
            w = 14 if k % 2 else 24
            xa, xb = sorted((cx - sx * 1.5, cx + sx * w))
            ya, yb = sorted((cy - sy * 1.5, cy + sy * 2))
            box(m, ST, (xa, ya, z + 1), (xb, yb, z + 19), uv=96, faces="xXyY")
            xa, xb = sorted((cx - sx * 1.5, cx + sx * 2))
            ya, yb = sorted((cy - sy * 1.5, cy + sy * (38 - w)))
            box(m, ST, (xa, ya, z + 1), (xb, yb, z + 19), uv=96, faces="xXyY")
    # roof: hip roof with overhang, ridge along x
    ov, zr = 16, ze + 76
    a, b, c, d = (x0 - ov, y0 - ov, ze - 4), (x1 + ov, y0 - ov, ze - 4), (x1 + ov, y1 + ov, ze - 4), (x0 - ov, y1 + ov, ze - 4)
    ym = (y0 + y1) / 2
    inset = (y1 - y0) / 2 + ov
    r0, r1 = (x0 - ov + inset, ym, zr), (x1 + ov - inset, ym, zr)
    def face(pts, uvscale=128.0):
        p = [np.array(q, float) for q in pts]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n)
        if n[2] < 0:
            n = -n
        ax = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
        ay = np.cross(n, ax)
        sts = [(float(np.dot(q - p[0], ax) / uvscale), float(-np.dot(q - p[0], ay) / uvscale)) for q in p]
        tris = [(0, 1, 2)] if len(p) == 3 else [(0, 1, 2), (0, 2, 3)]
        m.add(ROOF, [tuple(q) for q in p], [tuple(n)] * len(p), sts, tris)
    face([a, b, r1, r0])
    face([c, d, r0, r1])
    face([b, c, r1])
    face([d, a, r0])
    quad(m, W, [a, d, c, b], (0, 0, -1), [(0, 0), (0, 3), (3, 3), (3, 0)])                    # soffit
    # chimney
    box(m, W, (392, 300, ze + 20), (424, 332, zr + 26), uv=128, faces="xXyY")
    box(m, ST, (388, 296, zr + 26), (428, 336, zr + 34), uv=64, faces="xXyYt")
    # windows (shutters closed on some), the door towards the tower
    def openings(face_pos, axis, normal, span, n, rows=((40, 76), (136, 64))):
        for zc, h in rows:
            for i in range(n):
                t = span[0] + (span[1] - span[0]) * (i + 0.5) / n
                if axis == "x":
                    c = (t, face_pos + normal * 0.9, zc)
                    right, out = (-normal, 0, 0), (0, normal, 0)
                else:
                    c = (face_pos + normal * 0.9, t, zc)
                    right, out = (0, normal, 0), (normal, 0, 0)
                tex = SH if (i + int(zc)) % 3 == 0 else f"{DIR}/lh_window"
                panel(m, tex, c, right, (0, 0, 1), 40, h, out)
                if tex != SH:                                 # open shutters folded back
                    for side in (-1, 1):
                        off = np.array(right, float) * side * 32
                        panel(m, SH, tuple(np.array(c) + off + np.array(out) * 0.6), right, (0, 0, 1), 22, h, out,
                              uvs=((0, 0), (0.5, 0), (0.5, 1), (0, 1)))
                sill_c = np.array(c) + np.array(out) * 3 + np.array((0, 0, -h / 2 - 3))
                obox(m, f"{DIR}/lh_stone", tuple(sill_c), right, (0, 0, 1), 26, 4, 3)
    openings(y0, "x", -1, (x0 + 20, x1 - 20), 3)
    openings(y1, "x", 1, (x0 + 20, x1 - 20), 3)
    openings(x1, "y", 1, (y0 + 30, y1 - 30), 2)
    openings(x0, "y", -1, (y0 + 140, y1 - 20), 1)
    panel(m, f"{DIR}/lh_door", (x0 - 0.9, y0 + 70, 30), (0, -1, 0), (0, 0, 1), 46, 96, (-1, 0, 0))
    obox(m, f"{DIR}/lh_stone", (x0 - 12, y0 + 70, 2), (0, -1, 0), (0, 0, 1), 34, 12, 4)        # door step


# ---------------------------------------------------------------- boats

def hull_sections(L, W, sheer, rise, depth, stations=21, ring=9):
    """Double-ended hull: rows of section points from the keel to the gunwale,
    starboard side (+y). Returns P[station][k], with t (0 keel .. 1 gunwale)."""
    P = []
    for i in range(stations):
        s = -1 + 2 * i / (stations - 1)
        x = s * L / 2
        hw = W / 2 * max(1 - abs(s) ** 2.4, 0) ** 0.62
        top = sheer + rise * s * s
        keel = -depth * (1 - 0.35 * s * s)
        row = []
        for k in range(ring):
            t = k / (ring - 1)
            y = hw * math.sin(t * math.pi / 2) ** 0.75
            z = keel + (top - keel) * (1 - math.cos(t * math.pi / 2)) ** 0.9
            row.append((x, y, z))
        P.append(row)
    return P


def hull(m, shell, inner, cap, L, W, sheer, rise, depth):
    P = hull_sections(L, W, sheer, rise, depth)
    St, R = len(P), len(P[0])
    for side in (1, -1):
        pts = [[(p[0], side * p[1], p[2]) for p in row] for row in P]
        # normals from the grid
        A = np.array(pts)
        du = np.gradient(A, axis=0)
        dv = np.gradient(A, axis=1)
        n = -np.cross(du, dv) * side                  # outward
        n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
        n[..., 1] = np.where(np.abs(n[..., 1]) < 1e-6, side * 0.01, n[..., 1])
        U = [[p[0] / 128 for p in row] for row in pts]
        V = [[1 - k / (R - 1) for k in range(R)] for _ in pts]
        grid(m, shell, pts, n.tolist(), U, V)
        # inside: a little smaller, wood, facing in
        inn = [[(p[0] * 0.985, side * max(p[1] - 3.0, 0.0), p[2] + 2.5) for p in row[3:]] for row in P]
        Ai = np.array(inn)
        ni = np.cross(np.gradient(Ai, axis=0), np.gradient(Ai, axis=1)) * side     # inward
        ni /= np.maximum(np.linalg.norm(ni, axis=2), 1e-9)[..., None]
        grid(m, inner, inn, ni.tolist(), [[p[0] / 96 for p in row] for row in inn],
             [[p[2] / 48 for p in row] for row in inn])
        # gunwale cap between the outside top and the inside top
        top_o = [row[-1] for row in pts]
        top_i = [row[-1] for row in inn]
        for (a, b), (c, d) in zip(zip(top_o, top_i), zip(top_o[1:], top_i[1:])):
            quad(m, cap, [a, c, d, b], (0, 0, 1), [(a[0] / 64, 0), (c[0] / 64, 0), (c[0] / 64, 0.15), (a[0] / 64, 0.15)])
    return P


def floor(m, shader, P, z):
    """Deck boards across the hull at height z (between the inside surfaces)."""
    for i in range(len(P) - 1):
        def half(row):
            ys = [p for p in row if p[2] >= z]
            return ys[0][1] - 3 if ys else 0.0
        x0, x1 = P[i][0][0], P[i + 1][0][0]
        w0, w1 = max(half(P[i]) - 1, 0), max(half(P[i + 1]) - 1, 0)
        if w0 <= 0 and w1 <= 0:
            continue
        quad(m, shader, [(x0, -w0, z), (x1, -w1, z), (x1, w1, z), (x0, w0, z)], (0, 0, 1),
             [(x0 / 64, -w0 / 64), (x1 / 64, -w1 / 64), (x1 / 64, w1 / 64), (x0 / 64, w0 / 64)])


def width_at(P, x, z):
    best = None
    for row in P:
        if best is None or abs(row[0][0] - x) < abs(best[0][0] - x):
            best = row
    ys = [p[1] for p in best if p[2] >= z]
    return ys[0] if ys else 0.0


def gozzo(colour):
    m = Mesh()
    L, W = 360, 124
    WD = f"{DIR}/boat_wood"
    P = hull(m, f"{DIR}/hull_{colour}", WD, WD, L, W, 34, 14, 30)
    floor(m, f"{DIR}/boat_deck", P, 8)        # above the sea: no water inside the boat
    # tall stems fore and aft (capo di banda), thwarts, foredeck
    for s in (1, -1):
        x = s * L / 2
        beam(m, WD, (x - s * 2, 0, 30), (x + s * 8, 0, 66), 6)
    for x in (70, -40, -120):
        w = width_at(P, x, 20) - 4
        box(m, WD, (x - 9, -w, 22), (x + 9, w, 27), uv=64)
    # mast with a lateen yard and its furled sail
    beam(m, WD, (95, 0, 8), (95, 0, 128), 6)
    beam(m, WD, (176, 0, 52), (-104, 0, 136), 3.5)
    beam(m, f"{DIR}/boat_sail", (160, 0, 54), (-80, 0, 126), 7)
    # oars along the thwarts
    for side in (-1, 1):
        beam(m, WD, (-150, side * 40, 30), (110, side * 34, 30), 3)
    return m


def trawler(colour):
    m = Mesh()
    L, W = 540, 176
    WD = f"{DIR}/boat_wood"
    P = hull(m, f"{DIR}/hull_trawler_{colour}", WD, WD, L, W, 52, 22, 46)
    floor(m, f"{DIR}/boat_deck", P, 6)
    beam(m, WD, (L / 2 - 4, 0, 52), (L / 2 + 10, 0, 92), 8)
    # wheelhouse aft of amidships
    x0, x1, hw = -150, -20, 58
    C = f"{DIR}/boat_cabin"
    for y, out in ((-hw, -1), (hw, 1)):
        quad(m, C, [(x0, y, 6), (x1, y, 6), (x1, y, 96), (x0, y, 96)], (0, out, 0),
             [(0, 1), (1, 1), (1, 0), (0, 0)])
    for x, out in ((x0, -1), (x1, 1)):
        quad(m, C, [(x, -hw, 6), (x, hw, 6), (x, hw, 96), (x, -hw, 96)], (out, 0, 0),
             [(0, 1), (0.9, 1), (0.9, 0), (0, 0)])
    box(m, f"{DIR}/lh_white", (x0 - 8, -hw - 8, 96), (x1 + 8, hw + 8, 104), uv=64)
    box(m, WD, (x0 - 1, -hw - 1, 6), (x1 + 1, hw + 1, 14), uv=64, faces="xXyY")
    # mast with a cross tree and a lamp, gantry aft
    M = f"{DIR}/lh_metal"
    beam(m, M, (x1 + 12, 0, 104), (x1 + 12, 0, 300), 6)
    beam(m, M, (x1 + 12, -40, 250), (x1 + 12, 40, 250), 4)
    box(m, f"{DIR}/lh_white", (x1 + 6, -6, 300), (x1 + 18, 6, 310), uv=32)
    for y in (-50, 50):
        beam(m, M, (-240, y, 6), (-240, y, 140), 5)
    beam(m, M, (-240, -50, 140), (-240, 50, 140), 5)
    # net pile on the after deck, fish boxes on the foredeck
    box(m, f"{DIR}/lh_metal", (-226, -40, 6), (-172, 40, 26), uv=32)
    for k, (x, y) in enumerate(((60, -40), (60, 0), (100, -24), (100, 20), (60, 40))):
        box(m, f"{DIR}/lh_white" if k % 2 else f"{DIR}/hull_trawler_{colour}", (x - 18, y - 14, 6), (x + 18, y + 14, 26), uv=32)
    # tyre fenders over the sides
    R = f"{DIR}/boat_rubber"
    for x in (-160, -60, 40, 140):
        w = width_at(P, x, 40)
        for side in (-1, 1):
            box(m, R, (x - 12, side * (w + 1) - 5, 6), (x + 12, side * (w + 1) + 5, 30), uv=32)
    return m


LIGHTHOUSE_Z = 500      # model origin this high above the tower foot


def scaled(m, k, dz=0.0):
    """MD3 vertices end at +-512 units: the lighthouse is stored at half size,
    its origin LIGHTHOUSE_Z above the foot, and drawn with modelscale 2."""
    for pieces in m.parts.values():
        for V, _, _, _ in pieces:
            V[:, 2] -= dz
            V *= k
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "baseq3r"))
    out = os.path.abspath(ap.parse_args().out)
    write_textures(out)
    d = os.path.join(out, DIR)
    write_md3(os.path.join(d, "lighthouse.md3"), "lighthouse", scaled(lighthouse(), 0.5, LIGHTHOUSE_Z))
    for c in BOAT_COLOURS:
        write_md3(os.path.join(d, f"gozzo_{c}.md3"), f"gozzo_{c}", gozzo(c))
    for c in TRAWLER_COLOURS:
        write_md3(os.path.join(d, f"trawler_{c}.md3"), f"trawler_{c}", trawler(c))
    print("wrote", d)


if __name__ == "__main__":
    main()
