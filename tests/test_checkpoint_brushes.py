"""Checkpoint, start and finish brushes must not be solid.

cgame leaves these entities (ET_CHECKPOINT) out of client-side prediction
(CG_BuildSolidList in cg_predict.c), so a solid brush in one of them would
block the car on the server but not in the prediction.
"""
import glob
import os
import re
import struct

import pytest

ROOT = os.path.join(os.path.dirname(__file__), '..')
MAPS = sorted(glob.glob(os.path.join(ROOT, 'baseq3r', 'maps', '*.bsp')))
CLASSES = ('rally_checkpoint', 'rally_startfinish', 'rally_start', 'rally_finish')
CONTENTS_SOLID = 1


def lumps(data):
    return [struct.unpack_from('<ii', data, 8 + 8 * i) for i in range(17)]


@pytest.mark.parametrize('path', MAPS, ids=[os.path.basename(p) for p in MAPS])
def test_checkpoint_brushes_are_not_solid(path):
    with open(path, 'rb') as f:
        data = f.read()
    lump = lumps(data)
    ents = data[lump[0][0]:lump[0][0] + lump[0][1]].decode('latin1')
    shaders = [struct.unpack_from('<64sii', data, lump[1][0] + 72 * i)
               for i in range(lump[1][1] // 72)]
    solid = []
    for block in re.findall(r'\{([^{}]*)\}', ents):
        cls = re.search(r'"classname"\s+"([^"]+)"', block)
        model = re.search(r'"model"\s+"\*(\d+)"', block)
        if not (cls and model and cls.group(1) in CLASSES):
            continue
        first, count = struct.unpack_from('<6f4i', data, lump[7][0] + 40 * int(model.group(1)))[8:10]
        for brush in range(first, first + count):
            shader = struct.unpack_from('<iii', data, lump[8][0] + 12 * brush)[2]
            name, _, contents = shaders[shader]
            if contents & CONTENTS_SOLID:
                solid.append((cls.group(1), name.split(b'\0')[0].decode()))
    assert not solid
