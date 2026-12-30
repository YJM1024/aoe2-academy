// Find what stalls the main thread ~500ms after resuming playback from a paused seek.
// Records Long Tasks (PerformanceObserver 'longtask') around: pause -> seekFrame(8100) while paused -> click play.
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = process.argv[2] || 'http://127.0.0.1:54488';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const cdp = await attachPage({ port: 9333, label: 'probe-stall', fresh: true });
const col = installCollectors(cdp);
async function waitExpr(expr, timeoutMs = 60000) { const t0 = Date.now(); for (;;) { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return; if (Date.now() - t0 > timeoutMs) throw new Error('timeout ' + expr.slice(0, 100)); await sleep(60); } }
async function pollFor(ms, label, rows) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try { rows.push(await cdp.eval('(() => { const s = window.W4RealtimeAudio.getState(); const st = window.__GAME_UI__.api.getState(); return { wall: Math.round(performance.now()*10)/10, frame: st.frame, playing: st.playing, tick: s.lastTick, drops: s.stats.droppedLate, sched: s.stats.scheduled, lt: window.__lt ? window.__lt.length : -1, ap: !!window.__lt }; })()', { awaitPromise: false })); } catch (e) { rows.push({ err: String(e).slice(0, 120), wall: Date.now() - t0 }); }
    await sleep(12);
  }
}
try {
  await openPage(cdp, BASE + '/?bgm=0', { readyExpr: READY, readyTimeoutMs: 120000 });
  await waitExpr("window.W4RealtimeAudio && window.W4RealtimeAudio.getState().loadState === 'ready'", 30000);
  await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
  await cdp.eval("window.__lt = []; window.__ltObs = new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lt.push({ start: Math.round(e.startTime*10)/10, dur: Math.round(e.duration*10)/10, name: e.name, entryType: e.entryType }); }); window.__ltObs.observe({ entryTypes: ['longtask'] }); window.__marks = []; 'ok'");
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(200);
  await clickElement(cdp, '#btn-play'); await sleep(2500);
  const rows = [];
  await cdp.eval("window.__marks.push({ k: 'pause-click', t: performance.now() }); 'ok'");
  await clickElement(cdp, '#btn-play'); await sleep(700);
  await cdp.eval("window.__marks.push({ k: 'seek-start', t: performance.now() }); 'ok'");
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)');
  await cdp.eval("window.__marks.push({ k: 'seek-done', t: performance.now() }); 'ok'");
  await pollFor(900, 'paused-after-seek', rows);
  await cdp.eval("window.__marks.push({ k: 'play-click', t: performance.now() }); 'ok'");
  const click = await clickElement(cdp, '#btn-play');
  await pollFor(1400, 'resume', rows);
  const out = await cdp.eval("({ lt: window.__lt, marks: window.__marks, now: performance.now() })");
  saveEvidence(WORK, 'probe-resume-stall.json', { click, rows, lt: out.lt, marks: out.marks });
  console.log('MARKS', JSON.stringify(out.marks));
  console.log('LONG TASKS', JSON.stringify(out.lt));
  console.log('ROWS after seek-done (wall|frame|playing|tick.wall|tick.target|drops|sched|ltcount):');
  for (const r of rows) console.log([r.wall, r.frame, r.playing, r.tick ? r.tick.wall : null, r.tick ? r.tick.target : null, r.drops, r.sched, r.lt, r.err || ''].join(' '));
  console.log('CONSOLE', JSON.stringify({ n: col.console.length, errors: col.console.filter(c => c.type === 'error').map(c => c.text.slice(0, 200)), exceptions: col.exceptions.slice(0, 4) }));
} catch (e) {
  console.error('STALL FAIL', e && e.stack || e);
  saveEvidence(WORK, 'probe-resume-stall-fail.json', { error: String(e && e.stack || e), console: col.console.slice(-10), exceptions: col.exceptions.slice(0, 5) });
  process.exitCode = 1;
} finally { try { await fetch(cdp.base + '/json/close/' + cdp.targetId).catch(() => {}); } catch (_) {} cdp.close(); }
