"""Bake the WebUI's CSS backgrounds and its progress bar into menu art.

The native screens draw what the WebUI gets from CSS (garage.css):
  web_stripes.png      body: repeating-linear-gradient(132deg, #0b0b0b 0 12px,
                       #171717 12px 13px), one 13px period over 64 texels;
                       scripts/q3r_webstyle.shader turns the pixel position into
                       the distance along the gradient line
  web_showroom.png     .showroom: radial-gradient(ellipse at center, #38302c,
                       #141414 75%) in box-relative coordinates
  web_progress_*.png   Chrome's dark <progress>, as it paints it on a #171717
                       section: columns 0-3 left cap, 4 middle, 12-15 right cap
  web_scrollbar.png    Chrome's dark scrollbar, white with coverage in alpha:
                       rows 0-14 the up arrow button (flipped for down),
                       rows 15-19 and 20-24 the thumb's top and bottom caps,
                       rows 25-31 the dark <select>'s arrow (columns 0-9)
  web_ramp_h.png       the Paintshop's color picker: white, opaque on the left
                       and clear on the right (the square's saturation)
  web_ramp_v.png       white, clear at the top and opaque at the bottom; drawn
                       in black for the square's value
  web_hue.png          the hue bar, red - yellow - green - cyan - blue - magenta - red
"""
from __future__ import annotations
import argparse
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'baseq3r/menu/ui'

DARK, LIGHT = 0x0b, 0x17
PERIOD, LIGHT_FROM = 13.0, 12.0

# Captured from Chrome (headless, color-scheme: dark) at 1920x1080, box left
# 222.3, right 554.9; rows top to bottom, columns left to right.
TRACK_LEFT = [  # empty bar, left cap
    [23, 35, 81, 116], [35, 115, 96, 71], [82, 96, 59, 59], [116, 71, 59, 59],
    [116, 71, 59, 59], [82, 96, 59, 59], [35, 115, 95, 71], [23, 35, 81, 116]]
TRACK_MIDDLE = [133, 59, 59, 59, 59, 59, 59, 133]
TRACK_RIGHT = [
    [116, 81, 35, 23], [71, 96, 115, 35], [59, 95, 83, 23], [71, 116, 23, 23],
    [71, 116, 23, 23], [59, 95, 83, 23], [71, 95, 115, 35], [116, 81, 35, 23]]
FILL_LEFT = [
    [(23, 23, 23), (99, 50, 26), (178, 97, 57), (156, 121, 104)],
    [(102, 50, 25), (160, 121, 102), (194, 109, 67), (235, 93, 22)],
    [(179, 98, 57), (194, 109, 67), (255, 85, 0), (255, 85, 0)],
    [(157, 122, 104), (235, 93, 22), (255, 85, 0), (255, 85, 0)],
    [(157, 122, 104), (235, 93, 22), (255, 85, 0), (255, 85, 0)],
    [(179, 98, 57), (194, 109, 67), (255, 85, 0), (255, 85, 0)],
    [(102, 50, 25), (160, 121, 102), (194, 108, 66), (235, 93, 22)],
    [(23, 23, 23), (99, 50, 26), (178, 97, 57), (156, 121, 104)]]
FILL_MIDDLE = [(133, 133, 133)] + [(255, 85, 0)] * 6 + [(133, 133, 133)]
FILL_RIGHT = [  # value at 100%
    [(156, 121, 104), (178, 97, 57), (99, 50, 26), (23, 23, 23)],
    [(235, 93, 22), (194, 109, 67), (160, 121, 102), (102, 50, 25)],
    [(255, 85, 0), (255, 85, 0), (194, 108, 66), (179, 98, 58)],
    [(255, 85, 0), (255, 85, 0), (235, 93, 22), (157, 122, 104)],
    [(255, 85, 0), (255, 85, 0), (235, 93, 22), (157, 122, 104)],
    [(255, 85, 0), (255, 85, 0), (194, 108, 66), (179, 98, 58)],
    [(235, 93, 22), (194, 108, 66), (160, 121, 102), (102, 50, 25)],
    [(156, 121, 104), (178, 97, 57), (99, 50, 26), (23, 23, 23)]]


def stripes() -> Image.Image:
    image = Image.new('RGB', (64, 1))
    for i in range(64):
        start, end = i * PERIOD / 64, (i + 1) * PERIOD / 64
        light = max(0.0, min(end, PERIOD) - max(start, LIGHT_FROM)) / (end - start)
        value = round(DARK + (LIGHT - DARK) * light)
        image.putpixel((i, 0), (value, value, value))
    return image


def showroom(size: int = 512) -> Image.Image:
    inner, outer = (0x38, 0x30, 0x2c), (0x14, 0x14, 0x14)
    image = Image.new('RGB', (size, size))
    pixels = image.load()
    for y in range(size):
        v = ((y + 0.5) / size - 0.5) / (0.5 * math.sqrt(2))
        for x in range(size):
            u = ((x + 0.5) / size - 0.5) / (0.5 * math.sqrt(2))
            t = min(1.0, math.hypot(u, v) / 0.75)
            pixels[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(inner, outer))
    return image

# Captured from Chrome's dark classic scrollbar (track #2c2c2c, arrows and
# thumb #9f9f9f) as coverage 0-255 of the light color.
SCROLL_UP = [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 255, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 255, 255, 255, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 255, 255, 255, 255, 255, 0, 0, 0, 0, 0], [0, 0, 0, 0, 255, 255, 255, 255, 255, 255, 255, 0, 0, 0, 0], [0, 0, 0, 255, 255, 255, 255, 255, 255, 255, 255, 255, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
SCROLL_CAP_TOP = [[0, 7, 144, 217, 246, 217, 142, 7, 0], [53, 213, 255, 255, 255, 255, 255, 213, 49], [126, 255, 255, 255, 255, 255, 255, 255, 126], [213, 255, 255, 255, 255, 255, 255, 255, 197], [246, 255, 255, 255, 255, 255, 255, 255, 237]]      # 9 columns, at column 3 of the 15
SELECT_ARROW = [[0, 114, 24, 0, 0, 0, 0, 24, 111, 0], [105, 255, 219, 25, 0, 0, 25, 219, 255, 101], [24, 223, 255, 219, 24, 24, 219, 255, 219, 24], [0, 28, 220, 255, 222, 222, 255, 220, 25, 0], [0, 0, 29, 222, 255, 255, 220, 28, 0, 0], [0, 0, 0, 28, 226, 223, 28, 0, 0, 0], [0, 0, 0, 0, 32, 29, 0, 0, 0, 0]]   # 10 x 7, white on #111

SCROLL_CAP_BOTTOM = [[255, 255, 255, 255, 255, 255, 255, 255, 255], [213, 255, 255, 255, 255, 255, 255, 255, 197], [126, 255, 255, 255, 255, 255, 255, 255, 124], [4, 204, 255, 255, 255, 255, 255, 206, 4], [0, 7, 142, 217, 246, 217, 142, 7, 0]]


def scrollbar() -> Image.Image:
    image = Image.new('RGBA', (16, 32), (255, 255, 255, 0))
    for y, row in enumerate(SCROLL_UP):
        for x, value in enumerate(row):
            image.putpixel((x, y), (255, 255, 255, value))
    for top, cap in ((15, SCROLL_CAP_TOP), (20, SCROLL_CAP_BOTTOM)):
        for y, row in enumerate(cap):
            for x, value in enumerate(row):
                image.putpixel((3 + x, top + y), (255, 255, 255, value))
    for y, row in enumerate(SELECT_ARROW):
        for x, value in enumerate(row):
            image.putpixel((x, 25 + y), (255, 255, 255, value))
    return image


def progress(left, middle, right) -> Image.Image:
    def rgb(value):
        return value if isinstance(value, tuple) else (value, value, value)
    image = Image.new('RGB', (16, 8), (23, 23, 23))
    for y in range(8):
        for x in range(4):
            image.putpixel((x, y), rgb(left[y][x]))
            image.putpixel((12 + x, y), rgb(right[y][x]))
        for x in range(4, 12):
            image.putpixel((x, y), rgb(middle[y]))
    return image


def ramp(width: int, height: int, horizontal: bool) -> Image.Image:
    image = Image.new('RGBA', (width, height))
    for y in range(height):
        for x in range(width):
            t = x / (width - 1) if horizontal else y / (height - 1)
            alpha = round(255 * (1 - t)) if horizontal else round(255 * t)
            image.putpixel((x, y), (255, 255, 255, alpha))
    return image


def hue(width: int = 256, height: int = 4) -> Image.Image:
    import colorsys
    image = Image.new('RGB', (width, height))
    for x in range(width):
        r, g, b = colorsys.hsv_to_rgb(x / (width - 1), 1.0, 1.0)
        for y in range(height):
            image.putpixel((x, y), (round(r * 255), round(g * 255), round(b * 255)))
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    stripes().save(args.output / 'web_stripes.png', optimize=True)
    showroom().save(args.output / 'web_showroom.png', optimize=True)
    progress(TRACK_LEFT, TRACK_MIDDLE, TRACK_RIGHT).save(args.output / 'web_progress_track.png', optimize=True)
    progress(FILL_LEFT, FILL_MIDDLE, FILL_RIGHT).save(args.output / 'web_progress_fill.png', optimize=True)
    scrollbar().save(args.output / 'web_scrollbar.png', optimize=True)
    ramp(256, 4, True).save(args.output / 'web_ramp_h.png', optimize=True)
    ramp(4, 256, False).save(args.output / 'web_ramp_v.png', optimize=True)
    hue().save(args.output / 'web_hue.png', optimize=True)


if __name__ == '__main__':
    main()
