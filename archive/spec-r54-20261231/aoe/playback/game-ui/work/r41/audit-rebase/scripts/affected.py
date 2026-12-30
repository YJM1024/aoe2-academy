#!/usr/bin/env python3
"""affected.py — list R40 ledger rows whose references touch a changed hunk (R40 backup -> R41 public)."""
import difflib, re, os, glob, json
AUDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUI = os.path.normpath(os.path.join(AUDIT, "..", "..", ".."))
OLD = os.path.join(GUI, "work", "r40", "merge", "backup")
R40T = os.path.join(GUI, "work", "r40", "audit-rebase", "tracks")
PAIRS = {
 "app.js": "app.js", "index.html": "index.html", "app.css": "app.css",
 "audio-voice.js": "audio-voice.js", "audio-game-music.js": "audio-game-music.js",
 "options.js": "mainmenu_options_options.js",
}
pat = re.compile(r'(?:public/)?(app\.js|index\.html|app\.css|audio-voice\.js|audio-game-music\.js|options\.js):(\d+)(?:\s*-\s*(\d+))?')
changed = {}
for ref, oldn in PAIRS.items():
    a = open(os.path.join(OLD, oldn), encoding="utf-8").read().split("\n")
    newref = "mainmenu/options/options.js" if ref == "options.js" else ref
    b = open(os.path.join(GUI, "public", newref), encoding="utf-8").read().split("\n")
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    rng = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            rng.append((i1 + 1, i2))
    changed[ref] = rng
    print(ref, "changed old ranges:", rng)
hits = {}
for f in glob.glob(os.path.join(R40T, "*.tsv")):
    if os.path.basename(f).startswith("unresolved"): continue
    for line in open(f, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if c[0] == "rule_id": continue
        for k in (3, 4, 5, 6):
            if k >= len(c): continue
            for m in pat.finditer(c[k]):
                b = m.group(1); s = int(m.group(2)); e = int(m.group(3) or s)
                for lo, hi in changed[b]:
                    if s <= hi and e >= lo:
                        hits.setdefault((os.path.basename(f)[:-4], c[0], c[2]), set()).add(m.group(0))
                        break
for k in sorted(hits):
    print(k[0][:12], k[1], k[2], sorted(hits[k]))
