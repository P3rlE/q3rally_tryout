"""The tutorial's card has to look like its design.

tests/fixtures/hud_tutorial_layout.json holds what Chrome reports for the
board TutorialStates of the HUD design (tools/ui_webstyle/hud_design/gen.py
tut_card, tut_complete; measure_hud_design.py).
"""
import json
import pathlib
import tempfile

from test_native_gfxloading import ROOT, compile_harness, run, close

MID = '\xb7'
# the board's cards, in the harness's terms (gen.py writes the same): position, then the fields
CARDS = {
    'drive': ('/div:1/div:0', '40 40 520 0',
              f'Tutorial {MID} 1 / 8|1|8|Drive|[W] accelerates, [S] brakes and reverses, [A] [D] steer. '
              'Drive through the three gates.|||0||||||'),
    'weapons': ('/div:2/div:0', '40 300 520 0',
                f'Tutorial {MID} 6 / 8|6|8|Weapons|Pick up the machine gun and fire with [CTRL] at the barrels on the wagons.'
                '|Barrels|2|3||||||'),
    'brake': ('/div:3/div:0', '40 600 520 0', f'Done {MID} 2 / 8|2|8|Brake|Next: the handbrake at the water tower.|||0||||||'),
    'nitro': ('/div:4/div:0', '600 40 520 0',
              f'Try again {MID} 4 / 8|4|8|Nitro|Too slow: 112 km/h at the signal. Hold [SHIFT] for nitro, you need 140.'
              '|||0|Back to the start of the straight||||'),
    'complete': ('/div:5', '600 330 600 1',
                 f'Tutorial {MID} 8 / 8|0|0|Tutorial complete|You know the basics: driving, nitro, weapons, checkpoints. '
                 'Pick a mode and a track in the main menu, or drive the tutorial again any time.|||0||Your time|5:12.40|'
                 f'Fire {MID} main menu|Esc {MID} stay'),
}


def layouts():
    lines = []
    for name in CARDS:
        _, where, fields = CARDS[name]
        lines += [f'hudtut 1600 {where}', fields]
    with tempfile.TemporaryDirectory(dir=ROOT / 'tests') as directory:
        exe = compile_harness(pathlib.Path(directory))
        return dict(zip(CARDS, [json.loads(line) for line in run(exe, lines)]))


def test_tutorial_cards_match_the_design():
    els = json.loads((ROOT / 'tests/fixtures/hud_tutorial_layout.json').read_text())['els']
    mine = layouts()
    problems = []

    def check(card, what, value, path, fields=(0, 1, 2, 3)):
        reference = els[path]
        if not close([value[i] for i in fields], [reference[i] for i in fields]):
            problems.append((card, what, value, reference))

    for card, (root, _, _) in CARDS.items():
        m = mine[card]
        check(card, 'box', m['box'], root)
        if card == 'complete':
            check(card, 'label', m['label'], root + '/div:0', (0, 1, 3))
            check(card, 'title', m['title'], root + '/div:1', (0, 1, 3))
            check(card, 'body', m['body'], root + '/div:2')
            check(card, 'sep', m['sep'], root + '/div:3')
            check(card, 'time label', m['timeLabel'], root + '/div:4/div:0/div:0')
            check(card, 'time', m['time'], root + '/div:4/div:0/div:1')
            check(card, 'hint1', m['hint1'], root + '/div:4/div:1/div:0')
            check(card, 'hint2', m['hint2'], root + '/div:4/div:1/div:1')
            continue
        check(card, 'label', m['label'], root + '/div:0/div:0')
        for i, step in enumerate(m['steps']):
            check(card, f'step {i}', step, root + f'/div:0/div:1/div:{i}')
        check(card, 'title', m['title'], root + '/div:1', (0, 1, 3))
        check(card, 'body', m['body'], root + '/div:2')
        for i, key in enumerate(m['keys']):
            check(card, f'key {i}', key, root + f'/div:2/span:{i}')
        assert len(m['keys']) == sum(1 for k in els if k.startswith(root + '/div:2/span:') and k.count('/') == root.count('/') + 2)
        if card == 'weapons':
            check(card, 'count what', m['countWhat'], root + '/div:3/div:0')
            check(card, 'count', m['count'], root + '/div:3/div:1')
            for i, seg in enumerate(m['segs']):
                check(card, f'seg {i}', seg, root + f'/div:4/div:{i}')
        if card == 'nitro':
            check(card, 'status', m['status'], root + '/div:3', (0, 1, 3))
    assert not problems, '\n'.join(map(str, problems))
