// W4-R25 event-rules headless probe: R25 candidate app + (A) R19-B present-only rebased plan cap48
// vs (B) R25 canonical R18 plan (cap24, 21 pinned events). Isolated servers on own ports 54493/54494,
// own headless Chrome (CDP 9347), own Chrome profile. No production port, no GUI Chrome.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const CDP_PORT = Number(process.env.W4_CDP_PORT || 9347);
const BASE_B = 'http://127.0.0.1:54493';
const BASE_R25 = 'http://127.0.0.1:54494';
const SEEK = 8635;
const PLAY_MS = Number(process.env.W4_PLAY_MS || 8000);
const ONLY = (process.env.W4_ONLY || '').split(',').filter(Boolean);

const AC_INSTRUMENT = [
  '(function () {',
  '  if (window.__W4AC) return;',
  '  const A = { created: 0, resumed: 0, names: [], lastAt: null, createdAt: null };',
  '  window.__W4AC = A;',
  "  ['AudioContext', 'webkitAudioContext'].forEach(function (name) {",
  '    const Orig = window[name];',
  "    if (typeof Orig !== 'function') return;",
  '    class W4AudioContext extends Orig {',
  '      constructor() { super(); A.created++; A.names.push(name); A.lastAt = Math.round(performance.now()); A.createdAt = A.createdAt || A.lastAt; }',
  '      resume() { A.resumed++; return super.resume(); }',
  '    }',
  '    try { window[name] = W4AudioContext; } catch (e) {}',
  '  });',
  '})();',
].join('\n');

function sampler() {
  if (window.__W4P) return 'exists';
  const COLS = ['wallMs', 'ctxMs', 'ctxState', 'worldMs', 'frame', 'rmsDbfs', 'peakDbfs', 'active', 'scheduled', 'ended', 'stopped', 'maxVoicesSeen', 'throttled', 'droppedVoiceCap', 'droppedLate', 'droppedNoBuffer', 'kept', 'nextIdx'];
  const O = {
    cols: COLS, timer: null, samples: [], marks: [], pool: {}, tag: '', err: null,
    start(tag) { this.stop(); this.samples = []; this.marks = []; this.pool = {}; this.tag = tag; this.timer = setInterval(() => this.tick(), 8); return true; },
    mark(name) { this.marks.push([name, Math.round(performance.now() * 10) / 10, this.samples.length]); return true; },
    tick() {
      try {
        const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return;
        const w = window.W4RealtimeAudio; if (!w || typeof w.getState !== 'function') return;
        const g = a.getState(); const st = w.getState(); const c = w.getClock(); const p = w.getProbe();
        const s = st.stats;
        this.samples.push([Math.round(performance.now() * 10) / 10, c && c.ctxMs != null ? c.ctxMs : null, c ? String(c.ctxState || '') : '', c && c.worldMs != null ? c.worldMs : null, g.frame, p && p.rmsDbfs != null ? p.rmsDbfs : null, p && p.peakDbfs != null ? p.peakDbfs : null, st.voices.active, s.scheduled, s.ended, s.stopped, st.voices.maxSeen, s.throttled, s.droppedVoiceCap, s.droppedLate, s.droppedNoBuffer, s.kept, st.nextIdx]);
        const lv = st.lastVoices || [];
        for (const v of lv) {
          const prev = this.pool[v.id];
          if (!prev) {
            this.pool[v.id] = { id: v.id, eventHex: v.eventHex, mediaId: v.mediaId, frame: v.frame, trigT: v.trigT, idealLeadMs: v.idealLeadMs, ctxStartMs: v.ctxStartMs, ctxNowMs: v.ctxNowMs, wallAtSchedule: v.wallAtSchedule, durationMs: v.durationMs, schedulingErrorMs: v.schedulingErrorMs, ended: !!v.ended, stopped: !!v.stopped, stopReason: v.stopReason || null, endedAtWall: v.endedAtWall || null, endedAtCtxMs: v.endedAtCtxMs != null ? v.endedAtCtxMs : null, firstSeenAt: Math.round(performance.now() * 10) / 10 };
          } else {
            if (v.ended && !prev.ended) { prev.ended = true; prev.endedAtWall = v.endedAtWall || prev.endedAtWall; prev.endedAtCtxMs = v.endedAtCtxMs != null ? v.endedAtCtxMs : prev.endedAtCtxMs; }
            if (v.stopped && !prev.stopped) { prev.stopped = true; prev.stopReason = v.stopReason || prev.stopReason; }
          }
        }
        if (this.samples.length > 20000) this.samples.splice(0, 5000);
      } catch (e) { this.err = String(e && e.message || e); }
    },
    stop() { if (this.timer) clearInterval(this.timer); this.timer = null; return this.samples.length; },
    take() { this.stop(); return { tag: this.tag, cols: COLS, marks: this.marks, samples: this.samples, voices: Object.values(this.pool).sort((a, b) => a.id - b.id), err: this.err || null }; },
  };
  window.__W4P = O;
  return 'installed';
}

const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ENGINE_LOADED = "window.W4RealtimeAudio && typeof window.W4RealtimeAudio.getState === 'function' && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState)";

const STATE = `(() => {
  const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return { noApi: true };
  const g = a.getState(); const m = a.getMusicState(); const w = window.W4RealtimeAudio;
  let rt = null;
  try { if (w) { const s = w.getState(); rt = { version: s.version, mode: s.mode, optIn: s.optIn, enabled: s.enabled, ownsMusic: s.ownsMusic, mounted: s.mounted, gesture: s.gesture, loadState: s.loadState, loadError: s.loadError, load: s.load, plan: s.plan, planUrl: s.planUrl, ctx: s.ctx, nTrig: s.nTrig, bgm: s.bgm, activeVoices: s.voices && s.voices.active, maxVoicesSeen: s.voices && s.voices.maxSeen, stats: s.stats, errors: s.errors, cfg: s.cfg, clock: s.clock, lastTick: s.lastTick, lastVolPeek: (s.lastVoices||[]).slice(-8), dropsTotal: s.dropsTotal, drops: (s.drops||[]).slice(-12) }; } } catch (e) { rt = { err: String(e) }; }
  return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, ready: g.ready, errors: g.errors && g.errors.length, music: { paused: m.paused, currentTrack: m.currentTrack, realtime: m.realtime }, rt };
})()`;

const cdp = await attachPage({ port: CDP_PORT, label: 'probe-b', fresh: false });
const col = installCollectors(cdp);
await cdp.send('Page.enable'); await cdp.send('Network.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable');
await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: AC_INSTRUMENT });

function counts() { return { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length }; }
const slice = (a, n) => a.slice(n);

async function waitFor(expr, timeoutMs = 60000, pollMs = 80) {
  const t0 = Date.now(); let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > timeoutMs) throw new Error('wait timeout ' + timeoutMs + ' :: ' + expr.slice(0, 120) + ' :: ' + (last && last.message));
    await sleep(pollMs);
  }
}

const ACTS = [
  { name: 'B_cap48', url: BASE_B + '/?audio=1' },
  { name: 'R25_default_cap24', url: BASE_R25 + '/?audio=1' },
];

const results = [];
for (const def of ACTS) {
  if (ONLY.length && !ONLY.includes(def.name)) continue;
  const from = counts();
  const t0 = Date.now();
  let act = { name: def.name, url: def.url, seekFrame: SEEK, playMs: PLAY_MS, startedAt: new Date().toISOString() };
  try {
    act.readyMs = await openPage(cdp, def.url, { readyExpr: READY, readyTimeoutMs: 180000 });
    act.loadWallMs = Date.now() - t0;
    await cdp.eval('(' + sampler.toString() + ')()', { awaitPromise: false });
    await cdp.eval('window.__W4P.start(' + JSON.stringify(def.name) + ')', { awaitPromise: false });
    act.st0 = await cdp.eval(STATE, { awaitPromise: false });
    const tLoad0 = Date.now();
    act.waitLoadMs = await waitFor(ENGINE_LOADED, 180000, 100);
    act.stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    act.loadObservedMs = Date.now() - tLoad0;
    await cdp.eval('window.__GAME_UI__.api.seekFrame(' + SEEK + ')');
    await sleep(900);
    await cdp.eval('window.__W4P.mark("afterSeek")', { awaitPromise: false });
    act.stSeek = await cdp.eval(STATE, { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clickedPlay")', { awaitPromise: false });
    try { act.playingWaitMs = await waitFor('window.__GAME_UI__.api.getState().playing === true', 5000, 30); } catch (e) { act.playingWaitError = String(e && e.message || e); }
    await cdp.eval('window.__W4P.mark("playing")', { awaitPromise: false });
    await sleep(PLAY_MS);
    act.taken = await cdp.eval('window.__W4P.take()', { awaitPromise: false });
    await sleep(200);
    act.stEnd = await cdp.eval(STATE, { awaitPromise: false });
    try { await clickElement(cdp, '#btn-play'); } catch (e) { act.pauseClickError = String(e && e.message || e); }
    await sleep(450);
    act.stPaused = await cdp.eval(STATE, { awaitPromise: false });
    act.finishedAt = new Date().toISOString();
    act.totalMs = Date.now() - t0;
  } catch (e) {
    act.error = String(e && e.stack || e);
    console.error('[act] FAILED', def.name, e);
    try { act.stFail = await cdp.eval(STATE, { awaitPromise: false }); } catch (_) {}
  }
  act.console = slice(col.console, from.console);
  act.exceptions = slice(col.exceptions, from.exceptions);
  act.logEntries = slice(col.logEntries, from.log);
  act.failedRequests = slice(col.failedRequests, from.failed);
  act.requests = slice(col.requests, from.req);
  saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'probe-') + def.name + '.json', act);
  results.push({ name: def.name, error: act.error || null, readyMs: act.readyMs, waitLoadMs: act.waitLoadMs, loadState: act.stLoaded && act.stLoaded.rt && act.stLoaded.rt.loadState, scheduled: act.stEnd && act.stEnd.rt && act.stEnd.rt.stats.scheduled, samples: act.taken && act.taken.samples ? act.taken.samples.length : null, voices: act.taken && act.taken.voices ? act.taken.voices.length : null, exceptions: act.exceptions.length, failed: act.failedRequests.length });
  console.log('[act]', def.name, JSON.stringify(results[results.length - 1]));
  if (act.error) break;
}
fs.writeFileSync(path.join(WORK, 'evidence', (process.env.W4_EV_PREFIX || 'probe-') + 'summary.json'), JSON.stringify({ schema: 'aoe2de-w4-r25-event-rules-headless/1', capturedAt: new Date().toISOString(), cdpPort: CDP_PORT, acts: results, consoleTotal: col.console.length, exceptionsTotal: col.exceptions.length, failedRequestsTotal: col.failedRequests.length }, null, 1) + '\n');
cdp.close();
