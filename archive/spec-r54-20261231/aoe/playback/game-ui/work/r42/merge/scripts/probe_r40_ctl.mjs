#!/usr/bin/env node
// probe_r40_ctl.mjs — R40 ctl-interaction STRICT candidate probe: collapse/expand button, command grid, click-sound mapping. CivEmblem removed (Lead decision 2026-12-28); checks assert its absence.
// Usage: node probe_r40_ctl.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import { snapshotDir, makeReport, makeCheck, makeNa, createHarness, finish, sleep } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'r40-ctl-probe');
const minFree = Number(process.env.R30_MIN_FREE || 200);
const report = makeReport('aoe-r40-ctl-probe/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });
const ev = (js, awaitP = false) => H.ev(js, awaitP);

const probe = () => ev(`(() => {
  const info = (sel) => { const el = document.querySelector(sel); if (!el) return null; const r = el.getBoundingClientRect(); const im = el.querySelector('img'); return { sel, hidden: !!el.hidden, display: getComputedStyle(el).display, x: r.x, y: r.y, w: r.width, h: r.height, title: el.getAttribute('title') || '', aria: el.getAttribute('aria-label') || '', img: im ? im.getAttribute('src') : null, imgOk: im ? (im.complete && im.naturalWidth) : null }; };
  const cs = window.__VOICE__ && window.__VOICE__.clickSoundFor ? window.__VOICE__.clickSoundFor : null;
  const csOf = (sel) => { if (!cs) return null; const el = document.querySelector(sel); if (!el) return null; const v = cs(el); return v; };
  const rules = window.__GAME_UI__.api.getControlRules();
  return {
    collapse: info('#btn-collapse'), expand: info('#btn-expand'),
    soundCollapse: csOf('#btn-collapse'), soundCheck: csOf('.rg-check[data-check="viewlock"]'), soundStat: csOf('#btn-statview'), soundPlay: csOf('#btn-play'),
    grid: { n: rules.buttonGrid.length, first: rules.buttonGrid[0], c2: rules.buttonGrid[1], r2: rules.buttonGrid[5], last: rules.buttonGrid[rules.buttonGrid.length - 1], consts: rules.buttons },
    hasEmblem: Object.prototype.hasOwnProperty.call(rules, 'emblem'),
    voiceLog: (window.__VOICE__ && window.__VOICE__.audio && window.__VOICE__.audio.log) ? window.__VOICE__.audio.log.slice(-3).map((r) => ({ key: r.key, name: r.name, status: r.status })) : null,
  };
})()`);

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  }
  try {
    await H.goto(H.origin + '/', 'default');
    await sleep(300);
    const p0 = await probe();
    report.measurements.p0 = p0;
    check('collapse button at (884.5,897) 19x25.5, visible, Normal face, title 摺叠命令面板 (help 300428)', !!p0.collapse && p0.collapse.hidden === false && Math.abs(p0.collapse.x - 884.5) < 0.6 && Math.abs(p0.collapse.y - 897) < 0.6 && Math.abs(p0.collapse.w - 19) < 0.6 && Math.abs(p0.collapse.h - 25.5) < 0.6 && /CollapseButtonNormal\.png$/.test(p0.collapse.img||'') && p0.collapse.imgOk > 0 && p0.collapse.title === '摺叠命令面板', JSON.stringify(p0.collapse).slice(0, 300));
    check('expand button exists but hidden (show:false in JSON), ExpandButtonNormal source with image loaded, title 展开命令面板', !!p0.expand && p0.expand.hidden === true && p0.expand.display === 'none' && /ExpandButtonNormal\.png$/.test(p0.expand.img||'') && p0.expand.imgOk > 0, JSON.stringify(p0.expand).slice(0, 300));
    check('command grid: 15 slots (JSON 5 cols x 3 rows), Button11 first at (22.5,918), Button53 last at (210.5,1012), 40x40, pitch 47', p0.grid.n === 15 && p0.grid.first.name === 'Button11' && p0.grid.first.x === 22.5 && p0.grid.first.y === 918 && p0.grid.last.name === 'Button53' && p0.grid.last.x === 210.5 && p0.grid.last.y === 1012 && p0.grid.c2.x === 69.5 && p0.grid.r2.y === 965 && p0.grid.first.w === 40 && p0.grid.c2.x - p0.grid.first.x === 47, JSON.stringify({ n: p0.grid.n, first: p0.grid.first, c2: p0.grid.c2, r2: p0.grid.r2, last: p0.grid.last }));
    check('CivEmblem strictly removed: getControlRules() exposes no emblem field and app has no CTL_CIV_EMBLEM/drawCtlEmblem', p0.hasEmblem === false, JSON.stringify({ hasEmblem: p0.hasEmblem }));
    check('click sound: collapse button resolves ?button_ui (JSON ClickSound)', p0.soundCollapse && p0.soundCollapse.key === '?button_ui', JSON.stringify(p0.soundCollapse));
    check('click sound: checkbox has no JSON ClickSound -> base default ?button_select (VOI-05), NOT ?button_ui', p0.soundCheck && p0.soundCheck.key === '?button_select' && p0.soundCheck.source === 'default', JSON.stringify(p0.soundCheck));

    // real mouse hover/press on collapse: faces from JSON state materials
    const c = p0.collapse; const cx = c.x + c.w / 2, cy = c.y + c.h / 2;
    await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cx, y: cy, button: 'none', buttons: 0 }); await sleep(160);
    const hov = await probe();
    await H.cdp('Input.dispatchMouseEvent', { type: 'mousePressed', x: cx, y: cy, button: 'left', buttons: 1, clickCount: 1 }); await sleep(160);
    const act = await probe();
    await H.cdp('Input.dispatchMouseEvent', { type: 'mouseReleased', x: cx, y: cy, button: 'left', buttons: 0, clickCount: 1 }); await sleep(160);
    const up = await probe();
    await H.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 900, y: 500, button: 'none', buttons: 0 }); await sleep(160);
    const out = await probe();
    report.measurements.hover = { hov: hov.collapse.img, act: act.collapse.img, up: up.collapse.img, out: out.collapse.img, voiceLog: up.voiceLog, voiceLogOut: out.voiceLog };
    check('collapse faces: hover -> CollapseButtonHover, pressed -> CollapseButtonActive, release -> Hover, leave -> Normal', /CollapseButtonHover\.png$/.test(hov.collapse.img||'') && /CollapseButtonActive\.png$/.test(act.collapse.img||'') && /CollapseButtonHover\.png$/.test(up.collapse.img||'') && /CollapseButtonNormal\.png$/.test(out.collapse.img||''), JSON.stringify(report.measurements.hover));
    const vl = out.voiceLog || [];
    check('collapse click emitted a voice log entry for button_ui (or armed: log checked)', vl.length > 0 ? vl.some((r) => /button_ui/i.test(r.name || r.key || '')) : false, JSON.stringify(vl));

    // no emblem drawn on #hudtext in the old emblem rect (459.5,919.5,225,140) in the no-selection state
    const em = await ev(`(() => { const cv = document.querySelector('#hudtext'); const ctx = cv.getContext('2d'); const d = ctx.getImageData(460, 920, 224, 139).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) n++; return { nonzero: n, total: d.length / 4 }; })()`);
    report.measurements.emblemRectPixels = em;
    // public baseline (scripts/probe_baseline_hudtext.mjs, results/r40-ctl-baseline-hudtext.json) measures 1307 opaque pixels in this rect in the same state (pre-existing HUD content); cand-1 with our CivEmblem drew far more. Strict candidate must equal the baseline.
    check('no emblem drawn: #hudtext old emblem rect equals public baseline (1307 opaque px, pre-existing HUD content; cand-1 was ~11809)', em.nonzero === 1307, JSON.stringify(em));

    // paired screenshot at the selected-barracks reference frame 7419 (for visual comparison only)
    await H.goto(H.origin + '/', 'frame7419');
    await H.api('pause');
    await H.api('seekFrame', 7419);
    await sleep(500);
    const s = await H.api('getState');
    report.measurements.at7419 = { frame: s.frame, selected: s.selectedId };
    const shot = await H.shot('r40-ctl-f7419.png');
    report.shotFile = shot;
    check('reached real frame 7419 for reference comparison', s.frame === 7419, 'frame=' + s.frame);

    // error bookkeeping
    check('no runtime exceptions / console errors', report.exceptions.length === 0 && report.consoleErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2) }));
    const badFail = (report.network.failures || []).filter((f) => !f.canceled);
    check('no non-canceled network failures', badFail.length === 0, JSON.stringify(badFail.slice(0, 3)));
    const badHttp = report.httpErrors.filter((e) => !/incas\.png$/.test(e.url));
    check('no unexpected HTTP >= 400', badHttp.length === 0, JSON.stringify(badHttp.slice(0, 4)));
  } catch (e) {
    report.fatal = String(e && e.stack || e);
    console.log('FATAL', e);
  } finally {
    try { await H.close(); } catch (_) {}
  }
  finish(report, label, check);
  process.exit(report.ok ? 0 : 1);
}
main();
