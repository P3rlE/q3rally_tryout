"""What `developer 1` used to print on every map, and must not print again.

A scan of all maps with bots (developer 1, QVM) showed the warnings fixed here: bots
without a helmet, dead texture names in models, shaders the code asks for but nobody
wrote, .tga names for .jpg files, skies looked up as .tga, cvars registered with
different defaults by the client, the ui and cgame, and a red "Fatal" on maps without
an .aas.
"""
import glob
import os
import re
import struct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BASE = os.path.join(ROOT, 'baseq3r')
CODE = os.path.join(ROOT, 'engine', 'code')


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding='latin-1') as f:
        return f.read()


def shader_names():
    names = set()
    for path in glob.glob(os.path.join(BASE, 'scripts', '*.shader')):
        text = re.sub(r'//[^\n]*', '', open(path, encoding='latin-1').read())
        depth, token = 0, ''
        for m in re.finditer(r'\{|\}|[^\s{}]+', text):
            t = m.group(0)
            if t == '{':
                if depth == 0 and token:
                    names.add(token.lower())
                depth += 1
            elif t == '}':
                depth -= 1
            elif depth == 0:
                token = t
    return names


def image_or_shader(name, names):
    name = name.replace('\\', '/')
    base = name.rsplit('.', 1)[0] if re.search(r'\.\w{3,4}$', name) else name
    if base.lower() in names or name.lower() in names:
        return True
    return any(os.path.exists(os.path.join(BASE, base + ext)) for ext in ('.tga', '.jpg', '.png'))


def md3_shaders(path):
    data = open(path, 'rb').read()
    count = struct.unpack('<i', data[84:88])[0]
    ofs = struct.unpack('<i', data[100:104])[0]
    out = []
    for _ in range(count):
        nsh = struct.unpack('<i', data[ofs + 76:ofs + 80])[0]
        osh = struct.unpack('<i', data[ofs + 92:ofs + 96])[0]
        for k in range(nsh):
            out.append(data[ofs + osh + k * 68:ofs + osh + k * 68 + 64].split(b'\0')[0].decode('latin-1'))
        ofs += struct.unpack('<i', data[ofs + 104:ofs + 108])[0]
    return out


def test_models_the_game_loads_name_real_textures():
    names = shader_names()
    models = glob.glob(os.path.join(BASE, 'models', 'players', '*', 'wheel.md3'))
    for car in ('raptor', 'alpine'):
        models += glob.glob(os.path.join(BASE, 'models', 'players', car, '**', '*.md3'), recursive=True)
    models += [os.path.join(BASE, p) for p in (
        'models/misc/telep.md3', 'models/weaphits/boom01.md3', 'models/weaphits/bullet.md3',
        'models/weaphits/ring02.md3', 'models/mapobjects/carmodels/sidepipe/sidepipe_mapmodel.md3')]
    dead = ['%s: %s' % (os.path.relpath(m, BASE), n) for m in models for n in md3_shaders(m)
            if n and not image_or_shader(n, names)]
    assert not dead, dead[:10]


def test_shaders_the_code_asks_for_exist():
    names = shader_names()
    for name in ('gfx/2d/sunflare', 'powerups/battlesuit', 'powerups/battleweapon',
                 'models/players/wheels/rim_bbs_delta', 'models/players/wheels/rim_mm_m11_2'):
        assert name in names, name
    weapons = read('baseq3r', 'scripts', 'weapons.shader')
    thrust = weapons[weapons.index('\nrocketThrust\n'):]
    thrust = thrust[:thrust.index('\n}')]
    assert thrust.count('{') == 1  # no stage at all, so no "stage with no image"
    assert 'trap_R_RegisterShaderNoMip( "menu/models/wrench" )' not in read('engine', 'code', 'q3_ui', 'ui_qmenu.c')


def test_no_tga_name_for_a_jpg_file():
    """`map x.tga` where only x.jpg exists logs "x.tga not present, using x.jpg"."""
    wrong = []
    for path in glob.glob(os.path.join(BASE, 'scripts', '*.shader')) + glob.glob(os.path.join(BASE, 'scripts', '*.mtr')) + \
            glob.glob(os.path.join(BASE, 'models', '**', '*.skin'), recursive=True):
        text = open(path, encoding='latin-1').read()
        for m in re.finditer(r'(?<![\w/])([\w/\-]+)\.tga\b', text):
            stem = m.group(1)
            if not os.path.exists(os.path.join(BASE, stem + '.tga')) and \
                    os.path.exists(os.path.join(BASE, stem + '.jpg')):
                wrong.append('%s: %s.tga' % (os.path.relpath(path, BASE), stem))
    assert not wrong, wrong[:10]


def test_skies_in_any_format():
    for renderer in ('renderergl2', 'renderergl1'):
        assert '"%s_%s.tga"' not in read('engine', 'code', renderer, 'tr_shader.c')


def test_generated_maps_are_no_mixed_flags():
    image = read('engine', 'code', 'renderergl2', 'tr_image.c')
    assert '( image->flags & ~IMGFLAG_GENERATED ) != ( flags & ~IMGFLAG_GENERATED )' in image


def test_bots_wear_a_helmet():
    bot = read('engine', 'code', 'game', 'g_bot.c')
    assert 'static void G_BotHead( char *out, int size ) {' in bot
    assert 'trap_FS_GetFileList( "models/players/heads", ".md3"' in bot
    assert 'headmodel = model;' not in bot


def test_one_default_per_cvar():
    def defaults(path, name):
        text = read(*path)
        found = re.findall(r'"%s",\s*"([^"]*)"' % re.escape(name), text)
        found += re.findall(r'Cvar_Get\s*\(\s*"%s",\s*"([^"]*)"' % re.escape(name), text)
        return found
    cg = read('engine', 'code', 'cgame', 'cg_main.c')
    ui = read('engine', 'code', 'q3_ui', 'ui_main.c')
    for name in ('cg_checkpointArrowMode', 'cg_minSkidLength', 'cg_mmap_size', 'cg_tightCamTracking'):
        a = re.findall(r'"%s",\s*"([^"]*)"' % name, cg)
        b = re.findall(r'"%s",\s*"([^"]*)"' % name, ui)
        assert a and b and a == b, (name, a, b)
    client = read('engine', 'code', 'client', 'cl_main.c')
    assert re.search(r'Cvar_Get \("model", "alpine/red"', client)
    assert re.search(r'Cvar_Get \("team_headmodel", "classic"', client)
    assert re.search(r'"model", "alpine/red"', ui)
    assert '#define	DEFAULT_PLAYER_MODEL	"alpine/red"' in read('engine', 'code', 'cgame', 'cg_local.h')
    game = read('engine', 'code', 'game', 'g_main.c')
    assert re.search(r'\{ &g_gametype, "g_gametype", "0"', game)
    assert re.search(r'\{ &pmove_fixed, "pmove_fixed", "1"', cg) and re.search(r'\{ &pmove_msec, "pmove_msec", "18"', cg)


def test_no_fatal_for_a_map_without_aas():
    aas = read('engine', 'code', 'botlib', 'be_aas_file.c')
    assert 'AAS_Error("can\'t open %s\\n", filename);' not in aas
    assert 'bots cannot find their way on this map' in aas


def _breakable_blocks(text):
    # an entity's keys sit before its first brush: "classname" ... up to the next "{"
    blocks = re.findall(r'"classname" "func_breakable"[^{}]*', text)
    assert len(blocks) == text.count('"func_breakable"')
    return blocks


def test_downtown_breakables_name_one_debris_type():
    """In the .map and in the .bsp (entities rewritten with q3map2 -onlyents; the
    .aas got the new .bsp checksum, the geometry is the same)."""
    text = open(os.path.join(BASE, 'maps', 'q3r_downtown.map'), encoding='latin-1').read()
    data = open(os.path.join(BASE, 'maps', 'q3r_downtown.bsp'), 'rb').read()
    offset, length = struct.unpack_from('<ii', data, 8)
    for source in (text, data[offset:offset + length].decode('latin-1')):
        blocks = _breakable_blocks(source)
        assert blocks
        for block in blocks:
            flags = re.search(r'"spawnflags" "(\d+)"', block)
            debris = int(flags.group(1)) & 255 if flags else 0
            assert debris & (debris - 1) == 0, block


def test_downtown_aas_matches_its_bsp():
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'maptools'))
    import make_aas_proxy
    aas = open(os.path.join(BASE, 'maps', 'q3r_downtown.aas'), 'rb').read()
    ident, version = struct.unpack_from('<4si', aas, 0)
    stored = aas[8:12]
    if version == 5:
        stored = bytes(v ^ ((i * 119) & 0xff) for i, v in enumerate(stored))
    assert ident == b'EAAS'
    assert struct.unpack('<i', stored)[0] == make_aas_proxy.bsp_checksum(
        os.path.join(BASE, 'maps', 'q3r_downtown.bsp'))


def test_patch_bevel_in_the_facet_plane_is_skipped():
    """"CM_AddFacetBevels... invalid bevel" (Downtown 204, Valley 66, Lavafalls 20):
    every one was the facet's own plane, missed by CM_PlaneEqual's tolerances."""
    patch = read('engine', 'code', 'qcommon', 'cm_patch.c')
    body = patch[patch.index('void CM_AddFacetBevels('):]
    skip = body.index('if ( dmin > -0.1 )')
    edge = body.index('// try the six possible slanted axials from this edge')
    assert edge < body.index('if (d < dmin)') < skip < body.index('Com_DPrintf("WARNING: CM_AddFacetBevels... invalid bevel', edge)


def test_race_bots_do_not_loop_through_ai_nodes():
    """"switched more than 50 AI nodes" on Lavafalls: a racing bot standing after a
    chat found an enemy, AIEnter_Battle_Fight refused (no battle in the race) and
    the stand node ran 50 times in one frame."""
    net = read('engine', 'code', 'game', 'ai_dmnet.c')
    fight = net[net.index('void AIEnter_Battle_Fight('):]
    fight = fight[:fight.index('BotRecordNodeSwitch(')]
    assert 'AIEnter_MoveToNextCheckpoint( bs, s );' in fight
    assert 'if (!isRallyRace() && BotChat_Random(bs)) {' in net


def test_no_top_down_tga():
    for path in glob.glob(os.path.join(BASE, '**', '*.tga'), recursive=True):
        header = open(path, 'rb').read(18)
        assert len(header) < 18 or not header[17] & 0x20, path


def test_spectating_bots_stay_bots():
    """An eliminated bot spectates; at the intermission StopFollowing cleared its
    SVF_BOT (id code), and on quit the server sent it a snapshot through a
    network channel bots don't have: segfault in SV_Netchan_Transmit."""
    cmds = read('engine', 'code', 'game', 'g_cmds.c')
    stop = cmds[cmds.index('void StopFollowing( gentity_t *ent ) {'):]
    stop = stop[:stop.index('\n}\n')]
    assert 'svFlags' not in stop.replace('SVF_BOT here', '')
    snap = read('engine', 'code', 'server', 'sv_snapshot.c')
    send = snap[snap.index('void SV_SendClientSnapshot( client_t *client ) {'):]
    assert send.index('if ( client->netchan.remoteAddress.type == NA_BOT ) {') < send.index('MSG_Init (&msg, msg_buf, sizeof(msg_buf));')
