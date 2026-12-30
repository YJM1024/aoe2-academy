#!/usr/bin/env python3
"""W1-FOG-FAST-DEFAULT deterministic patch: production app.js (436848 canvas compositor, live opt-in)
-> default-on candidate (live fog ON when no `fog` query parameter is given).

Reads  work/w1-fog-fast-default/base-fast-436848.js  (byte copy of playback/game-ui/public/app.js at sha256 4368481d...337ca)
Writes work/w1-fog-fast-default/variants/fog-fast-default.js
No production file is modified.

Semantic change (one line):
    const FOG_LIVE = FOG_Q === 'live';
 -> const FOG_LIVE = FOG_Q === null || FOG_Q === 'live';
i.e. live is ON by default (no `fog` param) and stays ON for ?fog=live.
Escape hatches / preserved modes:
    ?fog=off     -> FOG_LIVE=false, FOG_MODE=null -> plain layer, no fog fetch, no compositing (old plain path)
    ?fog=legacy  -> same as off (documented alias escape hatch)
    ?fog=fit     -> FOG_MODE='fit' (embedded 18-frame reference), FOG_LIVE=false -> unchanged fit reference
    ?fogp=p1     -> FOG_POLICY='p1' (unchanged); applies to default live and explicit live
    ?fog=<other> -> off (unchanged: unknown value never enables fog)
Only comments + the FOG_LIVE initializer change; diff is 3 hunks.
"""
import difflib
import hashlib
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
W = HERE.parent
SRC = W / "base-fast-436848.js"
OUT = W / "variants" / "fog-fast-default.js"
DIFF = W / "variants" / "fog-fast-default.diff"
EXPECT_SRC = "4368481dc1e0103b67115d5e11d1072d128fb3b8f6f556abf9caadb5e78337ca"

raw = SRC.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECT_SRC, "unexpected base app.js hash (expected production 436848)"
src = raw.decode()

repl = [
    ("// W1 visibility/fog opt-in probe (?fog=fit; default OFF; no param / ?fog=off / unknown = old path, no pixel loop).",
     "// W1 visibility/fog probe (?fog=fit embedded reference; disabled path = old plain path, no pixel loop).\n"
     "// W1-FOG-FAST-DEFAULT: live fog is ON by default (no ?fog= param); ?fog=off or ?fog=legacy disables it."),
    ("// ---- W1 phase 2: general full-film visibility layer (?fog=live; default OFF; ?fogp=union|p1, default union) ----------",
     "// ---- W1 phase 2: general full-film visibility layer (W1-FOG-FAST-DEFAULT: live ON by default; ?fog=off|legacy opts out; ?fogp=union|p1) ----"),
    ("const FOG_LIVE = FOG_Q === 'live';",
     "// W1-FOG-FAST-DEFAULT: live ON when no `fog` param is present (or ?fog=live).\n"
     "// Escape hatches: ?fog=off or ?fog=legacy -> plain layer, no fog (FOG_LIVE=false, FOG_MODE=null).\n"
     "// ?fog=fit -> embedded 18-ref reference via the same canvas compositor; ?fogp=p1 -> policy p1 (still works, incl. default live).\n"
     "const FOG_LIVE = FOG_Q === null || FOG_Q === 'live';"),
]
for old, new in repl:
    assert src.count(old) == 1, "anchor count != 1: " + old[:70]
    src = src.replace(old, new, 1)

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(src.encode())
sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
print("wrote", OUT, len(src.encode()), "bytes sha256", sha)

# Record an auditable unified diff against the base.
diff = subprocess.run(["diff", "-u", "--label", "a/playback/game-ui/public/app.js", "--label", "b/playback/game-ui/public/app.js", str(SRC), str(OUT)], capture_output=True, text=True)
assert diff.returncode == 1 and diff.stdout, "unexpected diff status"
DIFF.write_text(diff.stdout)
added = sum(1 for l in diff.stdout.splitlines() if l.startswith("+") and not l.startswith("+++"))
removed = sum(1 for l in diff.stdout.splitlines() if l.startswith("-") and not l.startswith("---"))
print("wrote", DIFF, "hunks", diff.stdout.count("\n@@ "), "+", added, "-", removed)
