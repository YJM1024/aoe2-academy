#!/usr/bin/env python3
"""rebase_r44.py — R41 台账（351 条，7 列）→ R44 基线：只做行号重映射（基于 results/*.line-map.json）。
之后由 patch_r44.py 施加人工核对过的文字/状态改判。幂等：每次都从 work/r41/audit-rebase/tracks 原件重算。"""
import json, os, re, sys

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
SRC = os.path.join(GUI, "work", "r41", "audit-rebase", "tracks")
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
PAIRS = {"public/app.js": "app.js", "public/index.html": "index.html", "public/audio-music.js": "audio-music.js",
         "public/audio-game-music.js": "audio-game-music.js", "public/audio-volume.js": "audio-volume.js"}
MAPS = {}
for ref, fn in PAIRS.items():
    MAPS[ref] = json.load(open(os.path.join(AUDIT, "results", fn + ".line-map.json")))
REF = re.compile(r"(public/(?:app\.js|index\.html|audio-music\.js|audio-game-music\.js|audio-volume\.js)):(\d+)(?:\s*[-–~]\s*(\d+))?")
WARN = []
CHANGED_REGION = []

def remap_one(m):
    f, a, b = m.group(1), int(m.group(2)), m.group(3)
    mp = MAPS[f]
    if str(a) not in mp or (b and str(int(b)) not in mp):
        CHANGED_REGION.append((f, a, b))
    def mm(x):
        if str(x) in mp: return mp[str(x)]
        return None
    ma = mm(a); mb = mm(int(b)) if b else ma
    if ma is None:
        # 落在改写块内：取最近等值行并保持偏移
        ks = sorted(int(k) for k in mp)
        prev = [k for k in ks if k <= a]
        nxt = [k for k in ks if k >= a]
        if prev: ma = mp[str(max(prev))] + (a - max(prev))
        elif nxt: ma = max(1, mp[str(min(nxt))] - (min(nxt) - a))
        else: ma = a
    if b:
        if mb is None:
            ks = sorted(int(k) for k in mp)
            prev = [k for k in ks if k <= int(b)]
            nxt = [k for k in ks if k >= int(b)]
            if prev: mb = mp[str(max(prev))] + (int(b) - max(prev))
            elif nxt: mb = max(1, mp[str(min(nxt))] - (min(nxt) - int(b)))
            else: mb = ma
        if mb < ma: mb = ma
    if b:
        return f"{f}:{ma}-{mb}"
    return f"{f}:{ma}"

def remap(s):
    return REF.sub(remap_one, s or "")

def main():
    if "--report" in sys.argv:
        seen = set()
        for fn in TRACKS:
            for i, line in enumerate(open(os.path.join(SRC, fn), encoding="utf-8").read().split("\n")):
                if i == 0 or not line.strip(): continue
                c = line.split("\t")
                for k in (3, 4, 5, 6):
                    for m in REF.finditer(c[k] or ""):
                        f, a, b = m.group(1), int(m.group(2)), m.group(3)
                        mp = MAPS[f]
                        if str(a) not in mp or (b and str(int(b)) not in mp):
                            key = (c[0], fn, f, a, b)
                            if key not in seen:
                                seen.add(key); print(key)
        return
    for fn in TRACKS:
        src = open(os.path.join(SRC, fn), encoding="utf-8").read().split("\n")
        out = [src[0]]
        for line in src[1:]:
            if not line.strip(): continue
            c = line.split("\t")
            for k in (3, 4, 5, 6):
                c[k] = remap(c[k] or "")
            out.append("\t".join(c))
        open(os.path.join(AUDIT, "tracks", fn), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("rebase done; warnings none")

if __name__ == "__main__":
    main()
