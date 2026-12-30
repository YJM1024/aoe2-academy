// W4-R18 opt-in verification probe (headless Chrome CDP 9333 only; isolated work dir).
// Acts:
//   L0_baseline_default     production c6 control server :54490, no params, seekFrame(800) -> click play -> 2.5s
//   L1_candidate_default    candidate :54488, no params (must stay legacy <audio> preview), same steps
//   L2_candidate_audio0     candidate :54488/?audio=0 (must stay legacy), same steps
//   L3_candidate_audio1     candidate :54488/?audio=1 (opt-in Web Audio engine), wait plan load -> seekFrame(8635) -> click -> 8s
//   L4_candidate_runtime_on candidate :54488/ (default legacy) -> api.setRealtimeAudioEnabled(true) at runtime -> seekFrame(8635) -> click -> 4s
// Raw evidence only; analysis lives in scripts/analyze-optin.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = 'http://127.0.0.1:54488';
const CONTROL = 'http://127.0.0.1:54490';
const SHORT_MS = 2500;
const L3_MS = Number(process.env.W4_L3_MS || 8000);
const L4_MS = Number(process.env.W4_L4_MS || 4000);
const L3_SEEK = 8635;
const L4_SEEK = 8635;

const plan = JSON.parse(fs.readFileSync(path.join(WORK, 'audio-data', 'audio-plan.json'), 'utf8'));
const GATED_MEDIA = plan.events.map((e) => String(e.mediaId).toLowerCase());
const GATED_HEX = plan.events.map((e) => e.eventHex);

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
  if (window.__W4O) return 'exists';
  const COLS = ['wallMs', 'frame', 'timeMs', 'playing', 'musicPlaying', 'currentTime', 'targetFileS', 'track', 'currentTrack', 'src', 'plays', 'seeks', 'switches', 'paused', 'readyState', 'networkState', 'error', 'userGesture', 'hasRealtimeKey', 'acCreated', 'acResumed', 'ctxState', 'ctxMs', 'worldMs', 'rmsDbfs', 'activeVoices', 'bgmTrack', 'scheduled', 'droppedLate', 'droppedCap', 'throttled', 'kept'];
  const O = {
    cols: COLS, timer: null, samples: [], marks: [], tag: '', err: null,
    start(tag) { this.stop(); this.samples = []; this.marks = []; this.tag = tag; this.timer = setInterval(() => this.tick(), 8); return true; },
    mark(name) { this.marks.push([name, Math.round(performance.now() * 10) / 10, this.samples.length]); return true; },
    tick() {
      try {
        const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return;
        const g = a.getState(); const m = a.getMusicState() || {};
        let c = null, p = null; const w = window.W4RealtimeAudio;
        if (w && typeof w.getClock === 'function') { try { c = w.getClock(); p = w.getProbe(); } catch (e) { this.err = String(e && e.message || e); } }
        const ac = window.__W4AC || { created: null, resumed: null };
        this.samples.push([Math.round(performance.now() * 10) / 10, g.frame, g.timeMs, g.playing ? 1 : 0, m.playing ? 1 : 0, m.currentTime, m.targetFileS, m.track || '', m.currentTrack || '', m.src || '', m.plays || 0, m.seeks || 0, m.switches || 0, m.paused ? 1 : 0, m.readyState, m.networkState, String(m.error || ''), m.userGesture ? 1 : 0, Object.prototype.hasOwnProperty.call(m, 'realtime') ? 1 : 0, ac.created, ac.resumed, c ? String(c.ctxState || '') : '', c && c.ctxMs != null ? c.ctxMs : null, c && c.worldMs != null ? c.worldMs : null, p && p.rmsDbfs != null ? p.rmsDbfs : null, c ? c.activeVoices : null, c ? (c.bgmTrack || '') : '', c ? c.scheduled : null, c ? c.droppedLate : null, c ? c.droppedVoiceCap : null, c ? c.throttled : null, c ? c.kept : null]);
        if (this.samples.length > 6000) this.samples.splice(0, 1000);
      } catch (e) { this.err = String(e && e.message || e); }
    },
    stop() { if (this.timer) clearInterval(this.timer); this.timer = null; return this.samples.length; },
    take() { this.stop(); return { tag: this.tag, cols: COLS, marks: this.marks, samples: this.samples, err: this.err || null }; },
  };
  window.__W4O = O;
  return 'installed';
}

const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ENGINE_LOADED = "window.W4RealtimeAudio && typeof window.W4RealtimeAudio.getState === 'function' && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState)";

const STATE = `(() => {
  const a = window.__GAME_UI__.api;
  const g = a.getState();
  const m = a.getMusicState();
  const rt = (typeof a.getRealtimeAudioState === 'function') ? a.getRealtimeAudioState() : null;
  const w = window.W4RealtimeAudio;
  const slim = rt ? {
    mode: rt.mode, optIn: rt.optIn, enabled: rt.enabled, ownsMusic: rt.ownsMusic, mounted: rt.mounted, gesture: rt.gesture,
    loadState: rt.loadState, loadError: rt.loadError, ctx: rt.ctx, nTrig: rt.nTrig, stats: rt.stats,
    bgm: rt.bgm, activeVoices: rt.voices && rt.voices.active, errors: rt.errors, plan: rt.plan,
    only: rt.only, cfg: rt.cfg, planUrl: rt.planUrl, musicOn: rt.musicOn,
  } : null;
  return {
    frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, musicEnabled: g.musicEnabled, errors: g.errors,
    music: m, musicKeys: Object.keys(m), musicJson: JSON.stringify(m),
    w4Type: typeof w, w4Version: w && w.version || null,
    apiHasRealtime: typeof a.getRealtimeAudioState === 'function',
    apiHasRuntimeEnable: typeof a.setRealtimeAudioEnabled === 'function',
    rt: slim,
    rtProbe: (typeof a.getRealtimeAudioProbe === 'function') ? a.getRealtimeAudioProbe() : null,
    ac: window.__W4AC || null,
  };
})()`;

const cdp = await attachPage({ port: 9333, label: 'probe-optin', fresh: true });
const col = installCollectors(cdp);
await cdp.send('Page.enable');
await cdp.send('Network.enable');
await cdp.send('Runtime.enable');
await cdp.send('Log.enable');
await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: AC_INSTRUMENT });

const consoleStart = { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length };
function sliceFrom(arr, from) { return arr.slice(from); }

async function waitFor(expr, timeoutMs = 45000, pollMs = 80) {
  const t0 = Date.now(); let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > timeoutMs) throw new Error('wait timeout ' + timeoutMs + ' :: ' + expr.slice(0, 120) + ' :: ' + (last && last.message));
    await sleep(pollMs);
  }
}

async function installSampler() {
  await cdp.eval('(' + sampler.toString() + ')()', { awaitPromise: false });
  await cdp.eval('window.__W4O.start("pending")', { awaitPromise: false });
}

async function legacyAct(name, url) {
  const from = { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length };
  const t0 = Date.now();
  const readyMs = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  const loadWall = Date.now() - t0;
  await installSampler();
  const st0 = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__GAME_UI__.api.seekFrame(800)');
  await sleep(900);
  await cdp.eval('window.__W4O.mark("afterSeek")', { awaitPromise: false });
  const stSeek = await cdp.eval(STATE, { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedPlay")', { awaitPromise: false });
  await sleep(SHORT_MS);
  const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
  await sleep(150);
  const stEnd = await cdp.eval(STATE, { awaitPromise: false });
  const ev = {
    name, url, kind: 'legacy', seekFrame: 800, seekMs: 40148, playMs: SHORT_MS, readyMs, loadWall, st0, stSeek, stEnd, taken,
    requests: sliceFrom(col.requests, from.req),
    console: sliceFrom(col.console, from.console), exceptions: sliceFrom(col.exceptions, from.exceptions), logEntries: sliceFrom(col.logEntries, from.log), failedRequests: sliceFrom(col.failedRequests, from.failed),
  };
  saveEvidence(WORK, 'probe-optin-' + name + '.json', ev);
  console.log('[act]', name, 'samples', taken.samples.length, 'marks', JSON.stringify(taken.marks), 'readyMs', readyMs);
  return ev;
}

async function optinAct(name, url, { seekFrame, playMs }) {
  const from = { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length };
  const t0 = Date.now();
  const readyMs = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  const loadWall = Date.now() - t0;
  await installSampler();
  const st0 = await cdp.eval(STATE, { awaitPromise: false });
  const waitLoadMs = await waitFor(ENGINE_LOADED, 60000, 80);
  const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__GAME_UI__.api.seekFrame(' + seekFrame + ')');
  await sleep(900);
  await cdp.eval('window.__W4O.mark("afterSeek")', { awaitPromise: false });
  const stSeek = await cdp.eval(STATE, { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedPlay")', { awaitPromise: false });
  await sleep(playMs);
  const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
  await sleep(150);
  const stEnd = await cdp.eval(STATE, { awaitPromise: false });
  const ev = {
    name, url, kind: 'optin', seekFrame, seekMs: 629270, playMs, readyMs, loadWall, waitLoadMs, st0, stLoaded, stSeek, stEnd, taken,
    requests: sliceFrom(col.requests, from.req),
    console: sliceFrom(col.console, from.console), exceptions: sliceFrom(col.exceptions, from.exceptions), logEntries: sliceFrom(col.logEntries, from.log), failedRequests: sliceFrom(col.failedRequests, from.failed),
  };
  saveEvidence(WORK, 'probe-optin-' + name + '.json', ev);
  console.log('[act]', name, 'samples', taken.samples.length, 'marks', JSON.stringify(taken.marks), 'readyMs', readyMs, 'waitLoadMs', waitLoadMs);
  return ev;
}

async function runtimeAct(name, url, { seekFrame, playMs }) {
  const from = { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length };
  const t0 = Date.now();
  const readyMs = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  const loadWall = Date.now() - t0;
  await installSampler();
  const st0 = await cdp.eval(STATE, { awaitPromise: false });
  await sleep(1500); // default page: must remain legacy with no AudioContext across time
  const stBeforeEnable = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__W4O.mark("beforeEnable")', { awaitPromise: false });
  const enableReturn = await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioEnabled(true)', { awaitPromise: false });
  let waitLoadMs = null, waitLoadError = null;
  try { waitLoadMs = await waitFor(ENGINE_LOADED, 60000, 80); } catch (e) { waitLoadError = String(e && e.message || e); }
  const stEnabled = await cdp.eval(STATE, { awaitPromise: false });
  await cdp.eval('window.__GAME_UI__.api.seekFrame(' + seekFrame + ')');
  await sleep(900);
  await cdp.eval('window.__W4O.mark("afterSeek")', { awaitPromise: false });
  const stSeek = await cdp.eval(STATE, { awaitPromise: false });
  await clickElement(cdp, '#btn-play');
  await cdp.eval('window.__W4O.mark("clickedPlay")', { awaitPromise: false });
  await sleep(playMs);
  const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
  await sleep(150);
  const stEnd = await cdp.eval(STATE, { awaitPromise: false });
  const ev = {
    name, url, kind: 'runtime', seekFrame, seekMs: 629270, playMs, readyMs, loadWall, enableReturn, waitLoadMs, waitLoadError,
    st0, stBeforeEnable, stEnabled, stSeek, stEnd, taken,
    requests: sliceFrom(col.requests, from.req),
    console: sliceFrom(col.console, from.console), exceptions: sliceFrom(col.exceptions, from.exceptions), logEntries: sliceFrom(col.logEntries, from.log), failedRequests: sliceFrom(col.failedRequests, from.failed),
  };
  saveEvidence(WORK, 'probe-optin-' + name + '.json', ev);
  console.log('[act]', name, 'samples', taken.samples.length, 'marks', JSON.stringify(taken.marks), 'readyMs', readyMs, 'enableReturn', JSON.stringify(enableReturn), 'waitLoadMs', waitLoadMs, waitLoadError || '');
  return ev;
}

const out = {};
try {
  out.L0_baseline_default = await legacyAct('L0_baseline_default', CONTROL + '/');
  out.L1_candidate_default = await legacyAct('L1_candidate_default', BASE + '/');
  out.L2_candidate_audio0 = await legacyAct('L2_candidate_audio0', BASE + '/?audio=0');
  out.L3_candidate_audio1 = await optinAct('L3_candidate_audio1', BASE + '/?audio=1', { seekFrame: L3_SEEK, playMs: L3_MS });
  out.L4_candidate_runtime_on = await runtimeAct('L4_candidate_runtime_on', BASE + '/', { seekFrame: L4_SEEK, playMs: L4_MS });
} catch (e) {
  out.error = String(e && e.stack || e);
  console.error('[probe-optin] FAILED', e);
} finally {
  const consoleEv = {
    console: sliceFrom(col.console, consoleStart.console), exceptions: sliceFrom(col.exceptions, consoleStart.exceptions), logEntries: sliceFrom(col.logEntries, consoleStart.log), failedRequests: sliceFrom(col.failedRequests, consoleStart.failed),
    requestsTotal: col.requests.length,
  };
  saveEvidence(WORK, 'probe-optin-console.json', consoleEv);
  saveEvidence(WORK, 'probe-optin-results.json', { capturedAt: new Date().toISOString(), work: WORK, base: BASE, control: CONTROL, gatedMediaIds: GATED_MEDIA, gatedEventHex: GATED_HEX, acts: Object.fromEntries(Object.entries(out).filter(([k]) => k.startsWith('L')).map(([k, v]) => [k, { name: v.name, url: v.url, kind: v.kind, readyMs: v.readyMs, waitLoadMs: v.waitLoadMs ?? null, playMs: v.playMs, seekFrame: v.seekFrame }])), error: out.error || null });
  console.log('[probe-optin] DONE', out.error ? ('error=' + out.error) : Object.keys(out).join(','));
  cdp.close();
  process.exit(out.error ? 1 : 0);
}
