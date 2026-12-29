#!/usr/bin/env python3
"""Build Project 25's body.md3 and wheel.md3 from geometry.py.

    python3 tools/carbuild/q25/build_model.py <outdir>     (models/players/<car>)

The body is generated (design.py, geometry.py): paint gets the projection
atlas of layout.py, glass and chrome the shared box mapping, the dark parts
and the lamps a colour palette (parts.tga). Everything is lifted from the
design's ground onto the game's (the physics stands a wheel of radius r on
the ground when its tag is at r - 16.2).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import design as D  # noqa: E402
import geometry  # noqa: E402
import mesh  # noqa: E402
from carlib import BACKWARD, ID, WL, WR, Builder, build_wheel, save, snap_lights, tri_normal, wheel_tag_z  # noqa
from layout import X0, X1, Y0, Y1, Z0, Z1, atlas, region  # noqa: E402

CAR = os.environ.get('Q25_CAR', 'project25')
P = 'models/players/%s/' % CAR
LIFT = (0.0, 0.0, wheel_tag_z(D.WHEEL_R) - D.WHEEL_Z)
REAR_W, FRONT_W = 11.6, 9.6          # tyre widths (wheel.md3 has the rear one)

PALETTE = {
    'trim': (0.03, 0.03, 0.035), 'grille': (0.015, 0.015, 0.018), 'under': (0.07, 0.07, 0.075),
    'interior': (0.10, 0.10, 0.11), 'headlamp': (0.92, 0.94, 1.00), 'taillamp': (0.85, 0.04, 0.03),
}
PAL_N = 4
CELL = {m: i for i, m in enumerate(PALETTE)}


def pal_uv(m):
    i = CELL[m]
    return [((i % PAL_N) + 0.5) / PAL_N, ((i // PAL_N) + 0.5) / PAL_N]


BOX = {'X': (X0, X1), 'Y': (Y0, Y1), 'Z': (Z0, Z1)}


def box_uv(reg, p):
    (a0, a1), (b0, b1) = {'L': (BOX['X'], BOX['Z']), 'R': (BOX['X'], BOX['Z']), 'F': (BOX['Y'], BOX['Z']),
                          'B': (BOX['Y'], BOX['Z'])}.get(reg, (BOX['X'], BOX['Y']))
    i, j = {'L': (0, 2), 'R': (0, 2), 'F': (1, 2), 'B': (1, 2)}.get(reg, (0, 1))
    return [(p[i] - a0) / (a1 - a0), (b1 - p[j]) / (b1 - b0)]


def main(out):
    os.makedirs(out, exist_ok=True)
    tris, mats = geometry.build()
    surfs, current = {}, {}

    def surf(group, tex):
        name = current.get(group, group)
        b = surfs.get(name)
        if b is not None and (len(b.verts) > 9000 or len(b.s.tris) > 19000):
            n = 2
            while '%s%d' % (group, n) in surfs:
                n += 1
            name, b = '%s%d' % (group, n), None
        if b is None:
            b = surfs[name] = Builder(name, P + tex + '.tga', LIFT)
            current[group] = name
        return b

    counts = {}
    for m in sorted(set(mats)):
        T = tris[mats == m]
        verts, faces = mesh.weld(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
        cn = mesh.corner_normals(verts, faces, 40.0 if m == 'paint' else 30.0)
        counts[m] = len(faces)
        for f, face in enumerate(faces):
            pts = [tuple(verts[i]) for i in face]
            fn = tri_normal(pts)
            if fn == (0.0, 0.0, 0.0) or not all(map(math.isfinite, fn)):
                continue
            ns = [tuple(n) for n in cn[f]]
            cx = sum(p[0] for p in pts) / 3
            cy = sum(p[1] for p in pts) / 3
            if m == 'paint':
                b = surf('body_%s%s' % ('f' if cx >= 0 else 'r', 'l' if cy >= 0 else 'r'), 'red_main')
                uvs = [atlas(region(fn), p) for p in pts]
            elif m in ('glass', 'chrome'):
                b = surf(m, m)
                uvs = [box_uv(region(fn), p) for p in pts]
            elif m == 'hlamp':
                b = surf('hlights', 'parts')
                uvs = [pal_uv('headlamp')] * 3
            elif m == 'tlamp':
                b = surf('rlights', 'parts')
                uvs = [pal_uv('taillamp')] * 3
            else:
                # the underbody and the cabin on surfaces of their own (the wreck
                # cutter never makes panels of them), all on the palette
                b = surf(m if m in ('under', 'interior') else 'parts', 'parts')
                uvs = [pal_uv(m)] * 3
            # md3 order: Builder.tri flips; geometry faces are counter-clockwise from outside
            b.tri([b.vert(pts[k], ns[k], uvs[k]) for k in range(3)])
    groups = ['body_fl', 'body_fr', 'body_rl', 'body_rr', 'glass', 'chrome', 'parts', 'under', 'interior', 'hlights', 'rlights']
    order = sorted(surfs, key=lambda n: (groups.index(n.rstrip('0123456789')), n))

    # ---- tags
    inset = (REAR_W - FRONT_W) / 2
    fy, ry = D.TRACK_F - inset, D.TRACK_R
    wz = D.WHEEL_Z
    hl_x, hl_y = 51.7, 17.0
    ring_x = -57.6
    tags = [
        ('tag_wheelfl', [D.AXLE_F, fy, wz], WL), ('tag_wheelfr', [D.AXLE_F, -fy, wz], WR),
        ('tag_wheelrl', [D.AXLE_R, ry, wz], WL), ('tag_wheelrr', [D.AXLE_R, -ry, wz], WR),
        ('tag_weapon', [-4.0, 0.0, D.TOP(-4.0)], ID),
        ('tag_plate', [-57.9, 0.0, -5.9], ID),
        ('tag_turbo', [-59.0, 0.0, -11.2], BACKWARD),
        ('tag_smoke', [42.0, 0.0, 0.0], BACKWARD),
        ('tag_hlite1', [hl_x, hl_y, D.TOP(hl_x) - 3.0], ID), ('tag_hlite2', [hl_x, -hl_y, D.TOP(hl_x) - 3.0], ID),
        ('tag_blite1', [ring_x, -17.5, -0.25], ID), ('tag_blite2', [ring_x, 17.5, -0.25], ID),
        ('tag_rlite1', [ring_x, -12.0, -0.25], ID), ('tag_rlite2', [ring_x, 12.0, -0.25], ID),
    ]
    tags = [(n, [float(o[0]), float(o[1]), float(o[2]) + LIFT[2]], a) for n, o, a in tags]
    tags = snap_lights(tags, [surfs[n] for n in order])
    bmn, bmx, rad = save(os.path.join(out, 'body.md3'), P + 'body.md3', [surfs[n].done() for n in order],
                         tags, CAR.encode())
    with open(os.path.join(out, 'red.skin'), 'w', newline='\n') as f:
        for n in order:
            g = n.rstrip('0123456789')
            t = 'red_main' if g.startswith('body_') else ('parts' if g in ('parts', 'under', 'interior', 'hlights', 'rlights') else g)
            f.write('%s,%s%s.tga\n' % (n, P, t))
        for n, o, a in tags:
            f.write('%s,\n' % n)
    print('body bounds %s %s radius %.1f' % ([round(c, 1) for c in bmn], [round(c, 1) for c in bmx], rad))
    print('triangles', {m: c for m, c in counts.items()}, 'total', sum(counts.values()))
    for n, o, a in tags:
        print('  %-12s %s' % (n, [round(c, 2) for c in o]))

    # ---- parts palette
    from PIL import Image
    pal = np.zeros((PAL_N * 8, PAL_N * 8, 3), np.uint8)
    for m, i in CELL.items():
        pal[(i // PAL_N) * 8:(i // PAL_N) * 8 + 8, (i % PAL_N) * 8:(i % PAL_N) * 8 + 8] = \
            [min(255, int(round(255 * (v ** (1 / 2.2))))) for v in PALETTE[m]]
    Image.fromarray(pal).save(os.path.join(out, 'parts.tga'), compression='tga_rle')

    # ---- wheel: a tyre (rear width) for the shared rim selection
    R, W, rr = D.WHEEL_R, REAR_W, D.RIM_R
    prof = [(-W / 2, rr + 0.2), (-W / 2 - 0.25, rr + 1.0), (-W / 2 - 0.35, R - 1.2), (-W / 2 + 0.1, R - 0.25),
            (-W / 2 + 0.9, R), (W / 2 - 0.9, R), (W / 2 - 0.1, R - 0.25), (W / 2 + 0.35, R - 1.2),
            (W / 2 + 0.25, rr + 1.0), (W / 2, rr + 0.2)]
    n = 48
    tire = []
    for (x0, r0), (x1, r1) in zip(prof, prof[1:]):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            def P3(x, r, a):
                return (x, r * math.cos(a), r * math.sin(a))
            q = [P3(x0, r0, a0), P3(x0, r0, a1), P3(x1, r1, a1), P3(x1, r1, a0)]
            nx, nr = (r1 - r0), -(x1 - x0)
            ln = math.hypot(nx, nr) or 1
            nx, nr = -nx / ln, -nr / ln
            if nr < 0:
                nx, nr = -nx, -nr
            norms = [(nx, nr * math.cos(a), nr * math.sin(a)) for a in (a0, a1, a1, a0)]
            for t in ((0, 1, 2), (0, 2, 3)):
                pts = [q[i] for i in t]
                ns = [norms[i] for i in t]
                fn = tri_normal(pts)
                if sum(fn[i] * ns[0][i] for i in range(3)) < 0:
                    pts, ns = [pts[0], pts[2], pts[1]], [ns[0], ns[2], ns[1]]
                tire.append((pts, ns))
    o_out, o_in, wmn, wmx = build_wheel(tire, R, os.path.join(out, 'wheel.md3'), P + 'wheel.md3')
    # like the other cars: the shared brushed rim texture (the game draws the
    # 3D rim the player picked; this one is for previews and icons)
    import md3
    wm = md3.load(os.path.join(out, 'wheel.md3'))
    for sf in wm.surfs:
        if sf.name == 'w_rim':
            sf.shaders = [('models/rims/brushed.tga', 0)]
    md3.save(wm, os.path.join(out, 'wheel.md3'))
    print('wheel radius %.2f bounds %s %s' % (R, [round(v, 2) for v in wmn], [round(v, 2) for v in wmx]))


if __name__ == '__main__':
    main(sys.argv[1])
