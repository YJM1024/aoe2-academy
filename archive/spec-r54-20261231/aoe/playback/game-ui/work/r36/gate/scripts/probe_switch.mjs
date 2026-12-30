#!/usr/bin/env node
// r36 gate: WebGL path proof + fallback switch probes on snapshot.
// Modes: default | colorlight0 | hudfix0 | gamemusic0 | force2d
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const mode = arg('mode', 'default');
const snap = snapshotDir(arg('snap', 'snap'));
const query = { default: '', colorlight0: '?colorlight=0', hudfix0: '?hudfix=0', gamemusic0: '?gamemusic=0', force2d: '' }[mode];
if (query === undefined) throw new Error('unknown mode ' + mode);
const FRAME = Number(arg('frame', '1200'));
const report = makeReport('aoe-r36-switch-probe/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 250) });
const PICK_EXPR = `(() => { const S = window.__GAME_UI__.state; const p = S.r33Post; return { frame: S.frame, dataFrame: S.dataFrame, playing: S.playing, ready: S.ready, renders: S.renders, r33LightApplied: S.r33LightApplied, r34LitSprites: S.r34LitSprites, r33Post: p ? { path: p.path, pixels: p.pixels, cc: p.cc, preset: p.preset } : null, r33PostCalls: S.r33PostCalls, r33PostError: S.r33PostError || null, r33LightError: S.r33LightError || null, hudfix: S.hudfix || null }; })()`;
const pick = () => H.ev(PICK_EXPR);
const out = { mode, query, frame: FRAME };
try {
  await H.start();
  await H.goto(H.origin + '/' + query, 'load');
  await H.api('seekFrame', FRAME);
  await sleep(700);
  out.state = await pick();
  out.switches = await H.ev(`(() => { const s = window.__GAME_UI__ && window.__GAME_UI__.state; const a = window.R33_LIGHT && window.R33_LIGHT._state ? window.R33_LIGHT._state() : null; return { R33_LIGHT: !!window.R33_LIGHT, force2DFlag: !!(window.R33_LIGHT && window.R33_LIGHT._force2D), force2D: window.R33_LIGHT ? (typeof window.R33_LIGHT._force2D !== 'undefined' ? window.R33_LIGHT._force2D : null) : null, glState: a, HUD_FIX: window.__HUD_FIX__, COLORPIPE: typeof COLORPIPE !== 'undefined' ? COLORPIPE : 'n/a' }; })()`);
  await H.shot('switch-' + mode + '.png');
  if (mode === 'force2d' || mode === 'default' || mode === 'colorlight0') {
    // force the 2D executor and re-render the same frame
    await H.ev(`(() => { if (!window.R33_LIGHT) throw new Error('no R33_LIGHT'); window.R33_LIGHT._force2D = true; return true; })()`);
    await H.api('seekFrame', FRAME);
    await sleep(700);
    out.afterForce2D = await pick();
    out.afterForce2D_gl = await H.ev(`window.R33_LIGHT._state ? window.R33_LIGHT._state() : null`);
    await H.shot('switch-' + mode + '-force2d.png');
  }
  if (mode === 'gamemusic0') {
    out.music = await H.ev(`(() => { const m = window.__R33_MUSIC__; if (!m) return null; const s = m.state(); return { enabled: s.enabled, phase: s.phase, playing: s.playing, unlocked: s.unlocked, starts: s.starts, ctxState: s.ctxState, error: s.error || null }; })()`);
  }
  if (mode === 'hudfix0') {
    out.dom = await H.ev(`(() => { const f = (id) => { const e = document.getElementById(id); if (!e) return null; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return { hidden: e.hidden, display: cs.display, w: Math.round(r.width), h: Math.round(r.height) }; }; return { top: f('hudfix-top'), bottom: f('hudfix-bottom') }; })()`);
  }
  out.exceptions = report.exceptions.length; out.consoleErrors = report.consoleErrors.length; out.httpErrors = report.httpErrors.length;
  fs.writeFileSync(path.join(GATE, 'results', 'switch-' + mode + '.json'), JSON.stringify({ out, report }, null, 2));
  console.log('SWITCH', mode, JSON.stringify(out));
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
