// W4-R25 isolated default-vs-audio1 resource probe (one fresh Chrome tab at a time, previous tab closed).
// Null-sink Chrome on W4_CDP_PORT (default 9345). Usage: W4_CDP_PORT=9345 node scripts/probe-mem.mjs
import path from 'node:path'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep, CDP } from './cdp-lib.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)); const WORK = path.resolve(HERE, '..');
const PORT = Number(process.env.W4_CDP_PORT || 9345);
const CAND = 'http://127.0.0.1:54491';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const ENGINE_LOADED = "window.W4RealtimeAudio && typeof window.W4RealtimeAudio.getState === 'function' && ['ready','partial','error'].includes(window.W4RealtimeAudio.getState().loadState)";
const base = 'http://127.0.0.1:' + PORT;
async function httpJson(url, method = 'GET') { const r = await fetch(url, { method }); const t = await r.text(); try { return JSON.parse(t); } catch { return t; } }
// close every existing page target so only our measured tab is alive
const first = await fetch(base + '/json/list'); const list = await first.json();
for (const t of list) { if (t.type === 'page') await httpJson(base + '/json/close/' + t.id); }
await sleep(500);
await httpJson(base + '/json/new?about:blank', 'PUT');
await sleep(500);
async function measure(tag, url, expectEngine) {
  const cdp = await attachPage({ port: PORT, label: 'mem-' + tag, fresh: true });
  const col = installCollectors(cdp);
  await cdp.send('Page.enable'); await cdp.send('Runtime.enable'); await cdp.send('Network.enable'); await cdp.send('Performance.enable');
  const t0 = Date.now();
  await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
  const readyMs = Date.now() - t0;
  if (expectEngine) { for (let i = 0; i < 600; i++) { const ok = await cdp.eval('(() => { try { return !!(' + ENGINE_LOADED + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) break; await sleep(100); } }
  await sleep(1000);
  const m0 = await cdp.send('Performance.getMetrics');
  const pick = (m) => Object.fromEntries(m.metrics.filter((x) => ['TaskDuration', 'ScriptDuration', 'LayoutDuration', 'JSHeapUsedSize', 'JSHeapTotalSize', 'Nodes', 'Documents'].includes(x.name)).map((x) => [x.name, x.value]));
  const p0 = pick(m0);
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(900);
  await cdp.eval('window.__F=0; (function loop(){ window.__F++; requestAnimationFrame(loop); })(); 1');
  await clickElement(cdp, '#btn-play'); await sleep(12000);
  const m1 = await cdp.send('Performance.getMetrics'); const p1 = pick(m1);
  const st = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const w = window.W4RealtimeAudio; const s = w ? w.getState() : null; return { frame: g.frame, timeMs: g.timeMs, playing: g.playing, renders: g.renders, renderMsAvg: g.renderMsAvg, lastRenderMs: g.lastRenderMs, heap: g.heap, rafFrames: window.__F, errors: g.errors, rt: s ? { mode: s.mode, loadState: s.loadState, enabled: s.enabled, ownsMusic: s.ownsMusic, load: { ms: s.load.ms, sfx: { loaded: s.load.sfx.loaded, bytes: s.load.sfx.bytes }, bgm: { loaded: s.load.bgm.loaded, bytes: s.load.bgm.bytes } }, ctx: s.ctx ? { state: s.ctx.state, currentTimeMs: s.ctx.currentTimeMs, outputLatency: s.ctx.outputLatency } : null, stats: s.stats, bgm: s.bgm && s.bgm.trackId, errors: s.errors } : null }; })()`, { awaitPromise: false });
  const ev = { tag, url, readyMs, p0, p1, delta: { TaskDuration: p1.TaskDuration - p0.TaskDuration, ScriptDuration: p1.ScriptDuration - p0.ScriptDuration, LayoutDuration: p1.LayoutDuration - p0.LayoutDuration }, st, console: col.console, exceptions: col.exceptions, failed: col.failedRequests.length };
  try { await cdp.send('Page.close'); } catch (e) {}
  cdp.close();
  await sleep(600);
  await httpJson(base + '/json/new?about:blank', 'PUT');
  await sleep(500);
  return ev;
}
const out = {};
out.default_candidate = await measure('default', CAND + '/', false);
await sleep(1500);
out.audio1_candidate = await measure('audio1', CAND + '/?audio=1', true);
saveEvidence(WORK, 'mem-compare.json', out);
for (const k of Object.keys(out)) { const v = out[k]; console.log(k, 'readyMs', v.readyMs, 'frame', v.st.frame, 'raf', v.st.rafFrames, 'renders', v.st.renders, 'avg', v.st.renderMsAvg, 'last', v.st.lastRenderMs, 'heap', v.st.heap && v.st.heap.usedJSHeapSize, 'TaskDur', v.delta.TaskDuration.toFixed(3), 'ScriptDur', v.delta.ScriptDuration.toFixed(3), 'LayoutDur', v.delta.LayoutDuration.toFixed(3), 'rt', v.st.rt && JSON.stringify({ mode: v.st.rt.mode, ctx: v.st.rt.ctx, bgm: v.st.rt.bgm, stats: v.st.rt.stats, errors: v.st.rt.errors }), 'exc', v.exceptions.length); }
process.exit(0);
