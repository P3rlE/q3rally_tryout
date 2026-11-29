"""q3r_sk1 "Canyon Cruise": the rock rework keeps the track (tools/maptools/make_canyoncruise.py)."""
import importlib
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "maptools"))

pytest.importorskip("shapely")
pytest.importorskip("scipy")


@pytest.fixture(scope="module")
def built():
    m = importlib.import_module("make_canyoncruise")
    importlib.reload(m)
    kv, kept, others, free, gorge = m.build()
    return m, kv, kept, others, free


def test_nothing_new_in_front_of_the_old_walls(built):
    m, kv, kept, others, free = built
    assert m.REPORT["intrusion_count"] == 0
    assert not m.REPORT.get("cliff_holes")         # no triangle of the rock face left out
    assert m.REPORT["cliff_prisms"] > 8000


def test_the_track_stays(built):
    m, kv, kept, others, free = built
    orig = m.SRC.read_text(encoding="latin1")
    # every entity of the original is kept, unchanged (checkpoints, spawns, signs, models)
    import collections
    from mapparse import split_entities
    orig_ents = [m.split_brushes(e)[0] for e in split_entities(orig)[1:]]
    assert [e[0] for e in others] == orig_ents
    classes = collections.Counter(e["classname"] for e in orig_ents)
    assert classes["rally_checkpoint"] >= 16 and classes["info_player_deathmatch"] + classes["info_player_start"] >= 12
    # the tall walls become clip, the low wooden blocks and barriers stay as they were
    st = m.REPORT["original"]
    assert st["walls_to_clip"] > 100 and st["obstacles_kept"] > 20
    for text in kept:
        if m.CLIP in text and "dirt01road03" not in text:
            continue
        if "patchDef" in text:
            continue
        first = text.splitlines()[1]
        assert first in orig, first


def test_highlights(built):
    m, kv, kept, others, free = built
    r = m.REPORT
    assert r["cacti"] >= 6
    assert r["arch"]["to_y"] - r["arch"]["from_y"] > 400
    assert r["waterfall"]["top"] > 500
    names = {n for n, _ in m.NEW_SOLIDS}
    assert {"needle", "arch", "start overhang", "scree"} <= names


def test_rock_shaders_are_nonplanar():
    text = (ROOT / "baseq3r" / "scripts" / "q3r_canyoncruise.shader").read_text()
    for name in ("rock", "rock_wet", "ledge", "rock_far", "ledge_far"):
        body = re.search(r"textures/q3r_canyoncruise/%s\s*\{(.*?)\n\}" % name, text, re.S).group(1)
        assert "q3map_nonplanar" in body and "q3map_shadeAngle" in body
    names = (ROOT / "baseq3r" / "scripts" / "shaderlist.txt").read_text().split()
    assert "q3r_canyoncruise" in names
