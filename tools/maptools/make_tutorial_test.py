"""q3r_tutorial_test: a plain box to try the tutorial's stations in.

python3 tools/maptools/make_tutorial_test.py   writes baseq3r/maps/q3r_tutorial_test.map

A long hall, a sprint from west to east: five stations, each a checkpoint, each
with a card (target_tutorial) and its test (trigger_tutorial, a gate, barrels).
It shows every kind of card: active, a count, done, try again and the end.
The real tutorial map (Red Mesa Junction) uses the same entities.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'baseq3r' / 'maps' / 'q3r_tutorial_test.map'

FLOOR, WALL, SKY, CAULK = 'q3r_dirt_grass/darkdirt01', 'q3r_dirt_grass/dirt01road03', 'skies/hellsky', 'common/caulk'
TRIGGER, MARK = 'common/trigger', 'q3r_dirt_grass/checker01'
GATE = {'rally_checkpoint': 'common/checkpoint'}   # the rest: common/startfinish (both non-solid)
L, W, H = 6400, 1280, 896      # the hall: x 0..L, y -W/2..W/2, z 0..H

brushes, ents = [], []


def face(p1, p2, p3, tex):
    pt = ' '.join(f'( {a} {b} {c} )' for a, b, c in (p1, p2, p3))
    return f'{pt} {tex} 0 0 0 0.5 0.5 0 0 0'


def box(x0, y0, z0, x1, y1, z1, tex, sides=None):
    """An axial box; sides: textures for -x +x -y +y -z +z (else tex)."""
    t = sides or [tex] * 6
    return '{\n' + '\n'.join([
        face((x0, 0, 0), (x0, 1, 0), (x0, 0, 1), t[0]),
        face((x1, 0, 0), (x1, 0, 1), (x1, 1, 0), t[1]),
        face((0, y0, 0), (0, y0, 1), (1, y0, 0), t[2]),
        face((0, y1, 0), (1, y1, 0), (0, y1, 1), t[3]),
        face((0, 0, z0), (1, 0, z0), (0, 1, z0), t[4]),
        face((0, 0, z1), (0, 1, z1), (1, 0, z1), t[5]),
    ]) + '\n}'


def ent(kv, brush=None):
    body = '\n'.join(f'"{k}" "{v}"' for k, v in kv.items())
    ents.append('{\n' + body + ('\n' + brush if brush else '') + '\n}')


def trigger(cls, x0, x1, kv, y0=-W // 2 + 16, y1=W // 2 - 16, z1=256):
    ent(dict(classname=cls, **kv), box(x0, y0, 0, x1, y1, z1, TRIGGER))


def card(name, station, title, text, flags=0, **kv):
    ent(dict(classname='target_tutorial', targetname=name, station=station, title=title, text=text,
             **({'spawnflags': flags} if flags else {}), **kv, origin=f'{64 * station} 0 600'))


def spot(name, x, checkpoint):
    """Where the car starts after a station's card: the next station, the gate that comes next."""
    ent(dict(classname='target_position', targetname=name, origin=f'{x} 0 48', angle=0, checkpoint=checkpoint))


def gate(cls, x, name, **kv):
    """A start, checkpoint or finish: a trigger across the hall, its info_notnull the respawn spot."""
    ent(dict(classname=cls, target=name, **kv),
        box(x, -W // 2 + 16, 0, x + 128, W // 2 - 16, 384, GATE.get(cls, 'common/startfinish')))
    ent(dict(classname='info_notnull', targetname=name, origin=f'{x - 96} 0 64', angle=0))


# the hall
brushes.append(box(-64, -W // 2 - 64, -64, L + 64, W // 2 + 64, 0, FLOOR))          # floor
brushes.append(box(-64, -W // 2 - 64, H, L + 64, W // 2 + 64, H + 64, SKY))       # sky
for y0, y1 in ((-W // 2 - 64, -W // 2), (W // 2, W // 2 + 64)):
    brushes.append(box(-64, y0, 0, L + 64, y1, H, WALL))
for x0, x1 in ((-64, 0), (L, L + 64)):
    brushes.append(box(x0, -W // 2, 0, x1, W // 2, H, WALL))
# a dark tunnel for the lights (station 4), the stop box's marks (station 2)
brushes.append(box(3400, -W // 2, 320, 3900, W // 2, 352, WALL))
for x0, x1 in ((3400, 3420), (3880, 3900)):
    for y0, y1 in ((-W // 2, -200), (200, W // 2)):
        brushes.append(box(x0, y0, 0, x1, y1, 320, WALL))
brushes.append(box(1300, -260, 0, 1316, 260, 2, MARK))
brushes.append(box(1684, -260, 0, 1700, 260, 2, MARK))

ent({'classname': 'worldspawn', 'message': 'Tutorial test', 'tutorial': '1', 'tutorialStations': '5',
     '_ambient': '30', '_minlight': '20'}, '\n'.join(brushes))
ent({'classname': 'info_player_start', 'origin': '160 0 48', 'angle': '0'})
ent({'classname': 'info_player_deathmatch', 'origin': '160 0 48', 'angle': '0'})
ent({'classname': 'info_player_intermission', 'origin': '200 -400 400', 'angles': '30 30 0'})
ent({'classname': 'rally_startlight', 'origin': '480 -300 160', 'angle': '180'})
for x in range(400, L, 800):
    for y in (-400, 400):
        ent({'classname': 'light', 'origin': f'{x} {y} 700', 'light': '900'})
gate('rally_start', 360, 'start')

# 1 drive: through a gate
card('st1', 1, 'Drive', '{+forward} accelerates, {+back} brakes and reverses, {+left} {+right} steer. Drive through the gate.')
card('st1done', 1, 'Drive', '{+forward} accelerates, {+left} {+right} steer.|Each gate is a station: the bar at the top counts them.',
     1, status='Stop in the box', spot='at2', checkpoint=2, target='st2')
trigger('trigger_multiple', 0, 300, {'target': 'st1', 'wait': '-1'})
trigger('trigger_multiple', 760, 800, {'target': 'st1done', 'wait': '-1'})
gate('rally_checkpoint', 900, 'cp1', number=1)

# 2 brake: stand still in the box
card('st2', 2, 'Brake', 'Stop between the marks: brake with {+back} until the car stands.')
card('st2done', 2, 'Brake', '{+back} brakes; once the car stands, it reverses.|Brake before the corner, not in it.',
     1, status='Nitro on the straight', spot='at3', checkpoint=3, target='st3')
spot('at2', 1100, 2)
trigger('trigger_tutorial', 1316, 1684, {'target': 'st2done', 'spawnflags': '1'})
gate('rally_checkpoint', 1800, 'cp2', number=2)

# 3 nitro: a speed trap
card('st3', 3, 'Nitro', 'Drive over the nitro bottle, then hold {+speed} and pass the gate faster than 60 km/h.')
card('st3retry', 3, 'Nitro', 'Too slow: {speed} at the gate. Hold {+speed} for nitro, you need {need}.', 2,
     status='Back to the start of the straight')
card('st3done', 3, 'Nitro', 'Hold {+speed} for nitro: the bar under the speed shows what is left.',
     1, status='The lights in the tunnel', spot='at4', checkpoint=4, target='st4')
spot('at3', 2000, 3)
ent({'classname': 'rally_item_turbo', 'origin': '2200 0 32'})
trigger('trigger_tutorial', 3000, 3060, {'target': 'st3done', 'target2': 'st3retry', 'minspeed': '60'})
gate('rally_checkpoint', 3100, 'cp3', number=3)

# 4 lights: through the tunnel with the headlights on
card('st4', 4, 'Lights', 'Switch on the headlights with {headlights} and drive through the tunnel.')
card('st4retry', 4, 'Lights', 'The lights are off. Press {headlights} before the tunnel.', 2)
card('st4done', 4, 'Lights', '{headlights} switches the headlights on and off.',
     1, status='The barrels', spot='at5', checkpoint=5, target='st5')
spot('at4', 3300, 4)
trigger('trigger_tutorial', 3500, 3560, {'target': 'st4done', 'target2': 'st4retry', 'spawnflags': '2'},
        y0=-200, y1=200)
gate('rally_checkpoint', 4000, 'cp4', number=4)

# 5 weapons: three barrels
card('st5', 5, 'Weapons', 'Pick up the machine gun and hit the three barrels with {+attack}.', what='Barrels', count=3,
     target='st5done')
card('st5done', 5, 'Weapons', 'Drive over a weapon to pick it up.|{+attack} fires.',
     1, status='The finish')
spot('at5', 4200, 5)
ent({'classname': 'weapon_machinegun', 'origin': '4300 0 32'})
for i, y in enumerate((-480, -330, 330)):
    ent({'classname': 'func_breakable', 'target': 'st5', 'health': '20', 'spawnflags': '8192'},
        box(5000, y - 32, 0, 5064, y + 32, 96, WALL))

gate('rally_finish', 6000, 'finish')

OUT.write_text('// Generated by tools/maptools/make_tutorial_test.py\n' + '\n'.join(ents) + '\n')
print('wrote', OUT)
