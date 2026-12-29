"""Paint Project 25's textures and write its skins.

usage: gen_textures.py <outdir>

Run after build_model.py (body.md3 and parts.tga). The paint atlases follow
q25/layout.py; the panel gaps (doors, bonnet, engine cover) are drawn on top
of every paint, in the same atlas.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)            # q25/layout.py before ../layout.py
from PIL import Image, ImageDraw  # noqa: E402

import design as D  # noqa: E402
import layout  # noqa: E402
import md3  # noqa: E402
import paint  # noqa: E402

OUT = sys.argv[1]
CAR = os.path.basename(os.path.normpath(OUT))
ALPHA = 238
DECALS = {
    'flank': (-12.5, 13.0, 0.0, 2.2),
    'ends': (-12.0, 12.0),
    # twin stripes over the nose, the scoop, the roof and the engine cover
    'stripes': [(1.3, 4.9, 'stripe'), (-4.9, -1.3, 'stripe')],
    'stripe_front': -8.6,
    'stripe_back': -7.6,
    'side_stripes': [],
    'secret_side_stripes': [([(50.0, -9.4), (-50.0, -9.4), (-50.0, -10.9), (50.0, -10.9)], 'stripe'),
                            ([(50.0, -11.3), (-50.0, -11.3), (-50.0, -11.8), (50.0, -11.8)], 'edge')],
    'side_text': (-1.0, -10.2, 1.35),        # door, above the sill
    'door_roundel': (1.5, -3.6, 4.0),        # door
    'roof_roundel': (-4.0, 0.0, 4.6),        # roof
    'hood_text': (50.6, 1.9),                # nose, ahead of the scoop mouth
}


def gaps(path):
    """panel gaps on one atlas: doors and the side scoop edge on the flanks,
    the bonnet and the engine cover on top"""
    im = Image.open(path).convert('RGBA')
    dr = ImageDraw.Draw(im)
    A = layout.A

    def P(reg, p):
        u, v = layout.atlas(reg, p)
        return (u * A, v * A)
    col = (14, 12, 12, 255)
    w = 2
    for reg, y in (('L', 30.0), ('R', -30.0)):
        def side(x, z):
            return P(reg, (x, y, z))
        z_top_f, z_top_r = D.DLO_LOW(14.0) - 0.3, D.DLO_LOW(-12.6) - 0.3
        dr.line([side(14.0, z_top_f), side(15.2, -6.0), side(14.6, -11.9)], fill=col, width=w)   # door front
        dr.line([side(-12.6, z_top_r), side(-12.9, -11.9)], fill=col, width=w)                 # door rear
        dr.line([side(14.6, -11.9), side(-12.9, -11.9)], fill=col, width=w)                    # door bottom
    for x0, x1, y0, y1 in ((19.5, 55.5, 9.8, 15.0), (-49.0, -30.5, 10.8, 10.8)):
        # bonnet: narrower at the nose; engine cover around the louvres
        q = [P('T', (x0, -y0, 0)), P('T', (x1, -y1, 0)), P('T', (x1, y1, 0)), P('T', (x0, y0, 0))]
        dr.line(q + [q[0]], fill=col, width=w)
    im.save(path, compression='tga_rle')


# Project 25 has four paints of its own: the colour over the nose, the doors
# and the front of the roof, running out into black over the haunches and the
# tail in one fine fade, a small "25" in the colour on the black haunches.
import numpy as np  # noqa: E402
from PIL import ImageFont  # noqa: E402

PAINTS = {'red': (200, 10, 12), 'blue': (12, 46, 200), 'green': (22, 168, 40), 'yellow': (250, 188, 6)}
BLACK = (13, 13, 15)
FADE_FROM, FADE_TO = 10.0, -44.0          # full colour ahead of FADE_FROM, black behind FADE_TO
SS = 2                                    # supersampling


def coords(n):
    """x and z (design units) of every atlas pixel, and its region"""
    L = layout
    k = n / L.A
    py, px = np.mgrid[0:n, 0:n].astype(float) / k + 0.5 / k
    X = np.full((n, n), L.X0)
    Z = np.full((n, n), 0.0)
    reg = np.full((n, n), '', dtype='<U1')
    W, HZ, HY = (L.X1 - L.X0) * L.SC, (L.Z1 - L.Z0) * L.SC, (L.Y1 - L.Y0) * L.SC

    def box(r, w, h):
        return (px >= r[0]) & (px < r[0] + w) & (py >= r[1]) & (py < r[1] + h)
    for name, r, w, h in (('L', L.R_LSIDE, W, HZ), ('R', L.R_RSIDE, W, HZ), ('T', L.R_TOP, W, HY),
                          ('F', L.R_FRONT, HY, HZ), ('B', L.R_BACK, HY, HZ)):
        m = box(r, w, h)
        reg[m] = name
        if name == 'L':
            X[m] = L.X1 - (px[m] - r[0]) / L.SC
        elif name in 'RT':
            X[m] = L.X0 + (px[m] - r[0]) / L.SC
        elif name == 'F':
            X[m] = L.X1
        if name in 'LRFB':
            Z[m] = L.Z1 - (py[m] - r[1]) / L.SC
    return X, Z, reg


def lin(c):
    return (np.asarray(c, float) / 255.0) ** 2.2


def livery(base):
    n = int(layout.A) * SS
    X, Z, reg = coords(n)
    t = np.clip((X - FADE_TO) / (FADE_FROM - FADE_TO), 0.0, 1.0)
    t = t * t * (3 - 2 * t)                                    # smoothstep
    col = lin(BLACK)[None, None] + (lin(base) - lin(BLACK))[None, None] * t[..., None]
    # flanks a little darker towards the sills, the ends too
    zd, zr = DECALS['flank'][0], DECALS['flank'][1]
    side = np.isin(reg, ['L', 'R'])
    shadek = np.where(side, 0.80 + 0.22 * np.clip((Z - zd) / zr, 0, 1), 1.0)
    shadek = np.where(np.isin(reg, ['F', 'B']), 0.86 + 0.14 * np.clip((Z + 12.0) / 12.0, 0, 1), shadek)
    col *= (shadek ** 2.2)[..., None]
    rgb = np.clip(col ** (1 / 2.2) * 255.0 + np.random.default_rng(25).uniform(-0.5, 0.5, col.shape), 0, 255)
    img = np.dstack([rgb, np.full((n, n), ALPHA)]).astype(np.uint8)
    im = Image.fromarray(img, 'RGBA')
    dr = ImageDraw.Draw(im)
    L = layout
    dr.rectangle([L.R_UNDER[0] * SS, L.R_UNDER[1] * SS, n, n], fill=(20, 20, 22, 250))
    # a small "25" in the colour on each black haunch
    f = ImageFont.truetype(paint.FONT_NUM, int(4.4 * L.SC * SS))
    ink = tuple(int(round(v)) for v in (np.asarray(BLACK) + (np.asarray(base) - np.asarray(BLACK)) * 0.85)) + (ALPHA,)
    for reg_ in 'LR':
        u, v = L.atlas(reg_, (-47.5, 0.0, -5.2))
        dr.text((u * n, v * n), '25', font=f, fill=ink, anchor='mm')
    return im.resize((int(L.A), int(L.A)), Image.LANCZOS)


for n, c in PAINTS.items():
    path = os.path.join(OUT, n + '_main.tga')
    livery(c).save(path, compression='tga_rle')
    gaps(path)
paint.shared_parts(OUT, ('glass', 'chrome'))
TEX = {'glass': 'glass', 'chrome': 'chrome', 'parts': 'parts', 'under': 'parts', 'interior': 'parts', 'hlights': 'parts', 'rlights': 'parts'}
names = [s.name for s in md3.load(os.path.join(OUT, 'body.md3')).surfs]
pdir = 'models/players/%s/' % CAR
for skin in PAINTS:
    lines = ['%s,%s%s_main.tga' % (n, pdir, skin) for n in names if n.startswith('body_')]
    lines += ['%s,%s%s.tga' % (n, pdir, TEX[n.rstrip('0123456789')]) for n in names if not n.startswith('body_')]
    lines += [t + ',' for t in paint.TAGS]
    with open(os.path.join(OUT, skin + '.skin'), 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
print('ok')
