#!/usr/bin/env node
// r38-fx: rule-level check of the corrected FX-17 trajectory-step helpers, no browser needed.
// Extracts the pure function block from the candidate app.js and runs assertions whose expected values are
// derived from the instruction-level reading of 0x292f328 (see results/dis_292f328_full.txt).
// Usage: node scripts/fx17_check.mjs [candidate-app.js] [--out results/fx17-node.json]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const WORK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const outIdx = argv.indexOf('--out');
const outFile = outIdx >= 0 ? argv[outIdx + 1] : 'results/fx17-node.json';
const src = argv.find((a, i) => !a.startsWith('--') && i !== outIdx + 1 && a !== process.argv[0] && a !== process.argv[1]) || path.join(WORK, 'cand/app.js');
const s = fs.readFileSync(path.resolve(WORK, src), 'utf8');
const i = s.indexOf('function fxTrajElapsedSec');
const j = s.indexOf('// FX-19：定义实例表按名线性查找');
if (i < 0 || j < 0) throw new Error('FX-17 block not found in ' + src);
const names = ['fxTrajElapsedSec', 'fxTrajProgress', 'fxTrajStartFade', 'fxTrajStartFadeTick', 'fxTrajFrameIndex', 'fxTrajLife', 'fxTrajPickFrame', 'fxTrajWaitCountdown', 'fxTrajType1StartTick'];
const f = new Function(s.slice(i, j) + '\nreturn {' + names.join(',') + '};')();
const table = [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const tests = {
  'elapsed seconds = (tick-start)/1000 (0x292f67c-fcvt/0x447a0000)': f.fxTrajElapsedSec(10, 3) === 0.007 && f.fxTrajElapsedSec(1000, 0) === 1,
  'progress: kind1 & elapsed<duration => elapsed/duration else 1 (0x292f690-6b0)': f.fxTrajProgress(1, 1, 0.25) === 0.25 && f.fxTrajProgress(1, 1, 1) === 1 && f.fxTrajProgress(1, 1, 1.5) === 1 && f.fxTrajProgress(0, 1, 0.25) === 1,
  'start fade: ended when passed>=dur, else progress*(1-passed/dur) (0x292f6bc-6ec)': f.fxTrajStartFade(1000, 0.5, 1250, 0.8).value === 0.4 && f.fxTrajStartFade(1000, 0.5, 1500, 0.8).ended === true && f.fxTrajStartFade(0, 0.5, 1500, 0.8).value === 0.8,
  'fade trigger: only kind10==1 && kind18==3; remain>0=>0; else tick+max(0,trunc(remain*1000)) (0x292f6f0-734)': f.fxTrajStartFadeTick(1000, 1, 3, 2, 0.5, 2) === 1000 && f.fxTrajStartFadeTick(1000, 1, 3, 2, 0.5, 1) === 0 && f.fxTrajStartFadeTick(1000, 0, 3, 2, 0.5, 2) === 0 && f.fxTrajStartFadeTick(1000, 1, 4, 2, 0.5, 2) === 0,
  'frame index: (trunc(rounds*perRound*progress) mod perRound)+first through table (0x292f8b0-8d8)': f.fxTrajFrameIndex(0.5, 10, 2, 0, table) === 10 && f.fxTrajFrameIndex(0.6, 10, 2, 0, table) === 12 && f.fxTrajFrameIndex(0.99, 10, 2, 0, table) === 19 && f.fxTrajFrameIndex(1, 10, 2, 0, table) === 10 && f.fxTrajFrameIndex(0.4, 5, 1, 100, table) === null,
  'life mode1: elapsed<life => elapsed/life else stop(null); mode2: frac((elapsed+phase)/life) (0x292f7e4, 0x292f894)': f.fxTrajLife(1, 0.5, 0, 2) === 0.25 && f.fxTrajLife(1, 2, 0, 2) === null && f.fxTrajLife(2, 0.5, 0.3, 2) === 0.4 && f.fxTrajLife(2, 1.5, 0.3, 2) === 0.9 && f.fxTrajLife(0, 0.5, 0, 2) === null,
  'wait countdown left-dt; type1 start tick = tick - trunc(f54*life*1000)': f.fxTrajWaitCountdown(0.5, 0.2) === 0.3 && f.fxTrajType1StartTick(10, 0.5, 2) === -990,
};
const r = { schema: 'r38-fx/fx17-check/1', source: path.relative(WORK, path.resolve(WORK, src)), generatedAt: new Date().toISOString(), tests, ok: Object.values(tests).every(Boolean) };
fs.mkdirSync(path.dirname(path.resolve(WORK, outFile)), { recursive: true });
fs.writeFileSync(path.resolve(WORK, outFile), JSON.stringify(r, null, 1));
console.log(JSON.stringify(r, null, 1));
process.exit(r.ok ? 0 : 1);
