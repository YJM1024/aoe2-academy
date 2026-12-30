#!/usr/bin/env node
// pixel_eq.mjs — R32 gate step: independent pixel-equivalence probe, candidate (7738a650) vs baseline (public 37ddf06e).
// One headless Chrome sequentially; for a fixed list of views (frame/zoom/camera) capture the map canvas on the
// candidate snapshot, then on the baseline snapshot copy (work/r31/merge2/snap, app.js 37ddf06e), same sequence.
// Then compare the PNG pairs byte-for-byte (pixel diff via pngdiff.mjs, run afterwards in the shell step).
// Usage: node pixel_eq.mjs [--out eq-r32]
import fs from 'node:fs';
import path from 'node:path';
import { makeReport, makeCheck, makeNa, createHarness, finish, sleep, snapshotDir, labelFor } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const out = arg('out', 'eq-r32');
const minFree = Number(process.env.R30_MIN_FREE || 700);
const CAND = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r32/perf-fix/snap';
const BASE = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r31/merge2/snap';
const report = makeReport('aoe-r32-pixel-eq/1', CAND);
report.baseSnapshot = BASE; report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap: CAND, minFree });

// views: name → action applied after goto (fresh boot per snapshot, actions applied in order on the same page)
const VIEWS = [
  ['f0', async (A) => { await A('seekFrame', 0); }],
  ['f200', async (A) => { await A('seekFrame', 200); }],
  ['f1200', async (A) => { await A('seekFrame', 1200); }],
  ['f2400', async (A) => { await A('seekFrame', 2400); }],
  ['f3600', async (A) => { await A('seekFrame', 3600); }],
  ['f4800', async (A) => { await A('seekFrame', 4800); }],
  ['f6000', async (A) => { await A('seekFrame', 6000); }],
  ['f7500', async (A) => { await A('seekFrame', 7500); }],
  ['f9000', async (A) => { await A('seekFrame', 9000); }],
  ['f9486', async (A) => { await A('seekFrame', 9486); }],
  ['f1200-zoom075', async (A) => { await A('seekFrame', 1200); await A('setCameraZoom', 0.75); }],
  ['f1200-zoom125', async (A) => { await A('setCameraZoom', 1.25); }],
  ['f2400-manual', async (A) => { await A('setCameraZoom', 1); await A('seekFrame', 2400); await A('setManualCamera', 60, 60, 1.1); }],
  ['f4800-camoff', async (A) => { await A('seekFrame', 4800); await A('setCameraEnabled', false); await A('setManualCamera', 75, 50, 0.9); }],
];

async function capture(snapDir, prefix) {
  const H2 = createHarness(report, { snap: snapDir, minFree });
  await H2.start();
  try {
    await H2.goto(H2.origin + '/', prefix);
    const base = await H2.ev('({app: window.__GAME_UI__.api.getState()})');
    const before = await H2.ev('window.__GAME_UI__.api.getState().renders || 0');
    const info = {};
    for (const [name, act] of VIEWS) {
      await act((m, ...a) => H2.api(m, ...a));
      await sleep(600);
      // wait for a new render to complete
      for (let i = 0; i < 40; i++) { const r = await H2.ev('window.__GAME_UI__.api.getState().renders || 0'); if (r > before) break; await sleep(150); }
      const st = await H2.ev('(() => { const s = window.__GAME_UI__.api.getState(); const c = window.__GAME_UI__.api.getCameraState ? window.__GAME_UI__.api.getCameraState() : null; return { frame: s.frame, playing: s.playing, cam: c && c.cam, zoom: c && c.zoom, enabled: c && c.enabled }; })()');
      info[name] = st;
      await H2.shot(`${prefix}-${name}.png`);
      const shotList = report.shotFiles || (report.shotFiles = []);
    }
    return info;
  } finally { try { await H2.close(); } catch (_) {} }
}

async function main() {
  report.measurements = {};
  report.shotFiles = [];
  report.measurements.cand = await capture(CAND, 'eq-cand');
  report.measurements.base = await capture(BASE, 'eq-base');
  let same = 0;
  for (const [name] of VIEWS) {
    const a = report.measurements.cand[name]; const b = report.measurements.base[name];
    const ok = a && b && a.frame === b.frame && a.playing === b.playing && JSON.stringify(a.cam) === JSON.stringify(b.cam);
    check(`view ${name}: candidate and baseline show identical frame + camera state`, ok, JSON.stringify({ a, b }));
  }
  finish(report, out, check);
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { finish(report, out, check); } catch (_) {} process.exit(1); });
