#!/usr/bin/env node
// ref_capture.mjs — one headless Chrome on a given snapshot, seek to one frame, take a full-page screenshot + record errors.
// Usage: node scripts/ref_capture.mjs --snap DIR --query "" --frame 1200 --shot NAME.png --label NAME
import fs from 'node:fs';
import path from 'node:path';
import { snapshotDir, makeReport, makeCheck, makeNa, createHarness, finish, sleep, GATE } from './r30_lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i >= 0 ? process.argv[i + 1] : d; };
const snap = snapshotDir(arg('snap'));
const query = arg('query', '');
const frame = Number(arg('frame', '1200'));
const label = arg('label', 'ref');
const shotName = arg('shot', label + '.png');
const report = makeReport('aoe-r33-ref-capture/1', snap);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 300) });
try {
  await H.start();
  await H.goto(H.origin + '/' + query, 'load');
  await H.api('seekFrame', frame);
  await sleep(900);
  const st = await H.api('getState');
  await H.shot(shotName);
  report.measurements = { frame: st.frame, timeMs: st.timeMs, renders: st.renders, errors: st.errors || null };
  report.ok = report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0;
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
  console.log('REF', label, 'frame', st.frame, 'ok', report.ok, 'ex', report.exceptions.length, 'ce', report.consoleErrors.length, 'le', report.logErrors.length, 'http', report.httpErrors.length);
} catch (e) { console.error('FATAL', e && e.stack || e); process.exitCode = 1; }
try { await H.close(); } catch (_) {}
process.exit(process.exitCode || 0);
