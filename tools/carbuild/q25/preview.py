#!/usr/bin/env python3
"""Clay preview of Project 25: lofts design.py and renders two 3/4 views.

    python3 tools/carbuild/q25/preview.py out.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D  # noqa: E402

NX, NS = 220, 70


def resample(pts, n):
    p = np.array(pts, float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, seg[-1], n)
    return np.c_[np.interp(t, seg, p[:, 0]), np.interp(t, seg, p[:, 1])]


def body_grid():
    xs = np.linspace(D.X_REAR, D.X_NOSE, NX)
    G = np.zeros((NX, NS, 3))
    for i, x in enumerate(xs):
        sec = D.section(x, NS - 6)
        for j, (y, z) in enumerate(sec):
            for ax, tr in ((D.AXLE_F, D.TRACK_F), (D.AXLE_R, D.TRACK_R)):
                dx = x - ax
                if abs(dx) < D.ARCH_R and y > tr - 7:
                    za = D.WHEEL_Z + math.sqrt(D.ARCH_R ** 2 - dx * dx)
                    z = max(z, za) if z < za else z
            G[i, j] = (x, y, z)
    return G


def tris_from_grid(G, closed=False):
    a, b = G.shape[:2]
    V = G.reshape(-1, 3)
    T = []
    for i in range(a - 1):
        for j in range(b - 1):
            p, q, r, s = i * b + j, i * b + j + 1, (i + 1) * b + j, (i + 1) * b + j + 1
            T += [(p, r, s), (p, s, q)]
    return V, np.array(T)


def wheel(ax, tr, width):
    n = 40
    rows = []
    for yy in (tr - width / 2, tr + width / 2):
        rows.append([(ax + D.WHEEL_R * math.cos(2 * math.pi * k / n), yy,
                      D.WHEEL_Z + D.WHEEL_R * math.sin(2 * math.pi * k / n)) for k in range(n + 1)])
    rim = [[(ax + r * math.cos(2 * math.pi * k / n), tr + width / 2 + 0.05,
             D.WHEEL_Z + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)] for r in (D.RIM_R, 0.1)]
    return np.array(rows), np.array(rim)


def render(meshes, cam, target, size=(960, 600), fov=32):
    W, H = size
    f = np.array(target, float) - cam
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    foc = (W / 2) / math.tan(math.radians(fov) / 2)
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    img[:] = (np.array((0.80, 0.83, 0.88)) * (1 - yy) + np.array((0.55, 0.56, 0.58)) * yy)[:, None, :] * np.ones((1, W, 1))
    zb = np.full((H, W), np.inf, np.float32)
    light = np.array((0.4, 0.7, 0.9)); light /= np.linalg.norm(light)
    for V, T, col, spec in meshes:
        P = V - cam
        cx, cy, cz = P @ r, P @ u, P @ f
        sx = W / 2 + foc * cx / cz
        sy = H / 2 - foc * cy / cz
        for a, b, c in T:
            n = np.cross(V[b] - V[a], V[c] - V[a])
            ln = np.linalg.norm(n)
            if ln < 1e-9:
                continue
            n /= ln
            if np.dot(n, V[a] - cam) > 0:
                n = -n
            xs_ = np.array((sx[a], sx[b], sx[c])); ys_ = np.array((sy[a], sy[b], sy[c]))
            x0, x1 = max(int(xs_.min()), 0), min(int(xs_.max()) + 1, W)
            y0, y1 = max(int(ys_.min()), 0), min(int(ys_.max()) + 1, H)
            if x0 >= x1 or y0 >= y1:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            d = (ys_[1] - ys_[2]) * (xs_[0] - xs_[2]) + (xs_[2] - xs_[1]) * (ys_[0] - ys_[2])
            if abs(d) < 1e-9:
                continue
            l0 = ((ys_[1] - ys_[2]) * (X - xs_[2]) + (xs_[2] - xs_[1]) * (Y - ys_[2])) / d
            l1 = ((ys_[2] - ys_[0]) * (X - xs_[2]) + (xs_[0] - xs_[2]) * (Y - ys_[2])) / d
            l2 = 1 - l0 - l1
            m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not m.any():
                continue
            z = l0 * cz[a] + l1 * cz[b] + l2 * cz[c]
            sub = zb[y0:y1, x0:x1]
            m &= z < sub
            if not m.any():
                continue
            sub[m] = z[m]
            dif = max(np.dot(n, light), 0)
            view = -(V[a] - cam); view /= np.linalg.norm(view)
            h = light + view; h /= np.linalg.norm(h)
            sp = spec * max(np.dot(n, h), 0) ** 40
            sky = 0.35 + 0.25 * n[2]
            shade = np.array(col) * (0.25 + 0.75 * dif + sky * 0.3) + sp
            img[y0:y1, x0:x1][m] = np.clip(shade, 0, 1)
    return img


def main(out):
    G = body_grid()
    # glass: the greenhouse between the belt and the roof edge
    V, T = tris_from_grid(G)
    Vm = np.c_[V[:, 0], -V[:, 1], V[:, 2]]
    body, glass = [], []
    for t in T:
        c = V[t].mean(0)
        x, y, z = c
        g = D.GH_REAR + 1 < x < D.GH_FRONT - 0.2 and z > D.BELT_Z(x) + 1.3 and z < D.TOP(x) - 1.1 and \
            not (-12 < x < 8 and z > D.TOP(x) - 2.4)
        n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
        mouth = D.SCOOP_MOUTH - 0.2 < x < D.SCOOP_MOUTH + 1.3 and abs(y) < D.SCOOP_W - 0.6 and \
            z > D.TOP(x) + 0.2 and abs(n[0]) > 0.5 * np.linalg.norm(n)
        (glass if g or mouth else body).append(t)
    paint = (0.95, 0.38, 0.06)
    meshes = []
    for VV in (V, Vm):
        meshes.append((VV, np.array(body), paint, 0.35))
        meshes.append((VV, np.array(glass), (0.06, 0.08, 0.10), 0.6))
    for ax, tr, w in ((D.AXLE_F, D.TRACK_F, 9.6), (D.AXLE_R, D.TRACK_R, 11.6)):
        for s in (1, -1):
            rows, rim = wheel(ax, tr, w)
            if s < 0:
                rows = rows * np.array((1, -1, 1)); rim = rim * np.array((1, -1, 1))
            Vw, Tw = tris_from_grid(rows.transpose(1, 0, 2))
            meshes.append((Vw, Tw, (0.08, 0.08, 0.08), 0.1))
            Vr, Tr = tris_from_grid(rim.transpose(1, 0, 2))
            meshes.append((Vr, Tr, (0.75, 0.76, 0.78), 0.5))
    a = render(meshes, np.array((190.0, 130.0, 52.0)), (2, 0, -5))
    b = render(meshes, np.array((-190.0, 130.0, 60.0)), (-2, 0, -5))
    c = render(meshes, np.array((0.0, 280.0, 0.0)), (0, 0, -4), fov=30)
    d = render(meshes, np.array((230.0, 0.0, 20.0)), (0, 0, -4), fov=22)
    top = np.concatenate([a, b], axis=1)
    bot = np.concatenate([c, d], axis=1)
    Image.fromarray((np.concatenate([top, bot], axis=0) * 255).astype(np.uint8)).save(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/q25_clay.png")
