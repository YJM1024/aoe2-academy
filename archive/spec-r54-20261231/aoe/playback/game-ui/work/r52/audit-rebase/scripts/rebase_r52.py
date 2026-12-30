#!/usr/bin/env python3
"""rebase_r52.py — R44 台账（351 条，7 列）→ R52 当前默认：只做行号重映射（基于 results/app.js.line-map.json）。
之后由 patch_r52.py 施加人工核对过的文字/状态改判。幂等：每次都从 work/r44/audit-rebase/tracks 原件重算。
R44→R52 间 public 变化：只有 public/app.js（494cd0d5→2ec6dd0a）；其余文件哈希不变，其引用不重定位（保留 R44 值并校验）。"""
import json, os, re, sys

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
SRC = os.path.join(GUI, "work", "r44", "audit-rebase", "tracks")
TRACKS = ["camera-state-controls-engine.tsv", "hud-menus-overlays.tsv", "world-color-fog-terrain-sprites-fx.tsv", "audio.tsv"]
MAPS = {"public/app.js": json.load(open(os.path.join(AUDIT, "results", "app.js.line-map.json")))}
REF = re.compile(r"public/([A-Za-z0-9_./-]+?\.(?:js|html|css|json)):(\d+)(?:\s*[-–~]\s*(\d+))?")
STATS = {"refs_seen": 0, "refs_remapped_file": 0, "refs_unchanged_file": 0, "changed_region": [], "audit_no_ref": 0}
KS = sorted(int(k) for k in MAPS["public/app.js"])

def nearest(mp, x):
    prev = [k for k in KS if k <= x]
    if prev: return mp[str(max(prev))] + (x - max(prev))
    nxt = [k for k in KS if k >= x]
    if nxt: return max(1, mp[str(min(nxt))] - (min(nxt) - x))
    return x

def remap_one(m):
    f = "public/" + m.group(1); a = int(m.group(2)); b = m.group(3)
    STATS["refs_seen"] += 1
    if f not in MAPS:
        STATS["refs_unchanged_file"] += 1
        return m.group(0)   # 文件未变 → 引用原样
    STATS["refs_remapped_file"] += 1
    mp = MAPS[f]
    ma = mp.get(str(a))
    if ma is None:
        STATS["changed_region"].append((f, a, b)); ma = nearest(mp, a)
    mb = ma
    if b:
        mb = mp.get(str(int(b)))
        if mb is None:
            mb = nearest(mp, int(b)); STATS["changed_region"].append((f, b, None))
        if mb < ma: mb = ma
    if b:
        return f"{f}:{ma}-{mb}"
    return f"{f}:{ma}"

def remap(s):
    return REF.sub(remap_one, s or "")

def main():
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
    print(json.dumps({k: (v if k != "changed_region" else len(v)) for k, v in STATS.items()}, ensure_ascii=False))
    if "--report" in sys.argv:
        for x in sorted(set(STATS["changed_region"])): print("changed_region", x)

if __name__ == "__main__":
    main()
