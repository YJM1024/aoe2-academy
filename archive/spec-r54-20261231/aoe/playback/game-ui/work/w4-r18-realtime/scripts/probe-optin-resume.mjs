// W4-R18 opt-in pause/seek/resume probe (?audio=1), headless CDP 9333 only.
// Flow: open /?audio=1 -> wait plan ready -> seekFrame(8100)=568024ms -> click #btn-play -> 2.2s -> click #btn-play (pause) -> 0.7s -> seekFrame(8635)=629270ms -> 0.7s -> click #btn-play (resume) -> 3.0s.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = 'http://127.0.0.1:54488';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const LOADED = "window.W4RealtimeAudio && typeof window.W4RealtimeAudio.getState === 'function' && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState)";

const AC_INSTRUMENT = [
  '(function () {', '  if (window.__W4AC) return;',
  '  const A = { created: 0, resumed: 0, names: [], lastAt: null, createdAt: null }; window.__W4AC = A;',
  "  ['AudioContext', 'webkitAudioContext'].forEach(function (name) { const Orig = window[name]; if (typeof Orig !== 'function') return;",
  "    class W4AudioContext extends Orig { constructor() { super(); A.created++; A.names.push(name); A.lastAt = Math.round(performance.now()); A.createdAt = A.createdAt || A.lastAt; } resume() { A.resumed++; return super.resume(); } }",
  '    try { window[name] = W4AudioContext; } catch (e) {}',
  '  });', '})();',
].join('\n');

function sampler() {
  if (window.__W4O) return 'exists';
  const COLS = ['wallMs', 'frame', 'timeMs', 'playing', 'musicPlaying', 'currentTime', 'src', 'plays', 'paused', 'userGesture', 'acCreated', 'acResumed', 'ctxState', 'ctxMs', 'worldMs', 'rmsDbfs', 'activeVoices', 'bgmTrack', 'scheduled', 'droppedLate', 'droppedCap', 'throttled', 'kept', 'stopped', 'ended'];
  const O = {
    cols: COLS, timer: null, samples: [], marks: [], err: null,
    start(tag) { this.stop(); this.samples = []; this.marks = []; this.tag = tag; this.timer = setInterval(() => this.tick(), 8); return true; },
    mark(name) { this.marks.push([name, Math.round(performance.now() * 10) / 10, this.samples.length]); return true; },
    tick() {
      try {
        const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return;
        const g = a.getState(); const m = a.getMusicState() || {};
        let c = null, p = null; const w = window.W4RealtimeAudio;
        if (w && typeof w.getClock === 'function') { try { c = w.getClock(); p = w.getProbe(); } catch (e) { this.err = String(e && e.message || e); } }
        const ac = window.__W4AC || { created: null, resumed: null };
        this.samples.push([Math.round(performance.now() * 10) / 10, g.frame, g.timeMs, g.playing ? 1 : 0, m.playing ? 1 : 0, m.currentTime, m.src || '', m.plays || 0, m.paused ? 1 : 0, m.userGesture ? 1 : 0, ac.created, ac.resumed, c ? String(c.ctxState || '') : '', c && c.ctxMs != null ? c.ctxMs : null, c && c.worldMs != null ? c.worldMs : null, p && p.rmsDbfs != null ? p.rmsDbfs : null, c ? c.activeVoices : null, c ? (c.bgmTrack || '') : '', c ? c.scheduled : null, c ? c.droppedLate : null, c ? c.droppedVoiceCap : null, c ? c.throttled : null, c ? c.kept : null, c ? c.stopped : null, c ? c.ended : null]);
        if (this.samples.length > 6000) this.samples.splice(0, 1000);
      } catch (e) { this.err = String(e && e.message || e); }
    },
    stop() { if (this.timer) clearInterval(this.timer); this.timer = null; return this.samples.length; },
    take() { this.stop(); return { tag: this.tag, cols: COLS, marks: this.marks, samples: this.samples, err: this.err || null }; },
  };
  window.__W4O = O;
  return 'installed';
}

const STATE = `(() => {
  const a = window.__GAME_UI__.api; const g = a.getState(); const m = a.getMusicState();
  const rt = (typeof a.getRealtimeAudioState === 'function') ? a.getRealtimeAudioState() : null;
  return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, errors: g.errors, music: m, musicKeys: Object.keys(m),
    rt: rt ? { mode: rt.mode, optIn: rt.optIn, enabled: rt.enabled, ownsMusic: rt.ownsMusic, mounted: rt.mounted, gesture: rt.gesture, loadState: rt.loadState, loadError: rt.loadError, ctx: rt.ctx, nTrig: rt.nTrig, stats: rt.stats, bgm: rt.bgm, activeVoices: rt.voices && rt.voices.active, errors: rt.errors, lastPausedSeek: rt.lastPausedSeek, lastTick: rt.lastTick, lastVoices: rt.lastVoices } : null,
    ac: window.__W4AC || null, rtProbe: (typeof a.getRealtimeAudioProbe === 'function') ? a.getRealtimeAudioProbe() : null };
})()`;

const cdp = await attachPage({ port: 9333, label: 'probe-optin-resume', fresh: true });
const col = installCollectors(cdp);
await cdp.send('Page.enable'); await cdp.send('Network.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable');
await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: AC_INSTRUMENT });
const from = { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length };

async function waitFor(expr, timeoutMs = 45000, pollMs = 80) {
  const t0 = Date.now(); let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > timeoutMs) throw new Error('wait timeout ' + timeoutMs + ' :: ' + (last && last.message));
    await sleep(pollMs);
  }
}

const out = { name: 'L5_candidate_audio1_pause_seek_resume', url: BASE + '/?audio=1', kind: 'optin-resume', seek1Frame: 8100, seek1Ms: 568024, seek2Frame: 8635, seek2Ms: 629270 };
try {
  const t0 = Date.now();
  out.readyMs = await openPage(cdp, out.url, { readyExpr: READY, readyTimeoutMs: 120000 });
  out.loadWall = Date.now() - t0;
  await cdp.eval('(' + sampler.toString() + ')()', { awaitPromise: false });
  await cdp.eval('window.__W4O.start("L5")', { awaitPromise: false });
  out.waitLoadMs = await waitFor(LOADED, 60000, 80);
  out.st0 = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)'); await sleep(800);
  await cdp.eval('window.__W4O.mark("afterSeek1")', { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedPlay1")', { awaitPromise: false });
  await sleep(2200);
  out.beforePause = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__W4O.mark("beforePauseClick")', { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedPause")', { awaitPromise: false });
  await sleep(700);
  out.afterPause = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(800);
  await cdp.eval('window.__W4O.mark("afterSeek2")', { awaitPromise: false });
  out.beforeResume = await cdp.eval(STATE, { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedResume")', { awaitPromise: false });
  await sleep(3000);
  out.taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
  await sleep(150);
  out.stEnd = await cdp.eval(STATE, { awaitPromise: false });
} catch (e) { out.error = String(e && e.stack || e); }
out.requests = col.requests.slice(from.req);
out.console = col.console.slice(from.console); out.exceptions = col.exceptions.slice(from.exceptions); out.logEntries = col.logEntries.slice(from.log); out.failedRequests = col.failedRequests.slice(from.failed);
saveEvidence(WORK, 'probe-optin-L5_pause_seek_resume.json', out);
console.log('[act] L5', out.error ? ('ERROR ' + out.error) : ('samples ' + out.taken.samples.length + ' marks ' + JSON.stringify(out.taken.marks) + ' readyMs ' + out.readyMs + ' waitLoadMs ' + out.waitLoadMs));
// compact inline analysis
if (!out.error) {
  const C = Object.fromEntries(out.taken.cols.map((c, i) => [c, i]));
  const S = out.taken.samples;
  const marks = out.taken.marks;
  const at = (name) => { const m = marks.find((x) => x[0] === name); return m ? m[1] : null; };
  const bounds = [['afterSeek1', 'clickedPlay1', 'paused1'], ['clickedPlay1', 'beforePauseClick', 'playing1'], ['clickedPause', 'afterSeek2', 'paused2'], ['afterSeek2', 'clickedResume', 'paused3'], ['clickedResume', 'END', 'playing2']];
  const phases = {};
  for (const [a, b, label] of bounds) {
    const lo = at(a), hi = b === 'END' ? Infinity : at(b);
    if (lo == null || hi == null) continue;
    const seg = S.filter((s) => s[C.wallMs] >= lo && s[C.wallMs] < hi);
    const run = seg.filter((s) => s[C.ctxState] === 'running' && typeof s[C.rmsDbfs] === 'number');
    const rms = run.map((s) => s[C.rmsDbfs]);
    const lin = rms.length ? rms.reduce((acc, d) => acc + 10 ** (d / 10), 0) / rms.length : null;
    phases[label] = { samples: seg.length, running: run.length, rmsMeanDb: lin != null ? Math.round(10 * Math.log10(lin) * 100) / 100 : null, rmsMaxDb: rms.length ? Math.round(Math.max(...rms) * 100) / 100 : null, soundingFrac60: rms.length ? Math.round(rms.filter((d) => d > -60).length / rms.length * 1000) / 1000 : null, bgmTracks: [...new Set(seg.map((s) => s[C.bgmTrack]).filter((v) => v))], activeMax: Math.max(...seg.map((s) => s[C.activeVoices] || 0)), playingUniq: [...new Set(seg.map((s) => s[C.playing]))] };
  }
  const playingSegs = S.filter((s) => s[C.playing] === 1 && s[C.ctxState] === 'running');
  const end = out.stEnd.rt, st = end.stats;
  const last = S[S.length - 1];
  const brief = {
    phases,
    stats: st, bgmEnd: end.bgm, ctxEnd: end.ctx, ac: out.stEnd.ac, rtProbe: out.stEnd.rtProbe, errors: end.errors, lastPausedSeek: end.lastPausedSeek, lastTick: end.lastTick,
    playingLast: { wallMs: last[C.wallMs], frame: last[C.frame], ctxMs: last[C.ctxMs], worldMs: last[C.worldMs], bgmTrack: last[C.bgmTrack], rmsDbfs: last[C.rmsDbfs], activeVoices: last[C.activeVoices], scheduled: last[C.scheduled], droppedLate: last[C.droppedLate], droppedCap: last[C.droppedCap], stopped: last[C.stopped], kept: last[C.kept] },
    pausedSeekBgms: out.stEnd.rt.bgm.lastStopReason || null,
    bgmStops: st.bgmStops, bgmStarts: st.bgmStarts, stopped: st.stopped, droppedLate: st.droppedLate, droppedCap: st.droppedVoiceCap,
    requests: { total: out.requests.length, sfx: [...new Set(out.requests.map((r) => { try { return new URL(r.url).pathname; } catch (_) { return r.url; } }).filter((p) => p.startsWith('/audio/sfx/')))].length },
    console: out.console.length, exceptions: out.exceptions.length, logs: out.logEntries.map((e) => ({ level: e.level, text: String(e.text).slice(0, 120), url: e.url })),
  };
  fs.writeFileSync(path.join(WORK, 'evidence', 'probe-optin-L5-summary.json'), JSON.stringify(brief, null, 1) + '\n');
  console.log(JSON.stringify(brief));
}
cdp.close();
process.exit(out.error ? 1 : 0);
