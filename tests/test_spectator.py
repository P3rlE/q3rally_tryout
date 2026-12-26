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


VIEW = read('engine', 'code', 'cgame', 'cg_view.c')


def test_view_cycle_has_tv_cameras():
    think = ACTIVE[ACTIVE.index('void SpectatorThink'):ACTIVE.index('ClientInactivityTimer')]
    i = think.index('the views in turn')
    assert 'client->tvCam = qtrue' in think[i:i + 600]
    end = ACTIVE[ACTIVE.index('void SpectatorClientEndFrame'):]
    assert 'if ( ent->client->tvCam ) ent->client->ps.pm_flags |= PMF_TVCAM;' in end
    bg = re.sub(r'/\*.*?\*/', '', read('engine', 'code', 'game', 'bg_public.h'), flags=re.S)
    flags = {int(v) for v in re.findall(r'#define PMF_\w+\s+(\d+)', bg)}
    assert len(flags) == len(re.findall(r'#define PMF_\w+\s+\d+', bg)), 'two pmove flags share a bit'


def test_tv_camera_on_the_client():
    assert 'static qboolean CG_TVCamView( void )' in VIEW
    assert 'if ( CG_TVCamView() )' in VIEW
    assert 'if ( cg.tvCamFov > 0.0f )' in VIEW
    place = VIEW[VIEW.index('static qboolean CG_TVCam_Place'):VIEW.index('static qboolean CG_TVCamView')]
    assert 'MASK_SOLID' in place and 'down[2] -= 420.0f' in place	# sees the car, ground under it


def test_director():
    d = ACTIVE[ACTIVE.index('static void G_SpectatorDirector'):ACTIVE.index('G_Spectator_BombPassed')]
    assert 'DIRECTOR_HOLD' in d and 'DIRECTOR_MARGIN' in d and 'G_SpectatorInterest( i )' in d
    interest = ACTIVE[ACTIVE.index('static float G_SpectatorInterest'):ACTIVE.index('static void G_SpectatorDirector')]
    assert 'level.potatoCarrier' in interest and 'STAT_POSITION' in interest
    think = ACTIVE[ACTIVE.index('void SpectatorThink'):ACTIVE.index('ClientInactivityTimer')]
    assert 'client->director = !client->director' in think		# enter toggles it
    assert think.count('client->director = qfalse') >= 3		# picking a driver by hand ends it
    hud = read('engine', 'code', 'cgame', 'cg_hud_modern.c')
    assert '"AUTO \\xb7 TV CAMERA"' in hud and '%s AUTO' in hud


def test_derby_hit_flash():
    d = read('engine', 'code', 'cgame', 'cg_hud_derby.c')
    assert 'CG_SetScreenPlacement( PLACE_STRETCH, PLACE_STRETCH )' in d and 'PMF_TVCAM' in d
