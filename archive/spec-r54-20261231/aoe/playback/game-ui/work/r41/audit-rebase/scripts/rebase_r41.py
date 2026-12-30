#!/usr/bin/env python3
"""rebase_r41.py — R40 台账（被测 0e12652b）→ R41 基线（被测 dc5121da）。
输入：work/r40/audit-rebase/tracks/*.tsv（原件）；本目录 results/*.line-map.json。
只写 work/r41/audit-rebase/tracks/*.tsv；public/ 只读。幂等（每次从 R40 原件重算）。
"""
import json, os, re

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
R40 = os.path.normpath(os.path.join(AUDIT, "..", "..", "r40", "audit-rebase", "tracks"))
TR = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
MAPS = {}
for ref, fn in [
    ("public/app.js", "app.js.line-map.json"),
    ("public/index.html", "index.html.line-map.json"),
    ("public/app.css", "app.css.line-map.json"),
    ("public/audio-voice.js", "audio-voice.js.line-map.json"),
    ("public/audio-game-music.js", "audio-game-music.js.line-map.json"),
    ("public/mainmenu/options/options.js", "mainmenu_options_options.js.line-map.json"),
]:
    MAPS[ref] = json.load(open(os.path.join(AUDIT, "results", fn)))

REF = re.compile(r"(public/(?:app\.js|index\.html|app\.css|audio-voice\.js|audio-game-music\.js|mainmenu/options/options\.js)):(\d+)(?:\s*[-–~]\s*(\d+))?")
WARN = []

# 人工指定新行段（依据：R41 public 实读）
OVR = {}
# 状态与文字改判（R41）
E = {}

def remap_one(m):
    f, a, b = m.group(1), int(m.group(2)), m.group(3)
    mp = MAPS[f]
    def mm(x): return mp.get(str(x))
    ma = mm(a); mb = mm(int(b)) if b else ma
    if ma and (mb if b else True) and (not b or mb >= ma):
        return f"{f}:{ma}" if not b else f"{f}:{ma}-{mb}"
    cand = [mp[str(x)] for x in range(max(1, a - 3), (int(b) if b else a) + 4) if str(x) in mp]
    if cand:
        lo, hi = min(cand), max(cand)
        return f"{f}:{lo}" if lo == hi else f"{f}:{lo}-{hi}"
    WARN.append((m.group(0), "unmapped"))
    return m.group(0)

def remap(s):
    return REF.sub(remap_one, s or "")

def main():
    for fn in TR:
        src = open(os.path.join(R40, fn), encoding="utf-8").read().split("\n")
        out = []
        for i, line in enumerate(src):
            if i == 0 or not line.strip():
                out.append(line); continue
            c = line.split("\t")
            rid = c[0]
            for k in (3, 4, 5, 6):
                c[k] = remap(c[k])
            if rid in OVR:
                c[3] = OVR[rid]
            e = E.get(rid, {})
            for j, k in [(3, "impl"), (4, "evidence"), (5, "gap"), (6, "note")]:
                if k in e: c[j] = e[k]
            if "status" in e: c[2] = e["status"]
            out.append("\t".join(c))
        dst = os.path.join(AUDIT, "tracks", fn)
        open(dst, "w", encoding="utf-8").write("\n".join(out))
        print("wrote", os.path.basename(dst), len(out) - 1)
    print("warnings:", len(WARN))
    for w in sorted(set(WARN)): print(" W", w)

if __name__ == "__main__":
    main()
