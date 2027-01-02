#!/usr/bin/env python3
"""Write baseq3r/shadowbench.cfg: a frame time benchmark of the light and
shadow systems for the player's own PC.

In the game console: exec shadowbench

The config loads each test map (devmap, cheats for setviewpos), puts the car
on fixed spots and measures 300 frames per spot with com_speeds 1, first
with the player's settings, then with one system switched off at a time
(lamp shadows, headlight shadows, blob shadow, car reflections; sun shadows
and SSAO need a vid_restart and come last per map). Every measurement is
framed by "SB_BEGIN <map> <spot> <test>" and "SB_END" lines in
qconsole.log (logfile 2). At the end the player's settings are restored.

    python3 tools/render_bench/make_shadowbench.py [--config q3config.cfg]

--config: the player's q3config.cfg, whose values are restored at the end
and stand for "all on" (without it: the defaults of the game).
Evaluate with parse_shadowbench.py.

--headlights writes shadowbench_hl.cfg instead: the headlights are switched
on with the "headlights" command (a toggle, so the car must start with the
lights off, as it does after a fresh map load), measured as "hloff", "hlon"
and "hlon_noshadow", and switched off again before the next map.

--bots writes shadowbench_bots.cfg instead: how the costs grow with the
number of cars. Each map is loaded once per bot count (0, 3, 7), the bots
stand still on the start grid (bot_pause 1) and the player's car is put
behind them. The bots' headlights are switched with bot_headlights 1/2
(needs a qagame with that cvar); the measurements are "hloff", "hlon" and
"hlon_noshadow", with the bot count as the spot number. The player's own
headlights stay off.

--reflect writes shadowbench_reflect.cfg instead: the car reflection at the
spots of the main run, "all" with the player's settings, "oldreflect" as it
was before r_carReflectionRate and r_carReflectionMinSize (both 0), and
"noreflect" without it.

--reflect-tune writes shadowbench_rtune.cfg instead: candidates for the
defaults of the car reflection at five spots (the slow ones first), each
against the current defaults ("all") and no reflection ("noreflect").

--lod writes shadowbench_lod.cfg instead: 7 bots with their headlights on
stand on the start grid of Night City and 25 Years (sun), measured with
the shadow map LOD of the main view ("all", r_shadowLod 1), as before
("oldlod", r_shadowLod 0) and one or two steps coarser ("bias1", "bias2"),
each twice (spot 0 and 1) to show the noise.

--gpu writes shadowbench_gpu.cfg instead: where the frame time of the
generated maps goes, at one spot each (the spawn point, in 25 Years also the
city), one car: "all" with the player's settings, "noworld" (r_drawworld 0),
"noents" (r_drawentities 0), "lod2" (r_lodbias 2), "nopost" (r_postProcess 0),
"nohaze" (r_haze 0), "noviews" (no rear view and minimap), "allsizes"
(r_smallViewMinSize 0, r_waterReflectMinSize 0: the small surfaces back in
the rear view, minimap and water reflection), "everyframe" (r_rearViewRate 0,
r_minimapRate 0: rear view and minimap drawn in every frame) and, after a
vid_restart, "halfres" at 960 x 540 (if
that saves much, the pixels cost; if not, the geometry or the CPU). After
"all" the GPU timers ("gputimer start/stop", needs an exe and renderer with
that command) measure what the graphics card itself spends per frame, framed
by "SB_GPU <map> <spot>": if that is much less than the frame time, the CPU
(the driver calls of the renderer) is the limit. Newer builds add the
triangles each part drew ("GPU k triangles per frame").
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# map, gametype, spots "x y z yaw" (the car is put there)
SCENES = [
    ("q3r_p25reveal", 6, ["-1900 2300 30 0", "-250 -600 40 60"]),            # garage, stage: lamps indoors
    ("q3r_25years", 0, ["-10700 -3480 400 0", "-2032 -11339 380 329"]),       # city: sun and lamps; start
    ("q3r_nightcity", 0, ["-144 -1104 30 90", "-144 -800 30 90"]),            # night: headlights
    ("q3r_floodlight", 0, ["5350 5650 310 225", "4900 5200 310 225"]),        # floodlights: many lamps
]

# cvar: value for "all on" when no config is given (the game's defaults)
DEFAULTS = {
    "r_sunShadows": "1", "r_lampShadows": "2", "r_headlights": "1", "r_headlightShadows": "2",
    "cg_shadows": "1", "r_carReflections": "1", "r_ssao": "1", "com_maxfps": "125", "logfile": "0",
    "cg_draw2D": "1", "g_rallyIntroEnabled": "1", "r_carReflectionRate": "20", "r_carReflectionMinSize": "2",
    "r_carReflectionDistance": "4000", "r_shadowLod": "1", "r_shadowLodBias": "0",
    "r_lodbias": "0", "r_postProcess": "1", "r_haze": "1",
    "r_mode": "-2", "r_customwidth": "1280", "r_customheight": "720",
    "cg_drawRearView": "1", "cg_drawMMap": "1", "r_smallViewMinSize": "4", "r_waterReflectMinSize": "2",
    "r_rearViewRate": "40", "r_minimapRate": "20",
}
# tests without a vid_restart: name, cvar, value
QUICK = [("nolamp", "r_lampShadows", "0"), ("nohlshadow", "r_headlightShadows", "0"),
         ("noblob", "cg_shadows", "0"), ("noreflect", "r_carReflections", "0")]
# tests with a vid_restart (latched cvars)
LATCHED = [("nosun", "r_sunShadows", "0"), ("nossao", "r_ssao", "0")]
WARM, FRAMES = 150, 300
# headlight scenes: the night maps plus a day map with world-tiled floors (P25 hall)
HL_SCENES = [SCENES[2], SCENES[3], ("q3r_p25reveal", 6, ["-250 -600 40 60"]), ("q3r_25years", 0, [SCENES[1][2][1]])]


def player_values(path):
    vals = dict(DEFAULTS)
    if path:
        for line in Path(path).read_text(errors="ignore").splitlines():
            m = re.match(r'\s*seta?\s+(\S+)\s+"([^"]*)"', line)
            if m and m.group(1) in vals:
                vals[m.group(1)] = m.group(2)
    return vals


def measure(out, m, k, spot, test, warm=WARM, frames=FRAMES):
    out += [f"setviewpos {spot}", f"wait {warm}", f'echo "SB_BEGIN {m} {k} {test}"', "com_speeds 1",
            f"wait {frames}", "com_speeds 0", 'echo "SB_END"']


def build(vals):
    out = ["// Written by tools/render_bench/make_shadowbench.py: light and shadow frame times.",
           "// exec shadowbench (takes about 15 minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0"]
    for m, gt, spots in SCENES:
        out += [f'echo "SB_MAP {m}"', f"g_gametype {gt}", f"devmap {m}", "wait 300"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "all")
            for name, cvar, value in QUICK:
                out.append(f"{cvar} {value}")
                measure(out, m, k, spot, name)
                out.append(f"{cvar} {vals[cvar]}")
        for name, cvar, value in LATCHED:
            out += [f"{cvar} {value}", "vid_restart", "wait 200"]
            for k, spot in enumerate(spots):
                measure(out, m, k, spot, name)
            out += [f"{cvar} {vals[cvar]}", "vid_restart", "wait 200"]
    out += [f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


# bot scenes: map, camera behind the start grid "x y z yaw"
BOT_SCENES = [
    ("q3r_nightcity", "-64 -2400 130 90"),
    ("q3r_floodlight", "-500 -3800 420 0"),
    ("q3r_25years", "-2250 -10300 560 280"),
]
BOT_COUNTS = [0, 3, 7]
BOT_NAMES = ["Chloe", "Janine", "Jennifer", "Samuel", "Jim", "Bobby", "Sam"]


def build_bots(vals):
    hs = vals["r_headlightShadows"] if vals["r_headlightShadows"] != "0" else "2"
    out = ["// Written by tools/render_bench/make_shadowbench.py --bots: frame times with more cars.",
           "// exec shadowbench_bots (a few minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0", "bot_enable 1",
           "r_headlights 1", f"r_headlightShadows {hs}"]
    for m, cam in BOT_SCENES:
        for n in BOT_COUNTS:
            # bots stay connected across a map change, so kick them first
            # bot_pause stops the botlib frame, and with it the AAS setup of a new map:
            # switch it on only after the map is loaded
            out += [f'echo "SB_MAP {m} bots {n}"', "kick allbots", "bot_pause 0", "g_gametype 0",
                    "set bot_headlights 2", f"devmap {m}", "wait 300", "bot_pause 1"]
            out += [f"addbot {name} 3" for name in BOT_NAMES[:n]]
            out.append("wait 200")
            measure(out, m, n, cam, "hloff")
            if n:
                out.append("bot_headlights 1")
                measure(out, m, n, cam, "hlon")
                out.append("r_headlightShadows 0")
                measure(out, m, n, cam, "hlon_noshadow")
                out += [f"r_headlightShadows {hs}", "bot_headlights 2"]
    out += ["bot_pause 0", "bot_headlights 0",
            f"r_headlights {vals['r_headlights']}", f"r_headlightShadows {vals['r_headlightShadows']}",
            f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


def build_reflect(vals):
    out = ["// Written by tools/render_bench/make_shadowbench.py --reflect: car reflection frame times.",
           "// exec shadowbench_reflect (a few minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0"]
    for m, gt, spots in SCENES:
        out += [f'echo "SB_MAP {m}"', f"g_gametype {gt}", f"devmap {m}", "wait 300"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "all")
            out += ["set r_carReflectionRate 0", "set r_carReflectionMinSize 0"]
            measure(out, m, k, spot, "oldreflect")
            out += [f"r_carReflectionRate {vals['r_carReflectionRate']}",
                    f"r_carReflectionMinSize {vals['r_carReflectionMinSize']}", "r_carReflections 0"]
            measure(out, m, k, spot, "noreflect")
            out.append(f"r_carReflections {vals['r_carReflections']}")
    out += [f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


# test name -> cvars to set for it (reset to the player's values afterwards)
RTUNE_TESTS = [
    ("rate10", {"r_carReflectionRate": "10"}),
    ("dist2000", {"r_carReflectionDistance": "2000"}),
    ("minsize4", {"r_carReflectionMinSize": "4"}),
    ("combo", {"r_carReflectionRate": "10", "r_carReflectionDistance": "2000", "r_carReflectionMinSize": "4"}),
]
RTUNE_SCENES = [("q3r_25years", 0, SCENES[1][2]), ("q3r_floodlight", 0, SCENES[3][2]),
                ("q3r_p25reveal", 6, SCENES[0][2][:1])]


def build_reflect_tune(vals):
    out = ["// Written by tools/render_bench/make_shadowbench.py --reflect-tune: car reflection settings.",
           "// exec shadowbench_rtune (about 5 minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0"]
    for m, gt, spots in RTUNE_SCENES:
        out += [f'echo "SB_MAP {m}"', f"g_gametype {gt}", f"devmap {m}", "wait 300"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "all")
            for name, cvars in RTUNE_TESTS:
                out += [f"set {c} {v}" for c, v in cvars.items()]
                measure(out, m, k, spot, name)
                out += [f"{c} {vals[c]}" for c in cvars]
            out.append("r_carReflections 0")
            measure(out, m, k, spot, "noreflect")
            out.append(f"r_carReflections {vals['r_carReflections']}")
    out += [f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


LOD_TESTS = [("all", {}), ("oldlod", {"r_shadowLod": "0"}),
             ("bias1", {"r_shadowLodBias": "1"}), ("bias2", {"r_shadowLodBias": "2"})]


def build_lod(vals):
    hs = vals["r_headlightShadows"] if vals["r_headlightShadows"] != "0" else "2"
    out = ["// Written by tools/render_bench/make_shadowbench.py --lod: shadow map LOD with 8 cars.",
           "// exec shadowbench_lod (about 5 minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0", "bot_enable 1",
           "r_headlights 1", f"r_headlightShadows {hs}"]
    for m, cam in BOT_SCENES[::2]:
        out += [f'echo "SB_MAP {m} bots 7"', "kick allbots", "bot_pause 0", "g_gametype 0",
                "set bot_headlights 1", f"devmap {m}", "wait 300", "bot_pause 1"]
        out += [f"addbot {name} 3" for name in BOT_NAMES]
        out += ["wait 200", "bot_headlights 1"]
        for rnd in (0, 1):
            for name, cvars in LOD_TESTS:
                out += [f"set {c} {v}" for c, v in cvars.items()]
                measure(out, m, rnd, cam, name)
                out += [f"{c} {vals[c]}" for c in cvars]
    out += ["kick allbots", "bot_pause 0", "bot_headlights 0",
            f"r_headlights {vals['r_headlights']}", f"r_headlightShadows {vals['r_headlightShadows']}",
            f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


# generated maps (and Night City for comparison): map, gametype, spots "x y z yaw" (spawn points)
GPU_SCENES = [
    ("q3r_nightcity", 0, ["-144 -1104 30 90"]),
    ("q3r_25years", 0, ["-10700 -3480 400 0", "-2032 -11339 380 329"]),
    ("q3r_floodlight", 0, ["5350 5650 310 225"]),
    ("q3r_timberrun", 7, ["-10348 3652 1257 10"]),
    ("q3r_riviera", 7, ["-14056 -1615 949 11"]),
    ("q3r_canyonrush", 7, ["-7099 3471 712 5"]),
    ("q3r_sk1", 0, ["-2836 3390 36 0"]),
    ("q3r_ridgepass", 0, ["-20 -2395 55 0"]),
    ("q3r_crossroads", 20, ["-1472 1504 232 315"]),
    ("q3r_funland", 6, ["0 -2080 48 90"]),
    ("q3r_p25reveal", 6, ["-1500 -1400 48 45"]),
    ("q3r_coolingtower", 23, ["-1950 420 56 0"]),
    ("q3r_rooftop", 23, ["-2200 1000 56 0"]),
    ("q3r_mesaking", 22, ["0 -1850 32 90"]),
    ("q3r_quarry", 22, ["0 2250 55 270"]),
]
# test name -> cvars (reset to the player's values, or the defaults of cheat cvars, afterwards)
GPU_TESTS = [("noworld", {"r_drawworld": "0"}), ("noents", {"r_drawentities": "0"}),
             ("lod2", {"r_lodbias": "2"}), ("nopost", {"r_postProcess": "0"}), ("nohaze", {"r_haze": "0"}),
             ("noviews", {"cg_drawRearView": "0", "cg_drawMMap": "0"}),
             ("allsizes", {"r_smallViewMinSize": "0", "r_waterReflectMinSize": "0"}),
             ("everyframe", {"r_rearViewRate": "0", "r_minimapRate": "0"})]
CHEAT_DEFAULTS = {"r_drawworld": "1", "r_drawentities": "1"}
GPU_WARM, GPU_FRAMES = 100, 200


def build_gpu(vals):
    back = dict(vals, **CHEAT_DEFAULTS)
    out = ["// Written by tools/render_bench/make_shadowbench.py --gpu: where the frame time goes.",
           "// exec shadowbench_gpu (about 20 minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0"]
    for m, gt, spots in GPU_SCENES:
        out += [f'echo "SB_MAP {m}"', f"g_gametype {gt}", f"devmap {m}", "wait 300"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "all", GPU_WARM, GPU_FRAMES)
            out += ["gputimer start", f"wait {GPU_FRAMES}", f'echo "SB_GPU {m} {k}"', "gputimer stop"]
            for name, cvars in GPU_TESTS:
                out += [f"set {c} {v}" for c, v in cvars.items()]
                measure(out, m, k, spot, name, GPU_WARM, GPU_FRAMES)
                out += [f"{c} {back[c]}" for c in cvars]
        out += ["r_mode -1", "r_customwidth 960", "r_customheight 540", "vid_restart", "wait 200"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "halfres", GPU_WARM, GPU_FRAMES)
        out += [f"r_mode {vals['r_mode']}", f"r_customwidth {vals['r_customwidth']}",
                f"r_customheight {vals['r_customheight']}", "vid_restart", "wait 200"]
    out += [f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


def build_headlights(vals):
    out = ["// Written by tools/render_bench/make_shadowbench.py --headlights: headlight frame times.",
           "// exec shadowbench_hl (a few minutes); results in qconsole.log, see parse_shadowbench.py",
           "logfile 2", "com_maxfps 1000", "cg_draw2D 0", "g_rallyIntroEnabled 0",
           "r_headlights 1", f"r_headlightShadows {vals['r_headlightShadows'] if vals['r_headlightShadows'] != '0' else '2'}"]
    hs = out[-1].split()[1]
    for m, gt, spots in HL_SCENES:
        out += [f'echo "SB_MAP {m}"', f"g_gametype {gt}", f"devmap {m}", "wait 300"]
        for k, spot in enumerate(spots):
            measure(out, m, k, spot, "hloff")
            out.append("headlights")
            measure(out, m, k, spot, "hlon")
            out.append("r_headlightShadows 0")
            measure(out, m, k, spot, "hlon_noshadow")
            out += [f"r_headlightShadows {hs}", "headlights"]
    out += [f"r_headlights {vals['r_headlights']}", f"r_headlightShadows {vals['r_headlightShadows']}",
            f"com_maxfps {vals['com_maxfps']}", f"cg_draw2D {vals['cg_draw2D']}", f"logfile {vals['logfile']}",
            f"g_rallyIntroEnabled {vals['g_rallyIntroEnabled']}",
            'echo "SB_DONE"', "disconnect"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", help="the player's q3config.cfg (values restored at the end)")
    ap.add_argument("--headlights", action="store_true", help="write the headlight benchmark instead")
    ap.add_argument("--bots", action="store_true", help="write the benchmark with bots instead")
    ap.add_argument("--reflect", action="store_true", help="write the car reflection benchmark instead")
    ap.add_argument("--reflect-tune", action="store_true", help="write the car reflection settings benchmark instead")
    ap.add_argument("--lod", action="store_true", help="write the shadow map LOD benchmark instead")
    ap.add_argument("--gpu", action="store_true", help="write the frame time breakdown of the generated maps instead")
    ap.add_argument("--maps", help="--gpu only: comma-separated maps to measure (default: all)")
    ap.add_argument("--out")
    args = ap.parse_args()
    kind = ("gpu" if args.gpu else "lod" if args.lod else "rtune" if args.reflect_tune else "reflect" if args.reflect
            else "bots" if args.bots else "hl" if args.headlights else "")
    name = f"shadowbench_{kind}.cfg" if kind else "shadowbench.cfg"
    args.out = args.out or str(ROOT / "baseq3r" / name)
    builder = {"gpu": build_gpu, "lod": build_lod, "rtune": build_reflect_tune, "reflect": build_reflect, "bots": build_bots,
               "hl": build_headlights, "": build}[kind]
    if args.maps:
        wanted = set(args.maps.split(","))
        GPU_SCENES[:] = [scene for scene in GPU_SCENES if scene[0] in wanted]
    lines = builder(player_values(args.config))
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="ascii")
    n = sum(1 for line in lines if line.startswith('echo "SB_BEGIN'))
    print(f"wrote {args.out}: {n} measurements")


if __name__ == "__main__":
    main()
