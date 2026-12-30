#!/usr/bin/env node
// R39-OV-04 HP colour candidate probe: engine table A / classic / fit comparison.
// Usage: node scripts/probe_hpcolor.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, finish, sleep, GATE, sha } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = path.resolve(arg('snap', path.join(GATE, 'tmp', 'snap-cand')));
const label = arg('out', 'probe-hpcolor');
const report = makeReport('aoe-r39-hpcolor/probe/1', snap);
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 150), waitFreeMs: Number(process.env.R30_WAIT_FREE || 120000) });
const log = (m) => console.log('[' + new Date().toISOString().slice(11, 19) + '] ' + m);

// expected colour of table A by player number 1..8 (original.pal)
const TABLE_A = [255, 20, 36, 241, 243, 251, 252, 13, 85, 255, 13, 255, 255, 255, 255, 255];
const PAL = { 0: '#000000', 13: '#575757', 20: '#4a79d0', 36: '#ff0000', 85: '#ffb415', 130: '#6a6a6a', 241: '#00ff00', 243: '#ffff00', 251: '#00ffff', 252: '#ff00ff', 255: '#ffffff' };
const EXPECT = TABLE_A.map((i) => PAL[i]);

const EXPR = `(() => {
  const api = window.__GAME_UI__.api; const st = api.getState(); const hp = api.getHpState();
  const d = hp.diag || {};
  return { search: location.search, ready: st.ready, frame: st.frame, dataFrame: st.dataFrame, playing: st.playing, rows: st.rows,
    hp: { enabled: hp.enabled, mode: hp.mode, viewer: hp.viewer, selectedId: hp.selectedId,
      diagEnabled: d.enabled, mode: d.mode, skipped: d.skipped || {}, diagBars: (d.bars || []).length, bars: Array.isArray(hp.bars) ? hp.bars : [],
      flash: d.flash || null },
    errors: st.errors || null };
})()`;

const bars = [];
async function probe(q, name, frame, { sel = null, extra = null } = {}) {
  const before = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length };
  await H.goto(H.origin + '/' + q, name);
  await H.api('setSpeed', 1); await sleep(100);
  await H.api('seekFrame', frame);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === frame && s.dataFrame === frame && s.rows > 0; }, 90000, name + ' seek');
  await sleep(400);
  await H.api('setHpMode', 'always');
  await sleep(300);
  await H.api('setHpMode', 'default');
  await sleep(300);
  if (sel != null) { await H.api('selectEntity', sel); await sleep(500); }
  if (extra) await H.ev(extra);
  await sleep(300);
  const info = await H.ev(EXPR);
  const shot = 'hpcolor-' + name + '-f' + frame + '.png';
  await H.shot(shot);
  const after = { ce: report.consoleErrors.length, ex: report.exceptions.length, le: report.logErrors.length, he: report.httpErrors.length };
  const err = { consoleErrors: after.ce - before.ce, exceptions: after.ex - before.ex, logErrors: after.le - before.le, httpErrors: after.he - before.he };
  const rec = { name, q, frame, sel, shot, info, errors: err };
  bars.push(rec);
  log(name + ' f' + frame + ' ' + JSON.stringify({ bars: info.hp.bars.length, diagBars: info.hp.diagBars, skipped: info.hp.skipped, colors: [...new Set(info.hp.bars.map((b) => b.color))], owners: [...new Set(info.hp.bars.map((b) => b.owner))], err }));
  return rec;
}

try {
  await H.start();
  report.boot = await H.goto(H.origin + '/', 'boot');
  report.origin = H.origin;
  await sleep(800);
  try { await H.api('closeEndPrompt'); } catch (e) {}
  await sleep(300);

  // (a) default table A at a real frame (hd-02 = 1463 used by the R39 merge flag probe)
  const A = await probe('', 'default', 1463);
  A.info.hp.bars.forEach((b) => check('default bar id=' + b.id + ' color=pal[tableA[slot]]',
    b.fitColor === false && b.color === EXPECT[b.slot] && b.colorId === b.owner - 1,
    { id: b.id, owner: b.owner, colorId: b.colorId, slot: b.slot, color: b.color, expected: EXPECT[b.slot], fillIndex: b.fillIndex, troughIndex: b.troughIndex, frameIndex: b.frameIndex, alpha: b.alpha, colorCss: b.colorCss, troughCss: b.troughCss, frameCss: b.frameCss }));
  check('default: diag.bars non-empty', A.info.hp.diagBars > 0 && A.info.hp.bars.length === A.info.hp.diagBars, { diagBars: A.info.hp.diagBars, bars: A.info.hp.bars.length });
  check('default: no colorUnverified / colorInferred', !(A.info.hp.skipped.colorUnverified > 0) && A.info.hp.bars.every((b) => b.colorInferred === false), A.info.hp.skipped);
  check('default: no console errors/exceptions', A.errors.exceptions + A.errors.consoleErrors + A.errors.logErrors + A.errors.httpErrors === 0, A.errors);

  // no-bars comparison shot at the same frame (setHpMode none) for pixel measurement
  await H.api('setHpMode', 'none'); await sleep(400);
  await H.shot('hpcolor-nobars-f1463.png');
  await H.api('setHpMode', 'default'); await sleep(300);

  // (b) ?hpcolor=fit keeps legacy behaviour
  const F = await probe('?hpcolor=fit', 'fit', 1463);
  F.info.hp.bars.forEach((b) => check('fit bar id=' + b.id + ' legacy fit colour path', b.fitColor === true && b.colorInferred === false && b.color === ['#4a79d0', '#ff0000', '#ffb415'][b.colorId] && b.fillIndex === null && b.troughIndex === null, { id: b.id, owner: b.owner, color: b.color, colorId: b.colorId, fitColor: b.fitColor, fillIndex: b.fillIndex, troughIndex: b.troughIndex }));

  // (c) ?hpclassic=1 classic colours (fill 241 green, trough 36 red)
  const C = await probe('?hpclassic=1', 'classic', 1463);
  C.info.hp.bars.forEach((b) => check('classic bar id=' + b.id + ' fill #00ff00 trough #ff0000',
    b.fitColor === false && b.color === '#00ff00' && b.fillIndex === 241 && b.troughIndex === 36 && b.trough === '#ff0000' && b.frameIndex === 0, { id: b.id, owner: b.owner, color: b.color, fillIndex: b.fillIndex, troughIndex: b.troughIndex, trough: b.trough, frameIndex: b.frameIndex }));

  // different owners / colours: force 'always' and a viewer that allows all relations, at several frames
  await H.goto(H.origin + '/', 'owners');
  await H.api('setHpMode', 'always'); await H.api('setHpViewer', 1);
  report.owners = {};
  for (const f of [1463, 2000, 3000, 5000]) {
    await H.api('seekFrame', f);
    await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === f && s.dataFrame === f && s.rows > 0; }, 90000, 'owners seek ' + f);
    await sleep(500);
    const info = await H.ev(EXPR);
    report.owners[f] = { bars: info.hp.bars.length, owners: [...new Set(info.hp.bars.map((b) => b.owner))], colors: [...new Set(info.hp.bars.map((b) => b.color))], allOK: info.hp.bars.every((b) => b.color === EXPECT[b.slot]) };
    log('owners f' + f + ' ' + JSON.stringify({ bars: info.hp.bars.length, owners: report.owners[f].owners, colors: report.owners[f].colors }));
    if (info.hp.bars.length) await H.shot('hpcolor-owners-f' + f + '.png');
  }

  // (d) boundary frames 0 and 9486 do not throw
  for (const f of [0, 9486]) {
    await H.api('seekFrame', f);
    await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === f && s.dataFrame === f; }, 90000, 'edge seek ' + f);
    await sleep(500);
    const info = await H.ev(EXPR);
    report['edge' + f] = { frame: info.frame, dataFrame: info.dataFrame, bars: info.hp.bars.length, errors: info.errors, page: await H.ev('document.title') };
    check('edge frame ' + f + ' no page error', info.errors == null || info.errors === false || info.errors === '' , info.errors);
    await H.shot('hpcolor-edge-f' + f + '.png');
  }

  // selection: find an entity and select it, check hp bar appears with selection (mode default)
  report.selection = {};
  await H.api('seekFrame', 1463);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === 1463 && s.dataFrame === 1463; }, 90000, 'sel seek');
  await H.api('setHpMode', 'default');
  await sleep(400);
  try {
    const hits = await H.ev(`window.__GAME_UI__.api.listHitEntities(600)`);
    report.selection.hits = hits.filter((x) => x.ownerId >= 1 && x.ownerId <= 8).slice(0, 10);
    const own = hits.filter((x) => x.ownerId >= 1 && x.ownerId <= 8);
    if (own.length) {
      const h = own[0];
      await H.api('selectEntity', h.id);
      await sleep(600);
      const info = await H.ev(EXPR);
      report.selection.after = { selected: h.id, owner: h.ownerId, bars: info.hp.bars.length, selBars: info.hp.bars.filter((b) => b.selected).map((b) => ({ id: b.id, owner: b.owner, color: b.color, selected: b.selected })) };
      await H.shot('hpcolor-selected-f1463.png');
    }
  } catch (e) { report.selection.error = String(e && e.message || e); }

  report.measurements = { bars, tableA: TABLE_A, pal: PAL, expect: EXPECT };
  report.final = { consoleErrors: report.consoleErrors.length, exceptions: report.exceptions.length, logErrors: report.logErrors.length, httpErrors: report.httpErrors.length };
  log('final errors ' + JSON.stringify(report.final));
  check('whole run: zero console errors / exceptions', report.final.consoleErrors + report.final.exceptions + report.final.logErrors + report.final.httpErrors === 0, report.final);
} catch (e) {
  report.fatal = String(e && e.stack || e);
  console.log('FATAL', report.fatal);
  check('probe completed without fatal', false, String(e && e.message || e));
} finally {
  try { await H.close(); } catch (e) {}
}
finish(report, label, check);
