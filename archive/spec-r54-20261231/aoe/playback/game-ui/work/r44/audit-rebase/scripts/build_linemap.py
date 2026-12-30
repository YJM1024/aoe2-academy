#!/usr/bin/env python3
"""build_linemap.py — R41 基线归档（work/r42/merge/backup、work/r43/merge-audio/backup）→ R44 正式 public 的行号映射。
只读 public/ 与备份，写本目录 results/*.line-map.json。幂等。"""
import difflib, json, os

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
OLD = {
    "public/app.js": os.path.join(GUI, "work", "r42", "merge", "backup", "app.d5f8f71f.pre-r42.js"),
    "public/index.html": os.path.join(GUI, "work", "r42", "merge", "backup", "index.ecaba693.pre-r42.html"),
    "public/audio-music.js": os.path.join(GUI, "work", "r43", "merge-audio", "backup", "audio-music.4cc450e9.pre-r43.js"),
    "public/audio-game-music.js": os.path.join(GUI, "work", "r43", "merge-audio", "backup", "audio-game-music.d9be66b7.pre-r43.js"),
    "public/audio-volume.js": os.path.join(GUI, "work", "r43", "merge-audio", "backup", "audio-volume.7673b6de.pre-r43.js"),
}
# R41 基线中被引用且未变的文件（只核对，不建图）
UNCHANGED = ["public/app.css", "public/colorlight.js", "public/colorpipe.js", "public/audio-sfx.js",
             "public/audio-voice.js", "public/audio-music-data.js", "public/mainmenu/options/options.js",
             "public/audio-ui-sounds.js", "public/audio-sfx-events.js", "public/mainmenu/options/options-data.js"]

def build(old_lines, new_lines):
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    mp = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                mp[str(i1 + k + 1)] = j1 + k + 1
    return mp

out = {}
for ref, oldpath in OLD.items():
    a = open(oldpath, encoding="utf-8").read().split("\n")
    b = open(os.path.join(GUI, ref), encoding="utf-8").read().split("\n")
    mp = build(a, b)
    fn = ref.replace("public/", "").replace("/", "_") + ".line-map.json"
    with open(os.path.join(AUDIT, "results", fn), "w", encoding="utf-8") as f:
        json.dump(mp, f, ensure_ascii=False)
    out[ref] = {"old_lines": len(a), "new_lines": len(b), "mapped": len(mp), "unmapped": len(a) - len(mp)}
    print(ref, out[ref])
for ref in UNCHANGED:
    print(ref, "exists" if os.path.exists(os.path.join(GUI, ref)) else "MISSING")
with open(os.path.join(AUDIT, "results", "linemap-summary.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
