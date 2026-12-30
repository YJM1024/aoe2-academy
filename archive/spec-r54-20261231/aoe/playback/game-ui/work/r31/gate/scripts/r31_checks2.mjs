#!/usr/bin/env node
// r31_checks2.mjs — continuation after the restart-confirm background asset 404 (RC_BG /mainmenu/popup_menu_bg.png missing
// from the merged snapshot). Probes: dialog opens/visible with loaded=false + missing bg; Enter/Esc behaviour still works;
// mainmenu 重新开始 path; timeline tab. Does not gate on loaded. Usage: node r31_checks2.mjs [--snap DIR] [--out NAME]
import fs from 'node:fs';
import { snapshotDir, labelFor, makeReport, makeCheck, makeNa, createHarness, finish, sleep } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const snap = snapshotDir(arg('snap'));
const label = arg('out', process.env.R30_LABEL || 'checks2-' + labelFor(snap));
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r31-checks2/1', snap);
report.minFree = minFree;
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap, minFree });
const api = (m, ...a) => H.api(m, ...a);
const rcState = () => H.api('getRestartConfirmState');
const elInfo = (sel) => H.ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { x: r.x, y: r.y, w: r.width, h: r.height, hidden: !!e.hidden, display: cs.display, visibility: cs.visibility, z: cs.zIndex }; })()`);
const clickEl = async (sel) => { const r = await elInfo(sel); if (!r || r.w === 0 || r.h === 0) throw new Error('no clickable rect for ' + sel + ' ' + JSON.stringify(r)); await H.mouseClick(r.x + r.w / 2, r.y + r.h / 2); };
const cover = (id) => H.ev(`(() => { const c = document.getElementById(${JSON.stringify(id)}); if (!c) return null; const g = c.getContext('2d'); const d = g.getImageData(0, 0, c.width, c.height).data; const step = Math.max(1, Math.floor(c.width * c.height / 30000)) * 4; let n = 0, lit = 0; for (let i = 0; i < d.length; i += step) { n++; if (d[i] + d[i + 1] + d[i + 2] > 40) lit++; } return { samples: n, litFrac: Math.round(lit / n * 1000) / 1000 }; })()`);
const section = async (name, fn) => { try { await fn(); } catch (e) { check('section ' + name + ': completed without fatal error', false, String(e && e.stack || e).slice(0, 800)); console.error('SECTION FAIL ' + name, e); } };
const toastState = () => H.ev(`(() => { const t = document.getElementById('toast'); return t ? { hidden: t.hidden, text: (t.textContent || '').slice(0, 140) } : null; })()`);

async function main() {
  try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; report.preflight.reason = e.message; console.log('REFUSED  ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); process.exit(2); }
    throw e;
  }
  report.measurements = {};

  // ---------------- S4b: stats 重玩 → confirm (asset 404: loaded=false) → Esc then Enter ----------------
  await section('S4b stats replay confirm', async () => {
    await H.goto(H.origin + '/?stats=1', 'stats');
    await H.waitFor(async () => { const s = await api('getStatsState'); return s && s.open === true && s.loaded === true; }, 20000, 'stats open');
    await api('seekFrame', 200);
    const before = await api('getState');
    await clickEl('#stats-hotspots .st-btn[data-id="playagain"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'RC open');
    await sleep(2500); // give rcLoad/rcEnsureFonts time to settle (rcLoad resolves false due to 404)
    let rc = await rcState(); let rcEl = await elInfo('#restart-confirm'); const ss = await api('getStatsState'); const st = await api('getState');
    const cov = await cover('rccanvas');
    report.measurements.rcFromStats = { open: rc.open, from: rc.from, loaded: rc.loaded, text: rc.text, rcHidden: rcEl.hidden, rcW: rcEl.w, rcH: rcEl.h, statsOpen: ss.open, frame: st.frame, playing: st.playing, litFrac: cov.litFrac };
    check('S4b 重玩 real click: restart confirm opens (RC.open, overlay visible 1920x1080, from=stats-replay), stats overlay closed, frame still 200, paused', rc.open === true && rc.from === 'stats-replay' && rcEl.hidden === false && rcEl.w === 1920 && rcEl.h === 1080 && ss.open === false && st.frame === 200 && st.playing === false, JSON.stringify(report.measurements.rcFromStats));
    check('S4b confirm dialog has drawn content (rccanvas litFrac > 0.01: buttons+text rendered; bg image absent)', cov && cov.litFrac > 0.01, JSON.stringify(cov));
    check('S4b confirm assets loaded flag: FAIL — RC.loaded=false because /mainmenu/popup_menu_bg.png is 404 (dialog draws without its panel background)', rc.loaded === true, JSON.stringify({ loaded: rc.loaded, http: report.httpErrors.filter((x) => /popup_menu_bg/.test(x.url)).map((x) => [x.phase, x.url, x.status]) }));
    await H.shot('r31-restart-confirm.png');
    await H.keyPress('Escape');
    await sleep(400);
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); const st2 = await api('getState');
    const hiddenAttr = await H.ev(`document.getElementById('restart-confirm').hidden`);
    report.measurements.rcEsc = { open: rc.open, hiddenAttr, hiddenRect: rcEl.hidden, display: rcEl.display, frame: st2.frame, playing: st2.playing };
    check('S4b confirm Esc (否): dialog closes (state open=false, element hidden), frame stays 200, still paused', rc.open === false && hiddenAttr === true && st2.frame === 200 && st2.playing === false, JSON.stringify(report.measurements.rcEsc));
    // reopen: 重玩 → Enter (是)
    await api('openStats', 1);
    await H.waitFor(async () => { const s = await api('getStatsState'); return s && s.open === true && s.loaded === true; }, 15000, 'stats reopened');
    await clickEl('#stats-hotspots .st-btn[data-id="playagain"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'RC open again');
    await sleep(600);
    await H.keyPress('Enter');
    await sleep(600);
    rc = await rcState(); const st3 = await api('getState'); const t3 = await toastState(); const ss3 = await api('getStatsState');
    const hiddenAttr3 = await H.ev(`document.getElementById('restart-confirm').hidden`);
    report.measurements.rcEnter = { open: rc.open, hiddenAttr: hiddenAttr3, frame: st3.frame, playing: st3.playing, toast: t3, statsOpen: ss3.open };
    check('S4b confirm Enter (是): dialog closes, replay restarts at frame 0 & paused, stats closed, toast shown', rc.open === false && hiddenAttr3 === true && st3.frame === 0 && st3.playing === false && ss3.open === false && !!t3 && t3.hidden === false && t3.text.includes('重新开始'), JSON.stringify(report.measurements.rcEnter));
    await H.shot('r31-after-restart-confirm.png');
  });

  // ---------------- S5b: ?mainmenu=1 → 重新开始 → confirm → Esc (menu stays) → Enter (reset, closes menu) ----------------
  await section('S5b mainmenu restart', async () => {
    await H.goto(H.origin + '/?mainmenu=1', 'mainmenu');
    await api('seekFrame', 150);
    await H.keyPress('Escape');
    await H.waitFor(async () => { const m = await api('getMainMenuState'); return m.open && m.visible && m.loaded; }, 15000, 'menu open');
    await clickEl('#mm-items .mm-item[data-act="restart"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'RC open from menu');
    await sleep(1500);
    let rc = await rcState(); let rcEl = await elInfo('#restart-confirm'); const mm = await api('getMainMenuState'); const st = await api('getState');
    report.measurements.rcFromMenu = { open: rc.open, from: rc.from, loaded: rc.loaded, rcHidden: rcEl.hidden, frame: st.frame, playing: st.playing, mmOpen: mm.open, mmVisible: mm.visible };
    check('S5b menu 重新开始 real click: confirm opens (open, visible, from=mainmenu, loaded flag=false due to missing bg) over the menu, frame still 150, paused', rc.open === true && rc.from === 'mainmenu' && rcEl.hidden === false && mm.open === true && st.frame === 150 && st.playing === false && rc.loaded === false, JSON.stringify(report.measurements.rcFromMenu));
    await H.shot('r31-mainmenu-restart-confirm.png');
    await H.keyPress('Escape');
    await sleep(500);
    rc = await rcState(); rcEl = await elInfo('#restart-confirm'); let mm2 = await api('getMainMenuState'); let st2 = await api('getState');
    check('S5b confirm Esc (否) from menu: only the confirm closes; main menu remains open, frame stays 150', rc.open === false && (await H.ev(`document.getElementById('restart-confirm').hidden`)) === true && mm2.open === true && mm2.visible === true && st2.frame === 150, JSON.stringify({ rc: rc.open, mmOpen: mm2.open, mmVisible: mm2.visible, frame: st2.frame }));
    await clickEl('#mm-items .mm-item[data-act="restart"]');
    await H.waitFor(async () => { const r = await rcState(); return r && r.open === true; }, 8000, 'RC open again');
    await sleep(600);
    await H.keyPress('Enter');
    await sleep(700);
    rc = await rcState(); mm2 = await api('getMainMenuState'); st2 = await api('getState'); const t2 = await toastState();
    const h2 = await H.ev(`document.getElementById('restart-confirm').hidden`);
    report.measurements.rcMenuEnter = { rcOpen: rc.open, rcHidden: h2, mmOpen: mm2.open, mmVisible: mm2.visible, mmHiddenDom: await H.ev(`document.getElementById('mainmenu').hidden`), frame: st2.frame, playing: st2.playing, toast: t2 };
    check('S5b confirm Enter (是) from menu: confirm closes, main menu closes, replay at frame 0 & paused, toast shown', rc.open === false && h2 === true && mm2.open === false && mm2.visible === false && st2.frame === 0 && st2.playing === false && !!t2 && t2.hidden === false && t2.text.includes('重新开始'), JSON.stringify(report.measurements.rcMenuEnter));
    await H.shot('r31-after-menu-restart.png');
  });

  // ---------------- S6: stats timeline tab (时间表) ----------------
  await section('S6 timeline tab', async () => {
    await H.goto(H.origin + '/?stats=1', 'stats-timeline');
    await H.waitFor(async () => { const s = await api('getStatsState'); return s && s.open === true && s.loaded === true; }, 20000, 'stats open');
    await clickEl('#stats-hotspots .st-tab[data-tab="6"]');
    await sleep(600);
    const ss = await api('getStatsState'); const cov = await cover('statscanvas'); const el = await elInfo('#stats-screen');
    report.measurements.timeline = { open: ss.open, tab: ss.tab, tabName: ss.tabs[ss.tab - 1], tabs: ss.tabs, loaded: ss.loaded, error: ss.error, drawMs: ss.drawMs, litFrac: cov && cov.litFrac, screenHidden: el.hidden };
    check('S6 timeline tab (stats tab 6 = 时间表) real click: open, tab=6, loaded, no error, canvas drawn', ss.open === true && ss.tab === 6 && ss.tabs[5] === '时间表' && ss.loaded === true && !ss.error && cov && cov.litFrac > 0.3 && el.hidden === false, JSON.stringify(report.measurements.timeline));
    await H.shot('r31-stats-timeline.png');
    await H.keyPress('Escape');
    await H.waitFor(async () => (await api('getStatsState')).open === false, 5000, 'stats closed');
    check('S6 Esc on timeline tab closes stats back to the replay view', (await api('getStatsState')).open === false && (await elInfo('#stats-screen')).hidden === true, 'closed');
  });

  const resp = report.network.responses || [];
  const bad = resp.filter((x) => x.status >= 400);
  report.measurements.network = { responses: resp.length, httpErrors: bad.length, failures: (report.network.failures || []).length };
  check('S8 whole run: no HTTP >= 400 responses (no 404); no exceptions / console.error / Log errors', bad.length === 0 && report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0, JSON.stringify({ bad: bad.slice(0, 4), ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2), le: report.logErrors.slice(0, 3) }));

  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); try { finish(report, label, check); } catch (_) {} try { await H.close(); } catch (_) {} process.exit(1); });
