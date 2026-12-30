#!/usr/bin/env node
// R44-HUD unit test: HUD-F-10-04 classical-era shield material names, extracted verbatim from the candidate app.js.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(DIR, '..');
// r44-merge: read the promoted public/app.js (verified byte-identical to cand/public/app.js and tmp/snap-cand/app.js)
const src = fs.readFileSync(path.join(ROOT, '..', '..', '..', 'public', 'app.js'), 'utf8');
const styleBlock = src.match(/const R30_CIV_HUD_STYLE = \{[\s\S]*?\};/);
const helper = src.match(/const R44_ANTIQUITY_SHIELD = [\s\S]*?function r44ShieldSrc\(civ, ageIdx, skin\) \{[\s\S]*?\n\}/);
if (!styleBlock || !helper) { console.error('extract failed', !!styleBlock, !!helper); process.exit(1); }
const RT_AGE_FILE = ['Dark', 'Feudal', 'Castle', 'Imperial'];
const make = (search) => {
  globalThis.location = { search };
  globalThis.URLSearchParams = URLSearchParams;
  return new Function('RT_AGE_FILE', styleBlock[0] + '\n' + helper[0] + '\nreturn { r44ShieldSrc };')(RT_AGE_FILE);
};
const T = [];
const push = (name, ok, got, want) => { T.push({ name, ok, got, want }); console.log(ok ? 'PASS' : 'FAIL', name, JSON.stringify(got)); };
const A = make('');
const SH = ['ArchaicAge', 'CivicAge', 'ClassicalAge', 'PaphosImperialAge'];
// 1. five antiquity styles x four ages -> original material names
for (const [civ, style] of [[46, 'CivPersian'], [47, 'CivGreek'], [48, 'CivGreek'], [54, 'CivMacedonian'], [55, 'CivThracian'], [56, 'CivPuru']]) {
  for (let i = 0; i < 4; i++) {
    const got = A.r44ShieldSrc(civ, i, 'afri');
    push(`civ ${civ} (${style}) age ${i}`, got === `/ui-afri/${style}Shield${SH[i]}Normal.png`, got, `${style}Shield${SH[i]}Normal`);
  }
}
// 2. base civs unchanged (all 15 sampled styles)
const BASE = { 0: 'CivWest', 5: 'CivAsia', 7: 'CivMedi', 8: 'CivOrie', 11: 'CivNord', 12: 'CivNomad', 15: 'CivMeso', 21: 'CivAnde', 22: 'CivSlav', 25: 'CivAfri', 28: 'CivSeas' };
for (const civ of Object.keys(BASE).map(Number)) for (let i = 0; i < 4; i++) {
  const asia = BASE[civ] === 'CivAsia';
  const want = asia ? `/ui/CivAsiaShield${RT_AGE_FILE[i]}AgeNormal.png` : `/ui-afri/CivAfriShield${RT_AGE_FILE[i]}AgeNormal.png`;
  const got = A.r44ShieldSrc(civ, i, asia ? 'asia' : 'afri');
  push(`base civ ${civ} age ${i} unchanged`, got === want, got, want);
}
// 3. unknown civ / age out of range clamps to base rule, never throws
push('unknown civ 63 fallback', A.r44ShieldSrc(63, 2, 'afri') === '/ui-afri/CivAfriShieldCastleAgeNormal.png', A.r44ShieldSrc(63, 2, 'afri'), 'base');
push('age 9 clamps to imperial', A.r44ShieldSrc(47, 9, 'afri') === '/ui-afri/CivGreekShieldPaphosImperialAgeNormal.png', A.r44ShieldSrc(47, 9, 'afri'), 'Greek imperial');
push('age -1 clamps to archaic', A.r44ShieldSrc(47, -1, 'afri') === '/ui-afri/CivGreekShieldArchaicAgeNormal.png', A.r44ShieldSrc(47, -1, 'afri'), 'Greek archaic');
// 4. ?classicshield=0 restores base shields for A/B only
const OFF = make('?classicshield=0');
push('?classicshield=0 civ 47 age 2 -> base', OFF.r44ShieldSrc(47, 2, 'afri') === '/ui-afri/CivAfriShieldCastleAgeNormal.png', OFF.r44ShieldSrc(47, 2, 'afri'), 'base');
const failed = T.filter((t) => !t.ok).length;
fs.mkdirSync(path.join(ROOT, 'results'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'results', 'r44-merge-unit-shields.json'), JSON.stringify({ schema: 'r44-merge-hud-unit-shields/1', source: 'public/app.js', total: T.length, failed, results: T }, null, 1));
console.log(`TOTAL ${T.length} FAILED ${failed}`); process.exit(failed ? 1 : 0);
