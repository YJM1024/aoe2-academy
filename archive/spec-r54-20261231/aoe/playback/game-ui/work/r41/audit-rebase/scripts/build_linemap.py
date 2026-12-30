#!/usr/bin/env python3
"""build_linemap.py — R40 merge backup -> R41 public line maps for every changed text file."""
import difflib, json, os

AUDIT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
OLD = os.path.join(GUI, "work", "r40", "merge", "backup")
PAIRS = {
    "public/app.js": "app.js",
    "public/index.html": "index.html",
    "public/app.css": "app.css",
    "public/audio-voice.js": "audio-voice.js",
    "public/audio-game-music.js": "audio-game-music.js",
    "public/mainmenu/options/options.js": "mainmenu_options_options.js",
}

def build(old_lines, new_lines):
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    mp = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                mp[str(i1 + k + 1)] = j1 + k + 1
    return mp

out = {}
for ref, oldname in PAIRS.items():
    a = open(os.path.join(OLD, oldname), encoding="utf-8").read().split("\n")
    b = open(os.path.join(GUI, ref), encoding="utf-8").read().split("\n")
    mp = build(a, b)
    fn = ref.replace("public/", "").replace("/", "_") + ".line-map.json"
    with open(os.path.join(AUDIT, "results", fn), "w", encoding="utf-8") as f:
        json.dump(mp, f, ensure_ascii=False)
    print(ref, len(a), "->", len(b), "mapped", len(mp), "unmapped", len(a) - len(mp))
