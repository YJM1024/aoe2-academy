// W4-R27 headless probe: rebased candidates on the CURRENT production default (app.js 20d152b9).
// Ports come from env: W4_CDP_PORT (default 9351), W4_PORT_CTRL (54501, untouched current prod copy),
// W4_PORT_LEGACY (54502, candidate/legacy = R25 opt-in engine 3f72d5cd, default stays legacy),
// W4_PORT_PROMOTE (54503, candidate/promote = w4-r27-promote-1, DEFAULT ON, bgmload lazy).
// Headless Chrome only, private profile, --disable-audio-output (null sink) => ELECTRONIC evidence only.
// W4_EV_PREFIX selects the evidence filename prefix (default 'r27-').
// Acts (9):
//   A0_control_default           control /                 prod 20d152b9 baseline (no audio code, legacy <audio>)
//   A1_legacy_candidate_default  legacy /                  default no-param must stay legacy (0 AudioContext, 0 audio-plan/sfx)
//   A2_legacy_candidate_audio1   legacy /?audio=1           opt-in enable on the rebased legacy candidate (default mix C 8s)
//   A3_promote_default_pregesture promote /                 no-param = Web Audio ON; load only -> ctx suspended, rms -180
//   A4_promote_default_mix_C     promote /                  default ON: seek 8635 + click play 8s -> compare with R25 A4
//   A5_promote_pause_seek_resume promote /                  default ON pause/seek/resume
//   A6_promote_tracks_ABCD       promote /                  default ON four BGM windows (A/B/C/D)
//   A7_promote_audio0            promote /?audio=0          explicit rollback to legacy <audio>
//   A8_promote_lazy_vs_eager     promote /  (lazy default) + /?bgmload=eager  -> boot load bytes/ms
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const CTRL = process.env.W4_URL_CTRL || `http://127.0.0.1:${process.env.W4_PORT_CTRL || 54501}`;
const LEGACY = process.env.W4_URL_LEGACY || `http://127.0.0.1:${process.env.W4_PORT_LEGACY || 54502}`;
const PROMOTE = process.env.W4_URL_PROMOTE || `http://127.0.0.1:${process.env.W4_PORT_PROMOTE || 54503}`;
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

const cdp = await attachPage({ port: Number(process.env.W4_CDP_PORT || 9351), label: 'probe-r27', fresh: true });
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
  saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'r27-') + name + '.json', ev);
  const nR = taken ? taken.samples.filter((s) => s[4] === 'running').length : 0;
  console.log('[act]', name, 'samples', taken ? taken.samples.length : 0, 'running', nR, 'readyMs', ctx.readyMs, 'loadWall', ctx.loadWall);
  return ev;
}

async function shot(name) {
  try {
    const r = await cdp.send('Page.captureScreenshot', { format: 'png' });
    const f = path.join(WORK, 'evidence', (process.env.W4_EV_PREFIX || 'r27-') + 'screen-' + name + '.png');
    fs.writeFileSync(f, Buffer.from(r.data, 'base64'));
    return { file: f, bytes: fs.statSync(f).size };
  } catch (e) { return { error: String(e) }; }
}

const out = {};
try {
  // ---- A0 control default (current production copy 20d152b9, :54501) ----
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
  // ---- A1 legacy candidate default (no query; must stay legacy) ----
  {
    const url = LEGACY + '/';
    const ctx = await loadPage(url);
    const st0 = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(900);
    const stSeek = await cdp.eval(STATE, { awaitPromise: false });
    const canvasHash = await cdp.eval('document.getElementById("map").toDataURL("image/png").length + ":" + document.getElementById("map").toDataURL("image/png").slice(-200)');
    const s0 = await shot('A1_legacy_candidate_default');
    await cdp.eval('window.__W4O.start("A1")'); await cdp.eval('window.__W4O.mark("afterSeek")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(3000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A1_legacy_candidate_default = await finishAct('A1_legacy_candidate_default', url, ctx, { st0, stSeek, canvasHash, screenshot: s0 }, taken, stEnd);
  }
  // ---- A2 legacy candidate audio=1 (opt-in still works on the rebased R25 candidate) ----
  {
    const url = LEGACY + '/?audio=1';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(900);
    const stSeek = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__W4O.start("A2")'); await cdp.eval('window.__W4O.mark("afterSeek")');
    await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4O.mark("clickedPlay")'); await sleep(8000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A2_legacy_candidate_audio1 = await finishAct('A2_legacy_candidate_audio1', url, ctx, { waitLoadMs, stLoaded, stSeek }, taken, stEnd);
  }
  // ---- A3 promote candidate default pre-gesture (load only) ----
  {
    const url = PROMOTE + '/';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLoaded = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__W4O.start("A3")');
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(1500);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A3_promote_default_pregesture = await finishAct('A3_promote_default_pregesture', url, ctx, { waitLoadMs, stLoaded }, taken, stEnd);
  }
  // ---- A4 promote candidate default mix 8s at frame 8635 ----
  {
    const url = PROMOTE + '/';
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
    out.A4_promote_default_mix_C = await finishAct('A4_promote_default_mix_C', url, ctx, { waitLoadMs, stLoaded, stSeek }, taken, stEnd);
  }
  // ---- A5 promote default pause -> seek -> resume ----
  {
    const url = PROMOTE + '/';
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
    out.A5_promote_pause_seek_resume = await finishAct('A5_promote_pause_seek_resume', url, ctx, { waitLoadMs, stPaused, stSeeked }, taken, stEnd);
  }
  // ---- A6 four BGM tracks: A frame 400, B frame 1900, C frame 8635, D frame 9100 ----
  {
    const wins = [{ id: 'A', frame: 400 }, { id: 'B', frame: 1900 }, { id: 'C', frame: 8635 }, { id: 'D', frame: 9100 }];
    const url = PROMOTE + '/';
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
    const ev = { name: 'A6_promote_tracks_ABCD', url, waitLoadMs, acts, requests: sliceFrom(col.requests, ctx.from.req), console: sliceFrom(col.console, ctx.from.console), exceptions: sliceFrom(col.exceptions, ctx.from.exceptions), logEntries: sliceFrom(col.logEntries, ctx.from.log), failedRequests: sliceFrom(col.failedRequests, ctx.from.failed) };
    saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'r27-') + 'A6_promote_tracks_ABCD.json', ev);
    out.A6_promote_tracks_ABCD = ev;
  }
  // ---- A7 promote ?audio=0 -> explicit rollback to legacy ----
  {
    const url = PROMOTE + '/?audio=0';
    const ctx = await loadPage(url);
    const st0 = await cdp.eval(STATE, { awaitPromise: false });
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(600);
    await cdp.eval('window.__W4O.start("A7")');
    await clickElement(cdp, '#btn-play'); await sleep(2000);
    const taken = await cdp.eval('window.__W4O.take()', { awaitPromise: false });
    await sleep(150);
    const stEnd = await cdp.eval(STATE, { awaitPromise: false });
    out.A7_promote_audio0 = await finishAct('A7_promote_audio0', url, ctx, { st0 }, taken, stEnd);
  }
  // ---- A8 promote lazy (default) vs eager boot cost ----
  {
    const url = PROMOTE + '/';
    const ctx = await loadPage(url);
    const waitLoadMs = await waitFor(ENGINE_LOADED, 90000, 80);
    const stLazyBoot = await cdp.eval(STATE, { awaitPromise: false });
    const reqLazy = sliceFrom(col.requests, ctx.from.req);
    const evLazy = { name: 'A8_promote_lazy_boot', url, readyMs: ctx.readyMs, loadWall: ctx.loadWall, waitLoadMs, stLazyBoot, requests: reqLazy, console: sliceFrom(col.console, ctx.from.console), exceptions: sliceFrom(col.exceptions, ctx.from.exceptions), failedRequests: sliceFrom(col.failedRequests, ctx.from.failed) };
    saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'r27-') + 'A8_promote_lazy_boot.json', evLazy);
    out.A8_promote_lazy_boot = { readyMs: ctx.readyMs, loadWall: ctx.loadWall, waitLoadMs, stLazyBoot };
    // eager comparison: ?bgmload=eager
    const url2 = PROMOTE + '/?bgmload=eager';
    const ctx2 = await loadPage(url2);
    const waitLoadMs2 = await waitFor(ENGINE_LOADED, 90000, 80);
    const stEagerBoot = await cdp.eval(STATE, { awaitPromise: false });
    const evEager = { name: 'A8_promote_eager_boot', url: url2, readyMs: ctx2.readyMs, loadWall: ctx2.loadWall, waitLoadMs: waitLoadMs2, stEagerBoot, requests: sliceFrom(col.requests, ctx2.from.req), console: sliceFrom(col.console, ctx2.from.console), exceptions: sliceFrom(col.exceptions, ctx2.from.exceptions), failedRequests: sliceFrom(col.failedRequests, ctx2.from.failed) };
    saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'r27-') + 'A8_promote_eager_boot.json', evEager);
    out.A8_promote_eager_boot = { readyMs: ctx2.readyMs, loadWall: ctx2.loadWall, waitLoadMs: waitLoadMs2, stEagerBoot };
  }
} catch (e) {
  out.error = String(e && e.stack || e);
  console.error('[probe-r27] FAILED', e);
} finally {
  saveEvidence(WORK, (process.env.W4_EV_PREFIX || 'r27-') + 'summary.json', {
    capturedAt: new Date().toISOString(), work: WORK, control: CTRL, legacy: LEGACY, promote: PROMOTE,
    plan: { schema: PLAN.schema, events: PLAN.events.length, triggers: PLAN.triggers.length, tracks: PLAN.tracks.map((t) => ({ id: t.id, durationS: t.durationS, worldStartMs: t.worldStartMs, worldEndMs: t.worldEndMs, rate: t.rate })) },
    acts: Object.fromEntries(Object.entries(out).filter(([k]) => k.startsWith('A')).map(([k, v]) => [k, { name: k, url: v.url || (v.stLazyBoot ? PROMOTE + '/' : null), readyMs: v.readyMs ?? null, loadWall: v.loadWall ?? null, waitLoadMs: v.waitLoadMs ?? null }])),
    error: out.error || null,
  });
  console.log('[probe-r27] DONE', out.error ? ('error=' + out.error) : Object.keys(out).join(','));
  cdp.close();
  process.exit(out.error ? 1 : 0);
}
