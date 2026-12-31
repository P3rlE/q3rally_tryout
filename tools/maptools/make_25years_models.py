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

  textures/q3r_25years/    (stage 3, the city)
    facade_*.jpg           photo facades from ambientCG (CC0), see ACG below
    sidewalk.jpg, concrete.jpg, roof.jpg   paving, concrete and roof gravel from ambientCG (CC0)
    shop_<n>.jpg           own shop fronts for the ground floors (drawn here): rows of six
                           shops (2048 x 256) with invented names around racing and the anniversary

The ambientCG downloads are cached in --cache (default /tmp/q3r_25years_acg); the
written textures are in the repository, so the map builds without the network.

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


# ambientCG (https://ambientcg.com, CC0): own name -> (asset, storeys in one texture tile)
ACG = {
    "facade_brick_a": ("Facade018A", 6), "facade_brick_b": ("Facade018B", 6),
    "facade_pier_a": ("Facade020A", 6), "facade_pier_b": ("Facade020B", 6),
    "facade_concrete_a": ("Facade019A", 6), "facade_concrete_b": ("Facade019B", 6),
    "facade_glass": ("Facade006", 8),
    "facade_tower_a": ("Facade022A", 12), "facade_tower_b": ("Facade025A", 12),
    "facade_tower_c": ("Facade024A", 12), "facade_tower_d": ("Facade021A", 12),
    "sidewalk": ("PavingStones128", None), "concrete": ("Concrete034", None), "roof": ("Gravel022", None),
}
SHOPS = [("PIT STOP CAFE", (164, 36, 28)), ("APEX BOOKS", (28, 70, 140)), ("TURBO BAKERY", (196, 128, 24)),
         ("LAP 25", (24, 110, 60)), ("DRIFT DINER", (150, 30, 90)), ("CHEQUERED PIZZA", (30, 30, 34)),
         ("SPOILER & SONS", (90, 60, 30)), ("2002 RECORDS", (70, 40, 130)), ("GRID GROCER", (40, 120, 110)),
         ("PODIUM FLOWERS", (190, 70, 120)), ("HAIRPIN SALON", (120, 30, 40)), ("BURNOUT BURGERS", (200, 90, 20)),
         ("PIT LANE PHARMACY", (30, 140, 70)), ("TURN ONE TOYS", (40, 90, 190)), ("RALLY RAMEN", (170, 40, 30)),
         ("SLIPSTREAM SPORTS", (20, 60, 90))]
SHOP_TEXTURES = 8       # shop_<n>.jpg: six shops each


def acg_color(asset, cache):
    import io
    import urllib.request
    import zipfile
    cache.mkdir(parents=True, exist_ok=True)
    z = cache / f"{asset}_1K-JPG.zip"
    if not z.exists():
        urllib.request.urlretrieve(f"https://ambientcg.com/get?file={asset}_1K-JPG.zip", z)
    zf = zipfile.ZipFile(z)
    name = [n for n in zf.namelist() if n.endswith("_Color.jpg")][0]
    from PIL import Image
    return Image.open(io.BytesIO(zf.read(name))).convert("RGB")


def shop(k, names):
    """A row of six shops, 2048 x 256 (one ground floor high, 880 units long):
    each a sign band, display windows with a warm lit inside, a door here and
    there, a stone base."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    rng = random.Random(k)
    W, H = 2048, 256
    im = Image.new("RGB", (W, H), (58, 54, 50))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 28)
    bay = W // 6
    for b, (name, colour) in enumerate(names):
        x0 = b * bay
        stone = tuple(int(c) for c in (88 + rng.randrange(30), 82 + rng.randrange(25), 74 + rng.randrange(20)))
        d.rectangle([x0, 0, x0 + bay, H], fill=stone)
        d.rectangle([x0 + 10, 14, x0 + bay - 10, 62], fill=colour)
        d.rectangle([x0 + 10, 14, x0 + bay - 10, 17], fill=tuple(min(255, c + 60) for c in colour))
        d.text((x0 + bay // 2, 40), name, font=font, fill=(244, 238, 222), anchor="mm")
        door = rng.random() < 0.6
        wx0, wx1 = x0 + 22, x0 + bay - 22
        if door:
            dx = x0 + bay - 22 - 70 if rng.random() < 0.5 else x0 + 22
            d.rectangle([dx, 78, dx + 62, 238], fill=(30, 26, 24))
            d.rectangle([dx + 8, 86, dx + 54, 230], fill=tuple(rng.randrange(60, 170) for _ in range(3)))
            if dx > x0 + bay // 2:
                wx1 = dx - 10
            else:
                wx0 = dx + 72
        d.rectangle([wx0 - 6, 72, wx1 + 6, 226], fill=(34, 32, 30))
        inside = np.zeros((226 - 78, wx1 - wx0, 3), np.float32)
        g = np.linspace(1.0, 0.55, inside.shape[0])[:, None, None]
        warm = np.array(rng.choice(((238, 196, 128), (230, 214, 170), (210, 226, 236), (240, 180, 110))), np.float32)
        inside[:] = warm * g
        inside[::37, :, :] *= 0.55
        win = Image.fromarray(inside.clip(0, 255).astype(np.uint8))
        wd = ImageDraw.Draw(win)
        for _ in range(9):
            sx = rng.randrange(0, max(1, win.width - 30))
            sy = rng.randrange(20, win.height - 10)
            wd.rectangle([sx, sy, sx + rng.randrange(10, 34), sy + rng.randrange(8, 26)],
                         fill=tuple(rng.randrange(60, 200) for _ in range(3)))
        win = win.filter(ImageFilter.GaussianBlur(1.2))
        im.paste(win, (wx0, 78))
        for m in range(wx0 + 70, wx1, 90):
            d.rectangle([m, 78, m + 4, 226], fill=(34, 32, 30))
        d.rectangle([x0, 230, x0 + bay, H], fill=tuple(max(0, c - 22) for c in stone))
        d.rectangle([x0, 0, x0 + 3, H], fill=(46, 42, 40))      # the party wall between two shops
    return im


def city_textures(cache):
    tex = ROOT / "baseq3r" / "textures" / "q3r_25years"
    tex.mkdir(parents=True, exist_ok=True)
    for own, (asset, _) in ACG.items():
        im = acg_color(asset, cache)
        if own == "roof":
            import numpy as np
            from PIL import Image
            im = Image.fromarray((np.asarray(im).astype(np.float32) * np.array([0.62, 0.6, 0.58])).astype(np.uint8))
        im.save(tex / f"{own}.jpg", quality=88)
        print(f"{own}.jpg  <- ambientCG {asset}")
    for k in range(SHOP_TEXTURES):
        names = [SHOPS[(k * 6 + 5 * b) % len(SHOPS)] for b in range(6)]   # six different ones
        shop(k, names).save(tex / f"shop_{k}.jpg", quality=90)
        print(f"shop_{k}.jpg ", ", ".join(n for n, _ in names))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "baseq3r"))
    ap.add_argument("--cache", default="/tmp/q3r_25years_acg", help="ambientCG download cache")
    ap.add_argument("--city-only", action="store_true", help="only the stage 3 city textures")
    args = ap.parse_args()
    if args.city_only:
        city_textures(Path(args.cache))
        return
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
    city_textures(Path(args.cache))


if __name__ == "__main__":
    main()
