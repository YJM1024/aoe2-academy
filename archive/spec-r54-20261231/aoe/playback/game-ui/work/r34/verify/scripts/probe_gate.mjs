#!/usr/bin/env node
// probe_gate.mjs — R33 merge gate probes, one query per invocation.
//   --mode domhud    : read #hudfix-top/#hudfix-bottom visibility + __HUD_FIX__ (after ready)
//   --mode audio     : fresh navigation, NO userGesture eval: read __R33_MUSIC__.state() before any
//                      real input, then dispatch a real keydown (CDP Input.dispatchKeyEvent), re-read.
// Usage: node scripts/probe_gate.mjs --snap snap --query "?hudfix=0" --mode domhud --label domhud-hudfix0
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap', 'snap')); const query = arg('query', ''); const mode = arg('mode', 'domhud'); const label = arg('label', mode);
const report = makeReport('aoe-r33-merge-probe/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 200) });
const out = { mode, query, label };
// raw eval without userGesture (does not grant activation)
const evRaw = async (expression, awaitPromise = false) => { const r = await H.cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise }); if (r.exceptionDetails) throw new Error('raw eval: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result?.value; };
const mus = `(() => { const m = window.__R33_MUSIC__; if (!m) return null; const s = m.state(); return { state: s.state, enabled: s.enabled, playing: s.playing, unlocked: s.unlocked, phase: s.phase, ctxState: s.ctxState, starts: s.starts, loop: s.loop, loopEndS: s.loopEndS, bufferDurationS: s.bufferDurationS, mixTotalDb: s.mix && s.mix.totalDb, error: s.error || null }; })()`;
try {
  await H.start();
  if (mode === 'domhud') {
    await H.goto(H.origin + '/' + query, 'load');
    await sleep(400);
    out.dom = await evRaw(`(() => { const f = (id) => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { x: r.x, y: r.y, w: r.width, h: r.height, display: cs.display, hidden: !!e.hidden, bg: cs.backgroundImage.slice(0, 90) }; }; return { q: location.search, hudfix: window.__HUD_FIX__, top: f('hudfix-top'), bottom: f('hudfix-bottom') }; })()`);
    report.ok = report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0;
  } else if (mode === 'audio') {
    // fresh document, no user-gesture evaluation at all until the CDP key event
    await H.cdp('Page.navigate', { url: H.origin + '/' + query });
    await H.waitFor(async () => { try { return await evRaw('window.__GAME_UI__ && window.__GAME_UI__.state && window.__GAME_UI__.state.ready === true'); } catch (_) { return false; } }, 180000, 'raw ready ' + label);
    // wait for the audio buffer to be decoded (no gesture involved)
    await H.waitFor(async () => { try { const s = await evRaw(mus); return s && s.phase !== 'idle' && (s.state === 'map' || s.error) ? s : null; } catch (_) { return null; } }, 60000, 'audio buffer ' + label);
    await sleep(2500);
    out.beforeGesture = await evRaw(mus);
    const st = await evRaw(`(() => { const s = window.__GAME_UI__.state; return { frame: s.frame, ready: s.ready, audioGameMusic: !!window.__R33_MUSIC__ }; })()`);
    out.page = st;
    // gesture: mouse press
    // a real, activating input event through the browser input pipeline (mouse press at world centre)
    await H.cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: 960, y: 500, button: 'left', buttons: 1, clickCount: 1 });
    await H.cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 960, y: 500, button: 'left', buttons: 0, clickCount: 1 });
    await sleep(1200);
    out.afterGesture = await evRaw(mus);
    await sleep(300);
    out.afterGesture2 = await evRaw(mus);
    // mid-loop check
    await sleep(1500);
    out.afterGesture3 = await evRaw(mus);
    report.ok = report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0;
  }
  out.exceptions = report.exceptions; out.consoleErrors = report.consoleErrors; out.logErrors = report.logErrors; out.httpErrors = report.httpErrors;
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify({ out, report }, null, 2));
  console.log(label, JSON.stringify(out).slice(0, 1500));
  console.log('PROBE', label, 'exceptions', report.exceptions.length, 'consoleErrors', report.consoleErrors.length, 'logErrors', report.logErrors.length, 'httpErrors', report.httpErrors.length);
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
