#!/usr/bin/env python3
"""patch_notes.py — 复核后追加/精修若干行的 impl_ref 与 gap（幂等）。在 rebase_r40.py 之后运行。"""
import os
AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
T = os.path.join(AUDIT, "tracks")
P = {
 "hud-menus-overlays.tsv": {
   "HUD-F-06-02": dict(gap="无自动滚动（按框高容量截断）；框高固定不随行数伸缩；事件首行 y=lr.y+1 自定偏移。"),
   "HUD-F-09-04": dict(),
 },
 "camera-state-controls-engine.tsv": {
   "CAM-06": dict(gap="0xf561a0 触发节奏未证（每真实数据帧一次）；跳帧/暂停/手动时直接吸附轨道行；过渡中不重开为自定规则。"),
   "CAM-15": dict(gap="—"),
 },
}
for fn, m in P.items():
    p = os.path.join(T, fn)
    lines = open(p, encoding="utf-8").read().split("\n")
    out = []
    for i, line in enumerate(lines):
        if i == 0 or not line.strip():
            out.append(line); continue
        c = line.split("\t")
        if c[0] in m:
            for k, idx in (("status", 2), ("impl", 3), ("evidence", 4), ("gap", 5), ("note", 6)):
                if k in m[c[0]]: c[idx] = m[c[0]][k]
        out.append("\t".join(c))
    open(p, "w", encoding="utf-8").write("\n".join(out))
print("patched")
