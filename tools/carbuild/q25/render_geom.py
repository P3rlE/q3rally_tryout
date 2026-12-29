#!/usr/bin/env python3
"""Material preview of geometry.build() (four views) -> png."""
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D  # noqa: E402
import geometry  # noqa: E402
from preview import render, tris_from_grid, wheel  # noqa: E402

COL = {'paint': ((0.95, 0.36, 0.05), 0.45), 'glass': ((0.05, 0.07, 0.09), 0.8), 'trim': ((0.04, 0.04, 0.05), 0.2),
       'grille': ((0.02, 0.02, 0.02), 0.05), 'under': ((0.10, 0.10, 0.11), 0.05), 'chrome': ((0.8, 0.8, 0.82), 0.9),
       'hlamp': ((0.92, 0.94, 1.0), 0.9), 'tlamp': ((0.85, 0.06, 0.05), 0.6), 'interior': ((0.12, 0.12, 0.13), 0.1)}


def main(out, views="all"):
    t0 = time.time()
    tris, mats = geometry.build()
    print('triangles', len(tris), {m: int((mats == m).sum()) for m in sorted(set(mats))}, '%.1fs' % (time.time() - t0))
    meshes = []
    for m in sorted(set(mats)):
        T = tris[mats == m]
        V = T.reshape(-1, 3)
        I = np.arange(len(V)).reshape(-1, 3)
        col, spec = COL[m]
        meshes.append((V, I, col, spec))
    for ax, tr, w in ((D.AXLE_F, D.TRACK_F, 9.6), (D.AXLE_R, D.TRACK_R, 11.6)):
        for s in (1, -1):
            rows, rim = wheel(ax, tr, w)
            if s < 0:
                rows = rows * np.array((1, -1, 1)); rim = rim * np.array((1, -1, 1))
            Vw, Tw = tris_from_grid(rows.transpose(1, 0, 2))
            meshes.append((Vw, Tw, (0.06, 0.06, 0.06), 0.1))
            Vr, Tr = tris_from_grid(rim.transpose(1, 0, 2))
            meshes.append((Vr, Tr, (0.62, 0.63, 0.66), 0.5))
    cams = [((150.0, 105.0, 42.0), (4, 0, -5), 32), ((-150.0, 105.0, 48.0), (-4, 0, -5), 32),
            ((0.0, 250.0, 2.0), (0, 0, -4), 30), ((220.0, 0.0, 16.0), (0, 0, -5), 22),
            ((-220.0, 0.0, 10.0), (0, 0, -5), 22), ((60.0, 60.0, 130.0), (10, 0, -6), 40)]
    imgs = [render(meshes, np.array(c), t, fov=f) for c, t, f in cams]
    top = np.concatenate(imgs[0:2], axis=1)
    mid = np.concatenate(imgs[2:4], axis=1)
    bot = np.concatenate(imgs[4:6], axis=1)
    Image.fromarray((np.concatenate([top, mid, bot], axis=0) * 255).astype(np.uint8)).save(out)
    print('render %.1fs' % (time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/q25_geom.png")
