// Investigate why B4 resume after (pause -> seek while paused) produced 28 droppedLate (target ~498ms ahead of anchor on first ticks).
// Compares resume-after-pause vs resume-after-paused-seek; polls anchor/first tick timing with fine-grained CDP evals.
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = process.argv[2] || 'http://127.0.0.1:54488';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const cdp = await attachPage({ port: 9333, label: 'probe-resume', fresh: true });
const col = installCollectors(cdp);
async function waitExpr(expr, timeoutMs = 60000) { const t0 = Date.now(); for (;;) { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return; if (Date.now() - t0 > timeoutMs) throw new Error('timeout ' + expr.slice(0, 100)); await sleep(60); } }
const POLL = `(() => { const W = window.W4RealtimeAudio; const s = W.getState(); const r = W._debug; return { wall: Math.round(performance.now() * 10) / 10, playing: s.playing, frame: window.__GAME_UI__.api.getState().frame, anchor: s.anchor, lastTick: s.lastTick, target: s.lastTick ? s.lastTick.target : null, world: W.getClock().worldMs, scheduled: s.stats.scheduled, droppedLate: s.stats.droppedLate, ctxStart: s.ctx ? s.ctx.currentTimeMs : null }; })()`;
async function pollAfterClick(label, ms = 1200) {
  const tClick0 = await cdp.eval('performance.now()');
  const r = await clickElement(cdp, '#btn-play');
  const rows = [];
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try { rows.push(await cdp.eval(POLL, { awaitPromise: false })); } catch (e) {}
    await sleep(12);
  }
  saveEvidence(WORK, 'probe-resume-' + label + '.json', { tClick0, click: r, rows });
  const first = rows.find(x => x.playing);
  const firstTick = rows.find(x => x.lastTick && x.playing);
  console.log('RESUME ' + label + ' click@' + Math.round(tClick0) + ' firstPlayingSample wall=' + first.wall + ' anchor=' + JSON.stringify(first.anchor) + ' firstTickAfterClick wall=' + (firstTick ? firstTick.wall : null) + ' target=' + (firstTick ? firstTick.target : null) + ' deltaTargetAnchor=' + (firstTick ? (firstTick.target - firstTick.anchor.timeMs).toFixed(1) : null) + ' firstDeltaSinceAnchorPerf=' + (firstTick ? (firstTick.lastTick.wall - firstTick.anchor.perf).toFixed(1) : null));
  return rows;
}
try {
  await cdp.send('Page.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable'); await cdp.send('Network.enable');
  await openPage(cdp, BASE + '/?bgm=0', { readyExpr: READY, readyTimeoutMs: 120000 });
  await waitExpr("window.W4RealtimeAudio && window.W4RealtimeAudio.getState().loadState === 'ready'", 30000);
  await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(300);
  await clickElement(cdp, '#btn-play'); await sleep(2500);
  // 1) plain pause then resume (no seek)
  await clickElement(cdp, '#btn-play'); await sleep(700);
  await pollAfterClick('plain-resume', 1200);
  // 2) pause -> seek while paused -> sleep 600 -> resume
  await clickElement(cdp, '#btn-play'); await sleep(700);
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)'); await sleep(600);
  await pollAfterClick('seek-resume', 1200);
  // 3) pause -> seek -> sleep 100 -> resume (short wait)
  await clickElement(cdp, '#btn-play'); await sleep(700);
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8300)'); await sleep(100);
  await pollAfterClick('seek-resume-shortwait', 1200);
  saveEvidence(WORK, 'probe-resume-console.json', { console: col.console.slice(-20), exceptions: col.exceptions.slice(0, 4) });
  console.log('CONSOLE', JSON.stringify({ n: col.console.length, errors: col.console.filter(c => c.type === 'error').map(c => c.text.slice(0, 200)), exceptions: col.exceptions.slice(0, 4) }));
} catch (e) {
  console.error('RESUME FAIL', e && e.stack || e);
  saveEvidence(WORK, 'probe-resume-fail.json', { error: String(e && e.stack || e), console: col.console.slice(-10), exceptions: col.exceptions.slice(0, 5) });
  process.exitCode = 1;
} finally { try { await fetch(cdp.base + '/json/close/' + cdp.targetId).catch(() => {}); } catch (_) {} cdp.close(); }
