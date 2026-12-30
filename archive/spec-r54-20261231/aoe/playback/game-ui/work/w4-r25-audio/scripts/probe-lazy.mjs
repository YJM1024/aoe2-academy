// W4-R25 lazy-BGM-load probe (null-sink headless Chrome on W4_CDP_PORT, default 9345):
// ?audio=1&bgmload=lazy → boot load cost (no BGM decode until first need) + first-play on-demand decode.
// Evidence → evidence/lazy-*.json . Usage: W4_CDP_PORT=9345 node scripts/probe-lazy.mjs
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)); const WORK = path.resolve(HERE, '..');
const PORT = Number(process.env.W4_CDP_PORT || 9345); const PREFIX = process.env.W4_EV_PREFIX || 'lazy-';
const CAND = 'http://127.0.0.1:54491';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ENGINE_LOADED = "window.W4RealtimeAudio && typeof window.W4RealtimeAudio.getState === 'function' && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState)";
const STATE = `(() => {
  const a = window.__GAME_UI__ && window.__GAME_UI__.api; if (!a) return { noApi: true };
  const g = a.getState(); const m = a.getMusicState(); const w = window.W4RealtimeAudio;
  let rt = null;
  try { if (w) { const s = w.getState(); rt = { mode: s.mode, optIn: s.optIn, enabled: s.enabled, ownsMusic: s.ownsMusic, mounted: s.mounted, gesture: s.gesture, loadState: s.loadState, loadError: s.loadError, load: s.load, plan: s.plan, ctx: s.ctx, bgm: s.bgm, activeVoices: s.voices && s.voices.active, maxVoicesSeen: s.voices && s.voices.maxSeen, stats: s.stats, errors: s.errors, musicOn: s.musicOn, bgmEnabled: s.bgmEnabled, sfxEnabled: s.sfxEnabled, lastStopReason: s.bgm && s.bgm.lastStopReason }; } } catch (e) { rt = { err: String(e) }; }
  return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, ready: g.ready, renders: g.renders, renderMsAvg: g.renderMsAvg, heap: g.heap, ap: { loadedImgs: g.ap.loadedImgs, pixelsMB: g.ap.pixelsMB, peakPixelsMB: g.ap.peakPixelsMB }, music: m, rt, probe: typeof a.getRealtimeAudioProbe === 'function' ? a.getRealtimeAudioProbe() : null };
})()`;
const cdp = await attachPage({ port: PORT, label: 'probe-lazy', fresh: true });
const col = installCollectors(cdp);
await cdp.send('Page.enable'); await cdp.send('Network.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable');
const t0 = Date.now();
await openPage(cdp, CAND + '/?audio=1&bgmload=lazy', { readyExpr: READY, readyTimeoutMs: 120000 });
const readyMs = Date.now() - t0;
let waitLoadMs = null, waitErr = null;
try { const t1 = Date.now(); for (;;) { const ok = await cdp.eval('(() => { try { return !!(' + ENGINE_LOADED + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) { waitLoadMs = Date.now() - t1; break; } if (Date.now() - t1 > 90000) throw new Error('timeout'); await sleep(80); } } catch (e) { waitErr = String(e && e.message || e); }
await sleep(800);
const stBoot = await cdp.eval(STATE, { awaitPromise: false });
const bootReqs = col.requests.slice();
const nAudioBoot = bootReqs.filter((r) => r.url.includes('/audio/sfx/') || /music-[A-D]/.test(r.url)).length;
const nSfxBoot = bootReqs.filter((r) => r.url.includes('/audio/sfx/')).length;
const stBefore = await cdp.eval(STATE, { awaitPromise: false });
await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(900);
await cdp.eval(`(window.__L = { s: [], t: setInterval(function () { const a = window.__GAME_UI__.api; const c = window.W4RealtimeAudio.getClock(); const p = window.W4RealtimeAudio.getProbe(); window.__L.s.push([Math.round(performance.now()*10)/10, a.getState().frame, c.ctxState, c.ctxMs, p && p.rmsDbfs, c.activeVoices, c.bgmTrack, p && p.bgm, p && p.peakDbfs]); }, 8) }, 1)`);
await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)');
await sleep(1500);
const stLazyAfterSeek = await cdp.eval(STATE, { awaitPromise: false });
await cdp.eval('window.__L.s = []; 1');
await clickElement(cdp, '#btn-play');
await sleep(8000);
const taken = await cdp.eval('(() => { clearInterval(window.__L.t); return window.__L.s; })()', { awaitPromise: false });
await sleep(200);
const stEnd = await cdp.eval(STATE, { awaitPromise: false });
const ev = { name: 'lazy_bgm', url: CAND + '/?audio=1&bgmload=lazy', readyMs, waitLoadMs, waitErr, stBoot, stBefore, stLazyAfterSeek, stEnd, samples: taken, requests: bootReqs, console: col.console, exceptions: col.exceptions, failedRequests: col.failedRequests };
saveEvidence(WORK, PREFIX + 'probe.json', ev);
console.log('[lazy] readyMs', readyMs, 'waitLoadMs', waitLoadMs, 'boot load.ms', stBoot.rt && stBoot.rt.load.ms, 'boot bgm loaded', stBoot.rt && stBoot.rt.load.bgm.loaded, 'boot BGM reqs', nAudioBoot - nSfxBoot, 'boot sfx reqs', nSfxBoot);
console.log('[lazy] after seek: bgm loaded', stLazyAfterSeek.rt.load.bgm.loaded, 'ms', stLazyAfterSeek.rt.load.bgm.ms, 'state', stLazyAfterSeek.rt.loadState, 'bgm', stLazyAfterSeek.rt.bgm && stLazyAfterSeek.rt.bgm.trackId);
const R = taken.filter((s) => s[2] === 'running'); const P = R.filter((s) => s[5] !== undefined);
console.log('[lazy] end load.bgm', stEnd.rt.load.bgm.loaded, 'ms', stEnd.rt.load.bgm.ms, 'stats', JSON.stringify(stEnd.rt.stats), 'bgm', stEnd.rt.bgm && stEnd.rt.bgm.trackId, 'errors', JSON.stringify(stEnd.rt.errors), 'exc', col.exceptions.length);
if (R.length) { const r = R.map((s) => s[4]).filter((v) => v != null); console.log('[lazy] running samples', R.length, 'ctx', R[0][3], '->', R[R.length - 1][3], 'rms min/max', Math.min(...r), Math.max(...r)); }
cdp.close(); process.exit(0);
