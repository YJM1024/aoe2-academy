#!/usr/bin/env python3
"""W4-R25: port the R18 realtime-audio hooks onto the current R24 base app.js.
Only touches candidate/public/app.js (copied from base). Refuses if any anchor is missing/ambiguous.
"""
import sys, pathlib
W = pathlib.Path(__file__).resolve().parent.parent
p = W / 'candidate/public/app.js'
s = p.read_text()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'anchor count {n} != {count}: {old[:80]!r}')
    s = s.replace(old, new)

# 1. showFrame hook
rep("""  musicSync(performance.now(), true);
  if (f === ST.timeline.frameTimes.length - 1 && prevFrame !== f && endGameEnded(f)) openEndPrompt().catch((e) => console.warn('[game-ui] end prompt failed', e));
""",
"""  musicSync(performance.now(), true);
  // W4-R25 realtime audio hook (R18 port): paused/step/seek/boot/end frames silence the Web Audio engine and move its cursor.
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onFrame(f, { playing: !!ST.playing, timeMs: ST.timeline.frameTimes[f] ?? 0, musicOn: !!ST.musicEnabled });
  if (f === ST.timeline.frameTimes.length - 1 && prevFrame !== f && endGameEnded(f)) openEndPrompt().catch((e) => console.warn('[game-ui] end prompt failed', e));
""")

# 2. setPlaying hook
rep("""  musicSync(performance.now(), true);
  if (on) requestAnimationFrame(tick); else requestRender();  // pause: repaint exact ST.rows (no interpolated leftover)
""",
"""  musicSync(performance.now(), true);
  // W4-R25 realtime audio hook (R18 port): anchor the Web Audio scheduler to the same world clock as tick(); pause stops all voices at once.
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onPlaying(!!on, anchorTime, anchorPerf, ST.speed, !!ST.musicEnabled);
  if (on) requestAnimationFrame(tick); else requestRender();  // pause: repaint exact ST.rows (no interpolated leftover)
""")

# 3. tick one-frame-back clamp (only when the Web Audio engine owns music)
rep("""  const target = anchorTime + (now - anchorPerf) * ST.speed;
  if (target >= times[last]) {
""",
"""  // W4-R25 (R18 port): the one-frame-back clamp exists ONLY for the opt-in Web Audio engine (?audio=1).
  // Without it, rAF's first timestamp after resume can be a few ms BEFORE anchorPerf -> target < anchorTime -> frameAtTime -> one frame BACK -> showFrame() heavy repaint -> next tick jumps -> events dropped as late.
  // Default / ?audio=0 keeps the exact R24 formula (no clamp) so the legacy preview is unchanged.
  const _targetRaw = anchorTime + (now - anchorPerf) * ST.speed;
  const target = (window.W4RealtimeAudio && window.W4RealtimeAudio.ownsMusic()) ? Math.max(anchorTime, _targetRaw) : _targetRaw;
  if (target >= times[last]) {
""")

# 4. tick hook
rep("""  musicSync(now);
  requestAnimationFrame(tick);
""",
"""  musicSync(now);
  // W4-R25 realtime audio hook (R18 port): schedule BGM/SFX ahead of the audible world clock (target = anchorTime + (now-anchorPerf)*speed).
  if (window.W4RealtimeAudio) window.W4RealtimeAudio.onTick(now, target, ST.speed);
  requestAnimationFrame(tick);
""")

# 5. setSpeed hook
rep("""function setSpeed(v) { v = Number(v); if (![0.5, 1, 2, 4, 8].includes(v)) return; if (ST.playing) { const now = performance.now(); anchorTime = Math.min(anchorTime + (now - anchorPerf) * ST.speed, ST.timeline.frameTimes[9486]); anchorPerf = now; } ST.speed = v; updateHUD(); }
""",
"""function setSpeed(v) { v = Number(v); if (![0.5, 1, 2, 4, 8].includes(v)) return; if (ST.playing) { const now = performance.now(); anchorTime = Math.min(anchorTime + (now - anchorPerf) * ST.speed, ST.timeline.frameTimes[9486]); anchorPerf = now; } ST.speed = v; updateHUD(); if (window.W4RealtimeAudio) window.W4RealtimeAudio.onSpeed(v, !!ST.playing, anchorTime, anchorPerf); }
""")

# 6. musicSync early return when engine owns music
rep("""function musicSync(now, force) {
  musicInit(); const m = ST.music, a = m.audio;
""",
"""function musicSync(now, force) {
  // W4-R25 realtime audio hook (R18 port): when the Web Audio engine owns playback, keep the legacy <audio> element idle.
  if (window.W4RealtimeAudio && window.W4RealtimeAudio.ownsMusic()) { musicInit(); const m = ST.music, a = m.audio; if (!a.paused) a.pause(); m.trackId = null; m.target = null; m.pendingSeek = null; return; }
  musicInit(); const m = ST.music, a = m.audio;
""")

# 7. musicState: append realtime field only when engine owns music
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
rep(old_ms, new_ms)

# 8. boot mount hook
rep("""    bindEvents();
    musicBind();
    const texReady = loadTerrainTex();
""",
"""    bindEvents();
    musicBind();
    if (window.W4RealtimeAudio) window.W4RealtimeAudio.mount();   // W4-R25 realtime audio hook (R18 port): decode audio plan + start Web Audio graph (no-op unless ?audio=1)
    const texReady = loadTerrainTex();
""")

# 9. api probes
rep("""  getMusicState() { return musicState(); },
  setMusicEnabled(on) { return setMusicEnabled(on); },
""",
"""  getMusicState() { return musicState(); },
  setMusicEnabled(on) { return setMusicEnabled(on); },
  // W4-R25 realtime audio probes (R18 port; read-only except the explicit enable/options switches)
  getRealtimeAudioState() { return window.W4RealtimeAudio ? window.W4RealtimeAudio.getState() : null; },
  getRealtimeAudioProbe() { return window.W4RealtimeAudio ? window.W4RealtimeAudio.getProbe() : null; },
  setRealtimeAudioEnabled(on) { return window.W4RealtimeAudio ? window.W4RealtimeAudio.setEnabled(on) : null; },
  setRealtimeAudioOptions(o) { return window.W4RealtimeAudio ? window.W4RealtimeAudio.setOptions(o) : null; },
""")

p.write_text(s)
print('app.js hooks applied ->', p, len(s), 'bytes')
