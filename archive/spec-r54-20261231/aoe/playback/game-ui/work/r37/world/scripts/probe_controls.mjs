#!/usr/bin/env node
// R37-WORLD2 candidate control probe: pause/play/resume, layer switches, console errors, HUD shot.
// Usage: node scripts/probe_controls.mjs --snap cand3
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, createHarness, sleep, GATE } from './world_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap', 'cand3'));
const report = makeReport('aoe-r37-world-controls/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 250) });
const out = { snap, runs: [] };
const STATE = `(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, playing: s.playing, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, renders: s.renders, errors: s.errors || null,
  layers: s.ap.layers, layerDraws: s.ap.layerDraws, scratchMB: s.ap.scratchMB, scratchPeakMB: s.ap.scratchPeakMB,
  layerNotReady: s.ap.layerNotReady, layerWanted: s.ap.layerWanted, renderMsAvg: s.renderMsAvg, interpEnabled: s.interpEnabled, cam: s.cam && s.cam.cam }; })()`;
try {
  await H.start();
  // 1) default load: play -> pause -> resume -> seek -> step
  await H.goto(H.origin + '/', 'load-default');
  await H.api('seekFrame', 1200); await sleep(800);
  const rec = { query: '(default)', checkpoints: [] };
  const push = async (tag) => { rec.checkpoints.push({ tag, t: new Date().toISOString(), ...(await H.ev(STATE)) }); };
  await push('default-paused-1200');
  const t0 = Date.now();
  await H.api('play'); await sleep(3000); await push('after-play-3s');
  await H.api('pause'); await sleep(600); await push('after-pause');
  await H.api('play'); await sleep(1500); await push('after-resume-1.5s');
  await H.api('pause'); await sleep(400);
  await H.api('seekFrame', 3600); await sleep(800); await push('after-seek-3600');
  await H.api('seekFrame', 600); await sleep(800); await push('after-seek-back-600');
  await H.api('play'); await sleep(2000); await push('after-play2-2s');
  await H.api('pause'); await sleep(400);
  rec.wallMs = Date.now() - t0;
  // HUD shot (paused, with full HUD) as the HUD-bearing comparison frame
  const HUD_FRAME = 600;
  await H.api('seekFrame', HUD_FRAME); await sleep(900);
  await H.shot('hud-compare-cand3-frame' + HUD_FRAME + '.png');
  rec.hudShot = 'shots/hud-compare-cand3-frame' + HUD_FRAME + '.png';
  await push('hud-shot-frame-' + HUD_FRAME);
  out.runs.push(rec);
  // 2) layer switch URLs
  for (const [name, q] of [['off', '?layers=off'], ['player', '?layers=player'], ['shadow', '?layers=shadow'], ['default-explicit', '?layers=player,shadow']]) {
    await H.goto(H.origin + '/' + q, 'load-' + name);
    await H.api('seekFrame', 1200); await sleep(700);
    await H.api('setSpeed', 1); await sleep(100);
    await H.api('play'); await sleep(1500); await H.api('pause'); await sleep(400);
    const st = await H.ev(STATE);
    out.runs.push({ query: q, tag: name, state: st });
  }
  out.exceptions = report.exceptions.length; out.consoleErrors = report.consoleErrors.length; out.logErrors = report.logErrors.length;
  out.exceptionTexts = report.exceptions.slice(0, 5); out.consoleErrorTexts = report.consoleErrors.slice(0, 5);
  fs.writeFileSync(path.join(GATE, 'results', 'controls-' + path.basename(snap) + '.json'), JSON.stringify({ out, report }, null, 2));
  console.log('CONTROLS', JSON.stringify(out).slice(0, 3500));
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
