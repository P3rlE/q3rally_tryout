"""Hot Potato (GT_HOTPOTATO): the fuse rule, the menus and the maps."""
import os
import re
import subprocess

import pytest

ROOT = os.path.join(os.path.dirname(__file__), '..')
CODE = os.path.join(ROOT, 'engine', 'code')


def read(*parts):
    return open(os.path.join(ROOT, *parts), encoding='latin-1').read()


@pytest.fixture(scope='module')
def fuse(tmp_path_factory):
    """G_HotPotato_FuseSeconds compiled on its own, with the cvars stubbed."""
    src = read('engine', 'code', 'game', 'g_hotpotato.c')
    i = src.index('int G_HotPotato_FuseSeconds( int alive ) {')
    body = src[i:src.index('\n}\n', i) + 3]
    prog = r'''
#include <stdio.h>
#include <stdlib.h>
typedef struct { int integer; } vmCvar_t;
vmCvar_t g_hotPotatoFusePerCar, g_hotPotatoMinFuse;
''' + body + r'''
int main( int argc, char **argv ) {
	g_hotPotatoFusePerCar.integer = atoi( argv[1] );
	g_hotPotatoMinFuse.integer = atoi( argv[2] );
	printf( "%d\n", G_HotPotato_FuseSeconds( atoi( argv[3] ) ) );
	return 0;
}
'''
    d = tmp_path_factory.mktemp('potato')
    (d / 'f.c').write_text(prog)
    subprocess.run(['gcc', '-Wall', '-Werror', '-o', str(d / 'f'), str(d / 'f.c')], check=True)
    return lambda per, minimum, alive: int(subprocess.run([str(d / 'f'), str(per), str(minimum), str(alive)],
                                                          capture_output=True, text=True).stdout)


def test_fuse(fuse):
    # 5 s per car still in, never under 20 s
    assert [fuse(5, 20, n) for n in (8, 7, 6, 5, 4, 3, 2)] == [40, 35, 30, 25, 20, 20, 20]
    # broken settings fall back to the defaults
    assert fuse(0, 0, 8) == 40


def test_gametype_value():
    assert re.search(r'GT_HOTPOTATO\s*=\s*10,', read('engine', 'code', 'qcommon', 'q_gametype.h'))
    bg = read('engine', 'code', 'game', 'bg_misc.c')
    assert 'case GT_HOTPOTATO:      return "hotpotato";' in bg
    assert 'case GT_HOTPOTATO:      return "Hot Potato";' in bg


def test_start_server_lists_match():
    """The display list, GT_ to list and list to GT_ tables must agree."""
    src = read('engine', 'code', 'q3_ui', 'ui_rally_startserver.c')
    items = re.findall(r'"([^"]+)"', src[src.index('static const char *gametype_items[] = {'):
                                         src.index('0\n};', src.index('static const char *gametype_items[] = {'))])
    remap = re.findall(r'GT_\w+', src[src.index('static int gametype_remap[] = {'):src.index('};', src.index('static int gametype_remap[] = {'))])
    block = src[src.index('static int gametype_remap2[] = {'):src.index('};', src.index('static int gametype_remap2[] = {'))]
    remap2 = [int(x) for x in re.findall(r'^\s*(\d+),', block, re.M)]
    values = {m.group(1): int(m.group(2)) for m in re.finditer(r'(GT_\w+)\s*=\s*(\d+)', read('engine', 'code', 'qcommon', 'q_gametype.h'))}
    assert len(items) == len(remap)
    assert re.search(r'static const char \*gametype_items\[%d\];' % (len(items) + 1), src)
    for index, gt in enumerate(remap):
        assert remap2[values[gt]] == index, gt
    assert items[remap.index('GT_HOTPOTATO')] == 'Hot Potato'


def test_maps():
    arenas = {}
    for name in os.listdir(os.path.join(ROOT, 'baseq3r', 'scripts')):
        if name.endswith('.arena') and name != 'test.arena':
            m = re.search(r'type\s+"([^"]*)"', read('baseq3r', 'scripts', name))
            if m:
                arenas[name] = m.group(1).split()
    for name, types in arenas.items():
        if 'q3r_dm' in types or 'q3r_autoball' in types:
            assert 'q3r_hotpotato' in types, name
    assert sum('q3r_hotpotato' in t for t in arenas.values()) >= 10


def test_assets_and_config():
    for path in ('models/hotpotato/bomb.md3', 'models/hotpotato/bomb_body.tga', 'models/hotpotato/bomb_cap.tga',
                 'models/hotpotato/bomb_fuse.tga', 'sound/feedback/potato_tick.wav',
                 'sound/feedback/potato_alarm.wav', 'scripts/q3r_hotpotato.shader', 'q3r_hotpotato.cfg'):
        assert os.path.exists(os.path.join(ROOT, 'baseq3r', path)), path
    cfg = read('baseq3r', 'q3r_hotpotato.cfg')
    assert 'g_gametype 10' in cfg and 'sv_ladderEnabled 0' in cfg
    cgame = read('engine', 'code', 'cgame', 'cg_main.c')
    for path in ('models/hotpotato/bomb.md3', 'sound/feedback/potato_tick.wav', 'sound/feedback/potato_alarm.wav'):
        assert path in cgame


def test_status_parse_does_not_trust_sscanf_count():
    """The QVM's sscanf returns 0 whatever it read (bg_lib.c): a test on its
    result hid the bomb, the fuse and the toasts in the QVM build."""
    src = read('engine', 'code', 'cgame', 'cg_hotpotato.c')
    i = src.index('void CG_ParseHotPotatoStatus( void ) {')
    body = src[i:src.index('\n}\n', i)]
    assert not re.search(r'sscanf\([^;]*\)\s*[<>=!]', body)


def test_no_fuel():
    """Hot Potato never burns fuel; game and cgame ask the same helper."""
    bg = read('engine', 'code', 'game', 'bg_misc.c')
    i = bg.index('qboolean BG_GametypeUsesFuel( int gametype ) {')
    body = bg[i:bg.index('\n}\n', i)]
    for gt in ('GT_HOTPOTATO', 'GT_AUTOBALL', 'GT_DRAG'):
        assert gt in body
    assert 'BG_GametypeUsesFuel( g_gametype.integer )' in read('engine', 'code', 'game', 'g_active.c')
    assert 'BG_GametypeUsesFuel( cgs.gametype )' in read('engine', 'code', 'cgame', 'cg_predict.c')
