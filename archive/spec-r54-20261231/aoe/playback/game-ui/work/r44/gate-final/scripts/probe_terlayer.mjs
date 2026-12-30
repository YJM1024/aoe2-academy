#!/usr/bin/env node
// R41-merge: probe the color-terrain ?terlayer=0 switch and the formal /assets/terrain/ routes on the merged candidate.
// Usage: node probe_terlayer.mjs --snap DIR --out NAME
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { snapshotDir, makeReport, makeCheck, createHarness, finish, sleep, GATE } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', 'r41-merge-terlayer');
const report = makeReport('aoe-r41-merge-terlayer/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: 200 });
const FRAME = 1425; // hd-01
const LAYER_FILES = ['terrain/textures/g_ds3.png', 'terrain/textures/g_gr5.png', 'terrain/masks/dirt.png', 'terrain/masks/blend_mask_01.png'];
const shaBuf = (b) => crypto.createHash('sha256').update(b).digest('hex');
const log = (m) => console.log('[' + new Date().toISOString().slice(11, 19) + '] ' + m);

async function run(q, tag) {
  const before = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  await H.goto(H.origin + '/' + q, tag);
  await H.api('setSpeed', 1); await sleep(120);
  await H.api('seekFrame', FRAME);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === FRAME && s.dataFrame === FRAME && s.rows > 0; }, 90000, tag + ' seek');
  await sleep(700);
  const layerReq = (report.network.responses || []).filter((r) => r.phase === tag && /\/assets\/terrain\//.test(r.url || '')).map((r) => ({ url: r.url, status: r.status }));
  const st = await H.ev(`(() => { const s = window.__GAME_UI__.api.getState(); return { ready: s.ready, frame: s.frame, dataFrame: s.dataFrame, rows: s.rows, errors: s.errors || null, query: location.search }; })()`);
  const file = 'terlayer/' + tag + '-f' + FRAME + '.png';
  await H.shot(file);
  const after = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length, nf: (report.network.failures || []).filter((f) => !f.canceled).length };
  const err = { consoleErrors: after.ce - before.ce, exceptions: after.ex - before.ex, logErrors: after.le - before.le, httpErrors: after.he - before.he, nonCanceledNetworkFailures: after.nf - before.nf };
  log(tag + ' ' + JSON.stringify({ q, st, layerReq: layerReq.map((r) => r.url + ':' + r.status), err }));
  return { tag, q, st, layerReq, err, shot: file };
}

async function main() {
  await H.start();
  // formal route bytes: fetch the four layer files through the harness origin (static root = formal playback/assets/extracted)
  const formal = {};
  for (const rel of LAYER_FILES) {
    const r = await fetch(H.origin + '/assets/' + rel);
    const b = Buffer.from(await r.arrayBuffer());
    const disk = path.join(GATE, '..', '..', '..', '..', 'assets', 'extracted', rel);
    formal[rel] = { status: r.status, bytes: b.length, sha256: shaBuf(b), diskSha256: fs.existsSync(disk) ? shaBuf(fs.readFileSync(disk)) : null, diskBytes: fs.existsSync(disk) ? fs.statSync(disk).size : null };
  }
  report.measurements.formal = formal;
  const on = await run('', 'ter-on');
  const off = await run('?terlayer=0', 'ter-off');
  report.measurements.on = on; report.measurements.off = off;

  check('formal route: 4 layer assets served HTTP 200 with bytes identical to playback/assets/extracted/terrain/*',
    Object.values(formal).every((f) => f.status === 200 && f.sha256 === f.diskSha256 && f.bytes === f.diskBytes), JSON.stringify(formal));
  check('default (terlayer on): page loads 4 layer assets from /assets/terrain/ (g_ds3, g_gr5, dirt, blend_mask_01), all 200',
    on.layerReq.length >= 4 && ['g_ds3.png', 'g_gr5.png', 'dirt.png', 'blend_mask_01.png'].every((n) => on.layerReq.some((r) => r.url.endsWith(n) && r.status === 200)) && on.layerReq.every((r) => r.status === 200), JSON.stringify(on.layerReq));
  check('?terlayer=0: page loads and reaches the same frame, plays paused, zero /assets/terrain/ layer requests',
    off.st.ready === true && off.st.frame === FRAME && off.st.dataFrame === FRAME && off.layerReq.length === 0, JSON.stringify({ st: off.st, layerReq: off.layerReq }));
  check('both modes: 0 console errors / exceptions / log errors / HTTP errors / non-canceled network failures',
    Object.values(on.err).every((v) => v === 0) && Object.values(off.err).every((v) => v === 0) && (report.httpErrors || []).length === 0 && (report.network.failures || []).filter((f) => !f.canceled).length === 0, JSON.stringify({ on: on.err, off: off.err }));
  finish(report, label, check);
}

main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { await H.close(); } catch (_) {} finish(report, label, check); process.exit(1); }).finally(async () => { try { await H.close(); } catch (_) {} });
