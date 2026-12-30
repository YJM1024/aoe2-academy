#!/usr/bin/env node
// R42-HUD unit test: HUD-F-10-03 era-specific age names (antiquity six civs) and ageBarState regression.
// Extracts the candidate functions verbatim from cand/app.js (= byte copy of the promoted public/app.js); no browser needed (location.search is stubbed).
// R44 gate-final adaptation: paths point at work/r44/gate-final (ROOT = scripts/..), result -> results/r44-unit-ageera.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(DIR, '..', '..');
const src = fs.readFileSync(path.resolve(ROOT, 'cand/app.js'), 'utf8');
const styleBlock = src.match(/const R30_CIV_HUD_STYLE = \{[\s\S]*?\};/);
const ageBlock = src.match(/const AGE_ANTIQUITY = [\s\S]*?function ageNamesForCiv\(civ\) \{[\s\S]*?\n\}/);
const abBlock = src.match(/const AGE_TECH_W = \[[\s\S]*?function ageBarState\(f, p1\) \{[\s\S]*?\n\}/);
if (!styleBlock || !ageBlock || !abBlock) { console.error('extract failed', !!styleBlock, !!ageBlock, !!abBlock); process.exit(1); }
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const AGE = ['黑暗时代', '封建时代', '城堡时代', '帝王时代'];
const make = (search, ST) => {
  globalThis.location = { search };
  return new Function('AGE', 'clamp', 'ST', 'URLSearchParams',
    styleBlock[0] + '\n' + ageBlock[0] + '\n' + abBlock[0] + '\nreturn { ageNamesForCiv, ageBarState };')(AGE, clamp, ST, URLSearchParams);
};
const T = []; const push = (name, ok, got, want) => { T.push({ name, ok, got, want }); console.log(ok ? 'PASS' : 'FAIL', name, JSON.stringify(got)); };

// 1. base civs unchanged (sample replay civs 25,7,29,4,13,21,51,24 and Gaia 0)
const A = make('', { rows: [], dataFrame: 0 });
for (const civ of [25, 7, 29, 4, 13, 21, 51, 24, 0, 5, 12, 30, 49, 60]) {
  const got = A.ageNamesForCiv(civ);
  push('base civ ' + civ + ' -> base names', got === AGE, got, AGE);
}
// 2. antiquity six civs get the antiquity names
const ANTIQ = ['远古时代', '市政时代', '古典时代', '帝王时代'];
for (const civ of [46, 47, 48, 54, 55, 56]) {
  const got = A.ageNamesForCiv(civ);
  push('antiquity civ ' + civ + ' -> antiquity names', JSON.stringify(got) === JSON.stringify(ANTIQ), got, ANTIQ);
}
// 3. civ 63 / unknown / null falls back to base names (no invented name)
for (const civ of [63, 999, null, undefined, 'x']) {
  const got = A.ageNamesForCiv(civ);
  push('unknown civ ' + String(civ) + ' -> base names', got === AGE, got, AGE);
}
// 4. ?ageera=0 restores base names for the antiquity civs (A/B rollback)
const OFF = make('?ageera=0', { rows: [], dataFrame: 0 });
push('?ageera=0 civ 47 -> base names', OFF.ageNamesForCiv(47) === AGE, OFF.ageNamesForCiv(47), AGE);

// 5. ageBarState: era names flow through idle + upgrading states, unknown age stays '—'
const ST = { rows: [], dataFrame: 5 };
const M = make('', ST).ageBarState;
push('antiquity civ 47 idle age 0 -> 远古时代', M(5, { age: 0, civ: 47 }).label === '远古时代', M(5, { age: 0, civ: 47 }).label, '远古时代');
push('antiquity civ 47 idle age 2 -> 古典时代', M(5, { age: 2, civ: 47 }).label === '古典时代', M(5, { age: 2, civ: 47 }).label, '古典时代');
push('antiquity civ 56 idle age 3 -> 帝王时代', M(5, { age: 3, civ: 56 }).label === '帝王时代', M(5, { age: 3, civ: 56 }).label, '帝王时代');
push('base civ 25 idle age 1 -> 封建时代', M(5, { age: 1, civ: 25 }).label === '封建时代', M(5, { age: 1, civ: 25 }).label, '封建时代');
push('unknown age 9 -> — (both eras)', M(5, { age: 9, civ: 47 }).label === '—' && M(5, { age: 9, civ: 25 }).label === '—', M(5, { age: 9, civ: 47 }).label, '—');
const mkRow = (techId, pr) => ({ o: 1, pa: ['MakeTechAction', { techId, researchProgress: pr }] });
ST.rows = [mkRow(101, 116.42)]; ST.dataFrame = 5;
const r = M(5, { age: 0, civ: 47 });
push('antiquity civ 47 upgrading age0->1 -> 市政时代 + p=116.42/130', r.label === '市政时代' && Math.abs(r.p - 116.42 / 130) < 1e-9 && r.to === 1, r, { label: '市政时代', p: 116.42 / 130, to: 1 });
const rb = M(5, { age: 0, civ: 25 });
push('base civ 25 upgrading age0->1 -> 封建时代', rb.label === '封建时代' && rb.to === 1, rb.label, '封建时代');
ST.rows = [mkRow(103, 140.98)]; ST.dataFrame = 5;
const r3 = M(5, { age: 2, civ: 54 });
push('antiquity civ 54 upgrading age2->3 -> 帝王时代', r3.label === '帝王时代' && Math.abs(r3.p - 140.98 / 190) < 1e-9, r3.label, '帝王时代');
ST.rows = [mkRow(102, 100)]; ST.dataFrame = 5;
const r2 = M(5, { age: 1, civ: 55 });
push('antiquity civ 55 upgrading age1->2 -> 古典时代', r2.label === '古典时代' && r2.to === 2, r2.label, '古典时代');
const failed = T.filter((t) => !t.ok).length;
fs.writeFileSync(path.resolve(ROOT, 'results/r44-unit-ageera.json'), JSON.stringify({ source: 'cand/public/app.js HUD-F-10-03', total: T.length, failed, cases: T }, null, 1));
console.log(failed ? failed + ' FAILED' : 'ALL PASS (' + T.length + ')');
process.exit(failed ? 1 : 0);
