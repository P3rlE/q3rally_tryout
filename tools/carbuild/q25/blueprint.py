#!/usr/bin/env python3
"""Blueprint sheet of Project 25 (side, top, front, rear) from design.py.

    python3 tools/carbuild/q25/blueprint.py out.png
"""
import math
import os
import sys

import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import (ARCH_R, AXLE_F, AXLE_R, BELT_Z, BOTTOM, DLO_FRONT, DLO_LOW, DLO_REAR, DLO_TOP, GH_BASE_W,  # noqa
                    GH_FRONT, GH_REAR, GROUND, HALF_W, RIM_R, ROOF_W, TOP, TRACK_F, TRACK_R, UNITS_PER_M, WHEEL_R,
                    WHEEL_Z, X_NOSE, X_REAR, section)

W, H = 2400, 1500
S = 9.5                        # pixels per unit
BG, LINE, THIN, ACC = (0.06, 0.16, 0.30), (0.92, 0.96, 1.0), (0.55, 0.70, 0.88), (1.0, 0.45, 0.10)


def xs(a, b, n=200):
    return [a + (b - a) * i / n for i in range(n + 1)]


class View:
    def __init__(self, cr, ox, oy, flip=False):
        self.cr, self.ox, self.oy, self.flip = cr, ox, oy, flip

    def p(self, u, v):
        return self.ox + (-u if self.flip else u) * S, self.oy - v * S

    def poly(self, pts, close=True, width=2.4, color=LINE, dash=None, fill=None):
        cr = self.cr
        cr.new_path()
        for i, (u, v) in enumerate(pts):
            (cr.move_to if i == 0 else cr.line_to)(*self.p(u, v))
        if close:
            cr.close_path()
        if fill:
            cr.set_source_rgba(*fill)
            cr.fill_preserve()
        cr.set_source_rgb(*color)
        cr.set_line_width(width)
        cr.set_dash(dash or [])
        cr.stroke()

    def circle(self, u, v, r, width=2.0, color=LINE, fill=None, dash=None):
        cr = self.cr
        cr.new_path()
        cr.arc(*self.p(u, v), r * S, 0, 2 * math.pi)
        if fill:
            cr.set_source_rgba(*fill)
            cr.fill_preserve()
        cr.set_source_rgb(*color)
        cr.set_line_width(width)
        cr.set_dash(dash or [])
        cr.stroke()

    def text(self, u, v, s, size=20, color=THIN, center=True):
        cr = self.cr
        cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(size)
        x, y = self.p(u, v)
        ext = cr.text_extents(s)
        cr.move_to(x - (ext[2] / 2 if center else 0), y)
        cr.set_source_rgb(*color)
        cr.show_text(s)


def wheel_side(v, x):
    v.circle(x, WHEEL_Z, WHEEL_R, 2.4, fill=(0.03, 0.07, 0.14, 1))
    v.circle(x, WHEEL_Z, RIM_R, 1.8, THIN)
    for k in range(10):                                   # twin-spoke rim
        a = 2 * math.pi * k / 10
        v.poly([(x + 1.4 * math.cos(a), WHEEL_Z + 1.4 * math.sin(a)),
                (x + RIM_R * math.cos(a + 0.12), WHEEL_Z + RIM_R * math.sin(a + 0.12))], close=False, width=1.4,
               color=THIN)
    v.circle(x, WHEEL_Z, 1.4, 1.6, THIN)
    v.circle(x - 0.0, WHEEL_Z, 4.6, 1.2, ACC, dash=[4, 3])        # brake disc / caliper hint


def side_outline():
    """Silhouette with the wheel arches cut into the underside."""
    top = [(x, TOP(x)) for x in xs(X_REAR, X_NOSE)]
    bottom = []
    for x in xs(X_NOSE, X_REAR, 400):
        z = BOTTOM(x)
        for ax in (AXLE_F, AXLE_R):
            dx = x - ax
            if abs(dx) < ARCH_R:
                z = max(z, WHEEL_Z + math.sqrt(ARCH_R ** 2 - dx * dx))
        bottom.append((x, z))
    return top + bottom


def side_view(cr):
    v = View(cr, 110 + 62 * S, 470)
    v.text(0, 15.5, "SEITE", 24, LINE)
    v.poly([(X_REAR - 4, GROUND), (X_NOSE + 4, GROUND)], close=False, width=1.2, color=THIN)
    v.poly(side_outline(), width=3.0, fill=(0.10, 0.24, 0.42, 1))
    # belt crease, sill, haunch line over the rear wheel
    v.poly([(x, BELT_Z(x)) for x in xs(-50, 50)], close=False, width=1.6, color=THIN)
    v.poly([(x, -11.6) for x in xs(-21.5, 23.0)], close=False, width=1.4, color=THIN)
    v.poly([(x, BELT_Z(x) - 4.5 - 2.6 * math.exp(-((x + 33) / 9) ** 2)) for x in xs(-46, -16)], close=False,
           width=1.4, color=THIN)
    from design import SCOOP_H, SCOOP_MOUTH, SCOOP_X0, scoop_height
    v.poly([(x, TOP(x) + scoop_height(x, 0.0)) for x in xs(SCOOP_X0, SCOOP_MOUTH + 1.2, 60)], close=False,
           width=1.8, color=LINE)
    v.poly([(SCOOP_MOUTH, TOP(SCOOP_MOUTH) + 0.1), (SCOOP_MOUTH, TOP(SCOOP_MOUTH) + SCOOP_H - 0.1)],
           close=False, width=3.0, color=(0.02, 0.05, 0.10))
    # side glass and pillars
    dlo = [(x, DLO_LOW(x)) for x in xs(DLO_REAR, DLO_FRONT, 60)] + \
          [(x, DLO_TOP(x)) for x in xs(DLO_FRONT, DLO_REAR, 60)]
    v.poly(dlo, width=2.0, fill=(0.03, 0.08, 0.16, 1))
    v.poly([(14.5, 2.4), (19.0, 0.6)], close=False, width=1.6, color=THIN)            # A pillar foot
    # door cut and handle, side scoop ahead of the rear wheel, NACA on the haunch
    v.poly([(15.8, 0.9), (16.6, -6.0), (15.6, -11.6)], close=False, width=1.6, color=THIN)
    v.poly([(-12.0, 1.4), (-12.6, -11.6)], close=False, width=1.6, color=THIN)
    v.poly([(-4.0, -1.4), (-9.0, -1.2)], close=False, width=3.0, color=THIN)
    scoop = [(-13.6, -0.6), (-22.0, -1.4), (-22.6, -7.6), (-18.0, -9.6), (-14.4, -8.6)]
    v.poly(scoop, width=2.0, fill=(0.02, 0.05, 0.10, 1))
    for k in range(4):
        z = -2.4 - 1.6 * k
        v.poly([(-14.6 - 0.2 * k, z), (-21.6, z - 0.3)], close=False, width=1.0, color=THIN)
    v.poly([(-28.0, 5.6), (-36.0, 4.4), (-36.2, 3.4), (-30.0, 4.6)], width=1.4, color=THIN)
    # mirror, head lamp, tail lamp, ducktail lip, exhaust, splitter
    v.poly([(13.6, 3.0), (11.0, 4.6), (8.6, 4.4), (9.4, 2.8)], width=1.8, fill=(0.10, 0.24, 0.42, 1))
    v.poly([(46.5, -3.0), (55.6, -6.6), (56.4, -8.0), (48.0, -5.2)], width=2.0, fill=(0.95, 0.95, 1.0, 0.25))
    v.poly([(-56.4, 1.2), (-57.6, -1.4), (-57.0, -2.2), (-55.6, 0.2)], width=2.0, fill=(1.0, 0.2, 0.15, 0.6))
    v.poly([(-46.0, 3.1), (-50.0, 3.9), (-53.0, 3.6), (-52.0, 4.6), (-48.0, 4.3)], width=1.6, color=ACC)
    v.poly([(-57.2, -10.2), (-59.2, -10.4), (-59.2, -12.0), (-57.4, -11.9)], width=1.6, color=THIN)
    v.poly([(52.0, -15.4), (59.0, -14.6)], close=False, width=2.0, color=THIN)
    for x in (AXLE_F, AXLE_R):
        wheel_side(v, x)
    # dimensions
    def dim(a, b, z, label):
        v.poly([(a, z), (b, z)], close=False, width=1.2, color=ACC)
        for e in (a, b):
            v.poly([(e, z - 0.6), (e, z + 0.6)], close=False, width=1.2, color=ACC)
        v.text((a + b) / 2, z - 1.4, label, 18, ACC)
    dim(X_REAR, X_NOSE, GROUND - 3.2, f"{(X_NOSE - X_REAR) / UNITS_PER_M:.2f} m")
    dim(AXLE_R, AXLE_F, GROUND - 6.8, f"Radstand {(AXLE_F - AXLE_R) / UNITS_PER_M:.2f} m")
    hgt = (TOP(-6) - GROUND) / UNITS_PER_M
    v.poly([(X_NOSE + 6, GROUND), (X_NOSE + 6, TOP(-6))], close=False, width=1.2, color=ACC)
    v.text(X_NOSE + 6, TOP(-6) + 1.0, f"{hgt:.2f} m", 18, ACC)
    return v


def top_view(cr):
    v = View(cr, 110 + 62 * S, 1110)
    v.text(0, 30.5, "DRAUFSICHT", 24, LINE)
    for ax, tr, wid in ((AXLE_F, TRACK_F, 9.6), (AXLE_R, TRACK_R, 11.6)):
        for s in (1, -1):
            y0, y1 = s * (tr - wid / 2), s * (tr + wid / 2)
            v.poly([(ax - WHEEL_R, y0), (ax + WHEEL_R, y0), (ax + WHEEL_R, y1), (ax - WHEEL_R, y1)], width=1.4,
                   color=THIN, dash=[5, 4])
    half = [(x, HALF_W(x)) for x in xs(X_REAR, X_NOSE)]
    v.poly(half + [(x, -y) for x, y in reversed(half)], width=3.0, fill=(0.10, 0.24, 0.42, 1))
    gh = [(x, GH_BASE_W(x)) for x in xs(GH_REAR, GH_FRONT, 80)]
    v.poly(gh + [(x, -y) for x, y in reversed(gh)], width=1.8, color=THIN)
    roof = [(x, ROOF_W(x)) for x in xs(-16.0, 8.0, 60)]
    v.poly(roof + [(x, -y) for x, y in reversed(roof)], width=1.6, color=THIN)
    ws = [(8.0, ROOF_W(8)), (19.0, GH_BASE_W(19)), (19.0, -GH_BASE_W(19)), (8.0, -ROOF_W(8))]
    v.poly(ws, width=1.8, fill=(0.03, 0.08, 0.16, 1))
    rw = [(-16.0, ROOF_W(-16)), (-30.0, GH_BASE_W(-30) - 1), (-30.0, -GH_BASE_W(-30) + 1), (-16.0, -ROOF_W(-16))]
    v.poly(rw, width=1.8, fill=(0.03, 0.08, 0.16, 1))
    for k in range(6):                                           # louvres over the engine
        x = -34.0 - 2.2 * k
        v.poly([(x, 9.0 - 0.4 * k), (x, -9.0 + 0.4 * k)], close=False, width=1.4, color=THIN)
    from design import SCOOP_MOUTH, SCOOP_W, SCOOP_X0
    sc = [(SCOOP_X0, 4.6), (SCOOP_MOUTH - 4, SCOOP_W), (SCOOP_MOUTH, SCOOP_W), (SCOOP_MOUTH, -SCOOP_W),
          (SCOOP_MOUTH - 4, -SCOOP_W), (SCOOP_X0, -4.6)]
    v.poly(sc, width=1.8, color=LINE)                            # bonnet scoop
    v.poly([(SCOOP_MOUTH - 0.6, SCOOP_W - 0.8), (SCOOP_MOUTH, SCOOP_W - 0.8), (SCOOP_MOUTH, -SCOOP_W + 0.8),
            (SCOOP_MOUTH - 0.6, -SCOOP_W + 0.8)], width=1.2, fill=(0.02, 0.05, 0.10, 1))
    for s in (1, -1):
        v.poly([(-40.0, s * 21.0), (-30.0, s * 22.2), (-30.0, s * 23.8), (-38.0, s * 23.6)], width=1.4,
               color=THIN)
        v.poly([(47.0, s * 21.6), (55.5, s * 17.4), (56.6, s * 14.0), (50.0, s * 18.0)], width=1.8,
               fill=(0.95, 0.95, 1.0, 0.25))
        v.poly([(12.0, s * 23.4), (9.0, s * 26.6), (8.0, s * 26.4), (9.6, s * 23.4)], width=1.6, color=THIN)
    v.poly([(-46.0, 25.0), (-50.0, 24.6), (-53.0, 22.6), (-53.0, -22.6), (-50.0, -24.6), (-46.0, -25.0)],
           close=False, width=1.6, color=ACC)
    v.poly([(X_REAR - 2, -HALF_W(-34)), (X_REAR - 2, HALF_W(-34))], close=False, width=1.2, color=ACC)
    v.text(X_REAR - 4.5, 0, f"{2 * HALF_W(-34) / UNITS_PER_M:.2f} m", 18, ACC)
    return v


def envelope(xa, xb, cabin_only=False):
    """Max half width per height over the sections between xa and xb."""
    from design import width_at
    secs = [section(x, 48) for x in xs(xa, xb, 160) if not cabin_only or GH_REAR < x < GH_FRONT]
    zmin = min(z for sec in secs for _, z in sec)
    zmax = max(z for sec in secs for _, z in sec)
    out = []
    for k in range(161):
        z = zmin + (zmax - zmin) * k / 160
        out.append((max(width_at(sec, z) for sec in secs), z))
    out[0] = (out[0][0] * 0.9, zmin)
    out.append((0.0, zmax))
    return out


def end_view(cr, ox, label, front):
    v = View(cr, ox, 470)
    v.text(0, 15.5, label, 24, LINE)
    env = envelope(X_REAR, X_NOSE)
    v.poly([(y, z) for y, z in env] + [(-y, z) for y, z in reversed(env)], width=3.0,
           fill=(0.10, 0.24, 0.42, 1))
    gh = [(y, z) for y, z in envelope(GH_REAR, GH_FRONT, True) if z > BELT_Z(0) + 0.8]
    v.poly([(y, z) for y, z in gh] + [(-y, z) for y, z in reversed(gh)], width=1.8, color=THIN)
    tr, wid = (TRACK_F, 9.6) if front else (TRACK_R, 11.6)
    for s in (1, -1):
        y0, y1 = s * (tr - wid / 2), s * (tr + wid / 2)
        v.poly([(y0, GROUND), (y1, GROUND), (y1, WHEEL_Z + WHEEL_R * 0.9), (y0, WHEEL_Z + WHEEL_R * 0.9)],
               width=2.0, fill=(0.03, 0.07, 0.14, 1))
    v.poly([(-30, GROUND), (30, GROUND)], close=False, width=1.2, color=THIN)
    if front:
        for s in (1, -1):
            v.poly([(s * 9.0, -6.4), (s * 21.0, -5.0), (s * 21.8, -6.6), (s * 10.0, -8.0)], width=2.0,
                   fill=(0.95, 0.95, 1.0, 0.25))
            for c in (13.0, 17.4):
                v.circle(s * c, -6.5, 0.9, 1.4, LINE)
            v.poly([(s * 12.0, -10.6), (s * 21.0, -9.8), (s * 20.6, -13.4), (s * 13.0, -13.8)], width=1.8,
                   fill=(0.02, 0.05, 0.10, 1))
        v.poly([(-8.0, -9.4), (8.0, -9.4), (7.0, -13.0), (-7.0, -13.0)], width=1.8, fill=(0.02, 0.05, 0.10, 1))
        from design import SCOOP_H, SCOOP_MOUTH, SCOOP_W
        zt = TOP(SCOOP_MOUTH)
        v.poly([(-SCOOP_W, zt), (-SCOOP_W + 0.8, zt + SCOOP_H), (SCOOP_W - 0.8, zt + SCOOP_H), (SCOOP_W, zt)],
               width=1.8, fill=(0.02, 0.05, 0.10, 1))
        v.poly([(-24.0, -15.6), (24.0, -15.6)], close=False, width=2.0, color=THIN)
    else:
        v.poly([(-22.0, 0.6), (22.0, 0.6), (22.4, -1.2), (-22.4, -1.2)], width=1.6, fill=(1.0, 0.2, 0.15, 0.35))
        for c in (-17.5, -12.0, 12.0, 17.5):                     # four ring lamps
            v.circle(c, -0.3, 2.1, 2.2, (1.0, 0.35, 0.3))
            v.circle(c, -0.3, 1.0, 1.2, (1.0, 0.35, 0.3))
        v.poly([(-18.0, -9.0), (18.0, -9.0), (20.0, -13.6), (-20.0, -13.6)], width=1.6, fill=(0.02, 0.05, 0.10, 1))
        for k in range(-3, 4):
            v.poly([(k * 4.4, -9.0), (k * 4.8, -13.6)], close=False, width=1.2, color=THIN)
        for c in (-6.3, -2.1, 2.1, 6.3):                         # four tailpipes in the middle
            v.circle(c, -11.2, 1.25, 2.0, LINE, fill=(0, 0, 0, 1))
            v.circle(c, -11.2, 0.7, 1.0, THIN)
        v.poly([(-6.0, -4.6), (6.0, -4.6), (6.0, -7.2), (-6.0, -7.2)], width=1.2, color=THIN)     # plate
        v.poly([(-21.0, 3.9), (21.0, 3.9)], close=False, width=1.6, color=ACC)                     # ducktail
    return v


def main(out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(surf)
    cr.set_source_rgb(*BG)
    cr.paint()
    cr.set_source_rgba(1, 1, 1, 0.05)
    cr.set_line_width(1)
    for x in range(0, W, 48):
        cr.move_to(x, 0), cr.line_to(x, H)
    for y in range(0, H, 48):
        cr.move_to(0, y), cr.line_to(W, y)
    cr.stroke()
    side_view(cr)
    top_view(cr)
    end_view(cr, 1640, "FRONT", True)
    end_view(cr, 2120, "HECK", False)
    cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(34)
    cr.set_source_rgb(*LINE)
    cr.move_to(40, 60)
    cr.show_text("Q3RALLY  ·  PROJEKT 25  ·  ENTWURF C")
    cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(20)
    cr.set_source_rgb(*THIN)
    cr.move_to(40, 92)
    cr.show_text("Mittelmotor-Coupé · flache Keilnase · Fastback mit Entenbürzel · breite Hüften · vier Ringleuchten · vier Endrohre mittig · breite Haube mit Lufthutze")
    surf.write_to_png(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/q25_blueprint.png")
