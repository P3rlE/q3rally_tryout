# 3D tyres and rims

All cars draw the same generated tyre and the 3D rim the player picked. The
car's own `wheel.md3` now only gives the size: cgame and q3_ui scale the tyre
and the rim to its bounds (`engine/code/qcommon/rally_wheels.h`).

| File | Purpose |
|---|---|
| `make_wheels.py` | Builds `models/rims/tyre.md3`, one `models/rims/<design>.md3` per entry of `DESIGNS` with two LODs (`_1`, `_2`), the menu icons `icon_<design>.tga`, the textures and `scripts/rims.shader`, and writes the rim names into `UI_WHEEL_LABELS` (`engine/code/q3_ui/ui_rally_garage_labels.h`). |
| `preview.py` | Small software renderer for a rim on the tyre (design work and the menu icons). |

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
| `models/rims/dish` | polished deep dish: like chrome, but it still shines where little light reaches (inside a deep lip) |
| `models/rims/dark` | barrel, back, lug nuts |
| `models/rims/brake` | brake disc behind the spokes |

A design without a model falls back to `star5`; without `tyre.md3` the game
draws the old flat-rim wheels.

## Designs

Each entry of `DESIGNS` describes the face: `face_x` (height of the face at
the rim), `concave` (how much deeper it is at the hub; negative: the hub
stands out), `hub_r`, `lip` (chrome/dish/paint/machined), `deep_lip`,
`machined` (diamond-cut tops), `rivets` (`rivet_size`), `rings`, `step`
(stepped deep dish: the lip drops to a flat ring at `x` and a second dish
wall of radius `r` goes down to the face; the rivets sit on the ring),
`brake_x` (move the brake disc inwards for faces deep inside the wheel) and
one or more spoke families:

| Key | Meaning |
|---|---|
| `n`, `w0`, `w1` | number of spokes, width at the hub and at the rim |
| `bulge` | extra width in the middle (negative: a waist) |
| `twist`, `twist_pow` | how far the spoke turns round (radians) |
| `straight` | the spoke is a straight bar to a point `twist` further round (mesh) |
| `split`, `split_at`, `arm_w` | twin spokes (gap `split`) or a Y that forks at `split_at` |
| `win` | the family fills the circle except for windows: `shape` round, tear, slot or bean |

The 37 designs built from keys follow the best of the old flat rim pictures, as generic shapes
without makers' names, plus a few of their own (tri3, quad4, cross4, holes16,
mini8, snow5, megadish); `f421` comes from a 3D program (see below). `wire` has a knock-off spinner (`spinner=True`); `wins` puts
several rings of windows on one disc. A new design only needs an entry in `DESIGNS`; the
menus list every `models/rims/<design>.md3` that has an icon.

## Rims from a 3D program

A design with `source` is not built from keys but read from OBJ files in
`source/`, one per LOD (`f421_%d.obj`): already in rim space, already
decimated, one group per part. `groups` gives each group its shader;
`make_wheels.py` adds smooth normals (crease 35°), the brake disc and a back
plate (`back`: x and radius). `f421` is Per's own rim from 3ds Max;
`source/f421_from_max.py` turns the .max file into the three OBJs (it says
what it needs and how the parts are placed).

## Paintshop

The Paintshop has a "Rims" tool with metal tones and the colour picker. The
colour goes into the bay's rim string (`turbine:b8862a`), not into the paint
key; if only the rims change, a factory paint stays a factory paint.

## Old rim names

The 124 flat rims (`models/players/wheels`, removed in stage 3) live on as
names: `Rally_ParseRim` maps each to the closest 3D design, with a colour where
the old rim was not silver (`rallyOldRims` in `rally_wheels.h`). Old profiles,
favourites and configs keep working; the next save writes the new name.

## Bots

Bots get a random design in a random rim colour (mostly metal tones) unless
their bot file sets `rim` (`G_BotRim` in `g_bot.c`).

## Status

Done: stage 1 (prototype), stage 2 (designs, LODs, icons, menus, Paintshop),
stage 3 (36 designs, all cars, flying wheels, old names, bots, old rim
textures removed).
