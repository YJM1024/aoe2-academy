#!/usr/bin/env node
// R39 agebar browser assertions: candidate (tmp/snap-cand) vs base (tmp/snap-base).
// Usage: node scripts/assert_agebar.mjs --variant cand|base [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, GATE, sleep } from './r30_lib.mjs';
const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const variant = arg('variant', 'cand');
const label = arg('out', 'assert-agebar-' + variant);
const snap = path.join(GATE, 'tmp', 'snap-' + variant);
const report = makeReport('aoe-r39-agebar/assert/1', snap); report.variant = variant;
const checks = []; const check = (name, ok, detail) => { checks.push({ name, ok: !!ok, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) }); console.log((ok ? 'PASS ' : 'FAIL ') + name + '  [' + (typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 240) + ']'); };
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 120), waitFreeMs: Number(process.env.R30_WAIT_FREE || 60000) });
const frames = [494, 495, 1425, 1453, 1533, 1534, 5933, 5934, 6304, 6436, 6437, 7724, 7725, 8464, 8465, 9486];
const PROBE = `(() => {
  const q = (s) => document.querySelector(s);
  const st = window.__GAME_UI__.api.getState();
  const bar = q('#age-bar'), fill = q('#age-bar-fill'), sh = q('#age-shield'), age = q('#hud-age');
  const rect = (el) => el ? (() => { const r = el.getBoundingClientRect(); return { x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2) }; })() : null;
  const p1 = (window.__GAME_UI__.api.getHudPlayers ? null : null);
  return {
    frame: st.frame, dataFrame: st.dataFrame, playing: st.playing, skin: st.skin,
    ageBar: st.hudVisibility.ageBar,
    ageText: age ? age.textContent : null,
    barExists: !!bar, barHidden: bar ? bar.hidden : null, barRect: rect(bar), fillRect: rect(fill), fillWidth: fill ? fill.style.width : null,
    shieldExists: !!sh, shieldSrc: sh ? sh.getAttribute('src') : null, shieldLoaded: sh ? (sh.complete && sh.naturalWidth > 0) : null, shieldNatural: sh ? [sh.naturalWidth, sh.naturalHeight] : null, shieldRect: rect(sh),
    ageRect: rect(age), ageVisible: age ? (getComputedStyle(age).opacity !== '0' && age.offsetParent !== null) : null,
    rows: st.rows, timeMs: st.timeMs,
  };
})()`;
try {
  await H.start();
  report.boot = await H.goto(H.origin + '/', 'default-load');
  report.origin = H.origin;
  await sleep(1500);
  try { await H.api('closeEndPrompt'); } catch (e) { console.log('closeEndPrompt', String(e)); }
  await sleep(300);
  report.frames = {};
  for (const f of frames) {
    await H.api('seekFrame', f);
    await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === f && s.dataFrame === f; }, 60000, 'seek ' + f);
    await sleep(500);
    try { if ((await H.api('getEndState')).open) await H.api('closeEndPrompt'); } catch (e) {}
    report.frames[f] = await H.ev(PROBE);
    console.log('frame', f, JSON.stringify(report.frames[f].ageBar), report.frames[f].ageText, report.frames[f].shieldSrc, report.frames[f].fillWidth, report.frames[f].barHidden);
  }
  // screenshots at representative frames
  for (const f of [1425, 1534, 6304, 8465]) {
    await H.api('seekFrame', f);
    await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === f && s.dataFrame === f; }, 60000, 'seek shot ' + f);
    await sleep(800);
    try { if ((await H.api('getEndState')).open) await H.api('closeEndPrompt'); } catch (e) {}
    await sleep(300);
    await H.shot(label + '-f' + f + '.png');
  }
  const F = report.frames;
  if (variant === 'cand') {
    check('idle f494: static, label 黑暗时代, p=0, bar hidden', F[494].ageBar && F[494].ageBar.mode === 'static' && F[494].ageBar.label === '黑暗时代' && F[494].ageBar.p === 0 && F[494].barHidden === true && F[494].ageText === '黑暗时代', F[494].ageBar);
    check('f495 start: progress, label 封建时代, p~0.0014, bar shown', F[495].ageBar && F[495].ageBar.mode === 'progress' && F[495].ageBar.label === '封建时代' && F[495].ageBar.to === 1 && Math.abs(F[495].ageBar.p - 0.0014) < 0.0005 && F[495].barHidden === false, F[495].ageBar);
    check('f1425 (0.8956): progress matches researchProgress/130', F[1425].ageBar && F[1425].ageBar.mode === 'progress' && Math.abs(F[1425].ageBar.p - 0.8956) < 0.0005, F[1425].ageBar);
    check('f1533 end: progress ~0.9992, still 封建时代', F[1533].ageBar && F[1533].ageBar.mode === 'progress' && Math.abs(F[1533].ageBar.p - 0.9992) < 0.0005 && F[1533].ageBar.label === '封建时代', F[1533].ageBar);
    check('f1534 after: static, label 封建时代, p=0, bar hidden', F[1534].ageBar && F[1534].ageBar.mode === 'static' && F[1534].ageBar.label === '封建时代' && F[1534].ageBar.p === 0 && F[1534].barHidden === true, F[1534].ageBar);
    check('f5934 second upgrade: progress label 城堡时代', F[5934].ageBar && F[5934].ageBar.mode === 'progress' && F[5934].ageBar.label === '城堡时代' && F[5934].ageBar.to === 2, F[5934].ageBar);
    check('f6304: p ~0.7262 (116.2/160)', F[6304].ageBar && Math.abs(F[6304].ageBar.p - 0.7262) < 0.0005, F[6304].ageBar);
    check('f6437 after: static label 城堡时代', F[6437].ageBar && F[6437].ageBar.mode === 'static' && F[6437].ageBar.label === '城堡时代' && F[6437].ageBar.p === 0, F[6437].ageBar);
    check('f7725 third upgrade: progress label 帝王时代', F[7725].ageBar && F[7725].ageBar.mode === 'progress' && F[7725].ageBar.label === '帝王时代' && F[7725].ageBar.to === 3, F[7725].ageBar);
    check('f8464: p ~0.9986', F[8464].ageBar && Math.abs(F[8464].ageBar.p - 0.9986) < 0.001, F[8464].ageBar);
    check('f8465 after: static label 帝王时代 p=0', F[8465].ageBar && F[8465].ageBar.mode === 'static' && F[8465].ageBar.label === '帝王时代' && F[8465].ageBar.p === 0, F[8465].ageBar);
    check('f9486 end: static 帝王时代', F[9486].ageBar && F[9486].ageBar.mode === 'static' && F[9486].ageBar.label === '帝王时代', F[9486].ageBar);
    check('DOM: #age-bar present with JSON rect 625,15.5,189x26', F[1425].barExists && F[1425].barRect && F[1425].barRect.x === 625 && F[1425].barRect.y === 15.5 && F[1425].barRect.w === 189 && F[1425].barRect.h === 26, F[1425].barRect);
    check('DOM: fill width = p*100% at f1425 (89.56%)', F[1425].fillWidth === '89.56%', F[1425].fillWidth);
    check('DOM: fill hidden (0) when idle f1534', F[1534].fillWidth === '0' || F[1534].fillWidth === '0px', F[1534].fillWidth);
    check('DOM: shield present, rect 564.75,0.5,70.5x61, loaded', F[1425].shieldExists && Math.abs(F[1425].shieldRect.x - 564.75) < 0.01 && Math.abs(F[1425].shieldRect.y - 0.5) < 0.01 && Math.abs(F[1425].shieldRect.w - 70.5) < 0.01 && Math.abs(F[1425].shieldRect.h - 61) < 0.01 && F[1425].shieldLoaded === true, F[1425].shieldRect);
    check('DOM: shield src age follows current age (dark -> Feudal -> Castle -> Imperial)', F[494].shieldSrc === '/ui-afri/CivAfriShieldDarkAgeNormal.png' && F[1425].shieldSrc === '/ui-afri/CivAfriShieldDarkAgeNormal.png' && F[1534].shieldSrc === '/ui-afri/CivAfriShieldFeudalAgeNormal.png' && F[6437].shieldSrc === '/ui-afri/CivAfriShieldCastleAgeNormal.png' && F[8465].shieldSrc === '/ui-afri/CivAfriShieldImperialAgeNormal.png', [F[494].shieldSrc, F[1534].shieldSrc, F[6437].shieldSrc, F[8465].shieldSrc]);
    check('DOM: age text node carries the same label as state (f1425)', F[1425].ageText === F[1425].ageBar.label && F[1425].ageText === '封建时代', F[1425].ageText);
    check('DOM: age text slot rect (625,15.5,190x25)', F[1425].ageRect && F[1425].ageRect.x === 625 && F[1425].ageRect.y === 15.5 && F[1425].ageRect.w === 190 && F[1425].ageRect.h === 25, F[1425].ageRect);
  } else {
    check('base: no #age-bar / #age-shield elements (R28-C6 removed)', F[1425].barExists === false && F[1425].shieldExists === false, { bar: F[1425].barExists, shield: F[1425].shieldExists });
    report.baseAge = Object.fromEntries(frames.map((f) => [f, F[f].ageBar]));
    console.log('base age state', JSON.stringify(report.baseAge));
  }
} catch (e) {
  report.fatal = String(e && e.stack || e); console.log('FATAL', report.fatal);
} finally {
  try { await H.close(); } catch (_) {}
}
report.checks = checks; report.ok = checks.length > 0 && checks.every((c) => c.ok === true) && !report.fatal;
report.generatedAtEnd = new Date().toISOString();
fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
console.log('SUMMARY', label, checks.filter((c) => c.ok).length + '/' + checks.length, 'ok=' + report.ok);
process.exit(report.ok ? 0 : 1);
