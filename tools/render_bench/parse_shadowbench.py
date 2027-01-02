#!/usr/bin/env python3
"""Frame times from a shadowbench run (make_shadowbench.py) in qconsole.log.

    python3 tools/render_bench/parse_shadowbench.py path/to/qconsole.log [--json out.json]

For every map, spot and test: the frames measured, the mean frame time in ms
(com_speeds "all": the work of a frame, without the wait of com_maxfps), the
95th percentile and the frames per second, plus how many ms each switched
off system saved against "all" at the same spot. In a headlight run
(shadowbench_hl.cfg) "hlon" is the reference: "hloff" then shows what the
headlights cost, "hlon_noshadow" what their shadows cost.
"""
import argparse
import json
import re
import statistics
from pathlib import Path


def parse(text):
    runs, cur, times = [], None, []
    for line in text.splitlines():
        line = line.strip()
        m = re.search(r"SB_BEGIN (\S+) (\d+) (\S+)", line)
        if m:
            cur, times = (m.group(1), int(m.group(2)), m.group(3)), []
            continue
        if "SB_END" in line and cur:
            if times:
                times.sort()
                runs.append({"map": cur[0], "spot": cur[1], "test": cur[2], "frames": len(times),
                             "ms": round(statistics.mean(times), 2),
                             "p95": times[min(len(times) - 1, int(len(times) * 0.95))],
                             "fps": round(1000.0 / max(statistics.mean(times), 0.01), 1)})
            cur = None
            continue
        if cur:
            m = re.search(r"frame:\d+ all:\s*(\d+)", line)
            if m:
                times.append(int(m.group(1)))
    return runs


def parse_gpu(text):
    """GPU times of a --gpu run: (map, spot, "shadows 0.10, ..., total 8.00", triangles).

    triangles is the "GPU k triangles per frame" line that follows (newer
    builds), or None."""
    out, cur = [], None
    for line in text.splitlines():
        m = re.search(r"SB_GPU (\S+) (\d+)", line)
        if m:
            cur = (m.group(1), int(m.group(2)))
            continue
        m = re.search(r"GPU ms per frame: (.*)", line)
        if m and cur:
            out.append([cur[0], cur[1], m.group(1).strip(), None])
            cur = None
            continue
        m = re.search(r"GPU k triangles per frame: (.*)", line)
        if m and out and out[-1][3] is None:
            out[-1][3] = m.group(1).strip()
    return [tuple(o) for o in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--json")
    args = ap.parse_args()
    runs = parse(Path(args.log).read_text(errors="ignore"))
    base = {(r["map"], r["spot"]): r["ms"] for r in runs if r["test"] == "hlon"}
    base.update({(r["map"], r["spot"]): r["ms"] for r in runs if r["test"] == "all"})
    print(f"{'map':16} {'spot':>4} {'test':13} {'frames':>6} {'ms':>7} {'p95':>5} {'fps':>7} {'saves ms':>9}")
    for r in runs:
        b = base.get((r["map"], r["spot"]))
        r["saves_ms"] = round(b - r["ms"], 2) if b is not None and r["test"] not in ("all", "hlon") else None
        saves = "" if r["saves_ms"] is None else f"{r['saves_ms']:9.2f}"
        print(f"{r['map']:16} {r['spot']:>4} {r['test']:13} {r['frames']:>6} {r['ms']:7.2f} {r['p95']:>5} "
              f"{r['fps']:7.1f} {saves}")
    gpu = parse_gpu(Path(args.log).read_text(errors="ignore"))
    if gpu:
        print("\nGPU ms per frame (graphics card only):")
        for m, spot, parts, tris in gpu:
            print(f"{m:16} {spot:>4}  {parts}")
            if tris:
                print(f"{'':16} {'':>4}  k triangles: {tris}")
    if args.json:
        Path(args.json).write_text(json.dumps(runs, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
