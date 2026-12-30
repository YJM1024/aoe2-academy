// Focused follow-ups after main probe:
//  (1) B4 pause->seek->resume: read dropsLog (late entries) to explain droppedLate.
//  (2) legacy fallback: ?audio=0 and plan-404 fallback must actually play the legacy <audio> preview once world >= track A (13702.7ms).
import { attachPage, installCollectors, openPage, clickElement, saveEvidence, sleep } from './cdp-lib.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const BASE = process.argv[2] || 'http://127.0.0.1:54488';
const READY = "window.__GAME_UI__ && window.__GAME_UI__.api && window.__GAME_UI__.api.getState().ready === true";
const cdp = await attachPage({ port: 9333, label: 'probe-b4', fresh: true });
const col = installCollectors(cdp);
async function waitExpr(expr, timeoutMs = 60000) { const t0 = Date.now(); for (;;) { const ok = await cdp.eval('(() => { try { return !!(' + expr + '); } catch (e) { return false; } })()', { awaitPromise: false }); if (ok) return; if (Date.now() - t0 > timeoutMs) throw new Error('timeout ' + expr.slice(0, 100)); await sleep(60); } }
try {
  await cdp.send('Page.enable'); await cdp.send('Runtime.enable'); await cdp.send('Log.enable'); await cdp.send('Network.enable');
  /* ---------- (1) B4 debug ---------- */
  await openPage(cdp, BASE + '/?bgm=0', { readyExpr: READY, readyTimeoutMs: 120000 });
  await waitExpr("window.W4RealtimeAudio && window.W4RealtimeAudio.getState().loadState === 'ready'", 30000);
  await cdp.eval('window.__GAME_UI__.api.setRealtimeAudioOptions({ only: null, minGapMs: 300 })');
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8635)'); await sleep(250);
  await clickElement(cdp, '#btn-play'); await sleep(9000);
  const pre = await cdp.eval(`(() => { const s = window.W4RealtimeAudio.getState(); return { frame: window.__GAME_UI__.api.getState().frame, playing: s.playing, stats: s.stats, dropsLast: s.drops.slice(-6) }; })()`);
  await clickElement(cdp, '#btn-play');
  const atPause = await cdp.eval(`(() => { const s = window.W4RealtimeAudio.getState(); const r = window.W4RealtimeAudio._debug; return { playing: s.playing, frame: window.__GAME_UI__.api.getState().frame, stats: s.stats, anchor: s.anchor, drops: r.dropsLog.slice(-80) }; })()`);
  await sleep(700);
  await cdp.eval('window.__GAME_UI__.api.seekFrame(8100)'); await sleep(600);
  const paused = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const s = window.W4RealtimeAudio.getState(); return { playing: s.playing, frame: a.getState().frame, timeMs: a.getState().timeMs, stats: s.stats, dropsTotal: s.dropsTotal, lastPausedSeek: s.lastPausedSeek }; })()`);
  await clickElement(cdp, '#btn-play');
  await sleep(1300);
  const after = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const s = window.W4RealtimeAudio.getState(); const r = window.W4RealtimeAudio._debug; return { playing: s.playing, frame: a.getState().frame, timeMs: a.getState().timeMs, stats: s.stats, dropsTotal: s.dropsTotal, drops: r.dropsLog.slice(-120), voicesLast: s.lastVoices.slice(-16), lastTick: s.lastTick }; })()`);
  saveEvidence(WORK, 'probe-b4-debug.json', { pre, atPause, paused, after });
  const late = after.drops.filter(d => d.reason === 'late');
  console.log('B4DBG pre', JSON.stringify({ playing: pre.playing, frame: pre.frame, droppedLate: pre.stats.droppedLate }));
  console.log('B4DBG atPause', JSON.stringify({ playing: atPause.playing, frame: atPause.frame, droppedLate: atPause.stats.droppedLate, dropsTail: atPause.drops.slice(-4) }));
  console.log('B4DBG paused', JSON.stringify(paused));
  console.log('B4DBG after', JSON.stringify({ playing: after.playing, frame: after.frame, timeMs: after.timeMs, stats: after.stats, droppedLate: after.stats.droppedLate, nDrops: after.drops.length, late: late.slice(-30), lastTick: after.lastTick }));
  console.log('B4DBG lastVoices', JSON.stringify(after.voicesLast.map(v => ({ id: v.id, frame: v.frame, trigT: v.trigT, ctxStartMs: v.ctxStartMs, wallAtSchedule: v.wallAtSchedule, stopReason: v.stopReason, stopped: v.stopped, ended: v.ended }))));

  /* ---------- (2) legacy ?audio=0 at track A ---------- */
  const runLegacy = async (label, url) => {
    await openPage(cdp, url, { readyExpr: READY, readyTimeoutMs: 120000 });
    await sleep(1500);
    const before0 = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const m = a.getMusicState(); const r = a.getRealtimeAudioState(); return { rtMode: r.mode, loadState: r.loadState, loadError: r.loadError, music: { paused: m.paused, currentTime: m.currentTime, src: m.src, plays: m.plays, targetFileS: m.targetFileS, track: m.track, realtime: m.realtime, userGesture: m.userGesture, readyState: m.readyState } }; })()`);
    const seek = await cdp.eval('window.__GAME_UI__.api.seekFrame(800)'); await sleep(300);
    const stSeek = await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const m = a.getMusicState(); return { frame: a.getState().frame, timeMs: a.getState().timeMs, paused: m.paused, currentTime: m.currentTime, src: m.src, targetFileS: m.targetFileS, track: m.track, pending: !!m.pendingSeek, readyState: m.readyState }; })()`);
    await clickElement(cdp, '#btn-play');
    const timeline = [];
    for (let i = 0; i < 6; i++) {
      await sleep(500);
      timeline.push(await cdp.eval(`(() => { const a = window.__GAME_UI__.api; const g = a.getState(); const m = a.getMusicState(); return { t: Math.round(performance.now()), frame: g.frame, timeMs: g.timeMs, playing: g.playing, paused: m.paused, currentTime: m.currentTime, targetFileS: m.targetFileS, src: m.src, plays: m.plays, seeks: m.seeks, switches: m.switches, track: m.track, currentTrack: m.currentTrack, readyState: m.readyState, networkState: m.networkState, error: m.error, bufferedS: m.bufferedS, realtime: m.realtime, userGesture: m.userGesture }; })()`));
    }
    saveEvidence(WORK, 'probe-' + label + '.json', { url, before0, seek: seek ? { frame: seek.frame, timeMs: seek.timeMs } : null, stSeek, timeline });
    console.log(label + ' before0', JSON.stringify(before0));
    console.log(label + ' seek', JSON.stringify(stSeek));
    for (const x of timeline) console.log(label + ' ' + JSON.stringify(x));
  };
  await runLegacy('D1b-legacy-audio0-trackA', BASE + '/?audio=0');
  await runLegacy('D2b-legacy-plan404-trackA', BASE + '/?plan=/realtime/missing-plan.json');
  saveEvidence(WORK, 'probe-b4-legacy-console.json', { console: col.console, exceptions: col.exceptions, logEntries: col.logEntries, failed: col.failedRequests.slice(0, 10) });
  console.log('CONSOLE', JSON.stringify({ n: col.console.length, errors: col.console.filter(c => c.type === 'error').map(c => c.text.slice(0, 200)), exceptions: col.exceptions.slice(0, 4), failed: col.failedRequests.slice(0, 6) }));
} catch (e) {
  console.error('DBG FAIL', e && e.stack || e);
  saveEvidence(WORK, 'probe-b4-legacy-fail.json', { error: String(e && e.stack || e), console: col.console.slice(-10), exceptions: col.exceptions.slice(0, 5) });
  process.exitCode = 1;
} finally {
  try { await fetch(cdp.base + '/json/close/' + cdp.targetId).catch(() => {}); } catch (_) {}
  cdp.close();
}
