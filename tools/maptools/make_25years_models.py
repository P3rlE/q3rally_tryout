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
    verts, faces = icosphere(1)      # 80 facets: hundreds of them are drawn (and again for the sun shadows)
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


UNIT_W, UNIT_H = 512, 256      # one ground floor unit (shop, entrance, ...), make_25years.py scales it to fit


def _font(size):
    from PIL import ImageFont
    return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", size)


def _lit_window(rng, w, h, warm=None):
    """A display window with a warm lit inside and some goods."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    inside = np.zeros((h, w, 3), np.float32)
    g = np.linspace(1.0, 0.55, h)[:, None, None]
    warm = warm or rng.choice(((238, 196, 128), (230, 214, 170), (210, 226, 236), (240, 180, 110)))
    inside[:] = np.array(warm, np.float32) * g
    inside[::37, :, :] *= 0.55
    win = Image.fromarray(inside.clip(0, 255).astype(np.uint8))
    wd = ImageDraw.Draw(win)
    for _ in range(max(3, w // 40)):
        sx = rng.randrange(0, max(1, w - 30))
        sy = rng.randrange(20, max(21, h - 10))
        wd.rectangle([sx, sy, sx + rng.randrange(10, 34), sy + rng.randrange(8, 26)],
                     fill=tuple(rng.randrange(60, 200) for _ in range(3)))
    return win.filter(ImageFilter.GaussianBlur(1.2))


def unit_shop(k):
    """One shop front: stone surround, the sign band with its name, a lit
    display window, the door on one side."""
    from PIL import Image, ImageDraw
    rng = random.Random(500 + k)
    name, colour = SHOPS[k]
    W, H = UNIT_W, UNIT_H
    stone = (88 + rng.randrange(30), 82 + rng.randrange(25), 74 + rng.randrange(20))
    im = Image.new("RGB", (W, H), stone)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 12, W - 14, 64], fill=colour)
    d.rectangle([14, 12, W - 14, 16], fill=tuple(min(255, c + 60) for c in colour))
    size = 34
    while _font(size).getlength(name) > W - 60 and size > 18:
        size -= 1
    d.text((W // 2, 40), name, font=_font(size), fill=(244, 238, 222), anchor="mm")
    left = rng.random() < 0.5
    dx = 26 if left else W - 26 - 74
    d.rectangle([dx, 76, dx + 74, 240], fill=(30, 26, 24))
    d.rectangle([dx + 8, 84, dx + 66, 236], fill=tuple(rng.randrange(60, 170) for _ in range(3)))
    d.rectangle([dx + 12, 150, dx + 16, 170], fill=(200, 196, 180))
    wx0, wx1 = (dx + 90, W - 26) if left else (26, dx - 16)
    d.rectangle([wx0 - 6, 70, wx1 + 6, 228], fill=(34, 32, 30))
    im.paste(_lit_window(rng, wx1 - wx0, 150), (wx0, 76))
    for m in range(wx0 + 90, wx1 - 20, 110):
        d.rectangle([m, 76, m + 4, 226], fill=(34, 32, 30))
    d.rectangle([0, 232, W, H], fill=tuple(max(0, c - 22) for c in stone))
    return im


def unit_lobby(k):
    """The entrance of the flats above: a glass double door with the house
    number, bells, small barred windows beside it."""
    from PIL import Image, ImageDraw
    rng = random.Random(700 + k)
    W, H = UNIT_W, UNIT_H
    stone = ((70, 66, 62), (96, 88, 78), (60, 62, 66))[k % 3]
    im = Image.new("RGB", (W, H), stone)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 32):                        # ashlar joints
        d.line([0, y, W, y], fill=tuple(max(0, c - 18) for c in stone), width=2)
        off = 0 if (y // 32) % 2 else 48
        for x in range(off, W, 96):
            d.line([x, y, x, y + 32], fill=tuple(max(0, c - 18) for c in stone), width=2)
    cx = W // 2
    d.rectangle([cx - 86, 40, cx + 86, 244], fill=(40, 36, 32))
    d.rectangle([cx - 78, 48, cx + 78, 70], fill=(30, 28, 26))
    d.text((cx, 59), str(rng.choice((2, 7, 12, 25, 31, 44, 58))), font=_font(18), fill=(230, 210, 150), anchor="mm")
    for x0 in (cx - 76, cx + 3):
        d.rectangle([x0, 76, x0 + 73, 240], fill=(28, 26, 24))
        im.paste(_lit_window(rng, 61, 156, (224, 208, 170)), (x0 + 6, 80))
    d.rectangle([cx - 2, 76, cx + 2, 240], fill=(28, 26, 24))
    d.rectangle([cx + 100, 120, cx + 124, 170], fill=(150, 146, 136))     # the bells
    for j in range(5):
        d.rectangle([cx + 104, 125 + j * 9, cx + 120, 130 + j * 9], fill=(60, 58, 54))
    for x0 in (30, W - 30 - 110):
        d.rectangle([x0, 92, x0 + 110, 200], fill=(30, 30, 32))
        im.paste(_lit_window(rng, 98, 96, (120, 118, 112)), (x0 + 6, 98))
        for x in range(x0 + 14, x0 + 110, 20):
            d.rectangle([x, 92, x + 3, 200], fill=(40, 40, 42))
    d.rectangle([0, 236, W, H], fill=tuple(max(0, c - 22) for c in stone))
    return im


def unit_shutter(k):
    """A closed shop: the shutter down, some tags on it, a sign above."""
    from PIL import Image, ImageDraw
    rng = random.Random(900 + k)
    W, H = UNIT_W, UNIT_H
    stone = (84, 80, 74)
    im = Image.new("RGB", (W, H), stone)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 12, W - 14, 64], fill=(52, 50, 48))
    d.text((W // 2, 40), ("TO LET", "CLOSED", "NEW OPENING SOON")[k % 3], font=_font(26),
           fill=(200, 196, 186), anchor="mm")
    d.rectangle([22, 72, W - 22, 236], fill=(122, 124, 126))
    for y in range(74, 236, 7):
        d.line([22, y, W - 22, y], fill=(96, 98, 100), width=2)
    for _ in range(4):                                # tags
        c = rng.choice(((40, 140, 200), (210, 60, 60), (230, 200, 40), (60, 170, 80), (30, 30, 30)))
        x, y = rng.randrange(40, W - 160), rng.randrange(100, 200)
        pts = [(x + i * 14, y + rng.randrange(-14, 14)) for i in range(rng.randrange(5, 10))]
        d.line(pts, fill=c, width=rng.randrange(4, 8), joint="curve")
    d.rectangle([0, 236, W, H], fill=(62, 58, 54))
    return im


def unit_wall(k):
    """A plain plinth with a small barred window and a poster."""
    from PIL import Image, ImageDraw
    rng = random.Random(1100 + k)
    W, H = UNIT_W, UNIT_H
    stone = ((104, 96, 86), (78, 74, 70))[k % 2]
    im = Image.new("RGB", (W, H), stone)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 24):
        d.line([0, y, W, y], fill=tuple(max(0, c - 14) for c in stone), width=1)
    x0 = rng.randrange(40, 120)
    d.rectangle([x0, 70, x0 + 150, 170], fill=(30, 30, 32))
    im.paste(_lit_window(rng, 138, 88, (90, 92, 96)), (x0 + 6, 76))
    for x in range(x0 + 12, x0 + 150, 18):
        d.rectangle([x, 70, x + 3, 170], fill=(44, 44, 46))
    px = x0 + 200
    d.rectangle([px, 60, px + 120, 220], fill=(236, 226, 200))     # poster
    d.rectangle([px + 8, 68, px + 112, 150], fill=rng.choice(((200, 60, 40), (40, 90, 170), (30, 140, 90))))
    d.text((px + 60, 108), "25", font=_font(48), fill=(250, 240, 220), anchor="mm")
    d.text((px + 60, 172), "YEARS", font=_font(20), fill=(40, 36, 32), anchor="mm")
    d.text((px + 60, 196), "2.3.2027", font=_font(14), fill=(40, 36, 32), anchor="mm")
    d.rectangle([0, 236, W, H], fill=tuple(max(0, c - 22) for c in stone))
    return im


def unit_garage():
    from PIL import Image, ImageDraw
    W, H = UNIT_W, UNIT_H
    im = Image.new("RGB", (W, H), (90, 86, 80))
    d = ImageDraw.Draw(im)
    d.rectangle([40, 40, W - 40, 240], fill=(60, 60, 62))
    for y in range(46, 240, 26):
        d.rectangle([46, y, W - 46, y + 20], fill=(150, 152, 150))
    d.rectangle([W // 2 - 20, 210, W // 2 + 20, 216], fill=(60, 60, 62))
    d.text((W // 2, 24), "KEEP CLEAR", font=_font(18), fill=(230, 210, 60), anchor="mm")
    return im


def awning(colour):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (128, 128), (236, 232, 222))
    d = ImageDraw.Draw(im)
    for x in range(0, 128, 32):
        d.rectangle([x, 0, x + 15, 128], fill=colour)
    return im


def charger():
    """An EV charger: white case, green band, the screen, a cable holster."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (128, 256), (226, 228, 226))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 128, 30], fill=(30, 150, 80))
    d.text((64, 15), "EV", font=_font(18), fill=(250, 250, 250), anchor="mm")
    d.rectangle([22, 50, 106, 110], fill=(20, 30, 36))
    d.rectangle([28, 56, 100, 104], fill=(40, 120, 160))
    d.text((64, 80), "READY", font=_font(12), fill=(220, 250, 230), anchor="mm")
    d.ellipse([46, 136, 82, 172], fill=(40, 40, 42))
    d.ellipse([54, 144, 74, 164], fill=(90, 220, 120))
    d.rectangle([0, 236, 128, 256], fill=(60, 62, 64))
    return im


def unit_textures(tex):
    for k in range(len(SHOPS)):
        unit_shop(k).save(tex / f"unit_shop_{k}.jpg", quality=90)
    for k in range(3):
        unit_lobby(k).save(tex / f"unit_lobby_{k}.jpg", quality=90)
        unit_shutter(k).save(tex / f"unit_shutter_{k}.jpg", quality=90)
    for k in range(2):
        unit_wall(k).save(tex / f"unit_wall_{k}.jpg", quality=90)
    unit_garage().save(tex / "unit_garage.jpg", quality=90)
    for name, c in (("red", (176, 40, 36)), ("green", (36, 120, 70)), ("blue", (36, 70, 150))):
        awning(c).save(tex / f"awning_{name}.jpg", quality=90)
    charger().save(tex / "charger.jpg", quality=90)
    print("unit textures:", len(SHOPS), "shops, 3 lobbies, 3 shutters, 2 walls, garage, 3 awnings, charger")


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
    unit_textures(tex)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "baseq3r"))
    ap.add_argument("--cache", default="/tmp/q3r_25years_acg", help="ambientCG download cache")
    ap.add_argument("--units-only", action="store_true", help="only the ground floor unit textures")
    ap.add_argument("--boulders-only", action="store_true", help="only the boulder models")
    ap.add_argument("--city-only", action="store_true", help="only the stage 3 city textures")
    args = ap.parse_args()
    if args.units_only:
        unit_textures(ROOT / "baseq3r" / "textures" / "q3r_25years")
        return
    if args.city_only:
        city_textures(Path(args.cache))
        return
    out = Path(args.out) / OWN
    if args.boulders_only:
        boulders(out)
        return
    boulders(out)
    src = ROOT / "baseq3r" / "models" / "mapobjects"
    leaves(out, src)
    trees(out, src)
    city_textures(Path(args.cache))


def boulders(out):
    out.mkdir(parents=True, exist_ok=True)
    red = [(1.0, 0.9, 0.75), (1.3, 0.8, 0.6), (0.9, 0.9, 1.1), (1.5, 1.1, 0.5), (1.0, 1.2, 0.85)]
    grey = [(1.0, 0.85, 0.7), (1.2, 0.9, 0.55), (0.9, 1.0, 0.8), (1.4, 1.0, 0.45)]
    for k, st in enumerate(red):
        n = build(100 + k, st, OWN + "rock_red", out / f"boulder_red_{k}.md3")
        print(f"boulder_red_{k}.md3", n, "tris")
    for k, st in enumerate(grey):
        n = build(200 + k, st, OWN + "rock_grey", out / f"boulder_grey_{k}.md3")
        print(f"boulder_grey_{k}.md3", n, "tris")


if __name__ == "__main__":
    main()
