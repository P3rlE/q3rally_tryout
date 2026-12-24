#!/usr/bin/env python3
"""Generate the Hot Potato bomb model, its textures and its two sounds.

    python3 tools/hotpotato/make_hotpotato_assets.py [--out baseq3r]

  models/hotpotato/bomb.md3     the cartoon bomb cgame floats over the carrier
      (cg_hotpotato.c): bomb_body (black iron ball with a riveted band),
      bomb_cap (the brass neck) and bomb_fuse (a short rope bending to +x;
      its tip at about (5, 0, 13.5), where cgame puts the spark). Radius 9,
      the origin at the centre of the ball.
  models/hotpotato/bomb_body.tga, bomb_cap.tga, bomb_fuse.tga
  sound/feedback/potato_tick.wav  the fuse ticking
  sound/feedback/potato_alarm.wav you have the bomb

Shaders: scripts/q3r_hotpotato.shader. Reuses the mesh and file helpers of
tools/koth/make_koth_models.py. Needs numpy.
"""
import argparse
import math
import os
import struct
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "koth"))
import make_koth_models as k  # noqa: E402

BODY, CAP, FUSE = "models/hotpotato/bomb_body", "models/hotpotato/bomb_cap", "models/hotpotato/bomb_fuse"
RATE = 22050


def bomb():
    mesh = k.Mesh()
    k.sphere(mesh, BODY, (0, 0, 0), 9.0, segs=20, rings=14)
    # brass neck on top of the ball
    k.lathe_pts(mesh, CAP, [(3.6, 7.6), (3.9, 8.4), (3.9, 10.2), (3.4, 10.8), (0.01, 10.9)], 14)
    # the rope: up out of the neck, bending over to +x
    path = [(0.0, 0.0, 10.4), (0.2, 0.0, 11.6), (0.9, 0.0, 12.7), (2.1, 0.0, 13.4), (3.6, 0.0, 13.7),
            (5.0, 0.0, 13.5)]
    k.box_sweep(mesh, FUSE, path, (0, 1, 0), 0.55, 0.55, v_scale=1 / 6)
    return mesh


def textures(out):
    mdir = os.path.join(out, "models", "hotpotato")
    os.makedirs(mdir, exist_ok=True)
    s = 128
    n = k.noise(s, 4, 7)
    v = np.linspace(0, 1, s)[:, None] * np.ones((1, s))      # v: 0 at the top of the ball
    u = np.ones((s, 1)) * np.linspace(0, 1, s)[None, :]
    # black iron, a little worn
    base = 26 + 18 * n
    img = np.stack([base, base, base * 1.05], -1)
    # a riveted band round the middle
    band = np.abs(v - 0.5) < 0.045
    img[band] = (img[band] * 0.6 + np.array([70, 68, 66]) * 0.4)
    rivet = band & ( ( ( u * 16 ) % 1.0 - 0.5 ) ** 2 * 4 + ( ( v - 0.5 ) / 0.045 ) ** 2 < 0.35 )
    img[rivet] = np.array([120, 116, 110])
    k.write_tga(os.path.join(mdir, "bomb_body.tga"), np.clip(img, 0, 255).astype(np.uint8))
    # brass
    cap = np.stack([150 + 50 * n, 112 + 40 * n, 48 + 20 * n], -1)
    k.write_tga(os.path.join(mdir, "bomb_cap.tga"), np.clip(cap, 0, 255).astype(np.uint8))
    # rope: twisted stripes, singed towards the tip (v grows along the rope)
    twist = 0.5 + 0.5 * np.sin((u * 2 + v * 6) * 2 * math.pi)
    rope = np.stack([120 + 50 * twist, 86 + 36 * twist, 46 + 20 * twist], -1) * (1 - 0.6 * np.clip(v * 1.4 - 0.4, 0, 1))[..., None]
    k.write_tga(os.path.join(mdir, "bomb_fuse.tga"), np.clip(rope, 0, 255).astype(np.uint8))


def write_wav(path, samples):
    data = (np.clip(samples, -1, 1) * 32000).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)


def sounds(out):
    sdir = os.path.join(out, "sound", "feedback")
    os.makedirs(sdir, exist_ok=True)
    # tick: a dry click, a mechanical clock more than a beep
    t = np.arange(int(RATE * 0.05)) / RATE
    tick = (np.sin(2 * math.pi * 2400 * t) * 0.6 + np.sin(2 * math.pi * 3700 * t) * 0.3) * np.exp(-t * 140)
    tick[:20] *= np.linspace(0, 1, 20)
    write_wav(os.path.join(sdir, "potato_tick.wav"), tick * 0.8)
    # alarm: three quick rising two-tone beeps
    parts = []
    for i in range(3):
        d = 0.11
        t = np.arange(int(RATE * d)) / RATE
        f = 880 + 520 * (t / d)
        tone = np.sign(np.sin(2 * math.pi * np.cumsum(f) / RATE)) * 0.35 + np.sin(2 * math.pi * np.cumsum(f) / RATE) * 0.4
        env = np.minimum(1, np.minimum(t / 0.005, (d - t) / 0.02))
        parts += [tone * env, np.zeros(int(RATE * 0.04))]
    write_wav(os.path.join(sdir, "potato_alarm.wav"), np.concatenate(parts) * 0.8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "baseq3r"))
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "models", "hotpotato"), exist_ok=True)
    info = k.write_md3(os.path.join(a.out, "models", "hotpotato", "bomb.md3"), "models/hotpotato/bomb.md3", bomb())
    print("bomb.md3: %d surfaces, %d verts, %d tris" % info[:3])
    textures(a.out)
    sounds(a.out)


if __name__ == "__main__":
    main()
