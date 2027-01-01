#!/usr/bin/env python3
"""Parked cars for the maps: one static MD3 per car and paint, built from the
player car itself (the lowest detail body, body_2.md3 where there is one) with
its four wheels put on the wheel tags and the surfaces painted from a colour
skin. misc_model bakes them into the BSP, so they must stay light: wheels with
more than 300 triangles (the new cars' detailed tyres) are replaced by the
plain 70 triangle wheel of the classic cars, scaled to the same size.

    python3 tools/maptools/make_parked_cars.py

writes baseq3r/models/mapobjects/parked/<car>_<paint>.md3 and prints the
table of models with the height of their lowest point (the z offset that puts
the tyres on the ground).
"""
import json
import math
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAYERS = ROOT / "baseq3r" / "models" / "players"
OUT = ROOT / "baseq3r" / "models" / "mapobjects" / "parked"
SKIP = {"raptor", "sidepipe", "heads", "plates", "wheels"}   # raptor and sidepipe have hand made map models
PAINTS = ("red", "blue", "white", "black", "yellow", "green", "orange", "silver", "highway", "sheriff", "desert")
PLAIN_WHEEL = PLAYERS / "sidepipe" / "wheel.md3"
HEAVY = 6000          # body triangles: such a car gets one paint only
LOD_TARGET = 1100     # triangles at most per parked car body
WHEEL_TARGET = 120    # triangles at most per tyre of a parked car


class Surface:
    def __init__(self, name, shader, tris, st, xyz, normals):
        self.name, self.shader = name, shader
        self.tris, self.st, self.xyz, self.normals = tris, st, xyz, normals


def decode_normal(n):
    lat = ((n >> 8) & 0xff) * 2 * math.pi / 255
    lng = (n & 0xff) * 2 * math.pi / 255
    return (math.cos(lat) * math.sin(lng), math.sin(lat) * math.sin(lng), math.cos(lng))


def encode_normal(v):
    x, y, z = v
    if abs(x) < 1e-6 and abs(y) < 1e-6:
        return 0 if z > 0 else 128
    lat = int(round(math.atan2(y, x) * 255 / (2 * math.pi))) & 0xff
    lng = int(round(math.acos(max(-1.0, min(1.0, z))) * 255 / (2 * math.pi))) & 0xff
    return (lat << 8) | lng


def read_md3(path):
    """Frame 0 of an MD3: surfaces, tags {name: (origin, axis)}, frame bounds."""
    b = path.read_bytes()
    _, _, _, _, nf, nt, ns, _, ofsf, ofst, ofss, _ = struct.unpack("<4si64s9i", b[:108])
    mins = struct.unpack("<3f", b[ofsf:ofsf + 12])
    maxs = struct.unpack("<3f", b[ofsf + 12:ofsf + 24])
    tags = {}
    for i in range(nt):
        o = ofst + i * 112
        name = b[o:o + 64].split(b"\0")[0].decode()
        org = struct.unpack("<3f", b[o + 64:o + 76])
        axis = struct.unpack("<9f", b[o + 76:o + 112])
        tags[name] = (org, (axis[0:3], axis[3:6], axis[6:9]))
    surfs, o = [], ofss
    for _ in range(ns):
        h = struct.unpack("<4s64s10i", b[o:o + 108])
        name = h[1].split(b"\0")[0].decode()
        nsh, nv, ntr, ofstri, ofssh, ofsst, ofsxyz, ofsend = h[4], h[5], h[6], h[7], h[8], h[9], h[10], h[11]
        shader = b[o + ofssh:o + ofssh + 64].split(b"\0")[0].decode() if nsh else ""
        tris = [struct.unpack("<3i", b[o + ofstri + 12 * k:o + ofstri + 12 * k + 12]) for k in range(ntr)]
        st = [struct.unpack("<2f", b[o + ofsst + 8 * k:o + ofsst + 8 * k + 8]) for k in range(nv)]
        xyz, nrm = [], []
        for k in range(nv):
            x, y, z, n = struct.unpack("<3hH", b[o + ofsxyz + 8 * k:o + ofsxyz + 8 * k + 8])
            xyz.append((x / 64.0, y / 64.0, z / 64.0))
            nrm.append(decode_normal(n))
        surfs.append(Surface(name, shader, tris, st, xyz, nrm))
        o += ofsend
    return surfs, tags, (mins, maxs)


def write_md3(path, surfs):
    allv = [v for s in surfs for v in s.xyz]
    mins = tuple(min(v[i] for v in allv) for i in range(3))
    maxs = tuple(max(v[i] for v in allv) for i in range(3))
    radius = max(math.dist((0, 0, 0), v) for v in allv)
    body = b""
    for s in surfs:
        nv, ntr = len(s.xyz), len(s.tris)
        ofssh = 108
        ofstri = ofssh + 68
        ofsst = ofstri + 12 * ntr
        ofsxyz = ofsst + 8 * nv
        ofsend = ofsxyz + 8 * nv
        h = struct.pack("<4s64s10i", b"IDP3", s.name.encode()[:63], 0, 1, 1, nv, ntr, ofstri, ofssh, ofsst, ofsxyz, ofsend)
        sh = struct.pack("<64si", s.shader.encode()[:63], 0)
        tr = b"".join(struct.pack("<3i", *t) for t in s.tris)
        st = b"".join(struct.pack("<2f", *t) for t in s.st)
        xyz = b"".join(struct.pack("<3hH", *(max(-32768, min(32767, int(round(c * 64)))) for c in v), encode_normal(n))
                       for v, n in zip(s.xyz, s.normals))
        body += h + sh + tr + st + xyz
    frame = struct.pack("<3f3f3ff16s", *mins, *maxs, 0, 0, 0, radius, b"parked")
    ofsf = 108
    ofst = ofsf + len(frame)
    ofss = ofst
    ofse = ofss + len(body)
    head = struct.pack("<4si64s9i", b"IDP3", 15, path.name.encode()[:63], 0, 1, 0, len(surfs), 0, ofsf, ofst, ofss, ofse)
    path.write_bytes(head + frame + body)
    return mins, maxs


def read_skin(path):
    paint = {}
    for line in path.read_text(errors="ignore").splitlines():
        if "," in line:
            k, v = line.split(",", 1)
            if v.strip() and not k.startswith("tag_"):
                paint[k.strip().lower()] = v.strip()
    return paint


def transform(s, org, axis, scale=(1, 1, 1), centre=(0, 0, 0)):
    """A copy of surface s, scaled about centre, then placed on a tag."""
    def tf(v):
        p = [(v[i] - centre[i]) * scale[i] for i in range(3)]
        return tuple(org[i] + p[0] * axis[0][i] + p[1] * axis[1][i] + p[2] * axis[2][i] for i in range(3))

    def tn(n):
        q = (n[0] / scale[0], n[1] / scale[1], n[2] / scale[2])
        r = tuple(q[0] * axis[0][i] + q[1] * axis[1][i] + q[2] * axis[2][i] for i in range(3))
        ln = math.sqrt(sum(c * c for c in r)) or 1.0
        return tuple(c / ln for c in r)
    return Surface(s.name, s.shader, s.tris, s.st, [tf(v) for v in s.xyz], [tn(n) for n in s.normals])


# ---------------------------------------------------------------- 3D wheels

RIMS = ROOT / "baseq3r" / "models" / "rims"
WHEELS_H = ROOT / "engine" / "code" / "qcommon" / "rally_wheels.h"
EXCLUSIVE_H = ROOT / "engine" / "code" / "qcommon" / "rally_exclusive.h"
CANON = 64.0                  # RALLY_WHEEL_CANON: radius and width of the canonical wheel models
DEFAULT_COLOR = "c0c2c6"      # RALLY_DEFAULT_RIM_COLOR
CALIPER_COLOR = "2c2d30"      # RALLY_DEFAULT_CALIPER
# rims of the parked cars (the player picks his own in game): a fitting design each
PARKED_RIMS = {
    "alpine": "rally8", "bountyhunter": "steel:1c1d20", "camaro": "y5", "cobra": "wire",
    "cutlass": "turbine", "db12": "aero5", "gravelord": "snow5:1c1d20", "gremlin": "steel",
    "gt500": "split5:1c1d20", "gtr": "mesh10", "macdaddy": "cap10", "mini": "mini8:e9e7e1",
    "murcielago": "blade5", "mustang": "tear5", "raptor": "six:1c1d20", "reaper": "concave6:1c1d20",
    "ridgeback": "rally8:e9e7e1", "roadster": "spoke10", "sidepipe": "deep5", "skyline": "turbine:e9e7e1",
    "slingshot": "twist5", "viper": "curve5",
}


def factory_size(car):
    """Rally_FactoryRimSize: read from rally_wheels.h, so it stays the same."""
    import re
    for name, size in re.findall(r'\{\s*"([a-z0-9_]+)",\s*(\d+)\s*\}', WHEELS_H.read_text()):
        if name == car:
            return int(size)
    return 18


def car_rim(car):
    """The rim string a car shows: its exclusive rim (rally_exclusive.h), else
    the parked car's pick, else the default star5."""
    import re
    for name, rim in re.findall(r'ENTRY\(\s*"([^"]+)",\s*"([^"]+)"\s*\)', EXCLUSIVE_H.read_text()):
        if name == car:
            return rim
    return PARKED_RIMS.get(car, "star5")


def rim_parts(rim):
    design, _, color = rim.partition(":")
    color = (color.split(":")[0] or DEFAULT_COLOR).lower()
    if not (RIMS / f"{design}.md3").exists():
        design = "star5"
    return design, color


def wheel3d(car, wheel_bounds, lod=0, rim=None):
    """The wheel the game draws for a car (rally_wheels.h): the tyre of the
    car's size and the rim in parts (rim, paint, lip, caliper), the canonical
    models scaled to the bounds of the car's wheel.md3 (Rally_ScaleWheelEntity)
    and the rim to its size (Rally_ScaleRim). Returns surfaces in the wheel's
    model space; the paint gets models/rims/paint_<rrggbb>, the caliper
    models/rims/paint_2c2d30 (map shaders with the colour built in)."""
    design, color = rim_parts(rim or car_rim(car))
    size = factory_size(car)
    suf = f"_{lod}" if lod else ""
    wmin, wmax = wheel_bounds
    radius = max(wmax[1], -wmin[1], wmax[2], -wmin[2])
    width = wmax[0] - wmin[0]
    centre = 0.5 * (wmax[0] + wmin[0])

    def part(path, k, shader=None):
        if not path.exists():
            base = path.with_name(path.name.replace(suf + ".md3", ".md3")) if suf else path
            if not base.exists():
                return []
            path = base
        surfs, _, _ = read_md3(path)
        out = []
        for sf in surfs:
            xyz = [(centre + v[0] * width / CANON, v[1] * radius / CANON * k, v[2] * radius / CANON * k) for v in sf.xyz]
            nrm = []
            for n in sf.normals:
                q = (n[0] / (width / CANON), n[1] / (radius * k / CANON), n[2] / (radius * k / CANON))
                ln = math.sqrt(sum(c * c for c in q)) or 1.0
                nrm.append(tuple(c / ln for c in q))
            sh = sf.shader
            if sh == "models/rims/paint":
                sh = shader or f"models/rims/paint_{color}"
            out.append(Surface(sf.name, sh, sf.tris, sf.st, xyz, nrm))
        return out
    tyre = RIMS / (f"tyre{size}{suf}.md3" if size != 18 else f"tyre{suf}.md3")
    k = size / 18.0
    surfs = part(tyre, 1.0)
    surfs += part(RIMS / f"{design}{suf}.md3", k)
    surfs += part(RIMS / "parts" / f"{design}_paint{suf}.md3", k)
    surfs += part(RIMS / "parts" / f"{design}_lip{suf}.md3", k)
    surfs += part(RIMS / "parts" / f"{design}_cal.md3", k, f"models/rims/paint_{CALIPER_COLOR}")
    return surfs


RIM_SHADER_FILE = ROOT / "baseq3r" / "scripts" / "q3r_maprims.shader"


def rim_paint_shaders(colors=None):
    """scripts/q3r_maprims.shader, for map models lit like cars (entities):
    models/rims/paint_<rrggbb>, the rim paint of rims.shader with the colour
    built in (the game's takes it from the player entity, rgbGen entity), and
    models/mapobjects/parked/rimface/<rim>_lit, the rim pictures of the
    lighter levels of detail. Written from what exists, so both generators
    (make_parked_cars.py, make_p25reveal.py) write the same file."""
    colors = set(colors or ()) | all_rim_colors()
    out = ["// Written by tools/maptools/make_parked_cars.py: rims of the map models.",
           "// models/rims/paint takes the colour from the player entity; these have it built in.", ""]
    for c in sorted(colors):
        r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
        out += [f"models/rims/paint_{c}", "{", "\tqer_editorimage models/rims/metal.tga", "\t{",
                "\t\tmap $dynamicreflection", "\t\ttcGen environment", "\t\trgbGen lightingDiffuse", "\t}",
                "\t{", "\t\tmap models/rims/metal.tga", "\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA",
                "\t\trgbGen lightingDiffuse", "\t}", "\t{", "\t\tmap $whiteimage", "\t\tblendFunc GL_DST_COLOR GL_ZERO",
                f"\t\trgbGen const ( {r:.3f} {g:.3f} {b:.3f} )", "\t}", "}", ""]
    for img in sorted(RIM_FACES.glob("*.tga")):
        rel = f"models/mapobjects/parked/rimface/{img.name}"
        out += [f"models/mapobjects/parked/rimface/{img.stem}_lit", "{", f"\tqer_editorimage {rel}", "\tcull disable",
                "\t{", f"\t\tmap {rel}", "\t\talphaFunc GE128", "\t\trgbGen lightingDiffuse", "\t}", "}", ""]
    RIM_SHADER_FILE.write_text("\n".join(out), encoding="utf-8")
    lst = ROOT / "baseq3r" / "scripts" / "shaderlist.txt"
    names = lst.read_text(encoding="utf-8").splitlines()
    if RIM_SHADER_FILE.stem not in names:
        names.append(RIM_SHADER_FILE.stem)
        lst.write_text("\n".join(names) + "\n", encoding="utf-8")


def all_rim_colors():
    cols = {CALIPER_COLOR, DEFAULT_COLOR}
    for car in [d.name for d in PLAYERS.iterdir() if d.is_dir()]:
        cols.add(rim_parts(car_rim(car))[1])
    return cols


def outer_faces(s, limit=-0.35):
    """The faces of a wheel surface that can be seen from outside the car
    (wheel space: +x points out of the car)."""
    keep = []
    for t in s.tris:
        a, b, c = (s.xyz[i] for i in t)
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        if -n[0] / ln >= limit:            # MD3 triangles wind clockwise: the cross product points in
            keep.append(t)
    return Surface(s.name, s.shader, keep, s.st, s.xyz, s.normals)


def parked_wheel(car, bounds, lit=False):
    """A light 3D wheel for a car baked into the map: the game's tyre (lowest
    detail, the faces towards the car dropped, reduced) and the rim as a
    picture of the real 3D design (rim_face) on a disc set into the tyre, a
    dark disc behind it. About 150 triangles instead of about 1800."""
    import md3_lod
    design, color = rim_parts(car_rim(car))
    size = factory_size(car)
    wmin, wmax = bounds
    radius = max(wmax[1], -wmin[1], wmax[2], -wmin[2])
    width = wmax[0] - wmin[0]
    centre = 0.5 * (wmax[0] + wmin[0])
    k = size / 18.0
    tyre = [outer_faces(s) for s in wheel3d(car, bounds, lod=2)
            if s.shader in ("models/rims/tread", "models/rims/sidewall")]
    old = md3_lod.UV_CELL[0]
    md3_lod.UV_CELL[0] = 1.0
    try:
        tyre = md3_lod.reduce_to([s for s in tyre if s.tris], WHEEL_TARGET)[0]
    finally:
        md3_lod.UV_CELL[0] = old
    face = rim_face(design, color) + ("_lit" if lit else "")
    r = RIM_FACE_RADIUS / CANON * radius * k

    def disc(x, shader):
        n = 16
        xyz = [(x, 0.0, 0.0)] + [(x, r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))
                                 for i in range(n)]
        st = [(0.5 + v[1] / (2 * r), 0.5 - v[2] / (2 * r)) for v in xyz]
        tris = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]      # facing +x (out of the car)
        return Surface("rim_" + shader.rsplit("/", 1)[-1], shader, tris, st, xyz, [(1.0, 0.0, 0.0)] * len(xyz))
    return tyre + [disc(centre + 24.0 / CANON * width, face), disc(centre - 8.0 / CANON * width, "models/rims/dark")]



RIM_FACE_RADIUS = 48.7        # the rim with its lip in the canonical models
RIM_FACES = OUT / "rimface"


def rim_face(design, color):
    """The rim seen from outside, rendered from its 3D parts (rim, paint, lip)
    into a picture with alpha (models/mapobjects/parked/rimface/...)."""
    import numpy as np
    from PIL import Image, ImageDraw
    name = f"{design}_{color}"
    shader = f"models/mapobjects/parked/rimface/{name}"
    path = RIM_FACES / f"{name}.tga"
    if path.exists():
        return shader
    paint = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))
    looks = {"models/rims/paint": paint, "models/rims/chrome": (214, 216, 220), "models/rims/machined": (190, 192, 196),
             "models/rims/dish": (200, 202, 206), "models/rims/dark": (34, 34, 36), "models/rims/brake": (90, 90, 94)}
    tris = []
    for part in (RIMS / f"{design}.md3", RIMS / "parts" / f"{design}_paint.md3", RIMS / "parts" / f"{design}_lip.md3"):
        if not part.exists():
            continue
        for sf in read_md3(part)[0]:
            col = looks.get(sf.shader, (150, 150, 154))
            xyz = np.array(sf.xyz, dtype=float)
            for t in sf.tris:
                p = xyz[list(t)]
                n = np.cross(p[2] - p[0], p[1] - p[0])      # clockwise winding: outward normal
                ln = np.linalg.norm(n)
                if ln < 1e-9 or n[0] / ln < 0.05:
                    continue
                tris.append((p[:, 0].mean(), p, n / ln, col))
    big = 512
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    light = np.array([0.75, -0.35, 0.55])
    light /= np.linalg.norm(light)
    for _, p, n, col in sorted(tris, key=lambda a: a[0]):
        sh = 0.35 + 0.65 * max(0.0, float(n @ light))
        d.polygon([(big / 2 + q[1] / RIM_FACE_RADIUS * big / 2, big / 2 - q[2] / RIM_FACE_RADIUS * big / 2) for q in p],
                  fill=tuple(int(c * sh) for c in col) + (255,))
    RIM_FACES.mkdir(parents=True, exist_ok=True)
    img.resize((256, 256), Image.LANCZOS).save(path)
    return shader


def build(car, k):
    d = PLAYERS / car
    body_path = d / "body_2.md3" if (d / "body_2.md3").exists() else d / "body.md3"
    body, _, _ = read_md3(body_path)
    _, tags, _ = read_md3(d / "body.md3")         # the LODs may lack the tags
    _, _, bounds = read_md3(d / "wheel.md3")
    wheel = parked_wheel(car, bounds)
    wheels = []
    for tag in ("tag_wheelfl", "tag_wheelfr", "tag_wheelrl", "tag_wheelrr"):
        if tag in tags:
            org, axis = tags[tag]
            wheels += [transform(s, org, axis) for s in wheel]
    skins = sorted(p.stem for p in d.glob("*.skin"))
    paints = [p for p in PAINTS if p in skins] or [s for s in skins if not s.startswith(("rally", "polycount"))]
    # not every car in red and blue: two paints a few steps apart, by the car's place in the list
    step = 3 if len(paints) > 3 else 1
    paints = [paints[(k + j * step) % len(paints)] for j in range(min(2, len(paints)))]
    heavy = sum(len(s.tris) for s in body) > HEAVY
    made = []
    for paint in paints[:1 if heavy else 2]:
        skin = read_skin(d / f"{paint}.skin")
        surfs = [Surface(s.name, skin.get(s.name.lower(), s.shader), s.tris, s.st, s.xyz, s.normals) for s in body]
        out = OUT / f"{car}_{paint}.md3"
        wcopy = [Surface(w.name, w.shader, w.tris, w.st, w.xyz, w.normals) for w in wheels]
        made.append((out, surfs, wcopy))
    return made


SCRIPTS = ROOT / "baseq3r" / "scripts"
SHADER_FILE = SCRIPTS / "q3r_parked.shader"
PREFIX = "models/mapobjects/parked/s/"


def shader_images():
    """First image of every shader in the game's scripts (car paints and parts)."""
    found, name, depth = {}, None, 0
    for f in sorted(SCRIPTS.glob("*.shader")):
        if f == SHADER_FILE:
            continue
        for line in f.read_text(errors="ignore").splitlines():
            t = line.split("//")[0].strip()
            if not t:
                continue
            if depth == 0 and t != "{":
                name = t.lower()
                continue
            depth += t.count("{") - t.count("}")
            low = t.lower()
            if name and low.startswith(("map ", "clampmap ")) and "$" not in low:
                found.setdefault(name, t.split()[1])
    return found


def image_of(shader, table):
    """The texture a car surface shows: the file itself or its shader's image."""
    base = shader.rsplit(".", 1)[0] if shader.lower().endswith((".tga", ".jpg")) else shader
    for ext in (".tga", ".jpg", ".png"):
        if (ROOT / "baseq3r" / (base + ext)).exists():
            return base + ext
    img = table.get(base.lower())
    return img


def own_shaders(made_surfs):
    """The players' car shaders light by the entity (rgbGen lightingDiffuse) and
    stay black on a surface baked into the map: every parked car surface gets
    a plain vertex lit shader with the same picture; glass is see through."""
    table = shader_images()
    names, out = {}, ["// Written by tools/maptools/make_parked_cars.py: plain shaders for the parked cars.", ""]
    for surfs in made_surfs:
        for s in surfs:
            src = s.shader
            if src.startswith("textures/common/"):
                continue                       # nodraw and the like stay as they are
            if src not in names:
                img = image_of(src, table) if src else None
                base = (src.rsplit(".", 1)[0] if src.lower().endswith((".tga", ".jpg")) else src) or "blank"
                new = PREFIX + base.replace("models/", "", 1)
                if "/rimface/" in base:        # keep the name under the engine's 64 characters
                    new = PREFIX + "rim/" + base.rsplit("/", 1)[-1]
                names[src] = new
                glass = any(w in base.lower() for w in ("glass", "wind", "window"))
                tint = None
                if not img:                    # no picture (reflection, soot, arch liner): a plain colour
                    img = "textures/q3r_layout/white.jpg"
                    tint = "0.62 0.64 0.66" if "mirror" in base or "chrome" in base else "0.07 0.07 0.07"
                out += [new, "{", f"\tqer_editorimage {img}", "\tsurfaceparm nonsolid"]
                paint = re.match(r"models/rims/paint_([0-9a-f]{6})$", base)
                if "/rimface/" in base:        # the rim picture: cut out where there is no rim
                    out += ["\t{", "\t\tmap " + img, "\t\talphaFunc GE128", "\t\trgbGen vertex", "\t}", "}", ""]
                elif paint:                      # rim paint: the metal times the rim colour
                    c = paint.group(1)
                    rgb = " ".join(f"{int(c[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4))
                    out += ["\t{", "\t\tmap models/rims/metal.tga", "\t\trgbGen vertex", "\t}", "\t{",
                            "\t\tmap $whiteimage", "\t\tblendFunc GL_DST_COLOR GL_ZERO", f"\t\trgbGen const ( {rgb} )",
                            "\t}", "}", ""]
                elif tint:
                    out += ["\t{", "\t\tmap " + img, f"\t\trgbGen const ( {tint} )", "\t}", "}", ""]
                elif glass:
                    out += ["\tsurfaceparm trans", "\t{", "\t\tmap " + img,
                            "\t\tblendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA", "\t\trgbGen vertex",
                            "\t\talphaGen const 0.75", "\t}", "}", ""]
                else:
                    out += ["\t{", "\t\tmap " + img, "\t\trgbGen vertex", "\t}", "}", ""]
            s.shader = names[src]
    SHADER_FILE.write_text("\n".join(out), encoding="utf-8")
    return len(names)


def merge_by_shader(surfs, max_verts=8000):
    """One surface per shader (fewer draw calls: four wheels with a rim in
    parts are about 50 surfaces), split again where it gets too big."""
    groups = {}
    for sf in surfs:
        groups.setdefault(sf.shader, []).append(sf)
    out = []
    for shader, group in groups.items():
        cur = None
        for sf in group:
            if cur is None or len(cur.xyz) + len(sf.xyz) > max_verts:
                cur = Surface(sf.name, shader, [], [], [], [])
                out.append(cur)
            base = len(cur.xyz)
            cur.tris += [(a + base, b + base, c + base) for a, b, c in sf.tris]
            cur.st += list(sf.st)
            cur.xyz += list(sf.xyz)
            cur.normals += list(sf.normals)
    return out


def yaw_axis(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0))


def wheel_model(car, dst, scale=1.0, upright=True, lod=0):
    """A single 3D wheel of the car as its own MD3 (the game's tyre and rim,
    lit like a car). upright: axle along x as on the car; otherwise lying flat
    (axle up)."""
    d = PLAYERS / car
    _, _, bounds = read_md3(d / "wheel.md3")
    wheel = wheel3d(car, bounds, lod=lod)
    axis = ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if upright else ((0, 0, 1), (0, 1, 0), (-1, 0, 0))
    surfs = merge_by_shader([transform(s, (0, 0, 0), axis, (scale, scale, scale)) for s in wheel])
    dst.parent.mkdir(parents=True, exist_ok=True)
    mins, maxs = write_md3(dst, surfs)
    return sum(len(s.tris) for s in surfs), mins, maxs


def show_model(car, paint, dst, lod="body.md3", shader=None, target=None, yaw=0.0, wheel_lod=0,
               wheel_target=None, rim_picture=False):
    """A whole car as one MD3 for a map entity (func_static or func_rotating
    model2): the body with the game's 3D wheels (tyre and rim, wheel3d) on the
    tags, painted from a skin and keeping the car shaders (lit like a car in
    game). shader: one shader for every surface instead (a clay model).
    target: the body at most that many triangles, wheel_target the same for
    each wheel (vertex clustering, md3_lod.py); wheel_lod: which level of
    detail of the tyre and rim models; rim_picture: the light wheel of the
    parked cars instead (tyre and a picture of the rim, parked_wheel). yaw:
    the car turned by that many degrees (a map entity without angles, such
    as func_static)."""
    from md3_lod import reduce_to
    d = PLAYERS / car
    body, tags, _ = read_md3(d / lod)
    if lod != "body.md3":
        tags = read_md3(d / "body.md3")[1]
    skin = read_skin(d / f"{paint}.skin")
    _, _, bounds = read_md3(d / "wheel.md3")
    wheel = parked_wheel(car, bounds, lit=True) if rim_picture else wheel3d(car, bounds, lod=wheel_lod)
    if wheel_target and sum(len(s.tris) for s in wheel) > wheel_target:
        wheel = reduce_to(wheel, wheel_target)[0]
    surfs = [Surface(s.name, skin.get(s.name.lower(), s.shader), s.tris, s.st, s.xyz, s.normals) for s in body]
    if target and sum(len(s.tris) for s in surfs) > target:
        surfs = reduce_to(surfs, target)[0]
    for tag in ("tag_wheelfl", "tag_wheelfr", "tag_wheelrl", "tag_wheelrr"):
        if tag in tags:
            org, axis = tags[tag]
            surfs += [transform(s, org, axis) for s in wheel]
    if shader:
        surfs = [Surface(s.name, shader, s.tris, s.st, s.xyz, s.normals) for s in surfs]
    if yaw:
        surfs = [transform(s, (0, 0, 0), yaw_axis(yaw)) for s in surfs]
    surfs = merge_by_shader(surfs)
    dst.parent.mkdir(parents=True, exist_ok=True)
    mins, maxs = write_md3(dst, surfs)
    return sum(len(s.tris) for s in surfs), mins, maxs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    table = []
    for old in list(OUT.glob("*.md3")) + list(RIM_FACES.glob("*.tga")):
        old.unlink()
    cars = [d.name for d in sorted(PLAYERS.iterdir())
            if d.is_dir() and d.name not in SKIP and (d / "body.md3").exists() and (d / "wheel.md3").exists()]
    built = []
    for k, car in enumerate(cars):
        built += build(car, k)
    # the detailed new cars: reduced (vertex clustering, md3_lod.py) to the
    # weight of the classic ones; every one of them is drawn again for the
    # sun shadows
    from md3_lod import reduce_to
    built = [(out, (reduce_to(body, LOD_TARGET)[0] if sum(len(s.tris) for s in body) > LOD_TARGET else body) + wheels)
             for out, body, wheels in built]
    rim_paint_shaders()
    n = own_shaders([surfs for _, surfs in built])
    for out, surfs in built:
        surfs = merge_by_shader(surfs)
        mins, maxs = write_md3(out, surfs)
        table.append({"model": f"models/mapobjects/parked/{out.name}", "dz": round(-mins[2], 1),
                      "length": round(maxs[0] - mins[0]), "tris": sum(len(s.tris) for s in surfs)})
    print(f"{n} shaders in {SHADER_FILE.name}")
    for row in table:
        print(json.dumps(row))
    print(f"{len(table)} parked models, {sum(r['tris'] for r in table)} triangles together")


if __name__ == "__main__":
    main()
