#!/usr/bin/env python3
"""Lighter copies of MD3 models for maps: vertex clustering. Vertices closer
than a grid cell (and with nearly the same texture coordinates, so seams
stay) are merged, triangles that collapse are dropped. Good for props that
misc_model bakes into a BSP, where every triangle is drawn (and drawn again
for the sun shadows).

    python3 tools/maptools/md3_lod.py in.md3 out.md3 --cell 1.5
    python3 tools/maptools/md3_lod.py in.md3 out.md3 --target 600

With --target the cell grows until the model has at most that many triangles.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_parked_cars import Surface, read_md3, write_md3   # noqa: E402

UV_CELL = [1.0 / 16]           # --uv-cell: larger merges across texture seams (plain props)


def cluster_surface(s, cell):
    keys, rep, new_xyz, new_st, nsum = {}, [], [], [], []
    for v, t, n in zip(s.xyz, s.st, s.normals):
        k = (round(v[0] / cell), round(v[1] / cell), round(v[2] / cell),
             round(t[0] / UV_CELL[0]), round(t[1] / UV_CELL[0]))
        if k not in keys:
            keys[k] = len(new_xyz)
            new_xyz.append(v)
            new_st.append(t)
            nsum.append(list(n))
        else:
            acc = nsum[keys[k]]
            for i in range(3):
                acc[i] += n[i]
        rep.append(keys[k])
    tris, seen = [], set()
    for a, b, c in s.tris:
        a, b, c = rep[a], rep[b], rep[c]
        if a == b or b == c or a == c:
            continue
        key = tuple(sorted((a, b, c)))
        if key in seen:
            continue
        seen.add(key)
        tris.append((a, b, c))
    normals = []
    for acc in nsum:
        ln = math.sqrt(sum(x * x for x in acc)) or 1.0
        normals.append(tuple(x / ln for x in acc))
    return Surface(s.name, s.shader, tris, new_st, new_xyz, normals)


def reduce(surfs, cell):
    out = [cluster_surface(s, cell) for s in surfs]
    return [s for s in out if s.tris]


def reduce_to(surfs, target, cell=0.5):
    """Grow the cell until the model has at most target triangles."""
    out = reduce(surfs, cell)
    while sum(len(s.tris) for s in out) > target and cell < 64:
        cell *= 1.25
        out = reduce(surfs, cell)
    return out, cell


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--cell", type=float, default=None)
    ap.add_argument("--target", type=int, default=None)
    ap.add_argument("--uv-cell", type=float, default=1.0 / 16)
    a = ap.parse_args()
    UV_CELL[0] = a.uv_cell
    surfs, _, _ = read_md3(Path(a.src))
    before = sum(len(s.tris) for s in surfs)
    if a.target:
        out, cell = reduce_to(surfs, a.target)
    else:
        cell = a.cell or 1.0
        out = reduce(surfs, cell)
    write_md3(Path(a.dst), out)
    print(f"{a.src}: {before} -> {sum(len(s.tris) for s in out)} triangles (cell {cell:.2f})")


if __name__ == "__main__":
    main()
