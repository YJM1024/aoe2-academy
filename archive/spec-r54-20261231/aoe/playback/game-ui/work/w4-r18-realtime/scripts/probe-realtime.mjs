// W4-R18 realtime candidate probe: headed Chrome via CDP 9333, isolated candidate server 54488 only.
// Measures: real AudioContext running / clock flow, analyser RMS per act, BGM track timeline, SFX trigger timing,
// pause / seek / speed / music-toggle behaviour, default mixed playback and legacy fallbacks.
// Prints compact summaries; full per-act samples written to evidence/probe-<act>.json.
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = process.argv[2] || 'http://127.0.0.1:54488';
const ONLY = process.argv[3] ? process.argv[3].split(',') : null;

const COLS = ['wallMs', 'ctxMs', 'worldMs', 'rms', 'peak', 'active', 'bgm', 'nextIdx', 'scheduled', 'playing', 'speed', 'ctxState', 'throttled', 'kept', 'droppedCap', 'droppedLate', 'stopped', 'ended', 'bgmOffsetS', 'bgmPlayRate', 'bgmStartedAtCtxMs', 'outCtxMs', 'outPerfMs', 'cursorMs', 'sinceAnchorMs'];

function samplerInstaller() {
  const P = {
    timer: null, samples: [], marks: [], tag: '', t0: 0,
    start(tag) { this.stop(); this.samples = []; this.marks = []; this.tag = tag; this.t0 = performance.now(); this.timer = setInterval(() => this.tick(), 8); return true; },
    mark(name) { const W = window.W4RealtimeAudio; let c = null; try { c = W.getClock(); } catch (e) {} this.marks.push([name, Math.round(performance.now() * 10) / 10, c && c.worldMs, c && c.ctxMs]); return true; },
    tick() {
      const W = window.W4RealtimeAudio; if (!W) return;
      let c = null, p = null;
      try { c = W.getClock(); p = W.getProbe(); } catch (e) { return; }
      if (!c) return;
      this.samples.push([c.wallMs, c.ctxMs, c.worldMs, p ? p.rms : null, p ? p.peak : null, c.activeVoices, c.bgmTrack || '', c.nextIdx, c.scheduled, c.playing ? 1 : 0, c.anchor ? c.anchor.speed : 1, c.ctxState || '', c.throttled, c.kept, c.droppedVoiceCap, c.droppedLate, c.stopped, c.ended, c.bgmFileOffsetS === undefined ? null : c.bgmFileOffsetS, c.bgmPlayRate === undefined ? null : c.bgmPlayRate, c.bgmStartedAtCtxMs === undefined ? null : c.bgmStartedAtCtxMs, c.outTs && c.outTs.contextTime != null ? c.outTs.contextTime * 1000 : null, c.outTs && c.outTs.performanceTime != null ? c.outTs.performanceTime : null, c.cursorMs, c.worldMs - c.anchor.timeMs]);
      if (this.samples.length > 20000) this.samples.shift();
    },
    stop() { if (this.timer) clearInterval(this.timer); this.timer = null; return this.samples.length; },
    take() { this.stop(); return { tag: this.tag, t0: this.t0, samples: this.samples, marks: this.marks }; },
  };
  window.__W4P = P;
  return true;
}

const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ST_EXPR = `(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const r = a.getRealtimeAudioState(); const m = a.getMusicState(); return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, musicEnabled: g.musicEnabled, errors: g.errors, rt: r ? { mode: r.mode, ownsMusic: r.ownsMusic, gesture: r.gesture, loadState: r.loadState, loadError: r.loadError, load: r.load, cfg: r.cfg, only: r.only, nTrig: r.nTrig, stats: r.stats, bgm: r.bgm, ctx: r.ctx, voices: r.voices, dropsTotal: r.dropsTotal, ctxTransitions: r.ctxTransitions, errors: r.errors.slice(-10), lastTick: r.lastTick, lastVoices: r.lastVoices, lastPausedSeek: r.lastPausedSeek } : null, rtProbe: a.getRealtimeAudioProbe(), music: m }; })()`;

async function waitExpr(cdp, expr, timeoutMs = 30000, every = 40) {
  const t0 = Date.now();
  for (;;) {
    const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false });
    if (ok) return Date.now() - t0;
    if (Date.now() - t0 > timeoutMs) throw new Error('waitExpr timeout: ' + expr.slice(0, 120));
    await sleep(every);
  }
}

async function rtReady(cdp, timeoutMs = 30000) {
  return waitExpr(cdp, "(window.W4RealtimeAudio && (window.W4RealtimeAudio.getState().loadState === 'ready' || window.W4RealtimeAudio.getState().loadState === 'partial' || window.W4RealtimeAudio.getState().mode === 'legacy' || window.W4RealtimeAudio.getState().loadState === 'error'))", timeoutMs, 80);
}

function dbfs(rms) { return 20 * Math.log10(Math.max(rms || 0, 1e-9)); }

function quickSummary(samples, marks) {
  if (!samples || !samples.length) return { n: 0 };
  const S = samples;
  const idx = k => COLS.indexOf(k);
  const w0 = S[0][idx('wallMs')], w1 = S[S.length - 1][idx('wallMs')];
  const c0 = S[0][idx('ctxMs')], c1 = S[S.length - 1][idx('ctxMs')];
  let ss = 0, maxDb = -120, sounding = 0, activeSum = 0, activeMax = 0, playingN = 0;
  for (const s of S) { const r = s[idx('rms')] || 0; ss += r * r; const d = dbfs(r); if (d > maxDb) maxDb = d; if (d > -60) sounding++; activeSum += s[idx('active')]; if (s[idx('active')] > activeMax) activeMax = s[idx('active')]; if (s[idx('playing')]) playingN++; }
  const rmsAll = Math.sqrt(ss / S.length);
  const states = []; for (const s of S) { if (!states.length || states[states.length - 1] !== s[idx('ctxState')]) states.push(s[idx('ctxState')]); }
  const tracks = []; for (const s of S) { if (!tracks.length || tracks[tracks.length - 1] !== s[idx('bgm')]) tracks.push(s[idx('bgm')]); }
  return { n: S.length, wallSpanS: +((w1 - w0) / 1000).toFixed(2), ctxSpanMs: c1 != null && c0 != null ? +(c1 - c0).toFixed(1) : null, rmsAllDbfs: +dbfs(rmsAll).toFixed(2), maxDbfs: +maxDb.toFixed(2), soundingFrac: +(sounding / S.length).toFixed(3), activeMax, activeMean: +(activeSum / S.length).toFixed(2), playingFrac: +(playingN / S.length).toFixed(3), states, tracks, marks: marks.map(m => m[0]) };
}

const cdp = await attachPage({ port: 9333, label: 'probe-rt', fresh: true });
const col = installCollectors(cdp);
const results = [];
let pageUrl = '';

async function ensureUp() {
  await cdp.send('Page.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable'); await cdp.send('Network.enable');
}

async function goto(url, waitLoad = true) {
  pageUrl = url;
  const nav = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  await cdp.eval('(' + samplerInstaller.toString() + ')()', { awaitPromise: false });
  let loadMs = null;
  if (waitLoad) loadMs = await rtReady(cdp, 40000);
  return { navMs: nav, loadMs };
}

async function act(name, fn) {
  if (ONLY && !ONLY.includes(name)) return;
  await cdp.eval('window.__W4P.start(' + JSON.stringify(name) + ')', { awaitPromise: false });
  let err = null;
  try { await fn(); } catch (e) { err = String(e && e.stack || e); }
  let taken = { samples: [], marks: [], t0: 0 };
  try { taken = await cdp.eval('window.__W4P.take()'); } catch (e) { err = (err ? err + ' | ' : '') + 'take: ' + e.message; }
  let state = null;
  try { state = await cdp.eval(ST_EXPR); } catch (e) { state = { error: String(e) }; }
  saveEvidence(WORK, 'probe-' + name + '.json', { meta: { name, url: pageUrl, err, marks: taken.marks, t0: taken.t0 }, cols: COLS, samples: taken.samples, state });
  const q = quickSummary(taken.samples, taken.marks || []);
  results.push({ name, err, ...q });
  console.log('ACT ' + name + ' ' + JSON.stringify({ err, ...q }));
}

async function loadSummary(tag) {
  const s = await cdp.eval(`(() => { const r = window.W4RealtimeAudio.getState(); return { mode: r.mode, ownsMusic: r.ownsMusic, loadState: r.loadState, loadError: r.loadError, load: r.load, plan: r.plan, cfg: r.cfg, ctx: r.ctx, nTrig: r.nTrig }; })()`);
  console.log('LOAD ' + tag + ' ' + JSON.stringify(s));
  saveEvidence(WORK, 'probe-' + tag + '-load.json', s);
  return s;
}

try {
  await ensureUp();

  /* ================================ PAGE A: BGM-only (?sfx=0) ================================ */
  const Aurl = BASE + '/?sfx=0';
  const na = await goto(Aurl);
  console.log('NAV A', JSON.stringify(na));
  await loadSummary('A-bgm');
  await act('A0_pre_gesture', async () => { await sleep(1000); });
  await act('A1_play_to_trackA', async () => {
    const r = await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(16000);
    await cdp.eval('window.__W4P.mark("end")', { awaitPromise: false });
    return r;
  });
  await act('A2_pause', async () => { await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4P.mark("clicked_pause")', { awaitPromise: false }); await sleep(1000); });
  await act('A3_resume', async () => { await clickElement(cdp, '#btn-play'); await cdp.eval('window.__W4P.mark("clicked_resume")', { awaitPromise: false }); await sleep(1500); });
  await act('A4_seek_then_play_cross_AB', async () => {
    const s = await cdp.eval('window.__GAME_UI__.api.seekFrame(1238)');
    await sleep(300);
    await cdp.eval('window.__W4P.mark("after_seek_1238")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await sleep(2200);
  });
  await act('A5_speed_2x_1x', async () => {
    await cdp.eval('window.__GAME_UI__.api.setSpeed(2)');
    await sleep(1300);
    await cdp.eval('window.__GAME_UI__.api.setSpeed(1)');
    await sleep(1100);
  });
  await act('A6_music_toggle', async () => {
    await cdp.eval('window.__GAME_UI__.api.setMusicEnabled(false)');
    await sleep(600);
    await cdp.eval('window.__GAME_UI__.api.setMusicEnabled(true)');
    await sleep(900);
  });
  await act('A7_seek_to_end_then_play', async () => {
    await cdp.eval('window.__GAME_UI__.api.seekFrame(9483)');
    await sleep(200);
    await clickElement(cdp, '#btn-play');
    await sleep(300);
    const t0 = Date.now();
    for (;;) { const p = await cdp.eval('window.__GAME_UI__.api.getState().playing', { awaitPromise: false }); if (!p) break; if (Date.now() - t0 > 6000) break; await sleep(50); }
    await cdp.eval('window.__W4P.mark("auto_stopped")', { awaitPromise: false });
    await sleep(600);
  });
  const aEnd = await cdp.eval(ST_EXPR);
  saveEvidence(WORK, 'probe-A-end.json', aEnd);
  console.log('A end rt:', JSON.stringify({ mode: aEnd.rt.mode, loadState: aEnd.rt.loadState, stats: aEnd.rt.stats, errors: aEnd.rt.errors, ctxTrans: aEnd.rt.ctxTransitions, dropsTotal: aEnd.rt.dropsTotal, frame: aEnd.frame, playing: aEnd.playing }));

  /* ================================ PAGE B: SFX-only (?bgm=0) ================================ */
  const Burl = BASE + '/?bgm=0';
  const nb = await goto(Burl);
  console.log('NAV B', JSON.stringify(nb));
  await loadSummary('B-sfx');
  await act('B0_pre_gesture', async () => { await sleep(600); });
  await act('B1_sparse_event_timing', async () => {
    await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: ["0x675ae12e"], minGapMs: 0 })');
    await cdp.eval('window.__GAME_UI__.api.seekFrame(140)');
    await sleep(250);
    await cdp.eval('window.__W4P.mark("before_play_140")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(3300);
  });
  await act('B2_raw_dense_10s', async () => {
    await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 0 })');
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)');
    await sleep(250);
    await cdp.eval('window.__W4P.mark("before_play_8635")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(10000);
  });
  await act('B3_policy_dense_10s', async () => {
    await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)');
    await sleep(250);
    await cdp.eval('window.__W4P.mark("before_play_8635")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(10000);
  });
  await act('B4_pause_seek_resume', async () => {
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_pause")', { awaitPromise: false });
    await sleep(700);
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)');
    await cdp.eval('window.__W4P.mark("after_seek_8100_paused")', { awaitPromise: false });
    await sleep(600);
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play_again")', { awaitPromise: false });
    await sleep(1200);
  });
  await act('B5_speed_change_on', async () => {
    await cdp.eval('window.__GAME_UI__.api.setSpeed(2)');
    await sleep(1000);
    await cdp.eval('window.__GAME_UI__.api.setSpeed(1)');
    await sleep(800);
  });
  const bEnd = await cdp.eval(ST_EXPR);
  saveEvidence(WORK, 'probe-B-end.json', bEnd);
  console.log('B end rt:', JSON.stringify({ mode: bEnd.rt.mode, loadState: bEnd.rt.loadState, stats: bEnd.rt.stats, errors: bEnd.rt.errors, dropsTotal: bEnd.rt.dropsTotal, frame: bEnd.frame, playing: bEnd.playing }));

  /* ================================ PAGE C: default mixed (BGM+SFX) ================================ */
  const Curl = BASE + '/';
  const nc = await goto(Curl);
  console.log('NAV C', JSON.stringify(nc));
  await loadSummary('C-default');
  await act('C0_pre_gesture', async () => { await sleep(700); });
  await act('C1_default_mix_9s', async () => {
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)');
    await sleep(250);
    await cdp.eval('window.__W4P.mark("before_play_8635")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(9000);
  });
  const cEnd = await cdp.eval(ST_EXPR);
  saveEvidence(WORK, 'probe-C-end.json', cEnd);
  console.log('C end rt:', JSON.stringify({ mode: cEnd.rt.mode, loadState: cEnd.rt.loadState, stats: cEnd.rt.stats, cfg: cEnd.rt.cfg, errors: cEnd.rt.errors, frame: cEnd.frame, playing: cEnd.playing, music: { paused: cEnd.music.paused, currentSrc: cEnd.music.src, realtime: cEnd.music.realtime } }));

  /* ================================ PAGE D: legacy fallbacks ================================ */
  const D1url = BASE + '/?audio=0';
  const nd1 = await goto(D1url, false);
  await sleep(1200);
  const d1State = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const r = a.getRealtimeAudioState(); const m0 = a.getMusicState(); return { rt: r ? { mode: r.mode, loadState: r.loadState, ctx: r.ctx, load: r.load } : null, music0: { paused: m0.paused, currentTime: m0.currentTime, src: m0.src, plays: m0.plays, realtime: m0.realtime }, gesture: r && r.gesture, probe: a.getRealtimeAudioProbe() }; })()`);
  await clickElement(cdp, '#btn-play');
  await sleep(1800);
  const d1After = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const m = a.getMusicState(); return { playing: g.playing, frame: g.frame, timeMs: g.timeMs, music: { paused: m.paused, currentTime: m.currentTime, src: m.src, plays: m.plays, seeks: m.seeks, switches: m.switches, realtime: m.realtime, track: m.track, currentTrack: m.currentTrack, readyState: m.readyState }, errors: g.errors }; })()`);
  saveEvidence(WORK, 'probe-D1-legacy-audio0.json', { url: D1url, nav: nd1, before: d1State, after: d1After });
  console.log('D1 legacy ?audio=0 before', JSON.stringify(d1State), 'after', JSON.stringify(d1After));

  const D2url = BASE + '/?plan=/realtime/missing-plan.json';
  const nd2 = await goto(D2url, false);
  await sleep(1500);
  const d2State = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const r = a.getRealtimeAudioState(); const m0 = a.getMusicState(); return { rt: { mode: r.mode, loadState: r.loadState, loadError: r.loadError, errors: r.errors.slice(-6), ctx: r.ctx }, music0: { paused: m0.paused, currentTime: m0.currentTime, src: m0.src, plays: m0.plays, realtime: m0.realtime } }; })()`);
  await clickElement(cdp, '#btn-play');
  await sleep(1800);
  const d2After = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const m = a.getMusicState(); return { playing: g.playing, frame: g.frame, timeMs: g.timeMs, music: { paused: m.paused, currentTime: m.currentTime, src: m.src, plays: m.plays, seeks: m.seeks, switches: m.switches, realtime: m.realtime, track: m.track, currentTrack: m.currentTrack, readyState: m.readyState }, errors: g.errors }; })()`);
  saveEvidence(WORK, 'probe-D2-plan-missing-fallback.json', { url: D2url, nav: nd2, before: d2State, after: d2After });
  console.log('D2 plan-missing before', JSON.stringify(d2State), 'after', JSON.stringify(d2After));

  /* ================================ console / network evidence ================================ */
  saveEvidence(WORK, 'probe-console.json', { console: col.console, exceptions: col.exceptions, logEntries: col.logEntries, failedRequests: col.failedRequests, requests: col.requests.filter(r => /audio|realtime|\.wav|timeline|app\.js/.test(r.url)) });
  console.log('CONSOLE', JSON.stringify({ nConsole: col.console.length, errors: col.console.filter(c => c.type === 'error').map(c => c.text.slice(0, 300)), warnings: col.console.filter(c => c.type === 'warning').map(c => c.text.slice(0, 200)), exceptions: col.exceptions.slice(0, 5), failed: col.failedRequests.slice(0, 8) }));
  saveEvidence(WORK, 'probe-results.json', { base: BASE, when: new Date().toISOString(), cols: COLS, results });
  console.log('DONE acts=' + results.length);
} catch (e) {
  console.error('PROBE FAIL', e && e.stack || e);
  saveEvidence(WORK, 'probe-failure.json', { stage: pageUrl, error: String(e && e.stack || e), results, console: col.console.slice(-20), exceptions: col.exceptions.slice(0, 8), failed: col.failedRequests.slice(0, 8) });
  process.exitCode = 1;
} finally {
  try { await fetch(cdp.base + '/json/close/' + cdp.targetId).catch(() => {}); } catch (_) {}
  cdp.close();
}
