#!/usr/bin/env python3
"""build_linemap.py — R44 台账基线（public/app.js 494cd0d5，R42 合并 + R43 音频）→ R52 当前正式默认 (2ec6dd0a) 的行号映射。
基线原件：work/r44/merge-hud/backup/app.494cd0d5.pre-r44.js；R44 交付清单 work/r44/merge-hud/backup/deliverables-sha256.pre-r44.txt。
只读 public/ 与备份，写本目录 results/*.line-map.json 与 results/linemap-summary.json。幂等。"""
import difflib, hashlib, json, os

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))   # playback/game-ui
WORK = os.path.join(GUI, "work")
OLD = {
    "public/app.js": os.path.join(WORK, "r44", "merge-hud", "backup", "app.494cd0d5.pre-r44.js"),
}
R44_MANIFEST = os.path.join(WORK, "r44", "merge-hud", "backup", "deliverables-sha256.pre-r44.txt")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def build(old_lines, new_lines):
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    mp = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                mp[str(i1 + k + 1)] = j1 + k + 1
    return mp

# --- 1. 全量 public 清单对比（R44 交付清单 vs 当前） ---
r44_pub = {}
for ln in open(R44_MANIFEST, encoding="utf-8"):
    parts = ln.split()
    if len(parts) == 3 and parts[2].startswith("playback/game-ui/public/"):
        rel = parts[2][len("playback/game-ui/"):]
        r44_pub[rel] = (parts[0], int(parts[1]))
now_pub = {}
for root, _, files in os.walk(os.path.join(GUI, "public")):
    for fn in files:
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, GUI)
        now_pub[rel] = (sha(p), os.path.getsize(p))
changed = sorted(k for k in r44_pub if k in now_pub and r44_pub[k][0] != now_pub[k][0])
added = sorted(k for k in now_pub if k not in r44_pub)
removed = sorted(k for k in r44_pub if k not in now_pub)

# --- 2. 对每个变化文件建行映射 ---
summary = {"baseline": "R44 台账基线：public/app.js 494cd0d5（R42 合并 + R43 音频）",
           "target": "R52 当前正式默认 public/（无 URL 开关）",
           "r44_public_files": len(r44_pub), "current_public_files": len(now_pub),
           "changed_public": changed, "added_public": added, "removed_public": removed,
           "files": {}}
for ref in changed:
    if ref not in OLD:
        summary["files"][ref] = {"note": "变化但未建映射（无 R44 备份原件）"}
        continue
    a = open(OLD[ref], encoding="utf-8").read().split("\n")
    b = open(os.path.join(GUI, ref), encoding="utf-8").read().split("\n")
    mp = build(a, b)
    fn = ref.replace("public/", "").replace("/", "_") + ".line-map.json"
    with open(os.path.join(AUDIT, "results", fn), "w", encoding="utf-8") as f:
        json.dump(mp, f, ensure_ascii=False)
    summary["files"][ref] = {"old_path": os.path.relpath(OLD[ref], GUI),
                             "old_sha256": sha(OLD[ref]), "new_sha256": sha(os.path.join(GUI, ref)),
                             "old_bytes": os.path.getsize(OLD[ref]), "new_bytes": os.path.getsize(os.path.join(GUI, ref)),
                             "old_lines": len(a), "new_lines": len(b), "mapped": len(mp), "unmapped": len(a) - len(mp)}
    print(ref, summary["files"][ref])
print("changed:", changed, "added:", added, "removed:", removed)
# 当前哈希快照（全部 public 文件）
summary["current_hashes"] = {k: {"sha256": v[0], "bytes": v[1]} for k, v in sorted(now_pub.items())}
with open(os.path.join(AUDIT, "results", "linemap-summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=1)
