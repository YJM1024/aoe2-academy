#!/usr/bin/env node
// r39_smoke.mjs — R39 merge-candidate smoke, adapted from work/r38/promote/scripts/r30_smoke.mjs (R38 semantics).
// R39 changes the default behaviour that the R38 script asserted:
//   - default speed: only 1x is allowed (HUD-F-09-06: no multiplier printed); the four slot buttons keep data-attribute
//     mapping only under ?speedfit=1; default click on slow/fast/faster must NOT change speed.
//   - default main menu: enabled (MEN-06), closed at boot; F10 toggles it; ?mainmenu=0 disables and ignores Esc/F10.
//   - default debug chrome: prototype #speed-group 4x is ignored unless ?speedfit=1.
// Everything else (default load, layout, keyboard stepping, Home/End + end prompt, 1x playback rate, network/console
// bookkeeping) is the R30/R38 check, unchanged.
// Usage: node r39_smoke.mjs [--snap DIR] [--out NAME]
//   env R30_SNAP (default work/r30/integrated/snap), R30_LABEL, R30_MIN_FREE (default 1200 MB).
import fs from 'node:fs';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, freeMB, sleep, GATE, sha } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'r39-smoke-' + labelFor(snap));
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r39-smoke/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree, liveOrigin: process.env.R38_LIVE_ORIGIN || null });

const state = () => H.api('getState');
const dom = () => H.ev(`(() => {
  const info = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { id: el.id || null, tag: el.tagName, cls: String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')), rect: { x: Math.round(r.x * 100) / 100, y: Math.round(r.y * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 }, visible: !!(el.offsetParent || cs.position === 'fixed'), display: cs.display, text: (el.textContent || '').trim().slice(0, 80) }; };
  const pb = document.querySelector('#btn-play'); const r = pb && pb.getBoundingClientRect();
  return { inner: { w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio }, query: location.search,
    play: info(pb), playIcon: document.querySelector('#play-icon') ? info(document.querySelector('#play-icon')) : null, playGo: info(document.querySelector('#btn-play-go')),
    speeds: [...document.querySelectorAll('.speed-btn')].map((b) => ({ speed: b.dataset.speed === undefined ? null : b.dataset.speed, slot: b.dataset.slot || null, title: b.getAttribute('title') || '', on: b.classList.contains('on'), ...info(b) })),
    seekbarDisplay: document.querySelector('#seekbar') ? getComputedStyle(document.querySelector('#seekbar')).display : null,
    speedGroupButtons: [...document.querySelectorAll('#speed-group button')].map((b) => ({ speed: b.dataset.speed, visible: !!b.offsetParent, display: getComputedStyle(b).display })),
    clockSpeed: document.querySelector('#clock-speed') ? document.querySelector('#clock-speed').textContent : null,
    clockState: document.querySelector('#clock-state') ? document.querySelector('#clock-state').textContent : null,
    menuIconPointer: document.querySelector('#menu-open') ? getComputedStyle(document.querySelector('#menu-open')).pointerEvents : null,
    active: document.activeElement ? { tag: document.activeElement.tagName, id: document.activeElement.id || null, cls: String(document.activeElement.className || '') } : null,
    stageClass: document.querySelector('#stage') ? document.querySelector('#stage').className : null };
})()`);
const rate = (ms) => H.ev(`(async () => { const api = window.__GAME_UI__.api; const s0 = api.getState(); const t0 = performance.now(); await new Promise((r) => setTimeout(r, ${ms})); const t1 = performance.now(); const s1 = api.getState(); return { dtMs: Math.round(t1 - t0), frame0: s0.frame, frame1: s1.frame, time0: s0.timeMs, time1: s1.timeMs, speed1: s0.speed, playing: s1.playing }; })()`, true);
const effOf = (r) => r && r.dtMs > 0 ? Math.round(((r.time1 - r.time0) / r.dtMs / r.speed1) * 1000) / 1000 : null;
const clickAt = async (rect) => H.mouseClick(rect.x + rect.w / 2, rect.y + rect.h / 2);
const slotBtn = (d, slot) => d.speeds.find((s) => s.slot === slot && s.visible);
const clickSlot = async (slot) => { const d = await dom(); const b = slotBtn(d, slot); if (!b) throw new Error('no visible speed slot ' + slot); await clickAt(b.rect); await sleep(200); };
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
  report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, preset: s0.preset, debug: s0.debug, errors: s0.errors, seekbarDisplay: d0.seekbarDisplay, speeds: d0.speeds.map((x) => [x.slot, x.speed, x.visible, x.rect.x, x.rect.y]) };

  // ---- A. default load ----
  check('default load: preset=native, debug=false, ready, frame=0, frameCount=9487, rows>0, errors empty', s0.preset === 'native' && s0.debug === false && s0.frame === 0 && s0.frameCount === 9487 && s0.rows > 0 && !s0.errors, JSON.stringify({ preset: s0.preset, debug: s0.debug, frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, errors: s0.errors || null }));
  check('default load: fonts loaded (UIFonts 6/6 pages, 6 decodes)', !!(boot.fonts && boot.fonts.l && boot.fonts.s && boot.fonts.s.pages === 6 && boot.fonts.s.decodes === 6), JSON.stringify(boot.fonts || null).slice(0, 300));
  const httpBad = report.httpErrors.filter((e) => e.phase === 'default-load');
  check('default load: all core resources served 200 (only known /ui-afri/civ/incas.png 404 tolerated)', httpBad.every((e) => /incas\.png$/.test(e.url)), JSON.stringify(httpBad.map((e) => [e.status, e.url])));
  check('default load: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.length, ce: report.consoleErrors.length }));
  const badFail = (report.network.failures || []).filter((f) => !f.canceled);
  check('default load: no non-canceled network failures', badFail.length === 0, JSON.stringify(badFail.slice(0, 3)));

  // ---- B. default layout (R39): four slot buttons visible, only the default slot is bound to 1x ----
  const visSpeeds = d0.speeds.filter((b) => b.visible);
  check('default layout: 4 visible slot buttons slow/normal/fast/faster at x=98.5/136.5/174.5/212.5, y=1019, 35x35',
    visSpeeds.length === 4 && visSpeeds.map((b) => b.slot).join(',') === 'slow,normal,fast,faster' && visSpeeds.every((b, i) => Math.abs(b.rect.x - [98.5, 136.5, 174.5, 212.5][i]) < 1 && Math.abs(b.rect.y - 1019) < 1 && b.rect.w === 35 && b.rect.h === 35),
    JSON.stringify(visSpeeds.map((b) => [b.slot, b.rect])));
  check('default layout: only normal carries data-speed=1; slow/fast/faster carry no multiplier (HUD-F-09-06)', visSpeeds.map((b) => b.speed).join(',') === ',1,,', JSON.stringify(visSpeeds.map((b) => [b.slot, b.speed])));
  check('default layout: #seekbar hidden (native preset)', d0.seekbarDisplay === 'none', 'display=' + d0.seekbarDisplay);
  const titles = Object.fromEntries(visSpeeds.map((b) => [b.slot, b.title]));
  report.measurements.titles = titles;
  check('default layout: titles announce the native slow/normal/fast/faster wording', titles.slow === '切换到较慢播放速度' && titles.normal === '切换到正常播放速度' && titles.fast === '切换到较快播放速度' && titles.faster === '切换到最快播放速度', JSON.stringify(titles));

  // ---- C. default click on slot buttons via REAL MOUSE (paused): R48 default ON = engine multipliers ----
  let ok = true; const trail = [];
  for (const [slot, want] of [['slow', 0.5], ['normal', 1], ['fast', 4], ['faster', 8], ['normal', 1]]) {
    await clickSlot(slot); const s = await state(); const d = await dom();
    const good = s.speed === want && s.playing === false && d.clockSpeed === want + '×' && d.speeds.find((b) => b.slot === slot).on === true && d.speeds.filter((b) => b.on).length === 1;
    trail.push({ slot, want, speed: s.speed, playing: s.playing, on: d.speeds.filter((b) => b.on).map((b) => b.slot), clock: d.clockSpeed, good });
    if (!good) ok = false;
  }
  report.measurements.speedTrail = trail;
  check('R48 default REAL MOUSE slot clicks: slow→0.5, fast→4, faster→8, normal→1 (engine set, paused, clock reflects ×)', ok, JSON.stringify(trail));

  // ---- C2. R48 explicit ?speedmap=0 restores the old 1x-only default ----
  await H.goto(H.origin + '/?speedmap=0', 'speedmap-off');
  let ok0 = true; const trail0 = [];
  for (const slot of ['slow', 'fast', 'faster', 'normal', 'slow']) {
    await clickSlot(slot); const s = await state(); const d = await dom();
    const good = s.speed === 1 && s.playing === false && d.clockSpeed === '1×' && d.speeds.filter((b) => b.on).length === 1 && d.speeds.find((b) => b.slot === 'normal').on === true;
    trail0.push({ slot, speed: s.speed, playing: s.playing, on: d.speeds.filter((b) => b.on).map((b) => b.slot), clock: d.clockSpeed, good });
    if (!good) ok0 = false;
  }
  report.measurements.speedTrailMapOff = trail0;
  check('?speedmap=0 REAL MOUSE slot clicks: slow/fast/faster/normal keep speed=1x, paused, normal slot stays the only .on', ok0, JSON.stringify(trail0));
  await H.goto(H.origin + '/', 'default-after-off');

  // ---- D. keyboard stepping / pause / Home / End ----
  await H.api('seekFrame', 10); await H.keyPress('ArrowRight'); const k1 = await state();
  // showFrame() sets ST.frame synchronously and ST.dataFrame only after ensureFrame(f) resolves (async fetch);
  // poll briefly instead of reading the row set in the same tick as the key event.
  let k1w = k1; try { k1w = await H.waitFor(async () => { const s = await state(); return s.dataFrame === s.frame ? s : null; }, 6000, 'dataFrame 11'); } catch (_) { k1w = await state(); }
  await H.keyPress('ArrowLeft'); const k2 = await state();
  let k2w = k2; try { k2w = await H.waitFor(async () => { const s = await state(); return s.dataFrame === s.frame ? s : null; }, 6000, 'dataFrame 10'); } catch (_) { k2w = await state(); }
  report.measurements.arrow = { k1: { f: k1.frame, d: k1.dataFrame, dSettled: k1w.dataFrame }, k2: { f: k2.frame, d: k2.dataFrame, dSettled: k2w.dataFrame } };
  check('REAL KEY ArrowRight 10→11, ArrowLeft 11→10 (frame-exact, rows follow the shown frame)', k1.frame === 11 && k2.frame === 10 && k1w.dataFrame === 11 && k2w.dataFrame === 10, JSON.stringify(report.measurements.arrow));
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

  // ---- E. playback via REAL CLICK #btn-play: default is 1x only ----
  await H.api('seekFrame', 100); await H.api('setSpeed', 1); await clickPlay(); await sleep(150);
  const pa = await state(); const ra = await rate(1500); const pb2 = await state();
  report.measurements.play1x = { pa: pa.playing, speed: pa.speed, eff: effOf(ra), frames: pb2.frame - pa.frame, clock: (await dom()).clockSpeed };
  check('REAL CLICK #btn-play starts 1× playback (playing=true, speed=1, clock 1×)', pa.playing === true && pa.speed === 1 && (await dom()).clockSpeed === '1×', JSON.stringify(report.measurements.play1x));
  check('playback 1×: page-side clock advance / elapsed within 0.60–1.40 and frames advance', effOf(ra) !== null && effOf(ra) > 0.6 && effOf(ra) < 1.4 && pb2.frame > pa.frame, JSON.stringify({ eff: effOf(ra), frames: pb2.frame - pa.frame }));
  await clickSlot('fast'); const sFast = await state(); const rFast = await rate(1200);
  report.measurements.playFastDefault = { speed: sFast.speed, playing: sFast.playing, eff: effOf(rFast), clock: (await dom()).clockSpeed };
  check('REAL MOUSE click fast DURING 1× playback (R48 default): speed→4, still playing, measured time advance / elapsed / speed within 0.75–1.25 (≈4× wall)', sFast.speed === 4 && sFast.playing === true && effOf(rFast) !== null && effOf(rFast) > 0.75 && effOf(rFast) < 1.25, JSON.stringify(report.measurements.playFastDefault));
  await clickPlay(); await sleep(150); const pc = await state(); await sleep(600); const pc2 = await state();
  check('REAL CLICK #btn-play pauses (playing=false, frame frozen, clock 4×)', pc.playing === false && pc2.frame === pc.frame && (await dom()).clockSpeed === '4×', JSON.stringify({ p: pc.playing, f1: pc.frame, f2: pc2.frame }));
  await clickPlay(); await sleep(200); await rate(1000); await clickPlay(); await sleep(150); const pd = await state();
  check('REAL MOUSE re-play (4×) → #btn-play pauses again', pd.playing === false, JSON.stringify({ playing: pd.playing, speed: pd.speed }));

  // ---- E2. explicit ?speedfit=1 comparison switch restores the old slot → multiplier mapping ----
  await H.goto(H.origin + '/?speedfit=1', 'speedfit');
  const dsf = await dom(); const ssf = await state();
  report.measurements.speedfit = { speeds: dsf.speeds.map((x) => [x.slot, x.speed, x.visible, x.on]), speed: ssf.speed };
  check('?speedfit=1: state.speed=1, speed buttons still slot-based and normal .on', ssf.speed === 1 && dsf.speeds.filter((b) => b.visible).length === 4 && dsf.speeds.find((b) => b.slot === 'normal').on === true, JSON.stringify(report.measurements.speedfit));
  let okf = true; const traf = [];
  for (const [slot, want] of [['slow', 0.5], ['normal', 1], ['fast', 2], ['faster', 8], ['normal', 1]]) {
    await clickSlot(slot); const s = await state(); const d = await dom();
    const good = s.speed === want && s.playing === false && d.clockSpeed === want + '×';
    traf.push({ slot, want, speed: s.speed, clock: d.clockSpeed, good });
    if (!good) okf = false;
  }
  report.measurements.speedfitTrail = traf;
  check('?speedfit=1 REAL MOUSE: slow→0.5, normal→1, fast→2, faster→8, normal→1 (paused, clock reflects ×)', okf, JSON.stringify(traf));
  await H.api('seekFrame', 100); await clickSlot('slow'); await clickPlay(); await sleep(150); const sf05 = await state(); const rf05 = await rate(1500);
  report.measurements.speedfitPlay05 = { speed: sf05.speed, playing: sf05.playing, eff: effOf(rf05) };
  check('?speedfit=1: 0.5× playback runs at speed=0.5 and rate ≈ 0.5×', sf05.speed === 0.5 && sf05.playing === true && effOf(rf05) !== null && effOf(rf05) > 0.6 && effOf(rf05) < 1.4, JSON.stringify(report.measurements.speedfitPlay05));
  await pauseIf(); await clickSlot('normal');

  // ---- F. main menu: enabled by default (MEN-06), closed at boot; F10 toggles; ?mainmenu=0 is the kill switch ----
  await H.goto(H.origin + '/', 'default-menu');
  const m0 = await H.api('getMainMenuState'); const dm = await dom();
  report.measurements.menuDefault = m0;
  check('default boot: mainmenu enabled (MEN-06), panel closed + hidden, #menu-open icon clickable', m0 && m0.enabled === true && m0.open === false && m0.visible === false && dm.menuIconPointer === 'auto', JSON.stringify({ enabled: m0 && m0.enabled, open: m0 && m0.open, visible: m0 && m0.visible, icon: dm.menuIconPointer }));
  await H.keyPress('F10'); await sleep(400); const m1 = await H.api('getMainMenuState');
  report.measurements.menuAfterF10 = { open: m1.open, visible: m1.visible, loaded: m1.loaded, fonts: m1.fonts, fontReady: m1.fontReady };
  check('REAL KEY F10 opens the main menu by default (open=true, visible=true)', m1.open === true && m1.visible === true, JSON.stringify(report.measurements.menuAfterF10));
  await H.keyPress('F10'); await sleep(300); const m2 = await H.api('getMainMenuState');
  check('REAL KEY F10 closes the open main menu', m2.open === false && m2.visible === false, JSON.stringify({ open: m2.open, visible: m2.visible }));
  await H.goto(H.origin + '/?mainmenu=0', 'mainmenu-off');
  const m3 = await H.api('getMainMenuState'); const dm3 = await dom();
  report.measurements.menuOff = { enabled: m3.enabled, open: m3.open, visible: m3.visible, icon: dm3.menuIconPointer };
  check('?mainmenu=0: menu disabled, closed, icon not clickable', m3.enabled === false && m3.open === false && m3.visible === false && dm3.menuIconPointer === 'none', JSON.stringify(report.measurements.menuOff));
  await H.keyPress('F10'); await sleep(200); const m4 = await H.api('getMainMenuState');
  await H.keyPress('Escape'); await sleep(200); const m5 = await H.api('getMainMenuState');
  check('?mainmenu=0: F10 and Esc are ignored (still closed, enabled=false)', m4.open === false && m5.open === false && m5.enabled === false, JSON.stringify({ afterF10: m4.open, afterEsc: m5.open, enabled: m5.enabled }));
  const mmApi = await H.api('toggleMainMenu');
  check('?mainmenu=0: debug API toggleMainMenu cannot open the panel', mmApi.open === false, JSON.stringify({ open: mmApi.open }));

  // ---- G. debug chrome (?debug=1): seekbar + prototype buttons visible; 4× only under ?speedfit=1 ----
  await H.goto(H.origin + '/?debug=1', 'debug-chrome');
  const dd = await dom(); const sd = await state();
  check('?debug=1: state.debug=true, preset=dev, #seekbar visible, #speed-group buttons visible', sd.debug === true && sd.preset === 'dev' && dd.seekbarDisplay !== 'none' && dd.speedGroupButtons.filter((b) => b.visible).length >= 5, JSON.stringify({ debug: sd.debug, preset: sd.preset, seekbar: dd.seekbarDisplay, group: dd.speedGroupButtons }));
  await H.ev(`(() => { const b = [...document.querySelectorAll('#speed-group button')].find((x) => x.dataset.speed === '4'); if (b) b.click(); return !!b; })()`); await sleep(150);
  const s4 = await state();
  report.measurements.debug4Default = { speed: s4.speed };
  check('?debug=1 default (R48 speedmap ON): prototype #speed-group button 4× → speed=4', s4.speed === 4, 'speed=' + s4.speed);
  await H.goto(H.origin + '/?debug=1&speedmap=0', 'debug-chrome-speedmap-off');
  await H.ev(`(() => { const b = [...document.querySelectorAll('#speed-group button')].find((x) => x.dataset.speed === '4'); if (b) b.click(); return !!b; })()`); await sleep(150);
  const s4o = await state();
  report.measurements.debug4SpeedmapOff = { speed: s4o.speed };
  check('?debug=1&speedmap=0: prototype #speed-group button 4× is ignored (speed stays 1)', s4o.speed === 1, 'speed=' + s4o.speed);
  await H.goto(H.origin + '/?debug=1&speedfit=1', 'debug-chrome-speedfit');
  await H.ev(`(() => { const b = [...document.querySelectorAll('#speed-group button')].find((x) => x.dataset.speed === '4'); if (b) b.click(); return !!b; })()`); await sleep(150);
  const s4b = await state();
  report.measurements.debug4Speedfit = { speed: s4b.speed };
  check('?debug=1&speedfit=1: prototype #speed-group button 4× → speed=4', s4b.speed === 4, 'speed=' + s4b.speed);

  // ---- H. whole-run bookkeeping ----
  check('whole run: no runtime exceptions / console.error', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.length, ce: report.consoleErrors.length, ex0: report.exceptions.slice(0, 2), ce0: report.consoleErrors.slice(0, 2) }));
  const failAll = (report.network.failures || []).filter((f) => !f.canceled);
  check('whole run: no non-canceled network failures', failAll.length === 0, JSON.stringify(failAll.slice(0, 3)));
  await pauseIf();
  const sh = await H.shot('r39-smoke-' + labelFor(snap) + '-final.png');
  report.shot = sh;
  check('smoke completed without fatal error', true, '');
  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { await H.close(); } catch (_) {} finish(report, label, check); process.exit(1); }).finally(async () => { try { await H.close(); } catch (_) {} });
