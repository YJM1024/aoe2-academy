#!/usr/bin/env node
// r31-terrain-fix self-test: boot the snapshot in one headless Chrome, capture frame 0 and a few later frames,
// and count pure-background pixels (the regression signature). Usage: node fix_shot.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { makeReport, makeCheck, createHarness, finish, sleep, GATE } from './fix_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = path.resolve(arg('snap', path.join(GATE, 'snap')));
const label = arg('out', 'fix-selftest');
const minFree = Number(process.env.R30_MIN_FREE || 600);
const report = makeReport('aoe-r31-terrain-fix/1', snap);
report.minFree = minFree;
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree, waitFreeMs: Number(process.env.R30_WAIT_FREE || 240000) });

async function main() {
  await H.start();
  await H.goto(H.origin + '/', 'load');
  const s0 = await H.api('getState');
  report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, ready: s0.ready, renders: s0.renders, cam: s0.cam, errors: s0.errors };
  check('boot: ready, frame 0, 9487 frames, no page errors', s0.ready === true && s0.frame === 0 && s0.frameCount === 9487 && !s0.errors, JSON.stringify(report.measurements.initial).slice(0, 900));
  check('boot: no rendering failures (spritesFailed=0, missingUi empty, ap failedImgs=0)', (s0.spritesFailed || 0) === 0 && (!s0.missingUi || s0.missingUi.length === 0) && ((s0.ap && s0.ap.failedImgs) || 0) === 0, JSON.stringify({ sf: s0.spritesFailed, mu: s0.missingUi, ap: s0.ap && s0.ap.failedImgs }));
  await sleep(800);
  const shot0 = await H.shot('fix-frame0.png');
  report.shots = [shot0];
  // terrain-only background check inside the page: sample the map canvas pixels for the page background colour (#080400)
  // Background #080400 pixel count inside the map canvas + the largest 8-connected cluster (a real terrain gap
  // is a large cluster; isolated 1-11px dots are sprite anti-aliasing / fog-edge pixels present in every build).
  const probe = async () => H.ev(`(() => { const c = document.getElementById('map'); const g = c.getContext('2d'); const W = c.width, Hh = c.height; const d = g.getImageData(0, 0, W, Hh).data; const bg = new Uint8Array(W * Hh); let n = 0; for (let y = 0; y < Hh; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (d[i] === 8 && d[i + 1] === 4 && d[i + 2] === 0) { bg[y * W + x] = 1; n++; } } const seen = new Uint8Array(W * Hh); let largest = 0, comps = 0; for (let i = 0; i < W * Hh; i++) { if (!bg[i] || seen[i]) continue; comps++; const st = [i]; seen[i] = 1; let cnt = 0; while (st.length) { const k = st.pop(); cnt++; const x = k % W, y = (k - x) / W; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= W || ny >= Hh) continue; const j = ny * W + nx; if (bg[j] && !seen[j]) { seen[j] = 1; st.push(j); } } } if (cnt > largest) largest = cnt; } return { bg: n, largest, comps, cam: window.__GAME_UI__.api.getState().cam }; })()`);
  const p0 = await probe();
  report.measurements.bgFrame0 = p0;
  check('terrain frame 0: no background gap (largest #080400 cluster <= 100 px)', p0.largest <= 100, JSON.stringify(p0));
  // seek through several frames: terrain is static, verify no repeated-raise / tearing at other camera positions
  const frames = [1200, 2400, 3600, 4800, 6000];
  const bgByFrame = {};
  for (const f of frames) {
    await H.api('seekFrame', f); await sleep(600);
    bgByFrame[f] = await probe();
    await H.shot('fix-frame' + f + '.png');
  }
  report.measurements.bgByFrame = bgByFrame;
  check('terrain at frames 1200..6000: no background gap (largest cluster <= 100 px)', frames.every((f) => bgByFrame[f].largest <= 100), JSON.stringify(bgByFrame));
  const s1 = await H.api('getState');
  check('run: no page exceptions / console errors', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2) }));
  check('run: no HTTP >= 400, no non-canceled network failures', (report.httpErrors || []).length === 0 && (report.network.failures || []).filter((f) => !f.canceled).length === 0, JSON.stringify((report.httpErrors || []).slice(0, 2)));
  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { finish(report, label, check); } catch (_) {} try { await H.close(); } catch (_) {} process.exit(1); });
