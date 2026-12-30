#!/usr/bin/env python3
"""Summarize W1-FOG-FAST N=5 matrix from results/perf/<arm>-<i>.json. stdlib only."""
import json, statistics as st, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arms = sys.argv[1:] or ["off", "fastlive", "oldlive"]
rows = {}
for arm in arms:
    runs = []
    i = 1
    while True:
        p = os.path.join(ROOT, "results", "perf", f"{arm}-{i}.json")
        if not os.path.exists(p): break
        runs.append(json.load(open(p))); i += 1
    rows[arm] = runs

def med(v): return st.median(v) if v else float("nan")
def mean(v): return st.mean(v) if v else float("nan")
def fmt(v, n=2): return ("{:.%df}" % n).format(v)
def line(label, vals, n=2):
    print(f"{label:34s} " + "  ".join(fmt(x, n).rjust(9) for x in vals) + f"   min={fmt(min(vals),n)} max={fmt(max(vals),n)}")

print("arm       n  " + "  ".join(f"run{i}".rjust(24) for i in range(1,6)))
for arm, runs in rows.items():
    print(f"{arm:9s} {len(runs)}  " + "  ".join((r["label"] + " " + r["generated_at"][11:19]).rjust(24) for r in runs))

metrics = [
    ("true draw ms/draw (renderTotal/True)", lambda r: r["render"]["trueDrawMsPerDraw"], 2),
    ("legacy draw ms/draw (excl minimap)", lambda r: r["render"]["legacyRenderMsPerDraw"], 2),
    ("minimap ms/draw", lambda r: r["render"]["minimapMsPerDraw"], 2),
    ("draws (renders delta)", lambda r: r["interp"]["playingDraws"], 0),
    ("active draws", lambda r: r["interp"]["activeDraws"], 0),
    ("active paint rate", lambda r: r["interp"]["activePaintRate"], 3),
    ("draws / 6s (draw rate)", lambda r: r["render"]["drawCountInWindow"] / (r.get("windowMs", 6000) / 1000.0), 2),
    ("rAF active rate", lambda r: r["raf"]["activeRafRate"], 3),
    ("rAF interval p50 ms", lambda r: r["raf"]["intervalsMs"]["p50"], 1),
    ("rAF interval p90 ms", lambda r: r["raf"]["intervalsMs"]["p90"], 1),
    ("rAF interval mean ms", lambda r: r["raf"]["intervalsMs"]["mean"], 1),
    ("frame advance (1200->)", lambda r: r["liveness"]["frameAdvance"], 0),
    ("tint calls", lambda r: r["tintWindow"]["calls"], 0),
    ("fog applies", lambda r: (r.get("fogAfter") or {}).get("applies", 0), 0),
    ("fog lastApplyMs", lambda r: (r.get("fogAfter") or {}).get("lastApplyMs", 0), 2),
    ("fog fastLayersBuilt", lambda r: (r.get("fogAfter") or {}).get("fastLayersBuilt", 0), 0),
    ("fog lastFastBuildMs", lambda r: (r.get("fogAfter") or {}).get("lastFastBuildMs", 0), 2),
    ("fog fastBuildMsTotal", lambda r: (r.get("fogAfter") or {}).get("fastBuildMsTotal", 0), 2),
]
for name, fn, nd in metrics:
    print()
    print("== " + name)
    for arm, runs in rows.items():
        vals = [fn(r) for r in runs]
        print(f"  {arm:9s} " + " ".join(fmt(v, nd).rjust(8) for v in vals) + f" | median={fmt(med(vals), nd)} mean={fmt(mean(vals), nd)} min={fmt(min(vals), nd)} max={fmt(max(vals), nd)}")

print("\n== fogAfter keys sample:", sorted((rows[arms[0]][0].get("fogAfter") or {}).keys()))
print("== errors:", {a: [r.get("consoleErrors") for r in rs if r.get("consoleErrors")] for a, rs in rows.items()})
print("== loadavg:", {a: [ [round(x,2) for x in r["loadavgAtStart"][:3]] for r in rs] for a, rs in rows.items()})
