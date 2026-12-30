// Smoke test: boot the isolated candidate viewer in the already-running headed Chrome (CDP 9333), check engine load.
import { attachPage, installCollectors, openPage, sleep, saveEvidence } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const url = process.argv[2] || 'http://127.0.0.1:54488/';
const label = process.argv[3] || 'smoke-boot';
const cdp = await attachPage({ port: 9333, label });
const col = installCollectors(cdp);
const t0 = Date.now();
try {
  const navMs = await openPage(cdp, url, { readyExpr: "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true", readyTimeoutMs: 120000 });
  console.log('ready in', navMs, 'ms (total', Date.now() - t0, 'ms)');
  for (let i = 0; i < 40; i++) {
    const s = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const s = a.getRealtimeAudioState(); return s ? { loadState: s.loadState, load: s.load, mode: s.mode, ctx: s.ctx && { state: s.ctx.state, sampleRate: s.ctx.sampleRate, baseLatency: s.ctx.baseLatency, outputLatency: s.ctx.outputLatency }, errors: s.errors.slice(-3), plan: s.plan } : { missing: true }; })()`);
    if (i === 0 || s.loadState === 'ready' || s.loadState === 'error' || s.loadState === 'partial') { console.log(JSON.stringify(s)); }
    if (s.loadState === 'ready' || s.loadState === 'partial' || s.loadState === 'error') break;
    await sleep(1000);
  }
  const st = await cdp.eval(`(() => { const g = window.__GAME_UI__.api.getState(); return { ready: g.ready, frame: g.frame, timeMs: g.timeMs, playing: g.playing, speed: g.speed, errors: g.errors }; })()`);
  const rt = await cdp.eval(`window.__GAME_UI__.api.getRealtimeAudioState()`);
  console.log('game state:', JSON.stringify(st));
  console.log('rt summary:', JSON.stringify({ mode: rt.mode, loadState: rt.loadState, load: rt.load, ctx: rt.ctx, nTrig: rt.nTrig, cursorMs: rt.cursorMs, plan: rt.plan, cfg: rt.cfg }));
  console.log('console errors:', col.console.filter((c) => c.type === 'error' || c.type === 'warning').map((c) => c.type + ': ' + c.text.slice(0, 200)));
  console.log('exceptions:', col.exceptions.slice(0, 5));
  console.log('Failed net:', col.failedRequests.slice(0, 10));
  console.log('bgm/audio requests:', col.requests.filter((r) => /audio|realtime/.test(r.url)).map((r) => r.status + ' ' + r.url.split('/').slice(-1)[0]).slice(0, 12));
  saveEvidence(WORK, label + '.json', { url, st, rt: { mode: rt.mode, loadState: rt.loadState, load: rt.load, ctx: rt.ctx, plan: rt.plan, cfg: rt.cfg, nTrig: rt.nTrig }, console: col.console, exceptions: col.exceptions, failedRequests: col.failedRequests });
} catch (e) {
  console.error('SMOKE FAIL', e.message);
  console.log('console:', col.console.slice(-15));
  console.log('exceptions:', col.exceptions.slice(0, 5));
  saveEvidence(WORK, label + '.json', { url, error: String(e && e.stack || e), console: col.console, exceptions: col.exceptions, failedRequests: col.failedRequests });
}
cdp.close();
