#!/usr/bin/env node
// probe_baseline_hudtext.mjs — baseline (current public, app.js 0e12652b…) measurement only:
// how many non-transparent pixels exist in #hudtext rect (460,920)-(684,1059) in the default no-selection state.
// Used to prove that the strict candidate (which removed our CivEmblem drawing) renders exactly the public baseline
// in that region. Not a pass/fail acceptance script.
// Usage: node probe_baseline_hudtext.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, makeCheck, makeNa, createHarness, finish, sleep } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'r40-ctl-baseline-probe');
const minFree = Number(process.env.R30_MIN_FREE || 200);
const report = makeReport('aoe-r40-ctl-baseline-probe/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });
const ev = (js, awaitP = false) => H.ev(js, awaitP);

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  }
  try {
    await H.goto(H.origin + '/', 'default');
    await sleep(300);
    const p0 = await ev(`(() => {
      const cv = document.querySelector('#hudtext');
      const rect = cv.getBoundingClientRect();
      const d = cv.getContext('2d').getImageData(460, 920, 224, 139).data;
      let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) n++;
      const has = (id) => !!document.getElementById(id);
      return { nonzero: n, total: d.length / 4, canvasRect: { x: rect.x, y: rect.y, w: rect.width, h: rect.height }, hasCollapse: has('btn-collapse'), hasExpand: has('btn-expand') };
    })()`);
    report.measurements.p0 = p0;
    console.log('MEASURE nonzero=' + p0.nonzero + ' total=' + p0.total + ' canvas=' + JSON.stringify(p0.canvasRect) + ' hasCollapse=' + p0.hasCollapse + ' hasExpand=' + p0.hasExpand);
    check('baseline (public) measured: no-selection default state, #hudtext emblem-rect opaque pixel count recorded', p0.total === 31136, JSON.stringify(p0));
    const shot = await H.shot('r40-ctl-baseline-f-default.png');
    report.shotFile = shot;
    check('no runtime exceptions / console errors', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2) }));
  } catch (e) {
    report.fatal = String(e && e.stack || e);
    console.log('FATAL', e);
  } finally {
    try { await H.close(); } catch (_) {}
  }
  finish(report, label, check);
  process.exit(report.ok ? 0 : 1);
}
main();
