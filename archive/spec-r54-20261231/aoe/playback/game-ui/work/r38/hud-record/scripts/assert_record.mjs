#!/usr/bin/env node
// R38-HUD-RECORD: DOM / computed-style assertions for the two default-candidate changes.
// Runs the same frame (hd-02 = 1463, same manual camera as the 18-frame capture) against a private
// ephemeral server.mjs + loopback transport on a self-made snapshot (tmp/snap-base | tmp/snap-cand).
// Usage: node scripts/assert_record.mjs --variant base|cand [--query ""|"?rtfit=1"] [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, makeCheck, finish, GATE, sleep, freeMB } from '../tools/r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const variant = arg('variant', 'cand');
const query = arg('query', '');
const label = arg('out', 'assert-record-' + variant + (query ? '-rtfit' : ''));
const snap = path.join(GATE, 'tmp', 'snap-' + variant);
const specs = JSON.parse(fs.readFileSync(path.join(GATE, 'scripts/specs18.json'), 'utf8'));
const spec = specs.find((s) => s.name === 'hd-02');
const report = makeReport('aoe-r38-hud-record/assert/1', snap);
report.variant = variant; report.query = query; report.freeMB0 = freeMB();
const check = makeCheck(report);
const H = createHarness(report, { snap, minFree: 40 });

const EXPR = `(() => {
  const q = (s) => document.querySelector(s);
  const srect = q('#stage').getBoundingClientRect();
  const rel = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return { x: +(r.left - srect.left).toFixed(2), y: +(r.top - srect.top).toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2) }; };
  const cs = (sel, prop) => { const el = q(sel); return el ? getComputedStyle(el)[prop] : null; };
  const rt = q('#record-table');
  const rows = [...document.querySelectorAll('#record-rows .rt-row')].map((el) => ({ top: +(el.getBoundingClientRect().top - rt.getBoundingClientRect().top).toFixed(2), h: +el.getBoundingClientRect().height.toFixed(2), k: el.dataset.k, imgs: el.querySelectorAll('img').length }));
  const api = window.__GAME_UI__.api;
  const st = api.getState();
  const rtInfo = api.getRecordTable ? api.getRecordTable() : null;
  const cv = q('#hudtext'); const ctx = cv && cv.getContext ? null : null;
  return {
    search: location.search, ready: st.ready, frame: st.frame, playing: st.playing, selectedId: st.selectedId, rows: st.rows,
    record: { hidden: rt.hidden, z: cs('#record-table', 'zIndex'), rect: rel(rt), rows },
    bg: { z: cs('#record-table .rt-bg', 'zIndex'), rect: rel(q('#record-table .rt-bg')) },
    hudtext: { z: cs('#hudtext', 'zIndex'), rect: rel(q('#hudtext')) },
    selbg: { z: cs('#sel-bg', 'zIndex'), hidden: q('#sel-bg').hidden },
    replayChrome: { z: cs('#replay-chrome', 'zIndex'), rect: rel(q('#replay-chrome')) },
    rgArt: { z: cs('#rg-art', 'zIndex'), rect: rel(q('#rg-art')) },
    recordTable: rtInfo,
    canvasPx: cv ? { w: cv.width, h: cv.height } : null,
    stageOrder: [...q('#stage').children].map((e) => e.id || e.className || e.tagName).filter((x) => ['record-table', 'sel-bg', 'hudtext', 'replay-chrome', 'map'].includes(x)),
  };
})()`;

try {
  await H.start();
  const boot = await H.goto(H.origin + '/' + query, 'default-load');
  report.boot = boot;
  report.origin = H.origin;
  await H.api('setSpeed', 1); await sleep(120);
  await H.api('seekFrame', spec.frame);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === spec.frame && s.dataFrame === spec.frame && s.rows > 0; }, 90000, 'seek');
  await H.api('setManualCamera', spec.u, spec.v, spec.s); await sleep(1200);
  const d = await H.ev(EXPR, false);
  report.dom = d;
  await H.shot(label + '.png');
  report.stateAtShot = await H.api('getState');

  const rowTops = d.record.rows.map((r) => r.top);
  const diffs = rowTops.slice(1).map((v, i) => +(v - rowTops[i]).toFixed(2));
  report.rowPitchMeasured = { first: rowTops[0], diffs };
  const pitchOK = diffs.length >= 2 && diffs.every((v) => Math.abs(v - 16.5) <= 0.02);
  if (variant === 'base') {
    check('base: #record-table z-index is 8 (pre-R38)', d.record.z === '8', d.record.z);
    check('base: #hudtext z-index is 7', d.hudtext.z === '7', d.hudtext.z);
    check('base: DOM row pitch is 15.75 (old value)', diffs.length >= 2 && Math.abs(diffs[0] - 15.75) <= 0.02, JSON.stringify(diffs));
  } else {
    check('cand: #record-table z-index is 6', d.record.z === '6', d.record.z);
    check('cand: #hudtext z-index is 7 and is painted above the record-table background (7 > 6)', d.hudtext.z === '7' && Number(d.hudtext.z) > Number(d.record.z), JSON.stringify({ hudtext: d.hudtext.z, record: d.record.z }));
    check('cand: record-table bg child stays z auto/0 inside the panel, full 684x206.5 at 258,873', d.bg.rect && d.bg.rect.w === 684 && d.bg.rect.h === 206.5 && d.bg.rect.x === 258 && d.bg.rect.y === 873, JSON.stringify(d.bg));
    check('cand: paint order DOM: map < replay-chrome(z6) < record-table(z6, later => above chrome) < hudtext(z7)', Number(d.record.z) === Number(d.replayChrome.z) && d.stageOrder.indexOf('record-table') > d.stageOrder.indexOf('replay-chrome') && d.stageOrder.indexOf('hudtext') > d.stageOrder.indexOf('record-table'), JSON.stringify({ order: d.stageOrder, record: d.record.z, chrome: d.replayChrome.z, hudtext: d.hudtext.z }));
    check('cand: DOM row pitch is 16.5 px (8 rows)', pitchOK && d.record.rows.length === 8, JSON.stringify(diffs));
  }
  check('record table visible and default selection empty', d.record.hidden === false && d.selectedId === null, JSON.stringify({ hidden: d.record.hidden, selectedId: d.selectedId }));
  check('record table API has 8 rows with names', !!(d.recordTable && d.recordTable.rows && d.recordTable.rows.length >= 8 && d.recordTable.rows[0].name), JSON.stringify(d.recordTable && d.recordTable.rows && d.recordTable.rows.slice(0, 2)));
  check('rtfit stays opt-in: query ' + JSON.stringify(query) + ' -> location.search ' + JSON.stringify(d.search), query === '' ? d.search === '' : d.search === query, d.search);
  check('no runtime exceptions', report.exceptions.length === 0, JSON.stringify(report.exceptions.slice(0, 2)));
  report.okSoFar = true;
} catch (e) {
  report.fatal = String(e && e.stack || e); check('run completed', false, report.fatal.slice(0, 400));
} finally {
  try { await H.close(); } catch (_) {}
  finish(report, label, check);
  process.exit(report.ok ? 0 : 1);
}
