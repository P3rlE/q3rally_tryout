"""Watching a match: spectators and drivers who are out.

- A driver who is out follows someone straight away (the car that put him
  out, the bomb carrier, the race's best-placed car, the leader), and the
  camera moves on by itself when the one followed drops out.
- Hot Potato's bomb cam goes with every pass.
- Keys: forward/back and fire/alt fire pick the driver, the handbrake (or
  keypad 0) the view; no console lines for the switches.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding='latin-1') as f:
        return f.read()


ACTIVE = read('engine', 'code', 'game', 'g_active.c')


def test_auto_target_order():
    body = ACTIVE[ACTIVE.index('static int G_SpectatorAutoTarget'):ACTIVE.index('/* the watching client goes over')]
    order = [body.index(s) for s in ('G_SpectatorTargetValid( preferred )', 'level.potatoCarrier',
                                     'STAT_POSITION', 'PERS_SCORE')]
    assert order == sorted(order)


def test_out_driver_follows_at_once():
    i = ACTIVE.index('ent->raceObserver = qtrue;')
    after = ACTIVE[i:i + 600]
    assert 'G_SpectatorAutoTarget( ent, client->lasthurt_client )' in after
    assert 'SPECTATOR_FOLLOW' in after


def test_camera_moves_on_when_target_drops_out():
    end = ACTIVE[ACTIVE.index('void SpectatorClientEndFrame'):]
    i = end.index('the one followed is out or gone')
    assert 'G_SpectatorAutoTarget( ent, -1 )' in end[i:i + 400]
    # before the old fallbacks (free camera / frozen view)
    assert i < end.index('drop them to free spectators unless they are dedicated camera followers')


def test_bomb_cam():
    g = read('engine', 'code', 'game', 'g_hotpotato.c')
    give = g[g.index('static void G_HotPotato_Give'):]
    give = give[:give.index('\n}\n')]
    assert 'G_Spectator_BombPassed( from, clientNum )' in give
    passed = ACTIVE[ACTIVE.index('void G_Spectator_BombPassed'):ACTIVE.index('void SpectatorThink')]
    assert 'cl->sess.spectatorClient == giver' in passed and 'followBomb' in passed


def test_keys():
    think = ACTIVE[ACTIVE.index('void SpectatorThink'):ACTIVE.index('ClientInactivityTimer')]
    assert 'ucmd->forwardmove' in think and 'BUTTON_ALT_ATTACK' in think
    assert 'Cmd_FollowCycle_f( ent, -1 )' in think
    assert re.search(r'BUTTON_REARATTACK.*\n.*BUTTON_HANDBRAKE', think)
    hud = read('engine', 'code', 'cgame', 'cg_hud_modern.c')
    assert 'trap_Key_GetKey( "+button14" )' in hud and '"%s %s DRIVER"' in hud


def test_no_console_lines_for_switches():
    assert 'print \\"Spectator Mode' not in ACTIVE
    assert 'Couldnt find valid observer spot' not in read('engine', 'code', 'game', 'g_rally_observer_cams.c')


def test_hot_potato_hud_when_following():
    c = read('engine', 'code', 'cgame', 'cg_hotpotato.c')
    assert 'mine = potato.carrier == cg.snap->ps.clientNum && !( cg.snap->ps.pm_flags & PMF_FOLLOW )' in c
