#!/usr/bin/env python3
"""A light street lamp for maps with many of them: the shape of
q3r_lanterns/streetlamp.md3 (pole at the origin, arm along +x, head at x 95,
328 high) with an eight sided pole and box arm and head, 60 triangles plus
the original lens instead of 770. Same textures (pole, lens).

    python3 tools/maptools/make_lamp_lite.py
writes baseq3r/models/mapobjects/q3r_lanterns/streetlamp_lite.md3
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_parked_cars import Surface, read_md3, write_md3   # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "baseq3r" / "models" / "mapobjects" / "q3r_lanterns" / "streetlamp.md3"
DST = SRC.with_name("streetlamp_lite.md3")
POLE = "models/mapobjects/q3r_lanterns/pole"


class Mesh:
    def __init__(self):
        self.xyz, self.st, self.n, self.tris = [], [], [], []

    def quad(self, a, b, c, d, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        """Corners counter clockwise seen from outside."""
        e1 = [b[i] - a[i] for i in range(3)]
        e2 = [d[i] - a[i] for i in range(3)]
        nx, ny, nz = e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        base = len(self.xyz)
        for p, t in zip((a, b, c, d), uv):
            self.xyz.append(p)
            self.st.append(t)
            self.n.append((nx / ln, ny / ln, nz / ln))
        # MD3 triangles wind clockwise seen from the front
        self.tris += [(base, base + 2, base + 1), (base, base + 3, base + 2)]

    def ring(self, z0, r0, z1, r1, sides=8):
        for k in range(sides):
            a0, a1 = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
            p = lambda a, r, z: (r * math.cos(a), r * math.sin(a), z)
            u0, u1 = 2.0 * k / sides, 2.0 * (k + 1) / sides
            self.quad(p(a0, r0, z0), p(a1, r0, z0), p(a1, r1, z1), p(a0, r1, z1),
                      ((u0, z0 / 25), (u1, z0 / 25), (u1, z1 / 25), (u0, z1 / 25)))

    def box(self, lo, hi):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))     # top
        self.quad((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))     # bottom
        self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))     # -y
        self.quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))     # +y
        self.quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))     # +x
        self.quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))     # -x


def main():
    m = Mesh()
    m.ring(0, 11, 22, 6)          # foot
    m.ring(22, 6, 304, 4)         # pole
    m.box((-4, -3, 302), (80, 3, 310))          # arm
    m.box((70, -11, 316), (106, 11, 326))       # head (the lens hangs under it)
    m.box((76, -3, 308), (84, 3, 316))          # neck
    pole = Surface("pole_0", POLE, m.tris, m.st, m.xyz, m.n)
    lens = [s for s in read_md3(SRC)[0] if "lens" in s.shader]
    write_md3(DST, [pole] + lens)
    print(f"{DST.name}: {len(m.tris) + sum(len(s.tris) for s in lens)} triangles")


if __name__ == "__main__":
    main()
