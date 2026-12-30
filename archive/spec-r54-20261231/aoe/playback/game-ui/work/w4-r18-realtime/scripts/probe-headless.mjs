// Headless (--headless=new) probe for the W4-R18 realtime candidate: default mixed playback, pause->seek->resume, legacy fallback.
// Attaches to an already-launched HEADLESS Chrome on CDP 9333 and the isolated candidate server on 54488 only.
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = process.argv[2] || 'http://127.0.0.1:54488';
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
  window.__W4P = P; return true;
}
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ST_EXPR = `(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const r = a.getRealtimeAudioState(); const m = a.getMusicState(); return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, musicEnabled: g.musicEnabled, errors: g.errors, rt: r ? { mode: r.mode, ownsMusic: r.ownsMusic, gesture: r.gesture, loadState: r.loadState, loadError: r.loadError, load: r.load, cfg: r.cfg, only: r.only, nTrig: r.nTrig, stats: r.stats, bgm: r.bgm, ctx: r.ctx, voices: r.voices, dropsTotal: r.dropsTotal, ctxTransitions: r.ctxTransitions, errors: r.errors.slice(-10), lastTick: r.lastTick, lastVoices: r.lastVoices, lastPausedSeek: r.lastPausedSeek } : null, rtProbe: a.getRealtimeAudioProbe(), music: m }; })()`;
async function waitExpr(cdp, expr, timeoutMs = 60000, every = 80) { const t0 = Date.now(); for (;;) { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return Date.now() - t0; if (Date.now() - t0 > timeoutMs) throw new Error('waitExpr timeout: ' + expr.slice(0, 120)); await sleep(every); } }
const cdp = await attachPage({ port: 9333, label: 'probe-headless', fresh: true });
const col = installCollectors(cdp);
const results = [];
let pageUrl = '';
async function goto(url) { pageUrl = url; const nav = await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 }); await cdp.eval('(' + samplerInstaller.toString() + ')()', { awaitPromise: false }); const loadMs = await waitExpr(cdp, "(window.W4RealtimeAudio && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState) || window.W4RealtimeAudio.getState().mode === 'legacy')", 40000, 80); return { navMs: nav, loadMs }; }
async function act(name, fn) {
  await cdp.eval('window.__W4P.start(' + JSON.stringify(name) + ')', { awaitPromise: false });
  let err = null; try { await fn(); } catch (e) { err = String(e && e.stack || e); }
  let taken = { samples: [], marks: [], t0: 0 }; try { taken = await cdp.eval('window.__W4P.take()'); } catch (e) { err = (err ? err + ' | ' : '') + e.message; }
  let state = null; try { state = await cdp.eval(ST_EXPR); } catch (e) { state = { error: String(e) }; }
  saveEvidence(WORK, 'probe-' + name + '.json', { meta: { name, url: pageUrl, err, marks: taken.marks, t0: taken.t0, headless: true }, cols: COLS, samples: taken.samples, state });
  const S = taken.samples || []; const db = (r) => 20 * Math.log10(Math.max(r || 0, 1e-9));
  let ss = 0, maxDb = -120, sounding = 0, states = []; for (const s of S) { const d = db(s[3] || 0); ss += (s[3] || 0) ** 2; if (d > maxDb) maxDb = d; if (d > -60) sounding++; if (!states.length || states[states.length - 1] !== s[11]) states.push(s[11]); }
  const q = { n: S.length, wallSpanS: S.length ? +((S[S.length - 1][0] - S[0][0]) / 1000).toFixed(2) : 0, ctxSpanMs: S.length && S[0][1] != null && S[S.length - 1][1] != null ? +(S[S.length - 1][1] - S[0][1]).toFixed(1) : null, rmsAllDbfs: S.length ? +db(Math.sqrt(ss / S.length)).toFixed(2) : null, maxDbfs: S.length ? +maxDb.toFixed(2) : null, soundingFrac: S.length ? +(sounding / S.length).toFixed(3) : 0, states, marks: (taken.marks || []).map(m => m[0]) };
  results.push({ name, err, ...q });
  console.log('ACT ' + name + ' ' + JSON.stringify({ err, ...q }));
  console.log('  STATE ' + JSON.stringify({ frame: state.frame, timeMs: state.timeMs, playing: state.playing, mode: state.rt && state.rt.mode, loadState: state.rt && state.rt.loadState, gesture: state.rt && state.rt.gesture, ctx: state.rt && state.rt.ctx && { state: state.rt.ctx.state, tMs: state.rt.ctx.currentTimeMs, sr: state.rt.ctx.sampleRate }, stats: state.rt && state.rt.stats, bgm: state.rt && state.rt.bgm && { trackId: state.rt.bgm.trackId, baseWorldMs: state.rt.bgm.baseWorldMs, playRate: state.rt.bgm.playRate }, probe: state.rtProbe && { rms: state.rtProbe.rms, rmsDbfs: state.rtProbe.rmsDbfs, active: state.rtProbe.active }, music: state.music && { paused: state.music.paused, currentTime: state.music.currentTime, plays: state.music.plays, src: state.music.src, readyState: state.music.readyState } }));
}
try {
  await cdp.send('Page.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable'); await cdp.send('Network.enable');
  const ua = await cdp.send('Browser.getVersion');
  console.log('BROWSER ' + JSON.stringify({ product: ua.product, userAgent: ua.userAgent }));
  const headlessCheck = await cdp.eval("JSON.stringify({ ua: navigator.userAgent, webdriver: navigator.webdriver, vis: document.visibilityState })");
  console.log('ENV ' + headlessCheck);
  // ---- H1: default mixed (BGM C + SFX) 8s from 8635
  await goto(BASE + '/');
  await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
  await act('H1_headless_default_mix_8s', async () => {
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(300);
    await cdp.eval('window.__W4P.mark("before_play_8635")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(8000);
  });
  // ---- H2: pause -> seek while paused -> resume (B4 scenario)
  await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
  await clickElement(cdp, '#btn-play'); await sleep(700); // pause from H1
  await act('H2_headless_pause_seek_resume', async () => {
    await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)'); await sleep(600);
    await cdp.eval('window.__W4P.mark("before_play_8100")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(1800);
  });
  // ---- H3: legacy fallback (?audio=0) at track A
  const navD = await goto(BASE + '/?audio=0');
  console.log('NAV legacy', JSON.stringify(navD));
  await act('H3_headless_legacy_audio0', async () => {
    await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(400);
    await cdp.eval('window.__W4P.mark("before_play_800")', { awaitPromise: false });
    await clickElement(cdp, '#btn-play');
    await cdp.eval('window.__W4P.mark("clicked_play")', { awaitPromise: false });
    await sleep(2000);
  });
  saveEvidence(WORK, 'probe-headless-console.json', { console: col.console, exceptions: col.exceptions, logEntries: col.logEntries, failedRequests: col.failedRequests });
  console.log('CONSOLE ' + JSON.stringify({ nConsole: col.console.length, errors: col.console.filter(c => c.type === 'error').map(c => c.text.slice(0, 300)), warnings: col.console.filter(c => c.type === 'warning').map(c => c.text.slice(0, 200)), exceptions: col.exceptions.slice(0, 5), failed: col.failedRequests.slice(0, 8) }));
  saveEvidence(WORK, 'probe-headless-results.json', { base: BASE, when: new Date().toISOString(), whenLocal: new Date().toString(), browser: ua, env: headlessCheck, results });
  console.log('DONE headless acts=' + results.length);
} catch (e) {
  console.error('HEADLESS PROBE FAIL', e && e.stack || e);
  saveEvidence(WORK, 'probe-headless-failure.json', { stage: pageUrl, error: String(e && e.stack || e), results, console: col.console.slice(-20), exceptions: col.exceptions.slice(0, 8), failed: col.failedRequests.slice(0, 8) });
  process.exitCode = 1;
} finally { try { await fetch(cdp.base + '/json/close/' + cdp.targetId).catch(() => {}); } catch (_) {} cdp.close(); }
