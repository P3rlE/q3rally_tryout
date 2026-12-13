"""The version string: the Makefile hands it to the native builds
(-DPRODUCT_VERSION), the QVMs (q3lcc gets no such define) take the fallback
in q_shared.h. Both must say the same, or the main menu and the credits of a
QVM build show another version than the console."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_qvm_fallback_matches_makefile_version():
    makefile = (ROOT / "engine" / "Makefile").read_text(encoding="latin-1")
    version = re.search(r"^VERSION=(\S+)$", makefile, re.M).group(1)
    shared = (ROOT / "engine" / "code" / "qcommon" / "q_shared.h").read_bytes().decode("latin-1")
    fallback = re.search(r'#ifndef PRODUCT_VERSION\s*\n#define PRODUCT_VERSION "([^"]+)"', shared).group(1)
    assert fallback == version
