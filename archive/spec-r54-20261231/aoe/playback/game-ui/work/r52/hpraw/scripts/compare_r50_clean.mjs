#!/usr/bin/env node
// R52 hpraw: offline re-evaluation of the 26 "clean" bars from R50's fill_rule_compare against the candidate rule
// (int HP = trunc(f32 hpDisplay), fill pixels = Math.round(28 * intHp/maxHp)) vs the current default rule
// (int HP = trunc(round(hpDisplay*10)/10)). No browser/server/network; reads R50's result text and the scene rows.
// Usage: node compare_r50_clean.mjs [guiDir] > results/r50-clean-recheck.json
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const here = path.dirname(new URL(import.meta.url).pathname);
const gui = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(here, '../../../..');
const txt = fs.readFileSync(path.join(gui, 'work/r50/hpbar-geometry/results/fill_rule_compare.json'), 'utf8');
const re = /"frame": "(\d+)",\s*"id": (\d+),\s*"hp": ([0-9.]+),\s*"mh": (\d+),\s*"ref_run": (\d+),\s*"cur_round": (\d+),\s*"eng_cov": (\d+),\s*"eng_round": (\d+),\s*"clean": (true|false)/g;
const bars = []; let m;
while ((m = re.exec(txt))) bars.push({ frame: m[1], id: +m[2], hp: +m[3], mh: +m[4], ref_run: +m[5], cur_round: +m[6], eng_cov: +m[7], eng_round: +m[8], clean: m[9] === 'true', order: bars.length });
const clean = bars.filter((b) => b.clean);
// Frames per R50 label: chosen so that every clean bar of that label matches its hp/mh in the real rows.
const FR = { '04': 1671, '05': 1747, '07': 2333, '08': 2374, '18': 7418 };
const { SceneReader } = await import(pathToFileURL(path.join(gui, 'server/scene-reader.mjs')).href);
const sr = new SceneReader(path.join(gui, '../scene/samples/short-extra-fast'), { cacheLimit: 1, validateHash: false });
const ids = sr.entitiesIds();

const out = { schema: 'r52-hpraw/r50-clean-recheck/1', framesUsed: FR,
  rule: { current: 'Math.round(28 * (round(raw*10)/10) / mh), gate rounded>=1 [app.js drawHpBars]', candidate: 'Math.round(28 * trunc(raw) / mh), gate trunc(raw)>=1' },
  clean: clean.length, perLabel: {}, diffs: [] };
const rowsBy = {};
for (const lab of Object.keys(FR)) rowsBy[lab] = new Map(sr.rowsAtInternal(FR[lab]).rows.map(({ index, row }) => [ids[index], row]));

let candMatch = 0, curMatch = 0, rawMatch = 0;
for (const b of clean) {
  const r = rowsBy[b.frame].get(b.id);
  if (!r) { out.diffs.push({ ...b, err: 'row missing' }); continue; }
  const tRaw = Math.trunc(r.hpDisplay);
  const curWire = Math.round(r.hpDisplay * 10) / 10;
  const tCur = Math.trunc(curWire);
  // current app.js: gate rounded >= 1, ratio = rounded/maxHp, fill = Math.round(28*ratio)
  const pxCand = (tRaw >= 1) ? Math.max(0, Math.min(28, Math.round(28 * (tRaw / r.maxHp)))) : 0;
  const pxCur = (curWire >= 1) ? Math.max(0, Math.min(28, Math.round(28 * (curWire / r.maxHp)))) : 0;
  if (pxCand === b.ref_run) candMatch++;
  if (pxCur === b.ref_run) curMatch++;
  if (Math.round(28 * (r.hpDisplay / r.maxHp)) === b.ref_run) rawMatch++;
  out.perLabel[b.frame] = out.perLabel[b.frame] || { total: 0, candMatch: 0, curMatch: 0 };
  out.perLabel[b.frame].total++;
  if (pxCand === b.ref_run) out.perLabel[b.frame].candMatch++;
  if (pxCur === b.ref_run) out.perLabel[b.frame].curMatch++;
  if (pxCand !== b.ref_run || pxCur !== b.ref_run) {
    out.diffs.push({ frame: b.frame, frameNo: FR[b.frame], id: b.id, raw: r.hpDisplay, rounded: curWire, tRaw, tCur, mh: r.maxHp, ref_run: b.ref_run, cur_round_r50: b.cur_round, pxCur, pxCand });
  }
}
out.matches = { candidate: candMatch, current: curMatch, rawNoTrunc: rawMatch, of: clean.length };
out.note = 'Score vs the reference pixel run recorded in R50 (not a new measurement).';
console.log(JSON.stringify(out, null, 1));
