#!/usr/bin/env node
// Pure-function unit test for the candidate ageBarState, extracted verbatim from cand/app.js.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url)); const ROOT = path.join(DIR, '..', '..');
const src = fs.readFileSync(path.join(ROOT, 'cand/app.js'), 'utf8');
const m = src.match(/const AGE_TECH_W = \[[\s\S]*?function ageBarState\(f, p1\) \{[\s\S]*?\n\}/);
if (!m) { console.error('ageBarState not found'); process.exit(1); }
// R42-merge: merged app.js has ageBarState calling ageNamesForCiv(p1.civ) (R42-HUD). Extract the helper verbatim too.
const styleBlock = src.match(/const R30_CIV_HUD_STYLE = \{[\s\S]*?\};/);
const ageBlock = src.match(/const AGE_ANTIQUITY = [\s\S]*?function ageNamesForCiv\(civ\) \{[\s\S]*?\n\}/);
if (!styleBlock || !ageBlock) { console.error('age-era helper not found', !!styleBlock, !!ageBlock); process.exit(1); }
const AGE = ['黑暗时代', '封建时代', '城堡时代', '帝王时代'];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
globalThis.location = { search: '' }; // real merged code reads location.search at load (AGE_ERA_OFF)
const mk = new Function('AGE', 'clamp', 'ST', 'location', 'URLSearchParams', styleBlock[0] + '\n' + ageBlock[0] + '\n' + m[0] + '\nreturn ageBarState;');
const mkRow = (techId, pr, o = 1, model = 'MakeTechAction') => ({ o, pa: [model, { techId, researchProgress: pr }] });
const cases = [];
function run(name, { p1, rows = [], dataFrame = 5, f = 5, want }) {
  const ST = { rows, dataFrame };
  const got = mk(AGE, clamp, ST, globalThis.location, URLSearchParams)(f, p1);
  let ok = true; const errs = [];
  if (want === null) ok = got === null;
  else for (const k of Object.keys(want)) {
    if (k === 'p') { if (Math.abs(got.p - want.p) > 1e-9) { ok = false; errs.push('p ' + got.p + ' != ' + want.p); } }
    else if (got[k] !== want[k]) { ok = false; errs.push(k + ' ' + got[k] + ' != ' + want[k]); }
  }
  cases.push({ name, ok, got, want, errs });
  console.log(ok ? 'PASS' : 'FAIL', name, JSON.stringify(got), errs.join('; '));
}
run('no player', { p1: null, want: null });
run('idle dark age, no rows', { p1: { age: 0 }, want: { mode: 'static', label: '黑暗时代', to: null, p: 0, ageIdx: 0 } });
run('idle feudal', { p1: { age: 1 }, want: { mode: 'static', label: '封建时代', p: 0, ageIdx: 1 } });
run('idle imperial', { p1: { age: 3 }, want: { mode: 'static', label: '帝王时代', p: 0, ageIdx: 3 } });
run('unknown age 9 -> dash, no bar', { p1: { age: 9 }, rows: [mkRow(101, 50)], want: { mode: 'static', label: '—', to: null, p: 0 } });
run('research started (progress 0.18/130)', { p1: { age: 0 }, rows: [mkRow(101, 0.18)], want: { mode: 'progress', label: '封建时代', to: 1, p: 0.18 / 130, ageIdx: 0 } });
run('frame 1425 116.42/130', { p1: { age: 0 }, rows: [mkRow(101, 116.42)], want: { mode: 'progress', label: '封建时代', to: 1, p: 116.42 / 130, ageIdx: 0 } });
run('clamp >1 to 1', { p1: { age: 0 }, rows: [mkRow(101, 200)], want: { mode: 'progress', label: '封建时代', p: 1, ageIdx: 0 } });
run('zero progress -> idle label', { p1: { age: 1 }, rows: [mkRow(102, 0)], want: { mode: 'static', label: '封建时代', to: null, p: 0 } });
run('wrong tech for current age ignored', { p1: { age: 0 }, rows: [mkRow(102, 100)], want: { mode: 'static', label: '黑暗时代', p: 0 } });
run('other player ignored', { p1: { age: 0 }, rows: [mkRow(101, 100, 2)], want: { mode: 'static', label: '黑暗时代', p: 0 } });
run('other action model ignored', { p1: { age: 0 }, rows: [mkRow(101, 100, 1, 'MakeObjectAction')], want: { mode: 'static', label: '黑暗时代', p: 0 } });
run('stale rows (dataFrame != f) ignored', { p1: { age: 0 }, f: 6, dataFrame: 5, rows: [mkRow(101, 100)], want: { mode: 'static', label: '黑暗时代', p: 0 } });
run('multiple rows: take max', { p1: { age: 0 }, rows: [mkRow(101, 30), mkRow(101, 60)], want: { mode: 'progress', p: 60 / 130 } });
run('castle age research (102, 116.19/160)', { p1: { age: 1 }, rows: [mkRow(102, 116.19)], want: { mode: 'progress', label: '城堡时代', to: 2, p: 116.19 / 160, ageIdx: 1 } });
run('imperial age research (103, 140.98/190)', { p1: { age: 2 }, rows: [mkRow(103, 140.98)], want: { mode: 'progress', label: '帝王时代', to: 3, p: 140.98 / 190, ageIdx: 2 } });
const failed = cases.filter((c) => !c.ok).length;
fs.writeFileSync(path.join(ROOT, 'results/r43-merge-unit-agebar.json'), JSON.stringify({ source: 'cand/app.js ageBarState', cases, failed }, null, 1));
console.log(failed ? failed + ' FAILED' : 'ALL PASS (' + cases.length + ')'); process.exit(failed ? 1 : 0);
