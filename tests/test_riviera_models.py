"""Riviera Run: lighthouse and boats are models (tools/maptools/make_riviera_models.py)."""
import os
import re
import struct

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BASE = os.path.join(ROOT, 'baseq3r')
MODELS = os.path.join(BASE, 'models', 'mapobjects', 'q3r_riviera')


def md3_shaders(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'IDP3'
    num_surfaces, = struct.unpack_from('<i', data, 84)
    ofs, = struct.unpack_from('<i', data, 100)
    shaders = set()
    for _ in range(num_surfaces):
        nshaders, = struct.unpack_from('<i', data, ofs + 76)
        ofs_shaders, = struct.unpack_from('<i', data, ofs + 92)
        for k in range(nshaders):
            name = data[ofs + ofs_shaders + 68 * k:ofs + ofs_shaders + 68 * k + 64].split(b'\0')[0].decode()
            shaders.add(name)
        ofs_end, = struct.unpack_from('<i', data, ofs + 104)
        ofs += ofs_end
    return shaders


def test_models_and_their_textures_exist():
    names = ['lighthouse'] + ['gozzo_' + c for c in ('blue', 'green', 'red', 'yellow')] + \
            ['trawler_' + c for c in ('blue', 'red')]
    for name in names:
        path = os.path.join(MODELS, name + '.md3')
        for shader in md3_shaders(path):
            image = os.path.join(BASE, shader + '.jpg')
            assert os.path.exists(image) or shader.startswith('textures/q3r_building/'), (name, shader)


def test_map_places_the_models_and_keeps_the_collision():
    text = open(os.path.join(BASE, 'maps', 'q3r_riviera.map'), encoding='latin-1').read()
    models = re.findall(r'"model" "(models/mapobjects/q3r_riviera/(?:lighthouse|gozzo_\w+|trawler_\w+)\.md3)"', text)
    assert models.count('models/mapobjects/q3r_riviera/lighthouse.md3') == 1
    assert sum(m.split('/')[-1].startswith(('gozzo', 'trawler')) for m in models) >= 7
    for m in set(models):
        assert os.path.exists(os.path.join(BASE, m)), m
    assert 'q3r_riviera/hullred' not in text and 'q3r_riviera/mastwood' not in text
    block = text[text.index('models/mapobjects/q3r_riviera/lighthouse.md3') - 300:]
    assert '"modelscale" "2"' in block[:600]
    shaders = open(os.path.join(BASE, 'scripts', 'q3r_riviera.shader'), encoding='utf-8').read()
    assert 'models/mapobjects/q3r_riviera/lh_glass\n{' in shaders
    assert 'models/mapobjects/q3r_riviera/lh_lens\n{' in shaders
