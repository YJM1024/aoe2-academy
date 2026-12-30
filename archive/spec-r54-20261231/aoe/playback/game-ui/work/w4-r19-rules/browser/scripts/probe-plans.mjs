// W4-R19 isolated headless acceptance probe: R18-v2 WebAudio engine copy (candidate/r18v2-copy) +
// candidate A (full-HIRC pure-data plan) and candidate B (present-only pure-data plan), same 8 s window
// (frame 8635 -> 8685) as R18 L3, plus an A ?voices=48 sensitivity arm. Headless Chrome only.
// Never touches production :54420 or the R18 original candidate (uses an independent copy).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const EVID = path.join(WORK, 'evidence');
const CDP_PORT = Number(process.env.W4R19_CDP_PORT || 9347);
const BASE = process.env.W4R19_BASE || 'http://127.0.0.1:54788';
const PLANS = process.env.W4R19_PLANS || 'http://127.0.0.1:54799';
const SEEK = 8635;
const PLAY_MS = Number(process.env.W4R19_PLAY_MS || 8000);

const ACTS = [
  { name: 'R18_default_plan', url: BASE + '/?audio=1', kind: 'r18',
    plan: null },
  { name: 'B_present_only', url: BASE + '/?audio=1&plan=' + encodeURIComponent(PLANS + '/audio-plan-v2b-present-only.json'), kind: 'B',
    plan: 'B' },
  { name: 'A_pure_data', url: BASE + '/?audio=1&plan=' + encodeURIComponent(PLANS + '/audio-plan-v2-pure-data.json'), kind: 'A',
    plan: 'A' },
  { name: 'A_pure_data_voices48', url: BASE + '/?audio=1&voices=48&plan=' + encodeURIComponent(PLANS + '/audio-plan-v2-pure-data.json'), kind: 'A', plan: 'A' },
];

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

const COLS = ['wallMs', 'ctxMs', 'ctxState', 'worldMs', 'frame', 'rmsDbfs', 'peakDbfs', 'active', 'scheduled', 'ended', 'stopped', 'maxVoicesSeen', 'throttled', 'droppedVoiceCap', 'droppedLate', 'droppedNoBuffer', 'kept', 'nextIdx'];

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
  const a = window.__GAME_UI__.api;
  const g = a.getState();
  const w = window.W4RealtimeAudio;
  const rt = (w && typeof w.getState === 'function') ? w.getState() : null;
  const slim = rt ? {
    version: rt.version, mode: rt.mode, optIn: rt.optIn, enabled: rt.enabled, ownsMusic: rt.ownsMusic, mounted: rt.mounted, gesture: rt.gesture,
    loadState: rt.loadState, loadError: rt.loadError, load: rt.load, cfg: rt.cfg, only: rt.only, planUrl: rt.planUrl, plan: rt.plan,
    nTrig: rt.nTrig, nextIdx: rt.nextIdx, cursorMs: rt.cursorMs, ctx: rt.ctx, playing: rt.playing,
    anchor: rt.anchor, speed: rt.speed,
    voices: rt.voices, stats: rt.stats, errors: rt.errors, drops: rt.drops, dropsTotal: rt.dropsTotal,
    lastTick: rt.lastTick, bgm: rt.bgm,
    lastVoices: rt.lastVoices,
  } : null;
  let eventsSlim = null;
  try {
    const p = w && w.plan && w.plan();
    if (p && Array.isArray(p.events)) eventsSlim = p.events.map((e) => ({ idx: e.idx, eventHex: e.eventHex, mediaId: e.mediaId, wavUrl: e.wavUrl, durationS: e.durationS, origIdx: e.origIdx, present: e.present, gainDb: e.gainDb }));
  } catch (e) {}
  return {
    frame: g.frame, timeMs: g.timeMs, playing: g.playing, ready: g.ready, speed: g.speed, errorsApp: g.errors || null,
    musicEnabled: g.musicEnabled,
    w4Type: typeof w, w4Version: w && w.version || null,
    planSummary: rt && rt.plan || null,
    planUrl: rt && rt.planUrl || null,
    eventsCount: eventsSlim ? eventsSlim.length : null,
    triggerCount: (w && w.plan && w.plan() && w.plan().triggerCount) || null,
    eventsSlim,
    rt: slim,
    ac: window.__W4AC || null,
    probeNow: (w && typeof w.getProbe === 'function') ? w.getProbe() : null,
    clockNow: (w && typeof w.getClock === 'function') ? w.getClock() : null,
    sampler: window.__W4P ? { samples: window.__W4P.samples.length, voices: Object.keys(window.__W4P.pool).length, err: window.__W4P.err || null } : null,
  };
})()`;

const cdp = await attachPage({ port: CDP_PORT, label: 'probe-plans', fresh: false });
const col = installCollectors(cdp);
await cdp.send('Page.enable');
await cdp.send('Network.enable');
await cdp.send('Runtime.enable');
await cdp.send('Log.enable');
await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: AC_INSTRUMENT });

function sliceFrom(arr, from) { return arr.slice(from); }
function snapshot() { return { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length }; }

async function waitFor(expr, timeoutMs = 45000, pollMs = 80) {
  const t0 = Date.now(); let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > timeoutMs) throw new Error('wait timeout ' + timeoutMs + ' :: ' + expr.slice(0, 120) + ' :: ' + (last && last.message));
    await sleep(pollMs);
  }
}

async function installSampler(tag) {
  await cdp.eval('(' + sampler.toString() + ')()', { awaitPromise: false });
  await cdp.eval('window.__W4P.start(' + JSON.stringify(tag) + ')', { awaitPromise: false });
}

const results = [];
for (const def of ACTS) {
  const from = snapshot();
  const t0 = Date.now();
  let act = { name: def.name, kind: def.kind, url: def.url, seekFrame: SEEK, playMs: PLAY_MS, startedAt: new Date().toISOString() };
  try {
    const readyMs = await openPage(cdp, def.url, { readyExpr: READY, readyTimeoutMs: 180000 });
    act.readyMs = readyMs;
    act.loadWallMs = Date.now() - t0;
    await installSampler(def.name);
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
    // pause via the same play button (toggle) to observe stopAllVoices/stopped accounting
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
  act.console = sliceFrom(col.console, from.console);
  act.exceptions = sliceFrom(col.exceptions, from.exceptions);
  act.logEntries = sliceFrom(col.logEntries, from.log);
  act.failedRequests = sliceFrom(col.failedRequests, from.failed);
  act.requests = sliceFrom(col.requests, from.req);
  fs.mkdirSync(EVID, { recursive: true });
  const f = path.join(EVID, 'probe-plans-' + def.name + '.json');
  fs.writeFileSync(f, JSON.stringify(act, null, 1) + '\n');
  results.push({ name: def.name, kind: def.kind, error: act.error || null, readyMs: act.readyMs, waitLoadMs: act.waitLoadMs, loadState: act.stLoaded && act.stLoaded.rt && act.stLoaded.rt.loadState, scheduled: act.stEnd && act.stEnd.rt && act.stEnd.rt.stats.scheduled, samples: act.taken && act.taken.samples ? act.taken.samples.length : null, voices: act.taken && act.taken.voices ? act.taken.voices.length : null, exceptions: act.exceptions.length, console: act.console.length, failed: act.failedRequests.length });
  console.log('[act]', def.name, JSON.stringify(results[results.length - 1]));
  if (act.error) break;
}

const summary = { schema: 'aoe2de-w4-r19-headless-acceptance/1', capturedAt: new Date().toISOString(), cdpPort: CDP_PORT, base: BASE, plans: PLANS, seekFrame: SEEK, playMs: PLAY_MS, acts: results,
  consoleTotal: col.console.length, exceptionsTotal: col.exceptions.length, failedRequestsTotal: col.failedRequests.length };
fs.writeFileSync(path.join(EVID, 'probe-plans-summary.json'), JSON.stringify(summary, null, 1) + '\n');
// console/exception tail for the whole run (diagnostics)
fs.writeFileSync(path.join(EVID, 'probe-plans-console.json'), JSON.stringify({ console: col.console, exceptions: col.exceptions, logEntries: col.logEntries, failedRequests: col.failedRequests, requestsTotal: col.requests.length }, null, 1) + '\n');
console.log('[probe-plans] DONE', JSON.stringify({ acts: results.map((r) => r.name + ':' + (r.error ? 'ERROR' : 'ok')) }));
cdp.close();
process.exit(results.some((r) => r.error) ? 1 : 0);
