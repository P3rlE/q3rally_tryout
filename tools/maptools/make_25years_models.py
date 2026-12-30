#!/usr/bin/env python3
"""Boulders for q3r_25years "25 Years Circuit": low-poly rocks as MD3 models.

    python3 tools/maptools/make_25years_models.py [--out baseq3r]

  models/mapobjects/q3r_25years/
    boulder_red_<n>.md3    red sandstone boulders for the canyon (n = 0..4)
    boulder_grey_<n>.md3   grey granite boulders for the forest and the meadows (n = 0..3)
    tree_beech/oak/spruce.md3  the tree models of GR_trees and oak with own shader names:
                           summer leaves for a sunset in June
    cross_beech/oak/spruce.md3 the flat crossed sprites of Timber Run, same leaves
    leaf_*.tga, sprite_*.tga   the leaf textures of Timber Run with the hue moved to a fresh
                           summer green (Timber Run is autumn)

Each boulder is a displaced icosphere, about 100 units across at modelscale 1,
origin at the ground, the bottom 20 % sunk below the origin so it sits in uneven
ground. Faces are flat shaded (split vertices) and mapped by box projection, so
the rock texture keeps its scale on every side. The shaders
models/mapobjects/q3r_25years/rock_red and .../rock_grey are written by
make_25years.py; they use the canyon and rock textures of the terrain.

Own content, GPL like the game.
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "carbuild"))
import md3  # noqa: E402

OWN = "models/mapobjects/q3r_25years/"
TEX_UNITS = 128.0       # one texture repeat per 128 units on the rock


def icosphere(level):
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    v = [tuple(c / math.sqrt(sum(k * k for k in p)) for c in p) for p in v]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    for _ in range(level):
        cache, nf = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                p = [(v[a][k] + v[b][k]) / 2 for k in range(3)]
                n = math.sqrt(sum(c * c for c in p))
                v.append(tuple(c / n for c in p))
                cache[key] = len(v) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    return v, f


def boulder(seed, stretch):
    rng = random.Random(seed)
    verts, faces = icosphere(2)
    # a few random "planes" cut the sphere: that gives the facets of a broken rock
    cuts = []
    for _ in range(9):
        th, ph = rng.uniform(0, 2 * math.pi), math.acos(rng.uniform(-1, 1))
        cuts.append(((math.cos(th) * math.sin(ph), math.sin(th) * math.sin(ph), math.cos(ph)), rng.uniform(0.72, 0.92)))
    sx, sy, sz = stretch
    out = []
    for p in verts:
        r = 1.0
        for n, d in cuts:
            dot = sum(p[k] * n[k] for k in range(3))
            if dot > d:
                r = min(r, d / dot)
        r *= 1 + rng.uniform(-0.04, 0.04)
        out.append((p[0] * r * sx * 50, p[1] * r * sy * 50, (p[2] * r * sz + 0.6 * sz) * 50 - 0.2 * sz * 100))
    return out, faces


def build(seed, stretch, shader, path):
    pts, faces = boulder(seed, stretch)
    s = md3.Surf()
    s.name, s.flags, s.shaders = "rock", 0, [(shader, 0)]
    s.tris, s.st, fr = [], [], []
    mins, maxs = [1e9] * 3, [-1e9] * 3
    for a, b, c in faces:
        A, B, C = pts[a], pts[b], pts[c]
        u = [B[k] - A[k] for k in range(3)]
        w = [C[k] - A[k] for k in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        axis = max(range(3), key=lambda k: abs(n[k]))
        base = len(s.st)
        for P in (A, B, C):
            if axis == 2:
                st = (P[0] / TEX_UNITS, P[1] / TEX_UNITS)
            elif axis == 1:
                st = (P[0] / TEX_UNITS, -P[2] / TEX_UNITS)
            else:
                st = (P[1] / TEX_UNITS, -P[2] / TEX_UNITS)
            s.st.append(list(st))
            fr.append([round(P[0] * 64), round(P[1] * 64), round(P[2] * 64), md3.enc_normal(*n)])
            for k in range(3):
                mins[k], maxs[k] = min(mins[k], P[k]), max(maxs[k], P[k])
        s.tris.append([base, base + 2, base + 1])     # Quake winding: clockwise seen from outside
    s.frames = [fr]
    m = md3.Model()
    m.name, m.flags = path.name, 0
    rad = max(math.sqrt(sum(c * c for c in p)) for p in pts)
    m.frames = [[*mins, *maxs, 0.0, 0.0, 0.0, rad, b"boulder"]]
    m.tags = []
    m.surfs = [s]
    md3.save(m, path)
    return len(s.tris)


LEAVES = {  # own name: (source texture under models/mapobjects/, hue in degrees, saturation factor)
    "leaf_beech": ("q3r_timberrun/beech_g.tga", 92, 1.0),
    "leaf_oak": ("q3r_timberrun/oak.tga", 98, 1.1),
    "leaf_spruce": ("q3r_timberrun/spruce.tga", None, 1.0),
    "sprite_beech": ("q3r_timberrun/sprite_beech_g.tga", 92, 1.0),
    "sprite_oak": ("q3r_timberrun/sprite_oak.tga", 98, 1.1),
    "sprite_spruce": ("q3r_timberrun/sprite_spruce.tga", None, 1.0),
}
TREES = {  # own model: (source model, {surface: own shader})
    "tree_beech": ("GR_trees/tree4.md3", {"aeste": "leaf_beech"}),
    "tree_oak": ("oak/oak2.md3", {"bruch": "leaf_oak", "blaetter": "leaf_oak"}),
    "tree_spruce": ("GR_trees/nadelbaum.md3", {"aeste": "leaf_spruce"}),
    "cross_beech": ("q3r_timberrun/cross_beech_g.md3", {"cross": "sprite_beech"}),
    "cross_oak": ("q3r_timberrun/cross_oak.md3", {"cross": "sprite_oak"}),
    "cross_spruce": ("q3r_timberrun/cross_spruce.md3", {"cross": "sprite_spruce"}),
}
BARK = {"stumpf": "bark", "stumpf2": "bark", "stamm": "oakbark"}


def leaves(out, src):
    import colorsys
    import numpy as np
    from PIL import Image
    for name, (path, hue, sat) in LEAVES.items():
        im = Image.open(src / path).convert("RGBA")
        a = np.asarray(im).astype(np.float32) / 255
        if hue is not None:
            rgb = a[..., :3].reshape(-1, 3)
            hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb])
            hsv[:, 0] = hue / 360 + (hsv[:, 0] - hsv[:, 0].mean()) * 0.5
            hsv[:, 1] = np.clip(hsv[:, 1] * sat, 0, 1)
            rgb = np.array([colorsys.hsv_to_rgb(*p) for p in hsv])
            a[..., :3] = rgb.reshape(a.shape[0], a.shape[1], 3)
        Image.fromarray((a * 255).round().astype(np.uint8), "RGBA").save(out / f"{name}.tga")
        print(name + ".tga")


def trees(out, src):
    for name, (path, leaf) in TREES.items():
        m = md3.load(src / path)
        for s in m.surfs:
            own = leaf.get(s.name) or BARK.get(s.name)
            if own is None:
                raise SystemExit(f"{path}: no shader for surface {s.name}")
            s.shaders = [(OWN + own, 0)]
        m.name = name + ".md3"
        md3.save(m, out / f"{name}.md3")
        print(name + ".md3")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "baseq3r"))
    args = ap.parse_args()
    out = Path(args.out) / OWN
    out.mkdir(parents=True, exist_ok=True)
    red = [(1.0, 0.9, 0.75), (1.3, 0.8, 0.6), (0.9, 0.9, 1.1), (1.5, 1.1, 0.5), (1.0, 1.2, 0.85)]
    grey = [(1.0, 0.85, 0.7), (1.2, 0.9, 0.55), (0.9, 1.0, 0.8), (1.4, 1.0, 0.45)]
    for k, st in enumerate(red):
        n = build(100 + k, st, OWN + "rock_red", out / f"boulder_red_{k}.md3")
        print(f"boulder_red_{k}.md3", n, "tris")
    for k, st in enumerate(grey):
        n = build(200 + k, st, OWN + "rock_grey", out / f"boulder_grey_{k}.md3")
        print(f"boulder_grey_{k}.md3", n, "tris")
    src = ROOT / "baseq3r" / "models" / "mapobjects"
    leaves(out, src)
    trees(out, src)


if __name__ == "__main__":
    main()
