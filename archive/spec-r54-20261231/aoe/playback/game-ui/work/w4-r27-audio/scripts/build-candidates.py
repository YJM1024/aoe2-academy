#!/usr/bin/env python3
"""W4-R27: rebase the R25 realtime-audio candidate onto the current production default
(app.js 20d152b9, index.html dc11d69d, server.mjs 9f43af6f) and produce TWO named candidates:

  candidate/legacy   R27-L  — legacy-default control candidate (R25 engine 3f72d5cd unchanged:
                              no ?audio = legacy <audio> preview; ?audio=1 explicit opt-in; bgmload default eager)
  candidate/promote  R27-P  — promotion candidate (engine w4-r27-promote-1: no ?audio or ?audio=auto
                              = Web Audio ON; ?audio=0 = legacy; ?audio=1 still explicit enable;
                              bgmload default lazy; explicit ?bgmload=eager still honoured)

Refuses if any anchor is missing/ambiguous. Writes only under work/w4-r27-audio/.
"""
import pathlib, shutil, sys, hashlib

W = pathlib.Path(__file__).resolve().parent.parent          # work/w4-r27-audio
GAME = W.parent.parent                                       # playback/game-ui
BASE = W / 'base'
SRC = W / 'src'

def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()

def rep(s, old, new, count=1, what=''):
    n = s.count(old)
    if n != count:
        sys.exit(f'anchor count {n} != {count} for {what}: {old[:90]!r}')
    return s.replace(old, new)

# ------------------------------------------------------------------ app.js hooks
# Same 9 hook insertions as R25 apply-hooks.py (the 5 W4RealtimeAudio call sites + clamp +
# musicSync early return + musicState/setMusicEnabled + mount + 4 API probes).
app = (BASE / 'app.js').read_text()

app = rep(app, """  musicSync(performance.now(), true);
  if (f === ST.timeline.frameTimes.length - 1 && prevFrame !== f && endGameEnded(f)) openEndPrompt().catch((e) => console.warn('[game-ui] end prompt failed', e));
""",
"""  musicSync(performance.now(), true);
  // W4-R25 realtime audio hook (R18 port): paused/step/seek/boot/end frames silence the Web Audio engine and move its cursor.
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onFrame(f, { playing: !!ST.playing, timeMs: ST.timeline.frameTimes[f] ?? 0, musicOn: !!ST.musicEnabled });
  if (f === ST.timeline.frameTimes.length - 1 && prevFrame !== f && endGameEnded(f)) openEndPrompt().catch((e) => console.warn('[game-ui] end prompt failed', e));
""", what='hook1 onFrame')

app = rep(app, """  musicSync(performance.now(), true);
  if (on) requestAnimationFrame(tick); else requestRender();  // pause: repaint exact ST.rows (no interpolated leftover)
""",
"""  musicSync(performance.now(), true);
  // W4-R25 realtime audio hook (R18 port): anchor the Web Audio scheduler to the same world clock as tick(); pause stops all voices at once.
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onPlaying(!!on, anchorTime, anchorPerf, ST.speed, !!ST.musicEnabled);
  if (on) requestAnimationFrame(tick); else requestRender();  // pause: repaint exact ST.rows (no interpolated leftover)
""", what='hook2 onPlaying')

app = rep(app, """  const target = anchorTime + (now - anchorPerf) * ST.speed;
  if (target >= times[last]) {
""",
"""  // W4-R25 (R18 port): the one-frame-back clamp exists ONLY for the opt-in Web Audio engine (?audio=1).
  // Without it, rAF's first timestamp after resume can be a few ms BEFORE anchorPerf -> target < anchorTime -> frameAtTime -> one frame BACK -> showFrame() heavy repaint -> next tick jumps -> events dropped as late.
  // Default / ?audio=0 keeps the exact R24 formula (no clamp) so the legacy preview is unchanged.
  const _targetRaw = anchorTime + (now - anchorPerf) * ST.speed;
  const target = (window.W4RealtimeAudio && window.W4RealtimeAudio.ownsMusic()) ? Math.max(anchorTime, _targetRaw) : _targetRaw;
  if (target >= times[last]) {
""", what='hook3 clamp')

app = rep(app, """  musicSync(now);
  requestAnimationFrame(tick);
""",
"""  musicSync(now);
  // W4-R25 realtime audio hook (R18 port): schedule BGM/SFX ahead of the audible world clock (target = anchorTime + (now-anchorPerf)*speed).
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onTick(now, target, ST.speed);
  requestAnimationFrame(tick);
""", what='hook4 onTick')

app = rep(app, """function setSpeed(v) { v = Number(v); if (![0.5, 1, 2, 4, 8].includes(v)) return; if (ST.playing) { const now = performance.now(); anchorTime = Math.min(anchorTime + (now - anchorPerf) * ST.speed, ST.timeline.frameTimes[9486]); anchorPerf = now; } ST.speed = v; updateHUD(); }
""",
"""function setSpeed(v) { v = Number(v); if (![0.5, 1, 2, 4, 8].includes(v)) return; if (ST.playing) { const now = performance.now(); anchorTime = Math.min(anchorTime + (now - anchorPerf) * ST.speed, ST.timeline.frameTimes[9486]); anchorPerf = now; } ST.speed = v; updateHUD(); if (window.W4RealtimeAudio) window.W4RealtimeAudio.onSpeed(v, !!ST.playing, anchorTime, anchorPerf); }
""", what='hook5 onSpeed')

app = rep(app, """function musicSync(now, force) {
  musicInit(); const m = ST.music, a = m.audio;
""",
"""function musicSync(now, force) {
  // W4-R25 realtime audio hook (R18 port): when the Web Audio engine owns playback, keep the legacy <audio> element idle.
  if (window.W4RealtimeAudio && window.W4RealtimeAudio.ownsMusic()) { musicInit(); const m = ST.music, a = m.audio; if (!a.paused) a.pause(); m.trackId = null; m.target = null; m.pendingSeek = null; return; }
  musicInit(); const m = ST.music, a = m.audio;
""", what='hook6 musicSync')

old_ms = """  return { enabled: !!ST.musicEnabled, preview: true, approximate: true, note: MUSIC_NOTE, playing: !!ST.playing, tail: !!ST.musicTail, worldMs, track: tr ? tr.id : null, currentTrack: m.trackId, targetFileS: m.target == null ? null : Math.round(m.target * 1000) / 1000, currentTime: Math.round((a.currentTime || 0) * 1000) / 1000, duration: isFinite(a.duration) ? Math.round(a.duration * 1000) / 1000 : null, paused: a.paused, readyState: a.readyState, networkState: a.networkState, userGesture: !!m.userGesture, bufferedS: Math.round(buffered * 1000) / 1000, src: a.currentSrc ? String(a.currentSrc).split('/').pop() : '', error: m.error || null, plays: m.plays || 0, seeks: m.seeks || 0, switches: m.switches || 0 };
}
function setMusicEnabled(on) { ST.musicEnabled = !!on; musicSync(performance.now(), true); if (!ST.musicEnabled) { try { if (ST.music) ST.music.audio.pause(); } catch (e) {} } return musicState(); }
"""
new_ms = """  const _ms = { enabled: !!ST.musicEnabled, preview: true, approximate: true, note: MUSIC_NOTE, playing: !!ST.playing, tail: !!ST.musicTail, worldMs, track: tr ? tr.id : null, currentTrack: m.trackId, targetFileS: m.target == null ? null : Math.round(m.target * 1000) / 1000, currentTime: Math.round((a.currentTime || 0) * 1000) / 1000, duration: isFinite(a.duration) ? Math.round(a.duration * 1000) / 1000 : null, paused: a.paused, readyState: a.readyState, networkState: a.networkState, userGesture: !!m.userGesture, bufferedS: Math.round(buffered * 1000) / 1000, src: a.currentSrc ? String(a.currentSrc).split('/').pop() : '', error: m.error || null, plays: m.plays || 0, seeks: m.seeks || 0, switches: m.switches || 0 };
  // W4-R25: only the opt-in Web Audio engine (?audio=1) adds this field (appended last); default / ?audio=0 output is byte-identical to R24.
  if (window.W4RealtimeAudio && window.W4RealtimeAudio.ownsMusic()) { try { const s = window.W4RealtimeAudio.getState(); _ms.realtime = { mode: s.mode, loadState: s.loadState, ctx: s.ctx ? s.ctx.state : null, bgmTrack: s.bgm.trackId, activeVoices: s.voices.active, enabled: s.enabled }; } catch (e) { _ms.realtime = { error: String(e) }; } }
  return _ms;
}
function setMusicEnabled(on) { ST.musicEnabled = !!on; if (window.W4RealtimeAudio) window.W4RealtimeAudio.setMusicEnabled(!!on); musicSync(performance.now(), true); if (!ST.musicEnabled) { try { if (ST.music) ST.music.audio.pause(); } catch (e) {} } return musicState(); }
"""
app = rep(app, old_ms, new_ms, what='hook7 musicState')

app = rep(app, """    bindEvents();
    musicBind();
    const texReady = loadTerrainTex();
""",
"""    bindEvents();
    musicBind();
    if (window.W4RealtimeAudio) window.W4RealtimeAudio.mount();   // W4-R25 realtime audio hook (R18 port): decode audio plan + start Web Audio graph (no-op unless ?audio=1)
    const texReady = loadTerrainTex();
""", what='hook8 mount')

app = rep(app, """  getMusicState() { return musicState(); },
  setMusicEnabled(on) { return setMusicEnabled(on); },
""",
"""  getMusicState() { return musicState(); },
  setMusicEnabled(on) { return setMusicEnabled(on); },
  // W4-R25 realtime audio probes (R18 port; read-only except the explicit enable/options switches)
  getRealtimeAudioState() { return window.W4RealtimeAudio ? window.W4RealtimeAudio.getState() : null; },
  getRealtimeAudioProbe() { return window.W4RealtimeAudio ? window.W4RealtimeAudio.getProbe() : null; },
  setRealtimeAudioEnabled(on) { return window.W4RealtimeAudio ? window.W4RealtimeAudio.setEnabled(on) : null; },
  setRealtimeAudioOptions(o) { return window.W4RealtimeAudio ? window.W4RealtimeAudio.setOptions(o) : null; },
""", what='hook9 api probes')

# ------------------------------------------------------------------ index.html
index = (BASE / 'index.html').read_text()
index = rep(index, """<script src="/ui-fonts.js"></script>
<script type="module" src="/app.js"></script>
""",
"""<script src="/ui-fonts.js"></script>
<!-- W4-R27 realtime audio candidate (R18/R25 engine, rebased): classic script exposing window.W4RealtimeAudio; app.js hooks are no-ops when the engine is in legacy mode -->
<script src="/realtime-audio.js"></script>
<script type="module" src="/app.js"></script>
""", what='index script')

# ------------------------------------------------------------------ server.mjs
# Minimal diff from the CURRENT production server.mjs 9f43af6f (NOT the older R25 copy):
#  - findRepoRoot(HERE) (same result as HERE/../.. in production; needed to run isolated under work/)
#  - REALTIME_DATA lookup list (adds the R27 work copy)
#  - .wav MIME
#  - 3 read-only audio routes (+ /realtime-audio.js allow-list)
srv = (BASE / 'server.mjs').read_text()
srv = rep(srv, """const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..');
""",
"""const HERE = path.dirname(fileURLToPath(import.meta.url));
// W4-R27 realtime audio candidate: path-agnostic repo root (isolated work copy). In production
// (HERE = playback/game-ui) findRepoRoot returns the same directory as the original HERE/../..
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
// read-only audio plan: R18 canonical build (work/w4-r18-realtime/audio-data), R25 copy, or the R27 work copy;
// an isolated candidate keeps its own audio-data (candidate/audio-data -> work/w4-r27-audio/audio-data).
const REALTIME_DATA = [
  path.join(HERE, 'audio-data'),                           // isolated candidate: candidate/<name>/audio-data -> work/w4-r27-audio/audio-data
  path.join(HERE, 'work', 'w4-r27-audio', 'audio-data'),   // promoted in production: playback/game-ui/work/w4-r27-audio/audio-data
  path.join(HERE, 'work', 'w4-r18-realtime', 'audio-data'), // R18 canonical build
  path.join(HERE, 'work', 'w4-r25-audio', 'audio-data'),
  path.resolve(HERE, '..', 'audio-data'),
].find((d) => fs.existsSync(path.join(d, 'audio-plan.json')));
""", what='server ROOT')

srv = rep(srv, "const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };",
               "const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.wav': 'audio/wav' };", what='server MIME')

srv = rep(srv, """    if (p.startsWith('/ui/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'materials'), p.slice('/ui/'.length));
""",
"""    // W4-R27 realtime audio candidate: read-only routes.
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
      const sfxCandidates = [
        path.join(PUBLIC, 'audio', 'sfx'),                        // isolated candidate (if copied)
        path.join(ROOT, 'playback', 'game-ui', 'public', 'audio', 'sfx'), // via ROOT (control copy; shared static pool)
        path.resolve(HERE, '..', '..', '..', 'game-ui', 'public', 'audio', 'sfx'), // work copy -> production pool
      ];
      const sfxBase = sfxCandidates.find((d) => fs.existsSync(d)) || sfxCandidates[0];
      const f = safeJoin(sfxBase, name);
      return f ? serveFile(res, f) : send(res, 400, 'bad path');
    }
    if (p.startsWith('/ui/')) {
      const f = safeJoin(path.join(ROOT, 'playback', 'ui', 'extracted', 'materials'), p.slice('/ui/'.length));
""", what='server routes')

srv = rep(srv, "if (p === '/app.js' || p === '/app.css' || p === '/hud.css' || p === '/ui-fonts.js') return serveFile(res, safeJoin(PUBLIC, p.slice(1)));",
               "if (p === '/app.js' || p === '/app.css' || p === '/hud.css' || p === '/ui-fonts.js' || p === '/realtime-audio.js') return serveFile(res, safeJoin(PUBLIC, p.slice(1)));", what='server allow')

# ------------------------------------------------------------------ engine: R27 promotion candidate
eng_legacy = (SRC / 'realtime-audio.r25.js').read_text()        # byte-identical to R25 3f72d5cd
eng = eng_legacy
eng = rep(eng, "  const VERSION = 'w4-r18-realtime-2-optin';", "  const VERSION = 'w4-r27-promote-1';", what='eng version')
eng = rep(eng, """ * OPT-IN ONLY: with no ?audio query (or ?audio=0) this engine is INERT — mode 'legacy', enabled false,
 * no AudioContext is created, no plan/WAV is fetched, no gesture listener is attached; app.js keeps its
 * original c6 <audio> music preview.  Only an explicit ?audio=1 (or the console API
 * __GAME_UI__.api.setRealtimeAudioEnabled(true)) activates the Web Audio engine.
 *
 * URL switches (all optional):
 *   ?audio=1|on|true|yes|webaudio|realtime   OPT-IN: activate the Web Audio engine (default = legacy preview)
 *   ?audio=0|off|legacy   explicit legacy (same as default; kept for probes / rollback)
""",
""" * W4-R27 PROMOTION CANDIDATE (w4-r27-promote-1): DEFAULT ON.  With no ?audio query (or ?audio=auto) the
 * Web Audio engine is the default; ?audio=0|off|legacy|false|no keeps the legacy <audio> preview (rollback);
 * ?audio=1|on|true|yes|webaudio|realtime is still accepted as an explicit enable.  The default bgmload is
 * 'lazy' (decode a BGM track on first need) instead of R25's 'eager'; ?bgmload=eager still opts into eager.
 * The legacy-default control candidate (engine 3f72d5cd unchanged) lives in candidate/legacy/.
 *
 * URL switches (all optional):
 *   ?audio=1|on|true|yes|webaudio|realtime   explicit enable (default is already ON in this candidate)
 *   ?audio=auto           same as the default (explicit "promotion default" spelling)
 *   ?audio=0|off|legacy   legacy <audio> preview (rollback)
""", what='eng header')

eng = rep(eng, """  // EXPLICIT OPT-IN: default (no ?audio) and ?audio=0 keep the production c6 legacy <audio> preview;
  // only ?audio=1 (and the explicit console API) may activate this engine. Never auto-enable on capability.
  const isOn = ['1', 'on', 'true', 'yes', 'webaudio', 'realtime'].includes(audioParam);
  const isOff = ['0', 'off', 'legacy', 'false', 'no'].includes(audioParam);
  const optIn = isOn && !isOff;
""",
"""  // W4-R27 PROMOTION CANDIDATE: DEFAULT ON — no ?audio (or ?audio=auto) activates the Web Audio engine;
  // ?audio=0|off|legacy|false|no keeps the legacy <audio> preview; ?audio=1|... is still an explicit enable.
  // (This is the only policy change vs the R25 opt-in engine 3f72d5cd, together with default bgmload=lazy.)
  const isOn = ['1', 'on', 'true', 'yes', 'webaudio', 'realtime', 'auto'].includes(audioParam);
  const isOff = ['0', 'off', 'legacy', 'false', 'no'].includes(audioParam);
  const optIn = audioParam === '' || (isOn && !isOff);
""", what='eng optin')

eng = rep(eng, "    bgmLoadMode: q.get('bgmload') || 'eager',", "    bgmLoadMode: q.get('bgmload') || 'lazy',", what='eng lazy default')

eng = rep(eng, "    // DEFAULT / ?audio=0: opt-in not given -> stay legacy. No AudioContext, no plan/WAV fetch, no gesture hooks.\n",
               "    // legacy mode (R27 promote: only ?audio=0 / fallback) -> stay legacy. No AudioContext, no plan/WAV fetch, no gesture hooks.\n", what='eng mount comment')
eng = rep(eng, "  // Runtime opt-in (console API): a page that booted with the default legacy preview can be switched to the\n",
               "  // Runtime enable (console API): a page that booted with the legacy preview (?audio=0) can be switched to the\n", what='eng activate comment')

eng = rep(eng, "reason: R.loadError || 'Web Audio engine not active: reload with ?audio=1'", "reason: R.loadError || 'Web Audio engine not active: reload without ?audio=0 (promotion default)'", what='eng setEnabled msg')

# ------------------------------------------------------------------ write candidate dirs
CAND = W / 'candidate'
for name, engine_text in (('legacy', eng_legacy), ('promote', eng)):
    d = CAND / name
    pub = d / 'public'
    if d.exists():
        shutil.rmtree(d)
    pub.mkdir(parents=True)
    (d / 'server').mkdir()
    (pub / 'app.js').write_text(app)
    (pub / 'index.html').write_text(index)
    (pub / 'realtime-audio.js').write_text(engine_text)
    # unchanged production files: symlinks (read-only) — sha checked by verify
    for rel in ('app.css', 'ui-fonts.js', 'mainmenu'):
        tgt = GAME / 'public' / rel
        (pub / rel).symlink_to(tgt)
    (d / 'server' / 'scene-reader.mjs').symlink_to(BASE / 'scene-reader.mjs')
    (d / 'data').symlink_to(GAME / 'data')
    (d / 'audio-data').symlink_to(W / 'audio-data')
    (d / 'server.mjs').write_text(srv)

manifest = {
    'base': {
        'public/app.js': sha((BASE / 'app.js').read_text()),
        'public/index.html': sha((BASE / 'index.html').read_text()),
        'public/app.css': sha((BASE / 'app.css').read_text()),
        'public/ui-fonts.js': sha((BASE / 'ui-fonts.js').read_text()),
        'server.mjs': sha((BASE / 'server.mjs').read_text()),
        'server/scene-reader.mjs': sha((BASE / 'scene-reader.mjs').read_text()),
    },
    'candidates': {},
}
for name in ('legacy', 'promote'):
    d = CAND / name
    manifest['candidates'][name] = {
        'public/app.js': sha((d / 'public/app.js').read_bytes()),
        'public/index.html': sha((d / 'public/index.html').read_bytes()),
        'public/realtime-audio.js': sha((d / 'public/realtime-audio.js').read_bytes()),
        'server.mjs': sha((d / 'server.mjs').read_bytes()),
    }
import json
(W / 'candidate' / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')
print(json.dumps(manifest, indent=1))
