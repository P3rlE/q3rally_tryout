# 3D tyres and rims

All cars draw the same generated tyre and the 3D rim the player picked. The
car's own `wheel.md3` now only gives the size: cgame and q3_ui scale the tyre
and the rim to its bounds (`engine/code/qcommon/rally_wheels.h`).

| File | Purpose |
|---|---|
| `make_wheels.py` | Builds `models/rims/tyre.md3`, one `models/rims/<design>.md3` per entry of `DESIGNS`, the textures and `scripts/rims.shader`. |
| `preview.py` | Small software renderer for a rim on the tyre (design work, later the menu icons). |

```
python tools/carbuild/rims/make_wheels.py            # all designs
python tools/carbuild/rims/make_wheels.py star5      # one design
python tools/carbuild/rims/preview.py star5 out.png 320 25 c0c2c6
```

## Model space

Radius 64, width 64 (x -32..32) around the axle; +x out of the car, y forward,
z down (the space of the cars' `wheel.md3`). The tyre's bead, where tyre and rim
meet, is at 0.72 of the radius.

## The rim string

The cvar `rim` (userinfo, favourites) holds `<design>` or `<design>:<rrggbb>`,
the second part being the colour of the rim paint. Shaders:

| Shader | Colour |
|---|---|
| `models/rims/paint` | the player's rim colour (`rgbGen entity`) over a reflective metal base |
| `models/rims/machined` | diamond-cut faces, bare metal |
| `models/rims/chrome` | polished lip and centre cap |
| `models/rims/dark` | barrel, back, lug nuts |
| `models/rims/brake` | brake disc behind the spokes |

A design without a model falls back to `star5`; without `tyre.md3` the game
draws the old flat-rim wheels.

## Status

Stage 1 (prototype): three designs (`mesh10`, `star5`, `aero5`). To do:
the full design library after the best old rims, the rim colour in the
Paintshop, LODs, menu icons, the 22 cars, the flying wheels, the mapping of
the 124 old rim names and the removal of the old rim textures.
