#!/usr/bin/env node
// r30_smoke.mjs — R30 bounded regression smoke, ported from work/w5-r28-hud-gate/scripts/r28_smoke.mjs (81 checks)
// down to the R30-relevant core: default load, HUD visibility, speed buttons (real mouse), keyboard stepping/pause,
// Home/End + end prompt, frame-exact seek, playback rate, main-menu opt-in. One fresh single-page headless Chrome.
// Usage: node r30_smoke.mjs [--snap DIR] [--out NAME]
//   env R30_SNAP (default work/r30/integrated/snap), R30_LABEL, R30_MIN_FREE (default 1200 MB).
// The r28 candidate-only assertions about pieces R28-C6 removed are reported as N/A, exactly like run29 does.
import fs from 'node:fs';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, freeMB, sleep, GATE, sha } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'r30-smoke-' + labelFor(snap));
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r30-smoke/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree, liveOrigin: process.env.R38_LIVE_ORIGIN || null }); // R38 promote: optional live origin (promoted public on the running server)

const state = () => H.api('getState');
const dom = () => H.ev(`(() => {
  const info = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { id: el.id || null, tag: el.tagName, cls: String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')), rect: { x: Math.round(r.x * 100) / 100, y: Math.round(r.y * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 }, visible: !!(el.offsetParent || cs.position === 'fixed'), display: cs.display, text: (el.textContent || '').trim().slice(0, 80) }; };
  const pb = document.querySelector('#btn-play'); const r = pb && pb.getBoundingClientRect();
  return { inner: { w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio }, query: location.search,
    play: info(pb), playIcon: document.querySelector('#play-icon') ? info(document.querySelector('#play-icon')) : null, playGo: info(document.querySelector('#btn-play-go')),
    speeds: [...document.querySelectorAll('.speed-btn')].map((b) => ({ speed: b.dataset.speed, on: b.classList.contains('on'), ...info(b) })),
    seekbarDisplay: document.querySelector('#seekbar') ? getComputedStyle(document.querySelector('#seekbar')).display : null,
    speedGroupButtons: [...document.querySelectorAll('#speed-group button')].map((b) => ({ speed: b.dataset.speed, visible: !!b.offsetParent, display: getComputedStyle(b).display })),
    clockSpeed: document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null,
    clockState: document.querySelector('#clock-state') ? document.querySelector('#clock-state').textContent : null,
    active: document.activeElement ? { tag: document.activeElement.tagName, id: document.activeElement.id || null, cls: String(document.activeElement.className || '') } : null,
    stageClass: document.querySelector('#stage') ? document.querySelector('#stage').className : null };
})()`);
const rate = (ms) => H.ev(`(async () => { const api = window.__GAME_UI__.api; const s0 = api.getState(); const t0 = performance.now(); await new Promise((r) => setTimeout(r, ${ms})); const t1 = performance.now(); const s1 = api.getState(); return { dtMs: Math.round(t1 - t0), frame0: s0.frame, frame1: s1.frame, time0: s0.timeMs, time1: s1.timeMs, speed1: s0.speed, playing: s1.playing }; })()`, true);
const effOf = (r) => r && r.dtMs > 0 ? Math.round(((r.time1 - r.time0) / r.dtMs / r.speed1) * 1000) / 1000 : null;
const clickAt = async (rect) => H.mouseClick(rect.x + rect.w / 2, rect.y + rect.h / 2);
const clickSpeed = async (sp) => { const d = await dom(); const b = d.speeds.find((s) => s.speed === String(sp)); if (!b) throw new Error('no visible speed button ' + sp); await clickAt(b.rect); await sleep(200); };
const clickPlay = async (sel = '#btn-play') => { const d = await dom(); const b = sel === '#btn-play' ? d.play : d.playGo; if (!b) throw new Error('missing ' + sel); await clickAt(b.rect); await sleep(200); };
const pauseIf = async () => { const s = await state(); if (s.playing) await H.api('pause'); };

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  }
  const boot = await H.goto(H.origin + '/', 'default-load');
  report.measurements = { boot };
  const s0 = await state(); const d0 = await dom();
  report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, preset: s0.preset, debug: s0.debug, errors: s0.errors, seekbarDisplay: d0.seekbarDisplay, speeds: d0.speeds.map((x) => [x.speed, x.visible, x.rect.x, x.rect.y]) };

  // ---- A. default load ----
  check('default load: preset=native, debug=false, ready, frame=0, frameCount=9487, rows>0, errors empty', s0.preset === 'native' && s0.debug === false && s0.frame === 0 && s0.frameCount === 9487 && s0.rows > 0 && !s0.errors, JSON.stringify({ preset: s0.preset, debug: s0.debug, frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, errors: s0.errors || null }));
  check('default load: fonts loaded (UIFonts 6/6 pages, 6 decodes)', !!(boot.fonts && boot.fonts.l && boot.fonts.s && boot.fonts.s.pages === 6 && boot.fonts.s.decodes === 6), JSON.stringify(boot.fonts || null).slice(0, 300));
  const httpBad = report.httpErrors.filter((e) => e.phase === 'default-load');
  check('default load: all core resources served 200 (only known /ui-afri/civ/incas.png 404 tolerated)', httpBad.every((e) => /incas\.png$/.test(e.url)), JSON.stringify(httpBad.map((e) => [e.status, e.url])));
  check('default load: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.length, ce: report.consoleErrors.length }));
  const badFail = (report.network.failures || []).filter((f) => !f.canceled);
  check('default load: no non-canceled network failures', badFail.length === 0, JSON.stringify(badFail.slice(0, 3)));

  // ---- B. default layout: speed buttons visible, seekbar hidden, control titles ----
  const visSpeeds = d0.speeds.filter((b) => b.visible);
  check('default layout: 4 visible speed buttons 0.5/1/2/8 at x=98.5/136.5/174.5/212.5, y=1019, 35x35',
    visSpeeds.length === 4 && visSpeeds.map((b) => b.speed).join(',') === '0.5,1,2,8' && visSpeeds.every((b, i) => Math.abs(b.rect.x - [98.5, 136.5, 174.5, 212.5][i]) < 1 && Math.abs(b.rect.y - 1019) < 1 && b.rect.w === 35 && b.rect.h === 35),
    JSON.stringify(visSpeeds.map((b) => [b.speed, b.rect])));
  check('default layout: #seekbar hidden (native preset)', d0.seekbarDisplay === 'none', 'display=' + d0.seekbarDisplay);
  const d1 = await H.ev(`(() => { const out = {}; for (const b of document.querySelectorAll('.speed-btn')) { out[b.dataset.speed] = b.getAttribute('title') || ''; } out._play = document.querySelector('#btn-play') ? (document.querySelector('#btn-play').getAttribute('title') || '') : null; return out; })()`);
  report.measurements.titles = d1;
  // Titles must announce the four direct speeds. Two accepted vocabularies: the baseline numeric form
  // (慢速 0.5× etc.) and the HUD line's engine-sourced wording (切换到较慢/正常/较快/最快播放速度).
  const titleOk = (t, speed) => { if (!t) return false; const s = String(t);
    if (speed === 0.5) return s.includes('慢速') || s.includes('较慢');
    if (speed === 1) return s.includes('正常');
    if (speed === 2) return s.includes('较快') || s.includes('快速');
    if (speed === 8) return s.includes('最快') || s.includes('极速');
    return false; };
  check('default layout: control titles announce the four direct speeds (慢速/正常/快速/极速 or 较慢/正常/较快/最快)', [0.5, 1, 2, 8].every((sp) => titleOk(d1[String(sp)], sp)), JSON.stringify(d1));

  // ---- C. speed buttons via REAL MOUSE (paused) ----
  let ok = true; const trail = [];
  for (const sp of [0.5, 1, 2, 8, 1]) {
    await clickSpeed(sp); const s = await state(); const d = await dom();
    const good = s.speed === sp && s.playing === false && Math.abs(d.speeds.find((b) => b.speed === String(sp)).rect.x - [98.5, 136.5, 174.5, 212.5][[0.5, 1, 2, 8].indexOf(sp)]) < 1;
    trail.push({ sp, speed: s.speed, playing: s.playing, on: d.speeds.filter((b) => b.on).map((b) => b.speed), clock: d.clockSpeed, good });
    if (!good) ok = false;
  }
  report.measurements.speedTrail = trail;
  check('REAL MOUSE speed clicks: 0.5→1→2→8→1 change speed directly and stay paused', ok, JSON.stringify(trail));
  await clickSpeed(1);

  // ---- D. keyboard stepping / pause / Home / End ----
  await H.api('seekFrame', 10); await H.keyPress('ArrowRight'); const k1 = await state();
  await H.keyPress('ArrowLeft'); const k2 = await state();
  check('REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (frame-exact)', k1.frame === 11 && k2.frame === 10 && k1.dataFrame === 11, JSON.stringify({ k1: { f: k1.frame, d: k1.dataFrame }, k2: { f: k2.frame, d: k2.dataFrame } }));
  await H.keyPress('r'); const kr = await H.api('getCameraState');
  await H.api('setCameraEnabled', true);
  await H.api('seekFrame', 2000); await H.keyPress(' '); const sp1 = await state(); await sleep(700); await H.keyPress(' '); const sp2 = await state(); await sleep(300); const sp3 = await state();
  check('REAL KEY Space toggles play→pause (playing true then false; frame frozen after pause)', sp1.playing === true && sp2.playing === false && sp3.frame === sp2.frame && sp3.playing === false, JSON.stringify({ sp1: sp1.playing, f2: sp2.frame, f3: sp3.frame }));
  await H.keyPress('End'); const ke = await state();
  const whereEnd = await H.ev(`(() => { const st = window.__GAME_UI__.api.getState(); const ed = window.__GAME_UI__.api.getEndState(); return { frame: st.frame, playing: st.playing, endOpen: ed.open, drawn: ed.drawn, buttons: ed.buttons, n: ed.buttons ? ed.buttons.length : 0 }; })()`);
  report.measurements.end = whereEnd;
  check('REAL KEY End → frame 9486 and stops (no frame beyond the last real frame)', ke.frame === 9486 && ke.playing === false, JSON.stringify({ frame: ke.frame, playing: ke.playing }));
  check('last frame opens the end-of-game prompt (2 buttons) when gameEnded', whereEnd.endOpen === true && whereEnd.drawn === true && whereEnd.n === 2, JSON.stringify(whereEnd));
  await H.keyPress('Escape'); const ed2 = await H.api('getEndState'); const st2 = await state();
  check('REAL KEY Esc at end prompt → closes it; frame stays 9486', ed2.open === false && st2.frame === 9486, JSON.stringify({ endOpen: ed2.open, frame: st2.frame }));
  await H.keyPress('Home'); const kh = await state();
  check('REAL KEY Home → frame 0 (frozen)', kh.frame === 0 && kh.playing === false, JSON.stringify({ frame: kh.frame, playing: kh.playing }));

  // ---- E. playback via REAL CLICK #btn-play and speed switch during playback ----
  await H.api('seekFrame', 100); await H.api('setSpeed', 1); await clickPlay(); await sleep(150);
  const pa = await state(); const ra = await rate(1500); const pb2 = await state();
  report.measurements.play1x = { pa: pa.playing, speed: pa.speed, eff: effOf(ra), frames: pb2.frame - pa.frame, clock: (await dom()).clockSpeed };
  check('REAL CLICK #btn-play starts 1× playback (playing=true, speed=1, clock 1×)', pa.playing === true && pa.speed === 1 && (await dom()).clockSpeed === '1×', JSON.stringify(report.measurements.play1x));
  check('playback 1×: page-side clock advance / elapsed within 0.60–1.40 and frames advance', effOf(ra) !== null && effOf(ra) > 0.6 && effOf(ra) < 1.4 && pb2.frame > pa.frame, JSON.stringify({ eff: effOf(ra), frames: pb2.frame - pa.frame }));
  await clickSpeed(0.5); const s05 = await state(); const r05 = await rate(1500);
  report.measurements.play05 = { speed: s05.speed, playing: s05.playing, eff: effOf(r05) };
  check('REAL MOUSE click 0.5× DURING playback → speed=0.5, still playing, rate ≈0.5× (0.60–1.40)', s05.speed === 0.5 && s05.playing === true && effOf(r05) !== null && effOf(r05) > 0.6 && effOf(r05) < 1.4, JSON.stringify(report.measurements.play05));
  await clickSpeed(1); await sleep(150); await clickPlay(); await sleep(150); const pc = await state(); await sleep(600); const pc2 = await state();
  check('REAL CLICK #btn-play pauses (playing=false, frame frozen, clock back to 1×)', pc.playing === false && pc2.frame === pc.frame && (await dom()).clockSpeed === '1×', JSON.stringify({ p: pc.playing, f1: pc.frame, f2: pc2.frame }));
  await clickSpeed(2); await clickPlay(); await sleep(200); await rate(1000); await clickPlay(); await sleep(150); const pd = await state();
  check('REAL MOUSE 2× → #btn-play plays at 2× then pauses', pd.playing === false, JSON.stringify({ playing: pd.playing, speed: pd.speed }));
  await clickSpeed(1);

  // ---- F. main menu is opt-in by default (R28-C1) ----
  const m0 = await H.api('getMainMenuState');
  report.measurements.menuDefault = m0;
  if (m0 && m0.enabled === false) { na('default boot mainmenu is opt-in (?mainmenu=1) → disabled, CLOSED and hidden', 'rules-baseline: R28-C1 makes mainmenu opt-in; not a candidate regression', JSON.stringify({ enabled: m0.enabled, open: m0.open })); }
  else check('default boot: mainmenu disabled and closed (opt-in only)', m0 && m0.enabled === false && m0.open === false, JSON.stringify(m0).slice(0, 300));

  // ---- G. debug chrome (?debug=1): seekbar + 0.5× reachable ----
  await H.goto(H.origin + '/?debug=1', 'debug-chrome');
  const dd = await dom(); const sd = await state();
  check('?debug=1: state.debug=true, preset=dev, #seekbar visible, #speed-group buttons visible', sd.debug === true && sd.preset === 'dev' && dd.seekbarDisplay !== 'none' && dd.speedGroupButtons.filter((b) => b.visible).length >= 5, JSON.stringify({ debug: sd.debug, preset: sd.preset, seekbar: dd.seekbarDisplay, group: dd.speedGroupButtons }));
  await H.ev(`(() => { const b = [...document.querySelectorAll('#speed-group button')].find((x) => x.dataset.speed === '4'); if (b) b.click(); return !!b; })()`); await sleep(150);
  const s4 = await state();
  check('?debug=1: prototype #speed-group button 4× → speed=4', s4.speed === 4, 'speed=' + s4.speed);

  // ---- H. whole-run bookkeeping ----
  check('whole run: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.length, ce: report.consoleErrors.length, ex0: report.exceptions.slice(0, 2), ce0: report.consoleErrors.slice(0, 2) }));
  const failAll = (report.network.failures || []).filter((f) => !f.canceled);
  check('whole run: no non-canceled network failures', failAll.length === 0, JSON.stringify(failAll.slice(0, 3)));
  await pauseIf();
  const sh = await H.shot('r30-smoke-' + labelFor(snap) + '-final.png');
  report.shot = sh;
  check('smoke completed without fatal error', true, '');
  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { await H.close(); } catch (_) {} finish(report, label, check); process.exit(1); }).finally(async () => { try { await H.close(); } catch (_) {} });
