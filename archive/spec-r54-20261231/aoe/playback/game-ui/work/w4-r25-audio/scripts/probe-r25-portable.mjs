// W4-R25 headless probe: R24-based candidate (isolated :54491) vs untouched R24 control (:54492).
// Headless Chrome CDP (W4_CDP_PORT; default 9341). No production port, no headed Chrome, no GUI Chrome.
// W4_EV_PREFIX selects the evidence filename prefix (default 'probe-').
// Acts:
//   A0_control_default            control :54492/ (R24, no audio code)  -> baseline (no AudioContext; legacy <audio> preview)
//   A1_candidate_default          candidate :54491/ (no params)         -> default must stay legacy, no AudioContext, no plan/SFX fetch
//   A2_candidate_audio0           candidate :54491/?audio=0             -> explicit legacy
//   A3_audio1_pregesture          candidate :54491/?audio=1 load only   -> loadState ready, ctx suspended, rms -180 (no gesture)
//   A4_audio1_mix_C               ?audio=1 seek 8635 -> click play 8s   -> default-mix comparison window (R18 L3 window)
//   A5_audio1_pause_seek_resume   ?audio=1 seek 8100 play 2.2s -> pause 0.7s -> seek 8635 -> play 3s
//   A6_audio1_tracks_A_B_C_D      ?audio=1 four separate 4.5s windows   -> BGM state per track A/B/C/D
//   A7_runtime_enable             candidate / (default) -> api.setRealtimeAudioEnabled(true) -> seek 8635 -> click -> 4s
//   A8_audio1_sfx_only (bgm=0)    ?audio=1&bgm=0 -> 3s                 -> SFX alone produces signal (BGM off)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const CAND = 'http://127.0.0.1:54491';
const CTRL = 'http://127.0.0.1:54492';
const PLAN = JSON.parse(fs.readFileSync(path.join(WORK, 'audio-data', 'audio-plan.json'), 'utf8'));

const AC_INSTRUMENT = [
  '(function () {',
  '  if (window.__W4AC) return;',
  '  const A = { created: 0, resumed: 0, names: [], createdAt: null };',
  '  window.__W4AC = A;',
  "  ['AudioContext', 'webkitAudioContext'].forEach(function (name) {",
  '    const Orig = window[name];',
  "    if (typeof Orig !== 'function') return;",
  '    class W4AudioContext extends Orig {',
  '      constructor() { super(); A.created++; A.names.push(name); A.createdAt = A.createdAt || Math.round(performance.now()); }',
  '      resume() { A.resumed++; return super.resume(); }',
  '    }',
  '    try { window[name] = W4AudioContext; } catch (e) {}',
  '  });',
  '})();',
].join('\n');

function sampler() {
  if (window.__W4O) return 'exists';
  const COLS = ['wallMs', 'frame', 'worldMs', 'playing', 'ctxState', 'ctxMs', 'rmsDbfs', 'peakDbfs', 'activeVoices', 'bgmTrack', 'scheduled', 'kept', 'throttled', 'droppedLate', 'droppedCap', 'legacyPaused', 'legacyTime', 'legacyTrack', 'legacySrc', 'legacyPlays', 'acCreated', 'acResumed'];
  const O = {
    cols: COLS, timer: null, samples: [], marks: [], tag: '', err: null,
    start(tag) { this.stop(); this.samples = []; this.marks = []; this.tag = tag; this.timer = setInterval(() => this.tick(), 8); return true; },
    mark(name) { this.marks.push([name, Math.round(performance.now() * 10) / 10, this.samples.length]); return true; },
    tick() {
      try {
        const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return;
        const g = a.getState(); const m = a.getMusicState() || {};
        const w = window.W4RealtimeAudio; const c = w ? w.getClock() : null; const p = w ? w.getProbe() : null;
        const ac = window.__W4AC || {};
        this.samples.push([Math.round(performance.now() * 10) / 10, g.frame, g.timeMs, g.playing ? 1 : 0,
          c ? String(c.ctxState || '') : '', c && c.ctxMs != null ? c.ctxMs : null,
          p && p.rmsDbfs != null ? p.rmsDbfs : null, p && p.peakDbfs != null ? p.peakDbfs : null,
          c ? c.activeVoices : null, c ? (c.bgmTrack || '') : '',
          c ? c.scheduled : null, c ? c.kept : null, c ? c.throttled : null, c ? c.droppedLate : null, c ? c.droppedVoiceCap : null,
          m.paused ? 1 : 0, m.currentTime, m.currentTrack || '', m.src || '', m.plays || 0, ac.created || 0, ac.resumed || 0]);
        if (this.samples.length > 12000) this.samples.splice(0, 4000);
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
  const a = window.__GAME_UI__ && window.__GAME_UI__.api;
  if (!a) return { noApi: true };
  const g = a.getState();
  const m = a.getMusicState();
  const w = window.W4RealtimeAudio;
  let rt = null;
  try { if (w) { const s = w.getState(); rt = { version: s.version, mode: s.mode, optIn: s.optIn, enabled: s.enabled, ownsMusic: s.ownsMusic, mounted: s.mounted, gesture: s.gesture, loadState: s.loadState, loadError: s.loadError, load: s.load, plan: s.plan, ctx: s.ctx, nTrig: s.nTrig, bgm: s.bgm, activeVoices: s.voices && s.voices.active, maxVoicesSeen: s.voices && s.voices.maxSeen, stats: s.stats, errors: s.errors, ctxTransitions: s.ctxTransitions, cfg: s.cfg, musicOn: s.musicOn, bgmEnabled: s.bgmEnabled, sfxEnabled: s.sfxEnabled, clock: s.clock, lastTick: s.lastTick, lastPausedSeek: s.lastPausedSeek, lastVoices: (s.lastVoices||[]).slice(-8), dropsTotal: s.dropsTotal }; } } catch (e) { rt = { err: String(e) }; }
  return {
    frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, musicEnabled: g.musicEnabled, errors: g.errors,
    ready: g.ready, renders: g.renders, renderMsAvg: g.renderMsAvg, lastRenderMs: g.lastRenderMs,
    heap: g.heap, ap: { loadedImgs: g.ap.loadedImgs, failedImgs: g.ap.failedImgs, pixelsMB: g.ap.pixelsMB, peakPixelsMB: g.ap.peakPixelsMB },
    music: m, musicKeys: Object.keys(m),
    w4Type: typeof w, w4Version: w && w.version || null,
    apiHasRealtime: typeof a.getRealtimeAudioState === 'function',
    rt, rtProbe: (typeof a.getRealtimeAudioProbe === 'function') ? a.getRealtimeAudioProbe() : null,
    ac: window.__W4AC || null,
  };
})()`;

const cdp = await attachPage({ port: Number(process.env.W4_CDP_PORT || 9341), label: 'probe-r25', fresh: true });
const col = installCollectors(cdp);
await cdp.send('Page.enable');
await cdp.send('Network.enable');
await cdp.send('Runtime.enable');
await cdp.send('Log.enable');
await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: AC_INSTRUMENT });

function sliceFrom(arr, from) { return arr.slice(from); }
function counts() { return { console: col.console.length, exceptions: col.exceptions.length, log: col.logEntries.length, failed: col.failedRequests.length, req: col.requests.length }; }

async function waitFor(expr, timeoutMs = 45000, pollMs = 80) {
  const t0 = Date.now(); let last = null;
  for (;;) {
    try { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; } catch (e) { last = e; }
    if (Date.now() - t0 > timeoutMs) throw new Error('wait timeout ' + timeoutMs + ' :: ' + expr.slice(0, 120) + ' :: ' + (last && last.message));
    await sleep(pollMs);
  }
}

async function loadPage(url) {
  const from = counts();
  const t0 = Date.now();
  const readyMs = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  const loadWall = Date.now() - t0;
  await cdp.eval('(' + sampler.toString() + ')()', { awaitPromise: false });
  await cdp.eval('window.__W4O.start("load")', { awaitPromise: false });
  return { from, t0, readyMs, loadWall };
}

async function finishAct(name, url, ctx, extra, taken, stEnd) {
  await cdp.eval('window.__W4O.stop()', { awaitPromise: false });
  await sleep(150);
  const stFinal = await cdp.eval(STATE, { awaitPromise: false });
  const ev = {
    name, url, ...extra, readyMs: ctx.readyMs, loadWall: ctx.loadWall, taken, stEnd, stFinal,
    requests: sliceFrom(col.requests, ctx.from.req),
    console: sliceFrom(col.console, ctx.from.console), exceptions: sliceFrom(col.exceptions, ctx.from.exceptions),
    logEntries: sliceFrom(col.logEntries, ctx.from.log), failedRequests: sliceFrom(col.failedRequests, ctx.from.failed),
  };
  saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'probe-') + name + '.json', ev);
  const nR = taken ? taken.samples.filter((s) => s[4] === 'running').length : 0;
  console.log('[act]', name, 'samples', taken ? taken.samples.length : 0, 'running', nR, 'readyMs', ctx.readyMs, 'loadWall', ctx.loadWall);
  return ev;
}

async function shot(name) {
  try {
    const r = await cdp.send('Page.captureScreenshot', { format: 'png' });
    const f = path.join(WORK, 'evidence', (process.env.W4_EV_PREFIX || '') + 'screen-' + name + '.png');
    fs.writeFileSync(f, Buffer.from(r.data, 'base64'));
    return { file: f, bytes: fs.statSync(f).size };
  } catch (e) { return { error: String(e) }; }
}

const out = {};
try {
  // ---- A0 control default (R24 untouched, :54492) ----
  {
    const url = CTRL + '/';
    const ctx = await loadPage(url);
    const st0 = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(900);
    const stSeek = await cdp.eval(STATE, { awaitPromise: false });
    const canvasHash = await cdp.eval('document.getElementById("map").toDataURL("image/png").length + ":" + document.getElementById("map").toDataURL("image/png").slice(-200)');
    const s0 = await shot('A0_control_default');
    await cdp.eval('window.__W4O.start("A0")'); await cdp.eval('window.__W4O.mark("afterSeek")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(3000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A0_control_default = await finishAct('A0_control_default', url, ctx, { st0, stSeek, canvasHash, screenshot: s0 }, taken, stEnd);
  }
  // ---- A1 candidate default (no query) ----
  {
    const url = CAND + '/';
    const ctx = await loadPage(url);
    const st0 = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(900);
    const stSeek = await cdp.eval(STATE, { awaitPromise: false });
    const canvasHash = await cdp.eval('document.getElementById("map").toDataURL("image/png").length + ":" + document.getElementById("map").toDataURL("image/png").slice(-200)');
    const s0 = await shot('A1_candidate_default');
    await cdp.eval('window.__W4O.start("A1")'); await cdp.eval('window.__W4O.mark("afterSeek")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(3000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A1_candidate_default = await finishAct('A1_candidate_default', url, ctx, { st0, stSeek, canvasHash, screenshot: s0 }, taken, stEnd);
  }
  // ---- A2 candidate audio=0 ----
  {
    const url = CAND + '/?audio=0';
    const ctx = await loadPage(url);
    const st0 = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(600);
    await cdp.eval('window.__W4O.start("A2")');
    await clickElement(cdp, '#btn-play'); await sleep(2000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A2_candidate_audio0 = await finishAct('A2_candidate_audio0', url, ctx, { st0 }, taken, stEnd);
  }
  // ---- A3 audio=1 pre-gesture (load, no click) ----
  {
    const url = CAND + '/?audio=1';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__W4O.start("A3")');
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(1500);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A3_audio1_pregesture = await finishAct('A3_audio1_pregesture', url, ctx, { waitLoadMs, stLoaded }, taken, stEnd);
  }
  // ---- A4 audio=1 default mix 8s at frame 8635 (same window as R18 L3) ----
  {
    const url = CAND + '/?audio=1';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(900);
    const stSeek = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__W4O.start("A4")'); await cdp.eval('window.__W4O.mark("afterSeek")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(8000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A4_audio1_mix_C = await finishAct('A4_audio1_mix_C', url, ctx, { waitLoadMs, stLoaded, stSeek }, taken, stEnd);
  }
  // ---- A5 audio=1 pause -> seek -> resume ----
  {
    const url = CAND + '/?audio=1';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)'); await sleep(900);
    await cdp.eval('window.__W4O.start("A5")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("play1")'); await sleep(2200);
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("paused")'); await sleep(700);
    const stPaused = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await cdp.eval('window.__W4O.mark("seeked")'); await sleep(800);
    const stSeeked = await cdp.eval(STATE, { awaitPromise: false });
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("resumed")'); await sleep(3000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A5_audio1_pause_seek_resume = await finishAct('A5_audio1_pause_seek_resume', url, ctx, { waitLoadMs, stPaused, stSeeked }, taken, stEnd);
  }
  // ---- A6 four BGM tracks: A at frame 400 (~20s), B at 1900 (~100s), C at 8635 (629s), D at 9100 (~700s) ----
  {
    const wins = [
      { id: 'A', frame: 400 }, { id: 'B', frame: 1900 }, { id: 'C', frame: 8635 }, { id: 'D', frame: 9100 },
    ];
    const url = CAND + '/?audio=1';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const acts = {};
    for (const w of wins) {
      await cdp.eval('window.__GAME_UI__.api.seekFrame(' + w.frame + ')'); await sleep(700);
      const stSeek = await cdp.eval(STATE, { awaitPromise: false });
      await cdp.eval('window.__W4O.start("A6_' + w.id + '")');
      await cdp.eval('window.__W4O.mark("afterSeek")');
      await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(4500);
      await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("pausedAtEnd")'); await sleep(350);
      const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
      const stEnd = await cdp.eval(STATE, { awaitPromise: false });
      acts[w.id] = { frame: w.frame, stSeek, taken, stEnd };
      console.log('[act] A6_' + w.id, 'samples', taken.samples.length, 'bgm', stEnd.rt && stEnd.rt.bgm && stEnd.rt.bgm.trackId);
    }
    const ev = { name: 'A6_audio1_tracks_ABCD', url, waitLoadMs, acts, requests: sliceFrom(col.requests, ctx.from.req), console: sliceFrom(col.console, ctx.from.console), exceptions: sliceFrom(col.exceptions, ctx.from.exceptions), logEntries: sliceFrom(col.logEntries, ctx.from.log), failedRequests: sliceFrom(col.failedRequests, ctx.from.failed) };
    saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'probe-') + 'A6_audio1_tracks_ABCD.json', ev);
    out.A6_audio1_tracks_ABCD = ev;
  }
  // ---- A7 runtime enable from default page ----
  {
    const url = CAND + '/';
    const ctx = await loadPage(url);
    const stDefault = await cdp.eval(STATE, { awaitPromise: false });
    await sleep(1200);
    const stBefore = await cdp.eval(STATE, { awaitPromise: false });
    const enableReturn = await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioEnabled(true)', { awaitPromise: false });
    let waitLoadMs = null, waitErr = null;
    try { waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80); } catch (e) { waitErr = String(e && e.message || e); }
    const stEnabled = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(800);
    await cdp.eval('window.__W4O.start("A7")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(4000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A7_runtime_enable = await finishAct('A7_runtime_enable', url, ctx, { stDefault, stBefore, enableReturn, waitLoadMs, waitErr, stEnabled }, taken, stEnd);
  }
  // ---- A8 audio=1 sfx only (bgm=0) ----
  {
    const url = CAND + '/?audio=1&bgm=0';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(700);
    await cdp.eval('window.__W4O.start("A8")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(3000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A8_audio1_sfx_only = await finishAct('A8_audio1_sfx_only', url, ctx, { waitLoadMs, stLoaded }, taken, stEnd);
  }
} catch (e) {
  out.error = String(e && e.stack || e);
  console.error('[probe-r25] FAILED', e);
} finally {
  saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'probe-') + 'summary.json', {
    capturedAt: new Date().toISOString(), work: WORK, candidate: CAND, control: CTRL,
    plan: { schema: PLAN.schema, events: PLAN.events.length, triggers: PLAN.triggers.length, tracks: PLAN.tracks.map((t) => ({ id: t.id, durationS: t.durationS, worldStartMs: t.worldStartMs, worldEndMs: t.worldEndMs, rate: t.rate })) },
    acts: Object.fromEntries(Object.entries(out).filter(([k]) => k.startsWith('A')).map(([k, v]) => [k, { name: k, url: v.url, readyMs: v.readyMs ?? null, loadWall: v.loadWall ?? null, waitLoadMs: v.waitLoadMs ?? null }])),
    error: out.error || null,
  });
  console.log('[probe-r25] DONE', out.error ? ('error=' + out.error) : Object.keys(out).join(','));
  cdp.close();
  process.exit(out.error ? 1 : 0);
}
