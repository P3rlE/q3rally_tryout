# Roadside objects (rally_scripted_object)

Physics props for tracks and arenas: cones, posts, barrels, poles. They are
`rally_scripted_object` entities (Bullet physics by default, the legacy
solver with `g_scriptedObjectBullet 0`); see `g_rally_scripted_objects.c`.

## Ready-made objects

`rally_prop_<name>` spawns a `rally_scripted_object` with the template
`models/mapobjects/<group>/<name>.script`. Radiant lists them under
**rally_prop** with a model preview. The old `rally_misc_*` names from the first
entity list still spawn the matching template.

| Entity | Physics | Notes |
|---|---|---|
| `rally_prop_barrel01`, `02`, `03` | dynamic, 20 kg | plastic barrels |
| `rally_prop_barrel_311`, `_def`, `_q3r` | dynamic, 20 kg | metal barrels |
| `rally_prop_barrel_exp` | dynamic, 200 kg, health 30 | explodes when destroyed |
| `rally_prop_barrel_oil` | dynamic, 200 kg | leaks oil |
| `rally_prop_barrel_bio` | dynamic, 200 kg | leaks a radiation pool |
| `rally_prop_barrel_poison` | dynamic, 200 kg | releases a poison cloud |
| `rally_prop_barrel_flame` | dynamic, 200 kg | spills burning fuel |
| `rally_prop_cone01` … `05` | dynamic, 1 kg | traffic cones |
| `rally_prop_pylon01`, `02`, `04` | static | delineator posts |
| `rally_prop_pylon03`, `_movable` | dynamic, 40 kg, health 60 | knock-down posts |
| `rally_prop_woodpole` | static, health 10 | breaks when rammed |
| `rally_prop_cactus` | dynamic, 40 kg | |

Every `rally_scripted_object` key can be set on top and wins over the
template (`physics`, `mass`, `health`, `elasticity`, `friction`, …). Collision
is the template's `mins`/`maxs` box (set to the model size); a `model` key on
the entity switches to the model's convex hull.

## Behaviour

- **Sounds:** `hitsound` plays when a car hits the object (static ones too) or
  when it bounces off the map; `destroysound` when it is destroyed. Script
  line or map key; `none` silences it.
- **Ramming:** objects with `health` above 0 take damage from cars: 0.1 per
  unit/s of impact speed above 150 (a hit at about 70 km/h does some 50).
  Weapons damage them as usual.
- **Hazards** (`hazard` in the script or as map key: `explosive`, `oil`, `bio`,
  `poison`, `fire`, `none`):
  - `explosive`: explodes when destroyed: 100 damage in 200 units, burning
    fuel around it; other explosive objects in reach go off as well. The
    player who set it off gets the credit.
  - `oil`, `bio`, `poison`, `fire`: leak for 4 s after a hard ram (above 250
    units/s) or any hit from a weapon or blast, every 0.6 s where the object
    is now, so a rolling barrel leaves a trail. These use the hazards of the
    rear weapons (`g_rally_hazard.c`); their own damage does not start a new
    leak.
  - The old `type` numbers in scripts (1 explosive, 2 poison, 3 bio, 4 fire,
    5 oil) still work.
- **Reset:** a moved object that rests away from its spot for `reset_time`
  seconds (default 20 for dynamic objects, 0 = never), or is left alone twice
  as long (still falling, stuck), is put back. A destroyed object comes back
  after `respawn_time` seconds (default 30 when it has health, 0 = never).
  Both only when no player is within 900 units and the spot is free. An object
  that settles or tips over by itself right after spawning keeps that as its
  spot.

## Script format

```
rally_scripted_object
{
	model "models/mapobjects/barrels/b_exp.md3"
	hazard "explosive"
	moveable 1
	mass 200
	elasticity 0.4
	health 30
	mins -8.5 -8.5 -13
	maxs 8.5 8.5 13
	hitsound "sound/metal/fullmetalbang.ogg"
	destroysound "..."
	gibs { "models/..." 3 }	// client: debris thrown when destroyed
}
```
