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
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAYERS = ROOT / "baseq3r" / "models" / "players"
OUT = ROOT / "baseq3r" / "models" / "mapobjects" / "parked"
SKIP = {"raptor", "sidepipe", "heads", "plates", "wheels"}   # raptor and sidepipe have hand made map models
PAINTS = ("red", "blue", "white", "black", "yellow", "green", "orange", "silver", "highway", "sheriff", "desert")
PLAIN_WHEEL = PLAYERS / "sidepipe" / "wheel.md3"
HEAVY = 6000          # body triangles: such a car gets one paint only
LOD_TARGET = 1100     # triangles at most per parked model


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


def build(car, k):
    d = PLAYERS / car
    body_path = d / "body_2.md3" if (d / "body_2.md3").exists() else d / "body.md3"
    body, _, _ = read_md3(body_path)
    _, tags, _ = read_md3(d / "body.md3")         # the LODs may lack the tags
    wheel, _, (wmin, wmax) = read_md3(d / "wheel.md3")
    scale, centre = (1, 1, 1), (0, 0, 0)
    if sum(len(s.tris) for s in wheel) > 300:
        plain, _, (pmin, pmax) = read_md3(PLAIN_WHEEL)
        size = [wmax[i] - wmin[i] for i in range(3)]
        psize = [pmax[i] - pmin[i] for i in range(3)]
        scale = tuple(size[i] / psize[i] if psize[i] > 0.1 else 1.0 for i in range(3))
        pc = [(pmax[i] + pmin[i]) / 2 for i in range(3)]
        wc = [(wmax[i] + wmin[i]) / 2 for i in range(3)]
        # scale the plain wheel about its centre onto the car wheel's centre
        centre = tuple(pc[i] - wc[i] / scale[i] for i in range(3))
        wheel = plain
    if any(not s.shader for s in wheel):          # painted by the skin in game: take the plain wheel's
        plain = {s.name: s.shader for s in read_md3(PLAIN_WHEEL)[0]}
        wheel = [Surface(s.name, s.shader or plain.get(s.name, "models/players/wheels/tread.tga"),
                         s.tris, s.st, s.xyz, s.normals) for s in wheel]
    wheels = []
    for tag in ("tag_wheelfl", "tag_wheelfr", "tag_wheelrl", "tag_wheelrr"):
        if tag in tags:
            org, axis = tags[tag]
            wheels += [transform(s, org, axis, scale, centre) for s in wheel]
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
        made.append((out, surfs + wcopy))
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
                names[src] = new
                glass = any(w in base.lower() for w in ("glass", "wind", "window"))
                tint = None
                if not img:                    # no picture (reflection, soot, arch liner): a plain colour
                    img = "textures/q3r_layout/white.jpg"
                    tint = "0.62 0.64 0.66" if "mirror" in base or "chrome" in base else "0.07 0.07 0.07"
                out += [new, "{", f"\tqer_editorimage {img}", "\tsurfaceparm nonsolid"]
                if tint:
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


def yaw_axis(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return ((c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0))


def wheel_model(car, dst, scale=1.0, upright=True):
    """A single wheel of the car as its own MD3 (car shaders, lit like a car).
    upright: axle along x as on the car; otherwise lying flat (axle up)."""
    d = PLAYERS / car
    wheel, _, _ = read_md3(d / "wheel.md3")
    axis = ((1, 0, 0), (0, 1, 0), (0, 0, 1)) if upright else ((0, 0, 1), (0, 1, 0), (-1, 0, 0))
    surfs = [transform(s, (0, 0, 0), axis, (scale, scale, scale)) for s in wheel]
    dst.parent.mkdir(parents=True, exist_ok=True)
    mins, maxs = write_md3(dst, surfs)
    return sum(len(s.tris) for s in surfs), mins, maxs


def show_model(car, paint, dst, lod="body.md3", shader=None, target=None, yaw=0.0):
    """A whole car as one MD3 for a map entity (func_rotating model2): the
    body in full detail with its own wheels, painted from a skin and keeping
    the car shaders (lit like a car in game). shader: one shader for every
    surface instead (a clay model). target: at most that many triangles
    (vertex clustering, md3_lod.py). yaw: the car turned by that many degrees
    (a map entity without angles, such as func_static)."""
    d = PLAYERS / car
    body, tags, _ = read_md3(d / lod)
    if lod != "body.md3":
        tags = read_md3(d / "body.md3")[1]
    skin = read_skin(d / f"{paint}.skin")
    wheel, _, _ = read_md3(d / "wheel.md3")
    if any(not s.shader for s in wheel):
        plain = {s.name: s.shader for s in read_md3(PLAIN_WHEEL)[0]}
        wheel = [Surface(s.name, s.shader or plain.get(s.name, "models/players/wheels/tread.tga"),
                         s.tris, s.st, s.xyz, s.normals) for s in wheel]
    surfs = [Surface(s.name, skin.get(s.name.lower(), s.shader), s.tris, s.st, s.xyz, s.normals) for s in body]
    for tag in ("tag_wheelfl", "tag_wheelfr", "tag_wheelrl", "tag_wheelrr"):
        if tag in tags:
            org, axis = tags[tag]
            surfs += [transform(s, org, axis) for s in wheel]
    if shader:
        surfs = [Surface(s.name, shader, s.tris, s.st, s.xyz, s.normals) for s in surfs]
    if target:
        from md3_lod import reduce_to
        surfs = reduce_to(surfs, target)[0]
    if yaw:
        surfs = [transform(s, (0, 0, 0), yaw_axis(yaw)) for s in surfs]
    dst.parent.mkdir(parents=True, exist_ok=True)
    mins, maxs = write_md3(dst, surfs)
    return sum(len(s.tris) for s in surfs), mins, maxs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    table = []
    for old in OUT.glob("*.md3"):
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
    built = [(out, reduce_to(surfs, LOD_TARGET)[0] if sum(len(s.tris) for s in surfs) > LOD_TARGET else surfs)
             for out, surfs in built]
    n = own_shaders([surfs for _, surfs in built])
    for out, surfs in built:
        mins, maxs = write_md3(out, surfs)
        table.append({"model": f"models/mapobjects/parked/{out.name}", "dz": round(-mins[2], 1),
                      "length": round(maxs[0] - mins[0]), "tris": sum(len(s.tris) for s in surfs)})
    print(f"{n} shaders in {SHADER_FILE.name}")
    for row in table:
        print(json.dumps(row))
    print(f"{len(table)} parked models, {sum(r['tris'] for r in table)} triangles together")


if __name__ == "__main__":
    main()
