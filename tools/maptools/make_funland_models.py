#!/usr/bin/env python3
"""Props for q3r_funland "Funland": models and their textures.

    python3 tools/maptools/make_funland_models.py [--out baseq3r]

Everything is generated here (own content, GPL like the game).

  models/mapobjects/q3r_funland/
    bumpercar_<colour>.md3   bumper car, 72 x 48, colours red, blue, yellow, green.
                             Centred on its collision box (-36 -24 -14 .. 36 24 14) for
                             rally_scripted_object with physics "dynamic"; the
                             antenna (to z 70) is not part of the box.
Needs numpy and Pillow.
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
from make_koth_models import Mesh, noise, write_md3  # noqa: E402
from make_figure8_models import box, beam, quad  # noqa: E402

DIR = "models/mapobjects/q3r_funland"
COLOURS = {"red": (196, 40, 34), "blue": (36, 84, 176), "yellow": (236, 186, 30), "green": (40, 150, 74)}
BOX = (36.0, 24.0, 14.0)     # half extents of the collision box


def paint_tex(rgb, seed, number):
    """Glossy paint with a chrome stripe, a white number disc and scuffs."""
    rnd = np.random.default_rng(seed)
    img = np.ones((128, 128, 3)) * np.array(rgb, float)
    img *= 0.92 + 0.10 * noise(128, 6, seed)[..., None]
    img[54:66, :, :] = (205, 205, 200)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(9):                                  # scuffs from years of bumping
        x, y = rnd.integers(0, 128, 2)
        d.line([x, y, x + rnd.integers(-18, 18), y + rnd.integers(-4, 4)], fill=(150, 150, 150), width=1)
    d.ellipse([84, 12, 116, 44], fill=(240, 236, 226))
    d.text((92, 18), str(number), fill=(30, 30, 30))
    return im.filter(ImageFilter.GaussianBlur(0.4))


def rubber_tex(seed):
    img = np.ones((64, 64, 3)) * 34 * (0.85 + 0.3 * noise(64, 8, seed)[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def seat_tex(seed):
    img = np.ones((64, 64, 3)) * np.array((70, 40, 34), float)
    img *= 0.8 + 0.3 * noise(64, 6, seed)[..., None]
    img[::8, :, :] *= 0.7                               # stitched seams
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def chrome_tex():
    g = np.linspace(120, 235, 64)[None, :, None] * np.ones((64, 64, 3))
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))


def bumpercar(colour):
    m = Mesh()
    base = -BOX[2]                                       # the model's floor
    P = f"{DIR}/bumpercar_{colour}"
    R = f"{DIR}/bumpercar_rubber"
    S = f"{DIR}/bumpercar_seat"
    C = f"{DIR}/bumpercar_chrome"
    # chassis plate and the thick rubber ring round it (rounded with an octagon)
    box(m, R, (-34, -22, base), (34, 22, base + 6))
    ring = [(36, 0), (32, 20), (20, 24), (-20, 24), (-32, 20), (-36, 0), (-32, -20), (-20, -24), (20, -24), (32, -20)]
    for k in range(len(ring)):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % len(ring)]
        z0, z1 = base + 4, base + 16
        n = np.array((y1 - y0, -(x1 - x0), 0.0))
        n = tuple(n / np.linalg.norm(n))
        quad(m, R, [(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], n,
             [(0, 0), (1, 0), (1, 0.25), (0, 0.25)])
    top = [(x * 0.9, y * 0.9) for x, y in ring]
    for k in range(len(ring)):                           # top of the ring slopes inwards
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % len(ring)]
        (a0, b0), (a1, b1) = top[k], top[(k + 1) % len(top)]
        quad(m, R, [(x0, y0, base + 16), (x1, y1, base + 16), (a1, b1, base + 18), (a0, b0, base + 18)], (0, 0, 1),
             [(0, 0), (1, 0), (1, 0.1), (0, 0.1)])
    # the painted tub, higher at the back, with a rounded nose
    box(m, P, (-28, -19, base + 16), (22, 19, base + 26), uv=64.0)
    box(m, P, (-30, -19, base + 26), (-12, 19, base + 40), uv=64.0)       # back
    for k in range(6):                                                   # nose: a half disc
        a0, a1 = -math.pi / 2 + math.pi * k / 6, -math.pi / 2 + math.pi * (k + 1) / 6
        p0 = (22 + 10 * math.cos(a0), 19 * math.sin(a0))
        p1 = (22 + 10 * math.cos(a1), 19 * math.sin(a1))
        n = (math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)
        quad(m, P, [(p0[0], p0[1], base + 16), (p1[0], p1[1], base + 16), (p1[0], p1[1], base + 28),
                    (p0[0], p0[1], base + 28)], n, [(0, 0.4), (0.2, 0.4), (0.2, 0.6), (0, 0.6)])
        m.add(P, [(22, 0, base + 28), (p0[0], p0[1], base + 28), (p1[0], p1[1], base + 28)], [(0, 0, 1)] * 3,
              [(0.5, 0.5), (0.4, 0.4), (0.6, 0.4)], [(0, 1, 2)])
    # seat and dashboard
    box(m, S, (-12, -15, base + 26), (2, 15, base + 30))
    box(m, S, (-14, -15, base + 30), (-10, 15, base + 46))
    box(m, P, (8, -15, base + 26), (22, 15, base + 33))
    beam(m, C, (10, 0, base + 33), (4, 0, base + 41), 3)                 # steering column
    for k in range(8):                                                   # wheel
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        beam(m, R, (3 + 2 * math.sin(a0), 7 * math.cos(a0), base + 41 + 7 * math.sin(a0) * 0.3),
             (3 + 2 * math.sin(a1), 7 * math.cos(a1), base + 41 + 7 * math.sin(a1) * 0.3), 2)
    # the antenna pole that once took current from the ceiling net
    beam(m, C, (-24, 0, base + 40), (-24, 0, base + 84), 3)
    box(m, C, (-26, -2, base + 84), (-22, 2, base + 87))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "baseq3r"))
    out = os.path.abspath(ap.parse_args().out)
    os.makedirs(os.path.join(out, DIR), exist_ok=True)
    for i, (name, rgb) in enumerate(COLOURS.items()):
        paint_tex(rgb, 40 + i, i + 3).save(os.path.join(out, DIR, f"bumpercar_{name}.jpg"), quality=92)
    rubber_tex(7).save(os.path.join(out, DIR, "bumpercar_rubber.jpg"), quality=92)
    seat_tex(8).save(os.path.join(out, DIR, "bumpercar_seat.jpg"), quality=92)
    chrome_tex().save(os.path.join(out, DIR, "bumpercar_chrome.jpg"), quality=92)
    for name in COLOURS:
        path = os.path.join(out, DIR, f"bumpercar_{name}.md3")
        write_md3(path, f"bumpercar_{name}", bumpercar(name))
        print("wrote", path)


if __name__ == "__main__":
    main()
