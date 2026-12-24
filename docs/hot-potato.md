# Hot Potato

Game type 10 (`GT_HOTPOTATO`), entity and arena name `hotpotato`.

## Rules

- One car carries a bomb. It gets rid of it only by **ramming** another car.
  Any hard hit between the carrier and another car passes it on, whoever
  rammed whom. A hit counts from a change of speed of 25 units/s for the
  lighter car (a touch stays under 10).
- The new carrier can't hand the bomb straight back to the one it came from
  for 2 seconds.
- The fuse goes on burning across a pass. When it runs out, the carrier
  blows up and is out; every other car still in scores a point.
- The first bomb comes 3 seconds after the start, every next one 4 seconds
  after a blast, each time to a random car still in.
- **Fuse:** 5 seconds for every car still in when the bomb is handed out, but
  never less than 20 seconds. Eight cars: 40 s, seven: 35 s, five: 25 s, four
  and fewer: 20 s.
- The last car left wins. The ranking follows the order the cars went out.
- Cars take no damage except from the bomb and the map (lava, slime, hurt
  triggers, crushers, a car stuck on its roof).
- No weapons: only NOS pickups stay on the map. `g_hotPotatoWeapons 1` brings
  the weapons back.
- No fuel use: the tank stays full whatever `g_useFuel` says, since an
  eight-car round would run dry (`BG_GametypeUsesFuel`).
- On the Autoball arenas the ball is left out.

## Settings

| Cvar | Default | |
|---|---|---|
| `g_hotPotatoFusePerCar` | 5 | seconds of fuse per car still in |
| `g_hotPotatoMinFuse` | 20 | the shortest fuse, in seconds |
| `g_hotPotatoWeapons` | 0 | 1 = weapons on the map (next map) |
| `g_derbyMinPlayers` | 2 | cars needed to start, as in Derby and LCS |
| `timelimit` | 10 | as in the other modes |

Server config: `q3r_hotpotato.cfg`; Hot Potato is also in
`server_mixed_combat_rotation.cfg`. Matches are not reported to the ladder
yet, because the Ladder service does not know the mode.

## Maps

Every map whose `.arena` type lists `q3r_hotpotato`: the deathmatch maps, the
Derby and LCS arenas and the three Autoball arenas (Sundown Stadium, Rooftop
Arena, Cooling Tower). A map needs no special entities: deathmatch spawn
points are enough.

## HUD

- The mode card shows the cars left, your score, who has the bomb and how long
  the fuse has left; the "Still in" list marks the carrier with BOMB.
- At the top of the screen: the fuse, big and red with "YOU HAVE THE BOMB" for
  the carrier.
- Toasts for every new bomb and every pass.
- Corner brackets round the carrier's car, with its distance.
- A bomb with a burning fuse floats over the carrier's car, in a red glow that
  pulses faster as the fuse runs down.
- The fuse ticks: the carrier hears every second, everyone hears the last five
  seconds twice a second. Getting the bomb sounds an alarm.

## Bots

With the bomb, a bot hunts the nearest car. Without it, a bot flees from the
carrier at an angle (each bot to its own side, so they don't all end up in the
same corner), and roams once the carrier is far away.

## Code

- `game/g_hotpotato.c`: bomb, fuse, passing, damage and item rules.
  `CS_HOTPOTATO` (shares the `CS_KOTHSTATUS` slot) holds
  `"carrier fuseEnd round fuseLength"`.
- `BG_GametypeIsLastStanding()`: Derby, LCS and Hot Potato share the race
  start, the survival ranking and spectating once out.
- `cgame/cg_hotpotato.c`: toasts, fuse display, brackets, bomb model, sounds.
- `game/ai_dmnet.c`, `Bot_HotPotatoThink`: the bots.
- Assets: `tools/hotpotato/make_hotpotato_assets.py` makes
  `models/hotpotato/bomb.md3` with its textures and
  `sound/feedback/potato_tick.wav` and `potato_alarm.wav`. The shaders are in
  `scripts/q3r_hotpotato.shader`.
- Profile: `hotPotatoWins`, `hotPotatoCompleted`, `hotPotatoPasses`. Wins
  count for the Survivor achievement.
