#!/usr/bin/env python3
"""W4-R25: add the R18 realtime-audio routes to the isolated candidate copy of the R24 server.mjs.
Production server.mjs is NOT touched. Same semantics as R18 candidate.patch route hunks, adapted to the isolated work dir.
"""
import sys, pathlib
W = pathlib.Path(__file__).resolve().parent.parent
p = W / 'candidate/server.mjs'
s = p.read_text()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'anchor count {n} != {count}: {old[:80]!r}')
    s = s.replace(old, new)

rep("""const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..');
const PUBLIC = path.join(HERE, 'public');
""",
"""const HERE = path.dirname(fileURLToPath(import.meta.url));
// W4-R25 CANDIDATE: same path-agnostic root + realtime data resolution as the R18 patch, so this copy runs
// isolated under work/ (ROOT would otherwise be wrong). If merged into playback/game-ui/server.mjs, HERE is
// the production dir and findRepoRoot returns the repo root exactly like the original `HERE/../..`.
function findRepoRoot(start) {
  let d = start;
  for (let i = 0; i < 10; i++) {
    if (fs.existsSync(path.join(d, 'playback', 'game-ui', 'server.mjs'))) return d;
    const up = path.dirname(d);
    if (up === d) break;
    d = up;
  }
  throw new Error('repo root not found from ' + start);
}
const ROOT = findRepoRoot(HERE);
// read-only audio plan: production merge can serve it from work/w4-r18-realtime/audio-data (canonical R18 build)
// or a future playback/game-ui/audio-data copy; isolated candidate keeps its own work/w4-r25-audio/audio-data.
const REALTIME_DATA = [
  path.resolve(HERE, '..', 'audio-data'),
  path.join(HERE, 'work', 'w4-r18-realtime', 'audio-data'),
  path.join(HERE, 'work', 'w4-r25-audio', 'audio-data'),
].find((d) => fs.existsSync(path.join(d, 'audio-plan.json')));
const PUBLIC = path.join(HERE, 'public');
""")

rep("""const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
""",
"""const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.wav': 'audio/wav' };
""")

rep("""    if (p.startsWith('/ui/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'materials'), p.slice('/ui/'.length));
""",
"""    // W4-R25 realtime audio candidate: read-only routes.
    //   /realtime/audio-plan.json|audio-build-summary.json -> REALTIME_DATA (built by R18 scripts/build_audio_plan.py)
    //   /audio/sfx/<mediaId>.wav -> playback/game-ui/public/audio/sfx (324 WEM-decoded evidence pool; only gated ones requested)
    //   /audio-web/* already exists above (Range-capable BGM preview WAVs, shared with legacy <audio>)
    //   /realtime-audio.js -> candidate engine (allow-listed below)
    if (p === '/realtime/audio-plan.json' || p === '/realtime/audio-build-summary.json') {
      if (!REALTIME_DATA) return send(res, 404, 'not found');
      const f = safeJoin(REALTIME_DATA, p === '/realtime/audio-plan.json' ? 'audio-plan.json' : 'build-summary.json');
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/audio/sfx/')) {
      const name = p.slice('/audio/sfx/'.length);
      if (!/^[A-Za-z0-9_.-]+\\.wav$/i.test(name) || name.includes('..')) return send(res, 400, 'bad path');
      // isolated candidate: PUBLIC is only the work copy (no audio assets) -> fall back to the production static pool
      const sfxBase = fs.existsSync(path.join(PUBLIC, 'audio', 'sfx')) ? path.join(PUBLIC, 'audio', 'sfx') : path.join(ROOT, 'playback', 'game-ui', 'public', 'audio', 'sfx');
      const f = safeJoin(sfxBase, name);
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/ui/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'materials'), p.slice('/ui/'.length));
""")

rep("""    if (p === '/app.js' || p === '/app.css' || p === '/hud.css' || p === '/ui-fonts.js') return serveFile(res, safeJoin(PUBLIC, p.slice(1)));
""",
"""    if (p === '/app.js' || p === '/app.css' || p === '/hud.css' || p === '/ui-fonts.js' || p === '/realtime-audio.js') return serveFile(res, safeJoin(PUBLIC, p.slice(1)));
""")

p.write_text(s)
print('server.mjs routes applied ->', p, len(s), 'bytes')

# index.html: add classic script before module app.js
ip = W / 'candidate/public/index.html'
t = ip.read_text()
old = """<script src="/ui-fonts.js"></script>
<script type="module" src="/app.js"></script>"""
new = """<script src="/ui-fonts.js"></script>
<!-- W4-R25 realtime audio candidate (R18 port, opt-in ?audio=1 only): classic script exposing window.W4RealtimeAudio; app.js hooks are no-ops without it -->
<script src="/realtime-audio.js"></script>
<script type="module" src="/app.js"></script>"""
if t.count(old) != 1:
    sys.exit('index anchor not unique: %d' % t.count(old))
ip.write_text(t.replace(old, new))
print('index.html script tag applied ->', ip, len(ip.read_text()))
