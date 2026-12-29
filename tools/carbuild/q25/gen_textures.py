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


p = paint.Painter(layout, DECALS, ALPHA)
p.paint_all(OUT)
for n in list(paint.PLAIN) + list(paint.RALLY):
    gaps(os.path.join(OUT, n + '_main.tga'))
paint.shared_parts(OUT, ('glass', 'chrome'))
TEX = {'glass': 'glass', 'chrome': 'chrome', 'parts': 'parts', 'under': 'parts', 'interior': 'parts', 'hlights': 'parts', 'rlights': 'parts'}
names = [s.name for s in md3.load(os.path.join(OUT, 'body.md3')).surfs]
paint.write_skins(OUT, 'models/players/%s/' % CAR, [],
                  [n for n in names if n.startswith('body_')],
                  [(n, TEX[n.rstrip('0123456789')]) for n in names if not n.startswith('body_')])
print('ok')
