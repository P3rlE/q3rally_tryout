"""Driving school, lesson 2 "Braking" (q3r_school_02), grey: how far the car needs to stop, and brake points.

python3 tools/maptools/make_school_02.py   writes baseq3r/maps/q3r_school_02.map, scripts/q3r_school_02.arena
                                           and textures/q3r_school/board_*.jpg

Part 1, the box: a straight run-up of about 175 m from the start (above
100 km/h at the gate; flat out the car arrives at about 130 km/h), then
stand still in a 13 m box that starts 39 m after the gate; from 130 km/h the
car needs about 45 m. Too slow at the gate or past the box: back to the start.
Part 2, brake points: three corners at the end of long straights (a 90° left,
a tighter 90° left, a hairpin), each with boards 100, 50 and 25 m before it.
From 130-150 km/h down to the corner's speed takes 35-55 m.
Sizes from docs/maps/school/measurements.md; medal by time (first guesses).
"""
from school_lib import School, nearest, board_textures, M

s = School('q3r_school_02', stations=2, message='Braking')
DONE, RETRY = 1, 2
HALF = 420

# part 1: run-up, speed gate, the box
TRAP = 6000.0
BOX0, BOX1 = TRAP + 39 * M, TRAP + 52 * M
part1 = s.road([(-800, 0), (9000, 0)], half=HALF)
s.start(part1, 0)
s.gate('rally_start', part1, nearest(part1, 0, 0), HALF, target='start')
s.spot('at1', part1, nearest(part1, 400, 0), 1)
s.trigger('trigger_multiple', -500, 0, (1, 0), 300, HALF - 10, {'target': 'st1', 'wait': '-1'})
s.card('st1', 1, 'Brake into the box', 'Above 100 km/h at the gate, then brake hard with {+back} and stand still '
       'inside the box.')
s.card('st1fast', 1, 'Brake into the box', 'Fast enough. Now brake hard and straight: stand still inside the box.')
s.card('st1slow', 1, 'Brake into the box', 'Too slow: {speed} at the gate, you need {need}.', RETRY,
       status='Back to the start', spot='at1', checkpoint=1)
s.card('st1miss', 1, 'Brake into the box', 'Past the box: brake earlier. From 130 km/h the car needs about 45 m.',
       RETRY, status='Back to the start', spot='at1', checkpoint=1)
s.card('st1done', 1, 'Brake into the box', '{+back} brakes; once the car stands, it reverses.|'
       'From 100 km/h the car needs about 26 m to stop, from 130 km/h 45 m.', DONE,
       status='Brake points before the corners', spot='at2', checkpoint=2, target='st2')
s.trigger('trigger_tutorial', TRAP + 32, 0, (1, 0), 32, HALF - 10,
          {'target': 'st1fast', 'target2': 'st1slow', 'minspeed': '100'})
s.paint(TRAP, 0, (1, 0), 8, HALF - 20)
s.trigger('trigger_tutorial', (BOX0 + BOX1) / 2, 0, (1, 0), (BOX1 - BOX0) / 2, HALF - 10,
          {'target': 'st1done', 'spawnflags': '1'})
for bx in (BOX0, BOX1):
    s.paint(bx, 0, (1, 0), 8, HALF - 20)
for side in (-1, 1):
    s.paint((BOX0 + BOX1) / 2, side * (HALF - 24), (1, 0), (BOX1 - BOX0) / 2, 8)
s.trigger('trigger_multiple', BOX1 + 300, 0, (1, 0), 32, HALF - 10, {'target': 'st1miss', 'wait': '2'})
s.gate('rally_checkpoint', part1, nearest(part1, BOX1 + 700, 0), HALF, number=1, target='cp1')

# part 2: three corners with brake boards
C1, C2, C3 = (16000, 0), (17000, 6500), (11500, 7500)
part2 = s.road([(9000, 0), C1, (16550, 150), (16900, 550), (17000, 1000), C2, (16850, 6950), (16450, 7350),
                (16000, 7500), C3, (11050, 7450), (10800, 7200), (10750, 6800), (11000, 6450), (11450, 6250),
                (12000, 6200), (14500, 6200)], half=HALF)
s.spot('at2', part2, 14, 2)
s.card('st2', 2, 'Brake points', 'Three corners, each with boards 100, 50 and 25 m before it. Brake hard and '
       'straight before the corner, then turn in. Find your brake point.')
labels = ['board_100', 'board_50', 'board_25']
board_textures(labels)
for (cx, cy), (tx, ty) in ((C1, (1, 0)), (C2, (0, 1)), (C3, (-1, 0))):
    for label, metres in zip(labels, (100, 50, 25)):
        d = metres * M
        x, y = cx - tx * d, cy - ty * d
        s.board(x + ty * (HALF + 140), y - tx * (HALF + 140), (tx, ty), label)
n = len(part2)
s.gate('rally_checkpoint', part2, nearest(part2, 17000, 3500), HALF, number=2, target='cp2')
s.gate('rally_checkpoint', part2, nearest(part2, 14000, 7500), HALF, number=3, target='cp3')
s.gate('rally_finish', part2, n - 30, HALF, target='finish')

s.hall(-2500, -2500, 19000, 9500)
s.write(arena={
    'longname': 'Braking', 'lesson': 2, 'place': 'Dry Lake Proving Ground \xb7 the runway',
    'learn': 'How far the car needs to stop from speed, and where to brake before a corner: hard and '
             'straight, then turn in.',
    'task': 'Above 100 km/h at the gate, stop in the box. Then three corners with boards at 100, 50 and 25 m. '
            'The time gives the medal.',
    'medal': 'time', 'gold': '46', 'silver': '54'})
