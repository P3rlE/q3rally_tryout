# Remastering low-poly cars

`remaster.py` gives a low-poly car body more detail without remodelling it.

    python3 tools/carbuild/remaster/remaster.py <car> [...]
    python3 tools/carbuild/build_showroom_snow.py      # the menu's snow cover follows the body

It keeps the original as `/tmp/<car>_body_orig.md3` and always starts from
that copy when run again in the same session. To start from the repo, check
out the body first. Needs numpy and shapely (2.1 or later).

## What it does

1. **Smoother body.** Every triangle is split in four, twice. New points on an
   edge lie on the curve the faces' normals describe (PN triangles), so
   rounded panels get rounder. Where faces meet at 40° or more (spoiler
   edges, sills, light recesses) and along open edges the split is straight,
   so those stay crisp. Shading normals are recomputed within the same angle.
2. **Round wheel arches.** Around each `tag_wheel*` the outer side of the
   body is cut along a true circle that takes in the old, polygonal opening.
   The centre sits a little below the hub, so there is more room beside the
   tyre than above it, as on real cars. The arch liner is built again as a
   round tube from the cut edge inwards and closed by a wall. Positions,
   texture coordinates and normals on the cut come from the old triangles,
   so every skin and Paintshop paint still fits.
3. **Parts** (`parts.py`, set per car in `PARTS`):
   - door mirrors: a rounded housing on a stalk on each door, part of the
     painted body surface (coloured like the door behind it), glass on the
     new surface `b_mirror`
   - exhaust tips: chrome (`b_exhaust`) with a sooty inside (`b_exhaust_in`)

   The new surfaces carry their shaders (`scripts/carparts.shader`) and are
   added to every skin of the car. The renderers also fall back to an md3
   surface's own shader when a skin does not name the surface.

## Cars

| car | triangles | done |
|---|---|---|
| alpine | 602 → 11,432 | arches, smoothing, mirrors, twin exhaust |
